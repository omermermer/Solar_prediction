#!/usr/bin/env python3
"""
report_to_html.py

Converts the pipeline's Markdown report (produced by console_to_markdown.py)
into a single self-contained tabbed HTML report:

  - First tab "Formulas": all formulas used by the pipeline (delta, Ho, KT,
    R2, MAE, MSE, RMSE, MASE) rendered with MathJax (LaTeX quality).
  - One tab per pipeline STEP: the report is split on "## STEP N ... starts"
    headers; sections sharing the same major step number (e.g. STEP 5 and
    STEP 5.6) are merged into one tab. Any content before the first STEP
    header is prepended to the first step's tab.
  - Every PNG in the plots directory is embedded inline as base64
    (data: URI), so the resulting HTML file is fully portable — it can be
    copied/emailed on its own and the figures still display.
    PNGs are assigned to tabs by filename pattern (Step_1_* -> STEP 1,
    Step_2_* -> STEP 2, hybrid_* -> STEP 5, shap_* -> STEP 8); anything
    unmatched goes to an "Other Figures" tab.
  - Standalone HTML outputs in the plots dir (e.g. SHAP force plots saved
    as .html) are added as relative links, not embedded.

Usage:
    from utils.report_to_html import convert_file
    convert_file("outputs/reports/report.md", "outputs/plots",
                 "outputs/reports/Report_NewOrleans_web.html",
                 city="NewOrleans")
"""

import base64
import html
import os
import re
import glob


# "## STEP 5 starts. ..." / "## Step 8 starts"  -> major step number 5 / 8.
# Only "starts" headers open a new tab; "finished" headers stay inside the
# current tab as ordinary sub-headers (the console log prints them out of
# order, so they are useless as section boundaries).
STEP_START_RE = re.compile(r"^##\s*STEP\s*(\d+)(?:\.\d+)?\b.*\bstarts\b", re.IGNORECASE)

# Filename pattern -> major step number, for assigning figures to tabs.
FIGURE_STEP_PATTERNS = [
    (re.compile(r"^hybrid_", re.IGNORECASE), 5),
    (re.compile(r"^shap_", re.IGNORECASE), 8),
]

