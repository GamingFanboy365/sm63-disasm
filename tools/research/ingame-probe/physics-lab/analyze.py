#!/usr/bin/env python3
"""Summarise a physics-lab log (lines "LAB <test> s=<n> keys=.. x=.. y=.. xs=.. ys=.. air=.. st=..").

Positions are relative to the Platforms layer, so they don't move with the camera. Each line is
logged before the engine runs that tick, so it shows the state after the previous tick.
Prints, per test: ground speed (px moved per tick, and xspeed) and every airborne segment with
its take-off speed, apex height above the take-off point, ticks in the air and the state.
Usage: python3 -I analyze.py <log> [<log> ...]
"""
import re
import sys

LINE = re.compile(r"LAB (\w+) s=(-?\d+) keys=(\w*) x=(\S+) y=(\S+) xs=(\S+) ys=(\S+) air=(\w+) "
                  r"st=(\w+)/(\S*) dj=(\S+)")


def num(v):
    try:
        return float(v)
    except ValueError:
        return float("nan")


def load(path):
    tests = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = LINE.search(line)
        if not m:
            continue
        name, s, keys, x, y, xs, ys, air, att, af, dj = m.groups()
        tests.setdefault(name, []).append(dict(s=int(s), keys=keys, x=num(x), y=num(y), xs=num(xs),
                                               ys=num(ys), air=air == "true", st=af if att == "true" else "",
                                               dj=dj))
    return tests


def ground(rows, label):
    rows = [r for r in rows if r["s"] >= 0]
    dx = [rows[i + 1]["x"] - rows[i]["x"] for i in range(len(rows) - 1)]
    on = [d for d, r in zip(dx, rows) if not r["air"]]
    if not on:
        return
    top = max(on)
    reach = next((i for i, d in enumerate(dx) if d >= top * 0.99), None)
    print(f"  {label}: top {top:.3f} px/tick moved (99% after {reach} ticks), "
          f"xspeed at end {rows[-1]['xs']:.3f}; first ticks {[round(d, 2) for d in dx[:8]]}")


def jumps(rows):
    rows = [r for r in rows if r["s"] >= 0]
    i = 0
    while i < len(rows):
        if rows[i]["air"] and (i == 0 or not rows[i - 1]["air"]):
            start = rows[i - 1] if i else rows[i]
            j = i
            while j < len(rows) and rows[j]["air"]:
                j += 1
            seg = rows[i:j]
            apex = start["y"] - min(r["y"] for r in seg)
            v0 = min((r["ys"] for r in seg[:3]), default=float("nan"))
            states = sorted({r["st"] for r in seg if r["st"]})
            landed = "landed" if j < len(rows) else "still in air at end"
            print(f"    take-off s={start['s']}: ys0 {v0:.2f}, apex {apex:.1f} px, {len(seg)} ticks in air "
                  f"({landed}), dj {start['dj']}->{seg[0]['dj']}, xs at take-off {start['xs']:.2f}, "
                  f"states {states}")
            i = j
        else:
            i += 1


for path in sys.argv[1:]:
    print(f"== {path}")
    tests = load(path)
    for name, rows in tests.items():
        print(f" {name}")
        if name in ("walk", "run"):
            ground(rows, "ground speed")
            runst = sorted({r["st"] for r in rows if r["st"]})
            print(f"  states seen {runst}")
        jumps(rows)
