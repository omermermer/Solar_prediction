#print steps
def print_step(title):
    print()
    print("=" * 50)
    print(title)
    print("=" * 50)
    print()


def print_plot_comment(fig_name, comment):
    """Print a short (max 3 sentences) interpretation right after a figure is
    saved. The comment flows into output.txt -> report.md -> HTML report, so
    every figure carries its own reading guide. Keep comments data-driven
    (f-strings with computed values) so they stay correct on other datasets."""
    import textwrap
    print(f"\n>> Figure comment ({fig_name}):")
    for line in textwrap.wrap(comment, width=90):
        print(f"   {line}")
    print()
