// Records a slow, captioned walkthrough of the live MVP by driving headless
// Chrome over the DevTools protocol. Usage: node record_demo.mjs <out_dir>
// Output: frames + frames.txt (ffmpeg concat list). Needs Node 22+ and Chrome.
import { spawn } from "node:child_process";
import fs from "node:fs";

const URL_ = "https://aamirkn98-byte.github.io/home-rebooking-study/mvp/";
const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--disable-gpu", "--remote-debugging-port=9334", "--window-size=900,780", `--user-data-dir=${OUT}/profile`, "about:blank"], { stdio: "ignore" });
await sleep(2500);
const targets = await fetch("http://localhost:9334/json").then((r) => r.json());
const ws = new WebSocket(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0; const pending = new Map();
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d.result); pending.delete(d.id); } };
const send = (method, params = {}) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
const js = async (expr) => (await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true })).result?.value;

await send("Emulation.setDeviceMetricsOverride", { width: 900, height: 780, deviceScaleFactor: 1, mobile: false });
await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "light" }, { name: "prefers-reduced-motion", value: "reduce" }] });
await send("Page.navigate", { url: URL_ });
await sleep(3500);
await js(`localStorage.clear(); location.reload()`);
await sleep(3500);
await js(`(() => { const c = document.createElement('div'); c.id = '__cap'; c.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:99999;background:#14161a;color:#fff;font:600 19px/1.3 Inter,system-ui,sans-serif;padding:14px 22px;border-top:4px solid #ffd23f';
  document.body.appendChild(c); const r = document.createElement('div'); r.id = '__ring'; r.style.cssText = 'position:fixed;z-index:99998;border:4px solid #ffd23f;border-radius:14px;box-shadow:0 0 0 5px rgba(255,210,63,.35);pointer-events:none;display:none'; document.body.appendChild(r); document.body.style.paddingBottom = '70px'; })()`);

const frames = []; let n = 0;
async function shot(hold) {
  const { data } = await send("Page.captureScreenshot", { format: "png" });
  const f = `f${String(++n).padStart(3, "0")}.png`;
  fs.writeFileSync(`${OUT}/${f}`, Buffer.from(data, "base64"));
  frames.push([f, hold]);
}
const cap = (t) => js(`document.getElementById('__cap').textContent = ${JSON.stringify(t)}`);
async function click(sel, caption, hold = 2.4, nth = 0) {
  if (caption) await cap(caption);
  const ok = await js(`(() => { const el = document.querySelectorAll(${JSON.stringify(sel)})[${nth}]; if (!el) return false; el.scrollIntoView({ block: 'center', behavior: 'instant' }); return true; })()`);
  if (!ok) throw new Error("missing " + sel);
  await sleep(350);
  await js(`(() => { const b = document.querySelectorAll(${JSON.stringify(sel)})[${nth}].getBoundingClientRect(); const r = document.getElementById('__ring');
    Object.assign(r.style, { display: 'block', left: b.left - 6 + 'px', top: b.top - 6 + 'px', width: b.width + 12 + 'px', height: b.height + 12 + 'px' }); })()`);
  await sleep(150); await shot(1.3);                       // show where the tap goes
  await js(`document.getElementById('__ring').style.display = 'none'; document.querySelectorAll(${JSON.stringify(sel)})[${nth}].click()`);
  await sleep(900); await shot(hold);
}
async function ask(text, caption, holdAnswer) {
  await cap(caption);
  for (const part of [text.slice(0, Math.ceil(text.length / 3)), text.slice(0, Math.ceil((2 * text.length) / 3)), text]) {
    await js(`document.getElementById('askInput').value = ${JSON.stringify(part)}`); await shot(0.8);
  }
  const before = await js(`document.querySelectorAll('.msg.bot').length`);
  await js(`document.getElementById('askForm').requestSubmit()`);
  await sleep(500); await shot(1.2);                        // typing dots
  for (let i = 0; i < 60; i++) { await sleep(500); if (await js(`document.querySelectorAll('.msg.bot').length > ${before} && !document.querySelector('.typing')`)) break; }
  await js(`(() => { const c = document.getElementById('chat'); c.style.maxHeight = 'none'; const u = [...document.querySelectorAll('.msg.user')].pop(); window.scrollTo({ top: u.getBoundingClientRect().top + window.scrollY - 90, behavior: 'instant' }); })()`);
  await sleep(400); await cap(caption + (await js(`[...document.querySelectorAll('.msg.bot')].pop().classList.contains('safety')`) ? "  →  fixed safety steps, the AI is bypassed" : "  →  answered by the live AI agent")); await shot(holdAnswer);
  return js(`[...document.querySelectorAll('.msg.bot .bubble')].pop().innerText`);
}

