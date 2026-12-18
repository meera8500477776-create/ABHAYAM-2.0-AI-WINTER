import argparse
import numpy as np

def transcribe(model, audio, language=None):
    segments, _ = model.transcribe(audio, language=language, vad_filter=True)
    return [{"start": s.start, "end": s.end, "text": s.text.strip()} for s in segments if s.text.strip()]

def main():
    import sounddevice as sd
    from faster_whisper import WhisperModel
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="base")
    p.add_argument("--language", default="en")
    p.add_argument("--seconds", type=int, default=5, choices=range(2,16))
    p.add_argument("--file")
    args = p.parse_args()
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    if args.file:
        for item in transcribe(model, args.file, args.language):
            print(item, flush=True)
        return
    print("Microphone active; Ctrl+C to stop. Audio stays local.")
    offset = 0
    try:
        while True:
            audio = sd.rec(args.seconds * 16000, samplerate=16000, channels=1, dtype="float32")
            sd.wait()
            for item in transcribe(model, np.asarray(audio).reshape(-1), args.language):
                print(f"[{offset+item['start']:.1f}s] {item['text']}", flush=True)
            offset += args.seconds
    except KeyboardInterrupt:
        sd.stop()

if __name__ == "__main__":
    main()
