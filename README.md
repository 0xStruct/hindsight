# Hindsight

**A park reports 40 violations one year and 20 the next. Would you pay the manager a bonus?**

Hindsight helps public funding teams test a proposed rule against past World Bank evaluations. Savant finds risks and drafts a revision. Snap checks what evidence is available for a human decision.

**[Open the keyless replay](https://0xstruct.github.io/hindsight/)** · [Read the evaluation](entry/RESULTS.md) · [Run it locally](entry/DEMO.md)

[![Hindsight replay showing both case buttons, a fictional park’s decline from 40 to 20 reported violations, and the committee vote](docs/replay.png)](https://0xstruct.github.io/hindsight/)

*The figures and proposals in the demo are fictional. The replay shows saved model responses and links to real evaluation reports.*

## A one-minute walkthrough

1. **Pick a case and vote.** In [Protected areas](https://0xstruct.github.io/hindsight/), decide whether to pay a bonus when reports drop. In [Utility connections](https://0xstruct.github.io/hindsight/?case=connections), decide whether payment should wait until a utility verifies three months of service.
2. **Inspect the evidence and read the rewrite.** In **Sources**, open the cited evaluations. Then open **Revised clause** to see how Savant would change the rule and where its own proposal could still fail.
3. **Check what the committee can do next.** Open **Snap evidence check** in either case. Switch between the incomplete and verified packets to see when Snap asks for records and when it refers the evidence to the committee.

## What both cases produce

Select a screenshot to open that panel in the keyless replay.

### Protected areas

**Savant’s revised clause.** The rewrite considers verified trends and patrol coverage before rewarding a manager. Savant’s self-critique and the source audit appear below it.

[![Protected areas case showing the original park bonus rule, Savant’s revised clause, and the source audit](docs/savant-review.png)](https://0xstruct.github.io/hindsight/?case=parks&view=clause#review)

**Snap’s evidence check.** With only the reported totals, Snap asks for independent records.

[![Protected areas case showing the checklist and Snap’s decision to request independent records](docs/snap-evidence-check.png)](https://0xstruct.github.io/hindsight/?case=parks&view=snap&packet=counts_only#review)

### Utility connections

**Savant’s revised clause.** The rewrite proposes a recoverable advance, a household fee cap and an independent check of three months of service before reimbursement.

[![Utility connections case showing Savant’s revised payment rule and self-critique](docs/utility-review.png)](https://0xstruct.github.io/hindsight/?case=connections&view=clause#review)

**Snap’s evidence check.** With a connection baseline, verified service records and household receipts, Snap refers the claim to the committee for human review.

[![Utility connections case showing the verified service and fees packet and Snap’s decision to refer it to the committee](docs/utility-snap-evidence-check.png)](https://0xstruct.github.io/hindsight/?case=connections&view=snap&packet=records_available#review)

## How Savant and Snap work together

| Step | What happens |
| --- | --- |
| Savant 1.4 reviews the proposal | One SubQ API request sends the proposal and all 7,748 screened World Bank evaluation lessons. The parks request used 2,437,380 input tokens. Savant identifies risks, proposes a test and drafts a replacement clause with citations. |
| The source audit verifies the references | We match review IDs and excerpts against the archive, then check the original PDFs. The replay shows the source pages and flags citation errors. [Citation audit](entry/citations.csv). |
| Snap 1.3 checks the evidence packet | Snap receives the revised rule, an evidence checklist and the available observations. It recommends a next step. The committee decides whether to approve the proposal. [Recorded decisions](web/snap-replays.js). |

In the parks review, Savant used a road-contract evaluation from Nicaragua to question whether the rule could be enforced and a Kenyan reserve evaluation to ask whether communities would trust the monitoring. Those precedents help explain why the proposed bonus needs more than a falling count. The revised clause requires independently verified trends and accounts for patrol coverage. [Parks review and sources](entry/RESULTS.md#parks--would-you-pay-the-bonus).

## What the evaluation found

Savant completed six reviews with the same instructions. A separate Savant session scored them blindly on risk, the proposed test, evidence, the revised clause and the challenge to that clause. Each score is out of 10.

| Case | Full archive | Hybrid retrieval | Expanded retrieval |
| --- | ---: | ---: | ---: |
| Protected areas | 9 | 9 | 10 |
| Utility connections | 9 | 10 | 10 |

Expanded retrieval scored 10/10 in both cases, tying hybrid retrieval on utilities. Its extra searches used known examples to help find relevant passages. The full-archive parks review surfaced the separate question about community trust. The comparison covers two selected cases and one grading pass per case. [Scores, usage and source checks](entry/RESULTS.md) · [Comparison protocol](entry/COMPARE.md).

## Potential use cases

| Team | Question Hindsight could help test |
| --- | --- |
| Government grant teams | Could a performance bonus reward lower reporting? What independent records would distinguish better outcomes from fewer reports? |
| Utilities and regulators | Could payment timing or upfront fees exclude households the subsidy is meant to reach? |
| Procurement and oversight teams | Does an agency have the staff and records to verify the contract before releasing funds? |
| Development teams and World Bank program designers | Which earlier projects exposed similar risks, and what evidence should a disbursement rule require? |

These are places to investigate with historical evidence. The committee remains responsible for the decision.

## Run or reproduce

- **Offline** · Open [web/index.html](web/index.html) locally. It includes the same saved responses as the hosted replay.
- **Live** · Follow the [local setup](entry/DEMO.md) to make Savant and Snap requests from the server. The [CLI instructions](entry/RUN.md) cover rebuilding and screening the archive.
- **Evaluation** · Read the [casebook](CASEBOOK.md), [comparison protocol](entry/COMPARE.md) and [release notes](entry/RELEASE.md). The [implementation plan](entry/IMPLEMENTATION.md) records the verification work.

<details>
<summary>Rebuild the retrieval benchmark</summary>

Run from the repository root in a Python 3.12 environment with curl available.

```sh
python3 -m pip install -r requirements.txt
python3 get_model.py
python3 build_pack.py
python3 embed.py
python3 score.py
python3 robust.py
```

The archive download is checksum verified. The builder applies the supplied corrections, normalizes whitespace and groups identical lessons while retaining project references. It reconstructs `lessons.txt` with 7,748 unique texts from 8,569 rows, measuring 2,454,144 tokens with the `cl100k_base` tokenizer.

The index uses 17,048 overlapping 150-word windows with headers. Hybrid retrieval combines BM25 and [quantized BGE-small-en-v1.5](https://huggingface.co/Xenova/bge-small-en-v1.5) with reciprocal ranking. Expanded retrieval interleaves the proposal query with four answer-informed searches. [Retrieval ranks](results.csv) and [robustness results](robustness.csv) measure whether the reference passage was found. [Inputs](tests.json) · [Query variants](variants.json) · [Source PDFs](sources.json).

</details>

## Source and license

Project code is available under the [MIT License](LICENSE).

The evidence is from the Independent Evaluation Group, World Bank Group (2025), March 12, 2025 snapshot. We applied supplied corrections and normalized, grouped and annotated the material. [World Bank Project Lessons](https://ieg.worldbankgroup.org/page/ieg-data-world-bank-project-lessons) · [Reproducibility package](https://reproducibility.worldbank.org/catalog/546/study-description) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
