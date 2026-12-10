# Player engine (Mario / Luigi) and FLUDD

Scope: `_root.UnpausedCharEngine` (`src/as/frame_4/DoAction.as`), `_root.CharRotationCode`
(`src/as/frame_4/DoAction_2.as`), `_root.FallSquish` (`src/as/frame_4/DoAction_3.as`), the `Char` container (sprite 2086), the Mario
animation clip (sprite 1732, instance `charClip`) with the per-state child sprites it places, and the
FLUDD pickup/effect sprites (36, 39, 42, 45, 51, 997, 2338, 2344). Luigi's clip (sprite 2085, placed on
`Char` frame 5) is mostly a copy and is not analysed here.

Conventions used below:

- Units: **px** are course (`_root.Course`) local pixels at zoom 100; **f** is one frame at
  **32 fps** (`data/root_timeline.md`). Velocities are px/f. +y is down.
- "gf(v,b,c)" is `_root.groundFriction(v,b,c)`: `sign(v) * max(|v|-b, 0) / c`
  (`src/as/frame_2/DoAction_2.as:11-30`). It is used for all friction and drag. Note `sign(0)` is -1
  but the result is 0 anyway.
- `_xscale = -100` means **facing right**, `+100` facing left (pressing Right sets -100,
  `src/as/frame_4/DoAction.as:237`, `:451`). All art faces left by default.
- Line citations without a path refer to `src/as/frame_4/DoAction.as`.

## 1. Object layout and who calls what

| Object | What it is | Evidence |
|---|---|---|
| `_root.Course` | Empty clip, scaled by `_root.coursescale`; holds all layers | `src/as/frame_3/DoAction.as:41-56` |
| `_root.Course.Char` | Linkage `Char` (sprite 2086). Holds **all physics variables** | `src/as/frame_3/DoAction.as:53` |
| `Char` frames 1-4 | Mario: 1 normal, 2 Metal, 3 Invincible, 4 Metal+Invincible | `:1219-1249` |
| `Char` frames 5-8 | Luigi equivalents (frame 5 places Luigi clip 2085) | `:1254-1284`; placement data |
| `Char.charClip` | Sprite 1732 `Mario` (or 2085 for Luigi): the animation state machine, 94 labelled frames | `data/sprites.csv` row 1732 |
| `charClip.frame` | Child sprite placed on each `charClip` frame; most move logic lives in its frame scripts | placement data (see §9) |
| Platforms / BPlatforms / Water / Lava / Ice / Puddle / Edge / CamEdge | Course layers, all hitTest'ed with shape flag `true` | `src/as/frame_3/DoAction.as:48-64` |

Platforms and BPlatforms are attached with `_visible:false`; Edge and CamEdge with `_alpha:0`
(`src/as/frame_3/DoAction.as:51-52,63-64`).

The camera never moves `Course`: `_root.MoveAllPlats(dy,dx)` shifts every layer **and `Char`**
(`src/as/frame_2/DoAction_2.as:64-101`). So `Char._x/_y` are course-local coordinates that drift with
the camera; all hitTests convert to stage coordinates as
`X*coursescale/100 + Course._x`, `Y*coursescale/100 + Course._y`.

Call chain per frame: the root `onEnterFrame` (installed by the course start code, e.g.
`src/as/frame_10/DoAction.as:16-19`, `src/as/frame_3/DoAction_3.as:1345-1348`,
`src/as/frame_5/DoAction.as:1494-1502`) calls `CharCode()` (`src/as/frame_3/DoAction.as:215-437`),
which calls `_root.UnpausedCharEngine()` only when `_root.PauseGame == false`, and then forces
`_root.Controll = true` (`src/as/frame_3/DoAction.as:309-313`).

## 2. Per-frame update order

### 2.1 `CharCode()` (outside scope, summarised for ordering)

1. Clamp `_root.Power` to `[0, TotalPower]` and `_root.WaterAmount` to `[0, TotalWater]`
   (`src/as/frame_3/DoAction.as:222-225`). Coins: every 100 coins = 1 life; every 5 `hpcoincount` =
   +1 `CharHP` while `CharHP < 8`; `Invincible` adds +1 HP every frame; `CharHP` capped at 8
   (`:244-261`).
2. Set hitbox size `tall`/`wide` (`src/as/frame_3/DoAction.as:266-308`):

| Player | `tall` no FLUDD | `tall` with FLUDD | Dive (`attack && attackFrame=="Dive"`) | `wide` otherwise |
|---|---|---|---|---|
| Mario | 34 | 40 | tall 25, wide 8 | 10 |
| Luigi | 36 | 43 | tall 23, wide 8 | 9 |

3. `UnpausedCharEngine()` if not paused, then `Controll = true` (`:309-313`).
4. Camera follow (`:314-436`); the Turbo nozzle and `Flying` state bias the camera ahead of the player
   (`:339-348`).

### 2.2 `UnpausedCharEngine()` (all inside `tellTarget(_root.Course.Char)`)

| Step | Lines | Work |
|---|---|---|
| A | 5-8 | `playpause` (message boxes) -> `Controll = false` |
| B | 9-40 | Round/clamp `blink`, `StunTime`; stun countdown (-1/f, extra -3/f in water); stun on land sets `Controll=false`; blink alpha 20/70 (20 when `blink%3==0`), else 100 |
| C | 41-48 | `lockon = (yspeed > -3)` (enables slope snapping later) |
| D | 49-68 | FLUDD switch on SHIFT rising edge, only when `attack==false` (§7.1) |
| E | 69-85 | `newstar` -> `ExitPainting`; `Star` state: `CameraZoom=100`, `yspeed*=0.95` if >7; frontflip cancel test (never fires; §10 Q3, resolved) |
| F | 86-94 | Jump buffer: rising edge of Up sets `_root.JumpPress = 7`, else `JumpPress -= 1` |
| G | 95-289 | **Air branch** (`air == true`): gravity, drag, fall counters, air control, dive/ground-pound starts, water-exit jump |
| G' | 290-616 | **Ground branch**: surface type, ground friction, refills, run detection, walking, slide start, jumps |
| H | 617-663 | Spin input (X key or L/R mashing) |
| I | 664-671 | Rocket `waterblast` flag |
| J | 672-698 | Swim animation frames |
| K | 699-830 | Vertical input (Up/Down), swim strokes, **Hover** and **Turbo** forces |
| L | 831-841 | Leave swim frames when out of water |
| M | 842-895 | Breath meter (`WaterHP`); in water: refill + water friction |
| N | 896-943 | FLUDD while diving / front-flipping (H, T, unused S) |
| O | 944-963 | Lava contact |
| P | 964-991 | Crush detection (`Squish`, `_yscale`) |
| Q | 992-999 | Pause freezes `yspeed` in water; Power regeneration |
| R | 1000-1182 | **Collision + integration sub-step loop** (§5) |
| S | 1183-1199 | Ground: `CharRotationCode()`; air: rotation decays; clamp `_rotation` to +-30 |
| T | 1200-1205 | `CharHP <= 0` -> `Faint` |
| U | 1206-1286 | Invisible-ground power timer; power-up colour frame of `Char`; `_root.jumpspeed` per character |
| V | 1287-1298 | Step sound selection |
| W | 1299-1315 | Power-up timer countdown |
| X | 1316-1339 | Frozen states and **animation selection** (§8) |
| Y | 1340 | `_root.CharXscale = Char._xscale` |

### 2.3 Handler order across clips (measured)

The code does not show in which order the different clips' `onEnterFrame` handlers run. It was
measured with the harness in [`tools/research/avm1-order/`](../../tools/research/avm1-order),
which runs SM63's clip tree in Ruffle 0.8.0. In each frame:

1. Handlers on **script-created clips run first, newest-created first.** Changing state with
   `charClip.gotoAndStop(label)` creates a new `charClip.frame` child, so that child's handler
   (spin, dive, run, ground pound, rocket …) runs first on the next frame.
2. Then clips placed on a timeline (older).
3. **`_root.onEnterFrame` runs last.** That is `CharCode()` → `UnpausedCharEngine()`.
4. A frame script reached via `gotoAndStop` from inside a handler runs right after that handler
   returns, in the same frame, before the next frame's handlers.

So the effective per-frame order is: **state child handlers → `Char` handler (FLUDD sound loop) →
engine (steps A–Y above)**. Velocity that a state handler adds is therefore affected by the
engine's friction and gravity *in the same frame*, before the sub-step integration (step R).
*Measured in Ruffle and re-measured in Adobe Flash Player 32.0.0.387: the order test gives the
same output line for line in both (`tools/research/avm1-order/results-flash-32.0.0.387.txt`).*

