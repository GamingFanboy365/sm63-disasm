# GBA demo: Mario on 1-1

The GBA code of this project, at the stage of a **playable one-course demo**. Mario runs on
course 1-1 with the original movement code ported to C (`player.c`), the course's collision
masks, his full-size state sprites, and the course scenery at the original size with the
original camera.

Not there yet: enemies, coins and other objects, FLUDD, water, damage, power-ups, the HUD and
sound (`player.c` marks its stubs `STUB`). Mario's body tilt on slopes isn't drawn (the
engine computes it; the sprite isn't rotated).

The build has two modes: the demo (default), and a scenery viewer (`--view`), which packs only
the scenery and scrolls it with the D-pad; `scrolltest.py` checks the viewer pixel by pixel.

Bring your own SWF: the ROM is built from your copy of the game, and neither the ROM nor the
course data may be committed or shared. `.gitignore` excludes `*.gba`.

## Build

Needs `arm-none-eabi-gcc` (tested with 13.2.1, Debian/Ubuntu package `gcc-arm-none-eabi`),
Java for FFDec, and Python 3 with numpy and Pillow.

```bash
tools/gba/build.sh path/to/sm63.swf path/to/ffdec-cli.jar 1-1 build/gba
```

That compiles the program; converts course 1-1's scenery (`tools/gba/mkcourse.py`, about 3
minutes) and collision (`mkcollide.py`) and Mario's sprites (`mksprites.py`); and joins them
with `tools/gba/mkrom.py` into `build/gba/1-1.gba`. Converted files are reused if they are
already in the output folder. The boot logo isn't stored in this
repository; for a real GBA, or an emulator running a real BIOS, add
`--logo-from <a cartridge dump you own>`. mGBA without a BIOS file starts the ROM without it.

