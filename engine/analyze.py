"""Stage 3 - Turn labels into comparable opportunity areas.

Steps
  1. Scope to the metric: drop InstaHelp-only items (excluded from the metric).
  2. Correct for sampling: the Claude-labelled sample over-weights signal-rich
     items (700 priority / 300 random). Each item gets weight = pool / sample.
  3. Correct for negativity bias: public reviews over-represent 1-star raters.
     Re-weight each store review by (share of that star in all Play ratings) /
     (share in our sample), using the public Play Store rating histogram.
  4. Score drivers: weighted reach, return-link (share of lapsed vs repeat
     among items mentioning the driver), customer-side controllability and
     whether it is in scope (no pricing / pro-management levers).
  5. Agreement of the rules layer with Claude labels (per driver).
Outputs out/summary.json (feeds the dashboard and the evidence log).
"""
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from codebook import DRIVERS

ROOT = Path(__file__).parent
OUT = ROOT / "out"


def split(s):
    return [x for x in str(s if isinstance(s, str) else "").split("|") if x]


def main():
    d = pd.read_csv(OUT / "labelled.csv")
    summary = {"volume": {}, "bias": {}, "drivers": [], "categories": {}, "agreement": [], "community": {}}

    summary["volume"]["by_source"] = d["source"].value_counts().to_dict()
    summary["volume"]["total_items"] = int(len(d))
    summary["volume"]["llm_labelled"] = int((d["has_llm"] & d["source"].isin(["play_store", "app_store"])).sum())

    # 1. scope
    cats = d["f_categories"].apply(split)
    insta_only = cats.apply(lambda c: c == ["instahelp"])
    summary["volume"]["instahelp_only_excluded"] = int(insta_only.sum())
    d = d[~insta_only].copy()

    # 2. sampling weights
    strata = pd.read_csv(ROOT / "data" / "llm_sample_strata.csv")
    s_map = dict(zip(strata["id"].astype(str), strata["stratum"]))
    pool_sizes = {"priority": 2182, "random": 2015}
    samp_sizes = strata["stratum"].value_counts().to_dict()
    d["stratum"] = d["id"].astype(str).map(s_map)
    d["w_sample"] = d["stratum"].map(lambda s: pool_sizes.get(s, 0) / samp_sizes.get(s, 1) if isinstance(s, str) else 1.0)

    # 3. negativity bias
    meta = json.loads((ROOT / "data" / "playstore_meta.json").read_text())
    hist = meta["histogram"]
    pop = {i + 1: hist[i] / sum(hist) for i in range(5)}
    store = d[d["rating"].notna()]
    samp = store["rating"].astype(int).value_counts(normalize=True).to_dict()
    w_star = {k: pop[k] / samp.get(k, 1) for k in pop}
    summary["bias"] = {
        "population_star_share": {k: round(v, 3) for k, v in pop.items()},
        "sample_star_share": {int(k): round(v, 3) for k, v in samp.items()},
        "star_weight": {k: round(v, 3) for k, v in w_star.items()},
        "note": "Play Store histogram of all ratings vs. our review sample; 1-star reviews are "
                "over-represented in text reviews and are down-weighted.",
    }
    d["w_star"] = d["rating"].map(lambda r: w_star.get(int(r), 1.0) if pd.notna(r) else 1.0)

    STORE = ["play_store", "app_store"]
    L = d[d["has_llm"] & d["source"].isin(STORE)].copy()
    L["w"] = L["w_sample"] * L["w_star"]
    L["drivers_l"] = L["l_drivers"].apply(split)
    tot_w = L["w"].sum()
    rep = L[L["l_return"] == "repeat"]
    lap_all = L[L["l_return"] == "lapsed"]
    # Audit (evidence log): ~half of Claude 'lapsed' labels were angry complaints with no
    # statement that the writer stopped. Strict group = Claude label AND an explicit stop phrase.
    STOP = (r"never (?:use|using|book|going|again|order)|last time|stopped|uninstall|delet|switch|won'?t use|will not use|"
            r"not using|glad i did|goodbye|other app|alternative|go for local|local (?:guy|worker|repair|vendor)|"
            r"no more|quit|done with|moved to|shifted to|instead")
    lap = lap_all[lap_all["text"].str.lower().str.contains(STOP, regex=True)]
    summary["lapsed_audit"] = {"claude_lapsed": int(len(lap_all)), "strict_lapsed": int(len(lap)),
                               "manual_check": "20 random Claude-lapsed items read by hand: 10 explicitly said they stopped or switched; 10 were complaints only"}

    for code, (label, controllable, desc) in DRIVERS.items():
        has = L["drivers_l"].apply(lambda x: code in x)
        n = int(has.sum())
        raw_share = n / len(L) if len(L) else 0
        w_share = L.loc[has, "w"].sum() / tot_w if tot_w else 0
        in_rep = rep["drivers_l"].apply(lambda x: code in x).mean() if len(rep) else 0
        in_lap = lap["drivers_l"].apply(lambda x: code in x).mean() if len(lap) else 0
        summary["drivers"].append({
            "code": code, "label": label, "customer_side": controllable, "desc": desc,
            "n": n, "raw_share": round(raw_share, 3), "weighted_share": round(w_share, 3),
            "share_in_repeat": round(float(in_rep), 3), "share_in_lapsed": round(float(in_lap), 3),
            "share_in_lapsed_loose": round(float(lap_all["drivers_l"].apply(lambda x: code in x).mean()), 3) if len(lap_all) else 0,
        })

    # stage mix (where in the journey public text sits)
    summary["stage_mix_raw"] = L["l_stage"].value_counts(normalize=True).round(3).to_dict()
    summary["return_mix_raw"] = L["l_return"].value_counts().to_dict()

    # categories within scope
    c = Counter(x for s in L["l_categories"] for x in split(s))
    summary["categories"] = dict(c.most_common())

    # 5. agreement rules vs Claude, per driver (Claude as reference)
    for code in DRIVERS:
        r = L["r_drivers"].apply(lambda s: code in split(s))
        l = L["drivers_l"].apply(lambda x: code in x)
        tp, fp, fn = int((r & l).sum()), int((r & ~l).sum()), int((~r & l).sum())
        summary["agreement"].append({
            "code": code, "llm_pos": int(l.sum()), "rules_pos": int(r.sum()),
            "precision": round(tp / (tp + fp), 2) if tp + fp else None,
            "recall": round(tp / (tp + fn), 2) if tp + fn else None,
        })
    ret_agree = (L["r_return"] == L["l_return"]).mean()
    summary["return_agreement"] = round(float(ret_agree), 3)

    # community layer (Reddit / forums): what people do at the next need
    comm = d[~d["source"].isin(STORE)].copy()
    if len(comm):
        comm["group"] = comm["source"].map(lambda s: "App Store India, older reviews curated for re-booking relevance"
                                            if str(s).startswith("App Store") else s)
        summary["community"]["n"] = int(len(comm))
        summary["community"]["by_source"] = comm["group"].value_counts().to_dict()
        summary["community"]["llm_labelled"] = int(comm["has_llm"].sum())
        cc = Counter(x for s in comm["f_drivers"] for x in split(s))
        summary["community"]["drivers"] = dict(cc.most_common())
        summary["community"]["stage_mix"] = comm.loc[comm["has_llm"], "l_stage"].value_counts(normalize=True).round(3).to_dict()
        summary["community"]["return_mix"] = comm.loc[comm["has_llm"], "l_return"].value_counts().to_dict()
        cl = comm[comm["has_llm"]]
        summary["community"]["split"] = {g: {"n": int((cl["l_return"] == g).sum()), **{c: round(float(cl.loc[cl["l_return"] == g, "l_drivers"].fillna("").str.contains(c).mean()), 3)
                                         for c in DRIVERS}} for g in ("repeat", "lapsed")}
        q = comm[comm["has_llm"] & comm["l_drivers"].fillna("").str.contains("D03|D04|D02|D01|D15|D13|D14")]
        summary["community"]["examples"] = [{"source": r.group, "drivers": r.l_drivers, "evidence": r.l_evidence}
                                            for r in q.itertuples() if isinstance(r.l_evidence, str) and r.l_evidence][:12]

    # 4b. opportunity areas = groups of drivers, compared on the same footing
    groups = [
        ("Next-need capture", ["D01_no_trigger", "D02_category_blindspot", "D04_local_network", "D03_direct_to_pro", "D15_planned_maintenance"],
         "Yes", "Rare in app reviews, frequent in community posts: the silent gap. Best fit for the constraints."),
        ("Relationship across categories", ["D12_habit_convenience", "D14_multi_category", "D13_favourite_pro"],
         "Yes", "What returners describe. It is an outcome to grow, not a cause on its own."),
        ("After-service confidence", ["D09_after_service_gap", "D08_upsell_parts"],
         "Partly (customer-side info only)", "High reach but mostly complaint-driven; a job card and re-do window awareness help."),
        ("Booking reliability", ["D07_availability", "D10_app_support"],
         "Mostly no (supply and ops)", "Loud, but largely InstaHelp and supply; not fixable from the customer side."),
        ("Price and pro quality", ["D05_price", "D06_pro_variance", "D11_trust_safety"],
         "No (pricing and pro management excluded)", "Out of scope by the brief."),
    ]
    comm_drv = summary.get("community", {}).get("drivers", {})
    opps = []
    for name, codes, scope, read in groups:
        has = L["drivers_l"].apply(lambda x: any(c in x for c in codes))
        opps.append({
            "name": name, "drivers": codes, "scope": scope, "read": read,
            "reach": round(L.loc[has, "w"].sum() / tot_w, 3),
            "in_repeat": round(float(rep["drivers_l"].apply(lambda x: any(c in x for c in codes)).mean()), 3),
            "in_lapsed": round(float(lap["drivers_l"].apply(lambda x: any(c in x for c in codes)).mean()), 3),
            "community": sum(comm_drv.get(c, 0) for c in codes),
        })
    summary["opportunities"] = opps
    summary["n_repeat"], summary["n_lapsed"] = int(len(rep)), int(len(lap))
    summary["source_names"] = {"play_store": "Google Play reviews (India, English, newest + most relevant)",
                               "app_store": "Apple App Store reviews (India, public RSS feed, newest 500)"}
    summary["volume"]["by_source"] = {**{k: v for k, v in summary["volume"]["by_source"].items() if k in STORE},
                                      **summary.get("community", {}).get("by_source", {})}
    summary["blocked_sources"] = ["Reddit (403 to scripts; workarounds not used)", "Quora (403)", "MouthShut (403)",
                                  "YouTube comments (need JS or a logged-in API)", "complaintboard.in (connection failed)"]
    summary["public_docs"] = [
        {"name": "Shareholder letter Q2 FY26", "url": "https://nsearchives.nseindia.com/corporate/URBANCO_01112025144033_shareholdersletterfinal.pdf"},
        {"name": "Shareholder letter Q3 FY26", "url": "https://nsearchives.nseindia.com/corporate/URBANCO_23012026153501_UC_Shareholders_Letter_23012026.pdf"},
        {"name": "Earnings call transcript Q3 FY26", "url": "https://bsmedia.business-standard.com/_media/bs/data/announcements/bse/31012026/303452a6-6035-4dc6-9e0f-5c9b5a0c31ad.pdf"},
        {"name": "Shareholder letter Q2 FY27", "url": "https://nsearchives.nseindia.com/corporate/URBANCO_16102026160706_Urban_Company_Shareholders_Letter_Q2_FY27.pdf"},
    ]
    summary["repo"] = "https://github.com/aamirkn98-byte/home-rebooking-study"

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps({k: summary[k] for k in ("volume", "stage_mix_raw", "return_agreement")}, indent=1))
    df = pd.DataFrame(summary["drivers"]).sort_values("weighted_share", ascending=False)
    print(df[["code", "n", "raw_share", "weighted_share", "share_in_repeat", "share_in_lapsed", "customer_side"]].to_string(index=False))
    print(pd.DataFrame(summary["agreement"]).to_string(index=False))


if __name__ == "__main__":
    main()
