#!/usr/bin/env python3
"""swfindex.py - minimal SWF (v8 / AVM1) structure indexer for the SM63 disassembly.

Parses the (zlib-compressed) SWF container and its tag stream, recursing into
DefineSprite, and writes machine-readable indexes:

  data/root_timeline.md   - root frames: labels, DoAction blocks, placed chars
  data/symbols.csv        - every character id: tag type, export (linkage) name
  data/sprites.csv        - every DefineSprite: frames, labels, script frames
  data/frame_labels.csv   - every FrameLabel (root and sprites)
  data/tag_stats.csv      - tag type histogram
  data/sounds.csv         - DefineSound metadata (format, rate, samples, duration)
  data/bitmaps.csv        - bitmap metadata (format, width, height)
  data/fonts.csv          - DefineFont2/3 metadata (name, style, glyph count, code range)
  data/texts.csv          - DefineEditText / DefineText: bounds, font, variable, text
  data/shapes.csv         - DefineShape*/MorphShape: bounds, style counts, bitmap fills

Usage: python3 -I tools/swfindex.py <game.swf> <outdir>

Only the standard library is used. This does NOT decompile ActionScript; that is
done with JPEXS FFDec (see tools/export.sh). It exists so the repo has a
self-contained, auditable view of the container layout.
"""
import collections
import csv
import hashlib
import os
import struct
import sys
import zlib

TAG_NAMES = {
    0: "End", 1: "ShowFrame", 2: "DefineShape", 4: "PlaceObject", 5: "RemoveObject",
    6: "DefineBits", 7: "DefineButton", 8: "JPEGTables", 9: "SetBackgroundColor",
    10: "DefineFont", 11: "DefineText", 12: "DoAction", 13: "DefineFontInfo",
    14: "DefineSound", 15: "StartSound", 17: "DefineButtonSound", 18: "SoundStreamHead",
    19: "SoundStreamBlock", 20: "DefineBitsLossless", 21: "DefineBitsJPEG2",
    22: "DefineShape2", 23: "DefineButtonCxform", 24: "Protect", 26: "PlaceObject2",
    28: "RemoveObject2", 32: "DefineShape3", 33: "DefineText2", 34: "DefineButton2",
    35: "DefineBitsJPEG3", 36: "DefineBitsLossless2", 37: "DefineEditText",
    39: "DefineSprite", 43: "FrameLabel", 45: "SoundStreamHead2", 46: "DefineMorphShape",
    48: "DefineFont2", 56: "ExportAssets", 57: "ImportAssets", 58: "EnableDebugger",
    59: "DoInitAction", 60: "DefineVideoStream", 61: "VideoFrame", 62: "DefineFontInfo2",
    64: "EnableDebugger2", 65: "ScriptLimits", 66: "SetTabIndex", 69: "FileAttributes",
    70: "PlaceObject3", 71: "ImportAssets2", 73: "DefineFontAlignZones",
    74: "CSMTextSettings", 75: "DefineFont3", 77: "Metadata", 78: "DefineScalingGrid",
    83: "DefineShape4", 84: "DefineMorphShape2",
}

# Tags whose body starts with a UI16 character id.
DEFINES = {2, 6, 7, 10, 11, 14, 20, 21, 22, 32, 33, 34, 35, 36, 37, 39, 46, 48, 60,
           75, 83, 84}


class Tag:
    __slots__ = ("code", "offset", "body")

    def __init__(self, code, offset, body):
        self.code, self.offset, self.body = code, offset, body

    @property
    def name(self):
        return TAG_NAMES.get(self.code, f"Unknown{self.code}")


def read_tags(data, pos, end):
    tags = []
    while pos < end:
        (hdr,) = struct.unpack_from("<H", data, pos)
        start = pos
        pos += 2
        code, length = hdr >> 6, hdr & 0x3F
        if length == 0x3F:
            (length,) = struct.unpack_from("<I", data, pos)
            pos += 4
        tags.append(Tag(code, start, data[pos:pos + length]))
        pos += length
        if code == 0:
            break
    return tags


def cstr(b, pos):
    e = b.index(b"\0", pos)
    return b[pos:e].decode("latin-1"), e + 1


