# Dataset Inspector

A Python command-line example for checking how much of a rectangular dataset is populated before analysis. It accepts manually entered counts or a synthetic example and requires no external packages or student records.

## Run

From `projects/01-dataset-inspector` with Python 3.11 or newer, run the example and its checks.

```sh
python src/inspector.py
python tests/check_summary.py
```

## Inspect columns and sample records

The built-in Student Performance example displays up to three synthetic records. Each line shows one field, with values in sample order. For example, `90 | N/A | 70` means the second record has no art score. Zero and `False` remain visible.

In [inspector.py](src/inspector.py), the dataset dictionary combines full-table metadata with an ordered tuple of column names and a list of record dictionaries. The inspector compares sets of keys to validate each record, then iterates over the declared columns to keep the display order consistent.

When calling `build_summary`, supply optional `column_names` and `sample_records` together to display a preview. Names must be unique, nonblank strings matching the declared column count. Each record must contain exactly those keys. Use `None` for a missing value. Passing names alone displays just the headers.

The preview illustrates the structure. Completeness and storage estimates still use the supplied full-table counts. Interactive mode accepts counts only and omits the preview.

## Inspect your own counts

Run the interactive mode with the default 95% target or supply a custom target.

```sh
python src/inspector.py --interactive
python src/inspector.py -i --target 90
```

Enter a dataset name, row count, column count, and missing cell count. For example, enter **Survey**, **10**, **5**, and **8**. At 90% completeness, 45 of the 50 cells must be populated. With 42 populated, the report shows 3 corrections needed.

A blank name, a negative or non-integer count, or more missing cells than the table contains triggers a retry for that field. If either dimension is zero, enter zero missing cells. Press Ctrl+C to cancel. The tool only uses the supplied metadata and does not open or save a dataset.

## Set a completeness target

The default target is 95%. Use a whole percentage from 0 through 100 to choose a different minimum.

```sh
python src/inspector.py --target 99
```

The example already meets 95%. At 99%, the table needs 11,880 populated cells. With 11,760 available, the minimum correction count is **120**.

The inspector rounds the required number of populated cells up, then subtracts the available count. It reports zero when the target is met and `N/A` for an empty table. The target is independent of the descriptive rating. Each correction assumes one missing cell can be filled with a verified value. The tool does not change the dataset.

## Interpret the summary

The Student Performance example has 1,000 rows and 12 columns. Of 12,000 cells, 240 are missing and 11,760 are available. Missing data is 2.00% and completeness is 98.00%.

- Multiply rows by columns to get total cells. Subtract missing cells to get available cells.
- Divide each count by the total to get its proportion. Python's `:.2%` format displays that proportion as a percentage with two decimal places.
- A zero dimension makes the percentages and rating undefined. The report displays `N/A`. Counts must be non-negative integers and missing cells cannot exceed the total.
- The illustrative rating uses the unrounded proportion. Excellent begins at 95%, Good at 80%, Moderate at 60%, and Poor covers lower values. A populated cell can still contain an incorrect value.
- At eight bytes per cell the estimate is 96,000 bytes, or 96.00 kB and 0.096 MB using decimal units. Text lengths, data types, compression and storage overhead affect actual size.

The calculation lives in `build_summary` so tests can supply different counts. The main guard runs the example only when the script is executed directly.
