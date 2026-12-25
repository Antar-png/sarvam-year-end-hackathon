# 2 Collector

Brings in the log an app keeps itself.

- **Takes in:** A product with a reader (OpenCode), or any log file. Also reads `api_log` for the sessions we know, and `app_card` for hints
- **Gives out:** Rows in `product_log`
- **Commands:** `collect`
- **Files:** `readers/` has one small file per product. `command.py` is what runs when you type the command
- **Keep in mind:** Always keep the whole original event. Collecting twice must not make doubles.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/collector -t .`

## Workflow

1. You name a product it knows (OpenCode), or point it at any log file
2. It looks up which sessions the recorder saw for that app
3. **Known product:** its reader opens the product's log without changing it, and takes only those sessions
4. **Any other file:** each line becomes one event. Lines that aren't JSON are kept as plain text
5. It finds the time, action, session, link and summary in each event, using the app's log rules if the app was studied
6. It saves the whole original event as well. Collecting again doesn't make doubles
7. It suggests studying the app if it is new, or if its log seems to have changed

**Status:** not confirmed by the owner yet.

## What worked

- OpenCode's session and tool IDs matched the ones the recorder saw, so its activity links to the right API calls
- A made-up shop log with odd names like `wkt` and `act` could be read after 105B studied it

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| One fixed list of columns can't fit every product | Only five common fields are pulled out, all optional, and the whole event is kept |
| Reading all of OpenCode's log would bring in unrelated work | Only sessions the recorder saw are taken |

## To decide or confirm

1. OpenCode is the only product with its own reader. Which product should be next?
2. It runs only when you ask. Should it run by itself?
3. Plain text lines are kept but not understood. Is that worth fixing?
