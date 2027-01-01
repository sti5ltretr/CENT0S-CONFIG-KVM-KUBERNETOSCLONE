#!/bin/sh
# Minimal start path. Verifies nothing by itself; the Python seed checks the genome.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required" >&2
  exit 1
fi
exec python3 "$ROOT/seedstick.py" "$@"