def place_char(tag):
    """Return (depth, char_id or None, instance name or None) for PlaceObject2/3."""
    b = tag.body
    flags = b[0]
    pos = 1
    flags2 = 0
    if tag.code == 70:
        flags2 = b[1]
        pos = 2
    (depth,) = struct.unpack_from("<H", b, pos)
    pos += 2
    if tag.code == 70 and (flags2 & 0x08 or (flags2 & 0x10 and flags & 0x02)):
        _, pos = cstr(b, pos)  # class name
    cid = None
    if flags & 0x02:
        (cid,) = struct.unpack_from("<H", b, pos)
        pos += 2
    name = None
    if flags & 0x20:  # has name: skip matrix / cxform / ratio first
        name = _place_name(b, pos, flags)
    return depth, cid, name


def _bits(b, bitpos, n):
    v = 0
    for _ in range(n):
        v = (v << 1) | ((b[bitpos >> 3] >> (7 - (bitpos & 7))) & 1)
        bitpos += 1
    return v, bitpos


def _skip_matrix(b, pos):
    bp = pos * 8
    has, bp = _bits(b, bp, 1)
    if has:
        n, bp = _bits(b, bp, 5)
        bp += 2 * n
    has, bp = _bits(b, bp, 1)
    if has:
        n, bp = _bits(b, bp, 5)
        bp += 2 * n
    n, bp = _bits(b, bp, 5)
    bp += 2 * n
    return (bp + 7) // 8


def _skip_cxform_alpha(b, pos):
    bp = pos * 8
    add, bp = _bits(b, bp, 1)
    mul, bp = _bits(b, bp, 1)
    n, bp = _bits(b, bp, 4)
    bp += n * 4 * (add + mul)
    return (bp + 7) // 8


def _place_name(b, pos, flags):
    try:
        if flags & 0x04:
            pos = _skip_matrix(b, pos)
        if flags & 0x08:
            pos = _skip_cxform_alpha(b, pos)
        if flags & 0x10:
            pos += 2
        return cstr(b, pos)[0]
    except (IndexError, ValueError):
        return None


class BitReader:
    """MSB-first bit reader over a bytes object (SWF bit-packed records)."""

    def __init__(self, b, pos=0):
        self.b, self.bp = b, pos * 8

    def u(self, n):
        v, self.bp = _bits(self.b, self.bp, n)
        return v

    def s(self, n):
        v = self.u(n)
        return v - (1 << n) if n and v & (1 << (n - 1)) else v

    def align(self):
        self.bp = (self.bp + 7) // 8 * 8
        return self.bp // 8


def read_rect(b, pos):
    """Return ((xmin, xmax, ymin, ymax) in twips, next byte position)."""
    r = BitReader(b, pos)
    n = r.u(5)
    v = tuple(r.s(n) for _ in range(4))
    return v, r.align()


def fmt_rect(v):
    """Bounds as 'x,y,w,h' in pixels (twips / 20)."""
    x0, x1, y0, y1 = v
    return f"{x0 / 20:g},{y0 / 20:g},{(x1 - x0) / 20:g},{(y1 - y0) / 20:g}"


def parse_font(body):
    """DefineFont2/3 -> dict(name, flags, glyphs, codes)."""
    cid, fl, _lang, nlen = struct.unpack_from("<HBBB", body, 0)
    name = body[5:5 + nlen].rstrip(b"\0").decode("latin-1")
    pos = 5 + nlen
    (n,) = struct.unpack_from("<H", body, pos)
    pos += 2
    wide_off, wide_codes = fl & 0x08, fl & 0x04
    otab = pos
    codes = []
    if n:
        osz = 4 if wide_off else 2
        (ct,) = struct.unpack_from("<I" if wide_off else "<H", body, otab + n * osz)
        cpos = otab + ct
        for i in range(n):
            if wide_codes:
                codes.append(struct.unpack_from("<H", body, cpos + 2 * i)[0])
            else:
                codes.append(body[cpos + i])
    style = "+".join(s for bit, s in ((0x01, "bold"), (0x02, "italic"), (0x80, "layout"),
                                       (0x20, "smalltext")) if fl & bit) or "regular"
    return {"id": cid, "name": name, "style": style, "glyphs": n, "codes": codes,
            "outlines": n and len(body) > pos + n * (4 if wide_off else 2) + 8}


