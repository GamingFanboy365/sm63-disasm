#!/usr/bin/env python3
"""avm1.py - exact (matching) AVM1 disassembler / assembler for the SM63 SWF.

FFDec's P-code (src/pcode) is the readable view, but it drops unreachable
instructions and some encoding details, so it cannot rebuild the original bytes
(see docs/matching.md). This module keeps *everything*: every instruction,
reachable or not, the exact type of every pushed value, branch targets, and
function/with/try body sizes. Assembling src/asm reproduces each action block
byte for byte, and `build` writes them back into the SWF.

Commands
  python3 -I tools/avm1.py export <game.swf>          write src/asm/ (mirrors src/as paths)
  python3 -I tools/avm1.py build  <game.swf> <out.swf> assemble src/asm into a copy of the SWF
  python3 -I tools/avm1.py check  <game.swf>          disassemble+assemble every block in
                                                       memory, then build and compare files

Listing syntax (one instruction per line; indentation and `;` comments are ignored)
  L001a:                         label = byte offset in the block (hex)
  Push "str", 5, d:1.5, f:0.5, c:12, C:300, r:1, true, false, null, undefined
       (i32 plain, d: double, f: float32, c:/C: constant8/16, r: register,
        b:N odd boolean byte, dx:/fx: exact hex bits for NaN payloads)
  Jump L0040 / If L0040          branch to label, or `#-5` raw relative offset
  DefineFunction2 "name" regs=3 flags=0x002a params=(r1 "a", r0 "b") end=L0100
  DefineFunction "name" params=("a", "b") end=L0100
  With end=L0100
  Try flags=0x00 catch="e"|catch=r:1 try_end=L.. catch_end=L.. finally_end=L..
  .raw 9c0100ff                  bytes emitted verbatim (anything not decodable)
"""
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASM_DIR = os.path.join(ROOT, "src", "asm")

NOARG = {
    0x00: "End", 0x04: "NextFrame", 0x05: "PrevFrame", 0x06: "Play", 0x07: "Stop",
    0x08: "ToggleQuality", 0x09: "StopSounds", 0x0A: "Add", 0x0B: "Subtract",
    0x0C: "Multiply", 0x0D: "Divide", 0x0E: "Equals", 0x0F: "Less", 0x10: "And",
    0x11: "Or", 0x12: "Not", 0x13: "StringEquals", 0x14: "StringLength",
    0x15: "StringExtract", 0x17: "Pop", 0x18: "ToInteger", 0x1C: "GetVariable",
    0x1D: "SetVariable", 0x20: "SetTarget2", 0x21: "StringAdd", 0x22: "GetProperty",
    0x23: "SetProperty", 0x24: "CloneSprite", 0x25: "RemoveSprite", 0x26: "Trace",
    0x27: "StartDrag", 0x28: "EndDrag", 0x29: "StringLess", 0x2A: "Throw",
    0x2B: "CastOp", 0x2C: "ImplementsOp", 0x30: "RandomNumber", 0x31: "MBStringLength",
    0x32: "CharToAscii", 0x33: "AsciiToChar", 0x34: "GetTime", 0x35: "MBStringExtract",
    0x36: "MBCharToAscii", 0x37: "MBAsciiToChar", 0x3A: "Delete", 0x3B: "Delete2",
    0x3C: "DefineLocal", 0x3D: "CallFunction", 0x3E: "Return", 0x3F: "Modulo",
    0x40: "NewObject", 0x41: "DefineLocal2", 0x42: "InitArray", 0x43: "InitObject",
    0x44: "TypeOf", 0x45: "TargetPath", 0x46: "Enumerate", 0x47: "Add2", 0x48: "Less2",
    0x49: "Equals2", 0x4A: "ToNumber", 0x4B: "ToString", 0x4C: "PushDuplicate",
    0x4D: "StackSwap", 0x4E: "GetMember", 0x4F: "SetMember", 0x50: "Increment",
    0x51: "Decrement", 0x52: "CallMethod", 0x53: "NewMethod", 0x54: "InstanceOf",
    0x55: "Enumerate2", 0x60: "BitAnd", 0x61: "BitOr", 0x62: "BitXor", 0x63: "BitLShift",
    0x64: "BitRShift", 0x65: "BitURShift", 0x66: "StrictEquals", 0x67: "Greater",
    0x68: "StringGreater", 0x69: "Extends",
}
NOARG_BY_NAME = {v: k for k, v in NOARG.items()}
WITHARG = {0x81: "GotoFrame", 0x83: "GetURL", 0x87: "StoreRegister", 0x88: "ConstantPool",
           0x8A: "WaitForFrame", 0x8B: "SetTarget", 0x8C: "GotoLabel", 0x8D: "WaitForFrame2",
           0x8E: "DefineFunction2", 0x8F: "Try", 0x94: "With", 0x96: "Push", 0x99: "Jump",
           0x9A: "GetURL2", 0x9B: "DefineFunction", 0x9D: "If", 0x9E: "Call",
           0x9F: "GotoFrame2"}
