"""Verify matched inputs, grade a shuffled batch in a fresh session, then reveal."""

import argparse
import csv
import json
import os
import random
import time
from datetime import UTC, datetime

from review_replay import replay
from savant import (
    HERE,
    INPUTS,
    MODEL,
    PRIVATE,
    RUNS,
    TEXT,
    ReviewError,
    digest,
    payload,
    save,
    structure,
    submit,
)
from verify import check

ROOT = PRIVATE / "phase2"
MODES = ("full", "hybrid", "expanded")
DIMENSIONS = ("risk", "test", "evidence", "clause", "challenge")
LABELS = "ABC"
SCORE = structure({"points": {"type": "integer", "enum": [0, 1, 2]}, "why": TEXT})
GRADE = structure(
    {
        **dict.fromkeys(DIMENSIONS, SCORE),
        "unsupported_claims": {"type": "array", "items": TEXT},
        "decision_difference": TEXT,
    }
)
FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "blind_scores",
        "strict": True,
        "schema": structure(dict.fromkeys(LABELS, GRADE)),
    },
}


def fingerprint(obj):
    return digest(json.dumps(obj, sort_keys=True).encode())


def read(path):
    return json.loads(path.read_text())


def matched(case):
    records = {}
    for mode in MODES:
        paths = [
            p
            for p in RUNS.glob(f"*-{case}-{mode}-*")
            if read(p / "run.json")["status"] == "complete"
        ]
        if len(paths) != 1:
            raise ReviewError(
                f"Expected one completed {case} {mode} review. Found {len(paths)}."
            )
        folder = paths[0]
        meta, answer = replay(folder)
        _, expected = payload(case, mode)
        if any(
            meta[k] != expected[k]
            for k in ["settings", "sha256", "evidence_file", "mode", "case"]
        ):
            raise ReviewError("Mismatched prompt, settings or evidence")
        if meta["returned_model"] != MODEL or not meta.get("usage"):
            raise ReviewError("Missing usage or wrong model")
        text = (INPUTS / meta["evidence_file"]).read_text()
        checks = check(text, answer)
        records[mode] = {
            "run": folder.name,
            "answer": answer,
            "checks": checks,
            **{
                k: meta[k]
                for k in ("usage", "elapsed_seconds", "sha256", "answer_sha256")
            },
        }
    return records


def source_notes(text, answer):
    notes = []
    for item in answer["evidence"]:
        quote = " ".join(item["fragment"].split())
        cited = item["review_id"]
        exact = []
        candidates = []
        for block in text.strip().split("\n\n"):
            title, _, body = block.partition("\n")
            offset = body.find(quote)
            if offset >= 0:
                exact.append(
                    {
                        "title": title,
                        "context": body[
                            max(0, offset - 310) : offset + len(quote) + 310
                        ],
                    }
                )
            elif cited in title:
                candidates.append({"title": title, "context": body[:600]})
        notes.append(
            {
                "id": cited,
                "exact_matches": exact[:2],
                "fallback_if_missing": [] if exact else candidates[:1],
            }
        )
    return notes


def prepare(case):
    records = matched(case)
    folder = ROOT / "blind" / case
    folder.mkdir(exist_ok=False, parents=True)
    archive = (INPUTS / "lessons.txt").read_text()
    order = list(MODES)
    random.SystemRandom().shuffle(order)
    mapping = dict(zip(LABELS, order, strict=True))
    drafts = {}
    for label, mode in mapping.items():
        row = records[mode]
        drafts[label] = {
            "answer": row["answer"],
            "checks": row["checks"],
            "source_notes": source_notes(archive, row["answer"]),
        }
    packet = {"proposal": (HERE / f"{case}.txt").read_text(), "drafts": drafts}
    save(folder / "packet.json", packet)
    save(
        folder / "key.json",
        {
            "mapping": mapping,
            "packet_hash": fingerprint(packet),
            "records_hash": fingerprint(records),
        },
    )
    print("Prepared anonymous packet", folder)


