"""Asks sarvam-105b one short question."""
from common import run


def check(client):
    response = client.chat.completions_v2(
        model="sarvam-105b",
        messages=[{"role": "user", "content": "What is the capital of India? Answer in one short sentence."}],
        max_tokens=500,
    )
    answer = response.choices[0].message.content
    if not answer:
        raise RuntimeError("the model returned no answer")
    print("Answer:", answer.strip())
    print("Tokens used:", response.usage.total_tokens)


run("sarvam-105b", check)
