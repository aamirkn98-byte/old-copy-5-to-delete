"""Assemble the public site: landing, engine, MVP, evidence log, interview kit.

python build_site.py  ->  ./site  (pushed to GitHub Pages)
"""
import html
import json
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "docs"
e = html.escape
S = json.loads((ROOT / "engine/out/summary.json").read_text())
GE_PATH = ROOT / "engine/out/golden_eval.json"
GE = json.loads(GE_PATH.read_text()) if GE_PATH.exists() else None
FACTS = (ROOT / "research/uc_public_facts.md").read_text()
COMM_NOTES = (ROOT / "research/community_notes.md").read_text()


def pct(x):
    return "–" if x is None else f"{round(x * 100)}%"


NAV = [("", "Overview"), ("engine/", "Discovery engine"), ("mvp/", "MVP"), ("evidence/", "Evidence log"), ("kit/", "Interview kit")]


def page(title, sub, body, here="", root=False):
    pre = "" if root else "../"
    nav = "".join(f'<a href="{pre}{h}"{" aria-current=page" if h == here else ""}>{e(t)}</a>' for h, t in NAV)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="claude:search" content="{e(sub)}"><link rel="stylesheet" href="{pre}engine/theme.css"></head><body>
<header class="mast"><div class="wrapw"><a class="mark" href="{pre or './'}"><b>Re-booking study</b></a><nav class="links">{nav}</nav></div></header>
<section class="cover"><div class="wrapw"><h1>{e(title)}</h1><p class="dek">{e(sub)}</p></div></section>
<main class="wrapw">{body}
<footer>Student case study on public sources only. Not affiliated with any home-services company.</footer></main></body></html>"""


def survey_section():
    p = ROOT / "research/survey/summary.json"
    if not p.exists():
        return ""
    v = json.loads(p.read_text())
    nx = v["next_need_by_group"]
    rows = "".join(f"<tr><td>{e(k)}</td><td class='num'>{n}</td></tr>" for k, n in v["encourage"].items())
    return f"""<section class="band"><h2>6. Customer survey (n={v['n']}): primary research</h2>
