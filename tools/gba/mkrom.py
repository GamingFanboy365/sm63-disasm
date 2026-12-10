#!/usr/bin/env python3
"""Put the GBA program and its data files together and fix the cartridge header.

usage: python3 -I tools/gba/mkrom.py <program.bin> <out.gba> <data file>... [--logo-from <your.gba>]
       python3 -I tools/gba/mkrom.py --check <file.gba>

The data files (mkcourse.py, mkcollide.py, mksprites.py output) go into a pack at the next
256-byte boundary after the program, where gba/main.c looks for it:
  char[4] "SM6P", u32 count, then count x (u32 offset from the pack start, u32 size);
  each file starts at a 256-byte boundary and begins with its own 4-character tag. The header's fixed value (0x96) and complement check are written
into the final file (checklist item 1), and the result is checked again after writing.

The boot logo is Nintendo's and isn't stored in this repository. mGBA and other emulators
that skip the BIOS start the ROM without it; a real GBA (or an emulator running a real BIOS)
needs it. Copy it from a cartridge dump you own with --logo-from. Like the course data, the
built ROM is made from your own files: don't commit or share it.
"""
import sys


def complement(h):
    return (-sum(h[0xA0:0xBD]) - 0x19) & 0xFF


def check(rom, label):
    ok = True
    problems = []
    if len(rom) < 0xC0:
        return [f"{label}: shorter than a header"]
    if rom[3] != 0xEA:
        problems.append("0x00 is not an ARM branch")
    if not any(rom[4:0xA0]):
        problems.append("boot logo is empty (fine for mGBA without a BIOS, not for hardware)")
    title = rom[0xA0:0xAC].rstrip(b"\0")
    if not all(0x20 <= c < 0x7F and not (0x61 <= c <= 0x7A) for c in title):
        problems.append(f"title {title!r} is not uppercase ASCII")
    if rom[0xB2] != 0x96:
        problems.append(f"0xB2 is {rom[0xB2]:#04x}, not 0x96")
    if rom[0xB3] != 0:
        problems.append(f"0xB3 is {rom[0xB3]:#04x}, not 0x00")
    if rom[0xBD] != complement(rom):
        problems.append(f"complement is {rom[0xBD]:#04x}, should be {complement(rom):#04x}")
    return [f"{label}: {p}" for p in problems]


def main():
    a = sys.argv[1:]
    if a and a[0] == "--check":
        rom = open(a[1], "rb").read()
        probs = check(rom, a[1])
        print("\n".join(probs) if probs else f"{a[1]}: header OK")
        sys.exit(1 if any("logo" not in p for p in probs) else 0)
    logo_src = None
    if "--logo-from" in a:
        i = a.index("--logo-from")
        logo_src = a[i + 1]
        del a[i:i + 2]
    prog, out, files = a[0], a[1], a[2:]
    if not files:
        sys.exit(__doc__)
    rom = bytearray(open(prog, "rb").read())
    while len(rom) % 256:
        rom.append(0)
    pack_start = len(rom)
    blobs = [open(f, "rb").read() for f in files]
    for f, b in zip(files, blobs):
        if b[:3] != b"SM6":
            sys.exit(f"{f}: not a tools/gba data file")
    pack = bytearray(8 + 8 * len(blobs))
    pack[0:4] = b"SM6P"
    pack[4:8] = len(blobs).to_bytes(4, "little")
    for i, b in enumerate(blobs):
        while len(pack) % 256:
            pack.append(0)
        pack[8 + 8 * i:16 + 8 * i] = len(pack).to_bytes(4, "little") + len(b).to_bytes(4, "little")
        pack += b
    rom += pack
    data = rom[pack_start:]
    while len(rom) % 4:
        rom.append(0)
    if logo_src:
        src = open(logo_src, "rb").read()
        rom[4:0xA0] = src[4:0xA0]
    rom[0xB2] = 0x96
    rom[0xB3] = 0
    rom[0xBD] = complement(rom)
    open(out, "wb").write(rom)
    final = open(out, "rb").read()
    probs = check(final, out)
    for p in probs:
        print("warning:" if "logo" in p else "error:", p)
    if any("logo" not in p for p in probs):
        sys.exit(1)
    print(f"{out}: {len(final)} bytes, program {pack_start} + data {len(data)} ({', '.join(b[:4].decode() for b in blobs)})")


if __name__ == "__main__":
    main()
