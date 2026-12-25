"""Turns the saved Marathi audio back into text with saaras:v4. Run check_speech.py first."""
from common import AUDIO, MARATHI, run


def check(client):
    if not AUDIO.exists():
        raise RuntimeError("no audio yet. Run checks/check_speech.py first")
    with AUDIO.open("rb") as audio:
        response = client.speech_to_text.transcribe(
            file=audio, model="saaras:v4", mode="transcribe", language_code="mr-IN"
        )
    if not response.transcript:
        raise RuntimeError("the model returned no text")
    print("Original:", MARATHI)
    print("Heard:   ", response.transcript)


run("saaras:v4", check)
