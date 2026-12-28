#!/bin/sh
# Builds rv2-art-<version>.tar.gz from pack/ and prints its SHA-256 (the game pins it in game/src/ArtPack.cpp).
# Reproducible: sorted names, fixed owner and time, gzip without a name or time stamp. Needs GNU tar.
set -eu
version=${1:?usage: tools/build-release.sh <version>}
cd "$(dirname "$0")/.."
# macOS tar is BSD tar: it rejects --sort, and the pipe below would still write an empty 20-byte archive (rv2-art-12, -21)
tar --version 2>/dev/null | grep -q 'GNU tar' || { echo "needs GNU tar first in PATH (macOS: brew install gnu-tar, then PATH=\"\$(brew --prefix gnu-tar)/libexec/gnubin:\$PATH\")" >&2; exit 1; }
python3 tools/check-licence-rows.py pack/main/pack.tsv
python3 tools/check-dummies.py pack/main
python3 src/textures/map-b/join_runs.py --check pack/main/textures/themes
out="rv2-art-$version.tar.gz"
cp LICENSE-ART.txt NOTICE.txt TRADEMARKS.md pack/
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime='2026-01-01 00:00Z' \
    -C pack -cf - main LICENSE-ART.txt NOTICE.txt TRADEMARKS.md | gzip -9n > "$out"
rm pack/LICENSE-ART.txt pack/NOTICE.txt pack/TRADEMARKS.md
gzip -t "$out" && [ "$(wc -c < "$out")" -gt 1000000 ] || { echo "$out is broken or empty: do not publish it" >&2; rm -f "$out"; exit 1; }
if command -v sha256sum >/dev/null; then sha256sum "$out"; else shasum -a 256 "$out"; fi
