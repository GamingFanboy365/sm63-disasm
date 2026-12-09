# Miscellaneous scripts, part B: the long tail

This note covers 388 script files that no other note had marked: small animation and decoration sprites,
parallax background clips, children of objects documented elsewhere, Level Designer preview leftovers,
menu leftovers, `stop()` stubs and a few one-offs. Together they belong to 159 owning sprites.

**How the owners were found.**
- `data/sprite_graph.csv` gives `placed_by`, `attached_from` and `courses` for each sprite.
- For more detail, the display lists were re-read from the SWF (frame, depth, character and instance name of every
  `PlaceObject`) into a scratch dump. Placement facts below such as "placed at frame 528, depth 95" come from that dump.
- Linkage names were checked with `grep` for `attachMovie("<name>"` and for `_root["<course>…Background"] = "<name>"`
  in `src/as/frame_3/DoAction_2.as`.

**Conventions.**
- "Pause-aware loop" means the idiom
  `onEnterFrame = function(){ if(_root.PauseGame == false) play(); else stop(); }`. Some copies also test
  `_root.playpause`. The idiom is described in [world-8.md](../levels/notes/world-8.md) ("Shared pause idiom").
- "Stub" means a frame whose whole script is `stop();`, `stop(); onEnterFrame = null;` or an empty DoAction.
  Every stub is listed once, with its owner, in §7.
- `MarioHit(damage, …, xknock, …)` is the engine hit function ([player.md](player.md)).
- **Bugs and odd code** are marked **Bug** and repeated in §8. **(hypothesis)** marks guesses.

---------------------------------------------------------------------------

## 0. Why so many sprites are "placed by #7286": the course-art library holder

Sprite **7286** (160 frames, no scripts of its own) is placed on **root frame 2** at depth 25, at (225.1, 150). Root
frame 3 removes it again (display list, same as the other root-frame-2 holders in
[hud-ui.md §2](hud-ui.md) and [boot-save-menus.md §2](boot-save-menus.md)).

**What its frames hold.**
- Its frames are labelled with course ids, in order: `Castle`, `C-1` … `C-13`, `K-1` … `K-3`, `1-1` … `9-11`,
  `BC-1` … `BC-3`, `M1-1` … `M3-3`, `linkage` (f107) and `Level1` (`data/frame_labels.csv`).
- Each labelled frame places that course's layer sprites. For example, frame 2 (`C-1`) places 2457, 2565, … .
- Unlabelled frames 97–106 hold loose assets: 5917, 5719 and `MiniMiniMeteor` 5920 at f97; `8-13BG`/`8-14BG`/`8-15BG`
  and `8-16BG` at f98.

**What actually runs.**
- Root frames 2–5 contain no `stop()` ([boot-save-menus.md §1](boot-save-menus.md)), so 7286 lives for exactly one root
  frame. It therefore only ever shows its frame 1 (`Castle`).
- Every placement on a later frame never loads. This makes the clip events on frames 40 and 124 (§6.2) and the
  9-09 frame (§6.1) dead code.

**What it is for.** The layers themselves are created at run time from their linkage names (`attachMovie`). The holder
looks like the author's level-layout sheet. It is kept in the file but never used as a level (hypothesis: an
authoring aid that also keeps the layer symbols in the export).

---------------------------------------------------------------------------

## 1. Backgrounds and parallax clips

### 1.1 Quality switches

These clips read `_root.BGquality` (set by the Options menu, default `"MEDIUM"`,
[boot-save-menus.md §8.3](boot-save-menus.md)) or `_root._quality` every frame, and pick a frame.

