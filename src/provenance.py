"""Code and protocol fingerprints recorded with every result, so each number can
be traced to the exact code and the frozen evaluation protocol that produced it."""
from __future__ import annotations

import hashlib
from pathlib import Path

from .config import PROJECT_ROOT

PROTOCOL_FILE = PROJECT_ROOT / "protocol" / "protocol.json"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_fingerprint(root: Path = PROJECT_ROOT) -> dict:
    """SHA-256 over run.py and every src/**/*.py file (relative path and bytes, in
    sorted order), plus the SHA-256 of protocol/protocol.json if it exists."""
    root = Path(root)
    files = sorted([root / "run.py", *(root / "src").rglob("*.py")], key=lambda p: p.relative_to(root).as_posix())
    h = hashlib.sha256()
    for f in files:
        h.update(f.relative_to(root).as_posix().encode() + b"\0" + f.read_bytes() + b"\0")
    protocol = root / "protocol" / "protocol.json"
    return {"code_sha256": h.hexdigest(), "code_files": len(files),
            "protocol_sha256": sha256_file(protocol) if protocol.exists() else None}
