"""
Language-specific logical SLOC counting logic.
Supports: Python, JavaScript, CSS, HTML.

Each counter returns: (total_lines, sloc, blank_lines, comment_lines)
"""

SUPPORTED_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".css": "CSS",
    ".html": "HTML",
    ".htm": "HTML",
}


def count_sloc_for_file(content, language):
    """
    Dispatch to the correct language counter.
    Returns (total_lines, sloc, blank_lines, comment_lines).
    """
    counter = _COUNTERS.get(language)
    if counter is None:
        raise ValueError(f"Unsupported language: {language}")
    return counter(content)


# ---------------------------------------------------------------------------
# Python counter
# ---------------------------------------------------------------------------

def _count_python(content):
    lines = content.splitlines()
    total = len(lines)
    blank = 0
    comment = 0
    sloc = 0
    in_docstring = False
    docstring_char = None

    for line in lines:
        stripped = line.strip()

        # --- inside a docstring ---
        if in_docstring:
            comment += 1
            if docstring_char in stripped and stripped.endswith(docstring_char):
                # Check it's not just the opening on its own line counted twice
                # Count occurrences after the first character to detect closing
                test = stripped
                # if the line is ONLY the closing delimiter, or ends with it
                count_delim = test.count(docstring_char)
                # A line that is just '"""' or ends with '"""' closes it
                if count_delim >= 1:
                    in_docstring = False
                    docstring_char = None
            continue

        # --- blank line ---
        if not stripped:
            blank += 1
            continue

        # --- single-line comment ---
        if stripped.startswith("#"):
            comment += 1
            continue

        # --- docstring open ---
        if _python_docstring_open(stripped):
            delim = '"""' if '"""' in stripped else "'''"
            # Check if it opens and closes on the same line
            after_open = stripped.split(delim, 1)[1] if delim in stripped else ""
            remaining = after_open
            if delim in remaining:
                # single-line docstring like: """some text"""
                comment += 1
                continue
            else:
                in_docstring = True
                docstring_char = delim
                comment += 1
                continue

        # --- code line ---
        sloc += 1

    return total, sloc, blank, comment


def _python_docstring_open(stripped):
    """Detect lines that open a Python docstring."""
    for delim in ('"""', "'''"):
        if delim in stripped:
            # If the line starts with the delimiter, or it's like: var = """
            idx = stripped.index(delim)
            before = stripped[:idx].rstrip()
            # Accept if line starts with delim or has an assignment before it
            if before == "" or before.endswith("=") or before.endswith(":"):
                # Make sure it's not a complete string in an expression
                count = stripped.count(delim)
                if count == 1:
                    return True  # opens but doesn't close
                if count == 2:
                    # opens and closes on the same line — still a docstring line
                    return True
    return False


# ---------------------------------------------------------------------------
# JavaScript counter
# ---------------------------------------------------------------------------

def _count_javascript(content):
    lines = content.splitlines()
    total = len(lines)
    blank = 0
    comment = 0
    sloc = 0
    in_block_comment = False

    for line in lines:
        stripped = line.strip()

        if in_block_comment:
            comment += 1
            if "*/" in stripped:
                in_block_comment = False
                # Check if there's code after the closing */
                after = stripped.split("*/", 1)[1].strip()
                if after and not after.startswith("//"):
                    # This line has code after the block comment ends
                    # We already counted it as comment; re-classify
                    comment -= 1
                    sloc += 1
            continue

        if not stripped:
            blank += 1
            continue

        # Full-line block comment open+close: /* ... */
        if stripped.startswith("/*") and "*/" in stripped:
            comment += 1
            after = stripped.split("*/", 1)[1].strip()
            if after and not after.startswith("//"):
                comment -= 1
                sloc += 1
            continue

        if stripped.startswith("/*"):
            comment += 1
            in_block_comment = True
            continue

        if stripped.startswith("//"):
            comment += 1
            continue

        sloc += 1

    return total, sloc, blank, comment


# ---------------------------------------------------------------------------
# CSS counter
# ---------------------------------------------------------------------------

def _count_css(content):
    lines = content.splitlines()
    total = len(lines)
    blank = 0
    comment = 0
    sloc = 0
    in_block_comment = False

    for line in lines:
        stripped = line.strip()

        if in_block_comment:
            comment += 1
            if "*/" in stripped:
                in_block_comment = False
                after = stripped.split("*/", 1)[1].strip()
                if after:
                    comment -= 1
                    sloc += 1
            continue

        if not stripped:
            blank += 1
            continue

        if stripped.startswith("/*") and "*/" in stripped:
            comment += 1
            after = stripped.split("*/", 1)[1].strip()
            if after:
                comment -= 1
                sloc += 1
            continue

        if stripped.startswith("/*"):
            comment += 1
            in_block_comment = True
            continue

        sloc += 1

    return total, sloc, blank, comment


# ---------------------------------------------------------------------------
# HTML counter
# ---------------------------------------------------------------------------

def _count_html(content):
    lines = content.splitlines()
    total = len(lines)
    blank = 0
    comment = 0
    sloc = 0
    in_comment = False

    for line in lines:
        stripped = line.strip()

        if in_comment:
            comment += 1
            if "-->" in stripped:
                in_comment = False
                after = stripped.split("-->", 1)[1].strip()
                if after:
                    comment -= 1
                    sloc += 1
            continue

        if not stripped:
            blank += 1
            continue

        if stripped.startswith("<!--") and "-->" in stripped:
            comment += 1
            after = stripped.split("-->", 1)[1].strip()
            if after:
                comment -= 1
                sloc += 1
            continue

        if stripped.startswith("<!--"):
            comment += 1
            in_comment = True
            continue

        sloc += 1

    return total, sloc, blank, comment


# ---------------------------------------------------------------------------
# Dispatch table
# ---------------------------------------------------------------------------

_COUNTERS = {
    "Python": _count_python,
    "JavaScript": _count_javascript,
    "CSS": _count_css,
    "HTML": _count_html,
}