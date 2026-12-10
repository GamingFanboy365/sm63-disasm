#!/usr/bin/env python3
"""Summarise artprobe.py results for many courses and scales.

usage: python3 -I tools/gba/artsummary.py <dir> [<dir> ...]

Each <dir> holds <course>.md files written by artprobe.py (any zooms). Prints one Markdown
row per course with, for every scale found, the unique tiles of BackGFX + FrontGFX together
(with flips) and the peak unique tiles on one screen, then one summary line per scale
against the GBA limits (2048 tiles = all 64 KB of background tile memory at 4bpp; 1024 tiles
= what one background can index).
"""
import glob
import os
import re
import statistics
import sys
from fractions import Fraction

ROW = re.compile(r"\| (BackGFX|FrontGFX) \| (\S+) \| [^|]+ \| [^|]+ \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|")


def main():
    res = {}
    for d in sys.argv[1:]:
        for f in sorted(glob.glob(os.path.join(d, "*.md"))):
            c = os.path.basename(f)[:-3]
            for line in open(f):
                m = ROW.match(line)
                if m:
                    res.setdefault(c, {}).setdefault(m.group(2), {})[m.group(1)] = (int(m.group(5)), int(m.group(6)))
    zooms = sorted({z for r in res.values() for z in r}, key=lambda z: -Fraction(z))
    print("| Course | " + " | ".join(f"Unique {z} | Peak {z}" for z in zooms) + " |")
    print("|---|" + "---|---|" * len(zooms))
    summ = {z: [] for z in zooms}
    for c in sorted(res):
        cells = []
        for z in zooms:
            L = res[c].get(z)
            if not L:
                cells += ["", ""]
                continue
            u, p = sum(v[0] for v in L.values()), sum(v[1] for v in L.values())
            summ[z].append((u, p, c))
            cells += [str(u), str(p)]
        print(f"| {c} | " + " | ".join(cells) + " |")
    print()
    for z in zooms:
        v = summ[z]
        us, ps = sorted(x[0] for x in v), sorted(x[1] for x in v)
        wu, wp = max(v), max(v, key=lambda x: x[1])
        print(f"- Scale {z}: {len(v)} courses. Unique tiles median {statistics.median(us):.0f}, max {us[-1]} "
              f"({wu[2]}); {sum(1 for x in us if x <= 2048)} fit in 2048. Peak on one screen median "
              f"{statistics.median(ps):.0f}, max {ps[-1]} ({wp[2]}); {sum(1 for x in ps if x <= 1024)} within 1024.")


if __name__ == "__main__":
    main()