WITHARG_BY_NAME = {v: k for k, v in WITHARG.items()}


# --------------------------------------------------------------------------- strings
def qstr(b):
    """Quote a byte string; keep valid UTF-8 text readable, escape everything else."""
    out = ['"']
    try:
        text = b.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is not None:
        for ch in text:
            o = ord(ch)
            if ch == '"':
                out.append('\\"')
            elif ch == "\\":
                out.append("\\\\")
            elif o < 0x20 or o == 0x7F:
                out.append(f"\\x{o:02x}")
            else:
                out.append(ch)
    else:
        for o in b:
            if o == 0x22:
                out.append('\\"')
            elif o == 0x5C:
                out.append("\\\\")
            elif 0x20 <= o < 0x7F:
                out.append(chr(o))
            else:
                out.append(f"\\x{o:02x}")
    out.append('"')
    return "".join(out)


def unq(tok):
    """Inverse of qstr: token including quotes -> bytes."""
    assert tok[0] == '"' and tok[-1] == '"', tok
    s, out, i = tok[1:-1], bytearray(), 0
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            nx = s[i + 1]
            if nx == "x":
                out.append(int(s[i + 2:i + 4], 16))
                i += 4
                continue
            out += nx.encode("utf-8")
            i += 2
            continue
        out += ch.encode("utf-8")
        i += 1
    return bytes(out)


def cstr(b, p):
    e = b.index(0, p)
    return b[p:e], e + 1


# --------------------------------------------------------------------------- numbers
def fmt_f64(raw8):
    # AVM1 doubles: high 32-bit word first, each word little-endian.
    val = struct.unpack("<d", raw8[4:8] + raw8[0:4])[0]
    if val != val:
        return "dx:" + raw8.hex()
    return "d:" + repr(val)


def enc_f64(tok):
    if tok.startswith("dx:"):
        return bytes.fromhex(tok[3:])
    b = struct.pack("<d", float(tok[2:]))
    return b[4:8] + b[0:4]


def fmt_f32(raw4):
    val = struct.unpack("<f", raw4)[0]
    if val != val:
        return "fx:" + raw4.hex()
    return "f:" + repr(val)


def enc_f32(tok):
    if tok.startswith("fx:"):
        return bytes.fromhex(tok[3:])
    return struct.pack("<f", float(tok[2:]))


# --------------------------------------------------------------------------- disassembly
class Undecodable(Exception):
    pass


def decode_push(arg, pool):
    vals, notes, p = [], [], 0
    while p < len(arg):
        t = arg[p]
        p += 1
        if t == 0:
            s, p = cstr(arg, p)
            vals.append(qstr(s))
        elif t == 1:
            vals.append(fmt_f32(arg[p:p + 4]))
            p += 4
        elif t == 2:
            vals.append("null")
        elif t == 3:
            vals.append("undefined")
        elif t == 4:
            vals.append(f"r:{arg[p]}")
            p += 1
        elif t == 5:
            v = arg[p]
            vals.append({0: "false", 1: "true"}.get(v, f"b:{v}"))
            p += 1
        elif t == 6:
            vals.append(fmt_f64(arg[p:p + 8]))
            p += 8
        elif t == 7:
            vals.append(str(struct.unpack_from("<i", arg, p)[0]))
            p += 4
        elif t in (8, 9):
            idx = arg[p] if t == 8 else struct.unpack_from("<H", arg, p)[0]
            p += 1 if t == 8 else 2
            vals.append(("c:" if t == 8 else "C:") + str(idx))
            if pool is not None and idx < len(pool):
                notes.append(f"{vals[-1]}={qstr(pool[idx])}")
        else:
            raise Undecodable
        if p > len(arg):
            raise Undecodable
    return vals, notes


