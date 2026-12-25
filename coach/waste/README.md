# Waste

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
