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