# Generic "Step_N_..." / "Step_N.png" filenames map to STEP N dynamically,
# so newly added figures land on the right tab without touching this file.
FIGURE_STEP_GENERIC_RE = re.compile(r"^Step_(\d+)", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Markdown (the constrained subset console_to_markdown.py emits) -> HTML
# ---------------------------------------------------------------------------

TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|[\s:\-|]+\|\s*$")
NUMBERED_RE = re.compile(r"^(\d+)\.\s+(.*)$")
BOLD_LINE_RE = re.compile(r"^\*\*(.+)\*\*$")


def md_to_html(md_lines):
    """Convert a section of report.md lines into HTML. The input only ever
    contains: '## ' headers, '**bold**' sub-headers, '|' tables, numbered
    lists, '---' rules, and plain text — so a small hand-rolled converter
    is enough and avoids an external markdown dependency."""
    out = []
    i = 0
    n = len(md_lines)
    while i < n:
        line = md_lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "---":
            out.append("<hr>")
            i += 1
            continue

        if stripped.startswith("## "):
            out.append(f"<h2>{html.escape(stripped[3:])}</h2>")
            i += 1
            continue

        m = BOLD_LINE_RE.match(stripped)
        if m:
            out.append(f"<h3>{html.escape(m.group(1))}</h3>")
            i += 1
            continue

        # Table: consecutive '|'-delimited lines; the '---' separator row is skipped.
        if TABLE_ROW_RE.match(stripped):
            rows = []
            while i < n and TABLE_ROW_RE.match(md_lines[i].strip()):
                row = md_lines[i].strip()
                if not TABLE_SEP_RE.match(row):
                    cells = [c.strip() for c in row.strip("|").split("|")]
                    rows.append(cells)
                i += 1
            if rows:
                out.append("<table>")
                out.append("<thead><tr>"
                           + "".join(f"<th>{html.escape(c)}</th>" for c in rows[0])
                           + "</tr></thead>")
                out.append("<tbody>")
                for r in rows[1:]:
                    out.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>")
                out.append("</tbody></table>")
            continue

        # Numbered list: group consecutive "N. item" lines into one <ol>.
        if NUMBERED_RE.match(stripped):
            items = []
            while i < n and NUMBERED_RE.match(md_lines[i].strip()):
                items.append(NUMBERED_RE.match(md_lines[i].strip()).group(2))
                i += 1
            out.append("<ol>")
            out.extend(f"<li>{html.escape(it)}</li>" for it in items)
            out.append("</ol>")
            continue

        out.append(f"<p>{html.escape(stripped)}</p>")
        i += 1

    return "\n".join(out)


# ---------------------------------------------------------------------------
# Split report.md into per-step sections
# ---------------------------------------------------------------------------

def split_into_steps(md_lines):
    """Return an ordered dict-like list [(step_number, [lines]), ...].
    Sections sharing the same major step number are merged. Content before
    the first STEP header is prepended to the first section found."""
    sections = []           # list of (step_no, lines)
    preamble = []
    current = None          # (step_no, lines) currently being filled

    for line in md_lines:
        m = STEP_START_RE.match(line.strip())
        if m:
            step_no = int(m.group(1))
            # Reuse an existing section with the same major number (merges
            # e.g. STEP 5 and STEP 5.6 into a single tab).
            current = next((s for s in sections if s[0] == step_no), None)
            if current is None:
                current = (step_no, [])
                sections.append(current)
            current[1].append(line)
        elif current is not None:
            current[1].append(line)
        else:
            preamble.append(line)

    if sections and preamble:
        sections[0][1][:0] = preamble
    return sections


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_step(filename):
    """Which tab (major step number) a figure belongs to; None -> 'Other'."""
    m = FIGURE_STEP_GENERIC_RE.match(filename)
    if m:
        return int(m.group(1))
    for pattern, step_no in FIGURE_STEP_PATTERNS:
        if pattern.match(filename):
            return step_no
    return None


def figure_title(filename):
    """Human-readable caption derived from the file name."""
    return os.path.splitext(filename)[0].replace("_", " ")


def embed_png(path):
    """Return an <figure> block with the PNG base64-embedded as a data URI,
    so the report stays a single portable file."""
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    caption = html.escape(figure_title(os.path.basename(path)))
    return (f'<figure><img src="data:image/png;base64,{b64}" alt="{caption}">'
            f"<figcaption>{caption}</figcaption></figure>")


def collect_figures(plots_dir):
    """Map step number -> list of HTML snippets (embedded PNGs + links to
    standalone HTML plots). Unmatched figures land under key None."""
    figures = {}
    for path in sorted(glob.glob(os.path.join(plots_dir, "*.png"))):
        figures.setdefault(figure_step(os.path.basename(path)), []).append(embed_png(path))
    for path in sorted(glob.glob(os.path.join(plots_dir, "*.html"))):
        name = os.path.basename(path)
        # Relative link from outputs/reports/ to outputs/plots/ — standalone
        # interactive plots (e.g. SHAP force HTML) are linked, not embedded.
        rel = "../plots/" + name
        snippet = (f'<p class="plot-link">Interactive plot: '
                   f'<a href="{html.escape(rel)}">{html.escape(name)}</a></p>')
        figures.setdefault(figure_step(name), []).append(snippet)
    return figures


# ---------------------------------------------------------------------------
# Formulas tab (static LaTeX; must stay in sync with main.py STEP 2 / STEP 5.1)
# ---------------------------------------------------------------------------

FORMULAS_HTML = r"""
<h2>Formulas used in the pipeline</h2>

<h3>1. Solar declination angle (&delta;) — STEP 2</h3>
<p>$$ \delta = 23.45 \cdot \sin\!\left( \frac{360}{365}\,(284 + n) \right) \quad [^\circ], \qquad n = \text{day of year (1–365)} $$</p>

<h3>2. Extraterrestrial irradiance (H<sub>o</sub>) — STEP 2</h3>
<p>$$ G_{sc} = 1367 \ \text{W/m}^2 \quad \text{(solar constant)} $$</p>
<p>$$ \cos\theta_z = \max\bigl(\cos(\text{Solar Zenith Angle}),\, 0\bigr) $$</p>
<p>$$ H_{o,\text{hourly}} = G_{sc} \left( 1 + 0.033 \cos\!\frac{360\,n}{365} \right) \cos\theta_z \quad [\text{W/m}^2] $$</p>
<p>$$ H_{o,\text{daily}} = \frac{1}{1000} \sum_{h=1}^{24} H_{o,\text{hourly}} \quad [\text{kWh/m}^2], \qquad \text{GHI}_{\text{daily}} = \frac{1}{1000} \sum_{h=1}^{24} \text{GHI}_h \quad [\text{kWh/m}^2] $$</p>

<h3>3. Daily clearness index (K<sub>T</sub>) — STEP 2</h3>
<p>$$ K_T = \frac{\text{GHI}_{\text{daily}}}{H_{o,\text{daily}}}, \qquad K_T \in [0,\, 1.5] \ \text{(clipped)} $$</p>
<p>K<sub>T</sub> close to 1: very clear sky. K<sub>T</sub> close to 0: heavily overcast.</p>

<h3>4. Evaluation metrics — STEP 5/6</h3>
<p>$$ R^2 = 1 - \frac{\sum_i (y_i - \hat{y}_i)^2}{\sum_i (y_i - \bar{y})^2} $$</p>
<p>$$ \text{MAE} = \frac{1}{N} \sum_i |y_i - \hat{y}_i|, \qquad \text{MSE} = \frac{1}{N} \sum_i (y_i - \hat{y}_i)^2, \qquad \text{RMSE} = \sqrt{\text{MSE}} $$</p>
<p>$$ \text{MASE} = \frac{ \frac{1}{N} \sum_i |y_i - \hat{y}_i| }{ \frac{1}{N-m} \sum_{t=m+1}^{N} |y_t - y_{t-m}| }, \qquad m = 24 \ \text{(hourly)}, \ \ m = 365 \ \text{(daily)} $$</p>
<p>MASE &lt; 1 means the model beats a naive seasonal forecast. For single-year daily
datasets the naive seasonal difference is empty, so daily MASE returns NaN — this is
expected behaviour.</p>
"""


# ---------------------------------------------------------------------------
# HTML shell (tabs, CSS, MathJax)
# ---------------------------------------------------------------------------

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js" async></script>
<style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; margin: 0; background: #f5f6f8; color: #222; }}
  header {{ background: #14406e; color: #fff; padding: 18px 28px; }}
  header h1 {{ margin: 0; font-size: 1.4em; }}
  .tabs {{ display: flex; flex-wrap: wrap; gap: 4px; padding: 10px 20px 0 20px; background: #14406e; }}
  .tabs button {{ border: none; padding: 9px 18px; cursor: pointer; font-size: 0.95em;
                  background: #2a5a92; color: #fff; border-radius: 6px 6px 0 0; }}
  .tabs button.active {{ background: #f5f6f8; color: #14406e; font-weight: bold; }}
  .tab-content {{ display: none; max-width: 1100px; margin: 0 auto; padding: 24px 32px 60px 32px; }}
  .tab-content.active {{ display: block; }}
  h2 {{ color: #14406e; border-bottom: 2px solid #d0d7e2; padding-bottom: 4px; }}
  h3 {{ color: #2a5a92; }}
  table {{ border-collapse: collapse; margin: 12px 0; background: #fff; font-size: 0.9em; }}
  th, td {{ border: 1px solid #c9d2de; padding: 5px 10px; text-align: left; }}
  th {{ background: #e5ebf3; }}
  hr {{ border: none; border-top: 1px solid #d0d7e2; margin: 18px 0; }}
  figure {{ margin: 22px 0; text-align: center; }}
  figure img {{ max-width: 100%; border: 1px solid #d0d7e2; background: #fff; }}
  figcaption {{ font-size: 0.85em; color: #555; margin-top: 6px; }}
  p {{ line-height: 1.45; }}
</style>
</head>
<body>
<header><h1>{title}</h1></header>
<nav class="tabs">
{tab_buttons}
</nav>
{tab_divs}
<script>
function showTab(id, btn) {{
  document.querySelectorAll('.tab-content').forEach(d => d.classList.remove('active'));
  document.querySelectorAll('.tabs button').forEach(b => b.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  btn.classList.add('active');
}}
</script>
</body>
</html>
"""


def convert_file(md_src="outputs/reports/report.md",
                 plots_dir="outputs/plots",
                 dst="outputs/reports/Report_web.html",
                 city="NewOrleans"):
    """Build the tabbed HTML report from report.md + the plots directory.
    Import this into main.py and call it as STEP 10. Returns dst."""
    with open(md_src, "r", encoding="utf-8", errors="replace") as f:
        md_lines = f.read().splitlines()

    sections = split_into_steps(md_lines)
    figures = collect_figures(plots_dir)

    # Assemble tabs: Formulas first, then one tab per step, then Other Figures.
    tabs = [("Formulas", FORMULAS_HTML)]
    for step_no, lines in sections:
        body = md_to_html(lines)
        if step_no in figures:
            body += "\n<h3>Figures</h3>\n" + "\n".join(figures.pop(step_no))
        tabs.append((f"STEP {step_no}", body))
    if None in figures:
        tabs.append(("Other Figures", "\n".join(figures.pop(None))))
    # Figures mapped to a step that produced no report section still get shown.
    for step_no in sorted(k for k in figures):
        tabs.append((f"STEP {step_no} Figures", "\n".join(figures[step_no])))

    buttons = []
    divs = []
    for idx, (label, body) in enumerate(tabs):
        tab_id = f"tab{idx}"
        active = " active" if idx == 0 else ""
        buttons.append(f'<button class="{active.strip()}" '
                       f"onclick=\"showTab('{tab_id}', this)\">{html.escape(label)}</button>")
        divs.append(f'<div id="{tab_id}" class="tab-content{active}">\n{body}\n</div>')

    page = PAGE_TEMPLATE.format(
        title=f"Solar Radiation ML Pipeline Report — {city}",
        tab_buttons="\n".join(buttons),
        tab_divs="\n".join(divs),
    )

    with open(dst, "w", encoding="utf-8") as f:
        f.write(page)
    return dst


if __name__ == "__main__":
    import sys
    src = sys.argv[1] if len(sys.argv) > 1 else "outputs/reports/report.md"
    plots = sys.argv[2] if len(sys.argv) > 2 else "outputs/plots"
    out = sys.argv[3] if len(sys.argv) > 3 else "outputs/reports/Report_web.html"
    print(f"Converted -> '{convert_file(src, plots, out)}'")
