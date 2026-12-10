#!/usr/bin/env bash
# Run a SWF in Adobe Flash Player 32 (NPAPI plugin) inside Firefox 78 ESR under Xvfb,
# and print the lines it POSTs to /log (see fplog.py) as "TEST <line>".
#
# Usage: run_flash.sh <swf> <seconds> [logfile]
# Env:   FP_PLUGIN  folder holding libflashplayer.so (32.0.0.387 tested)
#        FF_DIR     unpacked firefox-78.15.0esr folder (the one holding ./firefox)
#        FP_SHOT    if set, write a screenshot (PNG) there before quitting
#        FP_KEYS=1  press keys named by logged "KEYS <letters>" lines (needs xdotool)
#        FP_SIZE    embed size WxH in CSS pixels (default 450x300, SM63's own stage)
#        FP_DPPX    Firefox device pixel ratio, e.g. 1.0 (default: Firefox's own choice)
#        FP_PORT    HTTP port (default 8765); FP_DISPLAY X display (default :99)
# Writes $FF_DIR/distribution/policies.json (Flash allowed for 127.0.0.1, no updates).
# Needs: Xvfb, python3, libfaketime (apt: faketime). The 32.0.0.387 build shows Adobe's
#        end-of-life block screen for content after 12 Jan 2021; its mms.cfg allow list did
#        not help here, so Firefox runs with the clock set to 2020 (FP_FAKETIME overrides).
set -u
SWF=$(readlink -f "$1"); SECS=$2; LOG=${3:-$(mktemp)}
HERE=$(cd "$(dirname "$0")" && pwd)
PORT=${FP_PORT:-8765}; DISP=${FP_DISPLAY:-:99}
WORK=$(mktemp -d); PROF=$WORK/profile; mkdir -p "$PROF" "$WORK/www" "$WORK/plugins"
cp "$SWF" "$WORK/www/game.swf"
cp "$FP_PLUGIN/libflashplayer.so" "$WORK/plugins/"
cat > "$WORK/www/index.html" <<HTML
<!DOCTYPE html><html><body style="margin:0;background:#000">
<embed src="game.swf" width="FPW" height="FPH" type="application/x-shockwave-flash"
 quality="high" allowScriptAccess="always" wmode="window">
</body></html>
HTML
cat > "$PROF/user.js" <<'JS'
user_pref("plugin.state.flash", 2);
user_pref("plugins.click_to_play", false);
user_pref("plugins.flashBlock.enabled", false);
user_pref("plugin.load_flash_only", true);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("app.update.enabled", false);
user_pref("app.update.auto", false);
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.tabs.warnOnClose", false);
user_pref("dom.ipc.plugins.timeoutSecs", -1);
user_pref("dom.ipc.plugins.hangUITimeoutSecs", 0);
user_pref("extensions.blocklist.enabled", false);
user_pref("network.proxy.type", 0);
user_pref("browser.startup.page", 1);
user_pref("browser.startup.homepage", "http://127.0.0.1:PORTX/index.html");
user_pref("startup.homepage_welcome_url", "");
user_pref("browser.aboutwelcome.enabled", false);
user_pref("app.update.disabledForTesting", true);
user_pref("app.update.checkInstallTime", false);
user_pref("app.update.doorhanger", false);
JS
sed -i "s/PORTX/$PORT/" "$PROF/user.js"
# FP_SIZE: embed size in CSS pixels, default the SWF's own stage (450x300 for SM63). Flash's
# shape hitTest works on the drawn image, so the size changes collision; keep it native.
FPSZ=${FP_SIZE:-450x300}
sed -i "s/FPW/${FPSZ%x*}/; s/FPH/${FPSZ#*x}/" "$WORK/www/index.html"
# FP_DPPX: Firefox CSS-to-device pixel ratio (e.g. 1.0). Flash's shape hitTest works on the
# drawn image, so this changes collision results; reference runs use 1.0.
if [ -n "${FP_DPPX:-}" ]; then echo "user_pref(\"layout.css.devPixelsPerPx\", \"$FP_DPPX\");" >> "$PROF/user.js"; fi
mkdir -p "$FF_DIR/distribution"
cat > "$FF_DIR/distribution/policies.json" <<POL
{"policies": {"DisableAppUpdate": true,
  "FlashPlugin": {"Allow": ["http://127.0.0.1:$PORT"], "Default": true, "Locked": true}}}
POL
: > "$LOG"
DISPLAY=$DISP FP_KEYS=${FP_KEYS:-} python3 -I "$HERE/serve.py" "$WORK/www" "$PORT" "$LOG" &
SRV=$!
Xvfb "$DISP" -screen 0 800x600x24 -nolisten tcp >/dev/null 2>&1 &
XV=$!
sleep 1
FT=/usr/lib/x86_64-linux-gnu/faketime/libfaketime.so.1
# The plugin blocks content dated after 12 Jan 2021; run it with the clock set to 2020.
DISPLAY=$DISP LD_PRELOAD=$FT FAKETIME="${FP_FAKETIME:-@2020-12-01 00:00:00}" MOZ_PLUGIN_PATH=$WORK/plugins MOZ_DISABLE_CONTENT_SANDBOX=1 MOZ_DISABLE_NPAPI_SANDBOX=1 \
  MOZ_DISABLE_GMP_SANDBOX=1 MOZ_DISABLE_RDD_SANDBOX=1 MOZ_DISABLE_SOCKET_PROCESS_SANDBOX=1 \
  "$FF_DIR/firefox" -profile "$PROF" -no-remote -width 800 -height 600 "http://127.0.0.1:$PORT/index.html" >"$WORK/ff.log" 2>&1 &
FF=$!
# Click inside the movie so it has keyboard focus.
if [ -n "${FP_KEYS:-}" ]; then sleep 6; DISPLAY=$DISP xdotool mousemove 200 250 click 1; SECS=$((SECS-6)); fi
sleep "$SECS"
if [ -n "${FP_SHOT:-}" ]; then DISPLAY=$DISP import -window root "$FP_SHOT" 2>/dev/null; fi
kill $FF 2>/dev/null; sleep 1; pkill -P $FF 2>/dev/null; kill -9 $FF 2>/dev/null
kill $SRV $XV 2>/dev/null
wait 2>/dev/null
[ -n "${FP_DEBUG:-}" ] && tail -20 "$WORK/ff.log"
rm -rf "$WORK"
