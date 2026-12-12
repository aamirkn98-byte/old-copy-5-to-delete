# What is done, and what the fellow must still do

Deadline: 13 December 2026, 3:59 PM IST.

## Done (live)

| Deliverable | Link |
|---|---|
| AI Discovery Engine | https://aamirkn98-byte.github.io/home-rebooking-study/engine/ |
| Deployed MVP (Ghar Saathi) | https://aamirkn98-byte.github.io/home-rebooking-study/mvp/ |
| AI Evidence Log | https://aamirkn98-byte.github.io/home-rebooking-study/evidence/ |
| Interview and test kit | https://aamirkn98-byte.github.io/home-rebooking-study/kit/ |
| Code | https://github.com/aamirkn98-byte/home-rebooking-study |
| Deck (draft PDF) | `deck/NL_UrbanCompany.pdf` |

## Must be done by the fellow (cannot be done for them)

These require real people or the fellow's own judgement. The deck shows a red **TO FILL** box wherever they are missing, so nothing unverified can be submitted by accident.

1. **Golden set (about 30 min).** Open the engine → Golden set tab. Label all 20 items yourself *before* looking at the AI labels, then click Submit. Download the CSV, save it as `engine/data/golden_human.csv`, and run `python engine/eval.py`. The evidence log and slide 3 then fill themselves in.
2. **5–6 interviews (Part 3).** Use the screener and guide in the kit. Quota: at least 3 people who did *not* book again within 90 days, more than one category, and a booking in the last 6 months. Record each person's total bookings. Do not collect screenshots, invoices, addresses or phone numbers.
3. **MVP tests with at least 3 users (Part 6).** Use the test script in the kit, on real tasks. Download each session log (AI settings → Download session log).
4. **Fill `deck/research_inputs.json`** with the real interview and test results (respondent table, verdict per hypothesis, 2–3 verbatim quotes, what the research challenged, test results, next-iteration changes). Then run `python deck/build_deck.py`.
5. **Revise slide 6 (problem definition) if interviews disagree with the engine.** Its root cause is the engine-derived hypothesis. If interviews point somewhere else, the problem statement must change, not the evidence.
6. **Read every slide and every page.** The fellow must be able to defend every claim in their own words.

## Before submitting

- The file is named `NL_UrbanCompany.pdf`. Change it if the program expects a different company tag.
- The fellow's name appears nowhere in the deck. Note that the live links use the GitHub account `aamirkn98-byte`. If that is a problem, fork the repo to the fellow's own GitHub account, enable Pages (Settings → Pages → main / docs), and update the links in `deck/research_inputs.json`.
- The minimum font size in the deck is 26px on a 1920×1080 frame.

## Optional but valuable: switch on AI for mentors (about 10 minutes)

Without this, testers see the built-in guide unless they paste their own Claude key. Follow `proxy/README.md`: deploy the Cloudflare Worker with a Gemini API key from aistudio.google.com/apikey, put the Worker URL in `mvp/config.js`, rebuild and push.

## Evidence log as one document

`docs/evidence/AI_Evidence_Log.pdf` (also linked from the evidence page). It regenerates on every `python build_site.py`. Upload it to Google Drive with "anyone with the link can view" if the form wants a document link.
