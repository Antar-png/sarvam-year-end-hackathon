# Spending

Asks a recorded question, and adds up costs and exact repeats.

- **Takes in:** Rows in `calls`
- **Gives out:** Text on the screen. `ask` also adds a row to `calls`
- **Commands:** `ask` and `report`
- **Files:** `report.py` does the sums. `command.py` is what runs when you type the command
- **Keep in mind:** Sums are plain code, never AI. Unknown prices are shown, not hidden.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/spending -t .`
