"""
Central configuration for the File Integrity Checker.

Keeping these values in one place means changing the chunk size, the
storage location, or the hash algorithm never requires touching the
logic in hasher.py, storage.py, or comparator.py.
"""

# Read files in chunks rather than all at once, so very large files
# do not need to be loaded fully into memory.
CHUNK_SIZE = 65536  # 64 KB

# Where the baseline (the saved hash records) is stored.
STORAGE_FILE = "data/hash_records.json"

# Name of the hash algorithm, used only for display purposes.
# The actual algorithm is hashlib.sha256() in hasher.py.
HASH_ALGORITHM_NAME = "SHA-256"
