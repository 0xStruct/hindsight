"""One Hindsight review per explicit run. Adapted from BlackBox's Savant client."""

import argparse
import json
import os
import time
from datetime import UTC, datetime
from uuid import uuid4

from screen import HERE, INPUTS, PRIVATE, digest

PROVIDER = "https://api.subq.ai/v1/chat/completions"
MODEL = "subq-savant-1.4"
RUNS = PRIVATE / "runs"
TEXT = {"type": "string"}


def structure(fields):
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


FIELDS = (
    "risk",
    "alternative",
    "test",
    "replacement_clause",
    "challenge",
    "uncertainty",
)
CITATION = ("review_id", "fragment", "finding", "application")
FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "hindsight_review",
        "strict": True,
        "schema": structure(
            {
                "decision": {"type": "string", "enum": ["approve", "revise", "defer"]},
                **dict.fromkeys(FIELDS, TEXT),
                "evidence": {
                    "type": "array",
                    "items": structure(dict.fromkeys(CITATION, TEXT)),
                },
            }
        ),
    },
}


class ReviewError(Exception):
    pass


def api_key():
    key = os.getenv("SUBQ_API_KEY", "").strip()
    if key:
        return key
    # Reuse the sibling BlackBox setup in place. Never copy a .env into a run.
    path = HERE.parent.parent.parent / "blackbox" / ".env"
    if path.is_file():
        for line in path.read_text().splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() == "SUBQ_API_KEY":
                return value.strip().strip("\"'")
    return ""


def validate(answer):
    def strings(obj, keys):
        return all(isinstance(obj.get(k), str) and obj[k].strip() for k in keys)

    if (
        not isinstance(answer, dict)
        or set(answer) != set(FIELDS) | {"decision", "evidence"}
        or answer["decision"] not in ("approve", "revise", "defer")
        or not strings(answer, FIELDS)
    ):
        raise ReviewError("Invalid decision or review fields.")
    cites = answer["evidence"]
    if (
        not isinstance(cites, list)
        or len(cites) > 4
        or any(
            not isinstance(c, dict)
            or set(c) != set(CITATION)
            or not strings(c, CITATION)
            for c in cites
        )
    ):
        raise ReviewError("Invalid evidence structure.")
    return answer


def payload(case, mode, proposal=None):
    name = "lessons.txt" if mode in ("full", "smoke") else f"{case}-{mode}.txt"
    if not (INPUTS / "manifest.json").is_file():
        raise ReviewError("Missing screened inputs. Run entry/screen.py first.")
    info = json.loads((INPUTS / "manifest.json").read_text())[name]
    expected = json.loads((HERE / "inputs.json").read_text())
    original = expected["../lessons.txt" if name == "lessons.txt" else name]
    if info["source_sha256"] != original["sha256"]:
        raise ReviewError("Stale screened evidence. Run entry/screen.py again.")
    raw = (INPUTS / name).read_bytes()
    if digest(raw) != info["sha256"]:
        raise ReviewError("Screened evidence changed. Run screen.py again.")
    evidence = raw.decode()
    if mode == "smoke":
        evidence = "\n\n".join(evidence.split("\n\n", 3)[:3]) + "\n\n"
    prompt = (HERE / "prompt.txt").read_text()
    if proposal is None:
        proposal = (HERE / f"{case}.txt").read_text()
    elif mode != "full" or not proposal.strip() or len(proposal) > 3000:
        raise ReviewError("Custom proposals need full evidence and 1–3000 characters.")
    if mode == "smoke":
        import tiktoken

        size = len(tiktoken.get_encoding("cl100k_base").encode_ordinary(evidence))
    else:
        size = info["cl100k_base"]
    data = {
        "model": MODEL,
        "reasoning_effort": "high",
        "stream": True,
        "response_format": FORMAT,
        "messages": [
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": "Evaluation archive\n"
                + evidence
                + "\nCommittee proposal\n"
                + proposal,
            },
        ],
    }
    hashes = {
        key: digest(value.encode())
        for key, value in [
            ("prompt", prompt),
            ("proposal", proposal),
            ("evidence", evidence),
        ]
    }
    hashes["request"] = digest(json.dumps(data, sort_keys=True).encode())
    meta = {
        "case": case,
        "mode": mode,
        "sha256": hashes,
        "settings": {k: v for k, v in data.items() if k != "messages"},
        "evidence_file": name,
        "estimated_evidence_tokens": size,
    }
    return data, meta


