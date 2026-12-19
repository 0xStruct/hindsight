# Hindsight • Phase 1 review and replay

Run from the Hindsight directory with Python 3.12. The existing workspace can use `../../blackbox/.venv/bin/python` in place of `python3`. For a separate environment, install the CLI dependencies with `python3 -m pip install -r entry/requirements.txt` in an activated virtual environment.

## Prepare and inspect

The full original archive stays outside Git. If `lessons.txt` is absent, first run `python3 build_pack.py` with curl available. This fetches and verifies the World Bank package.

```sh
python3 entry/screen.py
python3 entry/savant.py parks full
python3 -m unittest discover -s entry -v
```

The screener verifies [the five original digests](inputs.json), applies the same targeted substitutions to each evidence file and writes the results to `~/.local/share/hindsight/inputs/`. Its manifest records the new SHA-256 digests and estimated cl100k_base token counts. The first tokenizer use may download a public vocabulary. The original archive and retrieval fixtures stay intact. This screen addresses known incidental names and contact patterns in this snapshot. Treat the source files and outputs as private until reviewed for publication.

The CLI prints request metadata by default. The full parks request uses the [system prompt](prompt.txt), the screened evaluation archive and the [proposal](parks.txt). Only the selected proposal and selected evidence are included with the prompt. Never supply the casebook, scoring data or reference list as additional context.

## Live runs

Each command below sends one potentially billable request to Savant. Reuse an existing saved review unless a new run is necessary.

```sh
python3 entry/savant.py parks smoke --live
python3 entry/savant.py parks full --live
```

The client reads SUBQ_API_KEY from the process environment or from the sibling BlackBox project's .env file. The first three archive records serve as the smoke input. Do not grade it as a comparison. For later matched reviews the two case names are `parks` and `connections`; the evidence modes are `full`, `expanded` and `hybrid`. Always use the same prompt, model, reasoning effort and response format for a comparison.

The CLI prints the local run directory before sending. Each new run gets its own directory under `~/.local/share/hindsight/runs/`. The metadata in `run.json` includes input digests, the model settings and status. On completion it records elapsed time and provider usage when supplied. The request digest covers the JSON payload with sorted keys, excluding authorization. No provider reasoning text, raw request bodies or credentials are saved. A successful stream must end normally and include [DONE] with a valid structured answer. Failures do not automatically retry. An abrupt process kill may leave a run marked running. The replay command rejects that state.

## Offline replay

The first recorded full parks run on the original machine is `20261219T051402Z-parks-full-58c508ae`. The smoke test is `20261219T051249Z-parks-smoke-00ab331d`. Use the printed run directory or its final component. No key or network is needed.

```sh
python3 entry/review_replay.py RUN_ID
python3 entry/review_replay.py RUN_ID --json
```

Replay checks the completion state, answer digest and JSON structure. To check fragment matches for a full review, use the screened copy that matches the recorded input digest.

```sh
root="$HOME/.local/share/hindsight"
python3 entry/verify.py "$root/inputs/lessons.txt" "$root/runs/RUN_ID/answer.json"
```

A text match checks the cited fragment against its review ID. Inspect the original report to judge interpretation and country attribution. The API's token count includes framing and can differ from the local estimate.