def validate_grades(grades):
    if not isinstance(grades, dict) or set(grades) != set(LABELS):
        raise ReviewError("Incomplete grading batch")
    for row in grades.values():
        for dim in DIMENSIONS:
            points = row[dim]["points"]
            if (
                type(points) != int
                or points not in (0, 1, 2)
                or not row[dim]["why"].strip()
            ):
                raise ReviewError("Invalid score")
        if (
            not isinstance(row["unsupported_claims"], list)
            or not row["decision_difference"].strip()
        ):
            raise ReviewError("Missing decision audit")
    return grades


def grade(case):
    folder = ROOT / "blind" / case
    if (folder / "scores.json").exists():
        raise ReviewError("Already graded")
    packet = read(folder / "packet.json")
    if fingerprint(packet) != read(folder / "key.json")["packet_hash"]:
        raise ReviewError("Changed grading packet")
    req = {
        "model": MODEL,
        "reasoning_effort": "high",
        "stream": True,
        "response_format": FORMAT,
        "messages": [
            {"role": "system", "content": (HERE / "grade-prompt.txt").read_text()},
            {
                "role": "user",
                "content": json.dumps(packet, sort_keys=True, ensure_ascii=False),
            },
        ],
    }
    meta = {
        "started": datetime.now(UTC).isoformat(),
        "packet_hash": fingerprint(packet),
        "request_hash": fingerprint(req),
    }
    start = time.monotonic()
    try:
        scores = submit(req, meta, validator=validate_grades)
        meta.update(scores_hash=fingerprint(scores), status="complete")
        save(folder / "scores.json", scores)
    except (
        OSError,
        ReviewError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        KeyboardInterrupt,
    ) as e:
        meta.update(status="failed", error=type(e).__name__)
        raise ReviewError("Grading failed: " + type(e).__name__) from None
    finally:
        meta["elapsed_seconds"] = round(time.monotonic() - start, 2)
        save(folder / f"grade-{time.time_ns()}.json", meta)
    print("Scores locked", case)


def reveal(case):
    folder = ROOT / "blind" / case
    scores = validate_grades(read(folder / "scores.json"))
    key = read(folder / "key.json")
    meta = read(max(folder.glob("grade-*.json")))
    records = matched(case)
    if (
        meta.get("scores_hash") != fingerprint(scores)
        or meta["packet_hash"] != key["packet_hash"]
        or key["records_hash"] != fingerprint(records)
    ):
        raise ReviewError("Contents changed after scoring")
    drafts = read(folder / "packet.json")
    if fingerprint(drafts) != key["packet_hash"]:
        raise ReviewError("Packet changed")
    for label, mode in key["mapping"].items():
        if records[mode]["answer"] != drafts["drafts"][label]["answer"]:
            raise ReviewError("Incorrect mapping")
        records[mode].update(
            label=label,
            scores=scores[label],
            total=sum(scores[label][k]["points"] for k in DIMENSIONS),
        )
    save(ROOT / f"{case}.json", records)
    for mode, r in records.items():
        print(case, mode, r["label"], r["total"], r["checks"])


def export():
    with (ROOT / "scores.csv").open("w", newline="") as out:
        w = csv.writer(out)
        w.writerow(
            [
                "proposal",
                "blinded_run",
                *(d + "_0_2" for d in DIMENSIONS),
                "unsupported_claims",
                "decision_changing_difference",
                "notes",
                "method",
                "total_10",
            ]
        )
        for case in ["parks", "connections"]:
            data = read(ROOT / f"{case}.json")
            for method, row in sorted(data.items(), key=lambda x: x[1]["label"]):
                scores = row["scores"]
                w.writerow(
                    [
                        case,
                        row["label"],
                        *(scores[d]["points"] for d in DIMENSIONS),
                        " | ".join(scores["unsupported_claims"]),
                        scores["decision_difference"],
                        " ".join(d + " — " + scores[d]["why"] for d in DIMENSIONS),
                        method,
                        row["total"],
                    ]
                )


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "grade-live", "reveal", "export"])
    parser.add_argument("case", nargs="?", choices=["parks", "connections"])
    args = parser.parse_args()
    if args.action == "export":
        export()
    elif not args.case:
        parser.error("Specify a case")
    else:
        {"prepare": prepare, "grade-live": grade, "reveal": reveal}[args.action](
            args.case
        )