## 3. State variables

### 3.1 On `_root.Course.Char`

Initial values from `StartChar` (`src/as/frame_3/DoAction.as:73-111`).

| Variable | Meaning | Units / values | Init | Main evidence |
|---|---|---|---|---|
| `_x`, `_y` | Feet position (origin at the feet) | px, course-local | spawn | `:1179-1180` |
| `xspeed`, `yspeed` | Velocity | px/f; +y down | 0 | everywhere |
| `_xscale` | Facing: -100 right, +100 left | +-100 | `_root.CharXscale` | `:237,247` |
| `_yscale` | Crush squash (shrinks under ceilings) | 70..100 % | 100 | `:967-990` |
| `_rotation` | Body tilt (slope / hover lean) | deg, clamped +-30 except SlingStar | 0 | `:1195-1199` |
| `_alpha` | 50 while Invisible | % | 100 | `:1231` |
| `air` | Not standing on Platforms/BPlatforms | bool | true | `:1032-1071` |
| `Water` | Point `(x, y - tall/4)` is in `Course.Water` | bool | false | `:1010-1031` |
| `Ice`, `Puddle` | Ground surface under `(x, y+3)` | bool | false | `:299-314` |
| `attack` | A special state owns the character | bool | false | |
| `attackFrame` | Name of special state = `charClip` label (§8) | string | "" | |
| `frame` | Normal animation index: 1 stand, 2 walk, 3 rise, 4 fall, `"swim1"`, `"swim2"` | | 1 | `:174-178,317,438,677,693` |
| `tall`, `wide` | Hitbox height / half width | px | 35/10, then §2.1 | |
| `lockon` | Allow downward slope snapping this frame | bool | true | `:41-48,1090` |
| `blink` | Invulnerability frames after a hit | f | 0 | `:9-40`; `MarioHit` |
| `StunTime` | No-control frames after a hit | f | 0 | `:11-24` |
| `hurt` | Set by `MarioHit`; never read in scope | bool | false | `src/as/frame_3/DoAction_3.as:12` |
| `hitwall` | Wall bonk in progress (`hurt2`) | bool | | `src/as/frame_3/DoAction_3.as:1275` |
| `setXspeed`, `setYspeed` | Knockback applied on `hurt1` frame 4 | px/f | | `src/as/frame_3/DoAction_3.as:63-64` |
| `doublejump` | Jump combo index 0,1,2 (3 = dead press) | int | 0 | `:534-612` |
| `doublejumpcount` | Ground frames left to chain next jump | f, set 9 | 0 | `:293-298,537,568` |
| `runtap`, `runcount` | Double-tap run detector: "", "R"/"L", "Right"/"Left"; window | f, set 9 | "" | `:391-433` |
| `spincount` | Last horizontal key for mash detection: "R"/"L"/0 | | 0 | `:624-647` |
| `spinattackcounter` | Direction changes counted | int | 0 | `:630,642` |
| `spinattackcount` | Window before mash count resets | f | 0 | `:617-623` |
| `divewaitcount` | Air dive/ground-pound lockout; set 7 by `MarioHit` | f | 7 | `:181-186`; `src/as/frame_3/DoAction_3.as:21` |
| `fallcount` | Frames falling with `yspeed > 7` (feeds landing lag) | f | 0 | `:132,155,161` |
| `hurtfallcount` | Fall-damage arming counter, 0..7 | | 0 | `:139-151` |
| `fallingyspeed` | Fall speed sample for `FallSquish` | px/f | 0 | `:122,126` |
| `fallingsfx` | "Mario-Fall" scream already played | bool | | `:145,292` |
| `landtime` | Landing-lag length for state `land` | f, 1..3 | 0 | `:1037-1060` |
| `Squish` | Head is inside Platforms while grounded | bool | false | `:984-990` |
| `swimup`, `swimupcount` | Swim stroke in progress / its age | bool, f | false, 0 | `:690-736` |
| `underwatercount`, `abovewatercount` | Breath drain / refill timers | f | 0 | `:842-895` |
| `canChangeFludd`, `changeFludd` | SHIFT edge detector | bool | true, false | `:49-63` |
| `icedive` | Previous frame was on a >25 deg ice slope | bool | | `src/as/frame_4/DoAction_2.as:109-121` |
| `groundrot`, `speedslide`, `rotation`, `frontpointX/Y`, `backpointX/Y`, `hitplatform`, `distance`, `count` | Slope probe scratch | deg / px | | `src/as/frame_4/DoAction_2.as` |
| `repeats`, `i`, `waterrepeats`, `soundj`, `hurtfall`, `nohurt`, `fluddchanged` | Scratch | | | |
| `charClip.speed` | Spin angular speed (also SlingStar / DiveSpin) | frames/f | 15 on spin start | `src/as/DefineSprite_1732_Mario/frame_9/DoAction.as:1` |
| `charClip.chargeframe` | Rocket charge frame, shared by the 3 rocket sprites | 0..24/39 | | `src/as/DefineSprite_1365/frame_1/DoAction.as:16` |

### 3.2 Globals on `_root` used by the player

| Variable | Meaning | Values | Evidence |
|---|---|---|---|
| `gravity` | Gravity | 1 (0.8 in 8-13/14, 0.75 in 8-15/16, 9-11) | `src/as/frame_3/DoAction_2.as:382-386,403`; `src/as/frame_3/DoAction.as:12-19` |
| `jumpspeed` | Current jump speed | 10 Mario, 11 Luigi (rewritten every frame) | `:1250,1285` |
| `Controll` | Player input allowed this frame | bool | `:7,22`; `src/as/frame_3/DoAction.as:312` |
| `playpause` | Dialog pause (engine still runs) | bool | |
| `PauseGame` | Full pause (engine skipped) | bool | `src/as/frame_3/DoAction.as:309` |
| `JumpPress`, `LastFrameJumpPress` | Jump buffer | 7 on press, -1/f | `:86-94` |
| `Fluddpow` | Nozzle: "" none, "H" hover, "R" rocket, "T" turbo ("S" never assigned) | | §7 |
| `WaterAmount`, `TotalWater` | FLUDD tank | 0..10000 | `src/as/frame_3/DoAction_2.as:3` |
| `Power`, `TotalPower` | FLUDD pressure | 0..100 | `src/as/frame_3/DoAction_2.as:5` |
| `waterblast` | Rocket is being charged this frame | bool | `:664-671` |
| `DiveRot` | Nozzle aim angle written by dive/flip sprites | deg | §7.5 |
| `CharHP` | Health | 0..8 | `src/as/frame_3/DoAction_2.as:438` |
| `WaterHP` | Breath | 0..8 | `src/as/frame_3/DoAction_2.as:439` |
| `hpcoincount` | Coins toward next HP | 0..5 | `src/as/frame_3/DoAction.as:250-256` |
| `Metal`, `Invisible`, `Invincible`, `WingCap`, `PowerTimer` | Caps and their shared timer | f | `:1299-1315` |
| `AntiSquish` | Frames during which crush is ignored | f | `:964-965`; set 0 at `src/as/frame_3/DoAction.as:154` |
| `CanSwitchFludd` | SHIFT switching allowed | bool | `src/as/frame_3/DoAction.as:124` |
| `StepSound`, `defaultstep`, `changestep` | Footstep sample | | `:1287-1298` |
| `Fluddaniout` | Spray clip frame carried across clip swaps | 1..5 | `src/as/DefineSprite_1182/frame_1/DoAction.as:16-22` |
| `respawnblink` | Blink after respawn | 90 | `src/as/frame_3/DoAction_2.as:428` |

## 4. Physics constants

All set once in `src/as/frame_3/DoAction_2.as` (lines 3-5, 403-423) unless noted.

| Constant | Value | Used for |
|---|---|---|
| `gravity` | 1 | +g/f in air (`:118`) |
| `bounce` | 0.5 | wall rebound (`:1138-1159`) |
| `walkspeed` | 1.2 | ground accel /f (`:449`) |
| `tapwalkspeed` | 0.6 | ground accel, tap keys (Wii only, see §6.1) |
| `IceAccel` | 5 | accel divisor on ice (1.2/5 = 0.24) |
| `PuddleAccel` | 2.2 | accel divisor on puddles (0.545) |
| `Mariojumpspeed` / `Luigijumpspeed` | 10 / 11 | |
| `airwalkspeed` | 5 | air-control target speed |
| `airmaxWalkspeed` | 20 | air-control divisor (`/ (20/3)` = 15 %/f) |
| `airtapspeed`, `airmaxtapWalkspeed` | 2.5, 30 | tap air control (Wii only) |
| `Divespeed` | 35 | dive horizontal target |
| `Hoverspeed` | 0.92 | hover force base |
| `RocketBlast` | 25 | rocket impulse |
| `turbospeed` | 75 | turbo horizontal target |
| `risespeed` | 0.1 | Up/Down held in air |
| `waterBounce1`, `waterBounce2` | 13, 0.5 | not referenced in scope |
| `WaterDrownSpeed` | 80 | f per breath unit underwater |
| `WaterHealSpeed` | 8 | breath refill every 9 f |
| `TotalWater` | 10000 | tank |
| `TotalPower` | 100 | pressure |
| `respawnblink` | 90 | f |

