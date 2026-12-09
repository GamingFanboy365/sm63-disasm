# Course props: castle secret courses (9-xx), Bowser escape (BC-x), Mushroom Kingdom edge (K-x)

Scope: every sprite listed under the `## 9-…`, `## BC-…` and `## K-…` sections of
[`docs/levels/props.md`](../props.md). These are 47 sprites with 259 script files. Each one is placed only
inside course layers. The index gives the placements; this note says what each sprite does.

How to read this note:
- Coordinates are layer-local pixels. They come from the PlaceObject records in the SWF and match the
  per-course manifests (`docs/levels/<course>.md`).
- Frame counts and labels come from `data/sprites.csv`.
- The game runs at 32 fps (input-flow-audio.md §1), so 32 frames = 1 s.
- Citations are `src/as/<path>:<line>`.
- "(hypothesis)" marks guesses, usually about art that was not rendered.

Conventions used below:
- **Pause-aware play loop.** `onEnterFrame = function(){ if(_root.PauseGame == false [&& _root.playpause == false]) play(); else stop(); }`.
  Many props use it, so their timeline freezes in the pause menu and, with the second test, during
  cutscenes. See level-objects.md §1.6.
- **Message wait.** Sets `CinemaMessage` and `CinemaMessageFrame`, then waits for a fresh Z press with
  `CinemaMessageFinished == true`, then `play()`. See bosses-cutscenes.md §1.2.
- **Solid proxy.** A clip placed in the `Platforms`/`BPlatforms`/`Edge`/`CamEdge` layer gives collision.
  A twin in `BackGFX`/`FrontGFX` gives the art. See level-objects.md §1.3 and input-flow-audio.md §3. The
  `Edge` layer is the "fall" death zone (player.md, probe 9, `src/as/frame_4/DoAction.as:1174`).

Two shared props are already written up elsewhere. They are only listed here with their placements:
- `#2427` SwingingShip: level-objects.md §6.12.
- `#4622` SinkingLavaPlatform: level-objects.md §6.10.

---------------------------------------------------------------------------

## 9-02 "Tropical Island"

All three sprites sit in the `9-02Water` layer (sprite 6531). It has 2 frames; frame 2 is `stop()`.
The layer holds a single child, #6529, at depth 1.

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #6529 | `TropicalIslandWater` | Container in the Water layer. Holds a `WaterSurface` (#827) and the travelling wave #6528. | WaterSurface load: `WaterLength = 3200`, `polygons = 150`, `WaterDeepness = 800`. WaterSurface at (−273, 126.95). | `src/as/DefineSprite_6529/frame_1/PlaceObject2_827_1/CLIPACTIONRECORD onClipEvent(load).as:2-4` |
| #6528 | `TidalWavePath` | A 301-frame motion tween that carries the wave shape #6527 from right to left, then loops. Uses the pause-aware play loop, so the wave stops in menus and cutscenes. | x 3181 → −446 over 300 frames, about 12.1 px/frame. Scale shrinks 100 % → 65 %. y about 154. Loop is 301 f ≈ 9.4 s. | `src/as/DefineSprite_6528/frame_1/DoAction.as:1-11` |
| #6527 | `TidalWave` | The wave body. Shape 6526 is 596 × 237 px and sits above the origin. While its bounding box hits `charClip.body` and Mario is neither `Invincible` nor `Invisible`, it pushes him left each frame: `xspeed -= 2; xspeed *= 0.8`. | The push converges to `xspeed = −8` px/f, slower than the wave (~12 px/f), so the wave passes over Mario and drops him. | `src/as/DefineSprite_6527/frame_1/DoAction.as:3-9` |

Notes:
- The wave lives inside the `Water` layer, and the engine hit-tests that layer for swimming. So the
  moving wave body is probably swimmable water as well as a push zone (hypothesis; this follows from
  the layer model in input-flow-audio.md §3 and was not tested).
- The Star power-up (`Invincible`) and the Vanish cap (`Invisible`) make Mario immune to the push
  (`:5`).

## 9-03 "Jolly Roger Bay" (castle secret)

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #6540 | `SwitchGateBar` | A vertical bar. Shape 6539 is 34 × 174 px. It is placed twice at (1126.25, 407.35): once in `9-03BackGFX` (art) and once in `9-03Platforms` (solid). It reads `BackGFX.Switched`, a flag set by the course's only `SwitchClip` (`Switchfunction` → `_parent.Switched = true`). See below for what happens. | Waits 32 f. Then sinks 3 px/f with ±2 px x-shake until 160 px down (~54 f). | `src/as/DefineSprite_6540/frame_1/DoAction.as:5-44`; switch: `src/as/DefineSprite_6541_9-03BackGFX/frame_1/PlaceObject2_3114_SwitchClip_34/CLIPACTIONRECORD onClipEvent(load).as:2-5` |

When `Switched == true`, the bar runs a short cutscene:
- `playpause = true` each frame.
- The camera centres on the bar (`Camcenter = this`) while it has sunk less than 120 px.
- After 32 frames it plays `WaterGurgle` once on `_root.Mariosound` at `MarioVolume`.
- It then sinks 3 px per frame, alternating `_X ± 2` (shake).
- After 160 px it releases `playpause` and stops (`:10-43`).

If `Switched == "gone"`, the bar drops 160 px at once and stops (`:5-9`). The `"gone"` value is
written by a TriggerBox on BackGFX frame 3 at (1112.9, 479.45), next to the bar
(`src/as/DefineSprite_6541_9-03BackGFX/frame_3/PlaceObject2_864_162/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5`).

Both copies (art and solid) run the same script independently, so the cutscene logic runs twice per
frame. The two copies move identically, so this is harmless; the second `new Sound` replaces the
first in `_root.Mariosound`.

## 9-03-2 "The Cave of Empuzzlement"

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #6834 | `FloatingCannonBuoy` | Instance `cannon` in `9-03-2BackGFX` at (850.3, −226.25); also in `M2-1BackGFX` at (513.95, 412.7). A buoy that floats on the course water. Each frame it copies its `_y` to the cannon (`BackGFX.cannon2`, a `CannonClip`) and to the cannon's solid (`Platforms.cannon`, #6847). The course's water-level switches (level-objects.md §3.2: `BackGFX.waterlevel`) therefore lift the cannon too. | Damping ×0.7 per frame. In water: lift `count/10`, where `count` is how many of 7 probe points (every 2 px upward) are in water. Out of water: +1 gravity. Never sinks below its start `maxY`. | `src/as/DefineSprite_6834/frame_1/DoAction.as:1-36` |
| #6847 | `FloatingCannonSolid` | Instance `cannon` in `9-03-2Platforms` (849.15, −229.7) and `M2-1Platforms`. 2-frame solid proxy for the cannon. Frame 1 is shape 71, scaled to the cannon top. Frame 2 is shape 6846 (62 × 26). Frame 1 `stop()`. The `CannonClip` switches it to frame 2 when the cannon opens, which shrinks the collision. | — | `src/as/DefineSprite_6847/frame_1/DoAction.as:1`; switch: `src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject2_2276_CannonClip_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:6` |
| #5525 | `TurboBreakDoor` | Art of a breakable door: `9-03-2BackGFX` (−111.6, −1038.4) and `8-10BackGFX`. A 32-frame break animation, stopped on frame 1. It breaks when the point (`Char._x − wide·1.5`, `Char._y − tall/2`), just left of Mario's body, is inside the door shape, **and** SPACE (spray) is held, `Power >= 0`, `WaterAmount > 0`, `Fluddpow == "T"` (Turbo nozzle), `xspeed < −7`. When it breaks it sends `Platforms.turbodoor` to frame 2, plays to frame 32 and `stop()`s. | Only a leftward turbo dash breaks it. | `src/as/DefineSprite_5525/frame_1/DoAction.as:4-9`, `frame_32/DoAction.as:1` |
| #5542 | `TurboDoorSolid` | Instance `turbodoor` in `9-03-2Platforms` (−100.15, −1045.75) and `8-10Platforms`. Frame 1 holds the door collision (shape 2452, 26 × 78). Frame 2 removes it. Both frames `stop()`. | — | `src/as/DefineSprite_5542/frame_1/DoAction.as:1`, `frame_2/DoAction.as:1` |
| #4118 | `MetalCapHintArrow` | Two instances in `9-03-2BackGFX` at (1080.9, −249.1), rotated, and (1069.9, −33.5); also in 2-5 and 5-3. A bobbing arrow: child 3436, a 30-frame up/down tween of a 16 × 22 shape. It starts at `_alpha = 0` and fades in while `_root.Metal == true`. | Alpha eases ÷5 per frame. **Bug:** see "Shared bug in #3437/#4118" below. With the cap active, alpha flickers between about 44 and 56 instead of reaching 100. | `src/as/DefineSprite_4118/frame_1/DoAction.as:1-18` |
| #3437 | `VanishCapHintArrow` | Same code as #4118, testing `_root.Invisible` (Vanish cap) instead of `_root.Metal` (one-line diff, `:7`). Two instances in `9-03-2FrontGFX`: (1061.9, −395.2) and (641.9, −457.75), the second rotated 180°. Also in K-1 ×3, 2-5, 4-2, 6-5 and 8-4. | Same flicker bug. | `src/as/DefineSprite_3437/frame_1/DoAction.as:1-18` |

