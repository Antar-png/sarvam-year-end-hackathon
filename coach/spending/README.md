# 9 Spending

Asks a recorded question, and adds up costs and exact repeats.

- **Takes in:** Rows in `calls`
- **Gives out:** Text on the screen. `ask` also adds a row to `calls`
- **Commands:** `ask` and `report`
- **Files:** `report.py` does the sums. `command.py` is what runs when you type the command
- **Keep in mind:** Sums are plain code, never AI. Unknown prices are shown, not hidden.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/spending -t .`

## Workflow

1. `ask` sends one question to 105B, shows the answer, and records the tokens and cost
2. `report` reads every recorded call
3. It adds up the total, and the cost for each app
4. It groups identical requests. The first counts as needed, and the later ones as extra
5. It shows the possible saving, and how many calls have an unknown price

**Status:** not confirmed by the owner yet.

## What worked

- The very first working part. Tested with three real calls, including one repeat

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| Repeats are only one kind of waste, so this missed the others | The waste finder was built as its own part |

## To decide or confirm

1. **It can disagree with the waste finder.** Here every repeat is extra. There, Prism first checks if the old answer is still right. Should this part stop judging repeats?
2. `ask` shows the cost of the newest call in the record. If another command runs at the same moment, that could be the wrong one. **Not fixed yet**
3. `ask` calls Sarvam directly, so it is missing from `logs`. Should it go through the recorder?
4. Do we still need this part, now that the others exist?
