import json
import unittest
from pathlib import Path
import benchmark as b

REPORT = json.loads(Path(__file__).with_name("report.json").read_text())


class BenchmarkTests(unittest.TestCase):
    def test_duplicate_totals(self):
        self.assertIsNone(b.extract("TOTAL 4500\nTOTAL 4700")[1])
        self.assertEqual(b.extract("SUBTOTAL 4000\nTOTAL 4.500")[1], 4500)

    def test_coverage(self):
        for v in REPORT["models"].values():
            self.assertEqual(
                v["correct"] + v["wrong"] + v["review"] + REPORT["unscorable"],
                REPORT["rows"],
            )
