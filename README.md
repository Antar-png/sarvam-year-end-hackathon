# Sarvam Year-End Hackathon project

Status: starting again from scratch. The first idea is in [PLAN.md](PLAN.md).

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

See [BUILD_NOTES.md](BUILD_NOTES.md) for how it is built and how to fix problems.

## What it does

Starting again from scratch. Nothing is built yet.

## Live link or demo video

To be added.