const log = {};
await cap("Ghar Saathi: a home-care companion. Pick what you need."); await shot(3.5);

// 1. Something's wrong
await click('[data-go="fix"]', "1 of 4 · Something's wrong: where is the problem?");
await click('.tile[data-v="water"]', "Tap the area: Water & taps");
await click('.tile[data-v="drain"]', "Tap what's happening: blocked or slow drain", 3.5);
await click(".chk input", "Try-first checklist: tick each step as you do it", 1.6, 0);
await click(".chk input", "", 2.2, 1);
await click("#fixedNo", "Did that fix it? No → it shows who to call and what to tell them", 5);

// 2. Job card
await click("#afterJob", "2 of 4 · After the visit: make a job card");
await click('.tile[data-v="0"]', "When was it done? Today");
await click('.tile[data-v="30"]', "Re-do period: 30 days → the job card, like the sticker on a purifier", 5.5);

// 3. Plan my home
await click('[data-nav="home"]', "Back to home", 1.6);
await click('[data-go="plan"]', "3 of 4 · Plan my home: which city?");
await click('.tile[data-v="Mumbai"]', "City: Mumbai (seasons change what a home needs)");
await click('.tile[data-v="apartment"]', "Home type: flat");
await click('.tile[data-v="ac"]', "Tap what the home has: AC…", 1.2);
await click('.tile[data-v="ro"]', "…water purifier…", 1.2);
await click('.tile[data-v="sofa"]', "…and sofa", 2);
await click('[data-nav="next"]', "Anything done in the last 3 months?", 2.6);
await click('[data-nav="next"]', "The plan: what's due in the next 90 days, each with try-first steps", 5.5);
await js(`window.scrollTo({ top: 420, behavior: 'instant' })`); await sleep(500); await cap("Tap any row for steps. 'Not for my home' is always offered."); await shot(4);

// 4. AI agent, live
await js(`window.scrollTo({ top: 0, behavior: 'instant' })`);
await click('[data-nav="home"]', "Back to home", 1.6);
await click('[data-go="fix"]', "4 of 4 · Not in the list? Describe it in your own words", 1.8);
await click(".describe", "Free text goes to the AI agent (no key or sign-up needed)", 2.2);
log.q1 = await ask("AC se pani tapak raha hai", "Hinglish question: 'AC se pani tapak raha hai'", 6.5);
log.q2 = await ask("Upstairs neighbour has a leak and my ceiling is damp. Should I book someone?", "A case where no booking is needed", 7);
log.q3 = await ask("kitchen mein gas ki smell aa rahi hai", "A safety case: gas smell", 7);
await cap("Ghar Saathi · try it: aamirkn98-byte.github.io/home-rebooking-study/mvp/"); await shot(4);

fs.writeFileSync(`${OUT}/frames.txt`, frames.map(([f, d]) => `file '${f}'\nduration ${d}`).join("\n") + `\nfile '${frames[frames.length - 1][0]}'\n`);
fs.writeFileSync(`${OUT}/answers.json`, JSON.stringify(log, null, 1));
console.log("frames", frames.length, "seconds", frames.reduce((a, [, d]) => a + d, 0).toFixed(0));
ws.close(); chrome.kill();
