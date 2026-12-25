# Recorder

Sits between an app and Sarvam. Passes every call through and saves a copy.

- **Takes in:** Calls that apps send to `http://127.0.0.1:8799/APP-NAME/...`, and events sent to `/APP-NAME/events`
- **Gives out:** Rows in `api_log`, `product_log` and `calls`
- **Commands:** `record`
- **Files:** `server.py` does the work. `command.py` is what runs when you type the command
- **Keep in mind:** The app must get exactly what Sarvam sent, even if saving fails. Never save the API key.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/recorder -t .`
