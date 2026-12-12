{
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pct = (x) => (x == null ? "–" : Math.round(x * 100) + "%");
const nf = (n) => Number(n).toLocaleString("en-IN");

const [S, CB, GI, GA] = await Promise.all(["summary.json", "codebook.json", "golden_items.json", "golden_ai.json"].map((f) => fetch(f).then((r) => r.json())));
const D = Object.fromEntries(S.drivers.map((d) => [d.code, d]));
const lab = (c) => CB.drivers[c]?.label || c;
$("#repoLink").href = S.repo || "#";

// ---------- finding: dumbbell ----------
const ROWS = [
  ["D12_habit_convenience", "My go-to, reliable"], ["D14_multi_category", "Uses it for many services"], ["D13_favourite_pro", "Wants the same professional"],
  ["D04_local_network", "Local person or neighbour instead"], ["D09_after_service_gap", "Problem after the job"], ["D08_upsell_parts", "Surprise extra charges"],
  ["D05_price", "Price felt high", true], ["D07_availability", "No slot or cancelled", true],
];
const max = Math.ceil(Math.max(...ROWS.flatMap(([c]) => [D[c].share_in_repeat, D[c].share_in_lapsed])) * 10) / 10;
const x = (v) => (v / max) * 100;
$("#nCap").textContent = `${S.n_repeat} keep using · ${S.n_lapsed} stopped`;
$("#dumbbell").innerHTML = ROWS.map(([c, name, out]) => {
  const r = D[c].share_in_repeat, l = D[c].share_in_lapsed, lo = Math.min(r, l), hi = Math.max(r, l);
  return `<div class="db"><div class="lab">${esc(name)}${out ? "<small>outside this brief</small>" : ""}</div>
    <div class="track"><span class="seg" style="left:${x(lo)}%;width:${x(hi - lo)}%"></span>
      <span class="dot d-lap" style="left:${x(l)}%" title="Stopped ${pct(l)}"></span><span class="dot d-rep" style="left:${x(r)}%" title="Keep using ${pct(r)}"></span></div>
    <div class="val"><span class="r">${pct(r)}</span> · <span class="l">${pct(l)}</span></div></div>`;
}).join("");
$("#ticks").innerHTML = [0, max / 2, max].map((t) => `<span>${Math.round(t * 100)}%</span>`).join("");
const st = S.stage_mix_raw, nextNeed = (st.need || 0) + (st.next_need || 0);
$("#figs").innerHTML = [
  [nf(S.volume.total_items), "public reviews and posts analysed"],
  [pct(nextNeed), "of review text is about the moment the next need appears"],
  [`${pct(D.D04_local_network.share_in_lapsed)} vs ${pct(D.D04_local_network.share_in_repeat)}`, "mention a local person or neighbour: people who stopped vs people who stay"],
  ["~84%", "of the company's India services value comes from repeat users (shareholder letter, 9M FY26)"],
].map(([b, s]) => `<div><b>${esc(b)}</b><span>${esc(s)}</span></div>`).join("");

// ---------- stepper ----------
const STEPS = ["Collect", "Label", "Correct", "Compare", "Check", "Try it"];
let cur = 1;
$("#stepper").innerHTML = STEPS.map((s, i) => `<button role="tab" id="t${i + 1}" aria-controls="p${i + 1}" aria-selected="${i === 0}"><b>${i + 1}</b>${s}</button>`).join("");
function go(n, scroll = true) {
  cur = Math.max(1, Math.min(STEPS.length, n));
  STEPS.forEach((_, i) => { $(`#p${i + 1}`).hidden = i + 1 !== cur; $(`#t${i + 1}`).setAttribute("aria-selected", i + 1 === cur); });
  $("#pager").innerHTML = `${cur > 1 ? `<button class="btn ghost" data-go="${cur - 1}">Back: ${STEPS[cur - 2]}</button>` : "<span></span>"}
    ${cur < STEPS.length ? `<button class="btn" data-go="${cur + 1}">Next: ${STEPS[cur]}</button>` : `<a class="btn" href="../mvp/">See the MVP it led to</a>`}`;
  if (scroll) $("#steps").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth" });
}
$("#stepper").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) go(+b.id.slice(1)); });
$("#pager").addEventListener("click", (e) => { const b = e.target.closest("[data-go]"); if (b) go(+b.dataset.go); });
$("#stepper").addEventListener("keydown", (e) => { if (e.key === "ArrowRight") go(cur + 1, false); if (e.key === "ArrowLeft") go(cur - 1, false); });
go(1, false);

