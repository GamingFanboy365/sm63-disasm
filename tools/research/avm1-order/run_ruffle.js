// Run a SWF in Ruffle (web build) inside headless Chromium and print its trace() output.
// Usage: node run_ruffle.js <ruffle-package-dir> <file.swf> [seconds]
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const [ruffleDir, swfPath, secs = '4'] = process.argv.slice(2);
const types = { '.js': 'text/javascript', '.wasm': 'application/wasm', '.swf': 'application/x-shockwave-flash', '.html': 'text/html' };
const page = `<!doctype html><html><body><div id="c"></div><script src="/ruffle/ruffle.js"></script><script>
  window.RufflePlayer = window.RufflePlayer || {};
  window.RufflePlayer.config = { logLevel: "info", autoplay: "on", unmuteOverlay: "hidden", splashScreen: false, letterbox: "off" };
  window.addEventListener("load", () => { const p = window.RufflePlayer.newest().createPlayer();
    p.style.width = "550px"; p.style.height = "400px"; document.getElementById("c").appendChild(p); p.load({ url: "/movie.swf" }); });
</script></body></html>`;

const server = http.createServer((req, res) => {
  let file;
  if (req.url === '/' ) { res.writeHead(200, { 'Content-Type': 'text/html' }); return res.end(page); }
  if (req.url === '/movie.swf') file = swfPath;
  else if (req.url.startsWith('/ruffle/')) file = path.join(ruffleDir, path.basename(req.url.split('?')[0]));
  if (!file || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
}).listen(0, async () => {
  const browser = await chromium.launch();
  const pg = await browser.newPage();
  // Ruffle routes trace() through its log adapter: "%cINFO%c web/src/log_adapter.rs:N%c <msg> <css...>"
  // RUFFLE_ALL=1 also prints Ruffle's own warnings/errors and page errors (prefixed "RUFFLE ").
  if (process.env.RUFFLE_ALL) pg.on('pageerror', e => console.log('RUFFLE pageerror ' + e.message));
  pg.on('console', m => { const t = m.text(); const k = t.indexOf('log_adapter.rs:');
    if (k < 0) { if (process.env.RUFFLE_ALL) console.log('RUFFLE ' + m.type() + ' ' + t.slice(0, 400)); return; }
    const msg = t.slice(t.indexOf('%c', k) + 2).replace(/ color: whitesmoke;.*$/, '').trim(); console.log(msg); });
  await pg.goto(`http://127.0.0.1:${server.address().port}/`);
  await pg.waitForTimeout(parseFloat(secs) * 1000);
  await browser.close(); server.close();
});
