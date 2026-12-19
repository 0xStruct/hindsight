# Hindsight · Interactive review

## Replay without a key

The [public replay](https://0xstruct.github.io/hindsight/) runs from GitHub Pages. Both cases and **How reviews are made** are visible in the hero. The hosted and offline copies use the same saved proposals, source audit and recorded Snap checks.

Open [web/index.html](../web/index.html) locally with the other files in the same folder. The entire page runs offline, including all model answers and source excerpts. Opening the original World Bank PDFs requires a connection. Alternatively, run `python3 entry/server.py` from the repository root with Python 3.12 and visit the printed loopback URL.

1. Vote on the park bonus. Compare the two hypothetical explanations for the same 20 reports.
2. Open **Sources**. Expand the rejected attribution or inspect a passage and follow its link to the original PDF.
3. Read **Revised clause** and expand **What could still go wrong?** for Savant’s self-critique. **Second review** on each full-context replay shows a fresh review of Savant’s proposed clause.
4. Use **Compare reviews** to inspect the strongest proposed changes and the recorded token counts, timings and scores. Switch to utilities using the case selector above the headline.

**Edit** lets you vote on a local draft. The fictional chart and explanatory arithmetic remain fixed for that case. The demo hides the saved assessment while a draft is active. Returning to the original replay, changing cases or reloading discards unsaved changes. Votes stay in memory.

## Review an edited proposal live

In a Python 3.12 virtual environment run the following from the project root. Set `SUBQ_API_KEY` on the server or use the existing local BlackBox configuration described in [RUN.md](RUN.md). Keep that file outside the repository.

```sh
python3 -m pip install -r entry/requirements.txt
python3 build_pack.py
python3 entry/screen.py
python3 entry/server.py --live
```

The archive builder needs curl and verifies the World Bank download. If the screened inputs are already prepared, just run the last command. Open the printed address using 127.0.0.1. **Live review** opens the editor. **Run live review** sends the submitted proposal and screened full archive to Savant 1.4. Each attempt can incur about 2.44 million input tokens plus output. Use only public proposal text. Starting the server or viewing replays makes no provider call. Live mode is for one local user.

The page shows elapsed time, rejects incomplete responses and offers manual retry. Stopping the wait or leaving the page does not cancel a provider request. Check the server before retrying. Interactive runs use `~/.local/share/hindsight/demo/`. Live citations get an archive text check only. Their original PDFs still need review.

## Check the evidence with Snap

Open **Snap evidence check** in either full-context replay. Each case has two fictional evidence packets and recorded Snap 1.3 decisions. The parks case checks patrol and community records. The utility case checks a connection baseline, three months of reliable service and evidence that fees meet the affordability cap. Summary totals trigger **Request independent records**. The complete packet triggers **Send to the committee for review**. [Recorded decisions and timing](../web/snap-replays.js).

On the local server with `--live`, edit the observations and select **Check with Snap live**. Snap receives the saved Savant clause for that case, the checklist and your observations through the Decisions API. It does not receive the full archive or the expected example results. The server uses the same SubQ key as Savant. To regenerate the demo receipts, run `python3 entry/snap.py --record --case parks` or `python3 entry/snap.py --record --case connections`. This sends two provider requests. [Check implementation](snap.py).

## Sources and validation

[The replay builder](build_demo.py) checks recorded answers against digests and joins them with the [run ledger](runs.csv), [citation audit](citations.csv) and [follow-up audit](followup.csv). It requires the original private runs. The checked-in [replay](../web/reviews.js) contains visible model responses and reviewed source notes. The comparisons summarize the responses. Historical evidence comes from the [World Bank dataset credited here](../README.md#source-and-license).

The fresh parks follow-up used the original review prompt, full screened archive and the first replacement clause prefixed by the question in the builder. The Bolivia evaluation shows how community groups, NGOs and donors sustained achievements without a dedicated fund [on PDF page 23](https://documents1.worldbank.org/curated/en/270561468768286368/pdf/multi0page.pdf#page=23). Savant proposed checking outcomes alongside financing. This is a different question from the [blind comparison](RESULTS.md).

Run `python3 -m unittest discover -s entry -v` with the CLI dependencies installed. The optional `python3 entry/browser_check.py` uses the Python Playwright package and installed Chrome. It exercises desktop and mobile paths with simulated live failures and success. Neither test suite requires a provider key.

The utility follow-up asks whether the reimbursement can stall when weak network pressure prevents three months of reliable service after the utility has spent a recoverable advance. It recommends a recovery path for service failures. The revised text leaves the three-month service requirement and affordability cap underspecified. The replay links to the checked source passages and flags the limits of its affordability inference. [Utility follow-up audit](connections-followup.csv).
