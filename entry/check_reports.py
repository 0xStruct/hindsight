"""Generate an audit table for revealed drafts against cached World Bank reports.

PDF locations come from the original IEG file. For reproducibility, put any supplied
PDFs under ~/.local/share/hindsight/phase2/pdf/<review-id>.pdf. Download missing
reports only from the World Bank document service when --download is set.
"""

import argparse
import csv
import os
import re
import subprocess
import sys
from urllib.parse import urlsplit

import pymupdf
from phase2 import HERE, ROOT, digest, read

sys.path.insert(0, str(HERE.parent))
from replay import evaluation_rows


def normalize(text):
    return re.sub("[^a-z0-9]", "", text.lower())


def pages_for(quote, pages):
    q = normalize(quote)
    return [i + 1 for i, p in enumerate(pages) if q and q in normalize(p)]


def get_source(ref, lookup, download):
    if not re.fullmatch(r"P[0-9]{6}-(?:ICRR|PPAR)", ref):
        return "", [], ""
    url = (
        lookup.get(ref, "")
        .replace("http://documents.worldbank.org/", "https://documents1.worldbank.org/")
        .replace(
            "https://documents.worldbank.org/", "https://documents1.worldbank.org/"
        )
    )
    path = ROOT / "pdf" / (ref + ".pdf")
    if not path.is_file() and download:
        if urlsplit(url).netloc != "documents1.worldbank.org" or not url.startswith(
            "https://"
        ):
            return "", [], ""
        path.parent.mkdir(exist_ok=True, parents=True)
        data = subprocess.check_output(
            ["curl", "--fail", "--silent", "--show-error", "--max-time", "90", url]
        )
        if not data.startswith(b"%PDF"):
            raise ValueError("Expected a PDF")
        path.write_bytes(data)
    if not path.is_file():
        return url, [], ""
    with pymupdf.open(path) as doc:
        pages = [" ".join(p.get_text().split()) for p in doc]
    return url, pages, digest(path.read_bytes())


def audit(download=False):
    lookup = {r["A"] + "-" + r["N"]: r.get("V", "") for r in evaluation_rows()}
    sources = {}
    rows = []
    runs = []
    for case in ["parks", "connections"]:
        records = read(ROOT / (case + ".json"))
        for mode, r in records.items():
            pdf_matches = 0
            for idx, ev in enumerate(r["answer"]["evidence"]):
                ref = ev["review_id"]
                if ref not in sources:
                    sources[ref] = get_source(ref, lookup, download)
                url, pages, sha = sources[ref]
                pp = pages_for(ev["fragment"], pages)
                pdf_matches += bool(pp)
                rows.append(
                    [
                        case,
                        mode,
                        idx + 1,
                        ref,
                        ev["fragment"],
                        r["checks"][idx].split("  ")[-1],
                        ",".join(map(str, pp)),
                        url + ("#page=" + str(pp[0]) if pp else ""),
                        sha,
                    ]
                )
            usage = r["usage"]
            runs.append(
                {
                    "proposal": case,
                    "method": mode,
                    "decision": r["answer"]["decision"],
                    "score": r["total"],
                    "input_tokens": usage["prompt_tokens"],
                    "cached_input_tokens": usage.get("prompt_tokens_details", {}).get(
                        "cached_tokens", 0
                    ),
                    "output_tokens": usage["completion_tokens"],
                    "elapsed_seconds": r["elapsed_seconds"],
                    "input_matches": sum(
                        x.endswith("  Text match") for x in r["checks"]
                    ),
                    "pdf_matches": pdf_matches,
                    "run_id": r["run"],
                    "request_sha256": r["sha256"]["request"],
                    "answer_sha256": r["answer_sha256"],
                }
            )
    with (ROOT / "runs.csv").open("w", newline="") as f:
        ledger = csv.DictWriter(f, fieldnames=runs[0].keys())
        ledger.writeheader()
        ledger.writerows(runs)
    with (ROOT / "report-matches.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "proposal",
                "method",
                "citation",
                "review_id",
                "fragment",
                "input_check",
                "pdf_page_candidates",
                "report_url",
                "pdf_sha256",
            ]
        )
        w.writerows(rows)
    print(
        len(rows),
        "references checked. Inspect the source in context before deciding support.",
    )


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    audit(parser.parse_args().download)
