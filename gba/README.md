# GBA scenery test build

The first GBA code in this project. It is **not the game yet**: no Mario, no collision, no
objects, no sound. It puts one course's scenery on a GBA at the original size and lets you
scroll it with the D-pad, to check two things before the real port is written:

1. whether the art converter's output looks right on GBA hardware (palettes, tiles, layer
   positions, parallax);
2. whether streaming the maps and tiles keeps up while scrolling.

The next step is a playable one-course demo: Mario, with the original movement code ported to
C, on 1-1.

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

Controls: D-pad scrolls 4 pixels a frame, 12 with B held.

Scale: the original size (1 game pixel = 1 GBA pixel), so the screen shows a 240 × 160 window
of the level, about half the width the original showed. `mkcourse.py` takes a scale as an
optional last argument (e.g. `1/2`), which `build.sh` doesn't pass.

## Files

| File | What |
|---|---|
| `crt0.S` | Cartridge header placeholders and start-up: interrupts off, own stacks, IWRAM copy, bss clear |
| `gba.ld` | Memory layout; fails the build if IWRAM use passes 0x03007500 |
| `gba.h` | Registers and small helpers |
| `main.c` | Hardware reset, interrupt handler, main loop |
| `scenery.c` | Course layers: map ring buffers and the tile cache |
| `../tools/gba/mkcourse.py` | Course scenery → GBA tiles, palettes and maps ([format](../tools/gba/mkcourse.py)) |
| `../tools/gba/mkrom.py` | Joins the program and a pack of data files (tagged `SM6B` course, `SM6C` collision, `SM6S` sprites; `main.c` finds each by tag); writes and checks the header |
| `../tools/gba/mkcollide.py` | Converts a course's collision layers into 1-bit masks (`SM6C`) |
| `../tools/gba/mksprites.py` | Converts character sprites (Mario's state sprites) into 32×32 OBJ pieces with one 15-colour bank each (`SM6S`); power-up parts (FLUDD, nozzles, Wing Cap wing) are stripped, since their no-power-up frames are empty |
| `sprites.c`, `collide.c` | OBJ upload and OAM in VBlank; collision lookups against the masks (for the playable demo, not yet wired into `main.c`) |
| `../tools/gba/preview.py` | Decodes the course data back into pictures, as the GBA would draw them |
| `../tools/gba/retrorun.py` | Runs a ROM headless in a libretro core with scripted buttons and saves screenshots |
| `../tools/gba/scrolltest.py` | Runs a key script in the emulator and compares every screenshot with `preview.py` |
| `../tools/gba/mkcollide.py` | Course collision layers → 1-bit masks (for the demo; not used by this build yet) |

## How it works

- **Layers.** Mode 0, four 4bpp text backgrounds, each with a 64 × 32-tile map (512 × 256
  pixels): BG0 FrontGFX (priority 0, in front of where Mario will be), BG1 BackGFX (priority
  2), BG2 the parallax layer (priority 3; Background 1/10, MidBackground 1/5 or
  CloseBackground 1/2 of the camera, the rates in the game's `MoveAllPlats`), BG3
  FarBackground (fixed). If the background layers need more tiles in view than their slots,
  the converter drops FarBackground and its main colour becomes the backdrop.
- **Colours.** All layers share the 16 background palettes of 15 colours. The converter
  clusters tiles by colour into 16 groups, gives each group its own 15 colours, and moves each
  tile to the palette that draws it best, a few rounds. On 1-1 the mean error is 3.7 on a
  0–255 scale.
- **Maps.** A course is much bigger than a 64 × 32 map, so each map is a ring buffer: level
  tile (x, y) always goes to entry (x mod 64, y mod 32), and the hardware's own scroll wrap
  does the rest. Only the 32 × 22 tiles around the view are kept; entries that leave that
  window are cleared again.
- **Tiles.** A course has more tiles than VRAM holds (1-1: 2,394 + 1,175), but far fewer are
  in view at once (367 + 763). So each pool's VRAM slots are a cache: a tile gets a slot when
  the first map entry using it comes into the window and gives it back when the last one
  leaves (reference counts).
- **VRAM.** Pool A (BackGFX, FrontGFX): character base 0, 640 slots (0x0000–0x4FFF). Pool B
  (background layers): character base 1, 768 slots (0x5000–0xBFFF). Maps: character block 3
  (screen blocks 24, 26, 28, 30). The converter checks the most tiles in view at once against
  these slots, over camera positions every 8 pixels.
- **Timing.** Each frame the program works out the scroll, writes the map changes into copies
  in EWRAM and queues the new tiles. In VBlank, DMA3 loads the queued tiles and copies the
  changed maps, and the scroll registers are set, all together, so a slot is never refilled
  while the picture still shows its old tile.

## Tests run

Headless in mGBA 0.10.2's libretro core, from a fresh start each time. `scrolltest.py` runs a
key script and compares every screenshot pixel by pixel with `preview.py` at the same camera:

| Course | Scale | Run | Result |
|---|---|---|---|
| 1-1 | 1 | 14 legs, 2,320 frames: right, down, far left past the level's edge, back right, up, diagonals, at both speeds, so tiles are evicted and loaded again many times | identical at every step |
| 1-1 | 1/2 | (earlier version without the tile cache) right, down, up-left into negative coordinates, 3,000 frames right | identical |
| M1-1 | 1/2 | (same) fixed far background and 1/5 parallax | identical |

The picture always shows the camera of the frame before: the program reads the buttons,
prepares the maps, and shows them at the next VBlank. Start-up takes about 14 frames (zeroing
133 KB of EWRAM tables from ROM code), so test scripts wait 20 frames before pressing keys.

## Hardware checklist review

Item by item against [GBA-HARDWARE-CHECKLIST.md](../docs/port/GBA-HARDWARE-CHECKLIST.md):

| Item | Status | Where |
|---|---|---|
| 1. Header | ARM branch at 0x00; uppercase title `SM63 TEST`, game code `ZSMT`, maker `00`; 0x96, unit code 0 and complement written into the final file, which is then re-read and checked (`mkrom.py --check` does the same for any file). Logo only with `--logo-from` | `crt0.S`, `tools/gba/mkrom.py` |
| 2. Start-up state | IME off first; stacks set for IRQ (0x03007FA0), supervisor (0x03007FE0) and system (0x03007F00) modes; IWRAM copy; IWRAM and EWRAM bss cleared; then DMA0–3 and timers stopped, forced blank, BG/affine/window/mosaic/blend registers cleared, sound off, IE cleared and IF acknowledged | `crt0.S`, `hardware_reset()` in `main.c` |
| 3. Cartridge speed | WAITCNT set to the safe 0x0003 (ROM 4/2, SRAM 8, no prefetch). The fast timing is never set, so the test with fallback isn't needed yet; it must come before the fast timing does | `hardware_reset()` |
| 4. Saves | No saves, so no save marker | — |
| 5. Memory limits | Linker ASSERT at 0x03007500; this build uses 0x03000000–0x030000D8 of IWRAM and 133 KB of EWRAM | `gba.ld` |
| 6. Interrupts | Handler in IWRAM, ARM; acknowledges IF and ORs the bits into 0x03007FF8; installed before IE and IME are set; VBlankIntrWait (SWI 5) | `irq_handler()` in `main.c` |
| 7. Video and DMA | Palette written 16 bits at a time; tiles and maps by DMA3 with 32-bit units; tiles, maps and scroll changed together in VBlank; DMA0 never used | `scenery.c` |
| 8. Code generation | Program code is Thumb in ROM; the handler is ARM in IWRAM and only reached through the BIOS pointer, so no long calls are needed; every asset offset is 4-aligned and checked through aligned structs | `main.c`, `mkcourse.py` |
| 9. Emulators | Tested in mGBA from a fresh start, no savestate. Not yet: VBA-M, a real BIOS, hardware | — |
| 10. Before a release | Not a release | — |
