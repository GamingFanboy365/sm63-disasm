# SWF container structure

Target file: `Super Mario 63` from Newgrounds (submission 498969, listed as a June 2009
upload). See [NOTES.md](NOTES.md#build-identification) for why the contents look like the
May 2012 update.

| Property | Value |
|---|---|
| SHA-256 | `b1ddb2f7ac6c09e7154771ac2335d962d58536b8dba5720b8c5ff18bb65c917a` |
| Signature / compression | `CWS` (zlib) |
| SWF version | 8, so ActionScript 1/2 on the AVM1 virtual machine (no ABC/AS3) |
| File size, compressed / uncompressed | 15,295,370 / 19,339,460 bytes |
| Stage | 9000 × 6000 twips = **450 × 300 px** |
| Frame rate | **32 fps** |
| Root frames | 25 |
| FileAttributes | `0x00` (no network-sandbox flag, no metadata) |
| Background colour | `#000000` |

All numbers below come from `tools/swfindex.py`. Raw tables are in [`data/`](../data).

## Tag census

| Tag | Count | Notes |
|---|---:|---|
| PlaceObject2 / PlaceObject3 | 107,401 / 10,231 | timeline placements |
| ShowFrame | 68,662 | frames across all timelines |
| DefineSprite | 2,314 | 968 have a linkage (export) name |
| DoAction | 2,611 | frame scripts, exported as 8,882 `.as` blocks by FFDec (buttons and nested clip events included) |
| DoInitAction | 0 | no `#initclip`, so there are **no AS2 classes**. All code is frame scripts and `_root` function objects |
| DefineShape 1/2/3/4 | 2,743 / 1,220 / 259 / 1,955 | vector art |
| DefineBitsLossless(2), DefineBits | 1,218, 18 | bitmaps (sprite sheets) |
| DefineSound | 182 | 161 exported for `attachSound` (music intros and loops, SFX) |
| SoundStreamHead2 / SoundStreamBlock | 2,313 / 1,173 | mostly empty stream heads that the authoring tool adds to every sprite |
| FrameLabel | 788 | see `data/frame_labels.csv` |
| ExportAssets | 1,129 | linkage names → `data/symbols.csv` |
| DefineEditText / DefineText | 307 / 239 | |
| DefineFont3 | 15 | |
| DefineMorphShape(2) | 183 / 43 | |
| DefineButton2 | 10 | 7 have `on(release)` handlers |

## Root timeline

| Frame | Label | What runs (see `src/as/frame_N/`) |
|---:|---|---|
| 1 | | Context menu, preloader (`preloader` = sprite 2111), `System.security` setup |
| 2 | | Save system (`SharedObject` "SuperMarioSunshine128SavedFile"), input helpers `_root.Key*`, `MoveAllPlats`, `ChangeFludd` |
| 3 | | Course flow, music, camera fades, messages, `MarioHit`, `LifeLost`, `StartNewCourse` … |
| 4 | | `_root.UnpausedCharEngine` (Mario physics), `CharRotationCode` |
| 5 | | Level Designer: `GetCode`, `LoadCourseFromCode`, `CompactNumbers` … (80 KB of bytecode) |
| 6 | | `stop();` |
| 7 | Title | `Title` clip (sprite 9339) |
| 8 | File Select | |
| 9–10 | | 9: `_root.LoadFile(); _root.CurrentPlayer = "Mario";` (after file select). 10: see source |
| 11 | CourseSelect | star1–5, `Coursename`, `Starnames` |
| 12 | MiniCourseSelect | 3-star mini course select |
| 13 | Courseframe | the in-game frame where levels are attached |
| 14 | LevelDesigner | |
| 15 | LDMenu | |
| 16 | GameOver | |
| 17 | | |
| 18–19 | Intro, Intro2 | cutscenes |
| 20–22 | BowserBattle2, KamekBattle2, BowserBattle3 | boss arenas |
| 23–25 | Ending, Credits, SecretEnding | |

Frames 2–5 only define functions on `_root`. Gameplay then runs from `onEnterFrame`
handlers and the per-object `*Code` sprites. The engine is not class-based.

## Naming conventions found in linkage names

| Pattern | Count | Meaning |
|---|---:|---|
| `*Platforms` | 247 | collision geometry clips for a course/area |
| `*BackGFX` / `*FrontGFX` | 130 / 119 | background and foreground art layers for a course/area (e.g. `5-9BackGFX`) |
| `*Code` | 25 | object/enemy logic sprites (`GoombaCode`, `BombombCode` …) |
| `*Clip` | 14 | |

Area IDs such as `5-1`, `8-E3-2`, `M2-3` and `9-01` show up in these names. The scheme is
documented in [engine/input-flow-audio.md](engine/input-flow-audio.md).

## Script export layout

`src/as/` (FFDec ActionScript) and `src/pcode/` (FFDec AVM1 P-code) mirror each other:

```
src/as/frame_<N>/DoAction[_k].as                  root timeline frame scripts
src/as/DefineSprite_<id>[_<linkage>]/frame_<N>/…  sprite frame scripts
…/frame_<N>/PlaceObject2_<char>_<depth>/CLIPACTIONRECORD onClipEvent(<evt>).as
                                                  onClipEvent handlers (6,264 of the 8,882 blocks)
src/as/DefineButton2_<id>/BUTTONCONDACTION on(<evt>).as   button handlers
```

The P-code is the ground truth. Where the decompiled AS looks odd (FFDec sometimes
reorders `while` / `for..in` or folds registers), check the `.pcode` twin.
