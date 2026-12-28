"""
Saving and loading the baseline hash records.

The baseline is stored as a JSON file mapping each file's path to a
record containing its hash, size, and the timestamp it was recorded.
Only the hash and basic metadata are stored -- never the file's
contents -- so the records file itself carries no sensitive data.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any


class CorruptedRecordsError(Exception):
    """Raised when the records file exists but cannot be parsed as JSON."""


def build_record(file_path: str, file_hash: str) -> Dict[str, Any]:
    """Build a single record for one file: hash, size, and timestamp."""
    size = Path(file_path).stat().st_size
    return {
        "path": file_path,
        "hash": file_hash,
        "size": size,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def load_records(storage_file: str) -> Dict[str, Dict[str, Any]]:
    """
    Load saved records from the storage file.

    Returns an empty dict if the file does not exist yet (this is the
    normal, expected state before the first `generate` run).

    Raises:
        CorruptedRecordsError: if the file exists but is not valid JSON.
    """
    path = Path(storage_file)
    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise CorruptedRecordsError(
            f"The records file at {storage_file} exists but is not valid JSON "
            f"({e}). It may be corrupted. Back it up, then run 'generate' again "
            f"to create a fresh baseline."
        )

    if not isinstance(data, dict):
        raise CorruptedRecordsError(
            f"The records file at {storage_file} does not contain the expected "
            f"structure (a JSON object)."
        )

    return data


def save_records(storage_file: str, records: Dict[str, Dict[str, Any]]) -> None:
    """Save records to the storage file, creating the parent folder if needed."""
    path = Path(storage_file)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, sort_keys=True)
        f.write("\n")


def storage_file_exists(storage_file: str) -> bool:
    """Check whether a baseline has already been generated."""
    return Path(storage_file).exists()