**Shared bug in #3437/#4118.** The intent is target alpha `a = 100` while the cap is on and `a = 0` otherwise.
The code is:

```
if(cap == true && a !== 100) { a = 100; play(); }
else if(a !== 0) { a = 0; }
```

Once `a` is 100, the first test fails, so the `else` branch resets `a` to 0. Next frame `a` is set to
100 again (and `play()` is called again). The eased alpha (`α += (a−α)/5`) therefore settles into a
2-cycle: α = 0.8α + 20, then α = 0.8α, giving about 55.6 and 44.4. Under the cap the arrow is a
half-transparent flicker, not fully opaque.

## 9-05 "Secret of the Sky"

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #6605 | `DecoClusterSky` | One instance in `9-05FrontGFX` at (958.05, 185.6). A 2-frame holder (`frame_2` `stop()`) for 55 animated decoration clips: 37 × `DecoLoopRandomStart` (#5002) and 18 × #6604 (same code family). They stand in five groups, around local (0..190, 35), (−475..−390, −600..−780), (−1000..−870, −1090..−1210), (−120..−30, −1030..−1280), (200..720, −660..−880) and (−250..−140, −1675..−1835). The art was not inspected; perhaps clouds or flowers (hypothesis). It also places shape 84 (the TriggerBox square) scaled to a 7.7 % × 64 % sliver at (4.3, 95.9); purpose unknown. | Three load-handler variants (by md5): 5 × `gotoAndPlay(random(50)+1); scale = random(20)+90`; 32 × the same with `random(40)+80`; 18 × #6604 with `random(60)+70`. | `src/as/DefineSprite_6605/frame_1/PlaceObject2_5002_1/CLIPACTIONRECORD onClipEvent(load).as:2-4` (variant A: depths 1, 3, 5, 7, 11), `…/PlaceObject2_5002_9/…:2-4` (variant B: all other #5002), `…/PlaceObject2_6604_31/…:2-4` (variant C); `src/as/DefineSprite_6605/frame_2/DoAction.as:1` |

The children's own loops, for context:
- #5002 and #6604 are 80- and 100-frame loops. Their mid-frame script installs the pause-aware play loop
  and jumps ahead by `random(30)` (`src/as/DefineSprite_6604/frame_51/DoAction.as:1-12`).
- Their last-frame script re-rolls the scale and **freezes the clip when `Char.attackFrame == "Star"`**,
  that is, during the star-get dance (`src/as/DefineSprite_6604/frame_100/DoAction.as:1-7`,
  `src/as/DefineSprite_5002/frame_80/DoAction.as:1-7`).
- #6604 is #5002 with longer frames (51/100 vs 31/80) and a wider scale range (70–129 vs 80–119).

## 9-07 "Peach's Garden" — Kamek fight 1 (star 50)

The fight is written up in bosses-cutscenes.md §3.3. This section covers what that section does not:
the internals of each clip, the pipe spawners and the Big Goomba sub-clips.

Kamek, #6708, is instance `Kamek` in `9-07BackGFX` at (912, −87). It has 20 frames, with labels
`m1`…`m7` on frames 14–20. Each mode frame places one sub-clip at depth 1:

| Kamek frame | Mode | Sub-clip at depth 1 |
|---|---|---|
| 14 | `m1` | #6677 |
| 15 | `m2` | #6687 |
| 16 | `m3` | #6691 |
| 17 | `m4` | #6687 |
| 18 | `m5` | #6691, mirrored (`_xscale = −100`), at x −480 |
| 19 | `m6` | #6687 |
| 20 | `m7` | #6707 |