def disassemble(code):
    """Return listing text for one action block. Exact: assemble(listing) == code."""
    insns = []  # (offset, size, kind, data)
    i = 0
    while i < len(code):
        op = code[i]
        if op < 0x80:
            insns.append((i, 1, "op", op))
            i += 1
            continue
        if i + 3 > len(code):
            insns.append((i, len(code) - i, "raw", code[i:]))
            break
        (n,) = struct.unpack_from("<H", code, i + 1)
        if i + 3 + n > len(code):
            insns.append((i, len(code) - i, "raw", code[i:]))
            break
        insns.append((i, 3 + n, "long", (op, code[i + 3:i + 3 + n])))
        i += 3 + n

    starts = {o for o, *_ in insns} | {len(code)}
    labels = set()
    pool = None
    decoded = []
    for off, size, kind, data in insns:
        end = off + size
        if kind == "op":
            name = NOARG.get(data)
            decoded.append((off, f"{name}" if name else f".raw {data:02x}", []))
            continue
        if kind == "raw":
            decoded.append((off, f".raw {data.hex()}", []))
            continue
        op, arg = data
        try:
            text, targets = decode_long(op, arg, end, pool)
            if op == 0x88:
                n = struct.unpack_from("<H", arg, 0)[0]
                pool, p = [], 2
                for _ in range(n):
                    s, p = cstr(arg, p)
                    pool.append(s)
            decoded.append((off, text, targets))
        except (Undecodable, IndexError, ValueError, struct.error):
            decoded.append((off, f".raw {code[off:end].hex()}", []))
    lines = []
    # Resolve label targets: only offsets that are instruction starts become labels.
    for off, text, targets in decoded:
        for t in targets:
            if t in starts:
                labels.add(t)
    open_ends = []  # body end offsets of enclosing DefineFunction/With/Try (indentation only)
    for off, text, targets in decoded:
        while open_ends and off >= open_ends[-1]:
            open_ends.pop()
        if off in labels:
            lines.append(f"L{off:04x}:")
        nested = text.startswith(("DefineFunction", "With ", "Try "))
        for t in targets:
            token = f"@{t}@"
            text = text.replace(token, f"L{t:04x}" if t in labels else f"#{t - off}")
        lines.append("  " * (len(open_ends) + 1) + text)
        if nested and targets:
            open_ends.append(max(targets))
    if len(code) in labels:
        lines.append(f"L{len(code):04x}:")
    return "\n".join(lines) + "\n"


