# 7 Forecast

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

## Workflow

1. Read any older daily costs you typed in with `--days`, and refuse mistakes such as a wrong date
2. Add up recorded costs for each Indian day. Today is left out, because it isn't over
3. If a day is both typed in and recorded, use the typed one. A quiet day counts as ₹0
4. Stop if there are fewer than 7 full days
5. Estimate: the total of the last 7 full days
6. Range: up and down by 6 times the usual difference between days
7. With 14 days or more, check itself: hide the last 7 days, predict them and compare
8. If waste was checked, also show the cost if all of it were fixed, as a best case
9. Save the forecast

**Status:** not confirmed by the owner yet.

## What worked

- The simplest rule did as well overall as anything else tried, on 7 kinds of pretend app
- The real week fell inside the range about 8 times in 10

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| Following the trend looked clever but did worse, because it chased random ups and downs | Not used |
| Fewer than 7 days gave poor results for apps with quiet weekends | It now needs a full week |
| For all apps together, one app's typed days hid what other apps spent | Days are now worked out app by app, with a test for it |
| For a growing app, the range was right only about 7 times in 10 | Written down as a limit. **Not fixed yet** |

## To decide or confirm

1. Is next 7 days right, or do you want a month too?
2. Should people be able to say "I expect twice as many customers"?
3. The demo uses 21 days of made-up costs. Are you happy with that, clearly labelled?
