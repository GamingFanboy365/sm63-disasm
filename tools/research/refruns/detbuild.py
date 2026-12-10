#!/usr/bin/env python3
"""Build a deterministic test copy of your own SM63 SWF.

usage: python3 -I tools/research/refruns/detbuild.py <sm63.swf> <out.swf> [seed]

Copies src/asm to a temporary folder, then:
  * replaces every RandomNumber opcode (the global random(n) function,
    815 sites) with a call to _global.__rng(n);
  * prepends to root frame 1 a seeded Park-Miller generator
        _global.__seed = seed
        _global.__rng  = function (n) { advance; return floor(seed/M * n) }
        ASSetPropFlags(Math, "random", 0, 7)   // Math.random is write-protected
        Math.random    = function ()  { advance; return seed/M }
    where advance is  seed = (seed * 16807) % 2147483647  (exact in doubles).
and reassembles with tools/avm1.py. Probes can reset _global.__seed at the
start of a recorded run, so the same inputs always give the same run in
Adobe Flash Player and in Ruffle. The output is a test build only: nothing
from it is committed.
"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, TOOLS)
import avm1  # noqa: E402

M = 2147483647


def advance():
    # _global.__seed = (_global.__seed * 16807) % M
    return f"""    Push "_global"
    GetVariable
    Push "__seed"
    Push "_global"
    GetVariable
    Push "__seed"
    GetMember
    Push 16807
    Multiply
    Push {M}
    Modulo
    SetMember
"""


def seed_of():
    return """    Push "_global"
    GetVariable
    Push "__seed"
    GetMember
"""


def prelude(seed):
    return f"""; --- detbuild.py prelude: seeded random number generator ---
  Push "_global"
  GetVariable
  Push "__seed", {seed}
  SetMember
  Push "_global"
  GetVariable
  Push "__rng"
  DefineFunction "" params=("n") end=Lfff00
{advance()}{seed_of()}    Push {M}
    Divide
    Push "n"
    GetVariable
    Multiply
    Push 1, "Math"
    GetVariable
    Push "floor"
    CallMethod
    Return
Lfff00:
  SetMember
  Push 7, 0, "random", "Math"
  GetVariable
  Push 4, "ASSetPropFlags"
  CallFunction
  Pop
  Push "Math"
  GetVariable
  Push "random"
  DefineFunction "" params=() end=Lfff01
{advance()}{seed_of()}    Push {M}
    Divide
    Return
Lfff01:
  SetMember
; --- end of prelude ---
"""


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    swf, out = sys.argv[1], sys.argv[2]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 12345
    tmp = tempfile.mkdtemp(prefix="detbuild-")
    asm = os.path.join(tmp, "asm")
    shutil.copytree(avm1.ASM_DIR, asm)
    sites = 0
    pat = re.compile(r"^(\s*)RandomNumber\s*(;.*)?$", re.M)
    for dp, _, fs in os.walk(asm):
        for f in fs:
            if not f.endswith(".asm"):
                continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8").read()
            t2, n = pat.subn(lambda m: f'{m.group(1)}Push 1, "__rng"\n{m.group(1)}CallFunction', t)
            if n:
                sites += n
                open(p, "w", encoding="utf-8").write(t2)
    p = os.path.join(asm, "frame_1", "DoAction.asm")
    lines = open(p, encoding="utf-8").read().split("\n")
    # keep the two header comment lines first, then the prelude
    open(p, "w", encoding="utf-8").write("\n".join(lines[:2]) + "\n" + prelude(seed) + "\n".join(lines[2:]))
    avm1.ASM_DIR = asm
    avm1.cmd_build(swf, out)
    shutil.rmtree(tmp)
    print(f"detbuild: {sites} RandomNumber sites rerouted, seed {seed} -> {out}")


if __name__ == "__main__":
    main()
