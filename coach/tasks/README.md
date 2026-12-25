# Tasks

Prism matches each call to one task on the app's card.

- **Takes in:** Rows in `api_log`, and the card in `app_card`
- **Gives out:** The `task` and `task_sure` columns in `api_log`
- **Commands:** `tasks`
- **Files:** `match.py` asks Prism and saves the answers. `command.py` is what runs when you type the command
- **Keep in mind:** If Prism isn't sure enough, say "not sure". Never guess.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/tasks -t .`
