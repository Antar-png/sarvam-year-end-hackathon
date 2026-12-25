# The parts

The engine is split into parts. Each has its own folder, its own tests and its own
note, so one can be changed without hurting the others.

| Part | What it does | Commands |
| --- | --- | --- |
| [recorder](coach/recorder/README.md) | Sits between an app and Sarvam. Passes every call through and saves a copy. | `record` |
| [collector](coach/collector/README.md) | Brings in the log an app keeps itself. | `collect` |
| [study](coach/study/README.md) | 105B looks at an app once and writes its app card and log rules. | `study` and `card` |
| [tasks](coach/tasks/README.md) | Prism matches each call to one task on the app's card. | `tasks` |
| [waste](coach/waste/README.md) | Finds calls that could have cost less, and tests a fix | `waste` |
| [advice](coach/advice/README.md) | 105B turns the waste into a few simple tips | `advice` |
| [forecast](coach/forecast/README.md) | Estimates what the next 7 days will cost | `forecast` |
| [timeline](coach/timeline/README.md) | Shows API calls and app activity together, in time order. | `logs` |
| [spending](coach/spending/README.md) | Asks a recorded question, and adds up costs and exact repeats. | `ask` and `report` |
| [page_data](coach/page_data/README.md) | Makes the one JSON file the web page reads. | `data` |
| [shared](coach/shared/README.md) | Database, prices and talking to Sarvam. Used by every part | |

```
recorder ─┐
          ├─> database ─> study ─> database ─> tasks, waste, advice, forecast ─> database ─┬─> timeline
collector ┘                                                                                ├─> spending
                                                                                           └─> page_data ─> web page
```

## Rules

1. Parts never use each other's code. One part saves to the database, another reads it.
2. Only `coach/shared/` may be used by every part.
3. A broken part must not stop the others from starting.
4. `coach/test_parts.py` checks rules 1 to 3 automatically.

## Working on one part in its own chat

Start a new chat on this repo and paste this, changing `study` to the part you want:

> Work only on the `study` part of this project. Start from the latest `build` branch and
> commit to a new branch called `part-study`. Read `PARTS.md` and `coach/study/README.md`
> first. Change files only inside `coach/study/`. If you need to change anything else,
> such as `coach/shared/`, stop and ask me. Run this part's tests while you work and all the
> tests before you commit. Use my rules in `BUILD_NOTES.md`. Then wait for me to tell you what to change.

- **One chat per part.** Two chats changing the same part will clash.
- **Only one chat at a time should change `coach/shared/`.**
- When a part is ready, ask the engine chat to bring `part-study` into `build`. It runs all
  the tests first.

A new chat has no recorded data. For free demo data, run this in the project folder. It
replaces whatever is recorded there, so only do it in a new chat:

```bash
mkdir -p data && cp demo/calls.db data/calls.db
```

## Adding a new part

1. Make a folder in `coach/` with `__init__.py`, `command.py`, `README.md` and a test file.
2. Add its command to the list in `coach/__main__.py`.
3. Run all the tests.
