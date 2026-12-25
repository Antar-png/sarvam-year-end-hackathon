# 1 Recorder

Sits between an app and Sarvam. Passes every call through and saves a copy.

- **Takes in:** Calls that apps send to `http://127.0.0.1:8799/APP-NAME/...`, and events sent to `/APP-NAME/events`
- **Gives out:** Rows in `api_log`, `product_log` and `calls`
- **Commands:** `record`
- **Files:** `server.py` does the work. `command.py` is what runs when you type the command
- **Keep in mind:** The app must get exactly what Sarvam sent, even if saving fails. Never save the API key.

Test only this part, free: `.venv/bin/python -m unittest discover -s coach/recorder -t .`

## Workflow

1. The app sends its call to `http://127.0.0.1:8799/APP-NAME/...` instead of straight to Sarvam
2. The recorder checks the call comes from a program on this computer. Web pages and other computers are refused
3. It reads the app's name from the address and passes the call to Sarvam with the app's own key
4. It sends Sarvam's reply back to the app piece by piece, as it arrives
5. It joins the pieces, then reads the model, tokens, thinking tokens, speed and request ID
6. It works out the cost from the tokens, before GST
7. It marks problems: an error, a cut-off reply, or a paid call that gave no answer
8. It saves everything except the key. If saving fails, the app still gets its reply
9. Separately, an app can send its own events to `/APP-NAME/events`, and they are saved too

**Status:** not confirmed by the owner yet.

## What worked

- Real calls to chat, streamed chat, translate, text to speech and Prism all passed through
- A real OpenCode coding task and the Sarvam Python SDK both worked by changing only the address

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| Reading the reply raw crashed some tests | It now reads it in a way that also handles compressed replies |
| When Sarvam couldn't be reached, the app got the error before the call was saved | The call is saved first, then the app is told |
| A paid call came back with no answer, because thinking used up the whole limit, and nothing showed it | Such calls are now marked "hit the length limit before answering" |
| The Python SDK has no simple setting for its address | The README shows the setting that works |

## To decide or confirm

1. Full messages are saved as plain text. Is that fine, or should some words or apps be skipped?
2. Costs are known only for chat models, Prism and Clef. Should speech and translation prices come next?
3. Live speech calls can't pass through. Does that matter for this project?
