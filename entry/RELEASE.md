# Hindsight release

Open `web/index.html` from the extracted folder. The browser runs the vote, seven saved reviews, citation panels and comparison locally. The source links open original World Bank PDFs when online. [Demo and live setup](DEMO.md).

## Contents

| File or directory | Contents |
|---|---|
| `web/` | Standalone replay with screened model output and reviewed source notes |
| `entry/runs.csv`, `entry/scores.csv` | Request and answer digests, usage, durations and blind grades |
| `entry/citations.csv`, `entry/followup.csv` | Source locators, quotation checks and interpretations |
| `entry/savant.py`, `entry/prompt.txt` | Savant 1.4 configuration, including high reasoning, structured JSON and streaming, and the shared review prompt |
| `entry/snap.py`, `web/snap-replays.js` | Committee evidence checklist, Decisions API client and two verified Snap receipts |
| `entry/requirements.txt`, `requirements.txt` | Pinned Python dependencies for live review and for rebuilding the retrieval benchmark |
| `build_pack.py`, `replay.py`, `entry/screen.py` | Checksum-verified World Bank download, archive rebuild and input screening |

The full lesson archive is reconstructed by `python3 build_pack.py`. Run `python3 entry/screen.py` before making live requests. The published replay and ledgers contain the audited results. Original provider run directories and credentials stay local. [Run setup](RUN.md) · [Comparison protocol](COMPARE.md) · [Attribution and data license](../README.md#source-and-license).

## Verify an extracted copy

From a Python 3.12 virtual environment at the release root:

```sh
python3 -m pip install -r entry/requirements.txt
python3 -m unittest discover -s entry
python3 -m pip install playwright==1.66.1
python3 entry/browser_check.py
```

The optional browser check uses installed Google Chrome and simulates live failures and retry. [Results and limitations](RESULTS.md).
