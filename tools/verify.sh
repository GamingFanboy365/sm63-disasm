#!/usr/bin/env bash
# verify.sh - matching check: reassemble src/pcode into YOUR SWF and compare action bytes.
#
# Usage: tools/verify.sh <path/to/sm63.swf> [path/to/ffdec-cli.jar]
# FFDec replaces every script in the SWF with the one assembled from src/pcode;
# tools/roundtrip.py then compares every tag with the original. See docs/matching.md.
set -euo pipefail
SWF="${1:?usage: tools/verify.sh <game.swf> [ffdec-cli.jar]}"
JAR="${2:-${FFDEC_JAR:-}}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ -n "$JAR" ]]; then ffdec() { java -Xmx4g -jar "$JAR" "$@"; }; fi
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
ffdec -importScript "$SWF" "$tmp/rebuilt.swf" "$ROOT/src/pcode" >/dev/null
python3 -I "$ROOT/tools/roundtrip.py" "$SWF" "$tmp/rebuilt.swf"
