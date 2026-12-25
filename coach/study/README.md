# Study

105B looks at an app once and writes its app card and log rules.

- **Takes in:** Rows in `api_log` and `product_log` for one app
- **Gives out:** A row in `app_card`. Saving it re-reads the app's events with the new rules and clears its old task matches
- **Commands:** `study` and `card`
- **Files:** `study.py` picks samples, asks 105B and checks the rules. `command.py` is what runs when you type the command
- **Keep in mind:** Hide likely secrets before sending anything. Code must check every rule 105B suggests.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/study -t .`