The BackGFX holds camera targets `Target1`..`Target4`: TriggerBoxes at (662, −92), (931, −53),
(387, −73) and (750, 21). It also holds the checkpoint box `restart1` at (600, 4). BackGFX frame 5
removes `restart1` and places the Big Goomba #6738 in its depth.

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #6708 | `KamekBoss907` | Kamek's controller. **f1:** if `BossCheckpoint == false`, waits (after 4 frames) for Mario's `feet2` on the invisible `box` (TriggerBox 7.2 × 1.9 scale), on ground, `yspeed > −3`, not attacking. Then it shows the "Gah! …" line, freezes Mario (`attackFrame = "bosscinema"`), sets `playpause` and plays. Otherwise it jumps to `m7` and puts CamEdge, Platforms and BackGFX on frame 2/2/4 and FrontGFX on 3. **f2:** CamEdge 2, Platforms 2, BackGFX 4 (closes the arena). **f6:** message wait. **f12:** releases Mario, music `SuperMarioGalaxyPurpleCoin`, goes to `m1`. **f14:** defines the mode chain and the summon helpers. | Mode chain `CheckNextMode`/`NextMode`: ≥ 8 → m2; then ≥ 20 / > 20 → m3; ≥ 30 / > 30 → m5; ≥ 45 / > 45 → m7. Each step adds a BlueCoin. Summons attach `KamekTriangleAttack` into FrontGFX with `explodetype` `"Goomba"`, `"Bobomb"` or `"small"`. Goomba and Bob-omb summons add 1 to `BackGFX.onscreencount`; "small" (a plain bomb) does not. BlueCoin at x `425+random(500)`, y `−300−random(50)`, `bounce:true`. | `src/as/DefineSprite_6708/frame_1/DoAction.as:3-36`, `frame_1/PlaceObject2_864_2/CLIPACTIONRECORD onClipEvent(load).as:2`, `frame_2/DoAction.as:1-3`, `frame_6/DoAction.as:2-20`, `frame_12/DoAction.as:1-6`, `frame_14/DoAction.as:3-86`, `frame_18/PlaceObject2_6691_1/CLIPACTIONRECORD onClipEvent(load).as:2` |
| #6677 | `KamekWavesMode1` | Mode `m1`. A 245-frame timeline of Kamek animations. Labels: `Rgoomba` 2, `Rbobomb` 19, `Rbomb` 37, `Rwarp` 63, `Lwarp` 84, `Lgoomba` 105, `Lbobomb` 123, `Lbomb` 141, `Rend` 166, `Lend` 200, `Rwait` 238, `Lwait` 242. **Waits** (f241/f245, mirrored): counts to `waitcount`, or cuts the wait short if Mario touches the invisible `Rbox`/`Lbox` near Kamek. If `CheckNextMode()` is true, it goes to `Rend`/`Lend`. Otherwise it picks `random(6)`: 0–1 Goomba, 2–3 Bob-omb, 4 bomb, 5 warp to the other side (always warp if Mario is in the box). **Right side** spawns at Kamek (−22, −15) with v = (−4−rnd·5, 3+rnd·7). **Left side** spawns at (−395, +50) with v = (2+rnd·5, 3+rnd·7). Bombs have v = 0. `Rend`/`Lend` set `_parent.side = "R"`/`"L"` and call `NextMode()`. | `waitcount = random(5) + 4 + (onscreencount − defeatedcount)·4` frames. | `src/as/DefineSprite_6677/frame_1/DoAction.as:1-25`, `frame_14/DoAction.as:1`, `frame_31/DoAction.as:1`, `frame_57/DoAction.as:1`, `frame_118/DoAction.as:1`, `frame_136/DoAction.as:1`, `frame_161/DoAction.as:1`, `frame_18`/`36`/`62`/`104` (`RF()`), `frame_83`/`122`/`140`/`165` (`LF()`), `frame_199/DoAction.as:1-2`, `frame_237/DoAction.as:1-2`, `frame_241/DoAction.as:1-37`, `frame_245/DoAction.as:1-37`, box loads `frame_238/PlaceObject2_864_2`/`_4` `:2` |
| #6687 | `KamekWavesSides` | Modes `m2`/`m4`/`m6`, and also reused by the 9-08 chase (Kamek 6776 frame 143). A 482-frame timeline. Labels: `LS1` 2, `LS2` 44, `LS3` 78, `LA1` 131, `RS1` 225, `RS2` 277, `RS3` 322, `RA1` 377, `Rwait` 477, `Lwait` 480. **S patterns** call `RF()` 3–4 times at the hidden `box` (its position moves per pattern). `RF` picks `random(5)`: 0–1 Goomba, 2–3 Bob-omb, 4 bomb, with v = (−2−rnd·5, 3+rnd·7). **A patterns** (f179, f426) rain Bob-ombs: 2–3 `ExplodeBomb-ombCode` at x `425+random(500)`, y about −300..−350, plus two more aimed at Mario's x. Each A pattern then adds a BlueCoin (f205, f454). Every pattern ends at the opposite side's wait, so Kamek alternates sides. **Waits** (f479/f482): after `waittime`, pick `random(4)` → S1/S2/S3/A1, re-rolled once with `random(3)` if equal to the previous pick; then `if CheckNextMode() NextMode()`. | `waittime = 15 + random(9) + (onscreencount − defeatedcount)·2`. Starting side = `_parent.side` (undefined in 9-08 → `Lwait`). | `src/as/DefineSprite_6687/frame_1/DoAction.as:12-38`, `frame_6`, `frame_12`, `frame_18`, `frame_48`, `frame_54`, `frame_60`, `frame_84`, `frame_92`, `frame_100`, `frame_105`, `frame_235`, `frame_240`, `frame_246`, `frame_285`, `frame_292`, `frame_298`, `frame_335`, `frame_340`, `frame_346`, `frame_351` (`RF()`, `:1`), `frame_43`/`77`/`130`/`224` (`→ Rwait`), `frame_276`/`321`/`376`/`476` (`→ Lwait`), `frame_179/DoAction.as:1-8`, `frame_426/DoAction.as:1-8`, `frame_205/DoAction.as:1`, `frame_454/DoAction.as:1`, `frame_477/DoAction.as:1-2`, `frame_479/DoAction.as:1-35`, `frame_480/DoAction.as:1-2`, `frame_482/DoAction.as:1-35`, box loads `frame_6`/`48`/`84`/`235`/`285`/`335` `PlaceObject2_864_3 …:2` |
| #6691 | `KamekPipeReveal` | Modes `m3` and `m5`: a 121-frame mini-cutscene. **f1:** waits until Mario is on the ground and no cutscene runs, then freezes him (`bosscinema`) and points the camera at `Target1`. **f55:** camera on `Target2` (normal) or `Target3` (mirrored copy). **f71:** `FrontGFX.nextFrame()`, which reveals a new goomba pipe #6741 (FrontGFX f2 = right pipe near Target2; f3 = left pipe near Target3). **f96:** releases Mario. **f121:** `_parent.nextFrame()` moves Kamek from m3 to m4 or from m5 to m6. | — | `src/as/DefineSprite_6691/frame_1/DoAction.as:1-18`, `frame_55/DoAction.as:1-13`, `frame_71/DoAction.as:1`, `frame_96/DoAction.as:1-14`, `frame_121/DoAction.as:1` |
| #6707 | `KamekExitTrapGoomba` | Mode `m7`, the exit cutscene. **f1:** after 96 frames, with Mario grounded and no cutscene, freezes him. Camera on `Target1`. **f2:** moves `StartClip` to `restart1` and sets `BossCheckpoint = true`. **f44:** "I've wasted enough time here… my goomba's!". **f65:** camera on `Target4`. **f70:** smoke puffs #2691 (`speed` 3 / 6). **f125–f218:** sparkles #6698, then morph shapes 6699–6701 grow along a row: a barrier forms (hypothesis). **f235:** `StopBGsong(); StartBoss64Music()`. **f311:** releases Mario, `BackGFX.gotoAndStop(5)` (spawns the Big Goomba). | Wait 96 f = 3 s. | `src/as/DefineSprite_6707/frame_1/DoAction.as:3-19`, `frame_2/DoAction.as:1-3`, `frame_39/DoAction.as:1-4`, `frame_44/DoAction.as:1-23`, `frame_65/DoAction.as:1-6`, `frame_70/PlaceObject2_2691_29/…:2`, `frame_70/PlaceObject2_2691_31/…:2`, `frame_235/DoAction.as:1-2`, `frame_311/DoAction.as:1-6` |
| #6698 | `MagicSparkle` (hypothesis) | 20-frame effect placed 5× in #6707 and 7× twice in #6775, in a row, just before the barrier shapes appear. Frame 1 jumps to `random(20)`. **Bug:** `re == 1` is a comparison, not an assignment, so the guard never closes and every pass through frame 1 re-randomises the frame. | — | `src/as/DefineSprite_6698/frame_1/DoAction.as:1-5` |
| #6741 | `GoombaPipeSpawner` | A pipe (art 2445) that emits Goombas. It has 40 frames, label `restart` at 20, and uses the pause-aware play loop. **f33:** attaches `GoombaCode` into BackGFX at the pipe's own `_X,_Y` with `battleArena:true, attached:true`, and adds 1 to `BackGFX.onscreencount`. **f37:** `waittime = random(30) + 45`, plus `90 + random(20)` while BackGFX is on frame 5 (the Big Goomba fight). **f40:** loops on itself, counting only while `playpause == false`, then goes to `restart`. It stops for good when `BackGFX._currentframe >= 6`. **9-07:** FrontGFX f2 at (993.45, −39.6); f3 adds a mirrored one at (364.55, −28.05); both stay through f3. **9-08:** FrontGFX f3 at (943.4, −441.1) and (673.4, −441.1), the second rotated 180° (ceiling pipe). | One Goomba about every 13 + 45..74 f (≈ 1.8–2.7 s); ≈ 4.6–6.1 s during the Big Goomba. In 9-08 the BackGFX has only 3 frames, so the pipes' own stop condition never fires; they stop because they are removed instead: once the Big Bully's `deadcount > 32`, the Shine clip (`DefineSprite_6777_9-08BackGFX/frame_3/PlaceObject3_1002_ShineSpriteClip_542`, enterFrame) sends FrontGFX to frame 1, which has no pipes. Measured in Ruffle 0.8.0: 7 Goombas in 400 frames, then pipes gone 33 frames after the Bully's death, no more spawns; Goombas already out stay (`tools/research/ingame-probe/README.md`, pipes-9-08). | `src/as/DefineSprite_6741/frame_1/DoAction.as:1-11`, `frame_33/DoAction.as:1-2`, `frame_37/DoAction.as:1-6`, `frame_40/DoAction.as:1-18` |
| #6738 | `BigGoomba` | Placed on BackGFX f5 at (773.35, 74.3). A 5-frame state holder. Children: `clip` (per-state animation), `head` and `body` (hit boxes, sprite 921). It runs its own physics against `Platforms` and spawns an `EnemyHurtBox` (30 × 40 %, `time:2`) every frame. Details below the table. | Walk target ±(4 + hp), eased ÷7. 30-frame walk bursts. Super jump: `superjumptimer += random(2) + hp`, fires past 64. Gravity +1 per frame, fall speed capped at 15. Wall bounce ×0.7. Friction ×0.9. | `src/as/DefineSprite_6738/frame_1/DoAction.as:1-267` |
| #6717 | `BigGoombaWalkAnim` | 24-frame walk cycle. Frames 1 and 13 `stop()`. The Big Goomba calls `clip.play()` while `|xspeed| > 1`, so each call advances one half-step. | — | `src/as/DefineSprite_6717/frame_1/DoAction.as:1`, `frame_13/DoAction.as:1`; driver `src/as/DefineSprite_6738/frame_1/DoAction.as:255-261` |
| #6722 | `BigGoombaSuperJump` | State frame 2 (34 frames). **f1–22:** crouch, holds `xspeed = 0`. **f23:** `inv = true`, `yspeed = −15`, decays ×0.98 per frame, waits for `action == "Fall"`. **f24:** waits for the landing, then plays `BowserStep` once on `bgsoundFX`. **f34:** end. | — | `src/as/DefineSprite_6722/frame_1/DoAction.as:1-12`, `frame_23/DoAction.as:1-11`, `frame_24/DoAction.as:1-21`, `frame_34/DoAction.as:1-2` |
| #6729 | `BigGoombaTurnHop` | State frame 3 (17 frames). Friction ×0.9; **f7:** hop `yspeed = −8`; **f17:** `_parent._xscale *= −1` (turns around). | — | `src/as/DefineSprite_6729/frame_1/DoAction.as:1-12`, `frame_7/DoAction.as:1-13`, `frame_17/DoAction.as:1-3` |
| #6732 | `BigGoombaStomped` | State frame 4 (38 frames), the non-lethal ground pound. **f2:** pins Mario 48.5 px above the goomba, easing ÷5. **f9:** sound `LargeGoombaDie` (bgsoundFX/BgVolume). **f10:** bounces Mario (`yspeed −= 10`, `xspeed += _xscale/50`). **f22:** BlueCoin at x `425+random(500)`. **f28–32:** grows +2 % per frame on both axes and tints red (`rb = hp·25 + count·5`; ra/ga/ba = `100 − hp·10`). **f33:** `hp++`. **f38:** `action = undefined`. | Each stomp: +10 % scale, +1 hp, +1 walk speed. | `src/as/DefineSprite_6732/frame_1/DoAction.as:1-12`, `frame_2/DoAction.as:1-20`, `frame_9/DoAction.as:1-8`, `frame_10/DoAction.as:1-13`, `frame_22/DoAction.as:1`, `frame_28/DoAction.as:1-29`, `frame_33/DoAction.as:1-12`, `frame_38/DoAction.as:1-2` |
| #6737 | `BigGoombaDeath` | State frame 5 (68 frames). **f1:** keeps `PauseGame = false`. **f2/9/10:** same pin and bounce as #6732, byte-identical except that f9 uses `Mariosound`/`MarioVolume`. **f27:** `Explode9`, then grows +3 % per frame, fades `_alpha −2.5` per frame, tints red to white. **f68:** `BackGFX.gotoAndStop(6)` (Shine, star 50; this also stops the pipes). | — | `src/as/DefineSprite_6737/frame_1/DoAction.as:1-4`, `frame_2/DoAction.as:1-20`, `frame_9/DoAction.as:1-8`, `frame_10/DoAction.as:1-13`, `frame_27/DoAction.as:1-34`, `frame_68/DoAction.as:1-3` |

