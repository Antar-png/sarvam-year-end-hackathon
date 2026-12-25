# Page data

Makes the one JSON file the web page reads.

- **Takes in:** Everything in the database
- **Gives out:** A JSON file. Its shape is explained in `DATA.md`
- **Commands:** `data`
- **Files:** `build.py` puts the file together. `command.py` is what runs when you type the command
- **Keep in mind:** The web page depends on this shape. Don't rename or remove a field without changing `DATA.md` and telling whoever builds the page.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/page_data -t .`
