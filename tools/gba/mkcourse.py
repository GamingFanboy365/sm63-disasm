#!/usr/bin/env python3
"""Convert one course's scenery from your own SM63 SWF into GBA background data.

usage: python3 -I tools/gba/mkcourse.py <sm63.swf> <ffdec-cli.jar> <course> <work_dir> <out.bin>

Bring your own SWF; the output is built from it and must not be committed or shared.
Layers (GBA background, priority, scroll): FarBackground (BG3, fixed), Background (BG2, 1/10
of the camera; or MidBackground at 1/5, or CloseBackground at 1/2, whichever the course uses
first), BackGFX (BG1, 1) and FrontGFX (BG0, 1, drawn over Mario). Scale 1/2: the GBA screen
shows 480 x 320 game pixels. Scripted objects are removed first (see artprobe.py).

Colours: all layers share the 16 background palettes of 15 colours (+ transparent). Pixels
are reduced to a common set of colours, each tile is put in the palette bank that already
holds most of its colours, and colours that don't fit are replaced by the nearest colour of
that bank. Tiles are de-duplicated with H/V flips. BackGFX and FrontGFX share tile pool A
(character blocks 0-1, up to 1024 tiles); the two background layers share pool B (character
block 2, up to 512 tiles). Maps sit in character block 3 (screen blocks 24-31).

Output format (little-endian, offsets from the file start, all 4-byte aligned):
  0   char[4] "SM6B", u16 version 1, u16 layer count
  8   u32 palette offset (256 x u16 BGR555), u16 backdrop colour, u16 pad
  16  u32 pool A tiles offset, u32 pool A tile count, u32 pool B offset, u32 pool B count
  32  layers, 32 bytes each:
      u8 bg, u8 priority, u8 pool (0 = A, 1 = B), u8 scroll divisor (0 = fixed, else 1/n),
      i32 origin x, i32 origin y   (level origin inside the layer image, GBA pixels)
      u16 map width, u16 map height (tiles), u32 map offset (u16 entries, row-major), pad
"""
import os
import re
import struct
import subprocess
import sys
from fractions import Fraction

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import artprobe  # noqa: E402
import avm1  # noqa: E402

ZOOM = Fraction(1, 2)
TRANSPARENT = 0x8000
POOL_MAX = {0: 1024, 1: 512}


def course_backgrounds(course):
    """{kind: symbol} from the course tables in frame_3/DoAction_2.as."""
    t = open(os.path.join(ROOT, "src", "as", "frame_3", "DoAction_2.as"), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r'_root\["' + re.escape(course) + r'(FarBackground|MidBackground|CloseBackground|Background)"\] = "([^"]*)"', t):
        out[m.group(1)] = m.group(2)
    return out


def render(jar, swf, sid, work):
    """PNG (RGBA array) and level-origin offset of frame 1 of sprite sid, at ZOOM."""
    png_dir = os.path.join(work, "png")
    svg_dir = os.path.join(work, "svg")
    for fmt, d, extra in (("sprite:png", png_dir, ["-zoom", f"{float(ZOOM):.6f}"]), ("sprite:svg", svg_dir, [])):
        subprocess.run(["java", "-Xmx6g", "-jar", jar, "-selectid", str(sid), "-select", "1"] + extra +
                       ["-format", fmt, "-export", "sprite", d, swf],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sub = [x for x in os.listdir(png_dir) if x.startswith(f"DefineSprite_{sid}_") or x == f"DefineSprite_{sid}"][0]
    im = np.asarray(Image.open(os.path.join(png_dir, sub, "1.png")).convert("RGBA"))
    svg = open(os.path.join(svg_dir, sub, "1.svg"), encoding="utf-8").read()
    m = re.search(r'<g transform="matrix\(1\.0, 0\.0, 0\.0, 1\.0, ([-0-9.]+), ([-0-9.]+)\)"', svg)
    ox, oy = (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
    return im, (round(ox * float(ZOOM)), round(oy * float(ZOOM)))


def to15(rgb):
    rgb = rgb.astype(np.uint16)
    return (rgb[..., 0] >> 3) | ((rgb[..., 1] >> 3) << 5) | ((rgb[..., 2] >> 3) << 10)


def rgb_of(c15):
    c15 = np.asarray(c15, np.int32)
    return np.stack([(c15 & 31) << 3, ((c15 >> 5) & 31) << 3, ((c15 >> 10) & 31) << 3], -1)


def tiles_of(im):
    """8x8 tiles of 15-bit colour (TRANSPARENT where alpha < 128); returns (grid w, h, tiles)."""
    h, w = im.shape[:2]
    H, W = (h + 7) // 8 * 8, (w + 7) // 8 * 8
    c = np.full((H, W), TRANSPARENT, np.uint16)
    c[:h, :w] = np.where(im[..., 3] >= 128, to15(im[..., :3]), TRANSPARENT)
    return W // 8, H // 8, c.reshape(H // 8, 8, W // 8, 8).swapaxes(1, 2).reshape(-1, 8, 8)


def build_palette(layers, colours=128):
    """Common colour set (median cut over every opaque pixel), as 15-bit values."""
    px = np.concatenate([t[t != TRANSPARENT] for _, _, t in layers])
    side = int(np.ceil(np.sqrt(len(px))))
    buf = np.zeros(side * side, np.uint16)
    buf[:len(px)] = px
    buf[len(px):] = px[0]
    img = Image.fromarray(rgb_of(buf.reshape(side, side)).astype(np.uint8), "RGB")
    q = img.quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:colours * 3]).reshape(-1, 3)
    return np.unique(to15(pal))


