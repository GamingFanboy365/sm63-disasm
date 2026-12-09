# Course props: worlds 1–7, castle, mini-courses, GameOver, LDTile

This note covers the unnamed scripted sprites ("props") listed in [props.md](../props.md) for
courses `1-*` … `7-*`, the castle (`Castle`, `C-*`), the mini-courses (`M1-*`, `M2-*`,
`M3-*`), `GameOver` and `LDTile`. Courses `8-*`, `9-*`, `BC-*` and `K-*` are covered
elsewhere. That is 108 sprites and 265 script files. The per-script list is in
[docs/progress/props-worlds-1-7.csv](../../progress/props-worlds-1-7.csv).

**Conventions**
- Citations are `src/as/<path>:<line>`.
- "f*N*" means frame *N* of the sprite's own timeline.
- "Pause-aware" means the sprite plays only while `_root.PauseGame == false`, and in some
  cases also while `playpause == false`. Otherwise it is stopped.
- Guesses are marked **(hypothesis)**. The repo has no display-list dump, so a prop's
  artwork is usually inferred from its code, its instance name and where it is placed.
- Layer model, `MoveAllPlats`, `StartClip` and `DoorTrasition`:
  [input-flow-audio.md §3, §5](../../engine/input-flow-audio.md).
- Placements and parameters come from `data/level_objects.csv`, as shown in the per-course
  manifests (`../<course>.md`).

**Excluded and already documented.** These sprites are named in `data/sprite_names.csv`, so
they are not in `props.md`:
- `SwingingShip` #2427 and its hidden helper child #2426: see
  [level-objects.md §6.12](../../engine/level-objects.md).
- `SinkingLavaPlatform` #4622: see level-objects.md §6.10.
- `BooKeyPickup` #4426 and `BowserKeyPickup` #2938: see level-objects.md §2.7.

These four sprites appear in 7-1/7-2/7-6/Castle, in worlds 5/7, in 4-5/4-7 and in C-5, but
they are not repeated here.

---

## 0. Shared families (described once)

### F1. Painting entrances
Sprites: 2645, 2839, 2855, 2873, 2890, 3003, 3030, 3098, 3158, 3163, 3214, 3218, 2484.

Each sprite has 100 frames, with a hidden `TriggerBox` `box` on f1
(`…/frame_1/PlaceObject2_864_*/… onClipEvent(load).as:2` sets `_visible = false`). The f2
scripts are byte-identical except in 2484.

**f2 (entry check).** The player enters when all of these hold:
- `box.hitTest(Char.charClip.feet2)`;
- `Char.attack == false` and `Char.air == false`;
- `KeyUP()` is pressed, and neither `KeyLEFT` nor `KeyRIGHT`.

On entry the sprite sets `Char.attack = true`, `xspeed = 0` and `attackFrame = "Painting"`.
It then pins `_root.Camcenter = this` every frame and plays f3–f99, the dive-in animation
(`src/as/DefineSprite_2645/frame_2/DoAction.as:4-13`).

**f100** makes the course call. The painting→course mapping is already listed in
[input-flow-audio.md §5.3](../../engine/input-flow-audio.md):

| Sprite | Room | f100 call | Citation |
|---|---|---|---|
| 2645 | C-2 | `gotoCourseSelect(1)` | `src/as/DefineSprite_2645/frame_100/DoAction.as:1` |
| 2839 | C-2-2 | `gotoCourseSelect(2)` | `src/as/DefineSprite_2839/frame_100/DoAction.as:1` |
| 3003 | C-7 | `gotoCourseSelect(3)`; placement passes an unused `level=3` | `src/as/DefineSprite_3003/frame_100/DoAction.as:1` |
| 3030 | C-8 | `gotoCourseSelect(4)` | `src/as/DefineSprite_3030/frame_100/DoAction.as:1` |
| 3158 | C-10 | `gotoCourseSelect(5)` | `src/as/DefineSprite_3158/frame_100/DoAction.as:1` |
| 3163 | C-10 | `gotoCourseSelect(6)` | `src/as/DefineSprite_3163/frame_100/DoAction.as:1` |
| 3218 | C-12 | `gotoCourseSelect(7)` | `src/as/DefineSprite_3218/frame_100/DoAction.as:1` |
| 2855 | C-3 | `gotoMiniCourseSelect(1)` (Shifting Sand Land) | `src/as/DefineSprite_2855/frame_100/DoAction.as:1` |
| 3098 | C-8 | `gotoMiniCourseSelect(2)` (Wet-Dry World) | `src/as/DefineSprite_3098/frame_100/DoAction.as:1` |
| 3214 | C-12 (inside wrapper 3213) | `gotoMiniCourseSelect(3)` (Tick-Tock Clock) | `src/as/DefineSprite_3214/frame_100/DoAction.as:1` |
| 2873 | C-3-2 | `Starnamenum = 45`, `Fluddpow = ""`, `Restartcoins()`, `StartNewCourse("9-02", true, "Fromwhite")` | `src/as/DefineSprite_2873/frame_100/DoAction.as:1-4` |
| 2890 | C-4 (×3, params `num=0/1/1`) | `StartLevelDesigner(num)`. `num` is ignored by the function | `src/as/DefineSprite_2890/frame_100/DoAction.as:1` |
| 2484 | C-1 | `Starnamenum = 44`, `Fluddpow = ""`, `Restartcoins()`, `StartNewCourse("9-01", true, "Fromwhite")` | `src/as/DefineSprite_2484/frame_100/DoAction.as:1-4` |

**2484 differs on f2** (`src/as/DefineSprite_2484/frame_2/DoAction.as:4-9`):
- It also requires `TotalStars >= 1`.
- It has **no** `air == false` test.
- It does **not** pin the camera.

In 2890 the script sits on f1, not f2 (`src/as/DefineSprite_2890/frame_1/DoAction.as:1-15`).

### F2. SlingStar track clips and their rider (2430 + 2431, 4290, 4664, 5106, 3251)
`SlingStarBackGFX` (see [level-objects.md §5.2](../../engine/level-objects.md)) has a
`trackclip` parameter. On launch it calls `_root.Course.BackGFX[trackclip].play()`
(`src/as/DefineSprite_2187_SlingStarBackGFX/frame_16/DoAction.as:2-5`). Every in-scope
SlingStar that uses `trackclip = "sst1"` also has `xblast = yblast = 0`. These are in Castle,
3-3, 5-1, 6-5 and C-13 (for example
`src/as/DefineSprite_4292_3-3BackGFX/frame_1/PlaceObject2_2187_SlingStarBackGFX_492/CLIPACTIONRECORD onClipEvent(load).as:2-4`).
All of Mario's motion therefore comes from the track.

**Track clip (`sst1`).**
- f1: `_visible = false; stop()`.
- f2: pause-aware `play()`/`stop()`.
- The last frame clears `onEnterFrame`, so the clip falls back to f1 and can be reused
  (`src/as/DefineSprite_2431/frame_1/DoAction.as:1-2`, `frame_2/DoAction.as:1-10`,
  `frame_146/DoAction.as:1`).

**Rider 2430.** It is placed inside the tracks (also in 8-/9-/BC tracks outside this scope)
and runs every frame (`src/as/DefineSprite_2430/frame_1/DoAction.as`). Each frame it:
- sets `Char.charClip.frame.followpath = true` (`:13`). Mario's `SlingStar` sprite then holds
  its fling frame and cancels gravity (`src/as/DefineSprite_1501/frame_29/DoAction.as:1-17`);
- copies its `_rotation` to `Char._rotation` (`:32`);
- sets `Char.xspeed/yspeed` to its own per-frame delta (`:33-34`), so Mario keeps the
  momentum when the ride ends;
- eases Mario 1/10 of the way to its position (`_parent` + `_parent._parent` + own `_X/_Y`)
  (`:35-38`).

It also computes `accelx/accely`, which nothing reads (`:45-50`). The ride ends when the
tween removes 2430 from the track timeline **(hypothesis: it is absent on f1 and on the last
frames)**.

### F3. Carpet / moving-platform track hosts (4250, 5146, 5148, 5183, 5213, 5216, 5226, 7191)
Each host is a long motion tween that carries a "driver" child:
- 4249 (out of scope): `RainbowCarpetPL` on BPlatforms;
- 5182: `CustomMovingPL` on Platforms;
- 7190: `M3-2CarpetPLGround` on Platforms.

The driver writes `_parent.landedon` every frame
(`src/as/DefineSprite_5182/frame_2/DoAction.as:52,62`).

**Host script** (`src/as/DefineSprite_5146/frame_1/DoAction.as:1-21`):
- f1: `stop`, with `played = false`.
- Once `landedon && Char.yspeed >= -3`, it sets `played = true` and plays, pause- and
  playpause-aware.
- At the end, 5146/5148/5183/5213/5226/7191 do `gotoAndStop(1)`. Because `played` is never
  reset, the next frame plays again, so after the first ride the carpet keeps cycling.
- 4250 has no end script and simply loops (`src/as/DefineSprite_4250/frame_1/DoAction.as:8-15`).
  It also omits the `yspeed >= -3` check.
- 5216 ends with `stop(); onEnterFrame = null` (`src/as/DefineSprite_5216/frame_130/DoAction.as:1-2`),
  a one-shot ride that stays at its end.

