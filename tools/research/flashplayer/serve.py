#!/usr/bin/env python3
"""Serve a folder over HTTP on 127.0.0.1 and collect log lines that a SWF POSTs to /log.

Flash Player's release build ignores trace(), so probes built with fplog.py send their
output here instead. Each POST body is a url-encoded form with field d (one or more
lines). Lines are appended to the log file and printed with the prefix "TEST ".
With FP_KEYS=1, a logged line "KEYS <letters>" sets which keys are held, through xdotool on
$DISPLAY: L R U D = arrows, S = Space, Z, X (same letters as ../avm1-order/run_ruffle.js).
Usage: python3 -I serve.py <folder> <port> <logfile>
"""
import http.server
import os
import subprocess
import sys
import urllib.parse

KEYS = os.environ.get("FP_KEYS") == "1"
KEYNAME = {"L": "Left", "R": "Right", "U": "Up", "D": "Down", "S": "space", "Z": "z", "X": "x"}
held = set()


def set_keys(letters):
    want = {KEYNAME[c] for c in letters if c in KEYNAME}
    up, down = held - want, want - held
    if up:
        subprocess.run(["xdotool", "keyup", *sorted(up)], check=False)
    if down:
        subprocess.run(["xdotool", "keydown", *sorted(down)], check=False)
    held.clear()
    held.update(want)

root, port, logfile = sys.argv[1], int(sys.argv[2]), sys.argv[3]


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=root, **k)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n).decode("utf-8", "replace")
        d = urllib.parse.parse_qs(body).get("d", [""])[0]
        if d and not d.startswith("\n"):
            # Every logged line is appended as "\n" + text, so a batch that does not start
            # with a newline begins with the string form of the unset buffer ("undefined").
            d = d.split("\n", 1)[1] if "\n" in d else ""
        with open(logfile, "a") as f:
            for line in d.split("\n"):
                if line:
                    f.write(line + "\n")
                    print("TEST " + line, flush=True)
                    if KEYS and line.startswith("KEYS"):
                        set_keys(line[4:].strip())
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"ok=1")

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
