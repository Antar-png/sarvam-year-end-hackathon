# Project plan

**Track:** Save More Money
**Idea:** a money coach for AI bills. It shows where the money goes, finds waste,
suggests fixes and predicts next week's cost in rupees.
**Status:** cost tracker, repeat finder and recorder built on 25 Dec 2026.
**Focus now:** collecting full data from Sarvam and from the product using it. Sarvam
only for now; bills from other AI services come later.
**What counts as waste:** a call is waste if you could have got an equally good
result for less money. If unsure, it counts as needed.

## How it works

1. **Collect.** Sarvam calls made through our tool are recorded with their cost.
   Bills from other AI services are uploaded as a PDF or photo.
2. **Read.** Document AI pulls the service, dates and amounts from those bills.
3. **Judge.** Prism labels each recorded call: needed, repeated, or too costly for the job.
4. **Explain.** Sarvam 105B writes the top fixes in simple words.
5. **Predict.** The report shows the expected cost next week with and without the fixes.

Sarvam products: **Prism, Sarvam 105B, Document AI**. Voice is optional.

## Rules for honest numbers

- Normal code does all the sums. AI only labels and explains.
- Predictions are called estimates and show how they were worked out.
- A saved answer is reused only when it is safe to do so.
- Bills show totals only, so detailed waste-finding works just for recorded calls.
- Demo data is always labelled as demo data.

## Build order

| Day | Goal | Done when |
| --- | --- | --- |
| 25 Dec | Setup and plan | Three product checks pass |
| 26 Dec | Record calls and costs, find repeats | A real call appears with its cost in rupees |
| 27 Dec | Prism labels, 105B advice, prediction | A report shows this week and next week |
| 28 Dec | Bill upload, simple web page, live link | Someone else can open and use it |
| 29 Dec | Fix problems, README, demo video, submit | Final submission is sent before midnight IST |

If time runs short, drop these first: voice, budget limit, choice of report day.