def parse_edit_text(body):
    cid = struct.unpack_from("<H", body, 0)[0]
    rect, pos = read_rect(body, 2)
    f1, f2 = body[pos], body[pos + 1]
    pos += 2
    d = {"id": cid, "bounds": fmt_rect(rect), "font": "", "height": "", "var": "",
         "text": "", "flags": []}
    for bit, s in ((0x40, "wordwrap"), (0x20, "multiline"), (0x10, "password"),
                   (0x08, "readonly")):
        if f1 & bit:
            d["flags"].append(s)
    for bit, s in ((0x40, "autosize"), (0x10, "noselect"), (0x08, "border"),
                   (0x04, "wasstatic"), (0x02, "html"), (0x01, "outlines")):
        if f2 & bit:
            d["flags"].append(s)
    if f1 & 0x01:
        d["font"] = struct.unpack_from("<H", body, pos)[0]
        pos += 2
    if f2 & 0x80:
        _, pos = cstr(body, pos)
    if f1 & 0x01:
        d["height"] = struct.unpack_from("<H", body, pos)[0] / 20
        pos += 2
    if f1 & 0x04:
        pos += 4
    if f1 & 0x02:
        pos += 2
    if f2 & 0x20:
        pos += 9
    d["var"], pos = cstr(body, pos)
    if f1 & 0x80:
        d["text"], pos = cstr(body, pos)
    return d


def parse_static_text(body, rgba, fonts):
    """DefineText/DefineText2 -> dict(id, bounds, fonts used, decoded text)."""
    cid = struct.unpack_from("<H", body, 0)[0]
    rect, pos = read_rect(body, 2)
    pos = _skip_matrix(body, pos)
    gbits, abits = body[pos], body[pos + 1]
    pos += 2
    font, used, lines = None, [], []
    while pos < len(body) and body[pos]:
        fl = body[pos]
        pos += 1
        if fl & 0x08:
            font = struct.unpack_from("<H", body, pos)[0]
            pos += 2
            if font not in used:
                used.append(font)
        if fl & 0x04:
            pos += 4 if rgba else 3
        if fl & 0x01:
            pos += 2
        new_line = bool(fl & 0x02)
        if fl & 0x02:
            pos += 2
        if fl & 0x08:
            pos += 2
        cnt = body[pos]
        pos += 1
        r = BitReader(body, pos)
        codes = fonts.get(font, {}).get("codes", [])
        s = ""
        for _ in range(cnt):
            gi = r.u(gbits)
            r.u(abits)
            s += chr(codes[gi]) if gi < len(codes) else "\ufffd"
        pos = r.align()
        if new_line or not lines:
            lines.append(s)
        else:
            lines[-1] += s
    return {"id": cid, "bounds": fmt_rect(rect), "fonts": used, "text": "\n".join(lines)}


def parse_shape(code, body):
    """DefineShape1-4 -> (bounds, fill count, line count, bitmap ids in fills)."""
    rect, pos = read_rect(body, 2)
    if code == 83:
        _, pos = read_rect(body, pos)
        pos += 1
    rgba = code in (32, 83)
    n = body[pos]
    pos += 1
    if n == 0xFF and code != 2:
        n = struct.unpack_from("<H", body, pos)[0]
        pos += 2
    bms = []
    for _ in range(n):
        ft = body[pos]
        pos += 1
        if ft == 0x00:
            pos += 4 if rgba else 3
        elif ft in (0x10, 0x12, 0x13):
            pos = _skip_matrix(body, pos)
            ng = body[pos] & 0x0F
            pos += 1 + ng * (5 if rgba else 4)
            if ft == 0x13:
                pos += 2
        elif 0x40 <= ft <= 0x43:
            bid = struct.unpack_from("<H", body, pos)[0]
            if bid != 0xFFFF and bid not in bms:
                bms.append(bid)
            pos = _skip_matrix(body, pos + 2)
        else:
            raise ValueError(f"fill type {ft:#x}")
    nl = body[pos]
    if nl == 0xFF and code != 2:
        nl = struct.unpack_from("<H", body, pos + 1)[0]
    return fmt_rect(rect), n, nl, bms


