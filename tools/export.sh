#!/usr/bin/env bash
# export.sh - regenerate src/ and data/ from YOUR OWN copy of the game SWF.
#
# Usage: tools/export.sh <path/to/sm63.swf> [path/to/ffdec-cli.jar]
#
# Requires Java 8+ and JPEXS Free Flash Decompiler (FFDec). Tested with 26.6.0.
# If no jar is given, $FFDEC_JAR or `ffdec` on PATH is used.
# The SWF and any extracted assets are never committed (see .gitignore).
set -euo pipefail

SWF="${1:?usage: tools/export.sh <game.swf> [ffdec-cli.jar]}"
JAR="${2:-${FFDEC_JAR:-}}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EXPECTED_SHA256="b1ddb2f7ac6c09e7154771ac2335d962d58536b8dba5720b8c5ff18bb65c917a"

actual="$(sha256sum "$SWF" | cut -d' ' -f1)"
if [[ "$actual" != "$EXPECTED_SHA256" ]]; then
  echo "WARNING: SHA-256 mismatch (got $actual)." >&2
  echo "         This repo targets $EXPECTED_SHA256; paths/ids may differ." >&2
fi

if [[ -n "$JAR" ]]; then ffdec() { java -Xmx4g -jar "$JAR" "$@"; }; fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "[1/5] Decompiling ActionScript 2 -> src/as"
ffdec -format script:as -export script "$tmp/as" "$SWF"
echo "[2/5] Disassembling AVM1 P-code -> src/pcode"
ffdec -format script:pcode -export script "$tmp/pcode" "$SWF"
rm -rf "$ROOT/src/as" "$ROOT/src/pcode"
mkdir -p "$ROOT/src"
mv "$tmp/as/scripts" "$ROOT/src/as"
mv "$tmp/pcode/scripts" "$ROOT/src/pcode"

echo "[3/5] Restoring -0.0 literals FFDec prints as 0.0 (needed for exact reassembly)"
python3 -I "$ROOT/tools/pcode_fixups.py" "$SWF"

echo "[4/5] Exact AVM1 listings -> src/asm (matching disassembly)"
rm -rf "$ROOT/src/asm"
python3 -I "$ROOT/tools/avm1.py" export "$SWF"

echo "[5/5] Indexing SWF structure -> data/ and docs/levels/"
python3 -I "$ROOT/tools/swfindex.py" "$SWF" "$ROOT/data"
python3 -I "$ROOT/tools/levelobjects.py" "$SWF"
python3 -I "$ROOT/tools/spriteassets.py" "$SWF" "$ROOT/data"

echo "Done. Optional: extract assets locally (git-ignored) with"
echo "  ffdec -export image,shape,sound,sprite,font,text \"$ROOT/assets\" \"$SWF\""
