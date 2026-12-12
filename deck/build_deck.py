"""Build the 10-slide deck (1920x1080 HTML -> PDF via headless Chrome).

Numbers come from engine/out/summary.json; interview and test results come
from deck/research_inputs.json. Empty research fields render as a visible
TO FILL box. Minimum font size on every slide: 26px.
Design: presentation style in the MVP's brand (deep teal + sticker yellow),
one visual per slide, line icons, Inter Tight + Inter.
"""
import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
S = json.loads((ROOT.parent / "engine" / "out" / "summary.json").read_text())
R = json.loads((ROOT / "research_inputs.json").read_text())
GE_PATH = ROOT.parent / "engine" / "out" / "golden_eval.json"
GE = json.loads(GE_PATH.read_text()) if GE_PATH.exists() else None
L = R["links"]
e = html.escape


def pct(x):
    return f"{round(x * 100)}%"


def link(key, text, cls=""):
    url = L.get(key) or ""
    return f'<a class="{cls}" href="{e(url)}">{e(text)}</a>' if url else f'<span class="todo-inline">{e(text)} (link to add)</span>'


def todo(msg):
    return f'<div class="todo"><b>To fill after research:</b> {e(msg)}</div>'


def filled(v):
    return bool(str(v).strip())


DR = {d["code"]: d for d in S["drivers"]}
OPP = {o["name"]: o for o in S["opportunities"]}
st = S["stage_mix_raw"]
next_need_share = st.get("need", 0) + st.get("next_need", 0)
vol = S["volume"]
comm_n = S.get("community", {}).get("n", 0)

# Line icons (24px grid), same set as the MVP.
I = {
    "home": '<path d="M3 11l9-7 9 7M5 10v10h14V10M10 20v-5h4v5"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
    "scale": '<path d="M12 3v18M5 21h14M4 8h16M4 8l-2 6a3 3 0 0 0 6 0zM20 8l-2 6a3 3 0 0 0 6 0z"/>',
    "bars": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "check": '<path d="M4.5 12.5l5 5L19.5 7"/>',
    "calendar": '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/>',
    "alert": '<path d="M12 3L2 20h20zM12 10v4M12 17h.01"/>',
    "card": '<path d="M4 4h16v16H4zM8 12l3 3 5-6"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.5 3-5.5 6.5-5.5s6.5 2 6.5 5.5M16 4.5a3.5 3.5 0 0 1 0 7M18 14.5c2 .6 3.5 2.4 3.5 5.5"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "map": '<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15M15 6v15"/>',
    "tool": '<path d="M14.5 6.5a4 4 0 0 0-5.3 5.3L3.5 17.5l3 3 5.7-5.7a4 4 0 0 0 5.3-5.3l-2.4 2.4-2.6-.4-.4-2.6z"/>',
    "heart": '<path d="M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6-8 11-8 11z"/>',
    "rupee": '<path d="M6 4h12M6 9h12M6 4c6 0 9 1.5 9 5s-3 5-9 5l9 7"/>',
    "phone": '<path d="M7 2h10v20H7zM11 18h2"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
    "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
    "link": '<path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1"/>',
    "box": '<path d="M3 7l9-4 9 4-9 4zM3 7v10l9 4 9-4V7M12 11v10"/>',
    "megaphone": '<path d="M3 10v4h4l9 5V5L7 10zM19 9a4 4 0 0 1 0 6"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
}


