"""The kinds of waste. Used by the part that finds them and the part that shows them."""

KINDS = {
    "no_answer": {"title": "Paid for no answer", "exact": True,
                  "meaning": "The AI used up its limit on thinking and never answered.",
                  "fix": "Turn thinking off, or allow a longer reply."},
    "repeat": {"title": "Repeat", "exact": True,
               "meaning": "The same request was paid for again, and a saved answer would have been fine.",
               "fix": "Save the first answer and use it again."},
    "wrong_tool": {"title": "Wrong tool", "exact": False,
                   "meaning": "A chat model was used just to pick from a fixed set of answers.",
                   "fix": "Use Sarvam Prism, which picks an answer for a lower price."},
    "thinking": {"title": "Too much thinking", "exact": False,
                 "meaning": "The AI did a lot of hidden thinking for an easy request.",
                 "fix": 'Turn thinking off for this task: set reasoning_effort to "none".'},
    "too_long": {"title": "Too long", "exact": False,
                 "meaning": "The answer was much longer than the request needed.",
                 "fix": "Ask for a short answer in the instructions."},
}
