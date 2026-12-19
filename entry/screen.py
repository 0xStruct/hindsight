"""Build local inference inputs, preserving original retrieval fixtures."""

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIVATE = Path.home() / ".local/share/hindsight"
INPUTS = PRIVATE / "inputs"
# Targeted minimization for the audited IEG snapshot. Keep ordinary published
# bibliographic references. This is not general-purpose de-identification.
MASK = re.compile(
    r"\b(?:(?:Mr|Ms|Mrs|Dr)\. |Professor |President )"
    + r"[A-Z][a-z]+(?: [A-Z][a-z]+)?|(?<=letter from )[A-Z][a-z]+ [A-Z][a-z]+"
)
CONTACT = re.compile(
    r"[\w.+-]+@[\w.-]+\.\w+|\b(?:date of birth|phone number|respondent name)\b",
    re.IGNORECASE,
)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def prepare():
    import tiktoken

    enc = tiktoken.get_encoding("cl100k_base")
    PRIVATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    INPUTS.mkdir(mode=0o700, exist_ok=True)
    manifest = {}
    for filename, source in json.loads((HERE / "inputs.json").read_text()).items():
        original = (HERE / filename).read_bytes()
        if digest(original) != source["sha256"]:
            raise ValueError("Source changed. Screen again before submitting.")
        text, count = MASK.subn("[name removed]", original.decode())
        if CONTACT.search(text):
            raise ValueError("Review possible contact information.")
        target = INPUTS / Path(filename).name
        target.write_bytes(text.encode())
        manifest[target.name] = {
            "sha256": digest(text.encode()),
            "masks": count,
            "cl100k_base": len(enc.encode_ordinary(text)),
            "source_sha256": source["sha256"],
        }
    (INPUTS / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for name, info in manifest.items():
        print(
            name,
            info["cl100k_base"],
            "estimated tokens,",
            info["masks"],
            "substitutions",
        )


if __name__ == "__main__":
    prepare()
