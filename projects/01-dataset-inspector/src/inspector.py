"""Summarize dataset metadata and preview optional sample records."""

import argparse

DEFAULT_TARGET = 95
PREVIEW_LIMIT = 3

# Keep the declared field order independent of each record's key order.
STUDENT_COLUMNS = (
    "student_id", "grade", "term", "attendance_pct", "study_hours",
    "math", "science", "english", "history", "art", "assignments", "passed",
)

STUDENT_EXAMPLE = {
    "name": "Student Performance",
    "rows": 1000,
    "columns": len(STUDENT_COLUMNS),
    "missing_cells": 240,
    "author": "Data Intelligence Studio",
    "source": "Synthetic example",
    "file_format": "CSV (illustrative)",
    "description": "Example dimensions and missing counts for a student results table.",
    "column_names": STUDENT_COLUMNS,
    "sample_records": [
        {"student_id": "S001", "grade": 9, "term": 1, "attendance_pct": 96,
         "study_hours": 8, "math": 87, "science": 91, "english": 76,
         "history": 82, "art": 90, "assignments": 12, "passed": True},
        {"student_id": "S002", "grade": 10, "term": 1, "attendance_pct": 83,
         "study_hours": 4, "math": 67, "science": 72, "english": 80,
         "history": 77, "art": None, "assignments": 10, "passed": True},
        {"student_id": "S003", "grade": 9, "term": 1, "attendance_pct": 65,
         "study_hours": 0, "math": 42, "science": 51, "english": 48,
         "history": 54, "art": 70, "assignments": 6, "passed": False},
    ],
}


def format_preview(column_names, sample_records, rows, columns):
    """Show fields vertically so a wide dataset fits in a terminal."""
    if column_names is None:
        if sample_records:
            raise ValueError("Sample records require column names.")
        return ""

    if not isinstance(column_names, (tuple, list)) or len(column_names) != columns:
        raise ValueError("Column names must match the declared column count.")
    if any(not isinstance(name, str) or not name.strip() for name in column_names):
        raise ValueError("Column names must be nonblank strings.")
    fields = set(column_names)
    if len(fields) != columns:
        raise ValueError("Column names must be unique.")
    if len(sample_records) > rows:
        raise ValueError("Sample size cannot exceed the dataset row count.")
    for index, record in enumerate(sample_records, start=1):
        if not isinstance(record, dict) or set(record) != fields:
            raise ValueError(f"Sample record {index} must match the declared fields.")

    if not fields:
        return ""
    sample = sample_records[:PREVIEW_LIMIT]
    if not sample:
        return "\n\nCOLUMNS\n" + ", ".join(column_names)

    width = max(len(name) for name in column_names)
    lines = [f"SAMPLE PREVIEW ({len(sample)} of {rows:,} rows)"]
    for name in column_names:
        # Only None marks a missing value. Zero and False carry information.
        values = ["N/A" if row[name] is None else str(row[name]) for row in sample]
        lines.append(f"{name:<{width}} : " + " | ".join(values))
    return "\n\n" + "\n".join(lines)


def build_summary(
    name, rows, columns, missing_cells, *, author, source, file_format, description,
    target=DEFAULT_TARGET, column_names=None, sample_records=(),
):
    """Return a text report for a rectangular dataset with integer counts."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Dataset name cannot be blank.")
    if type(target) is not int or not 0 <= target <= 100:
        raise ValueError("Completeness target must be a whole percentage from 0 to 100.")

    for count in (rows, columns, missing_cells):
        if type(count) is not int or count < 0:
            raise ValueError("Dimensions and missing cells must be non-negative integers.")

    total_cells = rows * columns
    if missing_cells > total_cells:
        raise ValueError("Missing cells cannot exceed total cells.")
    available_cells = total_cells - missing_cells

    # Empty tables have no denominator for either percentage.
    if total_cells == 0:
        missing_rate = completeness = rating = corrections = "N/A"
    else:
        missing_rate = f"{missing_cells / total_cells:.2%}"
        completeness = f"{available_cells / total_cells:.2%}"

        # Round the required population up to a whole cell using integer arithmetic.
        required_cells = (target * total_cells + 99) // 100
        corrections = f"{max(0, required_cells - available_cells):,}"

        # Compare exact counts so rounding for display cannot promote a rating.
        if available_cells * 100 >= 95 * total_cells:
            rating = "Excellent"
        elif available_cells * 100 >= 80 * total_cells:
            rating = "Good"
        elif available_cells * 100 >= 60 * total_cells:
            rating = "Moderate"
        else:
            rating = "Poor"

    preview = format_preview(column_names, sample_records, rows, columns)
    estimated_bytes = total_cells * 8
    return (
        "DATA INTELLIGENCE STUDIO | Dataset Inspector\n"
        f"Dataset name       : {name}\n"
        f"Author             : {author}\n"
        f"Source             : {source}\n"
        f"File format        : {file_format}\n"
        f"Description        : {description}\n"
        f"Total rows         : {rows:,}\n"
        f"Total columns      : {columns:,}\n"
        "\nDATA COMPLETENESS\n"
        f"Total cells        : {total_cells:,}\n"
        f"Available cells    : {available_cells:,}\n"
        f"Missing cells      : {missing_cells:,}\n"
        f"Missing percentage : {missing_rate}\n"
        f"Completeness       : {completeness}\n"
        f"Completeness rating: {rating}\n"
        f"Completeness target: {target}%\n"
        f"Corrections needed : {corrections}\n"
        "\nESTIMATED STORAGE (8 bytes per cell)\n"
        f"{estimated_bytes:,} bytes | {estimated_bytes / 1000:,.2f} kB | "
        f"{estimated_bytes / 1_000_000:,.3f} MB"
        f"{preview}"
    )


def read_count(label, maximum=None):
    """Ask again until the user supplies a count in the permitted range."""
    while True:
        try:
            count = int(input(f"{label}: "))
        except ValueError:
            print("Enter a whole number.")
            continue

        if count < 0:
            print("Enter zero or a positive number.")
        elif maximum is not None and count > maximum:
            print(f"Enter at most {maximum:,}.")
        else:
            return count


def interactive_summary(target):
    """Collect metadata without reading or changing any dataset."""
    name = input("Dataset name: ").strip()
    while not name:
        print("Dataset name cannot be blank.")
        name = input("Dataset name: ").strip()

    rows = read_count("Rows")
    columns = read_count("Columns")
    missing = read_count("Missing cells", maximum=rows * columns)
    return build_summary(
        name, rows, columns, missing, target=target,
        author="Unspecified", source="Manual entry",
        file_format="Unspecified", description="User-supplied counts",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target", type=int, default=DEFAULT_TARGET,
        help="Minimum completeness as a whole percentage (0 to 100, default %(default)s).",
    )
    parser.add_argument(
        "-i", "--interactive", action="store_true",
        help="Prompt for dataset name and counts instead of using the example.",
    )
    args = parser.parse_args()
    if not 0 <= args.target <= 100:
        parser.error("--target must be between 0 and 100")

    if args.interactive:
        try:
            print(interactive_summary(args.target))
        except (EOFError, KeyboardInterrupt):
            parser.exit(1, "\nInput cancelled. No summary generated.\n")
    else:
        print(build_summary(target=args.target, **STUDENT_EXAMPLE))
