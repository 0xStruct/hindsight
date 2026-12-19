"""Offline playback of a local review. Never imports the hosted client library."""

import argparse
import json
from pathlib import Path

from savant import RUNS, ReviewError, digest, validate


def replay(folder):
    record = json.loads((folder / "run.json").read_text())
    if (
        not isinstance(record, dict)
        or record.get("status") != "complete"
        or record.get("terminated") is not True
    ):
        raise ReviewError("No completed stream in this run.")
    raw = (folder / "answer.json").read_bytes()
    if digest(raw) != record.get("answer_sha256"):
        raise ReviewError("Saved answer does not match the recorded digest.")
    answer = validate(json.loads(raw))
    return record, answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", help="Run ID or local run directory")
    parser.add_argument(
        "--json", action="store_true", help="Output only the original JSON answer"
    )
    args = parser.parse_args()
    folder = Path(args.run).expanduser()
    if not folder.is_absolute() and len(folder.parts) == 1:
        folder = RUNS / folder
    try:
        record, answer = replay(folder)
        if not args.json:
            print(
                "Saved Savant review ·",
                record["case"],
                record["mode"],
                "·",
                record["started"],
            )
            print(
                "Duration",
                record["elapsed_seconds"],
                "seconds · usage",
                record.get("usage"),
            )
        print(json.dumps(answer, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, ReviewError) as exc:
        parser.exit(1, "Cannot replay this run: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
