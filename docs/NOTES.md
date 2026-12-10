# Research notes / log

A running log of what was done, what was found, and what is still open. Newest entries at
the top of each section. Subsystem write-ups are in [`engine/`](engine/).

## Background (sourced)

- *Super Mario 63* is a Flash fan game by **Runouw** (Robert Hewitt: programming; Steven:
  art). Its release date is listed as **June 10, 2009**. The last update came in **May 2012**
  and added Thwomps and Flamethrowers to the Level Designer.
  ([Runouw Wiki](https://runouw.fandom.com/wiki/Super_Mario_63),
  [Flash Gaming Wiki](https://flashgaming.fandom.com/wiki/Super_Mario_63))
- The game started out as *Super Mario Sunshine 128* and was renamed *Super Mario 63* in
  2008. ([Runouw Wiki](https://runouw.fandom.com/wiki/Super_Mario_63),
  [datahorde.org](https://datahorde.org/?p=1774))
- Fans call the 2009 release "Classic". The 2012 update ("1.5") is usually treated as
  canonical, and many mirror sites never received it.
  ([datahorde.org](https://datahorde.org/?p=1774),
  [TASVideos resources](https://tasvideos.org/GameResources/Flash/SuperMario63))

## Build identification

- File: `498969_Super_Mario_63__2009_.swf`. The `498969` matches the Newgrounds submission
  ID, and the Newgrounds listing gives the original June 2009 upload date.
- SHA-256 `b1ddb2f7ac6c09e7154771ac2335d962d58536b8dba5720b8c5ff18bb65c917a`.
- **Evidence it is the May 2012 content:** the Level Designer item table includes
  `"44 Thwomp"` and `"45 Flame Tower"`
  (`src/as/DefineSprite_8972_LDMenu/frame_1/DoAction.as:254`). The wiki says those items came
  with the May 2012 update. Newgrounds was a primary host, so the file on the original 2009
  page was most likely replaced in place. *(Open: compare against a known Classic build to
  confirm.)*
- Site check (`src/as/DefineSprite_2126/frame_1/DoAction.as`) splits `_root._url` on `.`
  and compares each part to `"ungrounded"` (Newgrounds' file CDN). If one matches, it sets
  `passed = "Newgrounds.com Version."`. A `file:` URL counts as "Running off of computer".
  The check only fills a string. It does not block play.
- The save `SharedObject` is still named `SuperMarioSunshine128SavedFile`
  (`src/as/frame_2/DoAction.as:5`), left over from the old title.
- The level-sharing backend was `http://runouw.com/levels/leveldesigner/listlevels.php` and
  `getstats.php`. The context menu links to `http://www.runouw.com`.

## Tooling

| Tool | Version | Use |
|---|---|---|
| JPEXS Free Flash Decompiler (FFDec) | 26.6.0 (Debian package, run with OpenJDK 21) | AS2 decompilation (`script:as`) and AVM1 disassembly (`script:pcode`) |
| `tools/swfindex.py` | repo | Standard-library-only SWF parser: symbols, sprites, labels, root timeline |
| `tools/progress.py` | repo | Status roll-up into the README tracker |

FFDec exports all 8,882 script blocks in about 10 s, with no decompilation errors in the log.

## Findings log

### Session 1

- The container is SWF v8 / AVM1 and has **no `DoInitAction`**, so there are no AS2 classes.
  The whole engine is `_root.Foo = function(){…}` definitions in root frames 2–5, plus
  per-object `*Code` sprites and `onClipEvent` handlers (6,264 of the 8,882 blocks).
- Root-frame engine split: frame 2 = save and input, frame 3 = course flow, audio and
  camera, frame 4 = Mario engine, frame 5 = Level Designer. Details in `docs/engine/*.md`.
- 161 sounds are exported for `attachSound`. Music is split into "Intro" and "Repeat" pairs
  (e.g. `PrincessPeachesCastle-Intro`/`-Repeat`), so loops are seamless intro → loop.
- Asset manifest: 182 `DefineSound` (178 MP3, 4 ADPCM, about 38 min in total; e.g.
  `TitleScreenTheme` is 44.1 kHz stereo MP3) and 1,236 bitmaps. See `data/sounds.csv` and
  `data/bitmaps.csv`.
- Fonts, text and shapes (`data/fonts.csv`, `data/texts.csv`, `data/shapes.csv`):
  - 15 `DefineFont3` fonts (Arial variants, Arial Black, Lucida Console, Comic Sans MS,
    Verdana). Five are device-font stubs with no glyphs.
  - 307 `DefineEditText` fields (188 bound to a variable such as `_root.Coins`) and 239
    static `DefineText` records. Static text is stored as glyph indices; it is decoded
    through each font's code table, with no unknown glyphs. Course titles and menu
    labels are there, as data, not as code strings.
  - 6,403 shapes (6,177 `DefineShape1–4`, 226 morph shapes). 4,294 use bitmap fills, so
    most art is bitmaps placed in shape frames rather than vector drawing. Only the
    initial fill-style array is scanned for bitmap ids.
- Course art is split into `<area>BackGFX`, `<area>FrontGFX` and `<area>Platforms`
  (collision) clips per area. That split is useful for a future port, because collision is
  already its own layer.

### Session 1: first-pass subsystem notes

Five first-pass write-ups were drafted in parallel and then reviewed. Each was spot-checked
against `src/as` and, where it mattered, against the `src/pcode` twin.

| Note | Headline findings |
|---|---|
| [boot-save-menus](engine/boot-save-menus.md) | Two SharedObjects: 4 game slots A–D with 40 keys, and 3 LD slots. Only `SaveFile`/`LoadFile` call `flush()`. The preloader requires 100% loaded **and** 100 coins collected. The Newgrounds API is referenced but its classes are missing (no `__Packages`). Root frames 16 (GameOver) and 17 look unreachable. |
| [input-flow-audio](engine/input-flow-audio.md) | Keys are polled, never stored. There is no camera object: `MoveAllPlats` scrolls all 11 course layers, and the backgrounds scroll at 1/10, 1/5 and 1/2 (parallax). Courses are string ids (`1-1`, `C-10`, `8-E5-1`, …) built from `<id><Layer>` symbols. Per-course config is looked up as `_root[id+"Key"]`. The door table has 147 keys. |
| [player](engine/player.md) | Constants are in `frame_3/DoAction_2.as:403-423` (gravity 1, jump 10/12.5/15, dive 35, turbo 75, rocket 25). Collision runs as up to 50 sub-steps of single-point `hitTest`. FLUDD: tank 10000, hover costs 7 per frame, rocket costs 500 per shot. Max HP 8. There is no wall jump. |
| [level-designer](engine/level-designer.md) | Level code is `WxH~tiles~items~music~bg~name`. Tiles are base-75 character pairs starting at `'1'`, with `*N*` run-length encoding. The note has the full item and tile id tables. Levels are shared by clipboard only; the SWF has no upload call. |
| [enemies-objects](engine/enemies-objects.md) | `*Code` sprites follow a 3-frame pattern. Stomp is a head-vs-feet `hitTest`. All damage goes through `MarioHit`. `EnemyHurtBox` clips carry damage from Mario's side. One shared coin-slot counter per course. |

**Review corrections**

- The input note first called Wii mode dead because "`WiiMode` is never set true". That is
  wrong: button 9340 sets it. However, `frame_8/DoAction.as:13` calls `nextFrame()` straight
  away, so the prompt is never shown. The final wording is "complete but unreachable", and
  the two notes now agree.

**Confirmed original bugs.** Each was checked in the P-code, so none is a decompiler
artifact:
- Shy Guy: `!frame == "Shell"` (`DefineSprite_3377_ShyGuyCode/frame_1/DoAction_2.pcode`:
  `GetVariable frame; Not; Push "Shell"; Equals2`) is always false.
- Swimming: `xpseed -= 2` (`frame_4/DoAction.as:732`), typo for `xspeed`.
- Landing animations: `_root.KeyUp()` (wrong case, undefined function) in sprites 1466
  and 1895.

**Progress CSV overlap.** Shared root scripts (frames 2 and 3) are listed by more than one
subsystem. `tools/progress.py` keeps the highest status and the first subsystem it finds,
so the per-subsystem byte totals in the README overlap slightly.

### Session 2: course object manifests

- `tools/levelobjects.py` walks every `<course><Layer>` sprite's display list and finds
  each placement that has clip actions. It pairs each one with its FFDec handler folder.
  FFDec names these folders `PlaceObjectN_<char>[_<linkage>]_<depth>`; the linkage part is
  included whenever the placed character has one.
- Result: 5,271 scripted placements in 128 courses, covering all 6,001 scripts inside
  course layers. 4,670 handlers are pure literal-assignment parameter blocks and are now
  fully represented in the manifests (`documented`). 1,331 contain logic (`identified`).
- Hand-curated names for the most common unnamed objects are in `data/sprite_names.csv`,
  each with evidence. Unresolved placements dropped from 1,365 to 160. Highlights:
  `#864` TriggerBox (hidden box behind camera-zoom zones and checkpoints, 506 uses),
  `#2307` CameraOffsetTrigger, `#2543` ToadNPC (all Toad dialogue lives in its `M<n>Txt`
  params), `#2841` StarCoin (`StarCoinNum`), `#827` WaterSurface (spring-wave polygon).

### Session 2: runtime measurements (AVM1 order harness)

- Added `tools/research/avm1-order/`. It is a hand-built SWF 8 shell with FFDec-compiled
  AS2 test scripts, run in Ruffle 0.8.0 under headless Chromium.
- **Handler order:** in each frame, `onEnterFrame` fires newest-created clip first and
  `_root` last. So SM63's state handlers (`charClip.frame` children) run *before* the
  engine. Run top speed is therefore 10.0 px/f moved. No authoritative Adobe documentation
  was found ([Kirupa](https://www.kirupa.com/developer/actionscript/depths2.htm) states
  "last created runs first" informally).
- **`"" → NaN`** in SWF 8 comparisons. `!_root.Fluddpow == ""` (player) and
  `!frame == "Shell"` (Shy Guy) are both always false.

### Session 2: matching round trip

- FFDec `-importScript` with `src/pcode` reassembles **8,417 of 8,430** action blocks byte for
  byte. Details are in [matching.md](matching.md).
- Two kinds of P-code text loss were found:
  - `-0.0` is printed as `0.0`. Fixed by `tools/pcode_fixups.py`: 7 literals in 4 blocks.
  - Unreachable compiler-emitted code is omitted. Still open in 13 blocks.
- FFDec rewrites 183 `PlaceObject` tags with equal values but different bit-packing. A
  byte-identical *file* needs an own action injector.

### Session 2: 100% matching

- `tools/avm1.py` is a project-owned AVM1 disassembler and assembler. It keeps unreachable code,
  push types, `-0.0` and body sizes. It also has an injector that writes only action bytes into
  the original tags and keeps header forms.
- `src/asm/` holds 8,882 listings with the same paths as `src/as`. No `.raw` fallbacks were
  needed. Built from these listings, the SWF is **byte-identical**: the deflate stream is
  reproduced by zlib level 6. Negative control: changing one string changes the hash.
- Bosses and cutscenes note added
  ([bosses-cutscenes.md](engine/bosses-cutscenes.md)). Root frame 25 `SecretEnding` places
  nothing and is never jumped to. The review also resolved input note Q6: the `8-12-Warp` and
  `C-13-Warp` doors exist as InvisibleDoor parameters.

### Session 3: level objects, HUD and course props

- New notes: `docs/engine/level-objects.md` (collectibles, boxes, doors, launchers, platforms,
  signs, triggers), `docs/engine/hud-ui.md` (Stats HUD, pause menu and star map, high-score
  screen, wipes) and per-world course-prop notes in `docs/levels/notes/`.
- About 180 curated names added to `data/sprite_names.csv` from those notes. When two
  notes named a shared sprite differently, I chose after reading the code (e.g. 3437
  `VanishCapReveal` / 4118 `MetalCapReveal`, 2430 `SlingPathNode`).
- Checked against the code or tag stream by me:
  - The 8-12 robot's `stomp` clip is 5634; 5653 is `hurt` (frame labels of sprite 5688).
    `bosses-cutscenes.md` said 5653 and is fixed.
  - The cap-reveal clips (3437, 4118) flicker instead of fading in: their `onEnterFrame`
    sets `a = 100` and then `a = 0` on alternate frames while the cap is active.
  - Mini-course star coins are placed with numbers 43–51, but MiniCourseSelect counts
    `StarCoin[50..58]` (`frame_12/DoAction.as:9`), so the course-select count is off by 7.
  - Placed BlueCoins do persist (`coindata`, BlueCoin frame 4).
- Checked by me (session 3, from the code):
  - `_root.Stats.Pause` has no target, so the reset in the two save prompts
    (`DefineSprite_7555_StarcoinMessage/frame_1/DoAction.as:129`,
    `DefineSprite_7556_SaveMessage/frame_1/DoAction.as:62`) does nothing. The HUD clip
    (`Stats Clip`, #825) has only `Message`, `Picture`, `screenfilter` and `tm` as named
    children, and no script attaches or creates a `Pause` inside it.
  - The FLUDD tank bubbles (#142, `frame_2/DoAction.as:5,16`) read `_root.WaterPercent`, which
    nothing writes; the engine writes `_root.Waterpercent` (`frame_3/DoAction.as:234`). SWF 7+
    is case-sensitive, so the bubble test `WaterPercent >= 10` is never true.
- Worlds 1–7, castle and mini-course props are in `docs/levels/notes/worlds-1-7-castle-mini.md`.
  Checked by me: #4318 slows Mario through `_root.Coure.Char` (typo for `Course`), so the
  slowdown never happens.

- NPC dialogue for all 87 Toad/NPC placements is in `docs/levels/notes/npc-dialogue.md`.
  Checked by me: the C-12 fake Mewtwo sets `sped = 8` but reads `speed`, so its knock-back
  slide never runs; M1-1's Toad at depth 426 tests `random(false)`, always 0, so its 50 %
  hide never happens. The 8-6 captive-Toad soft-lock is still a hypothesis.

- Trigger zones (318 scripts) are in `docs/levels/notes/triggers.md`. Many BackGFX timelines
  play frames 1→3 before stopping; 21 trigger scripts exist only on frames 2–3, so they fire
  just after a room loads (most are "pop out of the pipe" entry kicks).
  Checked by me: the camera's vertical offset update in `frame_3/DoAction.as:320,324` is
  `CamYchange = (80 - CamYchange)/10`, an assignment, so it settles near 7.3/4.5 px instead of
  80/50 (`input-flow-audio.md` corrected).

- Course-layer frame scripts (262) are in `docs/levels/notes/layer-scripts.md`. 82 use one
  edge-warp template (TriggerBox `warpN` hit → out-wipe → `warpframe` handshake →
  `changecourse`); the note has a full warp table (wipes, destinations, conditions).
  Checked by me: the 6-1-2 → 6-1 exit reads `_root.Course.Cha._x` (typo, gives NaN);
  the 6-2 → 6-3 up-exit puts Mario's x offset into the y argument.

- Per-instance object scripts (643) are in `docs/levels/notes/instance-scripts.md`, with
  corrections to `level-objects.md` (Shine coin slots, 7-2 FallingBlockSpawner speed).
  Checked by me: sprite 2301 is a pickup (`frame_3` calls `starfunction()` on touch), so it
  was renamed from `DecoLoop` to `CapBox`; no sound is exported as `BowserLaugh` (the only
  laugh sound is "Bowser - Laugh Muffled"), so the two doors that attach it are silent.

- Long tail, part B (388 scripts) is in `docs/engine/misc-b.md`. Sprite 7286 is a
  160-frame holder whose frames are labelled by course; it is placed on root frame 2 (depth 25) and is shown
  for only one frame, so clips placed on its later frames never load (dead placements).
  Checked by me: 8-E1-1CloseBG (6264) tests `HIGH || MEDIUM` and then `else if MEDIUM`, so
  its medium-quality frame is unreachable.

- Long tail, part A (413 scripts) is in `docs/engine/misc-a.md`. 1707 and 2072 (Mario and
  Luigi `ExitPainting`) have byte-identical scripts. Checked by me: `4-11BG` moves `m2` but
  rotates `m1` (`DefineSprite_4546_4-11BG/frame_1/DoAction.as:15-16`).
- **Milestone: all 8,882 script blocks are documented**, and every placed object type is
  named. Not every claim has been re-checked: bugs and statements marked "(hypothesis)" or
  reported by agents without a "checked by me" line here still need checking, ideally at runtime in Ruffle.

### Session 3: code ↔ art manifest

- Code is tied to sprites by construction: every script block lives inside a DefineSprite
  (or a placement of one), which is what the `src/as/DefineSprite_<id>/` paths record.
- `tools/spriteassets.py` adds the art side: for each of the 2,314 sprites, the child sprites,
  shapes, morph shapes, text and buttons it places, the bitmaps its shapes fill with, and
  the bitmaps reachable recursively (`data/sprite_assets.csv`), plus the reverse map
  `data/bitmap_users.csv`. 1,126 of 1,236 bitmaps are drawn directly by some sprite; the
  other 110 are used only on the root timeline or by buttons, or not at all. Ids and sizes only.

### Session 3: load-order measurement

- `tools/research/avm1-order/mkloadorder.py` (actions built with `tools/avm1.py`, no FFDec).
  Ruffle 0.8.0: parent frame-1 script → child `onClipEvent(load)` → child frame-1 script; the
  first `enterFrame` fires on the next frame, before that frame's script. Same for a clip
  placed directly on the root and inside a layer sprite. This agrees with O'Reilly,
  *ActionScript: The Definitive Guide*, ch. 10 "Order of Execution"
  (<https://www.oreilly.com/library/view/actionscript-the-definitive/1565928520/ch10s12.html>).
- Resolves the load-order question in level-objects, enemies-objects, instance-scripts and
  npc-dialogue. Consequences: instance parameters survive `== undefined` defaults; the Thwomp
  `riseaccel`/`risespeed` overrides are lost (frame 1 resets them unconditionally); the
  9-03-2 and 8-2 cannons wait on frame 2 (closed) until enabled.
- **Correction, from an in-game probe** (`tools/research/ingame-probe`): I first predicted
  those cannons stay shut, because frame 2 has no script. Wrong: frame 2 holds the lid child
  #2273, which plays a 132-frame opening scene and calls `_parent.play()`. Ruffle run of the
  real game, patched to start in 9-03-2 with hooks on the cannon: `load` runs first, the
  cannon waits on frame 2, and after the switch it reaches frame 3 exactly 132 frames later.
  Lesson: check child clips before calling a state a dead end.
- Ruffle caveat: TASVideos notes the game cannot be completed in Ruffle (a True Bowser
  soft-lock; not reproduced so far, see "True Bowser in Ruffle" below), so Ruffle is not a perfect reference for this game
  (<https://tasvideos.org/GameResources/Flash/SuperMario63>).

### Session 3: True Bowser in Ruffle

- A reactive bot (`tools/research/ingame-probe/bowser-8-16-bot`) plays the 8-16 fight from HP 3
  to HP 0 in Ruffle 0.8.0 and in the 2023-07-16 nightly (the day TASVideos wrote its soft-lock
  note); from HP 1 it reaches `Ending` in 0.8.0 and the 2023-07-16 and 2024-06-13 nightlies.
  So the soft-lock is not reproduced, but the bot cheats (no damage, no Bowser attacks, places
  Mario, replaces the key wrappers), which may hide it. Next: drive real key presses.
- With real key presses (`RUFFLE_KEYS=1`) and no damage or attack cheats, the bot still beats
  True Bowser in Ruffle 0.8.0 (run B in the probe README). The TASVideos soft-lock is not there
  in current Ruffle; only Mario's placement is still assisted.
- 8-6 captive Toad: checked in Ruffle, no soft-lock. Ruffle stops a handler once the clip that
  owns its code is removed, so the engine's "freeze Mario" lines after `M9F` never run. Handlers
  owned by another clip (e.g. `_root`) keep running after a `removeMovieClip()`. Flash Player's
  rule is still unknown; the earlier "statements after removeMovieClip still run" note was only
  true for the second kind.
- 9-08 Goomba pipes: the "never stop" report was wrong. Their own stop test never fires, but
  the Shine clip sends FrontGFX to frame 1 when the Big Bully has been dead 33 frames, which
  removes both pipes (Ruffle probe pipes-9-08). Lesson again: look for whoever else drives the
  timeline before calling a loop endless.
- Pitfall: `RemoveCourse()` sets `_root.onEnterFrame = null`. A probe that logs from the root
  handler goes silent when the game leaves a course; log from a separate clip.
- `tools/research/avm1-order/run_ruffle.js` now takes `RUFFLE_ALL=1` to print Ruffle's own
  warnings and page errors as well as `trace()` output.
- Dead root frames: nothing reaches root frame 16 (`GameOver`) or 17 (the `Level1`
  fly-over), as well as 25 (`SecretEnding`). Method: list every literal root goto, then every
  `_root.nextFrame()`/`play()` caller and the root frame its clip lives on (`$S/dumpswf.txt`,
  counting unindented `ShowFrame` tags). The real game over is `LifeLost` →
  `LastItemGot = "GameOver"` → `ReturnToCastle()`.
- Layer roles settled from code: `Edge` = pit trigger (sets `attackFrame = "Fall"`),
  `BPlatforms` = container for moving-platform collision clips, `Enemyhurt` = container for
  explosion and shell `EnemyHurtBox` clips that enemies hit-test.
- `Fluddpow` is only ever `""`, `H`, `R` or `T`, so the `"S"` nozzle branch is dead. A
  duplicated `5-5FarBackground` line leaves 5-6 without a far background.

- Adobe Flash Player now runs here: the user's Flash Player 32.0.0.387 Linux NPAPI plugin inside
  Firefox 78.15.0esr under Xvfb (`tools/research/flashplayer/`). Pitfalls: the plugin shows
  Adobe's end-of-life block for content after 12 Jan 2021 and the `mms.cfg` allow list did not
  lift it, so Firefox runs under libfaketime set to 2020; Firefox 78 needs an enterprise policy
  to skip click-to-play and its sandboxes off; the release player ignores `trace()`, so probes
  POST their lines to a local server. A Windows Flash Player 11.3 file the user also sent is
  the browser-plugin installer (`FlashUtil.exe`), not a standalone player, so it wasn't used.
- First Flash Player results: load order, handler order, `""` comparisons, `removeMovieClip()`
  inside `_root`-owned handlers and the 8-6 Toad probe all match Ruffle exactly. The 8-6 Toad
  does not soft-lock in Flash Player either.
- All in-game probes re-run in Flash Player 32 reach the same conclusions as in Ruffle, True
  Bowser included (beaten with real keys and no damage cheats). The one difference found so far:
  `gotoAndStop(" 3")` (leading space) goes to frame 3 in Flash Player and nowhere in Ruffle. SM63
  never passes such a string.

- Mario and Luigi movement measured on a flat floor drawn above 1-1 (`physics-lab` probe), in Flash
  Player and Ruffle (agree within 0.3 px). Correction to the derived numbers: holding Up adds height
  only with `attack == false`, so the triple jump, backflip and roll-out reach the "released"
  height either way (Mario triple 120 px, not 131). Luigi's triple jump is 159 px; his sprite's
  extra lift runs once per frame (luigi.md Q1 resolved). Walking and running are identical for both.
- Pitfall: the camera moves every course layer and `Char` (`MoveAllPlats`), so absolute positions
  drift; measure relative to `Course.Platforms`. SM63 faces right when `_xscale < 0`.
- Writes to `_x`/`_y` truncate toward zero to 1/20 px, identically in Flash Player and Ruffle
  (`tools/research/avm1-order/twips/`).
- Started the GBA port spec: `docs/port/README.md`.

### Session 3: reference runs and Flash's shape hit test

- **Correction:** the stage is **450 × 300** (SWF header 9000 × 6000 twips), not 550 × 400 as the
  port spec said. That is the GBA's 3:2 shape, so the view scales by one factor (8/15).
- Deterministic test builds (`tools/research/refruns/detbuild.py`): all 815 `RandomNumber` opcodes
  and `Math.random` go through one seeded generator. Pitfall: `Math.random` is write-protected, and
  a plain assignment is silently ignored until `ASSetPropFlags(Math, "random", 0, 7)`. Before that
  fix, two Ruffle runs differed (1-1 Goonie platforms).
- With the fix, a 432-tick 1-1 run is identical across repeats in Flash Player 32 and in Ruffle.
  Flash and Ruffle differ from tick 0 (Mario rests 1.1 px apart) and split at about tick 115,
  when Flash's Mario stops at a small ledge that Ruffle's steps over.
- Measured cause (`hittest-edge` probe): Flash Player answers `hitTest(x, y, true)` from the
  last drawn image at screen resolution. Same-script moves are invisible to it until the next
  frame is drawn, and the edge moves in screen-pixel steps (1 px at 450 × 300, 0.5 px at 2×,
  0.82 px at the old 550 × 400 embed). `_quality` shifts the step by up to 1 px. Ruffle uses exact
  vector geometry. So the original's collision depended on window size. Reference logs are
  recorded in Flash at the native size; `run_flash.sh` now defaults to 450 × 300.
- Port consequence: collision as 1 px masks at native scale, tested against the previous drawn
  frame's layer positions (port spec §6).

### Session 3: GBA art probes

- `tools/gba/artprobe.py` strips scripted objects from a course's BackGFX/FrontGFX in a scratch
  copy, renders with FFDec, and counts 8 × 8 tiles in 15-bit colour. Pitfall: coins, signs and
  boxes carry their scripts inside their own sprite, not as clip actions, so "scripted" has to
  mean "any script anywhere inside"; the first pass left them in the scenery.
- 1-1: 2440 unique tiles at 1× (over the 2048 that fit in 64 KB at 4bpp); at most 511 on one
  screen. So scenery has to stream. Colours reduce to 64 with mean error < 0.5/255.
- Six art layers per course (sky, three parallax, BackGFX, FrontGFX) against four GBA
  backgrounds; 88 of 113 configured courses use at most two parallax layers.
- Adopted the user's GBA hardware checklist (`docs/port/GBA-HARDWARE-CHECKLIST.md`, CC0, unchanged)
  as the review list for any GBA code; port spec §10 maps it to this port and records what
  GBATEK confirms. GBATEK is stricter on DMA ("Only DMA 3 … to/from Game Pak ROM") and splits
  0x03007F00–FFF into IRQ stack / supervisor stack / BIOS data.
- `tools/gba/spriteprobe.py`: Mario has 3143 animation frames in 85 child sprites; median 20
  tiles at 1×; the frames wider than 64 px are special animations (Bowser swing, item get,
  talking, painting exit).

## Open questions (global)

- Confirm the build against a Classic (2009) SWF. Do a diff of the script sets.
- *(Done)* Byte-matching rebuild: FFDec's P-code can't, so `tools/avm1.py` does;
  `tools/verify.sh` rebuilds the identical SWF.
- *(Done)* Re-check the Ruffle-measured handler and load order in Adobe Flash Player: same in
  Flash Player 32.0.0.387 (`tools/research/flashplayer/`).
- *(Mostly done)* Unnamed scripted sprites are mapped to their owners in `data/sprite_names.csv`
  and `data/sprite_graph.csv`; about 288 stubs and child clips still have no proposed name.

## Session: first GBA test build

- `tools/gba/mkcourse.py` converts one course's scenery at 1/2 into GBA palettes, tiles and
  maps; `gba/` is a small program that loads it and scrolls with the D-pad, streaming the maps
  through 64 × 32 ring buffers; `tools/gba/mkrom.py` joins the two and writes the header.
- First bug: the layer record packed to 28 bytes, not 32, so writing it shrank the file and
  every later offset pointed 4 bytes too far per layer. Caught by `preview.py`, which decodes
  the file independently.
- The SDL mGBA frontend draws nothing under Xvfb here, so `tools/gba/retrorun.py` drives the
  libretro mGBA core through ctypes instead: scripted buttons, screenshots, no display.
- The parallax rates in the converter (1/10, 1/5, 1/2) are the game's own (`MoveAllPlats`,
  `frame_2/DoAction_2.as:64`).
- Result: every emulator screenshot equals the converter's preview at the camera of the
  previous frame, including a 3,000-frame scroll. Courses whose tiles don't all fit need tile
  streaming, which is next.

## Session: full-size scenery and tile streaming

- The owner chose full size over 1/2: Mario should be his original size and the level should
  match him. So the converter takes a scale (default 1), map entries widened to 32 bits, and
  `gba/scenery.c` streams tiles through reference-counted VRAM slots.
- The first palette packer (fill banks greedily, fall back to the nearest bank) was fine at 1/2
  but turned 1-1's sky grey at full size. Replaced with tile clustering and per-bank k-means.
- Better colours made the far sky's tiles more varied, so the background pool's slots were
  moved: 640 for the foreground (1-1 needs 367 in view) and 768 for the background (763).
  Tight; a course that needs more falls back to dropping its far background.
- Start-up now takes about 14 frames: crt0 zeroes 133 KB of EWRAM tables with ROM code.

## Session: player engine port and the object manifest fix

- **Engine port.** `gba/player.c` ports `UnpausedCharEngine`, `CharCode`, `CharRotationCode` and
  the state sprites Mario uses in 1-1 to C (written by a helper agent, reviewed here). The host
  harness `tools/gba/host/refrun.c` replays the 1-1 reference spec against the collision mask.
  Checked: `ys`, `air`, `at` and `dj` match the Flash log on every tick up to t = 110 (0
  mismatches), positions within 1.95 px (1.2 px with the pixel-grid option `-g`). The ARM
  object is 41,986 bytes of code with no data. Stubbed for now: FLUDD, water, lava/ice/puddle,
  damage and HP, caps, sounds (marked `STUB` in `player.c`).
- **Course manifest bug (fixed).** `tools/levelobjects.py` only listed placements that carry
  their own clip events. Placements of scripted sprites without per-placement events (most
  enemies and coins: `BombombCode`, `GoombaCode`, `GoldCoin`…) were skipped, so the manifest
  held 5,271 of 11,856 placements. 1-1 alone was missing 5 Goombas, 3 Bob-ombs and 37 coins.
  The fix is additive (no existing row changed). Course pages in `docs/levels/` are
  regenerated; the hand-written course notes in `docs/levels/notes/` were written from the
  old manifest and may under-count enemies and coins.
- **Wrong explanation corrected.** The refruns note and the port spec said Flash's Mario
  stops at "a small ledge" near x ≈ 655 in 1-1. The Platforms layer is flat there; the split
  comes from the nearby Goombas and Bob-ombs.
- **Idle at start.** Sprite 1093's `count` starts as `NaN`, so the Idle animation shows at once
  on a fresh stand, not after 92 frames (`player.md` corrected).

## Session: playable 1-1 demo on the GBA

- **What runs.** `gba/demo.c` ties together the engine (`player.c`), the collision masks
  (`collide.c`), Mario's state sprites (`sprites.c`) and the streamed scenery. Mario walks,
  runs, jumps, double-jumps, dives and hits walls on 1-1 in mGBA. No enemies, coins, FLUDD,
  water, damage, HUD or sound yet.
- **Sprite origins.** `mksprites.py --in 1732` moves each state sprite's origin to `Char`,
  using the translation `charClip` (sprite 1732, linkage `Mario`) places it at (up to 7 px
  across and 35 px down; e.g. 1093 at (0.35, -12.65)). Facing right flips about that point,
  as `Char._xscale = -100` does.
- **Camera.** The original keeps Mario about 50 px below the centre of its 300 px tall stage.
  The GBA view is centred on the original's stage centre moved towards Mario by 105/225 (x)
  and 70/150 (y) of his offset from it, so he sits at the same place relative to the screen.
  (The engine's `cam_ychange` can't be used for this: CharCode reuses the variable for its
  easing step.)
- **Speed, step by step** (mGBA, ticks per 150 frames of walking; the target is 75):
  first build 4.6 frames a tick (engine in ROM, libgcc in ROM); libgcc's routines moved to
  IWRAM 2.7; fast cartridge timing (after the checklist's IWRAM self-test) barely changed it;
  a profiler then showed the CPU idle 55% of the time, because the loop waited for VBlank
  twice after each tick; pacing by a VBlank counter instead, plus a hit-test fast path for
  zoom 100 and cached divisions, gives 75 of 75, no late ticks. The host harness's output is
  byte-identical before and after the fast path (the 1-1 spec, plain and pixel-grid, and three
  move specs).
- **Profiler caveat.** libgcc's ARM float routines use `lr` as a scratch register, so a sample
  taken inside one can't always name its caller; those samples land on random symbols (they
  showed up as `af_names`, a table).
- **Cartridge timing test.** Checksums the program at 0x0003, then four times at 0x4317;
  Select at power-on forces 0x0003; `-DCART_TIMING_TEST_FAIL` simulates a failing cart. All
  three checked in mGBA.
- **Sprite size check (owner's Superstar Saga sheet).** The native battle sheet's standing
  Mario is 18 × 34 px with 15 colours; ours is 15 × 30 at full size. Full size stays: a 9/8
  nearest-neighbour enlargement would match the height but doubles every eighth pixel row and
  column. (A copy of the sheet resized to 78% had suggested the two were the same size.)
- **Camera change (owner's choice).** With the original camera scaled to the screen, a basic
  jump (about 60 px) took the ground out of the 160 px view. The GBA view now holds still
  vertically in the air and re-centres on landing (feet at row 116), with early moves past
  rows 50 and 136, inside the original's own view area. Checked in mGBA: single and double
  jumps on 1-1 keep the ground on screen.