| Host | Course | Frames | End | Driver |
|---|---|---:|---|---|
| 4250 | 3-5 | 1109 | loops | 4249 |
| 5146 | 7-1 | 1630 | `gotoAndStop(1)` (`frame_1630/DoAction.as:1`) | 4249 |
| 5148 | 7-1 | 889 | `gotoAndStop(1)` (`frame_889/DoAction.as:1`) | 4249 |
| 5183 | 7-2 | 731 | `gotoAndStop(1)` (`frame_731/DoAction.as:1`) | 5182 |
| 5213 | 7-3 | 1429 | `gotoAndStop(1)` (`frame_1429/DoAction.as:1`) | 4249 |
| 5216 | 7-3 | 130 | one-shot | 4249 |
| 5226 | 7-4 | 1284 | `gotoAndStop(1)` (`frame_1284/DoAction.as:1`) | 4249 |
| 7191 | M3-2 | 450 | `gotoAndStop(1)` (`frame_450/DoAction.as:1`) | 7190 |

**Drivers.** 5182 and 7190 are copies of 4249, and differ only as follows:
- **Proxy:** 5182 attaches `CustomMovingPL` and 7190 attaches `M3-2CarpetPLGround`, both on
  Platforms (`src/as/DefineSprite_5182/frame_2/DoAction.as:10-15`,
  `src/as/DefineSprite_7190/frame_2/DoAction.as:10-15`).
- **5182's existence test** still looks up `"RainbowCarpetPL"` in Platforms (`:10`), but
  `_parent.exists` guards anyway.
- **Riding (5182):** Mario is carried by `diffx + accelx`, `diffy`. While riding, his
  `xspeed` gets `groundFriction(xspeed, 0.3, 1.1)` (`:40-42`), and he is nudged up if
  embedded (`:43-46`).
- **Landing (both drivers):** subtracts `diffx` from his `xspeed`.
- **Leaving (both drivers):** gives him `+diffx` and `+diffy/2` (`:47-60`).
- **7190** has no friction line. It adds 1 px of downward carry when the carpet descends
  (`src/as/DefineSprite_7190/frame_2/DoAction.as:42-45`).

### F4. Switch-timed platforms ("Tick" timers): 4837/4842 (5-5), 7116/7130 (M2-3), 7071 (M2-1), 5196 (7-2)
A `SwitchClip` ([level-objects.md §3.2](../../engine/level-objects.md)) either sets
`BackGFX.SwitchPL = true` or advances a named clip. The prop then:
- fades in (+20 alpha/f);
- ticks with `"Tick"` on `Mariosound` every `wait` frames;
- speeds up the ticks after 50% / 75% / 90% of `duration` (`wait` 16/8/4), dropping alpha to
  60 then 40;
- after `duration`, fades out (−10/f), clears the flag and goes back one frame.

| Sprite | Course | Trigger | `duration` / first `wait` | Collision | Pause-aware | Citation |
|---|---|---|---|---|---|---|
| 4837 | 5-5 BackGFX | `_parent.SwitchPL` | 640 / 64 | 4842 shows f1 while `BackGFX.SwitchPL`, else f2 | yes | `src/as/DefineSprite_4837/frame_1/DoAction.as:2-12`, `frame_2/DoAction.as:1-45`; `src/as/DefineSprite_4842/frame_1/DoAction.as:3-10` |
| 7116 | M2-3 BackGFX | `_parent.SwitchPL` | `durations` 1000 / 32 | 7130 (identical to 4842) | yes | `src/as/DefineSprite_7116/frame_1/DoAction.as:1-12`, `frame_2/DoAction.as:5-45`; `src/as/DefineSprite_7130/frame_1/DoAction.as:3-10` |
| 7071 | M2-1 BackGFX, instance `M2-1-SPL1I` | SwitchClip calls `nextFrame()` (`src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject2_3114_SwitchClip_114/CLIPACTIONRECORD onClipEvent(load).as:4`) | 320 / 32 | attaches library `M2-1-SPL1` into Platforms on f2 and removes it at the end | **no** | `src/as/DefineSprite_7071/frame_1/DoAction.as:1-6`, `frame_2/DoAction.as:1-4,10-46` |
| 5196 | 7-2, instance `traingles` in BackGFX and in Platforms (the Platforms copy has `sound=true`) | SwitchClip plays both (`src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_3114_SwitchClip_42/CLIPACTIONRECORD onClipEvent(load).as:4-5`) | 800 / 32 | the Platforms copy is the collision | **no** | `src/as/DefineSprite_5196/frame_10/DoAction.as:1-49`, `frame_14/DoAction.as:1` |

**5196 differs from the others:**
- f1 `stop()`. The switch plays f2–f10, the "extend" animation.
- f10 starts the timer. Ticks happen only when `sound == true`, so only the Platforms copy
  ticks.
- At >75% and >90% it plays f12–f14, a blink loop, and f14 returns to f11.
- After 800 frames it steps back with `prevFrame()` (from f9 down) to f1, the retracted
  state.
- The switch re-arms when `BackGFX.traingles` is back on f1.
- The BackGFX copy (no `sound`) never blinks **(hypothesis: deliberate, so that only one copy
  ticks)**.

### F5. Cap-only reveal graphics: 3437 (Vanish cap), 4118 (Metal cap)
Each is a single frame (`src/as/DefineSprite_3437/frame_1/DoAction.as:1-17`,
`src/as/DefineSprite_4118/frame_1/DoAction.as:1-17`):
- It starts at `_alpha = 0` and eases `_alpha += (a - _alpha)/5`.
- When `_root.Invisible` (3437) or `_root.Metal` (4118) is true, the target `a` is set to 100.

The `if/else if` toggles `a` between 100 and 0 **every frame** while the cap is active: the
first branch is skipped once `a == 100`, and the `else if (a !== 0)` resets it. The alpha
therefore settles into a flicker between about 44 % and 56 % rather than 100 %. The fixed
point is `a0 = 0.64·a0 + 16`, so `a0 ≈ 44.4` and `a1 ≈ 55.6`. **(hypothesis: unintended, but
it reads as a "ghostly" hint.)**

`play()` does nothing, since the sprites have one frame.

Placements:
- 3437: FrontGFX of 2-5, 4-2, 6-5 (and K-1, 8-4, 9-03-2).
- 4118: BackGFX of 2-5, 5-3 (and 9-03-2).

They are visual only. **(hypothesis:)** they mark passages that the cap opens (vanish-cap
mesh walls, metal-cap underwater paths).

### F6. Rotating platforms: 4722 (5-2) and 5115 (6-5), with graphics 4713 / 5110
4722 (f2) and 5115 (f1) are the same code. Only the speed (`-0.5` vs `-1` deg/f) and the
script frame differ (`src/as/DefineSprite_4722/frame_2/DoAction.as:1-34`,
`src/as/DefineSprite_5115/frame_1/DoAction.as:1-34`).

**Per frame (pause/playpause-aware):**
- `_rotation += speed`.
- It computes how far Mario's point moves when rotated by `speed` around the platform centre
  (`xdiff`, `ydiff`, `:8-13`).
- If the clip itself `hitTest`s `(Char._x, Char._y+3)` (shape flag) and Mario is grounded,
  Mario is moved by that amount. Landing subtracts `xdiff` from his `xspeed`; leaving adds
  `xdiff`/`ydiff` (`:14-32`).

**Graphics:**
- 4722 is `Platforms.Wheel` in 5-2. Its art twin 4713 (BackGFX) copies
  `Platforms.Wheel._rotation` through its placement clip event
  (`src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_4713_5/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`).
  Its two children add a further −0.2 and −0.1 deg/f
  (`src/as/DefineSprite_4713/frame_1/PlaceObject2_4708_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:4`,
  `…/PlaceObject2_4710_4/…:4`).
- 5110 (6-5 FrontGFX) rotates −1 deg/f, pause-aware, matching 5115
  (`src/as/DefineSprite_5110/frame_1/DoAction.as:5`).

### F7. Water-refill zones: 4955, 4962, 5040 (identical code)
Within 1000 px (x) of the camera the sprite is visible. If it is not paused and
`this.hitTest(Char.charClip.body)` or the point `(Char._x, Char._y-15)` hits, it does
`_root.WaterAmount += 50` per frame (CharCode clamps it to `TotalWater`). Farther away it is
invisible (`src/as/DefineSprite_4955/frame_1/DoAction.as:3-17`).

Placements:
- 4955: FrontGFX of 6-1, 6-1-2, 6-4.
- 4962: 6-1-2 FrontGFX.
- 5040: 6-4 BackGFX.

**(hypothesis: waterfalls / streams that refill FLUDD.)**

### F8. Lava-level followers: 4859 (5-6 CamEdge), 4867 (5-6 Platforms), 4871 (5-6 Lava)
These three are identical: `_Y = _root.Course.FrontGFX.lava._y` every frame
(`src/as/DefineSprite_4859/frame_1/DoAction.as:3`). They keep the camera bound, the solid
mask and the lava mask aligned with the rising-lava graphic 4862 (see 5-6).

### F9. Twinkle groups: 2223, 2971, 2973 (identical), 2226
Each places sparkle sprite 2201 (12 frames, unscripted) with
`onClipEvent(load){ gotoAndPlay(random(8)+1); }`, which gives each sparkle a random phase
(`src/as/DefineSprite_2223/frame_1/PlaceObject2_2201_49/CLIPACTIONRECORD onClipEvent(load).as:2`).
- 2971 is nested in 2973 (C-O BackGFX).
- 2223 holds two sparkles plus 2222 (Castle).
- 2226 (Castle BackGFX) is a 2-frame wrapper. f1 does `gotoAndStop(1)`
  (`src/as/DefineSprite_2226/frame_1/DoAction.as:1`). Five sparkles sit on f2, which no
  script was found to reach (see open questions).

