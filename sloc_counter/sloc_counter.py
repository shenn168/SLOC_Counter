#!/usr/bin/env python3
"""
Lightweight Logical SLOC Counter CLI Tool
Supports: Python, JavaScript, HTML, CSS
Accepts ZIP files containing source code.
Stores historical results to local disk as JSON.

Usage:
    python sloc_counter.py count <path_to_zip>
    python sloc_counter.py history
    python sloc_counter.py history --clear
    python sloc_counter.py history --id <run_id>
"""

import sys
import os
import zipfile
import tempfile
import shutil
import argparse
from datetime import datetime

from counters import count_sloc_for_file, SUPPORTED_EXTENSIONS
from history import HistoryManager
from report import print_summary_report, print_history_list, print_history_detail


def extract_zip(zip_path, dest_dir):
    """Extract a ZIP file to a destination directory."""
    if not os.path.isfile(zip_path):
        print(f"Error: File not found: {zip_path}")
        sys.exit(1)
    if not zipfile.is_zipfile(zip_path):
        print(f"Error: Not a valid ZIP file: {zip_path}")
        sys.exit(1)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest_dir)


def walk_and_count(root_dir):
    """
    Walk the extracted directory tree, count SLOC for each supported file.
    Returns a list of per-file result dicts and a language summary dict.
    """
    file_results = []
    language_summary = {}

    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            ext = os.path.splitext(filename)[1].lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue

            filepath = os.path.join(dirpath, filename)
            relative_path = os.path.relpath(filepath, root_dir)

            try:
                with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
            except (IOError, OSError) as e:
                print(f"Warning: Could not read {relative_path}: {e}")
                continue

            language = SUPPORTED_EXTENSIONS[ext]
            total_lines, sloc, blank_lines, comment_lines = count_sloc_for_file(
                content, language
            )

            file_result = {
                "file": relative_path,
                "language": language,
                "total_lines": total_lines,
                "sloc": sloc,
                "blank_lines": blank_lines,
                "comment_lines": comment_lines,
            }
            file_results.append(file_result)

            if language not in language_summary:
                language_summary[language] = {
                    "files": 0,
                    "total_lines": 0,
                    "sloc": 0,
                    "blank_lines": 0,
                    "comment_lines": 0,
                }
            language_summary[language]["files"] += 1
            language_summary[language]["total_lines"] += total_lines
            language_summary[language]["sloc"] += sloc
            language_summary[language]["blank_lines"] += blank_lines
            language_summary[language]["comment_lines"] += comment_lines

    return file_results, language_summary


def cmd_count(args):
    """Handle the 'count' subcommand."""
    zip_path = os.path.abspath(args.zip_file)
    tmp_dir = tempfile.mkdtemp(prefix="sloc_")

    try:
        print(f"Extracting: {zip_path}")
        extract_zip(zip_path, tmp_dir)

        print("Counting SLOC...\
")
        file_results, language_summary = walk_and_count(tmp_dir)

        if not file_results:
            print("No supported source files found in the archive.")
            return

        print_summary_report(file_results, language_summary)

        # Build the run record
        grand_sloc = sum(lang["sloc"] for lang in language_summary.values())
        grand_total = sum(lang["total_lines"] for lang in language_summary.values())
        grand_files = sum(lang["files"] for lang in language_summary.values())

        run_record = {
            "zip_file": os.path.basename(zip_path),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "grand_total_lines": grand_total,
            "grand_sloc": grand_sloc,
            "grand_files": grand_files,
            "language_summary": language_summary,
            "file_results": file_results,
        }

        history_mgr = HistoryManager()
        run_id = history_mgr.save_run(run_record)
        print(f"\nResults saved to history. Run ID: {run_id}")
        print(f"History file: {history_mgr.history_file}")

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def cmd_history(args):
    """Handle the 'history' subcommand."""
    history_mgr = HistoryManager()

    if args.clear:
        history_mgr.clear_history()
        print("History cleared.")
        return

    if args.id is not None:
        record = history_mgr.get_run(args.id)
        if record is None:
            print(f"No history record found with ID: {args.id}")
        else:
            print_history_detail(args.id, record)
        return

    runs = history_mgr.get_all_runs()
    if not runs:
        print("No historical data found.")
    else:
        print_history_list(runs)


def main():
    parser = argparse.ArgumentParser(
        prog="sloc_counter",
        description="Lightweight Logical SLOC Counter — supports Python, JS, HTML, CSS",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # count
    count_parser = subparsers.add_parser("count", help="Count SLOC in a ZIP archive")
    count_parser.add_argument("zip_file", help="Path to the ZIP file containing source code")
    count_parser.set_defaults(func=cmd_count)

    # history
    history_parser = subparsers.add_parser("history", help="View or manage historical runs")
    history_parser.add_argument(
        "--clear", action="store_true", help="Clear all historical data"
    )
    history_parser.add_argument(
        "--id", type=int, default=None, help="View details of a specific run by ID"
    )
    history_parser.set_defaults(func=cmd_history)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()