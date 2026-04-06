"""
Pretty-print SLOC reports to the terminal.
Uses only built-in Python; no third-party table libraries.
"""


def _pad(text, width, align="left"):
    text = str(text)
    if align == "right":
        return text.rjust(width)
    return text.ljust(width)


def _separator(widths):
    return "+-" + "-+-".join("-" * w for w in widths) + "-+"


def _row(values, widths, aligns):
    cells = []
    for val, w, a in zip(values, widths, aligns):
        cells.append(_pad(val, w, a))
    return "| " + " | ".join(cells) + " |"


# ---------------------------------------------------------------------------
# count command report
# ---------------------------------------------------------------------------

def print_summary_report(file_results, language_summary):
    """Print per-file detail and per-language summary tables."""

    # ---- Per-file table ----
    headers = ["File", "Language", "Total", "SLOC", "Blank", "Comment"]
    aligns = ["left", "left", "right", "right", "right", "right"]

    rows = []
    for fr in sorted(file_results, key=lambda r: r["file"]):
        rows.append([
            fr["file"],
            fr["language"],
            fr["total_lines"],
            fr["sloc"],
            fr["blank_lines"],
            fr["comment_lines"],
        ])

    # Compute column widths
    widths = [len(h) for h in headers]
    for r in rows:
        for i, val in enumerate(r):
            widths[i] = max(widths[i], len(str(val)))
    # Cap file column to 60
    widths[0] = min(widths[0], 60)

    print("=" * 70)
    print("  FILE DETAIL")
    print("=" * 70)
    print(_separator(widths))
    print(_row(headers, widths, aligns))
    print(_separator(widths))
    for r in rows:
        # Truncate long file paths
        fname = str(r[0])
        if len(fname) > 60:
            fname = "..." + fname[-(60 - 3):]
        r[0] = fname
        print(_row(r, widths, aligns))
    print(_separator(widths))

    # ---- Language summary table ----
    print()
    print("=" * 70)
    print("  LANGUAGE SUMMARY")
    print("=" * 70)

    lheaders = ["Language", "Files", "Total", "SLOC", "Blank", "Comment"]
    laligns = ["left", "right", "right", "right", "right", "right"]
    lrows = []
    g_files = g_total = g_sloc = g_blank = g_comment = 0

    for lang in sorted(language_summary.keys()):
        ls = language_summary[lang]
        lrows.append([
            lang, ls["files"], ls["total_lines"],
            ls["sloc"], ls["blank_lines"], ls["comment_lines"],
        ])
        g_files += ls["files"]
        g_total += ls["total_lines"]
        g_sloc += ls["sloc"]
        g_blank += ls["blank_lines"]
        g_comment += ls["comment_lines"]

    lrows.append(["TOTAL", g_files, g_total, g_sloc, g_blank, g_comment])

    lwidths = [len(h) for h in lheaders]
    for r in lrows:
        for i, val in enumerate(r):
            lwidths[i] = max(lwidths[i], len(str(val)))

    print(_separator(lwidths))
    print(_row(lheaders, lwidths, laligns))
    print(_separator(lwidths))
    for r in lrows[:-1]:
        print(_row(r, lwidths, laligns))
    print(_separator(lwidths))
    print(_row(lrows[-1], lwidths, laligns))
    print(_separator(lwidths))


# ---------------------------------------------------------------------------
# history command reports
# ---------------------------------------------------------------------------

def print_history_list(runs):
    """Print a compact list of all historical runs."""
    headers = ["ID", "Timestamp", "ZIP File", "Files", "SLOC"]
    aligns = ["right", "left", "left", "right", "right"]

    rows = []
    for run in runs:
        rows.append([
            run.get("id", "?"),
            run.get("timestamp", "?"),
            run.get("zip_file", "?"),
            run.get("grand_files", 0),
            run.get("grand_sloc", 0),
        ])

    widths = [len(h) for h in headers]
    for r in rows:
        for i, val in enumerate(r):
            widths[i] = max(widths[i], len(str(val)))

    print("=" * 60)
    print("  SLOC HISTORY")
    print("=" * 60)
    print(_separator(widths))
    print(_row(headers, widths, aligns))
    print(_separator(widths))
    for r in rows:
        print(_row(r, widths, aligns))
    print(_separator(widths))
    print(f"\nTotal runs: {len(runs)}")
    print("Use: python sloc_counter.py history --id <ID> for details")


def print_history_detail(run_id, record):
    """Print full detail for a single historical run."""
    print("=" * 70)
    print(f"  HISTORICAL RUN #{run_id}")
    print("=" * 70)
    print(f"  ZIP File  : {record.get('zip_file', '?')}")
    print(f"  Timestamp : {record.get('timestamp', '?')}")
    print(f"  Files     : {record.get('grand_files', 0)}")
    print(f"  Total SLOC: {record.get('grand_sloc', 0)}")
    print()

    lang_summary = record.get("language_summary", {})
    file_results = record.get("file_results", [])

    if lang_summary:
        print_summary_report(file_results, lang_summary)