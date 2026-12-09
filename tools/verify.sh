#!/usr/bin/env bash
# verify.sh - matching check.
#
# Usage: tools/verify.sh <path/to/sm63.swf> [path/to/ffdec-cli.jar]
#
# 1. Exact check (no FFDec needed): assemble every src/asm listing, inject it into
#    your SWF and require the rebuilt file to be byte-identical (SHA-256) to the input.
# 2. Optional, if FFDec is available: reassemble src/pcode with FFDec and report how
#    many action blocks match (FFDec's P-code drops dead code; see docs/matching.md).
set -euo pipefail
SWF="${1:?usage: tools/verify.sh <game.swf> [ffdec-cli.jar]}"
JAR="${2:-${FFDEC_JAR:-}}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "== src/asm (exact)"
python3 -I "$ROOT/tools/avm1.py" build "$SWF" "$tmp/rebuilt.swf"
if cmp -s "$SWF" "$tmp/rebuilt.swf"; then
  echo "MATCH: rebuilt SWF is byte-identical ($(sha256sum "$SWF" | cut -c1-16)...)"
else
  echo "MISMATCH: rebuilt SWF differs"; python3 -I "$ROOT/tools/avm1.py" check "$SWF" || true; exit 1
fi

if [[ -n "$JAR" ]] || command -v ffdec >/dev/null; then
  if [[ -n "$JAR" ]]; then ffdec() { java -Xmx4g -jar "$JAR" "$@"; }; fi
  echo "== src/pcode via FFDec (informational)"
  ffdec -importScript "$SWF" "$tmp/pcode.swf" "$ROOT/src/pcode" >/dev/null
  python3 -I "$ROOT/tools/roundtrip.py" "$SWF" "$tmp/pcode.swf" | head -2 || true
fi
