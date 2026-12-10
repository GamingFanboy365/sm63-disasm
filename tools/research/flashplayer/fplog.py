#!/usr/bin/env python3
"""Copy a probe folder of .as files, rewriting each trace(x); for Flash Player's release build.

trace(x); becomes _global.__L = (_global.__L == undefined ? "" : _global.__L) + "\\n" + (x);  and the first root script found
(frame_1/DoAction.as, else frame_7/DoAction.as) gets a prologue that POSTs _global.__L
to /log every 50 ms with LoadVars. Lines are the same text trace() would print.
Usage: python3 -I fplog.py <probe-folder> <out-folder>
"""
import os
import shutil
import sys

src, dst = sys.argv[1], sys.argv[2]
PROLOGUE = (
    "if(_global.__fpi == undefined){_global.__fpi = setInterval(function(){"
    "if(_global.__L != undefined && _global.__L != \"\"){var __v = new LoadVars();"
    "__v.d = _global.__L; _global.__L = \"\"; __v.sendAndLoad(\"/log\", new LoadVars(), \"POST\");}"
    "}, 50);}\n"
)


def rewrite(text):
    out, i = [], 0
    while True:
        j = text.find("trace(", i)
        if j < 0 or (j > 0 and (text[j - 1].isalnum() or text[j - 1] in "_.")):
            if j < 0:
                out.append(text[i:])
                return "".join(out)
            out.append(text[i:j + 6]); i = j + 6; continue
        k, depth, q = j + 6, 1, None
        while depth:
            c = text[k]
            if q:
                if c == "\\":
                    k += 1
                elif c == q:
                    q = None
            elif c in "\"'":
                q = c
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
            k += 1
        out.append(text[i:j] + '_global.__L = (_global.__L == undefined ? "" : _global.__L) + "\\n" + ('
                   + text[j + 6:k - 1] + ")")
        i = k


shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst)
first = None
for d, _, files in os.walk(dst):
    for f in files:
        if f.endswith(".as"):
            p = os.path.join(d, f)
            t = open(p, encoding="utf-8").read()
            open(p, "w", encoding="utf-8").write(rewrite(t))
for cand in ("frame_1/DoAction.as", "frame_7/DoAction.as"):
    p = os.path.join(dst, cand)
    if os.path.exists(p):
        t = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(PROLOGUE + t)
        first = cand
        break
print("prologue in", first)
