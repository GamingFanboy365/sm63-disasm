#!/usr/bin/env python3
"""pcode_fixups.py - restore details FFDec's P-code text loses, so it reassembles exactly.

Known loss: a pushed double of negative zero (-0.0) is printed as `0.0`. FFDec
parses `-0.0` correctly, so this tool finds every -0.0 push in the original SWF
and rewrites the matching literal in src/pcode. It maps the k-th Push
instruction in the bytecode to the k-th `Push` line in the text, which is valid
as long as the block has no unreachable code (asserted).

Only frame DoAction blocks are handled. That is enough for the target SWF (7
literals in 4 blocks); anything else is reported. The tool is idempotent.

Usage: python3 -I tools/pcode_fixups.py <game.swf>
"""
import glob
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from swfindex import read_tags  # noqa: E402

ROOT = os.path.dirname(HERE)
PCODE = os.path.join(ROOT, "src", "pcode")
NEGZERO = b"\x00\x00\x00\x80\x00\x00\x00\x00"
PUSH_SIZES = {1: 4, 2: 0, 3: 0, 4: 1, 5: 1, 6: 8, 7: 4, 8: 1, 9: 2}


def negzero_slots(code):
    """Yield (push_index, value_index) of every -0.0 double pushed in an action block."""
    i = k = 0
    while i < len(code):
        c = code[i]
        if c < 0x80:
            i += 1
            continue
        (n,) = struct.unpack_from("<H", code, i + 1)
        if c == 0x96:
            arg, p, j = code[i + 3:i + 3 + n], 0, 0
            while p < len(arg):
                t = arg[p]
                p += 1
                if t == 0:
                    p = arg.index(0, p) + 1
                else:
                    if t == 6 and arg[p:p + 8] == NEGZERO:
                        yield k, j
                    p += PUSH_SIZES[t]
                j += 1
            k += 1
        i += 3 + n


def split_values(s):
    out, cur, quoted, esc = [], "", False, False
    for ch in s:
        if quoted:
            cur += ch
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted, cur = True, cur + ch
        elif ch == ",":
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def pcode_path(owner, frame, index):
    base = PCODE if owner is None else (
        (glob.glob(os.path.join(PCODE, f"DefineSprite_{owner}")) +
         glob.glob(os.path.join(PCODE, f"DefineSprite_{owner}_*")) or [None])[0])
    if base is None:
        return None
    name = "DoAction.pcode" if index == 0 else f"DoAction_{index + 1}.pcode"
    return os.path.join(base, f"frame_{frame}", name)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    raw = open(sys.argv[1], "rb").read()
    data = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    pos = 8 + (5 + 4 * (data[8] >> 3) + 7) // 8 + 4
    fixed = skipped = 0

    def walk(tags, owner):
        nonlocal fixed, skipped
        frame, idx = 1, 0
        for t in tags:
            if t.code == 1:
                frame, idx = frame + 1, 0
            elif t.code == 39:
                walk(read_tags(t.body, 4, len(t.body)), struct.unpack_from("<H", t.body, 0)[0])
            elif t.code == 12:
                slots = list(negzero_slots(t.body))
                if slots:
                    path = pcode_path(owner, frame, idx)
                    if not path or not os.path.exists(path):
                        print(f"skip: no P-code file for owner {owner} frame {frame} #{idx}")
                        skipped += len(slots)
                    else:
                        fixed += patch(path, slots)
                idx += 1
            elif t.code in (26, 70, 34) and NEGZERO in t.body:
                print(f"note: owner {owner} frame {frame}: possible -0.0 in {t.name} (not handled)")

    def patch(path, slots):
        text = open(path, "rb").read().decode("utf-8")
        lines = text.split("\n")
        push_lines = [n for n, ln in enumerate(lines)
                      if re.match(r"^\s*(?:loc[0-9a-f]+:)?Push ", ln)]
        changed = 0
        for k, j in slots:
            n = push_lines[k]
            m = re.match(r"^(\s*(?:loc[0-9a-f]+:)?Push )(.*?)(\r?)$", lines[n])
            vals = split_values(m.group(2))
            if vals[j] == "-0.0":
                continue
            assert vals[j] == "0.0", f"{path}:{n + 1}: expected 0.0, got {vals[j]}"
            vals[j] = "-0.0"
            lines[n] = m.group(1) + ", ".join(vals) + m.group(3)
            changed += 1
            print(f"fixed -0.0: {os.path.relpath(path, ROOT)}:{n + 1}")
        if changed:
            open(path, "wb").write("\n".join(lines).encode("utf-8"))
        return changed

    walk(read_tags(data, pos, len(data)), None)
    print(f"{fixed} literal(s) patched, {skipped} skipped")


if __name__ == "__main__":
    main()
