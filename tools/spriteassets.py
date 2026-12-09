#!/usr/bin/env python3
"""spriteassets.py - which art each sprite draws (metadata only).

For every DefineSprite, walk its timeline and record what it places: child sprites,
shapes, morph shapes, text and buttons. Shapes are resolved to the bitmaps their fill
styles use, and child sprites are followed recursively, so each sprite gets the full set
of bitmaps it can show. Together with `src/as/DefineSprite_<id>/` (the sprite's code) this
links code to art in both directions.

Writes:
  data/sprite_assets.csv  - char_id, name, frames, direct children by kind, bitmaps used
                            directly, all bitmaps reachable (recursive), their total pixels
  data/bitmap_users.csv   - bitmap id -> sprites that draw it directly

Usage: python3 -I tools/spriteassets.py <game.swf> [outdir]
Only ids and sizes are written; no artwork leaves the SWF.
"""
import csv
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swfindex import DEFINES, read_tags, parse_shape, place_char  # noqa: E402

SHAPES = {2, 22, 32, 83}
MORPHS = {46, 84}
TEXTS = {11, 33, 37}
BUTTONS = {7, 34}
BITMAPS = {6, 20, 21, 35, 36}


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "data"
    raw = open(src, "rb").read()
    data = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    nb = data[8] >> 3
    pos = 8 + (5 + 4 * nb + 7) // 8 + 4

    kind = {}         # cid -> tag code
    shape_bms = {}    # shape cid -> [bitmap ids]
    bm_size = {}      # bitmap cid -> (w, h) or None
    sprites = {}      # sprite cid -> (frames, [placed cids])
    names = {}

    def walk(tags):
        for t in tags:
            if t.code in DEFINES and len(t.body) >= 2:
                cid = struct.unpack_from("<H", t.body, 0)[0]
                kind[cid] = t.code
                if t.code in SHAPES:
                    try:
                        shape_bms[cid] = parse_shape(t.code, t.body)[3]
                    except (ValueError, IndexError, struct.error):
                        shape_bms[cid] = []
                elif t.code in (20, 36):
                    bm_size[cid] = struct.unpack_from("<HH", t.body, 3)
                elif t.code in BITMAPS:
                    bm_size[cid] = None
                elif t.code == 39:
                    sub = read_tags(t.body, 4, len(t.body))
                    frames = sum(1 for s in sub if s.code == 1)
                    placed = []
                    for s in sub:
                        if s.code in (26, 70):
                            c = place_char(s)[1]
                            if c is not None and c not in placed:
                                placed.append(c)
                    sprites[cid] = (frames, placed)
                    walk(sub)
            elif t.code == 56:
                (n,) = struct.unpack_from("<H", t.body, 0)
                p = 2
                for _ in range(n):
                    (c,) = struct.unpack_from("<H", t.body, p)
                    e = t.body.index(b"\0", p + 2)
                    names[c] = t.body[p + 2:e].decode("latin-1")
                    p = e + 1

    walk(read_tags(data, pos, len(data)))

    def direct_bitmaps(cid):
        bms = []
        for c in sprites[cid][1]:
            for b in shape_bms.get(c, []):
                if b not in bms:
                    bms.append(b)
        return bms

    memo = {}

    def all_bitmaps(cid, stack=()):
        if cid in memo:
            return memo[cid]
        if cid in stack:
            return set()
        res = set(direct_bitmaps(cid))
        for c in sprites[cid][1]:
            if c in sprites:
                res |= all_bitmaps(c, stack + (cid,))
        memo[cid] = res
        return res

    users = {}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "sprite_assets.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "export_name", "frames", "child_sprites", "shapes", "morphs",
                    "texts", "buttons", "bitmaps_direct", "bitmaps_all", "bitmap_pixels_all"])
        for cid in sorted(sprites):
            frames, placed = sprites[cid]
            by = lambda ks: [c for c in placed if kind.get(c) in ks]  # noqa: E731
            d = direct_bitmaps(cid)
            for b in d:
                users.setdefault(b, []).append(cid)
            a = sorted(all_bitmaps(cid))
            px = sum(bm_size[b][0] * bm_size[b][1] for b in a if bm_size.get(b))
            w.writerow([cid, names.get(cid, ""), frames, " ".join(map(str, by({39}))),
                        " ".join(map(str, by(SHAPES))), " ".join(map(str, by(MORPHS))),
                        " ".join(map(str, by(TEXTS))), " ".join(map(str, by(BUTTONS))),
                        " ".join(map(str, d)), " ".join(map(str, a)), px])
    with open(os.path.join(out, "bitmap_users.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bitmap_id", "width", "height", "sprites_direct"])
        for b in sorted(bm_size):
            s = bm_size[b] or ("", "")
            w.writerow([b, s[0], s[1], " ".join(map(str, users.get(b, [])))])
    print(f"{len(sprites)} sprites, {len(shape_bms)} shapes, {len(bm_size)} bitmaps, "
          f"{len(users)} bitmaps drawn directly by a sprite")


if __name__ == "__main__":
    main()
