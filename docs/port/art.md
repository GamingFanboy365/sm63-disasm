# GBA port: art and screen layers (prototype measurements)

These are measurements of how SM63's course art would fit the GBA's tile hardware, made with
[`tools/gba/artprobe.py`](../../tools/gba/artprobe.py) on your own SWF. No art is committed, only
counts. This is a prototype: it renders with FFDec, whose output is close to but not the same
as Flash Player's, and it doesn't build palettes yet.

## Method

For each course:

1. In a scratch copy of the SWF, remove the scripted objects from the two art layers
   (`<course>BackGFX` and `<course>FrontGFX`):
   - every sprite listed in [`data/level_objects.csv`](../../data);
   - every sprite with a script anywhere inside it (coins, signs, boxes);
   - every placement with clip actions.

   Those become hardware sprites on the GBA. What is left is static scenery: shapes, bitmaps
   and animations without scripts.
2. Render frame 1 of each layer with FFDec at two scales: 1× (full size) and 8/15. At 8/15 the
   450 × 300 stage fits the 240 × 160 screen exactly, since both are 3:2.
3. Cut the image into 8 × 8 tiles in GBA colour (15-bit BGR555; alpha below 128 counts as
   transparent) and count:
   - non-empty tiles;
   - unique tiles, also allowing horizontal and vertical flips, which map entries do for free;
   - the most unique tiles inside one 240 × 160 screen plus one tile of scroll margin, over every
     camera position: what a streaming engine has to hold at once;
   - colours.

## Hardware limits used

| Limit | Value |
|---|---|
| Tile size | 32 bytes at 4 bits per pixel, 64 bytes at 8 |
| Background tile memory | 4 character blocks of 16 KB = 64 KB (2048 tiles at 4bpp, 1024 at 8bpp), shared with the maps |
| Tiles one background can use | 1024 (10-bit tile index in each map entry) |
| Map entry | tile index, H flip, V flip, palette bank (4bpp) |
| Palettes | 4bpp: 16 banks of 16 colours (colour 0 is transparent); 8bpp: one 256-colour palette |
| Regular background map | built from 32 × 32-tile screenblocks |
| Background layers | 4 in mode 0 (all regular); mode 1 has 2 regular + 1 affine (scale/rotate, 8bpp only) |
| Sprites | 128 at once in tile modes, 8 × 8 up to 64 × 64 |
| Cartridge ROM | up to 32 MB |

