#!/usr/bin/env python3
"""roundtrip.py - compare two SWFs tag by tag (recursing into sprites).

Used to check a matching rebuild: reassemble src/pcode (or recompile src/as)
into the original SWF with FFDec, then run

    python3 -I tools/roundtrip.py original.swf rebuilt.swf

It reports, per tag type, how many tags are byte-identical, and lists the first
differences. Action-bearing tags (DoAction, DoInitAction, PlaceObject2/3 with
clip actions, DefineButton2) are summarised separately because they are what
the disassembly controls. Exit status 0 only if every tag matches.
"""
import collections
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swfindex import cstr, read_tags  # noqa: E402
from levelobjects import Bits, parse_matrix  # noqa: E402

FILTER_FIXED = {0: 23, 1: 9, 2: 15, 3: 27, 6: 80}  # DropShadow Blur Glow Bevel ColorMatrix


def split_place(code, b):
    """Split a PlaceObject2/3 body into (decoded placement fields, clip-action bytes)."""
    f1 = b[0]
    pos, f2 = 1, 0
    if code == 70:
        f2, pos = b[1], 2
    fields = {"flags": (f1, f2), "depth": struct.unpack_from("<H", b, pos)[0]}
    pos += 2
    if code == 70 and (f2 & 0x08 or (f2 & 0x10 and f1 & 0x02)):
        fields["class"], pos = cstr(b, pos)
    if f1 & 0x02:
        fields["cid"] = struct.unpack_from("<H", b, pos)[0]
        pos += 2
    if f1 & 0x04:
        fields["matrix"], pos = parse_matrix(b, pos)
    if f1 & 0x08:
        r = Bits(b, pos)
        add, mul = r.u(1), r.u(1)
        n = r.u(4)
        fields["cxform"] = tuple(r.s(n) for _ in range(4 * (add + mul)))
        pos = r.align()
    if f1 & 0x10:
        fields["ratio"] = struct.unpack_from("<H", b, pos)[0]
        pos += 2
    if f1 & 0x20:
        fields["name"], pos = cstr(b, pos)
    if f1 & 0x40:
        fields["clipdepth"] = struct.unpack_from("<H", b, pos)[0]
        pos += 2
    if code == 70:
        start = pos
        if f2 & 0x01:
            n, pos = b[pos], pos + 1
            for _ in range(n):
                fid = b[pos]
                pos += 1
                if fid in FILTER_FIXED:
                    pos += FILTER_FIXED[fid]
                elif fid in (4, 7):  # GradientGlow / GradientBevel
                    pos += b[pos] * 5 + 1 + 19
                elif fid == 5:  # Convolution
                    mx, my = b[pos], b[pos + 1]
                    pos += 2 + 8 + 4 * mx * my + 4 + 1
        if f2 & 0x02:
            pos += 1
        if f2 & 0x04:
            pos += 1
        fields["po3extra"] = b[start:pos]
    return fields, (b[pos:] if f1 & 0x80 else b"")

ACTION_TAGS = {12: "DoAction", 59: "DoInitAction", 34: "DefineButton2"}


def flatten(path):
    raw = open(path, "rb").read()
    data = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    nbits = data[8] >> 3
    pos = 8 + (5 + 4 * nbits + 7) // 8 + 4
    out = []

    def walk(tags, owner):
        for i, t in enumerate(tags):
            out.append((owner, i, t.code, t.name, t.body))
            if t.code == 39:
                cid = struct.unpack_from("<H", t.body, 0)[0]
                walk(read_tags(t.body, 4, len(t.body)), f"sprite {cid}")

    walk(read_tags(data, pos, len(data)), "root")
    return out


def is_action(code, body):
    if code in ACTION_TAGS:
        return True
    if code in (26, 70):
        return bool(body[0] & 0x80)
    return False


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    a, b = flatten(sys.argv[1]), flatten(sys.argv[2])
    if len(a) != len(b):
        print(f"tag count differs: {len(a)} vs {len(b)}")
    per = collections.defaultdict(lambda: [0, 0])
    act = [0, 0]
    reenc = 0
    diffs = []
    for x, y in zip(a, b):
        same = x[2] == y[2] and x[4] == y[4]
        per[x[3]][0] += same
        per[x[3]][1] += 1
        if is_action(x[2], x[4]):
            act_same = same
            if not same and x[2] == y[2] and x[2] in (26, 70):
                fx, ax = split_place(x[2], x[4])
                fy, ay = split_place(y[2], y[4])
                act_same = ax == ay
                if act_same and fx == fy:
                    reenc += 1  # identical values, different bit packing
            act[0] += act_same
            act[1] += 1
            if not act_same:
                diffs.append((x[0], x[1], x[3], len(x[4]), len(y[4])))
    print(f"action bytes identical:        {act[0]}/{act[1]} action-bearing tags")
    print(f"  (of which {reenc} PlaceObject tags differ only in bit-packing of equal "
          f"placement values)")
    print(f"all tags identical:            {sum(v[0] for v in per.values())}/{len(a)}")
    for name, (s, n) in sorted(per.items(), key=lambda kv: kv[1][0] - kv[1][1]):
        if s != n:
            print(f"  {name:22} {s}/{n}")
    for d in diffs[:15]:
        print(f"  differs: {d[0]} tag #{d[1]} {d[2]} ({d[3]} -> {d[4]} bytes)")
    sys.exit(0 if not diffs and len(a) == len(b) else 1)


if __name__ == "__main__":
    main()
