# Advice

Turns the waste that was found into a few simple tips, in the language you choose.

- **Takes in:** Rows in `waste`, `waste_run` and `api_log`, and the card in `app_card`
- **Gives out:** Rows in `advice`, one for each app and language
- **Commands:** `advice`. `--tips` sets how many (3 unless you change it) and `--language` the language
- **Files:** `write.py` picks the tips and gets them written. `command.py` is what runs when
  you type the command

| Job | Who does it |
| --- | --- |
| Pick the tips with the biggest savings | Code |
| All numbers, the exact change and the "try it first" warning | Code |
| The title and two simple sentences | 105B |

**Keep in mind:**
- 105B must not write any amounts. Code checks, asks once more, then uses the standard English text.
- When the findings, the test result or the app card change, old advice is deleted. Run it again.
- Languages: English, Hindi, Marathi, Hinglish, Bengali, Gujarati, Kannada, Malayalam, Punjabi, Tamil and Telugu.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/advice -t .`
