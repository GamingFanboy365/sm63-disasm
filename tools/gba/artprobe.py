#!/usr/bin/env python3
"""GBA art probe: how well does one course's scenery fit GBA background tiles?

usage: python3 -I tools/gba/artprobe.py <sm63.swf> <ffdec-cli.jar> <course> <work_dir> [zoom ...]

Bring your own SWF. Steps:
  1. Copy the SWF in memory and remove, from the course's art layers (<course>BackGFX and
     <course>FrontGFX), every placement of a scripted object: any sprite listed in
     data/level_objects.csv, any sprite with a script anywhere inside it (coins, signs, boxes),
     and any placement with clip actions. Those become GBA hardware sprites, not background.
     Unscripted decoration (shapes, bitmaps, script-less animations) stays.
  2. Render frame 1 of each layer with FFDec at each zoom (default 1 and 8/15, the scale at
     which the 450 x 300 stage fits the 240 x 160 GBA screen) into <work_dir>. The images are
     your own and stay out of the repository.
  3. Cut each image into 8 x 8 tiles in GBA colour (15-bit BGR555, alpha < 128 transparent)
     and print: map size in tiles, non-empty tiles, unique tiles (and with H/V flips, which the
     hardware does for free), colours, tiles with more than 15 colours (too many for one 4bpp
     palette), the most unique tiles inside one 240 x 160 screen (plus a tile of scroll margin),
     and tile memory at 4 and 8 bits per pixel against the hardware limits.
Prints a Markdown table; nothing is written to the repository.
"""
import csv
import os
import struct
import subprocess
import sys
from fractions import Fraction

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import avm1  # noqa: E402

LAYERS = ("BackGFX", "FrontGFX")
# GBA limits (see docs/port/art.md for sources)
BG_TILE_INDEX_MAX = 1024        # 10-bit tile index in a regular background map entry
BG_TILE_VRAM = 64 * 1024        # four 16 KB character blocks in the tile modes
TILE4, TILE8 = 32, 64           # bytes per 8 x 8 tile at 4 and 8 bits per pixel


def char_tags(tags):
    """character id -> tag code, for every defining tag at the top level."""
    out = {}
    for t in tags:
        if t.code in (2, 22, 32, 83, 39, 6, 21, 35, 36, 20, 90, 37, 11, 33, 10, 48, 75, 34, 7, 46, 84):
            out[struct.unpack_from("<H", t.body, 0)[0]] = t.code
    return out


def place_info(t):
    """(depth, char id or None, has clip actions) for PlaceObject2/3."""
    b = t.body
    f1 = b[0]
    if t.code == 26:
        p = 1
    else:  # PlaceObject3
        f2 = b[1]
        p = 2
    depth = struct.unpack_from("<H", b, p)[0]
    p += 2
    if t.code == 70 and (f2 & 0x08 or (f2 & 0x10 and f1 & 0x02)):  # class name
        p = b.index(0, p) + 1
    ch = struct.unpack_from("<H", b, p)[0] if f1 & 0x02 else None
    return depth, ch, bool(f1 & 0x80)


def scripted_sprites(tags):
    """ids of sprites that contain a script (DoAction or clip actions) at any depth."""
    sprites = {struct.unpack_from("<H", t.body, 0)[0]: t for t in tags if t.code == 39}
    memo = {}

    def has(sid, seen=()):
        if sid in memo:
            return memo[sid]
        if sid in seen or sid not in sprites:
            return False
        r = False
        for c in sprites[sid].children[1]:
            if c.code in (12, 59):
                r = True
            elif c.code in (26, 70):
                _, ch, acts = place_info(c)
                if acts or (ch is not None and has(ch, seen + (sid,))):
                    r = True
            if r:
                break
        memo[sid] = r
        return r
    return {s for s in sprites if has(s)}


def strip_objects(tags, layer_ids, object_chars, kinds):
    removed = {}
    for t in tags:
        if t.code != 39:
            continue
        sid = struct.unpack_from("<H", t.body, 0)[0]
        if sid not in layer_ids:
            continue
        kept, dropped_depths, n = [], set(), 0
        for c in t.children[1]:
            if c.code in (26, 70):
                depth, ch, acts = place_info(c)
                if ch is not None:
                    if kinds.get(ch) == 39 and (ch in object_chars or acts):
                        dropped_depths.add(depth)
                        n += 1
                        continue
                    dropped_depths.discard(depth)
                elif depth in dropped_depths:
                    continue
            elif c.code == 28 and struct.unpack_from("<H", c.body, 0)[0] in dropped_depths:  # RemoveObject2
                continue
            kept.append(c)
        t.children = (t.children[0], kept)
        removed[sid] = n
    return removed


