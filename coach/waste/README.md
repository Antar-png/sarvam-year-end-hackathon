# 5 Waste finder

Finds calls where an equally good result would have cost less, and tests one fix for real.

- **Takes in:** Rows in `api_log`
- **Gives out:** Rows in `waste` (findings), `waste_run` (what was checked, and the test
  result) and `waste_check` (what Prism said, so it is never paid for twice)
- **Commands:** `waste`, and `waste --prove` to send up to 3 requests again with thinking off
- **Files:** `find.py` finds waste, `prove.py` tests the fix. `command.py` is what runs when
  you type the command. The names of each kind are in `coach/shared/waste_kinds.py`

| Kind | Who decides | How the saving is worked out |
| --- | --- | --- |
| Paid for no answer | Code | The whole cost |
| Repeat | Code finds it. Prism says if a saved answer would still be right | The whole cost |
| Wrong tool | Prism | The cost, minus what Prism would have cost |
| Too much thinking | Prism says if the request was easy | The price of the thinking tokens |
| Too long | Prism says how much of the answer was needed | Half or three quarters of the answer's price |

**Keep in mind:**
- If Prism isn't sure enough (70%, or 90% for repeats), the call counts as needed.
- No rupee is counted twice. A repeat isn't also counted as too much thinking.
- Calls under ₹0.002 aren't checked, because checking would cost more than it could save.
- Calls from coding tools are only checked for repeats and missing answers.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/waste -t .`

## Workflow

1. Take the app's successful calls. Code marks exact repeats and paid calls with no answer
2. Skip calls that cost less than ₹0.002. For calls that use tools, check only repeats and missing answers
3. For a repeat, Prism says if the first answer would still be right. It must be at least 90% sure
4. For other calls, Prism answers three questions at once: how much thinking did it need, how much of the reply was needed, and was it only picking from fixed answers?
5. Prism must be at least 70% sure, or the call counts as needed
6. Code works out each saving. No rupee is counted twice
7. Findings are saved, and so are Prism's answers, so nothing is paid for twice
8. With `--prove`, up to 3 easy requests are sent again with thinking off. Prism compares old and new without knowing which is which

**Status:** not confirmed by the owner yet.

## What worked

- On the demo shop, which wastes money on purpose, it found 64% possible waste in 14 calls
- With thinking off, the cost of 3 requests fell from ₹0.056 to ₹0.004
- The final thinking question got 24 of 24 made-up cases right

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| The first "is it easy?" question got 3 of 16 wrong | It was reworded to ask what kind of thinking is needed |
| At 70% sure, a table booking and tomorrow's weather passed as safe to reuse | Repeats now need 90% |
| With thinking off, only 2 of 3 answers were as good. In an earlier run it was 3 of 3 | The result is always shown, and tips carry a warning |
| A command's cost included other commands running at the same time | Each command now counts only its own calls |
| Prism is strict when comparing: it marked "9 pm" as worse than "We close at 9 pm every day" | Nothing. A strict judge is safer than an easy one |

## To decide or confirm

1. You chose the main rule: waste means an equally good result for less money, and if unsure it is needed. Are 70% and 90% right?
2. "Mera order abhi tak nahi aaya" from two customers was called a repeat, because the reply only asked for an order number. Do you agree?
3. "Too long" assumes half or three quarters of the reply wasn't needed. Is that rough guess fine?
4. Coding agents are hardly checked. Should that come next?