<p>A 20-question survey of Urban Company customers, fielded {v['fielded'][0]} to {v['fielded'][1]}. No names, phone numbers or addresses were collected. Raw answers stay private; only these totals are published.</p>
<table><tr><th>Finding</th><th class="num">Count</th></tr>
<tr><td>Satisfied or extremely satisfied with UC</td><td class="num">{v['satisfied']} of {v['n']}</td></tr>
<tr><td>Booked again within 90 days (yes / no / don't remember)</td><td class="num">{v['rebook'].get('Yes',0)} / {v['rebook'].get('No',0)} / {v['rebook'].get("Don't remember",0)}</td></tr>
<tr><td>Non-returners who were satisfied</td><td class="num">{v['no_satisfied']} of {v['no_n']}</td></tr>
<tr><td>Non-returners who later used a local provider</td><td class="num">{v['no_used_local']} of {v['no_n']}</td></tr>
<tr><td>Non-returners who said "no further service requirement"</td><td class="num">{v['no_said_no_need']} of {v['no_n']}</td></tr>
<tr><td>Non-returners whose first move at a new need is a local professional</td><td class="num">{v['no_next_local']} of {v['no_n']}</td></tr>
<tr><td>Non-returners whose first job was a repair (plumbing, electrical, appliance)</td><td class="num">{v['no_repair_first']} of {v['no_n']}</td></tr>
<tr><td>Returners with 4 or more bookings</td><td class="num">{v['yes_heavy']} of {v['yes_n']}</td></tr>
<tr><td>Book services only when something breaks</td><td class="num">{v['reactive']} of {v['n']}</td></tr>
<tr><td>Received a follow-up after the job</td><td class="num">{v['got_followup']} of {v['n']}</td></tr>
<tr><td>Find a single service history useful</td><td class="num">{v['history_useful']} of {v['n']}</td></tr>
<tr><td>Say maintenance reminders would bring them back (yes or depends)</td><td class="num">{v['reminders_yes']} of {v['n']}</td></tr></table>
<h3>What would most encourage them to choose UC next time</h3><table><tr><th>Answer</th><th class="num">Count</th></tr>{rows}</table>
<h3>How it changed the problem definition</h3>
<ul><li><b>Supported:</b> non-return happens after good jobs (all non-returners satisfied); the need still arises and goes to someone local (all used a local provider, although most said they had no further need).</li>
<li><b>Challenged and corrected:</b> the engine assumed the app "goes quiet" after a job. {v['got_followup']} of {v['n']} did get a follow-up, so the problem statement now says follow-ups look back at the last job instead of ahead to the next need.</li>
<li><b>Not tested:</b> whether the next need is usually a different category; interviews must cover this.</li></ul>
<h3>Limits and corrections</h3>
<ul><li>Small, convenience sample: {', '.join(f"{k} {n}" for k, n in v['age'].items())}; first heard of UC via {', '.join(f"{k.lower()} {n}" for k, n in v['discover'].items())}. Read as direction, not size.</li>
<li>Form had no skip logic: {v['form_issue_rows']} people who did not book again also answered "why did you book again?". Each reason question is read only for the group it applies to.</li>
<li>The reminder and history questions name the solution, so their high "yes" counts overstate demand; the MVP tests measure real use instead.</li>
<li>Self-reported "booked again within 90 days" (3 people don't remember); interviews still need to explain the why.</li></ul></section>

"""


def evidence():
    v = S["volume"]
    src_rows = "".join(f"<tr><td>{e(S.get('source_names', {}).get(k, k))}</td><td>{n:,}</td></tr>" for k, n in v["by_source"].items())
    doc_rows = "".join(f"<tr><td><a href='{e(d['url'])}'>{e(d['name'])}</a></td><td>1 filing, read in full for facts and quotes</td></tr>" for d in S["public_docs"])
    blocked = "".join(f"<li>{e(b)}</li>" for b in S.get("blocked_sources", []))
    agr = "".join(f"<tr><td>{e(a['code'])}</td><td>{a['llm_pos']}</td><td>{a['rules_pos']}</td><td>{'–' if a['precision'] is None else a['precision']}</td><td>{'–' if a['recall'] is None else a['recall']}</td></tr>" for a in S["agreement"])
    if GE:
        g = f"""<p><b>{GE['n']} items labelled by hand.</b> AI vs human: return status agreement <b>{pct(GE['ai_return_agreement'])}</b>, driver overlap (Jaccard) <b>{pct(GE['ai_driver_jaccard'])}</b>, exact driver-set match <b>{pct(GE['ai_driver_exact'])}</b>.
        Keyword layer vs human: {pct(GE['rules_return_agreement'])} / {pct(GE['rules_driver_jaccard'])} / {pct(GE['rules_driver_exact'])}.</p>
        <table><tr><th>Item</th><th>Human return</th><th>AI return</th><th>Human drivers</th><th>AI drivers</th><th>Overlap</th></tr>""" + "".join(
            f"<tr><td>{e(d['gid'])}</td><td>{e(str(d['human_return']))}</td><td>{e(str(d['ai_return']))}</td><td>{e(d['human_drivers'])}</td><td>{e(d['ai_drivers'])}</td><td>{pct(d['ai_jacc'])}</td></tr>" for d in GE["disagreements"]) + "</table>"
    else:
        g = """<div class="todo"><b>To complete:</b> label the 20 golden-set items by hand in the <a href="../engine/#golden">engine's golden-set tab</a> (AI labels stay hidden until you submit).
        Save the CSV as <code>engine/data/golden_human.csv</code> and run <code>python engine/eval.py && python build_site.py</code>. This section then fills itself with agreement rates and every disagreement.</div>"""
    la = S.get("lapsed_audit", {})
    body = f"""
<section class="band"><h2>1. Sources and volume analysed</h2>
<table><tr><th>Source</th><th>Items</th></tr>{src_rows}{doc_rows}</table>
<p>Total items after de-duplication and a 40-character minimum: <b>{v['total_items']:,}</b>. Claude-labelled: <b>{v['llm_labelled']:,}</b> store reviews (700 signal-rich + 300 random) plus {S.get('community', {}).get('llm_labelled', 0)} community items. InstaHelp-only items excluded (outside the metric): <b>{v['instahelp_only_excluded']}</b>.</p>
<p><b>Not accessible, so not used:</b></p><ul>{blocked}</ul>
<p class="muted">No logged-in pages, and nothing from the company's own app or website, was scraped. Reviews are stored without reviewer names.</p></section>

<section class="band"><h2>2. How the engine works and what each layer is trusted for</h2>
<ol><li><b>Collect</b> (collect.py): public store review feeds; community posts collected by an agent with a generic user agent, verbatim text only.</li>
<li><b>Label</b> (codebook.py, classify.py): a 15-driver codebook. Claude (as labelling agents working from the identical prompt in <code>PROMPT.txt</code>) labelled a stratified sample; the keyword layer labels everything and is used only as a comparison and fallback.</li>
<li><b>De-bias</b> (analyze.py): the sample is re-weighted by stratum, and store reviews by star using the public Play Store histogram (1-star: {pct(S['bias']['population_star_share']['1'])} of all ratings vs {pct(S['bias']['sample_star_share']['1'])} of our text reviews).</li>
<li><b>Compare</b>: opportunity areas get reach, returner-vs-lapsed gap, and scope.</li>
<li><b>Validate</b> (eval.py): golden set, keyword vs AI agreement, manual audits (below).</li></ol>
<p><b>Which AI does what:</b> the review labelling in this log was done with Claude. The live agent inside the MVP runs on Gemini (gemini-3.5-flash-lite) through a small proxy that keeps the key private, limits each tester to 30 requests an hour and fixes the model. It was tested end to end on 5 real questions: it picked the expected tool each time (problem guide, 90-day plan, job card), showed the safety steps for a gas smell, and answered "no booking needed" for a neighbour's leak.</p>
<p>Code and data: <a href="{e(S.get('repo', '#'))}">repository</a>. Engine: <a href="../engine/">live page</a>.</p></section>

<section class="band"><h2>3. Golden set: about 20 items labelled by hand</h2>{g}</section>

<section class="band"><h2>4. Keyword layer vs Claude labels (per driver, Claude as reference, n={v['llm_labelled']:,})</h2>
<p>Return-status agreement: <b>{pct(S['return_agreement'])}</b>. The keyword layer misses nuance: its recall is low on price, upsell, pro variance and multi-category. That is why findings use Claude labels.</p>
<table><tr><th>Driver</th><th>Claude positives</th><th>Keyword positives</th><th>Keyword precision</th><th>Keyword recall</th></tr>{agr}</table></section>

<section class="band"><h2>5. Where AI output was rejected or corrected, and why</h2>
<ol>
<li><b>Corrected: Claude over-labelled "lapsed".</b> I read 20 random items Claude marked <i>lapsed</i>: {e(la.get('manual_check', ''))}. Examples are "Never recommend UC…" (an opinion, not behaviour) and a user who uninstalled <i>before</i> ever booking (not a customer). <b>Fix:</b> the comparison now uses a strict lapsed group (the Claude label plus an explicit stop or switch phrase): {la.get('strict_lapsed', '–')} of {la.get('claude_lapsed', '–')}. Both versions are kept in <code>summary.json</code>. The direction of the findings held; the local-provider gap grew.</li>
<li><b>Rejected: "customers leave because professionals take them off-platform".</b> The community agent surfaced vivid quotes of pros offering personal numbers, and it was tempting to make this the headline. In the representative store sample it appears in {next((d['n'] for d in S['drivers'] if d['code']=='D03_direct_to_pro'), 0)} of {v['llm_labelled']:,} labelled reviews; management's Q3 FY26 letter calls disintermediation "not material"; and when it happens it is started by the professional, which is pro management and outside this brief. It was kept as a minor theme, not the problem.</li>
<li><b>Corrected scope: raw themes were dominated by InstaHelp.</b> The first theme ranking put availability and cancellations on top, but much of that is InstaHelp (quick-service housekeeping), which the metric excludes. {v['instahelp_only_excluded']} InstaHelp-only items were removed before scoring.</li>
<li><b>Corrected framing of the 84% figure.</b> AI research summaries and the brief use "84% of NTV on repeat customers". The company's own wording is "share of repeat users in total NTV … ~84% in 9M FY26", for India consumer services excluding InstaHelp. It is a share of <i>value</i>, not the share of customers who return within 90 days, so it is not used as a baseline for this metric.</li>
<li><b>Known limitation: truncated reading.</b> One labelling batch read only the first ~380 characters of long reviews, and spot checks found a missed "I have booked around 50…" (should be <i>repeat</i>). Long reviews may therefore have missed drivers; this lowers recall, not precision.</li>
</ol></section>

{survey_section()}<section class="band"><h2>7. Impact sizing (a model, not a measurement)</h2>
<p>How much could Ghar Saathi move the 90-day re-booking rate? Uplift = share who do not return today × share of those with a home need inside 90 days that goes elsewhere × share who set up Ghar Saathi × share of those needs it brings to UC.</p>
<div class="scroll"><table><tr><th>Scenario</th><th class="num">Do not return today</th><th class="num">Have a need that goes elsewhere</th><th class="num">Set up Ghar Saathi</th><th class="num">Need captured by UC</th><th class="num">Uplift in 90-day re-booking</th></tr><tr><td><b>Low</b></td><td class='num'>70%</td><td class='num'>30%</td><td class='num'>15%</td><td class='num'>20%</td><td class='num'><b>+0.6 pts</b></td></tr><tr><td><b>Base</b></td><td class='num'>70%</td><td class='num'>50%</td><td class='num'>25%</td><td class='num'>30%</td><td class='num'><b>+2.6 pts</b></td></tr><tr><td><b>High</b></td><td class='num'>70%</td><td class='num'>70%</td><td class='num'>35%</td><td class='num'>40%</td><td class='num'><b>+6.9 pts</b></td></tr></table></div>
<ul><li><b>Do not return today (70%)</b> follows from the assumed 30% baseline used in the A/B plan. The real baseline is not public.</li>
<li><b>Need that goes elsewhere:</b> in the survey all 6 non-returners later used a local provider, but not necessarily within 90 days, so the model uses 30–70%, not 100%.</li>
<li><b>Set-up and capture rates</b> are assumptions with no data behind them yet. They are the first things the A/B test measures.</li>
<li>The base case (about +2.6 points) is why the A/B test is sized to detect +2 points. On the company's roughly 3.1 million new users in three quarters (Q2 FY27 letter), each point is tens of thousands of extra returning households a year.</li></ul></section>

<section class="band"><h2>8. A/B test plan (planned, not run)</h2>
<p><b>Status:</b> no A/B test has been run. It needs real users, random assignment and the company's booking data over 90+ days, which a student MVP does not have. This is the design the company would use to prove the effect before rollout. The MVP user tests (Part 6) check usability, not impact.</p>
<table><tr><th>Element</th><th>Design</th></tr>
<tr><td>Hypothesis</td><td>Offering Ghar Saathi right after a customer's first completed core booking raises the share who complete another valid booking within 90 days, mainly through cross-category bookings.</td></tr>
<tr><td>Unit and split</td><td>Household (not session, so one home never sees both versions), randomised 50/50 at the moment the anchor booking completes. Intent-to-treat: everyone assigned to B counts, whether or not they open the feature.</td></tr>
<tr><td>Eligibility</td><td>First completed booking in a core category (InstaHelp excluded, as in the metric), in cities where the planned categories are served.</td></tr>
<tr><td>A (control)</td><td>Today's post-job experience.</td></tr>
<tr><td>B (treatment)</td><td>Job card at the post-job moment, leading to the 90-day plan and the "Something's wrong?" guide.</td></tr>
<tr><td>Primary metric</td><td>90-day re-booking rate (valid later booking within 90 days; redos, warranty claims and refunds excluded).</td></tr>
<tr><td>Secondary</td><td>Cross-category second booking rate; time to second booking; next-need capture (from a short in-app needs survey to both groups); profile set-up and triage use (B only).</td></tr>
<tr><td>Guardrails</td><td>Cancel, redo and refund rate of second bookings; share of triages answered "no pro needed" (must hold); complaint rate; notification and reminder opt-outs; app uninstalls.</td></tr>
<tr><td>Sample size</td><td>Two-sided test, alpha 0.05, power 80%. The real 90-day baseline is not public, so these use an <b>assumed</b> baseline: at 30%, detecting +2 points needs about <b>8,400 households per group</b>; +1 point needs about 33,300 per group. At 25% or 35%, +2 points needs about 7,500 or 9,000 per group.</td></tr>
<tr><td>Duration</td><td>About 2 weeks of enrolment (a full weekly cycle; the company added about 3.1 million new users in three quarters, per its Q2 FY27 shareholder letter), then a fixed 90-day observation window per household. No early stopping on peeks.</td></tr>
<tr><td>Read-outs</td><td>Pre-registered splits: service category of the anchor, city and climate zone, household type, first acquisition channel. Watch seasonality: a monsoon-month cohort sees different needs from a winter one.</td></tr>
<tr><td>Decision rule</td><td>Ship if the primary metric improves with significance and no guardrail worsens beyond its threshold. If engagement is high but re-booking does not move, the problem diagnosis is wrong, not the UI.</td></tr>
<tr><td>Risks to validity</td><td>Novelty effect (compare weeks 1–2 with weeks 3–12 of usage); spill-over between flatmates (household randomisation); supply limits capping bookings in B (track fill rate in both groups).</td></tr>
</table></section>

<section class="band"><h2>9. Public facts used (verified against filings)</h2>{markdown.markdown(FACTS.split('## 1. Facts table', 1)[1].split('## 2.', 1)[0], extensions=['tables'])}</section>
<section class="band"><h2>10. Community collection notes</h2>{markdown.markdown(COMM_NOTES.split('## Themes', 1)[0].split('## Counts by source', 1)[1], extensions=['tables'])}</section>
"""
    import re
    body = body.replace("<ol>\n<li><b>Corrected: Claude over-labelled", '<ol class="fixes">\n<li><b>Corrected: Claude over-labelled')
    body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    body = re.sub(r'<section class="band"><h2>(\d+)\. ', r'<section class="band" id="s\1"><h2><span class="num">\1</span><span>', body)
    body = re.sub(r'(<span class="num">\d+</span><span>.*?)</h2>', r'\1</span></h2>', body, flags=re.S)
    short = ["Sources and volume", "How the engine works", "Golden set", "Keyword layer vs Claude", "AI output corrected", "Customer survey",
             "Impact sizing", "A/B test plan", "Public facts", "Community notes"]
    toc = "".join(f'<a href="#s{i}"><b>{i}</b>{e(t)}</a>' for i, t in enumerate(short, 1))
    sv_p = ROOT / "research/survey/summary.json"
    sv_n = json.loads(sv_p.read_text())["n"] if sv_p.exists() else 0
    stats = f"""<div class="evstats"><div><b>{v['total_items']:,}</b><span>public reviews and posts analysed</span></div>
<div><b>{v['llm_labelled']:,}</b><span>store reviews labelled by Claude</span></div>
<div><b>{pct(S['return_agreement'])}</b><span>keyword layer agrees with Claude on return status</span></div>
<div><b>5</b><span>AI outputs rejected or corrected</span></div>
<div><b>{sv_n}</b><span>real customers surveyed</span></div></div>"""
    spy = """<script>const L=[...document.querySelectorAll('.toc a')],T=L.map(a=>document.querySelector(a.getAttribute('href')));
const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting)L.forEach((a,i)=>a.classList.toggle('on',T[i]===x.target))}),{rootMargin:'-20% 0px -70% 0px'});
T.forEach(t=>t&&io.observe(t));</script>"""
    body = (stats + '<div class="evbar"><span class="muted small">Ten parts. Use the list to jump.</span><a class="btn" href="AI_Evidence_Log.pdf">Download as one PDF</a></div>'
            + f'<div class="evlay"><nav class="toc" aria-label="Contents">{toc}</nav><div class="prose">{body}</div></div>' + spy)
    return page("AI evidence log", "Sources and volume, a hand-labelled golden set, AI agreement, and every place AI output was rejected or corrected.", body, here="evidence/")



def landing():
    body = """<section class="band" style="padding-top:0"><div class="cardgrid">
