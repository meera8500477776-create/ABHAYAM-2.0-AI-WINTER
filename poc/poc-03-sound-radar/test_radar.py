import unittest
from radar import classify

class RadarTests(unittest.TestCase):
    def test_mean_scores(self):
        result = classify([[0.1,0.8],[0.2,0.6]], ["Speech","Music"])
        self.assertEqual(result["label"], "Music")
        self.assertAlmostEqual(result["confidence"], 0.7)
    def test_uncertain(self):
        self.assertEqual(classify([[0.1,0.2]], ["Speech","Music"])["label"], "Uncertain")
