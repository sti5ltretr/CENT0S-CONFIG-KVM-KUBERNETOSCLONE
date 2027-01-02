#!/usr/bin/env python3
"""Write genome.json hashes for the Seedstick seed."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKIP_NAMES = {"genome.json"}
SKIP_DIRS = {"var", "__pycache__", "tests"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def iter_files() -> list[Path]:
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in relative.parts):
            continue
        if path.name in SKIP_NAMES or path.suffix == ".pyc":
            continue
        files.append(path)
    return files


def main() -> None:
    files = {str(path.relative_to(ROOT)): sha256_file(path) for path in iter_files()}
    genome = {
        "name": "seedstick",
        "version": "0.1.0",
        "purpose": "Minimal isolated seed. Enough to verify itself, grow a local runtime, take owner commands, learn inspected skills, and replicate only when the owner confirms.",
        "network": "isolated",
        "files": files,
    }
    (ROOT / "genome.json").write_text(json.dumps(genome, indent=2) + "\n", encoding="utf-8")
    print(f"packed {len(files)} files")


if __name__ == "__main__":
    main()
