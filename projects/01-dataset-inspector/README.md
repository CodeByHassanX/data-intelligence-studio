# Dataset Inspector

A Python command-line example for checking how much of a rectangular dataset is populated before analysis. This version uses synthetic metadata and requires no external packages or student records.

## Run

From `projects/01-dataset-inspector` with Python 3.11 or newer, run the example and its checks.

```sh
python src/inspector.py
python tests/check_summary.py
```

Change the example arguments at the bottom of [inspector.py](src/inspector.py) to try another dataset. The format label describes the example. Reading CSV and JSON files is planned for a later milestone.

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
