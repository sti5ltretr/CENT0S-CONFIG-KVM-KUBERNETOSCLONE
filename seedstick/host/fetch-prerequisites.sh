#!/bin/sh
# Download Alpine prerequisites and check them against the hashes recorded in
# seedstick/host/SHA256SUMS. Safe to re-run; existing files are checked again.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
CACHE=${SEEDSTICK_CACHE:-"$ROOT/../cache"}
BASE="https://dl-cdn.alpinelinux.org/alpine/v3.25/releases"
mkdir -p "$CACHE"
cd "$CACHE"

fetch() {
  arch=$1
  file=$2
  if [ ! -f "$file" ]; then
    echo "downloading $file"
    curl -fL --retry 4 --retry-delay 4 -o "$file" "$BASE/$arch/$file"
  else
    echo "already present $file"
  fi
}

fetch x86_64 alpine-minirootfs-3.25.1-x86_64.tar.gz
fetch aarch64 alpine-minirootfs-3.25.1-aarch64.tar.gz
fetch x86_64 alpine-virt-3.25.1-x86_64.iso
fetch aarch64 alpine-virt-3.25.1-aarch64.iso
fetch x86_64 alpine-standard-3.25.1-x86_64.iso
fetch aarch64 alpine-standard-3.25.1-aarch64.iso

if command -v sha256sum >/dev/null 2>&1; then
  sha256sum -c "$ROOT/host/SHA256SUMS"
elif command -v shasum >/dev/null 2>&1; then
  shasum -a 256 -c "$ROOT/host/SHA256SUMS"
else
  echo "need sha256sum or shasum" >&2
  exit 1
fi
echo "prerequisites verified in $CACHE"
