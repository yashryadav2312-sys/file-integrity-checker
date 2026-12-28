#!/usr/bin/env python3
"""
File Integrity Checker -- command-line entry point.

Commands:
    generate   Create a new baseline of SHA-256 hashes for the given
               files and/or folder. Refuses to overwrite an existing
               baseline unless --force is given.
    check      Compare the current state of files against the saved
               baseline and report Unchanged / Modified / Missing /
               New / Error for each one.
    update     Accept the current state of tracked files as the new
               baseline (use after reviewing a `check` that showed
               legitimate changes).

Examples:
    python main.py generate data/sample_files/notes.txt data/sample_files/report.txt
    python main.py generate --folder data/sample_files
    python main.py check
    python main.py check --folder data/sample_files
    python main.py update
"""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

import config
from hasher import compute_file_hash
from storage import (
    load_records,
    save_records,
    build_record,
    storage_file_exists,
    CorruptedRecordsError,
)
from comparator import compare_all


def collect_folder_files(folder: str) -> List[str]:
    """Return all file paths (not directories) under a folder, recursively."""
    folder_path = Path(folder)
    if not folder_path.exists():
        raise FileNotFoundError(f"No such folder: {folder}")
    if not folder_path.is_dir():
        raise NotADirectoryError(f"Not a folder: {folder}")
    return sorted(str(p) for p in folder_path.rglob("*") if p.is_file())


def cmd_generate(args: argparse.Namespace) -> int:
    storage_file = args.storage

    if storage_file_exists(storage_file) and not args.force:
        print(
            f"A baseline already exists at '{storage_file}'.\n"
            f"Re-run with --force to overwrite it, or use 'update' to refresh "
            f"individual entries instead.",
            file=sys.stderr,
        )
        return 1

    paths = list(args.paths)
    if args.folder:
        try:
            paths.extend(collect_folder_files(args.folder))
        except (FileNotFoundError, NotADirectoryError) as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    if not paths:
        print("Error: no files given. Provide file paths and/or --folder.", file=sys.stderr)
        return 1

    records = {}
    errors = 0
    for path in paths:
        try:
            file_hash = compute_file_hash(path)
            records[path] = build_record(path, file_hash)
            print(f"  hashed  {path}")
        except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
            print(f"  ERROR   {path}: {e}", file=sys.stderr)
            errors += 1

    save_records(storage_file, records)
    print(f"\nBaseline saved to '{storage_file}' ({len(records)} file(s), {errors} error(s)).")
    return 0 if errors == 0 else 1


def cmd_check(args: argparse.Namespace) -> int:
    storage_file = args.storage

    try:
        records = load_records(storage_file)
    except CorruptedRecordsError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if not records:
        print(
            f"No baseline found at '{storage_file}'. Run 'generate' first.",
            file=sys.stderr,
        )
        return 1

    scanned_paths: Optional[List[str]] = None
    if args.folder:
        try:
            scanned_paths = collect_folder_files(args.folder)
        except (FileNotFoundError, NotADirectoryError) as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    results = compare_all(records, scanned_paths)
    print_results_table(results)

    counts = summarize(results)
    print(
        "\nSummary: "
        f"{counts['Unchanged']} unchanged, "
        f"{counts['Modified']} modified, "
        f"{counts['Missing']} missing, "
        f"{counts['New']} new, "
        f"{counts['Error']} error(s)."
    )

    has_issues = counts["Modified"] or counts["Missing"] or counts["Error"]
    return 1 if has_issues else 0


def cmd_update(args: argparse.Namespace) -> int:
    storage_file = args.storage

    try:
        records = load_records(storage_file)
    except CorruptedRecordsError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    targets = list(args.paths) if args.paths else list(records.keys())
    if not targets:
        print("Nothing to update: no baseline exists yet. Run 'generate' first.", file=sys.stderr)
        return 1

    updated = 0
    skipped = 0
    for path in targets:
        try:
            file_hash = compute_file_hash(path)
            records[path] = build_record(path, file_hash)
            print(f"  updated  {path}")
            updated += 1
        except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
            print(f"  SKIPPED  {path}: {e}", file=sys.stderr)
            skipped += 1

    save_records(storage_file, records)
    print(f"\nBaseline updated ({updated} file(s) updated, {skipped} skipped).")
    return 0 if skipped == 0 else 1


def summarize(results) -> dict:
    counts = {"Unchanged": 0, "Modified": 0, "Missing": 0, "New": 0, "Error": 0}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return counts


def print_results_table(results) -> None:
    status_col = max([len("Status")] + [len(r["status"]) for r in results])
    path_col = max([len("File")] + [len(r["path"]) for r in results])

    header = f"{'File':<{path_col}}  {'Status':<{status_col}}  Hash (preview)"
    print(header)
    print("-" * len(header))
    for r in results:
        hash_preview = (r.get("current_hash") or "")[:12] or "-"
        print(f"{r['path']:<{path_col}}  {r['status']:<{status_col}}  {hash_preview}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="File Integrity Checker -- detect file changes using SHA-256 hashes."
    )
    parser.add_argument(
        "--storage",
        default=config.STORAGE_FILE,
        help=f"Path to the baseline JSON file (default: {config.STORAGE_FILE})",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_generate = subparsers.add_parser("generate", help="Create a new baseline.")
    p_generate.add_argument("paths", nargs="*", help="File paths to include in the baseline.")
    p_generate.add_argument("--folder", help="Also include every file in this folder.")
    p_generate.add_argument(
        "--force", action="store_true", help="Overwrite an existing baseline."
    )
    p_generate.set_defaults(func=cmd_generate)

    p_check = subparsers.add_parser("check", help="Compare current files against the baseline.")
    p_check.add_argument(
        "--folder", help="Also scan this folder for files not yet in the baseline (reported as New)."
    )
    p_check.set_defaults(func=cmd_check)

    p_update = subparsers.add_parser(
        "update", help="Accept current file state as the new baseline."
    )
    p_update.add_argument(
        "paths", nargs="*", help="Specific file paths to update (default: all tracked files)."
    )
    p_update.set_defaults(func=cmd_update)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
