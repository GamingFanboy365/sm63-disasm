#!/usr/bin/env python3
"""levelobjects.py - extract every scripted object placed in a course layer.

Super Mario 63 builds each course from library sprites named
`<courseid><Layer>` (e.g. `5-1BackGFX`, `C-10Platforms`, see
docs/engine/input-flow-audio.md section 3). Objects such as enemies, NPCs,
coins, signs and moving platforms are placed on those timelines, and each is
configured by an `onClipEvent(load)` handler that assigns parameters.

This tool walks the SWF display lists, pairs every clip-action placement with
the FFDec-exported handler in src/as/, and writes:

  data/level_objects.csv      one row per scripted placement
  docs/levels/<course>.md     per-course object tables and NPC/sign text
  docs/levels/README.md       course index
  docs/progress/levels.csv    tracker rows (see "Status rule" below)

Status rule: a handler that consists only of literal assignments
(`name = "str" | number | true | false;`) is fully captured by the manifest and
is marked `documented`. Anything containing logic is marked `identified`.

Usage: python3 -I tools/levelobjects.py <game.swf>
"""
import collections
import csv
import glob
import math
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from swfindex import DEFINES, cstr, read_tags  # noqa: E402

ROOT = os.path.dirname(HERE)
AS_DIR = os.path.join(ROOT, "src", "as")

# Longest first so "BPlatforms" wins over "Platforms", "CamEdge" over "Edge".
LAYERS = sorted(["FarBackground", "Background", "MidBackground", "CloseBackground",
                 "Puddle", "Ice", "BackGFX", "Platforms", "BPlatforms", "Water",
                 "Lava", "FrontGFX", "Edge", "CamEdge"], key=len, reverse=True)

SIMPLE = re.compile(r'^\s*([A-Za-z_$][\w$.]*)\s*=\s*("(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|true|false)\s*;\s*$')


class Bits:
    def __init__(self, b, pos):
        self.b, self.bp = b, pos * 8

    def u(self, n):
        v = 0
        for _ in range(n):
            v = (v << 1) | ((self.b[self.bp >> 3] >> (7 - (self.bp & 7))) & 1)
            self.bp += 1
        return v

    def s(self, n):
        v = self.u(n)
        return v - (1 << n) if n and v & (1 << (n - 1)) else v

    def align(self):
        return (self.bp + 7) // 8


def parse_matrix(b, pos):
    r = Bits(b, pos)
    a = d = 1.0
    bb = c = 0.0
    if r.u(1):
        n = r.u(5)
        a, d = r.s(n) / 65536, r.s(n) / 65536
    if r.u(1):
        n = r.u(5)
        bb, c = r.s(n) / 65536, r.s(n) / 65536
    n = r.u(5)
    tx, ty = r.s(n) / 20, r.s(n) / 20
    return (a, bb, c, d, tx, ty), r.align()


def parse_place(tag):
    """PlaceObject2/3 -> dict(depth, cid, matrix, name, actions)."""
    b = tag.body
    f1 = b[0]
    pos = 1
    f2 = 0
    if tag.code == 70:
        f2 = b[1]
        pos = 2
    (depth,) = struct.unpack_from("<H", b, pos)
    pos += 2
    if tag.code == 70 and (f2 & 0x08 or (f2 & 0x10 and f1 & 0x02)):
        _, pos = cstr(b, pos)
    cid = None
    if f1 & 0x02:
        (cid,) = struct.unpack_from("<H", b, pos)
        pos += 2
    mat = None
    if f1 & 0x04:
        mat, pos = parse_matrix(b, pos)
    if f1 & 0x08:  # CXFORMWITHALPHA
        r = Bits(b, pos)
        add, mul = r.u(1), r.u(1)
        n = r.u(4)
        r.bp += n * 4 * (add + mul)
        pos = r.align()
    if f1 & 0x10:
        pos += 2
    name = None
    if f1 & 0x20:
        name, pos = cstr(b, pos)
    return {"depth": depth, "cid": cid, "matrix": mat, "name": name,
            "move": bool(f1 & 0x01), "actions": bool(f1 & 0x80), "kind": tag.name}


def load(path):
    raw = open(path, "rb").read()
    data = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    nbits = data[8] >> 3
    pos = 8 + (5 + 4 * nbits + 7) // 8 + 4
    return read_tags(data, pos, len(data))


def split_layer(export):
    for lay in LAYERS:
        if export.endswith(lay) and len(export) > len(lay):
            return export[:-len(lay)], lay
    return None, None


def as_dir_for(cid):
    hits = glob.glob(os.path.join(AS_DIR, f"DefineSprite_{cid}")) + \
        glob.glob(os.path.join(AS_DIR, f"DefineSprite_{cid}_*"))
    return hits[0] if hits else None


def literal(v):
    if v.startswith('"'):
        return v[1:-1].replace('\\"', '"').replace("\\'", "'").replace("\\n", " ")
    return v


