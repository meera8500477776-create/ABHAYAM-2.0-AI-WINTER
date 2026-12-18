# Local AWS POC
Install Python 3.11 and Ollama. From this folder run:
```
python -m pip install -r requirements.txt
ollama pull qwen2.5:3b
python -m unittest discover -v
python agent_demo.py
```
No AWS credentials required. Live model execution is not yet verified. Data is synthetic.
