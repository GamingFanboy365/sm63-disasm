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
