#!/usr/bin/env python3
"""Summarise artprobe.py results for many courses.

usage: python3 -I tools/gba/artsummary.py <dir with <course>.md files from artprobe.py>

Prints one Markdown row per course (BackGFX + FrontGFX together) at zoom 1 and 8/15:
unique tiles with flips, peak unique tiles on one screen, 15-bit colours (largest layer),
then a short distribution summary against the GBA limits.
"""
import glob
import os
import re
import statistics
import sys


def parse(path):
    rows = {}
    for line in open(path):
        m = re.match(r"\| (BackGFX|FrontGFX) \| (\S+) \| ([^|]+) \| ([^|]+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", line)
        if m:
            layer, z = m.group(1), m.group(2)
            rows.setdefault(z, {})[layer] = dict(tiles=int(m.group(5)), uniq=int(m.group(7)),
                                                peak=int(m.group(8)), cols=int(m.group(9)))
    return rows


def main():
    res = {}
    for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.md"))):
        r = parse(f)
        if r:
            res[os.path.basename(f)[:-3]] = r
    print("| Course | Unique tiles, 1× | Peak per screen, 1× | Unique tiles, 8/15 | Peak per screen, 8/15 | Most colours in a layer |")
    print("|---|---|---|---|---|---|")
    summ = {"1": [], "8/15": []}
    for c, r in res.items():
        cells = []
        for z in ("1", "8/15"):
            L = r.get(z, {})
            u = sum(v["uniq"] for v in L.values())
            p = sum(v["peak"] for v in L.values())
            summ[z].append((u, p, c))
            cells += [str(u), str(p)]
        cols = max(v["cols"] for z in r.values() for v in z.values())
        print(f"| {c} | " + " | ".join(cells) + f" | {cols} |")
    print()
    for z, v in summ.items():
        us = sorted(x[0] for x in v)
        ps = sorted(x[1] for x in v)
        worst = max(v, key=lambda x: x[1])
        print(f"- Zoom {z}: {len(v)} courses. Unique tiles (both layers) median {statistics.median(us):.0f}, "
              f"max {us[-1]}; {sum(1 for x in us if x <= 2048)} courses fit 2048 tiles (all 64 KB at 4bpp). "
              f"Peak unique tiles on one screen median {statistics.median(ps):.0f}, max {ps[-1]} ({worst[2]}); "
              f"{sum(1 for x in ps if x <= 1024)} courses stay within 1024.")


if __name__ == "__main__":
    main()