def decode_long(op, arg, end, pool):
    """Return (text with @abs@ placeholders, [absolute targets])."""
    name = WITHARG.get(op)
    if name is None:
        raise Undecodable
    if op == 0x96:
        vals, notes = decode_push(arg, pool)
        return "Push " + ", ".join(vals) + (("  ; " + ", ".join(notes)) if notes else ""), []
    if op in (0x99, 0x9D):
        if len(arg) != 2:
            raise Undecodable
        t = end + struct.unpack("<h", arg)[0]
        return f"{name} @{t}@", [t]
    if op == 0x88:
        (n,) = struct.unpack_from("<H", arg, 0)
        p, items = 2, []
        for _ in range(n):
            s, p = cstr(arg, p)
            items.append(qstr(s))
        if p != len(arg):
            raise Undecodable
        return "ConstantPool " + ", ".join(items), []
    if op == 0x9B:
        nm, p = cstr(arg, 0)
        (n,) = struct.unpack_from("<H", arg, p)
        p += 2
        ps = []
        for _ in range(n):
            s, p = cstr(arg, p)
            ps.append(qstr(s))
        (size,) = struct.unpack_from("<H", arg, p)
        if p + 2 != len(arg):
            raise Undecodable
        t = end + size
        return f"DefineFunction {qstr(nm)} params=({', '.join(ps)}) end=@{t}@", [t]
    if op == 0x8E:
        nm, p = cstr(arg, 0)
        n, regs, flags = struct.unpack_from("<HBH", arg, p)
        p += 5
        ps = []
        for _ in range(n):
            r = arg[p]
            s, p = cstr(arg, p + 1)
            ps.append(f"r{r} {qstr(s)}")
        (size,) = struct.unpack_from("<H", arg, p)
        if p + 2 != len(arg):
            raise Undecodable
        t = end + size
        return (f"DefineFunction2 {qstr(nm)} regs={regs} flags=0x{flags:04x} "
                f"params=({', '.join(ps)}) end=@{t}@"), [t]
    if op == 0x94:
        if len(arg) != 2:
            raise Undecodable
        t = end + struct.unpack("<H", arg)[0]
        return f"With end=@{t}@", [t]
    if op == 0x8F:
        flags, ts, cs, fs = struct.unpack_from("<BHHH", arg, 0)
        if flags & 0x04:
            catch, p = f"r:{arg[7]}", 8
        else:
            s, p = cstr(arg, 7)
            catch = qstr(s)
        if p != len(arg):
            raise Undecodable
        a, b, c = end + ts, end + ts + cs, end + ts + cs + fs
        return (f"Try flags=0x{flags:02x} catch={catch} try_end=@{a}@ catch_end=@{b}@ "
                f"finally_end=@{c}@"), [a, b, c]
    if op == 0x81 and len(arg) == 2:
        return f"GotoFrame {struct.unpack('<H', arg)[0]}", []
    if op == 0x83:
        u, p = cstr(arg, 0)
        t, p = cstr(arg, p)
        if p != len(arg):
            raise Undecodable
        return f"GetURL {qstr(u)}, {qstr(t)}", []
    if op in (0x87, 0x8D, 0x9A) and len(arg) == 1:
        return f"{name} {arg[0]}", []
    if op == 0x8A and len(arg) == 3:
        f, s = struct.unpack("<HB", arg)
        return f"WaitForFrame {f}, {s}", []
    if op in (0x8B, 0x8C):
        s, p = cstr(arg, 0)
        if p != len(arg):
            raise Undecodable
        return f"{name} {qstr(s)}", []
    if op == 0x9E and len(arg) == 0:
        return "Call", []
    if op == 0x9F and len(arg) in (1, 3):
        flags = arg[0]
        if bool(flags & 0x02) != (len(arg) == 3):
            raise Undecodable
        bias = f" bias={struct.unpack('<H', arg[1:])[0]}" if len(arg) == 3 else ""
        return f"GotoFrame2 flags=0x{flags:02x}{bias}", []
    raise Undecodable


# --------------------------------------------------------------------------- assembly
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[^\s,()=]+|[(),=]')


def strip_comment(line):
    q = esc = False
    for i, ch in enumerate(line):
        if q:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                q = False
        elif ch == '"':
            q = True
        elif ch == ";":
            return line[:i]
    return line


def kv(tokens):
    """Parse `key=value` and `key=(a, b)` items from a token list."""
    out, i = {}, 0
    while i < len(tokens):
        k = tokens[i]
        if i + 1 < len(tokens) and tokens[i + 1] == "=":
            if tokens[i + 2] == "(":
                j = tokens.index(")", i + 3)
                out[k] = [t for t in tokens[i + 3:j] if t != ","]
                i = j + 1
            else:
                out[k] = tokens[i + 2]
                i += 3
        else:
            out.setdefault("_pos", []).append(k)
            i += 1
    return out


def encode_push(tokens):
    b = bytearray()
    for t in (t for t in tokens if t != ","):
        if t.startswith('"'):
            b += b"\x00" + unq(t) + b"\x00"
        elif t.startswith(("f:", "fx:")):
            b += b"\x01" + enc_f32(t)
        elif t == "null":
            b += b"\x02"
        elif t == "undefined":
            b += b"\x03"
        elif t.startswith("r:"):
            b += bytes([4, int(t[2:])])
        elif t in ("true", "false"):
            b += bytes([5, t == "true"])
        elif t.startswith("b:"):
            b += bytes([5, int(t[2:])])
        elif t.startswith(("d:", "dx:")):
            b += b"\x06" + enc_f64(t)
        elif t.startswith("c:"):
            b += bytes([8, int(t[2:])])
        elif t.startswith("C:"):
            b += b"\x09" + struct.pack("<H", int(t[2:]))
        else:
            b += b"\x07" + struct.pack("<i", int(t))
    return bytes(b)