// ---------- step 1: collect ----------
const src = Object.entries(S.volume.by_source);
const names = { play_store: "Google Play reviews", app_store: "App Store reviews (newest)" };
const sMax = Math.max(...src.map(([, n]) => n));
$("#collectLead").textContent = `${nf(S.volume.total_items)} items from five public sources, plus four company filings read for facts. ${nf(S.volume.instahelp_only_excluded)} items only about the quick-housekeeping service were removed, because the metric excludes it.`;
$("#srcBars").innerHTML = src.map(([k, n]) => `<div class="hb"><span class="lab">${esc(names[k] || k)}</span><span class="bar" style="width:${(n / sMax) * 100}%"></span><span class="n">${nf(n)}</span></div>`).join("") +
  (S.public_docs || []).map((d) => `<div class="hb"><span class="lab"><a href="${esc(d.url)}">${esc(d.name)}</a></span><span></span><span class="n">filing</span></div>`).join("");
$("#blocked").textContent = `Not used, because they refuse automated access: ${(S.blocked_sources || []).map((b) => b.split(" (")[0]).join(", ")}.`;

// ---------- step 2: label ----------
const EX = { text: "This is a great app that provides all the necessary household services at one place. Electricians, plumbers, painters, etc. are of high quality, they arrive on time and listen to the query carefully, and do their job with dedication.",
  quote: "all the necessary household services at one place", stage: "The visit itself", ret: "Not stated", drivers: ["D12_habit_convenience", "D14_multi_category"], cats: "Electrician, plumber, carpenter · painting" };
$("#exText").innerHTML = esc(EX.text).replace(esc(EX.quote), `<mark>${esc(EX.quote)}</mark>`);
$("#exTags").innerHTML = [["Journey stage", EX.stage], ["Came back?", EX.ret], ["Reasons", EX.drivers.map(lab).join(" · ")], ["Service", EX.cats], ["Quoted evidence", `"${EX.quote}"`]]
  .map(([a, b]) => `<dt>${a}</dt><dd>${esc(b)}</dd>`).join("");
$("#labelLead").textContent = `${nf(S.volume.llm_labelled)} store reviews were labelled this way (700 rich in signal, 300 at random), plus ${nf(S.community?.llm_labelled || 0)} complaint-forum and curated posts. A keyword layer labels all ${nf(S.volume.total_items)} for comparison.`;

// ---------- step 3: correct ----------
const pop = S.bias.population_star_share, smp = S.bias.sample_star_share;
$("#starBars").innerHTML = [5, 4, 3, 2, 1].map((k) => `<div class="hb"><span class="lab">${k} star${k > 1 ? "s" : ""}</span>
  <span style="display:grid;gap:3px"><span class="bar" style="width:${pop[k] * 100}%"></span><span class="bar alt" style="width:${smp[k] * 100}%"></span></span>
  <span class="n">${pct(pop[k])}<br><span class="muted">${pct(smp[k])}</span></span></div>`).join("");
$("#gapNote").textContent = `1-star ratings are ${pct(pop[1])} of all ratings but ${pct(smp[1])} of written reviews, so each 1-star review counts ${S.bias.star_weight[1]}× and each 5-star review ${S.bias.star_weight[5]}×.`;
const la = S.lapsed_audit || {};
$("#biasList").innerHTML = [
  `Only ${pct(nextNeed)} of review text covers the next need, so interviews include at least 3 people who did not come back`,
  `"Stopped" means the review says so explicitly: ${la.strict_lapsed} of the ${la.claude_lapsed} that Claude first marked`,
  `${nf(S.volume.instahelp_only_excluded)} quick-housekeeping items removed: outside the metric`,
].map((t) => `<li>${esc(t)}</li>`).join("");

