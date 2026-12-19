"""Build a static, keyless replay from checked answers and reviewed citations."""

import csv
import json
import re
from urllib.parse import urlsplit

from review_replay import replay
from savant import HERE, PRIVATE, RUNS, digest
from screen import CONTACT
from verify import check

WEB = HERE.parent / "web"
FOLLOWUPS = {
    "parks": (
        "20261219T054413Z-parks-full-f67741d4",
        "6f7ace73026c4318f7b779f45a7d27c9b7f81a8c5a7d6e5314181c14d67c764d",
        "A protected area funding committee",
        "followup.csv",
    ),
    "connections": (
        "20261219T072640Z-connections-full-fc7a10e7",
        "ca38bf1b3d454f3578866119452b1287c578055497e97b54cb71a15623c6d549",
        "A utility connections funding committee",
        "connections-followup.csv",
    ),
}


def table(filename):
    with (HERE / filename).open(newline="") as f:
        return list(csv.DictReader(f))


def checked_url(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc != "documents1.worldbank.org":
        raise ValueError("Only original report URLs are supported")
    return url


def citation(item, row):
    if any(item[k] != row[k] for k in ("review_id", "fragment")):
        raise ValueError("Source differs from manual audit")
    page = row["pdf_page_candidates"].split(",")[0]
    url = checked_url(row["report_url"])
    if page and not url.endswith("#page=" + page):
        raise ValueError("Locator mismatch")
    if not page and not row.get("correction"):
        raise ValueError("Missing source disposition")
    return {
        **item,
        "note": row["interpretation"],
        "kind": row["assessment"],
        "page": page,
        "url": url,
        "correction": checked_url(row["correction"]) if not page else "",
    }


def normalized_match(evidence, item):
    def normalize(text):
        return re.sub(r"[^a-z0-9]", "", text.lower())

    quote = normalize(item["fragment"])
    for block in evidence.split("\n\n"):
        header, _, lesson = block.partition("\n")
        if item["review_id"] in header and quote and quote in normalize(lesson):
            return True
    return False


def build():
    sources = table("citations.csv")
    cases = {}
    for run in table("runs.csv"):
        case, mode = run["proposal"], run["method"]
        question = (HERE / (case + ".txt")).read_text()
        meta, answer = replay(RUNS / run["run_id"])
        if (
            meta["answer_sha256"] != run["answer_sha256"]
            or meta["sha256"]["request"] != run["request_sha256"]
            or meta["sha256"]["proposal"] != digest(question.encode())
        ):
            raise ValueError("Ledger mismatch")
        rows = [r for r in sources if (r["proposal"], r["method"]) == (case, mode)]
        cases.setdefault(case, {"proposal": question.strip()})[mode] = {
            **answer,
            "evidence": [
                citation(e, r) for e, r in zip(answer["evidence"], rows, strict=True)
            ],
            **{
                k: float(run[k])
                for k in (
                    "score",
                    "elapsed_seconds",
                    "input_tokens",
                    "output_tokens",
                    "cached_input_tokens",
                )
            },
        }
    evidence = (PRIVATE / "inputs/lessons.txt").read_text()
    evidence_hash = digest(evidence.encode())
    for case, (run_id, answer_hash, audience, audit_file) in FOLLOWUPS.items():
        meta, answer = replay(PRIVATE / "demo" / run_id)
        first_revision = cases[case]["full"]["replacement_clause"]
        question = f"{audience} is considering this revised rule. What could still go wrong?\n{first_revision}"
        if (
            meta["sha256"]["proposal"] != digest(question.encode())
            or meta["answer_sha256"] != answer_hash
            or meta["sha256"]["evidence"] != evidence_hash
        ):
            raise ValueError(f"Changed follow-up inputs or answer for {case}")
        sources = table(audit_file)
        for item, row, status in zip(
            answer["evidence"], sources, check(evidence, answer), strict=True
        ):
            if status.endswith("  Text match"):
                continue
            if (
                not status.endswith("  Fragment absent")
                or row["assessment"] != "PDF supported"
                or not normalized_match(evidence, item)
            ):
                raise ValueError(f"Recheck {case} follow-up source {item['review_id']}")
        cases[case]["followup"] = {
            **answer,
            "evidence": [
                citation(item, row)
                for item, row in zip(answer["evidence"], sources, strict=True)
            ],
            "elapsed_seconds": meta["elapsed_seconds"],
            "input_tokens": meta["usage"]["prompt_tokens"],
            "output_tokens": meta["usage"]["completion_tokens"],
        }
    return cases


if __name__ == "__main__":
    data = json.dumps(build(), ensure_ascii=False, indent=2)
    if CONTACT.search(data):
        raise ValueError("Review possible contact information.")
    (WEB / "reviews.js").write_text("const reviews = " + data + ";\n")
