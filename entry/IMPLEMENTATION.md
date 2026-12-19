# Hindsight competition implementation plan

**Ship one decision a judge can revisit.** A fictional park reports 40 violations one year and 20 the next. Should the manager receive a bonus? Let a reviewer vote, inspect historical evidence, revise the rule and see what could still go wrong.

**Deadline** · 19 December 2026, 14:59 Bangkok time. Aim to finish the [entry form](https://subq.ai/contextmax) by 14:45. Times below are Bangkok targets. Provider runs continue while the interface is built. The [rules](https://subq.ai/contextmax/rules) prioritize long context in a tie.

## Model assignments

Use GPT-6.3 Astra with high reasoning for the API, experimental design and evidence audit. Use GPT-6.2 Sol with medium reasoning for bounded implementation, tests and packaging. GPT-6.1 Terra with medium reasoning is optional for a visual walkthrough. These are recommended roles, not measured rankings. If switching is inconvenient, keep Astra throughout.

Use [SubQ Savant 1.4](https://docs.subq.ai/using-the-api/models/) as the application reviewer for every scored run. Keep its settings fixed. Code handles evidence selection and text matching. A human checks meaning and signs off on public claims.

## Phase 0 · Research already complete

- [x] **0.1** Prepare 7,748 distinct lesson texts covering 7,576 projects. The full input (rebuild with [build_pack.py](../build_pack.py)) measures 2,454,144 tokens with a proxy tokenizer.
- [x] **0.2** Prepare two proposals, four short evidence selections, [input hashes](inputs.json), [prompt](prompt.txt), [text checker](verify.py) and [scorecard](scores.csv).
- [x] **0.3** Document [retrieval performance and historical examples](../CASEBOOK.md). Phase 1 uses separate screened inputs. Answer scoring belongs to Phase 2.

## Phase 1 · Get a real review running · Complete

**Implementer** · GPT-6.3 Astra, high. **Reviewer** · Savant 1.4.

- [x] **1.1** Build a CLI for one proposal and one evidence file. Reuse the BlackBox streaming pattern. Keep secrets server-side, write runs outside the public tree and never log request credentials.
- [x] **1.2** Check public inputs for incidental personal data and screen anything slated for release. If filtering changes evidence, apply it consistently, regenerate hashes and update reported counts. Test a small request for valid JSON and usage reporting.
- [x] **1.3** Start the full parks call as early as possible. Supply [parks.txt](parks.txt), the shared prompt and the full evidence in one request. Exclude reference answers, expansions and casebook. Save final response, input hash, settings, elapsed time, usage and any failure.
- [x] **1.4** Add a command to replay a saved result. A partial stream or invalid JSON must surface as an error, never a successful result.

**Phase 1 log · Bangkok time, 19 Dec 2026**

- **1.1** · [CLI](savant.py) dry run verified. It reads the BlackBox setup in place and saves private run directories outside this project.
- **1.2** · [Screening](screen.py) validated five source hashes. Seven name references masked in full evidence, reducing the estimate to 2,454,138 tokens. The four shorter selections are unchanged. Smoke test returned valid JSON in 72.63 seconds, with 1,021 input and 4,363 output tokens.
- **1.3** · Full parks call completed. Run `20261219T051402Z-parks-full-58c508ae` started at 12:14:02 and took 166.75 seconds. Savant 1.4, high reasoning, 2,437,380 provider input tokens and 5,811 output tokens. Decision **revise**. Full response, settings, usage and hashes saved in the private run folder.
- **1.4** · [Offline replay](review_replay.py) reproduced both saved answers byte for byte with third-party imports disabled. [Failure tests](test_phase1.py) reject truncated streams, invalid JSON and changed answer files.

**Exit check passed.** Both calls completed and offline playback works. All nine tests passed. See [run and replay instructions](RUN.md).

**Evidence warning** · Three of four fragments matched the cited reviews. The long-term biodiversity funding fragment attributed to P035923-PPAR appears under P075997-ICRR in the supplied archive. Keep the original model output and count the attribution error. The Nicaragua lesson is shared across two project IDs. The answer raised underreporting but did not cite the planned Bhutan, flood recovery in Malawi or Nepal education cases. No comparison advantage is established yet.

## Phase 2 · Compare evidence fairly · Complete

**Implementer** · GPT-6.3 Astra, high. **Reviewer** · The same Savant 1.4 configuration.

- [x] **2.1** Run [expanded retrieval](parks-expanded.txt) first, followed by [plain hybrid](parks-hybrid.txt) if time permits. Start a fresh session per run. Hold instructions, question, reasoning setting and response budget constant. Disclose that expanded search used prior knowledge of the examples.
- [x] **2.2** Check each response with `python3 verify.py EVIDENCE_FILE ANSWER_FILE` from this directory. Verify highlighted findings in the original PDFs. Distinguish a documented observation, a warning and an analogy. Reject fabricated citations.
- [x] **2.3** Shuffle answers and hide method names. Have a reviewer score risk, distinguishing test, historical support, clause and challenge from 0–2 each. Record unsupported claims and credit valid alternative sources. Reveal labels after grading.
- [x] **2.4** Identify one specific way the evidence changed the proposed decision. If services are stable, repeat on [utilities](connections.txt) as a control with strong retrieval coverage.

**Phase 2 log**

- **2.1** · Verified the hashes, settings and usage for all six successful reviews. The first parks expansion ended without a complete stream. It is excluded from scoring. The completed parks retry reports 31,744 cached input tokens out of 31,792. Plain hybrid used 31,700 and the full review used 2,437,380. Expanded retrieval interleaves four hand-written follow-ups informed by the expected precedents with the proposal query. This favors retrieval.
- **2.2** · All 12 utility quotations were located in the original reports. Eleven were verbatim matches to the supplied evidence. The Djibouti quotation restores spacing and ampersands lost in extraction. In parks, 11 of 12 matched the supplied text and report. The original South African project P075997-ICRR, PDF page 9, contains the quotation misattributed to P035923-PPAR. The additional Slovak reference in the hybrid challenge was separately checked on page 2 and is excluded from the 24 structured citations.
- **2.3** · [Blind grading](phase2.py) completed in two fresh Savant sessions using the [fixed rubric](grade-prompt.txt). Locked [scores](scores.csv) in full / hybrid / expanded order were 9 / 9 / 10 for parks and 9 / 10 / 10 for utilities. The grader used archive snippets. Its utility deduction remains recorded despite later PDF confirmation.
- **2.4** · [Compared all six reviews](RESULTS.md). Each recommended revision. Both retrieval reviews found the Amazon graduation warning. Expanded would preserve a reporting budget. Full would require sustainable financing before cutting grants and questioned trust in monitors. In the utility control, expanded pays for upstream milestones while full requires incremental connections for reimbursement and offers a recoverable advance. See [run metadata](runs.csv) and the [source audit](citations.csv).

**Exit check passed.** Three reviews per proposal, all audited. All 12 offline tests passed. Both scoring sessions replayed with matching hashes. The parks full review tied plain hybrid and trailed answer-informed retrieval by one point. Phase 3 should show what changes the vote and how the safeguards differ. These runs do not demonstrate a long-context advantage.

## Phase 3 · Build the judge experience · Complete

**Implementer** · GPT-6.2 Sol, medium. Use the interface contract in [prompt.txt](prompt.txt).

- [x] **3.1** Create one page with an editable example, a hypothetical 40-to-20 chart, and a vote. Show how falling reporting and falling incident rates can produce the same graph.
- [x] **3.2** Render the model's decision, alternative explanation and proposed test. Link each verified finding to its passage, project ID and report page. Keep illustrative arithmetic separate from historical evidence.
- [x] **3.3** Show original and revised clauses side by side. Let users reveal Savant's objection to its own revision. Label it as part of the same response. Add a fresh second review only if time permits.
- [x] **3.4** Connect the live review and clearly labeled offline replay. Add a comparison drawer with the strongest finding from each run, actual token usage and duration. Allow loading, retry and failure states.

**Phase 3 log**

- **3.1** · The [single-page demo](../web/index.html) opens on a fictional reserve. Voting reveals two sets of numbers that produce 20 reports. The case selector also opens the utility proposal. Edited drafts can be voted on locally and stay separate from recorded answers.
- **3.2** · Six saved assessments include the decision, alternative and test. The source panels show the model's passages and the audit notes, including the incorrect South African ID and the extraction discrepancy. Original reports open at the checked PDF pages.
- **3.3** · The revised clause includes a self-critique from the same response. A fresh full-context session separately reviewed the parks revision in 134.13 seconds with 2,437,427 input and 7,275 output tokens. All [four additional passages](followup.csv) matched the screened archive and the original reports. This follow-up is unscored.
- **3.4** · [Local server](server.py) supports explicit live requests and keeps generated results outside the scored cohort. The comparison drawer shows verified counts, scores, input and output tokens, elapsed time and method caveats. The [walkthrough](browser_check.py) exercises saved answers, draft isolation, failures and retry.

**Exit check passed.** Automated Chrome sessions completed the vote, source, clause, objection and comparison path without a key on desktop and mobile. The browser retry used a simulated response. A timed human walkthrough remains useful before recording. See [demo instructions](DEMO.md).

## Phase 4 · Verify and package · Complete

**Implementer** · GPT-6.3 Astra, high, for claims and data checks. GPT-6.1 Terra, medium, for optional visual QA.

- [x] **4.1** Test a clean checkout and the keyless demo. Check a missing key, interrupted request, malformed response and invalid source ID. Check narrow screens, keyboard access and recording readability.
- [x] **4.2** Compare every headline and chart with the saved responses. Clearly identify fictional figures. Include the best short-context answer and any limitations.
- [x] **4.3** Prepare a public release folder containing code, sanitized results, dependency pins, setup steps, model configuration and attribution. Prefer a rebuild script for raw evidence. Check that no credentials, private logs or unrelated projects are included.

**Phase 4 log**

- **4.1** · Fresh clone on Python 3.12. All 17 unit tests passed, including invalid source IDs and broken streams. Chrome passed keyless replay, a keyboard-only voting and review path, draft editing, and simulated missing-key, interrupted and malformed responses with retry. Checked 320-pixel layout and inspected 720p screenshots of the main demo steps. The browser now rejects malformed citation entries before applying a live response.

- **4.2** · Rebuilt the replay byte for byte from seven saved responses and cross-checked the chart, headline, comparison summaries, clauses, grades, usage and PDF locators. Labeled both scenarios as fictional in the headline copy and chart. The comparison shows the 10/10 expanded-RAG parks answer and discloses its answer-informed queries and same-model grader. The Bolivia follow-up now displays only its own citations and source notes. See the [results](RESULTS.md).

- **4.3** · Prepared `dist/hindsight/` and `entry-kit.zip` from the release commit. The archive includes the replay, source audits, run ledger, setup, model settings, pinned dependencies and World Bank attribution. A fresh checkout rebuilt 7,748 lessons, matched the screened input manifest and reproduced both retrieval benchmark CSVs byte for byte. Checked the package contents for credentials, private run files and unrelated projects. The extracted copy passed all 17 tests, Chrome walkthroughs and a browser-offline vote, citation and comparison check. See the [release notes](RELEASE.md).

**Exit check passed.** Replay works offline and the highlighted findings trace back to the saved reviews and source audits.

## Phase 5 · Record and submit · 14:00–14:45

**Implementer** · GPT-6.2 Sol, medium, for README and copy. The entrant handles final publishing and confirmations.

- [ ] **5.1** By 14:15, capture a 60-second clip. Spend 8 seconds on the vote, 15 on one surprising precedent, 12 on alternate explanations, 15 on the revised clause and 10 on the comparison. Capture screenshots as backup.
- [ ] **5.2** By 14:25, publish the public code repository with a README explaining Savant's core role. Verify the link signed out and keep the repo public through winner announcement.
- [ ] **5.3** Post from a public X account with repository link, video or screenshots, @subquadratic, #BuiltWithSavant and #contest. Verify that the media and link open.
- [ ] **5.4** Complete the [official form](https://subq.ai/contextmax) with the post and repository links, entrant details and required attestations. Save confirmation. Aim for 14:45, leaving 14 minutes.

**Exit check** · Public repo, public X post and submitted form all confirmed.

## If time slips

- **13:00** · If full inference is failing, diagnose request size, response streaming or quota. If necessary, use a smaller reproducible cross-sector subset retaining all records from selected sectors, compare the same underlying collection, and disclose the reduced scope. Never handpick just the expected passages.
- **13:30** · Drop the utility case, extra comparison and follow-up inference before cutting source checks. Keep the parks review and the expanded baseline.
- **14:00** · Freeze features. Use screenshots if recording fails. No entry claim without working core Savant use.
