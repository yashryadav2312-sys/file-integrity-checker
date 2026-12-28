"""
Comparing the current state of files against a saved baseline.

Every file ends up in exactly one of these statuses:

    Unchanged -- the file exists and its hash matches the baseline.
    Modified  -- the file exists but its hash differs from the baseline.
    Missing   -- the file is in the baseline but no longer exists.
    New       -- the file exists on disk but is not in the baseline
                 (only arises when checking a folder, since `check`
                 on an explicit file list only looks at files that
                 are already in the baseline).
    Error     -- the file could not be read (e.g. a permissions
                 problem). Its status cannot be determined.
"""

from typing import Dict, Any, List

from hasher import compute_file_hash


def compare_file(path: str, saved_record: Dict[str, Any]) -> Dict[str, Any]:
    """Compare one file against its saved record."""
    try:
        current_hash = compute_file_hash(path)
    except FileNotFoundError:
        return {"path": path, "status": "Missing", "current_hash": None}
    except (PermissionError, IsADirectoryError) as e:
        return {"path": path, "status": "Error", "current_hash": None, "error": str(e)}

    if current_hash == saved_record["hash"]:
        return {"path": path, "status": "Unchanged", "current_hash": current_hash}
    return {"path": path, "status": "Modified", "current_hash": current_hash}


def compare_all(
    records: Dict[str, Dict[str, Any]],
    scanned_paths: List[str] = None,
) -> List[Dict[str, Any]]:
    """
    Compare every file in the baseline, and report any extra files
    found during a folder scan that are not yet in the baseline.

    `scanned_paths` is only provided when checking a whole folder; it
    is the current list of files found on disk. Paths in this list
    that are not already in `records` are reported as "New".
    """
    results = []

    for path, record in records.items():
        results.append(compare_file(path, record))

    if scanned_paths is not None:
        known = set(records.keys())
        for path in scanned_paths:
            if path not in known:
                results.append({"path": path, "status": "New", "current_hash": None})

    results.sort(key=lambda r: r["path"])
    return results
