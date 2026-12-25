# Forecast

Estimates what the next 7 days will cost. Plain sums, no AI, so it is free to run.

- **Takes in:** Rows in `api_log`, daily totals the user typed in, and the findings in `waste`
- **Gives out:** One row in `forecast`, and typed days in `typed_days`
- **Commands:** `forecast APP`, or `forecast` for all apps together. `--days FILE` adds older days
- **Files:** `predict.py` does the sums. `command.py` is what runs when you type the command

| Number | How it is worked out |
| --- | --- |
| Estimate | The total of the last 7 full days |
| Range | The estimate, plus and minus 6 times the usual difference between days (the standard deviation of the last 14 days) |
| Check | Hide the last 7 days, predict them from the week before, and compare with the real cost. Needs 14 days |
| If all waste were fixed | The estimate, minus the share of spending found to be waste. A best case |

**Why something this simple?** Five methods were tried on 7 kinds of pretend app: steady, busy
on weekdays, growing, shrinking, with quiet days, with sudden spikes, and growing with quiet
weekends. Following the trend was worse. The real cost was inside the range about 8 times in 10,
but only 7 in 10 for a growing app.

**Keep in mind:**
- It needs 7 full days. Today isn't over, so it is never counted.
- A day with no calls counts as ₹0.
- It can't know about plans, such as a sale or a new feature.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/forecast -t .`
