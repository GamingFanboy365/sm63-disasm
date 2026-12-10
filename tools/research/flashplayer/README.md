# Running probes in Adobe Flash Player

Everything in `../avm1-order/` and `../ingame-probe/` was first measured in Ruffle. This folder
runs the same tests in Adobe's own player, so a Ruffle result can be checked against the
original runtime. None of the software below is committed; each user supplies their own copy.

## What it uses

- **Flash Player 32.0.0.387 for Linux, NPAPI plugin** (`libflashplayer.so`, from Adobe's
  `flashplayer32_0r0_387_linux.x86_64.tar.gz`). This is a release build, so `trace()` prints
  nothing.
- **Firefox 78.15.0esr** (`firefox-78.15.0esr.tar.bz2` from ftp.mozilla.org). Firefox 85 removed
  Flash; the 78 ESR line was the last that loads the plugin.
- **Xvfb**, **libfaketime** (apt package `faketime`), and on Ubuntu 24.04 the apt packages
  `libgtk2.0-0` and `libdbus-glib-1-2`.

## Files

- `run_flash.sh <swf> <seconds> [logfile]` serves the SWF on `http://127.0.0.1:8765/`, opens it
  in Firefox under Xvfb and prints each logged line as `TEST <line>`. It:
  - writes `distribution/policies.json` into the Firefox folder, allowing Flash on 127.0.0.1
    (Firefox 78 otherwise asks for click-to-play) and turning off updates;
  - turns off Firefox's sandboxes (they fail inside this container);
  - runs Firefox with the clock set to 1 Dec 2020 through libfaketime. Builds after 32.0.0.371
    carry Adobe's end-of-life block and showed the "blocked" icon here; the `mms.cfg` allow
    list (`/etc/adobe/mms.cfg`, `EnableAllowList=1`) was not accepted.
  - `FP_SHOT=<png>` saves a screenshot before quitting; `FP_DEBUG=1` prints Firefox's log.
  - `FP_KEYS=1` clicks into the movie for focus, then holds the keys named by each logged
    `KEYS <letters>` line through `xdotool` (apt package `xdotool`), using the same letters as
    `run_ruffle.js` (L R U D, S = Space, Z, X).
- `serve.py` is the HTTP server. It also takes `POST /log` with a form field `d` and appends
  its lines to the log.
- `fplog.py <probe-folder> <out-folder>` copies a probe and rewrites each `trace(x);` to append
  `"\n" + x` to `_global.__L`. It adds a `setInterval` to the first root script that POSTs the
  buffer to `/log` every 50 ms with `LoadVars.sendAndLoad`. Output lines are the same text
  `trace()` would print.
- `../avm1-order/mkloadorder.py` takes `FP_LOG=1` to do the same at the P-code level.

## Example

```bash
python3 -I fplog.py ../ingame-probe/toad-8-6 /tmp/toad_fp
```

```bash
ffdec -importScript sm63.swf /tmp/toad_fp.swf /tmp/toad_fp
```

```bash
FP_PLUGIN=/path/to/fp32 FF_DIR=/path/to/firefox ./run_flash.sh /tmp/toad_fp.swf 60
```

The game runs at its real speed (32 fps) here, so a probe needs about as many seconds as its
tick count divided by 32, plus a few seconds for loading.

## Window size matters

Flash Player answers shape hit tests (`hitTest(x, y, true)`) from the drawn image at screen
resolution, so **collision results depend on the embed size**
([hittest-edge](../ingame-probe/README.md#hittest-edge-how-flash-player-tests-shapes)).
SM63's stage is 450 × 300. `run_flash.sh` now embeds it at that size by default
(`FP_SIZE=WxH` to change it; `FP_DPPX` sets Firefox's device pixel ratio). The results below
were recorded earlier at 550 × 400 (1.22×). None of their conclusions depend on a one-pixel
collision difference, but exact positions on slopes and floors would shift slightly at the
native size.

## Results (Flash Player 32.0.0.387)

| Test | Flash Player | Same as Ruffle? |
|---|---|---|
| Load order (`mkloadorder.py`) | parent frame 1 → child `onClipEvent(load)` → child frame 1 | yes, line for line (`../avm1-order/results-loadorder-flash-32.0.0.387.txt`) |
| Handler order and `""` comparisons (`../avm1-order/scripts`) | see `../avm1-order/results-flash-32.0.0.387.txt` | yes, line for line (Flash ran longer, so 4 more lines) |
| `removeMovieClip()` inside handlers owned by `_root` | code after the call keeps running in all three cases | yes |
| `toad-8-6` | after line 9 the Toad is removed, the "freeze Mario" lines never run, Mario walks off (x 860 → 1445) | yes: **no soft-lock in Flash Player either** |
| The other in-game probes | see the table in `../ingame-probe/README.md` | yes, except `gotoAndStop(" 3")`: Flash Player goes to frame 3, Ruffle doesn't move |
