"""Week 37: print a SHA-256 manifest for every file in a folder.

Usage: python3 hash_manifest.py evidence/ > manifest.txt
Keep manifest.txt outside the evidence folder.
"""
import hashlib
import sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit(__doc__)

root = Path(sys.argv[1])
for path in sorted(p for p in root.rglob("*") if p.is_file()):
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    print(f"{digest}  {path.relative_to(root)}")