// ---------- step 4: compare ----------
$("#oppTable").innerHTML = `<thead><tr><th>Area</th><th class="num">Reach</th><th class="num">Stay</th><th class="num">Stopped</th><th>In scope?</th></tr></thead><tbody>` +
  S.opportunities.map((o) => { const v = o.scope.startsWith("Yes") ? "v-yes" : o.scope.startsWith("Partly") ? "v-part" : "v-no";
    return `<tr${o.name === "Next-need capture" ? ' style="background:var(--teal-soft)"' : ""}><td><b>${esc(o.name)}</b><br><span class="muted small">${esc(o.read)}</span></td>
      <td class="num">${pct(o.reach)}</td><td class="num">${pct(o.in_repeat)}</td><td class="num">${pct(o.in_lapsed)}</td><td class="verdict ${v}">${esc(o.scope.split(" (")[0])}</td></tr>`; }).join("") + "</tbody>";

// ---------- step 5: check ----------
$("#auditLead").textContent = `A hand check of 20 reviews Claude marked as "stopped" found only ${la.manual_check ? "half" : "some"} said so outright, so the comparison now uses the strict group. Five such corrections are recorded in the evidence log.`;
const AGR = ["D07_availability", "D10_app_support", "D09_after_service_gap", "D05_price", "D08_upsell_parts", "D12_habit_convenience", "D06_pro_variance", "D04_local_network"];
$("#agrTable").innerHTML = `<thead><tr><th>Reason</th><th class="num">Claude found</th><th class="num">Keywords caught</th></tr></thead><tbody>` +
  S.agreement.filter((a) => AGR.includes(a.code)).map((a) => `<tr><td>${esc(lab(a.code))}</td><td class="num">${a.llm_pos}</td><td class="num">${a.recall == null ? "–" : pct(a.recall)}</td></tr>`).join("") + "</tbody>";
$("#gOpen").onclick = () => { $("#golden").hidden = false; $("#golden").scrollIntoView({ behavior: "smooth" }); };
$("#gItems").innerHTML = GI.map((g, i) => `<div class="gitem" data-gid="${esc(g.gid)}">
  <span class="small muted">Review ${i + 1} of ${GI.length}</span><p class="q">${esc(g.text)}</p>
  <div class="row" style="margin-bottom:8px"><label for="r_${esc(g.gid)}" class="small muted" style="border:0;padding:0">Came back?</label>
    <select id="r_${esc(g.gid)}"><option value="">Choose</option><option value="repeat">Says they keep using it</option><option value="lapsed">Says they stopped</option><option value="first">First or only booking</option><option value="unknown">Not stated</option></select></div>
  <div class="opts">${Object.entries(CB.drivers).map(([k, d]) => `<label title="${esc(d.desc)}"><input type="checkbox" value="${k}">${esc(d.label)}</label>`).join("")}</div></div>`).join("");
