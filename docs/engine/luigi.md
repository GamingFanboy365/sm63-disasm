# Luigi (`charClip` sprite 2085) compared with Mario (sprite 1732)

Scope: Luigi's animation clip, sprite 2085 (placed as `charClip` on `Char` frame 5), every
sprite it places, and the Luigi-only engine branches. The engine, units and Mario's states are
documented in [player.md](player.md); this note only records what is **different** for Luigi and
which Luigi scripts are copies of Mario's. It answers [player.md §10 Q10](player.md#10-open-questions).

Method: the per-frame display lists of 1732 and 2085 were rebuilt from the SWF's PlaceObject tags
(same parser as `tools/spritegraph.py`). Each Luigi child sprite was paired with the Mario sprite
on the same `charClip` label, and their `.as` files were compared one by one. Files were matched by
order, so the comparison ignores frame-number shifts and `PlaceObject2_<id>_<depth>` folder names.
"Identical" below means every script has the same text. Frame counts are from `data/sprites.csv`.

## 1. How Luigi is selected

| What | Code | Evidence |
|---|---|---|
| `_root.CurrentPlayer` is `"Mario"` or `"Luigi"` | default `"Mario"` at boot, on file load, and on a new game (`TotalStars == 0`) | `src/as/frame_3/DoAction_2.as:431`, `src/as/frame_9/DoAction.as:2`, `src/as/frame_10/DoAction.as:4-6` |
| Menu buttons | 9435 sets `"Luigi"`, 9436 sets `"Mario"` | `src/as/DefineButton2_9435/BUTTONCONDACTION on(release).as:2`, `src/as/DefineButton2_9436/BUTTONCONDACTION on(release).as:2`; see [boot-save-menus.md](boot-save-menus.md) |
| Castle door `C-4-L` | toggles Mario and Luigi, then reloads C-4. The door is locked until `TotalStarCoins >= 32` (or `CheatCastleUnlock`) | `src/as/frame_3/DoAction_3.as:679-690`; `src/as/DefineSprite_2894_C-4BackGFX/frame_1/PlaceObject2_966_MainDoorClip_96/CLIPACTIONRECORD onClipEvent(load).as:2-9` |
| `StartChar` | Luigi: `Char.gotoAndStop(4)` and `jumpspeed = Luigijumpspeed`. The engine moves `Char` to frame 5 on the next frame ([player.md §8](player.md#8-animation-selection-1316-1339)) | `src/as/frame_3/DoAction.as:144-155` |
| Every engine frame | Luigi power-up frames 5-8 of `Char`, `jumpspeed = Luigijumpspeed` (11, vs 10) | `src/as/frame_4/DoAction.as:1252-1286`; constants `src/as/frame_3/DoAction_2.as:409-410` |
| Hitbox | `tall` 36 / 43 with FLUDD / 23 diving, `wide` 9 / 8 diving (Mario 34/40/25, 10/8) | `src/as/frame_3/DoAction.as:288-307`; [player.md §2.1](player.md#21-charcode-outside-scope-summarised-for-ordering) |
| `Char` frames 1 and 5 | Same script (FLUDD sound loop) | `src/as/DefineSprite_2086_Char/frame_1/DoAction.as` = `frame_5/DoAction.as` (identical text) |

Other Luigi branches outside the clip only swap sounds or text:

- Engine jump and dive voices: air dive "Luigi - Yah!"/"Yuh!" (`src/as/frame_4/DoAction.as:213-228`); single
  jump "Luigi - Yah!"/"Yuh!" (`:538-560`); double jump "Luigi - Yoho!" (`:570-580`); triple jump
  "Luigi - Yahoo!" (`:587-597`).
- `MarioHit`: "Luigi - Faint" at HP <= 0, "Lugi - Owowow!" (sic; it is the real linkage name, `data/sounds.csv`) or
  "Luigi - Wah!" otherwise (`src/as/frame_3/DoAction_3.as:33-45`, `:84-110`). `HitWall` attaches
  "Mario-Squish" only for Mario, so Luigi's bonk is silent (`src/as/frame_3/DoAction_3.as:1288-1294`).
- Course start: "Luigi - Okey" (`src/as/frame_12/DoAction.as:121-124`). The run-in sprite 9624 goes to label `Luigi`
  (`src/as/DefineSprite_9624/frame_1/DoAction.as:6-10`).
- Shared `grabbed` sprite 1585 shows its frame 2 for Luigi (`src/as/DefineSprite_1585/frame_1/DoAction.as:2-5`).
- The C-13 endless staircase keeps looping for Luigi whatever `TotalStars` is, unless
  `CheatCastleUnlock` is set (`src/as/DefineSprite_3253_C-13BackGFX/frame_4/DoAction.as:6`).
- Signs and NPC text insert `CurrentPlayer` into strings (e.g.
  `src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_2543_289/CLIPACTIONRECORD onClipEvent(load).as:5`).

Unused Luigi linkages: "Lugi - Noo!", "Luigi - Ow!" (`data/sounds.csv` 7359, 7360) are not
referenced by any script (searched `src/as`).

### 1.1 Jump heights with `jumpspeed` 11

Simulated like [player.md §4.1](player.md#41-derived-numbers-computed-from-the-code-g--1) (same air-frame order, no collisions; the model gives
Mario's 60/55, 131/119 and 85/77). Values are "Up held / released":

| Move | Luigi v0 | Luigi apex | Mario apex |
|---|---|---|---|
| Single | 11 | 72 / 66 px | 60 / 55 |
| Double | 13.5 | 107 / 97 | 92 / 84 |
| Triple (`frontflip`), engine only | 16 | 135 (the held-Up bonus never applies in a flip) | 119 |
| Triple incl. Luigi's sprite lift (§4.1) | 16 | **159 measured** | - |
| Backflip | 13 | 90 (Up makes no difference) | 77 |
| Dive roll-out | 7.33 | 31 | 26 |

**Measured** (ingame-probe `physics-lab`, Flash Player 32.0.0.387 and Ruffle 0.8.0 agree within
0.3 px): single 72.6 / 65.8, double 108.3 / 99.3, triple 159.2 (44 frames in the air, vs Mario's
120.6 and 36), backflip 91.2, roll-out 31.2. Walking (7.2 px/f) and running (9.95 px/f) are the
same as Mario's. Full table: [player.md §4.1](player.md#41-derived-numbers-computed-from-the-code-g--1).

The water-surface jump is `-jumpspeed/1.5` = -7.33 (`src/as/frame_4/DoAction.as:275-286`), and so is Luigi's lava hop (§4.5).

## 2. Frame layout of 2085

2085 has 83 frames (1732 has 94). The labels are the same and come in the same order, minus:

- **No `S*` frames**: Mario's frames 14-21 (`S1`..`S4`, `SDive`, `Sdiveflip`, `Sbackflip`, `SStar`)
  do not exist. `Fluddpow` is never `"S"` ([player.md §7.1](player.md#71-nozzle-selection-and-resources)), so this is not reachable.
- **No unlabeled spare spin frames**: Mario's 30, 43, 56 (sprites 1256/1328/1414) do not exist.
  Luigi's real spin sprite 1811 has the same script as those spares (§4.4).
- **No `stop()` on frame 1**: 1732 has `src/as/DefineSprite_1732_Mario/frame_1/DoAction.as:1`; 2085 has no
  frame-1 script (`data/sprites.csv` row 2085). The engine calls `charClip.gotoAndStop` every frame
  ([player.md §8](player.md#8-animation-selection-1316-1339)), so this probably has no visible effect (hypothesis).

As a result, Luigi frame = Mario frame - 8 for `H1`..`Hfrontflip`, -9 for `HSpin`..`Tfrontflip`, -10 for
`TSpin`..`Rfrontflip`, and -11 from `RSpin` to `none`. Nothing addresses `charClip` by number except `gotoAndStop(1)`
and `(4)` (`src/as/DefineSprite_6280_8-E1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_105/CLIPACTIONRECORD onClipEvent(enterFrame).as:48,59`).
Those frames are the same in both clips, so the different numbering has no effect.

Clip frame scripts are identical: spin start on `Spin`/`HSpin`/`TSpin`/`RSpin` (2085 frames 9/22/34/46 vs
1732 frames 9/31/44/57), `SlingStar` `speed = 0` (59 vs 70), `DiveSpin` `speed = 10` (73 vs 84), `Fall` (79
vs 90), and the empty `onClipEvent(load)` on the `body` instance of each `*Dive` frame (5/18/30/42 vs 5/26/39/52).

### 2.1 Shared nozzle sprites

Mario has a separate child sprite for each nozzle (H/T/R). Luigi uses **one sprite for all three**.
For stand, walk, rise and fall it picks the nozzle graphic with selector 357 (`gotoAndStop(_root.Fluddpow)`,
`src/as/DefineSprite_357/frame_1/DoAction.as:1`):

| Luigi labels | Luigi sprite | Mario sprites |
|---|---|---|
| `H1`/`T1`/`R1` + `2` | 1851 (places 357) | 1215 / 1284 / 1355 (identical scripts) |
| `H3`/`T3`/`R3`, `H4`/`T4`/`R4` | 1854, 1857 (no scripts, place 357) | 1217/1287/1367, 1220/1290/1370 |
| `Hdiveflip`/`Tdiveflip`/`Rdiveflip` | 1783 (same as plain `diveflip`) | 1231 / 1303 / 1386 |
| `Hbackflip`/`Tbackflip`/`Rbackflip` | 1792 (same as plain `backflip`) | 1237 / 1309 / 1392 |
| `Hfrontflip`/`Tfrontflip`/`Rfrontflip` | 1861 (one 81-frame sprite with H, R and T sections; §4.3) | 1241 / 1311 / 1397 |
| `HSpin`/`TSpin`/`RSpin` | 1811 (same as `Spin`) | 1139 (same as `Spin`) |
| `Hswim1/2`, `Tswim1/2`, `Rswim1/2` | 1818 / 1821 placed directly | wrappers 1259/1262, 1330/1332, 1416/1418 around 1144/1149 |
| `HStar`/`TStar`/`RStar` | 1826 (same as `Star`) | 1268 / 1338 / 1424 |

Consequences:

- Mario's `Tbackflip` 1309 ends on any ground contact (`air == false`), while 1113/1237/1392 also
  require `yspeed > -3` (`src/as/DefineSprite_1309/frame_15/DoAction.as:30`). Luigi has only the 1792 version, which
  requires `yspeed > -3` (`src/as/DefineSprite_1792/frame_13/DoAction.as:42`).
- Mario's `HDive` 1225 is 8 frames long (get-up ends on frame 8). Luigi's `HDive` 1858 is 10 frames long,
  like the plain dive (`data/sprites.csv` rows 1225, 1858). The scripts are the same.
- **Rocket dive is a different mechanic** (§4.2).

### 2.2 Instance names

The engine and objects find the state sprite by its instance name `charClip.frame`. Blinking sets
`charClip.frame._alpha` (`src/as/frame_4/DoAction.as:30-39`); sling stars, doors and Talk scenes call
`charClip.frame.gotoAndPlay` or read `charClip.frame.done`. The names differ on these labels:

| Label | Mario | Luigi |
|---|---|---|
| `diveflip`, `backflip`, all H/T/R flips, `Lava` | state sprite unnamed | named `frame` |
| `hurt3`, `Rswim1`, `Star`/`HStar`/`TStar`/`RStar` | named `frame` | unnamed |
| `Flying` | has a `body` instance (921, depth 17) | no `body` instance |

Expected effects (hypothesis, not measured): Luigi does not visibly blink in `hurt3` or `Rswim1`; he
does blink in the flips and during `Lava`, where Mario does not. Enemy scripts that hitTest
`charClip.body` (e.g. `src/as/DefineSprite_939_GhostCode/`) have no target while Luigi is `Flying`.

## 3. Pairing table

"Identical" means identical script text (frame numbers may differ; see the Frames column). Shared
sprites are placed by both clips. Sprites with no scripts are listed only where they matter.

| Luigi | Label(s) on 2085 | Mario | Frames L / M | Identical? / differences |
|---|---|---|---|---|
| 2085 | (clip) | 1732 | 83 / 94 | Clip scripts identical except missing frame-1 `stop()`; layout §2 |
| 1766 | `1`, `2` | 1093 | 82 / 82 | **Differs**: walk cycle 1.5x faster; own step sound (§4.6) |
| 1748 | (1766 `Idle`) | 1075 | 171 / 978 | **Differs**: short idle without voice lines (§4.6) |
| 1765 | (1766 `Idle2`) | 1092 | 37 / 37 | Identical |
| 1768, 1770 | `3`, `4` | 1096, 1097 | 1 / 1 | No scripts |
| 1777 | `Dive` | 1103 | 10 / 10 | Identical |
| 1783 | `diveflip`, `H/T/Rdiveflip` | 1109 (1231/1303/1386) | 9 / 9 | Identical |
| 1792 | `backflip`, `H/T/Rbackflip` | 1113 (1237/1392; 1309) | 31 / 22 | **Differs**: longer, earlier dive window, Luigi dive voice (§4.1) |
| 1797 | `frontflip` | 1118 | 42 / 30 | **Differs**: extra lift, no WingCap dive branch, reordered checks (§4.1) |
| 1811 | `Spin`, `H/T/RSpin` | 1139 | 79 / 79 | **Differs**: clears `attack` without checking the state (§4.4); identical to Mario's spare 1256/1328/1414 |
| 1818 | `swim1`, `H/T/Rswim1` | 1144 | 3 / 2 | **Differs**: 3-way frame pick (§4.7) |
| 1821 | `swim2`, `H/T/Rswim2` | 1149 | 2 / 2 | Identical |
| 1826 | `Star`, `H/T/RStar` | 1268 (also 1338, 1424); 1155 for plain `Star` | 15 / 15 | Identical to 1268/1338/1424. Differs from 1155 only in a decoration's clip events (`_rotation += 3`/f instead of a decaying spin) |
| 1830 | `NewStar` | 1157 | 66 / 65 | Same scripts; frames 15+ shifted by +1 |
| 1851 | `H1`,`H2`,`T1`,`T2`,`R1`,`R2` | 1215 / 1284 / 1355 | 80 / 80 | **Differs**: same changes as 1766 (§4.6) |
| 1854, 1857 | `H/T/R3`, `H/T/R4` | 1217.., 1220.. | 1 / 1 | No scripts |
| 1858 | `HDive` | 1225 (scripts = 1103) | 10 / 8 | Identical scripts; 2 frames longer than Mario's `HDive` |
| 1862 | `TDive` | 1297 | 10 / 10 | Identical |
| 1863 | `RDive` | 1380 | 10 / 10 | Scripts identical, but places rocket timeline **1365 instead of 1374** (§4.2) |
| 1861 | `Hfrontflip`, `Rfrontflip`, `Tfrontflip` | 1241 / 1397 / 1311 | 81 / 27 each | **Differs**: one sprite with three sections; no WingCap dive branch; Luigi voice (§4.3) |
| 1874 | `hurt1` | 1436 | 107 / 107 | Differs only in the death voice (§4.8) |
| 1883 | `hurt2` | 1447 | 81 / 81 | Differs only in the death voice (§4.8) |
| 1892 | `hurt3` | 1455 | 70 / 70 | Differs only in the death voice (§4.8) |
| 1895 (+1894) | `land` | 1466 (+1465) | 1 / 1, 8 / 8 | Identical |
| 1903 | `EJump` | 1470 | 21 / 21 | Identical |
| 1913 | `Sleep` | 1475 | 32 / 31 | Same scripts (Mario-named snore sounds); `attack = false` on 32 instead of 31 |
| 1932 | `Run` | 1478 | 87 / 87 | Identical |
| 1934 | `Ground` | 1480 | 43 / 43 | Identical |
| 1957 | `Lava` | 1485 | 22 / 8 | **Rewritten** (§4.5) |
| 1969 (+1966/1967/1968) | `SlingStar` | 1501 (+1498/1499/1500) | 46 / 46 | Identical |
| 1971 (+1970) | `Flying` | 1510 (+1509) | 4 / 4 | Identical (but no `body` instance, §2.2) |
| 1974 | `Sign` | 1512 | 1 / 1 | No scripts |
| 1979 | `Talk` | 1528 | 123 / 123 | Identical |
| 1980 | `bosscinema` | 1529 | 25 / 385 | Identical script (pause-aware `play()`); 360 frames shorter |
| 1998 | `Door` | 1547 | 42 / 42 | **Differs**: no `Skipturn` shortcut (§4.9) |
| 2018 | `FrontDoor` | 1567 | 42 / 42 | Identical |
| 2020 | `FarDoor` | 1568 | 36 / 36 | Identical |
| 2021 | `WarpPipe` | 1571 | 47 / 47 | **Differs**: sound on the music channel (§4.9) |
| 2022 | `BigDoor` | 1572 | 100 / 100 | Identical |
| 2026 | `Painting` | 1579 | 68 / 68 | Identical |
| 2044 | `DiveSpin` | 1614 | 102 / 102 | **Differs**: no camera zoom, wrap constant, no pause handler (§4.10) |
| 2046 | `Item` | 1647 | 31 / 31 | **Differs**: closed with Space instead of Z (§4.9) |
| 2047 | `Key` | 1648 | 14 / 14 | **Differs**: no timeout fallback (§4.9) |
| 2072 | `ExitPainting` | 1707 | 252 / 255 | Same scripts; frames 164+ are 3 earlier |
| 2084 | `Faint` | 1728 | 108 / 32 | **Rewritten** (§4.11) |
| shared | `Shell` 1507, `Squish` 1580, `grabbed` 1585, `JumpSpin` 1637, `UnlockDoor` 1657, `Drown` 1717, `Respawn` 1731, spray 1182, rocket 1365, Rfrontflip water 1396/1395 | same ids | - | Same sprite as Mario. Luigi therefore uses the Mario-named sounds "Mario-Squish" (1580), "mario-drown" and "Mario - Mamamiamoan" (1717) |

Mario-named sounds also appear in Luigi-only copies: "Mario - Snore1/2" (1913), "mario-goodnews"
(1830, 2072), "mario-solongbowser" (2044). Whether these samples are a Mario voice is not checked here.

## 4. Differences in detail

### 4.1 Triple jump `frontflip` (1797 vs 1118) and backflip (1792 vs 1113)

Frontflip, `src/as/DefineSprite_1797/`:

- **Extra lift.** On frames 1-2 each handler call does `yspeed -= gravity/5` (`frame_1/DoAction.as:5`). From
  frame 3, `count = 1` and each call does `yspeed -= gravity/5/count; count += 0.1`
  (`frame_3/DoAction.as:1,6-7`). Mario's sprite adds no lift (`src/as/DefineSprite_1118/frame_1/DoAction.as`,
  `frame_3`). Summed over the 2 + 39 calls before frame 42: about 3.66 px/f of extra upward speed (g = 1),
  front-loaded (0.2 px/f at first, 0.04 at the end). **Measured:** the lift is applied once per frame
  (per-frame `yspeed` change differs from Mario's by -0.199, -0.199, -0.180, -0.165, -0.152…), and the
  apex is 159 px against Mario's 121 px. The earlier ~176 px estimate added Up-held gravity, which
  flips don't get.
- **Longer state**: 42 frames vs 30; `attack = false` on frame 42 (`frame_42/DoAction.as:1`).
  WingCap switches to `Flying` on frame 21 instead of frame 10 (`frame_21/DoAction.as:1-4`).
- **Down never gives `Flying`**: Mario's Down branch checks WingCap first and enters `Flying`
  (`src/as/DefineSprite_1118/frame_3/DoAction.as:12-17`). Luigi's always gives `Dive` with the dive impulse
  (`frame_3/DoAction.as:11-24`).
- **Dive voice**: "Luigi - Yah!"/"Yuh!" at random instead of "Mario-Dive" (`frame_3/DoAction.as:25-36`).
- **Check order**: Luigi tests Z (ground pound) **before** the landing test (`:38-48`); Mario tests
  landing first (`src/as/DefineSprite_1118/frame_3/DoAction.as:34-44`). So if Z is pressed on the frame Luigi
  lands, the landing test runs after it and sets `attack = false`. Mario in the same case ends up with `attack = true, attackFrame = "Ground"`.

Backflip, `src/as/DefineSprite_1792/` (31 frames vs 22):

- Frames 1 and 4 are identical to 1113.
- The dive / ground-pound window opens on frame 13 instead of 15 (`frame_13/DoAction.as`). The only change in
  that script is the random Luigi dive voice (`:22-33`); Mario's backflip dive is silent
  (`src/as/DefineSprite_1113/frame_15/DoAction.as`).
- `attack = false` on frame 28 (`frame_28/DoAction.as:1`), and again on frame 31 (`frame_31/DoAction.as:1`).
  Frame 31 is probably never reached, because the engine changes the animation as soon as `attack`
  is false (hypothesis). Mario clears on frame 22.

### 4.2 Rocket dive `RDive` (1863 places 1365, Mario's 1380 places 1374)

The dive script of 1863 is the same as 1103/1380. The difference is the rocket timeline inside it:
Luigi's `RDive` uses **1365**, the standing/air rocket (depth 9 of 1863). Mario's uses **1374**, the dive rocket
(depth 2 of 1380). Placement data; scripts:

| | Mario `RDive` (1374) | Luigi `RDive` (1365) |
|---|---|---|
| Charge frames | 1-24, committed from 25, blast on 31 (`src/as/DefineSprite_1374/frame_25`, `frame_31`) | 1-9, committed from 10, blast on 16 (`src/as/DefineSprite_1365/frame_10`, `frame_16`) |
| Blast | along the nozzle: `yspeed -= sin(DiveRot)*25`, `xspeed -+= cos(DiveRot)*25` (`src/as/DefineSprite_1374/frame_31/DoAction.as:4-12`) | straight up: `yspeed = min(-25 + max(yspeed/3,0), yspeed)` (`src/as/DefineSprite_1365/frame_16/DoAction.as:4`) |
| After blast | `sin/cos(DiveRot)/3` per frame (`:13-29`) | `yspeed -= 0.5` (+25/45 in water). Raw Right/Left keys give `xspeed +-= 0.7` and `Char._rotation +-= 5` (`:5-25`) |
| Charge memory | `_parent._parent.chargeframe` = `charClip.chargeframe`, shared with `R1`..`R4` | `_parent.chargeframe` = a variable on the dive sprite 1863 itself (`src/as/DefineSprite_1365/frame_1/DoAction.as:2,16`) |
| Pause | ignores `playpause` | stops while `playpause` (`frame_1/DoAction.as:5`) |

So Luigi's rocket dive charges in about 15 frames instead of 30 and always blasts upward, not along the dive. Its charge does not carry over between
`R1`..`R4` and `RDive`. Entering `RDive` runs `gotoAndStop(undefined)` on the new 1365 (hypothesis: it stays on frame 1).
`Rfrontflip` and `Rswim` are the same as Mario: they place 1396 (with 1395) and 1365 at the same depth in the tree.

### 4.3 FLUDD front flip (1861 vs 1241 / 1311 / 1397)

`src/as/DefineSprite_1861/` is 81 frames: H section 1-27 (water clip 1239), label `R` 28-54 (1396), label
`T` 55-81 (1310). Frame 1 jumps to `R` or `T` from `Fluddpow` (`frame_1/DoAction.as:14-23`). In each
section, frame +2 installs the control handler (`frame_3`, `frame_30`, `frame_57`), frame +19 the WingCap
switch (`frame_20`, `47`, `74`), and frame +26 `attack = false` (`frame_27`, `54`, `81`). Compared with Mario's 27-frame sprites:

- The WingCap `Flying` switch is on section frame 20 instead of 10 (`src/as/DefineSprite_1241/frame_10/DoAction.as`).
- Same handler changes as §4.1: no WingCap branch on Down, the Luigi dive voice, and Z tested before
  landing (`frame_3/DoAction.as:10-47`; Mario `src/as/DefineSprite_1241/frame_3/DoAction.as:10-46`).
- **No extra lift**: unlike 1797, the FLUDD flip does not change `yspeed`.
- Mario's 1397 names its water clip `waterclip`. Its frame-1 handler rotates `waterclip`, but its frame-3 handler
  rotates `water` (`src/as/DefineSprite_1397/frame_1/DoAction.as:6`, `frame_3/DoAction.as:6`), so after
  frame 3 Mario's rocket water clip is not rotated (hypothesis). Luigi's R section names it `water`, so it keeps rotating.
- `DiveRot = frame._rotation + 90` is the same in both, so nozzle physics are the same.

### 4.4 Spin (1811 vs 1139)

When the spin runs out (`speed <= 5` on ground or `<= 3` in air), Luigi sets `Char.attack = false`
unconditionally (`src/as/DefineSprite_1811/frame_1/DoAction.as:37-40`). Mario does it only if
`attackFrame == "Spin" && attack == true`, and also clears `attackFrame = ""`
(`src/as/DefineSprite_1139/frame_1/DoAction.as:37-44`). Luigi therefore leaves `attackFrame == "Spin"`
after a spin ends. He can also cancel a state that another object set during that frame, before the
animation changed (hypothesis; not observed). 1811 is identical to Mario's unreachable spare spin sprites
1256/1328/1414 (whole-file comparison), so it may be an older version of 1139 (hypothesis).

### 4.5 Lava (1957 vs 1485)

Entry is the same engine code for both: `MarioHit(3,20,…)`, `yspeed = min(-16, yspeed)`, state `Lava`
(`src/as/frame_4/DoAction.as:944-963`). The state sprite is different:

| | Mario 1485 | Luigi 1957 |
|---|---|---|
| Sound | "mario-fire" (`:1-4`) | "Luigi - Cry" (`src/as/DefineSprite_1957/frame_1/DoAction.as:1-4`) |
| `hurtfallcount = 0` each frame | yes (`src/as/DefineSprite_1485/frame_1/DoAction.as:11`) | no |
| Drift toward facing | same formula, every frame | same (`:11-18`) |
| Air control (1/20 strength) | every frame (`:21-40`) | only while `air` (`:19-41`) |
| Rising lift | `-g/2` before the first ground touch, `-g/3` before the second (`:41-48`) | `-g/2` whenever rising in air (`:42-49`) |
| Ground contact | **bounce**: `yspeed = yspeed/3 - (7 - 1.5*groundcount)`, push toward 5 px/f (`:49-62`) | **runs**: no bounce. Facing follows Left/Right. Up: `yspeed = yspeed/2 - jumpspeed/1.5` (-7.33). Accel in facing direction (`:58-115`) |
| End | 2 ground touches with `yspeed > -3`, 300 f, or water (`:63-66`) | 113 f (`count++ > 112`), water, or **Puddle** (`:116-119`) |
| Animation | loop from label `repeat` (5) (`frame_8`) | rise frame 4 / fall frame 5 in air, ground loop from 6 to `repeat` (6) (`:44-57`, `frame_22`) |

Luigi's ground acceleration (`:81-114`) is asymmetric. Facing right (`_xscale < 0`) on normal ground it adds
`walkspeed*1.2` = 1.44 px/f with no divisor. Facing left it subtracts `1.44 / slowdowncount`. On Ice and
Puddle both directions use `1.44 / slowdowncount / IceAccel|PuddleAccel`. `slowdowncount` starts at 1
on the sprite (`:6`). The increment `slowdowncount += 0.05` (`:83`) is unqualified inside
`tellTarget(_root.Course.Char)`, but the divisions read `this.slowdowncount` (register `this` in the P-code,
`src/pcode/DefineSprite_1957/frame_1/DoAction.pcode`). Which object the increment writes to is not established.
If it writes `Char.slowdowncount`, the sprite's divisor stays 1 and the asymmetry only matters on
Ice/Puddle (hypothesis).

Luigi lands with `yspeed > -3` while running. If that point is still Lava, the engine hits him again (3 HP, `blink`
reset to 0 first) and throws him up again, same as Mario (`src/as/frame_4/DoAction.as:944-952`).

### 4.6 Walk cycle and idle (1766 / 1851 vs 1093 / 1215; 1748 vs 1075)

- **Animation speed**: `frame += xspeed * 1.5` instead of `xspeed` (`src/as/DefineSprite_1766/frame_1/DoAction.as:8`;
  `src/as/DefineSprite_1093/frame_1/DoAction.as:7`). The two footsteps per cycle therefore come 1.5x as
  often at the same speed. The Ice correction `frame -= xspeed/2` is unchanged (`:31`), so on ice Luigi's
  cycle runs at `xspeed` against Mario's `xspeed/2`. Only the animation and step sounds change; `xspeed` itself does not.
- **Step sound**: Luigi builds a new `Sound(this)` on the walk sprite per step, with `_root.StepSound`,
  `MarioVolume` and pan from `Char._x` (`:19-27`). Mario calls `_root.playWalkSound()` (`:18`), which reuses
  `_root.walksound` (`src/as/frame_3/DoAction.as:570-586`). The pan and volume rules are the same.
- 1851 (Luigi's nozzle walk) has the same two changes compared with 1215/1284/1355 (`src/as/DefineSprite_1851/frame_1/DoAction.as:8,19-27`).
- **Idle**: after 92 still frames, label `Idle` (81) places 1748 for Luigi and 1075 for Mario. Label `Idle2` (82, `CharHP <= 3`)
  places 1765 / 1092, which are identical. 1748 is 171 frames and has no voice clips; frame 171 sets
  `attackFrame = "Sleep"` (`src/as/DefineSprite_1748/frame_171/DoAction.as:1-2`). Mario's 1075 is 978 frames,
  with "Mario - Letsgo", "Mmmm", "Hmm", "Imtired", "Yawn" on frames 385/528/635/833/908 and `Sleep` at 978.
  So Luigi falls asleep after about 92 + 171 = 263 still frames; Mario takes 92 + 978 = 1070.
  (Note: [player.md §6.4](player.md#64-walking) attributes the 12-repeat loop to `Idle`. Placement data shows that
  loop (1092) is on `Idle2`, and `Idle` is the long clip 1075.)

### 4.7 `swim1` (1818 vs 1144)

`_parent.yspeed > 0` → frame 1, `> 1` → frame 2 (unreachable after the first test), else frame 3
(`src/as/DefineSprite_1818/frame_1/DoAction.as:3-14`). Mario: `> 0` → 1, else 2. `_parent` is
`charClip`, whose `yspeed` is never set ([player.md Q5](player.md#10-open-questions)), so Luigi probably always shows frame 3
(hypothesis). This is visual only.

### 4.8 Death voices in `hurt1/2/3` (1874, 1883, 1892)

The only change: `randomnum = random(2) + 1; attachSound("Luigi - Mamamia" + randomnum)` instead of
"Mario - Mamamiamoan" (`src/as/DefineSprite_1874/frame_67/DoAction.as:2-3`,
`src/as/DefineSprite_1883/frame_41/DoAction.as:2-3`, `src/as/DefineSprite_1892/frame_30/DoAction.as:2-3`).
The linkages "Luigi - Mamamia1/2" exist (`data/sounds.csv` 7361, 7362).

### 4.9 Doors, pipes, items, keys

- **Door (1998)**: frame 1 has only the handler (keep `PauseGame` false, clamp `yspeed >= 0`)
  (`src/as/DefineSprite_1998/frame_1/DoAction.as:1-5`). Mario's 1547 also checks
  `_parent.Skipturn` and jumps to frame 5 (skipping the turn-around) and resets it
  (`src/as/DefineSprite_1547/frame_1/DoAction.as:6-10`). `Skipturn` is set by the shared `UnlockDoor` sprite
  (`src/as/DefineSprite_1657/frame_1/DoAction.as:5`). Luigi always plays the full door animation after unlocking a
  door, and `charClip.Skipturn` stays true.
- **WarpPipe (2021)**: plays "WarpPipe" on `_root.bgsong` at `BgVolume`
  (`src/as/DefineSprite_2021/frame_15/DoAction.as:1-3`). Mario uses a local `Sound(this)` at `MarioVolume`
  (`src/as/DefineSprite_1571/frame_15/DoAction.as:4-7`). `bgsong` is the music object, so Luigi's pipe sound replaces the
  current course music and follows the music volume setting (hypothesis on the audible result).
- **Item (2046)**: frame 16 shows `_root.heldItemMessage` and holds `playpause`. Frame 21 waits for a key,
  then `StopMessage()`. Frame 26 releases `playpause`, frame 31 clears `attack`. Luigi's key is
  **`KeySPACE()`** (Space or C); Mario's is `KeyZ()` (`src/as/DefineSprite_2046/frame_21/DoAction.as:5`,
  `src/as/DefineSprite_1647/frame_21/DoAction.as:5`).
- **Key (2047)**: frame 1 waits until `bgsong.position > 1.3 s`, then plays. Frame 2 zooms out until the song is
  within 0.1 s of its end, then calls `Blackout()`. Frame 14 sets `newstar` and calls `ReturnToCastle()`
  (`src/as/DefineSprite_2047/frame_1/DoAction.as:9`, `frame_2/DoAction.as:9`, `frame_14/DoAction.as:1-2`).
  Mario's 1648 also has a frame-count fallback, `othertime > 92` and `othertime > 276`
  (`src/as/DefineSprite_1648/frame_1/DoAction.as:5,10-11`, `frame_2/DoAction.as:3,10-11`). Without it,
  Luigi's key cutscene depends on `bgsong` reporting progress. If `position` stops advancing (e.g. no
  music playing), it would never end (hypothesis).

### 4.10 Bowser swing `DiveSpin` (2044 vs 1614)

- No camera zoom: Mario eases `CameraZoom` toward `100 - speed/2` (`src/as/DefineSprite_1614/frame_1/DoAction.as:7-14`);
  Luigi's handler starts directly with the Bowser lines (`src/as/DefineSprite_2044/frame_1/DoAction.as:7`).
- Animation wrap `frame -= 80` instead of `79` (`:15-18` vs `:23-26`). The release-angle test (`frame < 20 ||
  frame > 70`) uses this frame, so release directions differ slightly at high speed (hypothesis).
- No frame-81 script: Mario installs a pause-aware `play()` handler after the throw (`src/as/DefineSprite_1614/frame_81/DoAction.as`).
  Luigi's throw animation keeps playing during `PauseGame`.
- `JumpSpin` is the shared sprite 1637.

### 4.11 `Faint` (2084 vs 1728)

Mario's 1728 jumps straight to label `nes` (frame 31). That frame stops the music, plays "Mario-Fall" and attaches
`MarioDeathGFX`, which jumps off screen and calls `LifeLost` at 60 f ([player.md §6.15](player.md#615-other-states-brief),
`src/as/DefineSprite_1728/frame_1/DoAction.as:1`, `frame_31/DoAction.as:1-8`). Luigi's 2084 (108 frames)
only keeps `PauseGame = false` (`src/as/DefineSprite_2084/frame_1/DoAction.as:1-4`), plays its own faint
animation in place, calls `Blackout()` on frame 96 and `LifeLost()` on frame 108
(`frame_96/DoAction.as:1`, `frame_108/DoAction.as:1-3`). Differences:

- No `bgsong.stop()` and no "Mario-Fall". The only death voice is the "Luigi - Faint" played by `MarioHit` when HP
  reaches 0 (`src/as/frame_3/DoAction_3.as:40-45`). A faint that does not come from `MarioHit` therefore has no voice
  (hypothesis on which sources exist; see [player.md §9](player.md#9-damage-and-health)).
- No death-jump GFX. The life is lost at 108 f instead of 60 f.
- Mario's dead frames 2-30 ("Mario-Faint", then `Respawn`) have no Luigi counterpart.

## 5. Open questions

1. *(Resolved: measured)* **Handler-call count for 1797's lift**: one call per frame; apex 159 px
   (ingame-probe `physics-lab`, Flash Player and Ruffle).
2. **`slowdowncount` in 1957** (§4.5): which object does the unqualified write inside `tellTarget` go to,
   given that the reads use `this`? This decides whether Luigi's lava run slows down.
3. **`RDive` charge memory** (§4.2): confirm that `gotoAndStop(undefined)` leaves 1365 on frame 1. Also check
   whether 1365's `Char._rotation` steering is visible during a dive.
4. **Instance-name effects** (§2.2): confirm that Luigi does not blink in `hurt3`/`Rswim1` and that enemies
   cannot touch him through `charClip.body` while `Flying`.
5. **Key cutscene without music** (§4.9): does muting music (`MuteBGMusic`) freeze `bgsong.position`
   and hang Luigi's key cutscene?
6. **Spin `attackFrame` residue** (§4.4): does any code read `attackFrame == "Spin"` while `attack == false`?
7. Are 1811 and Mario's spares 1256/1328/1414 an older spin version? Nothing in the code dates them.
