#!/usr/bin/env node
// Captures sharp screenshots of parts of a live web page, for a page's img/ folder.
//
//   node capture.cjs URL OUTDIR [--scale 2] [--width 1280] [--height 900] [--wait 6] NAME=JS ...
//   node capture.cjs URL --eval JS            print what a JS expression returns (to find elements)
//
// Each NAME=JS is an output file name and a page expression that returns an Element, or a pair
// [element to scroll to, element to capture] for pages whose sticky part changes as you scroll. It is
// scrolled to the middle of the view, the page waits --wait seconds (for its own animations to finish),
// hides fixed overlays such as cookie banners, then the element's box is saved as OUTDIR/NAME at --scale device pixels per CSS pixel. Scale 2 keeps
// text sharp on high-density screens; a 1x shot looks blurred there.
//
// Uses the installed Google Chrome or Chromium, headless, with a throwaway profile (none of the person's
// cookies or sign-ins), over the DevTools protocol. Needs Node 22+ (global WebSocket). No Playwright.
// Example:
//   node capture.cjs https://example.com/product img --wait 8 \
//     'brief.png=[...document.querySelectorAll("h3")].find(h=>/Morning/.test(h.textContent)).closest("section")'
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const argv = process.argv.slice(2);
const opt = { scale: 2, width: 1280, height: 900, wait: 6 };
const shots = [];
let url, outdir, evalExpr;
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a.startsWith('--')) {
    const k = a.slice(2), v = argv[++i];
    if (k === 'eval') evalExpr = v; else opt[k] = Number(v);
  } else if (!url) url = a;
  else if (!outdir && !evalExpr && !a.includes('=')) outdir = a;
  else { const j = a.indexOf('='); shots.push([a.slice(0, j), a.slice(j + 1)]); }
}
if (!url || (!evalExpr && (!outdir || !shots.length))) {
  console.error('usage: node capture.cjs URL OUTDIR [--scale 2] [--wait 6] NAME=JS ...  |  node capture.cjs URL --eval JS');
  process.exit(1);
}

const chrome = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser']
  .map((b) => process.env.PATH.split(':').map((d) => path.join(d, b)).find((p) => fs.existsSync(p)))
  .find(Boolean);
if (!chrome) { console.error('No Chrome or Chromium found on PATH.'); process.exit(2); }

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'capture-'));

(async () => {
  const proc = spawn(chrome, ['--headless=new', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
    '--disable-gpu', `--user-data-dir=${profile}`, '--remote-debugging-port=0', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const port = await new Promise((res, rej) => {
    let buf = '';
    proc.stderr.on('data', (d) => { buf += d; const m = buf.match(/DevTools listening on ws:\/\/[^:]+:(\d+)\//); if (m) res(m[1]); });
    setTimeout(() => rej(new Error('Chrome did not start')), 20000);
  });
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r, { once: true }));
  let id = 0; const wait = new Map(); const events = [];
  ws.addEventListener('message', (e) => {
    const m = JSON.parse(e.data);
    if (m.id && wait.has(m.id)) { const [res, rej] = wait.get(m.id); wait.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
    else if (m.method) events.push(m.method);
  });
  const send = (method, params = {}) => new Promise((res, rej) => { wait.set(++id, [res, rej]); ws.send(JSON.stringify({ id, method, params })); });
  const run = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };

  try {
    await send('Page.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: opt.width, height: opt.height, deviceScaleFactor: opt.scale, mobile: false });
    await send('Page.navigate', { url });
    for (let t = 0; t < 60 && !events.includes('Page.loadEventFired'); t++) await sleep(500);
    await sleep(1500);
    if (evalExpr) { console.log(JSON.stringify(await run(evalExpr), null, 2)); return; }
    fs.mkdirSync(outdir, { recursive: true });
    for (const [name, expr] of shots) {
      await run(`(() => { const r = (${expr}); const [to, el] = Array.isArray(r) ? r : [r, r];
        if (!to || !el) throw new Error('no element'); window.__cap = el; to.scrollIntoView({ block: 'center' }); })()`);
      await sleep(opt.wait * 1000);
      // Hide fixed and sticky overlays (cookie banners, headers) that are not part of the shot.
      const r = await run(`(() => { const el = window.__cap;
        for (const o of document.querySelectorAll('body *')) {
          const p = getComputedStyle(o).position;
          if ((p === 'fixed' || p === 'sticky') && !o.contains(el) && !el.contains(o)) o.style.visibility = 'hidden';
        }
        const b = el.getBoundingClientRect(); return { x: b.x + scrollX, y: b.y + scrollY, width: b.width, height: b.height }; })()`);
      if (r.height > opt.height) console.error(`${name}: taller than the view (${Math.round(r.height)} > ${opt.height}); raise --height`);
      await sleep(300);
      // Stay inside the view: capturing beyond it re-lays out the page and can drop images mid-load.
      const shot = await send('Page.captureScreenshot', { format: 'png', clip: { ...r, scale: 1 } });
      const file = path.join(outdir, name);
      fs.writeFileSync(file, Buffer.from(shot.data, 'base64'));
      console.log(`${file}: ${Math.round(r.width * opt.scale)}x${Math.round(r.height * opt.scale)} px`);
    }
  } finally {
    ws.close(); proc.kill();
    setTimeout(() => fs.rmSync(profile, { recursive: true, force: true }), 500);
  }
})().catch((e) => { console.error(e.message); process.exit(1); });
