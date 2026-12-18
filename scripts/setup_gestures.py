import shutil
import urllib.request
from pathlib import Path
root=Path(__file__).resolve().parents[1]/"frontend"
dest=root/"public"/"models"
dest.mkdir(parents=True,exist_ok=True)
wasm=root/"node_modules"/"@mediapipe"/"tasks-vision"/"wasm"
if not wasm.is_dir(): raise SystemExit("Run npm install in frontend first")
shutil.copytree(wasm,dest/"wasm",dirs_exist_ok=True)
urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task",dest/"gesture_recognizer.task")
print("Local gesture assets ready")
