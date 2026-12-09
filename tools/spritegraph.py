#!/usr/bin/env python3
"""spritegraph.py - placement graph context for every script-carrying sprite.

For each DefineSprite that owns scripts in src/as/, report who places it
(timeline PlaceObject parents), where it is attached by script
(attachMovie("<linkage>") callers), its nearest named ancestors, its named
descendants, and which courses it appears in. This is the evidence base for
naming the unnamed sprites (data/sprite_names.csv).

Writes data/sprite_graph.csv. Usage: python3 -I tools/spritegraph.py <game.swf>
"""
import collections
import csv
import glob
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from levelobjects import load, parse_place, split_layer  # noqa: E402
from swfindex import DEFINES, cstr, read_tags  # noqa: E402

ROOT = os.path.dirname(HERE)
AS_DIR = os.path.join(ROOT, "src", "as")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = load(sys.argv[1])
    exports, sprites = {}, {}

    def walk(tags):
        for t in tags:
            if t.code == 39:
                cid = struct.unpack_from("<H", t.body, 0)[0]
                sub = read_tags(t.body, 4, len(t.body))
                sprites[cid] = sub
                walk(sub)
            elif t.code == 56:
                (n,) = struct.unpack_from("<H", t.body, 0)
                p = 2
                for _ in range(n):
                    (c,) = struct.unpack_from("<H", t.body, p)
                    nm, p = cstr(t.body, p + 2)
                    exports[c] = nm

    walk(root)
    curated = {}
    path = os.path.join(ROOT, "data", "sprite_names.csv")
    if os.path.exists(path):
        curated = {int(r["char_id"]): r["name"] for r in csv.DictReader(open(path))}

    parents = collections.defaultdict(set)
    children = collections.defaultdict(set)
    for owner, tags in [(0, root)] + list(sprites.items()):
        for t in tags:
            if t.code in (26, 70):
                c = parse_place(t)["cid"]
                if c is not None and c in sprites:
                    parents[c].add(owner)
                    children[owner].add(c)

    # attachMovie callers by linkage name (string literal first argument).
    attach = collections.defaultdict(set)
    rx = re.compile(r'attachMovie\("([^"]+)"')
    by_name = {v: k for k, v in exports.items()}
    for f in glob.glob(os.path.join(AS_DIR, "**", "*.as"), recursive=True):
        txt = open(f, encoding="utf-8", errors="replace").read()
        top = os.path.relpath(f, AS_DIR).split(os.sep)[0]
        for nm in set(rx.findall(txt)):
            if nm in by_name:
                attach[by_name[nm]].add(top)

    def label(c):
        if c == 0:
            return "root"
        if c in exports:
            return exports[c]
        if c in curated:
            return f"{curated[c]}(#{c})"
        return f"#{c}"

    def named(c):
        return c == 0 or c in exports or c in curated

    def ancestors(c):
        """Nearest named ancestors via BFS up the placement graph."""
        seen, q, out = {c}, collections.deque(parents.get(c, ())), set()
        while q:
            p = q.popleft()
            if p in seen:
                continue
            seen.add(p)
            if named(p):
                out.add(p)
            else:
                q.extend(parents.get(p, ()))
        return out

    def descendants(c, limit=6):
        seen, q, out = {c}, collections.deque(children.get(c, ())), []
        while q and len(out) < limit:
            d = q.popleft()
            if d in seen:
                continue
            seen.add(d)
            if d in exports or d in curated:
                out.append(d)
            else:
                q.extend(children.get(d, ()))
        return out

    script_dirs = {}
    for d in glob.glob(os.path.join(AS_DIR, "DefineSprite_*")):
        m = re.match(r"DefineSprite_(\d+)", os.path.basename(d))
        files = glob.glob(os.path.join(d, "**", "*.as"), recursive=True)
        script_dirs[int(m.group(1))] = (os.path.basename(d), len(files),
                                         sum(os.path.getsize(x) for x in files))

    rows = []
    for c in sorted(script_dirs):
        anc = ancestors(c)
        courses = sorted({split_layer(exports.get(a, ""))[0] for a in anc} - {None})
        rows.append({
            "char_id": c,
            "name": exports.get(c, "") or (curated.get(c, "") and f"{curated[c]} (curated)"),
            "script_dir": script_dirs[c][0],
            "scripts": script_dirs[c][1],
            "bytes": script_dirs[c][2],
            "placed_by": " ".join(label(p) for p in sorted(parents.get(c, ()))),
            "attached_from": " ".join(sorted(attach.get(c, ()))),
            "named_ancestors": " ".join(sorted(label(a) for a in anc)),
            "courses": " ".join(courses[:12]) + (" …" if len(courses) > 12 else ""),
            "named_descendants": " ".join(label(d) for d in descendants(c)),
        })
    with open(os.path.join(ROOT, "data", "sprite_graph.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    unnamed = [r for r in rows if not r["name"]]
    print(f"{len(rows)} script-carrying sprites ({len(unnamed)} unnamed) -> data/sprite_graph.csv")


if __name__ == "__main__":
    main()
