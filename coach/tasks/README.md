# 4 Tasks

Prism matches each call to one task on the app's card.

- **Takes in:** Rows in `api_log`, and the card in `app_card`
- **Gives out:** The `task` and `task_sure` columns in `api_log`
- **Commands:** `tasks`
- **Files:** `match.py` asks Prism and saves the answers. `command.py` is what runs when you type the command
- **Keep in mind:** If Prism isn't sure enough, say "not sure". Never guess.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/tasks -t .`

## Workflow

1. Take the app's calls that have no task yet
2. Group identical requests, so each is asked about once
3. Send Prism a short summary of the call, and what the app does
4. Prism picks one option. The options are the tasks from the app card, plus "none of these". The question itself is fixed in the code
5. If Prism is less than 60% sure, the call is marked "not sure"
6. Save the task and how sure Prism was. If some calls fail, the finished ones are kept

**Status:** not confirmed by the owner yet.

## What worked

- The same fixed question works for different apps, because the options come from each app's own card
- The first test matched 6 of 6 shop calls and 2 of 2 OpenCode calls, for about ₹0.001 to ₹0.002 each

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| A second test with a different card got 5 of 6. The tasks sounded too alike | Written down as a limit. **Not fixed yet** |
| On the bigger demo shop, 2 of 14 calls were "not sure", because the card had no task for them | Nothing. Saying "not sure" is better than guessing |
| Studying an app again can change its task names | Old matches are cleared, so calls are matched again |

## To decide or confirm

1. Is 60% the right level for "sure enough"?
2. Should you be able to correct a wrong match by hand?
3. Checking can cost more than a tiny call itself. Should only a sample be checked?
