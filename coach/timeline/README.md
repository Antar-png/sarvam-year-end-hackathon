# 8 Timeline

Shows API calls and app activity together, in time order.

- **Takes in:** Rows in `api_log` and `product_log`
- **Gives out:** Text on the screen. Saves nothing
- **Commands:** `logs`
- **Files:** `show.py` puts the two logs together. `command.py` is what runs when you type the command
- **Keep in mind:** Reads only. Uses no AI.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/timeline -t .`

## Workflow

1. Read the API log and the app's own log
2. Link an event to the call that caused it, when both have the same tool ID or request ID
3. For each call show the time, app, model, cost, task, any problem and the start of the reply
4. For each event show the time, app, action and summary
5. Put everything in time order
6. `--full NUMBER` shows everything saved about one call

**Status:** not confirmed by the owner yet.

## What worked

- For a real OpenCode task, the file it wrote was linked to the exact AI call that asked for it

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| A paid call with no answer looked like a normal call | Problems are now shown on the line |
| It didn't say why a call was made | It now shows the task Prism matched |

## To decide or confirm

1. Times are in UTC here, but the forecast and daily totals use Indian days. Change this to Indian time?
2. It shows everything, so a busy app gives a very long list. Add a filter for the day, or only problems?
3. It doesn't show which calls were waste. Should it?
4. The web page shows the same thing. Is this screen version still needed?
