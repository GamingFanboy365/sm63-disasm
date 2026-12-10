# AVM1 execution-order harness

This harness answers questions the decompiled code cannot answer by itself:

1. In what order do `onEnterFrame` handlers on different clips run within one frame?
2. When does a frame script reached through `gotoAndStop` run?
3. How does SWF 8 AVM1 compare booleans and numbers with `""`?

The test mirrors SM63's player clip tree: `Course.Char.charClip.frame`, a later-created sibling
layer, a timeline-placed sprite, and the engine on `_root.onEnterFrame`. Partway through, it
recreates `charClip.frame`, the same thing `charClip.gotoAndStop(state)` does in the game.

## Run

```bash
python3 -I mkshell.py /tmp/shell.swf
```

```bash
ffdec -importScript /tmp/shell.swf /tmp/order.swf scripts
```

```bash
NODE_PATH=$(npm root -g) node run_ruffle.js /path/to/ruffle-package /tmp/order.swf 5
```

- `mkshell.py` writes a minimal SWF 8 with empty script slots.
- FFDec compiles `scripts/**/*.as` into those slots.
- `run_ruffle.js` serves Ruffle's web build (`npm pack @ruffle-rs/ruffle`), runs it in headless
  Chromium through Playwright, and prints the `trace()` output. With `RUFFLE_ALL=1` it also
  prints Ruffle's own warnings, errors and page errors (lines start with `RUFFLE `). Older builds
  work too, e.g. `npm pack @ruffle-rs/ruffle@0.1.0-nightly.2023.7.16`; the load-order results are
  the same in that build, the 2024-06-13 nightly and 0.8.0.

## Results (Ruffle 0.8.0, see `results-ruffle-0.8.0.txt`)

The timestamps (`@Nms`) show where each frame starts.

| Question | Result |
|---|---|
| Handler order in one frame | Script-created clips first, **newest first** (a recreated child jumps to the front). Then timeline-placed clips. **`_root` last.** |
| `gotoAndStop` from a handler | The target frame's script runs right after the calling handler returns, in the same frame. |
| `false == ""`, `0 == ""` | `false`, `false` (`Number("")` is `NaN` in SWF 8) |
| `!"Hover" == ""`, `!"" == ""` | `false`, `false` |

| `onClipEvent(load)` vs the clip's frame-1 script | Parent frame-1 script, then the child's `load`, then the child's frame-1 script. First `enterFrame` comes on the next frame, before that frame's script (`mkloadorder.py`, `results-loadorder-ruffle-0.8.0.txt`). |

The load-order test needs no FFDec: `mkloadorder.py` assembles its actions with `tools/avm1.py`.

```bash
python3 -I mkloadorder.py /tmp/loadorder.swf
```

```bash
NODE_PATH=$(npm root -g) node run_ruffle.js /path/to/ruffle-package /tmp/loadorder.swf 2
```

What this means for SM63 is written up in
[`docs/engine/player.md` §2.3](../../../docs/engine/player.md).

Checked in Adobe Flash Player 32.0.0.387 (see `../flashplayer/`): both this test and the load-order
test give the same lines in the same order as Ruffle (`results-flash-32.0.0.387.txt`,
`results-loadorder-flash-32.0.0.387.txt`). Build the load-order test for Flash Player with
`FP_LOG=1 python3 -I mkloadorder.py out.swf`, since the release player ignores `trace()`.

## Position precision (`twips/`)

`twips/frame_1/DoAction.as` writes values to a clip's `_x`/`_y` and reads them back. Build it like
`scripts/` (mkshell + FFDec; for Flash Player run it through `../flashplayer/fplog.py` first).
Adobe Flash Player 32.0.0.387 and Ruffle 0.8.0 print identical lines (`twips/results.txt`):
every write is **truncated toward zero to a multiple of 1/20 px** (a twip). `7.19999 -> 7.15`,
`0.074 -> 0.05`, `-0.075 -> -0.05`, and `1999.475 -> 1999.45` (the double is just below .475).
`+=` behaves the same, so repeated `_x += 7.19999` loses 0.05 px every time.
