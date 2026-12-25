# Sarvam Year-End Hackathon project

A money coach for AI bills. Status: the cost tracker works; more is planned in [PLAN.md](PLAN.md).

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

`--label` says which app or task the call was for. The record, including the
start of each question, stays on your computer in `data/calls.db`.

Free tests that spend no credits: `.venv/bin/python -m unittest discover tests`

See [BUILD_NOTES.md](BUILD_NOTES.md) for how it is built and how to fix problems.

## What it does

Now: records Sarvam chat calls, shows each one's cost in rupees and finds exact
repeats.

Planned: smarter waste-finding, simple advice, a prediction of next week's cost
and reading bills from other AI services.

## Live link or demo video

To be added.
