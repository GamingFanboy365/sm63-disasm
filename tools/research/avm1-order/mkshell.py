#!/usr/bin/env python3
"""Write a minimal SWF 8 shell whose script slots FFDec can fill with -importScript.

Layout: root frame 1 = DoAction placeholder + PlaceObject2 of sprite 1 named "spr".
Sprite 1 has two frames, each with a DoAction placeholder.
Usage: python3 -I mkshell.py out.swf
"""
import struct
import sys


def tag(code, body=b""):
    if len(body) < 0x3F:
        return struct.pack("<H", (code << 6) | len(body)) + body
    return struct.pack("<HI", (code << 6) | 0x3F, len(body)) + body


def rect(xmax, ymax, nbits=16):
    bits = f"{nbits:05b}" + "".join(f"{v & ((1 << nbits) - 1):0{nbits}b}" for v in (0, xmax, 0, ymax))
    bits += "0" * (-len(bits) % 8)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))


EMPTY_ACTION = tag(12, b"\x00")
SHOW = tag(1)
END = tag(0)

sprite = struct.pack("<HH", 1, 2) + EMPTY_ACTION + SHOW + EMPTY_ACTION + SHOW + END
body = (tag(69, b"\x00\x00\x00\x00") + tag(9, b"\xff\xff\xff") + tag(39, sprite)
        + tag(26, bytes([0x22]) + struct.pack("<HH", 1, 1) + b"spr\x00")
        + EMPTY_ACTION + SHOW + END)
head = rect(550 * 20, 400 * 20) + struct.pack("<HH", 30 << 8, 1)
swf = b"FWS" + bytes([8]) + struct.pack("<I", 8 + len(head) + len(body)) + head + body
open(sys.argv[1], "wb").write(swf)
