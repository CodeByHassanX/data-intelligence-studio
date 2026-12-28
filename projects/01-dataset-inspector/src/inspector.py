"""Summarize dataset metadata without reading the underlying records."""


def build_summary(name, rows, columns, missing_cells, *, author, source, file_format, description):
    """Return a text report for a rectangular dataset with integer counts."""
    for count in (rows, columns, missing_cells):
        if type(count) is not int or count < 0:
            raise ValueError("Dimensions and missing cells must be non-negative integers.")

    total_cells = rows * columns
    if missing_cells > total_cells:
        raise ValueError("Missing cells cannot exceed total cells.")
    available_cells = total_cells - missing_cells

    # Empty tables have no denominator for either percentage.
    if total_cells == 0:
        missing_rate = completeness = rating = "N/A"
    else:
        missing_rate = f"{missing_cells / total_cells:.2%}"
        completeness = f"{available_cells / total_cells:.2%}"

        # Compare exact counts so rounding for display cannot promote a rating.
        if available_cells * 100 >= 95 * total_cells:
            rating = "Excellent"
        elif available_cells * 100 >= 80 * total_cells:
            rating = "Good"
        elif available_cells * 100 >= 60 * total_cells:
            rating = "Moderate"
        else:
            rating = "Poor"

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
        "\nESTIMATED STORAGE (8 bytes per cell)\n"
        f"{estimated_bytes:,} bytes | {estimated_bytes / 1000:,.2f} kB | "
        f"{estimated_bytes / 1_000_000:,.3f} MB"
    )


if __name__ == "__main__":
    print(build_summary(
        name="Student Performance",
        rows=1000,
        columns=12,
        missing_cells=240,
        author="Data Intelligence Studio",
        source="Synthetic example",
        file_format="CSV (illustrative)",
        description="Example dimensions and missing counts for a student results table.",
    ))
