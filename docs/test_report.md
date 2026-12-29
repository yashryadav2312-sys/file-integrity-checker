# Testing Report

## Scope

This report covers both the automated `pytest` suite (`tests/test_integrity.py`) and the manual command-line test cases from the project guidance. Every manual test case below was actually run against the real program in this repository — the output shown is genuine terminal output, not a hypothetical example.

## Test Environment

| Item | Detail |
|---|---|
| Language | Python 3.12 |
| Test runner | pytest 9.2.0 |
| Sample files | `data/sample_files/` (notes.txt, report.txt, image.png, empty.txt) |

## Automated Test Suite

```
$ pytest tests/ -v
collected 15 items

tests/test_integrity.py::test_hash_matches_hashlib_directly PASSED
tests/test_integrity.py::test_hash_is_identical_on_repeated_calls PASSED
tests/test_integrity.py::test_hash_of_empty_file_is_the_known_constant PASSED
tests/test_integrity.py::test_hash_unaffected_by_chunk_size PASSED
tests/test_integrity.py::test_hash_missing_file_raises PASSED
tests/test_integrity.py::test_hash_directory_raises PASSED
tests/test_integrity.py::test_load_records_missing_file_returns_empty_dict PASSED
tests/test_integrity.py::test_save_and_load_round_trip PASSED
tests/test_integrity.py::test_corrupted_json_raises_clear_error PASSED
tests/test_integrity.py::test_storage_file_exists PASSED
tests/test_integrity.py::test_unmodified_file_reports_unchanged PASSED
tests/test_integrity.py::test_modified_file_is_detected PASSED
tests/test_integrity.py::test_deleted_file_reports_missing PASSED
tests/test_integrity.py::test_new_file_reported_during_folder_scan PASSED
tests/test_integrity.py::test_compare_all_without_scanned_paths_ignores_new_files PASSED

15 passed in 0.04s
```

## Sample Test Case Table

### TC_HASH_01

| Field | Detail |
|---|---|
| Scenario | Generate a hash for a small text file |
| Expected | Hash matches a trusted tool such as sha256sum |
| Result | **Pass.** Both produced identically: `ecdf52e27f452f5cb1c79f2c065b2ad1135b96daa5bc6da1c5fd5abfd651334d` |

```
$ python main.py generate data/sample_files/notes.txt
  hashed  data/sample_files/notes.txt
Baseline saved to 'data/hash_records.json' (1 file(s), 0 error(s)).

$ sha256sum data/sample_files/notes.txt
ecdf52e27f452f5cb1c79f2c065b2ad1135b96daa5bc6da1c5fd5abfd651334d  data/sample_files/notes.txt
```

### TC_HASH_02

| Field | Detail |
|---|---|
| Scenario | Hash the same file twice |
| Expected | Both hashes are identical |
| Result | **Pass.** Both calls returned `ecdf52e27f452f5cb1c79f2c065b2ad1135b96daa5bc6da1c5fd5abfd651334d`. |

### TC_HASH_03

| Field | Detail |
|---|---|
| Scenario | Generate a baseline for several sample files |
| Expected | Records saved correctly in the JSON file |
| Result | **Pass.** All 4 sample files hashed and saved to `data/hash_records.json` with path, hash, size, and timestamp for each (see `data/hash_records.example.json`). |

### TC_HASH_04

| Field | Detail |
|---|---|
| Scenario | Check unmodified files |
| Expected | All files reported as Unchanged |
| Result | **Pass.** |

```
$ python main.py check
File                          Status     Hash (preview)
-------------------------------------------------------
data/sample_files/empty.txt   Unchanged  e3b0c44298fc
data/sample_files/image.png   Unchanged  b1ff9c8ea3a7
data/sample_files/notes.txt   Unchanged  ecdf52e27f45
data/sample_files/report.txt  Unchanged  2f46bb5695ca

Summary: 4 unchanged, 0 modified, 0 missing, 0 new, 0 error(s).
```

### TC_HASH_05

| Field | Detail |
|---|---|
| Scenario | Change one character in a file and check |
| Expected | File reported as Modified |
| Result | **Pass.** Changing one lowercase letter to uppercase in `report.txt` ("will be modified" → "will be Modified") changed the hash completely and was correctly reported. |

