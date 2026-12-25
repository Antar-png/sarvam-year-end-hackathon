# Collector

Brings in the log an app keeps itself.

- **Takes in:** A product with a reader (OpenCode), or any log file. Also reads `api_log` for the sessions we know, and `app_card` for hints
- **Gives out:** Rows in `product_log`
- **Commands:** `collect`
- **Files:** `readers/` has one small file per product. `command.py` is what runs when you type the command
- **Keep in mind:** Always keep the whole original event. Collecting twice must not make doubles.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/collector -t .`