def assemble(text):
    items = []  # (kind, payload)
    for raw in text.splitlines():
        line = strip_comment(raw).strip()
        if not line:
            continue
        if re.fullmatch(r"L[0-9a-f]+:", line):
            items.append(("label", line[:-1]))
            continue
        if line.startswith(".raw "):
            items.append(("bytes", bytes.fromhex(line[5:].strip())))
            continue
        name, _, rest = line.partition(" ")
        items.append(("insn", (name, TOKEN.findall(rest))))

    def size_of(name, toks):
        if name in NOARG_BY_NAME:
            return 1
        return 3 + len(encode_args(name, toks, None, 0))

    # Pass 1: layout (sizes do not depend on label values).
    pos, labels, layout = 0, {}, []
    for kind, payload in items:
        if kind == "label":
            labels[payload] = pos
        elif kind == "bytes":
            layout.append((pos, kind, payload))
            pos += len(payload)
        else:
            sz = size_of(*payload)
            layout.append((pos, kind, payload))
            pos += sz
    # Pass 2: emit.
    out = bytearray()
    for start, kind, payload in layout:
        if kind == "bytes":
            out += payload
            continue
        name, toks = payload
        if name in NOARG_BY_NAME:
            out.append(NOARG_BY_NAME[name])
            continue
        tmp = encode_args(name, toks, None, 0)
        arg = encode_args(name, toks, labels, start + 3 + len(tmp), start)
        out += bytes([WITHARG_BY_NAME[name]]) + struct.pack("<H", len(arg)) + arg
    return bytes(out)


def encode_args(name, toks, labels, end, start=0):
    """`end` = offset just past this instruction; `#n` targets are relative to `start`."""
    def target(tok):
        if labels is None:
            return 0
        if tok.startswith("#"):
            return start + int(tok[1:]) - end
        return labels[tok] - end

    rel_branch = target

    if name == "Push":
        return encode_push(toks)
    if name in ("Jump", "If"):
        return struct.pack("<h", rel_branch(toks[0]))
    if name == "ConstantPool":
        ss = [unq(t) for t in toks if t != ","]
        return struct.pack("<H", len(ss)) + b"".join(s + b"\x00" for s in ss)
    d = kv(toks)
    if name == "DefineFunction":
        ps = [unq(t) for t in d.get("params", [])]
        return (unq(d["_pos"][0]) + b"\x00" + struct.pack("<H", len(ps))
                + b"".join(p + b"\x00" for p in ps) + struct.pack("<H", target(d["end"])))
    if name == "DefineFunction2":
        raw = d.get("params", [])
        ps = [(int(raw[i][1:]), unq(raw[i + 1])) for i in range(0, len(raw), 2)]
        return (unq(d["_pos"][0]) + b"\x00"
                + struct.pack("<HBH", len(ps), int(d["regs"]), int(d["flags"], 16))
                + b"".join(bytes([r]) + s + b"\x00" for r, s in ps)
                + struct.pack("<H", target(d["end"])))
    if name == "With":
        return struct.pack("<H", target(d["end"]))
    if name == "Try":
        flags = int(d["flags"], 16)
        if labels is None:
            sizes = (0, 0, 0)
        else:
            a, b, c = labels[d["try_end"]], labels[d["catch_end"]], labels[d["finally_end"]]
            sizes = (a - end, b - a, c - b)
        catch = d["catch"]
        tail = bytes([int(catch[2:])]) if catch.startswith("r:") else unq(catch) + b"\x00"
        return struct.pack("<BHHH", flags, *sizes) + tail
    if name == "GotoFrame":
        return struct.pack("<H", int(toks[0]))
    if name == "GetURL":
        a = [t for t in toks if t != ","]
        return unq(a[0]) + b"\x00" + unq(a[1]) + b"\x00"
    if name in ("StoreRegister", "WaitForFrame2", "GetURL2"):
        return bytes([int(toks[0])])
    if name == "WaitForFrame":
        a = [t for t in toks if t != ","]
        return struct.pack("<HB", int(a[0]), int(a[1]))
    if name in ("SetTarget", "GotoLabel"):
        return unq(toks[0]) + b"\x00"
    if name == "Call":
        return b""
    if name == "GotoFrame2":
        flags = int(d["flags"], 16)
        return bytes([flags]) + (struct.pack("<H", int(d["bias"])) if "bias" in d else b"")
    raise ValueError(f"unknown instruction {name}")


