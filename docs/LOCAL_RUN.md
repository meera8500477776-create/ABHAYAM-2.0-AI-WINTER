# Local Windows run
Install Python 3.11, Node.js 22, Git and Ollama using their official free installers. From the repository root on feat/local-ai-poc run:
```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
ollama pull qwen2.5:3b
powershell -ExecutionPolicy Bypass -File scripts/start.ps1
```
Open http://127.0.0.1:5174. Check http://127.0.0.1:8000/health and /ready.
For Piper, download an appropriately licensed English ONNX voice and matching .onnx.json configuration. Set ABHAYAM_PIPER_MODEL to the absolute ONNX path in the terminal before starting the backend. Whisper and YAMNet download models on first use. Ollama must be running. No AWS credentials are required for local inference.
Create an organiser using backend/.venv/Scripts/python.exe create_organiser.py from the backend directory (use .venv/Scripts/python.exe there).
Setup scripts have not yet been executed on Windows. No claim of live AI validation. Close both server windows to stop.
