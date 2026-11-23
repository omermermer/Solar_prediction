#!/usr/bin/env python3
"""
console_to_markdown.py

Converts a plain-text console output file (e.g. output.txt captured from a
Python script) into a formatted Markdown report.

Handles:
  - "====" / "----" divider lines           -> markdown horizontal rules / headers
  - Numbered lists ("  1. Foo")              -> markdown numbered lists
  - Lines ending in ":"                      -> bold "sub-header" line
  - Tabulate-style tables (header + a row
    of dashes aligned under each column,
    e.g. output of `tabulate(df, ...)`)      -> proper markdown tables
  - Plain whitespace-aligned tables (e.g.
    `print(df)` / `df.describe()` output,
    no dash separator row)                   -> proper markdown tables
  - Everything else                          -> passed through as plain text

Usage:
    python console_to_markdown.py output.txt report.md

If no arguments are given, it defaults to output.txt -> report.md in the
current directory.
"""

import re
import sys


DASH_LINE_RE = re.compile(r"^[\s\-=]+$")
NUMBERED_ITEM_RE = re.compile(r"^\s*(\d+)\.\s+(.*\S)\s*$")
MAJOR_DIVIDER_RE = re.compile(r"^=+$")
MINOR_DIVIDER_RE = re.compile(r"^-+$")
# A "dash separator" row used by tabulate, e.g.:  ----------  --------  ---------
TABULATE_SEP_RE = re.compile(r"^(\s*-+\s*)+$")
# A "Label : value" line, e.g.:  "Rows    : 87672   (one per hour ...)"
# or  "  KT minimum     : 0.028  (heavily overcast day)"
KV_LINE_RE = re.compile(r"^(?!\s*\d+\.\s)(.{1,60}?)\s*:\s+(\S.*)$")


def esc(cell):
    """Escape literal '|' characters so they don't break markdown table syntax."""
    return str(cell).replace("|", "\\|")


def split_by_column_spans(line, spans):
    """Slice a line into cells using (start, end) column spans, then strip."""
    cells = []
    for start, end in spans:
        cells.append(line[start:end].strip())
    return cells


def get_dash_spans(dash_line):
    """Find (start, end) spans of each run of dashes in a tabulate separator line."""
    spans = []
    for m in re.finditer(r"-+", dash_line):
        spans.append((m.start(), m.end()))
    return spans


def try_parse_tabulate_table(lines, i):
    """
    Detect a tabulate-style table:
        <header line>
        <dash separator line, dashes grouped per column>
        <data row>
        <data row>
        ...
    Returns (markdown_lines, next_index) or (None, i) if not a match.
    """
    if i + 1 >= len(lines):
        return None, i

    header_line = lines[i]
    sep_line = lines[i + 1]

    if not TABULATE_SEP_RE.match(sep_line) or "-" not in sep_line:
        return None, i
    if not header_line.strip():
        return None, i

    spans = get_dash_spans(sep_line)
    if len(spans) < 2:
        return None, i  # need at least 2 columns to call it a table

    # Extend last span to end-of-line so trailing extra text (e.g. "(±0.0018)")
    # in data rows is captured in the final column.
    spans[-1] = (spans[-1][0], 10_000)

    headers = split_by_column_spans(header_line, spans)

    data_rows = []
    j = i + 2
    while j < len(lines):
        row = lines[j]
        if not row.strip():
            break
        if TABULATE_SEP_RE.match(row):
            break
        data_rows.append(split_by_column_spans(row, spans))
        j += 1

    if not data_rows:
        return None, i

    md = []
    md.append("| " + " | ".join(esc(h) for h in headers) + " |")
    md.append("|" + "|".join(["---"] * len(headers)) + "|")
    for row in data_rows:
        # pad short rows
        while len(row) < len(headers):
            row.append("")
        md.append("| " + " | ".join(esc(c) for c in row) + " |")

    return md, j