# --------------------------------------------------------------------------- SWF model
class Tag:
    __slots__ = ("code", "long", "body", "children", "head")

    def __init__(self, code, long_hdr, body):
        self.code, self.long, self.body = code, long_hdr, body
        self.children = None  # for DefineSprite: (header4, [Tag])


def parse_tags(data, pos, end):
    tags = []
    while pos < end:
        (hdr,) = struct.unpack_from("<H", data, pos)
        code, ln = hdr >> 6, hdr & 0x3F
        long_hdr = ln == 0x3F
        pos += 2
        if long_hdr:
            (ln,) = struct.unpack_from("<I", data, pos)
            pos += 4
        t = Tag(code, long_hdr, bytes(data[pos:pos + ln]))
        if code == 39:
            t.children = (t.body[:4], parse_tags(t.body, 4, len(t.body))[0])
        tags.append(t)
        pos += ln
        if code == 0:
            break
    return tags, pos


def serialize_tags(tags):
    out = bytearray()
    for t in tags:
        body = t.body
        if t.children is not None:
            body = t.children[0] + serialize_tags(t.children[1])
        if t.long or len(body) >= 0x3F:
            out += struct.pack("<HI", (t.code << 6) | 0x3F, len(body))
        else:
            out += struct.pack("<H", (t.code << 6) | len(body))
        out += body
    return bytes(out)


def load_swf(path):
    raw = open(path, "rb").read()
    data = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    nbits = data[8] >> 3
    hdr_end = 8 + (5 + 4 * nbits + 7) // 8 + 4
    tags, end = parse_tags(data, hdr_end, len(data))
    return raw, data[:hdr_end], tags, data[end:]


def save_swf(header, tags, trailer, compress):
    body = header[8:] + serialize_tags(tags) + trailer
    length = 8 + len(body)
    if compress:
        return b"CWS" + header[3:4] + struct.pack("<I", length) + zlib.compress(body, 6)  # zlib default; reproduces the original stream
    return b"FWS" + header[3:4] + struct.pack("<I", length) + body


# --------------------------------------------------------------------------- block map
CLIP_EVENTS = [  # bit (in the 32-bit little-endian flags) -> FFDec event name
    (0x00000001, "load"), (0x00000002, "enterFrame"), (0x00000004, "unload"),
    (0x00000008, "mouseMove"), (0x00000010, "mouseDown"), (0x00000020, "mouseUp"),
    (0x00000040, "keyDown"), (0x00000080, "keyUp"), (0x00000100, "data"),
    (0x00000200, "initialize"), (0x00000400, "press"), (0x00000800, "release"),
    (0x00001000, "releaseOutside"), (0x00002000, "rollOver"), (0x00004000, "rollOut"),
    (0x00008000, "dragOver"), (0x00010000, "dragOut"), (0x00020000, "keyPress"),
    (0x00040000, "construct"),
]
BUTTON_CONDS = [  # bit of the UI16 condition word -> on(...) name
    (0x0001, "rollOver"), (0x0002, "rollOut"), (0x0004, "press"), (0x0008, "release"),
    (0x0010, "dragOut"), (0x0020, "dragOver"), (0x0040, "releaseOutside"),
    (0x0080, "dragOver"), (0x0100, "dragOut"),
]


def place_fields_end(code, b):
    """Offset where CLIPACTIONS start inside a PlaceObject2/3 body (or None)."""
    sys.path.insert(0, HERE)
    from roundtrip import split_place  # noqa: E402
    fields, actions = split_place(code, b)
    return len(b) - len(actions) if actions else None


