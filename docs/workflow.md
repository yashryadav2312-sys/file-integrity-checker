# How the Integrity Check Works

## The Core Idea

A SHA-256 hash is a fixed-length fingerprint of a file's exact content.

- The same content always produces the same hash.
- Changing even one byte produces a completely different hash.
- A hash cannot be reversed to recover the original file.
- A hash tells you **that** a file changed, never **what** changed inside it or **who** changed it.

## Workflow Diagram

```mermaid
flowchart TD
    A[Select files or a folder] --> B[Read each file in chunks]
    B --> C[Generate SHA-256 hash]
    C --> D["Save baseline (path, hash, size, timestamp)"]
    D --> E[Time passes...]
    E --> F[Recompute hash of each tracked file]
    F --> G[Compare with the saved hash]
    G --> H["Report: Unchanged / Modified / Missing / New"]
```

## Why Chunked Reading

`hasher.py` reads every file in fixed-size chunks (64 KB by default) rather than loading the whole file into memory at once:

```python
while True:
    chunk = f.read(chunk_size)
    if not chunk:
        break
    sha256.update(chunk)
```

This keeps memory use constant regardless of file size — hashing a 10 KB text file and a 10 GB video use the same small amount of memory, just for different lengths of time.

## The Four Commands

| Command | What it does |
|---|---|
| `generate` | Hashes the given files/folder and saves a new baseline. Refuses to overwrite an existing baseline unless `--force` is passed. |
| `check` | Recomputes hashes for every file in the baseline and compares them. With `--folder`, also reports files found on disk that aren't in the baseline yet (`New`). |
| `update` | Accepts the current state of tracked files as the new baseline — used after reviewing a `check` that showed legitimate, expected changes. |

## Status Meanings

| Status | Meaning |
|---|---|
| **Unchanged** | The file exists and its current hash matches the saved hash. |
| **Modified** | The file exists but its current hash differs from the saved hash. |
| **Missing** | The file is in the baseline but no longer exists on disk. |
| **New** | The file exists on disk (found via `--folder`) but isn't in the baseline yet. |
| **Error** | The file couldn't be read (e.g. a permissions problem); its status is unknown. |

## Module Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Command-line interface: parses arguments, calls the other modules, prints the results table. |
| `hasher.py` | Computes a SHA-256 hash for one file, reading in chunks. |
| `storage.py` | Saves/loads the baseline as JSON; builds a record (hash, size, timestamp) for one file. |
| `comparator.py` | Compares a baseline against the current state of the files and classifies each one. |
| `config.py` | Shared settings: chunk size, storage file path, hash algorithm name. |

## Example Session

```
$ python main.py generate --folder data/sample_files
  hashed  data/sample_files/empty.txt
  hashed  data/sample_files/image.png
  hashed  data/sample_files/notes.txt
  hashed  data/sample_files/report.txt

Baseline saved to 'data/hash_records.json' (4 file(s), 0 error(s)).

$ python main.py check
File                          Status     Hash (preview)
-------------------------------------------------------
data/sample_files/empty.txt   Unchanged  e3b0c44298fc
data/sample_files/image.png   Unchanged  b1ff9c8ea3a7
data/sample_files/notes.txt   Unchanged  ecdf52e27f45
data/sample_files/report.txt  Unchanged  f4174eb909da

Summary: 4 unchanged, 0 modified, 0 missing, 0 new, 0 error(s).
```

This is real output from running the program in this repository, not a hypothetical example.
