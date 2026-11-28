"""Persistent stage fingerprints and state for the project runner."""
import hashlib
import json
import os
from pathlib import Path
import tempfile


def fingerprint(parts):
    items = []
    for value in parts:
        items.append(json.dumps(value, ensure_ascii=False, sort_keys=True, default=str))
        if isinstance(value, str) and Path(value).is_file():
            status = Path(value).stat()
            items.append(f"{status.st_size}:{status.st_mtime_ns}")
    return hashlib.sha256("|".join(items).encode()).hexdigest()[:16]


def save_state(path, state):
    with tempfile.TemporaryDirectory(dir=path.parent) as temporary:
        candidate = Path(temporary) / path.name
        candidate.write_text(json.dumps(state, ensure_ascii=False, indent=1, default=str), "utf-8")
        os.replace(candidate, path)