def ic(k, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{I[k]}</svg>'


CSS = """
@font-face{font-family:'Inter';font-weight:400 700;src:url('fonts/Inter-400.woff2') format('woff2')}
@font-face{font-family:'Inter Tight';font-weight:600 800;src:url('fonts/InterTight.woff2') format('woff2')}
@page { size: 1920px 1080px; margin: 0; }
* { box-sizing: border-box; }
:root { --ink:#14161a; --muted:#565c64; --line:#dde2e5; --soft:#f2f5f5; --teal:#0b5d63; --teal2:#0f7a82; --tint:#e3efef; --sun:#ffd23f; --ochre:#a86a12; --red:#c8102e; }
body { margin:0; font-family:Inter, Arial, sans-serif; color:var(--ink); }
.slide { width:1920px; height:1080px; padding:72px 100px 96px; position:relative; page-break-after:always; overflow:hidden; background:#fff; }
.kick { display:inline-flex; align-items:center; gap:12px; font:600 26px Inter; color:var(--teal); margin-bottom:14px; }
.kick b { display:inline-grid; place-items:center; width:40px; height:40px; border-radius:10px; background:var(--sun); color:var(--ink); font:800 24px 'Inter Tight'; border:2px solid var(--ink); }
h1 { font-family:'Inter Tight', Inter, sans-serif; font-weight:800; font-size:54px; line-height:1.08; letter-spacing:-.02em; margin:0 0 40px; max-width:1640px; }
h2 { font-family:'Inter Tight', Inter, sans-serif; font-weight:700; font-size:34px; line-height:1.15; margin:0 0 8px; letter-spacing:-.01em; }
p, li, td, th, div, span { font-size:28px; line-height:1.35; }
.sm, .sm * { font-size:26px; }
.muted { color:var(--muted); }
b { font-weight:700; }
.ic { width:44px; height:44px; fill:none; stroke:currentColor; stroke-width:1.9; stroke-linecap:round; stroke-linejoin:round; flex:none; }
.badge { width:76px; height:76px; border-radius:18px; display:grid; place-items:center; background:var(--tint); color:var(--teal); flex:none; }
.badge.sun { background:var(--sun); color:var(--ink); border:2px solid var(--ink); }
.badge.red { background:#fde7ea; color:var(--red); }
.grid { display:grid; gap:28px; }
.g2 { grid-template-columns:1fr 1fr; } .g3 { grid-template-columns:repeat(3,1fr); } .g4 { grid-template-columns:repeat(4,1fr); } .g5 { grid-template-columns:repeat(5,1fr); }
.card { background:var(--soft); border-radius:22px; padding:30px 32px; }
.card.white { background:#fff; border:2px solid var(--line); }
.card.teal { background:var(--teal); color:#fff; }
.card.teal .muted { color:#cfe4e5; }
.card.sun { background:var(--sun); border:2px solid var(--ink); }
.card h2 { margin-top:14px; }
.big { font-family:'Inter Tight', Inter, sans-serif; font-weight:800; font-size:104px; line-height:1; letter-spacing:-.03em; }
.mid { font-family:'Inter Tight', Inter, sans-serif; font-weight:800; font-size:64px; line-height:1; letter-spacing:-.02em; }
ul.clean { list-style:none; margin:0; padding:0; } ul.clean li { padding-left:34px; position:relative; margin:10px 0; }
ul.clean li::before { content:""; position:absolute; left:4px; top:15px; width:12px; height:12px; border-radius:50%; background:var(--teal); }
table { border-collapse:separate; border-spacing:0; width:100%; }
th, td { text-align:left; padding:14px 18px; vertical-align:top; font-size:26px; border-bottom:1px solid var(--line); }
th { background:var(--teal); color:#fff; font-weight:600; }
th:first-child { border-radius:12px 0 0 0; } th:last-child { border-radius:0 12px 0 0; }
.todo { border:3px dashed var(--red); color:var(--red); padding:16px 22px; border-radius:14px; font-size:26px; background:#fff; }
.todo-inline { color:var(--red); font-weight:700; }
table.tight td, table.tight th { padding:9px 16px; }
.foot { position:absolute; bottom:36px; left:100px; right:100px; display:flex; justify-content:space-between; align-items:center; font-size:26px; color:var(--muted); }
.foot .brand { display:flex; align-items:center; gap:10px; }
.foot .dot { width:18px; height:18px; border-radius:5px; background:var(--sun); border:2px solid var(--ink); }
a { color:var(--teal); font-weight:600; }
/* chain */
.chain { display:grid; grid-template-columns:1.05fr 50px 1fr 50px 1.2fr 50px 1fr 50px 1fr; align-items:stretch; }
.chain .arrow { display:grid; place-items:center; color:var(--muted); }
.chain .arrow svg { width:40px; height:40px; fill:none; stroke:currentColor; stroke-width:2.4; stroke-linecap:round; stroke-linejoin:round; }
.link { background:var(--soft); border-radius:20px; padding:26px 24px; position:relative; }
.link .n { font:800 30px 'Inter Tight'; color:var(--teal); }
.link b { display:block; font:700 31px/1.15 'Inter Tight'; margin:6px 0 10px; }
.link.goal { background:var(--teal); color:#fff; } .link.goal .n { color:var(--sun); }
.link.focus { background:var(--sun); border:3px solid var(--ink); }
.pill { display:inline-block; font:600 26px Inter; padding:4px 14px; border-radius:99px; margin-top:12px; }
.p-in { background:var(--teal); color:#fff; } .p-part { background:#f6e7cc; color:#7a4d00; } .p-out { background:#e6e8ea; color:#4a4f55; }
/* pipeline */
.pipe { display:grid; grid-template-columns:repeat(5,1fr); gap:0; }
.pstep { position:relative; padding:28px 30px 28px 56px; background:var(--soft); clip-path:polygon(0 0, calc(100% - 34px) 0, 100% 50%, calc(100% - 34px) 100%, 0 100%, 34px 50%); margin-right:-14px; min-height:300px; }
.pstep:first-child { clip-path:polygon(0 0, calc(100% - 34px) 0, 100% 50%, calc(100% - 34px) 100%, 0 100%); padding-left:30px; }
.pstep:nth-child(odd) { background:var(--tint); }
.pstep .ic { color:var(--teal); width:48px; height:48px; }
.pstep b { display:block; font:800 32px 'Inter Tight'; margin:10px 0 6px; }
/* dumbbell */
.db { display:grid; grid-template-columns:440px 1fr 200px; gap:22px; align-items:center; padding:12px 0; border-bottom:1px solid var(--line); }
.db .track { position:relative; height:34px; }
.db .track::before { content:""; position:absolute; left:0; right:0; top:50%; border-top:2px dashed var(--line); }
.db .seg { position:absolute; top:50%; height:6px; margin-top:-3px; background:#c3cacf; border-radius:3px; }
.db .dot { position:absolute; top:50%; width:28px; height:28px; margin:-14px 0 0 -14px; border-radius:50%; }
.db .d-rep { background:var(--teal); } .db .d-lap { background:#fff; border:5px solid var(--ochre); }
.db .val { text-align:right; white-space:nowrap; font-weight:700; }
.db .r { color:var(--teal); } .db .l { color:var(--ochre); } .db .out { color:var(--muted); font-weight:400; }
.key { display:flex; gap:34px; color:var(--muted); margin-bottom:8px; }
.key i { display:inline-block; width:24px; height:24px; border-radius:50%; margin-right:10px; vertical-align:-3px; }
.k-rep { background:var(--teal); } .k-lap { border:5px solid var(--ochre); }
/* insight rows */
.ins { display:flex; gap:20px; align-items:flex-start; padding:20px 0; border-bottom:1px solid var(--line); }
.ins:last-child { border-bottom:0; }
.ins b { display:block; font:700 29px/1.2 'Inter Tight'; margin-bottom:4px; }
/* layers */
.layer { display:grid; grid-template-columns:290px 1fr 470px; align-items:stretch; margin-bottom:10px; border-radius:18px; overflow:hidden; background:var(--soft); }
.layer .lh { padding:14px 24px; color:#fff; font:800 30px 'Inter Tight'; display:flex; align-items:center; gap:14px; }
.layer .lb { padding:12px 24px; display:flex; align-items:center; } .layer .lw { padding:12px 24px; display:flex; align-items:center; color:var(--muted); border-left:2px solid #fff; }
.l1 .lh { background:#14161a; } .l2 .lh { background:var(--teal); } .l3 .lh { background:var(--teal2); } .l4 .lh { background:#4f7f84; } .l5 .lh { background:var(--ochre); }
/* evolution strip */
.evo { display:flex; align-items:center; gap:14px; flex-wrap:nowrap; }
.evo span.s { background:#fff; border:2px solid var(--line); border-radius:99px; padding:8px 20px; font-weight:600; white-space:nowrap; }
.evo span.s.on { background:var(--sun); border-color:var(--ink); }
.evo svg { width:30px; height:30px; fill:none; stroke:var(--muted); stroke-width:2.4; }
/* title slide */
.cover { background:var(--teal); color:#fff; }
.cover h1 { color:#fff; font-size:76px; max-width:1500px; }
.cover .kick { color:#cfe4e5; }
.cover .foot { color:#cfe4e5; }
.cover .stat { background:#fff; color:var(--ink); border-radius:22px; padding:30px 32px; }
.cover .stat .big { color:var(--teal); }
.cover .links { display:flex; gap:16px; flex-wrap:wrap; margin-top:44px; }
.cover .links a { color:var(--ink); background:var(--sun); border:2px solid var(--ink); border-radius:12px; padding:12px 22px; text-decoration:none; font-weight:700; }
.shot { width:100%; display:block; }
.quote { font:600 34px/1.3 'Inter Tight'; }
.strike { text-decoration:line-through; color:var(--muted); }
/* catchy layer: highlighter, stickers, teal slide */
h1 mark { background:var(--sun); color:var(--ink); padding:0 .14em; border-radius:8px; box-decoration-break:clone; -webkit-box-decoration-break:clone; }
.cover h1 mark, .tealslide h1 mark { background:var(--sun); color:var(--ink); }
.sticker { border:3px solid var(--ink) !important; box-shadow:9px 9px 0 var(--ink); }
.cover .sticker, .tealslide .sticker, .sol .sticker { box-shadow:9px 9px 0 rgba(0,0,0,.45); }
.tilt-l { transform:rotate(-1.6deg); } .tilt-r { transform:rotate(1.4deg); }
.cover .stat.sun { background:var(--sun); } .cover .stat.sun .big { color:var(--ink); } .cover .stat.sun .muted { color:#3a3a2a; }
.tealslide { background:var(--teal); color:#fff; }
.tealslide h1 { color:#fff; } .tealslide .kick { color:#cfe4e5; } .tealslide .foot { color:#cfe4e5; }
.tealslide .card { background:#fff; color:var(--ink); }
.tealslide .card.root { background:var(--sun); }
.callout { display:flex; gap:20px; align-items:center; background:var(--sun); border-radius:20px; padding:18px 24px; margin-bottom:18px; }
.callout .big { font-size:84px; white-space:nowrap; }
.kick b { width:46px; height:46px; font-size:26px; border-radius:12px; box-shadow:4px 4px 0 var(--ink); }
.kick { gap:16px; }
.link.focus { box-shadow:9px 9px 0 var(--ink); transform:rotate(-1.2deg); }
.card.sun { box-shadow:9px 9px 0 var(--ink); }
.pstep b { color:var(--teal); }
.sol { background:var(--teal); color:#fff; border-radius:22px; padding:18px 26px; margin-top:12px; }
.solh { display:flex; gap:18px; align-items:center; }
.solc { background:rgba(255,255,255,.12); border-radius:14px; padding:14px 18px; }
.solc b { display:block; font:700 28px/1.2 'Inter Tight'; color:var(--sun); margin-bottom:4px; }
.hy { display:flex; justify-content:space-between; align-items:center; gap:16px; padding:7px 0; border-bottom:1px solid var(--line); }
.hy b { display:block; font:600 27px/1.2 Inter; } .hy .sm { display:block; } .hy .pill { margin-top:0; white-space:nowrap; }
.p-chal { background:#fde7ea; color:var(--red); }
.nb { display:grid; grid-template-columns:420px 1fr 110px; gap:16px; align-items:center; margin:8px 0; }
.nbt { height:22px; background:var(--soft); border-radius:6px; overflow:hidden; display:block; }
.nbt i { display:block; height:100%; border-radius:6px; } .nbt i.rep { background:var(--teal); } .nbt i.lap { background:var(--ochre); }

.ab { display:grid; grid-template-columns:1.25fr 1fr 1fr 1fr 1.2fr; gap:16px; margin-top:8px; }
.ab .c { background:var(--soft); border-radius:16px; padding:14px 18px; }
.ab .c b { display:block; font:700 27px/1.12 'Inter Tight'; margin:4px 0 4px; }
.ab .c.split { background:var(--teal); color:#fff; } .ab .c.split .muted { color:#cfe4e5; }
.ab .c.ship { background:var(--sun); border:2px solid var(--ink); }
.ab .lbl { font:600 26px Inter; color:var(--teal); } .ab .split .lbl { color:var(--sun); } .ab .ship .lbl { color:var(--ink); }
.abhead { display:flex; align-items:center; gap:16px; margin:16px 0 4px; }
.abhead h2 { margin:0; font-size:32px; }
"""

ARROW = '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def foot(n, cover=False):
    return f'<div class="foot"><span class="brand"><span class="dot"></span>Re-booking within 90 days · home services</span><span>{n} / 10</span></div>'


def kick(n, text):
    return f'<div class="kick"><b>{n}</b>{e(text)}</div>'


slides = []

# 1 — Cover
rel = OPP["Relationship across categories"]
slides.append(f"""<section class="slide cover">
<div class="kick" style="margin-top:44px">Consumer growth · re-booking within 90 days</div>
<h1>Customers don't drift away because the job went wrong. <mark>Nothing connects one good job to the home's next need.</mark></h1>
<div class="grid g3" style="margin-top:54px;gap:36px">
 <div class="stat sticker tilt-l"><div class="big">{pct(next_need_share)}</div><p class="muted" style="margin:12px 0 0">of review text covers the moment the next need appears, where re-booking is decided</p></div>
 <div class="stat sun sticker"><div class="big">{pct(rel['in_repeat'])}<span style="font-size:52px"> vs {pct(rel['in_lapsed'])}</span></div><p class="muted" style="margin:12px 0 0">of returners vs leavers use it as a habit across many services</p></div>
 <div class="stat sticker tilt-r"><div class="big">~84%</div><p class="muted" style="margin:12px 0 0">of India services value comes from repeat users (shareholder letter, 9M FY26)</p></div>
</div>
<div class="links" style="margin-top:58px">{link('engine', 'Discovery engine')}{link('mvp', 'Ghar Saathi MVP')}{link('evidence_log', 'AI evidence log')}{link('interview_kit', 'Interview kit')}</div>
{foot(1)}</section>""")

# 2 — Metric decomposition
slides.append(f"""<section class="slide">
{kick(1, 'Business metric')}
<h1 style="margin-bottom:28px">Of four links in the 90-day chain, the product can move one from the customer's side: <mark>being considered at the next need</mark></h1>
<div class="chain">
 <div class="link goal"><div class="n">Goal</div><b>Re-booked within 90 days</b><span class="sm" style="color:#cfe4e5">Valid later booking ÷ all anchor customers of month M</span></div>
 <div class="arrow">{ARROW}</div>
 <div class="link"><div class="n">1</div><b>A need arises</b><span class="sm muted">Same category again, or a new home need</span><br><span class="pill p-part">Surface latent needs</span></div>
 <div class="arrow">{ARROW}</div>
 <div class="link focus"><div class="n" style="color:var(--ink)">2 · Focus</div><b>UC is considered</b><span class="sm">Recall at the moment of need, before someone nearer answers</span><br><span class="pill p-in">Customer-side</span></div>
 <div class="arrow">{ARROW}</div>
 <div class="link"><div class="n">3</div><b>Booked</b><span class="sm muted">Slot, price, area served</span><br><span class="pill p-out">Out of scope</span></div>
 <div class="arrow">{ARROW}</div>
 <div class="link"><div class="n">4</div><b>Valid completion</b><span class="sm muted">No cancel, redo or refund</span><br><span class="pill p-part">Partly</span></div>
</div>
<div class="grid g2" style="margin-top:30px">
 <div class="card" style="padding:22px 28px"><div style="display:flex;gap:18px;align-items:center"><span class="badge">{ic('search')}</span><h2 style="margin:0">Measured from the customer side</h2></div>
  <ul class="clean sm" style="margin-top:12px"><li>"Needs diary": what did your home need in 90 days, and who handled it?</li><li>Public share of text about the next need (engine)</li><li>Self-reported cancellations and redos</li></ul></div>
 <div class="card" style="padding:22px 28px"><div style="display:flex;gap:18px;align-items:center"><span class="badge">{ic('map')}</span><h2 style="margin:0">Where it differs</h2></div>
  <ul class="clean sm" style="margin-top:12px"><li><b>Category:</b> salon repeats itself; AC and repairs need a different next job</li><li><b>City:</b> monsoon timing shifts the 90-day window</li><li><b>Household and channel:</b> renters hand off to society; referrals bring trust</li></ul></div>
</div>
{foot(2)}</section>""")

# 3 — Discovery engine
ge_line = (f"Golden set: AI agrees {pct(GE['ai_return_agreement'])} on return status, {pct(GE['ai_driver_jaccard'])} on reasons" if GE else None)
steps = [("box", "Collect", f"{vol['by_source'].get('play_store', 0):,} Play + {vol['by_source'].get('app_store', 0):,} App Store reviews, {comm_n} forum posts, 4 filings"),
         ("tag", "Label", f"Claude labels {vol['llm_labelled']:,} reviews: stage, came back?, why, service, quoted evidence"),
         ("scale", "De-bias", f"Re-weight 1-star skew; {vol['instahelp_only_excluded']} InstaHelp items removed"),
         ("bars", "Compare", "Reach, returner vs leaver gap, and in-scope check per area"),
         ("check", "Validate", "Hand-labelled golden set, AI vs keywords, corrections logged")]
slides.append(f"""<section class="slide">
{kick(2, 'AI discovery engine')}
<h1>The engine reads {vol['total_items']:,} public voices in five steps, and <mark>corrects for who speaks and who stays silent</mark></h1>
<div class="pipe">{''.join(f'<div class="pstep">{ic(k)}<b>{i + 1}. {t}</b><span class="sm muted">{e(d)}</span></div>' for i, (k, t, d) in enumerate(steps))}</div>
<div class="grid g2" style="margin-top:36px">
 <div class="card white"><div style="display:flex;gap:18px;align-items:center"><span class="badge">{ic('eye')}</span><h2 style="margin:0">Silent leavers leave no review</h2></div>
  <ul class="clean sm" style="margin-top:12px"><li>Measures the gap: only {pct(next_need_share)} of text covers the next need</li><li>Adds forum posts where people say what they did instead</li><li>Interviews include at least 3 people who did not return</li></ul></div>
 <div class="card white"><div style="display:flex;gap:18px;align-items:center"><span class="badge">{ic('shield')}</span><h2 style="margin:0">Quality checks</h2></div>
  <ul class="clean sm" style="margin-top:12px"><li>Keyword layer vs Claude: {pct(S['return_agreement'])} agreement on return status</li><li>{e(ge_line) if ge_line else '<span class="todo-inline">Golden-set score: label 20 reviews, then rebuild</span>'}</li><li>Try it live: {link('engine', 'engine link')}</li></ul></div>
</div>
{foot(3)}</section>""")

# 4 — Findings
codes = ["D12_habit_convenience", "D14_multi_category", "D13_favourite_pro", "D04_local_network", "D09_after_service_gap", "D05_price", "D07_availability"]
NAMES = {"D12_habit_convenience": "My go-to, reliable", "D14_multi_category": "Uses it for many services", "D13_favourite_pro": "Wants the same professional",
         "D04_local_network": "Local person instead", "D09_after_service_gap": "Problem after the job", "D05_price": "Price felt high", "D07_availability": "No slot or cancelled"}
mx = max(max(DR[c]["share_in_repeat"], DR[c]["share_in_lapsed"]) for c in codes)


def dbrow(c):
    r, l = DR[c]["share_in_repeat"], DR[c]["share_in_lapsed"]
    lo, hi = min(r, l), max(r, l)
    out = '' if DR[c]["customer_side"] else ' <span class="out">· out of scope</span>'
    return (f'<div class="db"><div>{e(NAMES[c])}{out}</div><div class="track"><span class="seg" style="left:{lo / mx * 100:.1f}%;width:{(hi - lo) / mx * 100:.1f}%"></span>'
            f'<span class="dot d-lap" style="left:{l / mx * 100:.1f}%"></span><span class="dot d-rep" style="left:{r / mx * 100:.1f}%"></span></div>'
            f'<div class="val"><span class="r">{pct(r)}</span> · <span class="l">{pct(l)}</span></div></div>')


slides.append(f"""<section class="slide">
{kick(3, 'What the engine found')}
<h1>Returners use it as a habit for the whole home; people who stop used it once, then <mark>turned to someone local</mark></h1>
<div class="grid" style="grid-template-columns:1.45fr 1fr;gap:56px">
 <div><div class="key"><span><i class="k-rep"></i>Keep using it (n={S['n_repeat']})</span><span><i class="k-lap"></i>Stopped (n={S['n_lapsed']})</span></div>{''.join(dbrow(c) for c in codes)}</div>
 <div><div class="callout sticker"><div class="big">{pct(DR['D04_local_network']['share_in_lapsed'])}<span style="font-size:44px"> vs {pct(DR['D04_local_network']['share_in_repeat'])}</span></div><div><b>turned to a local person</b><br><span class="sm">people who stopped vs returners</span></div></div>
 <div class="card" style="padding:14px 28px">
  <div class="ins"><span class="badge">{ic('home')}</span><div><b>Breadth predicts return</b><span class="sm muted">"For everything" appears only among returners</span></div></div>
  <div class="ins"><span class="badge red">{ic('x')}</span><div><b>Rejected: pros taking customers off-app</b><span class="sm muted">{DR['D03_direct_to_pro']['n']} of {vol['llm_labelled']:,} reviews; management agrees</span></div></div>
  <div class="ins"><span class="badge sun">{ic('eye')}</span><div><b>The deciding moment is invisible</b><span class="sm muted">Only {pct(next_need_share)} of text, so interviews dig into it</span></div></div>
 </div></div>
</div>
{foot(4)}</section>""")

# 5 — Research: survey (n=12) + interviews
SV = json.loads((ROOT.parent / "research" / "survey" / "summary.json").read_text()) if (ROOT.parent / "research" / "survey" / "summary.json").exists() else None
iv = R["interviews"]
iv_ok = all(filled(x["anchor_category"]) and filled(x["returned_90d"]) for x in iv)
quotes = [x for x in iv if filled(x["key_quote"])]
sv_v, sv_n = R.get("survey_verdicts", {}), R.get("survey_notes", {})
VC = {"Supported": ("p-in", "check"), "Partly": ("p-part", "eye"), "Challenged": ("p-chal", "x"), "Not tested": ("p-out", "search")}
SHORT = {"H1": "Next need is another category", "H2": "Whoever answers first gets the job", "H3": "Returners use UC for the whole home",
         "H4": "Needs are handled reactively", "H5": "Nothing after the job keeps the link", "H6": "Good job, still no return"}
NOTE = {"H1": "not asked", "H2": "6 of 6 used a local provider", "H3": "all 3 returners: 4+ bookings", "H4": "5 of 12 wait for breakage",
        "H5": "9 of 12 got a follow-up", "H6": "6 of 6 leavers satisfied"}
def hyp_row(k):
    v = sv_v.get(k, "Not tested"); cls, icn = VC.get(v, ("p-out", "search")); h = k[:2]
    return (f'<div class="hy"><div><b>{e(SHORT[h])}</b><span class="sm muted">{e(NOTE[h])}</span></div>'
            f'<span class="pill {cls}">{e(v)}</span></div>')
if SV:
    nx = SV["next_need_by_group"]
    def bar(lbl, grp, key, cls):
        n = nx.get(grp, {}).get(key, 0); tot = SV["no_n"] if grp == "Did not" else SV["yes_n"]
        return f'<div class="nb"><span class="sm">{lbl}</span><span class="nbt"><i class="{cls}" style="width:{n / tot * 100:.0f}%"></i></span><span class="sm"><b>{n}</b> of {tot}</span></div>'
    left = f"""
  <div class="grid g3" style="gap:16px">
   <div class="card" style="padding:20px 22px"><div class="mid">{SV['satisfied']}/{SV['n']}</div><span class="sm muted">were satisfied with UC</span></div>
   <div class="card" style="padding:20px 22px"><div class="mid">{SV['rebook'].get('Yes', 0)}/{SV['n']}</div><span class="sm muted">booked again within 90 days</span></div>
   <div class="card sun" style="padding:20px 22px"><div class="mid">{SV['no_used_local']}/{SV['no_n']}</div><span class="sm">who didn't return later used a <b>local provider</b></span></div>
  </div>
  <div class="card white" style="margin-top:18px;padding:20px 24px"><h2 style="font-size:28px;margin-bottom:10px">When a new need comes up, what do you do first?</h2>
   {bar('Did not return: call a local person', 'Did not', 'Contact a local professional', 'lap')}
   {bar('Did not return: open UC', 'Did not', 'Open Urban Company', 'rep')}
   {bar('Booked again: open UC', 'Booked again', 'Open Urban Company', 'rep')}
   <p class="sm muted" style="margin:8px 0 0">{SV['no_said_no_need']} of {SV['no_n']} non-returners said "no further need", yet all used someone local.</p></div>
  <p class="sm muted" style="margin:14px 0 0">Survey: n={SV['n']} UC customers, {SV['fielded'][0]} to {SV['fielded'][1]}; mostly aged 25–30 and friend-referred. Small sample: read as direction, not size.</p>"""
else:
    left = todo("survey results")
slides.append(f"""<section class="slide">
{kick(4, 'User research')}
<h1>Everyone in our survey was satisfied, yet only {SV['rebook'].get('Yes', 0) if SV else '?'} of {SV['n'] if SV else '?'} booked again, and <mark>every non-returner later used a local provider</mark></h1>
<div class="grid" style="grid-template-columns:1.1fr 1fr;gap:40px">
 <div>{left}</div>
 <div class="card white" style="padding:14px 26px"><h2 style="font-size:28px;margin:8px 0 2px">Engine hypotheses, tested by the survey</h2>
  {''.join(hyp_row(k) for k in R['hypothesis_verdicts'])}
  <p class="sm" style="margin:10px 0 4px">{('<b>Interviews:</b> ' + str(len(iv)) + ' done') if iv_ok else '<span class="todo-inline">Interviews (5–6) still to run: they explain the why</span>'}</p></div>
</div>
{('<p class="quote" style="margin-top:14px">“' + e(quotes[0]['key_quote']) + '”</p>') if quotes else ''}
{foot(5)}</section>""")

# 6 — Problem definition
chal = R.get("research_challenged", "")
cards6 = [("users", "Segment", "Metro apartment households with 1–3 bookings; first job was home maintenance"),
          ("calendar", "Scenario", "2–10 weeks after a good job, a new need shows up, usually another category"),
          ("target", "Outcome", "Next-need capture: UC considered, then a cross-category second booking"),
          ("tool", "Workarounds", "A local professional, fixing it yourself, society staff or neighbours' WhatsApp group"),
          ("heart", "User value", "Fewer emergencies, less guesswork, no visit when none is needed"),
          ("rupee", "Business case", "Growth is 'predominantly from higher transaction frequency'; no discount needed")]
evo = ["Metric", "Link 2", "AI engine", "Interviews", "Problem"]
slides.append(f"""<section class="slide tealslide">
{kick(5, 'Problem definition')}
<h1 style="margin-bottom:28px">The next need arrives as an unclear symptom, and <mark>whoever answers "what is this?" first gets the job</mark></h1>
<div class="grid" style="grid-template-columns:1fr 1.55fr;gap:36px">
 <div class="card root sticker" style="display:flex;flex-direction:column;justify-content:space-between">
  <div><span class="badge" style="background:#fff;border:2px solid var(--ink);color:var(--ink)">{ic('bulb')}</span><h2 style="margin-top:20px">Root cause</h2>
  <p style="margin:8px 0 0">Customers have no picture of what their home needs next. A symptom ("damp patch", "AC dripping") needs a diagnosis before it becomes a booking, and the person nearby gives it. Follow-ups ask about the last job, not the next need, so UC is remembered for one job.</p></div>
  <div class="sm" style="margin-top:18px;border-top:2px solid var(--ink);padding-top:14px">Metric → link 2 → AI engine → survey → <b>problem</b><br>{('Research challenged: ' + e(chal)) if filled(chal) else '<span class="todo-inline">Add what interviews confirmed or challenged</span>'}</div>
 </div>
 <div class="grid g3" style="gap:16px">{''.join(f'<div class="card" style="padding:16px 20px"><span class="badge" style="width:52px;height:52px;border-radius:12px">{ic(k)}</span><h2 style="font-size:29px;margin-top:8px">{t}</h2><span class="sm muted">{e(d)}</span></div>' for k, t, d in cards6)}</div>
</div>
{foot(6)}</section>""")

# 7 — Solution
feats = [("alert", "Something's wrong?", ["Two taps: where, then what", "Try-first checklist", "\"Did that fix it?\" Yes: no booking. No: who to call"], "sun"),
         ("calendar", "Plan my home", ["Four taps: city, home, appliances, recent jobs", "Season-aware list of what's due in 90 days", "Reminders, and \"not for my home\""], ""),
         ("card", "Job card", ["The service sticker, kept for you", "Watch-for list and re-do window", "When it's due again"], "")]
slides.append(f"""<section class="slide">
{kick(6, 'Solution')}
<h1>Ghar Saathi <mark>answers "what is this?"</mark> and plans the home's next 90 days, before the local default does</h1>
<div class="grid g3">{''.join(f'<div class="card{" sun" if c else ""}"><span class="badge{" sun" if not c else ""}" style="{"background:#fff" if c else ""}">{ic(k)}</span><h2>{t}</h2><ul class="clean sm">{"".join(f"<li>{e(x)}</li>" for x in pts)}</ul></div>' for k, t, pts, c in feats)}</div>
<div class="grid g2" style="margin-top:30px;align-items:start">
 <div class="card white"><h2 style="font-size:30px">Considered, and dropped</h2>
  <div class="sm" style="margin-top:8px"><span class="strike">"Book again" push reminders</span> · nudges without a need<br><span class="strike">Cross-sell banners</span> · right offer, wrong moment<br><span class="strike">Offers and memberships</span> · excluded by the brief</div></div>
 <div class="card white"><h2 style="font-size:30px">Built-in guardrails</h2>
  <div class="sm" style="margin-top:8px">Never books, messages anyone or sees an account. No prices or promos. Do-it-yourself first. Safety screen for gas and sparks.</div></div>
</div>
{foot(7)}</section>""")

# 8 — MVP + testing
mt = R["mvp_tests"]
mt_ok = all(any(filled(x[k]) for k in ("task1", "task2", "task3")) for x in mt)
mt_fix = any(filled(x["task2"]) for x in mt)
mt_quotes = any(filled(x["quote"]) for x in mt)
mt_gap = "; ".join(g for g, missing in (("nobody has tried the Fix task yet", not mt_fix), ("tester feedback still to add", not mt_quotes)) if missing)
mt_rows = "".join(f"<tr><td><b>{e(x['user'])}</b></td><td>{e(x['task1'])}</td><td>{e(x['task2'])}</td><td>{e(x['task3'])}</td><td>{e(x['top_issue'])}</td></tr>" for x in mt)
nxt = R.get("next_iteration") or []
slides.append(f"""<section class="slide">
{kick(7, 'MVP and user testing')}
<h1>{'The MVP is live, and ' + str(len(mt)) + ' people <mark>tested it on their own phones</mark>' if mt_ok else 'The MVP is live: three step-by-step flows anyone can try, no account needed'}</h1>
<div class="grid" style="grid-template-columns:1.2fr 1fr;gap:48px;align-items:start">
 <div><img class="shot" src="{'shot_tests.png' if mt_ok else 'shot_plan.png'}" alt="Ghar Saathi screens">
  {'<p class="sm muted" style="margin:6px 0 0">Testers&#39; own screens: U1 job card · U2 plan · U3 job card</p>' if mt_ok else ''}
  <div style="display:flex;gap:16px;align-items:center;margin-top:18px"><span class="badge">{ic('phone')}</span><span class="sm">{link('mvp', 'Open Ghar Saathi')} · no key or sign-up needed; free-text questions go to a tool-using AI agent (Gemini)</span></div></div>
 <div>
  <table class="tight"><tr><th>User</th><th>Plan</th><th>Fix</th><th>Card</th><th>Top issue</th></tr>{mt_rows}</table>
  {'' if mt_ok and not mt_gap else '<div style="margin-top:16px">' + todo(mt_gap or "results from 3+ users on real tasks") + '</div>'}
  <div class="card" style="margin-top:16px;padding:20px 26px"><h2 style="font-size:28px">Next iteration</h2>{'<ul class="clean sm">' + ''.join(f'<li>{e(x)}</li>' for x in nxt) + '</ul>' if nxt else '<span class="todo-inline sm">2–3 changes learned from testing</span>'}</div>
 </div>
</div>
{foot(8)}</section>""")

# 9 — Success metrics
layers = [("l1", "target", "North star", "90-day re-booking rate of monthly anchor cohorts", "Business goal, by category and city"),
          ("l2", "link", "Outcome", "Next-need capture · cross-category second booking", "The link the solution targets"),
          ("l3", "bars", "Leading", "Profile set up in 7 days · triage sessions · reminders set", "Habit forming before bookings"),
          ("l4", "tool", "Agent quality", "Right tool ≥90% on a labelled set · safety recall 100%", "Right tool at the right moment"),
          ("l5", "shield", "Guardrails", "\"No pro needed\" share holds · cancel/redo rate · opt-outs", "Proves it isn't pushing services")]
slides.append(f"""<section class="slide">
{kick(8, 'Success metrics')}
<h1>Success means more captured next needs, with <mark>no rise in bookings people didn't need</mark>, proven by an A/B test</h1>
{''.join(f'<div class="layer {c}"><div class="lh"><svg class="ic" viewBox="0 0 24 24" style="width:38px;height:38px">{I[k]}</svg>{t}</div><div class="lb">{e(m)}</div><div class="lw sm">{e(w)}</div></div>' for c, k, t, m, w in layers)}
<div class="abhead"><span class="badge sun" style="width:56px;height:56px;border-radius:14px">{ic('scale')}</span><h2>How we'd prove it: an A/B test, planned, not yet run</h2></div>
<div class="ab">
 <div class="c split"><span class="lbl">Split</span><b>New customers after first core job</b><span class="sm muted">By household</span></div>
 <div class="c"><span class="lbl">A vs B</span><b>Today's app vs Ghar Saathi</b></div>
 <div class="c"><span class="lbl">Size</span><b>~8,400 per group</b><span class="sm muted">+2 pts, assumed 30% base</span></div>
 <div class="c"><span class="lbl">Time</span><b>2 weeks + 90 days</b><span class="sm muted">Enrol, then observe</span></div>
 <div class="c ship"><span class="lbl">Ship if</span><b>Re-booking up, no guardrail worse</b></div>
</div>
<p class="sm" style="margin:12px 0 0"><b>Sized impact (model, not measured):</b> +0.6 to +6.9 points of 90-day re-booking, base case +2.6. Assumptions in the {link('evidence_log','evidence log')}.</p>
{foot(9)}</section>""")

# 10 — Risks
risks = [("phone", "Nobody opens it between jobs", "Ask at the post-job moment; 1-minute setup; stop if under 15% set up a profile"),
         ("alert", "Unsafe or wrong advice", "Safety-first rules, conservative guide, 100% safety-recall test"),
         ("megaphone", "Feels like sales", "Do-it-yourself first, \"not needed\" verdicts, no prices or promos"),
         ("box", "Demand without supply", "Watch fill rate; only plan categories served in that area"),
         ("search", "Thin evidence", "Re-weighting, forum sources, needs-diary survey before rollout"),
         ("map", "Seasons vary", "City climate zones; users can edit or dismiss any item")]
slides.append(f"""<section class="slide">
{kick(9, 'Risks and mitigation')}
<h1 style="margin-bottom:24px">The biggest risks are low engagement and wrong advice; <mark>each has a test before scale</mark></h1>
<div class="grid g3" style="gap:18px">{''.join(f'<div class="card" style="padding:18px 24px"><div style="display:flex;gap:16px;align-items:center"><span class="badge{" red" if i < 2 else ""}" style="width:56px;height:56px;border-radius:14px">{ic(k)}</span><h2 style="margin:0;font-size:30px">{e(t)}</h2></div><p class="sm muted" style="margin:10px 0 0">{e(m)}</p></div>' for i, (k, t, m) in enumerate(risks))}</div>
<p class="sm muted" style="margin:14px 0 0">Limitations: no internal data; Reddit and Quora blocked automated access; intervals are typical guidance.</p>
<div class="sol sticker">
 <div class="solh"><span class="badge sun" style="width:60px;height:60px;border-radius:14px">{ic('home')}</span><div><span class="sm" style="color:#cfe4e5">The solution in short</span><h2 style="color:#fff;margin:0">Ghar Saathi: be the first answer when the home needs something</h2></div></div>
 <div class="grid g3" style="gap:16px;margin-top:16px">
  <div class="solc"><b>1 · Something's wrong</b><span class="sm">Try-first checklist, then who to call. Says "no booking needed" when true.</span></div>
  <div class="solc"><b>2 · Plan my home</b><span class="sm">Four taps give what's due in the next 90 days, by city and season.</span></div>
  <div class="solc"><b>3 · Job card</b><span class="sm">After each job: what to watch, the re-do date, when it's due again.</span></div>
 </div>
</div>
{foot(10)}</section>""")

out_html = ROOT / "deck.html"
out_html.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{e(R['file_name'])}</title><style>{CSS}</style></head><body>{''.join(slides)}</body></html>")
pdf = ROOT / f"{R['file_name']}.pdf"
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", out_html.as_uri()],
               check=True, capture_output=True)
print("wrote", pdf)
