# Limitations

This File Integrity Checker is a learning project. It correctly detects that a file's content has changed, but it has real, deliberate limits that anyone relying on it should understand.

## What It Cannot Do

- **It detects that a file changed, but not what or who changed it.** A hash mismatch tells you the content is different from the baseline — it does not show a diff, and it does not identify which process or user made the change.

- **It cannot detect changes made before the baseline was created.** If a file was already tampered with at the moment you run `generate`, that tampered state simply becomes the new "normal" baseline. Integrity checking only protects against changes that happen *after* the baseline is recorded.

- **A changed baseline file can hide tampering, unless it is protected.** If an attacker can modify both a file and its entry in `data/hash_records.json`, the check will report "Unchanged" even though the file was altered. The baseline file itself needs to be protected (e.g. read-only permissions, a separate backup copy, or storage the attacker cannot reach) for the tool's guarantees to mean anything.

- **Changes are only found when `check` is run — not in real time.** This is a point-in-time checker, not a continuous file-system monitor. A file could be modified and restored to its original content between two checks, and that change would never be detected.

- **It reports a change for harmless edits too.** Saving a file with a text editor that changes only line endings, or re-saving an identical-looking document that embeds a new "last modified" timestamp inside its own file format, will still produce a different hash and be reported as "Modified." A Modified status means "the bytes changed," not "something malicious happened."

## Scope Limitations

- Only SHA-256 is used; the tool does not support choosing a different algorithm, and it does not currently verify against a list of known-good hashes other than its own stored baseline.
- Symbolic links are followed by Python's `pathlib`/`open()` calls as implemented; the tool does not have special handling to detect or warn about symlinks specifically.
- Very large folders are scanned with `Path.rglob("*")`, which walks the entire directory tree; there is no current option to exclude specific subfolders or an ignore-list for certain files (noted as a possible future improvement).
- File permissions and ownership are not recorded or checked — only content (via hash), size, and the timestamp of when the record was made.

## Why These Limitations Are Disclosed

Per the project guidance: describe findings as "file content has changed," not "file was attacked." A hash mismatch is evidence of a content change; what caused that change (an attacker, a legitimate update, a corrupted disk, or a harmless re-save) requires separate investigation that this tool does not perform.

## Possible Future Improvements

- An `--ignore` option to exclude specific files or patterns from a folder scan
- Optional storage of a short diff summary (e.g. size delta) alongside the Modified status, without ever storing full file contents
- A read-only or append-only mode for the baseline file itself, to make tampering with the records harder
- Support for watching a folder continuously (e.g. using the OS's file-system event APIs) instead of only checking on demand
