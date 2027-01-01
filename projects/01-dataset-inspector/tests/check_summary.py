"""Run with python tests/check_summary.py from the project directory."""

import subprocess
import sys
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from inspector import build_summary, format_preview


def report(rows, columns, missing, target=95):
    return build_summary(
        "Example", rows, columns, missing,
        target=target, author="Test", source="Synthetic", file_format="CSV", description="Test table",
    )


class SummaryTests(unittest.TestCase):
    def test_student_performance_program(self):
        output = subprocess.check_output(
            [sys.executable, str(PROJECT / "src" / "inspector.py")], text=True
        )
        for entry in (
            "SAMPLE PREVIEW (3 of 1,000 rows)", "S001 | S002 | S003", "90 | N/A | 70",
            "Dataset name       : Student Performance", "Source             : Synthetic example",
            "Total rows         : 1,000", "Total columns      : 12",
            "Total cells        : 12,000", "Available cells    : 11,760",
            "Missing cells      : 240", "Missing percentage : 2.00%",
            "Completeness       : 98.00%", "Completeness rating: Excellent",
            "Completeness target: 95%", "Corrections needed : 0",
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
                self.assertIn("Corrections needed : N/A", output)
                self.assertEqual(output.count("N/A"), 4)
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

    def test_corrections(self):
        for rows, columns, missing, expected in (
            (500, 10, 750, 500), (100, 5, 500, 475), (100, 1, 5, 0),
            (3, 7, 4, 3), (100000, 1, 5001, 1),
        ):
            with self.subTest(rows=rows, columns=columns, missing=missing):
                self.assertIn(f"Corrections needed : {expected}", report(rows, columns, missing).splitlines())

    def test_target_limits(self):
        self.assertIn("Corrections needed : 0", report(5, 4, 20, 0).splitlines())
        self.assertIn("Corrections needed : 7", report(5, 4, 7, 100).splitlines())

    def test_invalid_targets(self):
        for target in (-1, 101, 95.5, True, "95"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                report(2, 3, 1, target)

    def test_custom_target_cli(self):
        command = [sys.executable, str(PROJECT / "src" / "inspector.py"), "--target"]
        output = subprocess.check_output(command + ["99"], text=True)
        self.assertIn("Completeness target: 99%", output)
        self.assertIn("Corrections needed : 120", output.splitlines())
        self.assertIn("Completeness rating: Excellent", output)
        invalid = subprocess.run(command + ["101"], text=True, capture_output=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertIn("--target", invalid.stderr)

    def test_invalid_counts(self):
        for values in ((-1, 3, 0), (1, -2, 0), (1, 3, -1), (2, 3, 7),
                       (0, 1, 1), (2.5, 3, 0), (True, 3, 0)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                report(*values)


class PreviewTests(unittest.TestCase):
    def test_declared_order_and_false_values(self):
        records = [{"a": False, "b": 0}, {"b": None, "a": True}]
        preview = format_preview(("b", "a"), records, 2, 2)
        self.assertEqual(preview.splitlines()[-2:], ["b : 0 | N/A", "a : False | True"])

    def test_preview_limit(self):
        records = [{"x": i} for i in range(5)]
        preview = format_preview(("x",), records, 5, 1)
        self.assertIn("(3 of 5 rows)", preview)
        self.assertEqual(preview.splitlines()[-1], "x : 0 | 1 | 2")
        self.assertEqual(len(records), 5)

    def test_headers_without_samples(self):
        self.assertIn("id, score", format_preview(("id", "score"), [], 0, 2))
        self.assertEqual(format_preview((), [], 0, 0), "")

    def test_invalid_columns(self):
        for names in (("id", "id"), ("id", " "), ("id", 1), ("id",)):
            with self.subTest(names=names), self.assertRaises(ValueError):
                format_preview(names, [], 1, 2)

    def test_mismatched_records(self):
        for record in ({}, {"y": 1}, {"x": 1, "y": 2}, [1]):
            with self.subTest(record=record), self.assertRaisesRegex(ValueError, "record 1"):
                format_preview(("x",), [record], 1, 1)

    def test_records_require_names_and_rows(self):
        with self.assertRaises(ValueError):
            format_preview(None, [{"x": 1}], 1, 1)
        with self.assertRaises(ValueError):
            format_preview(("x",), [{"x": 1}], 0, 1)


class InteractiveTests(unittest.TestCase):
    def run_cli(self, answers, *options):
        return subprocess.run(
            [sys.executable, str(PROJECT / "src" / "inspector.py"), "--interactive", *options],
            input=answers, text=True, capture_output=True, timeout=10,
        )

    def test_custom_target(self):
        result = self.run_cli("  Survey  \n10\n5\n8\n", "--target", "90")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Dataset name       : Survey\n", result.stdout)
        self.assertIn("Corrections needed : 3\n", result.stdout)
        self.assertNotIn("Student Performance", result.stdout)
        self.assertNotIn("SAMPLE PREVIEW", result.stdout)

    def test_retry_invalid_fields(self):
        result = self.run_cli("   \nSurvey\nabc\n-1\n2\n1.5\n3\n7\n6\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Dataset name cannot be blank", result.stdout)
        self.assertEqual(result.stdout.count("Enter a whole number"), 2)
        self.assertIn("Enter zero or a positive number", result.stdout)
        self.assertIn("Enter at most 6.", result.stdout)
        self.assertIn("Total cells        : 6\n", result.stdout)
        self.assertIn("Completeness       : 0.00%", result.stdout)

    def test_zero_limit(self):
        result = self.run_cli("Empty\n0\n12\n1\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Enter at most 0.", result.stdout)
        self.assertIn("Completeness       : N/A", result.stdout)

    def test_interrupted_input(self):
        result = self.run_cli("Survey\n10\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Input cancelled", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("DATA COMPLETENESS", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
