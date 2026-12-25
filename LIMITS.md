# Known limits

Things that don't work yet, so we can fix them later. When one is fixed, move it
to the Fixed list with the date.

## API log (the same for every app)

| # | Limit | Possible fix |
| --- | --- | --- |
| 1 | Only sees calls sent through the recorder. Older calls and calls that skip it are missing | Compare our total with Settings > Usage on Sarvam's dashboard. We found no public API for past model calls |
| 2 | Cost is worked out for chat models, Prism and Clef only. Other products are recorded, but their cost shows as unknown | Add prices per character, minute and page. Sarvam's replies for these don't include usage |
| 3 | Uploaded audio and documents are saved as a size, not as content, and their model name is missed | Read the parts of an upload one by one |
| 4 | Live (WebSocket) speech calls can't go through the recorder | Add WebSocket support |
| 5 | Sarvam doesn't tell us which chips or how much memory a call used | None known. We use tokens, time and cost instead |
| 6 | If a streamed reply is cut off, Sarvam may not send the token counts, so its cost is unknown | Estimate it and label it as an estimate |
| 7 | The `ask` command calls Sarvam directly, so it appears in `report` but not in `logs` | Send it through the same recording code |

## Product log (different for every product)

| # | Limit | Possible fix |
| --- | --- | --- |
| 8 | Only OpenCode 2.x has its own reader. Its log format could change with an update | Add a small file in `coach/collector/readers/` for each product |
| 9 | The product must let you change the Sarvam address. Closed products may not | Read their exported logs instead |
| 10 | `collect` runs when you ask, not by itself | Collect on a timer or before each report |
| 11 | Events link to a call only through a tool ID. Other events are placed by time and session | Also match by session and time, marked as a guess |
| 12 | We can't see if a person read or used a reply, unless the app sends an event saying so | Give apps a one-line way to report it |
| 13 | Matching a call to a task costs about ₹0.001 to ₹0.002. That is more than some tiny calls cost themselves | Match a sample of similar calls, then let code copy the answer |
| 22 | Studying an app again can change its task names, so its calls must be matched again | Keep old tasks that still fit |
| 23 | Prism sometimes picks a similar task. On the demo shop app it got 6 of 6 right with one card and 5 of 6 with another | Make the task descriptions on the card more distinct, and let the user correct a match |
| 24 | Waste savings are partly Prism's judgement, tested only on small made-up cases | Test on more real apps, and let the user mark a finding as wrong |
| 25 | "Turn thinking off" doesn't always give an equally good answer. In the demo test it was 2 of 3 | Always run `--prove` first, and test more requests |
| 26 | Checking costs about ₹0.001 to ₹0.002 per call, which is a lot next to very cheap calls | Check only a sample of similar calls |
| 27 | Repeats must match exactly. The same question in other words isn't found | Compare meanings with Sarvam's EmbeddingGemma 2 |
| 28 | Calls that use tools, like coding agents, are checked only for repeats and missing answers | Judge a whole task instead of one call |
| 29 | Nobody who speaks the languages has checked the tips yet | Ask people to read them, starting with the languages used in the demo |
| 30 | The exact change, the warning and the standard text are only in English | Add fixed translations checked by a person |
| 31 | The forecast says next week will be like the last 7 days, so it is slow to see fast growth and can't know about plans | Let the user say "I expect twice as many customers" |
| 32 | If the recorder was off for part of a day, that day looks cheaper than it was | Notice gaps and ask, or let the user type in the real total |
| 33 | The forecast was tested on pretend apps and made-up days only | Compare it with real weeks once there are some |
| 18 | 105B studies a small sample, so a rare task can be missed, and a card can be wrong | The user checks the card, and can study again with `--note` |
| 19 | Log rules need a log with one JSON event per line. Plain text lines are kept, but not understood | Let 105B suggest a pattern for plain text lines |
| 20 | The user still has to point to the app's log file | Look in the usual places |
| 21 | Studying an app sends the sample to Sarvam. Likely passwords and keys are hidden first, but this can't catch everything | Show the sample before sending it |

## Storage and privacy

| # | Limit | Possible fix |
| --- | --- | --- |
| 14 | Full messages are saved as plain text on this computer. API keys sent with a call are removed, but other secrets typed in a message, and anything in a product's own log, are saved as they are | Let the user hide words or skip an app |
| 15 | The log never gets smaller, and coding tools send a lot of text | Delete or shrink old entries |
| 16 | `data/` is not on GitHub, so a cloud copy can disappear | Add an export command |
| 17 | The recorder works only on the computer it runs on | Needs a login before it could be hosted |

## Fixed

- 25 Dec 2026: we didn't know what kind of app was making the calls. App cards now describe it.
- 25 Dec 2026: we didn't know why each call was made. Prism now matches it to a task on the card.
