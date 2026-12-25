# Sarvam Year-End Hackathon project

A money coach for AI bills. Status: the recorder and cost tracker work; more is planned in [PLAN.md](PLAN.md).

## Setup

You need Python 3 (tested on 3.13) and a Sarvam API key from
https://indus.sarvam.ai/key-management

Run this in the project folder (macOS / Linux):

```bash
./setup.sh
```

Open `.env` in a text editor and put your key after `SARVAM_API_KEY=`.
Keep `.env` private. Git is set to ignore it.

## Check that it works

Run these in order. Each one prints `PASSED` or `FAILED`, and uses a tiny
amount of credit.

```bash
.venv/bin/python checks/check_chat.py
.venv/bin/python checks/check_speech.py
.venv/bin/python checks/check_transcribe.py
```

## Use it

Ask Sarvam 105B something. The answer and its cost are recorded:

```bash
.venv/bin/python -m coach ask "Give me one tip to save on groceries" --label shopping
```

See the spending so far:

```bash
.venv/bin/python -m coach report
```

`--label` says which app or task the call was for. The record stays on your computer in `data/calls.db`.

### Record any app that uses Sarvam

1. Start the recorder and leave it running: `.venv/bin/python -m coach record`
2. In your app, change `https://api.sarvam.ai` to `http://127.0.0.1:8799/YOUR-APP-NAME`

With the Sarvam Python SDK:

```python
from sarvamai import SarvamAI
from sarvamai.environment import SarvamAIEnvironment

RECORDER = "http://127.0.0.1:8799/my-app"
client = SarvamAI(api_subscription_key=KEY, environment=SarvamAIEnvironment(
    base=RECORDER, creative=RECORDER + "/dubbing", production="wss://api.sarvam.ai"))
```

With [OpenCode](https://docs.sarvam.ai/api/integration/opencode), in `opencode.json`:

```json
{"providers": {"sarvam": {"settings": {"baseURL": "http://127.0.0.1:8799/opencode/v2"}}}}
```

3. Add the app's own log. Use whichever fits:

```bash
.venv/bin/python -m coach collect opencode                  # a product we can read
.venv/bin/python -m coach collect path/to/app.log --app my-app   # any log file
curl http://127.0.0.1:8799/my-app/events -d '{"event": "email sent"}'   # sent by the app
```

4. Let 105B study the app once. It writes a card saying what the app is and does, and
   learns how to read its log. A small sample is sent to Sarvam for this:

```bash
.venv/bin/python -m coach study my-app
.venv/bin/python -m coach study my-app --note "It is for teachers"   # if it got something wrong
.venv/bin/python -m coach card my-app --confirm                      # if it is right
```

5. Let Prism match each call to one of the app's tasks, to see the cost of each task:
   `.venv/bin/python -m coach tasks my-app`

6. Find calls that could have cost less, and test one fix for real:

```bash
.venv/bin/python -m coach waste my-app
.venv/bin/python -m coach waste my-app --prove   # sends up to 3 requests again with thinking off
```

7. Get a few simple tips, written by 105B in your language:
   `.venv/bin/python -m coach advice my-app --language Hindi`

8. Estimate the next 7 days: `.venv/bin/python -m coach forecast my-app`. It needs 7 full days.
   If you know what older days cost, add them with `--days FILE`, one `2026-12-20,4.50` on each line.

9. See everything in time order: `.venv/bin/python -m coach logs`.
   Add `--full 1` to see all that was saved for API call 1.

Full messages and replies are saved on your computer in `data/calls.db`. Known
limits are in [LIMITS.md](LIMITS.md).

To try it without your own app, use the demo shop: see `demo/shop_app.py`.

Free tests that spend no credits: `.venv/bin/python -m unittest discover -s coach -t .`

See [PARTS.md](PARTS.md) for the parts of the engine and [BUILD_NOTES.md](BUILD_NOTES.md) for how it is built and how to fix problems.

## What it does

Now: records Sarvam calls from any app you point at it, joins them with the app's
own log, shows chat and Prism costs in rupees, finds five kinds of
waste, writes simple tips to save money in 11 languages and estimates the next 7 days.

Planned: reading bills from other AI services.

## Live link or demo video

To be added.