GRID_BORDER_RE = re.compile(r"^\+[-+]+\+$")   # e.g.  +-----+--------+
GRID_HEADER_SEP_RE = re.compile(r"^\+[=+]+\+$")  # e.g.  +=====+========+


def try_parse_grid_table(lines, i):
    """
    Detect tabulate's tablefmt="grid" (or "fancy_grid"-alike) output:

        +-----------+---------+
        | No        | Formula |
        +===========+=========+
        | Formula 1 | ...     |
        +-----------+---------+
        | Formula 2 | ...     |
        +-----------+---------+

    Every row is already pipe-delimited, so this just strips the "+"
    border lines and re-joins the content as a standard markdown table.
    Handles tabulate's automatic multi-line cell wrapping (long cell text
    spanning several physical lines before the next border) by joining
    those lines back into one cell.
    Returns (markdown_lines, next_index) or (None, i) if not a match.
    """
    top = lines[i].rstrip("\n").rstrip("\r").strip()
    if not GRID_BORDER_RE.match(top):
        return None, i
    if i + 2 >= len(lines):
        return None, i

    header_line = lines[i + 1].rstrip("\n").rstrip("\r")
    sep_line = lines[i + 2].rstrip("\n").rstrip("\r").strip()
    if not header_line.strip().startswith("|"):
        return None, i
    if not GRID_HEADER_SEP_RE.match(sep_line):
        return None, i

    def split_row(row):
        parts = row.strip().split("|")
        if len(parts) >= 2:
            parts = parts[1:-1]  # drop the empty strings outside the outer pipes
        return [p.strip() for p in parts]

    headers = split_row(header_line)
    ncols = len(headers)
    if ncols < 2:
        return None, i

    j = i + 3
    data_rows = []
    pending_lines = []  # physical lines making up the current logical row

    def flush_pending():
        if not pending_lines:
            return
        merged = [""] * ncols
        for pl in pending_lines:
            cells = split_row(pl)
            for idx in range(min(ncols, len(cells))):
                merged[idx] = (merged[idx] + " " + cells[idx]).strip()
        data_rows.append(merged)
        pending_lines.clear()

    while j < len(lines):
        row_line = lines[j].rstrip("\n").rstrip("\r")
        stripped = row_line.strip()
        if GRID_BORDER_RE.match(stripped) or GRID_HEADER_SEP_RE.match(stripped):
            flush_pending()
            j += 1
            continue
        elif stripped.startswith("|"):
            pending_lines.append(row_line)
            j += 1
        else:
            break  # end of the grid table

    flush_pending()

    if not data_rows:
        return None, i

    md = []
    md.append("| " + " | ".join(esc(h) for h in headers) + " |")
    md.append("|" + "|".join(["---"] * ncols) + "|")
    for row in data_rows:
        while len(row) < ncols:
            row.append("")
        md.append("| " + " | ".join(esc(c) for c in row[:ncols]) + " |")

    return md, j