### F10. Pause-aware loops and plain `stop()` clips
- **`stop();` only:** 932 (King Boo art clip), 3213 (C-12 painting wrapper), 3912 (King
  Bob-omb art clip), 4590 (5-1), 6847 (M2-1 Platforms twin of the floating cannon). Example:
  `src/as/DefineSprite_4590/frame_1/DoAction.as:1`.
- **Pause-aware endless loop (`PauseGame` only):** 3629 (1-3 FrontGFX ×2), 3742 (King
  Bob-omb sub-clip). The two are identical (`src/as/DefineSprite_3629/frame_1/DoAction.as:1-11`).
- **Pause- and playpause-aware loop with an intro:**
  - 4184 (3-2 BackGFX, 271 f, loops back to label `repeat` = f22) and
    4941 (6-1-2 BackGFX, 221 f, `repeat` = f4). Their code matches; the labels differ.
  - Citations: `src/as/DefineSprite_4184/frame_1/DoAction.as:3-10`, `frame_271/DoAction.as:1-2`;
    `src/as/DefineSprite_4941/frame_221/DoAction.as:1-2`.
  - **(hypothesis: ambient background animations; the artwork is not identified.)**

---

## 1-3 — Bob-omb Battlefield ([manifest](../1-3.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 3629 | DecoLoopPaused | Pause-aware looping FrontGFX decoration (F10). It is placed twice, at (−1410,−312) and (−2409,−765), the second next to a `TippingLog`. The art is not known **(hypothesis: ambient animation)**. | 120 f | `src/as/DefineSprite_3629/frame_1/DoAction.as:1-11` |

## 1-4 — King Bob-omb ([manifest](../1-4.md))

The boss is documented in [bosses-cutscenes.md §3.5](../../engine/bosses-cutscenes.md):
controller 3913, art clip 3912 (labels `idle walk throw grab turn jump hurt defeated`). This
section adds detail for the sub-clips.

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 3913 | KingBobomb | Boss controller. It attaches the `KingBombombGround` proxy into Platforms (f2) and moves it with the body every frame. f3 is the intro trigger: Mario's `feet` on `box` while grounded, then `bosscinema`, the speech, the boss music, and `Edge`/`CamEdge` frame 2. f4 is the AI: walk 0.7 px/f, friction 0.7, gravity 0.5, crown stomp damage `MarioHit(1,30,5,±7,0)`, and hurt from `Course.Enemyhurt` probes. | `HP=3`, `tall=50`, `wide=35` | `src/as/DefineSprite_3913/frame_1/DoAction.as:1-3`, `frame_2/DoAction.as:1-2`, `frame_3/DoAction.as:8-41`, `frame_4/DoAction.as:115-185` |
| 3912 | KingBobombClip | Art clip with the 8 labelled states; f1 `stop()` (F10). | 8 f | `src/as/DefineSprite_3912/frame_1/DoAction.as:1` |
| 3742 | KingBobombIdleAnim | Pause-aware looping sub-animation inside 3912. Its code is identical to 3629 **(hypothesis: the `idle` or `defeated` pose)**. | 36 f | `src/as/DefineSprite_3742/frame_1/DoAction.as:1-11` |
| 3767 | KingBobombThrowAnim | `throw`. f26 attaches a `BombombCode` into BackGFX at the boss's position minus 27 px, with `xspeed = -xscale/8` (±12.5), `yspeed 1`, `tumble`, `tumblerot 45`, `exploding:true`, `explodetimer 0`. f45 sets `attack = false` and returns the clip to f1. | throw at f26 | `src/as/DefineSprite_3767/frame_26/DoAction.as:1`, `frame_45/DoAction.as:1-2` |
| 3811 | KingBobombGrabAnim | `grab`. f5 arms `fail = true`; if `box` touches `Char.charClip.body`, Mario becomes `grabbed`. f13 jumps to label `end` (f86) when nothing was caught. f15 freezes Mario (`none`). f63 throws him: `Dive`, `xspeed = -xscale/8`, `yspeed = -5`, `_y -= 25`, facing the boss's side. f85/f91 end the attack. | toss at f63 | `src/as/DefineSprite_3811/frame_5/DoAction.as:1-11`, `frame_13/DoAction.as:1-4`, `frame_63/DoAction.as:1-6` |
| 3822 | KingBobombTurnAnim | `turn`. f9 ends the attack and flips the boss's `_xscale`. | 9 f | `src/as/DefineSprite_3822/frame_9/DoAction.as:1-3` |
| 3839 | KingBobombJumpAnim | `jump`. f4 sets `yspeed = -6`. f6 waits for `yspeed > 2` (falling). f7 waits for `yspeed == 0` (landed). f9 spawns two `GroundShockwave` clips (±10 px, mirrored) plus `GroundShockwaveFGFX`/`BGFX`, and plays `"BowserStep"` on `bgsoundFX`. f14 ends the attack. | jump −6 | `src/as/DefineSprite_3839/frame_4/DoAction.as:1`, `frame_6/DoAction.as:4-6`, `frame_9/DoAction.as:1-8` |
| 3911 | KingBobombHurtAnim | `hurt`. f7 plays `"thwomp-1"`. f9 does `HP--`. At 0 it removes the ground proxy, writes `_root["coindata"+playingcourse][coinnum] = 1` (`coinnum` is never set on this boss, so the key is `"undefined"`), stops the controller, and goes to `fall`. f27 is the non-fatal return to idle. f39 plays `"thwomp-2"`, the defeat line, and after Z+5 f `"Explode9"`. f67 restores the 1-1 music, sets `kingBombdefeated`, and resets the edges. | 67 f | `src/as/DefineSprite_3911/frame_9/DoAction.as:1-8`, `frame_39/DoAction.as:2-33`, `frame_67/DoAction.as:3-10` |
| 3723 | KingBobombAntiMirror | Sets `_xscale = -_parent._parent._parent._xscale` when placed. It sits in sub-clips 3727, 3742, 3767, 3811, 3822, 3839 and 3911, so its world orientation stays fixed whichever way the boss faces **(hypothesis: an element that must not mirror, such as a highlight or a shadow)**. | — | `src/as/DefineSprite_3723/frame_1/DoAction.as:1` |
| 3524 | SpinningHeart | See 3-5 (shared). | | |

## 2-3 — Snowman's Land ([manifest](../2-3.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4044 | SlideBrakeBlock (hypothesis) | 150-frame pause-aware loop. Three copies are in BackGFX at x = 850/900/950, y −222, and three in Platforms (+3 px, `ground=true`). In the BackGFX copies (no `ground`), when `box` touches `Char.charClip.feet` while Mario is belly-sliding on the ground (`attack && attackFrame == "Dive" && !air`), it pushes him 3 px left and brakes him: `xspeed = xspeed*0.6 - 0.8`. The Platforms copies only animate the collision **(hypothesis: a moving snow or ice obstacle that stops belly-slides)**. | push −3 px/f; ×0.6, −0.8 | `src/as/DefineSprite_4044/frame_1/DoAction.as:6-13` |

## 2-5 — Inside the Igloo ([manifest](../2-5.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 3437 | VanishCapReveal | F5; FrontGFX. | `src/as/DefineSprite_3437/frame_1/DoAction.as:7-16` |
| 4118 | MetalCapReveal | F5; BackGFX. A `CodedSign` with `signmessage=metal` is nearby. | `src/as/DefineSprite_4118/frame_1/DoAction.as:7-16` |

## 3-2 — Hazy Maze Cave ([manifest](../3-2.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4184 | DecoIntroLoop | F10 loop with an intro (BackGFX at 2197,−545, next to StarCoin 17). | 271 f, `repeat`=22 | `src/as/DefineSprite_4184/frame_271/DoAction.as:1-2` |
| 4208 | StarnumTerrainSwitch | Platforms clip. It shows f2 instead of f1 when the selected star `_root.Starnum >= 3`, so the collision differs for stars 3–5. Its BackGFX twin 4200 has the same code (out of scope) **(hypothesis: water level or gate change per mission)**. | `Starnum >= 3` | `src/as/DefineSprite_4208/frame_1/DoAction.as:1-4` |

## 3-3 ([manifest](../3-3.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4290 | SlingStarTrack | F2 track `sst1`, identical to 2431. | 146 f | `src/as/DefineSprite_4290/frame_2/DoAction.as:1-10`, `frame_146/DoAction.as:1` |
| 2430 | SlingTrackRider | F2. | | `src/as/DefineSprite_2430/frame_1/DoAction.as:13-38` |

## 3-5 ([manifest](../3-5.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 3524 | SpinningHeart | Health heart, also in 1-4, 3-6, 5-7, M3-1 (and K-2 and several 8-x). Each frame it advances `speed` frames of its 91-frame cycle (f92 → f2) and sets `_xscale = sin((frame-1+22.5)·4°)·100`, a spin seen edge-on. When Mario's body newly touches `body` while grounded with `|xspeed| > 2`, `speed = round((speed-1)·0.5) + round(|2·xspeed|)`. While spinning it accumulates `count += speed`; each time `count > 24` it adds `hpcoincount += 5`, which CharCode converts to +1 HP (cap 8). `speed` decays by 0.2/f, with a final +5 when it reaches 1. | 1 turn / 90 f at rest; at xspeed 7 → speed 14 → about 65 f of spin | `src/as/DefineSprite_3524/frame_1/DoAction.as:11-45`, `frame_92/DoAction.as:1`; conversion `src/as/frame_3/DoAction.as:250-256` |
| 4250 | RainbowCarpetTrack | F3 host (driver 4249). Loops with no end script, and starts on any `landedon`. | 1109 f | `src/as/DefineSprite_4250/frame_1/DoAction.as:8-15` |

