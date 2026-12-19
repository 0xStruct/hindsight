# Hindsight

**Would you pay a park manager a bonus after reported violations fell from 40 to 20?** The same numbers could reflect fewer incidents or fewer reports. Hindsight helps public funding teams use lessons from past projects to test a rule, rewrite it, and decide what evidence to ask for before voting.

**[Try the keyless replay](https://0xstruct.github.io/hindsight/)** · [Read the evaluation](entry/RESULTS.md) · [Set up live reviews](entry/DEMO.md)

## Try both cases

| Case | What to look for |
| --- | --- |
| [Protected areas](https://0xstruct.github.io/hindsight/) | Vote on the park bonus, then compare two explanations for the same reported decline. Open **Snap evidence check** and switch between the two evidence packets to see when Snap asks for records and when it refers the case to the committee. |
| [Utility connections](https://0xstruct.github.io/hindsight/?case=connections) | Decide whether utilities should be paid only after verified connections and three months of service. Check how advance funding and connection costs affect who can participate. |

In either case, open **Sources** to inspect the cited passages and **Revised clause** to see what Savant would change. **Compare reviews** shows the full archive alongside two retrieval baselines. The proposals are fictional. The replay shows saved model responses and links to real evaluations.

## How the reviews are made

1. **Savant reviews the rule in context.** Savant 1.4 receives the proposal and all 7,748 screened World Bank evaluation lessons in one SubQ API request. It identifies a risk, proposes an observation that could distinguish explanations, cites precedents and drafts a replacement clause. The original parks review used 2,437,380 input tokens.
2. **The source audit checks the claims.** We match review IDs and excerpts against the archive and open the original PDFs. The replay flags errors and keeps the source links visible. The full parks review drew on road-contract enforcement in Nicaragua and community interests in Kenya to ask whether a park bonus could be enforced and whether people would trust its oversight. [Citation audit](entry/citations.csv).
3. **Snap checks whether the parks evidence is ready for human review.** Snap 1.3 receives Savant’s revised clause, a checklist and the available observations. With only reported totals, it asked for independent records. With comparable patrol records and community reporting evidence, it referred the packet to the committee. [Recorded decisions](web/snap-replays.js).

## What the comparison found

Savant wrote six reviews using the same instructions. A separate Savant session graded them blindly. The table shows scores out of 10.

| Case | Full archive | Hybrid retrieval | Expanded retrieval |
| --- | ---: | ---: | ---: |
| Protected areas | 9 | 9 | 10 |
| Utility connections | 9 | 10 | 10 |

Expanded search used extra queries informed by known examples. Across these two cases, it scored above the full-context review. The full archive still surfaced a distinct oversight question about community trust in the parks case. Two selected proposals and one grading pass per case limit what we can infer. [Results, token counts and source checks](entry/RESULTS.md) · [Comparison protocol](entry/COMPARE.md).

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
