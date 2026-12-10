#!/usr/bin/env python3
"""Check the scenery test ROM against the converter: same key script, pixel comparison.

usage: python3 -I tools/gba/scrolltest.py <core.so> <rom.gba> <course.bin> <work_dir> <step> [<step> ...]

Steps are retrorun.py's (N, N:KEYS); a screenshot is taken after every step. For each, the
expected camera is worked out the way gba/main.c moves it (4 game pixels a frame, 12 with B;
the picture shows the camera of the frame before), drawn with preview.py, and compared.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    core, rom, course, work = sys.argv[1:5]
    steps = sys.argv[5:]
    os.makedirs(work, exist_ok=True)
    run, cams = [], []
    cam = [0, 0]
    pending = (0, 0)  # the last frame's move, not yet shown
    for k, s in enumerate(steps):
        n, _, keys = s.partition(":")
        step = 12 if "B" in keys else 4
        d = (step * (("R" in keys) - ("L" in keys)), step * (("D" in keys) - ("U" in keys)))
        for _ in range(int(n)):
            cam[0] += pending[0]
            cam[1] += pending[1]
            pending = d
        run += [s, f"shot:s{k}"]
        cams.append(tuple(cam))
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "retrorun.py"), core, rom, os.path.join(work, "emu")] + run,
                   check=True, stdout=subprocess.DEVNULL)
    args = []
    for c in cams:
        args += [str(c[0]), str(c[1])]
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "preview.py"), course, os.path.join(work, "prev")] + args,
                   check=True, stdout=subprocess.DEVNULL)
    bad = 0
    for k, c in enumerate(cams):
        g = np.asarray(Image.open(os.path.join(work, "emu", f"s{k}.png")).convert("RGB")).astype(int) >> 3
        p = np.asarray(Image.open(os.path.join(work, "prev", f"screen_{c[0]}_{c[1]}.png")).convert("RGB")).astype(int) >> 3
        d = int((g != p).any(-1).sum())
        bad += d > 0
        print(f"step {k} {steps[k]:>8}  camera {c}  differing pixels {d}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
