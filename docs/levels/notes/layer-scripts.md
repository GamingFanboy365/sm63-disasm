# Course layer scripts (frame `DoAction`s on `<id><Layer>` sprites)

Scope: the 262 frame scripts that sit on the course layer sprites themselves (`<id>BackGFX`,
`<id>FrontGFX`, `<id>Platforms`, `<id>BPlatforms`, `<id>CamEdge`, `<id>Edge`, `<id>Water`, `<id>Ice`,
`<id>Lava`, `<id>Puddle`), plus three library clips with layer-like names that matched the same list
(`LDWater`, `MovingCloudsBackground`, `M1-Background`). Scripts on objects placed *inside* the
layers (clip events, NPCs, switches) are covered by [world-8.md](world-8.md),
[world-9.md](world-9.md), [worlds-1-7-castle-mini.md](worlds-1-7-castle-mini.md) and the per-course
placement lists `docs/levels/<course>.md`.

Background that this note relies on, and does not repeat:

- **Layer model, `StartChar`, `changecourse`, `DoorTrasition`, `MoveAllPlats`, music table** —
  [input-flow-audio.md §3, §5, §6](../../engine/input-flow-audio.md). All layers share one origin,
  so `Char._x - <Layer>._x` (or `- CamEdge._x`, or `- _X` inside a layer) is the player's level x.
