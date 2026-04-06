# SLOC Counter — Lightweight Logical Source Lines of Code Tool

A zero-dependency Python CLI tool that counts logical Source Lines of Code (SLOC) from ZIP archives containing source code. Designed for Windows environments with built-in historical run tracking.

---

## Table of Contents

- [Features](#features)
- [Supported Languages](#supported-languages)
- [SLOC Counting Rules](#sloc-counting-rules)
- [Requirements](#requirements)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Usage](#usage)
  - [Count SLOC in a ZIP Archive](#count-sloc-in-a-zip-archive)
  - [View Run History](#view-run-history)
  - [View a Specific Historical Run](#view-a-specific-historical-run)
  - [Clear History](#clear-history)
- [Sample Output](#sample-output)
- [Historical Data Storage](#historical-data-storage)
- [How Counting Works](#how-counting-works)
  - [Python](#python)
  - [JavaScript](#javascript)
  - [CSS](#css)
  - [HTML](#html)
- [Extending Language Support](#extending-language-support)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Features

- **Zero third-party dependencies** — uses only the Python standard library
- **CLI-based** — runs entirely from the command line
- **ZIP input** — accepts a ZIP file containing any folder/file structure
- **Multi-language support** — Python, JavaScript, CSS, and HTML
- **Logical SLOC counting** — excludes blank lines, single-line comments, block comments, and docstrings
- **Per-file detail report** — see counts for every individual source file
- **Per-language summary report** — aggregated totals grouped by language
- **Persistent history** — every run is saved to local disk as JSON for future reference
- **Windows compatible** — no Unix-specific dependencies or system calls

---

## Supported Languages

| Language   | File Extensions |
|------------|-----------------|
| Python     | `.py`           |
| JavaScript | `.js`, `.mjs`   |
| CSS        | `.css`          |
| HTML       | `.html`, `.htm` |

Files with extensions not listed above are silently skipped during analysis.

---

## SLOC Counting Rules

For each supported language, the tool classifies every line into exactly one of three categories:

| Category     | Description                                      |
|--------------|--------------------------------------------------|
| **SLOC**     | A logical line of code (non-blank, non-comment)  |
| **Blank**    | A line that is empty or contains only whitespace |
| **Comment**  | A line that is entirely a comment or docstring   |

Mixed lines (e.g., code followed by an inline comment) are counted as **SLOC**.

Lines where a block comment closes and code follows on the same line are counted as **SLOC**.

---

## Requirements

- **Python 3.6+**
- **Windows OS** (also runs on macOS/Linux without modification)
- No additional packages or `pip install` needed

---

