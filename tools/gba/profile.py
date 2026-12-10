#!/usr/bin/env python3
"""Summarise a sampling-profiler run of the GBA demo (gba/profile.c).

usage: tools/gba/profile.py <program.elf> <prof.bin> [count]

prof.bin is the prof_buf array dumped from the emulator (tools/gba/retrorun.py dump:...), count
the number of samples (prof_n). Each sample is attributed to the function containing it, using
the ELF's symbols; samples taken inside libgcc's IWRAM routines are attributed to the calling
function and also counted under "(soft-float/division)".
"""
import bisect
import collections
import struct
import subprocess
import sys


def main():
    elf, binf = sys.argv[1:3]
    data = open(binf, "rb").read()
    n = int(sys.argv[3]) if len(sys.argv) > 3 else len(data) // 4
    pcs = struct.unpack_from(f"<{n}I", data)
    syms = []
    for line in subprocess.run(["arm-none-eabi-nm", "-n", elf], capture_output=True, text=True).stdout.split("\n"):
        f = line.split()
        if len(f) == 3 and f[1].lower() in "tw":
            syms.append((int(f[0], 16) & ~1, f[2]))
    syms.sort()
    addrs = [a for a, _ in syms]
    by, soft = collections.Counter(), 0
    for pc in pcs:
        caller = bool(pc & 0x80000000)
        pc &= 0x7FFFFFFF
        if pc < 0x02000000:
            by["(BIOS: idle in VBlankIntrWait)"] += 1
            continue
        i = bisect.bisect_right(addrs, pc & ~1) - 1
        name = syms[i][1] if i >= 0 else "?"
        by[name] += 1
        soft += caller
    print(f"{n} samples (one per 1,024 cycles)")
    print(f"  {100 * soft / n:5.1f}%  (soft-float/division, attributed to callers below)")
    for name, c in by.most_common(25):
        print(f"  {100 * c / n:5.1f}%  {name}")


if __name__ == "__main__":
    main()
