import unittest
from gestures import interpret

class GestureTests(unittest.TestCase):
    def test_known(self):
        self.assertEqual(interpret("Thumb_Up", .9), "Thumbs up")
    def test_low_confidence(self):
        self.assertEqual(interpret("Thumb_Up", .4), "Uncertain")
    def test_unknown(self):
        self.assertEqual(interpret("Other", .9), "Unrecognized")
