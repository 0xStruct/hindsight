# Hindsight · What changed the proposed contract?

**All six reviews recommended revision.** Both retrieval methods caught the risk that managers can earn a bonus by recording fewer violations. Full context added a different question about who would trust the monitors. The strongest short-context answer also protected the budget for reporting problems. These two cases give no evidence of a full-context scoring advantage.

## Blind scores and source checks

| Proposal | Evidence | Score / 10 | Input tokens | Seconds | Input matches | Cited PDF matches |
|---|---|---:|---:|---:|---:|---:|
| Parks | Full archive | 9 | 2,437,380 | 166.75 | 3/4 | 3/4 |
| Parks | Hybrid RAG | 9 | 31,700 | 61.89 | 4/4 | 4/4 |
| Parks | Expanded RAG | 10 | 31,792 | 68.03 | 4/4 | 4/4 |
| Connections | Full archive | 9 | 2,437,378 | 229.71 | 3/4 | 4/4 |
| Connections | Hybrid RAG | 10 | 32,119 | 64.62 | 4/4 | 4/4 |
| Connections | Expanded RAG | 10 | 32,049 | 103.47 | 4/4 | 4/4 |

Each score covers the risk, a test to distinguish explanations, evidence, replacement clause and objection to the proposed fix. Each dimension is worth two points. Both full reviews lost one evidence point. Hybrid parks lost one clause point because it left the transition to smaller grants unclear. The [grader's reasons](scores.csv) are preserved as returned, including flags resolved later in the [citation audit](citations.csv).

## Parks · Would you pay the bonus?

Suppose recorded violations fall from 40 to 20. These numbers are hypothetical. If patrol hours also halved, incidents per patrol hour stayed flat. The committee should ask for patrol coverage before rewarding the manager. That check still leaves open whether patrols avoided high-risk areas or people stopped reporting.

- **Hybrid** would withhold a bonus when surveillance falls, check GPS coverage against other records and compare reserves just above and below the maturity threshold.
- **Expanded** would protect a separate budget for reporting and complaints. It would replace an automatic grant cut at maturity with a published formula based on need and performance. Both retrieval reviews found the [Amazon evaluation, p. 6](https://documents1.worldbank.org/curated/en/362181474592585380/pdf/000146597-20140619164524.pdf#page=6), which warns that better funding for new reserves can discourage graduation. It does not establish that managers deliberately delayed graduation.
- **Full** would require evidence of sustainable financing before tapering grants. It also asks whether communities will trust independent monitors. The [Kenya Tana River review, p. 3](https://documents1.worldbank.org/curated/en/782371474561079868/pdf/000020051-20140607174002.pdf#page=3) stresses community interests. Applying that lesson to audits is an analogy. The full answer did not cite the anticipated Bhutan, Malawi flood recovery or Nepal education examples.

The demo uses two fictional scenarios. Year 1 starts with 40 incidents and complete reporting. In year 2, either 20 incidents are all reported or 40 incidents are half reported. Both yield 20 reports. Savant proposes checking patrol coverage and independent observations to distinguish these explanations.

Expanded RAG scored 10/10 on parks in the blind grading. It proposed a protected reporting and grievance budget and a published funding transition based on need and performance. Its four extra search queries drew on known precedents. The top short-context clause and its original passages are in the demo under **Compare reviews → Expanded RAG**. [Open the replay](../web/index.html).

The separate full-context follow-up revised the initial full-context clause. It cited an evaluation in which community, NGO and donor support helped sustain achievements without a dedicated long-term fund. Savant proposed checking conservation outcomes alongside financing. This historical case illustrates a possible transition criterion. [Bolivia assessment, PDF p. 23](https://documents1.worldbank.org/curated/en/270561468768286368/pdf/multi0page.pdf#page=23).

## Utility connections · Which claims qualify for payment?

- **Full** would pay only for incremental connections above a recorded baseline, cap household fees after an affordability check and offer a recoverable advance. Independent field checks would test three months of service against meter data. The [Philippines review, p. 7](https://documents1.worldbank.org/curated/en/377911474652506486/pdf/000146597-20140619155948.pdf#page=7) supports checking ability to pay. The advance is a design proposal.
- **Hybrid** would subsidize fees or offer installments. Its own objection suggests a waiver if households would otherwise borrow or sell assets. The [Nepal reconstruction review, p. 19](https://documents1.worldbank.org/curated/en/099062823114027632/pdf/P16206707810ba04709e580ef0e12895679.pdf#page=19) supplies the analogy. Reading only the short excerpt could reverse its meaning.
- **Expanded** would release some money for verified upstream readiness and keep the three-month service condition for the connection payment. The [Kenya water review, p. 22](https://documents1.worldbank.org/curated/en/844091633546386522/pdf/Kenya-Kenya-Water-and-Sanitation-OBA-Fund.pdf#page=22) identifies financing and disbursement problems with rigid conditions.

A utility that has finished the mains but connected no homes could qualify for a milestone payment under expanded retrieval. Under the full review it could receive a recoverable advance, but it would earn no connection reimbursement yet. This difference changes the contract even though the verdicts agree.

## Citation decisions

Of 24 structured quotations across 20 distinct cited reports, 22 matched the supplied evidence under the claimed ID and 23 were located in the cited PDFs. All 16 retrieval quotations passed both checks. A match establishes where a passage appears. The [audit](citations.csv) separately records observations, warnings, analogies, limitations and links to the original pages.

- **Reject one attribution.** The full parks answer credited P035923-PPAR. The conservation funding passage belongs to [C.A.P.E., P075997-ICRR, p. 9](https://documents1.worldbank.org/curated/en/444731474484897760/pdf/000020051-20140624203025.pdf#page=9). Do not use the Cape Peninsula attribution in its challenge.
- **Accept one extraction discrepancy.** The full utility answer restored spacing and an ampersand missing from the archive text. The [Djibouti report, p. 26](https://documents1.worldbank.org/curated/en/099042823143022751/pdf/P13119408635b70d9089510ba1c3d185c81.pdf#page=26) supports the quotation. The blind grader had only archive extracts. Its deduction remains in the recorded scores.
- **Check beyond the structured fields.** Hybrid parks also quotes the [Slovak review, p. 2](https://documents1.worldbank.org/curated/en/306671474908737714/pdf/000020051-20140522103832.pdf#page=2) in its objection. The words appear in both input and report. The review identifies barriers to revenue incentives. It does not rank budget laws against indicator design. This extra reference is outside the 24. Expanded parks reuses Nigeria in its objection, so count it once.

## Scope and reproducibility

One Savant 1.4 review per method and proposal, high reasoning, identical instructions and response format. The full parks review came from Phase 1. Plain hybrid searched with the proposal alone. Expanded retrieval added four hand-written queries informed by known examples. This gives search an advantage that a new proposal may lack. The archive and retrieval chunks also package evidence differently.

For each proposal a fresh Savant 1.4 session graded three shuffled, anonymous answers. Scores were saved before revealing methods. The same model generated and graded the responses. Two selected proposals and one grading pass each cannot establish a general ranking. There was no independent human grading panel.

The table shows successful requests only. Three connection errors preceded successful retries, for expanded parks (914.25 s), full connections (19.28 s) and hybrid connections (32.45 s). The provider reported 31,744 cached tokens on the successful expanded parks retry. Timings cannot establish a speed or cost ratio. See the [run ledger](runs.csv), [protocol](COMPARE.md) and [rubric](grade-prompt.txt).
