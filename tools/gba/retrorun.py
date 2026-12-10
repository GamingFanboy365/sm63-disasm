#!/usr/bin/env python3
"""Run a GBA ROM headless in a libretro core, press scripted buttons, save screenshots.

usage: python3 -I tools/gba/retrorun.py <core.so> <rom.gba> <out_dir> <step> [<step> ...]

Steps, done in order:
  N            run N frames with no buttons held
  N:KEYS       run N frames holding KEYS, any of U D L R A B S (Start) E (Select) Q (L) W (R)
  shot:NAME    save the current screen as out_dir/NAME.png
  dump:ADDR:N:FILE  write N bytes from GBA address ADDR (hex) to FILE in out_dir
  mem:ADDR:N   print N little-endian signed 32-bit words from GBA address ADDR (hex), using the
               memory map the core publishes; e.g. the demo's debug block (find its address
               with arm-none-eabi-nm)

Example (Debian/Ubuntu's libretro-mgba package):
  python3 -I tools/gba/retrorun.py /usr/lib/x86_64-linux-gnu/libretro/mgba_libretro.so \\
      out/1-1.gba shots 30 shot:start 120:R shot:right 40:RB shot:fast

The core starts from a clean state with no savestate (checklist item 9), and with no BIOS
file it uses its own replacement BIOS, so this does not test the boot logo.
"""
import ctypes as C
import os
import sys

from PIL import Image

ENV_GET_SYSTEM_DIRECTORY = 9
ENV_SET_PIXEL_FORMAT = 10
ENV_GET_SAVE_DIRECTORY = 31
ENV_GET_CAN_DUPE = 3
ENV_SET_MEMORY_MAPS = 36 | 0x10000


class MemDesc(C.Structure):
    _fields_ = [("flags", C.c_uint64), ("ptr", C.c_void_p), ("offset", C.c_size_t),
                ("start", C.c_size_t), ("select", C.c_size_t), ("disconnect", C.c_size_t),
                ("len", C.c_size_t), ("addrspace", C.c_char_p)]


class MemMap(C.Structure):
    _fields_ = [("descriptors", C.POINTER(MemDesc)), ("num", C.c_uint)]

JOY = {"B": 0, "E": 2, "S": 3, "U": 4, "D": 5, "L": 6, "R": 7, "A": 8, "Q": 10, "W": 11}


class GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]


ENV_CB = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO_CB = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO_CB = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
AUDIO_BATCH_CB = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL_CB = C.CFUNCTYPE(None)
INPUT_CB = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)


def main():
    core_path, rom, out = sys.argv[1:4]
    steps = sys.argv[4:]
    os.makedirs(out, exist_ok=True)
    core = C.CDLL(core_path)
    state = {"fmt": 0, "frame": None, "held": set(), "maps": []}
    sysdir = C.c_char_p(os.path.abspath(out).encode())

    def env(cmd, data):
        if cmd == ENV_SET_PIXEL_FORMAT:
            state["fmt"] = C.cast(data, C.POINTER(C.c_int))[0]
            return True
        if cmd in (ENV_GET_SYSTEM_DIRECTORY, ENV_GET_SAVE_DIRECTORY):
            C.cast(data, C.POINTER(C.c_char_p))[0] = sysdir.value
            return True
        if cmd == ENV_SET_MEMORY_MAPS:
            m = C.cast(data, C.POINTER(MemMap))[0]
            for i in range(m.num):
                d = m.descriptors[i]
                if d.ptr and d.len:
                    state["maps"].append((d.start, d.len, d.ptr + d.offset))
            return True
        if cmd == ENV_GET_CAN_DUPE:
            C.cast(data, C.POINTER(C.c_bool))[0] = True
            return True
        return False

    def video(data, w, h, pitch):
        if not data:
            return
        raw = C.string_at(data, pitch * h)
        if state["fmt"] == 1:      # XRGB8888
            im = Image.frombuffer("RGBX", (w, h), raw, "raw", "BGRX", pitch, 1).convert("RGB")
        elif state["fmt"] == 2:    # RGB565
            im = Image.frombuffer("RGB", (w, h), raw, "raw", "BGR;16", pitch, 1)
        else:                      # 0RGB1555
            im = Image.frombuffer("RGB", (w, h), raw, "raw", "BGR;15", pitch, 1)
        state["frame"] = im.copy()

    def inp(port, device, index, ident):
        return 1 if port == 0 and ident in state["held"] else 0

    cbs = [ENV_CB(env), VIDEO_CB(video), AUDIO_CB(lambda l, r: None),
           AUDIO_BATCH_CB(lambda d, n: n), POLL_CB(lambda: None), INPUT_CB(inp)]
    core.retro_set_environment(cbs[0])
    core.retro_init()
    core.retro_set_video_refresh(cbs[1])
    core.retro_set_audio_sample(cbs[2])
    core.retro_set_audio_sample_batch(cbs[3])
    core.retro_set_input_poll(cbs[4])
    core.retro_set_input_state(cbs[5])
    data = open(rom, "rb").read()
    buf = C.create_string_buffer(data, len(data))
    info = GameInfo(os.path.abspath(rom).encode(), C.cast(buf, C.c_void_p), len(data), None)
    core.retro_load_game.restype = C.c_bool
    if not core.retro_load_game(C.byref(info)):
        sys.exit("core refused the ROM")
    frames = 0
    for s in steps:
        if s.startswith("dump:"):
            _, addr, n, fname = s.split(":", 3)
            addr, n = int(addr, 16), int(n)
            hit = [(st, ln, p) for st, ln, p in state["maps"] if st <= addr and addr + n <= st + ln]
            if not hit:
                sys.exit(f"{s}: not in a memory region the core published")
            st, _, p = hit[0]
            open(os.path.join(out, fname), "wb").write(C.string_at(p + addr - st, n))
            print(f"dump {addr:#x} {n} bytes @ frame {frames} -> {fname}")
            continue
        if s.startswith("mem:"):
            _, addr, n = s.split(":")
            addr, n = int(addr, 16), int(n)
            hit = [(st, ln, p) for st, ln, p in state["maps"] if st <= addr and addr + 4 * n <= st + ln]
            if not hit:
                sys.exit(f"{s}: not in a memory region the core published "
                         f"({', '.join(hex(st) for st, _, _ in state['maps'])})")
            st, _, p = hit[0]
            words = (C.c_int32 * n).from_address(p + addr - st)
            print(f"mem {s[4:]} @ frame {frames}: {' '.join(str(w) for w in words)}")
            continue
        if s.startswith("shot:"):
            name = s[5:]
            if state["frame"] is None:
                sys.exit("no frame drawn yet")
            state["frame"].save(os.path.join(out, name + ".png"))
            print(f"{name}: frame {frames}")
            continue
        n, _, keys = s.partition(":")
        state["held"] = {JOY[k] for k in keys}
        for _ in range(int(n)):
            core.retro_run()
            frames += 1
    core.retro_unload_game()
    core.retro_deinit()


if __name__ == "__main__":
    main()
