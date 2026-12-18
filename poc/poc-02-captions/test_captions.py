import unittest
from types import SimpleNamespace
from captions import transcribe

class FakeModel:
    def transcribe(self, audio, **kwargs):
        return iter([SimpleNamespace(start=0,end=1,text=" Hello "),SimpleNamespace(start=1,end=2,text=" ")]), None

class CaptionTests(unittest.TestCase):
    def test_text_and_timestamp(self):
        self.assertEqual(transcribe(FakeModel(), "sample.wav"), [{"start":0,"end":1,"text":"Hello"}])
    def test_empty(self):
        class Empty:
            def transcribe(self, *args, **kwargs):
                return iter([]), None
        self.assertEqual(transcribe(Empty(), "sample.wav"), [])