## 3-6 ([manifest](../3-6.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4318 | ToxicHazeZone | 2-frame FrontGFX sprite. It has hidden `box` children (4315) and four green `WaterSurface` (#827) children. While `box` hit-tests the point `(Char._x, Char._y-7)` and Mario is not Metal, it resets `Char.fallcount` and counts frames. Every 49 frames it plays `"sound - Drain"` and takes `CharHP -= 1`; at HP ≤ 0 Mario goes to `attackFrame = "Drown"`. Leaving resets the counter. The intended slowdown lines target the misspelt `_root.Coure.Char`, so they do nothing, and the empty `if (hit…) {}` blocks are leftovers of the 3-3 music-switch code. | 1 HP / 49 f; surfaces: `WaterLength` 50/1765/1250/542, `polygons` 12/54/24/21, colour (111,221,0), `waterstength 0.1` | `src/as/DefineSprite_4318/frame_1/DoAction.as:7-44`; `…/frame_2/PlaceObject2_827_2/CLIPACTIONRECORD onClipEvent(load).as:2-8` |
| 3524 | SpinningHeart | See 3-5. | | |

## 4-2 ([manifest](../4-2.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 3437 | VanishCapReveal | F5. | `src/as/DefineSprite_3437/frame_1/DoAction.as:7-16` |

## 4-9 ([manifest](../4-9.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4518 | LibraryBookTrapdoor | FrontGFX instance `book`, 48 frames. It is started by the 4-9 BackGFX trigger `warp1` (Mario's feet), which zeroes his speed and calls `FrontGFX.book.play()` (`src/as/DefineSprite_4498_4-9BackGFX/frame_3/DoAction.as:5-10`). f2: `playpause = true`, pulls Mario's x toward the book (1/5 per frame). f9 stops pulling. f21: `playpause = false`, Mario frozen (`none`). f22: `"BowserStep"` thud, played on `bgsong`. f36: `Blackout()`. f48: `Fluddpow = "R"` (rocket nozzle), `StopBGsong`, `changecourse("StarIn","4-11",0,0,0,0,true)`. This is the entry to "Secret of the Library". | 48 f | `src/as/DefineSprite_4518/frame_2/DoAction.as:1-5`, `frame_21/DoAction.as:1-3`, `frame_22/DoAction.as:1-4`, `frame_36/DoAction.as:1`, `frame_48/DoAction.as:1-3` |

## 4-10 — King Boo ([manifest](../4-10.md))

The boss is documented in [bosses-cutscenes.md §3.6](../../engine/bosses-cutscenes.md):
controller 933, art clip 932 with labels `shine hurt defeated move turn none`. This section
adds the sub-clip timelines.

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 933 | KingBooCode | Controller (`HP=3`). Ram damage happens only when both windows are open and `|xspeed| > 7`. Alpha is `openWindows·45+10`. Movement is a sinusoidal drift toward Mario with damping 0.8, and `movedir` is set from `yspeed` (±0.7). | | `src/as/DefineSprite_933/frame_1/DoAction.as:1-17`, `frame_3/DoAction.as:18-124` |
| 932 | KingBooClip | Art clip; f1 `stop()`. | 6 labels | `src/as/DefineSprite_932/frame_1/DoAction.as:1` |
| 903 | KingBooIntroAnim | `shine`. f1–29 loop until `box` touches Mario's body; then Mario is knocked into `Dive` (xspeed −15, yspeed −7), the BGM stops, and it plays from label `play` (f30). Camera is pinned on Boo. f44: `"Boo"` laugh and `BackGFX.gotoAndStop(3)`. f50: zoom out (`CameraZoom -= 10` per frame). f70: `playpause`, camera to window `w2`. f96: `w2.play()`, screen filter +4/f. f101: filter 24. f116: camera `w1`. f145: `w1.play()`, filter +4/f. f151: filter 50. f165: camera back on Boo. f190: Boo fades (−5/f). f200: `playpause = false`, `Camcenter = "none"`, `StartBossMusic()`. f210: alpha 10, `attack = false` (fight starts). | 210 f | `src/as/DefineSprite_903/frame_1/DoAction.as:3-16`, `frame_44/DoAction.as:1-6`, `frame_50/DoAction.as:4`, `frame_96/DoAction.as:1-4`, `frame_145/DoAction.as:1-4`, `frame_200/DoAction.as:1-3`, `frame_210/DoAction.as:1-2` |
| 908 | KingBooHurtAnim | `hurt`. f12 relocates Boo: `_x /= 3` then `± random(300)`. f21: `playpause`, camera on Boo. f38: `"Boo"`. f45: both windows `gotoAndPlay(12)` (they close), filter +5/f. f55: filter 50. f60: Boo fades, and `Course.FrontGFX` goes to frame 1/2/3 for HP 3 (or ≤ 0) / 2 / 1. f77: playpause off, alpha 10. f80: `attack = false`. | FrontGFX frame per HP | `src/as/DefineSprite_908/frame_12/DoAction.as:1-2`, `frame_45/DoAction.as:1-11`, `frame_60/DoAction.as:14-25`, `frame_77/DoAction.as:1-3` |
| 910 | KingBooDefeatAnim | `defeated`. f11: FrontGFX f1, `playpause`, `StopBGsong`. f24/46/48/52: `"Boo"`. f77: `PlayBGSong(_root["4-1Music"])` and `SongRepeat`. f80: `kingBoodefeated = true`, `Char.attack = false`, stop. | | `src/as/DefineSprite_910/frame_11/DoAction.as:1-3`, `frame_77/DoAction.as:1-3`, `frame_80/DoAction.as:1-4` |
| 920 | KingBooMoveAnim | `move` state. Shows sub-label `up`/`down`/`none` = `_parent._parent.movedir`. | labels 2–4 | `src/as/DefineSprite_920/frame_1/DoAction.as:1` |
| 915 / 918 / 919 | KingBooMoveUp / MoveDown / MoveNone | Each holds its pose until `movedir` (three levels up) changes, then plays a transition. The last frame (f5, f5, f3) sends 920 to the new `movedir`. | | `src/as/DefineSprite_915/frame_1/DoAction.as:4-7`, `frame_5/DoAction.as:1`; `src/as/DefineSprite_918/frame_1/DoAction.as:4`; `src/as/DefineSprite_919/frame_1/DoAction.as:4`, `frame_3/DoAction.as:1` |
| 931 | KingBooTurnAnim | `turn`. f15: `attack = false`, shifts x by `xscale/100`, flips `_xscale`. | 15 f | `src/as/DefineSprite_931/frame_15/DoAction.as:1-3` |
| 4528 | KingBooWindow | Instances `w1` (−1538,−308) and `w2` (462,−309) in BackGFX. 20 frames: f1 `stop` (closed). `play()` runs the opening, and the window stays open on f11 (`stop`). `gotoAndPlay(12)` runs the closing and wraps to f1. The boss treats frames 2–11 as "open". | open = f2–11 | `src/as/DefineSprite_4528/frame_1/DoAction.as:1`, `frame_11/DoAction.as:1` |

## 4-11 — Secret of the Library ([manifest](../4-11.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4570 | FlippingBookPlatform | Two copies in BackGFX (rotated 180°, `Xscale=-100`), 167 frames. f1 attaches the `BookGround` proxy into Platforms. It passes MovingGreenPlatform-style motion parameters (`DirectionX`, `distanceX`, …) that the placements never set, a leftover from a copy. Each frame (pause/playpause-aware) the proxy shows `current frame + offset`. `offset = 160` while Mario's point is in `box`, and returns to 0 after 10 frames outside it. Touching the proxy or `box` sets `varplay` and starts the animation. While it plays, `box2` pushes a grounded Mario: on frames 2–70 `xspeed = xspeed·0.7 - Xscale/30`; on frames ≥ 123 `xspeed = xspeed·0.7 + Xscale/50`. f167 resets to f2 and waits. **(hypothesis: a giant book whose page flips and throws Mario)** | push ±3.33 / ±2 px/f | `src/as/DefineSprite_4570/frame_1/DoAction.as:8,16-58`, `frame_167/DoAction.as:1-2` |

