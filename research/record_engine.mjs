// Records a slow, captioned walkthrough of the live discovery-engine page by
// driving headless Chrome over the DevTools protocol.
// Usage: node record_engine.mjs <out_dir>   (then encode frames.txt with ffmpeg)
import { spawn } from "node:child_process";
import fs from "node:fs";

const URL_ = "https://aamirkn98-byte.github.io/home-rebooking-study/engine/";
const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--disable-gpu", "--remote-debugging-port=9335", "--window-size=1280,800", `--user-data-dir=${OUT}/profile`, "about:blank"], { stdio: "ignore" });
await sleep(2500);
const targets = await fetch("http://localhost:9335/json").then((r) => r.json());
const ws = new WebSocket(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0; const pending = new Map();
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d.result); pending.delete(d.id); } };
const send = (method, params = {}) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
const js = async (expr) => (await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true })).result?.value;

await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "light" }, { name: "prefers-reduced-motion", value: "reduce" }] });
await send("Page.navigate", { url: URL_ });
await sleep(5000);
await js(`(() => { const c = document.createElement('div'); c.id = '__cap'; c.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:99999;background:#14161a;color:#fff;font:600 20px/1.3 Inter,system-ui,sans-serif;padding:15px 28px;border-top:4px solid #ffd23f';
  document.body.appendChild(c); const r = document.createElement('div'); r.id = '__ring'; r.style.cssText = 'position:fixed;z-index:99998;border:4px solid #ffd23f;border-radius:14px;box-shadow:0 0 0 5px rgba(255,210,63,.4);pointer-events:none;display:none'; document.body.appendChild(r);
  document.body.style.paddingBottom = '80px'; document.documentElement.style.scrollBehavior = 'auto'; })()`);

const frames = []; let n = 0;
async function shot(hold) {
  const { data } = await send("Page.captureScreenshot", { format: "png" });
  const f = `f${String(++n).padStart(3, "0")}.png`;
  fs.writeFileSync(`${OUT}/${f}`, Buffer.from(data, "base64")); frames.push([f, hold]);
}
const cap = (t) => js(`document.getElementById('__cap').textContent = ${JSON.stringify(t)}`);
const view = async (sel, offset = 80) => { await js(`window.scrollTo({ top: document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect().top + window.scrollY - ${offset}, behavior: 'instant' })`); await sleep(400); };
async function ring(sel, nth = 0) {
  await js(`(() => { const b = document.querySelectorAll(${JSON.stringify(sel)})[${nth}].getBoundingClientRect(); const r = document.getElementById('__ring');
    Object.assign(r.style, { display: 'block', left: b.left - 6 + 'px', top: b.top - 6 + 'px', width: b.width + 12 + 'px', height: b.height + 12 + 'px' }); })()`);
  await sleep(150);
}
const unring = () => js(`document.getElementById('__ring').style.display = 'none'`);
async function click(sel, caption, hold = 4, then = "#steps") {
  if (caption) await cap(caption);
  const ok = await js(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return false; el.scrollIntoView({ block: 'center', behavior: 'instant' }); return true; })()`);
  if (!ok) throw new Error("missing " + sel);
  await sleep(350); await ring(sel); await shot(1.4);
  await unring(); await js(`document.querySelector(${JSON.stringify(sel)}).click()`);
  await sleep(700); if (then) await view(then, 70); await shot(hold);
}

// 1. The finding
await cap("Discovery engine: what 4,361 public reviews and posts say about re-booking"); await shot(4.5);
await view(".first", 90); await cap("The finding: teal dot = people who keep using it, orange ring = people who stopped"); await shot(6);
await ring("#dumbbell .db", 3); await cap("'Local person or neighbour instead': 0% of returners, 19% of people who stopped"); await shot(5); await unring();
await ring("#figs div", 1); await cap("Only 4% of review text is about the moment the next need appears: the blind spot"); await shot(4.5); await unring();

// 2. Survey
await view("#survey", 70); await cap("Checked with 12 real customers: all satisfied, 3 booked again, every non-returner used a local provider"); await shot(6);
await ring("#svHyp"); await cap("Each engine hypothesis gets a verdict. One was challenged, and the problem statement changed"); await shot(5.5); await unring();

// 3. Six steps
await view("#steps", 70); await cap("How it works: six steps, one at a time"); await shot(3.5);
await click("#t1", "Step 1 · Collect: public sources only, and what was blocked", 5);
await click('#pager [data-go="2"]', "Step 2 · Label: Claude tags each review and must quote its evidence", 6);
await click('#pager [data-go="3"]', "Step 3 · Correct: 1-star reviews are 3% of ratings but 58% of written reviews, so they are re-weighted", 6);
await click('#pager [data-go="4"]', "Step 4 · Compare: five opportunity areas, scored on the same footing", 6);
await click('#pager [data-go="5"]', "Step 5 · Check: the keyword layer vs Claude, and a hand-labelled golden set", 5);
await click("#gOpen", "Golden set: label 20 reviews by hand. The AI's labels stay hidden until you submit", 4.5, "#golden");
await js(`(() => { const it = document.querySelector('.gitem'); it.querySelector('select').value = 'unknown'; })()`);
await ring(".gitem"); await cap("For each review: did they come back, and which reasons do they give?"); await shot(4); await unring();

// 4. Try it, live
await js(`document.querySelector('#t6').scrollIntoView({ block: 'center', behavior: 'instant' })`);
await click("#t6", "Step 6 · Try it: paste any review and label it live", 4);
await cap("Two sample reviews are filled in. Click 'Label these'");
await ring("#tryBtn"); await shot(1.6); await unring();
await js(`document.querySelector('#tryBtn').click()`);
await sleep(600); await shot(1.2);
for (let i = 0; i < 60; i++) { await sleep(500); if (await js(`!!document.querySelector('#tryOut table')`)) break; }
await view("#tryOut", 120); await cap("Left: keyword layer. Right: the hosted AI model with the same codebook, with quoted evidence"); await shot(8);
const out = await js(`[...document.querySelectorAll('#tryOut tbody tr')].map(r => [...r.children].slice(1).map(c => c.innerText.replace(/\\n+/g, ' | ')))`);
const err = await js(`document.querySelector('#tryOut .bad')?.innerText || ''`);
await cap("Discovery engine · aamirkn98-byte.github.io/home-rebooking-study/engine/"); await shot(4);

fs.writeFileSync(`${OUT}/frames.txt`, frames.map(([f, d]) => `file '${f}'\nduration ${d}`).join("\n") + `\nfile '${frames[frames.length - 1][0]}'\n`);
fs.writeFileSync(`${OUT}/result.json`, JSON.stringify({ out, err }, null, 1));
console.log("frames", frames.length, "seconds", frames.reduce((a, [, d]) => a + d, 0).toFixed(0), "| error:", err || "none");
ws.close(); chrome.kill();
