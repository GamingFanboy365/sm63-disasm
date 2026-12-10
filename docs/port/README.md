# GBA port spec (draft)

This is the hub for a Game Boy Advance rewrite of SM63. It says what the port has to reproduce,
where the exact rules are written down, which numbers were measured in the original player, and
which decisions are still open. The detailed rules stay in the engine notes
([`docs/engine/`](../engine)); this page links to them instead of copying them.

## 1. Ground rules

- **Bring your own SWF.** The port's build reads the player's own copy of the game (SHA-256
  `b1ddb2f7…c917a`, checked by [`tools/export.sh`](../../tools/export.sh)). No art, sound, text or level
  data from the game goes into a repository. Code is a clean rewrite in C (or C + assembly) that
  follows these notes; nothing is translated mechanically from the SWF's bytecode at build time.
- **The reference is Adobe Flash Player.** When a rule is uncertain, measure it in Flash Player 32
  ([`tools/research/flashplayer/`](../../tools/research/flashplayer)). Ruffle has matched it in every test so far except one
  ([`gotoAndStop(" 3")`](../../tools/research/ingame-probe/README.md#goto-string-gotoandstop-with-a-numeric-string)), so Ruffle results are good evidence too. Reading the code
  alone has been wrong several times in this project; the notes mark what was measured.
- **Faithful first.** Reproduce the original's behaviour, bugs included (§8), then offer fixes as
  options.

## 2. Target hardware

| | GBA | SM63 |
|---|---|---|
| CPU | ARM7TDMI, 16.78 MHz, no floating-point unit | AS2 numbers are IEEE doubles |
| Screen | 240 × 160 (3:2) | stage 450 × 300 (3:2; SWF header 9000 × 6000 twips) |
| Refresh / logic rate | about 59.73 Hz (280 896 cycles per frame) | 32 frames per second |
| Video memory | 96 KB | — |

Sources: [Wikipedia – Game Boy Advance](https://en.wikipedia.org/wiki/Game_Boy_Advance),
[gbadev – graphics overview](https://gbadev-org.github.io/gbadoc/graphics.html),
[stdgba – fixed point](https://felixjones.github.io/stdgba/concepts/fixed-point.html).

## 3. The frame

One SM63 frame (1/32 s), in the order the original runs it:

1. **Clip handlers, newest clip first.** Every `onEnterFrame` on every clip runs, the most
   recently created first and `_root` last. For the player this means: state child sprite
   (`charClip.frame`, e.g. Run's +1.8 push) → `Char` (FLUDD sound) → engine. Measured in Ruffle
   and Flash Player: [player.md §2.3](../engine/player.md#23-handler-order-across-clips-measured).
2. **The engine** (`_root.onEnterFrame` → `CharCode()`): `UnpausedCharEngine()` steps A–Y, then the
   camera ([player.md §2](../engine/player.md#2-per-frame-update-order)). Step R moves the player in
   sub-steps with point collision tests ([player.md §5](../engine/player.md#5-collision)).
3. **Camera.** The camera does not move a view; it moves **every course layer and the player
   together** (`MoveAllPlats`, `src/as/frame_2/DoAction_2.as:63-101`), with each shift rounded to 0.1 px
   and ignored if under 0.1. Background layers scroll at 1/10, 1/5 and 1/2. A port should keep world
   coordinates fixed and move a camera instead, but then has to reproduce the 0.1 px rounding of
   the camera itself where it shows (e.g. where object code compares positions with the screen).
4. **New objects.** A clip placed on a timeline runs: parent's frame script → its own
   `onClipEvent(load)` (the per-placement parameters) → its own frame 1 script. Measured in both
   players ([enemies-objects.md](../engine/enemies-objects.md), [avm1-order](../../tools/research/avm1-order/README.md)).

Enemy AI only runs while the enemy is inside a box around the camera: ±600 px for Goombas,
Bob-ombs, Koopas, Bullies, Cheep Cheeps, Thwomps and Flame Towers, ±1000 px for Shy Guys, Penguins,
Skeleton Goonies and 1-ups, 500 × 600 for the Big Bully. Outside it they freeze
([enemies-objects.md §1.3](../engine/enemies-objects.md#13-activation-and-terrain)). A smaller GBA view must keep these distances
in game pixels, not screen pixels.

## 4. Numbers

These matter for matching the original exactly:

- **Positions are stored in twips.** Every write to `_x`/`_y` is truncated toward zero to a
  multiple of 0.05 px (1/20). Same in Flash Player and Ruffle
  ([avm1-order/twips](../../tools/research/avm1-order/README.md#position-precision-twips)). The player's position is written once per
  collision sub-step, so the truncation happens up to `repeats` times per frame.
- **Speeds are doubles** (`xspeed`, `yspeed`, counters) and keep full precision.
- **AS2 conversions** the code relies on: `""` converts to `NaN`, so `x == ""` is false for booleans
  and numbers; `undefined++` is `NaN`, which silently disables counters that were never set; a
  numeric string with no matching label is a frame number. Details in
  [player.md §10](../engine/player.md#10-open-questions) and [NOTES.md](../NOTES.md).
- **Recommendation:** use soft-float doubles for gameplay state at first and a `twip()` helper for
  every position write, so the port can be diffed against reference logs (§7) frame by frame.
  Fixed point (e.g. 24.8 or 16.16) can replace it later, once the logs show where the differences
  are acceptable. The GBA has no FPU, so doubles cost CPU; profile before deciding.

## 5. Physics reference (measured)

From the `physics-lab` probe on a flat floor; Flash Player 32 and Ruffle agree within 0.3 px
([results](../../tools/research/ingame-probe/physics-lab/results.txt), [player.md §4.1](../engine/player.md#41-derived-numbers-computed-from-the-code-g--1)). Heights are above the take-off
point; "held / tapped" is Up held through the air or pressed briefly.

| Move | Mario | Luigi |
|---|---|---|
| Walk top speed | 7.2 px/f, 99 % after 30 f | same |
| Run top speed (double-tap) | 9.95 px/f | same |
| Single jump | v0 −10; 60.6 / 54.9 px; 26 / 23 f | v0 −11; 72.6 / 65.8 px; 29 / 26 f |
| Double jump | v0 −12.5; 93.7 / 85.8 px | v0 −13.5; 108.3 / 99.3 px |
| Triple jump | v0 −15; 120 px either way; 36 f | v0 −16 + sprite lift; 159 px either way; 44 f |
| Backflip | v0 −12; 78 px; 28 f | v0 −13; 91 px; 31 f |
| Dive roll-out | v0 −6.67; 26 px | v0 −7.33; 31 px |

Rules behind these that are easy to get wrong:

- Held Up (`yspeed −= 0.1`) only applies with `attack == false`, so never in flips.
- A jump chains into the next combo step only if Up is pressed again after landing; holding Up
  through the landing breaks the chain ([player.md §10](../engine/player.md#10-open-questions)).
- The triple jump needs `|xspeed| > 3`.
- Luigi's triple jump gets an extra lift from his animation sprite (1797), once per frame:
  0.2 px/f for two frames, then 0.2/count with count rising by 0.1 ([luigi.md §4.1](../engine/luigi.md#41-triple-jump-frontflip-1797-vs-1118-and-backflip-1792-vs-1113)). The port must
  put this lift in Luigi's logic; it isn't in the engine.
- Luigi's other differences (hitbox, voices, state lengths) are in [luigi.md](../engine/luigi.md).

Tuning constants (`src/as/frame_3/DoAction_2.as:403-426`): `gravity` 1, `walkspeed` 1.2, `tapwalkspeed`
0.6, `Mariojumpspeed` 10, `Luigijumpspeed` 11, `airwalkspeed` 5, `airtapspeed` 2.5, `Divespeed` 35,
`IceAccel` 5, `PuddleAccel` 2.2, `Hoverspeed` 0.92, `RocketBlast` 25, `turbospeed` 75, `risespeed`
0.1, `waterBounce1` 13, `waterBounce2` 0.5, `WaterDrownSpeed` 80, `WaterHealSpeed` 8,
`respawnblink` 90, `CharLives` 4, `CharHP` 8.

## 6. Collision and course data

- **Collision is point-in-shape.** Every test is `MovieClip.hitTest(x, y, true)` against a whole
  layer's vector shapes: `Platforms` (solid; child `invisground` passable with the Vanish Cap),
  `BPlatforms` (one-way platforms' own logic), `Water`, `Lava`, `Ice`, `Puddle`, `Edge` (pit
  trigger), `CamEdge` (camera bounds), `Enemyhurt` (explosion and shell hit boxes)
  ([player.md §5](../engine/player.md#5-collision), [input-flow-audio.md §8](../engine/input-flow-audio.md#8-open-questions)).
- **Flash tests the drawn image, not the exact shape.** Measured in Flash Player 32
  ([`hittest-edge`](../../tools/research/ingame-probe/README.md#hittest-edge-how-flash-player-tests-shapes)):
  - `hitTest(x, y, true)` answers from the shape as it was last **drawn on screen**, at screen
    resolution. At the native 450 × 300 size the edge moves in whole-pixel steps; at 2× size in
    half-pixel steps. The quality setting (`_quality`) shifts where the step falls by up to 1 px.
  - Moving a layer does not change hit tests until the next frame is drawn: a test in the same
    script still sees the old position.
  - So the original's collision depended on the player's window size. Mario even rests at a
    different height (192.65 at 450 × 300, 193.75 at 900 × 600). Ruffle tests the exact vector
    shape (193.75 at any size), so it matches no real Flash window exactly.
  - In a scripted 1-1 run at native size, Flash and Ruffle split after about 111–114 frames,
    where Mario runs into 1-1's Goombas and Bob-ombs and his contact with them differs
    ([`refruns`](../../tools/research/refruns/README.md); an earlier version of this note
    blamed a small ledge, but the floor is flat there).
- **For the port** this is good news: the original's collision really is a 1-pixel mask, which is
  what a GBA can test quickly (1-bit masks per layer, or tiles with per-tile masks). Rasterise the
  shapes at native 450 × 300 scale, the way Flash draws them at `MEDIUM` quality (the quality the
  game sets), and test against the layer positions of the previous drawn frame. Check slopes and
  ledges against the Flash reference runs.
- **Objects** come from the course manifests ([`docs/levels/`](../levels), [`data/level_objects.csv`](../../data)):
  type, position, per-placement parameters and dialogue for all 5 271 scripted placements.
- **Art and sound**: [`data/sprite_assets.csv`](../../data), [`data/bitmap_users.csv`](../../data), [`data/sounds.csv`](../../data),
  [`data/shapes.csv`](../../data), [`data/fonts.csv`](../../data), [`data/texts.csv`](../../data). 4 294 of the 6 403
  shapes are bitmap fills, so most of the art converts as bitmaps, not vector drawing.

## 7. Verifying the port

The probes in [`tools/research/ingame-probe/`](../../tools/research/ingame-probe) already log the original's state frame by frame
from scripted input. The plan:

Reference runs are in place ([`tools/research/refruns/`](../../tools/research/refruns/README.md)):

1. `detbuild.py` builds a **deterministic test copy** of your SWF: all 815 `random(n)` calls and
   `Math.random` draw from one seeded generator, so the same keys always give the same run.
   Two Flash Player runs of the 1-1 reference are identical line for line, and so are two Ruffle
   runs.
2. `mkref.py` turns a spec (course, character, seed, run-length key script) into a probe that logs
   Mario every frame and a world hash (every clip in the course layers) every 8 frames.
3. `compare.py` diffs two logs and reports the first difference. Logs are recorded in Flash Player
   at the native 450 × 300 size, because collision depends on window size (§6).
4. Give the port a debug build that reads the same spec, uses the same generator
   (`seed = seed * 16807 mod 2147483647`) and prints the same log format; then diff against the
   committed Flash logs.

## 8. Original bugs: keep or fix

Default is **keep** (faithful). "Option" means a settings toggle could fix it.

| Bug | Effect in the original | Evidence | Default |
|---|---|---|---|
| Swim stroke typo `xpseed` | strokes never push left | `frame_4/DoAction.as:732`; [NOTES](../NOTES.md) | keep (option) |
| Shy Guy `!frame == "Shell"` | the check is always false | `DefineSprite_3377_ShyGuyCode/frame_1` | keep |
| `KeyUp()` (wrong case) in landing sprites | the landing re-jump shortcut never fires | sprites 1466, 1895 | keep |
| Slope loop counter `count` never set | the 50-step limit never applies | [player.md §10](../engine/player.md#10-open-questions) | keep |
| Swim pose sprites read an unset speed | up/down swim poses never show | [player.md §10](../engine/player.md#10-open-questions) | keep (option) |
| FLUDD tank bubbles read `WaterPercent` | bubbles never rise | [hud-ui.md](../engine/hud-ui.md) | option |
| Save prompts reset `Stats.Pause` | no effect | [hud-ui.md](../engine/hud-ui.md) | keep |
| Thwomp frame 1 resets `riseaccel`/`risespeed` | per-placement values for those are lost | [enemies-objects.md](../engine/enemies-objects.md) | keep |
| Placed Bob-ombs never removed | they stay, dead, until respawn | [enemies-objects.md](../engine/enemies-objects.md) | keep |
| Flying Koopas have no movement code | they hover in place | [enemies-objects.md](../engine/enemies-objects.md) | keep |
| Ghost asks for a missing `Die` frame | its art freezes on defeat | [enemies-objects.md](../engine/enemies-objects.md) | keep (option) |
| Toad NPC default start test returns a function | only NPCs with their own start test can be talked to | [level-objects.md](../engine/level-objects.md) | keep |
| Swinging ship reads `diffY` (set as `diffy`) | the ship never carries Mario vertically | [level-objects.md](../engine/level-objects.md) | keep (option) |
| Bowser's body hit box guard is always true | a thrown Bowser still hurts Mario | [bosses-cutscenes.md](../engine/bosses-cutscenes.md) | keep |
| `HitWall` bonk sound only for Mario | Luigi's bonk is silent | [luigi.md](../engine/luigi.md) | option |
| Duplicate `5-5FarBackground` line | 5-6 has no far background | [input-flow-audio.md §8](../engine/input-flow-audio.md#8-open-questions) | option |
| Unused content | root frames 16 (`GameOver`), 17 and 25 (`SecretEnding`); the `"S"` nozzle; four uncalled course functions | [input-flow-audio.md §8](../engine/input-flow-audio.md#8-open-questions), [boot-save-menus.md](../engine/boot-save-menus.md) | leave out |

More bugs are listed in the course notes ([`docs/levels/notes/`](../levels/notes)) and [misc-a.md](../engine/misc-a.md) /
[misc-b.md](../engine/misc-b.md). Not bugs, despite earlier suspicion: the 8-6 Toad soft-lock and
the True Bowser soft-lock (neither happens in Flash Player or Ruffle) and the "endless" 9-08
Goomba pipes.

## 9. Open design decisions

1. **Timing.** SM63 runs at 32 logic frames per second; the GBA refreshes about 59.73 times a
   second. Options: run logic every other refresh (29.9 Hz, 7 % slower than the original), or
   drive logic from a hardware timer at 32 Hz and draw at the refresh rate (exact speed; frames
   don't line up evenly with refreshes). The second keeps the reference logs valid unchanged.
   *The 1-1 demo uses the first for now* (`gba/demo.c`). Measured cost while walking: about
   310,000 CPU cycles per engine tick plus 35,000 for drawing, so 32 Hz (524,000 cycles a tick)
   fits with some room; objects and enemies will need it.
2. **Screen: decided, full size.** The owner chose the original scale: Mario and the level at
   1 game pixel = 1 GBA pixel, so Mario lines up with platforms exactly as in Flash, and the
   screen shows a 240 × 160 window of the level (just over half the width and height the
   original shows; enemy AI wakes by distance from the camera in game pixels, so it is
   unaffected). The alternatives measured first ([art.md](art.md#all-courses)): 1/2 needs the
   fewest tiles; 8/15 (the whole original view) needs the most, because repeating textures fall
   off the 8-pixel grid. Full size needs tile streaming, which the
   [test build](../../gba/README.md) does: 1-1 keeps at most 367 + 763 of its 2,394 + 1,175
   tiles in VRAM at once. Checked against the native Superstar Saga battle sheet the owner
   supplied: its standing Mario is 18 × 34 px, ours 15 × 30 at full size, so full size is
   close to what a GBA Mario game shipped with (half size would be 8 × 15).
   **Camera: decided, Mario-style vertical view.** At 160 px tall the original's camera, which
   follows Mario up a basic jump (about 60 px), loses sight of the ground. The owner chose a
   camera like Super Mario World's: the view holds still vertically while Mario is in the air
   and moves when he stands on higher or lower ground, rises near the top or falls near the
   bottom, never leaving the area the original's camera shows. Horizontally the original's
   camera is kept, its offset scaled to the narrower screen. Display only: the engine's own
   camera (layer positions, which the hit tests use) runs unchanged (`gba/demo.c`).
3. **Art.** Bitmaps need cutting into 8 × 8 tiles with 16- or 256-colour palettes. Rotated and
   scaled sprites (Mario tilts on slopes, ±30°) need affine sprites or pre-rotated frames.
   Prototype measurements are in [art.md](art.md):
   - A whole course doesn't fit tile memory at once, but one screen easily does, so scenery
     tiles stream in as the camera moves.
   - Colours reduce well.
   - Courses use up to six art layers against the GBA's four.
   - The original's free camera zoom (50–200%) would need affine backgrounds.
4. **Sound.** 182 sounds, about 38 minutes ([`data/sounds.csv`](../../data)). The music won't fit at
   source quality; decide on sample rate and format, or re-sequence.
5. **Collision format** (§6).
6. **Save data.** The original keeps 4 game save slots and coin high scores in one Flash
   shared object and 3 Level Designer slots in another
   ([boot-save-menus.md §4.1](../engine/boot-save-menus.md#41-sharedobjects)). A GBA cartridge saves to SRAM, flash or EEPROM;
   the layout has to fit whichever the build uses.
7. **Level Designer.** The original includes a full level editor with shareable level codes
   ([level-designer.md](../engine/level-designer.md)). Whether the port includes it, and how codes are entered on
   a GBA, is a separate decision.

## 10. Real hardware

Every piece of GBA code added to this project is checked against
[GBA-HARDWARE-CHECKLIST.md](GBA-HARDWARE-CHECKLIST.md) before it is merged and again before each
release. The checklist is copied unchanged from another GBA port (CC0). The file paths it names as
examples (`gba/crt0.S`, `gba/gba.ld`, `gba/cartbus.iwram.c`, `tools/make_cartridge.py`, the
`SMAS_CART_TIMING_TEST_FAIL` option) belong to that project; this port needs its own equivalents,
listed in the table below as they are written.

**Checked against GBATEK** ([problemkaputt.de/gbatek.htm](https://problemkaputt.de/gbatek.htm)):

- **Confirmed word for word:**
  - The header bytes: 0xB2 must be 0x96, 0xB3 should be 0x00, and the 0xBD complement is
    `chk = 0; for i = 0xA0..0xBC: chk -= [i]; chk = (chk - 0x19) & 0xFF`.
  - WAITCNT 0x4317 means ROM 3/1 wait states, SRAM 8 cycles and prefetch on. 0x0003 means ROM
    4/2, SRAM 8 and prefetch off.
  - The user IRQ handler pointer is at 0x03007FFC. 0x03007FF8 is the "Interrupt Check Flag (for
    IntrWait/VBlankIntrWait functions)".
  - Interrupts must be acknowledged by writing 1 to their IF bit.
  - 8-bit writes to OBJ VRAM and OAM are ignored. 8-bit writes to BG VRAM and palette RAM write
    the byte to both halves of the halfword.
- **Stricter than the checklist (DMA).** GBATEK says "Only DMA 3 may be used to transfer data
  to/from Game Pak ROM or Flash ROM". The checklist allows DMA1/2, and GBATEK's own register
  headings list their source as "any memory". This port copies from ROM with DMA3 only.
- **More precise than the checklist (top of IWRAM).** 0x03007F00–0x03007FFF is reserved:
  - 0x03007F00–F9F: the IRQ stack;
  - 0x03007FA0–FDF: the BIOS supervisor (call) stack;
  - 0x03007FE0–FFF: BIOS system data, including 0x03007FF8 and 0x03007FFC.

  The checklist calls the whole 0x03007FA0–FFF range "the IRQ stack…". Its 0x03007500 limit
  for the end of IWRAM data stays well clear of all of it.
- The rule that a handler must also set the IntrWait flag word comes from library and
  documentation sources ([gbadev – BIOS](https://gbadev-org.github.io/gbadoc/bios.html),
  [stdgba – interrupts](https://felixjones.github.io/stdgba/concepts/interrupts.html)). The
  GBATEK sections fetched so far name the word but did not include that sentence.

**What the checklist means for this port's design:**

| Checklist item | Consequence here |
|---|---|
| §1 header | The bring-your-own build tool writes the header into the final `.gba` it produces from your SWF (title, game code, 0x96, complement), as the last step. |
| §2 start-up state | Own `crt0` and a hardware reset routine; nothing assumed zero. |
| §3 cartridge speed | The CPU budget must hold 32 logic frames per second at the **safe** timing (4/2, no prefetch). Soft-float doubles (§4 of this spec) are slow, so physics, collision and the number helpers go in IWRAM as ARM code. Profile with the forced-failure build. *Demo status:* libgcc's float routines are in IWRAM (the engine itself is Thumb in ROM, 42 KB, too big for IWRAM); the fast timing gained little because the time is in soft-float, and the forced-failure build walks with 2 of 74 ticks late. The sampling profiler (`gba/profile.c`) is the tool for the next round. |
| §4 saves | The game data is small: per slot, 64 star and 64 star-coin flags, 33 FLUDD nozzle flags, 3 keys and 14 doors (under 30 bytes), plus 11 coin records ([boot-save-menus.md §4.2](../engine/boot-save-menus.md#42-keys-in-supermariosunshine128savedfiledata)). Plan: 32 KB SRAM with one `SRAM_V` marker, byte-wide access, a checksum and valid flag per slot. Level Designer slots hold level-code strings with no practical upper size: grids go up to 998 × 998 tiles ([level-designer.md](../engine/level-designer.md), `DefineSprite_8596`). If the port keeps the editor, it needs its own cap on grid size or saved-code length that fits the save chip. |
| §5 memory | IWRAM holds the soft-float and hot code; a linker `ASSERT` keeps it below the stack margin. Tile-streaming buffers go in EWRAM. |
| §6 interrupts | VBlank handler acknowledges IF and the BIOS flag word. |
| §7 video and DMA | Scenery tiles stream from ROM with DMA3 during VBlank ([art.md](art.md)); all VRAM, palette and OAM writes are 16- or 32-bit. |
| §8 code generation | Asset data is aligned at build time; no byte-pointer casts. |
| §9–10 testing | The checklist's release table, plus the reference-run diff (§7 of this spec). |