- **Directional wipes and the `warpframe` handshake** —
  [hud-ui.md §12.1](../../engine/hud-ui.md#121-directional-wipes-74677491).
- **Area-name banner `AreaTextClipF(txt, frame)`** — [hud-ui.md §7.4](../../engine/hud-ui.md); the
  second argument has no visible effect.
- **Handler order** — [player.md §2.3](../../engine/player.md): every layer's `onEnterFrame` runs
  *before* `_root.onEnterFrame` (`CharCode`) in the same frame (layers are script-created clips).
  `CharCode` resets `Camcenter`, `Camspeed`, `MaxCamspeed` and `nullCam` at the end of every frame
  (`src/as/frame_3/DoAction.as:433-436`), so a layer that wants a camera override must write it
  every frame, which is what the scripts below do.
- **Bosses/cutscenes** reached from these layers — [bosses-cutscenes.md](../../engine/bosses-cutscenes.md).

How a layer script runs: `StartChar` attaches the layer at frame 1; frame-1 code runs, then the
timeline plays until a `stop()`/`gotoAndStop()`. Most `BackGFX` sprites have 2–4 frames with the
course logic on the last one (frames 1–2 usually hold only placements). Every respawn
(`ReviveMario` → `StartChar`, [input-flow-audio.md §7.2](../../engine/input-flow-audio.md)) rebuilds
the layers, so all of these scripts re-run after a death.

Notation: `fN` = timeline frame N. `Xl` = `_root.Course.Char._x - _root.Course.CamEdge._x` (player
level x); `Yl` = `_root.Course.Char._y - _root.Course.BackGFX._y` (or `- _Y` inside BackGFX). In
`changecourse` argument lists `(b,c,d,e)` is (camera x, camera y, player x, player y) in level
coordinates ([input-flow-audio.md §5.3](../../engine/input-flow-audio.md)). Line numbers are
`src/as/<path>:<line>`.

---------------------------------------------------------------------------

## 1. Classification

The 262 scripts were grouped by MD5 of the decompiled text and by diffing every script against the
warp template (§3). Counts:

| Group | Scripts | Section |
|---|---:|---|
| Trivial: `stop();` only | 40 | §2 |
| Trivial: `_visible = false;` only | 29 | §2 |
| Trivial: empty `DoAction` (P-code is empty too) | 10 | §2 |
| **Edge-warp template** (`warpN.hitTest` → out-wipe → `warpframe` → `changecourse`) | 82 | §3 |
| Area set-up lines (area text, star id, FLUDD lock, counters) without logic | 34 | §4 |
| Flag-gated frame selectors (show the layer variant that matches game state) | 31 | §5 |
| Secret-course star preview pan | 3 (1 also in §3) | §6 |
| Bowser arena driver (8-E2-2, 8-E5-4, 8-16) | 7 | §7 |
| Bird-chirp ambience (stand-alone) | 4 | §8 |
| Individual scripts | 23 | §9 |

(Some scripts are listed under two headings; the CSV counts each script once.)

---------------------------------------------------------------------------

## 2. Trivial scripts

- **`stop();` (40)** — freezes a multi-frame layer on its current frame. Listed by sprite and frame:
  `CastleWater` f2, `C-1BackGFX` f4, `C-7FrontGFX` f1, `C-13Platforms` f1, `1-4FrontGFX` f3,
  `1-4CamEdge` f1, `1-4Edge` f1, `4-5BackGFX` f3, `5-1FrontGFX` f1, `5-2FrontGFX` f2, `5-8BackGFX` f3,
  `7-4FrontGFX` f3, `8-2BackGFX` f3, `8-3BackGFX` f3, `8-4BackGFX` f3, `8-5BackGFX` f3, `8-6BackGFX` f3,
  `8-8BackGFX` f3, `8-9BackGFX` f3, `8-11BackGFX` f3, `8-12FrontGFX` f1, `8-12Platforms` f1,
  `8-E3-1FrontGFX` f3, `8-E2-1FrontGFX` f1, `8-E2-2BackGFX` f110, `8-E5-4BackGFX` f110, `9-02Water` f2,
  `9-07CamEdge` f1, `9-07FrontGFX` f1, `9-07Platforms` f1, `9-08CamEdge` f1, `9-08FrontGFX` f1,
  `9-08Platforms` f1, `9-08Lava` f1, `BC-2BackGFX` f3 (`DoAction_2`, next to the template), `M1-2BackGFX` f3,
  `M2-1Platforms` f2, `M2-3BackGFX` f3, `M2-3FrontGFX` f2, `4-10FrontGFX` f1. The later frames of
  these layers are reached by other code (bosses, switches, NPCs), e.g. the 8-12 robot calls
  `BackGFX.nextFrame()` (`src/as/DefineSprite_5689/frame_1/DoAction.as:88-89`) and Kamek sends
  `9-07BackGFX` to f4–f6 (`src/as/DefineSprite_6708/frame_2/DoAction.as:3`).
- **`_visible = false;` (29)** — hides the art of a surface-type mask. `hitTest(x, y, true)` ignores
  `_visible`, so the mask still works. On `Lava` and `Platforms` layers it is redundant because
  `StartChar` already attaches those with `_visible:false` (`src/as/frame_3/DoAction.as:51,56`).
  Members: `K-2Ice`, `2-1Ice`, `2-2Ice`, `2-2AIce`, `2-3Ice`, `2-4Ice`, `2-4Lava`, `3-5Water`,
  `3-8Water`, `4-10Puddle`, `5-1Lava`, `5-2Lava`, `5-6Lava`, `7-5Ice`, `7-2Ice`, `8-1Lava`, `8-6Ice`,
  `8-14Ice`, `8-E1-1Ice`, `8-E5-3Ice`, `9-04Ice`, `9-10-2Water`, `9-10-2Lava`, `9-03-2Platforms`,
  `M1-1Puddle`, `M1-2Ice`, `M2-1Puddle`, `M2-2Puddle`, `M2-3Ice` (all f1).
- **`_alpha = 0;` (2)** — same idea for `C-7Ice` f1 and `C-7Water` f1
  (`src/as/DefineSprite_3011_C-7Ice/frame_1/DoAction.as:1`, `DefineSprite_3020_C-7Water/frame_1/DoAction.as:1`).
- **Empty (10)** — the `DoAction` tag holds no actions (the P-code file is 0 bytes too):
  `CastleWater` f1, `C-8Water` f1, `1-4BackGFX` f3 `DoAction_2`, `2-3BackGFX` f1, `3-3Water` f1,
  `4-10Water` f1, `8-E1-1Water` f1, `8-E1-2Water` f1, `M2-1Water` f1, `M2-2Water` f1.

---------------------------------------------------------------------------

## 3. The edge-warp template (82 scripts)

### 3.1 Canonical form

Shortest member, `src/as/DefineSprite_5227_7-4BackGFX/frame_3/DoAction.as:1-29`:

```actionscript
stop();
_root.warpframe = false;                                   // (1) reset the handshake
onEnterFrame = function() {
   if(this.warp1.hitTest(_root.Course.Char.charClip.feet)) {  // (2) trigger zone
      _root.Course.Char.attack = true;                     // (3) freeze the player
      _root.Course.Char.xspeed = 0;  _root.Course.Char.yspeed = 0;
      _root.Course.Char.attackFrame = "none";
      warp = true;  warpnum = 1;                           // (4) latch which exit
   }
   if(warp == true && _root.warpframe == false) {
      if(warpnum == 1) _root.attachMovie("righttransition", ...);  // (5) out-wipe, once
      warp = false;
   }
   if(_root.warpframe == true) {
      if(warpnum == 1) _root.changecourse("righttransition2","7-3",-266,-80,-266,-80); // (6)
   }
};
```

| Field | Meaning | Engine code that reads/writes it |
|---|---|---|
| `warpN` | Instance names of invisible `TriggerBox` (#864) clips placed in the same layer. Their positions are in `docs/levels/<course>.md`. | [level-objects.md §9.1](../../engine/level-objects.md#91-triggerbox-864) |
| `charClip.feet` / `charClip.body` | Which player hit box must overlap the zone. 3 scripts use `body` (5-7, 9-03, 9-03-D). | [level-objects.md §1.2](../../engine/level-objects.md#12-hit-boxes-and-what-is-tested-on-mario) |
| `attack = true`, `attackFrame = "none"` | Freezes the player: the engine zeroes `xspeed` and sets `yspeed = -gravity` every frame for `"none"` (`src/as/frame_4/DoAction.as:1316-1325`), and `"none"` also blocks lava damage (`:944`) and the HP-0 death check (`:1200`). | `frame_4/DoAction.as` |
| `warp`, `warpnum` | Timeline-local latch on the layer; `warpnum` selects the branch in both later blocks. Once set, `warpnum` is never cleared. | — |
| out-wipe (`righttransition`, `lefttransition`, `uptransition`, `downtransition`) | Attached to `_root` at stage centre. On its f16 (f15 for `down`) it sets `_root.warpframe = true`, then removes itself. | `DefineSprite_7470_righttransition/frame_16/DoAction.as:1` etc., [hud-ui.md §12.1](../../engine/hud-ui.md) |
| `_root.warpframe` | Handshake flag. Reset on load by the template, set by the out-wipe, read by the template. `RemoveCourse` does **not** remove wipes or reset the flag (`src/as/frame_3/DoAction_3.as:415-426`). | — |
| `changecourse(t, id, b, c, d, e [, true])` | `RemoveCourse` + `StartChar(id, b, c, d, e, 100, CurrentPlayer, Fluddpow, t, e7)`; `t` is the in-wipe linkage, the 7th argument `true` restarts the area's own music. | `src/as/frame_3/DoAction_3.as:536-550`, `src/as/frame_3/DoAction.as:156-213` |

Optional extras seen in the branches: `StopBGsong()` (silence until the next music start;
`frame_3/DoAction_3.as:173-179`), `Restartcoins()` (clears every `coindata*` array and zeroes coins,
red coins, silver stars, power-ups, `SaveFludd*`, sets `CharHP = WaterHP = 8`;
`src/as/frame_2/DoAction.as:572-700`), `Fluddpow = ""` / `RestartFludd()` (no nozzle in the
destination; `frame_2/DoAction.as:702-708`), `PaintingSound()` ("enter-painting" on the BGM channel;
`frame_3/DoAction_3.as:157-164`), `BossCheckpoint = false`, and the Hazy-Maze music swap
`HazymazeCaveSongChange(n)` (`frame_3/DoAction_3.as:298-339`: 1 = "HazyMazeCave-Haze",
otherwise "HazyMazeCave-Rock", resumed at the current song position).

### 3.2 Variants

| Variant | Difference | Members |
|---|---|---|
| A. canonical | as above, possibly with set-up lines before `onEnterFrame` (§4) | 62 scripts (all not listed below) |
| A′. `if/else if/else` chains | the last `warpnum` is served by a bare `else` in both blocks (catch-all) | 1-4, 3-1, 3-2, 3-4, 3-5, 3-7, 5-1 |
| A″. extra trigger condition | `&& yspeed <= 0 / < 0 / < -3 / > 0` (one-way vertical warps), `&& Star[39]`, `&& Star[41]`, `&& (BowserKey2 \|\| CheatCastleUnlock)` | see table §3.3 |
| B. **castle-room form: no `warp = false`** | the out-wipe is attached again on every frame until `warpframe` becomes true (≈16 stacked wipes) | C-1 f1, C-2, C-3, C-5, C-6, C-7, C-8, C-4H, C-9, C-10, C-11, C-12, C-4-SC1, 5-7, 9-03, 9-03-D (16) |
| C. **no `warpframe` reset** in the sprite | the handshake keeps its stale value | C-6, C-7, C-8, C-4H, C-11, C-12, C-4-SC1, 5-7 (C-5 resets in a separate f1 script) |
| D. delayed/nested | template wrapped in another handler | C-1 f1 (inside the height-tier handler, only after `count++ > 4`; §9), 1-5 f1 (installed after the star pan; §6) |
| E. no final `stop()` on the last frame | the layer loops and re-runs the template frame | C-4H f3, 9-03-D f3 (§10 bug 5) |

### 3.3 Per-course warp table

Columns: warp number and its `hitTest` line; out-wipe → in-wipe; destination and `(b,c,d,e)`;
"♪" = `changecourse(..., true)` (area music restarts); extra actions; line of the
`changecourse`/exit call. "–" = no such branch.

| Layer (sprite, frame) | # | Zone | Wipes | Destination `(b,c,d,e)` | ♪ | Conditions / extra actions | Exit line |
|---|---|---|---|---|---|---|---|
| **Castle** `2432` f3 | 1 | `warp1` :41 | left → left2 | 8-E1-2-2 (964,-783,964,-783) | ♪ | only if `Star[39]` (tutorial star) | :75 |
| | 2 | `warp2` :50 | right → right2 | K-1 (0,0,0,0) | ♪ | `Fluddpow=""`; `Restartcoins()` | :81 |
| **C-1** `2565` f1 | 1 | `warp1` :28 | right → right2 | C-4H (160,-170,160,-170) | | variant B, D | :61 |
| | 2 | `warp2` :37 | up → up2 | C-13 (950,-50,950,-50) | | | :65 |
| **C-2** `2653` f2 | 1 | `warp1` :5 | right → right2 | C-3 (0,0,-390,-110) | | variant B | :38 |
| | 2 | `warp2` :14 | right → right2 | C-10 (400,0,-525,-475) | | | :42 |
| **C-3** `2859` f4 | 1 | `warp1` :5 | left → left2 | C-2 (-150,0,270,-225) | | variant B | :38 |
| | 2 | `warp2` :14 | down → down2 | C-8 (-37,0,-37,-550) | | | :42 |
| **C-5** `2939` f2 | 1 | `warp1` :9 | down → down2 | 8-E2-1 (0,0,0,0) | ♪ | `Fluddpow=""`; `StopBGsong()`; `Restartcoins()`; variant B. Also: standing on `box` plays `Platforms.trapdoor` and `BackGFX.trapdoorgfx` (:4-8) | :45 |
| | 2 | `warp2` :18 | left → left2 | C-4-SC1 (350,-170,350,-170) | | | :49 |
| **C-6** `2961` f3 | 1 | `warp1` :4 | right → right2 | C-4-SC1 (-120,-170,-120,-170) | | variants B, C | :24 |
| **C-O** `2975` f3 | 1 | `warp1` :18 | left → left2 | 9-07 (0,0,0,0) | ♪ | `RestartFludd()`; `BossCheckpoint=false`. Also bird chirps (§8) | :54 |
| | 2 | `warp2` :27 | right → – | – | | dead: no `warp2` is placed and the exit branch is empty (:55-57) | – |
| **C-7** `3007` f2 | 1 | `warp1` :6 | `PaintingSound` + up → up2 | 9-05 (0,0,0,0) | ♪ | `Fluddpow=""`; `StopBGsong()`; `Restartcoins()`; variants B, C | :43 |
| | 2 | **none** | `PaintingSound` + right → right2 | 9-03 (0,0,0,0) | ♪ | dead: `warp2` is placed (f2, (685.5,-14.1)) but never hit-tested (§10 bug 3). After the handler: `Star[46]` → `nextFrame()` else `stop()` (:54-61) | :50 |
| **C-8** `3115` f2 | 1 | `warp1` :4 | down → down2 | 9-06 (0,0,0,0) | ♪ | `StopBGsong()` only; variants B, C | :38 |
| | 2 | `warp2` :13 | up → up2 | C-3 (100,0,-250,0) | | | :42 |
| **C-4H** `3131` f3 | 1 | `warp1` :4 | left → left2 | C-1 (700,-250,700,-250) | | variants B, C, E; sets `Starnamenum=0` (:1) | :42 |
| | 2 | `warp2` :13 | `PaintingSound` + left → left2 | 9-03 (-50,-80,-50,-80) | ♪ | `Fluddpow=""`; `Restartcoins()` | :48 |
| **C-9** `3143` f3 | 1 | `warp1` :6 | left → left2 | C-10 (-360,-355,-360,-355) | | variant B; `Starnamenum=0` (:3) | :26 |
| **C-10** `3171` f4 | 1 | `warp1` :8 | left → left2 | C-2 (-150,0,270,-425) | | only if `BowserKey2 \|\| CheatCastleUnlock`; variant B | :77 |
| | 2 | `warp2` :17 | down → down2 | C-9 (90,0,-90,-390) | | | :81 |
| | 3 | `warp3` :26 | `PaintingSound` + left → left2 | 9-10 (0,-230,0,-230) | ♪ | `Fluddpow=""`; `Restartcoins()`; `StopBGsong()` | :88 |
| | 4 | `warp4` :35 | `PaintingSound` + down → down2 | 9-03-2 (-270,-990,-270,-990) | ♪ | same | :95 |
| **C-11** `3190` f3 | 1 | `warp1` :4 | up → – | root `KamekBattle2` + `RemoveCourse()` | | `Fluddpow=""`; `StopBGsong()`; `BossCheckpoint=false`; variants B, C ([bosses-cutscenes.md §4.4](../../engine/bosses-cutscenes.md)) | :27-28 |
| **C-12** `3221` f2 | 1 | `warp1` :7 | `PaintingSound` + up → up2 | 9-11 (-560,-160,-560,-160) | ♪ | `Fluddpow=""`; `StopBGsong()`; `Restartcoins()`; variants B, C | :35 |
| **C-4-SC1** `3265` f3 | 1 | `warp1` :4 | right → right2 | C-5 (-590,-230,-590,-230) | | variants B, C | :37 |
| | 2 | `warp2` :13 | left → left2 | C-6 (480,-100,480,-100) | | | :41 |
| **K-1** `3431` f3 | 1 | `warp1` :6 | up → up2 | K-2 (0,0,0,0) | | | :27 |
| **K-2** `3531` f3 | 1 | `warp1` :5 | right → right2 | K-3 (200,0,0,0) | | | :26 |
| **1-1** `3609` f3 | 1 | `warp1` :7 | right → right2 | 1-2 (200,0,0,0) | | | :41 |
| | 2 | `warp2` :16 | up → up2 | 1-3 (−1800+Xl, −200, −1800+Xl, 0) | | only if `yspeed <= 0` | :45 |
| **1-3** `3619` f4 | 1 | `warp1` :5 | down → down2 | 1-1 (2000+Xl, −100, 2000+Xl, −300) | | | :39 |
| | 2 | `warp2` :14 | right → right2 | 1-2 (0,-200,0,-320) | | | :43 |
| **1-2** `3674` f2 | 1 | `warp1` :7 | left → left2 | 1-1 (1800,0,2100,0) | | `BombF()` is called first every frame (§9) | :54 |
| | 2 | `warp2` :16 | right → right2 | 1-4 (200,0,0,0) | | | :58 |
| | 3 | `warp3` :25 | left → left2 | 1-3 (0,-200,0,0) | | | :62 |
| **1-4** `3711` f3 | 1 | `warp1` :6 | left → left2 | 1-2 (2100,-150,2100,-150) | | variant A′ | :40 |
| | 2 (`else`) | `warp2` :15 | right → right2 | 1-5 (100,0,0,0) | ♪ | `StopBGsong()` | :45 |
| **1-5** `3928` f1 | 1 | `warp1` :30 | left → left2 | 1-4 (1950,-650,1950,-650) | ♪ | installed only after the star pan (§6) | :51 |
| **2-1** `3969` f3 | 1 | `warp1` :5 | left → left2 | 2-4 (0,0,0,0) | | then `gotoAndStop(Starnum+2)` (:47) | :39 |
| | 2 | `warp2` :14 | right → right2 | 2-2 (0,0,0,0) | | | :43 |
| **2-2** `3999` f3 | 1 | `warp1` :5 | left → left2 | 2-1 (2000,-330,2000,-330) | | | :39 |
| | 2 | `warp2` :14 | right → right2 | 2-2A (0,0,0,0) | | | :43 |
| **2-2A** `4024` f3 | 1 | `warp1` :5 | left → left2 | 2-2 (1660,-16,1660,-16) | | | :52 |
| | 2 | `warp2` :14 | right → right2 | 2-3 (0,0,0,0) | | | :56 |
| | 3 | `warp3` :23 | left → left2 | 2-5 (140,-700,140,-700) | | | :60 |
| **2-3** `4050` f3 | 1 | `warp1` :5 | left → left2 | 2-2A (1900,-320,1900,-320) | | | :39 |
| | 2 | `warp2` :14 | right → right2 | 2-4 (-2380,-160,-2380,-160) | | | :43 |
| **2-4** `4093` f3 | 1 | `warp1` :5 | left → left2 | 2-3 (1920,-50,1920,-50) | | | :39 |
| | 2 | `warp2` :14 | right → right2 | 2-1 (-1320,-26,-1320,-26) | | | :43 |
| **3-1** `4171` f3 | 1 | `warp1` :6 | right → right2 | 3-2 (0,0,0,0) | | variant A′; the out-wipe chain tests `warpnum == 1` twice (:35,:39), harmless because every branch attaches `righttransition` | :53 |
| | 2 | `warp2` :15 | right → right2 | 3-4 (0,0,0,0) | | | :57 |
| | 3 (`else`) | `warp3` :24 | right → right2 | 3-2 (0,550,0,550) | | | :61 |
| **3-2** `4205` f4 | 1 | `warp1` :5 | left → left2 | 3-1 (1760,860,1760,860) | | variant A′ | :104 |
| | 2 | `warp2` :14 | left → left2 | 3-1 (1800,1400,1800,1400) | | | :108 |
| | 3 | `warp3` :23 | left → left2 | 3-5 (0,0,0,0) | | | :112 |
| | 4 | `warp4` :32 | up → up2 | 3-4 (Xl,450,Xl,450) | | | :116 |
| | 5 | `warp5` :41 | right → right2 | 3-3 (0,0,0,0) | | | :120 |
| | 6 | `warp6` :50 | right → right2 | 3-7 (0,0,0,0) | | | :124 |
| | 7 (`else`) | `warp7` :59 | right → right2 | 3-7 (0,370,0,370) | | | :128 |
| **3-4** `4222` f4 | 1 | `warp1` :5 | left → left2 | 3-1 (1650,-170,1650,-170) | | variant A′ | :52 |
| | 2 | `warp2` :14 | down → down2 | 3-2 (Xl,-350,Xl,-350) | | | :56 |
| | 3 (`else`) | `warp3` :23 | right → right2 | 3-3 (0,-850,0,-850) | | | :60 |
| **3-5** `4262` f2 | 1 | `warp1` :5 | left → left2 | 3-2 (0,1875,0,1875) | | variant A′ | :39 |
| | 2 (`else`) | `warp2` :14 | down → down2 | 3-6 (0,0,0,0) | | clears `Invincible/Metal/Invisible/PowerTimer`; `HazymazeCaveSongChange(1)` (Haze) | :48 |
| **3-3** `4292` f2 | 1 | `warp1` :6 | left → left2 | 3-4 (2350,30,2350,30) | | plus depth-based music (§9) | :53 |
| | 2 | `warp2` :15 | left → left2 | 3-2 (2350,-70,2350,-70) | | | :57 |
| | 3 | `warp3` :24 | left → left2 | 3-8 (0,0,0,0) | ♪ | | :61 |
| **3-6** `4311` f2 | 1 | `warp1` :5 | up → up2 | 3-5 (-1725,200,-1725,200) | | clears power-ups; `HazymazeCaveSongChange(0)` (Rock) | :31 |
| **3-7** `4331` f2 | 1 | `warp1` :5 | left → left2 | 3-2 (500,1420,500,1420) | | variant A′ | :52 |
| | 2 | `warp2` :14 | left → left2 | 3-2 (500,1780,500,1780) | | | :56 |
| | 3 (`else`) | `warp3` :23 | up → up2 | 3-2 (2120,0,2120,0) | | | :60 |
| **4-3** `4395` f3 | 1 | `warp1` :14 | down → down2 | 4-10 (350,-600,350,-600) | | preceded by the switch-count frame jump (§5) | :35 |
| **4-4** `4414` f3 | 1 | `warp1` :22 | down → down2 | 4-10 (-1350,-600,-1350,-600) | | preceded by the crank sound (§9) | :43 |
| **5-1** `4678` f3 | 1 | `warp1` :6 | right → right2 | 5-2 (0, Yl−160, 0, Yl−160) | | variant A′; then `gotoAndStop(Starnum+2)` (:65) | :53 |
| | 2 | `warp2` :15 | right → **up2** | 5-9 (0,0,0,0) | ♪ | does **not** clear `Fluddpow` (5-7's route does) | :57 |
| | 3 (`else`) | `warp3` :24 | left → left2 | 5-3 (0, Yl−160, 0, Yl−160) | | | :61 |
| **5-2** `4717` f3 | 1 | `warp1` :5 | left → left2 | 5-1 (3450, Yl+140, 3450, Yl+140) | | | :52 |
| | 2 | `warp2` :14 | right → right2 | 5-4 (-1470,-20,-1470,-20) | | | :56 |
| | 3 | `warp3` :23 | left → left2 | 5-3 (0,0,0,0) | | dead: no `warp3` placed | :60 |
| **5-3** `4749` f3 | 1 | `warp1` :5 | left → left2 | 5-4 (1765, Yl, 1765, Yl) | | | :52 |
| | 2 | `warp2` :14 | right → right2 | 5-1 (−280, Yl+160, −280, Yl+160) | | | :56 |
| | 3 | `warp3` :23 | left → left2 | 5-3 (0,0,0,0) — itself | | dead: no `warp3` placed | :60 |
| **5-4** `4789` f3 | 1 | `warp1` :5 | left → left2 | 5-2 (2100,-24,2100,-24) | | | :52 |
| | 2 | `warp2` :14 | right → right2 | 5-3 (−2670, Yl−20, −2670, Yl−20) | | | :56 |
| | 3 | `warp3` :23 | left → left2 | 5-3 (0,0,0,0) | | dead: no `warp3` placed | :60 |
| **5-5** `4838` f3 | 1 | `warp1` :22 | up → up2 | 5-6 (0,0,0,0) | | plus quality drop and FLUDD drain (§9) | :43 |
| **5-6** `4857` f3 | 1 | `warp1` :9 | up → up2 | 5-4 (75,-775,75,-775) | ♪ | also sets `L5VolErupt = true` (:11) and drains FLUDD water 50/frame (:5-8) | :31 |
| **5-7** `4875` f3 | 1 | `warp1` (`body`) :4 | left → left2 | 5-9 (0,0,0,0) | ♪ | `Fluddpow=""`; variants B, C | :25 |
| **6-1-2** `4947` f4 | 1 | `warp1` :6 | down → down2 | 6-1 (`Cha._x−_X`, −550, same, −550) | | **typo `_root.Course.Cha`** (§10 bug 1) | :79 |
| | 2 | `warp2` :15 | **up** → **right2** | 6-2 (2490,-740,2490,-740) | | | :83 |
| | 3 | `warp3` :24 | right → right2 | 6-2 (0,-765,0,-765) | | | :87 |
| | 4 | `warp4` :33 | left → left2 | 6-3 (0,0,0,0) | | | :91 |
| | 5 | `warp5` :42 | up → up2 | 6-4 (−1400+Xl, 350, −1400+Xl, 350) | | only if `yspeed < -3` | :95 |
| **6-2** `4979` f3 | 1 | `warp1` :5 | left → **right2** | 6-1 (2125,-120,2125,-120) | | | :78 |
| | 2 | `warp2` :14 | right → right2 | 6-1-2 (-205,-120,-205,-120) | | | :82 |
| | 3 | `warp3` :23 | left → **right2** | 6-1-2 (2177,-200,2177,-200) | | | :86 |
| | 4 | `warp4` :32 | up → up2 | 6-3 (**100, −1400+Xl**, 100, −1400+Xl) | | only if `yspeed < -3`; **x/y swapped** (§10 bug 2) | :90 |
| | 5 | `warp5` :41 | right → right2 | 6-6 (0,0,0,0) | | | :94 |
| **6-1** `4999` f3 | 1 | `warp1` :6 | right → right2 | 6-2 (0,0,0,0) | | | :40 |
| | 2 | `warp2` :15 | up → up2 | 6-1-2 (Xl,120,Xl,120) | | `Xl` written as `Char._x − _X` | :44 |
| **6-4** `5045` f4 | 1 | `warp1` :5 | right → right2 | 6-3 (-1860,-670,-1860,-670) | | | :39 |
| | 2 | `warp2` :14 | down → down2 | 6-1-2 (1400+Xl, −800, 1400+Xl, −800) | | only if `yspeed > 0` | :43 |
| **6-3** `5080` f4 | 1 | `warp1` :5 | right → right2 | 6-1-2 (-145,-710,-145,-710) | | | :61 |
| | 2 | `warp2` :14 | left → left2 | 6-4 (0,0,0,0) | | | :65 |
| | 3 | `warp3` :23 | down → down2 | 6-2 (1400+Xl, −1100, 1400+Xl, −1100) | | | :69 |
| | 4 | `warp4` :32 | – | – | | dead: hit-tested but not placed and no branch | – |
| **7-1** `5161` f3 | 1 | `warp1` :6 | right → right2 | 7-2 (0,0,0,0) | | | :79 |
| | 2 | `warp2` :15 | right → right2 | 7-2 (0,850,0,850) | | | :83 |
| | 3 | `warp3` :24 | left → left2 | 7-5 (0,0,0,0) | | | :87 |
| | 4 | `warp4` :33 | up → up2 | 7-3 (0,70,0,70) | | | :91 |
| | 5 | `warp5` :42 | up → up2 | 7-5 (0,0,0,0) | | dead: no `warp5` placed | :95 |
| **7-5** `5174` f3 | 1 | `warp1` :5 | right → right2 | 7-1 (-900,-560,-900,-560) | | | :26 |
| **7-2** `5199` f3 | 1 | `warp1` :5 | left → left2 | 7-1 (1330,-710,1330,-710) | | | :39 |
| | 2 | `warp2` :14 | left → left2 | 7-1 (1310,40,1310,40) | | | :43 |
| **7-3** `5217` f3 | 1 | `warp1` :5 | left → left2 | 7-4 (0,0,0,0) | | | :39 |
| | 2 | `warp2` :14 | down → down2 | 7-1 (-450,-2200,-450,-2200) | | | :43 |
| **7-4** `5227` f3 | 1 | `warp1` :5 | right → right2 | 7-3 (-266,-80,-266,-80) | | | :26 |
| **8-10** `5532` f3 | 1 | `warp1` :5 | up → up2 | 8-10-b (500,-10,500,-10) | | only if `yspeed < 0` | :26 |
| **8-10-b** `5553` f4 | 1 | `warp1` :5 | down → down2 | 8-10 (500,-1450,500,-1450) | | only if `yspeed > 0` | :26 |
| **8-12** `5583` f2 | 1 | `warp1` :5 | up → (StarIn) | `DoorTrasition("8-13")` → 8-13 (0,0,0,0) ♪ | | door key at `frame_3/DoAction_3.as:1151-1154` | :26 |
| **8-13** `5725` f3 | 1 | `warp1` :5 | up → up2 | 8-14 (0,0,0,0) | | only if `yspeed < 0` | :26 |
| **8-14** `5739` f3 | 1 | `warp1` :5 | up → up2 | 8-15 (0,0,0,0) | | only if `yspeed < 0` | :26 |
| **8-15** `5750` f3 | 1 | `warp1` :5 | up → – | root `BowserBattle3` + `RemoveCourse()` | | only if `yspeed < 0` | :26-27 |
| **8-E1-1** `6280` f3 | 1 | `warp1` :6 | right → right2 | 8-E1-1-2 (0,0,0,0) | | | :40 |
| | 2 | `warp2` :15 | right → right2 | 8-E2-1 (0,0,0,0) | | `warp2` is placed only on f4, which no script reaches (§11 Q5) | :44 |
| **8-E1-1-2** `6304` f3 | 1 | `warp1` :5 | left → left2 | 8-E1-1 (1760,-20,1760,-20) | | | :39 |
| | 2 | `warp2` :14 | right → right2 | 8-E1-2 (0,0,0,0) | | | :43 |
| **8-E1-2** `6322` f3 | 1 | `warp1` :5 | left → left2 | 8-E1-1-2 (1730,-30,1730,-30) | | | :39 |
| | 2 | `warp2` :14 | right → right2 | 8-E1-2-2 (0,0,0,0) | | | :43 |
| **8-E1-2-2** `6339` f3 | 1 | `warp1` :5 | left → left2 | 8-E1-2 (1840,-170,1840,-170) | | | :52 |
| | 2 | `warp2` :14 | right → right2 | 8-E3-1 (-200,0,-200,0) | | `warp2` is placed on f5, reached only when `Star[39]` and `Star[41]` (:67-74) | :56 |
| | 3 | `warp3` :23 | down → down2 | 8-E1-2 (X,−450,X,−450) | | freeze uses `attackFrame="Idle"` (not frozen: the player keeps falling during the wipe); `X = clamp(2000+Xl, 400, 1800)` (:60-62) | :63 |
| **8-E3-1** `6351` f5 | 1 | `warp1` :6 | right → right2 | 8-E3-2 (0,0,0,0) | | | :40 |
| | 2 | `warp2` :15 | left → left2 | 8-E1-2-2 (1030,-730,1030,-730) | ♪ | only if `Star[41]` | :44 |
| **8-E3-2** `6364` f3 | 1 | `warp1` :5 | left → left2 | 8-E3-1 (2820,-340,2820,-340) | | | :26 |
| **8-E5-1** `6431` f3 | 1 | `warp1` :7 | up → up2 | 8-E5-2 (1115,127,1115,127) | | | :28 |
| **8-E5-2** `6444` f3 | 1 | `warp1` :8 | up → up2 | 8-E5-3 (-1500,180,-1500,180) | | also forces `StartClip` to (1000,40) (:3-4) | :42 |
| | 2 | `warp2` :17 | down → down2 | 8-E5-1 (375,-650,375,-650) | | | :46 |
| **8-E5-3** `6458` f3 | 1 | `warp1` :6 | down → StarIn | 8-E5-4 (0,-200,0,-200) | ♪ | `Fluddpow=""` | :41 |
| | 2 | `warp2` :15 | down → StarIn | 8-E5-2 (-960,-400,-960,-400) | | | :45 |
| **9-03** `6541` f4 | 1 | `warp1` (`body`) :7 | right → right2 | 9-03-D (0,0,0,0) | | variant B | :27 |
| **9-03-D** `6561` f3 | 1 | `warp1` (`body`) :4 | right → right2 | 9-03 (1100,500,1100,500) | | variants B, E | :24 |
| **9-07** `6739` f3 | 1 | `warp1` :6 | left → left2 | C-O (970,-30,970,-30) | ♪ | f4 sets `onEnterFrame = null` (fight start; §4) | :27 |
| **9-10** `6797` f3 | 1 | `warp1` :6 | left → left2 | 9-10-2 (101,0,0,0) | | | :66 |
| | 2 | `warp2` :15 | left → left2 | 9-10-2 (-700,-255,-700,-255) | | | :70 |
| | 3 | `warp3` :24 | left → left2 | 9-10-2 (-835,-965,-835,-965) | | | :74 |
| | 4 | `warp4` :33 | up → up2 | 9-10-2 (700,-1500,700,-1500) | | | :78 |
| **9-10-2** `6813` f4 | 1 | `warp1` :5 | right → right2 | 9-10 (20,378,20,378) | | | :65 |
| | 2 | `warp2` :14 | right → right2 | 9-10 (-550,125,-550,125) | | | :69 |
| | 3 | `warp3` :23 | right → right2 | 9-10 (-563,-589,-563,-589) | | | :73 |
| | 4 | `warp4` :32 | **right** → **down2** | 9-10 (545,-950,545,-950) | | | :77 |
| **9-03-2** `6835` f4 | 1 | `warp1` :8 | right → right2 | **8-E5-2** (0,0,0,0) | ♪ | 8-E5-2 then sets `Starnamenum = 42` (§11 Q6) | :29 |
| **BC-1** `6892` f3 | 1 | `warp1` :5 | left → left2 | BC-2 (0,0,0,0) | | | :26 |
| **BC-2** `6931` f3 | 1 | `warp1` :5 | left → left2 | BC-3 (0,0,0,0) | | | :26 |
| **BC-3** `6996` f3 | 1 | `warp1` :5 | up → – | root `Credits` + `RemoveCourse()` | | only if `yspeed < 0` | :26-27 |
| **M2-1** `7072` f3 | 1 | `warp1` :6 | left → left2 | M2-2 (200, Yl, 200, Yl) | | | :40 |
| | 2 | `warp2` :15 | down → down2 | M2-3 (0,75,0,75) | ♪ | | :44 |
| **M2-2** `7086` f3 | 1 | `warp1` :6 | right → right2 | M2-1 (−120, Yl, −120, Yl) | | | :27 |
| **M3-1** `7176` f3 | 1 | `warp1` :6 | up → up2 | M3-2 (0,0,0,0) | | | :27 |
| **M3-2** `7213` f4 | 1 | `warp1` :5 | **down** → **up2** | M3-1 (640,-950,640,-950) | | | :39 |
| | 2 | `warp2` :14 | up → up2 | M3-3 (Xl,0,Xl,0) | | | :43 |
| **M3-3** `7233` f4 | 1 | `warp1` :5 | down → down2 | M3-2 (Xl,−1600,Xl,−1600) | | | :26 |

Observations from the table:

- **Seamless vertical/horizontal joins.** Exits that carry `Xl`/`Yl` keep the player's position
  along the seam: 1-1 ↔ 1-3, 3-2 ↔ 3-4, 5-1/5-2/5-3/5-4, 6-1-2 ↔ 6-4, 6-3 → 6-2, M2-1 ↔ M2-2,
  M3-2 ↔ M3-3. The one-way conditions on `yspeed` stop a player who falls back through an "up"
  strip (or rises through a "down" strip) from bouncing straight back.
- **Offset pairs are not always inverse.** 1-1 → 1-3 maps x → x−1800, 1-3 → 1-1 maps x → x+2000,
  so one round trip moves the player 200 px right (`DefineSprite_3609_1-1BackGFX/frame_3/DoAction.as:45`,
  `DefineSprite_3619_1-3BackGFX/frame_4/DoAction.as:39`). 6-1-2 ↔ 6-4 (−1400/+1400) is exact.
  The 1-1/1-3 drift may be deliberate, to land clear of the up-strip (hypothesis).
- **Camera vs player start.** Several entries put the camera ahead of the player, e.g. 1-1 → 1-2,
  1-2 → 1-4, K-2 → K-3 `(200,0,0,0)`, 1-4 → 1-5 `(100,0,0,0)`, 9-10 → 9-10-2 `(101,0,0,0)`, and the castle
  rooms (C-2 → C-3 `(0,0,-390,-110)`). The camera then eases towards the player on the first frames.
- **Wipe direction mismatches** (out-wipe and in-wipe of different directions; cosmetic):
  5-1 #2, 6-1-2 #2, 6-2 #1 and #3, 9-10-2 #4, M3-2 #1. 8-E5-3 uses an iris (`StarIn`) as the in-wipe for
  both exits, and 8-12 goes through `DoorTrasition`, which also uses `StarIn`.
- **The `else` catch-alls (variant A′)** fire on *any* `warpframe == true`, even with `warpnum`
  undefined. That is safe only because each of these sprites resets `warpframe` on the same frame that
  installs the handler and no variant-B straggler wipe (§10 bug 4) can still be running when they load.

---------------------------------------------------------------------------

## 4. Area set-up lines (no logic)

These scripts (or the prefix lines of a template script) set `_root` state once when the area is
built. Effects of the variables:

- `Starnamenum` — the star being attempted. Main and mini courses get it from the course-select
  screens; secret, trap and tutorial areas set it themselves. It gates the area banner: `StartChar`
  sets `AreaTextAppear` only when `Starnamenum == 0` (`src/as/frame_3/DoAction.as:4-7`), and
  `AreaTextClip` removes itself unless `AreaTextAppear` is set, then clears it
  (`src/as/DefineSprite_7544_AreaTextClip/frame_1/DoAction.as:9-16`). Inside a star course only the
  first banner is shown; hub rooms (`Starnamenum = 0`) show theirs every time.
- `Playinglevel = 0` — the "hub" slot ([input-flow-audio.md §5.2](../../engine/input-flow-audio.md)).
- `CanSwitchFludd = false` — disables the nozzle-change key for this area (`src/as/frame_4/DoAction.as:49`).
  `StartChar` sets it back to `true` for every new area (`src/as/frame_3/DoAction.as:124`).
- `SaveFluddH/R/T`, `Fluddpow` — nozzle availability and current nozzle ([input-flow-audio.md §2.3](../../engine/input-flow-audio.md)).

| Area | Script | Lines | Effect |
|---|---|---|---|
| Castle | `DefineSprite_2432_CastleBackGFX/frame_1/DoAction.as` | 1-10 | `StopBGsong()`, `Fluddpow=""` (twice, :2 and :7), `Restartcoins()`, `SaveFluddH/R/T=false`, `Playinglevel=0`, `Starnamenum=0`, banner "Castle Grounds: Outside the Castle" (35). The rest is the tint (§9). |
| C-1 | `DefineSprite_2565_C-1BackGFX/frame_1/DoAction.as` | 2,4,5 | banner "Inside the Castle: Main Hall"; `warpframe=false`; `Starnamenum=0` |
| C-5 | `DefineSprite_2939_C-5BackGFX/frame_1/DoAction.as` | 1 | `warpframe=false` (for the f2 template) |
| C-6 | `DefineSprite_2961_C-6BackGFX/frame_1/DoAction.as` | 1 | banner "Inside the Castle: Hall Staircase" |
| C-O | `DefineSprite_2975_C-OBackGFX/frame_1/DoAction.as` | 1 | banner "Castle Grounds: Backyard" (55) |
| C-7 | `DefineSprite_3007_C-7BackGFX/frame_2/DoAction.as` | 2-3 | banner "Under the Castle: Basement" (15); `playedsound=false` |
| C-8 | `DefineSprite_3115_C-8BackGFX/frame_1/DoAction.as` | 1-2 | `C8Switch=false` (water switch state, read by `C-8Water`'s surface and the room's two `SwitchClip`s); `Starnamenum=0` |
| C-10 | `DefineSprite_3171_C-10BackGFX/frame_4/DoAction.as` | 2-5 | banner "Inside the Castle: Upper Hallway" (55); `playedsound=false`; `Starnamenum=0` |
| C-12 | `DefineSprite_3221_C-12BackGFX/frame_2/DoAction.as` | 2-4 | banner "Top of the Castle: Star Room"; `playedsound=false`; `Starnamenum=0` |
| C-13 | `DefineSprite_3253_C-13BackGFX/frame_4/DoAction.as` | 1-3 | `hit=false` (music latch, §9); banner "Top of the Castle: The Staircase"; `Starnamenum=0` |
| K-1 | `DefineSprite_3431_K-1BackGFX/frame_3/DoAction.as` | 2 | banner "The Edge of Mushroom Kingdom" (45) |
| 1-1 | `DefineSprite_3609_1-1BackGFX/frame_3/DoAction.as` | 2-3 | banner "Bob-Omb Battlefield: (Course #1)" (45); `cannonsetup=false` |
| 1-2 | `DefineSprite_3674_1-2BackGFX/frame_1/DoAction.as` | 1 | `shineappeared=false` (set true by the placed `ShineSpriteClip`, read by `BombF`, §9) |
| 1-2, 1-4 | `DefineSprite_3674_1-2BackGFX/frame_2/DoAction.as:2`, `DefineSprite_3711_1-4BackGFX/frame_3/DoAction.as:2` | | `cannonsetup=false`. No reader at layer scope: `CannonClip` and its child `#2273` use their own `cannonsetup` (`src/as/DefineSprite_2273/frame_1/DoAction.as:4`), so this is a dead variable (also in 1-1). |
| 2-1 | `DefineSprite_3969_2-1BackGFX/frame_3/DoAction.as` | 1 | banner "Snowman's Land (Course #2)" |
| 2-5 | `DefineSprite_4120_2-5BackGFX/frame_3/DoAction.as` | 1-2 | `stop()`; banner "Snowman's Land: Inside the Igloo" |
| 3-1 | `DefineSprite_4171_3-1BackGFX/frame_3/DoAction.as` | 2 | banner "Hazy Maze Cave (Course #3)" (55) |
| 3-8 | `DefineSprite_4353_3-8BackGFX/frame_2/DoAction.as` | 1 | `hit=false` — no reader (copy of 3-3's music latch, §9) |
| 4-1 | `DefineSprite_4368_4-1BackGFX/frame_2/DoAction.as` | 1-2 | `stop()`; banner "Boo's Mansion (Course #4)" (45) |
| 4-8 | `DefineSprite_4471_4-8BackGFX/frame_2/DoAction.as` | 1-2 | `CameraZoom = 80` (starts zoomed out; `StartChar` set 100), `stop()` |
| 5-1 | `DefineSprite_4678_5-1BackGFX/frame_3/DoAction.as` | 2 | banner "Lethal Lava Land (Course #5)" (35) |
| 5-5 | `DefineSprite_4838_5-5BackGFX/frame_3/DoAction.as` | 13-14 | `SwitchPL=false`; banner "Lethal Lava Land: Inside the Volcano" (45); rest in §9 |
| 5-9 | `DefineSprite_4916_5-9BackGFX/frame_3/DoAction.as` | 1-3 | `stop()`; banner "Lethal Lava Land: Secret of the Fortress"; `CanSwitchFludd=false` |
| 6-1 | `DefineSprite_4999_6-1BackGFX/frame_3/DoAction.as` | 2 | banner "Tall Tall Mountain (Course #6)" (50) |
| 6-1-2 | `DefineSprite_4947_6-1-2BackGFX/frame_4/DoAction.as` | 2 | banner "Tall Tall Mountain" — never shown (not the first area of the star) |
| 6-5 | `DefineSprite_5108_6-5BackGFX/frame_3/DoAction.as` | 1-4 | `stop()`; `CanSwitchFludd=false`; `Fluddpow=""`; banner "… Secret of the Mountainside" |
| 7-1 | `DefineSprite_5161_7-1BackGFX/frame_3/DoAction.as` | 2 | banner "Rainbow Ride: (Course #7)" |
| 7-6 | `DefineSprite_5258_7-6BackGFX/frame_3/DoAction.as` | 1-4 | `stop()`; `CanSwitchFludd=false`; `Fluddpow=""`; banner "… Secret of the Triangle Tower" |
| 8-1 | `DefineSprite_5331_8-1BackGFX/frame_3/DoAction.as` | 1-3 | `stop()`; banner "Bowser's Castle (The Final Challange)" (sic); `Starnamenum=36` |
| 8-13 | `DefineSprite_5725_8-13BackGFX/frame_1/DoAction.as` | 1-6 | `CanSwitchFludd=false`; `SaveFluddH=true`, `R/T=false`; `Fluddpow="H"`; `Playinglevel=0` |
| 8-16 | `DefineSprite_5782_8-16BackGFX/frame_2/DoAction.as` | 1-7 | `FrontGFX.defeated=false`; `CanSwitchFludd=false`; `SaveFludd*=false`; `Fluddpow=""`; `Playinglevel=0` |
| 8-E1-1, 8-E1-2-2 | `DefineSprite_6280_8-E1-1BackGFX/frame_1/DoAction.as`, `DefineSprite_6339_8-E1-2-2BackGFX/frame_1/DoAction.as` | 1 | `Starnamenum=39` |
| 8-E1-1 | `DefineSprite_6280_8-E1-1BackGFX/frame_3/DoAction.as` | 2 | banner "Mushroom Kingdom (Tutorial)" (45) |
| 8-E3-1 | `DefineSprite_6351_8-E3-1BackGFX/frame_1/DoAction.as` | 1-4 | `Playinglevel=0`; `Fluddpow=""`; `Restartcoins()`; `Starnamenum=41` (runs on every load, see §10 bug 10) |
| 8-E3-1 | `DefineSprite_6351_8-E3-1BackGFX/frame_5/DoAction.as` | 1 | banner "Outskirts of Castle Grounds (Tutorial #2)" |
| 8-E2-1 | `DefineSprite_6391_8-E2-1BackGFX/frame_3/DoAction.as` | 1-10 | `stop()`; banner "Bowser's Trap (In the Dark World)" before the first key, "Bowser's First Trap (In the Dark World)" once `BowserKey1`; `Starnamenum=40` |
| 8-E2-2, 8-E5-4 | `DefineSprite_6405_8-E2-2BackGFX/frame_2/DoAction.as`, `DefineSprite_6478_8-E5-4BackGFX/frame_2/DoAction.as` | 1-2 | `FrontGFX.defeated=false`; `CanSwitchFludd=false` |
| 8-E5-1 | `DefineSprite_6431_8-E5-1BackGFX/frame_3/DoAction.as` | 2-3 | `Starnamenum=42`; banner "Bowser's Second Trap (The Ancient Fortress)" |
| 8-E5-2, 8-E5-3 | `DefineSprite_6444_8-E5-2BackGFX/frame_3/DoAction.as:2`, `DefineSprite_6458_8-E5-3BackGFX/frame_3/DoAction.as:3` | | `Starnamenum=42` |
| 9-01 | `DefineSprite_6495_9-01BackGFX/frame_2/DoAction.as` | 1-3 | `stop()`; banner "Castle Secret Star: Secret of the Mushroom"; `Starnamenum=44` |
| 9-02 | `DefineSprite_6518_9-02BackGFX/frame_2/DoAction.as` | 1-3 | `stop()`; banner "… Tropical Island"; `Starnamenum=45` |
| 9-03 | `DefineSprite_6541_9-03BackGFX/frame_1/DoAction.as`; `frame_4/DoAction.as:2-3` | | `Starnamenum=46`; banner "… Jolly Roger Bay"; `changed=false` (no reader) |
| 9-04 | `DefineSprite_6581_9-04BackGFX/frame_3/DoAction.as` | 1-3 | `Starnamenum=47`; banner "… Frosty Fludd"; `stop()` |
| 9-05 | `DefineSprite_6596_9-05BackGFX/frame_1/DoAction.as` | 1 | `Starnamenum=48` |
| 9-06 | `DefineSprite_6622_9-06BackGFX/frame_1/DoAction.as` | 1-2 | `Starnamenum=49`; banner "… Thwomp's Castle" |
| 9-07 | `DefineSprite_6739_9-07BackGFX/frame_1/DoAction.as`; `frame_3/DoAction.as:2`; `frame_4/DoAction.as:1` | | `defeatedcount=0`, `onscreencount=0` (Kamek fight counters, read by `#6677`/`#6687` and incremented by `BombombCode`); banner "Castle Grounds Peach's Garden" (sic, no colon); f4 (set by Kamek, `DefineSprite_6708/frame_2/DoAction.as:3`) clears the warp handler, so the exit to C-O stops working once the fight starts |
| 9-08 | `DefineSprite_6777_9-08BackGFX/frame_1/DoAction.as` | 1-6 | banner "Outskirts of Bowser's Castle: Kamek's Castle"; `Starnamenum=51`; Kamek counters = 0; `stop()`; `Restartcoins()` (every load) |
| 9-10 | `DefineSprite_6797_9-10BackGFX/frame_1/DoAction.as`; `frame_3/DoAction.as:2` | | `Starnamenum=53`; banner "Castle Secret Star" |
| 9-03-2 | `DefineSprite_6835_9-03-2BackGFX/frame_4/DoAction.as` | 2-4 | `changed=false` (no reader); `Starnamenum=52`; banner "… The Cave of Empuzzlement" |
| 9-11 | `DefineSprite_6856_9-11BackGFX/frame_3/DoAction.as` | 1-3 | `Starnamenum=54`; banner "… A Galaxy of Stars"; `stop()` |
| BC-1 | `DefineSprite_6892_BC-1BackGFX/frame_1/DoAction.as` | 1-6 | `CanSwitchFludd=false`; `SaveFludd*=false`; `Fluddpow=""`; `Playinglevel=0` |
| M1-1 | `DefineSprite_7022_M1-1BackGFX/frame_3/DoAction.as` | 1-2 | `stop()`; banner "Shifting Sand Land (Mini Course #1)" |
| M2-1 | `DefineSprite_7072_M2-1BackGFX/frame_1/DoAction.as`; `frame_3/DoAction.as:2` | | banner "Wet-Dry World (Mini Course #2)" on f1, then a second banner "Wet-Dry World" on f3, which removes itself at once (`AreaTextAppear` was cleared by the first) |
| M2-2 | `DefineSprite_7086_M2-2BackGFX/frame_3/DoAction.as` | 2 | banner "Bosers Trap 2" (sic) — never shown in play, because M2-2 is never the first area of a star |
| M3-1/2/3 | `DefineSprite_7176_M3-1BackGFX/frame_1/DoAction.as`, `7213_M3-2…`, `7233_M3-3…` | 1 | `clockspeed = 1` — multiplier read by every placed `PendulumCode` (`speed = 1000*_parent.clockspeed`, e.g. `DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_242/…onClipEvent(load).as:7`) |
| M3-1 | `DefineSprite_7176_M3-1BackGFX/frame_3/DoAction.as` | 2 | banner "Tick-Tock Clock (Mini Course #3)" (38) |
| 9-07, 4-9 template frames etc. | — | | see §3.3 |

---------------------------------------------------------------------------

## 5. Flag-gated frame selectors

A layer whose frames are alternative versions of the area (doors open/closed, water drained, gates
removed). The script picks the frame from saved or per-course state. Frame 1 runs once at load;
scripts marked "polls" check every frame.

| Layer | Script | Condition → frame | Meaning / reader of the flag |
|---|---|---|---|
| `CastlePlatforms` | `DefineSprite_2454_CastlePlatforms/frame_1/DoAction.as:1-8` | polls: `TotalStars >= 63` → f3 | final collision layout of the grounds at 63 stars (f2 unused by this script) |
| `C-1Platforms` | `DefineSprite_2569_C-1Platforms/frame_1/DoAction.as:1-8` | `TotalStars >= 1` → f1, else f2 | first-star gate in the main hall |
| `C-1BPlatforms`, `C-12BPlatforms` | `DefineSprite_2571_C-1BPlatforms/frame_1/DoAction.as:1-9`, `DefineSprite_3229_C-12BPlatforms/frame_1/DoAction.as:1-9` | polls: first frame with `Char.air == false` → next frame / f2, then stops polling | the `BPlatforms` mask changes once the player has landed after entry (hypothesis: entry ledges that must not catch the player while they fall in) |
| `C-2BackGFX` (2nd script) / `C-2Platforms` | `DefineSprite_2653_C-2BackGFX/frame_2/DoAction_2.as:1-8`, `DefineSprite_2656_C-2Platforms/frame_1/DoAction.as:1-8` | `BowserKey2 \|\| CheatCastleUnlock` → BackGFX f3 / Platforms f2 | upper floor unlocked by the second Bowser key (same gate as C-10 `warp1`) |
| `C-3BackGFX` (2nd script) | `DefineSprite_2859_C-3BackGFX/frame_4/DoAction_2.as:1-8` | `(BowserKey1 && Star[50]) \|\| CheatCastleUnlock` → f5 | see §11 Q3 |
| `C-3Platforms` | `DefineSprite_2864_C-3Platforms/frame_1/DoAction.as:1-8` | `(BowserKey1 && TotalStars >= 11) \|\| CheatCastleUnlock` → f2 | different condition from its BackGFX (§11 Q3) |
| `C-4BackGFX` / `C-4Platforms` / `C-4CamEdge` | `DefineSprite_2894_C-4BackGFX/frame_1/DoAction.as:2-10`, `DefineSprite_2896_C-4Platforms/frame_1/DoAction.as:1-9`, `DefineSprite_2881_C-4CamEdge/frame_1/DoAction.as:1-8` | `TotalStarCoins >= 5 \|\| CheatCastleUnlock` → f1, else f2 | 5-star-coin gate (`TotalStarCoins` from `CalculateStarCoins`, `src/as/frame_2/DoAction.as:308-319`). BackGFX also runs the save hook (§9). |
| `C-4HPlatforms` | `DefineSprite_1020_C-4HPlatforms/frame_1/DoAction.as:1-5` | `TotalStars >= 1` → f2 | |
| `C-7Platforms` | `DefineSprite_3018_C-7Platforms/frame_1/DoAction.as:1-9` | `TotalStars < 20` → f2 | basement gate at 20 stars |
| `C-13FrontGFX` | `DefineSprite_3261_C-13FrontGFX/frame_2/DoAction.as:1-5` | `BowserKey3` → f3 | f3 holds the `InvisibleDoor` `8-12-Warp` ([input-flow-audio.md §8 Q6](../../engine/input-flow-audio.md)) |
| `C-4-SC1Platforms` / `C-4-SC1FrontGFX` | `DefineSprite_3268_C-4-SC1Platforms/frame_1/DoAction.as:1-9`, `DefineSprite_3273_C-4-SC1FrontGFX/frame_1/DoAction.as:1-9`, `frame_10/DoAction.as:1-2` | polls: `attackFrame == "Star"` for more than 4 frames → Platforms `nextFrame()`, FrontGFX `play()` to f10 (which stops and clears the handler) | the room changes after its star is collected |
| `1-2FrontGFX`, `4-10BackGFX` | `DefineSprite_3679_1-2FrontGFX/frame_1/DoAction.as:1-5`, `DefineSprite_4531_4-10BackGFX/frame_1/DoAction.as:1-5` | `Starnum == 3` → f2 | star-3 variant (same MD5) |
| `2-1BackGFX`, `5-1BackGFX` | end of the templates, `DefineSprite_3969_2-1BackGFX/frame_3/DoAction.as:47-48`, `DefineSprite_4678_5-1BackGFX/frame_3/DoAction.as:65-66` | `gotoAndStop(Starnum + 2)` | one frame per star (f3–f7) |
| `4-3BackGFX` | `DefineSprite_4395_4-3BackGFX/frame_3/DoAction.as:1-10` | `count = 1 + lvl4GreenSwitch + lvl4YellowSwitch` → f`count+3` (f4–f6) | switch state of Boo's Mansion; flags are reset by course select (`src/as/frame_11/DoAction.as:47`) and set by `SwitchClip`s (e.g. `DefineSprite_4429_4-5BackGFX/frame_1/PlaceObject3_3114_SwitchClip_193/…onClipEvent(load).as:8`) |
| `4-6BackGFX`, `4-7BackGFX`, `4-7Platforms` | `DefineSprite_4440_4-6BackGFX/frame_1/DoAction.as:1-8`, `DefineSprite_4455_4-7BackGFX/frame_1/DoAction.as:1-8`, `DefineSprite_4460_4-7Platforms/frame_1/DoAction.as:1-8` (same text) | `lvl4GreenSwitch` → f2 | green-switch blocks |
| `4-3FrontGFX`, `4-8FrontGFX` | `DefineSprite_4402_4-3FrontGFX/frame_1/DoAction.as:1-8`, `DefineSprite_4478_4-8FrontGFX/frame_1/DoAction.as:1-8` | both switches → f2 | |
| `4-7FrontGFX` | `DefineSprite_4463_4-7FrontGFX/frame_1/DoAction.as:1-13` | polls: both switches → f2 (then stops polling) | |
| `5-4FrontGFX` | `DefineSprite_4793_5-4FrontGFX/frame_3/DoAction.as:1-8` | `L5VolErupt` → f4 | erupted volcano; the flag is set by the 5-6 exit (§3.3) and reset by course select (`src/as/frame_11/DoAction.as:55`) and `#4786` |
| `8-2Platforms` | `DefineSprite_5363_8-2Platforms/frame_1/DoAction.as:1-22` | at least 2 of `lvl8keyA..D` → f2 | Bowser's-castle key gate |
| `8-E1-1Platforms` | `DefineSprite_6288_8-E1-1Platforms/frame_1/DoAction.as:1-5` | stays on f1 only if `TotalStars == 0`, not respawning, and `Char._x < _X + BackGFX._x + 5` | first-visit tutorial barrier; the test is copied from the tutorial sign, see §10 bug 11 |
| `9-05BackGFX` | `DefineSprite_6596_9-05BackGFX/frame_3/DoAction.as:1-10` | polls: `attackFrame == "Star"` → f4, then stops polling | post-star layout |
| `M1-Background` (far background of M1-1) | `DefineSprite_7014_M1-Background/frame_1/DoAction.as:1-15` | polls: `BGquality` HIGH → f1, MEDIUM → f2, else f3 | quality-dependent sky (`_root["M1-1FarBackground"]`, `src/as/frame_3/DoAction_2.as:357`) |

Camera-edge switchers (also selectors, on `CamEdge` layers; `CamEdge` bounds the camera,
[input-flow-audio.md §3.3](../../engine/input-flow-audio.md)):

| Layer | Script | Behaviour |
|---|---|---|
| `1-3CamEdge`, `8-2CamEdge` | `DefineSprite_3638_1-3CamEdge/frame_1/DoAction.as:1-11`, `DefineSprite_5371_8-2CamEdge/frame_1/DoAction.as:1-11` | polls: f2 while `attackFrame == "none"` (the warp freeze, §3.1), else f1 — the camera bounds change while a warp wipe runs (hypothesis: lets the camera follow towards the exit) |
| `4-3CamEdge`, `4-4CamEdge` | `DefineSprite_4388_4-3CamEdge/frame_1/DoAction.as:1-15`, `DefineSprite_4405_4-4CamEdge/frame_1/DoAction.as:1-15` | polls until the player is below level y −250 (`Char._y - _Y > -250`), then switches to f2 for good and from then on writes `_root.CamYchange = 35` (4-3) / `20` (4-4) every frame. Because layer handlers run before `CharCode`, that value is the vertical camera offset used in that frame's `camYspeed` (`src/as/frame_3/DoAction.as:316`). |

---------------------------------------------------------------------------

## 6. Secret-course star preview (1-5, 3-8, 4-11)

`DefineSprite_3928_1-5BackGFX/frame_1/DoAction.as:1-56`,
`DefineSprite_4353_3-8BackGFX/frame_1/DoAction.as:1-30`,
`DefineSprite_4574_4-11BackGFX/frame_1/DoAction.as:1-30` share one body:

| Ticks | Per-frame writes | Effect |
|---|---|---|
| 0–47 | `PauseGame=false`, `Camspeed=2`, `Camcenter=star`, `playpause=true` | fast camera move onto the course's shine. `star` is set by the placed `ShineSpriteClip` itself (`_parent.star = this`, e.g. `DefineSprite_3928_1-5BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_7/…onClipEvent(load).as:3`). |
| 48–149 | `PauseGame=false`, `playpause=true`, `MaxCamspeed=35`, `Camspeed=30` | `Camcenter` is back to the player, so the camera pans slowly home (≤35 px/frame) |
| 150 | `playpause=false`; `nextFrame()`; `warpframe=false` | 1-5 then installs its exit warp (§3.3); 3-8 and 4-11 clear the handler |

Prefix lines: 3-8 `Starnamenum=15`, banner "Hzy Maze Cave: Secret of the Lake" (sic, :2-3);
4-11 `Starnamenum=20`, banner "Boo's Mansion: Secret of the Library" (:2-3); 1-5 banner
"Bob-Omb Battlefield: Secret of the Mountain" (:3). 150 frames is about 4.7 s at 32 fps. Because the
script is on f1, the pan is replayed after every respawn. `playpause` is the global freeze that
objects test (e.g. `DefineSprite_3502_TippingLog/frame_1/DoAction.as:13`).

---------------------------------------------------------------------------

## 7. Bowser arena driver (8-E2-2, 8-E5-4, 8-16)

The arena BackGFX feeds the camera that Bowser's own loop uses
([bosses-cutscenes.md §3.1](../../engine/bosses-cutscenes.md)): Bowser sets
`_root.Camcenter = BackGFX.camCenter` and zooms by `BackGFX.distance`
(`src/as/DefineSprite_5910/frame_4/DoAction.as:11-20`).

| Script | Lines | Behaviour |
|---|---|---|
| `DefineSprite_6405_8-E2-2BackGFX/frame_3/DoAction.as` | 1-12 | `stop()`. Every frame: `camCenter` = point 1/3 of the way from the player to `FrontGFX.Bowser`; `distance` = player–Bowser distance. When `FrontGFX.defeated` → `play()` and drop the handler. |
| `DefineSprite_6405_8-E2-2BackGFX/frame_4/DoAction.as` | 1-5 | every frame `Camcenter = this.key`, `PauseGame=false` (camera on the key during the f4–f108 animation) |
| `DefineSprite_6405_8-E2-2BackGFX/frame_109/DoAction.as` | 1-5 | drop the handler; `Camcenter=""` (one frame; `CharCode` resets it); `PauseGame=false`; `playpause=false`; `Char.attack=false`. f110 `stop()` holds the `BowserKeyA` key. |
| `DefineSprite_6478_8-E5-4BackGFX/frame_3/DoAction.as` | 1-17 | same camera feed; when `FrontGFX.Bowser.HP <= 0` for more than 50 frames → `play()` |
| `DefineSprite_6478_8-E5-4BackGFX/frame_4/DoAction.as` | 1-7 | sets the key camera, then immediately `_root.gotoAndStop("BowserBattle2")` + `RemoveCourse()`. f109/f110 (same text as 8-E2-2) are never reached ([bosses-cutscenes.md §6 Q5](../../engine/bosses-cutscenes.md)). |
| `DefineSprite_6478_8-E5-4BackGFX/frame_109/DoAction.as` | 1-5 | unreachable copy of the 8-E2-2 f109 script |
| `DefineSprite_5782_8-16BackGFX/frame_3/DoAction.as` | 1-43 | `defeated=false`; `stop()`. Every frame: five bombs `bomb1..5` orbit the origin at radius 450, 72° apart (`rot += 0.004`), each `bombgfxN` drawn 50 px below its bomb; same `camCenter`/`distance` feed. After `Bowser.HP <= 0`, 12 frames later → root `Ending` + `RemoveCourse()`. `if(endcount == 0) {}` (:33-35) is an empty leftover. |

---------------------------------------------------------------------------

## 8. Bird-chirp ambience

Random "Birdy1"–"Birdy6" one-shots. `bnum` frames between chirps, `btype = random(6)+1`.

| Script | Interval | Volume | Notes |
|---|---|---|---|
| `DefineSprite_6286_8-E1-1FrontGFX/frame_1/DoAction.as:1-23`, `DefineSprite_6307_8-E1-1-2FrontGFX/frame_1/DoAction.as:1-23` (identical) | first 30–59, then 15–64 frames | `round(MarioVolume/5) × TotalStars/64`; × 1 with `CheatCastleRestore` | birds grow louder with stars; own `Sound` on the layer |
| `DefineSprite_6328_8-E1-2FrontGFX/frame_1/DoAction.as:1-28` | same | `round(MarioVolume/5) × round(TotalStars/64)` | §10 bug 7 |
| `DefineSprite_6607_9-05FrontGFX/frame_1/DoAction.as:1-20` | 15–64 | `round(MarioVolume/2)` on `_root.Mariosound` | handler installed only if `CreditsQuiet !== true` (9-05 is also used as a credits backdrop; `src/as/frame_3/DoAction.as:505`) |
| inside `DefineSprite_2432_CastleBackGFX/frame_3/DoAction.as:3-6,26-39` | first 30–59, then `random(50) + 73 − TotalStars` | `round(MarioVolume/2)` | only when `TotalStars > 20` |
| inside `DefineSprite_2975_C-OBackGFX/frame_3/DoAction.as:2-17` | 10–59 | `round(MarioVolume/1.5)` on `_root.Mariosound` | |

---------------------------------------------------------------------------

## 9. Individual scripts

**Castle tint** — `DefineSprite_2432_CastleBackGFX/frame_1/DoAction.as:11-29`,
`DefineSprite_2448_CastleFrontGFX/frame_1/DoAction.as:1-27`, and the first half of
`DefineSprite_2432_CastleBackGFX/frame_3/DoAction.as:9-25`. `color` starts at
`round(1.5·TotalStars) + 25` and eases by 1/7 per frame towards `1.5·TotalStars + 25`
(100 at 50 stars); `CheatCastleRestore` forces 100. The layer's `Color` transform multiplies R/G/B by
`0.5·color + 50 − |100−color|/3` %, so the grounds are grey at 0 stars and normal at 50. Above 100
(more than 50 stars) the value is pushed further (`color += 2.5·|100−color|` for the transform only),
which over-brightens the art. BackGFX f1 installs a different clamped formula
(`0.75·color + 25 − …` for red), but f3 replaces that handler two frames later, so it only shows on
the first two frames.

**C-1 main hall height tiers** — `DefineSprite_2565_C-1BackGFX/frame_1/DoAction.as:1-69`,
`DefineSprite_2587_C-1FrontGFX/frame_1/DoAction.as:1-21`. Both compute `heightlevel` 0/1/2 from
`Char._y − _Y` with hysteresis (tier 1 above −57, or above −30 when grounded; tier 2 above −82 /
−55 grounded; back to tier 1 below −50; tier 0 below −34) and show BackGFX f`heightlevel+2`,
FrontGFX f`heightlevel+1`, i.e. which balcony art is in front. BackGFX also sets
`Stats.screenfilter._alpha = round((64 − TotalStars)/4)` every frame (a darkening overlay that fades
out as stars are collected), and runs the warp template only after the first 5 frames.

**C-4 save Toad hook** — `DefineSprite_2894_C-4BackGFX/frame_1/DoAction.as:11-29`. When the Toad's
dialogue sets `_parent.SaveGame = true`
(`DefineSprite_2894_C-4BackGFX/frame_1/PlaceObject2_2543_41/…onClipEvent(load).as:101`), it attaches
`SaveMessage`, freezes the player (`attack=true`, `"Idle"`) and waits for `DoneWithHighScores`
(set by `DefineSprite_7556_SaveMessage/frame_1/DoAction.as:11`) before releasing them. The handler then
nulls itself (see §10 bug 9).

**C-4 star statue** — `DefineSprite_2902_C-4FrontGFX/frame_2/DoAction.as:1-12`. Scales the star
statue `s` to `TotalStars·100/64` % with alpha `25 + 75·TotalStars/64`, and its pedestal/glow `st` to
`68 + TotalStars/2` %. Before the tutorial star (`Star[39]`) both, and `BackGFX.s`, are hidden.

**C-13 endless stairs** — `DefineSprite_3253_C-13BackGFX/frame_4/DoAction.as:1-32`. Active while
`(TotalStars < 32 || CurrentPlayer == "Luigi") && !CheatCastleUnlock`:
- past level x 120 the music switches to "EndlessStairs-Repeat"; back below 120 it restores
  "InsidetheCastleWalls" (`StartNewMusicAndIntroNoVar`, edge-triggered by `hit`) (:8-23);
- touching `endlessbox` moves the player back 240 px left and 240 px down in level coordinates without
  any visible jump: `Char._x −= 240; Char._y += 240; MoveAllPlats(−240, 240)` (:24-29). `MoveAllPlats`
  takes (Y, X), so all layers move +240 x, −240 y while the player's screen position is unchanged.
Luigi can never climb the stairs without the cheat (by design or not, see §11 Q2).

**1-2 Bob-omb shine switch** — `DefineSprite_3674_1-2BackGFX/frame_2/DoAction.as:15-33`. Star 3
starts on f3 (:15-18). `BombF` runs at the top of every template frame. Once `SilverStars >= 5` and
the shine has appeared, it swaps f2 → f5 or f3 → f4 and sets `BombF = null`. Later calls to the null
function do nothing.

**3-3 depth music** — `DefineSprite_4292_3-3BackGFX/frame_2/DoAction.as:3,64-85`. When not paused
and no power-up music is playing (`Metal`, `Invincible`, `Invisible` all false), crossing level y
1600 swaps "HazyMazeCave-Rock" (above) and "HazyMazeCave-Haze" (below) at the same song position
(`HazymazeCaveSongChange`). `hit` starts `true`, so entering in the upper half causes no switch.

**4-2 Big Boo greeting** — `DefineSprite_1012_4-2BackGFX/frame_1/DoAction.as:1-75`. Shows f`Starnum+1`
and plays "Boo" on `_root.Mariosound`. On star 1 (or star 3) and only once per course entry
(`lvl4BooMessage`, reset by course select, `src/as/frame_11/DoAction.as:49`) it waits until the
player is grounded and idle for more than 5 frames, shows a `PlayMessage` text (star 1: "Big Boo:
Mwahaha! Welcome to my Mansion…"; star 3: "The Mansion is empty... The Shine Sprite you are looking
for must be in the Basement!…"), holds `playpause` until Z, closes it, waits 5 frames, releases the
player and calls `gotoAndStop(1)`. Going back to f1 re-runs this frame script: it jumps to
f`Starnum+1` again and plays the "Boo" laugh a second time (the message does not repeat). This may
be deliberate. Objects that exist only on the star frame are probably re-created by the round trip
(hypothesis).

**4-4 crank ambience** — `DefineSprite_4414_4-4BackGFX/frame_3/DoAction.as:1-17`. If the player is
higher than level y −500 when the area loads, it starts "crank" at `0.3·BgVolume` on
`_root.soundcrank` and restarts it on completion while the player is still that high. The check
runs only at load and in `onSoundComplete`. So the sound never starts if the player enters low, and
it stops for good the first time a loop ends while they are low.

**4-9 library book** — `DefineSprite_4498_4-9BackGFX/frame_3/DoAction.as:1-12`. Resets `warpframe`.
Touching `warp1` zeroes the player's speed once, plays `FrontGFX.book` (`LibraryBookTrapdoor` #4518)
and drops the handler. The book's own f48 then does `changecourse("StarIn","4-11",0,0,0,0,true)`
(`src/as/DefineSprite_4518/frame_48/DoAction.as:3`).

**5-5 volcano** — `DefineSprite_4838_5-5BackGFX/frame_3/DoAction.as:1-21`. With `AutoQuality` on, it
lowers `_root._quality` one step (HIGH/BEST → MEDIUM, MEDIUM → LOW) (:2-12). The HUD auto-quality
loop then reads the new quality back into `Qualitynum` and may raise it again when the frame rate is
good (`src/as/DefineSprite_822/frame_1/DoAction.as:16-70`). `SwitchPL=false` resets the
switch-platform state read by `#4842` (`src/as/DefineSprite_4842/frame_1/DoAction.as:3`). Every
unpaused frame it drains `WaterAmount` by 50 (FLUDD water boils off) (:18-21); the template follows.

**5-6 eruption launch** — `DefineSprite_4857_5-6BackGFX/frame_2/DoAction.as:1-3`: on arrival,
`Char.attack=false`, `yspeed=−11`, `_y += 20` (the player pops out of the crater). f3: the template
(§3.3), with the same water drain, and `L5VolErupt=true` when the exit is touched.

**6-6 cannon launch** — `DefineSprite_5128_6-6BackGFX/frame_1/DoAction.as:1-3` is an empty `if`
(dead). `frame_3/DoAction.as:1-10`: unless the player is respawning, it puts them in the `"Dive"`
attack at Course x −250, 50 px higher, with `yspeed=−14`, `xspeed=40` (they are shot into the area).

**8-12 arena summons** — `DefineSprite_5583_8-12BackGFX/frame_1/DoAction.as:1-38`. Set-up: `stop()`,
`Starnamenum=36`, FLUDD forced to Hover (`CanSwitchFludd=false`, `SaveFluddH=true`,
`Fluddpow="H"`), `Playinglevel=0`. Intended: every 288 unpaused frames while the boss is alive,
spawn a `KamekTriangleAttack` in FrontGFX at (0,−600) that explodes into a Goomba or Bob-omb (50/50),
and bump `_parent.onscreencount`. It never fires (§10 bug 6; already
[bosses-cutscenes.md §6 Q4](../../engine/bosses-cutscenes.md)).

**`MovingCloudsBackground`** (far background of 7-1…7-5, `src/as/frame_3/DoAction_2.as:243-251`) —
`DefineSprite_5141_MovingCloudsBackground/frame_1/DoAction.as:1-11`: scrolls `bg1`/`bg2` left 1 px
per frame and wraps every 450 px (two tiles side by side).

**`LDWater`** (level-designer water, item 38, attached into `Course.Water` with `_rotation`,
`WaterLength`, `WaterDeepness`; `src/as/frame_5/DoAction.as:1703-1706`) —
`DefineSprite_3125_LDWater/frame_1/DoAction.as:1-48` sets the defaults (deepness 400, length 500,
`polygons = round(length/10)+1`, scaled by 0.5/0.75 for LOW/MEDIUM `BGquality`, stiffness 0.3,
colour (40,128,215) at alpha 50). `frame_2/DoAction.as:1-136` is an older inline copy of the
`WaterSurface` (#827) spring simulation ([level-objects.md §7](../../engine/level-objects.md#7-watersurface-827)):
point spacing `length/polygons`, damping 0.85, a splash when Mario crosses with `|yspeed| > 5`, and a
redraw every unpaused frame with no distance culling. Differences from #827: it ignores the
`graphics` parameter, and it reads `rot` for orientation, which the designer never sets (it passes
`_rotation`), so rotated designer water always uses the horizontal splash mapping (hypothesis). It
shares #827's `mouseI` bug (§10 bug 8).

---------------------------------------------------------------------------

## 10. Bugs and defects

Each item was checked against the decompiled source, the P-code where it mattered, and the
placement data in `data/level_objects.csv`.

1. **6-1-2 → 6-1 exit uses `_root.Course.Cha`** (missing `r`) —
   `src/as/DefineSprite_4947_6-1-2BackGFX/frame_4/DoAction.as:79`. `Cha` is undefined, so both
   x arguments are `undefined − _X` = NaN, and `StartChar` places every layer and the player at NaN
   x. The intent was the seamless join that 6-1 → 6-1-2 uses (`Char._x − _X`,
   `DefineSprite_4999_6-1BackGFX/frame_3/DoAction.as:44`). What the player sees depends on how the
   player treats NaN coordinates (hypothesis: Flash ignores NaN writes, so the player lands at x≈0).
2. **6-2 → 6-3 up-exit has x and y swapped** — `DefineSprite_4979_6-2BackGFX/frame_3/DoAction.as:90`
   passes `(100, −1400+Xl, 100, −1400+Xl)`. The inverse exit 6-3 → 6-2 is
   `(1400+Xl, −1100, …)` (`DefineSprite_5080_6-3BackGFX/frame_4/DoAction.as:69`), and the analogous
   6-1-2 → 6-4 is `(−1400+Xl, 350, …)` (`DefineSprite_4947_6-1-2BackGFX/frame_4/DoAction.as:95`). As
   written, the player always enters 6-3 at x = 100, with a height that depends on where they jumped
   (−1400+Xl ranges over roughly −1600…+400 across the 6-2 `warp4` strip).
3. **C-7 `warp2` is never hit-tested** — `DefineSprite_3007_C-7BackGFX/frame_2/DoAction.as:4-14` tests
   only `warp1`, but `warp2` is placed (f2, (685.5, −14.1), `data/level_objects.csv`) and both
   later blocks have a full `warpnum == 2` branch (painting sound, right wipe, `changecourse` to 9-03,
   :26-34, :44-50). The basement route to Jolly Roger Bay is dead; 9-03 is reached only from C-4H
   `warp2`.
4. **Castle-room template without `warp = false` (variant B, 16 scripts)** — e.g.
   `DefineSprite_2653_C-2BackGFX/frame_2/DoAction.as:23-33`. While `warpframe` is false, a new
   out-wipe is attached on *every* frame, about 16 in total. `RemoveCourse` does not remove them
   (`src/as/frame_3/DoAction_3.as:415-426`), so after `changecourse` the late copies keep running over
   the new area. Each sets `warpframe = true` on its f16, after the new area's template has already
   reset it. Consequences:
   - the screen stays black for up to about 15 extra frames before the in-wipe shows (hypothesis
     from the wipe display lists in hud-ui.md §12.1);
   - the next room starts with `warpframe == true`, so its first warp skips the out-wipe and the
     `PaintingSound` and changes area immediately.
   In C-7, C-10, C-4H and C-12, `playedsound` keeps `PaintingSound` from repeating, which shows the
   repeated attach was at least noticed.
5. **Layers that loop: C-4H and 9-03-D** — the template is on the last frame (f3 of 3) without
   `stop()` (`DefineSprite_3131_C-4HBackGFX/frame_3/DoAction.as:1`,
   `DefineSprite_6561_9-03-DBackGFX/frame_3/DoAction.as:1`; `data/sprites.csv` lists 3 frames and
   script frame 3 only). The timeline cycles f1→f3. The warp zones are placed on f3 only, so they exist
   on one tick in three, and the script re-runs every third tick: it re-installs the handler and, in
   9-03-D, resets `warpframe`. The exits still work because the player stays frozen inside the zone
   and (variant B) wipes keep being attached, but the exit can be delayed and the f3-only placements
   are re-created each cycle (hypothesis on the visible effect).
6. **8-12 summon never fires** — `DefineSprite_5583_8-12BackGFX/frame_1/DoAction.as:12` reads
   `_root.Course.FrntGFX.Bowser.hp` (typo `FrntGFX`; the robot is not named `Bowser`, and the HP
   variable elsewhere is `HP`). Already listed as [bosses-cutscenes.md §6 Q4](../../engine/bosses-cutscenes.md).
7. **8-E1-2 bird volume overwritten** — `DefineSprite_6328_8-E1-2FrontGFX/frame_1/DoAction.as:7-16`
   computes `TotalStars/64` (and a dead `= 100` for the cheat), then overwrites it with
   `Math.round(TotalStars/64)`. The chirps are silent below 32 stars unless `CheatCastleRestore`
   is set, unlike the identical-looking 8-E1-1 / 8-E1-1-2 scripts, which fade in gradually.
8. **`LDWater` neighbour splash uses `mouseI`** — `DefineSprite_3125_LDWater/frame_2/DoAction.as:60-79`
   indexes `pts[mouseI ± i]` (undefined → `pts[NaN]`) instead of `marioI`, so only the centre point is
   pushed. Same bug as `WaterSurface` (#827), [level-objects.md §7](../../engine/level-objects.md#7-watersurface-827).
9. **C-4 save hook runs once per visit** — `DefineSprite_2894_C-4BackGFX/frame_1/DoAction.as:20-27`
   replaces the watcher with a one-shot handler that sets `onEnterFrame = null`. A second save
   request in the same visit sets `SaveGame = true`, but nothing reacts to it until the room is
   reloaded (likely bug; not run-tested).
10. **`Restartcoins()` in frame-1 set-up of 8-E3-1 and 9-08** —
    `DefineSprite_6351_8-E3-1BackGFX/frame_1/DoAction.as:3`,
    `DefineSprite_6777_9-08BackGFX/frame_1/DoAction.as:6`. It runs on every build of these areas,
    including the return from 8-E3-2 and every respawn. Coins, red coins and silver stars reset and
    collected coins respawn (`coindata*` cleared), and `CharHP` is refilled to 8. (The castle's own
    f1 call is harmless, because the hub has no coin state.)
11. **8-E1-1 Platforms test copied from the sign** —
    `DefineSprite_6288_8-E1-1Platforms/frame_1/DoAction.as:2` tests
    `Char._x < _X + BackGFX._x + 5`, copied from the tutorial `CodedSign`, where `_X` is the
    sign's position (`DefineSprite_6280_8-E1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_105/…onClipEvent(enterFrame).as:4`).
    On the layer, `_X` is the layer origin, so the test is "player x < 2·origin + 5". It gives the
    intended answer for the two real entries, (0,0) from the intro and (1760,…) from 8-E1-1-2, only
    because those pass the same camera and player coordinates (low impact).
12. **Dead or unreachable warp branches** (no matching instance, or no hit test):
    C-O `warp2` (hit-tested, not placed, empty exit branch; `DefineSprite_2975_C-OBackGFX/frame_3/DoAction.as:27-35,55-57`);
    5-2/5-3/5-4 `warp3` (not placed; 5-3's even targets 5-3 itself, `DefineSprite_4749_5-3BackGFX/frame_3/DoAction.as:60`);
    6-3 `warp4` (hit-tested, not placed, no branch: if it existed it would freeze the player for
    good; `DefineSprite_5080_6-3BackGFX/frame_4/DoAction.as:32-40`); 7-1 `warp5` (not placed;
    `DefineSprite_5161_7-1BackGFX/frame_3/DoAction.as:42-50,95`).
13. **Cosmetic**: wipe-direction mismatches (§3.3 observations); 3-1's duplicated
    `else if(warpnum == 1)` (`DefineSprite_4171_3-1BackGFX/frame_3/DoAction.as:39`); typos in banners
    "Hzy Maze Cave", "Challange", "Bosers Trap 2"; dead variables `cannonsetup` (1-1, 1-2, 1-4),
    `changed` (9-03, 9-03-2), `hit` (3-8 f2); empty `if` blocks in 6-6 f1 and 8-16 f3.

Side finding outside this scope (affects the camera notes in §5): `CharCode`'s vertical offset
update is an assignment, `CamYchange = (80 − CamYchange)/10` (P-code
`src/pcode/frame_3/DoAction.pcode:1434-1446`, decompiled `src/as/frame_3/DoAction.as:320,324`), not
an ease towards 80/50. The value therefore settles near 80/11 ≈ 7.3 (air) or 50/11 ≈ 4.5 (ground),
and an override such as 4-3's `35` is several times the normal offset.
[input-flow-audio.md §3.3](../../engine/input-flow-audio.md) describes it as "targets 80 / 50".

---------------------------------------------------------------------------

## 11. Open questions

1. **NaN placement (bug 1).** What does Flash Player 8 do with `attachMovie(…, {_x: NaN})` and
   `_x = NaN`: ignore the write, or use 0? This decides where the 6-1-2 → 6-1 exit lands.
2. **C-13 for Luigi.** `CurrentPlayer == "Luigi"` keeps the endless stairs active at any star count
   (`DefineSprite_3253_C-13BackGFX/frame_4/DoAction.as:6`). Is Luigi meant to be locked out of
   Bowser's castle, or should the clause be `&&`?
3. **C-3 gate mismatch.** BackGFX switches to f5 on `BowserKey1 && Star[50]` (Peach's Garden star),
   but Platforms switches on `BowserKey1 && TotalStars >= 11`
   (`DefineSprite_2859_C-3BackGFX/frame_4/DoAction_2.as:1`, `DefineSprite_2864_C-3Platforms/frame_1/DoAction.as:1`).
   Are the two frames for the same feature? What do C-3 BackGFX f5/f6 show?
4. **Inconsistent state resets on equivalent routes.** C-8 `warp1` → 9-06 calls only `StopBGsong()`,
   while the `"9-06"` warp-pipe door in the same room also clears `Fluddpow` and calls
   `Restartcoins()` (`src/as/frame_3/DoAction_3.as:1182-1186`). 5-1 `warp2` → 5-9 keeps `Fluddpow`,
   while 5-7 → 5-9 clears it (and 5-9 then locks switching). Are these deliberate?
5. **8-E1-1 f4.** `warp2` (→ 8-E2-1) is placed only on 8-E1-1 BackGFX f4, and no script found sends
   that layer past f3. Is this a cut route from the tutorial into Bowser's first trap?
6. **9-03-2 → 8-E5-2.** The Cave of Empuzzlement's exit goes into Bowser's Second Trap, which then
   overwrites `Starnamenum` 52 with 42 and forces the respawn point to (1000,40)
   (`DefineSprite_6444_8-E5-2BackGFX/frame_3/DoAction.as:2-4`). Is this an intended secret route?
7. **5-6 arrival vs respawn.** `DefineSprite_4857_5-6BackGFX/frame_2/DoAction.as:1` sets
   `Char.attack = false` one frame after load, which would end a `"Respawn"` attack started by
   `ReviveMario` early. Does that skip anything the `Respawn` state does?
8. **`C-1BPlatforms` / `C-12BPlatforms` f2.** What exactly changes in the `BPlatforms` mask after the
   first landing? (The role of `BPlatforms` itself is still
   [input-flow-audio.md §8 Q2](../../engine/input-flow-audio.md).)
9. **Bug 4/5 visuals.** Confirm at run time how long the stacked out-wipes keep the screen black,
   and whether the looping C-4H / 9-03-D layers flicker.
