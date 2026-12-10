#!/usr/bin/env python3
"""Build a SWF 8 that logs when onClipEvent(load) runs relative to a clip's frame-1 script.

SM63 places most objects with an onClipEvent(load) block that sets parameters, and the
object's own frame-1 script often applies defaults with `if (x == undefined) x = ...`.
Whether the parameters survive depends on which of the two runs first. This test covers
the two placement shapes the game uses:

  direct  - sprite "Obj" placed on the root timeline with load/enterFrame clip events
  inner   - sprite "Obj" placed inside a "Layer" sprite (like a course BackGFX layer),
            which is itself placed on the root timeline

Every script traces what it sees of variable `a`; the load handler sets `a = "param"`
and frame 1 sets `a = "default"` only if `a` is undefined.

The actions are assembled with tools/avm1.py, so FFDec is not needed.
Usage: python3 -I mkloadorder.py out.swf
Then:  NODE_PATH=$(npm root -g) node run_ruffle.js <ruffle-package> out.swf 2
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import avm1  # noqa: E402


def tag(code, body=b""):
    if len(body) < 0x3F:
        return struct.pack("<H", (code << 6) | len(body)) + body
    return struct.pack("<HI", (code << 6) | 0x3F, len(body)) + body


def rect(xmax, ymax, nbits=16):
    bits = f"{nbits:05b}" + "".join(f"{v & ((1 << nbits) - 1):0{nbits}b}" for v in (0, xmax, 0, ymax))
    bits += "0" * (-len(bits) % 8)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))


# FP_LOG=1: for Adobe Flash Player's release build, which ignores Trace. Each Trace becomes
# code that appends "\n" + value to _global.__L, and root frame 1 starts a setInterval that
# POSTs _global.__L to /log (see ../flashplayer/serve.py and run_flash.sh).
FP_LOG = os.environ.get("FP_LOG") == "1"
FP_APPEND = """  StoreRegister 0
  Pop
  Push "_global"
  GetVariable
  Push "__L"
  Push "_global"
  GetVariable
  Push "__L"
  GetMember
  Push "\\x0a"
  Add2
  Push r:0
  Add2
  SetMember
"""


def asm(text):
    if FP_LOG:
        text = text.replace("  Trace\n", FP_APPEND)
    return avm1.assemble(text) + b"\x00"


def trace_a(label):
    """trace(label + " a=" + a + " path=" + this)"""
    return f'''
  Push "{label} a="
  Push "a"
  GetVariable
  Add2
  Push " path="
  Add2
  Push "this"
  GetVariable
  Add2
  Trace
'''


FRAME1 = asm(trace_a("obj frame1") + '''
  Push "a"
  GetVariable
  Push undefined
  Equals2
  Not
  If L1
  Push "a", "default"
  SetVariable
L1:
''' + trace_a("obj frame1 after-default"))
FRAME2 = asm('  Stop\n' + trace_a("obj frame2"))
LOAD = asm(trace_a("load") + '  Push "a", "param"\n  SetVariable\n')
ENTER = asm('''
  Push "n"
  GetVariable
  Push undefined
  Equals2
  Not
  If L9
  Push "n", 1
  SetVariable
''' + trace_a("first enterFrame") + "L9:\n")


def place_with_events(depth, cid, name):
    events = b""
    for flags, code in ((0x01, LOAD), (0x02, ENTER)):
        events += struct.pack("<II", flags, len(code)) + code
    clip = struct.pack("<HI", 0, 0x03) + events + struct.pack("<I", 0)
    return tag(26, bytes([0xA2]) + struct.pack("<HH", depth, cid) + name.encode() + b"\0" + clip)


SHOW, END = tag(1), tag(0)
obj = struct.pack("<HH", 1, 2) + tag(12, FRAME1) + SHOW + tag(12, FRAME2) + SHOW + END
layer = (struct.pack("<HH", 2, 1) + tag(12, asm('  Push "layer frame1"\n  Trace\n'))
         + place_with_events(1, 1, "inner") + SHOW + END)
FLUSH = """  Push 50
  DefineFunction "" params=() end=L0fff
  Push "v", 0, "LoadVars"
  NewObject
  DefineLocal
  Push "v"
  GetVariable
  Push "d", "_global"
  GetVariable
  Push "__L"
  GetMember
  SetMember
  Push "_global"
  GetVariable
  Push "__L", ""
  SetMember
  Push "POST", 0, "LoadVars"
  NewObject
  Push "/log", 3, "v"
  GetVariable
  Push "sendAndLoad"
  CallMethod
  Pop
L0fff:
  Push 2, "setInterval"
  CallFunction
  Pop
""" if FP_LOG else ""
root_f1 = asm(FLUSH + '  Stop\n  Push "root frame1"\n  Trace\n')
body = (tag(69, b"\x00\x00\x00\x00") + tag(9, b"\xff\xff\xff") + tag(39, obj) + tag(39, layer)
        + tag(12, root_f1) + place_with_events(1, 1, "direct")
        + tag(26, bytes([0x22]) + struct.pack("<HH", 2, 2) + b"layer\0")
        + SHOW + END)
head = rect(550 * 20, 400 * 20) + struct.pack("<HH", 30 << 8, 1)
swf = b"FWS" + bytes([8]) + struct.pack("<I", 8 + len(head) + len(body)) + head + body
open(sys.argv[1], "wb").write(swf)
