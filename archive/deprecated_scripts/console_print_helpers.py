"""
console_print_helpers.py

Small print helpers that format console output so console_to_markdown.py
can parse it perfectly every time. Import these into your pipeline script
and use them instead of raw print() for tables, headers, and key/value pairs.

Requires: pip install tabulate
"""

from tabulate import tabulate


def print_header(text, level="major"):
    """level='major' -> === divider (becomes markdown ---)
       level='minor' -> --- divider (becomes markdown ---)
       Use for section breaks."""
    width = 60
    print()
    if level == "major":
        print("=" * width)
    print(text)
    if level == "major":
        print("=" * width)
    else:
        print("-" * width)
    print()


def print_step(step_number, title):
    """Prints 'STEP N — Title', recognized as an H2 heading."""
    print(f"STEP {step_number} — {title}")


def print_numbered_list(items):
    """items: any iterable of strings, e.g. df.columns"""
    for i, item in enumerate(items, 1):
        print(f"{i}. {item}")
    print()  # blank line so a following table/paragraph isn't swallowed


def print_kv(pairs):
    """
    pairs: dict or list of (label, value) tuples.
    Prints each on its own line as 'label : value', aligned, so the
    key-value block detector picks up the whole group as one table.
    """
    if isinstance(pairs, dict):
        pairs = list(pairs.items())
    max_label_len = max(len(str(label)) for label, _ in pairs)
    for label, value in pairs:
        print(f"{str(label).ljust(max_label_len)} : {value}")
    print()  # blank line so a following table/paragraph isn't swallowed


def print_table(df, index=False):
    """
    Prints a DataFrame using tabulate's 'simple' format (header + dash row
    + data rows) -- this is the ONE format the converter parses perfectly.
    Always use this instead of print(df) / print(df.describe()).
    """
    print(tabulate(df, headers="keys", tablefmt="simple", showindex=index))
    print()  # REQUIRED: without this, the next line gets swallowed as
             # another table row -- the parser only knows a table ended
             # when it hits a blank line.


# ---------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------
if __name__ == "__main__":
    import pandas as pd

    print_step(1, "Dataset Overview")

    print_kv({
        "Rows": "87672 (one per hour, 365*24 -> 8760 rows/year)",
        "Columns": "30 (measured parameters)",
    })

    print_header("Min-max-mean of the important columns", level="minor")
    df = pd.DataFrame({"GHI": [0, 500, 1000], "DNI": [0, 400, 900]})
    print_table(df.describe().reset_index().rename(columns={"index": "stat"}))

    print_numbered_list(["Year", "Month", "Day", "Temperature"])
