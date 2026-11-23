"""
md_logger.py

Drop this next to your solar_radiation_framework script and import it.
It writes a clean report.md alongside your usual console output, using
DataFrame.to_markdown() for tables (perfectly reliable, unlike parsing
console text after the fact).

Usage in your script:

    from md_logger import MDLogger
    log = MDLogger("report.md")

    log.h1("Solar Radiation Framework — Run Report")

    log.h2("1. Dataset Overview")
    log.text(f"Total rows: {len(df)}")
    log.table(df.describe())          # any DataFrame -> markdown table
    log.numbered_list(df.columns)     # any list -> markdown numbered list

    log.h2("Step 6 — Model Training")
    log.table(results_df)

    log.close()   # call at the very end (or use as a context manager)

Requires: pip install tabulate   (only needed for DataFrame.to_markdown())
"""

import pandas as pd


class MDLogger:
    def __init__(self, path="report.md"):
        self.path = path
        self._f = open(path, "w", encoding="utf-8")

    def h1(self, text):
        self._f.write(f"# {text}\n\n")

    def h2(self, text):
        self._f.write(f"\n## {text}\n\n")

    def h3(self, text):
        self._f.write(f"\n### {text}\n\n")

    def bold(self, text):
        self._f.write(f"**{text}**\n\n")

    def text(self, text):
        self._f.write(f"{text}\n\n")

    def numbered_list(self, items):
        for i, item in enumerate(items, 1):
            self._f.write(f"{i}. {item}\n")
        self._f.write("\n")

    def bullet_list(self, items):
        for item in items:
            self._f.write(f"- {item}\n")
        self._f.write("\n")

    def table(self, df_or_series, index=True):
        """Accepts a DataFrame or Series and writes it as a markdown table."""
        if isinstance(df_or_series, pd.Series):
            df_or_series = df_or_series.to_frame()
        self._f.write(df_or_series.to_markdown(index=index))
        self._f.write("\n\n")

    def dict_table(self, d, headers=("Metric", "Value")):
        """Write a plain dict as a two-column markdown table."""
        df = pd.DataFrame(list(d.items()), columns=list(headers))
        self.table(df, index=False)

    def hr(self):
        self._f.write("\n---\n\n")

    def close(self):
        self._f.close()

    # allow `with MDLogger(...) as log:`
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


from old.output_txt_to_markup import MDLogger
log = MDLogger("report.md")
log.h1("Solar Radiation Framework — Run Report")