### Big Goomba (#6738) logic

The init block runs once (`loaded` guard, `:1`, `:266`) and sets:
- `wide 55`, `tall 70`, `xspeed −5`, `hp 1`, `inv true`, `superjumptimer 50` (`:3-15`).

Every frame:
- While `hp == 1` it shows `TextHint = "Hint: Press Z in the air to ground pound!"` (`:48-51`).
- **Ground pound.** `head` touches `charClip.feet`, `Char.attack`, `attackFrame == "Ground"` and
  `yspeed > 0` → `SompedFunction` (sic). If `inv == false`:
  - with `hp < 3` it switches to state 4 (stomped);
  - otherwise it switches to state 5 (death) and runs a settle-to-ground loop (`:16-45`, `:56-59`).
  - So three ground pounds are needed.
- **Plain head bounce.** Mario gets `yspeed = yspeed/2 − 9` and `xspeed −= _xscale/50` (`:60-65`).
- **Body contact** (not while stomped): `_root.MarioHit(1, 90, −3, ±5, 7, "")`, away from the goomba
  (`:66-76`).

The brain runs when idle and grounded (`:78-138`):
- `num += random(2)+1`; values above 10 wrap to 1–3.
- If Mario is behind it (`marioX > 0` with `_xscale > 0`, or the mirror case), `num = 9`: turn hop (state 3).
- Otherwise it walks toward Mario (`"Right"`/`"Left"`, `inv = false`).
- `num == 10` → super jump.

**Super jump** (`:157-183`):
- It rises to y = −450 and holds there until count 50.
- From count 45 it homes on Mario: `xspeed = clamp(marioX/5, ±4) ± 1.5`.
- At count 85 it falls with `yspeed >= 10`.
- On landing it waits 20 frames (`"Fell"`).
- While it is above y = −300, `FrontGFX.Shadow` fades in under it (+20 α per frame); otherwise the
  shadow fades out (−10) (`:194-207`).

