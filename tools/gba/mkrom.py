#!/usr/bin/env python3
"""Put the GBA test program and one course's data together and fix the cartridge header.

usage: python3 -I tools/gba/mkrom.py <program.bin> <assets.bin> <out.gba> [--logo-from <your.gba>]
       python3 -I tools/gba/mkrom.py --check <file.gba>

The course data is appended at the next 256-byte boundary after the program, where
gba/main.c looks for it. The header's fixed value (0x96) and complement check are written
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
    prog, assets, out = a
    rom = bytearray(open(prog, "rb").read())
    while len(rom) % 256:
        rom.append(0)
    data = open(assets, "rb").read()
    if data[:4] != b"SM6B":
        sys.exit(f"{assets}: not a mkcourse.py file")
    rom += data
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
    print(f"{out}: {len(final)} bytes, program {len(final) - len(data)} + course data {len(data)}")


if __name__ == "__main__":
    main()
