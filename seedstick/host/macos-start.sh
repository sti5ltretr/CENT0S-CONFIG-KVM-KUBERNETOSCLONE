#!/bin/sh
# Works on Intel Macs and Apple silicon. Uses the system python3.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
if ! command -v python3 >/dev/null 2>&1; then
  echo "Install Python 3 from https://www.python.org/downloads/macos/ or: xcode-select --install" >&2
  exit 1
fi
exec python3 "$ROOT/seedstick.py" "$@"
