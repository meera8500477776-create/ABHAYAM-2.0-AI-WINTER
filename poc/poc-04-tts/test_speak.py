import unittest
from speak import validate_text

class SpeechTests(unittest.TestCase):
    def test_trim(self):
        self.assertEqual(validate_text(" Hello "), "Hello")
    def test_empty(self):
        with self.assertRaises(ValueError):
            validate_text(" ")
    def test_limit(self):
        with self.assertRaises(ValueError):
            validate_text("a"*501)