def iter_blocks(tags, exports):
    """Yield (relpath, getter, setter) for every action block, in tag order."""
    def sprite_dir(cid):
        nm = exports.get(cid)
        return f"DefineSprite_{cid}" + (f"_{nm}" if nm else "")

    def walk(tag_list, prefix):
        frame, k, dlist = 1, 0, {}
        for t in tag_list:
            if t.code == 1:
                frame, k = frame + 1, 0
            elif t.code == 39:
                cid = struct.unpack_from("<H", t.body, 0)[0]
                yield from walk(t.children[1], sprite_dir(cid) + "/")
            elif t.code == 12:
                name = "DoAction" if k == 0 else f"DoAction_{k + 1}"
                k += 1
                yield (f"{prefix}frame_{frame}/{name}", t, None)
            elif t.code == 28:
                dlist.pop(struct.unpack_from("<H", t.body, 0)[0], None)
            elif t.code in (26, 70):
                b = t.body
                f1 = b[0]
                p = 3 if t.code == 26 else 4
                depth = struct.unpack_from("<H", b, p - 2)[0]
                cid = None
                if f1 & 0x02:
                    if t.code == 70 and (b[1] & 0x08 or (b[1] & 0x10)):
                        p = b.index(0, p) + 1
                    cid = struct.unpack_from("<H", b, p)[0]
                    dlist[depth] = cid
                else:
                    cid = dlist.get(depth)
                if f1 & 0x80:
                    nm = exports.get(cid)
                    folder = (f"PlaceObject{2 if t.code == 26 else 3}_{cid}"
                              + (f"_{nm}" if nm else "") + f"_{depth}")
                    yield (f"{prefix}frame_{frame}/{folder}", t, "clip")
            elif t.code == 34:
                cid = struct.unpack_from("<H", t.body, 0)[0]
                yield (f"DefineButton2_{cid}", t, "button")

    yield from walk(tags, "")


def clip_records(body, start):
    """Split CLIPACTIONS at `start` into (prefix, [(flags_bytes, keycode, actions)], end)."""
    p = start + 2 + 4  # reserved UI16 + AllEventFlags UI32 (SWF6+)
    recs = []
    while True:
        flags = body[p:p + 4]
        p += 4
        if flags == b"\x00\x00\x00\x00":
            break
        (size,) = struct.unpack_from("<I", body, p)
        p += 4
        key = None
        if struct.unpack("<I", flags)[0] & 0x00020000:
            key = body[p]
            p += 1
            size -= 1
        recs.append((flags, key, body[p:p + size]))
        p += size
    return body[:start + 6], recs, body[p:]


def build_clip(prefix, recs, tail):
    out = bytearray(prefix)
    for flags, key, actions in recs:
        out += flags
        extra = b"" if key is None else bytes([key])
        out += struct.pack("<I", len(actions) + len(extra)) + extra + actions
    out += b"\x00\x00\x00\x00" + tail
    return bytes(out)


def button_records(body):
    """DefineButton2 -> (head, [(cond_word, actions)]). ActionOffset 0 = no actions."""
    (off,) = struct.unpack_from("<H", body, 3)
    if off == 0:
        return body, []
    p = 3 + off
    head, recs = body[:p], []
    while True:
        (size, cond) = struct.unpack_from("<HH", body, p)
        end = p + size if size else len(body)
        recs.append((cond, body[p + 4:end]))
        if size == 0:
            break
        p = end
    return head, recs


def build_button(head, recs):
    out = bytearray(head)
    for i, (cond, actions) in enumerate(recs):
        last = i == len(recs) - 1
        size = 0 if last else 4 + len(actions)
        out += struct.pack("<HH", size, cond) + actions
    return bytes(out)


def clip_event_name(flags):
    v = struct.unpack("<I", flags)[0]
    names = [n for bit, n in CLIP_EVENTS if v & bit]
    return ", ".join(names) if names else f"0x{v:08x}"


def button_event_name(cond):
    names = [n for bit, n in BUTTON_CONDS if cond & bit]
    return ", ".join(names) if names else f"0x{cond:04x}"