Hard-coded numbers inside the engine are given where each mechanic is described.

### 4.1 Derived numbers (computed from the code, g = 1)

Simulated with the exact air-frame order of §6.2 (ignoring collisions):

| Quantity | Value | Derivation |
|---|---|---|
| Terminal fall speed | **15.67 px/f** | fixed point of `v = gf(gf(v+1, 0.2, 1.05), 0, 1.001)` = 0.8/0.05105 |
| Walk top speed | 7.2 px/f after accel (6.0 after friction) | `v = (v-0.3)/1.15 + 1.2` |
| Run top speed | **10.0 px/f moved** (11.8 is the brief value right after the run handler's +1.8) | the Run handler runs before the engine (§2.3), then ground friction (G′), then integration (R): fixed point of `v = (v + 1.8 - 0.3)/1.15` |
| Air-control speed | approaches 5 px/f at 15 % of the gap per frame; never brakes above 5 | `:236` |
| Single jump apex (v0 = 10) | 60 px Up held (27 f to land), 55 px released | |
| Double jump (12.5) | 92 / 84 px | |
| Triple jump (15) | 119 px (Up held or not) | The held-Up bonus (step K) needs `attack == false`; flips set `attack = true`. The earlier "131 held" was wrong |
| Backflip (12) | 77 px (Up held or not) | same reason |
| Dive roll-out (6.67) | 26 px (Up held or not) | same reason |
| Luigi single (11) | 72 / 66 px | |

**Measured in the game** (ingame-probe `physics-lab`: a flat floor drawn far above 1-1, scripted
keys, positions taken relative to the Platforms layer). Adobe Flash Player 32.0.0.387; Ruffle 0.8.0
gives the same values within 0.3 px (`tools/research/ingame-probe/physics-lab/results.txt`).
Heights are above the take-off point; "held / tapped" is Up held through the air or pressed for
1-2 ticks.

| Move | Mario | Luigi |
|---|---|---|
| Walk top speed | 7.2 px/f moved, 99 % after 30 f | same |
| Run top speed (double-tap) | 9.95 px/f moved (`xspeed` reads 11.8 between handlers) | same |
| Single jump | v0 -10; 60.6 / 54.9 px; 26 / 23 f in the air | v0 -11; 72.6 / 65.8 px; 29 / 26 f |
| Double jump | v0 -12.5; 93.7 / 85.8 px | v0 -13.5; 108.3 / 99.3 px |
| Triple jump (`frontflip`) | v0 -15; 120.6 / 119.8 px; 36 f | v0 -16 plus the sprite lift; 159.2 / 159.3 px; 44 f |
| Backflip (from the Dive slide) | v0 -12; 78.2 px; 28 f | v0 -13; 91.2 px; 31 f |
| Dive roll-out (`diveflip`) | v0 -6.67; 25.9 px | v0 -7.33; 31.2 px |

So walking and running are identical for the two characters; Luigi differs only in jumps
(`jumpspeed` 11) and his triple jump's lift. Positions are stored in twips (1/20 px), which
is why moved distances come in multiples of 0.05.
| Hover from rest, Power 100 | 67 f, rises ~81 px, uses 469 water | §7.2 |

## 5. Collision

### 5.1 Method

Everything is point sampling with `MovieClip.hitTest(x, y, true)` (shape test) against whole course
layers. There are no boxes or line segments. Movement is split into
`repeats = clamp(ceil((|xspeed|+|yspeed|)/5), 1, 50)` sub-steps (`:1000-1006`); in every sub-step the
probes below run **before** moving by `xspeed/repeats, yspeed/repeats` (`:1179-1180`). The position
after the last sub-step is therefore only resolved on the next frame.

`invisground` is a child of `Platforms`; when `_root.Invisible == true` every Platforms probe also
requires the point **not** to be in `Platforms.invisground` (walk through those walls). BPlatforms
(semisolid) only collide with the feet probes, and the push-up / snap loops for them require
`yspeed >= -3`, so they are passable from below.

### 5.2 Probes per sub-step (`:1008-1182`)

| Order | Point (course-local) | Layer | Effect |
|---|---|---|---|
| 1 | `(x, y - tall/4)` | Water | `Water = true` (on entry with `yspeed > 7`: `yspeed *= 0.7`, splash; on any entry `yspeed *= 0.9`); also `doublejump = 0`. Else `Water = false` (`:1010-1031`) |
| 2 | `(x, y)` | Platforms or BPlatforms | Ground: `air = false`, landing lag (§6.6), `fallcount = 0`, `hurtfallcount--`, `FallSquish()`, `yspeed = min(0, yspeed)`. Else `air = true` (`:1032-1071`) |
| 3 | `(x, y - 3)` | Platforms (not while crushed) or BPlatforms with `yspeed >= -3` | `while`: `_y -= 1`, `xspeed *= 0.98` (0.997 in Dive), `FallSquish()`, `yspeed = min(0, yspeed)` (`:1072-1085`) - step-up / embed resolution, max 1 px per iteration, unbounded loop |
| 4 | if `lockon` and not `Water`: `(x, y+5)` solid and `(x, y-1)` free | Platforms, then BPlatforms (`yspeed >= -3`) | `while`: `_y += 1`, `xspeed *= 0.98` (0.998 Dive), `frame = 2` - downhill snapping (`:1086-1118`) |
| 5 | `(x +- (wide-1), y - tall*_yscale/200)` | Platforms | `while`: push `_x` 1 px away (skipped while crushed) (`:1119-1129`) |
| 6 | `(x +- wide, same y)` | Platforms | Wall hit: bonk (`HitWall`) or rebound (§6.11) (`:1130-1161`) |
| 7 | `(x, y - tall + 1)` | Platforms | Ceiling: `FallSquish()`, `yspeed = max(yspeed, -3)` (`:1162-1166`) |
| 8 | `(x, y - tall*_yscale/100)` | Platforms | `while`: `_y += 1` (only if not `Squish` or `yspeed < -1`) (`:1167-1173`) |
| 9 | `(x, y - tall/2)` | Edge | Death pit: `attack=true, attackFrame="Fall"` (`:1174-1178`) |
| 10 | - | - | `_x += xspeed/repeats; _y += yspeed/repeats` |

Other single-point probes in the frame: Ice/Puddle at `(x, y+3)` (`:299-314`); Lava at `(x, y)`
(`:944`); crush head `(x, y - tall)` + feet `(x, y)` (`:965`); water depth tests at `(x, y)`,
`(x, y - tall)`, `(x, y - tall/2)`, `(x, y - 12)`, `(x, y + 5)` (`:99,275,791,796,844-846`); ground
pound is refused if Platforms/BPlatforms is at `(x, y+5)` (`:186`).

### 5.3 Slopes (`_root.CharRotationCode`, `src/as/frame_4/DoAction_2.as:1-123`)

Runs once per frame after the loop when `air == false` (`:1183-1186`). Two feelers at
`x -+ 5*cos(rot)` start 15 px below the feet minus the current tilt and step up 5 px at a time (up to 9
tries); each one is then refined pixel by pixel until it sits on the first solid pixel with solid 7 px
below. Then `rotation = atan2(back.y - front.y, back.x - front.x)` in degrees, `groundrot = rotation`,
`speedslide = clamp(sin(rotation), -0.5, 0.5)`; slope sliding only on Ice (`xspeed += 0.3*speedslide`)
and Puddle (`0.1*speedslide`). Normal ground has **no** slope acceleration while walking. The body
eases `_rotation += (rotation/2 - _rotation)/2`. Two consecutive frames on Ice with `|rotation| > 25`
force a `Dive` slide (`icedive`).

In air the tilt decays: `_rotation = gf(_rotation, 3, 1.3)` (`:1192`). `_rotation` is clamped to
[-30, 30] unless in SlingStar (`:1195-1199`).

The dive sprites (§6.8) have their own, steeper slope code with real slope acceleration.

Bug: the refinement loops increment `count` and break at `count > 50`, but the reset is misspelt
`coint = 0` (`src/as/frame_4/DoAction_2.as:17,29,61,73`). `count` is a `Char` variable that is never
initialised, so it is `NaN` (measured in Ruffle) and the cap never fires: the loops are uncapped,
not limited to one step. The same `coint` typo exists in the dive sprite (`src/as/DefineSprite_1103/frame_1/DoAction.as:76`),
where `count` is at least reset on frame 1 (`:4`; the SDive copy 1193 lacks that reset).

## 6. Moves and states

### 6.1 Input mapping (`src/as/frame_2/DoAction_2.as:102-283`)

| Helper | Keys (non-Wii) | Role |
|---|---|---|
| `KeyUP` | Up, A, S, D | jump / swim / rise |
| `KeyDOWN` | Down | dive / slide / sink |
| `KeyLEFT` / `KeyRIGHT` | Left / Right | walk |
| `KeySPACE` | Space, C | FLUDD |
| `KeySPIN` (= `KeyX`) | X | spin |
| `KeyZ` | Z | ground pound |
| `KeySHIFT` | Shift | switch nozzle |
| `KeyTapUP` / `KeyTapDOWN` | `;` (186) / `'` (222) | same as Up / Down in swim and turbo code |
| `KeyTapLEFT/RIGHT` | **none**: return `undefined` unless `_root.WiiMode` | so all `tapwalkspeed`/`airtapspeed` paths are Wii-mouse only |

Some sprites read raw keys instead (`Key.isDown(37/39)` in walk-cycle and rocket code).

### 6.2 Air frame (`air == true`, `:95-289`)

Out of water:
1. `yspeed += g` (`:118`).
2. `fallingyspeed = gf(yspeed, g/5, 1.05)` (WingCap with `PowerTimer` and `yspeed > 3`: first
   `yspeed -= g/6`, then `gf(yspeed, g/4.5, 1.07)`) (`:119-127`).
3. If `yspeed > 0`: fall counters (§6.13); `yspeed = gf(yspeed, g/5, 1.05)` (`:128-158`). Else
   `fallcount = 0`, `hurtfallcount--`.

In water (`Water == true`): gravity applies only if `(x, y - tall/2)` is also in water: `+g/3`
(`+g/2` with Metal, `+g/3` in Star state) (`:97-113`); then `yspeed = gf(yspeed, 0.05, 1.01)`.
Between the `tall/4` and `tall/2` marks there is no gravity at all: this is the floating surface band.

4. Always: `yspeed = gf(yspeed, 0, 1.001)`, `xspeed = gf(xspeed, 0, 1.001)` (`:166-167`).
5. If `attack == false`: `frame = 4` if `yspeed > 2` else 3 (not in water); air dive / ground pound
   start (§6.8, §6.9); air control with `Controll`:
   `Right: xspeed -= min((xspeed - 5)/(20/3), 0)`, `_xscale = -100`; Left mirrored (`:234-253`).
   With Hover active the same term is applied again with divisor 20 and `_rotation += -5/+5`.
6. Water-surface jump (any `attack`): Up, `(x, y-12)` dry, `(x, y+5)` wet, `-5 < yspeed < 1`,
   `Controll`, not `Squish` -> `yspeed = yspeed*0.7 - jumpspeed/1.5` (-6.67 Mario), splash (`:275-286`).
7. `runcount = 0`, `runtap = ""`.

Later in the frame (step K, `:699-745`, requires `attack == false`, `Controll`, not `playpause`):
Up held in air: `yspeed -= 0.1` (longer jumps while held; because step K needs `attack == false`, this
never applies during a triple jump, backflip or roll-out, which was confirmed in play). Down held: `yspeed += 0.1`
(+0.2 more in water).

### 6.3 Ground frame (`air == false`, `:290-616`)

1. `fallingsfx = false`; `doublejumpcount--` (min 0), at 0 `doublejump = 0`.
2. `Ice`, `Puddle` probes; `frame` 3/4 -> 1; `FallSquish()`; `yspeed = min(0, yspeed)`.
3. Friction (`StunTime == 0` / `> 0`):

| Surface | Normal | Dive slide |
|---|---|---|
| Ground | `gf(x, 0.3, 1.15)` / `gf(x, 0.15, 1.075)` | `gf(x, 0.2, 1.05)` / `gf(x, 0.1, 1.025)` |
| Puddle | `gf(x, 0.15, 1.07)` / `gf(x, 0.075, 1.035)` | `gf(x, 0.1, 1.015)` / none (no friction while stunned) |
| Ice | `gf(x, 0.05, 1.01)` / `gf(x, 0.025, 1.005)` | `gf(x, 0.04, 1.007)` / `gf(x, 0.02, 1.0035)` |

(`:321-385`.) Note: on Puddle the "normal" rule at `:352` is guarded by `!(attack && Dive)` so dive
and normal rules are exclusive.

4. Puddle: `WaterAmount += 250`/f. Always on ground: `Power = TotalPower` (`:386-390`).
5. Run detection (§6.5), walking (§6.4), slide start: Down with `attack == false` ->
   `attack = true, attackFrame = "Dive"` without impulse (`:504-508`).
6. `if (attack && attackFrame !== "Land") doublejump = 0` (`:510-513`). The state is named `"land"`
   (lower case), so this also fires during landing lag (open question Q2).
7. Jumps (§6.6).

### 6.4 Walking

`attack == false`, `Controll`: Right -> `frame = 2`, `xspeed += 1.2` (`/5` Ice, `/2.2` Puddle),
`_xscale = -100`; Left mirrored (`:434-469`). Friction is applied before accel in the same frame, so
the top speed is 7.2 px/f at the moment of moving (6.0 after the next friction). Walk-cycle playback
is driven by speed: `frame += xspeed` (sub-clip frames 1..80, two footsteps at 10-20 and 50-60), and
after 92 frames with `|xspeed| < 1` the `Idle` (or `Idle2` if `CharHP <= 3`) loop plays. That
holds only once Mario has moved: a fresh 1093 never sets `count`, so `count++` makes it `NaN`,
`count < 92` is false, and Idle shows at once until `|xspeed| >= 1` resets `count` to 0 (found
while porting the engine to C)
(`src/as/DefineSprite_1093/frame_1/DoAction.as`). Inside 1093, label `Idle` (frame 81) places the
978-frame clip 1075, and `Idle2` (frame 82) places 1092. **`Idle2`** repeats 12 times and then enters
`Sleep` (`src/as/DefineSprite_1092/frame_37/DoAction.as:1-11`). *(Corrected in review. The
previous text attributed this loop to `Idle`; see luigi.md.)* Sleep snores and ends on any key; its frame 31
clears `attack` (`src/as/DefineSprite_1475/frame_11/DoAction.as`, `frame_31`).

### 6.5 Run (`attackFrame = "Run"`, sprite 1478)

Trigger (ground, `attack == false`, `Controll`, `spinattackcounter <= 1`): press a direction ->
`runtap = "R"/"L"`, `runcount = 9`; release -> `"Right"/"Left"`; press the same direction again before
`runcount` expires -> `Run` (`:391-433`). In Run (`src/as/DefineSprite_1478/frame_7/DoAction.as`):
on ground, holding the facing direction adds `walkspeed*1.5 = 1.8` /f (`/IceAccel`, `/PuddleAccel`);
run ends (`attack = false`) on releasing the facing direction, pressing the opposite one, or Up / Down /
Space (`:42-45`); in air it ends once `count` (+0.2/f from 1) exceeds 3, i.e. after about 10-11 air frames
(`:49-57`). Top speed: 10.0 px/f moved (see §4.1 and §2.3). Run is in the "special" list, so its label has no nozzle prefix
and the engine does not zero its velocity (§8).

### 6.6 Jumps (`:514-615`)

Common conditions: `attack == false`, `KeyUP()`, `_root.JumpPress > 0` (Up pressed within the last
~7 frames), `Controll`, `Squish == false`, `yspeed >= -3`, `Water == false`. Sets `lockon = false`,
`frame = 3`. Combo index `doublejump`, chain window `doublejumpcount = 9` ground frames:

| `doublejump` | Name | Velocity | Extra | Sound |
|---|---|---|---|---|
| 0 | single | `yspeed = min(-jumpspeed, yspeed)` = -10 | | Mario Jump-1 / 1b |
| 1 | double | `-jumpspeed - 2.5` = -12.5 | | Mario Jump-2 |
| 2 (or 3) and `|xspeed| > 3` | triple (`frontflip` state) | `-jumpspeed - 5` = -15 | `xspeed -= (xspeed -+ 15)/5` toward 15 in facing dir; `doublejump = -1` | Mario Tripple Jump |
| 2 and `|xspeed| <= 3` | none | no velocity change | counter advances to 3 | |

Afterwards `if (doublejump >= 3) doublejump = 0; doublejump++` (`:608-612`). Water landing resets
`doublejump = 0` (`:1026`).

Metal Mario in water: Up with `JumpPress > 0` and `yspeed >= -3` -> `yspeed = min(-jumpspeed*1.25, yspeed)` (-12.5) (`:516-522`).

Landing lag (`:1035-1061`), computed on the sub-step that first touches ground if `yspeed < 16`:
`landtime = round(fallcount/8) - 2`; Up held: `-3`, and if also Left/Right and `landtime >= 1`: `-2`
(min 1); then `landtime -= min(|xspeed/1.5|, 3)`. If `yspeed > 3` and `attack == false`: `landtime > 0`
-> clamp 1..3 and state `land`; `landtime < 1` with Up held -> `landtime = 1`, state `land`.
Sprite 1466 ends `land` when its counter (starting -1, `count++ > landtime`) passes `landtime`, i.e.
on the `landtime+3`-th handler call, or immediately when airborne
(`src/as/DefineSprite_1466/frame_1/DoAction.as:1-17`). Its re-jump shortcut calls `_root.KeyUp()`
(wrong case, undefined in SWF 8), so it never fires (hypothesis: case-sensitive lookup).

`EJump` (sprite 1470) is entered only from an external object (`src/as/DefineSprite_3375/frame_1/DoAction.as:15`);
it chooses a "jump" or "midjump" animation from `landtime` 1 / 2 and clears `attack` at frame 8 or 21.

### 6.7 Backflip and dive roll-out (from the dive slide, sprite 1103 and copies)

Both are started by the `Dive` child sprite while on ground (`src/as/DefineSprite_1103/frame_1/DoAction.as:157-191`):

| Move | Condition | Effect |
|---|---|---|
| Backflip | Up, `|xspeed| < 5`, holding the direction **opposite** to facing | `xspeed *= 0.75`, then `xspeed -= (xspeed +- 30)/5` (toward 30 backwards), `yspeed = min(-jumpspeed - 2, yspeed)` = -12 |
| Roll-out (`diveflip`) | sprite frame > 2, Up, `|xspeed| > 3`, `|rotation| < 25`, not holding the facing direction | `xspeed -= (xspeed -+ 15)/5`, `yspeed = min(-jumpspeed/1.5, yspeed)` = -6.67 |

Backflip sprite 1113 (22 f): frames 4-14 air control at 1/1.5 strength; from frame 15 Down -> Dive,
Z -> ground pound, touching ground with `yspeed > -3` ends it; frame 22 clears `attack`
(`src/as/DefineSprite_1113/frame_4/DoAction.as`, `frame_15`, `frame_22`). Roll-out sprite 1109 is 9 f
and clears `attack` on frame 9.

Triple jump (`frontflip`, sprite 1118, 30 f): from frame 3 Down -> Dive (WingCap: Flying), Z -> ground
pound, landing ends it, 1/1.5 air control; frame 10 with WingCap -> `Flying`; frame 30 clears
`attack` (`src/as/DefineSprite_1118/frame_3/DoAction.as`, `frame_10`).

### 6.8 Dive (`attackFrame = "Dive"`)

Air start (`:193-233`): Down, `attack == false`, not in water (or Metal), `divewaitcount <= 0`:
`xspeed -= (xspeed -+ 35)/5` (20 % toward 35 px/f in the facing direction), `yspeed += 3`; with
WingCap instead `Flying`, `yspeed *= 0.5`. `divewaitcount` drops 1/f in air (4/f if neither Down nor Z
is held) and is only refilled to 7 by `MarioHit`, so it is just a short post-hit lockout. The same
dive impulse is available from backflip (frame 15+), frontflip (frame 3+) and FLUDD front flips
(`src/as/DefineSprite_1241/frame_3/DoAction.as:10-35`). Ground start: Down while standing (§6.3), no
impulse.

Dive sprite 1103 (copies 1225 H, 1297 T, 1380 R; 1193 for "S"), 10 f:
- In air the body is aimed along the velocity, `rotspeed` eased 1/10 with `gf(.,0.1,1.15)`, max 15
  deg/f (`:9-63`). Leaving the ground adds `yspeed -= sin(groundrot)*xspeed*0.75` when `groundrot < 0`
  (radians/degrees mix: `groundrot` is degrees, hypothesis that this is a bug) (`:21-30`).
- On ground: own slope probe (front/back 5 px, step 0.5 px, 25 px reach) and slope push
  `xspeed += clamp(sin(rot), -1, 1)` (x0.75 Ice, x0.9 Puddle) (`:66-136`).
- `_root.DiveRot = _rotation` every frame (nozzle aim) (`:137`).
- Air steering at 1/8 strength (`:138-153`).
- Get-up: stops on frame 3; resumes (frames 4-10, then `attack = false`) when on ground and
  (`|xspeed| < 1` and Down released, or Up with `|xspeed| < 3`) on a slope `<= 15` deg (`<= 3` on Ice),
  or when swimming (`:192-206`).
- WingCap: if after 3 frames speed > 7 and rising, `flying`; after 20 frames -> `Flying` (`:207-215`).

Hitbox shrinks to tall 25 / wide 8 (§2.1). Wall contact during a dive at any speed only rebounds
(the bonk rule excludes Dive unless `|xspeed| > 11` and `attack == false`; see §6.11).

### 6.9 Ground pound (`attackFrame = "Ground"`, sprite 1480, 43 f)

Start in air (`:186-192`): Z, `attack == false`, not in water (or Metal), `divewaitcount <= 0`, no
Platforms/BPlatforms at `(x, y+5)` -> `xspeed = yspeed = 0`. Also from backflip/frontflip.
Sprite (`src/as/DefineSprite_1480/`): frames 1-12 hang (`yspeed = -g`, `xspeed = 0`); frame 13
`yspeed = 8`, then each frame `+g/2` (another `+g/2` while `yspeed < 3`), `xspeed *= 0.95`, weak air
control (divisor 20); engine gravity still applies on top. Landing -> label `hit` (28): `xspeed *= 0.8`
per frame; frame 43 clears `attack`. Entering water (non-Metal) or `yspeed < 1` -> `end` (36).

### 6.10 Spin (`attackFrame = "Spin"`, sprite 1139)

Trigger (`:617-655`): X (`KeySPIN`) or `spinattackcounter >= 4`, with `attack == false` and
`yspeed > -3`. Mash detection: each new press of Right sets `spinattackcount = 15 - 3*counter`, of
Left `11 - counter`, incrementing `spinattackcounter` while the window is open; it resets when the
window expires. While spinning, 3 more direction changes give `speed = speed*0.8 + 15` (`:656-663`);
the same applies to `DiveSpin` and `SlingStar`.

Entering label `Spin` (or `HSpin`/`TSpin`/`RSpin`) runs `speed = 15` and, if airborne, `yspeed > -3`
and `Metal == false`: `yspeed = yspeed*0.5 - 5` (spin hop) (`src/as/DefineSprite_1732_Mario/frame_9/DoAction.as`,
same at frames 31, 44, 57).
Per frame (`src/as/DefineSprite_1139/frame_1/DoAction.as`): speed decay `gf(s, 0.5, 1.1)` above 7,
else `gf(s, 0.1, 1.03)`, extra `gf(s, 0.3, 1.1)` in water, min 1; ends when `s <= 5` on ground or
`s <= 3` in air (about 11 f / 21 f from 15). In air without Down: `yspeed = gf(yspeed, 0.3, 1.05)`
(`0.1, 1.03` when `s <= 7`) and lift `yspeed -= sqrt((s+1)/30)/3` (0.24 at s=15); in water extra lift
`sqrt((s+1)/20)/2`. Down in air (drill): `s = max(10, s+1)`, `yspeed += sqrt((s+1)/50)/5`. Air
control at 1/1.5 strength.

### 6.11 Walls and bonk (`:1130-1161`, `src/as/frame_3/DoAction_3.as:1269-1297`)

Wall probe hit at `x + wide` (right) or `x - wide`:
- Bonk (`_root.HitWall()`) if `|xspeed| > 11` and (`attack == false` or Run or Flying); or Run/Flying
  with `|xspeed| > 5`; or Lava state on ground, dry, `|xspeed| > 4`; or Flying on ground, dry,
  `|xspeed| > 3`. `HitWall` sets `hitwall`, state `hurt2`, faces the wall, zeroes speed, "Mario-Squish".
  `hurt2` (sprite 1447) then knocks back `yspeed = -4`, `xspeed = 5` away from the wall at frame 11,
  waits for ground, waits for any key, frame 32 clears `attack`. No damage.
- Otherwise, holding into the wall: `xspeed = min(xspeed, -xspeed*0.5)` then `gf(xspeed, 3, 1)`;
  not holding: `xspeed = min(xspeed - 1, -xspeed*0.5)` (right wall; left mirrored with `max(xspeed+1, ...)`).

There is **no wall jump** in this engine.

### 6.12 Swimming

In water (`Water == true`): every frame `yspeed = gf(yspeed, 0.05, 1.1)`, `xspeed = gf(xspeed, 0.05, 1.05)`,
`WaterAmount += 500`, `Power += 3` (`:878-884`). Swim stroke (`:699-737`): Up (or `;`) while
`attack == false`: net `-0.1 + 0.1`, plus `-0.2` while `swimup`; on a new stroke (`swimup == false`,
not Metal): "sound - Water", `yspeed -= 6` (`-4` if Down held), `xspeed += 2` if Right. The Left case
writes to `xpseed` (typo, `:732`), so strokes never push left. `swimup` clears when Up is released and
`swimupcount > 5` (`:690-698`). Down: `yspeed += 0.3`. Animation `swim1` (passive) / `swim2` (stroke).
Ground pound and air dive are disabled in water unless Metal. Metal sinks (`g/2`) and shows normal
frames 3/4.

Breath (`:842-895`), skipped in `Star` state: head `(x, y - tall)` and feet `(x, y)` in water ->
`underwatercount++`; above `WaterDrownSpeed` (80 f) and not Metal: bubble, "sound - Drain",
`WaterHP -= 1`; at 0 -> `Drown` (sprite 1717: 88 f, then `LifeLost`). Feet-only or dry:
`abovewatercount++`, above 8 -> `WaterHP += 1` (max 8). A full meter therefore lasts 8 x 81 = 648 f
(20.25 s) fully submerged.

### 6.13 Fall damage (`:128-164`, `src/as/frame_4/DoAction_3.as:1-29`)

While falling with `yspeed > 7` and `attack == false`: `fallcount++`. If `fallingyspeed >= 15` and
`yspeed > 15`: `hurtfallcount++` (max 7); at 5 the "Mario-Fall" scream plays once. Hover held with
Power resets `fallcount` and decrements `hurtfallcount`. Rising, swimming and landing decrement
`hurtfallcount`.

`FallSquish()` (called on every ground frame, on landing, on step-up and on ceiling hits):
- `attack == false` or `land`, `fallingyspeed >= 14.5`, `yspeed > 10`: `hurtfall = round((fallingyspeed - 14.5)*3)`.
- Ground pound with `fallingyspeed >= 21`, `yspeed > 10`: `hurtfall = round((fallingyspeed - 23)/2)`.
- Damage only if `fallingyspeed >= 15`, `yspeed > 10`, `hurtfallcount > 3`: `CharHP -= clamp(hurtfall, 1, 4)`,
  state `Squish`.
- Always resets `fallingyspeed = 0`.

Since terminal speed is 15.67, a normal fall gives `hurtfall = round(1.17*3) = 4` at most, i.e. 1-4 HP
once `hurtfallcount > 3` (at least 4 frames above 15 px/f).

### 6.14 Crush (`:964-991`, sprite 1580)

If Platforms is at both head `(x, y - tall)` and feet `(x, y)` while grounded (not in death states,
`AntiSquish-- <= 0`): `_yscale` is decreased 1 % at a time until the head is clear. If `_yscale < 70`
and `CharHP >= 1`: `CharHP -= 2`, speeds 0, state `Squish`; `_yscale` reset to 100 in that state.
Otherwise `_yscale += 5`/f back to 100. Squish sprite: loops frames 4-5 while `Squish` up to 48
times, frame 14 clears the state.

### 6.15 Other states (brief)

| State | Trigger | Behaviour (sprite) |
|---|---|---|
| `Lava` | Lava at `(x, y)`, `yspeed > -3`, not Metal/Invincible | `MarioHit(3,20,0,0,20,"none")`, `blink = 0` first; if alive `yspeed = min(-16, yspeed)`; pushed out of lava (`:944-963`). Sprite 1485: auto-run toward facing (`xspeed` moves 1/30 of the gap to 2.5 px/f), lift `-g/2` while rising, each ground touch `yspeed = yspeed/3 - (7 - 1.5*groundcount)`; ends after 2 touches, 300 f or water |
| `Flying` | WingCap dive / flip | Sprite 1510: glider with preserved speed `|v|`, Up/Down rotate by up to `1/(|v|/1.5)` rad/f, `yspeed += 0.2`, drag 0.999, reversing allowed near vertical; Z -> Ground; landing or cap expiry -> Dive; water ends; `CameraZoom` down to 75 |
| `SlingStar` | sling star objects (`src/as/DefineSprite_5724/`, `DefineSprite_2187_SlingStarBackGFX/frame_3/DoAction.as:38`) | Sprite 1501: hold in place, spin with Space/X, launch after 32 f (Down counts triple) |
| `DiveSpin`, `JumpSpin` | Bowser fight | Sprites 1614/1637 swing and throw `FrontGFX.Bowser` |
| `grabbed`, `Sign`, `Talk`, `Door`, `FrontDoor`, `FarDoor`, `BigDoor`, `WarpPipe`, `Painting`, `Item`, `Key`, `UnlockDoor`, `ExitPainting`, `Star`, `NewStar`, `bosscinema` | objects / cutscenes | Engine freezes velocity (§8); sprites handle doors (`DoorTrasition`), star collection (`ReturnToCastle`), messages |
| `Fall` | Edge layer | Mario frame 90: stop music, "Mario-Fall", `LifeLost` when the sound ends or after 160 f (`src/as/DefineSprite_1732_Mario/frame_90/DoAction.as`) |
| `Faint` | `CharHP <= 0` | Sprite 1728 jumps straight to label `nes` (31): stops music, spawns `MarioDeathGFX` (`yspeed=-13`, +0.7/f, Blackout at 48, `LifeLost` at 60). Frames 2-30 (faint -> `Respawn`) are skipped by that `gotoAndStop` |
| `Respawn` | after revive | Sprite 1731: move to `StartX/StartY`; frame 14: `CharHP = 8`, `WaterHP = 8`, `WaterAmount = 5000`, `Power = 0`; frame 45: `attack = false`, `blink = 90` |

## 7. FLUDD

### 7.1 Nozzle selection and resources

- `Fluddpow` letters: `""` none, `"H"` Hover, `"R"` Rocket, `"T"` Turbo. `"S"` has animation frames
  (`S1`..`SStar`) and a drain rule (`:898-902`) but nothing assigns it (searched all of `src/as`).
- SHIFT rising edge with `CanSwitchFludd` and `attack == false` calls `ChangeFludd()`
  (`src/as/frame_2/DoAction_2.as:284-354`): cycle "" -> H -> R -> T -> "", skipping nozzles not unlocked
  (`FluddArray[Playinglevel][1..3]` or `SaveFluddH/R/T`), "FluddSwitch" sound.
- Unlock: boxes 997 (Hover), 2344 (Rocket), 2338 (Turbo) bounce Mario (`yspeed = -6`) when he touches
  them with `yspeed > 0`, set the unlock flags, spawn the nozzle item, and reset after 300 f. Rocket and
  Turbo boxes are inert (`gone`, alpha 50) unless `BowserKey1`, `CheatCastleUnlock` or level designer.
  The Hover box's frame-2 clip action reads `_root.Course.Mario` (stale name, inert) (`src/as/DefineSprite_997_HoverFluddBox/frame_2/PlaceObject2_864_5/CLIPACTIONRECORD onClipEvent(enterFrame).as`).
- Nozzle items 42 (H), 39 (R), 45 (T): fall `yspeed = -3`, `+0.5`, `x0.95` per frame, land on
  Platforms/BPlatforms, are picked up when `Char`'s feet point is inside them: `Fluddpow` set,
  `WaterAmount = TotalWater`, "Fludd Nozzle"; flicker after 900 f, removed at 1000 f.
  The Turbo box names the instance `"Hnozzle"+depth` (cosmetic).

Resource rules:

| Resource | Rule | Evidence |
|---|---|---|
| `WaterAmount` | 0..10000; +500/f underwater, +250/f on Puddle, +50/f turbo-skimming; nozzle pickup = full; respawn = 5000 | `:880,388,807`; `src/as/DefineSprite_1731/frame_14/DoAction.as` |
| `Power` | 0..100; = 100 every ground frame; +1/f when Space is up and nozzle is not H; +3/f underwater | `:390,996-999,881` |
| Hover drain | 7 water + 1.5 Power per frame | `:751-752` |
| Turbo drain | 5 water/f (10 during dive/flip); Power unused but must be >= 100 | `:757,932` |
| Rocket | 500 water per shot, Power -> 0 | `src/as/DefineSprite_1365/frame_16/DoAction.as:2-3` |

So Hover lasts at most 67 f per ground contact (100/1.5) and the tank allows ~1428 f of hovering;
Rocket needs 100 f of regeneration in the air between shots (or touching ground); Turbo is limited only
by water (2000 f).

### 7.2 Hover ("H")

Condition: Space, `Power > 0`, `WaterAmount > 0`, `Fluddpow == "H"`, and the step-K gate
(`attack == false`, `Controll`, not `playpause`). Works on ground too. Per frame (`:746-754`):

```
lockon = false
yspeed *= 0.8
yspeed -= (Hoverspeed*10 - yspeed)/10 * (Power/175 + 0.75)   // 9.2 target, gain 1.32 at Power 100, 0.75 at 0
WaterAmount -= 7;  Power -= 1.5
xspeed = gf(xspeed, 0.05, 1.03)
```

Plus extra air control while hovering with +-5 deg/f lean (`:238-272`) and fall-counter reset (§6.13).
From rest the result is a gentle rise peaking at about -1.5 px/f and fading as Power drops (simulated,
§4.1).

Hover during `Dive` / `frontflip` (`:903-929`): same drain; `yspeed *= 0.98`, `xspeed *= 0.97`; in air
`yspeed -= sin(DiveRot)*0.92`, `xspeed -+= cos(DiveRot)*0.46` (sign by facing); on ground the
horizontal term is `cos(DiveRot)*0.92`. `DiveRot` comes from the dive body angle or
`frame._rotation + 90` in the FLUDD front flip (`src/as/DefineSprite_1241/frame_1/DoAction.as:5`).

### 7.3 Rocket ("R")

`_root.waterblast = Space && Power >= 100 && WaterAmount > 0 && Fluddpow == "R"` (`:664-671`).
The charge/blast is a timeline in three variants sharing `charClip.chargeframe`:

| Sprite | Where | Frames |
|---|---|---|
| 1365 | `R1` standing/air pose, depth 4 of `charClip` | charge 1-10, lock 10-15, blast 16, recover 16-24 |
| 1374 | inside `RDive` body clip 1380 | charge 1-25, lock 25-30, blast 31, recover 31-39 |
| 1395 | inside `Rfrontflip` (1397) water clip | same as 1374 |

Behaviour (`src/as/DefineSprite_1365/`):
- Frames 1..9: each frame `nextFrame()` while `waterblast` (attaching a `ChargeLine` sprite 36: random
  rotation, random start, self-removes at frame 16), `prevFrame()` otherwise, so releasing Space
  un-charges.
- From frame 10 the charge is committed: `nextFrame()` every frame, `yspeed *= 0.97`. Frame 15 sets
  `Power = 1`.
- Frame 16 (blast): `WaterAmount -= 500`, `Power = 0`,
  `yspeed = min(-25 + max(yspeed/3, 0), yspeed)`. Then for frames 16-24: `Power = 0`,
  `yspeed -= 0.5` (another `-25/45` in water), raw Right/Left keys give `xspeed +-= 0.7` and
  `_rotation +-= 5`, `lockon = false`. Frame 24: back to frame 1.
- Dive/flip variants blast along the nozzle: `yspeed -= sin(DiveRot)*25`, `xspeed -+= cos(DiveRot)*25`
  then `sin/cos(DiveRot)/3` per frame for 8 frames (`src/as/DefineSprite_1374/frame_31/DoAction.as`).

Time from press to blast is about 9 + 6 = 15 frames (hypothesis: assumes one `nextFrame` per tick and
that the frame-10 script replaces the handler on arrival).

### 7.4 Turbo ("T")

Condition: Space, `Power >= 100`, `WaterAmount > 0`, `"T"`, step-K gate (`:755-829`):
- `WaterAmount -= 5`.
- On ground and not Ice: `xspeed -= (xspeed -+ 75)/30` (3.3 % of the gap to 75 px/f per frame in the
  facing direction); in air or on ice toward 37.5.
- Underwater: `yspeed -= g/3`; Up tilts (`_rotation += +-10`) and `yspeed -= g/1.5`; Down the reverse.
- Water skimming (not `Water`, water at `(x, y+5)`): reset fall counters; if `(x, y)` is wet
  `yspeed -= g/5` and `_y -= 1`; splash GFX `|xspeed|/7 + random(2)` per frame; `WaterAmount += 50`;
  `yspeed = min(0, yspeed)`; friction `gf(x, 0.1, 1.05)` when no direction held; extra push toward
  37.5; `frame = 2`; Space+Up jumps `yspeed = min(yspeed, -6.67)`.
- During Dive/frontflip: `WaterAmount -= 10`, `yspeed -= sin(DiveRot - 90)/2`,
  `xspeed -+= cos(DiveRot - 90)/2` (`:930-942`).
- Wall contact above 11 px/f bonks (§6.11). The camera leads the player while turbo is active
  (`src/as/frame_3/DoAction.as:339-343`).

### 7.5 FLUDD visuals and sound

- `Char` frames 1 and 5 install an `onEnterFrame` that loops the "fluddrepeat" sample at
  `MarioVolume/1.5` while Space is held with H or T usable and the player is free, diving or
  front-flipping (`src/as/DefineSprite_2086_Char/frame_1/DoAction.as:6-35`). Rocket has no loop.
- Spray clip 1182 (5 frames): flips `_yscale` sign every frame (flicker), steps forward while
  Space/Power/Water allow, backward otherwise, and saves its frame in `_root.Fluddaniout` so a new
  animation clip resumes the spray (`src/as/DefineSprite_1182/frame_1/DoAction.as`).
- Nozzle-on-back selectors: sprites 1129 and 780 (`""`->4, T->3, R->2, H->1), 349 (hide when no
  FLUDD), 357 (`gotoAndStop(Fluddpow)`), 1506 (`"M"/"L" + Fluddpow`).
- `ChargeLight` (51) is not used by the player; only sprite 1001 attaches it
  (`src/as/DefineSprite_1001/frame_30/DoAction.as:13`).

## 8. Animation selection (`:1316-1339`)

Special list: `Fall, Respawn, Faint, Drown, Pause, Squish, Sign, Item, Key, Door, FarDoor, FrontDoor,
BigDoor, Painting, DiveSpin, grabbed, WarpPipe, Lava, hurt1, hurt2, hurt3, land, EJump, bosscinema,
Talk, UnlockDoor, Run, SlingStar, Ground, Flying`.

- If `attack` and `attackFrame` is in the list, or `playpause`, or `attackFrame == "none"`:
  - unless the state is one of `Lava, hurt1-3, land, EJump, Run, SlingStar, Ground, Flying`, the engine
    **freezes** the player each frame: `yspeed = -gravity` (0 in water), `xspeed = 0`;
  - `charClip.gotoAndStop(attackFrame)` (skipped while `playpause`, except `bosscinema`, `Talk`,
    `UnlockDoor`). These labels carry no nozzle prefix.
- Else if `attack == false`: `charClip.gotoAndStop(Fluddpow + frame)`: `"1".."4"`, `"swim1"`,
  `"swim2"` or `"H1"`, `"Rswim2"`, ... The no-FLUDD case passes numeric strings `"1"`..`"4"`
  (hypothesis: Flash treats a numeric string with no matching label as a frame number).
- Else `charClip.gotoAndStop(Fluddpow + attackFrame)`: `Dive, diveflip, backflip, frontflip, Spin,
  Star` with prefixes `"", S, H, T, R` (e.g. `HDive`, `Rfrontflip`). There is no plain `swim`/`Spin`
  ambiguity because those labels exist per prefix.

`charClip` (sprite 1732) frame map (labels from `data/sprites.csv`, child sprite from SWF placement data):

| Frames | Label | Child | Frames | Label | Child |
|---|---|---|---|---|---|
| 1-2 | (1, 2) stand/walk | 1093 | 3 / 4 | rise / fall | 1096 / 1097 |
| 5 | Dive | 1103 | 6 | diveflip | 1109 |
| 7 | backflip | 1113 | 8 | frontflip | 1118 |
| 9 | Spin | 1139 | 10 / 11 | swim1 / swim2 | 1144 / 1149 |
| 12 / 13 | Star / NewStar | 1155 / 1157 | 14-21 | S1..SStar | 1174.., 1193, 1199 |
| 22-34 | H1..HStar | 1215, 1217, 1220, 1225, 1231, 1237, 1241, (30: 1256), 1139, 1259, 1262, 1268 | 35-47 | T1..TStar | 1284..1338 (43: 1328) |
| 48-60 | R1..RStar | 1355 + rocket 1365, 1367, 1370, 1380, 1386, 1392, 1397, (56: 1414), 1139, 1416, 1418, 1424 | 61-63 | hurt1-3 | 1436, 1447, 1455 |
| 64 | land | 1466 | 65 | EJump | 1470 |
| 66 | Sleep | 1475 | 67 | Run | 1478 |
| 68 | Ground | 1480 | 69 | Lava | 1485 |
| 70 | SlingStar | 1501 | 71 | Shell | 1507 |
| 72 | Flying | 1510 | 73-81 | Sign, Talk, bosscinema, doors, WarpPipe, Painting | 1512..1579 |
| 82 | Squish | 1580 | 83 | grabbed | 1585 |
| 84 | DiveSpin | 1614 | 85 | JumpSpin | 1637 |
| 86-89 | Item, Key, UnlockDoor, ExitPainting | 1647, 1648, 1657, 1707 | 90 | Fall | (script only) |
| 91-94 | Drown, Faint, Respawn, none | 1717, 1728, 1731, - | | | |

Frame scripts on `charClip`: frame 1 `stop()`; frames 9/31/44/57 spin start; 70 `speed = 0`;
84 `speed = 10`; 90 fall-death. The unlabeled frames 30, 43, 56 hold an alternative spin sprite
(1256/1328/1414) that no label reaches (hypothesis: dead content). `Shell` (71) has no trigger in scope.

`Char` power-up frames (`:1217-1286`): while `PowerTimer > 160` or on the "on" phase of
`round(PowerTimer / round(PowerTimer/32)) % 2 == 0` (blinking as the timer runs out), Mario uses
frame 2 (Metal), 3 (Invincible), 4 (both); Invisible sets `_alpha = 50`. Luigi uses 5-8.
`StartChar` sends Luigi to frame 4 (`src/as/frame_3/DoAction.as:151`), which the engine corrects to 5 on
the next frame. Every power-up decrements `PowerTimer` by 1/f; at 0 all four caps end and music resets
(`:1299-1315`). Invincible spawns an `EnemyHurtBox` (60 % wide, time 3) every frame. Touching
`invisground` while Invisible keeps `PowerTimer >= 2` and adds 4/f while below 32 (`:1206-1216`).

## 9. Damage and health

`_root.MarioHit(a, b, c, d, e, f, g)` (`src/as/frame_3/DoAction_3.as:8-119`):

| Arg | Meaning |
|---|---|
| a | HP damage (0 = pure push) |
| b | `blink` invulnerability frames |
| c, d | y / x knockback |
| e | `StunTime` |
| f | sound (`""` = random "Mario - Doh"/"Mario - Uh", `"none"` = silent) |
| g | `true`: knockback now and state `hurt3` (if pushed backwards relative to facing) or `hurt2`; otherwise `hurt1` with deferred knockback |

Guard: `blink <= 0`, not Invincible/Invisible, `CharHP >= 1`, not `playpause`. The intended "not
already dying" test is `attack && Fall && Respawn && ...` (always false), so it never blocks. Effects:
`hurt = true`, `attack = false`, `blink = b`, `CharHP -= a`, `hpcoincount = 0`; if `a > 0`:
speeds halved, `divewaitcount = 7`, `attack = true`, state as above; else velocities `+= c, d`.

Typical calls in the game (counts over `src/as`): `MarioHit(1,90,-5,+-7,7,"")` (26),
`(2,90,0,+-3,20,"none")` (10), `(1,90,-3,+-5,7,"")` (8), `(2,90,-7,+-5,10,"Mario-Squish",true)` (6),
lava `(3,20,0,0,20,"none")`.

`hurt1` (sprite 1436): frame 4 adds `setYspeed/setXspeed` (dead: `-3` more and `x0.8`, goto
`falling`); frame 9 clears `attack` if alive, i.e. 9 f of no control. `hurt2/3` (1447/1455) wait for
ground, then for any key, then clear `attack` (frames 32 / 23). With `CharHP <= 0` they play the death
sequence (stop music, "Mamamiamoan", Blackout, `LifeLost`).

Stun: while `StunTime > 0`, `Controll = false` on land; underwater it drains 4/f and does not lock
control (`:13-24`); ground friction is halved during stun (§6.3).

Health sources: `CharHP` 8 max; 5 coins -> +1; Invincible +1/f; respawn 8. Damage sources in scope:
enemies (`MarioHit`), lava 3, crush 2, fall 1-4, `CharHP <= 0` -> `Faint` (unless already in a
death/hurt state) (`:1200-1205`). `LifeLost` (`src/as/frame_3/DoAction_3.as:1298-1337`) clears caps,
decrements lives (refunded while `TotalStars == 0`), game over below 0.

## 10. Open questions

1. ~~**Handler order.**~~ **Resolved (Ruffle measurement, §2.3):** child state handlers run before
   the root engine handler. Run top speed is 10.0 px/f moved. Exact jump and spin arcs should be
   re-derived with this order.
2. ~~**`"Land"` vs `"land"`**~~ **Confirmed in Ruffle (ingame-probe player-1-1):** with Up held,
   Mario jumps once, lands into `land`, `doublejump` drops to 0 two frames later and he does not
   jump again while Up stays down. Tapping Up just after touchdown chains the double jump
   (`doublejump = 2`, `yspeed = -12.5`). So combos need a fresh press (`:510`, `:1055-1060`).
3. ~~**`!_root.Fluddpow == ""`**~~ **Resolved:** in SWF 8, `""` converts to `NaN`, so
   `false == ""` and `true == ""` are both `false` (measured in Ruffle: `Number("") -> NaN`,
   `false=="" -> false`, `0=="" -> false`). The test is always false, so the triple jump is
   **never** cancelled by it. The line is dead code.
4. ~~**`charClip.gotoAndStop("1")`**~~ **Measured in Ruffle 0.8.0 and the 2023-07-16 nightly
   (ingame-probe goto-string):** a numeric string with no matching label is a frame number
   (`"1"` -> frame 1, `"3"` -> frame 3); an unknown label leaves the clip where it is. Adobe Flash
   Player 32.0.0.387 agrees, with one difference: it reads `" 3"` (leading space) as frame 3,
   where Ruffle doesn't move the clip. No goto in the game passes a string with a leading space,
   so SM63 is not affected.
5. ~~Sprites 1144/1149 (swim)~~ **Confirmed (code + Ruffle, ingame-probe swim-frames):** they sit
   in `charClip.frame`, whose `_parent` is `charClip`; nothing sets `charClip.yspeed` (no write in
   #1732 or elsewhere), so it is `undefined`, both tests (`> 0`, `< 0.5`) are false and both always
   show frame 2. The up/down swim poses they were meant to pick never appear.
6. Sprite 1103 line 26 feeds degrees to `Math.sin` (`groundrot`) - intended radians?
7. ~~Sprite 1466 calls `_root.KeyUp`~~ **Confirmed from the code:** no script defines
   `_root.KeyUp` (the wrapper is `KeyUP`; identifiers are case-sensitive in SWF 7+; the only
   `onKeyUp` is a key listener in #9384). Calling an undefined function returns `undefined`, so the
   land-skip in #1466 (and its Luigi copy #1895) never triggers.
8. ~~`CharRotationCode` `count`/`coint` typo~~ **Measured in Ruffle (player-1-1):** `Char.count` is
   `NaN` from the first frame (`count` is never initialised on the fresh Char clip, and
   `undefined++` is `NaN` in SWF 8). `NaN > 50` is false, so the 50-step cap never applies and the
   refinement loops run until their own conditions stop them. Slope tracking is therefore not
   degraded; the cap is simply dead.
9. Unused content: nozzle `"S"` frames and drain rule, unlabeled spin frames 30/43/56, `Shell`,
   `waterBounce1/2`, `hurt` flag, `Faint` frames 2-30. Are any reachable from other subsystems (e.g.
   the level designer)?
10. Luigi clip 2085 lacks the `S*` frames and has a different frame layout; its child sprites
    (1766-2084) were not compared with Mario's.
11. ~~Rocket timing assumption~~ **Confirmed (§2.3, item 4):** a frame entered with `gotoAndStop`
    runs its script in the same frame, after the current handler returns and before the next
    frame's handlers. The 15-frame charge stands.