<a href="engine/"><span class="ci"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></span><h2>Discovery engine</h2><p>4,361 public reviews and posts, labelled by Claude, corrected for bias and compared, in six steps.</p></a>
<a href="mvp/"><span class="ci"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11l9-7 9 7M5 10v10h14V10M10 20v-5h4v5"/></svg></span><h2>Ghar Saathi, the MVP</h2><p>A step-by-step home-care companion: what is due, what to try first, who to call.</p></a>
<a href="evidence/"><span class="ci"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v16H4zM8 12l3 3 5-6"/></svg></span><h2>Evidence log</h2><p>Sources, the hand-labelled golden set, agreement rates and every AI output that was corrected.</p></a>
<a href="kit/"><span class="ci"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/></svg></span><h2>Interview and test kit</h2><p>Screener, discussion guide, note template and the MVP test script.</p></a>
</div></section>
<section class="band"><h2>The question</h2><p class="dek">Why do some customers book another home service within 90 days of a completed booking, while others do not, even after a good job? And what can the product change from the customer's side, without discounts, pricing or changes for professionals?</p></section>"""
    return page("Why good jobs don't turn into repeat customers", "A consumer-growth case study on home services in India, from public customer voice to a deployed MVP.", body, here="", root=True)


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    shutil.copytree(ROOT / "mvp", SITE / "mvp")
    shutil.copytree(ROOT / "engine/site", SITE / "engine")
    shutil.copy(ROOT / "engine/out/summary.json", SITE / "engine/summary.json")
    sv_path = ROOT / "research/survey/summary.json"
    if sv_path.exists():
        sv = json.loads(sv_path.read_text())
        ri = json.loads((ROOT / "deck/research_inputs.json").read_text())
        short = {"H1": "Next need is another category", "H2": "Whoever answers first gets the job", "H3": "Returners use UC for the whole home",
                 "H4": "Needs are handled reactively", "H5": "Nothing after the job keeps the link", "H6": "Good job, still no return"}
        sv["hypotheses"] = [{"short": short[k[:2]], "verdict": v, "note": ri.get("survey_notes", {}).get(k, "")}
                            for k, v in ri.get("survey_verdicts", {}).items()]
        for dest in (SITE / "engine/survey.json", ROOT / "engine/site/survey.json"):
            dest.write_text(json.dumps(sv, ensure_ascii=False, indent=1))
    (SITE / "evidence").mkdir()
    (SITE / "evidence/index.html").write_text(evidence())
    (SITE / "kit").mkdir()
    kit = markdown.markdown((ROOT / "research/interview_kit.md").read_text(), extensions=["tables"])
    kit = '<p class="note"><b>Short on time?</b> Use the <a href="../fast/">fast interview pack</a>: 15-minute calls, a one-page notes sheet and a 5-minute MVP test.</p>' + kit
    (SITE / "kit/index.html").write_text(page("Interview and test kit", "Method, screener, discussion guide, notes template, synthesis grid and MVP test script.", f'<section class="band prose">{kit}</section>', here="kit/"))
    (SITE / "fast").mkdir()
    fast = markdown.markdown((ROOT / "research/fast_interview_pack.md").read_text(), extensions=["tables", "fenced_code"])
    (SITE / "fast/index.html").write_text(page("Fast interview pack", "Half a day: 5 to 6 fifteen-minute calls, 3 MVP tests and the golden set, using people who already answered the survey.",
                                             f'<section class="band prose">{fast}</section>', here="kit/"))
    (SITE / "guide").mkdir()
    shutil.copy(ROOT / "research/Research_Guide.html", SITE / "guide/index.html")
    (SITE / "index.html").write_text(landing())
    (SITE / ".nojekyll").write_text("")
    import subprocess
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=8000", f"--print-to-pdf={SITE / 'evidence/AI_Evidence_Log.pdf'}", (SITE / "evidence/index.html").as_uri()],
                   check=True, capture_output=True)
    # Printed from a local file, so relative links become local paths. Point them at the public site.
    import fitz
    base = "https://aamirkn98-byte.github.io/home-rebooking-study/"
    pdf_path = SITE / "evidence/AI_Evidence_Log.pdf"
    doc = fitz.open(pdf_path)
    for pg in doc:
        for ln in pg.get_links():
            target = ln.get("uri") or ln.get("file") or ""
            if str(SITE) in target:
                rel = target.split(str(SITE), 1)[1].lstrip("/")
                ln["kind"], ln["uri"] = fitz.LINK_URI, base + rel
                ln.pop("file", None)
                pg.update_link(ln)
    tmp = pdf_path.with_suffix(".tmp.pdf")
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    tmp.replace(pdf_path)
    print("site built:", SITE)


if __name__ == "__main__":
    main()