def blocks(tags, exports):
    """Flatten to [(relpath_without_ext, bytes, apply_fn)], apply_fn(new_bytes) mutates tags."""
    out = []
    for rel, t, kind in iter_blocks(tags, exports):
        if kind is None:
            def apply(nb, t=t):
                t.body = nb
            out.append((rel, t.body, apply))
        elif kind == "clip":
            start = place_fields_end(t.code, t.body)
            prefix, recs, tail = clip_records(t.body, start)
            for i, (flags, key, actions) in enumerate(recs):
                def apply(nb, t=t, i=i):
                    st = place_fields_end(t.code, t.body)
                    pre, rs, tl = clip_records(t.body, st)
                    rs[i] = (rs[i][0], rs[i][1], nb)
                    t.body = build_clip(pre, rs, tl)
                out.append((f"{rel}/CLIPACTIONRECORD onClipEvent({clip_event_name(flags)})",
                            actions, apply))
        else:
            head, recs = button_records(t.body)
            for i, (cond, actions) in enumerate(recs):
                def apply(nb, t=t, i=i):
                    h, rs = button_records(t.body)
                    rs[i] = (rs[i][0], nb)
                    t.body = build_button(h, rs)
                out.append((f"{rel}/BUTTONCONDACTION on({button_event_name(cond)})",
                            actions, apply))
    return out


def exports_of(tags):
    ex = {}

    def walk(ts):
        for t in ts:
            if t.code == 56:
                (n,) = struct.unpack_from("<H", t.body, 0)
                p = 2
                for _ in range(n):
                    (c,) = struct.unpack_from("<H", t.body, p)
                    nm, p = cstr(t.body, p + 2)
                    ex[c] = nm.decode("latin-1")
            elif t.children is not None:
                walk(t.children[1])
    walk(tags)
    return ex


# --------------------------------------------------------------------------- commands
HEADER = "; {path}\n; AVM1 listing generated by tools/avm1.py - assembles to the original bytes\n"


def cmd_export(swf):
    _, _, tags, _ = load_swf(swf)
    bl = blocks(tags, exports_of(tags))
    n_raw = 0
    for rel, code, _ in bl:
        path = os.path.join(ASM_DIR, rel + ".asm")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        text = disassemble(code)
        n_raw += text.count(".raw ")
        assert assemble(text) == code, rel
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(HEADER.format(path=rel) + text)
    print(f"wrote {len(bl)} listings to src/asm ({n_raw} .raw lines)")


def cmd_build(swf, out_path):
    raw, header, tags, trailer = load_swf(swf)
    bl = blocks(tags, exports_of(tags))
    missing = 0
    for rel, code, apply in bl:
        path = os.path.join(ASM_DIR, rel + ".asm")
        if not os.path.exists(path):
            missing += 1
            continue
        apply(assemble(open(path, encoding="utf-8").read()))
    data = save_swf(header, tags, trailer, compress=raw[:3] == b"CWS")
    open(out_path, "wb").write(data)
    print(f"built {out_path} from {len(bl) - missing} listings ({missing} missing)")


def cmd_check(swf):
    import hashlib
    raw, header, tags, trailer = load_swf(swf)
    ex = exports_of(tags)
    bl = blocks(tags, ex)
    bad = [rel for rel, code, _ in bl if assemble(disassemble(code)) != code]
    print(f"in-memory round trip: {len(bl) - len(bad)}/{len(bl)} blocks identical")
    for r in bad[:10]:
        print("  mismatch:", r)
    unc = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    rebuilt = save_swf(header, tags, trailer, compress=False)
    print(f"untouched re-serialisation identical (uncompressed): {rebuilt == b'FWS' + unc[3:]}")
    if os.path.isdir(ASM_DIR):
        for rel, code, apply in bl:
            p = os.path.join(ASM_DIR, rel + ".asm")
            if os.path.exists(p):
                apply(assemble(open(p, encoding="utf-8").read()))
        rebuilt = save_swf(header, tags, trailer, compress=False)
        same = rebuilt == b"FWS" + unc[3:]
        print(f"src/asm build identical to original (uncompressed SWF): {same}")
        print(f"  original SHA-256 (uncompressed): {hashlib.sha256(b'FWS' + unc[3:]).hexdigest()}")
        print(f"  rebuilt  SHA-256 (uncompressed): {hashlib.sha256(rebuilt).hexdigest()}")
        return 0 if same and not bad else 1
    return 0 if not bad else 1


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "export":
        cmd_export(sys.argv[2])
    elif cmd == "build":
        cmd_build(sys.argv[2], sys.argv[3])
    elif cmd == "check":
        sys.exit(cmd_check(sys.argv[2]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