## 5-1 — Lethal Lava Land ([manifest](../5-1.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4677 | BobombCannonEmitter | Three copies at x 1045 in BackGFX **f3**, the star-1 variant of the layer, which `gotoAndStop(Starnum+2)` selects (`src/as/DefineSprite_4678_5-1BackGFX/frame_3/DoAction.as:65`). It loops over 200 frames. On f51 and f145, if within 1500 px (x and y) of the camera, it attaches `ExplodeBomb-ombCode` ([enemies-objects.md §2.3](../../engine/enemies-objects.md)) into BackGFX: on f51 at (+50, 0) with `xspeed 10..14`, `yspeed -2..-5`; on f145 at (+50, −20) with `xspeed 12..16`, `yspeed -7..-14`. It is not pause-aware. A Toad there says the cannons stop "because the War ended" on other stars. | 2 bombs / 200 f | `src/as/DefineSprite_4677/frame_51/DoAction.as:1-3`, `frame_145/DoAction.as:1-3` |
| 4664 | SlingStarTrack | F2 track. f72 clears `onEnterFrame` and `gotoAndStop(1)`. | 72 f | `src/as/DefineSprite_4664/frame_72/DoAction.as:1-2` |
| 2430 | SlingTrackRider | F2. | | |
| 4684 | GearSpinnerDeco | FrontGFX decoration that rotates children `a`/`b`/`c`/`d` by +1, −0.9, −1.1 and +1 deg/f. It is not pause-aware, and has a stray `0.4;` statement. | | `src/as/DefineSprite_4684/frame_1/DoAction.as:3-7` |
| 4690 | LavaBubbleEmitter | FrontGFX, placed with `size=4568`, `rate=7`, `Yheight=100`, `speed=1`. Every `rate+1` frames it attaches a `LavaBubble` at y 0, 20 % scale, `speed = 1 + random·speed`. The x alternates between the left half (`1..size/2`) and the right half of `size`. The first bubble goes right, because `th` starts undefined. Defaults: size 100, rate 50, Yheight 100, speed 1. | 1 bubble / 8 f over 4568 px | `src/as/DefineSprite_4690/frame_1/DoAction.as:1-16`, `frame_3/DoAction.as:6-21` |
| 4590 | StopClip | `stop()` only (F10). | | `src/as/DefineSprite_4590/frame_1/DoAction.as:1` |

## 5-2 ([manifest](../5-2.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 4722 | RotatingWheelPL | F6, instance `Platforms.Wheel`, −0.5 deg/f, carries Mario. | `src/as/DefineSprite_4722/frame_2/DoAction.as:2-31` |
| 4713 | WheelGFX | F6. Copies `Wheel._rotation`; children spin −0.2 and −0.1 deg/f on top of that. | `src/as/DefineSprite_4713/frame_1/PlaceObject2_4708_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5` |

## 5-3 ([manifest](../5-3.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 4118 | MetalCapReveal | F5. | `src/as/DefineSprite_4118/frame_1/DoAction.as:7-16` |

## 5-4 — volcano ([manifest](../5-4.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4786 | VolcanoEruptionCutscene | BackGFX, 98 frames, label `End` = f98. **f1:** if `L5VolErupt` (set when Mario takes the 5-6 exit `warp1`, `src/as/DefineSprite_4857_5-6BackGFX/frame_3/DoAction.as:9-11`), it clears `L5VolStar` and plays. Otherwise it clears `L5VolErupt`, then either jumps to `End` (if `L5VolStar`) or stops. **f2:** `FrontGFX.nextFrame()`, launches Mario with `yspeed = -17`, and every frame forces `PauseGame = false` and `Controll = false` while spawning `5-4VolFire1..4` into FrontGFX at x −100..150, y −730..−755. A fire (type 1–4) spawns whenever the tick counter passes 5, plus a type 1–2 fire on the first tick. Ticks advance by 3/2/1 per frame at quality HIGH-BEST/MEDIUM/LOW. **f97:** waits for Mario to land, then sets `L5VolStar = true` and `L5VolErupt = false`. After that, fire continues but the script stops forcing `PauseGame`/`Controll`. The star `ShineSpriteClip_161` appears once `L5VolStar` is set. Course select clears both flags. | `yspeed -17`; fire x −100..150 | `src/as/DefineSprite_4786/frame_1/DoAction.as:2-17`, `frame_2/DoAction.as:2-35`, `frame_97/DoAction.as:6-13`; `src/as/frame_11/DoAction.as:55-56` |
| 4774 | LavaPopUpHazard (hypothesis) | BackGFX, 32 frames, faces Mario (`_xscale` ±100). f15 (emerged) and f32 (hidden) form a state machine. f15: if Mario is ≥ 100 px away (x), play the retract (f16–32). f32: if he comes within 100 px, play the emerge (f1–15). In the emerged state, or while emerging close by, touching `body` with `Char.blink <= 0` does `MarioHit(2, 90, 0, ±3, 20, "none")` and, if `CharHP >= 0`, launches him with `yspeed ≤ -16` and `attackFrame = "Lava"` (burn jump). f1's first-run `gotoAndStop("end")` targets a label the sprite does not have, so the intended "start hidden" probably does not happen. | range 100 px; 2 damage | `src/as/DefineSprite_4774/frame_1/DoAction.as:1-5`, `frame_15/DoAction.as:4-36`, `frame_32/DoAction.as:4-35` |

## 5-5 — Inside the Volcano ([manifest](../5-5.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 4837 | SwitchPlatformTimer | F4. 640 f, first tick every 64 f; pause-aware. | `src/as/DefineSprite_4837/frame_2/DoAction.as:1-45` |
| 4842 | SwitchPlatformPL | F4 collision. f1 while `SwitchPL`, else f2. | `src/as/DefineSprite_4842/frame_1/DoAction.as:3-10` |

## 5-6 — rising lava ([manifest](../5-6.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 4862 | RisingLava | FrontGFX instance `lava` (bosses-cutscenes.md §3.7 mentions its boss music). **On load:** if `CharHP <= 0` it refills HP to 8 (respawn after death). **Every frame:** pins `BackGFX.StartClip._y = -50`, so respawn is at the bottom. **Counter:** `count` runs while `< 128` even when paused, then only unpaused. **f ≤ 96:** `Controll = false`, `PauseGame = false`; from count 33 the camera targets `BackGFX.Target1` (`Camspeed 15`, `MaxCamspeed 25`); at 32 `StopBGsong`. **97–128:** screen shake, `MoveAllPlats(±3,0)` alternating. **At 128:** `StartBossMusic()`, `Controll = true`, `Camcenter = "none"`. **After 128:** the lava rises by `0.3 - diff/100` px/f, where `diff = clamp(camY - lavaY, -1000, 0)` (0.3 to 10.3 px/f, faster when far below the camera), capped at `_y >= -1100`. | rise 0.3–10.3 px/f; top −1100 | `src/as/DefineSprite_4862/frame_1/DoAction.as:2-59` |
| 4859 / 4867 / 4871 | LavaLevelFollower | F8: CamEdge / Platforms / Lava masks follow `FrontGFX.lava._y`. | | `src/as/DefineSprite_4859/frame_1/DoAction.as:3` |

## 5-7 ([manifest](../5-7.md))

| Sprite | Proposed name | Summary |
|---|---|---|
| 3524 | SpinningHeart | See 3-5. |

## 6-1, 6-1-2, 6-4 — Tall Tall Mountain ([6-1](../6-1.md), [6-1-2](../6-1-2.md), [6-4](../6-4.md))

| Sprite | Courses | Proposed name | Summary | Citations |
|---|---|---|---|---|
| 4955 | 6-1, 6-1-2, 6-4 (FrontGFX) | WaterRefillZone | F7: +50 water/f. | `src/as/DefineSprite_4955/frame_1/DoAction.as:3-17` |
| 4962 | 6-1-2 FrontGFX | WaterRefillZone | F7 (identical). | `src/as/DefineSprite_4962/frame_1/DoAction.as:3-17` |
| 5040 | 6-4 BackGFX | WaterRefillZone | F7 (identical). | `src/as/DefineSprite_5040/frame_1/DoAction.as:3-17` |
| 4941 | 6-1-2 BackGFX | DecoIntroLoop | F10 (same code as 4184; 221 f, `repeat` = f4). | `src/as/DefineSprite_4941/frame_1/DoAction.as:3-10`, `frame_221/DoAction.as:1-2` |

## 6-3 ([manifest](../6-3.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 5083 | DecoRandomScaleStart | Eight copies in FrontGFX at y ≈ −610..−628. f1–16 play once. f17 installs a pause-aware loop that also freezes while Mario is in the `Star` state, then jumps ahead `random(40)` frames. f66 sets a random 80–119 % uniform scale for each cycle. This is close to the curated `DecoRandomScale` 5084, but 5083 rescales each loop and starts at a random phase **(hypothesis: ambient particles such as clouds or flowers)**. | `src/as/DefineSprite_5083/frame_17/DoAction.as:3-19`, `frame_66/DoAction.as:1-2` |

## 6-5 — Secret of the Mountainside ([manifest](../6-5.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 5106 | SlingStarTrack | F2 track, 116 f. On its last frame it sets `_root.PowerTimer = 1`, which ends the near-infinite Wing Cap this course hands out (`PowerTimer = 6.4e10`, `src/as/DefineSprite_5108_6-5BackGFX/frame_1/PlaceObject2_2301_1402/CLIPACTIONRECORD onClipEvent(load).as:4-5`). | `src/as/DefineSprite_5106/frame_116/DoAction.as:1-2` |
| 2430 | SlingTrackRider | F2. | |
| 5115 | RotatingDiskPL | F6, −1 deg/f, carries Mario. | `src/as/DefineSprite_5115/frame_1/DoAction.as:2-32` |
| 5110 | RotatingDiskGFX | F6, −1 deg/f, pause-aware. | `src/as/DefineSprite_5110/frame_1/DoAction.as:3-6` |
| 3437 | VanishCapReveal | F5. | `src/as/DefineSprite_3437/frame_1/DoAction.as:7-16` |

## 7-1, 7-3, 7-4 — Rainbow Ride carpets ([7-1](../7-1.md), [7-3](../7-3.md), [7-4](../7-4.md))