def collect(response, meta, validator=validate):
    parts = []
    finish = None
    for line in response.iter_lines():
        if not line.startswith(b"data:"):
            continue
        data = line[5:].strip()
        if data == b"[DONE]":
            if finish != "stop":
                raise ReviewError("Missing normal stop or output truncated.")
            meta["terminated"] = True
            try:
                return validator(json.loads("".join(parts)))
            except json.JSONDecodeError:
                raise ReviewError("Savant returned malformed answer JSON.") from None
        try:
            event = json.loads(data)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ReviewError("Invalid JSON in Savant stream.") from None
        if not isinstance(event, dict):
            raise ReviewError("Invalid Savant stream event.")
        if event.get("error"):
            raise ReviewError("Provider reported a streaming error.")
        if event.get("usage"):
            meta["usage"] = event["usage"]
        if event.get("model"):
            meta["returned_model"] = event["model"]
        for choice in event.get("choices") or []:
            if choice.get("index", 0) == 0:
                finish = choice.get("finish_reason") or finish
                parts.append((choice.get("delta") or {}).get("content") or "")
    raise ReviewError("Stream ended without [DONE].")


def submit(data, meta, validator=validate):
    import requests

    key = api_key()
    if not key:
        raise ReviewError("SUBQ_API_KEY is not configured.")
    with requests.Session() as session:
        session.trust_env = False
        with session.post(
            PROVIDER,
            headers={"Authorization": "Bearer " + key},
            json=data,
            stream=True,
            timeout=(60, 900),
            allow_redirects=False,
        ) as response:
            meta["http_status"] = response.status_code
            if response.status_code != 200:
                raise ReviewError(f"Savant HTTP {response.status_code}.")
            return collect(response, meta, validator)


def save(path, record):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    temp.replace(path)


def run(case, mode, proposal=None):
    data, meta = payload(case, mode, proposal)
    # Keep interactive and follow-up calls out of the locked Phase 2 cohort.
    directory = RUNS if proposal is None else PRIVATE / "demo"
    now = datetime.now(UTC)
    folder = directory / f"{now:%Y%m%dT%H%M%SZ}-{case}-{mode}-{uuid4().hex[:8]}"
    folder.mkdir(mode=0o700, parents=True)
    print(folder, flush=True)
    meta.update(started=now.isoformat(), status="running")
    save(folder / "run.json", meta)
    start = time.monotonic()
    try:
        answer = submit(data, meta)
        save(folder / "answer.json", answer)
        meta.update(
            status="complete",
            answer_sha256=digest((folder / "answer.json").read_bytes()),
        )
        if not meta.get("usage"):
            meta["warning"] = (
                "Provider did not supply usage. Exclude from usage comparisons."
            )
    except (
        OSError,
        ValueError,
        TypeError,
        AttributeError,
        KeyError,
        KeyboardInterrupt,
        ReviewError,
    ) as exc:
        message = str(exc) if isinstance(exc, ReviewError) else type(exc).__name__
        meta.update(status="failed", error=message)
        raise ReviewError(message) from None
    finally:
        meta["elapsed_seconds"] = round(time.monotonic() - start, 2)
        save(folder / "run.json", meta)
    print(
        meta["status"], answer["decision"], meta.get("usage"), meta["elapsed_seconds"]
    )
    return folder


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["parks", "connections"])
    parser.add_argument("mode", choices=["smoke", "full", "hybrid", "expanded"])
    parser.add_argument(
        "--live",
        action="store_true",
        help="Send one billable Savant request. Default prints metadata only.",
    )
    args = parser.parse_args()
    try:
        if args.live:
            run(args.case, args.mode)
        else:
            print(json.dumps(payload(args.case, args.mode)[1], indent=2))
    except ReviewError as exc:
        parser.exit(1, f"Review failed: {exc}\n")


if __name__ == "__main__":
    main()
