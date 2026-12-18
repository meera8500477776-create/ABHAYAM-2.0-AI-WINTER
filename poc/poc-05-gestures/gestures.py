import argparse

def interpret(label, score, threshold=0.75):
    supported = {"Open_Palm":"Open palm", "Thumb_Up":"Thumbs up", "Thumb_Down":"Thumbs down", "Victory":"Victory", "Closed_Fist":"Closed fist", "Pointing_Up":"Pointing up", "ILoveYou":"I love you gesture"}
    return supported.get(label, "Unrecognized") if score >= threshold else "Uncertain"

def main():
    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    args = p.parse_args()
    options = vision.GestureRecognizerOptions(base_options=python.BaseOptions(model_asset_path=args.model))
    cap = cv2.VideoCapture(0)
    try:
        if not cap.isOpened():
            raise RuntimeError("Camera unavailable")
        with vision.GestureRecognizer.create_from_options(options) as recognizer:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = recognizer.recognize(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
                label = "No hand"
                if result.gestures and result.gestures[0]:
                    top = result.gestures[0][0]
                    label = interpret(top.category_name, top.score)
                cv2.putText(frame, label, (15,35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
                cv2.imshow("Abhayam gesture demo - Q to exit", frame)
                if cv2.waitKey(1) & 255 == ord("q"):
                    break
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
