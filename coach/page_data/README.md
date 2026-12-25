# 10 Page data

Makes the one JSON file the web page reads.

- **Takes in:** Everything in the database
- **Gives out:** A JSON file. Its shape is explained in `DATA.md`
- **Commands:** `data`
- **Files:** `build.py` puts the file together. `command.py` is what runs when you type the command
- **Keep in mind:** The web page depends on this shape. Don't rename or remove a field without changing `DATA.md` and telling whoever builds the page.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/page_data -t .`

## Workflow

1. Read calls, events, app cards, findings, tips and the forecast
2. Work out totals, days and costs for each app and task
3. Build one timeline with calls and events, and shorten long texts
4. Add the waste, advice and forecast sections. Each is empty until its part has been run
5. Keep our own AI costs apart from the user's
6. Write one JSON file. `--demo` marks it as demo data

**Status:** not confirmed by the owner yet.

## What worked

- The web page can be built separately, using only `DATA.md` and `demo/data.json`
- The shape has only grown. No field was renamed or removed

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| A file for one app showed our own AI costs for all apps, which was misleading | That number is now empty in one-app files |
| The first demo file had no waste, tips or forecast | It is now made from a bigger demo shop, with all of them |

## To decide or confirm

1. What should people see first on the page? The file has to match that
2. Full questions and replies are in the file. Is that fine if someone shares it?
3. The file is made only when you run the command. Should the page get fresh data by itself?