Sources: [docs.rs `gba` crate – video](https://docs.rs/crate/gba/latest/source/src/video/mod.rs),
[docs.rs – CHARBLOCK1_4BPP](https://docs.rs/gba/0.7.4/gba/mmio/constant.CHARBLOCK1_4BPP.html),
[BlocksDS – backgrounds](https://blocksds.skylyrac.net/tutorial/basic/backgrounds),
[gbadev – OAM (sprites)](https://gbadev-org.github.io/gbadoc/sprites.html),
[gbadev – graphics overview](https://gbadev-org.github.io/gbadoc/graphics.html),
[Wikipedia – Game Boy Game Pak](https://en.wikipedia.org/wiki/Game_Boy_Game_Pak).

## Course 1-1 in detail

Removing objects took out 63 placements from BackGFX and 5 from FrontGFX.

| Layer | Scale | Size (px) | Map (tiles) | Non-empty | Unique (with flips) | Peak on one screen | Colours |
|---|---|---|---|---|---|---|---|
| BackGFX | 1 | 2194 × 374 | 275 × 47 | 3645 | 1160 | 288 | 616 |
| FrontGFX | 1 | 2577 × 674 | 323 × 85 | 8349 | 1280 | 223 | 392 |
| BackGFX | 8/15 | 1170 × 200 | 147 × 25 | 1091 | 817 | 440 | 471 |
| FrontGFX | 8/15 | 1375 × 360 | 172 × 45 | 2530 | 1020 | 349 | 266 |

What the 1-1 numbers mean:

- **The whole course doesn't fit in tile memory at once.** At 1×, the two layers need 2440
  unique tiles and the limit is 2048. Each layer alone is also over the 1024-tile limit for one
  background. So the port needs **tile streaming**: load the tiles near the camera as it scrolls.
  That is a normal GBA technique.
- **One screen fits easily.** At most 288 + 223 tiles at 1× and 440 + 349 at 8/15 are visible
  at once. At 4bpp that is under 25 KB, leaving room for maps and a scroll margin.
- **Colours are not the problem.** 600-odd colours per layer come mostly from anti-aliased edges.
  Median-cut reduction of both layers together (no dithering, 8/15 scale) gives:

  | Shared palette | Mean error per channel (0–255) | Tiles over 15 colours |
  |---|---|---|
  | 240 colours | 0.06 | 60 of 3629 |
  | 128 colours | 0.19 | 50 of 3629 |
  | 64 colours | 0.47 | 4 of 3629 |

  So 4bpp with a few shared palettes is realistic. The few busy tiles need their colours reduced
  per tile, or 8bpp for that layer.

## All courses

All 130 courses at three scales: 1×, 8/15 (the 450 × 300 view fitted exactly to 240 × 160) and
1/2 (480 × 320 game pixels on screen, 7% more than the original shows). Per-course numbers are in
[art-courses.md](art-courses.md).

| Scale | Unique tiles (median / max) | Courses that fit 2048 tiles whole | Peak on one screen (median / max) | Courses within 1024 per screen |
|---|---|---|---|---|
| 1× | 1714 / 15 438 (9-04) | 73 | 324 / 1030 (M2-1) | 129 |
| 8/15 | 2260 / 10 735 (3-8) | 62 | 651 / 1302 (4-10) | 117 |
| 1/2 | 701 / 6659 (9-04) | 116 | 224 / 795 (9-04) | 130 |

What the sweep shows:

- **1/2 needs the fewest tiles in 125 of 130 courses.** The other five are split between 1×
  (two courses) and 8/15 (three). 1/2 is worse than 1× in only one: `Level1`, the unused
  fly-over course.
- **8/15 is worse than 1×** even though it shrinks the art. Repeating textures (bitmap fills
  tiled at 16, 32 or 64 px) stop landing on the 8-pixel grid, so tiles that repeated at 1× become
  all different.
- **At 1/2,** a 32 px texture becomes 16 px and still lines up with the grid.

That makes 1/2 the best scale on paper. It is not yet a decision:

- The counts measure memory, not how the game looks or plays.
- At 1/2, Mario is about 16 px tall on a 160-px screen (his standing and walking frames are
  30–38 px tall at 1×).
- The view is slightly larger than the original's, so the camera shows a little more of each
  level.
- The renders are FFDec's, not Flash Player's.

A test build is needed to judge readability ([README §9](README.md#9-open-design-decisions), decision 2).

## Mario and Luigi

[`tools/gba/spriteprobe.py`](../../tools/gba/spriteprobe.py) renders every frame of every child
sprite of the player's animation clip (1732 `Mario`, 2085 for Luigi). That covers 85 and 54 child
sprites, including the door, pipe and painting animations. It crops each frame to its opaque
pixels and cuts it into 8 × 8 tiles.

| Character | Scale | Frames | Largest frame (px) | Frames over 64 px | Tiles per frame (median / max) | Unique tiles (with flips) | At 4bpp | Colours (15-bit) |
|---|---|---|---|---|---|---|---|---|
| Mario | 1 | 3143 | 604 × 63 | 279 | 20 / 608 | 17 132 | 535 KB | 7131 |
| Mario | 8/15 | 3143 | 322 × 34 | 44 | 6 / 205 | 7566 | 236 KB | 4642 |
| Luigi | 1 | 2185 | 604 × 63 | 278 | 18 / 608 | 15 377 | 480 KB | 8805 |
| Luigi | 8/15 | 2185 | 322 × 34 | 44 | 6 / 205 | 6679 | 208 KB | 6051 |

What these numbers mean:

- **Ordinary frames are small.** About 20 tiles at 1× and 6 at 8/15, so one 64 × 64 sprite
  (or a 32 × 32 one at 8/15) holds a frame.
- **The frames over 64 px are special animations,** which can be built from several sprites:
  - the Bowser swing (1637), whose frames include Bowser;
  - the item, key and door-unlock poses (1647, 1648, 1657);
  - talking (1528);
  - leaving a painting (1707);
  - the unused new-star pose (1157);
  - unnamed sprite 1614.
- **The art is large but only needs ROM.** Only the frame on screen has to be in video memory,
  copied each time it changes. A 4bpp copy of every Mario frame at 1× is about half a megabyte,
  small next to a 32 MB cartridge.
- **Colours need reducing** (thousands of 15-bit colours from shading and anti-aliasing) to a
  few 16-colour sprite palettes.

## Screen layers

`StartChar` builds up to six art layers per course, plus the HUD
([input-flow-audio.md §3.1](../engine/input-flow-audio.md#31-layer-data-model)):

| Layer | Scroll speed |
|---|---|
| `FarBackground` (sky) | fixed |
| `Background` | 1/10 |
| `MidBackground` | 1/5 |
| `CloseBackground` | 1/2 |
| `BackGFX` | 1 (Mario and objects draw over it) |
| `FrontGFX` | 1 (drawn over Mario) |

The course tables (`frame_3/DoAction_2.as`) assign background symbols for 113 courses. Counting
the four background layers each one uses:

| Background layers | Courses |
|---|---|
| 1 | 27 |
| 2 | 61 |
| 3 | 22 |
| 4 | 3 |

The GBA has four background layers. One layout that fits most courses:

- BackGFX and FrontGFX on two regular backgrounds;
- two parallax layers on the other two;
- the HUD as sprites.

That covers the 88 courses with one or two background layers. The other 25 need two layers
merged into one, or a raster effect (changing scroll per scanline), which suits horizontal sky
bands.

## Camera zoom

The original lets the player zoom from 50% to 200% (`-`/`+` keys, `CameraZoom`; some rooms limit
it), and some entrances animate the zoom
([input-flow-audio.md](../engine/input-flow-audio.md)). Regular GBA backgrounds can't scale. Only
affine backgrounds can (8bpp only, two at most, in modes 1 and 2). The simplest choice is a
fixed scale per build (1× or 8/15) with zoom removed. Keeping zoom would cost the 4bpp tile
savings and most of the layer budget.

## Test build

The first GBA program, [`gba/`](../../gba/README.md), shows one course's scenery at scale 1/2
with real palettes, scrolled with the D-pad. [`tools/gba/mkcourse.py`](../../tools/gba/mkcourse.py)
converts a course:

- colours reduced to 128, then packed into the 16 background palettes of 15 colours, each
  tile in the bank that already holds most of its colours;
- tiles de-duplicated with flips into two pools: BackGFX and FrontGFX share 1024 tiles, the
  parallax and far layers share 512;
- if the second pool overflows, FarBackground is dropped and its main colour becomes the
  backdrop.

Results so far, all tiles loaded at once (no tile streaming yet):

| Course | Pool A (≤1024) | Pool B (≤512) | Fits |
|---|---|---|---|
| 1-1 | 903 | 251 (FarBackground dropped) | yes |
| M1-1 | 901 | 346 (all four layers) | yes |
| 2-1 | 1567 | — | no |
| 5-1 | — | 1392 after dropping FarBackground | no |
| 9-04 | 2243 | — | no |
| C-1 | 2077 | — | no |

Colour reduction merges near-identical tiles, so these counts are below the art probe's (9-04:
2,243 against 6,659 unique tiles at 1/2). 1-1 moves 175,757 pixels to a nearby colour, and
some smooth gradients show visible seams where neighbouring tiles landed in different palette
banks; a better bank packer should reduce that.

In mGBA the program's screen matches the converter's own preview pixel for pixel after long
scrolls in every direction ([gba/README.md](../../gba/README.md#tests-run)).

## Next

- Tile streaming, for the courses whose tiles don't all fit at once.
- Better palette-bank packing, to remove gradient seams.
- Run the same measurement on the enemies' animation frames, and on Mario's at 1/2.
- Compare FFDec's renders with Flash Player screenshots for colour and edge accuracy.