| Sprite | Course | Proposed name | Summary | Citations |
|---|---|---|---|---|
| 5146 | 7-1 | RainbowCarpetTrack | F3, 1630 f. | `src/as/DefineSprite_5146/frame_1/DoAction.as:8-15`, `frame_1630/DoAction.as:1` |
| 5148 | 7-1 | RainbowCarpetTrack | F3, 889 f. | `src/as/DefineSprite_5148/frame_889/DoAction.as:1` |
| 5213 | 7-3 | RainbowCarpetTrack | F3, 1429 f. | `src/as/DefineSprite_5213/frame_1429/DoAction.as:1` |
| 5216 | 7-3 | RainbowCarpetTrackOnce | F3, 130 f, one-shot. | `src/as/DefineSprite_5216/frame_130/DoAction.as:1-2` |
| 5226 | 7-4 | RainbowCarpetTrack | F3, 1284 f. | `src/as/DefineSprite_5226/frame_1284/DoAction.as:1` |

## 7-2 ([manifest](../7-2.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 5183 | CustomCarpetTrack | F3 host, 731 f. | `src/as/DefineSprite_5183/frame_731/DoAction.as:1` |
| 5182 | CustomCarpetDriver | F3 driver (`CustomMovingPL`, ground friction while riding). | `src/as/DefineSprite_5182/frame_2/DoAction.as:10-78` |
| 5196 | TriangleSwitchPlatforms | F4, instance `traingles` in BackGFX and Platforms. 800 f, ticks only on the `sound=true` copy. | `src/as/DefineSprite_5196/frame_10/DoAction.as:1-49` |
| 2446 | Star41GateGFX | See Castle (shared). It also sits in 7-2 FrontGFX. | `src/as/DefineSprite_2446/frame_1/DoAction.as:1-3` |

## Castle — grounds ([manifest](../Castle.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 2222 | CastleStarGlow (hypothesis) | 3 frames selected by `_root.BGquality` (LOW/MEDIUM/HIGH → f1/f2/f3). On MEDIUM, child `s` scales to `TotalStars·100/64/2 + 25` %, rotates +2°/f and has alpha `(TotalStars·100/64+25)/1.5+40`. On MEDIUM and HIGH, child `st` scales to `(TotalStars/2+68)/2` %. f1 then does `s.swapDepths(0); s.removeMovieClip()`, so the f1 copy of `s` is deleted before it is ever animated. The same `s`/`st` star-count scaling is in `C-4FrontGFX` (`src/as/DefineSprite_2902_C-4FrontGFX/frame_2/DoAction.as:1-5`): a glow that grows with the star total. Nested in 2223. | 64 stars = full size | `src/as/DefineSprite_2222/frame_1/DoAction.as:3-29` |
| 2223 | CastleTwinkleGroup | F9 (two sparkles plus 2222). | | `src/as/DefineSprite_2223/frame_1/PlaceObject2_2201_49/CLIPACTIONRECORD onClipEvent(load).as:2` |
| 2226 | CastleTwinkleField | F9. f1 `gotoAndStop(1)`; five sparkles on f2. | | `src/as/DefineSprite_2226/frame_1/DoAction.as:1` |
| 2431 | SlingStarTrack | F2 track `sst1` for the SlingStar on BackGFX f4; 146 f. | | `src/as/DefineSprite_2431/frame_2/DoAction.as:1-10`, `frame_146/DoAction.as:1` |
| 2430 | SlingTrackRider | F2. | | |
| 2446 | Star41GateGFX | FrontGFX (Castle and 7-2). Stops on f1 if `Star[41]` is set (the "Outskirts of Castle Grounds" tutorial-2 star); otherwise it advances to f2 and stops. | | `src/as/DefineSprite_2446/frame_1/DoAction.as:1-4`, `frame_2/DoAction.as:1` |
| 2453 | Star41GatePL | CastlePlatforms twin of 2446 (identical code), so the collision follows the same star **(hypothesis: a barrier on the grounds that changes after tutorial 2)**. | | `src/as/DefineSprite_2453/frame_1/DoAction.as:1-4` |

## C-1 — Main Hall ([manifest](../C-1.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 2584 | MainHallProgressOverlay | FrontGFX, 8 frames, re-evaluated every frame: `BowserKey2` or `CheatCastleUnlock` → f8; `BowserKey1` → f7; `TotalStars >= 8` → f6; `>= 5` → f5; `>= 3` → f4; `>= 2` → f3; `== 1` → f2; else f1. The thresholds match the C-1 door locks ([level-objects.md §4.5](../../engine/level-objects.md): 1, 2, 3, 5, 8 stars, the Bowser keys) **(hypothesis: shows which doors are unlocked)**. | 1/2/3/5/8 stars | `src/as/DefineSprite_2584/frame_1/DoAction.as:3-34` |
| 2578 | StarCoinDoorOverlay | Inside 2584. Goes to f2 when `TotalStarCoins >= 5` or `CheatCastleUnlock`, the same condition as the C-4 LockableDoor. | 5 star coins | `src/as/DefineSprite_2578/frame_1/DoAction.as:1-8` |
| 2484 | PaintingSecretMushroom | F1. Enters 9-01 (star 44); needs ≥ 1 star. | | `src/as/DefineSprite_2484/frame_2/DoAction.as:4-9`, `frame_100/DoAction.as:1-4` |

## C-2, C-2-2, C-3, C-3-2, C-7, C-8, C-10, C-12 — painting rooms

| Sprite | Room | Proposed name | Summary |
|---|---|---|---|
| 2645 | C-2 | PaintingCourse1 | F1 |
| 2839 | C-2-2 | PaintingCourse2 | F1 |
| 2855 | C-3 | PaintingMini1 | F1 |
| 2873 | C-3-2 | PaintingTropicalIsland | F1 (9-02, star 45) |
| 3003 | C-7 | PaintingCourse3 | F1 |
| 3030 | C-8 | PaintingCourse4 | F1 |
| 3098 | C-8 | PaintingMini2 | F1 |
| 3158 | C-10 | PaintingCourse5 | F1 |
| 3163 | C-10 | PaintingCourse6 | F1 |
| 3213 | C-12 | PaintingWrapper | `stop()` wrapper around 3214 (`src/as/DefineSprite_3213/frame_1/DoAction.as:1`) |
| 3214 | C-12 | PaintingMini3 | F1 |
| 3218 | C-12 | PaintingCourse7 | F1 |

## C-4 / C-4H ([C-4](../C-4.md), [C-4H](../C-4H.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 2890 | PaintingLevelDesigner | F1. Three copies (`num` 0/1/1) call `StartLevelDesigner(num)`. | `src/as/DefineSprite_2890/frame_1/DoAction.as:4-13`, `frame_100/DoAction.as:1` |
| 2898 | TutorialGateCover | C-4 FrontGFX. Hidden if `Star[39]` (Mushroom Kingdom tutorial star) is already set. Otherwise it waits and fades out at −5 alpha/f as soon as the star is set. In the same rooms, Toad "Eddie" asks for the Shine Sprite while `Star[39] == false` **(hypothesis: covers part of the room until the tutorial is done)**. | `src/as/DefineSprite_2898/frame_1/DoAction.as:1-18` |
| 3135 | TutorialGateCoverC4H | C-4H FrontGFX. Invisible when `Star[39]`; f2 `stop()`. | `src/as/DefineSprite_3135/frame_1/DoAction.as:1-3`, `frame_2/DoAction.as:1` |

## C-5 — Bowser trapdoor room ([manifest](../C-5.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 2936 | PeachBowserPortrait | Also in C-13. Child `peach` gets alpha `clamp(2·|dx| - 70, 0, 100)`, where `dx` is Mario's horizontal distance. Peach is fully visible from 85 px away and gone within 35 px, revealing what is behind her. This is the SM64 portrait that turns into Bowser. | 35–85 px | `src/as/DefineSprite_2936/frame_1/DoAction.as:3-8` |
| 2929 | TrapdoorGFX | BackGFX instance `trapdoorgfx`, 59 frames. The room's `box` (feet, grounded) plays it together with Platforms `trapdoor` (`src/as/DefineSprite_2939_C-5BackGFX/frame_2/DoAction.as:4-8`). f1: `stop`, or jump to the open state (f58) if `newstar` (returning with a Bowser key). f2: pause/playpause-aware. f57 clears `onEnterFrame` and plays on; f59 `prevFrame()` holds f58 (open). | open = f58 | `src/as/DefineSprite_2929/frame_1/DoAction.as:1-5`, `frame_57/DoAction.as:1-2`, `frame_59/DoAction.as:1` |
| 2950 | TrapdoorPL | C-5 Platforms instance `trapdoor`: the collision twin of 2929 with the same logic, 38 frames, open = f37. | open = f37 | `src/as/DefineSprite_2950/frame_1/DoAction.as:1-5`, `frame_38/DoAction.as:1` |