def try_parse_plain_table(lines, i):
    """
    Detect a plain whitespace-aligned table with NO dash separator, e.g.
    pandas' default print(df) or df.describe() output:

        Metric   Value
        Total     87672
        Feature      10

    Builds two candidate parses and picks whichever looks cleaner:

      Candidate A (token-based): tokenize header + each row on runs of
      2+ spaces (or a single space before a negative number). Reconciles
      row/header length differences of exactly +-1 (a row-label column
      the header doesn't name, e.g. df.describe().T dumps).

      Candidate B (position-based): slice every row at fixed character
      positions derived from the header row's own column layout. This
      is immune to per-row token-count drift caused by two adjacent
      positive numbers merging under a single space (no minus sign to
      trigger the tokenizer's split rule) -- but it assumes no extra
      leading label column, so it's the wrong choice for describe()-style
      dumps.

    Whichever candidate has fewer "problem" cells (empty, or still
    visibly containing two numbers stuck together) wins.
    """
    def tokenize(line):
        # Split on runs of 2+ spaces, OR a single space immediately before
        # a negative number -- fixed-width numeric output often has only
        # ONE space before a negative value (the minus sign eats a char
        # of padding), which would otherwise merge it with the previous
        # column, e.g. "0.10 -23.45" must split into "0.10", "-23.45".
        parts = re.split(r"\s{2,}|\s(?=-\d)", line.strip())
        return [t for t in parts if t != ""]

    header_raw = lines[i].rstrip("\n").rstrip("\r")
    header_tokens = tokenize(header_raw)
    if len(header_tokens) < 2:
        return None, i
    if any("=" in t for t in header_tokens):
        # Looks like a formula/assignment line (e.g. "cos(zenith) = cos(...)")
        # rather than a table header -- real column names don't contain "=".
        return None, i

    j = i + 1
    raw_rows = []
    while j < len(lines):
        raw = lines[j].rstrip("\n").rstrip("\r")
        if not raw.strip():
            break
        # A line that tokenizes to fewer than 2 pieces doesn't look like a
        # table row (e.g. an ordinary prose sentence) -- stop the table
        # here rather than swallowing unrelated paragraphs that follow.
        if len(tokenize(raw)) < 2:
            break
        raw_rows.append(raw)
        j += 1

    if len(raw_rows) < 2:
        return None, i  # too few rows to be confident it's a table

    header_len = len(header_tokens)

    # --- Candidate A: token-based, reconciling a +-1 row/header length diff
    tok_rows = [tokenize(r) for r in raw_rows]
    row_lens = {len(r) for r in tok_rows}
    candidate_a = None
    if len(row_lens) == 1:
        row_len = row_lens.pop()
        diff = row_len - header_len
        if diff == 0:
            candidate_a = (header_tokens, tok_rows)
        elif diff == 1:
            candidate_a = ([""] + header_tokens, tok_rows)
        elif diff == -1:
            candidate_a = (header_tokens, [r + [""] for r in tok_rows])

    # --- Candidate B: position-based, sliced at header column boundaries
    candidate_b = None
    matches = list(re.finditer(r"\S+(?:\s\S+)*", header_raw))
    if len(matches) == header_len:
        spans = []
        prev_end = 0
        for idx, m in enumerate(matches):
            end = m.end() if idx < len(matches) - 1 else 100_000
            spans.append((prev_end, end))
            prev_end = m.end()
        pos_rows = [[r[s:e].strip() for s, e in spans] for r in raw_rows]
        candidate_b = (header_tokens, pos_rows)

    def score(candidate):
        """Lower is better. Counts empty cells and cells that still look
        like two numbers stuck together (a merge that wasn't resolved)."""
        if candidate is None:
            return None
        cand_headers, cand_rows = candidate
        ncols = len(cand_headers)
        problems = 0
        for row in cand_rows:
            for idx in range(ncols):
                cell = row[idx] if idx < len(row) else ""
                if cell == "":
                    problems += 1
                elif re.search(r"\d[.,]?\d*\s+-?\d", cell):
                    problems += 1
        return problems

    score_a = score(candidate_a)
    score_b = score(candidate_b)

    if score_a is None and score_b is None:
        return None, i
    if score_b is not None and (score_a is None or score_b < score_a):
        headers, rows = candidate_b
    else:
        headers, rows = candidate_a

    ncols = len(headers)
    md = []
    md.append("| " + " | ".join(esc(h) for h in headers) + " |")
    md.append("|" + "|".join(["---"] * ncols) + "|")
    for row in rows:
        while len(row) < ncols:
            row.append("")
        md.append("| " + " | ".join(esc(c) for c in row[:ncols]) + " |")

    return md, j


