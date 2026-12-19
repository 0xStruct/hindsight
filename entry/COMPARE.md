# Hindsight • Matched evaluation

Run from the Hindsight directory with the [Phase 1 setup](RUN.md). A model review and a grading request are separate operations. Only commands explicitly marked live send evidence to Savant. The original full parks run was reused.

## Reproduce the protocol

1. Verify that all selected inputs are screened. Use one successful review per method per case. Run `python3 entry/savant.py parks MODE --live` for each missing method, substituting full, expanded or hybrid. Repeat for connections. Keep all failed attempts. The command uses a new conversation and saves only the visible answer and run metadata. If there are multiple successes, the comparison stops rather than silently picking a winner.
2. For every successful run, use [the local checker](verify.py) against the corresponding screened file. Match the correct review ID and at most 18 contiguous words, preserving case, allowing whitespace normalization. A missing match needs inspection. The supplied lessons contain extraction artifacts. Check the original report as well.
3. Run the following commands for parks and again for connections. Preparation verifies payload hashes, settings and provider model, then shuffles each set with fresh randomness. The [grading rubric](grade-prompt.txt) assigns five scores of 0–2. Each separate reviewer session receives the proposal, three anonymous answers, quotation checks and short archive extracts. It receives no run IDs, model labels, costs, input lengths, target list or retrieval queries. Reviewers have no PDF access. Scores are recorded before the local script reveals the labels.

```sh
python3 entry/phase2.py prepare parks
python3 entry/phase2.py grade-live parks
python3 entry/phase2.py reveal parks
```

4. After both reveals run `python3 entry/phase2.py export`. Run `python3 entry/check_reports.py --download` with PyMuPDF installed (tested with `python3 -m pip install pymupdf==2.3`) to fetch World Bank source documents referenced by the dataset and find candidate pages. The first run needs the official World Bank archive or a checksum-matching wb.zip, plus the private results. Without the flag, this tool only processes PDFs already in the cache, though it still needs the archive for the URL lookup. Check each match in context. PDF matching ignores punctuation, spacing and case and is only a locator. Record wrong IDs, differences in transcription, shared evaluations and overstatements separately from the numerical grades.
5. Find local records under `~/.local/share/hindsight/phase2/`. The export writes `scores.csv`. The PDF checker writes `runs.csv` and `report-matches.csv` with the original model fragments. The published `citations.csv` adds the reviewed interpretation and correction fields to those matches. The two case JSON files join the saved responses with each grader's reasons. The blind subdirectories contain the mapping, batch, hashes and usage. Keep those files outside the public repository.

## Interpretation

The expanded baseline uses four manually written queries informed by the reference cases plus the proposal. It tests how well retrieval can do when someone already knows what to search for. Plain hybrid uses the proposal alone. Both search over 17,048 overlapping chunks using BM25 and BGE. Both budget 32,000 proxy tokens for evidence. The longer archive uses intact lessons and different headers, so this is an end-to-end comparison of evidence selection and packaging. The actual provider totals include instructions.

This is one run per method on two selected cases. The same model family produced and graded the answers. Hiding the methods does not eliminate shared model biases, possible order effects or stylistic clues. The ratings are exploratory, not a human panel, a replication study or proof of superiority. The source audit is separate from the grader's assessment.
