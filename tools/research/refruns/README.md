# Reference runs

Scripted, repeatable runs of the original game, logged frame by frame, for checking a port
against Adobe Flash Player. Bring your own SWF: nothing from the game is committed, only
the logs (Mario's position and state, and a hash of the course clips).

| File | What it does |
|---|---|
| `detbuild.py` | Builds a deterministic test copy of your SWF from `src/asm` (see below). |
| `mkref.py` | Turns a spec in `specs/` into a probe folder for `ffdec-cli -importScript`. |
| `compare.py` | Diffs two logs: first differing tick, largest position gap, world-hash check. |
| `specs/` | Run specs (course, character, seed, key script). |
| `results/` | Logs recorded in Flash Player 32.0.0.387 and Ruffle 0.8.0. |

## Why a special build

SM63 uses randomness in many places, such as Goonie flight timers, enemy turns and voice
clips. It comes from two sources:

- the global `random(n)` function, which compiles to the AVM1 `RandomNumber` opcode (815
  places in the game). Scripts can't override it.
- `Math.random()` (66 scripts). It can be overridden, but only after
  `ASSetPropFlags(Math, "random", 0, 7)`, because the property is write-protected: a plain
  assignment is silently ignored in both players.

`detbuild.py` copies `src/asm`, replaces every `RandomNumber` with a call to
`_global.__rng(n)`, and puts a seeded Park–Miller generator at the start of root frame 1:

```
seed = (seed * 16807) % 2147483647        // exact in doubles (product < 2^53)
random(n)     = Math.floor(seed / 2147483647 * n)
Math.random() = seed / 2147483647
```

It then reassembles with `tools/avm1.py`. The real listings are untouched, so
`tools/verify.sh` still rebuilds the original byte for byte. A probe resets `_global.__seed`
before the run starts.

## Making a run

```bash
python3 -I tools/research/refruns/detbuild.py game.swf det.swf
```

```bash
python3 -I tools/research/refruns/mkref.py tools/research/refruns/specs/1-1-run.json probe
```

```bash
python3 -I tools/research/flashplayer/fplog.py probe probe-fp
```

```bash
java -jar ffdec-cli.jar -importScript det.swf run-fp.swf probe-fp
```

```bash
FP_PLUGIN=... FF_DIR=... tools/research/flashplayer/run_flash.sh run-fp.swf 75 run.log
```

For Ruffle, import `probe` instead of `probe-fp` and use `tools/research/avm1-order/run_ruffle.js`.

Spec keys use run-length tokens `<ticks>:<letters>` with letters `L R U D` (arrows), `Z`,
`P` (Space), `N` (spin), `X`, `H` (Shift). The probe replaces the game's key-reading
functions (`KeyLEFT` and so on), so input is exact and needs no real keyboard.

Log format:

```
REF begin name=… course=… player=… seed=… ticks=…
REFQ quality=MEDIUM stage=450x300 player=LNX 32,0,0,387
REF t=<tick> k=<keys> x= y= xs= ys= air= at=<attack>/<attackFrame> dj= rot= hp= cf=
REFW t=<tick> n=<clips> w=<hash> seed=<_global.__seed>
```

`x` and `y` are relative to the `Platforms` layer, because the camera moves every layer.
The world hash adds up `3·twips(x) + 7·twips(y) + _currentframe` for every clip in every
course layer, as integers, so the order the players list clips in can't change it.

## Results

**Repeatability.** Each player repeats itself exactly, with all 432 ticks and 54 world samples
identical:

| | Run 1 vs run 2 |
|---|---|
| Flash Player 32.0.0.387, 450 × 300 | identical |
| Ruffle 0.8.0 | identical |

Before `Math.random` was unprotected, two Ruffle runs differed. Mario was the same, but the
1-1 Goonie platforms started in different places.

**Flash vs Ruffle (1-1-run):**

- The two players differ from the first frame. Mario rests at y = 192.65 in Flash and 193.75 in
  Ruffle.
- The world hash and the random seed match until t = 48, when Mario starts affecting enemies.
- At about t = 111 (Flash) and t = 114 (Ruffle) Mario's speed drops sharply near x ≈ 660 in both
  players, and the runs split from there. This is not a ledge, as this note first said: the
  Platforms layer is flat there. 1-1 places Goombas and Bob-ombs nearby (a Goomba at
  (612.2, 159.65), a Bob-omb at (834.3, 187.9)) and Mario's contact with them differs between the
  players. Flash's `hurt1` at t = 159 fits being hit. (The enemies were missing from the course
  manifest until the extractor fix of the GBA-demo session; see `docs/NOTES.md`.)
- By t = 206 Mario is 197 px apart in the two players.

The cause is how each player tests shapes, measured with the
[`hittest-edge`](../ingame-probe/README.md#hittest-edge-how-flash-player-tests-shapes)
probe:

- **Flash** tests against the drawn image at screen resolution, so results depend on window
  size.
- **Ruffle** tests the exact vector shape.

So reference logs for the port come from Flash Player, recorded at the game's native
450 × 300 size (`run_flash.sh` now defaults to that).

```
python3 -I tools/research/refruns/compare.py results/1-1-run.flash-32.0.0.387.txt results/1-1-run.ruffle-0.8.0.txt
first difference at t=0: position gap 1.10 px
largest position gap: 197.00 px at t=206
world/seed: first mismatch at t=48
```