class Timeline:
    def __init__(self, tags):
        self.frames = []  # list of dicts
        cur = self._new()
        for t in tags:
            if t.code == 1:
                self.frames.append(cur)
                cur = self._new()
            elif t.code == 43:
                cur["labels"].append(cstr(t.body, 0)[0])
            elif t.code == 12:
                cur["actions"].append(len(t.body))
            elif t.code in (26, 70):
                d, cid, nm = place_char(t)
                if cid is not None or nm:
                    cur["places"].append((d, cid, nm))
            elif t.code == 15:
                cur["sounds"].append(struct.unpack_from("<H", t.body, 0)[0])
        if cur["labels"] or cur["actions"] or cur["places"]:
            self.frames.append(cur)

    @staticmethod
    def _new():
        return {"labels": [], "actions": [], "places": [], "sounds": []}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1], sys.argv[2]
    raw = open(src, "rb").read()
    sig, ver, flen = raw[:3], raw[3], struct.unpack_from("<I", raw, 4)[0]
    if sig == b"CWS":
        data = raw[:8] + zlib.decompress(raw[8:])
    elif sig == b"FWS":
        data = raw
    else:
        sys.exit(f"unsupported signature {sig!r}")
    nbits = data[8] >> 3
    rect_bytes = (5 + 4 * nbits + 7) // 8
    pos = 8 + rect_bytes
    rate = data[pos + 1] + data[pos] / 256
    (fcount,) = struct.unpack_from("<H", data, pos + 2)
    pos += 4
    root = read_tags(data, pos, len(data))

    os.makedirs(out, exist_ok=True)
    stats = collections.Counter()
    symbols = {}  # cid -> [tagname, export, offset]
    sprites = {}  # cid -> (Timeline, nested tag count)
    exports = {}
    labels = []
    sounds = []   # (cid, format, rate, bits, channels, samples, seconds, bytes)
    bitmaps = []  # (cid, tag, width, height, bytes)
    fonts = {}    # cid -> parse_font dict
    edits = []    # parse_edit_text dicts
    statics = []  # (code, body) for DefineText/2, decoded after all fonts are known
    shapes = []   # (cid, tag, bounds, fills, lines, bitmap ids, bytes)
    SND_FMT = {0: "PCM-native", 1: "ADPCM", 2: "MP3", 3: "PCM-LE", 4: "Nellymoser16k",
               5: "Nellymoser8k", 6: "Nellymoser", 11: "Speex"}
    SND_RATE = [5512, 11025, 22050, 44100]

    def walk(tags, owner):
        for t in tags:
            stats[t.name] += 1
            if t.code in DEFINES and len(t.body) >= 2:
                cid = struct.unpack_from("<H", t.body, 0)[0]
                symbols[cid] = [t.name, "", t.offset]
                if t.code == 14:
                    fl = t.body[2]
                    rate = SND_RATE[(fl >> 2) & 3]
                    (n,) = struct.unpack_from("<I", t.body, 3)
                    sounds.append((cid, SND_FMT.get(fl >> 4, fl >> 4), rate,
                                   16 if fl & 2 else 8, 2 if fl & 1 else 1, n,
                                   f"{n / rate:.2f}", len(t.body)))
                elif t.code in (20, 36):
                    w_, h_ = struct.unpack_from("<HH", t.body, 3)
                    bitmaps.append((cid, t.name, w_, h_, len(t.body)))
                elif t.code in (6, 21, 35):
                    bitmaps.append((cid, t.name, "", "", len(t.body)))
                elif t.code in (48, 75):
                    fonts[cid] = parse_font(t.body)
                elif t.code == 37:
                    edits.append(parse_edit_text(t.body))
                elif t.code in (11, 33):
                    statics.append((t.code, t.body))
                elif t.code in (2, 22, 32, 83):
                    shapes.append((cid, t.name, *parse_shape(t.code, t.body),
                                   len(t.body)))
                elif t.code in (46, 84):
                    shapes.append((cid, t.name, fmt_rect(read_rect(t.body, 2)[0]),
                                   "", "", [], len(t.body)))
                if t.code == 39:
                    sub = read_tags(t.body, 4, len(t.body))
                    walk(sub, cid)
                    sprites[cid] = Timeline(sub)
            elif t.code == 56:
                (n,) = struct.unpack_from("<H", t.body, 0)
                p = 2
                for _ in range(n):
                    (cid,) = struct.unpack_from("<H", t.body, p)
                    nm, p = cstr(t.body, p + 2)
                    exports[cid] = nm

    walk(root, None)
    for cid, nm in exports.items():
        if cid in symbols:
            symbols[cid][1] = nm
    root_tl = Timeline(root)

    def tl_labels(owner, tl):
        for i, fr in enumerate(tl.frames, 1):
            for lb in fr["labels"]:
                labels.append((owner, i, lb))

    tl_labels("root", root_tl)
    for cid in sorted(sprites):
        tl_labels(cid, sprites[cid])

    def name_of(cid):
        if cid is None:
            return ""
        s = symbols.get(cid)
        if not s:
            return f"#{cid}"
        return f"{s[0]} {cid}" + (f' "{s[1]}"' if s[1] else "")

    with open(os.path.join(out, "symbols.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "tag", "export_name", "offset_hex"])
        for cid in sorted(symbols):
            t, nm, off = symbols[cid]
            w.writerow([cid, t, nm, f"{off:08x}"])

    with open(os.path.join(out, "sprites.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "export_name", "frames", "script_frames", "labels"])
        for cid in sorted(sprites):
            tl = sprites[cid]
            sf = [str(i) for i, fr in enumerate(tl.frames, 1) if fr["actions"]]
            lb = [f"{i}:{l}" for i, fr in enumerate(tl.frames, 1) for l in fr["labels"]]
            w.writerow([cid, symbols[cid][1], len(tl.frames), " ".join(sf), " ".join(lb)])

    with open(os.path.join(out, "frame_labels.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["owner", "frame", "label"])
        w.writerows(labels)

    with open(os.path.join(out, "sounds.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "export_name", "format", "rate_hz", "bits", "channels",
                    "samples", "seconds", "tag_bytes"])
        for s in sounds:
            w.writerow([s[0], exports.get(s[0], ""), *s[1:]])

    with open(os.path.join(out, "bitmaps.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "tag", "width", "height", "tag_bytes"])
        w.writerows(bitmaps)

    with open(os.path.join(out, "fonts.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "tag", "name", "style", "glyphs", "has_outlines",
                    "code_min", "code_max"])
        for cid in sorted(fonts):
            d = fonts[cid]
            c = d["codes"]
            w.writerow([cid, symbols[cid][0], d["name"], d["style"], d["glyphs"],
                        int(bool(d["outlines"])), f"U+{min(c):04X}" if c else "",
                        f"U+{max(c):04X}" if c else ""])

    texts = [("DefineEditText", e["id"], e["bounds"], e["font"], e["height"], e["var"],
              " ".join(e["flags"]), e["text"]) for e in edits]
    for code, body in statics:
        d = parse_static_text(body, code == 33, fonts)
        texts.append((TAG_NAMES[code], d["id"], d["bounds"],
                      " ".join(map(str, d["fonts"])), "", "", "", d["text"]))
    with open(os.path.join(out, "texts.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "tag", "bounds_px", "font_ids", "height_px", "variable",
                    "flags", "text"])
        for r in sorted(texts, key=lambda r: r[1]):
            w.writerow([r[1], r[0], *r[2:]])

    with open(os.path.join(out, "shapes.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char_id", "tag", "bounds_px", "fill_styles", "line_styles",
                    "bitmap_fills", "tag_bytes"])
        for s in sorted(shapes):
            w.writerow([*s[:5], " ".join(map(str, s[5])), s[6]])

    with open(os.path.join(out, "tag_stats.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tag", "count"])
        w.writerows(stats.most_common())

    with open(os.path.join(out, "root_timeline.md"), "w") as f:
        f.write("# Root timeline (generated by tools/swfindex.py)\n\n")
        f.write(f"- SWF version: {ver}  \n- Signature: {sig.decode()}  \n")
        f.write(f"- Uncompressed length: {flen}  \n- Frame rate: {rate:g} fps  \n")
        f.write(f"- Header frame count: {fcount}  \n")
        f.write(f"- SHA-256 of input: `{hashlib.sha256(raw).hexdigest()}`\n\n")
        f.write("| Frame | Labels | DoAction blocks (bytes) | Named instances placed |\n")
        f.write("|---:|---|---|---|\n")
        for i, fr in enumerate(root_tl.frames, 1):
            named = [f"`{nm}` ({name_of(cid)})" for d, cid, nm in fr["places"] if nm]
            f.write(f"| {i} | {', '.join(fr['labels'])} | "
                    f"{', '.join(map(str, fr['actions']))} | {'; '.join(named)} |\n")

    print(f"SWF v{ver}, {fcount} root frames, {len(symbols)} characters, "
          f"{len(sprites)} sprites, {len(exports)} exports, {len(labels)} labels")


if __name__ == "__main__":
    main()
