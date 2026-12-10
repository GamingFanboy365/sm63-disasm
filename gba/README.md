# GBA scenery test build

The first GBA code in this project. It is **not the game**: no Mario, no collision, no objects,
no sound. It puts one course's scenery on a GBA at scale 1/2 and lets you scroll it with the
D-pad, to check two things before the real port is written:

1. whether the art converter's output looks right on GBA hardware (palettes, tiles, layer
   positions, parallax);
2. whether streaming the background maps through small ring buffers keeps up while scrolling.

Bring your own SWF: the ROM is built from your copy of the game, and neither the ROM nor the
course data may be committed or shared. `.gitignore` excludes `*.gba`.

## Build

Needs `arm-none-eabi-gcc` (tested with 13.2.1, Debian/Ubuntu package `gcc-arm-none-eabi`),
Java for FFDec, and Python 3 with numpy and Pillow.

```bash
tools/gba/build.sh path/to/sm63.swf path/to/ffdec-cli.jar 1-1 build/gba
```

That compiles the program, converts course 1-1 with `tools/gba/mkcourse.py`, and joins them
with `tools/gba/mkrom.py` into `build/gba/1-1.gba`. The boot logo isn't stored in this
repository; for a real GBA, or an emulator running a real BIOS, add
`--logo-from <a cartridge dump you own>`. mGBA without a BIOS file starts the ROM without it.

Controls: D-pad scrolls 4 game pixels a frame (2 GBA pixels), 12 with B held.

## Files

| File | What |
|---|---|
| `crt0.S` | Cartridge header placeholders and start-up: interrupts off, own stacks, IWRAM copy, bss clear |
| `gba.ld` | Memory layout; fails the build if IWRAM use passes 0x03007500 |
| `main.c` | Hardware reset, interrupt handler, loading, ring-buffer map streaming, scrolling |
| `../tools/gba/mkcourse.py` | Course scenery → GBA tiles, palettes and maps ([format](../tools/gba/mkcourse.py)) |
| `../tools/gba/mkrom.py` | Joins program and course data; writes and checks the header |
| `../tools/gba/preview.py` | Decodes the course data back into pictures, as the GBA would draw them |
| `../tools/gba/retrorun.py` | Runs a ROM headless in a libretro core with scripted buttons and saves screenshots |

## How it works

- **Video memory.** Mode 0, four 4bpp text backgrounds, each 64 × 32 tiles (512 × 256 pixels).
  BackGFX and FrontGFX share tile pool A (character blocks 0–1, up to 1024 tiles); the two
  background layers share pool B (character block 2, up to 512 tiles); the four maps fill
  character block 3 (screen blocks 24, 26, 28, 30).
- **Layers.** BG0 FrontGFX (priority 0, in front of where Mario will be), BG1 BackGFX
  (priority 2), BG2 the parallax layer (priority 3; Background 1/10, MidBackground 1/5 or
  CloseBackground 1/2 of the camera, the rates in the game's `MoveAllPlats`), BG3
  FarBackground (fixed). When pool B is too small for both, the converter drops FarBackground
  and its most common colour becomes the backdrop.
- **Streaming.** A course is much bigger than a 64 × 32 map, so each map is a ring buffer:
  level tile (x, y) always goes to entry (x mod 64, y mod 32), and the hardware's own scroll
  wrap does the rest. Each frame the program works out which 32 × 22 tiles are visible and
  writes only the columns and rows that came into view into a copy in EWRAM; in VBlank, DMA3
  copies changed maps (4 KB each) to VRAM and the scroll registers are set.
- **Tiles are not streamed yet.** All of a course's tiles are loaded at the start, so a course
  only fits if its pools do (below).

## Tests run

Headless in mGBA 0.10.2's libretro core (`tools/gba/retrorun.py`), from a fresh start each
time, compared pixel by pixel with `preview.py` at the same camera position:

| Course | Run | Result |
|---|---|---|
| 1-1 | start; 500 px right; 1,100 px right; 240 px down | identical |
| 1-1 | 1,200 px up-left (negative coordinates); 2,400 px down-right; then 3,000 frames right (12,000 px) | identical |
| M1-1 (fixed far background and 1/5 parallax) | start; 1,200 px right; 240 px down-left | identical |

The picture always shows the camera of the frame before: the program reads the buttons,
prepares the maps, and shows them at the next VBlank. The 3,000-frame run ending exactly where
expected also shows that no frame overran (a late frame would lose a step and shift the
picture).

Course fit (whole course loaded at once, no tile streaming): see
[docs/port/art.md](../docs/port/art.md#test-build).

## Hardware checklist review

Item by item against [GBA-HARDWARE-CHECKLIST.md](../docs/port/GBA-HARDWARE-CHECKLIST.md):

| Item | Status | Where |
|---|---|---|
| 1. Header | ARM branch at 0x00; uppercase title `SM63 TEST`, game code `ZSMT`, maker `00`; 0x96, unit code 0 and complement written into the final file, which is then re-read and checked (`mkrom.py --check` does the same for any file). Logo only with `--logo-from` | `crt0.S`, `tools/gba/mkrom.py` |
| 2. Start-up state | IME off first; stacks set for IRQ (0x03007FA0), supervisor (0x03007FE0) and system (0x03007F00) modes; IWRAM copy; IWRAM and EWRAM bss cleared; then DMA0–3 and timers stopped, forced blank, BG/affine/window/mosaic/blend registers cleared, sound off, IE cleared and IF acknowledged | `crt0.S`, `hardware_reset()` in `main.c` |
| 3. Cartridge speed | WAITCNT set to the safe 0x0003 (ROM 4/2, SRAM 8, no prefetch). The fast timing is never set, so the test with fallback isn't needed yet; it must come before the fast timing does | `hardware_reset()` |
| 4. Saves | No saves, so no save marker | — |
| 5. Memory limits | Linker ASSERT at 0x03007500; this build uses 0x03000000–0x030000A4 | `gba.ld` |
| 6. Interrupts | Handler in IWRAM, ARM; acknowledges IF and ORs the bits into 0x03007FF8; installed before IE and IME are set; VBlankIntrWait (SWI 5) | `irq_handler()` in `main.c` |
| 7. Video and DMA | Palette written 16 bits at a time; tiles and maps by DMA3 with 32-bit units; maps and scroll changed in VBlank; DMA0 never used | `main.c` |
| 8. Code generation | Program code is Thumb in ROM; the handler is ARM in IWRAM and only reached through the BIOS pointer, so no long calls are needed; every asset offset is 4-aligned and checked through aligned structs | `main.c`, `mkcourse.py` |
| 9. Emulators | Tested in mGBA from a fresh start, no savestate. Not yet: VBA-M, a real BIOS, hardware | — |
| 10. Before a release | Not a release | — |