const readH = () => [...document.querySelectorAll(".gitem")].map((el) => ({ gid: el.dataset.gid, ret: el.querySelector("select").value, drv: [...el.querySelectorAll("input:checked")].map((i) => i.value).join("|") }));
$("#gDownload").onclick = () => {
  const csv = "gid,human_return,human_drivers\n" + readH().map((r) => `${r.gid},${r.ret},${r.drv}`).join("\n");
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" })); a.download = "golden_human.csv"; a.click();
};
$("#gSubmit").onclick = () => {
  const H = readH();
  if (H.some((h) => !h.ret)) { $("#gResult").innerHTML = `<p class="bad">Choose "Came back?" for every review first.</p>`; return; }
  const set = (s) => new Set(String(s || "").split("|").filter(Boolean));
  let ok = 0, jac = 0;
  const rows = H.map((h, i) => { const a = GA.find((x) => x.gid === h.gid), hs = set(h.drv), as = set(a.l_drivers);
    const u = new Set([...hs, ...as]).size, j = u ? [...hs].filter((v) => as.has(v)).length / u : 1;
    ok += h.ret === a.l_return; jac += j;
    return `<tr><td>${i + 1}</td><td>${esc(h.ret)}</td><td class="${h.ret === a.l_return ? "ok" : "bad"}">${esc(a.l_return)}</td><td>${[...hs].map(lab).map(esc).join(", ") || "–"}</td><td>${[...as].map(lab).map(esc).join(", ") || "–"}</td><td class="num">${pct(j)}</td></tr>`; });
  $("#gResult").innerHTML = `<h3>You and the AI agreed on "came back?" for ${pct(ok / H.length)} of reviews, and reasons overlapped ${pct(jac / H.length)}</h3>
    <table><thead><tr><th>#</th><th>You</th><th>AI</th><th>Your reasons</th><th>AI reasons</th><th class="num">Overlap</th></tr></thead><tbody>${rows.join("")}</tbody></table>
    <p class="muted small">Download your labels and run eval.py to add these numbers to the evidence log.</p>`;
};

