import json
import unittest
from agent_demo import get_event_schedule

class ScheduleTests(unittest.TestCase):
    def test_time(self):
        self.assertEqual(json.loads(get_event_schedule())["performances"][0]["time"], "18:00")
    def test_demo_label(self):
        self.assertIn("demo", json.loads(get_event_schedule())["event"])
