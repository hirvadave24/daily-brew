"""Resumable JSON result helpers shared by baseline.py and run_mine.py."""

import json
import os
from pathlib import Path


def load_results(path: str | Path) -> list[dict]:
    """Load existing results list from disk, returning [] if missing or empty."""
    file_path = Path(path)
    if not file_path.exists():
        return []
    raw = file_path.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError(f"Expected JSON list in {file_path}, got {type(data).__name__}")
    return data


def save_results(path: str | Path, results: list[dict]) -> None:
    """Write results atomically so an interrupted run never leaves corrupted JSON."""
    file_path = Path(path)
    tmp_path = file_path.with_suffix(file_path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, file_path)

