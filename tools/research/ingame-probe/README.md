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
