#!/usr/bin/env python3
"""Convert one course's collision layers from your own SM63 SWF into 1-bit masks.

usage: python3 -I tools/gba/mkcollide.py <sm63.swf> <ffdec-cli.jar> <course> <work_dir> <out.bin> [threshold]

The original tests the player against whole layers with MovieClip.hitTest(x, y, true), which
Flash Player answers from the layer's drawn image at screen resolution
(docs/port/README.md section 6). So each layer is rendered at full scale (1 game pixel = 1
mask pixel) and a pixel counts as solid when its coverage (alpha) is at least `threshold`
(0-255, default 128). Layers missing from the course are left out.

Coordinates: a layer's own (local) coordinates are the level coordinates the engine uses, since
every course layer is attached at the same place (src/as/frame_3/DoAction.as:48-64). The point
(x, y) is in pixel (floor(x + ox), floor(y + oy)), where (ox, oy) is the layer origin inside the
image, stored in twips (1/20 px) because FFDec's image bounds are not whole pixels.

Output (little-endian, 4-byte aligned):
  0   char[4] "SM6C", u16 version 1, u16 layer count
  8   layers, 24 bytes each:
      u8 kind (0 Platforms, 1 BPlatforms, 2 Water, 3 Lava, 4 Ice, 5 Puddle, 6 Edge, 7 CamEdge),
      u8 pad[3], i32 origin x (twips), i32 origin y (twips), u16 width, u16 height,
      u32 bytes per row, u32 bits offset
  bits: rows of width bits, LSB first, each row padded to a multiple of 32 bits.
Built from your SWF: don't commit or share the output.
"""
import os
import re
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import avm1  # noqa: E402

KINDS = ["Platforms", "BPlatforms", "Water", "Lava", "Ice", "Puddle", "Edge", "CamEdge"]


def render_full(jar, swf, sid, work):
    """Coverage (alpha, uint8) of frame 1 of sprite sid at scale 1, and its origin in twips."""
    png_dir = os.path.join(work, "png")
    svg_dir = os.path.join(work, "svg")
    for fmt, d, extra in (("sprite:png", png_dir, ["-zoom", "1"]), ("sprite:svg", svg_dir, [])):
        subprocess.run(["java", "-Xmx6g", "-jar", jar, "-selectid", str(sid), "-select", "1"] + extra +
                       ["-format", fmt, "-export", "sprite", d, swf],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sub = [x for x in os.listdir(png_dir) if x.startswith(f"DefineSprite_{sid}_") or x == f"DefineSprite_{sid}"][0]
    im = np.asarray(Image.open(os.path.join(png_dir, sub, "1.png")).convert("RGBA"))
    svg = open(os.path.join(svg_dir, sub, "1.svg"), encoding="utf-8").read()
    m = re.search(r'<g transform="matrix\(1\.0, 0\.0, 0\.0, 1\.0, ([-0-9.]+), ([-0-9.]+)\)"', svg)
    ox, oy = (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
    return im[..., 3], (round(ox * 20), round(oy * 20))


def main():
    if len(sys.argv) not in (6, 7):
        sys.exit(__doc__)
    swf, jar, course, work, out = sys.argv[1:6]
    thr = int(sys.argv[6]) if len(sys.argv) == 7 else 128
    os.makedirs(work, exist_ok=True)
    _, _, tags, _ = avm1.load_swf(swf)
    ids = {nm: cid for cid, nm in avm1.exports_of(tags).items()}
    layers = []
    for k, name in enumerate(KINDS):
        sid = ids.get(course + name)
        if sid is None:
            continue
        a, (ox, oy) = render_full(jar, swf, sid, os.path.join(work, name))
        solid = a >= thr
        h, w = solid.shape
        words = (w + 31) // 32
        padded = np.zeros((h, words * 32), bool)
        padded[:, :w] = solid
        bits = np.packbits(padded, axis=1, bitorder="little").tobytes()
        layers.append((k, ox, oy, w, h, words * 4, bits))
        print(f"{name}: sprite {sid}, {w} x {h} px, origin ({ox / 20}, {oy / 20}), {int(solid.sum())} solid px")
    blob = bytearray(8 + 24 * len(layers))
    struct.pack_into("<4sHH", blob, 0, b"SM6C", 1, len(layers))
    for i, (k, ox, oy, w, h, stride, bits) in enumerate(layers):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(bits)
        struct.pack_into("<B3xiiHHII", blob, 8 + 24 * i, k, ox, oy, w, h, stride, off)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "wb").write(bytes(blob))
    print(f"{len(blob)} bytes -> {out}")


if __name__ == "__main__":
    main()
