"""
Automated tests for the File Integrity Checker.

Run with:  pytest

Each test uses pytest's tmp_path fixture to create an isolated
temporary folder, so tests never touch the real data/ folder and
never interfere with each other.
"""

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hasher import compute_file_hash
from storage import (
    load_records,
    save_records,
    build_record,
    storage_file_exists,
    CorruptedRecordsError,
)
from comparator import compare_file, compare_all


def write(path: Path, content: str = "hello world") -> Path:
    path.write_text(content)
    return path


# ---------- hasher.py ----------

def test_hash_matches_hashlib_directly(tmp_path):
    """TC_HASH_01: the hash must match hashlib's own sha256 of the same bytes."""
    f = write(tmp_path / "notes.txt", "These are my unmodified notes.")
    expected = hashlib.sha256(f.read_bytes()).hexdigest()
    assert compute_file_hash(str(f)) == expected


def test_hash_is_identical_on_repeated_calls(tmp_path):
    """TC_HASH_02: hashing the same file twice gives the same result."""
    f = write(tmp_path / "notes.txt")
    assert compute_file_hash(str(f)) == compute_file_hash(str(f))


def test_hash_of_empty_file_is_the_known_constant(tmp_path):
    """TC_HASH_07: an empty file hashes to the well-known SHA-256-of-empty value."""
    f = write(tmp_path / "empty.txt", "")
    assert compute_file_hash(str(f)) == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    )


def test_hash_unaffected_by_chunk_size(tmp_path):
    """TC_HASH_08: a binary-ish file hashes the same regardless of chunk size."""
    f = tmp_path / "data.bin"
    f.write_bytes(bytes(range(256)) * 10)
    big_chunks = compute_file_hash(str(f), chunk_size=65536)
    tiny_chunks = compute_file_hash(str(f), chunk_size=3)
    assert big_chunks == tiny_chunks


def test_hash_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        compute_file_hash(str(tmp_path / "does_not_exist.txt"))


def test_hash_directory_raises(tmp_path):
    with pytest.raises(IsADirectoryError):
        compute_file_hash(str(tmp_path))


# ---------- storage.py ----------

def test_load_records_missing_file_returns_empty_dict(tmp_path):
    assert load_records(str(tmp_path / "nope.json")) == {}


def test_save_and_load_round_trip(tmp_path):
    """TC_HASH_03: records saved to JSON load back with the same content."""
    storage_file = tmp_path / "records.json"
    f = write(tmp_path / "a.txt")
    record = build_record(str(f), "deadbeef")
    save_records(str(storage_file), {"a.txt": record})

    loaded = load_records(str(storage_file))
    assert loaded["a.txt"]["hash"] == "deadbeef"
    assert "timestamp" in loaded["a.txt"]
    assert "size" in loaded["a.txt"]


def test_corrupted_json_raises_clear_error(tmp_path):
    """TC_HASH_09: a corrupted records file raises a specific, catchable error."""
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{ not valid json")
    with pytest.raises(CorruptedRecordsError):
        load_records(str(bad_file))


def test_storage_file_exists(tmp_path):
    f = tmp_path / "records.json"
    assert storage_file_exists(str(f)) is False
    save_records(str(f), {})
    assert storage_file_exists(str(f)) is True


# ---------- comparator.py ----------

def test_unmodified_file_reports_unchanged(tmp_path):
    """TC_HASH_04."""
    f = write(tmp_path / "notes.txt")
    record = build_record(str(f), compute_file_hash(str(f)))
    result = compare_file(str(f), record)
    assert result["status"] == "Unchanged"


def test_modified_file_is_detected(tmp_path):
    """TC_HASH_05: a one-character change is still detected."""
    f = write(tmp_path / "report.txt", "this report will be modified")
    record = build_record(str(f), compute_file_hash(str(f)))
    f.write_text("this report will be Modified")  # one character changed
    result = compare_file(str(f), record)
    assert result["status"] == "Modified"


def test_deleted_file_reports_missing(tmp_path):
    """TC_HASH_06."""
    f = write(tmp_path / "notes.txt")
    record = build_record(str(f), compute_file_hash(str(f)))
    f.unlink()
    result = compare_file(str(f), record)
    assert result["status"] == "Missing"


def test_new_file_reported_during_folder_scan(tmp_path):
    f1 = write(tmp_path / "known.txt")
    f2 = write(tmp_path / "unknown.txt")
    records = {str(f1): build_record(str(f1), compute_file_hash(str(f1)))}

    results = compare_all(records, scanned_paths=[str(f1), str(f2)])
    statuses = {r["path"]: r["status"] for r in results}
    assert statuses[str(f1)] == "Unchanged"
    assert statuses[str(f2)] == "New"


def test_compare_all_without_scanned_paths_ignores_new_files(tmp_path):
    """When not scanning a folder, only tracked files are reported."""
    f1 = write(tmp_path / "known.txt")
    records = {str(f1): build_record(str(f1), compute_file_hash(str(f1)))}
    results = compare_all(records)
    assert len(results) == 1
    assert results[0]["status"] == "Unchanged"
