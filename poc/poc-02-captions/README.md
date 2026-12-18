# POC-02: Local captions
Python 3.11 recommended. Run from this folder:
```
python -m pip install -r requirements.txt
python -m unittest discover -v
python captions.py --language en
python captions.py --file sample.wav --language en
```
First run downloads the free Whisper model. Microphone mode is sequential chunk capture, not gapless streaming; inference may miss speech between chunks. No audio is saved by the script. Unit tests use a fake model and do not establish recognition accuracy. Live microphone and real model testing pending.
