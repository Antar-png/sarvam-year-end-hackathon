# Archive: the first engine

**This is a saved copy. Don't build on this branch.** It was put away on 26 Dec 2026, when the
owner chose to start again from scratch.

## What it was

A money coach for AI bills, run by typing commands. It recorded an app's Sarvam calls, worked
out what the app was, found wasted money, wrote simple tips and estimated the next 7 days.

record -> collect app logs -> study the app (105B) -> match tasks (Prism) -> find waste (Prism)
-> tips (105B) -> forecast -> one data file for a web page

## What worked

- Recording real Sarvam calls, including from OpenCode and the Python SDK
- 105B working out what an unknown app does
- Turning thinking off for easy requests: 3 test calls went from 0.056 to 0.004 rupees

## Known mistakes

- An answer that got worse with thinking off was still counted as waste, so the 64% waste
  result on the demo shop is too high
- Repeats were checked against the second answer, not the first one that would be reused
- Waste, tips and the forecast were tested only on demo shops and made-up data

More detail: `PARTS.md` (map), the `README.md` in each `coach/` folder (steps, what failed),
and `LIMITS.md`.

## Looking at it or taking something back

    git show origin/archive-first-engine:PARTS.md
    git checkout origin/archive-first-engine -- coach/recorder

The second line copies one folder into the branch you are on. Copied parts also need `coach/shared`.
