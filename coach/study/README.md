# 3 Study

105B looks at an app once and writes its app card and log rules.

- **Takes in:** Rows in `api_log` and `product_log` for one app
- **Gives out:** A row in `app_card`. Saving it re-reads the app's events with the new rules and clears its old task matches
- **Commands:** `study` and `card`
- **Files:** `study.py` picks samples, asks 105B and checks the rules. `command.py` is what runs when you type the command
- **Keep in mind:** Hide likely secrets before sending anything. Code must check every rule 105B suggests.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/study -t .`

## Workflow

1. Code picks up to 6 different calls and 12 log events, making sure rare kinds are included
2. Code shortens them and hides likely passwords and keys
3. 105B reads the sample once and writes the **app card**: type, what it does, its tasks, and what it isn't sure of
4. In the same answer, 105B says which log field means time, action, session, link and summary. It can choose only fields that exist
5. Code tries each of these rules on the real log and drops any that don't make sense
6. A blank answer, or one that only repeats the app's name, is asked for once more
7. The card is saved as an AI guess. Old events are read again with the new rules
8. You confirm it, or study again with a note about what is wrong

**Status:** not confirmed by the owner yet.

## What worked

- It worked out that `app-x`, a name that says nothing, was a grocery shop chatbot, and that OpenCode is a coding agent
- One study cost about ₹0.005 to ₹0.04

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| 4 of 12 cards came back with blanks | The answer format now demands real text. The next 12 had none |
| 2 of 12 cards gave the app's name as its type | That counts as unusable, and 105B is asked once more |
| 105B gave the type as just "text" | The field is now called `app_type`, with examples |
| 105B chose a wrong field for the link | A link must now match a real call, and a session can't contain spaces. Still happened on the demo shop, and code dropped it |

## To decide or confirm

1. Is a sample of 6 calls and 12 events enough for big apps?
2. Should you see the sample before it is sent to Sarvam?
3. An unconfirmed card is still used by the later parts. Should it need your yes first?
