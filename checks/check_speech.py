"""Says one Marathi sentence with bulbul:v4-flash and saves the audio."""
from common import AUDIO, MARATHI, run
from sarvamai.play import save


def check(client):
    response = client.text_to_speech.convert(
        text=MARATHI,
        language_code="mr-IN",
        model="bulbul:v4-flash",
        speaker="ishita_mr_conversational",
        output_audio_codec="wav",
    )
    AUDIO.parent.mkdir(exist_ok=True)
    save(response, str(AUDIO))
    print("Said:", MARATHI)
    print("Saved:", AUDIO.name, AUDIO.stat().st_size, "bytes")


run("bulbul:v4-flash", check)