def nearest(cols15, choices15):
    a = rgb_of(cols15)[:, None, :]
    b = rgb_of(choices15)[None, :, :]
    return np.asarray(choices15)[((a - b) ** 2).sum(-1).argmin(1)]


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    swf, jar, course, work, out_path = sys.argv[1:6]
    os.makedirs(work, exist_ok=True)
    raw, header, tags, trailer = avm1.load_swf(swf)
    ids = {nm: cid for cid, nm in avm1.exports_of(tags).items()}
    import csv
    object_chars = {int(r["char_id"]) for r in csv.DictReader(open(os.path.join(ROOT, "data", "level_objects.csv")))}
    object_chars |= artprobe.scripted_sprites(tags)
    art = {ids[course + l]: l for l in ("BackGFX", "FrontGFX") if course + l in ids}
    artprobe.strip_objects(tags, set(art), object_chars, artprobe.char_tags(tags))
    stripped = os.path.join(work, f"{course}-scenery.swf")
    open(stripped, "wb").write(avm1.save_swf(header, tags, trailer, compress=raw[:3] == b"CWS"))

    bgs = course_backgrounds(course)
    plan = []  # (name, sprite id, bg, priority, pool, divisor)
    if bgs.get("FarBackground") in ids:
        plan.append(("FarBackground", ids[bgs["FarBackground"]], 3, 3, 1, 0))
    for kind, div in (("Background", 10), ("MidBackground", 5), ("CloseBackground", 2)):
        if bgs.get(kind) in ids:
            plan.append((kind, ids[bgs[kind]], 2, 3, 1, div))
            break
    for sid, l in art.items():
        plan.append((l, sid, 1 if l == "BackGFX" else 0, 2 if l == "BackGFX" else 0, 0, 1))

    layers = []
    for name, sid, bg, prio, pool, div in plan:
        im, origin = render(jar, stripped, sid, os.path.join(work, name))
        if div == 0:  # fixed layer, origin at the screen centre: keep only the visible 240 x 160
            crop = np.zeros((160, 240, 4), np.uint8)
            x0, y0 = origin[0] - 120, origin[1] - 80
            sx0, sy0 = max(0, x0), max(0, y0)
            sx1, sy1 = min(im.shape[1], x0 + 240), min(im.shape[0], y0 + 160)
            if sx1 > sx0 and sy1 > sy0:
                crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = im[sy0:sy1, sx0:sx1]
            im, origin = crop, (120, 80)
        w, h, t = tiles_of(im)
        layers.append((name, (sid, bg, prio, pool, div, origin, w, h), t))
        print(f"{name}: sprite {sid}, {w} x {h} tiles, origin {origin}")

    # Backdrop: the most common colour of the far background (the sky), else black.
    far = [t for n, _, t in layers if n == "FarBackground"]
    if far:
        v, c = np.unique(far[0][far[0] != TRANSPARENT], return_counts=True)
        backdrop = int(v[c.argmax()])
    else:
        backdrop = 0

    while True:
        pal15 = build_palette([(0, 0, t) for _, _, t in layers])
        # Bank packing: every tile's colours mapped to the common set first.
        banks = []  # list of sets of 15-bit colours (max 15 each)
        tile_cols = []
        for _, _, t in layers:
            cols_list = []
            flat = t.reshape(len(t), 64)
            for row in flat:
                cols_list.append(row[row != TRANSPARENT])
            tile_cols.append(cols_list)
        remap = {}
        allc = np.unique(np.concatenate([t[t != TRANSPARENT] for _, _, t in layers]))
        for a, b in zip(allc, nearest(allc, pal15)):
            remap[int(a)] = int(b)
        order = []
        for li, cl in enumerate(tile_cols):
            for ti, u in enumerate(cl):
                if len(u):
                    v, c = np.unique([remap[int(x)] for x in u], return_counts=True)
                    # a tile can only use 15 colours: keep its 15 most common, the rest become nearest
                    s = frozenset(int(x) for x in v[np.argsort(-c, kind="stable")][:15])
                    order.append((len(s), li, ti, s))
        order.sort(key=lambda x: -x[0])
        tile_bank = {}
        bank_of_set = {}
        for _, li, ti, s in order:
            if s in bank_of_set:
                tile_bank[(li, ti)] = bank_of_set[s]
                continue
            best, best_add = None, None
            for bi, b in enumerate(banks):
                add = len(s - b)
                if len(b) + add <= 15 and (best_add is None or add < best_add):
                    best, best_add = bi, add
            if best is None and len(banks) < 16:
                banks.append(set(s))
                best = len(banks) - 1
            if best is None:  # no room: the bank sharing most colours; the rest become its nearest colours
                best = max(range(len(banks)), key=lambda bi: (len(s & banks[bi]), -len(banks[bi])))
                room = 15 - len(banks[best])
                extra = sorted(s - banks[best])[:room]
                banks[best] |= set(extra)
            else:
                banks[best] |= s
            bank_of_set[s] = best
            tile_bank[(li, ti)] = best
        bank_lists = [sorted(b) for b in banks]

        # Encode tiles per pool, de-duplicated with flips.
        pools = {0: [bytes(32)], 1: [bytes(32)]}  # tile 0 = transparent
        pool_index = {0: {bytes(32): 0}, 1: {bytes(32): 0}}
        maps = []
        lossy = 0
        for li, (name, meta, t) in enumerate(layers):
            sid, bg, prio, pool, div, origin, w, h = meta
            entries = np.zeros(len(t), np.uint16)
            for ti in range(len(t)):
                if (li, ti) not in tile_bank:
                    continue
                bi = tile_bank[(li, ti)]
                bl = bank_lists[bi]
                blarr = np.array(bl, np.uint16)
                px = t[ti].reshape(64)
                idx = np.zeros(64, np.uint8)
                for k, c in enumerate(px):
                    if c == TRANSPARENT:
                        continue
                    c2 = remap[int(c)]
                    if c2 in bl:
                        idx[k] = bl.index(c2) + 1
                    else:
                        lossy += 1
                        idx[k] = bl.index(int(nearest([c2], blarr)[0])) + 1
                g = idx.reshape(8, 8)
                variants = [(g, 0), (g[:, ::-1], 1), (g[::-1, :], 2), (g[::-1, ::-1], 3)]
                keyd = {}
                for v, f in variants:
                    packed = bytes(((v.reshape(64)[0::2] & 15) | ((v.reshape(64)[1::2] & 15) << 4)).astype(np.uint8))
                    keyd[packed] = f
                found = None
                for packed, f in keyd.items():
                    if packed in pool_index[pool]:
                        found = (pool_index[pool][packed], f)
                        break
                if found is None:
                    packed = bytes(((g.reshape(64)[0::2] & 15) | ((g.reshape(64)[1::2] & 15) << 4)).astype(np.uint8))
                    pool_index[pool][packed] = len(pools[pool])
                    pools[pool].append(packed)
                    found = (len(pools[pool]) - 1, 0)
                n, f = found
                entries[ti] = n | ((f & 1) << 10) | ((f >> 1) << 11) | (bi << 12)
            maps.append(entries.reshape(h, w))
        for p in (0, 1):
            if len(pools[p]) > POOL_MAX[p]:
                if p == 1 and any(n == "FarBackground" for n, _, _ in layers):
                    print(f"pool B needs {len(pools[p])} tiles (max {POOL_MAX[p]}): dropping FarBackground, "
                          "the sky becomes the backdrop colour")
                    layers = [x for x in layers if x[0] != "FarBackground"]
                    break
                sys.exit(f"pool {'AB'[p]} needs {len(pools[p])} tiles, more than {POOL_MAX[p]}: this course needs tile streaming")
        else:
            pass
        if any(len(pools[p]) > POOL_MAX[p] for p in (0, 1)):
            continue

        palette = np.zeros(256, np.uint16)
        for bi, bl in enumerate(bank_lists):
            for k, c in enumerate(bl):
                palette[bi * 16 + 1 + k] = c
        palette[0] = backdrop

        # Assemble.
        hdr_len = 32 + 32 * len(layers)
        blob = bytearray(hdr_len)

        def put(data):
            while len(blob) % 4:
                blob.append(0)
            off = len(blob)
            blob.extend(data)
            return off
        pal_off = put(palette.tobytes())
        a_off = put(b"".join(pools[0]))
        b_off = put(b"".join(pools[1]))
        recs = []
        for (name, meta, _), m in zip(layers, maps):
            sid, bg, prio, pool, div, origin, w, h = meta
            moff = put(m.astype("<u2").tobytes())
            recs.append(struct.pack("<BBBBiiHHI12x", bg, prio, pool, div, origin[0], origin[1], w, h, moff))
        struct.pack_into("<4sHHIHHIIII", blob, 0, b"SM6B", 1, len(layers), pal_off, backdrop, 0,
                         a_off, len(pools[0]), b_off, len(pools[1]))
        for i, r in enumerate(recs):
            blob[32 + 32 * i:64 + 32 * i] = r
        open(out_path, "wb").write(bytes(blob))
        print(f"palettes: {len(banks)} banks, {sum(len(b) for b in banks)} colours; pool A {len(pools[0])} tiles, "
              f"pool B {len(pools[1])} tiles; {lossy} pixels moved to a nearby colour; {len(blob)} bytes -> {out_path}")
        break

if __name__ == "__main__":
    main()
