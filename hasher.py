"""
SHA-256 hash generation for the File Integrity Checker.

A hash is a fixed-length fingerprint of a file's content. The same
content always produces the same hash; changing even one byte produces
a completely different one. A hash cannot be reversed to recover the
original file, and it tells you *that* a file changed, not *what*
changed inside it.
"""

import hashlib
from pathlib import Path

from config import CHUNK_SIZE


def compute_file_hash(file_path: str, chunk_size: int = CHUNK_SIZE) -> str:
    """
    Compute the SHA-256 hash of a file, reading it in chunks.

    Reading in chunks (rather than file.read() all at once) keeps
    memory use low and constant, regardless of how large the file is.

    Raises:
        FileNotFoundError: if the path does not exist.
        IsADirectoryError: if the path is a directory, not a file.
        PermissionError: if the file cannot be read.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"No such file: {file_path}")
    if path.is_dir():
        raise IsADirectoryError(f"Expected a file, got a directory: {file_path}")

    sha256 = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                sha256.update(chunk)
    except PermissionError:
        raise PermissionError(f"Permission denied reading file: {file_path}")

    return sha256.hexdigest()