| Sprite | Used as | Rule | Frames | Citation |
|---|---|---|---|---|
| `5-5BG` 4825 | `5-5Background`, also `5-6Background` and the LD background (`frame_3/DoAction_2.as:224,228`, `frame_5/DoAction.as:1370`) | HIGH → 1, MEDIUM → 2, else → 3 | f1 and f2 both show art 4824; f3 removes it, so LOW shows nothing | `src/as/DefineSprite_4825_5-5BG/frame_1/DoAction.as:1-15` |
| `5-5FarBG` 4851 | `5-5FarBackground` | same rule; byte-identical script | f1–2 art 4850; f3 swaps in plain shape 84 at y 854.75, a flat fill | `src/as/DefineSprite_4851_5-5FarBG/frame_1/DoAction.as:1-15` |
| `8-1CloseBG` 5289 | `8-1`, `8-5` and `9-08CloseBackground` (`frame_3/DoAction_2.as:256,267,351`) | HIGH or MEDIUM → 1, else → 2 | f2 removes everything, so LOW drops the whole close layer | `src/as/DefineSprite_5289_8-1CloseBG/frame_1/DoAction.as:1-11` |
| `8-2CloseBG` 6245 | `8-2CloseBackground` | same as 5289 (identical script) | f2 keeps only the lava strip (570 ×8, HeatShimmer 573) | `src/as/DefineSprite_6245_8-2CloseBG/frame_1/DoAction.as:1-11` |
| 6272 | art inside `StarTintArt8E1_1Back` (#6279, [world-8.md §A.7](../levels/notes/world-8.md)), also in intro sprites 9763 and 9773 | same as 5289 (identical script) | f2 drops three art pieces | `src/as/DefineSprite_6272/frame_1/DoAction.as:1-11` |
| `8-E1-1CloseBG` 6264 | `8-E1-1` and `8-E1-1-2CloseBackground` (`frame_3/DoAction_2.as:314,317`) | HIGH or MEDIUM → 1, **else if MEDIUM → 2**, else → 3 | f2 is a lighter art set (6262/6263); f3 is empty | `src/as/DefineSprite_6264_8-E1-1CloseBG/frame_1/DoAction.as:26-37` |
| `1UpBG` 6485 | `9-01FarBackground` | HIGH or MEDIUM: scroll `m1`/`m2` | see [hud-ui.md §11](hud-ui.md) | `src/as/DefineSprite_6485_1UpBG/frame_1/DoAction.as:1-21` |
| 4833 | art in 5-5BackGFX (4838), M3-1BackGFX (7176), M3-2BackGFX (7213) and the clock close-BG 7164 | `_root._quality` HIGH or BEST → frame 1 (shape 4831, a 285 × 34 px strip, 1098 bytes); otherwise frame 2 (simplified 4832, 544 bytes) **and `onEnterFrame = null`** | — | `src/as/DefineSprite_4833/frame_1/DoAction.as:1-12` |

**Bug (6264):** the first test already accepts `"MEDIUM"`, so the `else if(_root.BGquality == "MEDIUM")` branch can
never run (`:26-33`). Frame 2, the medium-detail art, is unreachable: MEDIUM shows full detail and LOW shows nothing.
The 8-1/8-2 scripts have no such branch and use only two frames, so the 6264 branch looks like a leftover of the
three-frame 5-5 version.

**4833 quirk.** Once the player quality is below HIGH, the clip stops checking. Raising the quality again does not
restore frame 1 until the clip is re-created.

### 1.2 Rocking art in the world-8 / 9-08 parallax layers

These are the same rocking handlers as the gameplay copies in
[instance-scripts.md §10.4](../levels/notes/instance-scripts.md) ("Rocking platforms #5273, #5280, #5285"). The
load handler sets `count = 0` and `rotspeed`. The enterFrame handler adds `rotspeed` to `_rotation` and flips its sign
once `count > N`. The swing is therefore one-sided: from the authored angle to authored + `rotspeed·(N+1)` and back.
These copies sit in parallax layers, so they are decoration only.

| Owner (layer) | Child | `rotspeed` | N | Extra | Citations |
|---|---|---|---|---|---|
| 5274, inside `8-1CloseBG` at (1188.6, −80.5) | `RockingTowerArt` 5273 ×2 (d2, d5) | 0.08 | 250 | — | `src/as/DefineSprite_5274/frame_1/PlaceObject2_5273_2/CLIPACTIONRECORD onClipEvent(load).as:2-3`, `…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-7` |
| `8-1CloseBG` 5289 | `RockingBlock` 5280 (d8) | 0.09 | 210 | — | `src/as/DefineSprite_5289_8-1CloseBG/frame_1/PlaceObject2_5280_8/CLIPACTIONRECORD onClipEvent(load).as:2-3` |
| `8-1CloseBG` 5289 | `RockingPillar` 5285 d12 | 0.1 | 150 | — | `…/PlaceObject2_5285_12/CLIPACTIONRECORD onClipEvent(load).as:2-3` |
| `8-1CloseBG` 5289 | 5285 d14, d36 | 0.1 | 118 | `gotoAndPlay(70)` (offsets the pillar's 200-frame art loop) | `…/PlaceObject2_5285_14/CLIPACTIONRECORD onClipEvent(load).as:2-4` |
| `8-2CloseBG` 6245 | 5285 d24 | 0.1 | 118 | `gotoAndPlay(70)` | `src/as/DefineSprite_6245_8-2CloseBG/frame_1/PlaceObject2_5285_24/CLIPACTIONRECORD onClipEvent(load).as:2-4` |
| 6236, in `8-2MidBG` and `8-7MidBG` | 5273 d2 | 0.08 | 250 | the two 5280 copies (d7, d11) have no handlers | `src/as/DefineSprite_6236/frame_1/PlaceObject2_5273_2/CLIPACTIONRECORD onClipEvent(load).as:2-3` |
| 6236 | 5285 d5 | 0.1 | 150 | — | `src/as/DefineSprite_6236/frame_1/PlaceObject2_5285_5/CLIPACTIONRECORD onClipEvent(load).as:2-3` |
| 6753, in `9-08BackGFX` and the KamekBattle2 scene 10263 | 5280 d1 | 0.03 | 260 | with big art 6752 | `src/as/DefineSprite_6753/frame_1/PlaceObject2_5280_1/CLIPACTIONRECORD onClipEvent(load).as:2-3`, `…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-7` |

The enterFrame bodies differ only in N. 5274 d2/d5 and 6236 d2 are identical, as are 5289 d14/d36 and 6245 d24.

### 1.3 Bowser's Castle escape (BC-1, BC-2, BC-3)

Mario runs **left** while the castle collapses ([world-9.md](../levels/notes/world-9.md), "BC-1 / BC-2 / BC-3").

**Far layers `BC-1BG` 6020, `BC-2BG` 6067 and `BC-3BG` 6165** (1359, 1040 and 1241 frames).
- Frame 1 sets `nospin = true` and installs the pause-aware loop. The last frame stops
  (`src/as/DefineSprite_6020_BC-1BG/frame_1/DoAction.as:1-12`, `frame_1359/DoAction.as:1-2`; 6067 and 6165 are identical).
- Each holds the `Meteor` (5969, §1.4) on a long motion tween. `nospin` stops it from spinning, but it still publishes its
  position for the debris.
- Each also holds 4 × 5917 and 15 × `MiniMeteor` 5921.
- The tweens last 42, 33 and 39 s at 32 fps. Hypothesis: the meteor closes in during the escape.

**Close layers `BC-1CloseBG` 6025 and `BC-2CloseBG` 6089: spinning debris.** Every placement of debris art
`BC1SpinningDebris` 6022 and its variant 6024 has two handlers:
- load: `count = 0; landedon = false; speed = …; fallspeed = …`;
- enterFrame: while `PauseGame == false && playpause == false`, `_rotation += speed; _y += fallspeed`.

`count` and `landedon` are never read. They are left over from the platform template that the
BackGFX/Platforms twins use ([instance-scripts.md](../levels/notes/instance-scripts.md), `BC1SpinningDebris`).
6025 and 6089 use the same depths with the same values. 6089 has one extra piece, d95, which has the same values as d3.

| Depth (art) | speed °/f | fallspeed px/f |
|---|---|---|
| 1 (6022) | −2.5 | −0.2 |
| 3 (6022), 95 (6022, 6089 only) | −1 | 0.1 |
| 5 (6022) | 4 | 0 |
| 7 (6022) | 1.5 | −0.1 |
| 9 (6024) | 2.2 | 0.2 |
| 11 (6024) | 1.6 | −0.1 |
| 13 (6024) | 0.5 | 0 |
| 15 (6024) | 2.8 | −0.1 |
| 17 (6022) | 2 | 0 |
| 19 (6022) | 3.5 | −0.1 |
| 21 (6024) | −1 | 0 |

The 23 enterFrame files are byte-identical
(`src/as/DefineSprite_6025_BC-1CloseBG/frame_1/PlaceObject2_6022_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-6`).
Example load: `src/as/DefineSprite_6025_BC-1CloseBG/frame_1/PlaceObject2_6022_1/CLIPACTIONRECORD onClipEvent(load).as:2-5`.

**Collapse clip 6088 (326 frames, in BC-2CloseBG ×4 and BC-3CloseBG ×2).**
- Frame 1 mirrors the clip at random (`_xscale = ±100`) and stops.
- It then counts frames. Once `count > num`, it plays with the pause-aware loop (`src/as/DefineSprite_6088/frame_1/DoAction.as:1-22`).
- Frame 326 is `stop(); onEnterFrame = null`.
- `num` comes from each placement. A position trigger compares `Char._x − BackGFX._x`, so it fires as Mario runs left:

| Placement | `num` | Trigger | Citation |
|---|---|---|---|
| BC-2 d23 | 300 + random(200) | — (time only) | `src/as/DefineSprite_6089_BC-2CloseBG/frame_1/PlaceObject2_6088_23/CLIPACTIONRECORD onClipEvent(load).as:2` |
| BC-2 d41 | 50 | — | `…/PlaceObject2_6088_41/CLIPACTIONRECORD onClipEvent(load).as:2` |
| BC-2 d59 | 9999 | `num = 0` when x < −1800 | `…/PlaceObject2_6088_59/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5` |
| BC-2 d77 | 9999 | `num = 0` when x < −1300 | `…/PlaceObject2_6088_77/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5` |
| BC-3 d63 | 9999, and `stop()` | `play()` once (`g`) when x < −1000 | `src/as/DefineSprite_6234_BC-3CloseBG/frame_1/PlaceObject2_6088_63/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-6` |
| BC-3 d81 | 9999 | `num = 0` once when x < −1300 | `…/PlaceObject2_6088_81/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-6` |

BC-3 d63 is started with a bare `play()`. Its own counter never reaches 9999, so that copy never gets the
pause-aware loop and keeps playing while the game is paused (minor).

**`BC-3CloseBG` 6234** also holds:
- 6231 (371 frames) ×2. Frame 2 installs the pause-aware loop and frame 371 stops
  (`src/as/DefineSprite_6231/frame_2/DoAction.as:1-11`, `frame_371/DoAction.as:1-2`).
  - d1 has no handlers and plays at once.
  - d32 is stopped on load (`g = false`) and plays when x < −2400
    (`src/as/DefineSprite_6234_BC-3CloseBG/frame_1/PlaceObject2_6231_32/CLIPACTIONRECORD onClipEvent(load).as:2-3`,
    `…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-6`).
- 6232 (693 frames). It is stopped on load. At x < −1600 it plays and installs the pause-aware loop from inside the clip
  event. Its frame 693 stops
  (`src/as/DefineSprite_6234_BC-3CloseBG/frame_1/PlaceObject2_6232_99/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-16`,
  `src/as/DefineSprite_6232/frame_693/DoAction.as:1-2`).
- A row of lava art 570 and HeatShimmer 573.

What 6088/6231/6232 show is not identified. Hypothesis: crumbling towers and explosions behind the
escape path, like `CastleExplosionAnimA/B` in BC-3BackGFX.

### 1.4 The meteor system (8-13 … 8-16, BC-1 … BC-3, cutscenes)

Bowser's "Meteor of Ultimate Destruction" ([bosses-cutscenes.md §4.3](bosses-cutscenes.md)) is drawn by five small sprites.

**`Meteor` 5969.** This is the instance name in 8-16BG, BC-xBG, the BowserBattle2 scene 10106 and the ending 10446. Each frame
it turns +0.3° unless `_parent.nospin` is set, and it writes its own position into `_parent.rex`/`_parent.rey`
(`src/as/DefineSprite_5969/frame_1/DoAction.as:1-9`).

**Debris 5917.**
- `Re()` puts the piece at `(_parent.rex, _parent.rey)`. It picks:
  - a direction of −45…+44° around straight down (`xspeed = sin`, `yspeed = cos`, in degrees);
  - a speed of 2.5–4.5 px/f;
  - a spin and a scale of 80–119 % (`src/as/DefineSprite_5917/frame_1/DoAction.as:1-22`).
- One piece in three (`Break = random(3); if(Break == true)`, true only for 1) bursts after 160–199 frames into three
  `MiniMiniMeteor`s (`:29-47`).
- Every piece fades out (−15 alpha per frame) after the burst or after 470 frames, then calls `Re()` again (`:48-58`).
- On creation, `count = random(470)` and the position is advanced that many steps. This scatters the pieces along their
  paths (`:61-69`).

**Spawn-point holders 5918 and 5922.**
- 5918 sits in `8-13BG` 5919 and holds 16 × 5917. It sets `rex = 0, rey = −300`
  (`src/as/DefineSprite_5918/frame_1/DoAction.as:1-2`).
- 5922 sits in `8-14BG` 5923 and `8-15BG` 5924 and holds 4 × 5917 and 15 × 5921. It sets `rex = rey = 0`
  (`src/as/DefineSprite_5922/frame_1/DoAction.as:1-2`).
- Neither holds a `Meteor`. In 8-13 to 8-15 the debris streams out of an empty point (hypothesis: the meteor is still
  far away).

**`MiniMeteor` 5921.** This is the same code as 5917 with these differences
(`src/as/DefineSprite_5921_MiniMeteor/frame_1/DoAction.as:1-69`):
- it respawns within ±25 px of `_parent.Meteor` (`:6-7`);
- its direction is `random(360)` used as radians, so any direction;
- it bursts after 60–99 frames and lives 170 frames;
- its pre-warm runs `random(150)` steps.

**Bug (5922):** 5922 has no child named `Meteor`, so `_parent.Meteor._x` is `undefined` and the new `_x`/`_y`
are `NaN`. Flash Player ignores a `NaN` write to `_x`/`_y` (hypothesis; Ruffle behaves the same way). The 15 mini-meteors in
`8-14BG`/`8-15BG` therefore never go back to a spawn point. Each respawn starts where the last life ended, so they
wander away from their cluster over time.

**`MiniMiniMeteor` 5920** (linkage `MiniMiniMeteor`). It is attached by 5917, 5921 and the meteor hazard 5719.
- `Re()` picks a random scale, spin and speed, and a direction whose `yspeed` is forced downward with `Math.abs`.
- After `count > 150` it fades by 5 per frame, then removes itself
  (`src/as/DefineSprite_5920_MiniMiniMeteor/frame_1/DoAction.as:1-37`).
- **Bug:** 5917 and 5719 attach it with `{count:300}`. The init object is applied before frame 1 runs, and `Re()`
  even keeps a defined `count` (`:10-13`), but line 17 then sets `count = random(150)`. The passed value is always
  lost (hypothesis: `count:300` was meant to make burst fragments fade at once).
- **Dead code:** the "pre-warm" loop `while(i < count) i++;` (`:18-22`) has no body, unlike the loops in 5917 and 5921.

**`8-16BG` 5970.** Frame 1 is `_rotation = 180` (`src/as/DefineSprite_5970_8-16BG/frame_1/DoAction.as:1`).
- The whole far layer of the final Bowser arena is turned upside down. The `Meteor` (local y −85) therefore appears
  below the centre, and the debris, whose motion is +y in local space, rises on screen (hypothesis: the arena floats
  above the meteor).
- The layer also holds the Orb of Power art 5902 at (−7, 137) with:
  - three ring pieces 5930 spinning −2.5, +2.5 and +2.5 °/f
    (`src/as/DefineSprite_5970_8-16BG/frame_1/PlaceObject3_5930_41/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`,
    `…/PlaceObject3_5930_43/…:2`, `…/PlaceObject3_5930_45/…:2`);
  - a `GlintSparkle` 275 spinning +5 °/f (`…/PlaceObject2_275_56/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`).

**Falling meteor hazard 5719** (53 frames). It is placed many times in the FrontGFX of 8-13, 8-14, 8-15, 8-16 and BC-1 to
BC-3 (for example 8 copies in 5722 and 11 in 5743); the sprite graph lists the exact layers.
- Frame 3 (`src/as/DefineSprite_5719/frame_3/DoAction.as:1-44`) stops the clip and respawns it:
  - position 500–999 px above the top of the view and up to ±500 px from its centre, using `BackGFX` as the
    camera reference (`:5-6`);
  - aim at Mario with an extra ±500 px of x error (`:7-13`);
  - speed 3–5 px/f, a random spin and a fuse of `bcount = 100…1099` frames (`:15`).
- Each unpaused frame it moves. If its `body` touches Mario it hurts him and explodes (`:24-38`). It also explodes when
  the fuse runs out (`:39-42`).
- The hit is `MarioHit(1, 90, −5, ±7, 7, "")`, knocking Mario away from the meteor. It is skipped while Mario attacks with
  `SlingStar` or `JumpSpin`.
- `Explode()` (`src/as/DefineSprite_5719/frame_1/DoAction.as:1-41`):
  - plays "Explode9" at `BgVolume` if Mario is within 500 × 400 px (`:3-9`);
  - attaches three `MiniMiniMeteor`s into the layer (`:10-12`);
  - stops and plays the explosion (frames 4–51, with spark clips 5672). The blast still hurts on contact (`:16-40`).
- Frame 52 `gotoAndStop(3)` re-arms it with a new position (`src/as/DefineSprite_5719/frame_52/DoAction.as:1`).

### 1.5 Tick-Tock Clock close backgrounds (M3-1, M3-2, M3-3)

**Layers.**
- `M3-1CloseBG` 7165 and `M3-2CloseBG` 7184 are 2-frame clips. Frame 2 places the clock assembly 7164 and stops
  (`src/as/DefineSprite_7165_M3-1CloseBG/frame_2/DoAction.as:1`, `src/as/DefineSprite_7184_M3-2CloseBG/frame_2/DoAction.as:1`).
- `M3-2CloseBG` is also `M3-3CloseBackground` (`frame_3/DoAction_2.as:368-369`).
  - Its 7164 copy has a load handler: `gotoAndStop(2)` when `_root.playingcourse == "M3-2"`, otherwise `gotoAndStop(3)`
    (`src/as/DefineSprite_7184_M3-2CloseBG/frame_2/PlaceObject2_7164_3/CLIPACTIONRECORD onClipEvent(load).as:2-9`).
  - So 7164 frame 1 is the M3-1 layout, frame 2 the M3-2 layout and frame 3 the M3-3 layout. Frame 1 is `stop()`
    (`src/as/DefineSprite_7164/frame_1/DoAction.as:1`).

**What 7164 places** (all in the close parallax layer, so decoration only):
- `PendulumCode` 3205 swingers with `graphic = true`. Their keys are set in load handlers. Speeds are multiplied by
  `_root.Course.BackGFX.clockspeed`, not `_parent.clockspeed` as in the gameplay copies.

  | Frame / depth | distance | angle | bellsize | speed | offstart | Citation |
  |---|---|---|---|---|---|---|
  | f1 d1, f1 d102 | 60 | 35 | 20 | 900 | 0 | `src/as/DefineSprite_7164/frame_1/PlaceObject2_3205_PendulumCode_1/CLIPACTIONRECORD onClipEvent(load).as:2-9` |
  | f1 d7, f2 d7 | 80 | 30 | 25 | 1200 | 20 | `…/frame_1/PlaceObject2_3205_PendulumCode_7/CLIPACTIONRECORD onClipEvent(load).as:2-9` |
  | f2 d102 | 100 | 30 | 25 | 1100 | −30 | `src/as/DefineSprite_7164/frame_2/PlaceObject2_3205_PendulumCode_102/CLIPACTIONRECORD onClipEvent(load).as:2-9` |

  All of them use thickness 10 and basesize 16.
- Clock parts 7144 (4 frames). Frame 1 defaults `speed = 1` and `frame = 1`, multiplies `speed` by `BackGFX.clockspeed`,
  and goes to `frame` (`src/as/DefineSprite_7144/frame_1/DoAction.as:1-17`). For frames other than 3, the whole clip
  rotates by `speed` °/f.
  - Frame 1 is gear art 3043, frame 2 a bar 3525, frame 4 art 7143.
  - Frame 3 holds 7142, which spins itself by `_parent.speed` (`src/as/DefineSprite_7142/frame_1/DoAction.as:1-4`), so
    only the inner part turns.
  - The 26 load handlers on the 7144 copies only set `speed` (±1, ±2, ±3) and `frame` (1, 2 or 4):

  | Value set | Placements |
  |---|---|
  | `speed = −2` | f1 d110, d113, d116; f2 d65 |
  | `speed = −2, frame = 2` | f1 d120, d126, d130, d136, d139, d142 |
  | `speed = 2, frame = 2` | f1 d123, d133, d145, d148 |
  | `speed = 2` / `1` / `−1` | f2 d68 / d71 / d74 |
  | `speed = 3, frame = 2` | f2 d88; f3 d25 |
  | `speed = −3, frame = 2` | f2 d91; f3 d28, d42, d45 |
  | `speed = −3, frame = 4` | f2 d94; f3 d31 |
  | `speed = 3, frame = 4` | f2 d98; f3 d35 |
  | `speed = −3, frame = 1` / `speed = 3, frame = 1` | f3 d65 / d68 |

  Example: `src/as/DefineSprite_7164/frame_1/PlaceObject2_7144_120/CLIPACTIONRECORD onClipEvent(load).as:2-3`.
- Ping-pong clip 7155 (60 frames, art 7151 on a short tween).
  - Frame 1 sets `onEnterFrame = nextFrame` and stops. Frame 60 sets `onEnterFrame = prevFrame`.
  - Going back into frame 1 re-runs its script, so the clip bounces between 1 and 60 for ever
    (`src/as/DefineSprite_7155/frame_1/DoAction.as:1-5`, `frame_60/DoAction.as:1-4`).
  - Copies f2 d55, f2 d86 and f3 d23 start in the opposite phase with `gotoAndStop(60)`
    (`src/as/DefineSprite_7164/frame_2/PlaceObject2_7155_55/CLIPACTIONRECORD onClipEvent(load).as:2`).
  - Hypothesis: pistons moving up and down.
- Quality strips 4833 (§1.1).

**Open question.** The close layer reads `_root.Course.BackGFX.clockspeed`. If the close layer's children load before
BackGFX frame 1 runs `clockspeed = 1`, the speeds become `NaN`. The clocks would then stand still, and so would the
pendulums (same issue as [instance-scripts.md](../levels/notes/instance-scripts.md) open question 2).

**`FrameSpinner32` 7197 / 7201** (M3-2, M3-3 BackGFX).
- The script defaults `speed = 1` and then multiplies only that default by 4.
- Each frame it adds `speed` to a fractional frame counter, wraps it into 1..32 and calls `gotoAndStop(round(frame))`. It
  "rotates" by flipping through 32 pre-drawn frames (`src/as/DefineSprite_7197/frame_1/DoAction.as:1-23`; 7201 is
  identical).
- The level placements pass `speed = ±8` ([M3-3](../levels/M3-3.md)).

**`PendulumArrow` 7228** (linkage `PendulumArrow`, LD item 22/23, two placements in M3-3BackGFX).
- It is `PendulumCode`'s script ([enemies-objects.md §2.15](enemies-objects.md)) with four changes
  (`src/as/DefineSprite_7228_PendulumArrow/frame_1/DoAction.as:1-105`):
  - default `speed = 0.8` (°/f) instead of 800, and no `offstart`;
  - `rotspeed = speed` is constant, so `angle` grows linearly (`:73,102`) and the arm turns round like a clock hand
    instead of swinging;
  - the platform it attaches is `"Clock Arrow Ground"` (`:34`);
  - the bell and the platform are rotated by `angle` (`:68,77`).
- It inherits the `this.diffY` typo (`:83`), so vertical carry does nothing. This is the same bug as PendulumCode.

### 1.6 Star-count tint clips

- 6338 (8-E1-2-2 BackGFX) and 6342 (8-E1-2-2 FrontGFX) are byte-identical to `StarTintArt8E1_1_2Back` 6300. The intro
  9773 also places them. See [world-8.md §A.7](../levels/notes/world-8.md) for the formula: darker with fewer stars,
  untinted when `TotalStars == 0` (guard), and forced normal by `CheatCastleRestore`
  (`src/as/DefineSprite_6338/frame_1/DoAction.as:1-29`).
- `8-E1-1CloseBG` 6264 runs the same tint **without** the 0-star guard, together with the quality switch of §1.1
  (`src/as/DefineSprite_6264_8-E1-1CloseBG/frame_1/DoAction.as:1-25`).
- BowserBattle2's backgrounds 10257 (`farBG`) and 10258 (`BG`) are placed by cinema clip 10259 at f23. Each holds one
  art clip (9807 / 9809) with two handlers:
  - load: the standard tint (`src/as/DefineSprite_10257/frame_1/PlaceObject2_9807_1/CLIPACTIONRECORD onClipEvent(load).as:2-7`);
  - enterFrame: a **different, warmer formula**, `ra = color·0.75 + 25 − |100−color|/5` and
    `ga = ba = color·0.9 + 10 − |100−color|/3`. `color` is clamped to 0..100, so there is no overbright
    (`…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-11`).
  - At 0 stars this gives red 28.75 % and green/blue 7.5 %, a red sky. From the second frame on, the enterFrame formula
    replaces the load formula.
  - 10258 is identical.

### 1.7 Other background pieces

- **`8-E1-2CloseBG` 6319.** Its `WaterSurface` 827 is set to `WaterLength = 210; polygons = 13; graphics = true`
  (`src/as/DefineSprite_6319_8-E1-2CloseBG/frame_1/PlaceObject2_827_1/CLIPACTIONRECORD onClipEvent(load).as:2-4`).
  - The cutscene background 10252 (`Stuff` inside 10253, BowserBattle2 f18) copies the same water handler.
  - It adds clouds 10088/10089 (`src/as/DefineSprite_10252/frame_1/PlaceObject2_827_1/CLIPACTIONRECORD onClipEvent(load).as:2-4`).
  - `graphics` is not one of the `WaterSurface` keys listed in [level-objects.md §7](level-objects.md) (`WaterLength`,
    `polygons`, `WaterDeepness`). Hypothesis: a stale key.
- **5-4 volcano fire `5-4VolFire3` 4813 / `5-4VolFire4` 4821.** These are attached by the volcano eruption cutscene 4786
  (`src/as/DefineSprite_4786/frame_2/DoAction.as:3-16`, which picks `"5-4VolFire" + (1..4)`).
  - Launch: `yspeed = −(9…21)`, `xspeed = (random(6) − 2.5)·3`.
  - Each frame: gravity 0.5 with drag 0.98. 4821 also spins and uses x drag 0.99.
  - Frame 88 sets `end = true` and the next tick removes the clip (`src/as/DefineSprite_4813_5-4VolFire3/frame_1/DoAction.as:1-17`,
    `frame_88/DoAction.as:1`; `src/as/DefineSprite_4821_5-4VolFire4/frame_1/DoAction.as:1-19`).
  - The rock art inside 4821, sprite 4820, picks one of six frames at random (`src/as/DefineSprite_4820/frame_1/DoAction.as:1`).
  - 4813/4821 are also placed in the 7286 holder (`5-4` frame), which never shows them (§0).

---------------------------------------------------------------------------

## 2. Decorations: ambient loops

Most of these were already described elsewhere. This note only had to mark the scripts.

| Sprite | Where | Behaviour | Doc / citation |
|---|---|---|---|
| `DecoIntroLoop` 4941 | 6-1-2 BackGFX | pause- and playpause-aware loop; f221 `gotoAndStop("repeat"); play()` (label `repeat` = f4) | [worlds-1-7-castle-mini.md F10](../levels/notes/worlds-1-7-castle-mini.md); `src/as/DefineSprite_4941/frame_1/DoAction.as:1-11`, `frame_221/DoAction.as:1-2` |
| 10293 | KamekBattle2 flashback 10358 (f30) | same intro-then-loop as 4941 (label `repeat` = f13), with no pause test; art 6675, 6760–6766 | `src/as/DefineSprite_10293/frame_39/DoAction.as:1-2` |
| `DecoLoopRandomStart` 4959 | 6-1, 6-1-2 FrontGFX | f31 jumps to `32 + random(15)`; f50 loops to 1 with a random 90–109 % scale | [instance-scripts.md §9.2](../levels/notes/instance-scripts.md); `src/as/DefineSprite_4959/frame_31/DoAction.as:1`, `frame_50/DoAction.as:1-3` |
| `DecoLoopRandomStart` 5002 / 6604 | 6-1, 6-3 FrontGFX, `DecoClusterSky` 6605 | mid-frame (31 / 51): pause-aware loop plus `gotoAndPlay(_currentframe + random(30))`. Last frame (80 / 100): random scale 80–119 % / 70–129 %, and freeze while Mario is in the `Star` state | [world-9.md](../levels/notes/world-9.md) (#6605); `src/as/DefineSprite_5002/frame_31/DoAction.as:1-12`, `frame_80/DoAction.as:1-7`; `src/as/DefineSprite_6604/frame_51/DoAction.as:1-12`, `frame_100/DoAction.as:1-7` |
| `DecoRandomScaleStart` 5083 / `DecoRandomScale` 5084 | 6-3 FrontGFX | loop that also stops during `Star`; random jump ahead; random 80–119 % scale | [worlds-1-7-castle-mini.md](../levels/notes/worlds-1-7-castle-mini.md) (6-3); `src/as/DefineSprite_5083/frame_17/DoAction.as:1-19`, `frame_66/DoAction.as:1-2`; `src/as/DefineSprite_5084/frame_51/DoAction.as:1-19`, `frame_100/DoAction.as:1-2` |
| `DecoLoopJitter` 6551 and child 6549 | 9-03, `DecoClusterCave` | f61: random jump ahead and ±5 px y jitter. 6549 picks one of 4 art frames | [world-9.md](../levels/notes/world-9.md); `src/as/DefineSprite_6551/frame_61/DoAction.as:1-2`, `src/as/DefineSprite_6549/frame_1/DoAction.as:1` |
| 8213 | LD lava tile 536 (`TileNameArray8[36] = "Lava"`) in `LDTile` f536, `LDSBTile` f436 and readout 8419 f437, two copies each | first run only (`g` guard): random start frame (0–23) and random horizontal flip | `src/as/DefineSprite_8213/frame_1/DoAction.as:1-9` |
| 9303 | inside the castle-ground copies 9307/9811/10018 (§3.6) | copy of `CastleTwinkleGroup` 2223: two sparkles 2201 start at `random(8) + 1` | `src/as/DefineSprite_9303/frame_1/PlaceObject2_2201_48/CLIPACTIONRECORD onClipEvent(load).as:2` (d50 identical) |
| `PromptButtonBG` 7524 | prompt buttons 7529/7532/7535 | starts at `random(150)`; f159 loops to 2 | [hud-ui.md §10.2](hud-ui.md); `src/as/DefineSprite_7524/frame_1/DoAction.as:1`, `frame_159/DoAction.as:1` |

---------------------------------------------------------------------------

## 3. Children of objects documented elsewhere

### 3.1 `ExplosionHazard` 5781 and its bomb 5780 (8-16, 8-E2-2, 8-E5-4)

5781 is a 2-frame trap. It holds the bomb `bomb` (5780, 29 frames) and an invisible `TriggerBox` `body`, whose own
load handler sets `_visible = false`
(`src/as/DefineSprite_5781/frame_1/PlaceObject2_864_6/CLIPACTIONRECORD onClipEvent(load).as:2`).

1. **Armed (frame 1).** `stop(); count = 0`. After 4 unpaused frames, it advances to frame 2 as soon as `body` touches
   Mario's body (`src/as/DefineSprite_5781/frame_1/DoAction.as:1-19`).
2. **Blast (frame 2, label `large`).**
   - It calls `bomb.Explode()` and plays "Explosion" at `MarioVolume` (`src/as/DefineSprite_5781/frame_2/DoAction.as:1-7`).
   - While the explosion clip `clip` (3910, the same large blast that `BowserFire1` uses) touches Mario, it calls
     `MarioHit(2, 90, −9, ±9, 7, "Mario-Squish", true)` (`:12-22`).
   - The knock-back direction comes from the placement's `scale` parameter (+9 if `scale > 0`), not from Mario's side.
     The level placements set `scale = 1` or `−1` ([8-E5-4](../levels/8-E5-4.md)).
3. After 30 frames it re-arms with `gotoAndStop(1)` (`:23-27`).

**The bomb 5780.**
- Frame 1, idle: inner art `b.s` turns 0.3 °/f, `b` pulses at 80 ± 5 %, and the whole clip bobs ±8 px around the
  `Y` it captured (`src/as/DefineSprite_5780/frame_1/DoAction.as:1-15`). Frame 2 is `stop()`.
- `Explode()` (`:16-42`): `b` grows ×1.1, spins and fades by 10 per frame, while the timeline steps with `nextFrame()`.
  At alpha 0 it shrinks to 50 % and keeps stepping.
- Frame 29: `b` reappears, grows ×1.05 per frame and spins 3 °/f until it is back at 80 %. Then it calls `gotoAndPlay(1)`
  (`src/as/DefineSprite_5780/frame_29/DoAction.as:1-15`).

**Bug (minor):** frame 1 re-captures `Y = this._y` each time the bomb re-arms (`:1`). But `_y` still holds the bob offset
from the moment it exploded, and `sin` restarts at 0. Each explosion therefore moves the bob centre by up to 8 px, and
the drift adds up over repeated blasts.

5780 also appears in the BowserBattle2 scene 10249 (sprite graph), where it only idles.

### 3.2 `GroundShockwave` 6415 and its art 6420 / 6425

These are attached by King Bob-omb's jump 3839 (frame 9) and by Bowser's landing 5888 (frame 3, difficulty ≥ 2).
Each landing spawns two invisible hit clips, at +10 px with `_xscale = 100` and at −10 px with `−100`, plus
`GroundShockwaveFGFX` on FrontGFX and `GroundShockwaveBGFX` on BackGFX
([bosses-cutscenes.md §3.1](bosses-cutscenes.md), [worlds-1-7-castle-mini.md](../levels/notes/worlds-1-7-castle-mini.md) 3839).

- **6415** (71 frames) is `_visible = false`.
  - Each unpaused frame it moves `_x −= _xscale/100 · 5.3125`, so the +100 copy goes left and the −100 copy goes right
    (`src/as/DefineSprite_6415_GroundShockwave/frame_1/DoAction.as:1-24`).
  - While its `body` touches Mario's **feet** and `Char.air == false`, it calls
    `MarioHit(1, 90, −4, ±1, 10, "Mario-Squish", true)`. Jumping over the wave avoids it.
  - It removes itself at frame 71 (`frame_71/DoAction.as:1`), after about 372 px. The two copies start 20 px apart and
    move toward each other, so they cross at the impact point and finish on the opposite sides.
- **6420 / 6425** (82 frames) are the visible wave: a pause-aware loop, then removal at frame 82
  (`src/as/DefineSprite_6420_GroundShockwaveBGFX/frame_1/DoAction.as:1-11`, `frame_82/DoAction.as:1`; 6425 is identical).
- All three are also placed in the 7286 holder (`8-E2-2` frame), where they never run.

### 3.3 Puffs, sparks and pause-aware sub-clips

| Sprite | Placed in | Behaviour | Citation |
|---|---|---|---|
| 5655 (19 frames, art 3322–3334, 5654) | `RobotDefeatSequence` 5687 (25 copies), `LifeLost` 7502 (4 copies) | smoke puff: starts invisible at half size with a random spin; frames 1–5 grow ×1.2 and fade in by `alf/5`; from frame 6 it grows ×1.02 and fades out by `alf/18`, spin slowing with alpha; frame 19 `removeMovieClip` | `src/as/DefineSprite_5655/frame_1/DoAction.as:1-20`, `frame_6/DoAction.as:1-15`, `frame_19/DoAction.as:1-3` |
| 5672 (17 frames, art 5657–5671) | meteor hazard 5719, 5687, `CastleExplosionAnimB` 6993, cutscene meteors 10093/10105, ending 10446 | spark burst: the same pattern, faster (×1.4 in, `alf/2`; ×1.01 out, `alf/14`; spin ×(2…9)) | `src/as/DefineSprite_5672/frame_1/DoAction.as:1-20`, `frame_3/DoAction.as:1-15`, `frame_17/DoAction.as:1-3` |
| 5703 / 5702 | `BowserFire1` 5706 frame 1 (`clip`) | flying fireball: 5703 is a 5-frame wrapper around the 8-frame flicker 5702 (pause-aware loop) | `src/as/DefineSprite_5702/frame_1/DoAction.as:1-11` |
| 5704 | `BowserFire1` label `small` (`clip`), `KamekTriangleAttack` 6751 frame 3 | small burst with a `body` hit box; pause-aware; frame 15 stops | `src/as/DefineSprite_5704/frame_1/DoAction.as:1-11`, `frame_15/DoAction.as:1-2` |
| 5705 | `BowserFire1` label `ground`, 6751 frame 5 | ground burst with a moving `body`; frame 13 stops | `src/as/DefineSprite_5705/frame_1/DoAction.as:1-11`, `frame_13/DoAction.as:1-2` |
| 5814 (12 frames, bitmap 5800) | `BowserRecoverDefeat` 5827, `BowserAnim` 5908, scenes 10249/10446 | 3-pose pause-aware loop (hypothesis: Bowser's dizzy or recovery effect) | `src/as/DefineSprite_5814/frame_1/DoAction.as:1-11` |
| 6671 (12 frames, bitmaps 6667/6669) | Kamek wave/pipe clips 6677, 6687, 6691, 6707, 6775 | pause-aware 2-pose loop | `src/as/DefineSprite_6671/frame_1/DoAction.as:1-11` |

5655 and 5672 are timeline-placed. On a timeline instance (negative depth) `removeMovieClip` does nothing, so in
practice the puff just stops on its last frame until the parent timeline removes it. The `BowserFire1` / 6751 parents
are in [bosses-cutscenes.md §3.1](bosses-cutscenes.md) and §3.3.

### 3.4 Orb of Power parts

5902 is the Orb of Power art. It appears in `BowserOrbShow` 5907, `8-16BG`, `SlingPathBC3` 6995, and in scenes
10249 (f125: "....I still have the Orb of Power!!!"), 10377 and 10446. It holds:
- 5901, which contains 5899, turning +1 °/f (`src/as/DefineSprite_5899/frame_1/DoAction.as:1-4`);
- 5894, whose scale pulses at 120 ± 10 % (`src/as/DefineSprite_5894/frame_1/DoAction.as:1-7`).

10115 (scene 10249 f390, two copies at one spot) is the orb with shape 5905, glow 10114 and a `GlintSparkle` at
+5 °/f (`src/as/DefineSprite_10115/frame_1/PlaceObject2_275_9/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`).

### 3.5 Small proxies and prompts

- **`8-10CarpetPlatformBClip` 5527:** `_visible = false` (`src/as/DefineSprite_5527_8-10CarpetPlatformBClip/frame_1/DoAction.as:1`).
  It is the invisible BPlatforms proxy that `MagicCarpet` #5528 attaches ([world-8.md](../levels/notes/world-8.md), #5528).
- **`SaveMessage` 7556, frame 1** ([hud-ui.md §10.3](hud-ui.md)):
  - `SAVE` calls `_root.SaveFile()`. Both `SAVE` and `NOSAVE` fade the box by 10 per frame for 10 frames, then set
    `DoneWithHighScores = true` and `PauseGame = false` and remove it (`src/as/DefineSprite_7556_SaveMessage/frame_1/DoAction.as:1-31`).
  - Every frame the box forces `PauseGame = true` and shows the pause icon frame 1 (`:61-62`).
  - Until `clicked` is defined (it is set at frame 15), keys do nothing.
  - Right/Down and Left/Up move the highlight `hl` between `"1"` and `"2"` on a key's rising edge only. `ChangeHL` wraps
    it, and the first press just selects `"1"` (`:32-58,65-79`). The prompt buttons match `hl` against their `_name`.
  - `mousemove` is published for the buttons, which only follow the mouse while it moves (`:80-89`).

### 3.6 Cutscene children

The cutscene layout (cinema clip → `Course` → `Stuff`, message box 646, skip button 9750) is in
[bosses-cutscenes.md §1.1](bosses-cutscenes.md).

**Cinema camera 9821.** It is placed in every `Stuff` sprite: 9938, 10014, 10065, 10249 (several), 10263, 10377, 10446,
10626 and 10694. Its script is the classic AS2 "vCam" pattern (hypothesis on the origin), adapted
(`src/as/DefineSprite_9821/frame_1/DoAction.as:1-68`):

- On load it hides itself and captures `Stage.width/height` and the virtual size `Width = 720`, `Height = 480`. It also
  makes `Color` objects for itself, the `Course` (`_parent._parent`), and the cinema clip's `BG` and `farBG` (`:55-66`).
- Each frame, `camControl()` does the following:
  - Screen shake (`:19-37`). While `RumbleNum > 0`, `QuakeX/Y` are random in ±`trumble/2`, with
    `trumble = round(√RumbleNum + 1)·1.2`. Otherwise both flip sign and shrink ×0.7 per frame, so a one-off kick such
    as `QuakeX = 10, QuakeY = −5` (`src/as/DefineSprite_10105/frame_76/DoAction.as:1-2`) rings down.
  - Colour (`:38-40`): it copies the camera's own colour transform to Course, BG and farBG. Tinting or fading the camera
    clip therefore tints the whole scene.
  - Zoom (`:41-46`): `Course._xscale = 100 · Stage.width / (720 · cam._xscale/100)`, and the same for y. A smaller
    camera means a closer zoom.
  - Pan (`:43-44`): `Course.Stuff` moves by `−cam._x + QuakeX`.
  - Parallax (`:47-50`): BG scale and position follow at `_root.BGSpeed` (default 0.5; the scenes set 0.1 or 0.5).
  - Roll (`:51-53`): BG, farBG and Course are rotated by `−cam._rotation`.
- Unused leftovers of the original pattern: `oldMode`, `cX` and `cY` are never read, and the `Stage.scaleMode` switch
  around the size read has been removed (`:56-58`). The title camera 9309 uses the same pattern
  ([boot-save-menus.md §8.1](boot-save-menus.md)).

**Skip button 9750** (placed in 9773, 10067, 10259 and 10363 at (225, 150)) (`src/as/DefineSprite_9750/frame_1/DoAction.as:1-32`):
- It starts opaque. After 64 frames without hover it eases to 10 % alpha.
- On hover: alpha 100 %, scale 120 % (eased ÷2), and the timer is cleared. Leaving it therefore fades it again at once.
- A mouse-down while `sc == 120` calls `_parent.Skip()`, pops the button to 140 % and restarts the 64-frame timer.
- Before the first hover `sc` is undefined, so the scale ease computes `NaN` (ignored; hypothesis). This is harmless.

**Intro2 (10067 → 9938 / 10014 / 10065) and the credits (10626, 10694).**

| Sprite | Where | What | Citation |
|---|---|---|---|
| Airship 9785, rotor rig 9783, rotor 9780 | 10067 f22/f101, 9938 f528 ("Airship Theme") | 9783 places 21 × 9780 (3 frames: art 9777, thin blade 9778, 320 px wheel 9779). Each spins at `speed` °/f (default −3); load handlers set speed and frame: ±3 on frame 1 (d1, d3), ±6 on frame 2 (18 copies), 2 on frame 3 (d36) | `src/as/DefineSprite_9780/frame_1/DoAction.as:1-8`; `src/as/DefineSprite_9783/frame_1/PlaceObject2_9780_8/CLIPACTIONRECORD onClipEvent(load).as:2-3` and the 20 siblings |
| 9792 | 10067 f101 ×4, 9938 f528 ×4 | Koopa (walk art 3378–3400 of `KoopaCode`'s 3393) pacing on a 102-frame tween; random start once (`firstloaded`) | `src/as/DefineSprite_9792/frame_1/DoAction.as:1-5` |
| 9822 | 9938 f159, f372 | 2-pose loop (Toad-sized bitmaps 2485/2525); random start, random jump ahead at f60 | `src/as/DefineSprite_9822/frame_1/DoAction.as:1`, `frame_60/DoAction.as:1` |
| 9816 | 9938 f1, 10626 f629 | 2-pose loop (bitmaps 9812/9814, 20 × 38 px): f1 `gotoAndPlay(random(15)+1)`, f31 `gotoAndPlay(random(15)+30)` | `src/as/DefineSprite_9816/frame_1/DoAction.as:1`, `frame_31/DoAction.as:1` |
| 9823 | 9938 f273 | a Toad (walk art 2561) walking in on a 117-frame tween; stops at the end | `src/as/DefineSprite_9823/frame_117/DoAction.as:1` |
| 9927 ×12 in 9931 | 9938 f1698 (after "Kamek, get rid of Mario!") | 31-frame morph particle. The first run sets `re`, jumps to `random(30)` and **moves itself to (0, 0)**, which collapses the 12-cell grid into one point. Every loop rotates it at random. The result is a star-shaped burst (hypothesis: Kamek's spell) | `src/as/DefineSprite_9927/frame_1/DoAction.as:1-8` |
| Shards 9976…10005 (15 sprites: 9976, 9978, 9980, 9982, 9984, 9986, 9989, 9991, 9993, 9995, 9997, 9999, 10001, 10003, 10005) | `10006` frame 20, the destroyed Shine Sprite Orb (Intro2 scene 3, f173) | each shard calls `_parent.I(_name)` once and `_parent.OEF(_name)` every frame. The physics live in 10006 (bounce in a box, fade after 50–200 frames) | `src/as/DefineSprite_9976/frame_1/DoAction.as:1-5` (all 15 identical); parent `src/as/DefineSprite_10006/frame_1/DoAction.as:1-47` |
| Castle-grounds copies 9307, 9811, 10018 (+ water 9820, 10021) | 9307: title 9339 f82/f1036 and intro 9773 f64; 9811: 9938 f1, 10626 f629, 10694; 10018: 10065 f1, 10249 f627; 9820/10021 alongside | snapshot of the castle exterior. Its `CodedSign` says "<- Left Leads to Tutorial\nRight Leads to Castle ->". Its `CannonClip` is set up only when `TotalStars >= 50` and uses `side = "Left"`, `Xpower 30`, `Ypower 40`. Its `WaterSurface` sizes are 800/88, 220/25 and 100/11 | `src/as/DefineSprite_9811/frame_1/PlaceObject2_1011_CodedSign_29/CLIPACTIONRECORD onClipEvent(load).as:2`, `…/PlaceObject2_2276_CannonClip_8/CLIPACTIONRECORD onClipEvent(load).as:2-8`, `…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5`; `src/as/DefineSprite_9820/frame_1/PlaceObject2_827_2/CLIPACTIONRECORD onClipEvent(load).as:2-3` |

**Bug (10006, not in this list but it drives the 15 shards above).** `OEF` tries to remove a faded shard with
`t.swapDepths(0); t.removeMovieClip();` inside `tellTarget(t)` (`src/as/DefineSprite_10006/frame_1/DoAction.as:43-44`).
`t` is the string argument (P-code `Push register1, "swapDepths"`), and a string has neither method, so both calls do
nothing. Faded shards stay at alpha ≤ 0 and keep running `OEF` until the scene ends. Nothing is visible.

**Cannon discrepancy.** The real castle cannon needs **63** stars and fires `side = "Both"`
(`src/as/DefineSprite_2432_CastleBackGFX/frame_1/PlaceObject2_2276_CannonClip_81/CLIPACTIONRECORD onClipEvent(load).as:2-7`).
The cutscene copies keep the 50-star, left-only setup. Hypothesis: the castle art was copied into the cutscenes before
the threshold was raised. Only the cannon's open/closed look depends on it here.

**BowserBattle2 (10259 → 10249).**

| Sprite | Where in 10249 | What | Citation |
|---|---|---|---|
| 10094 → 10093 ×2 | f148 (Bowser's threatening speech) | a meteor (5718) falls on a 140-frame tween and bursts into sparks 5672 at f26–32. `Re()` puts it at `X + 101…200` with a random flip each loop; random start (`h` guard); f80 jumps ahead `random(40)` | `src/as/DefineSprite_10093/frame_1/DoAction.as:1-12`, `frame_80/DoAction.as:1` |
| 10105 → 10104 ×4 | f179 | the same meteor fall, 110 frames (`Re()` identical to 10093). f25: 50 % chance to skip 30–69 frames; f46: skip `random(50)`. 10105 starts its `10090` child at f50, kicks the camera with `QuakeX = 10, QuakeY = −5` at f76 (one impact) and stops at f158 | `src/as/DefineSprite_10104/frame_1/DoAction.as:1-12`, `frame_25/DoAction.as:1-4`, `frame_46/DoAction.as:1`; `src/as/DefineSprite_10105/frame_1/PlaceObject2_10090_87/CLIPACTIONRECORD onClipEvent(load).as:2`, `frame_76/DoAction.as:1-2`, `frame_158/DoAction.as:1` |
| 10106 | f238 (meteor summoning) | 15 × 5921 + 4 × 5917 around a `Meteor` 5969 whose clip event slides it down-left by 0.2 px/f while `_x > 50`, then by 0.1 px/f while `_x > 30`, then stops | `src/as/DefineSprite_10106/frame_1/PlaceObject3_5969_39/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-12` |
| 10125 ×8 | f391 (quake at f397) | falling rubble: `Re()` picks art frame 2–10, spin ±5, x 250 around 0, start 250–349 px above; falls 6–8 px/f, drifts ±1; respawns above when `_y > 300` | `src/as/DefineSprite_10125/frame_1/DoAction.as:1-22` |
| 10219 | f576 | 16-frame morph (10216, 10 px) that plays once and stops. Not identified (hypothesis: a flash) | `src/as/DefineSprite_10219/frame_16/DoAction.as:1` |
| 10229 | f797 | Toad (art 2561) running in on a 57-frame tween. The last frame stops and sets `_parent.toadrun = true`, which the "You look exhausted" line waits for | `src/as/DefineSprite_10229/frame_57/DoAction.as:1-2` |
| 10236 ×2 | f860 ("What Was THAT!?") | wrapper of the Toad art 2553 with a random start (`r` guard) | `src/as/DefineSprite_10236/frame_1/DoAction.as:1-5` |
| 10241 | f1033 (the Toad who leaves for Bowser's Castle) | Toad running off on a 64-frame tween, then stops | `src/as/DefineSprite_10241/frame_64/DoAction.as:1` |
| 10253 → 10252 | 10259 f18, as `BG` / `Stuff` | the moat water and clouds of §1.7 | `src/as/DefineSprite_10252/frame_1/PlaceObject2_827_1/CLIPACTIONRECORD onClipEvent(load).as:2-4` |
| 10257 / 10258 | 10259 f23, as `farBG` / `BG` | star tint of §1.6 | `src/as/DefineSprite_10258/frame_1/PlaceObject2_9809_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-11` |

**Title copies of course art** (inside `Title` 9339; [boot-save-menus.md §8.1](boot-save-menus.md)):
- 9318 (f1174) is a 1-4 art snapshot. Its rolling balls start at different points with `gotoAndPlay(200)` and
  `gotoAndPlay(300)` (`src/as/DefineSprite_9318/frame_1/PlaceObject2_3708_231/CLIPACTIONRECORD onClipEvent(load).as:2`,
  `…/PlaceObject2_3709_233/CLIPACTIONRECORD onClipEvent(load).as:2`).
- 9334 (f1220) is a 3-2 snapshot. Its two signs read "Cave-in Ahead" while `_root.Starnum <= 2`, otherwise
  "Notice: Cave-in has been cleared". These are the 3-2 sign handlers
  (`src/as/DefineSprite_9334/frame_1/PlaceObject2_1011_CodedSign_223/CLIPACTIONRECORD onClipEvent(load).as:2-9`).
- 9307 (f82, f1036) is the castle-grounds copy (above).
- At f1036 two `GlintSparkle`s turn +1 °/f (`src/as/DefineSprite_9339/frame_1036/PlaceObject2_275_190/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`).
- 9295 (f44, f1105) holds 9294, which turns +3 °/f (`src/as/DefineSprite_9294/frame_1/DoAction.as:1-4`).

---------------------------------------------------------------------------

## 4. Level Designer leftovers

Item and tile ids are frame numbers ([level-designer.md §3–4](level-designer.md)). The editor shows the same
frames in the palette (`LDSBItem` 7662 / `LDSBTile` 8517), the name readouts (8446 items at frame `id+1`, 8419 tiles at
`Selected + Tab·50 + 1`) and the placed preview (`LDItem` 7748 / `LDTile` 9133). The clip events on those frames make the
previews move like the real objects.

| Frame | Clip event | Meaning | Citation |
|---|---|---|---|
| `LDItem` f5 (Silver Star) | `GlintSparkle` +2 °/f | preview sparkle | `src/as/DefineSprite_7748_LDItem/frame_5/PlaceObject3_275_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2` |
| `LDItem` f6 (Shine Sprite) | two `GlintSparkle`s +1 °/f | preview sparkles | `src/as/DefineSprite_7748_LDItem/frame_6/PlaceObject2_275_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2` |
| `LDItem` f20 / f21 | `PendulumCode` with `graphic = true` (f21 also `angle = −70`) | live pendulum preview; matches runtime items 20/21 | `src/as/DefineSprite_7748_LDItem/frame_20/PlaceObject2_3205_PendulumCode_1/CLIPACTIONRECORD onClipEvent(load).as:2`, `…/frame_21/…/CLIPACTIONRECORD onClipEvent(load).as:2-3` |
| `LDItem` f22 / f23 | `PendulumArrow` with `graphic = true` (f23 also `speed = −0.8`) | live clock-hand preview (items 22/23) | `src/as/DefineSprite_7748_LDItem/frame_22/PlaceObject2_7228_PendulumArrow_1/CLIPACTIONRECORD onClipEvent(load).as:2`, `…/frame_23/…:2-3` |
| `LDItem` f25 / f26 / f27 | the rotating-triangle preview 7717 gets `rotdirection = "Right"` / `rotwait = 0` / both | the preview turns like items 25–27 | `src/as/DefineSprite_7748_LDItem/frame_25/PlaceObject2_7717_1/CLIPACTIONRECORD onClipEvent(load).as:2`, `…/frame_26/…:2`, `…/frame_27/…:2-3` |
| `LDItem` f75, `LDSBItem` f75, 8446 f76 (Water Bottle) | two bubbles 596: load `gotoAndPlay(random(40)+1)` or `+41`; enterFrame wobble | identical to the in-game `SmallWaterBottle` bubbles ([level-objects.md §2.8](level-objects.md)) | `src/as/DefineSprite_7748_LDItem/frame_75/PlaceObject2_596_2/CLIPACTIONRECORD onClipEvent(load).as:2-4`, `…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-18` |
| `LDTile` f161, `LDSBTile` f61, 8419 f62 (tile 161, "Force Field 0 Coins") | glow 2718: `sind += 0.1`, alpha and scale pulse | same as `BreakableBoxArt` 2832 f51 ([level-objects.md §3.1](level-objects.md)) | `src/as/DefineSprite_9133_LDTile/frame_161/PlaceObject3_2718_1/CLIPACTIONRECORD onClipEvent(load).as:2`, `…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5` |

The bubble wobble: each frame `_x += movement`, and `movement` changes by ±0.3, flipping direction when it passes ±1.
This gives a sway of a few pixels.

Other LD sprites:
- **7777** (12 frames, in tab button 7795) mirrors its parent's frame every frame (`gotoAndStop(_parent._currentframe)`,
  `src/as/DefineSprite_7777/frame_1/DoAction.as:1-4`). Its icon follows the tab state.
- **8576** is the scrolling preview for background choice 4 (`MovingCloudsBackground`) in the preview sprite 8586 (frame 5).
  `bg1` and `bg2` move left 1 px per frame, 450 px apart, and wrap (`src/as/DefineSprite_8576/frame_1/DoAction.as:1-11`).
- **8589** (`gfx` of the grid-size widget 8596) calls `gotoAndStop(_parent.gridframe)` every frame. `gridframe` is always
  100 (`src/as/DefineSprite_8596/frame_1/DoAction.as:1`), but 8589 has **one** frame, so the call does nothing
  (`src/as/DefineSprite_8589/frame_1/DoAction.as:1-4`). This is dead code.
- **9722** (`trans` in the LD menu 9749, 20 frames) jumps to its last frame `end` at once and stops there
  (`src/as/DefineSprite_9722/frame_1/DoAction.as:1`, `frame_20/DoAction.as:1`). `N()` plays it from frame 2 as the
  exit wipe (`src/as/DefineSprite_9749/frame_1/DoAction.as:4`).

---------------------------------------------------------------------------

## 5. Menu and UI leftovers

| Sprite | Where | Behaviour | Citation |
|---|---|---|---|
| bg 2141 in buttons 9377, 9380, 9383, 9415, 9418, 9422, 9427, 9430, 9433, 9497 | main menu 9536 | 10 identical load handlers `gotoAndPlay(random(39)+1)` desync the animated button backgrounds | `src/as/DefineSprite_9377/frame_1/PlaceObject3_2141_1/CLIPACTIONRECORD onClipEvent(load).as:2` |
| 9350 | Start page backdrop 9374 | without `mid`: 75 % scale, scrolls 0.375 px/f, wraps at −225; with `mid`: 100 %, 0.75 px/f, wraps at −300 | `src/as/DefineSprite_9350/frame_1/DoAction.as:1-26` |
| 9351 | 9374 | 0.75 px/f, wraps at −1000 | `src/as/DefineSprite_9351/frame_1/DoAction.as:1-8` |
| 9372 | 9374 | frame from `_parent.RMP()` (random, non-repeating); 2 px/f; at −345 it jumps +675 and picks a new frame ([boot-save-menus.md §8.3](boot-save-menus.md)) | `src/as/DefineSprite_9372/frame_1/DoAction.as:1-10` |
| slot overlay `em` 9404 | slot 9415 | f2 forces `_root.m.filem.Mode = "deleting"` every frame of the delete animation; f35 stops and clears `Mode` (f34 deletes, documented) | `src/as/DefineSprite_9404/frame_2/DoAction.as:1-4`, `frame_35/DoAction.as:1-2` |
| 9421 | Play button 9422 | new-game vs continue face ([hud-ui.md §14](hud-ui.md)) | `src/as/DefineSprite_9421/frame_1/DoAction.as:1-11` |
| `filem` 9434 f23, options panel 9517 | Story / Options pages | 9517 f1: `Move` steps `nextFrame` while `HL` is set and `prevFrame` back to 1 when cleared. Re-entering frame 1 resets `Move = null`. f23 (fully open) sets `Move = null`. 9434 f23 is the same end stop for the file panel | `src/as/DefineSprite_9517/frame_1/DoAction.as:1-20`, `frame_23/DoAction.as:1`; `src/as/DefineSprite_9434/frame_23/DoAction.as:1` |
| arrows 9469 in jukebox 9470; 9525 in credits text 9526 | Extras / Credits | `_rotation = 180` turns the left (up) arrow into the right (down) one | `src/as/DefineSprite_9470/frame_1/PlaceObject2_9469_13/CLIPACTIONRECORD onClipEvent(load).as:2`, `src/as/DefineSprite_9526/frame_1/PlaceObject2_9525_10/CLIPACTIONRECORD onClipEvent(load).as:2` |
| `CreditsScrollText` 9526 | 9527 | eases `txt._y` toward `num` | [hud-ui.md §14](hud-ui.md); `src/as/DefineSprite_9526/frame_1/DoAction.as:1-5` |
| 9487 | Extras page (9536 f3) | decorative caption: bobs ±6 px and rocks ±5° on two random-phase sines; scale eases to 100 % | `src/as/DefineSprite_9487/frame_1/DoAction.as:1-17` |
| `MenuCloudLarge` 9542 / `MenuCloudSmall` 9544 | course-select counter 9546 | drifting clouds ([hud-ui.md §14](hud-ui.md)) | `src/as/DefineSprite_9542/frame_1/DoAction.as:1-22`, `src/as/DefineSprite_9544/frame_1/DoAction.as:1-17` |
| 9547 | star clips 9548 (CourseSelect) and 9645 (MiniCourseSelect) | frame 2 while `_parent.gotstar == false`, else frame 1, so an undefined `gotstar` looks collected | `src/as/DefineSprite_9547/frame_1/DoAction.as:1-11` |
| 9624 | root frame 11, run-in sprite ([luigi.md](luigi.md)) | f16 and f31 are the `stop()`s that end the `Mario` (f2) and `Luigi` (f17) runs | `src/as/DefineSprite_9624/frame_16/DoAction.as:1`, `frame_31/DoAction.as:1` |
| 7447 | root frame 2 | `stop()` before 161 `StartSound` tags ([hud-ui.md §13](hud-ui.md)) | `src/as/DefineSprite_7447/frame_1/DoAction.as:1` |

---------------------------------------------------------------------------

## 6. One-offs

### 6.1 The cut course 9-09

`frame_3/DoAction_2.as:105-106` gives 9-09 only music keys, and no `9-09BackGFX`-style symbol exists
([input-flow-audio.md](input-flow-audio.md), config notes). The only 9-09 content is the 7286 holder's frame `9-09`
(f139). It holds two unexported sprites, 6791 and 6793:

- **6791** sets `_root.Starnamenum = 52` and shows `AreaTextClipF("Castle Secret Star", 60)`
  (`src/as/DefineSprite_6791/frame_1/DoAction.as:1-2`). Its `ShineSpriteClip` has `starnum = 52`
  (`…/PlaceObject2_1002_ShineSpriteClip_4/CLIPACTIONRECORD onClipEvent(load).as:2`).
  - Star 52 is "The Cave of Empuzzlement", which 9-03-2 awards with the same banner and number
    (`src/as/DefineSprite_6835_9-03-2BackGFX/frame_4/DoAction.as:1-4`).
- **6790** (65 frames, art 4249 rising on a tween) is a lift. It waits stopped until `landedon` is set and Mario's
  `yspeed >= −3`, then plays pause- and playpause-aware (`src/as/DefineSprite_6790/frame_1/DoAction.as:1-21`). No
  script sets its `landedon`.

Because 7286 never reaches frame 139 (§0), none of this runs. Hypothesis: an early or abandoned layout of the 9-03-2
star room.

### 6.2 Dead placements in the 7286 holder

- Frame 124 (`8-E2-2`) lines up nine `BulletBillLauncher`s, 16 px apart at y 17.5. Each has a load handler that sets one
  colour, `eat = chase = false`, `waittime = 32` and `addrandomly = false`. The colours are Gold, Black, Green, Cyan,
  White, Purple, Red (this one also `enemyhurt = false`), Blue and Brown
  (`src/as/DefineSprite_7286/frame_124/PlaceObject2_2363_BulletBillLauncher_66/CLIPACTIONRECORD onClipEvent(load).as:2-6`,
  `…/PlaceObject3_2363_BulletBillLauncher_78/CLIPACTIONRECORD onClipEvent(load).as:2-7`).
  - This is a test line-up of every bill colour ([level-objects.md §5.3](level-objects.md)) next to a `GoldBill`, the
    shockwaves (§3.2) and 5706. It never loads.
- Frame 40 (`3-3`) holds a `MovingGreenPlatform` that moves down 445 px (`speedY 5`, `accelY 0.2`)
  (`src/as/DefineSprite_7286/frame_40/PlaceObject2_977_MovingGreenPlatform_1729/CLIPACTIONRECORD onClipEvent(load).as:2-9`).
  It never loads either.

---------------------------------------------------------------------------

## 7. Stub index

Every stop or empty frame in this list, grouped by identical text. The owner's purpose is in the section given.

| Script text | Files (owner → section) |
|---|---|
| `stop();` (12) | 5780 f2 (§3.1); 7164 f1, `M3-1CloseBG` 7165 f2, `M3-2CloseBG` 7184 f2 (§1.5); 7447 f1 (§5); 9624 f16, f31 (§5); 9722 f20 (§4); 9823 f117, 10105 f158, 10219 f16, 10241 f64 (§3.6) |
| `stop(); onEnterFrame = null;` (8) | 5704 f15, 5705 f13 (§3.3); `BC-1BG` 6020 f1359, `BC-2BG` 6067 f1040, `BC-3BG` 6165 f1241, 6088 f326, 6231 f371, 6232 f693 (§1.3) |
| `stop(); onEnterFrame = null; this.removeMovieClip(this);` (2) | 5655 f19, 5672 f17 (§3.3) |
| `this.removeMovieClip(this);` (3) | 6415 f71, 6420 f82, 6425 f82 (§3.2) |
| `end = true;` (2) | 4813 f88, 4821 f88 (§1.7) |
| `_xscale = random(40) + 80; _yscale = _xscale;` (2) | 5083 f66, 5084 f100 (§2) |
| `gotoAndStop("repeat"); play();` (2) | 4941 f221, 10293 f39 (§2) |
| `gotoAndPlay(random(40) + _currentframe);` (2) | 9822 f1, f60 (§3.6) |
| `Move = null;` (2) | 9434 f23, 9517 f23 (§5) |
| pause-aware loop only (8) | 5702, 5704, 5705, 5814, 6671 f1 (§3.3); 6231 f2 (§1.3); 6420, 6425 f1 (§3.2) |
| `_visible = false;` (1) | 5527 f1 (§3.5) |
| `gotoAndStop(3);` (1) | 5719 f52 (§1.4) |
| empty DoAction, only `End` (4) | 9548 f3 and 9645 f3 (course-select star clips), 9623 f1 and 9644 f1 (`Starnames` text holders of root frames 11/12). They do nothing; `src/asm/DefineSprite_9548/frame_3/DoAction.asm` shows the single `End` |

---------------------------------------------------------------------------

## 8. Bugs and odd code (verified against the code)

1. **6264 dead branch:** `else if(BGquality == "MEDIUM")` comes after a test that already accepts MEDIUM, so frame 2
   (medium art) is unreachable (`src/as/DefineSprite_6264_8-E1-1CloseBG/frame_1/DoAction.as:26-33`).
2. **`MiniMiniMeteor` init value lost:** `count:300`, passed by 5917 and 5719, is overwritten by `count = random(150)`
   (`src/as/DefineSprite_5920_MiniMiniMeteor/frame_1/DoAction.as:17`). The "pre-warm" loop has no body (`:18-22`).
3. **5922 has no `Meteor`:** `MiniMeteor.Re()` writes `NaN` positions, so the 8-14/8-15 mini-meteors never return to a
   spawn point (`src/as/DefineSprite_5921_MiniMeteor/frame_1/DoAction.as:6-7`; that `NaN` writes are ignored is a hypothesis).
4. **ExplosionHazard bomb drift:** re-capturing `Y = this._y` at a bobbed position shifts the bob centre after every blast
   (`src/as/DefineSprite_5780/frame_1/DoAction.as:1,13`).
5. **10006 shard removal is a no-op:** `t.swapDepths(0); t.removeMovieClip()` on a string
   (`src/as/DefineSprite_10006/frame_1/DoAction.as:43-44`). This affects the 15 shard sprites 9976…10005.
6. **`PendulumArrow` `this.diffY` typo**, inherited from PendulumCode
   (`src/as/DefineSprite_7228_PendulumArrow/frame_1/DoAction.as:83`).
7. **8589 `gotoAndStop(_parent.gridframe)`** on a one-frame clip does nothing
   (`src/as/DefineSprite_8589/frame_1/DoAction.as:3`).
8. **BC-3 collapse d63** is started with a bare `play()` and never gets the pause-aware loop, so it plays on during pause
   (`src/as/DefineSprite_6234_BC-3CloseBG/frame_1/PlaceObject2_6088_63/CLIPACTIONRECORD onClipEvent(enterFrame).as:4`).
9. **4833** stops checking quality after the first low-quality frame (`src/as/DefineSprite_4833/frame_1/DoAction.as:9`).
10. **Dead content:** the 7286 holder's frames 40, 124 and 139 (9-09) never load (§0, §6).

## 9. Open questions

1. Does the close-background clock (7164/7144) read `BackGFX.clockspeed` before BackGFX frame 1 sets it? If so, the
   gears and the close pendulums would freeze (§1.5).
2. What do 6088, 6231 and 6232 (BC collapse) and 10219 show? They were not rendered.
3. Is the 180° rotation of `8-16BG` meant to put the meteor below the final arena (§1.4)?
4. Was 6791/6790 (9-09) an earlier version of the 9-03-2 star 52 room, or a separate cut course?
5. Why do the cutscene castle copies keep a 50-star, left-only cannon when the game's castle uses 63 / both (§3.6)?
6. `graphics = true` on `WaterSurface` in 6319/10252: is it read anywhere? (`grep` finds no reader in 827.)
7. 4831/4832 (the 4833 strip) are unidentified. Are they a glow or a gradient?

## 10. Proposed names

* `4820 | VolcanoRockArt | DefineSprite_4820/frame_1: gotoAndStop(random(6)+1) inside 5-4VolFire4`
* `4833 | QualityDetailStrip | DefineSprite_4833/frame_1: _quality HIGH/BEST frame 1 (4831), else frame 2 (4832) and stop checking`
* `5274 | RockingTowerPair8_1Close | 8-1CloseBG child; two RockingTowerArt 5273 with rotspeed 0.08, N 250`
* `5655 | SmokePuffFX | DefineSprite_5655: grow+fade-in 5 f, slow fade-out, removeMovieClip at f19; RobotDefeatSequence, LifeLost`
* `5672 | SparkBurstFX | DefineSprite_5672: fast grow/fade burst; meteor 5719, castle explosions, cutscene meteors`
* `5702 | FireballFlicker | 8-frame pause-aware loop inside 5703, the BowserFire1 frame-1 clip`
* `5704 | FireBurstSmall | BowserFire1 label small and KamekTriangleAttack f3; body hitbox; stops at f15`
* `5705 | FireBurstGround | BowserFire1 label ground and KamekTriangleAttack f5; stops at f13`
* `5719 | FallingMeteorHazard | DefineSprite_5719/frame_3: aims at Mario, MarioHit(1), Explode() with Explode9 and 3 MiniMiniMeteor, respawns at f52`
* `5780 | ExplosionHazardBomb | instance bomb of ExplosionHazard 5781; idle bob, Explode() fade, regrow at f29`
* `5814 | BowserDizzyLoop | 12-frame pause-aware 3-pose loop in BowserRecoverDefeat/BowserAnim (hypothesis)`
* `5894 | OrbGlowPulse | DefineSprite_5894: scale 120 ± 10 % sine, inside Orb of Power 5902`
* `5899 | OrbRingSpin | DefineSprite_5899: +1 °/f, inside 5901/5902`
* `5917 | MeteorDebris | DefineSprite_5917: spawns at _parent.rex/rey, falls ±45°, 1/3 burst into MiniMiniMeteor, respawn`
* `5918 | MeteorDebrisSpawn8_13 | 8-13BG child; rex 0, rey -300; 16 × 5917`
* `5922 | MeteorDebrisSpawn8_14 | 8-14BG/8-15BG child; rex = rey = 0; 5917 + MiniMeteor without a Meteor`
* `5969 | MeteorCore | instance Meteor; spins 0.3 °/f unless nospin; publishes _parent.rex/rey`
* `6088 | BCCollapseAnim | BC-2/BC-3CloseBG; random flip, waits num frames or a Mario-x trigger, 326-frame pause-aware play`
* `6231 | BCCollapseAnimB | BC-3CloseBG; 371 frames, frame-2 pause loop, d32 triggered at x < -2400`
* `6232 | BCCollapseAnimC | BC-3CloseBG; 693 frames, triggered at x < -1600`
* `6236 | RockingTowerGroup8_2Mid | 8-2MidBG/8-7MidBG holder of rocking 5273/5285 and static 5280`
* `6272 | QualityArt8E1_1 | art in StarTintArt8E1_1Back; BGquality HIGH/MEDIUM frame 1 else 2`
* `6338 | StarTintArt8E1_2_2Back | identical to 6300; 8-E1-2-2BackGFX`
* `6342 | StarTintArt8E1_2_2Front | identical to 6300; 8-E1-2-2FrontGFX`
* `6549 | DecoJitterArtPick | DecoLoopJitter child; gotoAndStop(random(4)+1)`
* `6604 | DecoLoopRandomStartWide | DecoClusterSky; like 5002 with 51/100 frames and 70–129 % scale`
* `6671 | KamekFXLoop | 12-frame pause-aware loop in Kamek wave/pipe clips 6677/6687/6691/6707/6775`
* `6753 | RockingBlock9_08Art | 9-08BackGFX and scene 10263; RockingBlock 0.03 °/f, N 260, art 6752`
* `6790 | CutLift9_09 | 7286 frame 9-09; plays when landedon and yspeed >= -3; never instantiated`
* `6791 | Cut9_09StarRoom | 7286 frame 9-09; Starnamenum 52, "Castle Secret Star", ShineSprite starnum 52`
* `7142 | ClockGearInner | DefineSprite_7142: rotates by _parent.speed; frame 3 of 7144`
* `7144 | ClockPart | M3 close-BG gear/bar; speed × BackGFX.clockspeed; frames 1/2/4 rotate the whole clip, 3 rotates 7142`
* `7155 | ClockPistonPingPong | DefineSprite_7155: nextFrame to 60, prevFrame back to 1, forever`
* `7164 | ClockCloseAssembly | M3-1/M3-2/M3-3 close-BG content; frame per course; pendulums, gears, pistons`
* `7286 | CourseArtLibrary | root frame 2 for one frame; frames labelled with course ids place each course's layers`
* `7777 | LDTabIcon | DefineSprite_7777: gotoAndStop(_parent._currentframe) inside tab button 7795`
* `8213 | LDLavaTileBubble | LDTile 536 "Lava"; random start and flip once`
* `8419 | LDTileNameReadout | gotoAndStop(Selected + Tab*50 + 1); txt = TileNameArray<Tab>[Selected]`
* `8446 | LDItemNameReadout | gotoAndStop(Selected + 1); txt = ItemNameArray[Selected]`
* `8576 | LDMovingCloudsPreview | background preview 8586 frame 5; bg1/bg2 scroll 1 px/f, wrap 450`
* `8589 | LDGridSizeGfx | gfx of 8596; one frame, gotoAndStop(gridframe) has no effect`
* `9294 | TitleSpinner | +3 °/f inside 9295 on Title frames 44/1105`
* `9303 | CastleTwinkleGroupCopy | cutscene castle copies; two 2201 with random start`
* `9307 | CinemaCastleGrounds | Title/Intro copy of the castle exterior; sign, 50-star cannon, moat water`
* `9318 | TitleArt1_4 | Title f1174; 1-4 art with RollingBallPath starts 200/300`
* `9334 | TitleArt3_2 | Title f1220; 3-2 art with the Cave-in signs`
* `9339 | Title | root frame 7 instance name Title; 2387-frame title sequence`
* `9350 | MenuScrollStrip | Start backdrop 9374; 75 %/0.375 px or (mid) 100 %/0.75 px scrolling`
* `9351 | MenuScrollStripWide | 9374; 0.75 px/f, wrap 1000`
* `9372 | MenuScrollTile | 9374; RMP() frame, 2 px/f, wrap 345 → +675`
* `9377 | MenuStoryButton | Start page; TransitionF("Story")`
* `9380 | MenuOptionsButton | Start page; TransitionF("Options")`
* `9383 | MenuExtrasButton | Start page; TransitionF("Extras")`
* `9404 | FileSlotOverlay | instance em of slot 9415; delete animation sets Mode deleting, f34 DeleteFile`
* `9415 | FileSlot | four in filem 9434 with file A–D`
* `9418 | FileBackButton | instance bach; TransitionF("Start")`
* `9422 | FilePlayButton | File=HL; LoadFile(); TransitionF("Play")`
* `9427 | FileCopyButton | Mode copying`
* `9430 | FileDeleteButton | Mode deleting; TransitionF("Delete")`
* `9433 | FileCloseButton | HL = undefined`
* `9434 | FileSelectPanel | instance filem; 23-frame open animation; f23 Move = null`
* `9470 | Jukebox | Extras page; 27 songs`
* `9487 | ExtrasCaptionWobble | Extras page decoration; y bob ±6, rotation ±5`
* `9497 | QualityChooserButton | Options; opens 9517`
* `9517 | QualityChooserPanel | Move next/prev by HL; f23 Move = null`
* `9547 | CourseStarIcon | frame 2 if _parent.gotstar == false else 1; inside 9548/9645`
* `9548 | CourseSelectStar | root frame 11 star1..star5`
* `9623 | CourseStarNames | root frame 11 instance Starnames; empty frame-1 DoAction`
* `9624 | CourseRunIn | root frame 11; labels Mario/Luigi, stops at 16/31`
* `9644 | MiniCourseStarNames | root frame 12 instance Starnames; empty frame-1 DoAction`
* `9645 | MiniCourseSelectStar | root frame 12 star1..star3`
* `9722 | LDMenuWipe | instance trans of 9749; starts at end, played from 2 by N()`
* `9750 | CinemaSkipButton | fades to 10 % after 64 f; hover 120 %; click calls _parent.Skip()`
* `9780 | AirshipRotor | 3-frame rotating part, speed default -3`
* `9783 | AirshipRotorRig | 21 × 9780 with speed/frame load handlers; inside airship 9785`
* `9792 | CinemaKoopaPacing | Koopa walk art on a 102-frame tween; random start once`
* `9811 | CinemaCastleGroundsB | Intro2/credits copy of the castle exterior (same handlers as 9307)`
* `9816 | CinemaIdleLoopB | 2-pose loop with random restarts, 9938/10626`
* `9820 | CinemaMoatWater | three WaterSurface (800/88, 220/25, 100/11)`
* `9821 | CinemaCamera | vCam-style camControl: pan/zoom/rotate Course, parallax BG, quake from RumbleNum`
* `9822 | CinemaToadIdleLoop | 2-pose Toad loop with random start/skip`
* `9823 | CinemaToadWalkIn | Toad art 2561 tween; stop at 117`
* `9927 | SpellBurstParticle | 12 in 9931; collapses to (0,0), random rotation each loop`
* `9976 | OrbShard | one of 15 shards (9976–10005) driven by _parent.I/OEF in 10006`
* `10018 | CinemaCastleGroundsC | Intro2 scene 4 / BowserBattle2 copy of the castle exterior`
* `10021 | CinemaMoatWaterB | same water handlers as 9820`
* `10093 | CinemaMeteorFall | meteor 5718 falls and bursts; Re() random x/flip; random skip at f80`
* `10104 | CinemaMeteorFallB | 110-frame variant with skips at f25/f46`
* `10105 | CinemaMeteorImpactScene | 4 × 10104; QuakeX 10 / QuakeY -5 at f76; stop at f158`
* `10106 | CinemaMeteorSummon | Meteor drifting down-left to x 30 with debris and MiniMeteors`
* `10115 | CinemaOrbGlow | Orb of Power with glow and +5 °/f sparkle`
* `10125 | CinemaFallingRubble | random art frame 2–10; falls 6–8 px/f; respawns above at y > 300`
* `10219 | CinemaOneShotMorph | 16-frame morph, stops (unidentified)`
* `10229 | CinemaToadRunIn | Toad tween; sets _parent.toadrun = true at f57`
* `10236 | CinemaToadIdleRandom | wraps Toad art 2553 with a random start`
* `10241 | CinemaToadRunOff | Toad tween; stop at f64`
* `10252 | CinemaMoatClouds | Stuff of 10253; WaterSurface 210/13 and clouds`
* `10257 | CinemaFarBGTint | 10259 farBG; warm star tint on 9807`
* `10258 | CinemaBGTint | 10259 BG; warm star tint on 9809`
* `10293 | KamekFlashbackLoop | intro then loop to repeat (f13) in flashback 10358`
