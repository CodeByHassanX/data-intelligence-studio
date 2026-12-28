"""Run with python tests/check_summary.py from the project directory."""

import subprocess
import sys
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from inspector import build_summary


def report(rows, columns, missing):
    return build_summary(
        "Example", rows, columns, missing,
        author="Test", source="Synthetic", file_format="CSV", description="Test table",
    )


class SummaryTests(unittest.TestCase):
    def test_student_performance_program(self):
        output = subprocess.check_output(
            [sys.executable, str(PROJECT / "src" / "inspector.py")], text=True
        )
        for entry in (
            "Dataset name       : Student Performance", "Source             : Synthetic example",
            "Total rows         : 1,000", "Total columns      : 12",
            "Total cells        : 12,000", "Available cells    : 11,760",
            "Missing cells      : 240", "Missing percentage : 2.00%",
            "Completeness       : 98.00%", "Completeness rating: Excellent",
            "96,000 bytes | 96.00 kB | 0.096 MB",
        ):
            self.assertIn(entry, output)

    def test_complete(self):
        output = report(500, 10, 0)
        self.assertIn("Available cells    : 5,000", output)
        self.assertIn("Completeness       : 100.00%", output)

    def test_all_missing(self):
        output = report(100, 5, 500)
        self.assertIn("Available cells    : 0", output)
        self.assertIn("Missing percentage : 100.00%", output)
        self.assertIn("Completeness rating: Poor", output)

    def test_empty(self):
        for rows, columns in ((0, 10), (10, 0), (0, 0)):
            with self.subTest(rows=rows, columns=columns):
                output = report(rows, columns, 0)
                self.assertEqual(output.count("N/A"), 3)
                self.assertIn("0 bytes | 0.00 kB | 0.000 MB", output)

    def test_fractional_percentages(self):
        output = report(3, 7, 4)
        self.assertIn("Missing percentage : 19.05%", output)
        self.assertIn("Completeness       : 80.95%", output)

    def test_rating_boundaries(self):
        for missing, rating in ((5, "Excellent"), (6, "Good"), (20, "Good"),
                                (21, "Moderate"), (40, "Moderate"), (41, "Poor")):
            with self.subTest(missing=missing):
                self.assertIn(f"Completeness rating: {rating}", report(100, 1, missing))
        self.assertIn("Completeness rating: Good", report(100000, 1, 5001))

    def test_invalid_counts(self):
        for values in ((-1, 3, 0), (1, -2, 0), (1, 3, -1), (2, 3, 7),
                       (0, 1, 1), (2.5, 3, 0), (True, 3, 0)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                report(*values)


if __name__ == "__main__":
    unittest.main(verbosity=2)
