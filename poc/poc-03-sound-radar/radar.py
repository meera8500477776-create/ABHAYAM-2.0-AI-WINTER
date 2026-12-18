import csv
import numpy as np

def classify(scores, labels, threshold=0.3):
    mean = np.asarray(scores).mean(axis=0)
    index = int(np.argmax(mean))
    confidence = float(mean[index])
    return {"label": labels[index] if confidence >= threshold else "Uncertain", "confidence": confidence}

def main():
    import tensorflow as tf
    import tensorflow_hub as hub
    import sounddevice as sd
    model = hub.load("https://tfhub.dev/google/yamnet/1")
    with tf.io.gfile.GFile(model.class_map_path().numpy().decode()) as f:
        labels = [row["display_name"] for row in csv.DictReader(f)]
    print("Sound activity monitor. Ctrl+C to stop. Not an emergency detector.")
    try:
        while True:
            audio = sd.rec(32000, samplerate=16000, channels=1, dtype="float32")
            sd.wait()
            waveform = audio.reshape(-1)
            scores, _, _ = model(waveform)
            result = classify(scores.numpy(), labels)
            result["rms"] = float(np.sqrt(np.mean(waveform ** 2)))
            print(result, flush=True)
    except KeyboardInterrupt:
        sd.stop()

if __name__ == "__main__":
    main()
