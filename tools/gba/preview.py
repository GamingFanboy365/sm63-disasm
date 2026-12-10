#!/usr/bin/env python3
"""Decode a mkcourse.py asset file back into pictures, the way the GBA would show it.

usage: python3 -I tools/gba/preview.py <assets.bin> <out_dir> [camera_x camera_y ...]

Writes one PNG per layer (the whole layer map, palette applied, transparent shown as the
backdrop colour) and, for each camera position (level coordinates, the point at the screen
centre), a 240 x 160 composite of all layers in priority order. For checking the converter
without an emulator; the output is built from your own SWF and stays out of the repository.
"""
import os
import struct
import sys

import numpy as np
from PIL import Image


def load(path):
    b = open(path, "rb").read()
    magic, ver, n, pal_off, backdrop, _, a_off, a_n, b_off, b_n = struct.unpack_from("<4sHHIHHIIII", b, 0)
    assert magic == b"SM6B" and ver == 2, (magic, ver)
    num, den = struct.unpack_from("<HH", b, 32)
    pal = np.frombuffer(b, "<u2", 256, pal_off)
    pools = [np.frombuffer(b, np.uint8, a_n * 32, a_off).reshape(a_n, 32),
             np.frombuffer(b, np.uint8, b_n * 32, b_off).reshape(b_n, 32)]
    layers = []
    for i in range(n):
        bg, prio, pool, div, ox, oy, w, h, moff = struct.unpack_from("<BBBBiiHHI", b, 48 + 32 * i)
        m = np.frombuffer(b, "<u4", w * h, moff).reshape(h, w)
        layers.append(dict(bg=bg, prio=prio, pool=pool, div=div, ox=ox, oy=oy, w=w, h=h, map=m))
    return pal, backdrop, pools, layers, num / den


def rgb(c):
    c = np.asarray(c, np.int32)
    return np.stack([(c & 31) << 3, ((c >> 5) & 31) << 3, ((c >> 10) & 31) << 3], -1).astype(np.uint8)


def layer_image(pal, pools, L):
    """(H, W) array of palette indices (0 = transparent) for the whole layer."""
    out = np.zeros((L["h"] * 8, L["w"] * 8), np.int32)
    pool = pools[L["pool"]]
    for y in range(L["h"]):
        for x in range(L["w"]):
            e = int(L["map"][y, x])
            n, hf, vf, pb = e & 0xFFFF, (e >> 16) & 1, (e >> 17) & 1, (e >> 20) & 15
            if n == 0:
                continue
            raw = pool[n]
            px = np.empty(64, np.int32)
            px[0::2] = raw & 15
            px[1::2] = raw >> 4
            g = px.reshape(8, 8)
            if hf:
                g = g[:, ::-1]
            if vf:
                g = g[::-1, :]
            out[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = np.where(g > 0, pb * 16 + g, 0)
    return out


def main():
    pal, backdrop, pools, layers, scale = load(sys.argv[1])
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    cams = [float(v) for v in sys.argv[3:]]
    imgs = []
    for L in layers:
        idx = layer_image(pal, pools, L)
        imgs.append(idx)
        a = np.where(idx > 0, pal[idx], backdrop)
        Image.fromarray(rgb(a)).save(os.path.join(out, f"layer_bg{L['bg']}.png"))
    for k in range(0, len(cams) - 1, 2):
        b, c = cams[k], cams[k + 1]
        screen = np.full((160, 240), backdrop, np.int32)
        for L, idx in sorted(zip(layers, imgs), key=lambda z: (-z[0]["prio"], -z[0]["bg"])):
            if L["div"] == 0:
                hofs, vofs = L["ox"] - 120, L["oy"] - 80
            else:
                hofs = L["ox"] + int(np.floor(b * scale / L["div"])) - 120
                vofs = L["oy"] + int(np.floor(c * scale / L["div"])) - 80
            ys, xs = np.mgrid[0:160, 0:240]
            yy, xx = ys + vofs, xs + hofs
            ok = (yy >= 0) & (yy < idx.shape[0]) & (xx >= 0) & (xx < idx.shape[1])
            v = np.zeros((160, 240), np.int32)
            v[ok] = idx[yy[ok], xx[ok]]
            screen = np.where(v > 0, pal[v], screen)
        Image.fromarray(rgb(screen)).save(os.path.join(out, f"screen_{int(b)}_{int(c)}.png"))


if __name__ == "__main__":
    main()