def read_handler(path):
    """Return (params dict, only_literals bool, line count)."""
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    body = lines[1:-1] if lines and lines[0].startswith("onClipEvent") else lines
    params, logic = {}, False
    for ln in body:
        if not ln.strip():
            continue
        m = SIMPLE.match(ln)
        if m and ln.startswith("   ") and not ln.startswith("    "):
            params[m.group(1)] = literal(m.group(2))
        else:
            logic = True
    return params, not logic, len(lines)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = load(sys.argv[1])

    symbols, exports, sprites = {}, {}, {}

    def walk(tags):
        for t in tags:
            if t.code in DEFINES and len(t.body) >= 2:
                cid = struct.unpack_from("<H", t.body, 0)[0]
                symbols[cid] = t.name
                if t.code == 39:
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

    children = {cid: {p.get("cid") for t in sub if t.code in (26, 70)
                      for p in [parse_place(t)] if p.get("cid")}
                for cid, sub in sprites.items()}

    resolve_cache = {}
    curated = {}
    names_csv = os.path.join(ROOT, "data", "sprite_names.csv")
    if os.path.exists(names_csv):
        with open(names_csv, newline="") as f:
            for r in csv.DictReader(f):
                curated[int(r["char_id"])] = r["name"]

    def type_of(cid):
        """Linkage name, or '~Name' for the nearest named descendant, or '#id'."""
        if cid in exports:
            return exports[cid]
        if cid in curated:
            return f"{curated[cid]} (#{cid})"
        if cid in resolve_cache:
            return resolve_cache[cid]
        seen, q = {cid}, collections.deque([cid])
        while q:
            c = q.popleft()
            for ch in sorted(children.get(c, ())):
                if ch in seen:
                    continue
                seen.add(ch)
                if ch in exports and ch in sprites:
                    resolve_cache[cid] = "~" + exports[ch]
                    return resolve_cache[cid]
                q.append(ch)
        resolve_cache[cid] = f"#{cid}" if cid in sprites else symbols.get(cid, "?")
        return resolve_cache[cid]

    scripted = {cid for cid, sub in sprites.items() if any(t.code in (12, 59) for t in sub)}

    rows, progress, courses = [], {}, collections.defaultdict(list)
    for cid, sub in sprites.items():
        course, layer = split_layer(exports.get(cid, ""))
        if not course:
            continue
        sdir = as_dir_for(cid)
        dlist, frame = {}, 1
        for t in sub:
            if t.code == 1:
                frame += 1
                continue
            if t.code == 28:
                dlist.pop(struct.unpack_from("<H", t.body, 0)[0], None)
                continue
            if t.code not in (26, 70):
                continue
            p = parse_place(t)
            if p["cid"] is not None:
                dlist[p["depth"]] = p["cid"]
            # A placement is a level object if it has its own clip events, or if it puts a
            # scripted sprite on the layer (an enemy like BombombCode carries all its code in
            # the sprite itself, with no per-placement script).
            if not p["actions"] and p["cid"] not in scripted:
                continue
            ch = p["cid"] if p["cid"] is not None else dlist.get(p["depth"])
            pdir = None
            if sdir:
                fdir = os.path.join(sdir, f"frame_{frame}")
                # FFDec names the folder PlaceObjectN_<char>[_<linkage>]_<depth>.
                hits = glob.glob(os.path.join(fdir, f"PlaceObject*_{ch}_{p['depth']}"))
                if not hits and ch in exports:
                    hits = [h for h in glob.glob(os.path.join(fdir, f"PlaceObject*_{ch}_*"))
                            if h.endswith(f"_{p['depth']}")]
                pdir = hits[0] if hits else None
            events, params, simple = [], {}, True
            if pdir:
                for h in sorted(glob.glob(os.path.join(pdir, "*.as"))):
                    ev = re.search(r"onClipEvent\((\w+)\)", h)
                    ev = ev.group(1) if ev else os.path.basename(h)
                    events.append(ev)
                    prm, only_lit, _ = read_handler(h)
                    if ev == "load":
                        params.update(prm)
                        simple = simple and only_lit
                    else:
                        simple = False
                    rel = os.path.relpath(h, AS_DIR).replace(os.sep, "/")
                    progress[rel] = ("documented" if ev == "load" and only_lit
                                     else "identified")
            m = p["matrix"] or (1, 0, 0, 1, 0, 0)
            row = {
                "course": course, "layer": layer, "layer_sprite": cid, "frame": frame,
                "depth": p["depth"], "char_id": ch, "type": type_of(ch) if ch else "?",
                "instance": p["name"] or "", "x": round(m[4], 2), "y": round(m[5], 2),
                "xscale": round(100 * math.hypot(m[0], m[1]), 1),
                "yscale": round(100 * math.hypot(m[2], m[3]), 1),
                "rotation": round(math.degrees(math.atan2(m[1], m[0])), 1),
                "events": " ".join(events),
                "params": "; ".join(f"{k}={v}" for k, v in params.items()),
                "script_dir": os.path.relpath(pdir, AS_DIR).replace(os.sep, "/") if pdir else "",
                "_params": params, "_simple": simple,
            }
            rows.append(row)
            courses[course].append(row)
        # Layer-sprite frame scripts (DoAction) belong to the course too.
        if sdir:
            for h in glob.glob(os.path.join(sdir, "frame_*", "DoAction*.as")):
                rel = os.path.relpath(h, AS_DIR).replace(os.sep, "/")
                progress.setdefault(rel, "identified")

    cols = ["course", "layer", "layer_sprite", "frame", "depth", "char_id", "type",
            "instance", "x", "y", "xscale", "yscale", "rotation", "events", "params",
            "script_dir"]
    rows.sort(key=lambda r: (r["course"], r["layer"], r["frame"], r["depth"]))
    with open(os.path.join(ROOT, "data", "level_objects.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    outdir = os.path.join(ROOT, "docs", "levels")
    os.makedirs(outdir, exist_ok=True)
    for old in glob.glob(os.path.join(outdir, "*.md")):
        os.remove(old)
    TEXT_KEY = re.compile(r"(Txt|Text|text|message|Message)\d*$|^M\d+Txt$")

    def fname(course):
        return re.sub(r"[^A-Za-z0-9_-]", "_", course) + ".md"

    index = []
    for course in sorted(courses):
        objs = courses[course]
        types = collections.Counter(r["type"] for r in objs)
        index.append((course, len(objs), types))
        with open(os.path.join(outdir, fname(course)), "w") as f:
            f.write(f"# Course `{course}` - placed objects\n\n")
            f.write("_Generated by `tools/levelobjects.py`; do not edit by hand. "
                    "Coordinates are layer-local pixels. Types: plain = linkage name; "
                    "`Name (#id)` = repo-assigned name from `data/sprite_names.csv`; "
                    "`~Name` = unnamed sprite labelled by its nearest named descendant; "
                    "`#id` = not yet identified._\n\n")
            f.write("**Object types:** " + ", ".join(
                f"`{t}` ×{n}" for t, n in types.most_common()) + "\n\n")
            texts = []
            for lay in sorted({r["layer"] for r in objs}):
                f.write(f"## {course}{lay}\n\n")
                f.write("| Frame | Depth | Type | Instance | X | Y | Scale | Rot | Events | Parameters |\n")
                f.write("|---:|---:|---|---|---:|---:|---|---:|---|---|\n")
                for r in (r for r in objs if r["layer"] == lay):
                    prm = {k: v for k, v in r["_params"].items() if not TEXT_KEY.search(k)}
                    for k, v in r["_params"].items():
                        if TEXT_KEY.search(k) and v:
                            texts.append((r, k, v))
                    ps = "; ".join(f"{k}={v}" for k, v in prm.items())
                    if len(ps) > 160:
                        ps = ps[:157] + "..."
                    ps = ps.replace("|", "\\|")
                    sc = f"{r['xscale']:g}/{r['yscale']:g}"
                    link = f"[{r['type']}](../../src/as/{r['script_dir'].replace(' ', '%20')})" \
                        if r["script_dir"] else r["type"]
                    f.write(f"| {r['frame']} | {r['depth']} | {link} | {r['instance']} | "
                            f"{r['x']:g} | {r['y']:g} | {sc} | {r['rotation']:g} | "
                            f"{r['events']} | {ps} |\n")
                f.write("\n")
            if texts:
                f.write("## Text (NPCs, signs, messages)\n\n")
                for r, k, v in texts:
                    v = v.replace("|", "\\|")
                    f.write(f"- `{r['type']}` @ ({r['x']:g}, {r['y']:g}) `{k}`: {v}\n")
                f.write("\n")

    with open(os.path.join(outdir, "README.md"), "w") as f:
        f.write("# Course object manifests\n\n")
        f.write("_Generated by `tools/levelobjects.py` from the course layer sprites "
                "(`<course><Layer>`). See `data/level_objects.csv` for the flat table._\n\n")
        f.write("| Course | Scripted objects | Most common types |\n|---|---:|---|\n")
        for course, n, types in index:
            top = ", ".join(f"`{t}`×{c}" for t, c in types.most_common(5))
            f.write(f"| [{course}]({fname(course).replace(' ', '%20')}) | {n} | {top} |\n")

    with open(os.path.join(ROOT, "docs", "progress", "levels.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["script", "status", "subsystem", "doc"])
        for s in sorted(progress):
            w.writerow([s, progress[s], "levels", "docs/levels/README.md"])

    st = collections.Counter(progress.values())
    print(f"{len(rows)} scripted placements in {len(courses)} courses; "
          f"progress rows: {dict(st)}")
    unres = sum(1 for r in rows if r["type"].startswith("#"))
    print(f"types: {sum(1 for r in rows if not r['type'].startswith(('#', '~')))} named/curated, "
          f"{sum(1 for r in rows if r['type'].startswith('~'))} via descendant, {unres} unresolved")


if __name__ == "__main__":
    main()