def tile_stats(path):
    im = np.asarray(Image.open(path).convert("RGBA"))
    h, w = im.shape[:2]
    H, W = (h + 7) // 8 * 8, (w + 7) // 8 * 8
    pad = np.zeros((H, W, 4), np.uint8)
    pad[:h, :w] = im
    a = pad[..., 3]
    semi = int(((a > 0) & (a < 255)).sum())
    c15 = ((pad[..., 0].astype(np.uint16) >> 3) | ((pad[..., 1].astype(np.uint16) >> 3) << 5)
           | ((pad[..., 2].astype(np.uint16) >> 3) << 10))
    c15 = np.where(a >= 128, c15, 0x8000)  # 0x8000 = transparent
    tiles = c15.reshape(H // 8, 8, W // 8, 8).swapaxes(1, 2).reshape(-1, 8, 8)
    filled = (tiles != 0x8000).any(axis=(1, 2))
    nonempty = tiles[filled]
    uniq = {t.tobytes() for t in nonempty}
    ids, uniqf = np.full(len(tiles), -1, np.int32), {}
    for i in np.flatnonzero(filled):
        tt = tiles[i]
        key = min(v.tobytes() for v in (tt, tt[:, ::-1], tt[::-1, :], tt[::-1, ::-1]))
        ids[i] = uniqf.setdefault(key, len(uniqf))
    # Peak unique tiles inside one GBA screen (30 x 20 tiles) plus one tile of scroll margin,
    # over every whole-tile camera position: what a streaming engine must hold at once.
    grid = ids.reshape(H // 8, W // 8)
    gh, gw = min(21, grid.shape[0]), min(31, grid.shape[1])
    peak = 0
    for y in range(grid.shape[0] - gh + 1):
        band = grid[y:y + gh]
        counts = {}
        for x in range(grid.shape[1]):
            for v in band[:, x]:
                if v >= 0:
                    counts[v] = counts.get(v, 0) + 1
            if x >= gw:
                for v in band[:, x - gw]:
                    if v >= 0:
                        counts[v] -= 1
                        if counts[v] == 0:
                            del counts[v]
            if x >= gw - 1 and len(counts) > peak:
                peak = len(counts)
    opaque = c15[c15 != 0x8000]
    per_tile = [len(set(np.unique(t)) - {0x8000}) for t in nonempty]
    over15 = sum(1 for n in per_tile if n > 15)
    return {
        "px": f"{w} × {h}", "map": f"{W // 8} × {H // 8}", "tiles": len(nonempty),
        "unique": len(uniq), "unique_flip": len(uniqf), "colours": int(len(np.unique(opaque))),
        "over15": over15, "median_cols": int(np.median(per_tile)) if per_tile else 0,
        "semi": semi, "peak": peak,
    }


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    swf, jar, course, work = sys.argv[1:5]
    zooms = [Fraction(z) for z in sys.argv[5:]] or [Fraction(1), Fraction(8, 15)]
    raw, header, tags, trailer = avm1.load_swf(swf)
    name_to_id = {nm: cid for cid, nm in avm1.exports_of(tags).items()}
    layer_ids = {name_to_id[course + l]: l for l in LAYERS if course + l in name_to_id}
    if not layer_ids:
        sys.exit(f"no art layers named {course}BackGFX/{course}FrontGFX")
    object_chars = {int(r["char_id"]) for r in csv.DictReader(open(os.path.join(ROOT, "data", "level_objects.csv")))}
    object_chars |= scripted_sprites(tags)
    kinds = char_tags(tags)
    removed = strip_objects(tags, set(layer_ids), object_chars, kinds)
    os.makedirs(work, exist_ok=True)
    stripped = os.path.join(work, f"{course}-scenery.swf")
    open(stripped, "wb").write(avm1.save_swf(header, tags, trailer, compress=raw[:3] == b"CWS"))
    print(f"### {course}\n")
    print("Objects removed from the art layers: " +
          ", ".join(f"{layer_ids[i]} {n}" for i, n in sorted(removed.items())) + "\n")
    print("| Layer | Zoom | Size (px) | Map (tiles) | Non-empty tiles | Unique | Unique with flips | "
          "Peak unique per screen | Colours (15-bit) | Tiles > 15 colours | 4bpp KB | 8bpp KB |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for z in zooms:
        out = os.path.join(work, f"z{float(z):.4f}")
        subprocess.run(["java", "-Xmx6g", "-jar", jar, "-selectid", ",".join(map(str, sorted(layer_ids))),
                        "-select", "1", "-zoom", f"{float(z):.6f}", "-format", "sprite:png",
                        "-export", "sprite", out, stripped],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for sid, layer in sorted(layer_ids.items()):
            png = os.path.join(out, f"DefineSprite_{sid}_{course}{layer}", "1.png")
            s = tile_stats(png)
            print(f"| {layer} | {z} | {s['px']} | {s['map']} | {s['tiles']} | {s['unique']} | "
                  f"{s['unique_flip']} | {s['peak']} | {s['colours']} | {s['over15']} | "
                  f"{s['unique_flip'] * TILE4 / 1024:.0f} | {s['unique_flip'] * TILE8 / 1024:.0f} |")
    print(f"\nLimits: one background map indexes at most {BG_TILE_INDEX_MAX} tiles; tile memory for all "
          f"backgrounds is {BG_TILE_VRAM // 1024} KB ({BG_TILE_VRAM // TILE4} tiles at 4bpp, "
          f"{BG_TILE_VRAM // TILE8} at 8bpp).")


if __name__ == "__main__":
    main()
