"""Build a static, keyless replay from checked answers and reviewed citations."""

import csv
import json
from urllib.parse import urlsplit

from review_replay import replay
from savant import HERE, PRIVATE, RUNS, digest
from screen import CONTACT
from verify import check

WEB = HERE.parent / "web"
FOLLOWUP = "20261219T054413Z-parks-full-f67741d4"
FOLLOWUP_HASH = "6f7ace73026c4318f7b779f45a7d27c9b7f81a8c5a7d6e5314181c14d67c764d"
PREFIX = "A protected area funding committee is considering this revised rule. What could still go wrong?\n"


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
    meta, answer = replay(PRIVATE / "demo" / FOLLOWUP)
    new_question = PREFIX + cases["parks"]["full"]["replacement_clause"]
    if (
        meta["sha256"]["proposal"] != digest(new_question.encode())
        or meta["answer_sha256"] != FOLLOWUP_HASH
    ):
        raise ValueError("Changed follow-up")
    evidence = (PRIVATE / "inputs/lessons.txt").read_text()
    if digest(evidence.encode()) != meta["sha256"]["evidence"] or not all(
        status.endswith("  Text match") for status in check(evidence, answer)
    ):
        raise ValueError("Recheck follow-up sources")
    cases["parks"]["followup"] = {
        **answer,
        "evidence": [
            citation(e, r)
            for e, r in zip(answer["evidence"], table("followup.csv"), strict=True)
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
