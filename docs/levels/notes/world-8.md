# World 8 course props (Bowser's Castle, tutorial, Bowser's traps)

Scope: every unnamed scripted sprite ("prop") listed under the `## 8-…` sections of
[props.md](../props.md): 50 sprites, 168 script files. Courses: 8-1 … 8-16, 8-10-b, 8-E1-*,
8-E2-*, 8-E5-*.

Conventions:

- Citations are `src/as/<path>:<line>`. All paths are under
  [`src/as/`](../../../src/as/).
- Positions are layer-local pixels from the PlaceObject matrix. Because all world layers share one
  origin ([input-flow-audio.md §3.1](../../engine/input-flow-audio.md)), these are also level
  coordinates.
- Placements without clip actions do not show up in the generated manifests `docs/levels/<course>.md`.
  I read them straight from the SWF tag stream (PlaceObject2 in the course layer sprites).
- "(hypothesis)" marks a guess. Everything else is read from code or from the tag stream.
- Props that are already explained in an engine doc are only summarised here, with a link to that
  doc. These are the sinking lava platform, the dipping triangle, the key pickups, Bowser and the
  8-12 robot.

Several props are used in more than one course. Each is described once in
[§A, Shared props](#a-shared-props), and the course tables in [§B](#b-per-course-tables) refer back
to it.

---

## A. Shared props

### A.1 #4622 SinkingLavaPlatform (curated name), 51 placements in world 8

Full write-up: [level-objects.md §6.10](../../engine/level-objects.md#610-sinking-lava-platform-4622).

**Defaults.** These come from `src/as/DefineSprite_4622/frame_1/DoAction.as:1-28`:

| Parameter | Default |
|---|---|
| `fallspeed1` | 0.2 |
| `fallspeed2` | 0.8 |
| `risespeed1` | 0.1 |
| `risespeed2` | 0.85 |
| `deepness` | 32 |
| `frame` | 1 (rock shape 1–27) |
| `sinktime` | 32 |

**Collision proxy.** Frame 3 attaches the solid proxy `SinkingLavaGround` (4621) into
`Course.Platforms` (`src/as/DefineSprite_4622/frame_3/DoAction.as:3-4`). It shows the same
`frame` as the visible child `clip` (`:9-10`).

**Movement.**
- It waits 5 frames first (`:15`, `:48-51`).
- While Mario stands on it, it sinks toward `saveY + deepness`: each frame `v = (v + fallspeed1) * fallspeed2`, and if it overshoots, `v = (target - y)/25` (`:26-37`). It keeps sinking for `sinktime` frames after Mario leaves.
- After that it rises with `v = (v - risespeed1) * risespeed2`. Within 5 px of the start it snaps back with `/15` (`:38-46`).

**Interaction with Mario.**
- It hit-tests the proxy at Mario's feet: first the bounding box, then the shape (`:56-58`). This only counts while `Char.yspeed > -3`.
- While Mario stands on it, it moves him down with the rock (`:63-65`).
- On landing it adds `Char.yspeed / 2` to its own speed (`:68`).
- When Mario leaves, he gets half of the rock's speed (`:75-80`).
- Inside `tellTarget(proxy)`, `this.` refers to the prop and unqualified names refer to the proxy. The P-code confirms this: `this` comes from a register.

**World-8 placements.** The counts come from `data/level_objects.csv`.

| Course | Count |
|---|---|
| 8-1 | 9 |
| 8-3 | 15 |
| 8-4 | 4 |
| 8-9 | 1 |
| 8-10 | 1 |
| 8-10-b | 5 |
| 8-E5-1 | 4 |
| 8-E5-2 | 12 |
| 8-E5-3 | 1 |

`deepness` across these placements:

| `deepness` | Placements |
|---|---|
| 75 | 1 |
| 100 | 7 |
| 120 | 27 |
| 150 | 2 |
| 200 | 3 |
| 300 | 4 |
| 500 | 8 |

**Named instances that other scripts follow:**
- 8-10-b `sink1`, `sink2` and `sink3`. Sprite 5550 (art in 8-10-bBackGFX) and sprite 5561 (in 8-10-bPlatforms) copy their `_y`:
  - `src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_5550_343/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`
  - `src/as/DefineSprite_5562_8-10-bPlatforms/frame_1/PlaceObject2_5561_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`
- 8-E5-2 `lavarock2`, followed by #6446 (§B 8-E5-2).

### A.2 #3524 SpinningHeart (proposed), 8 placements in world 8

Scripts: `src/as/DefineSprite_3524/frame_1/DoAction.as`, `frame_92/DoAction.as`. It is also placed in K-2, 1-4, 3-5, 3-6, 5-7 and M3-1.

**Spin.**
- It is a 92-frame clip. Frame 92 jumps back to frame 2 (`frame_92/DoAction.as:1`).
- Each tick it calls `nextFrame()` `speed` times. It also sets `_xscale = sin((frame-1+22.5)·4°)·100`, which fakes a rotation about the Y axis: 90 frames make one turn (`frame_1/DoAction.as:11-17`).
- At rest `speed` is 1.

**Touch.**
- The trigger is the rising edge of contact between `this.body` (921, from frame 2) and `Char.charClip.body`. Mario must also be on the ground (`air == false`) with `|xspeed| > 2` (`:18-22`).
- The handler is a local `MarioHit(xspeed)`, not `_root.MarioHit` (`:25-46`). It sets `speed = round((speed-1)*0.5) + round(|xspeed|*2)`.
- From then on, every frame:
  - `count += speed`;
  - every time `count` passes 24 it adds `_root.hpcoincount += 5`;
  - `speed` drops by 0.2;
  - when `speed <= 1`, a final `+5` is added and the hook is cleared.
- `hpcoincount` converts at 5 → +1 HP ([level-objects.md §2](../../engine/level-objects.md#2-collectibles)). So it is the SM64-style heart: running through it heals Mario, and the faster he runs, the more it heals.
- Example: a dash at |xspeed| 6 gives speed 12. That decays over about 55 frames (Σspeed ≈ 357) and gives about 14+1 heal ticks.

**Placements.** None have clip actions. Positions are (x, y).

| Course | Position(s) |
|---|---|
| 8-3 | (-1755.65, -102.75) |
| 8-4 | (2213.2, -232.55) |
| 8-5 | (-1135.35, 34.2) |
| 8-8 | (-437.3, -901.3) |
| 8-9 | (150.55, -840.5) |
| 8-11 | ±172, -808.2 (a mirrored pair) |
| 8-E5-1 | (715.65, -83.1) |

### A.3 #5377 Lvl8KeyPickup (curated name): the four Bowser's Castle keys

Write-up: [level-objects.md §2.7](../../engine/level-objects.md#27-key-pickups-4426-5377-2938).

**Parameter `key`.** Set in each placement's `onClipEvent(load)`:

| Course | `key` | Position | Placement script |
|---|---|---|---|
| 8-3 | `lvl8keyA` | (-2395.55, 80.5) | `src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_5377_672/CLIPACTIONRECORD onClipEvent(load).as:2` |
| 8-4 | `lvl8keyB` | (2359.6, 79.05) | |
| 8-5 | `lvl8keyC` | (-1600.45, -703.05) | |
| 8-6 | `lvl8keyD` | (549.45, -156.1) | |

**Display.** `gotoAndStop(key)` uses the frame labels `lvl8keyA`…`lvl8keyD` (frames 2–5) to pick the key graphic (`src/as/DefineSprite_5377/frame_1/DoAction.as:57`).

**Pickup.**
- After 3 frames, with Mario on the ground, the hidden `box` is tested against `charClip.body` or the point 15 px above Mario (`:5-7`).
- If `_root[key]` is not yet true:
  - `attackFrame = "Item"` and `heldItemObtained = key`;
  - one of four messages, depending on how many keys Mario already held (`:9-46`). For example, the second key gives "You have 2 Bowser Keys! The Cannon is now unlocked! Use it to reach the upper story!".
- It then sets `_root[key] = true` and goes to frame 6, which is empty (`:48-49`).

**Child scripts.**
- Two sparkles (275) rotate by +2 and −1.5 degrees per frame: `frame_1/PlaceObject2_275_2/…enterFrame.as:2` and `PlaceObject2_275_4/…:2`.
- `box` (864) hides itself: `PlaceObject2_864_6/…load.as:2`.

**What the keys unlock.** The keys gate the 8-2 cannon (§B 8-2) and are cleared by the `8-12-Warp`/`C-13-Warp` doors (`src/as/frame_3/DoAction_3.as:1120-1135`). Nothing at load time hides a key that was already collected (see Q2).

### A.4 #2938 BowserKeyPickup (curated name): big Bowser keys after the fights

Write-up: [bosses-cutscenes.md §3.1](../../engine/bosses-cutscenes.md#31-bowser--definesprite_5910-animation-clip-5908) ("After the fight").

**Diff against #5377** (same skeleton and the same three child clip actions):

| | #5377 | #2938 |
|---|---|---|
| `attackFrame` | `"Item"` | `"Key"` |
| Extra state | — | `lastPlayinglevel = Playinglevel` |
| `key == "BowserKeyA"` | — | `LastItemGot = "BowserKey1"`, then `BowserKey1 = true` |
| `key == "BowserKeyB"` | — | `LastItemGot = "BowserKey2"`, the "CONGRATULATIONS! … 2nd Bowser Key …" message, then `BowserKey2 = true` |
| Graphic | frame label | frames 2/3 |
| End frame | 6 | 4 |

Citations: `src/as/DefineSprite_2938/frame_1/DoAction.as:9-33`, `:41-48`.

**Placements.**
- 8-E2-2BackGFX frame 110 at (0, -13.15), `key=BowserKeyA`.
- 8-E5-4BackGFX frame 110 at (-0.5, -13.55), `key=BowserKeyB`. This frame is never reached ([bosses-cutscenes.md §6 Q5](../../engine/bosses-cutscenes.md#6-open-questions)).
- Also in C-5.

**Note.** `_root[key]` (`BowserKeyA`/`BowserKeyB`) is never set by any script; only `BowserKey1`/`BowserKey2` are. So the "first pickup" branch runs on every pickup (Q3).

### A.5 #5405 DippingTrianglePlatform (curated name)

Write-up: [level-objects.md §6.11](../../engine/level-objects.md#611-dipping-triangle-platform-5405).

**Defaults** (`src/as/DefineSprite_5405/frame_2/DoAction.as:2-17`):

| Parameter | Default |
|---|---|
| `cosine` | -0.5 |
| `tall` | 0.3 |
| `speed` | 0.04 rad/frame, a period of about 157 frames |
| `Yoffstart` | 0 |

**Setup.**
- `Yoffstart` pre-runs the motion loop that many frames, to set the phase (`:20-27`).
- The proxy `TriangleDippingPLGround` is attached into `Platforms` (`:29`).
- The timeline copy of the proxy (5404, depth 2) is removed on frame 2.

**Motion and carrying.**
- Each frame: `_Y += cos(cosine)*tall`, then a 1/50 pull back to `saveY` (`:42-45`).
- The proxy hit test is bounding-box only (`hitTest(…, false)`, `:48`). It carries Mario vertically. When he leaves, he gets the platform's speed (`:50-63`).
- `distancecountY = speedY + Yoffstart` (`:37`) is dead code.

**Placements.**

| Course | Count | Positions | Parameters |
|---|---|---|---|
| 8-4 | 3 | x = 1695.4 / 1845.4 / 1995.4, y = 69.95 | `Yoffstart=40` |
| 8-9 | 3 | x = 252 / 464 / 616, y = 23.45 | `Yoffstart=40` |
| 8-E5-1 | 3 | x = -500.45 / -350.45 / -200.45, y = 102.9 | the first has no parameters; then `Yoffstart` 20 and 40 |
| 8-E5-3 | 5 | x = -1015.45 … -565.45 in steps of 150 at y = 131.45, plus (-135.45, 128.45) | all defaults, so they bob in phase |

### A.6 #5724 SlingStarEntry (proposed) and its path driver #2430 SlingPathDriver (proposed)

These implement a course entry where Mario arrives flying out of a Sling Star launch. #5724 is placed with no clip actions in:

| Course | Position |
|---|---|
| 8-13BackGFX | (-222.15, 134.85) |
| 8-14BackGFX | (-600.45, 182.35) |
| 8-15BackGFX | (55.5, 197.85) |
| 8-E5-3BackGFX | (-1500.1, 180) |

**#5724 timeline (38 frames).**
- **Frame 1** (`src/as/DefineSprite_5724/frame_1/DoAction.as:1-13`):
  - It hides itself.
  - If `CharHP > 0` and Mario is not respawning (`attackFrame == "Respawn"`), it sets `Char._xscale = -100`, `attack = true` and `attackFrame = "SlingStar"`, and teleports Mario to the prop's position.
  - Otherwise it stops, so there is no fling after a death respawn.
- **Frame 2** (`frame_2/DoAction.as:1-16`):
  - It re-asserts the SlingStar state and runs `charClip.frame.gotoAndPlay("fling")`.
  - Every frame it forces `_root.Controll = false` and follows the pause state.
  - Frame 3 repeats the `"fling"` (`frame_3/DoAction.as:1`).
- **Frames 2–37:** the child #2430 rides a 36-frame motion tween from (0.1, -4) to (116, -256.2) relative to #5724. That is up and to the right, about 290 px.
- **Frame 38:** the tween ends and #2430 is removed, then `stop(); onEnterFrame = null` (`frame_38/DoAction.as:1-2`).

**#2430** (`src/as/DefineSprite_2430/frame_1/DoAction.as`):
- It is invisible (`:2`).
- Every frame:
  - it sets `Char.charClip.frame.followpath = true` (`:13`);
  - it copies its rotation to `Char._rotation`;
  - it sets `Char.xspeed`/`yspeed` to its own per-frame displacement;
  - it eases Mario 1/10 of the way toward its own world position, using `_parent._x + _parent._parent._x + _X` (`:32-38`).
- The velocity bookkeeping is the shared `diffx`/`accelx` block (`:39-50`).
- Mario's SlingStar sprite holds its frame 29 while `followpath` is true and cancels gravity. When the flag stops being refreshed, the animation continues and Mario is released with the path's last velocity (`src/as/DefineSprite_1501/frame_29/DoAction.as:1-24`; Luigi twin 1969).
- `Controll` returns through `CharCode` (`src/as/frame_3/DoAction.as:312`).
- #2430 is also used by the sling-path sprites #2431, #3251, #4290, #4664, #5106, #6758 and #6995, which are outside world 8. SlingStar background: [level-objects.md §5.2](../../engine/level-objects.md#52-slingstar-slingstarbackgfx-2187-slingstarfrontgfx-2440).

### A.7 Star-count tint for the tutorial art: #6279, #6285, #6300, #6306, #6321, #6327

Each of these sprites is the whole art group of one tutorial layer. In each, the frame-1 script darkens the art with a `Color.setTransform` that depends on `_root.TotalStars`. This is the same mechanism as the castle's `CastleColoredBG` clips (for example `DefineSprite_833`).

**Formula.**
- Target `color = round(TotalStars*1.5) + 25`, eased 1/7 per frame.
- Multiplier `ra = ga = ba = color*0.5 + 50 - |100-color|/3` percent.
- Above `color = 100` an extra term `color += |100-color|*2.5` is used only for the transform, which makes the art overbright.

| TotalStars | Multiplier |
|---|---|
| 0 | 37.5 % |
| 25 | ≈ 69 % |
| 50 | 100 % |
| 64 | ≈ 112 % |

`CheatCastleRestore == true` forces `color = 100`, i.e. normal colours. The intro sets that flag before 8-E1-1 starts (`src/as/DefineSprite_9773/frame_1051/DoAction.as:3`), and Intro2 clears it (`src/as/DefineSprite_10067/frame_436/DoAction.as:3`).

**How the six scripts differ:**

| Sprite | Layer | Code |
|---|---|---|
| #6300, #6306, #6321, #6327 | 8-E1-1-2 Back/Front, 8-E1-2 Back/Front | byte-identical decompiled code: `frame_1/DoAction.as:1-29`, wrapped in `if (TotalStars !== 0)` (no tint at 0 stars) |
| #6285 | 8-E1-1 FrontGFX | the same as #6300, plus `if (_root.Cinema !== true) nextFrame(); stop();` (`src/as/DefineSprite_6285/frame_1/DoAction.as:30-34`) |
| #6279 | 8-E1-1 BackGFX | the same body **without** the `TotalStars !== 0` guard (`src/as/DefineSprite_6279/frame_1/DoAction.as:1-26`) |

- #6285: frame 2 removes depth 1, a warp-pipe front piece (2445) at (0.35, 72.6). So the pipe front only covers Mario while a cinema is running.
- #6327 additionally holds a mirrored copy of 3436, the animated art of #3437 (§A.8), with no script on it.

**#6277 IntroPipeSink (proposed).**
- It is a child of #6279 at (-1480.9, -47.15). Its level position is about (0, 72), the same spot as #6285's pipe front.
- It is a 41-frame tween of the warp pipe (2445). The pipe sinks about 44 px from frame 13 to frame 40 and is removed on frame 41 (`stop()`, `src/as/DefineSprite_6277/frame_41/DoAction.as:1`).
- If `TotalStars !== 0`, or Mario is respawning, it calls `gotoAndStop("end")` (`frame_1/DoAction.as:1-4`). But #6277 has **no** `end` label, so the jump does nothing and the stop leaves the pipe static at frame 1 (Q4).
- Bitmap 2443 behind shape 2445 is a 29×23 green-striped pipe texture. 2445 is also placed in the 8-12 FrontGFX frame 2, next to the post-fight "Warp-Pipe" message.

### A.8 #3437 VanishWallGlow (proposed)

Script: `src/as/DefineSprite_3437/frame_1/DoAction.as:1-18`. In world 8 there are 5 placements in 8-4FrontGFX:

| x | y |
|---|---|
| 1110.4 | -206 |
| 1110.4 | -236 |
| 1609.95 | 28 |
| 1610.25 | -12.1 |
| 1309.7 | -136.05 |

8-4 also has a vanish-cap box: `src/as/DefineSprite_5406_8-4BackGFX/frame_1/PlaceObject2_2301_368/CLIPACTIONRECORD onClipEvent(load).as:6` sets `_root.Invisible = true`. Every other course using #3437 also has one.

**Behaviour.**
- It starts at alpha 0.
- Every frame: if `_root.Invisible == true` and `a !== 100`, then `a = 100` and `play()`; otherwise, if `a !== 0`, then `a = 0`. After that, `_alpha += (a - _alpha)/5`.
- While the cap is active, `a` therefore flips between 100 and 0 every frame. Alpha settles into a flicker between about 44 % and 56 %. Without the cap it fades back to 0.
- The child 3436 is a 30-frame animation, rotated 90°.
- While `Invisible` is true, Mario passes through `Platforms.invisground` (`src/as/frame_4/DoAction.as:965`). This prop is very likely the visual marker for those passable walls (hypothesis).

---

## B. Per-course tables

### 8-1

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #4622 | SinkingLavaPlatform | §A.1. Two groups: a staircase of 7 at (2960–3152, 496–376) and 2 at (2047/2147, 329). | Staircase: frame 6, `deepness=500`, `fallspeed1` 0.4. Pair: `deepness` 120. | see §A.1 |
| #5297 | Lvl8SwayingScenery | One BackGFX decoration group at (2966.35, 219.5), no clip actions. Children: 5292 (sprite), shapes 5293 and 5296, and a #5280 instance scaled 0.8 and rotated 19.5°, at local (-2717.8, 125.4), i.e. level ≈ (249, 345). Only that #5280 has code: `_rotation += rotspeed`, `rotspeed = 0.03`, and `rotspeed` reverses every 260 frames, so it rocks between 0 and +7.8° from its placed angle, with a period of 520 frames. Unlike the level's real #5280/#5285 platforms (which add the `landedon` carry code and have twin copies in 8-1Platforms), this copy has no carry code and no Platforms twin, so it is decoration only (hypothesis). | `rotspeed` 0.03, flips every 260 frames | `src/as/DefineSprite_5297/frame_1/PlaceObject2_5280_66/CLIPACTIONRECORD onClipEvent(enterFrame).as:1-9`, `…onClipEvent(load).as:2-3` |

### 8-2

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #5359 | Lvl8CannonKeyLock | Placed in 8-2FrontGFX at (0.15, -650.15), on top of the `CannonClip` at (1, -651.1). It counts the keys held (`lvl8keyA`–`D`) and shows frame `count+1`. Frame 1 is base 5356 plus overlay 5357. Frame 2 swaps in overlay 5358. From frame 3 on, only the base remains. So the lock cover disappears once ≥ 2 keys are held, which matches the cannon's unlock rule. That rule is enforced by `8-2Platforms` (`nextFrame()` at ≥ 2 keys) and by the cannon's own key count. | 0 keys: frame 1; 1 key: frame 2; ≥ 2 keys: frame 3+ | `src/as/DefineSprite_5359/frame_1/DoAction.as:1-18`; `src/as/DefineSprite_5363_8-2Platforms/frame_1/DoAction.as:1-22`; `src/as/DefineSprite_5352_8-2BackGFX/frame_1/PlaceObject2_2276_CannonClip_458/CLIPACTIONRECORD onClipEvent(load).as:5-21` |

### 8-3

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #3524 | SpinningHeart | §A.2 | (-1755.65, -102.75) | `src/as/DefineSprite_3524/frame_1/DoAction.as:18-46` |
| #4622 | SinkingLavaPlatform | §A.1. 15 platforms: a lava walkway at y = 63.3 (x −1267 … −2076) and 2 at y ≈ -200. | frames 1/21/22/23; `deepness` 120 (walkway), 100 (pair) | §A.1 |
| #5377 | Lvl8KeyPickup | §A.3, `key=lvl8keyA` | (-2395.55, 80.5) | `src/as/DefineSprite_5377/frame_1/DoAction.as:5-57` |

### 8-4

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #3437 | VanishWallGlow | §A.8, 5 placements in FrontGFX | alpha flicker ~44–56 % while `Invisible` | `src/as/DefineSprite_3437/frame_1/DoAction.as:7-16` |
| #3524 | SpinningHeart | §A.2 | (2213.2, -232.55) | §A.2 |
| #4622 | SinkingLavaPlatform | §A.1, 4 placements | one with `sinktime=64`, `risespeed1=0.5`, `deepness=200` | §A.1 |
| #5377 | Lvl8KeyPickup | §A.3, `key=lvl8keyB` | (2359.6, 79.05) | §A.3 |
| #5405 | DippingTrianglePlatform | §A.5, 3 in a row | `Yoffstart=40` | `src/as/DefineSprite_5405/frame_2/DoAction.as:20-66` |

### 8-5

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #3524 | SpinningHeart | §A.2 | (-1135.35, 34.2) | §A.2 |
| #5377 | Lvl8KeyPickup | §A.3, `key=lvl8keyC` | (-1600.45, -703.05) | §A.3 |

### 8-6

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #5377 | Lvl8KeyPickup | §A.3, `key=lvl8keyD` | (549.45, -156.1) | §A.3 |

### 8-8

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #3524 | SpinningHeart | §A.2 | (-437.3, -901.3) | §A.2 |

### 8-9

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #3524 | SpinningHeart | §A.2 | (150.55, -840.5) | §A.2 |
| #4622 | SinkingLavaPlatform | §A.1, 1 placement | frame 25, `deepness` 150, `sinktime` 100 | §A.1 |
| #5405 | DippingTrianglePlatform | §A.5, 3 placements | `Yoffstart=40` | §A.5 |

### 8-10

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #4622 | SinkingLavaPlatform | §A.1 | (343.75, -1044.95), frame 14, `deepness` 75, `sinktime` 150 | §A.1 |
| #5525 | TurboDoor | A wooden door in BackGFX at (-597.55, -19.25); also in 9-03-2 at (-111.6, -1038.4). It opens only when Mario dashes into it leftward with the Turbo nozzle. Conditions: the door hit-tests the point (Mario.x − 1.5·`wide`, Mario.y − `tall`/2); `KeySPACE()`; `Power >= 0`; `WaterAmount > 0`; `Fluddpow == "T"`; and `Char.xspeed < -7`. When they hold, it sets `Course.Platforms.turbodoor.gotoAndStop(2)`, which removes the solid, and plays a 31-frame opening animation in which two door halves rotate apart. It stops at frame 32 and drops its `onEnterFrame`. It only works from the right side, dashing left. | `xspeed < -7`, Turbo (`"T"`) | `src/as/DefineSprite_5525/frame_1/DoAction.as:1-10`, `frame_32/DoAction.as:1` |
| #5542 | TurboDoorSolid | Instance `turbodoor` in 8-10Platforms at (-606.45, -19.05); also in 9-03-2Platforms. Frame 1 is a solid shape 2452 and frame 2 is empty. Both frames are just `stop()`. | — | `src/as/DefineSprite_5542/frame_1/DoAction.as:1`, `frame_2/DoAction.as:1` |
| #5529 | MagicCarpetRide | BackGFX at (-402.05, -1151.25). A 418-frame motion tween of the carpet #5528. It waits at frame 1 until `landedon` is true (set by #5528) and `Char.yspeed >= -3`, then plays and pauses with `PauseGame`/`playpause`. The path runs about 910 px to the right with dips between y -150 and +173. On frame 406 the carpet is removed; on frame 407 a fresh carpet is placed back at the start; frame 418 does `gotoAndStop(1)`, which re-runs the reset (`played = false`). | 418 frames, path ≈ 910 px, about 400 frames of ride | `src/as/DefineSprite_5529/frame_1/DoAction.as:1-21`, `frame_418/DoAction.as:1` |
| #5528 | MagicCarpet | The carpet (art 973). Frame 2 removes the timeline copy of the proxy (5527) and attaches a single `8-10CarpetPlatformBClip` proxy into **BPlatforms**, guarded by `_parent.exists`/`capetdepth` so the frame-407 respawn reuses it. Each frame it carries Mario by `diffx+accelx` and `diffy`, applies friction to his `xspeed` with `groundFriction(xspeed, 0.3, 1.1)`, lifts him 1 px if he sank in, and writes `landedon` into the parent #5529 (`_parent` is the register-preloaded `this._parent`, confirmed in P-code). When Mario leaves, he gets `+diffx` and `+diffy/2`. Motion bookkeeping: `:67-78`. | friction 0.3 / 1.1 | `src/as/DefineSprite_5528/frame_2/DoAction.as:10-15`, `:36-66` |

**#5528 compared with #6383** (the 8-E2-1 elevator platform). The skeleton is identical. Differences:
- #6383 attaches `ThwompEleavatorPL` into `Platforms` rather than BPlatforms.
- #6383 has no `groundFriction` line.
- #6383 adds `if (diffy > 0) Char._y++` (`src/as/DefineSprite_6383/frame_2/DoAction.as:42-45`).

### 8-10-b

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #4622 | SinkingLavaPlatform | §A.1, 5 placements: 2 with `sinktime` 50, plus `sink1`–`sink3` (frame 26, `sinktime` 10; `sink2`/`sink3` have `risespeed1` 0.025). Sprites 5550 (BackGFX art) and 5561 (Platforms) follow `sink1` and the average of `sink2`/`sink3`. | `deepness` 100 | `src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_5550_347/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`, `src/as/DefineSprite_5562_8-10-bPlatforms/frame_1/PlaceObject2_5561_4/CLIPACTIONRECORD onClipEvent(enterFrame).as:2` |

### 8-11

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #3524 | SpinningHeart | §A.2, a mirrored pair | (±172, -808.2) | §A.2 |

### 8-12 (the "robot" boss arena)

Full fight write-up: [bosses-cutscenes.md §3.2](../../engine/bosses-cutscenes.md#32-8-12-robot-boss--definesprite_5689-clip-5688-in-definesprite_5691_8-12frontgfx).

#5689 is placed **unnamed** in 8-12FrontGFX at (200, -200.55). #5688 is its `clip`. Each of #5688's 10 labelled frames holds one animation clip named `frame` (except `stomp` and `atk2pre`, which are unnamed). The robot drives those clips through `clip.frame.play()` and through `_parent._parent.*` writes.

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #5689 | BowserRobotBoss | Boss controller. Frame 1: `hp = 3`; a 2-message intro only if `lvl8keyE == false`, otherwise the robot drops 1500 px and BackGFX (×2), FrontGFX and Platforms advance. Frame 3: AI, camera and damage. Hit boxes `blade`, `body`, `shell` and `head` (864) hide themselves. | AI period `64 - 2·diffcounter`; head stomp only in `atk2` | `src/as/DefineSprite_5689/frame_1/DoAction.as:13`, `:55-94`, `:95-114`; `frame_3/DoAction.as:39-157` (choice), `:282-346` (damage); `frame_3/PlaceObject2_864_{3,5,7,9}/…load.as:2` |
| #5688 | BowserRobotAnim | Label holder (`Idle`, `Talk`, `move`, `atk1`, `stomp`, `summon`, `atk2pre`, `atk2`, `hurt`, `hurt2`). Frame 1 is `stop()`; frames 2–10 contain empty DoActions. | 10 frames | `src/as/DefineSprite_5688/frame_1/DoAction.as:1`, `frame_2…frame_10/DoAction.as` (empty) |
| #5608 | RobotTalkAnim | `Talk`: a looping, pause-aware `play()`. | — | `src/as/DefineSprite_5608/frame_1/DoAction.as:1-11` |
| #5616 | RobotTurnMove | `move`: frame 1 stops and waits for the controller's `clip.frame.play()` once the robot reaches `targetx`; frame 2 plays; frame 7 flips the robot (`_xscale *= -1`) and ends the action (`attack = false`). | 7 frames | `src/as/DefineSprite_5616/frame_1/DoAction.as:1`, `frame_2/DoAction.as:1-11`, `frame_7/DoAction.as:1-2` |
| #5631 | RobotFireballVolley | `atk1`: aims at Mario, clamped to ±45° (mirrored when facing right) (`frame_1:1-19`). The `fireball` array is set by the controller; `loops = length`. Frame 16 fires `fireball[loops-1]`, so the array is used from last to first, as `BowserFire1` into BackGFX, ±45/−20 px from the robot. Types: 0 straight; 1 bounce; 2 `follow` (homing); 3 bounce with `bouncemax 5+rnd8`, `speed 3–9`, `lifetime 960`; 4 `explodesize "large"`, `speed 6–9`. Frame 23 does `loops--`; frame 27 loops to label `loop` (frame 14); frame 34 ends. | aim ease `/10`; spread `random(20)-15`° | `src/as/DefineSprite_5631/frame_1/DoAction.as:1-40`, `frame_16/DoAction.as:1-43`, `frame_23/DoAction.as:1-18`, `frame_27/DoAction.as:1-5`, `frame_34/DoAction.as:1-2` |
| #5634 | RobotStompAnim | `stomp`: plays 4 frames and stops. The movement (fall at Mario, bounce at y > -40) is in the controller `frame_3:247-275`. | 4 frames | `src/as/DefineSprite_5634/frame_1/DoAction.as:1-11`, `frame_4/DoAction.as:1-2` |
| #5643 | RobotSummon | `summon`: waits (`stop`) until the controller reaches `targetx` ±60. Frame 16: 4 × `KamekTriangleAttack` (Goomba or Bob-omb, 50/50) from (0, -600), `xspeed` ±4, `yspeed` 11. Frame 21: 2 more (`yspeed` 9) plus one `BlueCoin` at (rnd ±300, -300…-350). Frame 29: one more every 32 frames; frames 51–52 loop until `count > 192`; then `end` (frame 54); frame 56 sets the robot to `move` toward ∓200. | about 6 extra spawns | `src/as/DefineSprite_5643/frame_16/DoAction.as:1-21`, `frame_21/DoAction.as:1-18`, `frame_29/DoAction.as:1-24`, `frame_52/DoAction.as:1-9`, `frame_56/DoAction.as:1-9` (frames 1, 2 and 50 are trivial) |
| #5644 | RobotFlameWindup | `atk2pre`: rotates toward 25° (ease /15) and plays "Bowser - Inhale" on frame 5. Frame 41 eases back to 0°. Frame 45 switches the robot to `atk2` with `targety = -50` and `targetx = ∓200` (the opposite side). | 45 frames | `src/as/DefineSprite_5644/frame_1/DoAction.as:1-14`, `frame_5/DoAction.as:1-4`, `frame_41/DoAction.as:1-2`, `frame_45/DoAction.as:1-13` |
| #5647 | RobotFlameSweep | `atk2`: tilts to −30°. "Bowser - Fire" plays on frame 14. From frame 22, `body` touching Mario (when `blink <= 0`) calls `MarioHit(1,90,0,±3,20,"none")` and pops him to `yspeed ≤ -16` in `Lava` (or `Faint` if `CharHP < 0`). Frame 47 stops (no more hurt test) until the controller has swept 120 px past `targetx`. Frames 50/57/62/73 adjust tilt and lift (`targety -= 25` down to -200). Frame 81 flips the robot and ends. | 1 damage; hurt window frames 22–46 | `src/as/DefineSprite_5647/frame_1/DoAction.as:1-14`, `frame_14:1-4`, `frame_22:1-36`, `frame_47:1-8`, `frame_48:1-12`, `frame_50:1-2`, `frame_57:1-2`, `frame_62:1-13`, `frame_73:1`, `frame_81:1-2` |
| #5653 | RobotHurtAnim | **`hurt`** (label at frame 9 of #5688). Frame 1 sets `yspeed = 5` and `xspeed = 0` and plays "flippers"; `yspeed *= 0.8` each frame. Frame 10 makes the robot rise (`yspeed--`, `targety = -200`). Frame 20 sets `yspeed = 0`. Frame 23 sets `move` toward ∓200 with `_xscale` matching the side. (bosses-cutscenes.md lists 5653 as `stomp`; the tag stream places it at `hurt`, see Q6.) | 23 frames | `src/as/DefineSprite_5653/frame_1/DoAction.as:1-18`, `frame_10:1-14`, `frame_15:1-12`, `frame_20:1-13`, `frame_23:1-14` |
| #5687 | RobotDefeatSequence | `hurt2`: the same opening as #5653 (frames 1/10), with the camera locked on the robot. Then "VolcanoErupting" (frame 16), "Explode9" (frame 73), two Bowser cinema lines (frames 127/132), the BowserTrap music (frame 136), `BackGFX.nextFrame()` with the camera on `box1` (frame 137), "A Sling-Star has appeared." (frame 142), BackGFX/FrontGFX/Platforms `nextFrame()` with the camera on `box2` (frame 147), "You can use this Warp-Pipe to return to Castle." (frame 152), `SaveMessage` (frame 156), and finally `BowserKey3 = true` and `lvl8keyE = true` (frame 161). | 161 frames | `src/as/DefineSprite_5687/frame_1/DoAction.as:1-15` … `frame_161/DoAction.as:1-6` |

### 8-13, 8-14, 8-15

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #5724 | SlingStarEntry | §A.6. The entry fling for each course. These courses are reached from the 8-12 Sling Star (`src/as/DefineSprite_5583_8-12BackGFX/frame_2/DoAction.as:26` → `DoorTrasition("8-13")`) and its successors (hypothesis for 8-14/8-15). | positions in §A.6; 36-frame path | `src/as/DefineSprite_5724/frame_1/DoAction.as:1-13`, `frame_2/DoAction.as:1-16`, `frame_3/DoAction.as:1`, `frame_38/DoAction.as:1-2` |
| #2430 | SlingPathDriver | §A.6. The child of #5724 on frames 2–37. | Mario eased `/10` toward the path point | `src/as/DefineSprite_2430/frame_1/DoAction.as:13-50` |

### 8-16, 8-E2-2, 8-E5-4 (Bowser fights)

Full write-up: [bosses-cutscenes.md §3.1](../../engine/bosses-cutscenes.md#31-bowser--definesprite_5910-animation-clip-5908).

#5910 is placed as `Bowser`:

| Course | Layer | Position | `difficulty` |
|---|---|---|---|
| 8-E2-2 | FrontGFX | (174.55, 1.5) | 1 |
| 8-E5-4 | FrontGFX | (149.6, 1.95) | 2 |
| 8-16 | FrontGFX | (129.55, 23) | 3 |

#5908 is its `clip`. The labels are listed in the table below. #2938 (§A.4) appears in 8-E2-2/8-E5-4 BackGFX frame 110.

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #5910 | BowserBoss | Controller. Frame 1: state, intro messages per `difficulty` (the difficulty-2 messages 2 and 5 drive the `Orb` clip), `end()`. Frame 3 sets `StartClip._y = -100`. Frame 4 is the 453-line main loop: it attaches the `BowserGround` proxy into Platforms (`:2-3`) and keeps it under Bowser, 1000 px lower while he is spun (`:432-438`). Seven hit boxes (921: `head`, `rbod`, `lbod`, `spikes`, `feet`, `tail`, `body`) run `onClipEvent(load){ visible = false; }`, which is the wrong property name (Q7). The timeline copy of `BowserGround` (5909) is removed on frame 2. | HP 3 | `src/as/DefineSprite_5910/frame_1/DoAction.as:1-123`, `frame_2/DoAction.as:1`, `frame_3/DoAction.as:1-2`, `frame_4/DoAction.as:1-453`, `frame_4/PlaceObject2_921_{6..18}/…load.as:2` |
| #5908 | BowserAnim | Label holder: `step` 2, `turn` 5, `hurt` 6, `recover` 7, `fire1` 8, `fire1air` 9, `fire2` 10, `fire2air` 11, `fire3air` 12, `spin` 13, `charge` 14, `Shockwave` 15, `tossed` 16, `Jumping` 17, `Orb` 18. Frame 1 is the idle clip #5792. | 18 frames | `src/as/DefineSprite_5908/frame_1/DoAction.as:1` |
| #5792 | BowserIdleAnim | Idle: steps through 70 frames by +2/+3/+5 per tick at HP 3/2/≤1. | 70-frame cycle | `src/as/DefineSprite_5792/frame_1/DoAction.as:1-32` |
| #5798 | BowserStepAnim | `step`: moves Bowser `-xscale/100 · 2` px per frame; "BowserStep" sound on frame 5; frame 9 ends. | 2 px/frame, 9 frames | `src/as/DefineSprite_5798/frame_1/DoAction.as:1-12`, `frame_5:1-4`, `frame_9:1` |
| #5805 | BowserTurnAnim | `turn`: on frame 5 flips `_xscale` and ends. | 5 frames | `src/as/DefineSprite_5805/frame_1/DoAction.as:1-11`, `frame_5/DoAction.as:1-2` |
| #5827 | BowserRecoverDefeat | `recover`; label `defeated` at frame 27. Frame 2: "BowserStep". Frame 7: if `HP <= 0`, go to `defeated`. Frame 26: `attack = false`, `blink = -96`. Frame 30: the "Gwaahhhhh……" cinema, then `StopBGsong`. Frame 31: "BowserKeyDrop". Frame 103: `FrontGFX.defeated = true`. | 103 frames | `src/as/DefineSprite_5827/frame_1/DoAction.as:1-11`, `frame_2:1-4`, `frame_7:1-6`, `frame_26:1-2`, `frame_30:1-41`, `frame_31:1-4`, `frame_103:1-3` |
| #5839 | BowserFireGround | `fire1`: shots along the ground. | see the shared fire-attack template below | `src/as/DefineSprite_5839/frame_1/DoAction.as:1-36`, `frame_16/DoAction.as:1-27`, `frame_36/DoAction.as:1-6`, `frame_44/DoAction.as:1` |
| #5843 | BowserFireAir | `fire1air`: either a bouncing shot (frame 2 of `BowserFire1`) or a straight shot at −15…+5°. | template | `src/as/DefineSprite_5843/frame_1/DoAction.as:1-36`, `frame_7/DoAction.as:1-30`, `frame_17/DoAction.as:1-6`, `frame_21/DoAction.as:1` |
| #5866 | BowserFireAngled | `fire2air`: shots at −45° (or −135° when facing right), 50 % bouncing. | template; count roll capped at 3 | `src/as/DefineSprite_5866/frame_1/DoAction.as:1-40`, `frame_24/DoAction.as:1-26`, `frame_31/DoAction.as:1-6`, `frame_36/DoAction.as:1` |
| #5871 | BowserFireSteep | `fire3air`: steep bouncing shots at 70±10° (or −110±10°), `speed` 11. | template; count capped at 2 | `src/as/DefineSprite_5871/frame_1/DoAction.as:1-40`, `frame_15/DoAction.as:1-18`, `frame_22/DoAction.as:1-6`, `frame_27/DoAction.as:1` |
| #5861 | BowserFlameBreath | `fire2`: "Bowser - Inhale" on frame 2 and "Bowser - Fire" on frame 42. The hurt test from frame 47 is a byte-for-byte twin of robot #5647 `frame_22`, except the damage is **2** instead of 1. Frame 85 ends and rewinds. | 2 damage; frames 47–84 | `src/as/DefineSprite_5861/frame_1/DoAction.as:1-11`, `frame_2:1-4`, `frame_42:1-4`, `frame_47:1-36`, `frame_85:1-2` |
| #5883 | BowserChargeAnim | `charge`: a 12-frame looping, pause-aware `play()`. No code in #5910 ever sets `attackFrame = "charge"`, so this is an unused state (hypothesis, Q8). | 12 frames | `src/as/DefineSprite_5883/frame_1/DoAction.as:1-11` |
| #5888 | BowserLandingShockwave | `Shockwave`: "BowserStep" sound. On frame 3, if `difficulty >= 2`, it spawns 2 × `GroundShockwave` (±10 px, mirrored) plus `GroundShockwaveFGFX` in FrontGFX and `GroundShockwaveBGFX` in BackGFX. Frame 5 ends. | difficulty ≥ 2 only | `src/as/DefineSprite_5888/frame_1/DoAction.as:1-15`, `frame_3/DoAction.as:1-7`, `frame_5/DoAction.as:1` |
| #5889 | BowserJumpAnim | `Jumping`: on frame 5, `yspeed = -12`, `X = clamp((Bx-Mx)/40, -1, 1)` and `shockwave = true` (through `tellTarget(_parent._parent)`). | — | `src/as/DefineSprite_5889/frame_5/DoAction.as:1-12` |
| #5907 | BowserOrbShow | `Orb`: Bowser holds up the Orb. Frames 15 and 23 stop; a sparkle (275) rotates +5° per frame from frame 10; label `end` is at frame 18 and is reached through `clip.frame.gotoAndPlay("end")` from #5910. | 23 frames | `src/as/DefineSprite_5907/frame_10/PlaceObject2_275_9/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`, `frame_15/DoAction.as:1`, `frame_23/DoAction.as:1` |
| #2938 | BowserKeyPickup | §A.4 (8-E2-2 and 8-E5-4 only) | — | §A.4 |

**Shared fire-attack template** (#5839, #5843, #5866, #5871). Frame 1 rolls a shot count from HP:
- HP 3: 1–2 (1–3 for #5866/#5871);
- HP 2: 1–3;
- HP 1: 2–3;
- each with extra coin flips; capped at 3, or at 2 for #5871.

The emit frame then jumps to label `skip1` at HP 2 or `skip2` at HP 1, which shortens the wind-up. A later frame does `randomnum--` and loops back to `repeat` while shots remain. The last frame sets `_parent._parent.attack = false`. The emit-frame parameters differ as described in each row above. All shots are `BowserFire1` attached into BackGFX at Bowser ±25 px, −30 to −50 px.

**Shared pause idiom.** #5608, #5616 (frame 2), #5634, #5805, #5827, #5861, #5883 and #5888 all use the same `onEnterFrame = function(){ if (PauseGame == false) play(); else stop(); }`.

### 8-E1-1 (Mushroom Kingdom, tutorial start)

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #6279 | StarTintArt8E1_1Back | §A.7. The whole BackGFX art group at (1463.65, 99.3). Tint with **no** 0-star guard. Holds #6277 and art 6272, 6273, 6275, 6276, 6278. | 37.5 % at 0 stars, unless `CheatCastleRestore` | `src/as/DefineSprite_6279/frame_1/DoAction.as:1-26` |
| #6277 | IntroPipeSink | §A.7. The warp pipe at the spawn point sinks 44 px over frames 13–40 and is removed on frame 41. When stars > 0 it calls `gotoAndStop("end")`, but the label is missing (Q4). | 41 frames | `src/as/DefineSprite_6277/frame_1/DoAction.as:1-4`, `frame_41/DoAction.as:1` |
| #6285 | StarTintArt8E1_1Front | §A.7. The FrontGFX art group at (-0.1, 0). The pipe front lip (2445) is removed unless `_root.Cinema`. | — | `src/as/DefineSprite_6285/frame_1/DoAction.as:1-34` |

### 8-E1-1-2

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #6300 | StarTintArt8E1_1_2Back | §A.7. BackGFX art at (0, -5). | tint only if `TotalStars !== 0` | `src/as/DefineSprite_6300/frame_1/DoAction.as:1-29` |
| #6306 | StarTintArt8E1_1_2Front | §A.7. FrontGFX art at (0, 0). Identical to #6300. | — | `src/as/DefineSprite_6306/frame_1/DoAction.as:1-29` |

### 8-E1-2

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #6321 | StarTintArt8E1_2Back | §A.7. BackGFX art at (0.15, 0.1). Identical to #6300. | — | `src/as/DefineSprite_6321/frame_1/DoAction.as:1-29` |
| #6327 | StarTintArt8E1_2Front | §A.7. FrontGFX art at (1474.1, -467). Identical to #6300. It also holds a flipped 3436 (the #3437 art) with no script. | — | `src/as/DefineSprite_6327/frame_1/DoAction.as:1-29` |

### 8-E2-1 (Bowser's first trap, "Evil Elevator")

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #6384 | EvilElevator | Placed in BackGFX at (1789, -581.5); 1106 frames; label `repeat` at frame 13. Full sequence below. | rise 637 px over frames 13–582; descent over frames 584–1105 | `src/as/DefineSprite_6384/frame_1/DoAction.as:1-25`, `frame_1/PlaceObject2_864_4/…load.as:2`, `frame_6/DoAction.as:1-15`, `frame_12/DoAction.as:1-5`, `frame_13/DoAction.as:1-21`, `frame_583/DoAction.as:1-21`, `frame_1106/DoAction.as:1-2` |
| #6383 | EvilElevatorPlatform | The elevator car. Frame 2 attaches the `ThwompEleavatorPL` (sic) proxy into Platforms and removes the timeline copy (6382). It carries Mario like #5528 (see the comparison under 8-10) and writes `landedon` into #6384. | — | `src/as/DefineSprite_6383/frame_2/DoAction.as:10-15`, `:36-69` |

**#6384 sequence.**
1. **Frame 1, first ride.** The hidden `box` (864, 3.5×0.94) is tested against `charClip.feet2`, with Mario on the ground, `yspeed > -3` and not attacking. When it hits:
   - `PlayMessage("Bwahahahahaha!! Mario, you may have made it this far in my trap, but you'll never get past my Evil Elevator!!")`;
   - Mario is frozen in `bosscinema` and `playpause` is set.
2. **Frame 6:** waits for a fresh Z press, then `StopMessage()`.
3. **Frame 12:** gives control back and calls `FrontGFX.gotoAndStop(2)`. FrontGFX frame 2 holds 15 `ThwompClip`s above the shaft, at x 1651–1871 and y −1344…−1624, with `risespeed` 6–8 ([8-E2-1.md](../8-E2-1.md)).
4. **Frame 13 (`repeat`):** waits for `landedon && yspeed >= -3`. Frames 13–582 then rise 637 px (≈1.1 px/frame) with a 1–2 px shake at the start.
5. **Frame 583:** waits at the top until Mario stands on the car **or** his level y is below −1000, i.e. he has fallen off. In either case the car comes back down.
6. **Frame 1106:** returns to `repeat`.

### 8-E5-1

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #3524 | SpinningHeart | §A.2 | (715.65, -83.1) | §A.2 |
| #4622 | SinkingLavaPlatform | §A.1, 4 placements | frames 14/15, `deepness` 300, `fallspeed2` 0.85 | §A.1 |
| #5405 | DippingTrianglePlatform | §A.5, 3 placements | `Yoffstart` 0/20/40 | §A.5 |

### 8-E5-2

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #4622 | SinkingLavaPlatform | §A.1, 12 placements. A row of 10 at y = 109.95 (`deepness` 120). Plus (-364, 109.95) with `deepness 200`, `sinktime 320`, and `lavarock2` at (-762.95, 112) with frame 17, `deepness 500`, `fallspeed1 0.1`, `fallspeed2 0.9`, `sinktime 750`. | — | §A.1 |
| #6446 | LavaRockFrontOverlay | In FrontGFX at (-762.95, 112), the same x as `lavarock2`. It holds shape 4608, which is frame 17 of the `SinkingLavaGround` art, and copies `BackGFX.lavarock2._y` every frame. So it is the front-layer half of that rock and sinks with it. | — | `src/as/DefineSprite_6446/frame_1/DoAction.as:1-4` |

### 8-E5-3

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| #4622 | SinkingLavaPlatform | §A.1 | (87, 119.4), frame 18, `deepness` 150, `sinktime` 100 | §A.1 |
| #5405 | DippingTrianglePlatform | §A.5, 5 placements with defaults | in phase | §A.5 |
| #5724 | SlingStarEntry | §A.6 | (-1500.1, 180) | §A.6 |
| #2430 | SlingPathDriver | §A.6 | — | §A.6 |

---

## C. Open questions

1. **#5297.** Is the swaying #5280 copy really decoration only? It has no collision twin in 8-1Platforms. Rendering it would tell.
2. **#5377.** The key always reappears when its course is re-entered. Touching it again only hides it, with no message or animation, because the flag is already true. Is that intended? Keys stay course-group-local until a `-Warp` door clears them.
3. **#2938.** The pickup tests `_root[key]` (`BowserKeyA`/`BowserKeyB`), which is never set anywhere, so the "Key" animation and message would replay on every pickup. In practice the frame-110 key exists only once per fight.
4. **#6277.** `gotoAndStop("end")` targets a label that #6277 does not have (`data/frame_labels.csv` has no row for 6277). With stars > 0 or on respawn, the pipe therefore stays static at its start position instead of being hidden. Is the pipe meant to stay visible on later visits?
5. **#3437.** Is the 44–56 % alpha flicker intended (a "shimmer"), or a bug in the `a` toggle? And what exactly is art 3436?
6. **[bosses-cutscenes.md](../../engine/bosses-cutscenes.md) §3.2** names 5653 as the `stomp` clip. The #5688 tag stream places 5634 at `stomp` (frame 5) and 5653 at `hurt` (frame 9). 5653's content (a "flippers" sound, rising, then `move`) fits `hurt`. That doc should be corrected.
7. **#5910 hit boxes** set `visible = false` rather than `_visible`. Are they invisible some other way, for example an alpha-0 shape in 921?
8. **#5883 `charge`** is never selected by #5910. Is it a cut attack?
9. **#5689** sets `Camcenter = FrontGFX.Bowser` in its `OEF` (`frame_1/DoAction.as:16`), but the robot instance is unnamed. The camera is immediately overridden to `BackGFX.box3`, so this looks like a harmless leftover copied from #5910.
10. **#5525** only tests Mario's left side and requires `xspeed < -7`, so the door can only be broken while dashing left. Is it ever approached from the left in 9-03-2?

---

## D. Proposed names

`char_id | name | evidence`

The names for 4622, 5405, 5377 and 2938 already exist in `data/sprite_names.csv` and are repeated here unchanged.

* `4622 | SinkingLavaPlatform | (curated) DefineSprite_4622/frame_3/DoAction.as:4 attaches "SinkingLavaGround"; sinks by deepness while stood on (:15-52)`
* `5405 | DippingTrianglePlatform | (curated) DefineSprite_5405/frame_2/DoAction.as:29 attaches "TriangleDippingPLGround"; cosine bob :42-45`
* `5377 | Lvl8KeyPickup | (curated) DefineSprite_5377/frame_1/DoAction.as:9-49 lvl8keyA..D, "You have N Bowser Keys" messages`
* `2938 | BowserKeyPickup | (curated) DefineSprite_2938/frame_1/DoAction.as:15-31 BowserKeyA/B → BowserKey1/2, LastItemGot`
* `3524 | SpinningHeart | DefineSprite_3524/frame_1/DoAction.as:15 xscale=sin spin; :18-20 run-through trigger; :36,:41 hpcoincount += 5`
* `3437 | VanishWallGlow | DefineSprite_3437/frame_1/DoAction.as:7-16 alpha follows _root.Invisible; only in courses with an Invisible cap box`
* `5297 | Lvl8SwayingScenery | 8-1BackGFX only; child #5280 with rotate-only clip events (PlaceObject2_5280_66 enterFrame:2-8), no carry code`
* `5359 | Lvl8CannonKeyLock | DefineSprite_5359/frame_1/DoAction.as:1-18 gotoAndStop(keys+1); placed on the 8-2 cannon (0,-650)`
* `5525 | TurboDoor | DefineSprite_5525/frame_1/DoAction.as:4-8 needs Fluddpow "T", KeySPACE, xspeed<-7; opens Platforms.turbodoor`
* `5542 | TurboDoorSolid | instance "turbodoor" in 8-10/9-03-2 Platforms; frame 1 solid 2452, frame 2 empty`
* `5529 | MagicCarpetRide | DefineSprite_5529/frame_1/DoAction.as:12-15 starts on landedon; 418-frame path; frame_418 resets`
* `5528 | MagicCarpet | DefineSprite_5528/frame_2/DoAction.as:13 attaches "8-10CarpetPlatformBClip" into BPlatforms; carry block :36-66`
* `2430 | SlingPathDriver | DefineSprite_2430/frame_1/DoAction.as:13 followpath=true; :32-38 drags Char along its tween`
* `5724 | SlingStarEntry | DefineSprite_5724/frame_1/DoAction.as:4-8 teleports Mario, attackFrame "SlingStar"; frame_2 "fling"; child #2430 path`
* `6277 | IntroPipeSink | 41-frame tween of warp-pipe art 2445 sinking at the 8-E1-1 spawn; frame_1 TotalStars/Respawn skip`
* `6279 | StarTintArt8E1_1Back | 8-E1-1BackGFX art group; frame_1/DoAction.as:1-26 TotalStars colour transform (no 0-star guard)`
* `6285 | StarTintArt8E1_1Front | 8-E1-1FrontGFX art group; frame_1/DoAction.as:1-29 tint, :30-33 drops pipe lip unless Cinema`
* `6300 | StarTintArt8E1_1_2Back | 8-E1-1-2BackGFX art group; frame_1/DoAction.as:1-29 TotalStars tint`
* `6306 | StarTintArt8E1_1_2Front | 8-E1-1-2FrontGFX art group; identical to 6300`
* `6321 | StarTintArt8E1_2Back | 8-E1-2BackGFX art group; identical to 6300`
* `6327 | StarTintArt8E1_2Front | 8-E1-2FrontGFX art group; identical to 6300`
* `6384 | EvilElevator | DefineSprite_6384/frame_1/DoAction.as:9 "…my Evil Elevator!!"; 1106-frame rise/descent tween with label repeat`
* `6383 | EvilElevatorPlatform | DefineSprite_6383/frame_2/DoAction.as:13 attaches "ThwompEleavatorPL" into Platforms; carry block :36-69`
* `6446 | LavaRockFrontOverlay | DefineSprite_6446/frame_1/DoAction.as:3 copies BackGFX.lavarock2._y; holds SinkingLavaGround frame-17 shape 4608`
* `5689 | BowserRobotBoss | bosses-cutscenes.md §3.2; DefineSprite_5689/frame_1/DoAction.as:13 hp=3, frame_3 AI`
* `5688 | BowserRobotAnim | labels Idle…hurt2 (10 frames), instance "clip" of 5689`
* `5608 | RobotTalkAnim | label Talk of 5688; pause-aware loop`
* `5616 | RobotTurnMove | label move of 5688; frame_7 flips _parent._parent._xscale`
* `5631 | RobotFireballVolley | label atk1 of 5688; frame_16 attaches BowserFire1 types 0-4 from fireball[]`
* `5634 | RobotStompAnim | label stomp of 5688 (frame 5); 4 frames, stop`
* `5643 | RobotSummon | label summon; frame_16/21/29 KamekTriangleAttack Goomba/Bobomb + BlueCoin`
* `5644 | RobotFlameWindup | label atk2pre; "Bowser - Inhale"; frame_45 sets frame="atk2"`
* `5647 | RobotFlameSweep | label atk2; frame_22 MarioHit(1,90,0,±3,20,"none") + Lava`
* `5653 | RobotHurtAnim | label hurt (frame 9) of 5688; "flippers"; frame_23 → move`
* `5687 | RobotDefeatSequence | label hurt2; frame_161 BowserKey3=true, lvl8keyE=true`
* `5910 | BowserBoss | bosses-cutscenes.md §3.1; instance "Bowser" in 8-E2-2/8-E5-4/8-16 FrontGFX, difficulty 1/2/3`
* `5908 | BowserAnim | 18 labelled frames step…Orb; instance "clip" of 5910`
* `5792 | BowserIdleAnim | frame 1 of 5908; frame step +2/+3/+5 by HP`
* `5798 | BowserStepAnim | label step; moves Bowser 2 px/frame, "BowserStep"`
* `5805 | BowserTurnAnim | label turn; frame_5 flips _xscale`
* `5827 | BowserRecoverDefeat | label recover/defeated; frame_103 FrontGFX.defeated=true`
* `5839 | BowserFireGround | label fire1; frame_16 BowserFire1 speed 6/7/8`
* `5843 | BowserFireAir | label fire1air; frame_7 bounce or straight shot`
* `5861 | BowserFlameBreath | label fire2; frame_47 MarioHit(2,90,0,±3,20,"none") + Lava`
* `5866 | BowserFireAngled | label fire2air; frame_24 rotation -45/-135`
* `5871 | BowserFireSteep | label fire3air; frame_15 rotation 70±10, speed 11, bounce`
* `5883 | BowserChargeAnim | label charge; never selected by 5910 (unused)`
* `5888 | BowserLandingShockwave | label Shockwave; frame_3 GroundShockwave ×2 if difficulty ≥ 2`
* `5889 | BowserJumpAnim | label Jumping; frame_5 yspeed=-12, shockwave=true`
* `5907 | BowserOrbShow | label Orb; shown by 5910 frame_1 Message2/Message5 (difficulty 2)`
