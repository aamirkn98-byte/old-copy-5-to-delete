import { CITIES, ZONES, TASKS, PROBLEMS, AFTER_JOB } from "./kb.js";
import { PROXY_URL } from "./config.js";
const aiKey = () => S.get("key", "") || (PROXY_URL ? "proxy" : ""); // own key first, else hosted proxy

// ================= storage + helpers =================
const S = {
  get(k, d) { try { return JSON.parse(localStorage.getItem("gs_" + k)) ?? d; } catch { return d; } },
  set(k, v) { localStorage.setItem("gs_" + k, JSON.stringify(v)); },
};
const log = (event, data = {}) => { const l = S.get("log", []); l.push({ t: new Date().toISOString(), event, ...data }); S.set("log", l); };
const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const addMonths = (d, n) => { const x = new Date(d); x.setMonth(x.getMonth() + n); return x; };
const iso = (d) => { const x = new Date(d); return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`; };
const parseISO = (s) => { const [y, m, d] = String(s).split("-").map(Number); return new Date(y, m - 1, d); };
const fmt = (d) => { const x = typeof d === "string" ? parseISO(d) : new Date(d); return `${x.getDate()} ${MONTHS[x.getMonth()]}${x.getFullYear() !== new Date().getFullYear() ? " " + x.getFullYear() : ""}`; };
const view = $("#view");

// Line icons, 24px grid, drawn for this app.
const I = {
  home: '<path d="M3 11l9-7 9 7M5 10v10h14V10M10 20v-5h4v5"/>',
  flat: '<path d="M5 21V4h10v17M15 9h4v12M3 21h18M8 8h1M11 8h1M8 12h1M11 12h1M8 16h1M11 16h1"/>',
  house: '<path d="M3 12l9-8 9 8M5 11v9h14v-9M9 20v-6h6v6"/>',
  bed: '<path d="M3 18V7M3 13h18v5M21 18v-5M7 13v-3h5v3"/>',
  snow: '<path d="M12 2v20M3.5 7l17 10M20.5 7l-17 10M9 3.5l3 2 3-2M9 20.5l3-2 3 2"/>',
  flame: '<path d="M12 3c1 3.5 6 5.5 6 11a6 6 0 0 1-12 0c0-3 2-4.5 2.5-7 1.5 1.2 2.3 2.8 2.3 4.5C12.5 10 12.8 7 12 3z"/>',
  bolt: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
  tap: '<path d="M4 8h9a3 3 0 0 1 3 3v2M4 5v6M8 8V5h5M16 17c0 1.5-1 2.5-1 3.5a1 1 0 0 0 2 0c0-1-1-2-1-3.5z"/>',
  drop: '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
  wall: '<path d="M3 5h18v14H3zM3 9.7h18M3 14.3h18M9 5v4.7M15 9.7v4.6M9 14.3V19"/>',
  wrench: '<path d="M14.5 6.5a4 4 0 0 0-5.3 5.3L3.5 17.5l3 3 5.7-5.7a4 4 0 0 0 5.3-5.3l-2.4 2.4-2.6-.4-.4-2.6z"/>',
  bug: '<path d="M9 7a3 3 0 0 1 6 0M7 10h10v4a5 5 0 0 1-10 0zM12 10v9M3 12h4M17 12h4M4 7l3 2M20 7l-3 2M4 18l3-2M20 18l-3-2"/>',
  sparkle: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
  door: '<path d="M6 21V3h12v18M4 21h16M14.5 12h.01"/>',
  hammer: '<path d="M13 4l7 7-2.5 2.5-7-7zM10.5 6.5l-7.5 7.5 3 3 7.5-7.5"/>',
  roller: '<path d="M4 4h13v5H4zM17 6.5h3v5h-8v3M11 14.5h2V21h-2z"/>',
  scissors: '<circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M8 7.5l12 9M8 16.5l12-9"/>',
  sofa: '<path d="M5 11V8a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v3M3 11h18v6H3zM5 17v3M19 17v3"/>',
  chimney: '<path d="M8 3h8v6l5 5H3l5-5zM10 14v3M14 14v3"/>',
  washer: '<path d="M5 3h14v18H5zM5 7h14"/><circle cx="12" cy="14" r="4"/>',
  tank: '<path d="M5 6c0-1.7 3.1-3 7-3s7 1.3 7 3v12c0 1.7-3.1 3-7 3s-7-1.3-7-3zM5 6c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
  paw: '<circle cx="7" cy="10" r="1.8"/><circle cx="10.5" cy="6" r="1.8"/><circle cx="14.5" cy="6" r="1.8"/><circle cx="17.5" cy="10" r="1.8"/><path d="M12 12c-3 0-5 3-5 5 0 1.5 1.5 2 2.5 1.6 1-.4 1.6-.6 2.5-.6s1.5.2 2.5.6c1 .4 2.5-.1 2.5-1.6 0-2-2-5-5-5z"/>',
  alert: '<path d="M12 3L2 20h20zM12 10v4M12 17h.01"/>',
  calendar: '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/>',
  check: '<path d="M4.5 12.5l5 5L19.5 7"/>',
  checkbox: '<path d="M4 4h16v16H4zM8 12l3 3 5-6"/>',
  eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
  repeat: '<path d="M17 3l3 3-3 3M4 11V9a3 3 0 0 1 3-3h13M7 21l-3-3 3-3M20 13v2a3 3 0 0 1-3 3H4"/>',
  person: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/>',
  chat: '<path d="M4 5h16v11H9l-5 4z"/>',
  bell: '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4zM10 21h4"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  back: '<path d="M15 5l-7 7 7 7"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  help: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .8-1 1.7M12 17h.01"/>',
  smile: '<circle cx="12" cy="12" r="9"/><path d="M8 14c1.5 2 6.5 2 8 0M9 9.5h.01M15 9.5h.01"/>',
  frown: '<circle cx="12" cy="12" r="9"/><path d="M8 16c1.5-2 6.5-2 8 0M9 9.5h.01M15 9.5h.01"/>',
  pencil: '<path d="M4 20l4-1 11-11-3-3L5 16zM14 6l3 3"/>',
};
const svg = (k) => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${I[k] || I.home}</svg>`;
const ICONS = { "AC service & repair": "snow", "Painting & waterproofing": "roller", "Electrician": "bolt", "Plumber": "tap", "Pest control": "bug",
  "Cleaning": "sparkle", "Water purifier service": "drop", "Appliance repair / cleaning": "chimney", "Appliance repair": "wrench", "Carpenter": "hammer", "Salon / grooming": "scissors" };
const icon = (cat) => svg(ICONS[cat] || "home");

// ================= planner =================
function seasonMonths(zone, trigger) {
  const z = ZONES[zone];
  const before = (ms) => ms.length ? [((ms[0] + 10) % 12) + 1, ((ms[0] + 9) % 12) + 1] : [];
  switch (trigger) {
    case "pre_summer": return before(z.summer);
    case "pre_monsoon": return before(z.monsoon);
    case "post_monsoon": return z.monsoon.length ? [(z.monsoon[z.monsoon.length - 1] % 12) + 1] : [];
    case "monsoon": return z.monsoon;
    case "pre_cold": return before(z.cold);
    case "festive": return [9, 10];
    default: return [];
  }
}

export function planNext90(profile = S.get("profile", null), today = new Date()) {
  if (!profile) return { error: "No home profile yet." };
  const zone = CITIES[profile.city] || "deccan";
  const hist = S.get("history", []);
  const dismissed = S.get("dismissed", {});
  const end = addDays(today, 90);
  const due = [], later = [];
  for (const t of TASKS) {
    if (t.needs && !profile[t.needs]) continue;
    if (t.id === "tank_clean" && profile.home_type !== "independent" && !profile.own_tank) continue;
    if (dismissed[t.id] && new Date(dismissed[t.id]) > today) continue;
    const last = hist.filter((h) => h.task === t.id || (h.category === t.category && t.trigger === "interval"))
      .map((h) => parseISO(h.date)).sort((a, b) => b - a)[0];
    let reason = "", when = null;
    const seasonal = [0, 1, 2, 3].map((i) => addMonths(today, i).getMonth() + 1).filter((m) => seasonMonths(zone, t.trigger).includes(m));
    if (t.interval && last) {
      const next = addMonths(last, t.interval);
      if (next <= end) { when = next < today ? today : next; reason = `Last done ${fmt(last)} · usually every ${t.interval} mo`; }
    }
    if (!when && seasonal.length) {
      const m = seasonal[0];
      let d = new Date(today.getFullYear(), m - 1, 1);
      if (d < new Date(today.getFullYear(), today.getMonth(), 1)) d = new Date(today.getFullYear() + 1, m - 1, 1);
      if (!(last && (today - last) / 864e5 < 120)) { when = d < today ? today : d; reason = `Seasonal · ${MONTHS[m - 1]} in ${profile.city}`; }
    }
    if (!when && t.interval && !last && t.trigger === "interval") { when = today; reason = `No record · usually every ${t.interval} mo`; }
    const item = { id: t.id, title: t.title, category: t.category, why: t.why, diy: t.diy, pro_if: t.pro_if, reason, when: when ? iso(when) : null };
    if (when) { const days = (when - today) / 864e5; item.urgency = days <= 14 ? "now" : days <= 45 ? "soon" : "later"; due.push(item); }
    else later.push(item);
  }
  due.sort((a, b) => parseISO(a.when) - parseISO(b.when));
  return { city: profile.city, zone: ZONES[zone].name, from: iso(today), to: iso(end), due, later };
}

function downloadICS(items) {
  const stamp = new Date().toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
  const ev = items.filter((i) => i.when).map((i) => {
    const d = i.when.replace(/-/g, "");
    const desc = `${i.why || ""}\\nTry first: ${(i.diy || []).join(" ")}\\nCall a pro if: ${(i.pro_if || []).join("; ")}`.replace(/,/g, "\\,");
    return ["BEGIN:VEVENT", `UID:${i.id}-${d}@gharsaathi`, `DTSTAMP:${stamp}`, `DTSTART;VALUE=DATE:${d}`, `SUMMARY:Ghar Saathi: ${i.title}`,
      `DESCRIPTION:${desc}`, "BEGIN:VALARM", "TRIGGER:-PT9H", "ACTION:DISPLAY", `DESCRIPTION:${i.title}`, "END:VALARM", "END:VEVENT"].join("\r\n");
  });
  const ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Ghar Saathi//EN", ...ev, "END:VCALENDAR"].join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar" })); a.download = "ghar-saathi-reminders.ics"; a.click();
}

// ================= job card =================
export function logCompletedJob({ category, date, notes = "", warranty_days = 0 }) {
  const meta = AFTER_JOB[category];
  if (!meta) return { error: `Unknown category. Use one of: ${Object.keys(AFTER_JOB).join(", ")}` };
  const d = date ? parseISO(date) : new Date();
  const job = { category, date: iso(d), notes: String(notes).slice(0, 200), warranty_days: Number(warranty_days) || 0, source: "job" };
  const related = TASKS.find((t) => t.category === category); if (related) job.task = related.id;
  const h = S.get("history", []); h.push(job); S.set("history", h);
  log("job_logged", { category });
  return { category, done_on: job.date, watch_for: meta.watch, watch_until: iso(addDays(d, meta.days)),
    warranty_ends: job.warranty_days ? iso(addDays(d, job.warranty_days)) : null,
    next_due: meta.next_months ? iso(addMonths(d, meta.next_months)) : null };
}

// ================= triage guide =================
export function lookupProblem(query) {
  const q = " " + query.toLowerCase() + " ";
  const hit = (k) => new RegExp("(^|[^a-z])" + k.trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + (k.endsWith(" ") ? "([^a-z]|$)" : ""), "i").test(q);
  return PROBLEMS.map((p) => ({ p, s: p.kw.reduce((a, k) => a + (hit(k) ? k.length : 0), 0) * (p.id === "carpentry" ? 0.5 : 1) * (p.safety ? 3 : 1) }))
    .filter((x) => x.s > 0).sort((a, b) => b.s - a.s).slice(0, 2).map((x) => x.p);
}
const AREAS = [
  { v: "gas", icon: svg("flame"), label: "Gas smell", sub: "Urgent", urgent: true, ids: ["gas_smell"] },
  { v: "electric", icon: svg("bolt"), label: "Electrical", sub: "Spark, MCB, fan", ids: ["spark", "mcb_trip", "no_power", "fan"] },
  { v: "ac", icon: svg("snow"), label: "AC", sub: "Cooling, dripping", ids: ["ac_cooling", "ac_leak"] },
  { v: "water", icon: svg("tap"), label: "Water & taps", sub: "Leak, blockage", ids: ["tap_leak", "drain", "flush", "low_pressure"] },
  { v: "walls", icon: svg("wall"), label: "Walls & damp", sub: "Seepage, mould", ids: ["seepage", "mould"] },
  { v: "appliance", icon: svg("wrench"), label: "Appliance", sub: "Geyser, fridge, RO", ids: ["geyser", "ro", "fridge", "washing", "chimney"] },
  { v: "pests", icon: svg("bug"), label: "Pests", sub: "Cockroach, termite", ids: ["cockroach", "termite", "bedbug", "mosquito"] },
  { v: "clean", icon: svg("sparkle"), label: "Cleaning", sub: "Deep clean, sofa", ids: ["deep_clean", "sofa"] },
  { v: "furniture", icon: svg("door"), label: "Doors & furniture", sub: "Hinge, drawer", ids: ["carpentry"] },
];
const P = Object.fromEntries(PROBLEMS.map((p) => [p.id, p]));

// ================= generic step UI =================
const progress = (i, n) => `<div class="progress" aria-label="Step ${i} of ${n}"><div class="segs">${Array.from({ length: n }, (_, k) => `<i class="${k < i ? "on" : ""}"></i>`).join("")}</div><span class="ptxt">Step ${i} of ${n}</span></div>`;
function tiles(options, { multi = false, selected = [], cols = "" } = {}) {
  return `<div class="tiles ${cols}" role="${multi ? "group" : "radiogroup"}">${options.map((o) => {
    const on = selected.includes(o.v);
    return `<button type="button" class="tile${o.urgent ? " urgent" : ""}${on ? " on" : ""}" data-v="${esc(o.v)}" aria-pressed="${on}">
      ${o.icon ? `<span class="ti">${o.icon}</span>` : ""}<span class="tlab">${esc(o.label)}</span>${o.sub ? `<span class="ts">${esc(o.sub)}</span>` : ""}
      ${multi ? `<span class="tick">✓</span>` : ""}</button>`;
  }).join("")}</div>`;
}
function screen({ step, total, q, hint = "", body, next = false, nextLabel = "Next", skip = false }) {
  view.innerHTML = `<section class="step-card">
    ${total ? progress(step, total) : ""}
    <h2 class="q">${q}</h2>${hint ? `<p class="hint">${hint}</p>` : ""}
    <div class="sbody">${body}</div>
    <div class="nav"><button class="ghost" data-nav="back">${svg("back")}Back</button>
      <div class="row">${skip ? `<button class="link" data-nav="skip">Skip</button>` : ""}${next ? `<button class="primary" data-nav="next">${nextLabel}${svg("arrow")}</button>` : ""}</div>
    </div></section>`;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ================= flows =================
let flow = null; // { name, i, data, steps }

function startFlow(name, preset = {}) {
  flow = { name, i: 0, data: { ...preset }, steps: FLOWS[name]() };
  if (name === "plan") {
    const p = S.get("profile", null);
    if (p) Object.assign(flow.data, { city: p.city, home_type: p.home_type, has: ["ac", "geyser", "ro", "chimney", "washing_machine", "sofa", "own_tank", "pets"].filter((k) => p[k]) });
  }
  log("flow_start", { name });
  showStep();
}
function showStep() {
  const st = flow.steps[flow.i];
  if (st.skipIf?.(flow.data)) { flow.i++; return flow.i < flow.steps.length ? showStep() : FLOWS_DONE[flow.name](flow.data); }
  st.render(flow.data, flow.i + 1, flow.steps.length);
  if (st.multi && !flow.data[st.key]) flow.data[st.key] = [...view.querySelectorAll(".tile.on")].map((x) => x.dataset.v);
  view.querySelectorAll(".tiles .tile").forEach((b) => b.onclick = () => {
    if (st.multi) {
      b.classList.toggle("on"); b.setAttribute("aria-pressed", b.classList.contains("on"));
      flow.data[st.key] = [...view.querySelectorAll(".tile.on")].map((x) => x.dataset.v);
    } else {
      flow.data[st.key] = b.dataset.v;
      view.querySelectorAll(".tile").forEach((x) => x.classList.toggle("on", x === b));
      setTimeout(advance, 180); // one tap moves on
    }
  });
  view.querySelectorAll(".describe").forEach((b) => b.onclick = () => openChat());
}
function advance() {
  if (!flow) return;
  if (flow.i < flow.steps.length - 1) { flow.i++; showStep(); } else FLOWS_DONE[flow.name](flow.data);
}
view.addEventListener("click", (e) => {
  const n = e.target.closest("[data-nav]"); if (!n) return;
  const a = n.dataset.nav;
  if (a === "back") {
    if (flow && flow.i > 0) { flow.i--; while (flow.i > 0 && flow.steps[flow.i].skipIf?.(flow.data)) flow.i--; showStep(); } else home();
  }
  if (a === "next" || a === "skip") advance();
  if (a === "home") home();
});

const FLOWS = {
  plan: () => [
    { key: "city", render: (d, i, n) => screen({ step: i, total: n, q: "Which city?", hint: "Seasons change what your home needs.",
        body: tiles(Object.keys(CITIES).map((c) => ({ v: c, label: c })), { selected: [d.city], cols: "compact" }) }) },
    { key: "home_type", render: (d, i, n) => screen({ step: i, total: n, q: "Your home is a…",
        body: tiles([{ v: "apartment", icon: svg("flat"), label: "Flat" }, { v: "independent", icon: svg("house"), label: "House" }, { v: "rented_room", icon: svg("bed"), label: "Room / PG" }], { selected: [d.home_type] }) }) },
    { key: "has", multi: true, render: (d, i, n) => screen({ step: i, total: n, q: "What's in your home?", hint: "Tap all that apply.", next: true,
        body: tiles([["ac", "snow", "AC"], ["geyser", "flame", "Geyser"], ["ro", "drop", "Water purifier"], ["chimney", "chimney", "Chimney"],
          ["washing_machine", "washer", "Washing machine"], ["sofa", "sofa", "Sofa / carpet"], ["own_tank", "tank", "Own water tank"], ["pets", "paw", "Pets"]]
          .map(([v, ic, l]) => ({ v, icon: svg(ic), label: l })), { multi: true, selected: d.has || [] }) }) },
    { key: "recent", multi: true, render: (d, i, n) => screen({ step: i, total: n, q: "Done any of these recently?", hint: "In the last 3 months. So we don't remind you too early.", next: true, nextLabel: "Show my plan", skip: true,
        body: tiles(TASKS.filter((t) => t.interval && (!t.needs || (d.has || []).includes(t.needs)) && (t.id !== "tank_clean" || (d.has || []).includes("own_tank")))
          .map((t) => ({ v: t.id, icon: icon(t.category), label: t.title })), { multi: true, selected: d.recent || [], cols: "compact" }) }) },
  ],
  job: () => [
    { key: "category", skipIf: (d) => !!d.category && d._presetCat, render: (d, i, n) => screen({ step: i, total: n, q: "What was done?",
        body: tiles(Object.keys(AFTER_JOB).map((c) => ({ v: c, icon: icon(c), label: c.replace(" / grooming", "").replace(" & repair", "") })), { selected: [d.category] }) }) },
    { key: "when", render: (d, i, n) => screen({ step: i, total: n, q: "When was it done?",
        body: tiles([{ v: "0", icon: svg("calendar"), label: "Today" }, { v: "1", icon: svg("calendar"), label: "Yesterday" }, { v: "4", icon: svg("calendar"), label: "This week" }, { v: "14", icon: svg("clock"), label: "1–2 weeks ago" }], { selected: [d.when] }) }) },
    { key: "warranty", render: (d, i, n) => screen({ step: i, total: n, q: "Re-do / warranty period?", hint: "Not sure? Check the job details in the app you booked from.",
        body: tiles([{ v: "7", label: "7 days" }, { v: "15", label: "15 days" }, { v: "30", label: "30 days" }, { v: "90", label: "90 days" }, { v: "0", label: "Don't know" }], { selected: [d.warranty], cols: "cols-5" }) }) },
  ],
  fix: () => [
    { key: "area", render: (d, i, n) => screen({ step: i, total: n, q: "Where's the problem?",
        body: tiles(AREAS, { selected: [d.area] }) + `<button class="link describe">Not listed? Describe it in your own words</button>` }) },
    { key: "problem", skipIf: (d) => AREAS.find((x) => x.v === d.area)?.ids.length === 1,
      render: (d, i, n) => { const a = AREAS.find((x) => x.v === d.area);
        screen({ step: i, total: n, q: "What's happening?", body: tiles(a.ids.map((id) => ({ v: id, label: P[id].title })), { selected: [d.problem] }) +
          `<button class="link describe">Something else? Describe it</button>` }); } },
  ],
};

const FLOWS_DONE = {
  plan(d) {
    const has = d.has || [];
    const profile = { city: d.city, home_type: d.home_type, saved_at: new Date().toISOString() };
    ["ac", "geyser", "ro", "chimney", "washing_machine", "sofa", "own_tank", "pets"].forEach((k) => (profile[k] = has.includes(k)));
    S.set("profile", profile);
    const hist = S.get("history", []).filter((h) => h.source !== "profile");
    (d.recent || []).forEach((id) => { const t = TASKS.find((x) => x.id === id); hist.push({ task: id, category: t.category, date: iso(addMonths(new Date(), -1)), source: "profile" }); });
    S.set("history", hist);
    log("profile_saved", { city: profile.city }); log("tool_chosen", { mode: "guided", tool: "plan_next_90_days" });
    flow = null; showPlan();
  },
  job(d) {
    const c = logCompletedJob({ category: d.category, date: iso(addDays(new Date(), -Number(d.when || 0))), warranty_days: d.warranty });
    log("tool_chosen", { mode: "guided", tool: "log_completed_job" });
    flow = null; showJobCard(c);
  },
  fix(d) {
    const a = AREAS.find((x) => x.v === d.area);
    const id = a.ids.length === 1 ? a.ids[0] : d.problem;
    log("tool_chosen", { mode: "guided", tool: "lookup_problem_guide", id });
    flow = null; showFix(P[id]);
  },
};

// ================= result screens =================
const dateCell = (iso8) => { const d = parseISO(iso8); return `<div class="date"><b>${d.getDate()}</b><span>${MONTHS[d.getMonth()]}</span></div>`; };
const STATUS = { now: ["b-now", "Due now"], soon: ["b-soon", "Coming up"], later: ["b-later", "Later"] };
function showPlan() {
  const plan = planNext90();
  if (plan.error) return startFlow("plan");
  const n = (u) => plan.due.filter((x) => x.urgency === u).length;
  const home = { apartment: "flat", independent: "house", rented_room: "room" }[S.get("profile", {}).home_type] || "home";
  view.innerHTML = `<section class="step-card result">
    <div class="done-head"><span class="big">${svg("calendar")}</span><div><h2 class="q">${plan.due.length ? `${plan.due.length} thing${plan.due.length === 1 ? "" : "s"} for your home` : "Nothing due"}</h2>
      <p class="hint">Next 90 days. Tap a row to see what to do.</p></div></div>
    <p class="chips-row"><span class="badge b-now">${n("now")} due now</span><span class="badge b-soon">${n("soon")} coming up</span><span class="badge b-later">${n("later")} later</span></p>
    <div class="record"><div class="rhead"><span>Service record · ${esc(plan.city)} ${home}</span><span>${fmt(plan.from)} to ${fmt(plan.to)}</span></div>
    ${plan.due.map((it, k) => `
      <details class="item"${k === 0 ? " open" : ""} data-id="${it.id}">
        <summary>${dateCell(it.when)}<span class="it"><b>${esc(it.title)}</b><small>${esc(it.reason)}</small></span><span class="badge ${STATUS[it.urgency][0]}">${STATUS[it.urgency][1]}</span></summary>
        <div class="steps3">
          <div class="s"><span class="sn">1</span><div><b>Try yourself first</b><ul>${it.diy.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div></div>
          <div class="s"><span class="sn">2</span><div><b>Call a professional if</b><ul>${it.pro_if.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div></div>
          <div class="s"><span class="sn">3</span><div><b>Look for</b><p><span class="badge b-cat">${esc(it.category)}</span></p></div></div>
        </div>
        <div class="actions"><button class="primary sm" data-act="ics">${svg("bell")}Remind me</button><button class="ghost sm" data-act="done">${svg("check")}Already done</button><button class="ghost sm" data-act="notneeded">Not for my home</button></div>
      </details>`).join("") || `<div class="empty">Your home is in good shape for the next 90 days.</div>`}</div>
    <div class="nav"><button class="ghost" data-nav="home">${svg("back")}Home</button><div class="row"><button class="ghost" id="editHome">${svg("pencil")}Edit home</button>${plan.due.length ? `<button class="primary" id="icsAll">${svg("bell")}Remind me of all</button>` : ""}</div></div>
  </section>`;
  window.scrollTo({ top: 0, behavior: "smooth" });
  $("#editHome").onclick = () => startFlow("plan");
  const all = $("#icsAll"); if (all) all.onclick = () => { downloadICS(plan.due); log("reminder_set", { id: "all" }); toast("Reminders downloaded. Open the file to add them to your calendar."); };
  view.querySelectorAll(".item [data-act]").forEach((b) => b.onclick = () => {
    const id = b.closest(".item").dataset.id, it = plan.due.find((x) => x.id === id);
    if (b.dataset.act === "ics") { downloadICS([it]); log("reminder_set", { id }); toast("Reminder downloaded."); }
    if (b.dataset.act === "done") { const h = S.get("history", []); h.push({ task: id, category: it.category, date: iso(new Date()), source: "plan" }); S.set("history", h); log("marked_done", { id }); toast("Marked as done."); showPlan(); }
    if (b.dataset.act === "notneeded") { const d = S.get("dismissed", {}); d[id] = addMonths(new Date(), 6).toISOString(); S.set("dismissed", d); log("not_needed", { id }); toast("Hidden for 6 months."); showPlan(); }
  });
  log("plan_viewed", { due: plan.due.map((x) => x.id) });
}

function showJobCard(c) {
  const rows = [["check", "Done on", fmt(c.done_on)], ["eye", "Watch closely until", fmt(c.watch_until)], ["shield", "Report problems by", c.warranty_ends ? fmt(c.warranty_ends) : "See job details"], ["repeat", "Due again", c.next_due ? fmt(c.next_due) : "Only if needed"]];
  view.innerHTML = `<section class="step-card result">
    <div class="done-head"><span class="big">${icon(c.category)}</span><div><h2 class="q">Job card saved</h2><p class="hint">Like the sticker on your purifier, kept for you.</p></div></div>
    <div class="sticker-card"><div class="sh">${esc(c.category)}<span>Ghar Saathi</span></div>
      <dl>${rows.map(([ic, l, v]) => `<dt>${svg(ic)}${l}</dt><dd>${esc(v)}</dd>`).join("")}</dl></div>
    <div class="callout"><b>${svg("eye")}Watch for</b><ul>${c.watch_for.map((w) => `<li>${esc(w)}</li>`).join("")}</ul></div>
    <div class="nav"><button class="ghost" data-nav="home">${svg("back")}Home</button><button class="primary" id="jobIcs">${svg("bell")}Remind me</button></div>
  </section>`;
  window.scrollTo({ top: 0, behavior: "smooth" });
  $("#jobIcs").onclick = () => {
    const items = [];
    if (c.warranty_ends) items.push({ id: "warranty", title: `Last days to report a problem: ${c.category}`, when: iso(addDays(parseISO(c.warranty_ends), -3)), why: "Re-do window closes in 3 days.", diy: c.watch_for, pro_if: [] });
    if (c.next_due) items.push({ id: "next", title: `${c.category} due again`, when: c.next_due, why: "Based on your last job.", diy: [], pro_if: [] });
    if (!items.length) return toast("Nothing to remind yet.");
    downloadICS(items); log("reminder_set", { id: "job" }); toast("Reminders downloaded.");
  };
}

function showFix(p, step = "try") {
  const head = (sub, ic) => `<div class="done-head"><span class="big">${svg(ic)}</span><div><h2 class="q">${esc(p.title)}</h2><p class="hint">${sub}</p></div></div>`;
  const list = (arr) => `<div class="checklist">${arr.map((x, i) => `<label class="chk"><input type="checkbox"><span class="cn">${i + 1}</span><span>${esc(x)}</span></label>`).join("")}</div>`;
  if (p.safety) {
    view.innerHTML = `<section class="step-card result danger">${head("Safety first. Do these now, in order.", "alert")}${list(p.now)}
      ${p.category ? `<div class="who"><span class="big">${icon(p.category)}</span><div><p class="hint">Then call</p><h3>${esc(p.category)}</h3><p class="note">${esc(p.pro_if[0] || "")}</p></div></div>` : `<div class="callout"><p>${esc(p.not_needed)}</p></div>`}
      <div class="nav"><button class="ghost" data-nav="home">${svg("back")}Home</button></div></section>`;
  } else if (step === "try") {
    view.innerHTML = `<section class="step-card result">${progress(1, 2)}${head("Try these first. Tick them off as you go.", "checkbox")}${list(p.now)}
      <h3 class="ask">Did that fix it?</h3>
      <div class="tiles yesno"><button class="tile" id="fixedYes"><span class="ti">${svg("smile")}</span><span class="tlab">Yes, it's fixed</span></button>
      <button class="tile" id="fixedNo"><span class="ti">${svg("frown")}</span><span class="tlab">No, still a problem</span></button></div>
      <div class="nav"><button class="ghost" data-nav="home">${svg("back")}Home</button></div></section>`;
    $("#fixedYes").onclick = () => { log("resolved_diy", { id: p.id }); showFix(p, "fixed"); };
    $("#fixedNo").onclick = () => { log("needs_pro", { id: p.id }); showFix(p, "pro"); };
  } else if (step === "fixed") {
    view.innerHTML = `<section class="step-card result success"><div class="done-head"><span class="big">${svg("check")}</span><div><h2 class="q">No booking needed</h2><p class="hint">Good work. Keep an eye on it.</p></div></div>
      <div class="callout"><b>${svg("eye")}Come back if</b><ul>${p.pro_if.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div>
      <div class="nav"><button class="ghost" data-nav="home">${svg("back")}Home</button></div></section>`;
  } else {
    view.innerHTML = `<section class="step-card result">${progress(2, 2)}${head("Here's who can help.", "person")}
      ${p.not_needed ? `<div class="callout warn"><b>${svg("alert")}First check</b><p>${esc(p.not_needed)}</p></div>` : ""}
      <div class="who"><span class="big">${icon(p.category)}</span><div><p class="hint">Look for</p><h3>${esc(p.category)}</h3></div></div>
      <div class="callout"><b>${svg("chat")}Tell them</b><ul>${p.pro_if.map((x) => `<li>${esc(x)}</li>`).join("")}<li>What you already tried</li></ul></div>
      ${p.ask ? `<div class="callout"><b>${svg("shield")}Before you agree to extra work</b><p>${p.ask.map(esc).join(" ")}</p></div>` : ""}
      <div class="nav"><button class="ghost" data-nav="home">${svg("back")}Home</button><button class="primary" id="afterJob">After the visit: job card${svg("arrow")}</button></div></section>`;
    $("#afterJob").onclick = () => startFlow("job", AFTER_JOB[p.category] ? { category: p.category, _presetCat: true } : {});
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
}

let toastT;
function toast(msg) {
  let t = $("#toast"); if (!t) { t = document.createElement("div"); t.id = "toast"; t.className = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
  t.textContent = msg; t.classList.add("show"); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove("show"), 2600);
}

// ================= home =================
function home() {
  flow = null;
  const plan = S.get("profile", null) ? planNext90() : null;
  const has = plan && !plan.error;
  const dueNow = has ? plan.due.filter((x) => x.urgency === "now").length : 0;
  view.innerHTML = `<section class="hero"><h2>What do you need <mark>today?</mark></h2><p class="lead">Pick one. A few taps, then clear next steps.</p></section>
    <div class="actions-grid">
      <button class="action urgent" data-go="fix"><span class="sticker">${svg("alert")}</span><span><b>Something's wrong</b><small>Leak, spark, pests, AC not cooling</small></span><span class="go">${svg("arrow")}</span></button>
      <button class="action" data-go="plan"><span class="sticker">${svg("calendar")}</span><span><b>Plan my home</b><small>${has ? `${plan.due.length} thing${plan.due.length === 1 ? "" : "s"} in the next 90 days${dueNow ? `, ${dueNow} due now` : ""}` : "What's due in the next 90 days"}</small></span><span class="go">${svg("arrow")}</span></button>
      <button class="action" data-go="job"><span class="sticker">${svg("checkbox")}</span><span><b>I just got a job done</b><small>What to watch for, and until when</small></span><span class="go">${svg("arrow")}</span></button>
    </div>
    <div class="how"><div><b>Pick what you need</b>Three choices above.</div><div><b>Answer 2 to 4 taps</b>No typing needed.</div><div><b>Get next steps</b>Try first, then who to call.</div></div>
    <p class="trust">No sign-up. Your answers stay on this device. It never books or calls anyone.</p>`;
  view.querySelectorAll("[data-go]").forEach((b) => b.onclick = () => {
    const g = b.dataset.go;
    if (g === "plan" && S.get("profile", null)) showPlan(); else startFlow(g);
  });
  window.scrollTo({ top: 0 });
}
$("#homeLink").onclick = (e) => { e.preventDefault(); home(); };

// ================= free-text chat (AI agent or rules) =================
function openChat() {
  flow = null;
  view.innerHTML = `<section class="step-card">
    <h2 class="q">Describe the problem</h2><p class="hint">English or Hinglish. What do you see, hear or smell?</p>
    <div class="chat" id="chat"></div>
    <form class="askrow" id="askForm"><input id="askInput" placeholder="e.g. AC se pani tapak raha hai" autocomplete="off" required>
      <button class="primary send" aria-label="Send">${svg("arrow")}</button></form>
    <p class="note" id="modeLine"></p>
    <div class="nav"><button class="ghost" data-nav="home">${svg("back")}Home</button></div></section>`;
  modeLine();
  $("#askInput").focus();
  $("#askForm").onsubmit = async (e) => {
    e.preventDefault();
    const text = $("#askInput").value.trim(); if (!text) return;
    $("#askInput").value = "";
    addMsg("user", esc(text), { noFb: true });
    log("ask", { len: text.length });
    // Safety guardrail: gas, sparks, shocks and burning smells never go to the AI.
    // They get the fixed safety steps from the guide, word for word.
    const urgent = lookupProblem(text).find((h) => h.safety);
    if (urgent) {
      log("tool_chosen", { mode: "safety_rule", tool: "lookup_problem_guide", id: urgent.id });
      const m = addMsg("bot", `<b>Safety first: ${esc(urgent.title)}</b><ol>${urgent.now.map((x) => `<li>${esc(x)}</li>`).join("")}</ol>${urgent.category ? `<p>Then get a qualified <b>${esc(urgent.category)}</b> before using it again.</p>` : `<p>${esc(urgent.not_needed)}</p>`}<button class="primary sm go-guide" style="margin-top:8px">Open the safety checklist${svg("arrow")}</button>`,
        { tools: ["safety rule (fixed steps, no AI)"], safety: true });
      m.querySelector(".go-guide").onclick = () => showFix(urgent);
      return;
    }
    const key = aiKey();
    if (!key) return answerRules(text);
    const typing = addMsg("bot", `<span class="typing"><i></i><i></i><i></i></span>`, { noFb: true });
    try { await (key.startsWith("sk-ant") ? answerClaude(text, key) : answerGemini(text, key)); }
    catch (err) { addMsg("bot", `AI unavailable (${esc(err.message || err)}). Using the built-in guide.`, { noFb: true }); agentHistory = []; gemHistory = []; answerRules(text); }
    finally { typing.remove(); }
  };
}
function addMsg(role, html, meta = {}) {
  const chat = $("#chat");
  const div = document.createElement("div");
  div.className = `msg ${role}` + (meta.safety ? " safety" : "");
  div.innerHTML = `<div class="av">${role === "bot" ? "GS" : "You"}</div><div class="bubble">${meta.tools ? `<div class="tool">Tool: ${esc(meta.tools.join(", "))}</div>` : ""}${html}${
    role === "bot" && !meta.noFb ? `<div class="fb">Helpful? <button data-v="up">Yes</button><button data-v="down">No</button></div>` : ""}</div>`;
  chat.appendChild(div); chat.scrollTop = chat.scrollHeight;
  div.querySelectorAll(".fb button").forEach((b) => b.onclick = () => { log("feedback", { v: b.dataset.v, tools: meta.tools || [] }); div.querySelector(".fb").textContent = "Thanks!"; });
  return div;
}
function answerRules(text) {
  const hits = lookupProblem(text);
  log("tool_chosen", { mode: "rules", tool: "lookup_problem_guide" });
  if (!hits.length) return addMsg("bot", "I couldn't match that. Try describing what you see, hear or smell, e.g. \"water dripping from AC\".", { tools: ["lookup_problem_guide"] });
  const d = addMsg("bot", `Looks like: <b>${esc(hits[0].title)}</b><br><button class="primary sm go-guide" style="margin-top:8px">Show me the steps${svg("arrow")}</button>`, { tools: ["lookup_problem_guide"], safety: hits[0].safety });
  d.querySelector(".go-guide").onclick = () => showFix(hits[0]);
}

const TOOLS = [
  { name: "lookup_problem_guide", description: "Search the home-care problem guide for a symptom (AC, plumbing, electrical, pests, appliances, damp, cleaning). Returns safety steps, do-it-yourself checks, when a professional is needed, the service category, and when no booking may be needed. Pass short English symptom keywords.",
    input_schema: { type: "object", properties: { query: { type: "string" } }, required: ["query"] } },
  { name: "plan_next_90_days", description: "Return the user's personalised home-care plan for the next 90 days. Use when the user asks what their home needs, what is due, or about a season.",
    input_schema: { type: "object", properties: {}, required: [] } },
  { name: "log_completed_job", description: "Record a home-service job the user says was just completed; returns what to watch for, re-do window end and next due date. Use only when the user says a job was done.",
    input_schema: { type: "object", properties: { category: { type: "string", enum: Object.keys(AFTER_JOB) }, date: { type: "string" }, notes: { type: "string" }, warranty_days: { type: "integer" } }, required: ["category"] } },
];
const SYSTEM = `You are Ghar Saathi, a home-care companion for Indian households.
Rules: safety first for gas, sparks, burning smell, shocks or fire. Always give do-it-yourself checks before suggesting a professional, and say plainly when no booking is needed (a simple fix, or the society's or a neighbour's job). When a professional is needed, name the service category. You cannot book, message anyone or see accounts; never offer to. Never quote prices, offers or warranty terms. Always call lookup_problem_guide before answering any question about something wrong at home, and use only its steps; do not add steps of your own. For plan items, give the "try first" check and say a professional is needed only if the tool's "pro_if" condition applies; never tell the user to book or call "now" just because an item is due.
Reply in the user's language (English or Hinglish) as SHORT numbered steps (max 5), under 90 words.`;
let agentHistory = [], client = null;
async function answerClaude(text, key) {
  if (!client || client._key !== key) {
    const { default: Anthropic } = await import("https://esm.sh/@anthropic-ai/sdk@latest");
    client = new Anthropic(key === "proxy" ? { apiKey: "proxy", baseURL: PROXY_URL, dangerouslyAllowBrowser: true } : { apiKey: key, dangerouslyAllowBrowser: true }); client._key = key;
  }
  const prof = S.get("profile", null);
  agentHistory.push({ role: "user", content: `${text}\n\n(Context: today ${iso(new Date())}; city ${prof?.city || "unknown"})` });
  const used = [];
  for (let k = 0; k < 5; k++) {
    const resp = await client.beta.messages.create({ model: "claude-opus-5-5", max_tokens: 4000, system: SYSTEM, tools: TOOLS, tool_choice: { type: "auto" },
      output_config: { effort: "low" }, betas: ["server-side-fallback-2026-07-01"], fallbacks: "default", messages: agentHistory });
    agentHistory.push({ role: "assistant", content: resp.content });
    if (resp.stop_reason === "refusal") return addMsg("bot", "I can't help with that one.", { tools: used });
    const calls = resp.content.filter((b) => b.type === "tool_use");
    if (!calls.length) {
      const out = resp.content.filter((b) => b.type === "text").map((b) => b.text).join("\n");
      const html = esc(out).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/^\s*(\d+)[.)]\s+(.*)$/gm, "<li>$2</li>").replace(/(<li>.*<\/li>\n?)+/g, (m) => `<ol>${m}</ol>`).replace(/\n{2,}/g, "<br>");
      return addMsg("bot", html, { tools: used.length ? used : ["answered directly"] });
    }
    const results = calls.map((c) => {
      used.push(c.name); log("tool_chosen", { mode: "claude", tool: c.name });
      let out;
      try { out = c.name === "lookup_problem_guide" ? lookupProblem(c.input.query || "") : c.name === "plan_next_90_days" ? planNext90() : logCompletedJob({ ...c.input, date: c.input.date || iso(new Date()) }); }
      catch (e) { out = { error: String(e) }; }
      return { type: "tool_result", tool_use_id: c.id, content: JSON.stringify(out) };
    });
    agentHistory.push({ role: "user", content: results });
  }
  addMsg("bot", "That took too many steps. Please rephrase.", { tools: used });
}

// ---------- Gemini agent (hosted proxy, or the user's own Gemini key) ----------
const GEMINI_MODEL = "gemini-3.5-flash-lite";
const GEM_TOOLS = [{ functionDeclarations: TOOLS.map((t) => {
  const d = { name: t.name, description: t.description };
  if (Object.keys(t.input_schema.properties).length) d.parameters = t.input_schema; // no-argument tools omit parameters
  return d;
}) }];
let gemHistory = [];
async function gemCall(body, key) {
  const viaProxy = key === "proxy";
  const res = await fetch(viaProxy ? PROXY_URL.replace(/\/$/, "") + "/v1/generate" : `https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent`,
    { method: "POST", headers: viaProxy ? { "content-type": "application/json" } : { "content-type": "application/json", "x-goog-api-key": key }, body: JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error?.message || `HTTP ${res.status}`);
  return data;
}
function runTool(name, args = {}) {
  if (name === "lookup_problem_guide") return lookupProblem(args.query || "");
  if (name === "plan_next_90_days") return planNext90();
  if (name === "log_completed_job") return logCompletedJob({ ...args, date: args.date || iso(new Date()) });
  return { error: "unknown tool" };
}
async function answerGemini(text, key) {
  const prof = S.get("profile", null);
  gemHistory.push({ role: "user", parts: [{ text: `${text}\n\n(Context: today ${iso(new Date())}; city ${prof?.city || "unknown"})` }] });
  const used = []; let safety = false;
  for (let k = 0; k < 5; k++) {
    const data = await gemCall({ systemInstruction: { parts: [{ text: SYSTEM }] }, contents: gemHistory, tools: GEM_TOOLS,
      generationConfig: { maxOutputTokens: 1024, thinkingConfig: { thinkingLevel: "LOW" } } }, key);
    const content = data.candidates?.[0]?.content;
    if (!content?.parts?.length) return addMsg("bot", "I can't help with that one. Try the step-by-step guide.", { tools: used });
    gemHistory.push(content); // returned unchanged, so thought signatures stay attached
    const calls = content.parts.filter((p) => p.functionCall);
    if (!calls.length) {
      const out = content.parts.filter((p) => p.text && !p.thought).map((p) => p.text).join("\n");
      const html = esc(out).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/^\s*(\d+)[.)]\s+(.*)$/gm, "<li>$2</li>").replace(/(<li>.*<\/li>\n?)+/g, (m) => `<ol>${m}</ol>`).replace(/\n{2,}/g, "<br>");
      return addMsg("bot", html, { tools: used.length ? used : ["answered directly"], safety });
    }
    gemHistory.push({ role: "user", parts: calls.map(({ functionCall: fc }) => {
      used.push(fc.name); log("tool_chosen", { mode: "gemini", tool: fc.name });
      let out; try { out = runTool(fc.name, fc.args); } catch (e) { out = { error: String(e) }; }
      if (Array.isArray(out) && out[0]?.safety) safety = true;
      const fr = { name: fc.name, response: { result: out } };
      if (fc.id) fr.id = fc.id;
      return { functionResponse: fr };
    }) });
  }
  addMsg("bot", "That took too many steps. Please rephrase.", { tools: used });
}

// ================= settings =================
function modeLine() {
  const ai = !!aiKey(), who = aiKey().startsWith("sk-ant") ? "Claude" : "Gemini";
  $("#modeTxt").textContent = ai ? `AI agent · ${who}` : "Built-in guide";
  $("#modeDot").className = "dot" + (ai ? " ai" : "");
  const ml = $("#modeLine"); if (ml) ml.textContent = ai ? `AI agent (${who}) picks the right tool for you.` : "Built-in guide. Add a Gemini or Claude key in Settings for free-text understanding.";
}
$("#settingsBtn").onclick = () => { $("#apiKey").value = S.get("key", ""); $("#settings").showModal(); };
$("#settings").addEventListener("close", () => { S.set("key", $("#apiKey").value.trim()); client = null; agentHistory = []; gemHistory = []; modeLine(); });
$("#clearKey").onclick = () => { $("#apiKey").value = ""; };
$("#resetBtn").onclick = () => { ["profile", "history", "dismissed"].forEach((k) => localStorage.removeItem("gs_" + k)); $("#settings").close(); home(); toast("Your data was cleared."); };
$("#exportLog").onclick = () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(S.get("log", []), null, 2)], { type: "application/json" }));
  a.download = "ghar-saathi-session-log.json"; a.click();
};

modeLine();
home();
log("open");
