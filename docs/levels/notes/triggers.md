# Invisible trigger zones: per-instance TriggerBox / CameraOffsetTrigger scripts

This note covers the **318 clip-event scripts** that hand-made courses attach to individual
placements of the invisible `TriggerBox` (#864) and `CameraOffsetTrigger` (#2307). That is
299 `onClipEvent(enterFrame)` handlers on TriggerBoxes, 1 TriggerBox `onClipEvent(load)` with
logic, and 18 CameraOffsetTrigger `onClipEvent(load)` handlers that replace the trigger test.
The scripts are in 82 layers of 81 courses. Per-script status is in
[docs/progress/triggers.csv](../../progress/triggers.csv).

The sprites are described in [level-objects.md §9](../../engine/level-objects.md#9-invisible-triggers).
The rest of this note does not repeat that section or the following engine notes. It links to them:

* camera follow, `CamYchange`, zoom (`CameraZoom`, `Maxzoomout`), `StartClip` and the layer
  model: [input-flow-audio.md §3.1, §3.3](../../engine/input-flow-audio.md#33-camera-inside-charcode-frame_3doactionas314-436)
* music helpers (`PlayMusicAndIntro`, `SongIntro`/`SongRepeat`), `AreaTextClipF`, `MarioHit`,
  death and respawn (`LifeLost`, `ReviveMario`): [input-flow-audio.md §4, §6, §7](../../engine/input-flow-audio.md#4-function-reference)
* the `TextHint` HUD field (EditText 640): [hud-ui.md](../../engine/hud-ui.md)
* Mario's physics variables (`xspeed`, `yspeed`, `air`, `Water`, `fallcount`, `hurtfallcount`,
  `attackFrame`): [player.md](../../engine/player.md)
* per-course placement manifests (all objects, including the load-only `_visible=false`
  handlers that are not listed here): `docs/levels/<course>.md`

**Conventions**

* Paths are relative to `src/as/`. `C.` stands for `_root.Course.Char`, `vx`/`vy` for
  `C.xspeed`/`C.yspeed`, and `gF(a,b,c)` for `_root.groundFriction(a,b,c)` =
  `sign(a)·max(|a|−b,0)/c`, a drag step (`frame_2/DoAction_2.as:11-30`).
* "IN" is `this.hitTest(_root.Course.Char.charClip.body)`, a bounding-box test of the zone
  against Mario's `body` hit clip. "IN(feet)" uses `charClip.feet`.
* "Pause-gated" means the effect runs only while `_root.PauseGame == false &&
  _root.playpause == false`.
* Zone sizes come from the display list. The TriggerBox draws shape 84 (500 × 59.7 px)
  under a matrix of 0.106 × 0.268 offset by +45.6 px, so its unscaled box is **53 × 16 px**
  centred on the placement point. CameraOffsetTrigger draws shape 2306, **100 × 100 px**
  centred. The tables give the axis-aligned size after the placement's scale and rotation.
* The game runs at 32 fps. "Tick" means one frame.
* Guesses are marked **(hypothesis)**.

## 1. Method

1. **Clustering.** Each script was normalised: every string became `"S"`, every number
   `N`, and whitespace was collapsed. Scripts were then grouped by MD5. This gave 75
   normalised shapes. Shapes that differ only in a name (`restart1` vs `restart2`), in the
   direction of an operator (`+=`/`-=`), or in an extra gate were merged by hand into the
   13 behaviour clusters of §3 (Z1–Z3 and CP/CPc each count as one). The remaining 15 single scripts are the one-offs of §5. The
   force-field family (§3.11) is one cluster with 31 normalised variants, and each instance's
   formula is given in its table row.
2. **Placement data.** Course, layer, frame, depth, x/y, scale, rotation, instance name and the
   placement's load parameters come from `data/level_objects.csv` (match on `script_dir`).
3. **Lifetime.** Most course BackGFX timelines do not stop on frame 1. They play
   1 → 2 → … until a frame script calls `stop()`, `gotoAndStop(…)` or `nextFrame()`.
   I walked the display list of every course layer in the SWF (PlaceObject/RemoveObject per
   frame) to get each placement's frame range, and read the layer's frame scripts to find
   where it comes to rest. Placements that are removed before the rest frame exist only
   while BackGFX passes through frames 2–3 right after the course is built. These are
   marked **†** in the tables and explained in §2.
4. **Cross-checks.** Every `restartN` a checkpoint reads was checked against the named
   placements of the same layer and frame range. Every arrival point (literal
   `changecourse`/`StartChar` coordinates in `src/as`) was tested against the boxes of the
   † placements.

## 2. Zone lifetimes: rest frame vs. entry ticks

`StartChar` attaches `<id>BackGFX` (`frame_3/DoAction.as:50`), so the layer starts on frame
1 and advances one frame per tick until a frame script stops it. Examples: `1-3BackGFX`,
`3-2BackGFX`, `C-10BackGFX` and `M3-2BackGFX` stop on frame 4
(`DefineSprite_3619_1-3BackGFX/frame_4/DoAction.as:1`), most others on frame 3. A placement
that exists only on frames 2–3 of such a layer is created on the first ticks and removed
when the layer reaches its rest frame. Its `enterFrame` handler runs once or twice in all
(the exact count depends on AVM1 event order and was not measured, **(hypothesis)**).

There are 21 such scripts. I tested the literal `changecourse(…)` character positions
against their boxes. All but one sit on an **arrival point**:

| Course, depth | Effect | Arrival inside the box |
|---|---|---|
| C-3 45 | kick `vx=1, vy=−20` | from C-8 at (−250, 0) (`DefineSprite_3115_C-8BackGFX/frame_2/DoAction.as:42`) |
| C-10 317 | kick `vx=−4, vy=−16` | from C-9 at (−360, −355) (`DefineSprite_3143_C-9BackGFX/frame_3/DoAction.as:26`) |
| C-13 2 | kick `vx=0, vy=−16` | from C-1 warp 2 at (950, −50) (`DefineSprite_2565_C-1BackGFX/frame_1/DoAction.as:65`) |
| 3-2 617 | checkpoint `restart2` and kick (7, −15) (O14) | from 3-7 at (2120, 0) (`DefineSprite_4331_3-7BackGFX/frame_2/DoAction.as:60`) |
| 8-10-b 527 | kick `vy=−14, vx=−2` | from 8-10 at (500, −10) (`DefineSprite_5532_8-10BackGFX/frame_3/DoAction.as:26`) |
| 9-03 162 | `Switched = "gone"` (O11) | from 9-03-D at (1100, 500) (`DefineSprite_6561_9-03-DBackGFX/frame_3/DoAction.as:24`) |
| 9-10-2 671 (f2) | checkpoint `restart1` and kick (O15) | from 9-10 at (700, −1500) (`DefineSprite_6797_9-10BackGFX/frame_3/DoAction.as:78`) |
| 8-E1-2-2 409 (load) | area text (O9) | from 8-E3-1 (1030, −730) and Castle (964, −783) |
| 8-E3-1 709 | drop and zero-damage hit (O10) | every (0, 0) arrival: door `"8-E3-1"` (`frame_3/DoAction_3.as:1157`), post-key exit (`DefineSprite_1707/frame_255/DoAction.as:2`, `DefineSprite_2072/frame_252/DoAction.as:2`), boot (`frame_10/DoAction.as:15`) |
| M3-2 615 | kick `vy=−20`, random vx | from M3-1 at (0, 0) (`DefineSprite_7176_M3-1BackGFX/frame_3/DoAction.as:27`) |
| 1-3 520, 3-4 294/296, 6-1-2 441, 6-4 500, M3-3 291/293 | kicks | arrivals with `uptransition2` ("from below") whose y is constant and whose x is Mario's x in the previous area. The boxes are horizontal strips at that y: 1-3 y=0 (`DefineSprite_3609_1-1BackGFX/frame_3/DoAction.as:45`), 3-4 y=450 (`DefineSprite_4205_3-2BackGFX/frame_4/DoAction.as:116`), 6-1-2 y=120 (`DefineSprite_4999_6-1BackGFX/frame_3/DoAction.as:44`), 6-4 y=350 (`DefineSprite_4947_6-1-2BackGFX/frame_4/DoAction.as:95`), M3-3 y=0 (`DefineSprite_7213_M3-2BackGFX/frame_4/DoAction.as:43`) |
| 6-3 889 | kick | probably the `uptransition2` arrival from 6-2 at x=100 with a variable y (`DefineSprite_4979_6-2BackGFX/frame_3/DoAction.as:90`) **(hypothesis)** |
| 1-3 522 | `C._x += 200` (O13) | the left end of the 1-3 arrival strip (x < −2107) |
| 3-2 621 | the `restart2` marker itself | exists only while O14 needs it |
| 9-03-2 796 | kick `vx=12, vy=−2` | **none found.** The only entry, from C-10, lands at (−270, −990) (`DefineSprite_3171_C-10BackGFX/frame_4/DoAction.as:95`), far above the box (y −137…45) |

So the "launchers" of level-objects §9.1 that sit on frames 2–3 are **entry kicks**. They
throw Mario out of the pipe or up through the floor he arrives from, and they disappear
before play starts. `ReviveMario` calls `StartChar` again (`frame_3/DoAction_3.as:1338-1349`),
which rebuilds BackGFX. A respawn point inside one of these boxes therefore fires it again
**(hypothesis, not tested)**.

Some layers rest on a frame that depends on game state. Those rows give the frame range
from the display list, and the condition is:

* `1-5`, `4-11`: frame 1 holds an intro camera pan; `nextFrame()` after 150 ticks
  (`DefineSprite_3928_1-5BackGFX/frame_1/DoAction.as:26`). All their zones are on frame 2.
* `4-10`: frame 2 only for star 3 (`DefineSprite_4531_4-10BackGFX/frame_1/DoAction.as:2-5`).
  King Boo's intro sends it to frame 3 (`DefineSprite_903/frame_44/DoAction.as:6`).
* `2-1`: `gotoAndStop(Starnum + 2)` (`DefineSprite_3969_2-1BackGFX/frame_3/DoAction.as:47`),
  so depth 884 (frame 6 only) exists for star 4 only.
* `4-3`: `gotoAndStop(count + 3)`, frames 3–6.
* `4-7`: frame 1 unless `lvl4GreenSwitch`, which selects frame 2
  (`DefineSprite_4455_4-7BackGFX/frame_1/DoAction.as:1-7`). Depth 281 exists only on frame 1.
* `9-05`: frame 3 until Mario enters the `Star` state, then frame 4. Most 9-05 zones are on frame 3 only.
* `C-7`: frame 2, or frame 3 when `Star[46]` is set. Its zones exist on both.

---------------------------------------------------------------------------

## 3. Clusters

| ID | Cluster | Scripts | Courses |
|---|---|---:|---|
| Z1/Z2/Z3 | camera zoom-out zone (ungated / HIGH+BEST only / not LOW) | 62 / 18 / 12 | 47 |
| RM | `restartN` respawn marker (empty handler) | 35 | 23 |
| CP, CPc | checkpoint (copy a marker / constant into `StartClip`) | 42 + 3 | 25 + 2 |
| CO | CameraOffsetTrigger with a speed-gated `FindTrigger` | 18 | 6-6, 8-8, 8-E3-2 |
| SS | footstep-sound zone | 11 | Castle, 4-3, 4-4, 4-10 |
| HZ | hint text zone | 9 | Castle, 4-10, 8-E1-1, 8-E1-1-2, 8-E1-2, 9-07 |
| RF | room-cover flag `inroom` | 7 | C-13, K-1 |
| EK | entry kick (set velocity; † only) | 14 | 12 |
| CV | conveyor | 10 | M3-2, M3-3 |
| FD | fall-state reset | 5 | 3-1, 3-2, 3-5 |
| TT | switch-platform timer skip | 4 | M2-3 |
| LG | low-gravity zone | 2 | 6-3 |
| FF | force field (wind, updraft, current, drag) | 51 | 13 |
| O1–O15 | one-offs | 15 | §5 |

### 3.1 Z1/Z2/Z3: camera zoom-out zones (92 scripts)

Template (`DefineSprite_1012_4-2BackGFX/frame_2/PlaceObject2_864_181/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-26`):

```
if (IN [&& quality gate]) {
    if (pause-gated) {
        if (savezoom == undefined) savezoom = _root.CameraZoom;   // remember once
        if (_root.CameraZoom > T) _root.CameraZoom -= 1;           // step 1 per tick
    }
} else if (savezoom !== undefined) {
    if (_root.CameraZoom < savezoom) _root.CameraZoom += 1;        // ease back
    else savezoom = undefined;
}
```

* **Variable:** the target `T` (the table's "→ T"). Values for Z1+Z2+Z3: 75 ×37, 50 ×14,
  85 ×14, 65 ×12, 80 ×9, 60 ×4, 70 ×1, 90 ×1. The step is 1 per tick except M3-1 depth 474,
  which zooms out by 2 per tick.
* **Gates:** Z1 has none. Z2 adds `_root._quality !== "LOW" && _root._quality !== "MEDIUM"`.
  Z3 adds only `!== "LOW"`. The engine's default quality is `QualityArray[1]` = `"MEDIUM"`
  (`frame_3/DoAction_2.as:435-437`), so the 18 Z2 zones do nothing at default quality.
  1-1's only zoom zone is one of them. When the gate is false, the handler takes the
  "outside" branch, so the zoom is restored correctly.
* **Consumer:** `CharCode` clamps `CameraZoom` to `[Maxzoomout, Maxzoomin]` after the zone
  has run (the root handler runs last, see `tools/research/avm1-order/README.md`). `CameraZoom2`
  then eases toward it by 1/20 of the difference per tick (`frame_3/DoAction.as:357-361`).
  `StartChar` resets `CameraZoom = 100` on every area load (`:115`).
* The restore branch is not pause-gated, so the zoom also eases back during pause.
* Overlapping zones with different targets (6-6 494/498/500 with 518, M3-3 f4 293 with 295)
  both step `CameraZoom`. Inside both, the zoom falls 2 per tick. After leaving the shallower
  zone, its +1 restore cancels the deeper zone's −1 until Mario also leaves the deeper zone.
  Every `savezoom` is restored eventually, so the stall never outlasts the overlap.
* **Bug, Castle:** both Castle zones (155, 157) target 65, but `CastleMaxzoomout = 75`
  (`frame_3/DoAction_2.as:123`, read by `frame_3/DoAction.as:125-131`). Every −1 is clamped
  back the same tick, so these zones stop at 75.
* **Special placement:** the 3-3 zone at depth 2 is the instance **`invisground`** in
  `3-3Platforms` (15 × 156 px). `invisground` is the clip that the engine makes passable
  while the Invisible cap is active and that keeps the cap's timer alive
  (`frame_4/DoAction.as:965,1206-1216`). This one also carries a zoom-out-to-65 script, so the
  camera pulls back while Mario walks through the wall. It looks like a copied zoom zone that
  was renamed **(hypothesis)**.
* The C-13 zoom-**in** zone (`CameraZoom < 150 → += 1`) has the same skeleton with the
  comparisons reversed. It is listed as one-off O1.

### 3.2 RM: restart markers (35 scripts)

Every script of the form `if(!IN){}` (empty body, `DefineSprite_3431_K-1BackGFX/frame_3/PlaceObject2_864_1103/…enterFrame.as:2-4`)
is on a placement **named `restart1`…`restart4`**: 35 of 35. The markers are 10 × 10 px
(scale 18.9 % × 62.5 %). They exist only so that CP checkpoints and scripted sequences can
read their position (`DefineSprite_6707/frame_2/DoAction.as:1-2`, `DefineSprite_6775/frame_2/DoAction.as:1-2`).
The empty handler does nothing. It was probably copied along with a template box. These are
the "35 empty" boxes of level-objects §9.1. Six more markers (1-4 ×2, 9-08, M1-2 ×2, M2-3)
have only a load handler and are not in this list.

### 3.3 CP / CPc: checkpoints (45 scripts)

```
if (IN) { BackGFX.StartClip._y = BackGFX.restartN._y; BackGFX.StartClip._x = BackGFX.restartN._x; }
```
(`DefineSprite_3711_1-4BackGFX/frame_3/PlaceObject2_864_859/…enterFrame.as:2-6`). Markers:
`restart2` ×20, `restart3` ×11, `restart1` ×8, `restart4` ×3. The handler is not pause-gated,
which does no harm because it only copies a position. **CPc** (8-E5-1 660, 8-E5-3 764/766)
writes constants instead (`DefineSprite_6431_8-E5-1BackGFX/frame_3/PlaceObject2_864_660/…:4-5`).

* **Consumer:** `StartClip` is the empty clip that `StartChar` creates in BackGFX at the
  spawn position (`frame_3/DoAction.as:68-72`). `LifeLost` copies it into `saveX/saveY`
  (`DefineSprite_7502_LifeLost/frame_1/DoAction.as:2-3`) and respawns there via
  `ReviveMario` (`…/frame_59/DoAction.as:1`). See input-flow-audio §3.1 and §7.2.
* The checkpoint box is usually a large zone a little before its marker, and the marker is
  where Mario reappears.
* Five checkpoint boxes are also the course's **exit box `warp1`**: 8-10 555, 8-13 498,
  8-14 511 and 8-15 253 (all `restart3`), and 8-10-b 529 (`restart4`). The layer's frame
  script polls `this.warp1.hitTest(feet)` to leave the area
  (`DefineSprite_5725_8-13BackGFX/frame_3/DoAction.as:5-28`).
* **Bug (verified in the display list):** 8-13, 8-14 and 8-15 have **no `restart3`**. 8-13
  has no restart marker at all, and 8-14/8-15 have only `restart2`. Their `warp1` boxes run
  the 8-10 checkpoint code unchanged and assign `undefined` to `StartClip._x/_y`. AVM1 ignores
  `undefined`/NaN writes to `_x`/`_y` **(hypothesis)**, and touching the box changes the area
  anyway, so the bug has no visible effect. It is a copy-paste leftover.
* All other marker references resolve to a marker that exists on every frame the checkpoint
  exists. This includes 3-2 617, whose `restart2` is itself a † placement.

### 3.4 CO: CameraOffsetTrigger overrides (18 scripts)

Each is a #2307 `onClipEvent(load)` that sets the three parameters and **replaces
`FindTrigger`**, so the trigger depends on Mario's vertical speed:

```
t = "Y"; amount = A; speed = S;
FindTrigger = function() { Trigger = IN && _root.Course.Char.yspeed < 3; };   // A > 0
FindTrigger = function() { Trigger = IN && _root.Course.Char.yspeed > 0; };   // A < 0
```
(`DefineSprite_5128_6-6BackGFX/frame_3/PlaceObject2_2307_502/CLIPACTIONRECORD onClipEvent(load).as:2-9`)

| Variant | Count | A, S, condition |
|---|---:|---|
| look up | 11 | `amount 50` (×10) or `60` (8-8 593), `speed 5`, while `yspeed < 3` (rising, standing or barely falling) |
| look down | 7 | `amount −100, speed 5` (×5) or `−50, speed 10` (6-6 514/516), while `yspeed > 0` (falling) |

* **Consumer:** the sprite's own frame script (`DefineSprite_2307/frame_1/DoAction.as:28-53`)
  eases `count` toward `|amount|` at rate `1/speed` while `Trigger` is true. It adds the change
  to `_root.CamYchangeVar` (subtracts it for a negative `amount`) and writes
  `_root.CamYchange = CamYchangeVar + 50` every tick. `CharCode` reads `CamYchange` as the
  vertical camera offset (`frame_3/DoAction.as:316`). A larger value places Mario lower on
  screen and shows more above him.
* Look-up and look-down boxes alternate up the vertical shafts of 6-6 (x≈1589), 8-8 and 8-E3-2:
  climbing shows what is above, and falling shows what is below.
* **Order independence:** frame 1 fills in defaults only when a value is `undefined`
  (`:2-24`), and for `t = "Y"` no sign flip happens. The load values therefore win whether the
  load event or the frame-1 script runs first (open question 1 of level-objects.md).
* **Correction to level-objects §9.2:** it says no level overrides `FindTrigger`. These 18
  placements do.

### 3.5 SS: footstep-sound zones (11 scripts)

`if (pause-gated && IN) { _root.changestep = 3; _root.StepSound = S; }`
(`DefineSprite_2432_CastleBackGFX/frame_3/PlaceObject2_864_159/…enterFrame.as:2-9`).

* `S = "step-wetwood"` in Castle (159, the bridge area **(hypothesis)**) and 4-10 (275, 277).
* `S = "Mario-Step"` in 4-3 (×2) and 4-4 (×6). There `defaultstep` is `"step-wetwood"`
  (`frame_3/DoAction_2.as:372-373`), so these boxes mark non-wooden floor.
* **Consumer:** the player code resets `StepSound` to `defaultstep` once `changestep--`
  drops below 0 (`frame_4/DoAction.as:1287-1290`). The zone sound therefore persists for
  4 ticks after Mario leaves. Metal Mario and puddles override it (`:1291-1298`).
  `playWalkSound` plays `StepSound` (`frame_3/DoAction.as:570-580`).

### 3.6 HZ: hint text zones (9 scripts)

```
if (IN [&& gate]) { if (pause-gated) _root.TextHint = mess; }
else if (mess == _root.TextHint) _root.TextHint = "";
```
(`DefineSprite_6280_8-E1-1BackGFX/frame_3/PlaceObject2_864_293/…enterFrame.as:2-12`).
`mess` is set by the placement's load handler. The texts are in the tables.

* **Consumer:** EditText 640 in the Stats clip is bound to `_root.TextHint`
  (hud-ui.md). `StartChar` clears it (`frame_3/DoAction.as:10`). The handler clears only its
  own text, so it does not erase a hint written by another source.
* Gated variants (each one script):
  * Castle 302, "Press Up to enter a door", only while `TotalStars <= 0 && Star[39] == false`
    (a new file before the tutorial star). The whole block is gated, including the clear.
  * 4-10 143/145, "Hit this switch to open the Windows", only while
    `FrontGFX.Boo.HP > 2`. King Boo's own code shows the follow-up hint
    (`DefineSprite_933/frame_3/DoAction.as:8-15`). These zones exist only on frame 3 (§2).
  * 8-E1-1 291, "No Mario! Go Left and read that Sign!", only while
    `Course.Platforms._currentframe == 1`. Reading the controls sign moves Platforms to
    frame 2 (`DefineSprite_6280_8-E1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_115/…load.as:4-7`).

### 3.7 RF: room-cover flags (7 scripts)

`if (IN) _parent.inroom = true|false;` (`_parent` is `Course.BackGFX`).

* **Consumers:** `BowserPlanRoomCover` #3260 in C-13 FrontGFX
  (`DefineSprite_3260/frame_1/DoAction.as:4-46`) fades out at 2 alpha per tick, starts
  `"BowserPlan-Intro/Repeat"` once and puts `Course.Platforms` on frame 2 while
  `inroom == true`. It reverses all of this, including restarting `"InsidetheCastleWalls"`,
  when `inroom` is false. `RoomCoverFade` #3440 in K-1 FrontGFX
  (`DefineSprite_3440/frame_1/DoAction.as:1-11`) fades at ±3 per tick.
* True boxes sit inside the room entrance and false boxes outside it, so the flag latches.
  C-13 also has O2, which sets the flag when Mario spawns inside the room.

### 3.8 EK: entry kicks (14 scripts, all †)

`if (IN) { C.xspeed = …; C.yspeed = …; }`. There are three normalised shapes: random x and
fixed y (`b3add122`, ×6), constant x and y (`484cbe3f`, ×4, plus 8-10-b in the reverse
statement order), and y only (`453749cd`, ×2). M3-3 f2 293 sets `vx = 3 + rnd` only. None is
pause-gated. §2 explains where they fire. The 9-03-2 kick has no reachable arrival point.

### 3.9 CV: conveyors (10 scripts, M3-2/M3-3)

```
if (pause-gated) {
  if (this.hitTest(feet) && C.air == false) { landon = true; C._x ±= N; }
  else { if (landon == true) C.xspeed ±= N; landon = false; }
}
```
(`DefineSprite_7213_M3-2BackGFX/frame_3/PlaceObject2_864_605/…enterFrame.as:2-17`; the load
sets `landon = false`). Values: +2 ×5, +3 ×1, −2 ×3, −1 ×1. The `xspeed` kick on leaving
keeps Mario's momentum, for example when he jumps off. The boxes cover the clock's moving
belts **(hypothesis: art not inspected)**.

### 3.10 FD: fall-state resets (5 scripts)

`if (pause-gated && this.hitTest(feet)) C.hurtfallcount = 0;` in 3-1 ×2, 3-2 629 and 3-5 1020
(`DefineSprite_4171_3-1BackGFX/frame_3/PlaceObject2_864_679/…:2-9`). 3-2 627 resets
`fallcount` instead.

* `hurtfallcount` grows while Mario falls fast (`frame_4/DoAction.as:139-143`), and landing
  with `hurtfallcount > 3` costs HP (`frame_4/DoAction_3.as:18-25`). A reset on the landing
  spot cancels fall damage there.
* `fallcount` only feeds the landing lag `landtime = round(fallcount/8) − 2`
  (`frame_4/DoAction.as:1037`), not damage. The 3-2 627 box therefore shortens the landing
  stun and does not prevent damage. This corrects the "fall-damage reset" wording in
  level-objects §9.1, which lists both counters together.

### 3.11 FF: force fields (51 scripts, 31 variants)

Shared skeleton: `if (pause-gated && IN [&& cond]) { modify C.xspeed / C.yspeed [/ fallcount / Power] }`,
applied every tick inside the zone. The per-instance formula is the "Key values" cell of
§6. Every instance is therefore described individually, including the single-variant ones.
Building blocks:

* **Updraft / lift:** `vy -= k`, often with a drag step `vy = gF(vy, b, c)` first. Many reset
  `fallcount = 0` (shorter landing lag, §3.10). Examples: the C-7 basement zones, 9-05
  "Secret of the Sky" columns, 6-3.
* **Wind / current:** `vx ±= k` with a drag step. Some are gated on `C.Water == true`
  (6-1-2 water currents, the Castle moat current at 149) or on `C.air == true` (6-1, 9-03).
* **Damping:** M1-2 1054/1056 `vy *= 0.98 (0.95)`, with an extra `×0.9 (0.7)` while falling
  (sand slows a fall **(hypothesis)**). 7-2 477 brakes leftward speed above 3. 4-7 281
  drags `vy` in the air and adds `+1` when falling faster than 3. It starts only after a
  6-tick delay (`count > 5`, load sets `count = 0`).
* **FLUDD refill:** 6-3 895/899/905/907 also add `Power += 3` per tick (hover fuel; `CharCode`
  clamps it to `TotalPower`, `frame_3/DoAction.as:222-223`).
* **Conditional:** 9-05 545/547 work only once `RedCoins >= 8` (the column to the star).
  9-05 521/549 add lift only while `vy > −2`. 6-3 909 adds lift only while rising (`vy < 0`).
* **Nested pairs:** 9-05 529+531 and 537+539 share a centre. A wide box (148/177 px, −0.5)
  surrounds a narrow core (46/55 px, −0.6), so the lift is −0.5 at the edges and −1.1 in
  the core. 9-05 545+547 (−0.6 wide, −0.7 core) and C-7 160+162 (253 vs 206 px, 10 px apart)
  follow the same scheme. A stronger centre of a column looks deliberate **(hypothesis)**.
* **Bug (pause):** the Castle moat current (149) is the only additive force field without the
  pause gate. Mario's own physics are frozen under pause, but this handler keeps running
  `vx = gF(vx,0.03,1.02) − 0.5`, which converges to `vx ≈ −24`. Pausing while swimming in it
  should therefore release Mario with a strong leftward shove **(hypothesis: not tested)**.

### 3.12 TT: M2-3 switch-platform timer (4 scripts)

`if (BackGFX.blok.count > 0 && IN) BackGFX.blok.count = Math.max(BackGFX.blok.count, N);`
with N = 500, 750, 850, 999 at four boxes that climb from y≈1100 to y≈780
(`DefineSprite_7117_M2-3BackGFX/frame_3/PlaceObject2_864_1597/…enterFrame.as:2-8`).

* **Consumer:** `blok` is `SwitchPlatformTimer` #7116. After its switch, it **counts up**
  from 0 to `durations = 1000`, ticking faster past 50/75/90 %. Above 1000 it fades, resets
  `count = 0`, clears `_parent.SwitchPL` and returns to frame 1
  (`DefineSprite_7116/frame_1/DoAction.as:4-6`, `frame_2/DoAction.as:13-44`).
* Because the counter counts up, `max(count, N)` **advances** the timer. Reaching the 999 box
  ends the switch platforms on the next tick. This fits "turn the platforms off once Mario has
  climbed past them". It also fits a designer who expected a countdown and meant "leave at
  least N ticks". Which one was intended is open (§8).

### 3.13 LG: low-gravity zones (2 scripts, 6-3)

```
if (IN) { if (pause-gated) { Power += 3; if (savegrav == undefined) { savegrav = gravity; gravity *= k; } } }
else if (savegrav !== undefined) { gravity = savegrav; savegrav = undefined; }
```
k = 0.5 (903) and 0.75 (913). `_root.gravity` is the global that the player physics read.
`StartChar` resets it per course (input-flow-audio §4). The two boxes do not overlap. If two
overlapping zones had both saved, leaving them in the wrong order could restore the reduced
value.

---------------------------------------------------------------------------

## 4. Notes for other engine docs (not edited here)

1. **level-objects §9.1:** the 35 "empty" boxes are the `restartN` markers (§3.2). "Fall-damage
   reset" mixes `hurtfallcount` (damage) and `fallcount` (landing lag) (§3.10). The 30 "skipped
   at LOW/MEDIUM" zoom zones are 18 skipped at LOW and MEDIUM plus 12 skipped at LOW only
   (§3.1). One of the 93 zoom zones zooms **in** (O1). The frame-2/3 "launchers" are
   entry kicks that exist only for the first ticks (§2).
2. **level-objects §9.2:** 18 placements override `FindTrigger` (§3.4).
3. **input-flow-audio §3.3:** `CharCode` writes `CamYchange = (80 − CamYchange)/10` in the air
   and `(50 − CamYchange)/10` on the ground (`frame_3/DoAction.as:318-325`). That is an
   assignment, not an ease. In a course **without** a CameraOffsetTrigger it settles near
   50/11 ≈ 4.5 px (80/11 ≈ 7.3 in the air), not 50/80. Every #2307 instance overwrites
   `CamYchange = CamYchangeVar + 50` each tick before `CharCode` runs. In courses that
   contain any #2307, the camera therefore uses a steady +50 offset plus the trigger offsets.
   This is derived from the code; the visible difference was not checked.
4. **world-9.md open question (9-03 frame 3):** frame 3 of `9-03BackGFX` is passed only
   during the first ticks. The `"gone"` box fires only for the arrival from 9-03-D (§2, O11).

---------------------------------------------------------------------------

## 5. One-off scripts

**O1. C-13 61: zoom in.** The §3.1 skeleton reversed: inside, `CameraZoom += 1` up to 150;
outside, it eases back down to `savezoom`. The box (201 × 175) covers the painting-return point
`PaintingPosition[8]` = (943, −287) inside the Bowser-plan room. C-13's `Maxzoomout` is 100 (`frame_3/DoAction_2.as:138`), and the default
`Maxzoomin` 200 allows 150.
`DefineSprite_3253_C-13BackGFX/frame_4/PlaceObject2_864_61/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-26`.

**O2. C-13 67: arriving inside the plan room.** The load sets `count = 0`. Then:
`count++; if (count < 3 && IN) { C.charClip.frame.changemusic = false; _parent.inroom = true; }`.
It acts only on the first two ticks after the room is built. The 566 × 353 box covers all
three arrivals that land inside the room: `PaintingPosition[8]` = C-13 (943, −287)
(`frame_3/DoAction_2.as:389`, used by `ReturnToCastle`), door `"C-13-Warp"` (1066, −215)
(`frame_3/DoAction_3.as:1144`) and the C-1 warp (950, −50). `inroom = true` makes the room
cover vanish and starts the BowserPlan music immediately (§3.7). `changemusic = false` is read by
the player's star-exit animation (sprites 1707/2072, which the Char shows as `charClip.frame`).
That flag stops the animation from playing `"exit-painting"` and restarting
`"InsidetheCastleWalls"` (`DefineSprite_1707/frame_1/DoAction.as:2,13-16`,
`frame_101/DoAction.as:7-10`, `frame_126/DoAction.as:1-4`). Without it, returning from a course
into this room would overwrite the BowserPlan theme. On other arrivals `charClip.frame` is a
normal pose clip, and the write is harmless.
`…/PlaceObject2_864_67/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-8`.

**O3. K-1 1099: cancel the Invisible cap.** `if (IN && Invisible && PowerTimer >= 0) { if (PowerTimer >= 2) PowerTimer = 1; }`.
The next player tick decrements the timer to 0, which ends all caps and calls
`PlayMusicAndIntro` (`frame_4/DoAction.as:1305-1314`). The box overlaps the K-1 room's
`inroom = true` box (1095). Entering that room therefore removes invisibility. This is
level-objects §9.1's "cut the Invisible cap timer".
`DefineSprite_3431_K-1BackGFX/frame_3/PlaceObject2_864_1099/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-8`.

**O4. M2-3 1605: hold the Invisible cap.** `if (IN && Invisible && PowerTimer >= 0) { if (PowerTimer <= 2) PowerTimer = 6; }`.
While Mario is inside, the cap cannot expire. This is the same idea as the engine's own
`invisground` rule (`frame_4/DoAction.as:1206-1216`), applied to a 104 × 172 area. Not
pause-gated, which is harmless because the timer does not run under pause.
`DefineSprite_7117_M2-3BackGFX/frame_3/PlaceObject2_864_1605/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-8`.

**O5. 2-5 410: entering the igloo.** Once per placement (`touch`):
`AreaTextClipF("Snowman's Land:\r<i>The Secret of the Igloo</i>", 1)`, then `CanSwitchFludd = false`,
`Fluddpow = ""` and the `"FluddSwitch"` sound on `Mariosound`. FLUDD is taken away and Shift
can no longer cycle nozzles (`frame_4/DoAction.as:49`). The placement's load sets
`_root.CanSwitchFludd = true` and `touch = false`. The next `StartChar` resets the flag as well
(`frame_3/DoAction.as:124`).
`DefineSprite_4120_2-5BackGFX/frame_3/PlaceObject2_864_410/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-16`.

**O6. 5-2 264: anti-squish zone.** `if (pause-gated && IN) _root.AntiSquish = 3;`. The
crush check `… && _root.AntiSquish-- <= 0` (`frame_4/DoAction.as:964-965`) then cannot fire
while Mario is inside, or for 3 ticks after. The box (802 × 446) presumably covers a moving
ceiling or crusher **(hypothesis)**.
`DefineSprite_4717_5-2BackGFX/frame_3/PlaceObject2_864_264/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-9`.

**O7/O8. 8-6 537 and 539: music switch.** 8-6 is entered from 8-2 without a music reset, so
the BowserTrap theme continues (`frame_3/DoAction_3.as:1048-1050`).
* 537, at the cave section: if `_parent.musicswitch !== true`, it sets the flag,
  `SongIntro = SongRepeat = "HazyMazeCave-Haze"` and calls `PlayMusicAndIntro()`.
* 539, near the `restart3` checkpoint: if the flag is `true`, it clears it, restores
  `"BowserTrapIntro"`/`"BowserTrapRepeat"` and restarts the music.

Because `SongIntro`/`SongRepeat` are updated, a respawn restores the right song
(`ReviveMario` → `PlayMusicAndIntro`, input-flow-audio §7.2). A respawn rebuilds BackGFX and so
clears `musicswitch`. After dying in the cave and respawning at `restart2`, Mario passes 537
again, which restarts the Haze track from the beginning. This is a small audible restart
**(hypothesis)**. 539 sits on the `restart3` checkpoint box (549), so the two act together.
`DefineSprite_5448_8-6BackGFX/frame_3/PlaceObject2_864_537/…enterFrame.as:2-8`, `…_539/…:2-8`.

**O9. 8-E1-2-2 409 (load): area text on arrival.** `_visible = false; if (IN) AreaTextClipF("Mushroom Kingdom (Tutorial)", 45);`.
It runs once when the † placement is created. The text appears only for arrivals inside the
box: from 8-E3-1 and from the Castle (§2), not for the normal tutorial path. `AreaTextClip`
removes itself unless `AreaTextAppear` is set or `Starnamenum == 0`
(`DefineSprite_7544_AreaTextClip/frame_1/DoAction.as:9-16`).
`DefineSprite_6339_8-E1-2-2BackGFX/frame_2/PlaceObject2_864_409/CLIPACTIONRECORD onClipEvent(load).as:2-6`.

**O10. 8-E3-1 709: dropped into the Outskirts.** † box 120 × 120 at (0, 0):
`C._y -= 400; MarioHit(0, 6, −7, −2, 10, "Mario-Squish", true);`. Mario is moved 400 px up and
then takes a zero-damage hit: `blink = 6`, `yspeed += −7`, `xspeed += −2`, `hpcoincount = 0`
(`frame_3/DoAction_3.as:8-27`). After the move he is outside the box, so it fires once. This
suits the scene after Bowser's first key (`DefineSprite_1707/frame_255/DoAction.as:2`), where
Mario is thrown out of the castle. It also fires for the plain castle door `"8-E3-1"` and for a
file loaded with `BowserKey1 && !Star[41]` (`frame_10/DoAction.as:13-15`), since all of them
arrive at (0, 0) **(hypothesis: that the drop is meant for every arrival)**.
`DefineSprite_6351_8-E3-1BackGFX/frame_3/PlaceObject2_864_709/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-6`.

**O11. 9-03 162: gate already open.** `if (IN) BackGFX.Switched = "gone";`. On the "gone" value,
`SwitchGateBar` #6540 drops by 160 px at once and stops its handler
(`DefineSprite_6540/frame_1/DoAction.as:5-9`). Pressing the switch instead plays the 32-tick
cutscene (`SwitchClip` load sets `_parent.Switched = true`). The † box covers only the
arrival from 9-03-D (1100, 500). Coming back from the area behind the gate therefore finds it
open.
`DefineSprite_6541_9-03BackGFX/frame_3/PlaceObject2_864_162/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5`.

**O12. M1-2 1052: forced dive.** `if (IN && pause-gated) { C.attack = true; C.attackFrame = "Dive"; }`
every tick inside a 171 × 135 box. Mario is held in the belly-slide/dive state (see player.md).
It is probably a sand chute **(hypothesis)**.
`DefineSprite_7043_M1-2BackGFX/frame_3/PlaceObject2_864_1052/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-9`.

**O13. 1-3 522 (f2): arrival shift.** † `if (IN) C._x += 200;`. Not pause-gated. The 828 × 488
box covers the left end (x < −2107) of the 1-3 arrival strip from 1-1. An arrival there is
pushed 200 px right per tick while it stays inside, at most two ticks. This presumably keeps
Mario from appearing inside a wall at the far left **(hypothesis)**. The same depth is reused
on frame 4 by an unrelated wind zone.
`DefineSprite_3619_1-3BackGFX/frame_2/PlaceObject2_864_522/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5`.

**O14. 3-2 617 (f2): checkpoint and kick.** † `StartClip ← restart2` (the † marker 621 at
(2292.1, −121.85)), then `vx = 7, vy = −15`. Arriving from 3-7 at (2120, 0) makes the arrival
area the respawn point and throws Mario right and up out of the entry.
`DefineSprite_4205_3-2BackGFX/frame_2/PlaceObject2_864_617/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-8`.

**O15. 9-10-2 671 (f2): checkpoint and kick.** † `StartClip ← restart1` (580.7, −1726.4), then
`vx = −5 + rnd·4, vy = −20`. This handles the arrival from 9-10 at (700, −1500). The same depth
671 is a pause-gated wind `vx += 0.1` on frames 4–5.
`DefineSprite_6813_9-10-2BackGFX/frame_2/PlaceObject2_864_671/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-8`.

---------------------------------------------------------------------------

## 6. Per-course instance tables

Columns: **Layer f**: layer (BackGFX unless named) and the frame range of the placement;
**†**: exists only during the entry ticks (§2). **Depth**: placement depth; "(#2307)" marks a
CameraOffsetTrigger and "(load)" the one TriggerBox load handler. **x, y**: placement
position in layer pixels. **w × h**: zone size (see Conventions). **Key values**: the target
zoom (→), marker (←), text, or the per-tick formula (`vx`, `vy`, `gF`, `rnd` =
`Math.random()`, `air`, `inWater` = `C.Water == true`).

#### Castle

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 149 | 2221.8 | -493.5 | 300 × 600 | FF | `if(inWater) vx=gF(vx,0.03,1.02); vx -= 0.5` |
| f3 | 155 | -208.0 | -80.0 | 300 × 300 | Z1 | → 65 |
| f3 | 157 | 220.0 | -80.0 | 300 × 300 | Z1 | → 65 |
| f3 | 159 | 0.0 | -296.05 | 802 × 446 | SS | `step-wetwood` |
| f3–4 | 302 | 0.0 | 23.0 | 122 × 109 | HZ | `(Hint: Press <b>Up</b> to enter a door)` — only while `TotalStars <= 0 && Star[39] == false` |

#### C-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–4 | 418 | 0.0 | -74.15 | 251 × 198 | Z1 | → 80 |

#### C-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 45 | -238.9 | 32.65 | 127 × 148 | EK | `vx=1; vy=-20` |

#### C-7

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f1–3 | 156 | 463.45 | -16.05 | 112 × 168 | FF | `vx=gF(vx,0.01,1.01); vx -= 1.3` |
| f2–3 | 160 | -632.0 | -46.05 | 253 × 46 | FF | `vy -= 0.07; fallcount=0` |
| f2–3 | 162 | -632.0 | -56.05 | 206 × 46 | FF | `vy -= 0.1; fallcount=0` |

#### C-10

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 317 | -356.95 | -334.95 | 127 × 101 | EK | `vx=-4; vy=-16` |

#### C-13

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 2 | 949.45 | -54.1 | 127 × 148 | EK | `vx=0; vy=-16` |
| f4 | 51 | 916.65 | -546.75 | 143 × 80 | RF | inroom = true |
| f4 | 53 | 424.85 | -199.3 | 143 × 80 | RF | inroom = true |
| f4 | 55 | 153.8 | -194.6 | 143 × 140 | RF | inroom = false |
| f4 | 57 | 916.65 | -696.75 | 143 × 80 | RF | inroom = false |
| f4 | 59 | 278.8 | -304.6 | 217 × 80 | RF | inroom = false |
| f4 | 61 | 950.4 | -231.5 | 201 × 175 | O1 | → 150 (zoom in) |
| f4 | 67 | 942.9 | -175.0 | 566 × 353 | O2 | see O2 |

#### 1-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 612 | 501.1 | 139.55 | 146 × 128 | Z2 | → 75 |

#### 1-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–5 | 845 | 592.35 | -22.05 | 422 × 188 | Z2 | → 80 |
| f2–5 | 847 | 1177.7 | -81.0 | 146 × 128 | Z2 | → 85 |

#### 1-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 520 | -1239.0 | 37.4 | 2000 × 364 | EK | `vx=rnd * 4 - 2; vy=-14` |
| f2–3 † | 522 | -2521.4 | 142.1 | 828 × 488 | O13 | see O13 |
| f4 | 520 | -378.5 | -1022.3 | 1700 × 1000 | FF | `vx=gF(vx,0.05,1.05); vx -= 1; vy=gF(vy,0.07,1.01); vy -= 0.5` |
| f4 | 522 | -1190.4 | -1022.3 | 200 × 1000 | FF | `vx=gF(vx,0.03,1.03); vx -= 0.7; vy=gF(vy,0.03,1.01); vy -= 1.3` |
| f4 | 524 | -1410.4 | -1422.3 | 308 × 200 | FF | `vx=gF(vx,0.03,1.02); vx -= 0.5` |
| f4 | 526 | -2082.35 | -290.6 | 461 × 355 | Z2 | → 75 |
| f4 | 528 | -355.75 | -22.5 | 198 × 128 | Z2 | → 85 |
| f4 | 530 | -2099.55 | -1237.55 | 1379 × 532 | Z2 | → 50 |

#### 1-4

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 855 | 1077.0 | -1306.85 | 900 × 120 | CP | ← `restart2` |
| f3 | 859 | 988.25 | -170.2 | 2123 × 120 | CP | ← `restart1` |
| f3 | 863 | 252.1 | -22.15 | 239 × 298 | Z1 | → 50 |
| f3 | 865 | 1355.7 | -124.95 | 243 × 212 | Z2 | → 85 |
| f3 | 867 | 1091.6 | -520.1 | 386 × 232 | Z2 | → 85 |
| f3 | 869 | 813.05 | -857.7 | 386 × 232 | Z2 | → 85 |

#### 1-5

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 571 | 355.65 | 26.4 | 229 × 407 | Z1 | → 85 |
| f2 | 573 | 1630.95 | -395.9 | 434 × 407 | Z1 | → 85 |
| f2 | 575 | 2219.45 | -472.45 | 434 × 407 | Z1 | → 85 |

#### 2-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3–7 | 890 | 267.5 | 192.95 | 146 × 128 | Z2 | → 75 |
| f6 | 884 | 7.15 | 3.45 | 146 × 128 | Z3 | → 75 |

#### 2-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 714 | 184.75 | -36.0 | 146 × 128 | Z2 | → 75 |

#### 2-5

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 410 | -0.55 | -405.0 | 146 × 82 | O5 | see O5 |

#### 3-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 669 | 1243.3 | 1163.3 | 900 × 120 | CP | ← `restart2` |
| f3 | 671 | 913.8 | 1359.4 | 10 × 10 | RM | marker `restart2` |
| f3 | 673 | 6.0 | 356.7 | 150 × 500 | CP | ← `restart1` |
| f3 | 675 | 0.5 | 682.45 | 10 × 10 | RM | marker `restart1` |
| f3 | 677 | 1178.9 | 629.95 | 918 × 608 | Z3 | → 80 |
| f3 | 679 | 21.3 | 726.2 | 85 × 60 | FD | hurtfallcount = 0 (feet) |
| f3 | 681 | 1203.4 | 725.4 | 115 × 30 | FD | hurtfallcount = 0 (feet) |

#### 3-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 617 | 2129.5 | 43.3 | 80 × 120 | O14 | see O14 |
| f2–3 † | 621 | 2292.1 | -121.85 | 10 × 10 | RM | marker `restart2` |
| f4 | 617 | 1251.6 | 536.2 | 700 × 120 | CP | ← `restart1` |
| f4 | 619 | 919.35 | 55.6 | 10 × 10 | RM | marker `restart1` |
| f4 | 621 | 1268.8 | -51.05 | 588 × 548 | Z2 | → 80 |
| f4 | 623 | 868.8 | -51.05 | 196 × 548 | Z3 | → 65 |
| f4 | 627 | 150.4 | -24.3 | 57 × 30 | FD | fallcount = 0 (feet) |
| f4 | 629 | 234.2 | 1852.65 | 57 × 30 | FD | hurtfallcount = 0 (feet) |

#### 3-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 658 | 600.55 | -822.0 | 1014 × 390 | Z1 | → 80 |
| Platforms f1 | 2 | 800.6 | -12.0 | 15 × 155 | Z1 | → 65; box named `invisground` |

#### 3-4

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 294 | 771.5 | 457.8 | 1500 × 150 | EK | `vy=-20` |
| f2–3 † | 296 | 1671.5 | 432.8 | 300 × 200 | EK | `vx=rnd * 2 - 6; vy=-20` |
| f4 | 294 | 822.5 | 134.9 | 1286 × 479 | Z2 | → 85 |

#### 3-5

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 1016 | -1755.6 | -471.05 | 1325 × 835 | Z1 | → 75 |
| f2 | 1018 | -385.5 | -791.95 | 304 × 579 | Z1 | → 75 |
| f2 | 1020 | -1365.45 | -17.5 | 58 × 30 | FD | hurtfallcount = 0 (feet) |

#### 3-7

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 536 | 1393.25 | 0.15 | 407 × 268 | Z2 | → 75 |
| f2 | 538 | 1461.5 | -985.55 | 534 × 679 | Z1 | → 75 |

#### 4-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 160 | 376.75 | 79.0 | 425 × 268 | Z3 | → 50 |
| f2 | 162 | -293.8 | 96.0 | 175 × 268 | Z3 | → 75 |
| f2 | 164 | 846.75 | 79.0 | 425 × 268 | Z3 | → 50 |
| f2 | 166 | 966.75 | -861.0 | 256 × 268 | Z1 | → 60 |
| f2 | 168 | 266.75 | -861.0 | 256 × 268 | Z1 | → 60 |

#### 4-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–6 | 181 | 0.0 | -146.0 | 147 × 567 | Z1 | → 85 |

#### 4-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3–6 | 419 | -22.95 | 20.4 | 311 × 69 | SS | `Mario-Step` |
| f3–6 | 421 | 1317.8 | 19.4 | 311 × 69 | SS | `Mario-Step` |
| f5–6 | 271 | 729.8 | -925.7 | 1190 × 367 | Z3 | → 70 |
| f5–6 | 273 | 1057.3 | -1699.45 | 615 × 539 | Z3 | → 50 |

#### 4-4

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 736 | -40.0 | -906.4 | 551 × 367 | Z3 | → 60 |
| f3 | 738 | -644.55 | 17.5 | 1602 × 289 | SS | `Mario-Step` |
| f3 | 740 | 31.5 | -1464.2 | 250 × 30 | SS | `Mario-Step` |
| f3 | 742 | -1140.6 | -1055.8 | 100 × 70 | SS | `Mario-Step` |
| f3 | 744 | -1252.6 | -935.8 | 60 × 50 | SS | `Mario-Step` |
| f3 | 746 | -540.7 | -1496.8 | 90 × 50 | SS | `Mario-Step` |
| f3 | 748 | -261.5 | -1744.95 | 90 × 50 | SS | `Mario-Step` |

#### 4-5

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 378 | -798.9 | -214.0 | 405 × 589 | Z2 | → 65 |
| f3 | 380 | 798.9 | -94.0 | 405 × 300 | Z3 | → 75 |

#### 4-7

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f1 | 281 | -770.7 | -980.65 | 986 × 491 | FF | `after a 6-tick delay, in air: vy=gF(vy,0.035,1.005); if vy > 3 also vy += 1` |

#### 4-8

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 267 | 1155.65 | 78.5 | 145 × 57 | Z3 | → 65 |

#### 4-10

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 | 271 | 1375.95 | -31.2 | 154 × 344 | CP | ← `restart1` |
| f2–3 | 273 | 1519.85 | -9.0 | 10 × 10 | RM | marker `restart1` |
| f2–3 | 275 | -3025.8 | -625.8 | 311 × 69 | SS | `step-wetwood` |
| f2–3 | 277 | -3452.8 | -625.8 | 311 × 69 | SS | `step-wetwood` |
| f3 | 143 | 562.6 | 117.15 | 232 × 188 | HZ | `(Hint: Hit this switch to open the Windows)` — only while `FrontGFX.Boo.HP > 2` |
| f3 | 145 | -1868.0 | 148.4 | 232 × 188 | HZ | `(Hint: Hit this switch to open the Windows)` — only while `FrontGFX.Boo.HP > 2` |

#### 4-11

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 553 | 266.3 | -63.7 | 228 × 367 | Z1 | → 90 |
| f2 | 555 | -192.1 | -429.85 | 312 × 474 | Z1 | → 80 |
| f2 | 557 | 1108.6 | -917.6 | 259 × 444 | Z1 | → 80 |
| f2 | 559 | -212.2 | -1468.2 | 259 × 444 | Z1 | → 80 |
| f2 | 561 | 383.25 | -2003.3 | 680 × 444 | Z1 | → 65 |

#### 5-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3–7 | 1298 | 3268.5 | -131.3 | 221 × 237 | Z1 | → 65 |
| f3–7 | 1300 | 297.65 | 194.5 | 360 × 268 | Z2 | → 85 |
| f3–7 | 1302 | 991.35 | 181.7 | 360 × 268 | Z2 | → 85 |

#### 5-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 264 | 1358.25 | -136.05 | 802 × 446 | O6 | see O6 |

#### 5-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 510 | -1788.25 | -221.95 | 50 × 500 | CP | ← `restart2` |
| f3 | 512 | -1842.05 | -44.0 | 10 × 10 | RM | marker `restart2` |

#### 5-4

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 326 | 30.95 | -658.35 | 918 × 608 | Z3 | → 50 |
| f3 | 330 | -98.05 | -177.5 | 50 × 500 | CP | ← `restart2` |
| f3 | 332 | -8.9 | -38.05 | 10 × 10 | RM | marker `restart2` |

#### 5-5

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 497 | 189.1 | 218.5 | 50 × 500 | CP | ← `restart2` |
| f3 | 499 | 187.2 | 244.0 | 10 × 10 | RM | marker `restart2` |

#### 5-9

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 1231 | 1314.2 | -544.0 | 50 × 500 | CP | ← `restart2` |
| f3 | 1233 | 1377.4 | -448.0 | 10 × 10 | RM | marker `restart2` |
| f3 | 1235 | 2555.2 | -1082.65 | 50 × 500 | CP | ← `restart3` |
| f3 | 1237 | 2637.45 | -937.65 | 10 × 10 | RM | marker `restart3` |

#### 6-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 328 | -497.5 | 16.0 | 282 × 123 | FF | `if(air) vy -= 0.2; vx += 0.1` |
| f3 | 330 | -587.5 | 178.0 | 422 × 81 | FF | `if(air) vy=gF(vy,0.035,1.005); vy -= 3; vx += 0.05` |
| f3 | 332 | -537.5 | 130.0 | 342 × 155 | FF | `in air: vy=gF(vy,0.035,1.005); then if vy <= 3 {vy -= 1.4; vx += 0.3} else {vy -= 0.4; vx += 0.1}` |

#### 6-1-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 441 | 982.35 | 194.0 | 3032 × 280 | EK | `vx=rnd * 8 - 2; vy=-25` |
| f4 | 461 | 605.45 | -140.55 | 442 × 123 | FF | `if(inWater) vx -= 0.4` |
| f4 | 463 | 358.45 | -106.6 | 160 × 54 | FF | `if(inWater) vy += 0.4` |
| f4 | 465 | 758.45 | -140.55 | 160 × 123 | FF | `if(inWater) vy += 0.2; vx -= 0.1` |
| f4 | 467 | 358.45 | -145.55 | 160 × 110 | FF | `if(inWater) vy += 0.1` |
| f4 | 469 | 315.45 | -106.6 | 72 × 63 | FF | `if(inWater) vx += 0.2` |

#### 6-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 889 | -1042.6 | 149.0 | 2300 × 200 | EK | `vx=rnd * 4 - 2; vy=-14` |
| f4 | 895 | -1035.45 | -428.0 | 116 × 330 | FF | `Power += 3; fallcount=0; vy -= 0.5` |
| f4 | 897 | -1455.3 | -573.25 | 479 × 107 | FF | `vy += 0.7` |
| f4 | 899 | -748.8 | -763.0 | 80 × 330 | FF | `Power += 3; vy -= 0.6` |
| f4 | 901 | -306.2 | -481.0 | 475 × 50 | FF | `vy=gF(vy,0.015,1.001); vy -= 1.3` |
| f4 | 903 | -424.5 | -726.85 | 945 × 501 | LG | gravity × 0.5; Power += 3 |
| f4 | 905 | -394.5 | -685.0 | 62 × 300 | FF | `Power += 3; vy -= 0.6` |
| f4 | 907 | -162.9 | -683.95 | 62 × 300 | FF | `Power += 3; vy -= 0.6` |
| f4 | 909 | -306.2 | -531.0 | 475 × 50 | FF | `if(vy < 0) vy -= 0.3; fallcount=0` |
| f4 | 911 | -995.45 | -1355.5 | 882 × 468 | Z1 | → 75 |
| f4 | 913 | -1012.5 | -1370.8 | 875 × 409 | LG | gravity × 0.75; Power += 3 |

#### 6-4

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 500 | -544.9 | 387.5 | 1400 × 200 | EK | `vx=rnd * 4 - 2; vy=-25` |

#### 6-5

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 1581 | -170.2 | 436.95 | 1007 × 395 | Z1 | → 75 |
| f3 | 1583 | -23.55 | -186.65 | 1007 × 395 | Z1 | → 50 |

#### 6-6

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 490 | 1205.65 | -1064.85 | 50 × 1142 | CP | ← `restart2` |
| f3 | 492 | 1209.05 | -841.5 | 10 × 10 | RM | marker `restart2` |
| f3 | 494 | 492.05 | -361.65 | 274 × 211 | Z1 | → 50 |
| f3 | 496 | 199.8 | 197.8 | 178 × 395 | Z1 | → 50 |
| f3 | 498 | 1601.9 | -951.8 | 162 × 211 | Z1 | → 50 |
| f3 | 500 | 1599.25 | -1314.7 | 162 × 211 | Z1 | → 50 |
| f3 | 502 (#2307) | 1589.1 | -869.15 | 250 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 508 (#2307) | 1589.1 | -1029.15 | 250 × 260 | CO | amount -100, speed 5, while vy > 0 |
| f3 | 510 (#2307) | 1589.1 | -1287.4 | 250 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 512 (#2307) | 1589.1 | -1447.4 | 283 × 360 | CO | amount -100, speed 5, while vy > 0 |
| f3 | 514 (#2307) | 943.25 | -1064.8 | 886 × 360 | CO | amount -50, speed 10, while vy > 0 |
| f3 | 516 (#2307) | 1146.7 | -1928.1 | 503 × 240 | CO | amount -50, speed 10, while vy > 0 |
| f3 | 518 | 1306.7 | -1182.85 | 1532 × 1678 | Z1 | → 75 |

#### 7-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 477 | 269.75 | -826.2 | 154 × 220 | FF | `if(vx < -3) vx *= 0.96; vx += 0.1` |

#### 7-4

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| FrontGFX f3 | 22 | -712.8 | -1659.35 | 918 × 396 | Z1 | → 50 |

#### 8-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 719 | 2206.2 | 157.0 | 50 × 500 | CP | ← `restart2` |
| f3 | 721 | 2296.9 | 266.05 | 10 × 10 | RM | marker `restart2` |
| f3 | 723 | 1008.2 | 73.7 | 200 × 816 | CP | ← `restart1` |
| f3 | 725 | 875.9 | 97.0 | 10 × 10 | RM | marker `restart1` |
| f3 | 727 | 3884.4 | -152.35 | 50 × 500 | CP | ← `restart3` |
| f3 | 729 | 3999.1 | -68.6 | 10 × 10 | RM | marker `restart3` |
| f3 | 733 | 2542.45 | 266.95 | 405 × 395 | Z1 | → 85 |
| f3 | 737 | 4137.45 | -83.75 | 405 × 395 | Z1 | → 65 |

#### 8-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 692 | -2398.45 | -176.05 | 500 × 88 | CP | ← `restart2` |
| f3 | 694 | -2316.9 | 52.3 | 10 × 10 | RM | marker `restart2` |

#### 8-4

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 462 | 2208.35 | 68.0 | 88 × 500 | CP | ← `restart2` |
| f3 | 464 | 2288.9 | 34.65 | 10 × 10 | RM | marker `restart2` |

#### 8-5

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 633 | -1135.85 | -18.05 | 10 × 10 | RM | marker `restart2` |
| f3 | 635 | -1139.45 | -121.7 | 88 × 500 | CP | ← `restart2` |
| f3 | 637 | -1579.8 | -700.35 | 10 × 10 | RM | marker `restart3` |
| f3 | 639 | -1603.4 | -724.0 | 150 × 250 | CP | ← `restart3` |
| f3 | 641 | -75.85 | -18.05 | 10 × 10 | RM | marker `restart1` |
| f3 | 643 | -79.45 | -121.7 | 88 × 500 | CP | ← `restart1` |

#### 8-6

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3–4 | 537 | 567.15 | 347.95 | 205 × 80 | O7 | see O7 |
| f3–4 | 539 | 767.4 | -198.0 | 205 × 80 | O8 | see O8 |
| f3–4 | 545 | 577.9 | 398.45 | 500 × 88 | CP | ← `restart2` |
| f3–4 | 547 | 541.45 | 846.9 | 10 × 10 | RM | marker `restart2` |
| f3–4 | 549 | 819.45 | -114.7 | 88 × 500 | CP | ← `restart3` |
| f3–4 | 551 | 594.8 | -200.05 | 10 × 10 | RM | marker `restart3` |
| f3–4 | 553 | 1074.5 | -193.95 | 376 × 168 | FF | `vx=gF(vx,0.01,1.01); vx -= 0.3` |

#### 8-8

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 581 | -521.5 | -1835.9 | 243 × 142 | Z1 | → 75 |
| f3 | 583 (#2307) | -568.4 | -1828.85 | 250 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 585 (#2307) | -434.45 | -1627.55 | 569 × 1181 | CO | amount -100, speed 5, while vy > 0 |
| f3 | 587 | -301.1 | -1467.7 | 243 × 142 | Z1 | → 75 |
| f3 | 589 (#2307) | -331.25 | -1462.9 | 250 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 591 | -582.35 | -978.5 | 265 × 161 | Z1 | → 75 |
| f3 | 593 (#2307) | -600.05 | -970.5 | 272 × 177 | CO | amount 60, speed 5, while vy < 3 |
| f3 | 609 | -625.35 | -348.65 | 265 × 161 | Z1 | → 75 |
| f3 | 613 | -249.0 | -2613.9 | 10 × 10 | RM | marker `restart2` |
| f3 | 615 | -38.95 | -2534.4 | 500 × 88 | CP | ← `restart2` |

#### 8-9

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 720 | 370.1 | -411.35 | 369 × 448 | Z1 | → 75 |
| f3 | 728 | 278.1 | -1383.5 | 257 × 118 | Z1 | → 75 |
| f3 | 730 | 691.25 | -1925.1 | 10 × 10 | RM | marker `restart2` |
| f3 | 732 | 931.4 | -1770.7 | 500 × 88 | CP | ← `restart2` |

#### 8-10

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 539 | 119.25 | -236.0 | 10 × 10 | RM | marker `restart2` |
| f3 | 541 | 131.25 | -222.25 | 88 × 359 | CP | ← `restart2` |
| f3 | 543 | -460.55 | -1197.65 | 10 × 10 | RM | marker `restart3` |
| f3 | 545 | -421.6 | -1163.9 | 180 × 200 | CP | ← `restart3` |
| f3 | 547 | -287.75 | -9.7 | 10 × 10 | RM | marker `restart1` |
| f3 | 549 | -399.7 | -33.65 | 359 × 88 | CP | ← `restart1` |
| f3 | 551 | -445.5 | -1996.25 | 10 × 10 | RM | marker `restart4` |
| f3 | 553 | -393.5 | -1972.5 | 359 × 88 | CP | ← `restart4` |
| f3 | 555 | 502.1 | -1581.9 | 180 × 200 | CP | ← `restart3`; box named `warp1` |

#### 8-10-b

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 527 | 507.1 | -14.1 | 100 × 140 | EK | `vy=-14; vx=-2` |
| f4 | 525 | -505.5 | -776.25 | 10 × 10 | RM | marker `restart4` |
| f4 | 527 | -633.5 | -772.5 | 359 × 88 | CP | ← `restart4` |
| f4 | 529 | 500.0 | 42.0 | 359 × 88 | CP | ← `restart4`; box named `warp1` |
| f4 | 531 | 363.95 | -125.95 | 10 × 10 | RM | marker `restart1` |
| f4 | 533 | 465.05 | -110.95 | 359 × 88 | CP | ← `restart1` |

#### 8-11

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 43 | 0.0 | -877.0 | 472 × 208 | Z1 | → 75 |

#### 8-13

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 498 | -441.6 | -2095.7 | 300 × 100 | CP | ← `restart3`; box named `warp1` |

#### 8-14

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 511 | 150.65 | -1779.6 | 300 × 100 | CP | ← `restart3`; box named `warp1` |
| f3 | 513 | -395.85 | -34.0 | 508 × 120 | CP | ← `restart2` |
| f3 | 515 | -415.1 | -25.5 | 10 × 10 | RM | marker `restart2` |

#### 8-15

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 253 | 0.0 | -1951.65 | 300 × 100 | CP | ← `restart3`; box named `warp1` |
| f3 | 255 | -353.25 | -625.7 | 802 × 833 | Z2 | → 75 |
| f3 | 257 | 171.0 | -2.55 | 508 × 120 | CP | ← `restart2` |
| f3 | 259 | 235.75 | 9.95 | 10 × 10 | RM | marker `restart2` |

#### 8-E1-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 291 | 287.25 | 52.95 | 146 × 128 | HZ | `<b>No Mario!  Go Left and read that Sign!</b>` — only while `Platforms._currentframe == 1` |
| f3 | 293 | 750.5 | 44.85 | 94 × 115 | HZ | `(Hint:  Jumping twice in a row makes you jump higher)` |
| f3 | 295 | 1407.95 | -13.0 | 400 × 116 | HZ | `(Hint:  If you get hurt, collect 5 coins to heal 1 health)` |

#### 8-E1-1-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 353 | 882.45 | 198.65 | 432 × 188 | HZ | `(Hint: Press <b>UP</b> to swim upwards)` |

#### 8-E1-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 242 | 792.1 | -216.5 | 122 × 161 | HZ | `(Hint: Press <b>C</b> to use Fludd)` |

#### 8-E1-2-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 † | 409 (load) | 960.4 | -870.25 | 729 × 364 | O9 | see O9 |

#### 8-E3-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3–4 † | 709 | 0.0 | 0.0 | 120 × 120 | O10 | see O10 |
| f5–7 | 715 | 1918.95 | -401.95 | 943 × 289 | Z1 | → 75 |

#### 8-E3-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 1162 | 912.05 | -385.8 | 253 × 230 | Z1 | → 75 |
| f3 | 1164 (#2307) | 900.45 | -317.05 | 250 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 1166 (#2307) | 900.45 | -477.05 | 250 × 260 | CO | amount -100, speed 5, while vy > 0 |
| f3 | 1168 | 885.15 | -765.7 | 253 × 230 | Z1 | → 75 |
| f3 | 1170 (#2307) | 873.55 | -696.95 | 250 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 1172 (#2307) | 873.55 | -856.95 | 250 × 260 | CO | amount -100, speed 5, while vy > 0 |
| f3 | 1176 (#2307) | 203.15 | -1567.95 | 176 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 1180 (#2307) | 252.15 | -2149.9 | 176 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 1182 (#2307) | 904.45 | -2371.9 | 258 × 156 | CO | amount 50, speed 5, while vy < 3 |
| f3 | 1184 (#2307) | 880.0 | -2380.25 | 364 × 156 | CO | amount 50, speed 5, while vy < 3 |

#### 8-E5-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 660 | 723.0 | -71.75 | 130 × 488 | CPc | ← (717, -136) |

#### 8-E5-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 764 | -1296.6 | -105.05 | 130 × 656 | CPc | ← (-1337, 63) |
| f3 | 766 | 695.25 | -129.3 | 130 × 695 | CPc | ← (685, 0) |

#### 9-01

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2 | 1034 | -51.7 | -656.45 | 509 × 211 | Z1 | → 85 |
| f2 | 1036 | -419.3 | -648.65 | 185 × 211 | Z1 | → 75 |
| f2 | 1042 | 1375.75 | 229.25 | 405 × 395 | Z1 | → 65 |

#### 9-03

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 † | 162 | 1112.9 | 479.45 | 150 × 176 | O11 | see O11 |
| f4 | 164 | 474.95 | 635.45 | 210 × 298 | FF | `if(air) vy += 0.1; vx -= 0.1` |
| f4 | 166 | 264.95 | 635.45 | 210 × 298 | FF | `if(air) vy += 0.1; vx += 0.1` |
| f4 | 168 | 427.75 | 680.4 | 117 × 208 | FF | `if(air) vy += 0.1; vx -= 0.2` |
| f4 | 170 | 310.05 | 680.4 | 117 × 208 | FF | `if(air) vy += 0.1; vx += 0.2` |
| f4 | 172 | 372.85 | 770.45 | 117 × 208 | FF | `if(air) vy += 0.4` |
| f4 | 174 | 538.95 | 553.75 | 341 × 461 | FF | `if(air) vy += 0.1; vx -= 0.1` |
| f4 | 176 | 199.1 | 553.75 | 341 × 461 | FF | `if(air) vy += 0.1; vx += 0.1` |

#### 9-03-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 796 | -183.5 | -45.6 | 200 × 182 | EK | `vx=12; vy=-2` |
| f4 | 798 | 712.1 | -830.2 | 1274 × 603 | Z1 | → 75 |

#### 9-04

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 988 | 3102.35 | -899.65 | 355 × 235 | Z1 | → 75 |
| f3 | 990 | 3558.15 | -591.25 | 299 × 462 | Z1 | → 75 |

#### 9-05

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3–4 | 509 | 705.35 | -928.95 | 645 × 1463 | Z1 | → 75 |
| f3 | 521 | 1053.85 | 243.45 | 240 × 123 | FF | `if(vy > -2) vy -= 2; vx -= 0.1; fallcount=0` |
| f3 | 523 | 1040.85 | -46.55 | 274 × 86 | FF | `vy -= 0.1; fallcount=0` |
| f3 | 525 | 1039.85 | 63.45 | 272 × 82 | FF | `vy -= 0.4; fallcount=0` |
| f3 | 527 | 1053.85 | 158.45 | 222 × 74 | FF | `vy -= 0.9; vx -= 0.1; fallcount=0; if(vy < 0) vy -= 0.4` |
| f3 | 529 | 518.7 | -634.45 | 148 × 535 | FF | `vy=gF(vy,0.015,1.001); vy -= 0.5; fallcount=0` |
| f3 | 531 | 518.7 | -634.45 | 46 × 488 | FF | `vy=gF(vy,0.015,1.001); vy -= 0.6; fallcount=0` |
| f3 | 533 | 31.2 | -978.5 | 274 × 190 | FF | `vy=gF(vy,0.04,1.005); vx += 1` |
| f3 | 535 | 259.85 | -948.5 | 146 × 135 | FF | `vy=gF(vy,0.03,1.005); vx += 0.5` |
| f3 | 537 | 887.15 | -1080.45 | 177 × 535 | FF | `vy=gF(vy,0.015,1.001); vy -= 0.5; fallcount=0` |
| f3 | 539 | 887.15 | -1080.45 | 55 × 488 | FF | `vy=gF(vy,0.015,1.001); vy -= 0.6; fallcount=0` |
| f3 | 541 | 1204.45 | -533.5 | 665 × 166 | FF | `vy=gF(vy,0.015,1.001); vx -= 0.15; vx *= 0.98; if(!air) C._x -= 0.2` |
| f3 | 543 | 1579.75 | -734.25 | 292 × 119 | FF | `vy=gF(vy,0.015,1.001); vx -= 0.1` |
| f3 | 545 | 747.9 | -1688.95 | 210 × 420 | FF | `if(RedCoins >=8) vy=gF(vy,0.015,1.001); vy -= 0.6; fallcount=0` |
| f3 | 547 | 747.9 | -1688.95 | 66 × 383 | FF | `if(RedCoins >=8) vy=gF(vy,0.015,1.001); vy -= 0.7; fallcount=0` |
| f3 | 549 | 938.15 | 243.45 | 145 × 123 | FF | `if(vy > -2) vy -= 4; vx -= 0.1; fallcount=0` |

#### 9-07

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f1–4 | 121 | 599.95 | 4.1 | 10 × 10 | RM | marker `restart1` |
| f3–6 | 135 | 178.55 | -76.8 | 232 × 188 | HZ | `(Remember: <b>X</b> is Spin Attack, and <b>DOWN</b> while airborne dives forward)` |

#### 9-10-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f1–5 | 77 | 580.7 | -1726.4 | 10 × 10 | RM | marker `restart1` |
| f2–3 † | 671 | 693.0 | -1554.15 | 200 × 217 | O15 | see O15 |
| f4–5 | 671 | -981.95 | 259.75 | 1113 × 187 | FF | `vx += 0.1` |
| f4–5 | 673 | -1053.95 | 259.75 | 862 × 137 | FF | `vx=gF(vx,0.015,1.001); vx += 0.9` |

#### BC-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 313 | -1211.05 | 459.7 | 671 × 257 | Z1 | → 75 |

#### BC-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 536 | -647.75 | 138.45 | 406 × 690 | Z1 | → 75 |

#### K-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 1095 | 1234.4 | 115.95 | 143 × 80 | RF | inroom = true |
| f3 | 1097 | 1195.4 | -31.05 | 143 × 80 | RF | inroom = false |
| f3 | 1099 | 1254.6 | 102.2 | 82 × 123 | O3 | see O3 |
| f3 | 1101 | 1290.75 | -466.9 | 334 × 250 | CP | ← `restart2` |
| f3 | 1103 | 1268.55 | -577.35 | 10 × 10 | RM | marker `restart2` |
| f3 | 1105 | 2053.35 | -827.85 | 1392 × 528 | Z1 | → 75 |

#### K-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 848 | 438.75 | -1017.95 | 334 × 250 | CP | ← `restart2` |
| f3 | 850 | 417.75 | -983.4 | 10 × 10 | RM | marker `restart2` |

#### M1-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 521 | 2558.15 | 23.9 | 532 × 336 | Z1 | → 65 |
| f3 | 523 | 1362.1 | -379.5 | 1167 × 336 | Z1 | → 65 |

#### M1-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 1052 | -1453.9 | -374.05 | 171 × 135 | O12 | see O12 |
| f3 | 1054 | -110.05 | 51.65 | 1476 × 67 | FF | `vy *= 0.98; if(vy > 0) vy *= 0.9` |
| f3 | 1056 | -110.05 | 71.65 | 1476 × 67 | FF | `vy *= 0.95; if(vy > 0) vy *= 0.7` |
| f3 | 1058 | -1200.0 | -150.55 | 670 × 422 | CP | ← `restart2` |
| f3 | 1062 | -786.45 | -586.95 | 240 × 422 | CP | ← `restart3` |

#### M2-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 1585 | -1335.1 | 225.1 | 267 × 245 | Z1 | → 75 |
| f3 | 1593 | -1207.6 | 182.4 | 240 × 422 | CP | ← `restart3` |
| f3 | 1597 | -379.25 | 1104.6 | 55 × 61 | TT | blok.count ≥ 500 |
| f3 | 1599 | -92.45 | 1140.35 | 69 × 61 | TT | blok.count ≥ 750 |
| f3 | 1601 | 89.7 | 794.8 | 104 × 207 | TT | blok.count ≥ 850 |
| f3 | 1603 | -25.75 | 776.85 | 54 × 61 | TT | blok.count ≥ 999 |
| f3 | 1605 | -975.25 | 566.85 | 104 × 172 | O4 | see O4 |

#### M3-1

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f3 | 472 | -245.9 | 74.0 | 254 × 247 | Z1 | → 75 |
| f3 | 474 | -564.45 | -368.45 | 228 × 303 | Z1 | → 50, −2/f |
| f3 | 476 | 220.45 | -790.35 | 614 × 247 | Z1 | → 75 |

#### M3-2

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 615 | -13.5 | -52.6 | 318 × 200 | EK | `vx=rnd * 3 - 9; vy=-20` |
| f3–4 | 605 | -398.5 | -1202.95 | 154 × 118 | CV | +2 px/f; xspeed += 2 on leaving |
| f3–4 | 607 | -775.3 | -1233.7 | 320 × 44 | CV | +3 px/f; xspeed += 3 on leaving |
| f3–4 | 609 | -540.0 | -1240.45 | 83 × 31 | CV | -2 px/f; xspeed -= 2 on leaving |
| f3–4 | 611 | -1074.85 | -1310.95 | 76 × 25 | CV | +2 px/f; xspeed += 2 on leaving |
| f3–4 | 613 | -983.75 | -1272.9 | 82 × 32 | CV | -1 px/f; xspeed -= 1 on leaving |
| f4 | 621 | -482.35 | -144.5 | 290 × 201 | Z1 | → 60 |
| f4 | 627 | -747.2 | -956.55 | 714 × 301 | Z1 | → 80 |

#### M3-3

| Layer f | Depth | x | y | w × h | Cluster | Key values |
|---|---:|---:|---:|---|---|---|
| f2–3 † | 291 | -566.05 | 32.0 | 1663 × 200 | EK | `vy=-24` |
| f2–3 † | 293 | -1209.0 | 3.0 | 182 × 194 | EK | `vx=rnd * 1 + 3` |
| f3–4 | 280 | -389.5 | -191.75 | 290 × 44 | CV | -2 px/f; xspeed -= 2 on leaving |
| f3–4 | 282 | -389.5 | -488.0 | 148 × 44 | CV | +2 px/f; xspeed += 2 on leaving |
| f3–4 | 284 | -865.45 | -511.2 | 148 × 44 | CV | +2 px/f; xspeed += 2 on leaving |
| f3–4 | 286 | -864.3 | -655.5 | 148 × 44 | CV | +2 px/f; xspeed += 2 on leaving |
| f3–4 | 288 | -1026.5 | -590.5 | 148 × 44 | CV | -2 px/f; xspeed -= 2 on leaving |
| f4 | 293 | -629.45 | -664.9 | 966 × 502 | Z1 | → 75 |
| f4 | 295 | -601.8 | -1204.65 | 1185 × 582 | Z1 | → 50 |
---------------------------------------------------------------------------

## 7. Bugs and oddities

Verified from code and display list unless marked.

1. **Castle zoom zones cannot reach their target** (§3.1). Castle 155/157 ask for 65, but
   `CastleMaxzoomout = 75` clamps every step. Effective zoom is 75.
2. **Missing `restart3` in 8-13, 8-14, 8-15** (§3.3). The `warp1` exit boxes carry the 8-10
   checkpoint code and read a marker that does not exist. They write `undefined` to
   `StartClip`. Probably harmless: AVM1 ignores the write **(hypothesis)**, and the box leaves
   the area anyway.
3. **Castle moat current runs during pause** (§3.11). It is the only additive force without
   the pause gate. `xspeed` winds up toward −24 while paused in it **(hypothesis: visible as a
   shove on unpause)**.
4. **Dead entry kick in 9-03-2** (§2). Depth 796 exists only for the first ticks, and the only
   arrival (from C-10 at (−270, −990)) is outside it.
5. **Z2 zoom zones are off at the default quality** (§3.1). 18 zones, including 1-1's only
   one, need HIGH or BEST, while the game starts at MEDIUM. Possibly deliberate (performance).
6. **3-3 `invisground` has a zoom script** (§3.1): a collision proxy carries a zoom-zone
   handler **(hypothesis: copy-paste)**.
7. **8-6 Haze music restarts after a respawn in the cave** (O7/O8) **(hypothesis)**.
8. **M2-3 timer zones advance the countdown** (§3.12). Intended or inverted? See §8.
9. **Empty handlers on the 35 restart markers** (§3.2). Dead code, no effect.
10. **Engine note:** `CharCode`'s `CamYchange` update is an assignment, not an ease (§4.3).

## 8. Open questions

1. **Entry-tick count.** How many `enterFrame` events does a placement that lives only on
   BackGFX frames 2–3 get, one or two? This matters for O13 (+200 or +400 px) and for whether
   the kicks set velocity once or twice. Measure with `tools/research/avm1-order`.
2. **`_x = undefined`.** Does Flash Player 8 ignore it or set 0 (§3.3 bug 2)?
3. **M2-3 timer (TT).** Did the designer mean "skip ahead" (the platforms vanish once Mario
   reaches the top box, N = 999), or "keep at least N ticks" with a countdown in mind? The
   art of the four boxes' area would tell.
4. **O10.** Is the 400 px drop with a hurt animation meant for every (0, 0) arrival in 8-E3-1
   (castle door, file load), or only for the post-key cutscene?
5. **6-3 889 / 9-03-2 796.** Confirm the arrival points that the variable-coordinate transitions
   produce (6-2 → 6-3 uses `y = −1400 + x-offset`).
6. **Respawn re-firing.** Does a respawn at a point inside a † box (for example the 8-E3-1 start
   when no checkpoint was taken) re-run the kick or drop? `StartChar` rebuilds BackGFX, so it
   should. Can `MarioHit` fire there, or does the respawn blink block it?
7. **Art.** What do the CV belts (M3), the O6 crusher (5-2), the O12 chute (M1-2) and the
   Castle 159 step zone look like? The zone art was not inspected.