// ---------- step 6: try it ----------
function rulesLabel(t0) {
  const t = " " + t0.toLowerCase() + " ", has = (ws) => ws.some((w) => t.includes(w));
  let ret = "unknown"; for (const k of ["lapsed", "repeat", "first"]) if (has(CB.return_rules[k])) { ret = k; break; }
  return { ret, drivers: Object.entries(CB.rules).filter(([, ws]) => has(ws)).map(([k]) => k) };
}
let PROXY = "";
try { PROXY = (await import("../mvp/config.js")).PROXY_URL || ""; } catch { /* no hosted AI configured */ }
async function geminiLabel(items, key) {
  const viaProxy = !key;
  const res = await fetch(viaProxy ? PROXY.replace(/\/$/, "") + "/v1/generate" : "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent", { method: "POST",
    headers: viaProxy ? { "content-type": "application/json" } : { "content-type": "application/json", "x-goog-api-key": key },
    body: JSON.stringify({ contents: [{ role: "user", parts: [{ text: CB.prompt_head + "ITEMS:\n" + items.map((t, i) => `[${i + 1}] ${t}`).join("\n") }] }],
      generationConfig: { maxOutputTokens: 2048, responseMimeType: "application/json" } }) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error?.message || `HTTP ${res.status}`);
  const txt = (data.candidates?.[0]?.content?.parts || []).filter((x) => x.text && !x.thought).map((x) => x.text).join("");
  return JSON.parse(txt.slice(txt.indexOf("["), txt.lastIndexOf("]") + 1));
}
async function claudeLabel(items, key) {
  const { default: Anthropic } = await import("https://esm.sh/@anthropic-ai/sdk@latest");
  const client = new Anthropic({ apiKey: key, dangerouslyAllowBrowser: true });
  const resp = await client.messages.create({ model: "claude-opus-5-5", max_tokens: 4000, output_config: { effort: "low" },
    messages: [{ role: "user", content: CB.prompt_head + "ITEMS:\n" + items.map((t, i) => `[${i + 1}] ${t}`).join("\n") }] });
  const txt = resp.content.filter((b) => b.type === "text").map((b) => b.text).join("");
  return JSON.parse(txt.slice(txt.indexOf("["), txt.lastIndexOf("]") + 1));
}
const RET = { repeat: "Keeps using it", lapsed: "Stopped", first: "First booking", unknown: "Not stated" };
$("#tryBtn").onclick = async () => {
  const items = $("#tryText").value.split("\n").map((s) => s.trim()).filter(Boolean).slice(0, 20);
  const key = $("#tryKey").value.trim();
  $("#tryOut").innerHTML = `<p class="muted">Labelling…</p>`;
  let ai = null, err = "";
  if (key || PROXY) { try { ai = await (key.startsWith("sk-ant") ? claudeLabel(items, key) : geminiLabel(items, key)); } catch (e) { err = e.message || String(e); } }
  $("#tryOut").innerHTML = (err ? `<p class="bad">AI call failed: ${esc(err)}. Showing the keyword layer.</p>` : "") +
    `<table><thead><tr><th>Review</th><th>Keyword layer</th>${ai ? "<th>AI label</th>" : ""}</tr></thead><tbody>` + items.map((t, i) => {
      const r = rulesLabel(t), a = ai && (ai.find((z) => String(z.id) === String(i + 1)) || ai[i]);
      return `<tr><td>${esc(t)}</td><td><b>${RET[r.ret]}</b><br>${r.drivers.map((d) => `<span class="tag">${esc(lab(d))}</span>`).join("") || '<span class="muted">no reason found</span>'}</td>${ai ? `<td><b>${esc(RET[a?.return] || a?.return)}</b><br>${(a?.drivers || []).map((d) => `<span class="tag">${esc(lab(d))}</span>`).join("") || '<span class="muted">none</span>'}<br><span class="muted small">${esc(a?.evidence || "")}</span></td>` : ""}</tr>`;
    }).join("") + "</tbody></table>";
};

// ---------- survey (primary research, n=12) ----------
try {
  const SV = await fetch("survey.json").then((r) => (r.ok ? r.json() : null));
  if (SV) {
    $("#survey").hidden = false;
    const yes = SV.rebook?.Yes || 0;
    $("#svTitle").textContent = `Every surveyed customer was satisfied, yet only ${yes} of ${SV.n} booked again, and every non-returner later used a local provider`;
    $("#svSub").textContent = `A ${SV.n}-person survey of Urban Company customers (${SV.fielded[0]} to ${SV.fielded[1]}) tested what the reviews suggested. Totals only; no personal details were collected.`;
    $("#svStats").innerHTML = [
      [`${SV.satisfied}/${SV.n}`, "were satisfied with UC", ""],
      [`${yes}/${SV.n}`, "booked again within 90 days", ""],
      [`${SV.no_used_local}/${SV.no_n}`, "who didn't return later used a local provider", "hot"],
    ].map(([b, s, c]) => `<div class="${c}"><b>${esc(b)}</b><span>${esc(s)}</span></div>`).join("");
    const nx = SV.next_need_by_group, row = (label, g, k, cls) => {
      const n = nx[g]?.[k] || 0, tot = g === "Did not" ? SV.no_n : SV.yes_n;
      return `<div class="nb"><span class="l">${esc(label)}</span><span class="t"><i class="${cls}" style="width:${(n / tot) * 100}%"></i></span><span class="n">${n} of ${tot}</span></div>`;
    };
    $("#svNs").textContent = `${SV.no_n} did not return · ${SV.yes_n} did`;
    $("#svBars").innerHTML = row("Did not return: call a local person", "Did not", "Contact a local professional", "lap") +
      row("Did not return: open UC", "Did not", "Open Urban Company", "rep") + row("Booked again: open UC", "Booked again", "Open Urban Company", "rep");
    $("#svNote").textContent = `${SV.no_said_no_need} of ${SV.no_n} non-returners said they had "no further need", yet all ${SV.no_used_local} used someone local afterwards. The need came up; it went elsewhere.`;
    const V = { Supported: "s", Partly: "p", Challenged: "c", "Not tested": "n" };
    $("#svHyp").innerHTML = (SV.hypotheses || []).map((h) => `<div class="hy"><div><b>${esc(h.short)}</b><span class="m">${esc(h.note)}</span></div><span class="vp ${V[h.verdict] || "n"}">${esc(h.verdict)}</span></div>`).join("");
    $("#svLimits").textContent = `Small, convenience sample (mostly aged 25–30, referred by friends): read as direction, not size. The form had no skip logic, so ${SV.form_issue_rows} answers to "why did you book again?" from people who did not were ignored. Interviews still need to explain the why.`;
  }
} catch (err) { console.warn("survey not loaded", err); }
}
