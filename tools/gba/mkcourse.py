#!/usr/bin/env python3
"""Convert one course's scenery from your own SM63 SWF into GBA background data.

usage: python3 -I tools/gba/mkcourse.py <sm63.swf> <ffdec-cli.jar> <course> <work_dir> <out.bin> [scale]

Bring your own SWF; the output is built from it and must not be committed or shared.
Layers (GBA background, priority, scroll): FarBackground (BG3, fixed), Background (BG2, 1/10
of the camera; or MidBackground at 1/5, or CloseBackground at 1/2, whichever the course uses
first), BackGFX (BG1, 1) and FrontGFX (BG0, 1, drawn over Mario). Scale (default 1, the
original size; 1/2 shows 480 x 320 game pixels on the GBA screen). Scripted objects are
removed first (see artprobe.py).

Colours: all layers share the 16 background palettes of 15 colours (+ transparent). Tiles are
clustered by colour into 16 groups, each group gets its own 15 colours (weighted k-means), and
each tile moves to the palette that draws it with the least error, over a few rounds
(pack_palettes). Tiles are de-duplicated with H/V flips. BackGFX and FrontGFX share tile pool A
(640 tile slots from character block 0); the two background layers share pool B (768 slots,
VRAM 0x5000-0xBFFF). A pool may hold more tiles than it has slots: the GBA program loads tiles
into slots as they come into view (gba/main.c), so what has to fit is the most tiles of a pool
that are in view at once ("peak", measured here over camera positions every 8 px). If pool B's
peak doesn't fit, FarBackground is dropped and its main colour becomes the backdrop.

Output format (little-endian, offsets from the file start, all 4-byte aligned):
  0   char[4] "SM6B", u16 version 2, u16 layer count
  8   u32 palette offset (256 x u16 BGR555), u16 backdrop colour, u16 pad
  16  u32 pool A tiles offset, u32 pool A tile count, u32 pool B offset, u32 pool B count
  32  u16 scale numerator, u16 scale denominator, u16 pool A peak, u16 pool B peak, 8 pad
  48  layers, 32 bytes each:
      u8 bg, u8 priority, u8 pool (0 = A, 1 = B), u8 scroll divisor (0 = fixed, else 1/n),
      i32 origin x, i32 origin y   (level origin inside the layer image, GBA pixels)
      u16 map width, u16 map height (tiles), u32 map offset, pad
  maps: u32 entries, row-major: bits 0-15 tile number in the pool (0 = transparent),
        bit 16 horizontal flip, bit 17 vertical flip, bits 20-23 palette bank
  A layer's screen position: left = origin x + floor(camera x * scale / divisor) - 120, the same
  for y with 80 (camera = level point at the screen centre; a fixed layer uses the camera 0).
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

ZOOM = Fraction(1)
TRANSPARENT = 0x8000
POOL_MAX = {0: 640, 1: 768}  # VRAM slots incl. the blank tile; see gba/scenery.c
WIN_W, WIN_H = 32, 22  # tiles kept in each map ring: the visible 31 x 21 plus margin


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


def pack4(g):
    v = g.reshape(64).astype(np.uint8)
    return bytes((v[0::2] & 15) | ((v[1::2] & 15) << 4))


def kmeans_colours(cols, weights, k, rng, iters=12):
    """Weighted k-means on RGB colours; returns up to k centres rounded to 15-bit steps."""
    if len(cols) <= k:
        return np.unique((np.round(cols / 8).clip(0, 31) * 8), axis=0)
    p = weights / weights.sum()
    centres = [cols[rng.choice(len(cols), p=p)]]
    dist = ((cols - centres[0]) ** 2).sum(1)
    for _ in range(1, k):
        q = dist * weights
        if q.sum() == 0:
            break
        centres.append(cols[rng.choice(len(cols), p=q / q.sum())])
        dist = np.minimum(dist, ((cols - centres[-1]) ** 2).sum(1))
    c = np.array(centres, float)
    for _ in range(iters):
        a = ((cols[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        for j in range(len(c)):
            s = a == j
            if s.any():
                c[j] = (cols[s] * weights[s, None]).sum(0) / weights[s].sum()
    return np.unique(np.round(c / 8).clip(0, 31) * 8, axis=0)


def pack_palettes(layers, nbanks=16, iters=5, seed=1):
    """Group tiles into nbanks palettes of 15 colours, the standard way: tiles are clustered by
    colour, each cluster gets its own 15 colours (weighted k-means), each tile then moves to the
    palette that draws it with the least error, a few rounds. Returns the banks (15-bit colour
    lists), per layer the bank of every tile (-1 = empty) and its 64 pixel indices (0 =
    transparent, 1-15 = bank colour), and the mean colour error of opaque pixels."""
    rng = np.random.default_rng(seed)
    flat = [t.reshape(len(t), 64) for _, _, t in layers]
    allt = np.concatenate(flat)
    uniq, inv, cnt = np.unique(allt, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    mask = uniq != TRANSPARENT
    keep = np.nonzero(mask.any(1))[0]
    U, M, W = uniq[keep], mask[keep], cnt[keep].astype(float)
    rgb = rgb_of(np.where(M, U, 0)).astype(float)           # (n, 64, 3)
    mean = (rgb * M[..., None]).sum(1) / M.sum(1)[:, None]
    centres = mean[rng.choice(len(mean), size=min(nbanks, len(mean)), replace=False, p=W / W.sum())]
    assign = ((mean[:, None, :] - centres[None]) ** 2).sum(-1).argmin(1)

    def errors(cols):
        out = np.empty(len(U))
        idx = np.empty((len(U), 64), np.uint8)
        for s in range(0, len(U), 1024):
            d = ((rgb[s:s + 1024, :, None, :] - cols[None, None]) ** 2).sum(-1)
            idx[s:s + 1024] = d.argmin(-1)
            out[s:s + 1024] = (d.min(-1) * M[s:s + 1024]).sum(1)
        return out, idx

    for it in range(iters + 1):
        banks = []
        for b in range(len(centres)):
            sel = assign == b
            if not sel.any():
                banks.append(None)
                continue
            px = rgb[sel][M[sel]]
            wt = np.repeat(W[sel], M[sel].sum(1))
            cols, ci = np.unique(px, axis=0, return_inverse=True)
            cw = np.bincount(ci.reshape(-1), weights=wt)
            banks.append(kmeans_colours(cols, cw, 15, rng))
        err = np.full((len(U), len(banks)), np.inf)
        idxs = [None] * len(banks)
        for b, cols in enumerate(banks):
            if cols is not None:
                err[:, b], idxs[b] = errors(cols)
        assign = err.argmin(1)
    best_err = err[np.arange(len(U)), assign]
    mean_err = float(np.sqrt((best_err * W).sum() / (M.sum(1) * W).sum()))
    # renumber the banks that are used
    used = sorted(set(assign.tolist()))
    renum = {b: i for i, b in enumerate(used)}
    bank_lists = []
    for b in used:
        c = (banks[b] // 8).astype(int)
        bank_lists.append([int(x[0]) | (int(x[1]) << 5) | (int(x[2]) << 10) for x in c])
    tile_bank_u = np.full(len(uniq), -1, int)
    tile_idx_u = np.zeros((len(uniq), 64), np.uint8)
    for k, u in enumerate(keep):
        b = assign[k]
        tile_bank_u[u] = renum[b]
        tile_idx_u[u] = np.where(M[k], idxs[b][k] + 1, 0)
    tile_bank, tile_idx, pos = [], [], 0
    for f in flat:
        sl = inv[pos:pos + len(f)]
        tile_bank.append(tile_bank_u[sl])
        tile_idx.append(tile_idx_u[sl])
        pos += len(f)
    return bank_lists, tile_bank, tile_idx, mean_err


def pool_peaks(layers, maps):
    """Most distinct tiles per pool in view at once (ring windows of WIN_W x WIN_H tiles), over
    camera positions every 8 game pixels that show any part of a scrolling layer."""
    metas = [m for _, m, _ in layers]
    xs, ys = [], []
    for sid, bg, prio, pool, div, origin, w, h in metas:
        if div:
            # camera range that puts this layer's image on screen
            xs += [Fraction(-origin[0] * div, 1) / ZOOM, Fraction((w * 8 - origin[0]) * div, 1) / ZOOM]
            ys += [Fraction(-origin[1] * div, 1) / ZOOM, Fraction((h * 8 - origin[1]) * div, 1) / ZOOM]
    cx = np.arange(int(min(xs)) - 120, int(max(xs)) + 128, 8)
    cy = np.arange(int(min(ys)) - 80, int(max(ys)) + 88, 8)
    peaks = [0, 0]
    for p in (0, 1):
        idx = [i for i, m in enumerate(metas) if m[3] == p]
        if not idx:
            continue
        best = 0
        padded = []
        for i in idx:
            m = maps[i] & 0xFFFF
            padded.append(np.pad(m, ((WIN_H, WIN_H), (WIN_W, WIN_W))))
        for camy in cy:
            for camx in cx:
                parts = []
                for i, pm in zip(idx, padded):
                    sid, bg, prio, pool, div, origin, w, h = metas[i]
                    if div:
                        px = origin[0] + int(np.floor(camx * ZOOM / div)) - 120
                        py = origin[1] + int(np.floor(camy * ZOOM / div)) - 80
                    else:
                        px, py = origin[0] - 120, origin[1] - 80
                    tx, ty = (px >> 3) + WIN_W, (py >> 3) + WIN_H
                    tx = min(max(tx, 0), pm.shape[1] - WIN_W)
                    ty = min(max(ty, 0), pm.shape[0] - WIN_H)
                    parts.append(pm[ty:ty + WIN_H, tx:tx + WIN_W].ravel())
                n = len(np.unique(np.concatenate(parts)))
                best = max(best, n - 1)  # tile 0 is the fixed transparent slot
        peaks[p] = best
    return peaks


def main():
    global ZOOM
    if len(sys.argv) not in (6, 7):
        sys.exit(__doc__)
    swf, jar, course, work, out_path = sys.argv[1:6]
    if len(sys.argv) == 7:
        ZOOM = Fraction(sys.argv[6])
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
        bank_lists, tile_bank, tile_idx, err = pack_palettes(layers)

        # Encode tiles per pool, de-duplicated with flips.
        pools = {0: [bytes(32)], 1: [bytes(32)]}  # tile 0 = transparent
        pool_index = {0: {bytes(32): 0}, 1: {bytes(32): 0}}
        maps = []
        for li, (name, meta, t) in enumerate(layers):
            sid, bg, prio, pool, div, origin, w, h = meta
            entries = np.zeros(len(t), np.uint32)
            for ti in range(len(t)):
                bi = int(tile_bank[li][ti])
                if bi < 0:
                    continue
                g = tile_idx[li][ti].reshape(8, 8)
                found = None
                for v, f in ((g, 0), (g[:, ::-1], 1), (g[::-1, :], 2), (g[::-1, ::-1], 3)):
                    packed = pack4(v)
                    if packed in pool_index[pool]:
                        found = (pool_index[pool][packed], f)
                        break
                if found is None:
                    packed = pack4(g)
                    pool_index[pool][packed] = len(pools[pool])
                    pools[pool].append(packed)
                    found = (len(pools[pool]) - 1, 0)
                n, f = found
                entries[ti] = n | ((f & 1) << 16) | ((f >> 1) << 17) | (bi << 20)
            maps.append(entries.reshape(h, w))
        peaks = pool_peaks(layers, maps)
        if peaks[1] > POOL_MAX[1] - 1 and any(n == "FarBackground" for n, _, _ in layers):
            print(f"pool B needs {peaks[1]} tiles in view at once (max {POOL_MAX[1] - 1}): dropping FarBackground, "
                  "the sky becomes the backdrop colour")
            layers = [x for x in layers if x[0] != "FarBackground"]
            continue
        for p in (0, 1):
            if peaks[p] > POOL_MAX[p] - 1:
                sys.exit(f"pool {'AB'[p]} needs {peaks[p]} tiles in view at once, more than {POOL_MAX[p] - 1}")

        palette = np.zeros(256, np.uint16)
        for bi, bl in enumerate(bank_lists):
            for k, c in enumerate(bl):
                palette[bi * 16 + 1 + k] = c
        palette[0] = backdrop

        # Assemble.
        hdr_len = 48 + 32 * len(layers)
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
            moff = put(m.astype("<u4").tobytes())
            recs.append(struct.pack("<BBBBiiHHI12x", bg, prio, pool, div, origin[0], origin[1], w, h, moff))
        struct.pack_into("<4sHHIHHIIIIHHHH8x", blob, 0, b"SM6B", 2, len(layers), pal_off, backdrop, 0,
                         a_off, len(pools[0]), b_off, len(pools[1]),
                         ZOOM.numerator, ZOOM.denominator, peaks[0], peaks[1])
        for i, r in enumerate(recs):
            blob[48 + 32 * i:80 + 32 * i] = r
        open(out_path, "wb").write(bytes(blob))
        print(f"palettes: {len(bank_lists)} banks, {sum(len(b) for b in bank_lists)} colours; pool A {len(pools[0])} tiles, "
              f"pool B {len(pools[1])} tiles; in view at once: A {peaks[0]}, B {peaks[1]}; mean colour error {err:.1f} (RGB distance, 0-255 scale); {len(blob)} bytes -> {out_path}")
        break

if __name__ == "__main__":
    main()
