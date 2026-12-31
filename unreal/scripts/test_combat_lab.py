import unittest
from combat_lab import classify


class LabTest(unittest.TestCase):
    def test_stationary_is_not_automatically_stuck(self):
        self.assertEqual(classify(True, True, 0), "contact")
        self.assertEqual(classify(False, False, 0), "idle")
        self.assertEqual(classify(False, True, None), "warmup")
        self.assertEqual(classify(False, True, 19), "check")
        self.assertEqual(classify(False, True, 21), "moving")
