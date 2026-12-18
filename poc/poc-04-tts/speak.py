import argparse
import wave
from pathlib import Path

def validate_text(text):
    text = text.strip()
    if not text or len(text) > 500:
        raise ValueError("Enter 1 to 500 characters")
    return text

def synthesize(text, model, output):
    from piper import PiperVoice
    text = validate_text(text)
    model = Path(model)
    if not model.is_file():
        raise FileNotFoundError(model)
    voice = PiperVoice.load(str(model))
    with wave.open(str(output), "wb") as wav:
        voice.synthesize_wav(text, wav)
    return output

def main():
    p = argparse.ArgumentParser()
    p.add_argument("text")
    p.add_argument("--model", required=True)
    p.add_argument("--output", default="speech.wav")
    args = p.parse_args()
    print(synthesize(args.text, args.model, args.output))

if __name__ == "__main__":
    main()
