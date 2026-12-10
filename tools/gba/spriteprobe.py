#!/usr/bin/env python3
"""GBA sprite probe: how big are a character's animation frames in GBA terms?

usage: python3 -I tools/gba/spriteprobe.py <sm63.swf> <ffdec-cli.jar> <work_dir> <zoom> <parent_sprite_id>

Bring your own SWF. Renders every frame of every child sprite of <parent_sprite_id> (for Mario,
1732 `Mario`; for Luigi, 2085) with FFDec at <zoom> (e.g. 1 or 8/15) into <work_dir>, then
for each frame finds the opaque box (alpha >= 128) and cuts it into 8 x 8 tiles in 15-bit
colour. Prints: frames, largest frame, frames wider or taller than 64 px (the largest
single GBA sprite), tiles per frame, unique tiles over all frames (with H/V flips), and the
colours used. Nothing is written to the repository.
"""
import csv
import glob
import os
import subprocess
import sys
from fractions import Fraction

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def frame_tiles(path):
    im = np.asarray(Image.open(path).convert("RGBA"))
    a = im[..., 3] >= 128
    if not a.any():
        return None
    ys, xs = np.nonzero(a)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = im[y0:y1, x0:x1]
    h, w = crop.shape[:2]
    H, W = (h + 7) // 8 * 8, (w + 7) // 8 * 8
    c15 = np.full((H, W), 0x8000, np.uint16)
    rgb = crop[..., :3].astype(np.uint16)
    v = (rgb[..., 0] >> 3) | ((rgb[..., 1] >> 3) << 5) | ((rgb[..., 2] >> 3) << 10)
    c15[:h, :w] = np.where(crop[..., 3] >= 128, v, 0x8000)
    tiles = c15.reshape(H // 8, 8, W // 8, 8).swapaxes(1, 2).reshape(-1, 8, 8)
    keys = set()
    for t in tiles:
        if (t != 0x8000).any():
            keys.add(min(x.tobytes() for x in (t, t[:, ::-1], t[::-1, :], t[::-1, ::-1])))
    cols = set(np.unique(c15[c15 != 0x8000]).tolist())
    return w, h, (W // 8) * (H // 8), keys, cols


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    swf, jar, work, zoom, parent = sys.argv[1:6]
    z = Fraction(zoom)
    row = next(r for r in csv.DictReader(open(os.path.join(ROOT, "data", "sprite_assets.csv"))) if r["char_id"] == parent)
    kids = row["child_sprites"].split()
    out = os.path.join(work, f"sprites-{parent}-z{float(z):.4f}")
    subprocess.run(["java", "-Xmx6g", "-jar", jar, "-selectid", ",".join(kids), "-zoom", f"{float(z):.6f}",
                    "-format", "sprite:png", "-export", "sprite", out, swf],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    frames, big, tiles_per, allkeys, allcols, widest = 0, 0, [], set(), set(), (0, 0, "")
    for d in sorted(glob.glob(os.path.join(out, "DefineSprite_*"))):
        for f in glob.glob(os.path.join(d, "*.png")):
            r = frame_tiles(f)
            if r is None:
                continue
            w, h, nt, keys, cols = r
            frames += 1
            tiles_per.append(nt)
            allkeys |= keys
            allcols |= cols
            if w > 64 or h > 64:
                big += 1
            if w * h > widest[0] * widest[1]:
                widest = (w, h, os.path.basename(d) + "/" + os.path.basename(f))
    print(f"| {parent} {row['export_name']} | {z} | {len(kids)} | {frames} | {widest[0]} × {widest[1]} | {big} | "
          f"{int(np.median(tiles_per))} / {max(tiles_per)} | {len(allkeys)} | {len(allkeys) * 32 // 1024} | {len(allcols)} |")


if __name__ == "__main__":
    main()
