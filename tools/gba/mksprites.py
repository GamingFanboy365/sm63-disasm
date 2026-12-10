#!/usr/bin/env python3
"""Convert character animation sprites from your own SM63 SWF into GBA sprite frames.

usage: python3 -I tools/gba/mksprites.py <sm63.swf> <ffdec-cli.jar> <work_dir> <out.bin> [--in <parent id>] <sprite id>...

With --in, each sprite's origin is moved to its parent's (0, 0), using the translation the
parent's timeline places it at (its first placement). For Mario's state sprites the parent is
1732 (linkage `Mario`, attached as Char.charClip at (0, 0)), so the origin becomes the Char
point the engine moves, and flipping about it matches Char._xscale = -100.

Each sprite (e.g. Mario's state sprites 1093 stand/walk, 1478 Run; docs/engine/player.md §8) is
rendered with FFDec at the original size, every frame. All frames of a sprite share one box
(FFDec renders the whole timeline's bounds), which is padded to whole 32 x 32 pieces: the GBA
draws a frame as pw x ph square 32 x 32 sprites. Each sprite gets its own 15-colour sprite
palette (weighted k-means, as for the scenery), so at most 16 sprites per file. Pixels with
coverage (alpha) of at least 128 are drawn.

Power-up parts are removed first. They are child clips whose first-frame script picks a frame
by power-up, and without the power-up that frame is empty: the Wing Cap's wings (1028: frame 2
unless _root.WingCap), FLUDD parts (349, 358: frame 2 when _root.Fluddpow == "") and the nozzles
(780, 1129: frame 4 when _root.Fluddpow == ""); see src/as/DefineSprite_<id>/frame_1. FFDec
draws every child in its first frame, so without this plain Mario would show them all. (Found
by searching for first-frame scripts that start with those tests; the empty frames were
checked by rendering.)

Output (little-endian, 4-byte aligned):
  0   char[4] "SM6S", u16 version 1, u16 sprite count, u32 palette offset (16 x 16 x u16), u32 pad
  16  sprites, 16 bytes each:
      u16 sprite id, u16 frame count, i16 origin x, i16 origin y (the sprite's own (0, 0) inside
      the box, pixels), u8 pieces wide, u8 pieces high, u8 palette bank, u8 pad, u32 frames offset
  frames: per frame, pieces row by row, each 16 tiles of 32 bytes (4bpp) in sprite VRAM order
Built from your SWF: don't commit or share the output.
"""
import glob
import os
import re
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import avm1  # noqa: E402
from artprobe import place_info  # noqa: E402
from mkcourse import kmeans_colours, rgb_of, to15  # noqa: E402

PIECE = 32
POWERUP_PARTS = {349: "FLUDD part", 358: "FluddPackOnBack", 780: "nozzle", 1028: "WingCapWing",
                 1129: "nozzle"}


def strip_parts(swf, out, chars):
    """Copy of the SWF with every placement of `chars` removed from every sprite."""
    raw, header, tags, trailer = avm1.load_swf(swf)
    n = 0
    for t in tags:
        if t.code != 39:
            continue
        kept, dropped = [], set()
        for c in t.children[1]:
            if c.code in (26, 70):
                depth, ch, _ = place_info(c)
                if ch is not None:
                    if ch in chars:
                        dropped.add(depth)
                        n += 1
                        continue
                    dropped.discard(depth)
                elif depth in dropped:
                    continue
            elif c.code == 28 and struct.unpack_from("<H", c.body, 0)[0] in dropped:  # RemoveObject2
                continue
            kept.append(c)
        t.children = (t.children[0], kept)
    open(out, "wb").write(avm1.save_swf(header, tags, trailer, compress=raw[:3] == b"CWS"))
    return n