The goomba is invulnerable (`inv`) from spawn until it first walks or turns, and again during each
super jump (#6722 f23).

**Bugs and leftovers in this group:**
- The head-bounce test uses the goomba's own `attack` instead of `Char.attack` (`:60`). The variable is
  always undefined, so `attack == false` is false; the test relies on its first operand.
- `Stomped = false` (`:263`) is never read.
- #6732/#6737 f9 read `_parent._parent.bounce`. That is the BackGFX, so the value is undefined. The code
  was copied from the small Goomba.

## 9-08 "Kamek's Castle" — Kamek fight 2 (star 51)

The fight is written up in bosses-cutscenes.md §3.4, and the level is entered through root cutscene
`KamekBattle2` (§4.4). #6687, #6698 and #6741 are shared with 9-07 (see above).

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #6758 | `KamekCastleSlingIntro` | `9-08BackGFX` at (−600, 0). 81 frames, label `end` 81. Contains the path node #2430 (f2 onward), which tweens from local (−413.7, −490.35), world ≈ (−1014, −490), to about (−660, −218) over about 65 frames. **f1:** if no `BossCheckpoint`: hide, put Mario at (−400, −500) facing left, `CharHP = 8`, `attackFrame = "SlingStar"`. Else go to `end`. **f2:** Mario to (−1000, −500), play `fling`, `StartClip` to (0, 0), `Camspeed = 1`, `Controll = false` each frame. **f3:** `fling` again. **f67:** waits for landing (`air == false`), then freezes Mario (`bosscinema`), `playpause`, camera on this clip. **f80:** `BackGFX.Kamek.play()`. | Path flight about 2 s. | `src/as/DefineSprite_6758/frame_1/DoAction.as:1-14`, `frame_2/DoAction.as:1-22`, `frame_3/DoAction.as:1`, `frame_67/DoAction.as:1-19`, `frame_80/DoAction.as:1-3` |
| #2430 | `SlingPathNode` | Shared node for sling-star "track" clips: #2431 (Castle), #3251 (C-13), #4290 (3-3), #4664 (5-1), #5106 (6-5), #5724 (8-12), #6758 (9-08), #6995 (BC-3 `sst1`). Invisible, `stop()`. Its parent tween moves it. Each frame it does the steps listed below. | Ease 1/10 per frame. | `src/as/DefineSprite_2430/frame_1/DoAction.as:1-52` |
| #6776 | `KamekBoss908` | Instance `Kamek` in `9-08BackGFX` at (803.3, −278.65). 145 frames, labels `skip` 38 and `boss` 144. Content (dialogue, chase timings, summons aimed at Mario with velocity = distance/48 and x jitter ±1.5/±2, BlueCoins near Mario) is in bosses-cutscenes §3.4. Additions: **f1** with checkpoint sets BackGFX 2, Lava 2, CamEdge 2 and jumps to `boss`. **f48:** camera on `Target2`; `Camspeed` ramps 7 → 2 (`counter += 0.3`, capped at 5). **f134:** CamEdge, Lava and Platforms go to frame 2 (this starts the #6779 scrollers). **f143:** chase: `_X = −600`, +0.5 per frame up to 2340. `CheckNextMode` at count ≥ 2400 sets FrontGFX and BackGFX to 2; at ≥ 3000 `nextFrame()`. **f144:** Kamek to (873.3, −138.6), FrontGFX back to 1, places #6775. f36 is an empty script. | 2400 f = 75 s; 3000 f ≈ 94 s. | `src/as/DefineSprite_6776/frame_1/DoAction.as:1-8`, `frame_2/DoAction.as:1-5`, `frame_16/DoAction.as:1-5`, `frame_25/DoAction.as:1-2`, `frame_28`…`frame_34`, `frame_40`, `frame_42`, `frame_84`, `frame_85` (message waits, `:1-20`), `frame_36/DoAction.as` (empty), `frame_48/DoAction.as:1-9`, `frame_80/DoAction.as:1-6`, `frame_90/DoAction.as:1-6`, `frame_113/DoAction.as:1-14`, `frame_117/DoAction.as:1`, `frame_134/DoAction.as:1-3`, `frame_143/DoAction.as:1-63`, `frame_144/DoAction.as:1-4` |
| #6775 | `KamekExitTrapBully` | Boss-phase cutscene placed at Kamek f144. A near copy of #6707: f2 and f39 are byte-identical. It differs in these places: camera `Target3` with `CamSpeed = 1` (`:14-15`); the line "…with my Big Bully!" (f41); music at f246; f295 sends **both** BackGFX and FrontGFX to frame 3 (Big Bully arena plus the two goomba pipes #6741). | — | `src/as/DefineSprite_6775/frame_1/DoAction.as:3-19`, `frame_2/DoAction.as:1-3`, `frame_39/DoAction.as:1-4`, `frame_41/DoAction.as:1-24`, `frame_65/DoAction.as:1-7`, `frame_70/PlaceObject2_2691_37/…:2`, `frame_70/PlaceObject2_2691_39/…:2`, `frame_246/DoAction.as:1-2`, `frame_295/DoAction.as:1-7` |
| #6770 | `KamekReactionFX` (hypothesis) | 15-frame one-shot effect (contains sprite 3422) placed next to Kamek at f86, right after his "Gah!! Mario!" lines. Last frame `stop()`. Maybe a shock mark. | — | `src/as/DefineSprite_6770/frame_15/DoAction.as:1` |
| #6779 | `ChaseScrollWall` | Wall (shape 4878, 228 × 594). Three instances, all on layer frame 2: `9-08CamEdge` at x −1039.15 and −353.15, and `9-08Lava` at x −1099.15 (y −435.9). Without `BossCheckpoint` it moves right +0.5 px per frame while `PauseGame == false` (it ignores `playpause`) until it has gone 1400 px. With the checkpoint it starts already shifted +1400. In the Lava layer it is a lava wall that follows Mario at Kamek's pace. In CamEdge it limits the camera. | 1400 px at 0.5 px/f = 2800 f = 87.5 s. | `src/as/DefineSprite_6779/frame_1/DoAction.as:1-19` |
| #4622 | SinkingLavaPlatform | ×8 in `9-08BackGFX` f1, in a row at x −425…−203, y 104.45. Params: `frame` 11–13, `deepness` 120, `fallspeed1` 0.2, `fallspeed2` 0.8. Behaviour: level-objects.md §6.10. | — | `src/as/DefineSprite_4622/frame_1/DoAction.as:1-28`, `frame_3/DoAction.as:4-52` |

### What the path node #2430 does each frame

1. Sets `Char.charClip.frame.followpath = true`. Mario's SlingStar state, frame 29
   (`src/as/DefineSprite_1501/frame_29/DoAction.as:1-23`), cancels gravity and holds while this flag is
   re-set every frame. When the node disappears (its track clip loops back to frame 1), the flag is not
   re-set, and the fling animation resumes.
2. Copies its `_rotation` to Mario.
3. Sets `Char.xspeed`/`yspeed` to its own last-frame displacement (`diffx`/`diffy`).
4. Eases Mario 1/10 of the way toward its world position, `_parent._x + _parent._parent._x + _X`
   (the track clip plus the BackGFX offset) (`:13`, `:32-38`).
5. Computes `accelx`/`accely` (`:47-50`). They are never used.

## 9-10 and 9-10-2 (caves)

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #4622 | SinkingLavaPlatform | 9-10: ×3 at (944.55, 443.35), (1129.5, 442.45), (1312.5, 442.3), `frame=5; deepness=60`. 9-10-2: ×1 at (−226.5, −1720.4), same params. See level-objects.md §6.10. | Default sink/rise speeds (0.2/0.8, 0.1/0.85), `sinktime` 32. | `src/as/DefineSprite_4622/frame_1/DoAction.as:1-28` |
| #6814 | `DecoClusterCave` | 9-10-2 only, `9-10-2FrontGFX` (−829.4, 219.5). A 2-frame holder (`frame_1` `stop()`) for 12 × `DecoLoopJitter` (#6551) spread over local x −590…+90. Each has the same load handler, `gotoAndPlay(random(100)+1)`, which desyncs them (12 identical files). #6551 itself jitters y by ±5 px. Seaweed or drips in the cave water (hypothesis). | — | `src/as/DefineSprite_6814/frame_1/DoAction.as:1`; `src/as/DefineSprite_6814/frame_1/PlaceObject2_6551_1/CLIPACTIONRECORD onClipEvent(load).as:2` (same in `_5`…`_45`) |

## 9-11 "A Galaxy of Stars"

Two rotating bodies. Each is an art clip in `9-11FrontGFX` plus a solid twin in `9-11Platforms` at
almost the same spot, both turning at the same rate. The course has gravity 0.75 (input-flow-audio.md
§6). They are probably small planetoids (hypothesis).

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #6859 | `PlanetoidArtA` | Art, shape 6858 (282 × 300). FrontGFX (498.7, −223.9). `_rotation −= 1` per frame while not paused or in a cutscene. | −1 °/f, one turn in 360 f = 11.25 s. | `src/as/DefineSprite_6859/frame_1/DoAction.as:1-7` |
| #6867 | `PlanetoidSolidA` | Solid, shape 6866 (247 × 286). Platforms (497, −221.75). Rotates by `speed = −1` per frame and **carries Mario**. If the point 3 px under his feet is inside the shape (shape-flag hitTest) and he is grounded, he is moved by the rotation of his offset around the centre: `xdiff = cos(rot)·d − cos(rot+speed°)·d`, same for y. On the first contact frame `xspeed −= xdiff` cancels his momentum. On leaving he inherits `xspeed += xdiff`, `yspeed += ydiff`. | — | `src/as/DefineSprite_6867/frame_1/DoAction.as:1-34` |
| #6863 | `PlanetoidArtB` | Same as #6859 with `+0.25` (one-line diff `:5`). Shape 6862 (611 × 378). FrontGFX (602.9, −1042.45). | +0.25 °/f, one turn in 1440 f = 45 s. | `src/as/DefineSprite_6863/frame_1/DoAction.as:1-7` |
| #6869 | `PlanetoidSolidB` | Same as #6867 with `speed = 0.25` (one-line diff `:2`). Shape 6868 (583 × 359). Platforms (602.7, −1039.45). | — | `src/as/DefineSprite_6869/frame_1/DoAction.as:1-34` |

The BC-2 falling platform (`DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6925_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:9-35`,
out of scope) reuses this carry code.

## BC-1 / BC-2 / BC-3 — Bowser's Castle escape

The escape route is summarised in bosses-cutscenes.md §4.6. Mario runs **left** through three areas
while a lava wall advances from the right. BC-3 ends at the warp to root `Credits`.

| Sprite | Course(s) | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|---|
| #6899 | BC-1, BC-2, BC-3 | `LavaWallEdge` | Tall invisible wall: shape 2132 scaled to about 276 × 1728 px. Instances: BC-1CamEdge x 331.05, BC-1Edge x 459.05 (y −39.95); BC-2/BC-3CamEdge (251.95, −95.75); BC-2/BC-3Edge (366.15, −262.15). Moves `_X −= 1.5` per frame while not paused or in a cutscene. In `Edge` it is the "fall" death zone (touching it kills Mario). In `CamEdge` it is the camera limit about 115–128 px ahead of it. The visible lava wall is a `#573` lava clip in each FrontGFX with the same `_X −= 1.5` clip event (e.g. `src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_573_922/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5`). | 1.5 px/f = 48 px/s. | `src/as/DefineSprite_6899/frame_1/DoAction.as:1-8` |
| #6898 | BC-1 | `LavaPoolEdge` | Static invisible floor zone (shape 6897, 2889 × 818). BC-1CamEdge (−897.8, 720.45) and BC-1Edge (−897.8, 780.45). It matches the `#573` lava pool in BC-1FrontGFX at (−896, 719). It is a 2-frame clip: frame 2 has `stop()` and an `onEnterFrame` whose pause-guarded body is empty, a leftover of the #6899 template without the move. | — | `src/as/DefineSprite_6898/frame_2/DoAction.as:1-7` |
| #6908 | BC-2 | `FallingDebrisArt` | Instance `fall1` in `BC-2FrontGFX` (−1144.1, 239.75). The art of a debris platform; inside it, two `#275` parts turn +1 °/f and −0.6 °/f. Its own load and enterFrame clip events in the layer set `speed −0.1`, `fallspeed 1`, `started false`. Once `started`, it rotates and falls 1 px per frame. The solid twin in BC-2Platforms sets `FrontGFX.fall1.started = true` when Mario lands on it. | Falls 1 px/f, −0.1 °/f. | `src/as/DefineSprite_6908/frame_1/PlaceObject2_275_10/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`, `src/as/DefineSprite_6908/frame_1/PlaceObject2_275_12/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`; layer events `src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6908_2/`; trigger `src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6925_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:24` |
| #6994 | BC-3 | `CastleExplosionBackdrop` | `BC-3BackGFX` (0, 0), depth 1, so behind everything. It holds #6972 at (−60.45, −17.75) and #6993 at (−953.05, 18.15). #6993's clip events `stop()` it on load and `play()` it once when `Char._x − BackGFX._x < −750`. | Trigger x < −750. | `src/as/DefineSprite_6994/frame_1/PlaceObject2_6993_31/CLIPACTIONRECORD onClipEvent(load).as:2`, `…/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-6` |
| #6972 | BC-3 | `CastleExplosionAnimA` | Starts on load. A 185-frame collapse animation (shapes 6934–6946) with many explosion puffs (#3879: fade in, grow, spin). Frame 2 installs the pause-aware play loop (PauseGame only); frame 185 `stop(); onEnterFrame = null`. | 185 f ≈ 5.8 s. | `src/as/DefineSprite_6972/frame_2/DoAction.as:1-11`, `frame_185/DoAction.as:1-2` |
| #6993 | BC-3 | `CastleExplosionAnimB` | Same scripts as #6972 (byte-identical; end on frame 197), but started by the x trigger above. | 197 f ≈ 6.2 s. | `src/as/DefineSprite_6993/frame_2/DoAction.as:1-11`, `frame_197/DoAction.as:1-2` |
| #6995 | BC-3 | `SlingPathBC3` | Instance `sst1` in `BC-3BackGFX` at (−2999.5, 24.65), the same spot as the course's `SlingStarBackGFX` (`trackclip = "sst1"`, `otherstar = ss1`). Launching that star `play()`s this clip (`src/as/DefineSprite_2187_SlingStarBackGFX/frame_16/DoAction.as:2-4`). **f1:** hidden, `stop()`; guide art plus text 2428. **f2:** visible; places the path node #2430 and installs the pause-aware play loop. The node flies from (−0.9, −0.75) to (−976.55, −374.55), so Mario flies about 976 px left and 374 px up in 79 frames. **f81:** `onEnterFrame = null`; the timeline wraps to f1 (hidden, `stop()`), which removes the node and ends the flight. | 79 f ≈ 2.5 s. | `src/as/DefineSprite_6995/frame_1/DoAction.as:1-2`, `frame_2/DoAction.as:1-12`, `frame_81/DoAction.as:1` |
| #2430 | BC-3 (inside #6995) | `SlingPathNode` | See 9-08. | — | `src/as/DefineSprite_2430/frame_1/DoAction.as:1-52` |

## K-1 "The Edge of Mushroom Kingdom"

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #3437 | `VanishCapHintArrow` | ×3 in `K-1FrontGFX`: (2598.4, −5.25) rotated, (2427.65, 26.75), (1366.2, 51.4). The arrow fades in under the Vanish cap. Code and flicker bug: see 9-03-2. | — | `src/as/DefineSprite_3437/frame_1/DoAction.as:1-18` |
| #3440 | `RoomCoverFade` | `K-1FrontGFX` (1233.8, 58.8). Art 3439 (154 × 200) covers a room interior. It fades out −3 α per frame while `BackGFX.inroom == true` and back in +3 per frame otherwise. Two TriggerBoxes on K-1BackGFX frame 3 write `inroom`: (1234.4, 115.95) → true, (1195.4, −31.05) → false. This matches the C-13 room triggers (level-objects.md §9.1, row 8). | Full fade 34 f ≈ 1 s. No pause test. | `src/as/DefineSprite_3440/frame_1/DoAction.as:1-11`; triggers `src/as/DefineSprite_3431_K-1BackGFX/frame_3/PlaceObject2_864_1095/CLIPACTIONRECORD onClipEvent(enterFrame).as:4`, `…/PlaceObject2_864_1097/CLIPACTIONRECORD onClipEvent(enterFrame).as:4` |

## K-2

| Sprite | Proposed name | What it is / does | Key numbers | Citations |
|---|---|---|---|---|
| #2427 | SwingingShip | ×2 in `K-2BackGFX`: (486.05, −198.85) and (1115, −292.45). Params `distance=200; basesize=150; angle=−45`, other values default (`speed` 1000 → period about 199 f). Behaviour: level-objects.md §6.12. | — | `src/as/DefineSprite_2427/frame_1/DoAction.as:1-38` |
| #2426 | `SwingAnchorPoint` | Invisible helper point inside #2427, instances `b2` and `b5`. `b2` follows the hull (`bell`); `b5` stores Mario's standing point on the deck. | — | `src/as/DefineSprite_2426/frame_1/DoAction.as:1`; users `src/as/DefineSprite_2427/frame_1/DoAction.as:67-70`, `:111-128` |
| #3524 | `SpinningHeart` | ×1 in `K-2BackGFX` at (785.05, −533.15); 12 more placements in 1-4, 3-5, 3-6, 5-7, 8-3…8-11, 8-E5-1 and M3-1. A spinning heart that heals (the SM64 heart): see below. | Idle 1 frame per tick (~2.8 s per turn). Each 25 "spin units" = +1 HP. | `src/as/DefineSprite_3524/frame_1/DoAction.as:1-46`, `frame_92/DoAction.as:1` |

### Spinning heart (#3524)

How it spins:
- 92 frames; frame 92 loops back to 2. Frame 2 places the hit box `body` (sprite 921).
- Each tick it advances `speed` frames (idle `speed = 1`) and sets
  `_xscale = sin((frame − 1 + 22.5)·4°)·100`. That fakes a 3-D spin of about one turn per 91 frames
  (`:5-17`, `src/as/DefineSprite_3524/frame_92/DoAction.as:1`).

How it heals:
- Mario triggers it by running into it on the ground (`air == false`, `|xspeed| > 2`), on the first
  frame of contact.
- Contact calls the clip-local `MarioHit(xspeed)`, which is **not** `_root.MarioHit` (`:18-22`):
  `speed = round((speed−1)·0.5) + round(|xspeed·2|)`.
- While the spin decays (`speed −= 0.2` per frame), every time the accumulated `count` passes 24 it
  adds `hpcoincount += 5`. Five HP coins make +1 HP in `CharCode`.
- When `speed` drops back to 1 it adds one last `+5` and stops (`:25-45`).
- Simulating the code: one run-through at `|xspeed|` 3 / 5 / 8 pays 4 / 10 / 23 × `+5` (= +1 HP each)
  over 25 / 46 / 76 frames. Since `CharHP` is capped at 8, a running pass is a full heal.

---------------------------------------------------------------------------

## Identical or near-identical code (diffed)

| Group | Difference |
|---|---|
| #3437 / #4118 | One line: `_root.Invisible` vs `_root.Metal` (`frame_1/DoAction.as:7`). #4118 has 13 frames, #3437 has 1; the art is the same arrow 3436. |
| #6859 / #6863 | One line: `_rotation − 1` vs `+ 0.25` (`:5`). |
| #6867 / #6869 | One line: `speed = −1` vs `0.25` (`:2`). |
| #6972 / #6993 | Byte-identical `frame_2` and end-frame scripts; only the end frame (185/197) and the art differ. |
| #6707 / #6775 | f2 and f39 byte-identical. Differences: f1 camera target (`BackGFX.Target1` vs `_parent._parent.Target3` + `CamSpeed`), message text (f44 vs f41), music frame (235 vs 246), end frame (311 → BackGFX 5 vs 295 → BackGFX and FrontGFX 3). |
| #6732 / #6737 | f2 and f10 byte-identical; f9 differs only in the sound channel (`bgsoundFX`/`BgVolume` vs `Mariosound`/`MarioVolume`). |
| #6677 f241 / f245 | Mirror images (R/L labels, `Rbox`/`Lbox`). |
| #6687 f179 / f426 | Byte-identical Bob-omb rain. f479/f482 are mirror images. |
| #6898 f2 / #6899 f1 | #6898 is #6899 without the `_X −= 1.5` line. |
| #6814 load events | 12 identical files. |
| #6605 load events | 3 variants (5 / 32 / 18 files). |
| #6758 vs #2431-type track clips | Same node #2430 and the same hidden-until-played pattern, but #6758 is self-starting and drives Mario's state itself. |

## Open questions

1. **9-03 BackGFX frames 3–4.** Frame 1 `stop()`s and nothing in scope advances it. What takes
   `9-03BackGFX` to frame 3 (the `"gone"` trigger next to the gate bar #6540)? Re-entry from 9-03-D
   puts Mario at (1100, 500), right by that trigger, so frame 3 may be the "returning" state.
2. **#6605 contents.** What art do #5002 and #6604 show in 9-05 (clouds, flowers, birds)? Why is the
   TriggerBox shape 84 placed visibly as a thin sliver at (4.3, 95.9)?
3. **9-02 wave as water.** Does Mario really swim inside the travelling wave #6527 because it lives in
   the `Water` layer? This needs an in-game check.
4. **9-08 pipes never stop.** *Resolved (session 3): wrong.* #6741's own stop test
   (`BackGFX._currentframe >= 6`) never fires in 9-08, but the Shine clip on BackGFX f3 sends FrontGFX
   to frame 1 once the Big Bully's `deadcount > 32`, and that removes both pipes. Checked in Ruffle
   0.8.0 (ingame-probe pipes-9-08).
5. **9-08 Bob-omb rain.** #6687's random Bob-ombs use the fixed 9-07 range x 425…925 even in the 9-08
   chase, where the arena scrolls toward x 2340. Late in the chase only the two Mario-aimed bombs land
   near the player.
6. **#6758 camera.** f2 and f67 set `Camcenter = this`, the clip origin at (−600, 0), not Mario. Is
   (−600, 0) the intended landing view? Mario lands near world x ≈ −650.
7. **#6770 and #6698 art.** Is #6770 a shock mark? Is #6698 really the barrier sparkle?
8. **#3437/#4118 flicker.** Confirm the 44/56 α flicker in-game (see 9-03-2).

## Proposed names

`char_id | name | evidence`

Already curated in `data/sprite_names.csv` (not re-proposed): 2427 SwingingShip, 4622 SinkingLavaPlatform.

* `2426 | SwingAnchorPoint | instances b2/b5 in SwingingShip; DefineSprite_2426/frame_1/DoAction.as:1 _visible=false; positioned by DefineSprite_2427/frame_1/DoAction.as:67-70`
* `2430 | SlingPathNode | DefineSprite_2430/frame_1/DoAction.as:13 sets charClip.frame.followpath; :32-38 drives Mario's rotation/speed/position; placed in 8 sling track clips (#2431 … #6995)`
* `3437 | VanishCapHintArrow | DefineSprite_3437/frame_1/DoAction.as:7 fades in on _root.Invisible; child 3436 is a bobbing arrow`
* `3440 | RoomCoverFade | DefineSprite_3440/frame_1/DoAction.as:3-10 alpha ∓3 on BackGFX.inroom; K-1 inroom triggers 864_1095/1097`
* `3524 | SpinningHeart | DefineSprite_3524/frame_1/DoAction.as:15 xscale=sin(frame) spin; :18-44 run-through adds hpcoincount +5 per 25 spin units`
* `4118 | MetalCapHintArrow | DefineSprite_4118/frame_1/DoAction.as:7 fades in on _root.Metal; child 3436 arrow`
* `5525 | TurboBreakDoor | DefineSprite_5525/frame_1/DoAction.as:4-8 needs Fluddpow=="T", spray, xspeed<-7; sets Platforms.turbodoor to frame 2`
* `5542 | TurboDoorSolid | instance turbodoor in 8-10/9-03-2 Platforms; frame 2 removes collision shape 2452`
* `6527 | TidalWave | DefineSprite_6527/frame_1/DoAction.as:5-9 pushes Mario xspeed-=2, *=0.8 unless Invincible/Invisible; shape 596x237`
* `6528 | TidalWavePath | 301-frame tween x 3181→-446 holding #6527; DefineSprite_6528/frame_1/DoAction.as pause-aware play`
* `6529 | TropicalIslandWater | 9-02Water child: WaterSurface (WaterLength 3200, DefineSprite_6529/frame_1/PlaceObject2_827_1/…:2-4) + wave #6528`
* `6540 | SwitchGateBar | DefineSprite_6540/frame_1/DoAction.as:10-43 sinks 160 px with WaterGurgle when BackGFX.Switched (9-03 SwitchClip)`
* `6605 | DecoClusterSky | 9-05FrontGFX holder of 37 DecoLoopRandomStart + 18 #6604 with random start/scale load events`
* `6677 | KamekWavesMode1 | Kamek 9-07 m1 clip; labels Rgoomba..Lwait; DefineSprite_6677/frame_241/DoAction.as:1-37 random summon/warp`
* `6687 | KamekWavesSides | labels LS1..RA1, Rwait/Lwait; DefineSprite_6687/frame_1/DoAction.as:12-27 RF summons; frame_179 Bob-omb rain; used in 9-07 m2/m4/m6 and 9-08 chase`
* `6691 | KamekPipeReveal | DefineSprite_6691/frame_71/DoAction.as:1 FrontGFX.nextFrame() (reveals pipe #6741); frame_121 _parent.nextFrame()`
* `6698 | MagicSparkle | 20-frame effect in rows before the barrier morph shapes in #6707/#6775; DefineSprite_6698/frame_1/DoAction.as:1-5 random start (low confidence)`
* `6707 | KamekExitTrapGoomba | DefineSprite_6707/frame_2 BossCheckpoint=true; frame_44 "…my goomba's!"; frame_311 BackGFX.gotoAndStop(5)`
* `6708 | KamekBoss907 | instance Kamek in 9-07BackGFX; labels m1..m7; DefineSprite_6708/frame_14/DoAction.as mode chain + summons`
* `6717 | BigGoombaWalkAnim | instance clip in #6738 frame 1; stops at 1/13, played while |xspeed|>1 (DefineSprite_6738/frame_1/DoAction.as:255-261)`
* `6722 | BigGoombaSuperJump | #6738 state 2; DefineSprite_6722/frame_23 yspeed=-15 inv=true; frame_24 BowserStep on landing`
* `6729 | BigGoombaTurnHop | #6738 state 3; DefineSprite_6729/frame_7 yspeed=-8; frame_17 _parent._xscale*=-1`
* `6732 | BigGoombaStomped | #6738 state 4; DefineSprite_6732/frame_22 BlueCoin; frame_28 grow+tint; frame_33 _parent.hp++`
* `6737 | BigGoombaDeath | #6738 state 5; DefineSprite_6737/frame_27 Explode9 + fade; frame_68 BackGFX.gotoAndStop(6)`
* `6738 | BigGoomba | DefineSprite_6738/frame_1/DoAction.as: hp/inv, ground-pound SompedFunction, super jump, MarioHit(1,90,-3,±5,7)`
* `6741 | GoombaPipeSpawner | DefineSprite_6741/frame_33/DoAction.as:1 attaches GoombaCode battleArena:true; frame_37 waittime random(30)+45`
* `6758 | KamekCastleSlingIntro | DefineSprite_6758/frame_1-2 Mario SlingStar fling, CharHP=8; contains path node #2430; frame_80 BackGFX.Kamek.play()`
* `6770 | KamekReactionFX | 15-frame one-shot next to Kamek at #6776 f86 (low confidence)`
* `6775 | KamekExitTrapBully | DefineSprite_6775/frame_41 "…my Big Bully!"; frame_295 BackGFX/FrontGFX gotoAndStop(3)`
* `6776 | KamekBoss908 | instance Kamek in 9-08BackGFX; labels skip/boss; DefineSprite_6776/frame_143/DoAction.as chase + aimed summons`
* `6779 | ChaseScrollWall | DefineSprite_6779/frame_1/DoAction.as:8-12 +0.5 px/f up to 1400 px; in 9-08CamEdge and 9-08Lava`
* `6814 | DecoClusterCave | 9-10-2FrontGFX holder of 12 DecoLoopJitter with random(100) start`
* `6834 | FloatingCannonBuoy | instance cannon; DefineSprite_6834/frame_1/DoAction.as:13-35 water buoyancy, drives BackGFX.cannon2 and Platforms.cannon _y`
* `6847 | FloatingCannonSolid | instance cannon in Platforms (9-03-2, M2-1); CannonClip sends it to frame 2`
* `6859 | PlanetoidArtA | 9-11FrontGFX, DefineSprite_6859/frame_1/DoAction.as:5 rotation -1/f; twin of #6867`
* `6863 | PlanetoidArtB | 9-11FrontGFX, DefineSprite_6863/frame_1/DoAction.as:5 rotation +0.25/f; twin of #6869`
* `6867 | PlanetoidSolidA | 9-11Platforms, DefineSprite_6867/frame_1/DoAction.as:7-31 rotates -1/f and carries Mario`
* `6869 | PlanetoidSolidB | 9-11Platforms, same code with speed 0.25`
* `6898 | LavaPoolEdge | BC-1Edge/CamEdge static zone under the #573 lava pool; DefineSprite_6898/frame_2/DoAction.as empty loop`
* `6899 | LavaWallEdge | DefineSprite_6899/frame_1/DoAction.as:6 _X-=1.5 in BC-1/2/3 Edge (death) and CamEdge`
* `6908 | FallingDebrisArt | instance fall1 in BC-2FrontGFX; started by BC-2Platforms 6925 (…enterFrame.as:24); falls 1 px/f`
* `6972 | CastleExplosionAnimA | 185-frame collapse with explosion puffs #3879, in #6994 (BC-3)`
* `6993 | CastleExplosionAnimB | 197-frame collapse, started when Char x - BackGFX x < -750 (DefineSprite_6994/frame_1/PlaceObject2_6993_31/…enterFrame.as:2-6)`
* `6994 | CastleExplosionBackdrop | BC-3BackGFX depth 1 holder of #6972 and #6993`
* `6995 | SlingPathBC3 | instance sst1 = trackclip of BC-3 SlingStarBackGFX; frame_2 places #2430; path (-0.9,-0.75)→(-976.55,-374.55)`