## C-13 — The Staircase ([manifest](../C-13.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 3251 | StaircaseLaunchTrack | F2 track `sst1` for C-13's SlingStar (`ss1`, blast 0). f31: forces `PauseGame = false` every frame and freezes Mario (`attack`, speed 0, `none`). f35: camera to `BackGFX.target1`. f60: `Maxzoomin = 250` and zoom +3/f up to 250. f65: `_root.BGCourse.BG.play()`. That background (`DefineSprite_3247_C-13BG`) later plays `FarBackground` (f160) and at f276 sets `Playinglevel = 8` and loads 8-1. f107: stops and fades BackGFX/FrontGFX by −5 alpha/f, holding zoom 250 on `target1`. This is the endless-staircase entry to course 8. | zoom 250 | `src/as/DefineSprite_3251/frame_31/DoAction.as:1-8`, `frame_60/DoAction.as:1-8`, `frame_65/DoAction.as:1`, `frame_107/DoAction.as:1-11` |
| 2430 | SlingTrackRider | F2. | | |
| 3255 / 3258 | BowserKey3GatePL / BowserKey3GateGFX | Platforms / FrontGFX. They show f2 unless `_root.BowserKey3` is set (then f1) **(hypothesis: a staircase blocker removed after the third Bowser fight)**. | | `src/as/DefineSprite_3255/frame_1/DoAction.as:1-5`, `src/as/DefineSprite_3258/frame_1/DoAction.as:1-5` |
| 3260 | BowserPlanRoomCover | FrontGFX cover for a hidden room. TriggerBoxes in `C-13BackGFX` f4 set `BackGFX.inroom`. When it becomes true: the cover fades out (−2 alpha/f), music `"BowserPlan-Intro/Repeat"` starts once, and `Course.Platforms` goes to f2. On leaving: it fades back in (+2/f), `"InsidetheCastleWalls"` resumes, and Platforms goes to f1. `AL()` (the fade step) is undefined until the first change. | ±2 alpha/f | `src/as/DefineSprite_3260/frame_1/DoAction.as:4-46` |
| 2936 | PeachBowserPortrait | See C-5. | | |

## C-O — Backyard ([manifest](../C-O.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 2973 | TwinkleGroup | F9 (holds 2971 and two sparkles). | `src/as/DefineSprite_2973/frame_1/PlaceObject2_2201_12/CLIPACTIONRECORD onClipEvent(load).as:2` |
| 2971 | TwinkleGroup | F9 (identical to 2973). | `src/as/DefineSprite_2971/frame_1/PlaceObject2_2201_14/CLIPACTIONRECORD onClipEvent(load).as:2` |

## GameOver

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 7279 | GameOverContinueBlock | GameOverFrontGFX, 30 frames. When Mario's `head` hits it while rising (`yspeed < 0`), it bounces him down (`yspeed = 3`) and plays. f10: `Blackout()`. f30: `CharLives = 4`, `ReturnToCastle()`. This is the only way out of the `GameOver` course (root frame 16). | `src/as/DefineSprite_7279/frame_1/DoAction.as:4-7`, `frame_10/DoAction.as:1`, `frame_30/DoAction.as:1-2` |

## LDTile (level designer)

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 9158 | LDOrangeSwitchBlockPL | Inside `LDTilePlatforms`. Shows f1 (solid) while `_root.OrangeBlockPLCount > 0`, else f2 (empty). It is the collision half of the orange switch block. Its graphic half is 8996 inside `LDTile` ([level-designer.md §4.2 "Switch block (182)"](../../engine/level-designer.md)), which confirms that doc's hypothesis that the collision follows the switch. | `src/as/DefineSprite_9158/frame_1/DoAction.as:4-11` |

## M1-2 — Shifting Sand Land ([manifest](../M1-2.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 7045 | ScrollingSandStrip | FrontGFX, ×2. Scrolls left by `speed` px/f and wraps every 48 px: `ty=2` → −1.1 (moves right), `ty=3` → 0.5, default 1. Not pause-aware **(hypothesis: flowing sand surface)**. | `src/as/DefineSprite_7045/frame_1/DoAction.as:2-30` |
| 7047 | ScrollingSandStrip32 | FrontGFX. Scrolls right 2 px/f with a 32-px wrap; not pause-aware. | `src/as/DefineSprite_7047/frame_1/DoAction.as:4-10` |

## M2-1 / M2-3 — Wet-Dry World ([M2-1](../M2-1.md), [M2-3](../M2-3.md))

| Sprite | Proposed name | Summary | Key numbers | Citations |
|---|---|---|---|---|
| 6834 | FloatingCannonBuoy | M2-1 BackGFX (also 9-03-2). Buoyancy: `yspeed *= 0.7`. If its point is in `Course.Water`, it counts how many of 7 probes (0..12 px above) are wet and applies `yspeed -= count/10`; otherwise `yspeed += 1`. It never sinks below its start `maxY`. It drives `BackGFX.cannon2._y` and `Platforms.cannon._y`, so the cannon floats with the variable water level. In the local `HitTest(ground, X, Y)`, the BPlatforms term tests the clip's own `_X/_Y` rather than the arguments **(hypothesis: harmless in practice)**. | probes 7×2 px | `src/as/DefineSprite_6834/frame_1/DoAction.as:1-35` |
| 6847 | StopClip | `stop()` only, M2-1/9-03-2 Platforms (F10). | | `src/as/DefineSprite_6847/frame_1/DoAction.as:1` |
| 7071 | SwitchPlatformSpawner | F4. Instance `M2-1-SPL1I`. 320 f, attaches and removes `M2-1-SPL1` in Platforms; not pause-aware. | 320 f | `src/as/DefineSprite_7071/frame_2/DoAction.as:1-46` |
| 7116 | SwitchPlatformTimer | F4 (M2-3), 1000 f. | | `src/as/DefineSprite_7116/frame_2/DoAction.as:5-45` |
| 7130 | SwitchPlatformPL | F4 collision (M2-3), identical to 4842. | | `src/as/DefineSprite_7130/frame_1/DoAction.as:3-10` |

## M3-1 / M3-2 — Tick-Tock Clock ([M3-1](../M3-1.md), [M3-2](../M3-2.md))

| Sprite | Proposed name | Summary | Citations |
|---|---|---|---|
| 3524 | SpinningHeart | See 3-5 (M3-1). | |
| 7191 | ClockCarpetTrack | F3 host, 450 f (M3-2). | `src/as/DefineSprite_7191/frame_1/DoAction.as:8-15`, `frame_450/DoAction.as:1` |
| 7190 | ClockCarpetDriver | F3 driver, `M3-2CarpetPLGround`; +1 px follow when descending. | `src/as/DefineSprite_7190/frame_2/DoAction.as:10-68` |

---

## Open questions

1. **2222:** f1 deletes child `s` (`swapDepths(0)` then `removeMovieClip`) before the MEDIUM
   branch can scale it (`src/as/DefineSprite_2222/frame_1/DoAction.as:28-29`). Does f2 place
   a fresh `s`, or is the MEDIUM star glow dead? This needs the display list.
2. **2226:** what moves it to f2 (five sparkles)? No script references it, and f1 only does
   `gotoAndStop(1)`.
3. **2446/2453:** what does the `Star[41]` gate change on the castle grounds, and why is
   2446 also in 7-2 FrontGFX?
4. **F5 (3437/4118):** the target-alpha toggle makes the reveal flicker around 50 % instead
   of reaching 100 %. Is this visible in play, and was it intended?
5. **4774:** `gotoAndStop("end")` names a label the sprite does not have
   (`data/frame_labels.csv` has none for 4774). Does the hazard start emerged, then?
6. **4044:** what is the 2-3 belly-slide brake: snow piles, a fence, or wind?
7. **4570:** what does the `BookGround` proxy look like at `frame+160`? The motion
   parameters it receives are never given.
8. **2430:** confirm that the rider is absent on the track's first and last frames, which
   is how the ride would release Mario.
9. **3911:** `coindata…[coinnum]` with `coinnum` undefined writes a key named `"undefined"`.
   Is it ever read?
10. **4862:** `count` increases even while paused until 128
    (`src/as/DefineSprite_4862/frame_1/DoAction.as:10-13`). Can the intro finish under the
    pause menu?
11. **Not pause-aware:** 4677 (bomb cannons), 5196 (triangles), 7071 (M2-1 platform),
    7045/7047 (sand) and 4684 (gears) keep running during pause. Is this deliberate?
12. **3723:** what is the anti-mirrored element in King Bob-omb's animations?
13. **3629, 4184, 4941, 5083:** the artwork of these ambient loops is unidentified.
14. **2898/3135:** what do the tutorial-gated covers hide in C-4 / C-4H?

## Proposed names

`char_id | name | evidence`

