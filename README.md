# File Integrity Checker

A command-line tool that detects whether a file has changed by comparing SHA-256 hashes against a saved baseline. Used for verifying downloads, monitoring backups, and basic security monitoring of important files.

**Author:** Yash Rameshkumar Yadav, S.E. Electronics & Telecommunication, Shree L. R. Tiwari College of Engineering

## 1. Purpose of the Project

- Detect whether a file has changed by comparing SHA-256 hashes.
- Learn how hashing works, and why even a one-character change produces a completely different hash.
- Understand how integrity checking is used in downloads, backups, and security monitoring.
- Practice real-world skills: file handling, hashing, data storage, comparison logic, testing, and documentation.

## 2. Project Overview

| Field | Value |
|---|---|
| Project name | File Integrity Checker |
| Level | Intermediate |
| Type | Cybersecurity and software development project |
| Main topics | Cryptographic hashing, SHA-256, file handling, JSON storage, baseline comparison, change detection, command-line tools, testing |

## 3. Key Features

- Generates SHA-256 hashes for one or more selected files, or a whole folder
- Reads files in 64 KB chunks, so memory use stays constant regardless of file size
- Stores results (file path, hash, size, and timestamp) in a JSON baseline file
- Compares current hashes with saved values and reports: **Unchanged**, **Modified**, **Missing**, or **New**
- Handles errors such as missing files and permission problems without crashing
- Simple command-line interface: `generate`, `check`, and `update`
- Refuses to silently overwrite an existing baseline (requires `--force`)
- Optional whole-folder scanning via `--folder`, which also detects untracked New files

## 4. Tools and Technologies

- **Language:** Python 3
- **Libraries:** `hashlib` (SHA-256), `pathlib`/`os` (file paths), `json` (storage), `argparse` (command-line options), `datetime`
- **Testing:** `pytest`
- **Version control:** Git and GitHub

## 5. Project Structure

```
file-integrity-checker/
├── main.py              - Command-line entry point
├── hasher.py             - SHA-256 hash generation
├── storage.py            - Save and load the hash records
├── comparator.py          - Compare current hashes with saved values
├── config.py              - Chunk size, storage file name, and settings
├── data/
│   ├── hash_records.example.json  - Example baseline (illustrative)
│   └── sample_files/
│       ├── notes.txt      - Unmodified test file
│       ├── report.txt     - File used to test "Modified" detection
│       ├── image.png      - Real binary test file (a 1x1 PNG)
│       └── empty.txt      - Empty file test
├── tests/
│   └── test_integrity.py  - Automated test suite (pytest)
├── docs/
│   ├── workflow.md        - How the integrity check works
│   ├── test_report.md     - Real, verified test results
│   └── limitations.md     - What the checker cannot do
├── screenshots/           - Program output and test results
├── requirements.txt
├── .gitignore
└── README.md              - This file
```

> Note: `data/hash_records.json` (the live, generated baseline) is intentionally excluded from version control via `.gitignore`, since it's generated local state. `data/hash_records.example.json` is committed so you can see the exact format without running the tool first.

## 6. Integrity Check Workflow

```mermaid
flowchart TD
    A[Select files] --> B[Read each file in chunks]
    B --> C[Generate SHA-256 hash]
    C --> D["Save baseline (path, hash, size, timestamp)"]
    D --> E[Later: recompute hash of each file]
    E --> F[Compare with the saved hash]
    F --> G["Report Unchanged, Modified, Missing, or New"]
```

See `docs/workflow.md` for the full explanation.

## Installation

```bash
git clone https://github.com/yashryadav2312-sys/file-integrity-checker.git
cd file-integrity-checker
pip install -r requirements.txt
```

No other setup is required — the script uses only the Python standard library plus `pytest` for testing.

## Usage

```bash
# Generate a baseline for specific files
python main.py generate data/sample_files/notes.txt data/sample_files/report.txt

# Generate a baseline for an entire folder
python main.py generate --folder data/sample_files

# Overwrite an existing baseline deliberately
python main.py generate --folder data/sample_files --force

# Check tracked files against the baseline
python main.py check

# Check and also detect files not yet tracked (New)
python main.py check --folder data/sample_files

# Accept the current state of all tracked files as the new baseline
python main.py update

# Accept the current state of specific files only
python main.py update data/sample_files/report.txt
```

### Example Output

```
$ python main.py check
File                          Status     Hash (preview)
-------------------------------------------------------
data/sample_files/empty.txt   Unchanged  e3b0c44298fc
data/sample_files/image.png   Unchanged  b1ff9c8ea3a7
data/sample_files/notes.txt   Unchanged  ecdf52e27f45
data/sample_files/report.txt  Modified   f4174eb909da

Summary: 3 unchanged, 1 modified, 0 missing, 0 new, 0 error(s).
```

`check` exits with code `1` if anything is Modified, Missing, or has an Error, and `0` otherwise — so it can be used in a script or automated check.

## Running the Tests

```bash
pytest tests/ -v
```

All 15 automated tests pass as of the last update; see `docs/test_report.md` for the real, verified output of both the automated suite and every manual test case from the project guidance.

## 11. Expected Outcome

- A working program that generates SHA-256 hashes for selected files. ✅
- Saved baseline records with hash, size, and timestamp. ✅
- Accurate detection of unchanged, modified, missing, and new files. ✅
- A test report using modified and unmodified sample files. ✅ (`docs/test_report.md`)
- A limitations document explaining what the checker cannot do. ✅ (`docs/limitations.md`)
- A GitHub-ready project with a clear README and documentation. ✅

## 12. Skills Learned

- Understanding cryptographic hashing and SHA-256
- Reading and processing files safely in Python (chunked reading, binary mode)
- Storing and loading data in JSON
- Building a command-line tool with `argparse`
- Detecting changes with comparison logic
- Testing with modified and unmodified files, both manually and with automated `pytest` tests
- Technical documentation

## References

- Python `hashlib` documentation: https://docs.python.org/3/library/hashlib.html
- NIST FIPS 180-4 (Secure Hash Standard): https://csrc.nist.gov/publications/detail/fips/180/4/final
