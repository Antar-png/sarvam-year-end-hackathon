# 6 Advice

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

## Workflow

1. Read the findings. Stop if waste hasn't been looked for yet
2. Code adds up each kind of waste and picks the biggest savings: 3 tips unless you ask for 1 to 5
3. Code gives 105B the facts: the app, the problem, the fix, where it happens and two examples. No amounts
4. 105B writes a title and two simple sentences for each tip, with thinking off
5. Code checks the words: no amounts, and the right writing system for the language
6. If any are bad, 105B is asked once more. After that the standard English text is used
7. Code adds the saving, the exact change, the test result and the "try it first" warning
8. Save the tips. They are deleted if the findings, the test or the app card change

**Status:** not confirmed by the owner yet.

## What worked

- Real tips were written in English, Hindi, Marathi, Hinglish and Tamil. Three tips cost about ₹0.01
- No tip in the final runs needed the standard text

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| 105B was asked to warn when a test showed worse answers. It forgot in 4 of 4 languages | Code adds the warning now |
| 105B put a setting's name in the sentences, and once translated its value | It is no longer given the setting. Code shows it separately |
| Prism's name was misspelled in Marathi | 105B is told to keep Sarvam and Prism in English letters |

## To decide or confirm

1. Is 3 tips right? Which languages should people see first?
2. Someone who speaks Hindi, Marathi and Hinglish needs to read the tips in `demo/data.json`
3. The warning and exact change are only in English. Who can check translations?
4. Six more languages are offered but were never tried for real. Keep them?