* `903 | KingBooIntroAnim | label shine of 932; Mario knock-back + windows w1/w2 opening + StartBossMusic (DefineSprite_903/frame_1:3-16, frame_200:3)`
* `908 | KingBooHurtAnim | label hurt; windows gotoAndPlay(12), FrontGFX frame per HP (DefineSprite_908/frame_45:1-2, frame_60:14-25)`
* `910 | KingBooDefeatAnim | label defeated; 4-1 music, kingBoodefeated = true (DefineSprite_910/frame_77, frame_80:1)`
* `915 | KingBooMoveUpAnim | waits for movedir !== "up", then sets 920 to movedir (frame_1:4, frame_5:1)`
* `918 | KingBooMoveDownAnim | same for "down" (DefineSprite_918/frame_1:4)`
* `919 | KingBooMoveNoneAnim | same for "none" (DefineSprite_919/frame_1:4)`
* `920 | KingBooMoveAnim | label move of 932; gotoAndStop(_parent._parent.movedir), labels up/down/none`
* `931 | KingBooTurnAnim | label turn; flips _xscale at f15`
* `932 | KingBooClip | art clip with labels shine/hurt/defeated/move/turn/none; stop()`
* `933 | KingBooCode | boss controller, HP=3, window/ram logic (DefineSprite_933/frame_3)`
* `2222 | CastleStarGlow | s/st children scaled by TotalStars, frame by BGquality (DefineSprite_2222/frame_1:3-26)`
* `2223 | CastleTwinkleGroup | two 2201 sparkles with random start + 2222`
* `2226 | CastleTwinkleField | 2-frame wrapper, five random-start sparkles on f2`
* `2430 | SlingTrackRider | sets Char.charClip.frame.followpath, drags Char to itself (DefineSprite_2430/frame_1:13-38)`
* `2431 | SlingStarTrack | trackclip "sst1" of Castle SlingStar; hidden f1, pause-aware play`
* `2446 | Star41GateGFX | stop on f1 if Star[41], else f2 (FrontGFX)`
* `2453 | Star41GatePL | identical to 2446, CastlePlatforms`
* `2484 | PaintingSecretMushroom | StartNewCourse("9-01"), Starnamenum 44, needs TotalStars >= 1`
* `2578 | StarCoinDoorOverlay | f2 when TotalStarCoins >= 5 or CheatCastleUnlock`
* `2584 | MainHallProgressOverlay | frame 1-8 from TotalStars 1/2/3/5/8 and BowserKey1/2`
* `2645 | PaintingCourse1 | gotoCourseSelect(1) at f100`
* `2839 | PaintingCourse2 | gotoCourseSelect(2)`
* `2855 | PaintingMini1 | gotoMiniCourseSelect(1)`
* `2873 | PaintingTropicalIsland | StartNewCourse("9-02"), Starnamenum 45`
* `2890 | PaintingLevelDesigner | StartLevelDesigner(num) at f100`
* `2898 | TutorialGateCover | fades out when Star[39] becomes true (C-4 FrontGFX)`
* `2929 | TrapdoorGFX | instance trapdoorgfx played by C-5BackGFX box; newstar → open frame 58`
* `2936 | PeachBowserPortrait | child peach alpha = clamp(2|dx|-70, 0, 100) (C-5, C-13)`
* `2950 | TrapdoorPL | Platforms trapdoor twin of 2929 (open f37)`
* `2971 | TwinkleGroup | two random-start 2201 sparkles (C-O)`
* `2973 | TwinkleGroup | identical to 2971, holds it`
* `3003 | PaintingCourse3 | gotoCourseSelect(3)`
* `3030 | PaintingCourse4 | gotoCourseSelect(4)`
* `3098 | PaintingMini2 | gotoMiniCourseSelect(2)`
* `3135 | TutorialGateCoverC4H | invisible when Star[39] (C-4H FrontGFX)`
* `3158 | PaintingCourse5 | gotoCourseSelect(5)`
* `3163 | PaintingCourse6 | gotoCourseSelect(6)`
* `3213 | PaintingWrapper | stop() clip holding painting 3214`
* `3214 | PaintingMini3 | gotoMiniCourseSelect(3)`
* `3218 | PaintingCourse7 | gotoCourseSelect(7)`
* `3251 | StaircaseLaunchTrack | C-13 sst1 track: zoom 250 on target1, plays C-13BG which loads 8-1`
* `3255 | BowserKey3GatePL | f2 unless BowserKey3 (C-13 Platforms)`
* `3258 | BowserKey3GateGFX | identical to 3255 (C-13 FrontGFX)`
* `3260 | BowserPlanRoomCover | fades on BackGFX.inroom, BowserPlan music, Platforms frame swap`
* `3437 | VanishCapReveal | alpha eases up while _root.Invisible`
* `3524 | SpinningHeart | xscale spin, run-through adds hpcoincount += 5 per 24 spin units`
* `3629 | DecoLoopPaused | pause-aware endless loop (identical to 3742)`
* `3723 | KingBobombAntiMirror | _xscale = -_parent._parent._parent._xscale in all KB sub-clips`
* `3742 | KingBobombIdleAnim | pause-aware loop inside 3912 (hypothesis idle)`
* `3767 | KingBobombThrowAnim | f26 attaches exploding BombombCode`
* `3811 | KingBobombGrabAnim | grabbed → Dive toss at f63`
* `3822 | KingBobombTurnAnim | flips boss _xscale at f9`
* `3839 | KingBobombJumpAnim | yspeed -6, GroundShockwave + BowserStep on landing`
* `3911 | KingBobombHurtAnim | HP--, fall/defeat speech, kingBombdefeated`
* `3912 | KingBobombClip | art clip labels idle..defeated; stop()`
* `3913 | KingBobomb | boss controller, KingBombombGround proxy`
* `4044 | SlideBrakeBlock | brakes/pushes a belly-sliding Mario (Dive on ground) left (2-3)`
* `4118 | MetalCapReveal | alpha eases up while _root.Metal`
* `4184 | DecoIntroLoop | pause/playpause-aware, loops to label repeat`
* `4208 | StarnumTerrainSwitch | Platforms f2 when Starnum >= 3 (3-2)`
* `4250 | RainbowCarpetTrack | host of 4249, plays once landedon (3-5)`
* `4290 | SlingStarTrack | identical to 2431 (3-3)`
* `4318 | ToxicHazeZone | -1 HP / 49 f in box unless Metal, green WaterSurfaces (3-6)`
* `4518 | LibraryBookTrapdoor | FrontGFX "book": pulls Mario, Blackout, changecourse 4-11 with Fluddpow R`
* `4528 | KingBooWindow | w1/w2: f2-11 open, f11 stop, f12+ close`
* `4570 | FlippingBookPlatform | BookGround proxy, box2 pushes Mario during page frames (4-11)`
* `4590 | StopClip | stop() only`
* `4664 | SlingStarTrack | 5-1 sst1 track, 72 f`
* `4677 | BobombCannonEmitter | attaches ExplodeBomb-ombCode at f51/f145 near camera (5-1)`
* `4684 | GearSpinnerDeco | rotates children a-d ±~1°/f`
* `4690 | LavaBubbleEmitter | attaches LavaBubble every rate+1 frames over size px`
* `4713 | WheelGFX | copies Platforms.Wheel rotation; children -0.2/-0.1°/f`
* `4722 | RotatingWheelPL | Platforms.Wheel, -0.5°/f, carries Mario`
* `4774 | LavaPopUpHazard | emerges within 100 px, MarioHit(2…) + Lava launch (5-4)`
* `4786 | VolcanoEruptionCutscene | L5VolErupt → Mario yspeed -17, 5-4VolFire spawns, sets L5VolStar`
* `4837 | SwitchPlatformTimer | SwitchPL fade/tick timer 640 f (5-5)`
* `4842 | SwitchPlatformPL | frame 1/2 from BackGFX.SwitchPL`
* `4859 | LavaLevelFollower | _Y = FrontGFX.lava._y (CamEdge)`
* `4862 | RisingLava | 5-6 FrontGFX "lava": shake, boss music, rises 0.3-10.3 px/f`
* `4867 | LavaLevelFollower | identical (Platforms)`
* `4871 | LavaLevelFollower | identical (Lava)`
* `4941 | DecoIntroLoop | same code as 4184 (6-1-2)`
* `4955 | WaterRefillZone | WaterAmount += 50/f on contact`
* `4962 | WaterRefillZone | identical to 4955`
* `5040 | WaterRefillZone | identical to 4955`
* `5083 | DecoRandomScaleStart | random start + random 80-119 % scale each loop, freezes on Star`
* `5106 | SlingStarTrack | 6-5 track; last frame PowerTimer = 1 (ends wing cap)`
* `5110 | RotatingDiskGFX | -1°/f pause-aware (6-5)`
* `5115 | RotatingDiskPL | -1°/f, carries Mario (6-5 Platforms)`
* `5146 | RainbowCarpetTrack | host of 4249, 1630 f (7-1)`
* `5148 | RainbowCarpetTrack | 889 f (7-1)`
* `5182 | CustomCarpetDriver | CustomMovingPL proxy driver with groundFriction (7-2)`
* `5183 | CustomCarpetTrack | host of 5182, 731 f (7-2)`
* `5196 | TriangleSwitchPlatforms | instance traingles, 800 f tick timer, extend/retract`
* `5213 | RainbowCarpetTrack | 1429 f (7-3)`
* `5216 | RainbowCarpetTrackOnce | 130 f, stops at end (7-3)`
* `5226 | RainbowCarpetTrack | 1284 f (7-4)`
* `6834 | FloatingCannonBuoy | buoyancy in Water, drives cannon2/cannon _y`
* `6847 | StopClip | stop() only`
* `7045 | ScrollingSandStrip | wrap 48 px, ty speeds -1.1/0.5/1`
* `7047 | ScrollingSandStrip32 | +2 px/f, wrap 32 px`
* `7071 | SwitchPlatformSpawner | attaches/removes M2-1-SPL1 for 320 f`
* `7116 | SwitchPlatformTimer | SwitchPL timer 1000 f (M2-3)`
* `7130 | SwitchPlatformPL | identical to 4842 (M2-3)`
* `7190 | ClockCarpetDriver | M3-2CarpetPLGround driver`
* `7191 | ClockCarpetTrack | host of 7190, 450 f`
* `7279 | GameOverContinueBlock | head-hit → Blackout → CharLives 4, ReturnToCastle`
* `9158 | LDOrangeSwitchBlockPL | solid while OrangeBlockPLCount > 0 (LDTilePlatforms)`
