#!/usr/bin/env python3
"""Compare two reference-run logs (REF / REFW lines from mkref.py probes).

usage: python3 -I tools/research/refruns/compare.py <reference.txt> <other.txt> [tolerance_px]

Prints the first tick where Mario's state differs (position beyond the tolerance,
default 0, or any other field), the largest position gap, and the first world-hash
or random-seed mismatch. Exit status 0 when the logs match, 1 otherwise. A port
writes the same log format and uses this against the committed Flash Player logs.
"""
import re
import sys


def load(path):
    ref, world, head = {}, {}, {}
    for line in open(path, errors="replace"):
        line = line.strip()
        m = re.match(r"REF t=(\d+) (.*)", line)
        if m:
            ref[int(m.group(1))] = dict(kv.split("=", 1) for kv in m.group(2).split())
            continue
        m = re.match(r"REFW t=(\d+) (.*)", line)
        if m:
            world[int(m.group(1))] = dict(kv.split("=", 1) for kv in m.group(2).split())
            continue
        if line.startswith(("REFQ", "REF begin")):
            head[line.split()[0] + (" " + line.split()[1] if line.startswith("REF begin") else "")] = line
    return ref, world, head


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tol = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    a, aw, ah = load(sys.argv[1])
    b, bw, bh = load(sys.argv[2])
    for k in sorted(set(ah) | set(bh)):
        if ah.get(k) != bh.get(k):
            print("header:", ah.get(k), "|", bh.get(k))
    ticks = sorted(set(a) & set(b))
    print(f"ticks: {len(a)} vs {len(b)}, compared {len(ticks)}")
    first, worst = None, (0.0, None)
    for t in ticks:
        x, y = a[t], b[t]
        gap = max(abs(float(x["x"]) - float(y["x"])), abs(float(x["y"]) - float(y["y"])))
        if gap > worst[0]:
            worst = (gap, t)
        other = [k for k in x if k not in ("x", "y", "xs", "ys", "rot") and x.get(k) != y.get(k)]
        if first is None and (gap > tol or other):
            first = (t, gap, other)
    if first:
        t, gap, other = first
        print(f"first difference at t={t}: position gap {gap:.2f} px" + (f", fields {other}" if other else ""))
        print("  A:", " ".join(f"{k}={v}" for k, v in a[t].items()))
        print("  B:", " ".join(f"{k}={v}" for k, v in b[t].items()))
    else:
        print(f"Mario matches on every compared tick (tolerance {tol} px)")
    print(f"largest position gap: {worst[0]:.2f} px at t={worst[1]}")
    wbad = [t for t in sorted(set(aw) & set(bw)) if aw[t] != bw[t]]
    print("world/seed: " + (f"first mismatch at t={wbad[0]}: {aw[wbad[0]]} | {bw[wbad[0]]}" if wbad else
                            f"all {len(set(aw) & set(bw))} samples match"))
    sys.exit(0 if not first and not wbad and len(a) == len(b) else 1)


if __name__ == "__main__":
    main()
