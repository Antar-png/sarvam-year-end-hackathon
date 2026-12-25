# The parts

The engine is split into parts. Each has its own folder, its own tests and its own
note, so one can be changed without hurting the others.

| Part, in workflow order | What it does | Commands |
| --- | --- | --- |
| 1 [recorder](coach/recorder/README.md) | Sits between an app and Sarvam. Passes every call through and saves a copy. | `record` |
| 2 [collector](coach/collector/README.md) | Brings in the log an app keeps itself. | `collect` |
| 3 [study](coach/study/README.md) | 105B looks at an app once and writes its app card and log rules. | `study` and `card` |
| 4 [tasks](coach/tasks/README.md) | Prism matches each call to one task on the app's card. | `tasks` |
| 5 [waste](coach/waste/README.md) | Finds calls that could have cost less, and tests a fix | `waste` |
| 6 [advice](coach/advice/README.md) | 105B turns the waste into a few simple tips | `advice` |
| 7 [forecast](coach/forecast/README.md) | Estimates what the next 7 days will cost | `forecast` |
| 8 [timeline](coach/timeline/README.md) | Shows API calls and app activity together, in time order. | `logs` |
| 9 [spending](coach/spending/README.md) | Asks a recorded question, and adds up costs and exact repeats. | `ask` and `report` |
| 10 [page_data](coach/page_data/README.md) | Makes the one JSON file the web page reads. | `data` |
| 11 [shared](coach/shared/README.md) | Database, prices and talking to Sarvam. Used by every part | |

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

Each part has its own chat, numbered like the table above, such as "1 Recorder". Each one works
on its own branch, such as `part-recorder`, and changes only its own folder. The part's
`README.md` has its workflow, what worked, what failed, and what the owner still has to decide.
When a step is confirmed or changed, that file is updated in the same commit.

- **One chat per part.** Two chats changing the same part will clash.
- **Only the "11 Shared" chat changes `coach/shared/`.** If another part needs something there, tell that chat.
- `PARTS.md`, `BUILD_NOTES.md`, `LIMITS.md` and `DATA.md` are updated by the engine chat, to avoid clashes.
- When a part is ready, ask the engine chat to bring its branch, such as `part-study`, into `build`. It runs all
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