Controls (the original's keys in brackets):

| GBA | Does | Original |
|---|---|---|
| D-pad Left / Right | walk, run | arrow keys |
| A or D-pad Up | jump (double and triple jump, backflip, …) | Up / A / S / D |
| D-pad Down | crouch, ground pound, dive branch | Down |
| B | the original's Z key (dive) | Z |
| R | spin | X |
| Select held at power-on | use the safe cartridge timing (for flash carts that misbehave; see below) | — |

Viewer build (`--view`): the D-pad scrolls 4 pixels a frame, 12 with B held.

Scale: the original size (1 game pixel = 1 GBA pixel), so the screen shows a 240 × 160 window
of the level, about half the width the original showed. `mkcourse.py` takes a scale as an
optional last argument (e.g. `1/2`), which `build.sh` doesn't pass.

Camera: horizontally the original's camera, with Mario's offset from the centre scaled to the
narrower screen. Vertically a Super Mario World-style view (owner's choice): it holds still
while Mario is in the air, so basic jumps keep the ground in sight, and eases to put his feet
at row 116 when he stands on higher or lower ground; it moves early only if he rises past row
50 or falls past row 136, and never leaves the area the original's camera shows. See
`vertical_view()` in `demo.c`.

Speed: the engine runs one tick every second VBlank, 29.9 ticks a second against the
original's 32 (6.5% slow). This is a stopgap until the timing decision in
[the port spec, section 9.1](../docs/port/README.md).

## Files

| File | What |
|---|---|
| `crt0.S` | Cartridge header placeholders and start-up: interrupts off, own stacks, IWRAM copy, bss clear |
| `gba.ld` | Memory layout; fails the build if IWRAM use passes 0x03007500 |
| `gba.h` | Registers and small helpers |
| `main.c` | Hardware reset, cartridge timing test, interrupt handler, data pack lookup, viewer loop |
| `demo.c` | The demo: keys, engine tick, 1-1's camera triggers, camera, drawing, debug block |
| `player.c`, `player.h` | Mario's engine (`UnpausedCharEngine`, `CharCode`, `CharRotationCode` and the state sprites' scripts) in C, with the original's double arithmetic; checked against the Flash reference runs with `../tools/gba/host/` |
| `scenery.c` | Course layers: map ring buffers and the tile cache |
| `sprites.c` | Mario's sprite: the frame's tiles and OAM, written in VBlank |
| `collide.c` | Collision lookups against the 1-bit masks |
| `profile.c` | Sampling profiler for `GBA_CFLAGS=-DPROFILE` builds |
| `../tools/gba/mkcourse.py` | Course scenery → GBA tiles, palettes and maps ([format](../tools/gba/mkcourse.py)) |
| `../tools/gba/mkrom.py` | Joins the program and a pack of data files (tagged `SM6B` course, `SM6C` collision, `SM6S` sprites; `main.c` finds each by tag); writes and checks the header |
| `../tools/gba/mkcollide.py` | Converts a course's collision layers into 1-bit masks (`SM6C`) |
| `../tools/gba/mksprites.py` | Converts character sprites (Mario's state sprites) into 32×32 OBJ pieces with one 15-colour bank each (`SM6S`); power-up parts (FLUDD, nozzles, Wing Cap wing) are stripped, since their no-power-up frames are empty. With `--in 1732` the origins move to the `Char` point, using where `charClip` places each state sprite |
| `../tools/gba/preview.py` | Decodes the course data back into pictures, as the GBA would draw them |
| `../tools/gba/retrorun.py` | Runs a ROM headless in a libretro core with scripted buttons; saves screenshots, prints or dumps memory |
| `../tools/gba/profile.py` | Summarises a profiler dump by function |
| `../tools/gba/host/` | Host build of `player.c` that replays a reference spec and writes a log `compare.py` can diff against the Flash and Ruffle logs |
| `../tools/gba/scrolltest.py` | Runs a key script in the emulator and compares every screenshot with `preview.py` |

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

- **Engine tick.** Keys are read, the engine runs (`player_pre`, the camera triggers,
  `player_engine`), and the camera and Mario's sprite are worked out; the result is shown at
  the VBlank two frames after the last one, maps, tiles, scroll and OAM together.
- **Speed.** The engine does all its arithmetic in doubles, like the original, and the GBA
  has no floating-point hardware. libgcc's float and division routines are linked into IWRAM
  (`gba.ld`), and the hit test has a fast path for the normal zoom (100%) that skips a
  multiply and a divide each way; the host harness's output is byte-identical with and without
  it. Measured in mGBA with the timer cycle counter (debug block in `demo.c`): walking costs
  about 310,000 cycles for the engine and 35,000 for the drawing, 61% of the two frames
  (561,792 cycles) a tick has. The sampling profiler (`GBA_CFLAGS=-DPROFILE`,
  `tools/gba/profile.py`) put about two thirds of the engine's time in soft-float.

## Tests run

Headless in mGBA 0.10.2's libretro core, from a fresh start each time. `scrolltest.py` runs a
key script and compares every screenshot pixel by pixel with `preview.py` at the same camera:

| Course | Scale | Run | Result |
|---|---|---|---|
| 1-1 | 1 | 14 legs, 2,320 frames: right, down, far left past the level's edge, back right, up, diagonals, at both speeds, so tiles are evicted and loaded again many times | identical at every step |
| 1-1 | 1/2 | (earlier version without the tile cache) right, down, up-left into negative coordinates, 3,000 frames right | identical |
| M1-1 | 1/2 | (same) fixed far background and 1/5 parallax | identical |
| 1-1 viewer | 1 | 5 legs after the demo was added (data pack, shared code) | identical |

The demo was run in the same core with scripted keys (walk, jump, land, run into the cliff
wall, turn, dive), with screenshots checked by eye and the engine state read from the debug
block: 75 ticks in 150 frames of walking, none late. The engine itself is checked on the host
against the Flash reference run (`../tools/gba/host/`): jump, air, attack and combo state match
the Flash log on every tick until Mario meets 1-1's enemies (t = 111), which the port doesn't
have yet.

The picture always shows the camera of the frame before: the program reads the buttons,
prepares the maps, and shows them at the next VBlank. Start-up takes about 14 frames (zeroing
133 KB of EWRAM tables from ROM code), so test scripts wait 20 frames before pressing keys.

## Hardware checklist review

Item by item against [GBA-HARDWARE-CHECKLIST.md](../docs/port/GBA-HARDWARE-CHECKLIST.md):

| Item | Status | Where |
|---|---|---|
| 1. Header | ARM branch at 0x00; uppercase title `SM63 TEST`, game code `ZSMT`, maker `00`; 0x96, unit code 0 and complement written into the final file, which is then re-read and checked (`mkrom.py --check` does the same for any file). Logo only with `--logo-from` | `crt0.S`, `tools/gba/mkrom.py` |
| 2. Start-up state | IME off first; stacks set for IRQ (0x03007FA0), supervisor (0x03007FE0) and system (0x03007F00) modes; IWRAM copy; IWRAM and EWRAM bss cleared; then DMA0–3 and timers stopped, forced blank, BG/affine/window/mosaic/blend registers cleared, sound off, IE cleared and IF acknowledged | `crt0.S`, `hardware_reset()` in `main.c` |
| 3. Cartridge speed | Starts at the safe 0x0003. `cart_timing()` runs from IWRAM: it checksums the program at the safe timing, switches to 0x4317 (ROM 3/1, prefetch, SRAM 8) and checksums four more times, falling back to 0x0003 on any difference. Select held at power-on keeps the safe timing (checked in mGBA: 3 with Select, 0x4317 without). `-DCART_TIMING_TEST_FAIL` acts as a failing cart; that build still plays (2 of 74 walking ticks late) | `cart_timing()` in `main.c` |
| 4. Saves | No saves, so no save marker | — |
| 5. Memory limits | Linker ASSERT at 0x03007500; the demo uses 0x03000000–0x03000F00 of IWRAM (libgcc's routines included) and 134 KB of EWRAM | `gba.ld` |
| 6. Interrupts | Handler in IWRAM, ARM; acknowledges IF and ORs the bits into 0x03007FF8, counts VBlanks; installed before IE and IME are set; VBlankIntrWait (SWI 5). The profiler's timer interrupt exists only in `-DPROFILE` builds | `irq_handler()` in `main.c` |
| 7. Video and DMA | Palettes written 16 bits at a time; tiles and maps by DMA3 with 32-bit units; tiles, maps, scroll, sprite tiles and OAM changed together in VBlank; DMA0 never used | `scenery.c`, `sprites.c` |
| 8. Code generation | Program code is Thumb in ROM; the handler, the timing test and libgcc's routines are ARM in IWRAM. Calls from ROM to libgcc go through the long-branch veneers the linker adds (`____aeabi_*_from_thumb`). Every asset offset is 4-aligned and read through aligned structs | `main.c`, `gba.ld`, `mkcourse.py`, `mkcollide.py`, `mksprites.py` |
| 9. Emulators | Tested in mGBA from a fresh start, no savestate. Not yet: VBA-M, a real BIOS, hardware | — |
| 10. Before a release | Not a release | — |
