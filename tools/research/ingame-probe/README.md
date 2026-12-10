# In-game probes

A probe runs the real game in Ruffle with a few scripts replaced, so a claim from the notes
can be watched in play instead of argued from the code. The game itself is not in the repo:
bring your own SWF (`tools/export.sh` checks its hash).

How a probe is built:

1. Put replacement scripts in a folder that mirrors `src/as/` paths, e.g.
   `cannon-9-03-2/frame_7/DoAction.as`. Only the files you change go there.
2. Let FFDec compile them into a copy of the game. The copy does not need to match; it is
   only for testing.

   ```bash
   ffdec -importScript sm63.swf /tmp/probe.swf tools/research/ingame-probe/cannon-9-03-2
   ```

3. Run it headless and keep the `trace()` lines:

   ```bash
   NODE_PATH=$(npm root -g) node tools/research/avm1-order/run_ruffle.js /path/to/ruffle-package /tmp/probe.swf 40 | grep TEST
   ```

The usual trick is to append a jump to the Title frame script (`frame_7/DoAction.as`):
`LoadFile()`, `gotoAndStop("Courseframe")`, `StartChar(<area>, x, y, x, y, 100, "Mario", "",
"StarIn", true)` and an `onEnterFrame` that calls `CharCode()` and logs. In SWF 8,
`undefined++` is `NaN`, so initialise counters before using them.

## Re-run in Adobe Flash Player 32.0.0.387

Every probe below can also run in Adobe's own player (`../flashplayer/README.md`: `fplog.py`
rewrites `trace()`, then `run_flash.sh`). All were re-run there:

| Probe | Flash Player 32.0.0.387 | Same conclusion as Ruffle? |
|---|---|---|
| toad-8-6 | no writes after `M9F`; Mario walks off | yes: no soft-lock |
| pipes-9-08 | pipes gone at `deadcount` 33 (6 Goombas spawned) | yes |
| cannon-9-03-2 | opens at t=292, frame 3 at t=294 (`results-cannon-9-03-2-flash-32.0.0.387.txt`) | yes, same ticks |
| player-1-1 | `count` NaN; held Up never re-jumps; a tap after touchdown gives `doublejump 2`, `ys -12.5` | yes |
| swim-frames | `frame=2`, `parent.yspeed` undefined | yes |
| remove-and-undefined-x | timeline remove ignored, works after swap; `_X` undefined/NaN ignored | yes |
| flying-koopa | static on clip frame 3, `xspeed` 0 | yes |
| goto-string | `" 3"` goes to frame 3 | **no**: Ruffle doesn't move (see goto-string) |
| bowser-8-16-bot (cheats) | HP 3→2→1→0 at t=1963, then root frame 23 (Ending) and Peach's line | yes |
| bowser-8-16-realkeys, cheats on (xdotool keys) | HP 0 at t=2186, then Ending | yes |
| physics-lab (Mario and Luigi) | see `physics-lab/results.txt` | yes, within 0.3 px |
| bowser-8-16-realkeys, `cheatHit`/`cheatIdle` off | Mario HP 8→6, Bowser shockwaves; HP 0 at t=1076, Ending at t=1088 | yes |

Random elements (enemy spawns, Mario's spawn jitter, Bowser's moves) differ from run to run, so
exact positions and tick numbers differ; the outcomes don't.

## cannon-9-03-2

Question: the 9-03-2 cannon's `load` sets `cannonsetup = false`, so `CannonClip` frame 1
jumps to frame 2 and stops. Can it ever open?

Result (`results-cannon-9-03-2-ruffle-0.8.0.txt`):

- `load` runs before the cannon's frame 1 in the real game too (frame 1 sees `false`).
- The cannon sits on frame 2 until the switch sets `Cannonvar` and Mario is not attacking.
  The instance `enterFrame` then sets `cannonsetup = true`.