def render(jar, swf, ids, work):
    png_dir = os.path.join(work, "png")
    svg_dir = os.path.join(work, "svg")
    sel = ",".join(str(i) for i in ids)
    for fmt, d, extra in (("sprite:png", png_dir, ["-zoom", "1"]), ("sprite:svg", svg_dir, [])):
        subprocess.run(["java", "-Xmx6g", "-jar", jar, "-selectid", sel] + extra +
                       ["-format", fmt, "-export", "sprite", d, swf],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = {}
    for sid in ids:
        sub = [x for x in os.listdir(png_dir) if x == f"DefineSprite_{sid}" or x.startswith(f"DefineSprite_{sid}_")][0]
        files = sorted(glob.glob(os.path.join(png_dir, sub, "*.png")), key=lambda f: int(os.path.basename(f)[:-4]))
        frames = [np.asarray(Image.open(f).convert("RGBA")) for f in files]
        svg = open(os.path.join(svg_dir, sub, "1.svg"), encoding="utf-8").read()
        m = re.search(r'<g transform="matrix\(1\.0, 0\.0, 0\.0, 1\.0, ([-0-9.]+), ([-0-9.]+)\)"', svg)
        ox, oy = (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
        out[sid] = (frames, (round(ox), round(oy)))
    return out


def placement_offsets(swf, parent):
    """Translation of each child's first placement on the parent sprite's timeline."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import levelobjects as L

    def find(tags):
        for tg in tags:
            if tg.code == 39:
                sub = L.read_tags(tg.body, 4, len(tg.body))
                if struct.unpack_from("<H", tg.body, 0)[0] == parent:
                    return sub
                r = find(sub)
                if r:
                    return r
        return None

    out = {}
    for tg in find(L.load(swf)) or []:
        if tg.code in (26, 70):
            pl = L.parse_place(tg)
            if pl["cid"] and pl["cid"] not in out:
                m = pl["matrix"] or (1, 0, 0, 1, 0, 0)
                out[pl["cid"]] = (m[4], m[5])
    return out


def main():
    if len(sys.argv) < 6:
        sys.exit(__doc__)
    swf, jar, work, out_path = sys.argv[1:5]
    args = sys.argv[5:]
    parent = None
    if args[:1] == ["--in"]:
        parent, args = int(args[1]), args[2:]
    ids = [int(x) for x in args]
    if len(ids) > 16:
        sys.exit("at most 16 sprites per file (one palette bank each)")
    os.makedirs(work, exist_ok=True)
    rng = np.random.default_rng(1)
    stripped = os.path.join(work, "no-powerups.swf")
    n = strip_parts(swf, stripped, set(POWERUP_PARTS))
    print(f"removed {n} placements of {', '.join(POWERUP_PARTS.values())}")
    rendered = render(jar, stripped, ids, work)
    if parent is not None:
        offs = placement_offsets(swf, parent)
        for sid in ids:
            if sid not in offs:
                sys.exit(f"sprite {sid} is not placed by {parent}")
            frames, (ox, oy) = rendered[sid]
            tx, ty = offs[sid]
            rendered[sid] = (frames, (ox - round(tx), oy - round(ty)))
    palette = np.zeros(256, np.uint16)
    recs, blobs = [], []
    for bank, sid in enumerate(ids):
        frames, (ox, oy) = rendered[sid]
        h, w = frames[0].shape[:2]
        pw, ph = -(-w // PIECE), -(-h // PIECE)
        opaque = np.concatenate([f[..., 3].ravel() >= 128 for f in frames])
        rgb = np.concatenate([f[..., :3].reshape(-1, 3) for f in frames])[opaque]
        c15 = to15(rgb)
        cols, cnt = np.unique(c15, return_counts=True)
        pal = kmeans_colours(rgb_of(cols).astype(float), cnt.astype(float), 15, rng)
        for k, c in enumerate(pal.astype(int) // 8):
            palette[bank * 16 + 1 + k] = c[0] | (c[1] << 5) | (c[2] << 10)
        data = bytearray()
        err = []
        for f in frames:
            box = np.zeros((ph * PIECE, pw * PIECE), np.uint8)
            a = f[..., 3] >= 128
            px = f[..., :3].astype(float)
            d = ((px[..., None, :] - pal[None, None]) ** 2).sum(-1)
            idx = d.argmin(-1) + 1
            err.append(np.sqrt(d.min(-1)[a]).mean() if a.any() else 0)
            box[:h, :w] = np.where(a, idx, 0)
            for py in range(ph):
                for pxi in range(pw):
                    piece = box[py * PIECE:(py + 1) * PIECE, pxi * PIECE:(pxi + 1) * PIECE]
                    for ty in range(4):
                        for tx in range(4):
                            t = piece[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8].reshape(64)
                            data += bytes((t[0::2] & 15) | ((t[1::2] & 15) << 4))
        recs.append((sid, len(frames), ox, oy, pw, ph, bank))
        blobs.append(bytes(data))
        print(f"sprite {sid}: {len(frames)} frames, {w} x {h} px -> {pw} x {ph} pieces, origin ({ox}, {oy}), "
              f"{len(pal)} colours, mean colour error {np.mean(err):.1f}")
    blob = bytearray(16 + 16 * len(recs))

    def put(b):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(b)
        return off
    pal_off = put(palette.tobytes())
    struct.pack_into("<4sHHII", blob, 0, b"SM6S", 1, len(recs), pal_off, 0)
    for i, ((sid, n, ox, oy, pw, ph, bank), b) in enumerate(zip(recs, blobs)):
        off = put(b)
        struct.pack_into("<HHhhBBBxI", blob, 16 + 16 * i, sid, n, ox, oy, pw, ph, bank, off)
    open(out_path, "wb").write(bytes(blob))
    print(f"{len(blob)} bytes -> {out_path}")


if __name__ == "__main__":
    main()