```
File                          Status     Hash (preview)
-------------------------------------------------------
data/sample_files/empty.txt   Unchanged  e3b0c44298fc
data/sample_files/image.png   Unchanged  b1ff9c8ea3a7
data/sample_files/notes.txt   Unchanged  ecdf52e27f45
data/sample_files/report.txt  Modified   f4174eb909da

Summary: 3 unchanged, 1 modified, 0 missing, 0 new, 0 error(s).
```

### TC_HASH_06

| Field | Detail |
|---|---|
| Scenario | Delete a file and check |
| Expected | File reported as Missing |
| Result | **Pass.** `notes.txt` was deleted; `check` reported it as Missing with no crash. |

```
data/sample_files/notes.txt   Missing    -
```

### TC_HASH_07

| Field | Detail |
|---|---|
| Scenario | Hash an empty file |
| Expected | Correct hash returned; no crash |
| Result | **Pass.** Returned `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, which is the well-known SHA-256 hash of zero bytes — confirming the chunked reader correctly handles a file with no content to chunk. |

### TC_HASH_08

| Field | Detail |
|---|---|
| Scenario | Hash a larger or binary file (a real 1×1 PNG image, not a renamed text file) |
| Expected | Hash generated correctly using chunk reading |
| Result | **Pass.** Hashing the same 69-byte PNG with a 64 KB chunk size and an artificially tiny 8-byte chunk size produced the identical hash (`b1ff9c8ea3a780bad09b346c423d2d0e46815926879b18e841d928376a946640`), which also matched `sha256sum`'s output — confirming chunk boundaries never affect the result. |

### TC_HASH_09

| Field | Detail |
|---|---|
| Scenario | Run a check with a missing or corrupted records file |
| Expected | Clear error message; no crash |
| Result | **Pass.** A deliberately corrupted JSON file produced: `Error: The records file at ... exists but is not valid JSON (...). It may be corrupted. Back it up, then run 'generate' again to create a fresh baseline.` and exited with code 1, rather than raising an unhandled traceback. A genuinely missing records file (before first `generate`) produces a separate, friendlier message telling the user to run `generate` first. |

## Additional Tests Beyond the Guidance Table

### Folder scanning and New-file detection

```
$ python main.py check --folder data/sample_files
File                          Status     Hash (preview)
-------------------------------------------------------
data/sample_files/empty.txt   Unchanged  e3b0c44298fc
data/sample_files/extra.txt   New        -
data/sample_files/image.png   Unchanged  b1ff9c8ea3a7
data/sample_files/notes.txt   Unchanged  ecdf52e27f45
data/sample_files/report.txt  Modified   f4174eb909da

Summary: 3 unchanged, 1 modified, 0 missing, 1 new, 0 error(s).
```
**Pass** — a file added to the scanned folder that isn't in the baseline is correctly reported as New.

### Baseline overwrite protection

```
$ python main.py generate data/sample_files/notes.txt
A baseline already exists at 'data/hash_records.json'.
Re-run with --force to overwrite it, or use 'update' to refresh individual entries instead.
(exit code: 1)
```
**Pass** — `generate` refuses to silently overwrite an existing baseline, satisfying the guidance's Step 5 requirement. `--force` overwrites it deliberately.

### `update` command accepts a legitimate change

```
$ python main.py update
  updated  data/sample_files/empty.txt
  updated  data/sample_files/image.png
  updated  data/sample_files/notes.txt
  updated  data/sample_files/report.txt

Baseline updated (4 file(s) updated, 0 skipped).
```
**Pass** — after accepting the change, a subsequent `check` reports all 4 files as Unchanged again.

## Summary

| Result | Count |
|---|---|
| Automated tests passed | 15 / 15 |
| Manual guidance test cases passed | 9 / 9 |
| Additional manual tests passed | 3 / 3 |
| Fail | 0 |

## How to Reproduce

```bash
pip install -r requirements.txt
pytest tests/ -v

python main.py generate --folder data/sample_files
python main.py check
# edit a file, then:
python main.py check
# delete a file, then:
python main.py check
python main.py update
```
