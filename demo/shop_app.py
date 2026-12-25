"""A pretend shop chatbot that wastes money on purpose, to try the engine with.

It makes real Sarvam calls through the recorder, about 0.10 rupees in total:
  1. .venv/bin/python -m coach record          (leave it running)
  2. .venv/bin/python demo/shop_app.py demo-shop
"""
import json
import os
import sys
import time

import httpx

APP = sys.argv[1] if len(sys.argv) > 1 else "demo-shop"
SARVAM = f"http://127.0.0.1:8799/{APP}"
KEY = {"api-subscription-key": os.environ["SARVAM_API_KEY"]}
SHOP = "You help customers of Sharma General Store in Pune. It is open 8 am to 9 pm every day."
QUESTIONS = [  # (customer, message). Some repeat on purpose.
    ("c1", "Dukaan kitne baje band hoti hai?"),
    ("c2", "2 kilo atta aur 1 litre doodh bhej do"),
    ("c3", "Dukaan kitne baje band hoti hai?"),
    ("c4", "Mera order abhi tak nahi aaya"),
    ("c5", "I have 500 rupees. Rice is 62 a kilo, dal 148 and oil 171 a litre. "
           "Can I buy 2 kilo rice, 1 kilo dal and 1 litre oil, and what is left?"),
    ("c6", "Mera order abhi tak nahi aaya"),
]


def chat(instructions, message, limit=1500):
    reply = httpx.post(f"{SARVAM}/v2/chat/completions", headers=KEY, timeout=60, json={
        "model": "sarvam-105b", "max_tokens": limit,
        "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": message}]})
    reply.raise_for_status()
    return (reply.json()["choices"][0]["message"]["content"] or "").strip()


def log(action, customer, result):
    event = {"wkt": int(time.time() * 1000), "act": action, "who": {"visit": customer}, "res": result}
    httpx.post(f"{SARVAM}/events", json=event)


for customer, message in QUESTIONS:
    log("msg_in", customer, message)
    # Waste: a chat model for a yes/no question.
    log("sorted", customer, chat("Is the customer placing a new order? Reply only yes or no.", message))
    log("wa_sent", customer, chat(SHOP + " Reply in one short line.", message))
# Waste: a long answer to a short question, and a limit too small to finish thinking.
log("wa_sent", "c7", chat(SHOP + " Be very warm and chatty. Always tell the shop's "
                         "story and describe many products, in four paragraphs.", "Are you open on Sunday?", 4000))
log("wa_sent", "c8", chat(SHOP, "Which is better for rotis, atta or maida?", limit=40))
print("Done. Now run: .venv/bin/python -m coach waste", APP)
