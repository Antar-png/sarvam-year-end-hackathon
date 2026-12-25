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
| `coach/` | The engine, split into parts. [PARTS.md](PARTS.md) explains each one |
| `coach/__main__.py` | The front door: starts the part a command needs |
| `coach/test_parts.py` | Checks that the parts stay separate |
| `PARTS.md` | What each part does and how to work on one alone |
| `LIMITS.md` | What doesn't work yet and how we could fix it |
| `DATA.md` | Explains the JSON file to whoever builds the web page |
| `demo/` | Demo data: `data.json` for the web page, `calls.db` for trying the engine, `shop_app.py` made them. `past_days_made_up.csv` has made-up daily costs for the forecast |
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

## Working rules

- Build only what the owner has agreed to, one step at a time. Explain simply.
- Normal code does all the sums. AI only labels and explains.
- Never commit to `main`. Check for secrets before each commit. Never fake commits or dates.
- Never print or save the Sarvam key. Keep real test calls tiny, and always set model names.
- Never submit forms, publish posts or sign up for anything for the owner.
- Commit as `Antar-png` with the GitHub no-reply email.

## The two logs

- **API log:** the recorder sees every call that passes through it, so its columns
  are the same for all apps: time, app, model, full request, full reply, tokens,
  speed, cost and errors.
- **Product log:** every product is different. We pull out a few common fields when
  they exist (time, kind, session, link, summary) and always keep the whole event.
- **Three ways in** for product logs: a reader in `coach/collector/readers/`, any log file, or
  events the app sends to `/APP-NAME/events`.
- **How they join:** a session ID and tool IDs appear on both sides. The recorder
  only accepts apps on the same computer, and never saves the API key it passes on.

## How 105B studies an app

1. Code picks up to 6 different calls and 12 log events, shortens them and hides
   likely passwords and keys.
2. `sarvam-105b` writes an **app card** (type, about, tasks, what it isn't sure of) and
   **log rules** (which field means time, action, session, link and result).
3. It can only choose field names that exist in the log. Code then tries each rule on
   the saved events and drops any that don't make sense.
4. Saved events are read again with the new rules. New events use them too, with no AI.
5. The card stays marked as an AI guess until the user confirms it.

A blank answer, or one that only repeats the app's name, is retried once. The study's
own cost is recorded under `money-coach`.

## How Prism matches calls to tasks

`sarvam-prism` sees a short summary of a call and the app's task list, and picks one.
If it is less than 60% sure, the call is marked "not sure". Identical requests are
asked about once. Costs per task are then added up by normal code.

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
- 25 Dec 2026: built app cards and log rules. Tested on OpenCode and a small demo shop chatbot with an unhelpful name and odd log fields.
- 25 Dec 2026: the recorder now marks calls that hit the length limit, including paid calls that gave no answer.
- 25 Dec 2026: Prism now matches calls to tasks, and `coach data` makes the file for the web page. On the demo shop app, 6 of 6 calls were matched correctly.
- 25 Dec 2026: split the engine into separate parts, with a test that keeps them separate. Commands and results stayed the same.
- 25 Dec 2026: built the waste finder. Each question for Prism was first tried on 10 to 26 made-up cases with known answers. The first "is it easy?" question got 3 of 16 wrong, so it was reworded. The new one got all 24 right.
- 25 Dec 2026: fixed a command's cost including other commands that ran at the same time.
- 25 Dec 2026: built the advice step. 105B was first asked to warn when a test showed worse answers, and it forgot in 4 of 4 tries. Code now adds that warning.
- 26 Dec 2026: built the forecast. Five simple methods were compared on pretend apps, and "the same as the last 7 days" was chosen.
