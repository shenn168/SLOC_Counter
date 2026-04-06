"""
Manages historical SLOC run data.
Stored as a JSON file in the user's home directory under .sloc_counter/
"""

import os
import json


class HistoryManager:
    """Read/write SLOC history to a local JSON file."""

    def __init__(self, history_dir=None):
        if history_dir is None:
            history_dir = os.path.join(os.path.expanduser("~"), ".sloc_counter")
        os.makedirs(history_dir, exist_ok=True)
        self.history_file = os.path.join(history_dir, "history.json")

    def _load(self):
        if not os.path.isfile(self.history_file):
            return {"runs": []}
        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if "runs" not in data:
                data["runs"] = []
            return data
        except (json.JSONDecodeError, IOError):
            return {"runs": []}

    def _save(self, data):
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def save_run(self, run_record):
        """
        Append a run record to history.
        Returns the assigned integer run ID.
        """
        data = self._load()
        run_id = len(data["runs"]) + 1
        run_record["id"] = run_id
        data["runs"].append(run_record)
        self._save(data)
        return run_id

    def get_all_runs(self):
        """Return all historical runs (summary-level)."""
        data = self._load()
        return data["runs"]

    def get_run(self, run_id):
        """Return a single run by ID or None."""
        data = self._load()
        for run in data["runs"]:
            if run.get("id") == run_id:
                return run
        return None

    def clear_history(self):
        """Delete all historical data."""
        self._save({"runs": []})