- The lid child on frame 2 (#2273) sees it, plays its 132-frame opening scene and calls
  `_parent.play()` (hooked and logged), and the cannon reaches its active frame 3.

So the cannon works as designed; frame 2 is the "closed, waiting" state.

## bowser-8-16 and bowser-8-16-bombhit (True Bowser)

Background: TASVideos says the unmodified game cannot be completed in Ruffle because of a
soft-lock in True Bowser (8-16), and that a fan-modified SWF fixes it. It does not say why.

- `bowser-8-16`: start the fight as `BowserBattle3` does and log Bowser. On his first AI tick
  he stands on the arena floor, so `gettingbackoncourse` becomes `true` (as designed: it
  disarms him until thrown). HP stays 3 with no throws, as expected.
- `bowser-8-16-bombhit`: put Bowser in the thrown state (`attackFrame = "tossed"`,
  `gettingbackoncourse = false`, `xspeed = 10`, `yspeed = -3`) 80 px short of `bomb1`.
  Ruffle 0.8.0 log:

  ```
  t=103 HP=3 tossed air=true gb=false bodyHitsBomb1=true  bombgfx1=1
  t=104 HP=2 hurt   air=true gb=false bodyHitsBomb1=false bombgfx1=2
  ```

  The bomb hit works, so the soft-lock is not in bomb damage.
- `bowser-8-16-defeat`: the same toss with `HP = 1`. HP reaches 0 at t=104, the arena's
  `endcount` counts up, and after `endcount > 11` the game leaves for root `Ending` (the log
  stops at about t=115 because `RemoveCourse` clears the probe's handler). The hand-off works.

Still to probe for the Ruffle soft-lock: the tail grab (`Dive` into `tail` with
`Char.air == false`), the JumpSpin throw sprite 1637 (frames 1-24) on the 8-16 planet, and
the `Ending` sequence itself. These need Mario's input, so the next probe has to drive the
keyboard (Playwright can send key presses) or call the grab code directly.

A first try placed Bowser on the bomb with zero speed; Bowser's own "slow on the ground"
rule (`air == false && (|yspeed| < 3 || |xspeed| < 3)` → `attack = false`) cancelled the toss
before the bomb check. Give a probe realistic speeds.

## bowser-8-16-throw (forced grab, inconclusive)

Sets Mario's and Bowser's grab state directly from the root handler. Not faithful: on the
next tick a body hitbox hurt Mario (`hurt1`) and he fell off the planet. Kept as a warning:
faking the state of two interacting objects from outside skips the order the game relies on.
Use scripted input instead.

## bowser-8-16-input (scripted input)

Replaces the key wrappers (`KeyLEFT/RIGHT/UP/DOWN/Z/SPACE`) with a table of
`[first tick, last tick, key]`, so the game's own input path runs, deterministically.
Script: run right, jump over Bowser, land behind him, run left and press Down to ground-dive
into his tail, then Space to throw. Ruffle 0.8.0:

```
t=126 Mario Dive (ground)            Bowser idle
t=136 Mario JumpSpin                 Bowser spin          (tail grab works)
t=182 Mario JumpSpin                 Bowser tossed gb=false (throw works, flag reset)
t=200                                Bowser tossed gb=true  (landed: missed every bomb)
```

Grab, spin and throw all work in Ruffle.

Release-timing sweep (same script, Space held for 3 ticks from tick r, 8 runs):

| release tick r | 176 | 182 | 188 | 194 | 200 | 206 | 212 | 218 |
|---|---|---|---|---|---|---|---|---|
| lowest Bowser HP | 3 | **2** | 3 | **2** | 3 | 3 | **2** | 3 |

So a thrown Bowser does hit a bomb in Ruffle (`tossed` -> `hurt`, HP 3 -> 2, the bomb's
`bombgfx` goes to frame 2), then `recover`, then idle again.

Caveat: Bowser picks moves with `random()`, which a script cannot seed, so a fixed key table
does not replay the same fight twice (a long rerun of r=182 diverged before the grab). The
reactive bot below was written for that reason.

## bowser-8-16-bot and bowser-8-16-bot-hp1 (reactive bot, three Ruffle builds)

Because Bowser's moves are random, a fixed key table cannot play a whole fight. The bot reads
positions every tick and picks keys: start behind Bowser's tail, run at him, dive within 80 px,
then alternate Left/Right while spinning and press Space after 20-79 ticks (random), and repeat.
`-hp1` is the same bot with Bowser's HP set to 1 at tick 100, to reach the end quickly.

Cheats (so the bot can keep trying; all are in the script header):
- Mario's HP is refilled every tick, and `_root.MarioHit` is a no-op (no damage, no knockback).
  Without this a thrown Bowser knocks Mario off the arena: his body hitbox stays live in flight
  because of the always-true guard (`attack == false || (... || attackFrame !== "spin")`).
- Bowser's idle timer is held at 0 while he is idle, so he never starts fire/jump attacks.
- Mario is placed behind the tail at the start of each attempt (kept 40 px inside the floor,
  found by hit-testing; if there is no room the bot turns Bowser round).
- `KeyLEFT/RIGHT/DOWN/SPACE` are replaced, so Ruffle's own keyboard handling is not exercised.

Grab, spin, throw, bomb hits, hurt/recover, the bombs' respawn and the defeat hand-off are the
game's own code. Logging uses a watcher clip, because `RemoveCourse()` sets
`_root.onEnterFrame = null` (root frame 3), which silently kills a probe's root handler at the
moment the game leaves the course. (That looked like a freeze at first; it is not.)

Results:

| Ruffle build | full fight from HP 3 | HP 1 -> defeat -> `Ending` |
|---|---|---|
| nightly 2023-07-16 (day the TASVideos note was written) | 12 attempts, HP 3->2->1->0 | yes; root frame 23, Peach "Thank You, Mario" |
| nightly 2024-06-13 (note's last edit) | not run | yes, same |
| 0.8.0 (2026-11-19) | 9 attempts, HP 3->2->1->0 | yes, same |

Other facts measured along the way:
- The five bombs circle the arena at radius 450 px (`rot += 0.004` a frame), outside the floor
  (x about -236..239), so only a throw that carries Bowser past the edge can hit one.
- A spent bomb (`bombgfxN` frame 2) is back on frame 1 about 31 frames later, so bombs do not run out.
- After HP 0, `BackGFX` frame 3 counts 12 frames and goes to `Ending` wherever Bowser is.

Conclusion: the soft-lock TASVideos reports
(<https://tasvideos.org/GameResources/Flash/SuperMario63>, "a softlock that occurs in True
Bowser", first written 2023-07-16, no details given) is **not reproduced** with this bot in any of
the three builds. What the cheats hide is where it can still be: real keyboard input through
Ruffle (the next probe should press keys with Playwright instead of replacing the wrappers),
Mario being hit or knocked back during the fight, Bowser's fire/jump attacks, or the intro.

## bowser-8-16-realkeys (real keyboard input)

Same bot, but it no longer replaces the game's key wrappers. It traces `KEYS <letters>` and
`run_ruffle.js` with `RUFFLE_KEYS=1` presses and releases those keys in Chromium (after a click
inside the player for focus), so input goes through Ruffle's keyboard handling and the game's own
`Key.isDown` wrappers. The game sees a key about 2 frames after the bot asks for it. The bot and
all logging run from a watcher clip so they survive a lost life. `cheatHit` / `cheatIdle` at the
top switch the damage and idle-attack cheats.

| Ruffle 0.8.0 | cheats | result |
|---|---|---|
| run A | all on | 5 attempts, HP 3->2->1->0, `Ending`, Peach's line |
| run B | `cheatHit` and `cheatIdle` off (Mario takes damage, Bowser attacks) | 7 attempts, Mario hit twice (HP 8->6), HP 3->2->1->0, `Ending`, Peach's line |

Only Mario's placement behind Bowser is still a cheat in run B. True Bowser is beatable in Ruffle
0.8.0 with real key presses.

## toad-8-6 (captive Toad, suspected soft-lock)

Starts 8-6, gives Mario the Vanish Cap (the cage is `Platforms.invisground`; the probe prints a
collision map), places him in the cage, taps Z every 30 ticks and, once the Toad is gone, holds
Right. `watch()` reports every write to `_root.playpause`, `Char.attack`, `Char.attackFrame` and
the Toad's `action`.

All nine lines play (t=151..601). When line 9 opens, `M9F` writes `playpause = false` and
`Char.attack = false` and removes the Toad. The engine lines after the hook call (`action = true`,
`Char.attack = true`, `attackFrame = "Talk"`, `playpause = true`) **never run**: no write is
reported, and Mario walks off when Right is held. Same in Ruffle 0.8.0 and the 2023-07-16 nightly.

Why: Ruffle stops running a handler once the clip it belongs to is removed. A control test
(`removeMovieClip` inside handlers defined in `_root`'s code, directly and from a hook, with and
without `swapDepths(0)` / `onEnterFrame = null`) shows code **does** keep running there, in both
builds. The difference is whose code it is: the Toad's handler is defined in the Toad's own clip
event. So the 8-6 soft-lock does not happen in Ruffle. Whether Adobe Flash Player stops the
handler the same way is unknown; if it did not, Mario would stay frozen as the note predicted.

## pipes-9-08 (Goomba pipes after the Big Bully)

Starts 9-08, sends BackGFX and FrontGFX to frame 3 at t=100 (what cutscene #6775 f295 does),
keeps `playpause` false (the jump skips the cutscene that normally ends the opening pause),
kills the Big Bully at t=500 (`HP = 0`, `frame = "dead"`, as lava does) and counts pipes
(#6741, 40 frames) and Goombas (`battleArena == true` children of BackGFX). Ruffle 0.8.0:

```
t=101  Front f3  pipes=2  goombas=0
t=500  Front f3  pipes=2  goombas=7   Bully killed
t=533  Front f1  pipes=0  goombas=7   deadcount=33: the Shine clip sends FrontGFX to frame 1
t=1250 Front f1  pipes=0  goombas=7   no more spawns
```

So the pipes do stop: not by their own `BackGFX._currentframe >= 6` test, which 9-08 never
meets, but because the Shine clip removes them.

## player-1-1 (Char.count, held Up)

Starts 1-1 at (0,0), replaces the key wrappers: hold Right (t=100-299), Right + Up held
(t=300-499), Right + Up tapped for 2 ticks every 24 (t=500-699). Ruffle 0.8.0:
- `Char.count` is `NaN` (type number) from the first frame: the slope code's 50-step cap is dead.
- Up held: jump at t=301 (`doublejump 1`), touchdown t=339 into `land`, `doublejump 0` at t=341,
  no further jump while Up stays held.
- Up tapped: t=505 jump (`doublejump 1`), touchdown t=529, tap at t=530 gives `doublejump 2`,
  `yspeed -12.5` (the double jump).
Mario is hurt now and then near this spawn point (an improvised one, not the course's start); it
does not affect these readings.

## goto-string (gotoAndStop with a numeric string)

On Mario's `charClip` (94 frames, no label "1" or "3"), from frame 5. Ruffle 0.8.0 and the
2023-07-16 nightly agree:

```
goto("1") -> 1   goto("3") -> 3   goto("nosuchlabel") -> 5 (no move)   goto(" 3") -> 5 (no move)
```

Adobe Flash Player 32.0.0.387 (`../flashplayer/`) differs on the last one:

```
goto("1") -> 1   goto("3") -> 3   goto("nosuchlabel") -> 5 (no move)   goto(" 3") -> 3
```

This is the first measured difference between Ruffle and Flash Player in these tests. No goto in
SM63 passes a string with a leading space, so the game is not affected.

## swim-frames (swim1/swim2 child sprites)

Freezes Mario (engine no longer called), puts `charClip` on `swim1` then `swim2`, and reports its
2-frame children. Ruffle 0.8.0: `charClip.frame` (#1144 on swim1, #1149 on swim2) is on frame 2
both times, `_parent` is `charClip`, `_parent.yspeed` is `undefined`.

## remove-and-undefined-x

On three timeline-placed objects of 1-1's BackGFX (depths -15768 .. -15772). Ruffle 0.8.0 and the
2023-07-16 nightly agree:
- `this.removeMovieClip()` on a timeline object: ignored, the object is still there 3 frames later.
- `swapDepths(positive)` then `removeMovieClip()`: removed.
- `_X = undefined` and `_X = NaN` (set with `tellTarget`, as the object's own code would): ignored,
  `_x` stays 501.1; `_X = 506.1` moves it.

## flying-koopa

Starts 1-3, puts Mario 120 px from the first `State == "Flying"` Koopa (enemy AI only runs near
the camera) and logs it every 8 frames for 300 frames. Ruffle 0.8.0: `_x = -1996.3`,
`_y = -1189.6`, `xspeed = 0` throughout, clip on frame 3 (`Flying`); the body hit-box only moves on
screen while the camera settles, then stays at the same point. Flying Koopas hover in place.


## physics-lab (Mario and Luigi movement numbers)

Starts 1-1, draws a 12 000 px flat floor into `Course.Platforms` at Platforms-local y = -3000
(far above the level, away from enemies), and runs scripted tests through replaced key wrappers.
Each test teleports the player onto the floor, faces right (`_xscale = -100`: SM63 faces right
when `_xscale` is negative) and waits 30 ticks. Set the character on the script's third line.

The camera scrolls by moving every course layer and `Char` together (`MoveAllPlats`,
`frame_2/DoAction_2.as:63-101`), so positions are logged relative to `Course.Platforms`.
Absolute `Char._x/_y` drift with the camera and are useless for measuring.

Tests: `walk`, `run` (double tap), `jumpheld`, `jumptap`, `combo` (three chained jumps, Up held
in the air), `combotap` (Up tapped), `backflip` (Down, then Up + the direction opposite to facing),
`divejump`, `rollout` (Dive at speed, then Up without the facing direction).

`analyze.py <log>` prints top speeds and every airborne segment (take-off speed, apex above the
take-off point, ticks in the air). `results.txt` holds the output for both characters in Flash
Player 32.0.0.387 and Ruffle 0.8.0; the numbers are summarised in `docs/engine/player.md` §4.1.

Findings:
- Walking and running are identical for Mario and Luigi (7.2 and 9.95 px/f moved).
- Holding Up adds height only to normal jumps; triple jump, backflip and roll-out reach the same
  height either way (the held-Up step needs `attack == false`).
- Luigi's triple jump: 159 px, 44 frames in the air (Mario 121 px, 36 frames). Sprite 1797's lift
  runs once per frame.
- Positions are in twips: moved distances are multiples of 0.05 px. Flash Player and Ruffle round
  some positions differently by 0.05 px, which is the whole of their disagreement here.

## hittest-edge: how Flash Player tests shapes

`hittest-edge/` starts 1-1 and, at tick 40, scans down a column beside Mario one twip
(1/20 px) at a time. It reports where `Platforms.hitTest(x, y, true)` first answers true.
It then moves the `Platforms` layer down 0.3 px at a time. After each move it scans twice:
once in the same script and once on the next frame. Results:
[`results-flash-32.0.0.387.txt`](hittest-edge/results-flash-32.0.0.387.txt) and
[`results-ruffle-0.8.0.txt`](hittest-edge/results-ruffle-0.8.0.txt).

| | Flash Player 32 | Ruffle 0.8.0 |
|---|---|---|
| Edge after a move in the same script | unchanged: the old position | moves with the layer |
| Edge after a move, next frame | moves in steps of one screen pixel | moves smoothly with the layer |
| Steps at 450 × 300 (native) | about 1 px (215.5, 216.55, 217.5, 218.55) | none |
| Steps at 900 × 600 | about 0.5 px | none |
| Steps at 550 × 400 (1.22×), pixel ratio 1 / 2 | about 0.82 px / 0.41 px | none |
| `_quality` LOW / MEDIUM / BEST at 450 × 300 | same 1 px grid; the step falls up to 1 px earlier or later | none |
| Mario's resting y on the 1-1 start ground | 192.65 (450 × 300), 193.75 (900 × 600) | 193.75 |

So in Flash Player, a shape hit test answers from the shape as last **drawn on screen**. It
works at screen resolution and is only updated when a frame is drawn. The original game's
collision therefore depended on how big the window was, and Ruffle (exact vector test)
matches no single Flash window. Forum reports describe the same "only after the next frame"
behaviour for `shapeFlag` tests
([FlashKit](https://board.flashkit.com/board/showthread.php?p=3703942),
[Kirupa](https://forum.kirupa.com/t/hittestpoint-and-frame-rendering/311285)); no Adobe
documentation of the rule was found.

The game sets `_quality` to `MEDIUM` itself during these runs (the probe asked for `HIGH`
backgrounds and turned Auto Quality off). The stage is 450 × 300 (SWF header 9000 × 6000
twips). `run_flash.sh` used to embed it at 550 × 400; it now defaults to the native size
(`FP_SIZE`).

What this means for the port: [port spec §6](../../../docs/port/README.md#6-collision-and-course-data).
