# Hindsight • competition sprint

**The question for judges** — Would you approve a performance bonus when recorded violations fall by half? Begin with a decision, then let the audience change its mind.

## First hour

1. Check API availability and try one small structured response. Keep the key server-side. Review data for incidental personal information before external processing. The public repository can rebuild the corpus from the credited World Bank source.
2. Start the full parks run early. Reuse the local BlackBox streaming client pattern and allow enough time for a retry. Save submitted input hash, model, settings, elapsed time, usage, final response and failed attempts. Keep originals private until screened.
3. Run the identical Savant model with the same prompt and output limit on the expanded parks selection. Add the plain hybrid selection if time allows. Give each run a fresh conversation. Keep the questions and instructions identical and change only the evidence. Use the same tests for the connections proposal if time allows.
4. For a run, use prompt.txt as the system instruction and supply the contents of parks.txt or connections.txt plus one evidence file in the user message. The large evidence file is ../lessons.txt. A short file is named for its case and method. Never pass the casebook, test answers, scoring sheet, or expansion queries to the reviewer. Token counts in inputs.json exclude the proposal, instructions and answer and use a proxy tokenizer.
5. Run python3 verify.py EVIDENCE_FILE ANSWER_FILE on the saved answer JSON. Check every highlighted claim in the original report. A text match cannot establish the claim or resolve shared evaluations.

## Score before selecting clips

Hide method names and shuffle responses. Use scores.csv. Each dimension earns 0 for absent or wrong, 1 for plausible but incomplete, 2 for specific and substantiated. Score the relevance of the main risk, the test distinguishing competing explanations, the accuracy and independence of evidence, the usability of the replacement clause, and the challenge to that clause. List unsupported claims separately. Accept valid sources outside the reference set. Do not present a fabricated citation in a highlight. Record failures and ties. If the full response adds no decision-relevant evidence, narrow the claim or change the demo.

## Second hour

Build a single page with one editable proposal, a decision, the original and revised clauses, and source links with the relevant passages visible. Add a way to inspect the challenge to the fix. Allow a live review, plus an explicitly labeled replay from saved answers. Show the actual model output in the comparison. A static replay should work without keys. Skip account creation, maps and extra datasets.

## Final hour

Record a 60-second demo. From 0–8 seconds ask the vote question using the fictional 40-to-20 example. From 8–25 show a verified unexpected precedent discovered by Savant. From 25–40 reveal why the same graph fits two opposite interpretations. From 40–50 show the contract edit and its remaining risk. From 50–60 show what each run found and the measured token counts. Include the strongest short-context finding.

Check the public repository from a clean checkout. Explain Savant's role, how to reproduce the comparison, limitations, attribution, and how to run the replay. Remove private materials, personal data, keys and provider logs. Leave at least 30 minutes for posting and the form. See the [official rules](https://subq.ai/contextmax/rules) and [entry form](https://subq.ai/contextmax).

## X draft

Park violations fell from 40 to 20. Would you pay the bonus?

Hindsight uses Savant to review funding rules against decades of World Bank lessons. See the evidence, then vote again.

[repo link] @subquadratic #BuiltWithSavant #contest

Attach demo media. Mark the figures as hypothetical in the media. Use this only after the Savant integration works.

## Provenance

The companion research README describes the World Bank data, CC BY 4.0 attribution, and retrieval procedure. After building the index in the parent folder, run python3 entry/prepare.py there to regenerate the evidence selections. The expanded baseline uses four searches informed by known examples. Two handpicked proposals cannot establish a general advantage for long context.
