# Build notes

What exists in this project, how it was made and how to fix it. Update this
file whenever something is added or changed.

## What each file does

| File | Purpose |
| --- | --- |
| `setup.sh` | Builds or repairs the Python environment. Never changes an existing `.env` |
| `requirements.txt` | Exact package versions, so an update can't break the project unexpectedly |
| `.env` | Your private Sarvam key. Stays on your computer |
| `.env.example` | Blank template for `.env`, safe to share |
| `.gitignore` | Tells Git to skip `.env`, `.venv` and `output` |
| `checks/common.py` | Loads the key and shows errors without printing the key |
| `checks/check_chat.py` | Asks `sarvam-105b` one question |
| `checks/check_speech.py` | Says a Marathi sentence with `bulbul:v4-flash`, saves `output/marathi.wav` |
| `checks/check_transcribe.py` | Turns that audio back into text with `saaras:v4` |
| `coach/prices.py` | Sarvam's chat prices and the cost sum |
| `coach/tracker.py` | Sends a chat request and records its cost |
| `coach/ledger.py` | Saves the record in `data/calls.db` |
| `coach/report.py` | Adds up costs and finds repeats |
| `coach/recorder.py` | Sits between an app and Sarvam, passes calls through and saves them |
| `coach/logs.py` | Saves the API log and the product log in `data/calls.db` |
| `coach/readers/` | One small file per product that reads that product's own log |
| `coach/timeline.py` | Shows both logs together, in time order |
| `coach/__main__.py` | The commands: `ask`, `report`, `record`, `collect`, `logs` |
| `tests/test_coach.py` | Free tests with a pretend Sarvam client |
| `tests/test_recorder.py` | Free tests for the recorder with a pretend Sarvam |
| `LIMITS.md` | What doesn't work yet and how we could fix it |
| `PLAN.md` | The idea and build order |
| `HACKATHON.md` | Rules, points, prices and daily checklist |
| `README.md` | Setup steps for other people |

`.venv` (Python packages) and `output` (test audio) can be rebuilt, so they are
not uploaded to GitHub.

## Choices made

- **Python 3.13** when available, otherwise the computer's `python3`.
- **Model names are always written in the code**, because Sarvam's defaults can change.
- **Marathi voice:** `ishita_mr_conversational`, from the voice list in the `sarvamai` package.
- **Chat uses `completions_v2`**, which Sarvam's docs recommend for new projects.

- **A repeat** is a call with exactly the same model, messages and settings as an
  earlier one. The first is counted as needed, the later ones as extra.
- **Costs** come from the token counts Sarvam returns, before GST. If a price is
  unknown, the report says so instead of guessing.
- **What doesn't work yet** is listed in `LIMITS.md`.

## The two logs

- **API log:** the recorder sees every call that passes through it, so its columns
  are the same for all apps: time, app, model, full request, full reply, tokens,
  speed, cost and errors.
- **Product log:** every product is different. We pull out a few common fields when
  they exist (time, kind, session, link, summary) and always keep the whole event.
- **Three ways in** for product logs: a reader in `coach/readers/`, any log file, or
  events the app sends to `/APP-NAME/events`.
- **How they join:** a session ID and tool IDs appear on both sides. The recorder
  only accepts apps on the same computer, and never saves the API key it passes on.

## If something breaks

| Problem | Fix |
| --- | --- |
| Packages missing, or the folder was moved or renamed | Run `./setup.sh` |
| HTTP 403, `invalid_api_key_error` | The key in `.env` is wrong. The line must be `SARVAM_API_KEY=` followed by only the key. If it still fails, copy the key again from https://indus.sarvam.ai/key-management |
| HTTP 402 | Credits have run out |
| HTTP 429 | Too many requests. Wait a minute and try again |
| Key was shared or uploaded by mistake | Delete it on the Sarvam key page at once and make a new one |

## Running in the cloud

The Sarvam key is saved as a network secret for `api.sarvam.ai` in the
cloud environment, sent as the `api-subscription-key` header. The code never sees
it, so give it a placeholder:

```
./setup.sh
SARVAM_API_KEY=proxy-injected .venv/bin/python checks/check_chat.py
```

## Updating packages

Only do this for a reason, and not just before submitting. Change the version in
`requirements.txt`, run `./setup.sh`, then run the three checks.

## History

- 25 Dec 2026: created the project, environment, notes and three product checks.
- 25 Dec 2026: all three checks passed. The Marathi sentence came back word for word.
- 25 Dec 2026: chose the Save More Money track and wrote the plan.
- 25 Dec 2026: moved to the cloud. All three checks passed there too.
- 25 Dec 2026: built the cost tracker, repeat finder and report. Tested with three real calls.
- 25 Dec 2026: built the recorder, both logs and the OpenCode reader. Tested with a real OpenCode task and the Sarvam Python SDK.
