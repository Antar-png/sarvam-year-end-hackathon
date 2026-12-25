# Timeline

Shows API calls and app activity together, in time order.

- **Takes in:** Rows in `api_log` and `product_log`
- **Gives out:** Text on the screen. Saves nothing
- **Commands:** `logs`
- **Files:** `show.py` puts the two logs together. `command.py` is what runs when you type the command
- **Keep in mind:** Reads only. Uses no AI.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/timeline -t .`