def try_parse_keyvalue_block(lines, i):
    """
    Detect a run of 2+ consecutive "Label : value" lines, e.g.:

        Rows    : 87672   (one per hour 365*24 -> 8,760 rows for a full year)
        Columns : 30      (measured parameters)

    or:

        Number of days : 3653
        KT minimum     : 0.028  (heavily overcast day)
        KT maximum     : 0.795  (very clear day)
        KT annual mean : 0.533

    These aren't whitespace-aligned columns (so try_parse_plain_table misses
    them) -- each line is its own "label : value" pair. Converts the whole
    run into a 2-column markdown table.
    Returns (markdown_lines, next_index) or (None, i) if not a match.
    """
    rows = []
    j = i
    while j < len(lines):
        line = lines[j].rstrip("\n")
        if not line.strip():
            break
        m = KV_LINE_RE.match(line)
        if not m:
            break
        label = m.group(1).strip()
        value = m.group(2).strip()
        rows.append((label, value))
        j += 1

    if len(rows) < 2:
        return None, i  # require at least 2 lines to call it a block

    md = ["| Metric | Value |", "|---|---|"]
    for label, value in rows:
        label = label.replace("|", "\\|")
        value = value.replace("|", "\\|")
        md.append(f"| {label} | {value} |")

    return md, j


def convert(lines):
    out = []
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        line = raw.rstrip("\n")
        stripped = line.strip()

        # Blank line
        if not stripped:
            out.append("")
            i += 1
            continue

        # Major divider "=======" -> horizontal rule
        if MAJOR_DIVIDER_RE.match(stripped):
            out.append("\n---\n")
            i += 1
            continue

        # Minor divider "-------" (not part of a table) -> horizontal rule
        if MINOR_DIVIDER_RE.match(stripped):
            out.append("\n---\n")
            i += 1
            continue

        # Try "Label : value" block (2+ consecutive lines)
        table_md, next_i = try_parse_keyvalue_block(lines, i)
        if table_md:
            out.append("")
            out.extend(table_md)
            out.append("")
            i = next_i
            continue

        # Try grid-style tabulate table (tablefmt="grid")
        table_md, next_i = try_parse_grid_table(lines, i)
        if table_md:
            out.append("")
            out.extend(table_md)
            out.append("")
            i = next_i
            continue

        # Try tabulate-style table (header + dash row + data)
        table_md, next_i = try_parse_tabulate_table(lines, i)
        if table_md:
            out.append("")
            out.extend(table_md)
            out.append("")
            i = next_i
            continue

        # Try plain whitespace-aligned table
        table_md, next_i = try_parse_plain_table(lines, i)
        if table_md:
            out.append("")
            out.extend(table_md)
            out.append("")
            i = next_i
            continue

        # Numbered list item
        m = NUMBERED_ITEM_RE.match(line)
        if m:
            out.append(f"{m.group(1)}. {m.group(2)}")
            i += 1
            continue

        # Sub-header: short line ending in ":"
        if stripped.endswith(":") and len(stripped) < 80:
            out.append(f"\n**{stripped}**\n")
            i += 1
            continue

        # STEP markers -> H2 headers
        if re.match(r"^STEP\s+\d+", stripped, re.IGNORECASE):
            out.append(f"\n## {stripped}\n")
            i += 1
            continue

        # Default: plain text line
        out.append(stripped)
        i += 1

    return "\n".join(out)


def convert_file(src="output.txt", dst="report.md"):
    """
    Convert a console-output text file into a Markdown report.
    Import this into another script and call it directly, e.g.:

        from console_to_markdown import convert_file
        convert_file("output.txt", "report.md")

    Returns the destination path.
    """
    with open(src, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    md_text = convert(lines)

    with open(dst, "w", encoding="utf-8") as f:
        f.write("# Console Output Report\n\n")
        f.write(md_text)
        f.write("\n")

    return dst


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "output.txt"
    dst = sys.argv[2] if len(sys.argv) > 2 else "report.md"
    convert_file(src, dst)
    print(f"Converted '{src}' -> '{dst}'")


if __name__ == "__main__":
    main()
