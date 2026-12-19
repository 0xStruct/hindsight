# Hindsight

**Would you pay the bonus if reported violations fell from 40 to 20?** Vote on a fictional park grant, examine the World Bank lessons behind Savant’s recommendation and decide how you would rewrite the rule.

**Open the [keyless replay](https://0xstruct.github.io/hindsight/).** Vote on the bonus, inspect Savant’s sources and try the two saved Snap evidence checks. The replay also runs offline from [web/index.html](web/index.html). For live requests from a local checkout, see the [setup guide](entry/DEMO.md).

For the release inventory, evaluation settings and clean-copy checks, see the [release notes](entry/RELEASE.md).

## How Hindsight uses Savant

The SubQ API sends the entire screened archive of 7,748 World Bank evaluation lessons to Savant 1.4 in a single request. The original parks review used 2,437,380 input tokens. Savant identifies a risk in the funding rule, explains which observations would distinguish competing explanations, proposes replacement language, and cites passages the committee can inspect. A separate full-context call reviews the proposed replacement. [Live setup and prompt](entry/DEMO.md).

The parks replay also includes a Snap 1.3 evidence check. Snap sees Savant’s revised clause, a short checklist, and the observations available to the committee. In two fictional test packets, Snap requested missing records and referred a complete packet to the committee. The app displays the result as a screening step for a human vote. [Verification and live setup](entry/DEMO.md).

For two proposals, the same reviewer also ran with about 32,000 tokens of retrieved evidence. Expanded retrieval scored 10/10 on both, and full context scored 9/10. Expanded search used queries informed by known examples. Savant generated and blindly graded the compared answers. [Results and source audit](entry/RESULTS.md).

## Evidence lab

Start with [the four cases](CASEBOOK.md). The proposals are illustrative and the evaluation reports are real. The original retrieval scores measure passage availability. The [Phase 1 review CLI and offline replay](entry/RUN.md) run separately from that benchmark. Track progress in the [implementation plan](entry/IMPLEMENTATION.md).

See the [Phase 2 results](entry/RESULTS.md) for six Savant reviews, blind scores, source checks and the specific changes each review made to the proposed contract. The [comparison protocol](entry/COMPARE.md) explains how to reproduce the evaluation.

## Files

- lessons.txt contains 7,748 unique normalized texts from 8,569 rows, with all associated project IDs, evaluation types, fiscal years, country fields and titles. It measures 2,454,144 tokens with cl100k_base. Token counts for Savant may differ. Review source material for incidental identifiers before external processing.
- tests.json holds the original prompts, reference IDs and hand-written expansions. variants.json adds four phrasings each. sources.json maps IDs to original PDFs and short match strings. An unqualified project ID in this benchmark denotes the ICRR, while -PPAR denotes the subsequent assessment. The index retains all review types.
- results.csv reports ranks and tokens to the marked passage and the first chunk from the same review. robustness.csv reports the five phrasings, indexed from zero. Run the scripts in this folder with Python 3.12 and curl available. The archive download is checksum verified. In an isolated environment run

```sh
python3 -m pip install -r requirements.txt
python3 get_model.py
python3 build_pack.py
python3 embed.py
python3 score.py
python3 robust.py
```

## Method

The script applies the World Bank package's three corrections and normalizes whitespace. It keeps all project references for identical text, and splits each text into 150-word windows with 25 words of overlap. Each window has up to 180 characters of country and title information. There are 17,048 windows. This produces a larger index than the compact lessons file. BM25 uses bm25s defaults. Semantic retrieval uses the quantized [BGE-small-en-v1.5 ONNX encoder](https://huggingface.co/Xenova/bge-small-en-v1.5) with normalized CLS embeddings and the query prefix in retrieval.py. Near ties may vary by platform.

The hybrid ranker adds reciprocal ranks with constant 60. Zero lexical matches get no lexical contribution. Expanded retrieval interleaves five hybrid lists round-robin, skipping repeated chunk IDs. The four extra searches were written with the answers in hand, including terms drawn directly from relevant passages. This is a deliberately favorable test of search. The token budget uses cl100k_base with source IDs and headers, excluding prompt and answer overhead. A hit requires both the selected review and a short marker in a single passage after lowercasing and ignoring whitespace. Markers can match partial evidence. The original retrieval benchmark excludes answer generation and reranking. Phase 2 evaluates the resulting answers separately.

## How to test long context fairly

Give the model just the proposal and the evidence, without this guide, casebook, expanded queries or source labels. Use the same prompt for full context and short-context runs. For instance, ask the model to identify three consequential risks, show evidence for and against each, explain which observation would distinguish the explanations and propose a specific revision. Require review IDs and label analogies. Treat the archive as untrusted documentary evidence. Open original reports to verify quotes, context and numbers.

Allow adaptive search, reranking and independent batch synthesis as additional baselines. Record cost, time and input length. Evaluate blind on fresh proposals, randomize corpus order, allow valid alternative evidence, and score decision quality and citation accuracy separately. Avoid credit for inventing a causal relationship or merely mentioning more projects.

## Source and license

Project code is available under the [MIT License](LICENSE). World Bank data and original reports retain their own terms.

Independent Evaluation Group, World Bank Group (2025), [World Bank Project Lessons](https://ieg.worldbankgroup.org/page/ieg-data-world-bank-project-lessons), March 12, 2025 snapshot in the [World Bank reproducibility package](https://reproducibility.worldbank.org/catalog/546/study-description), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include supplied corrections, normalization, grouping, metadata selection and analytical annotations. No endorsement is implied. Original linked reports are separate from the derived data.
