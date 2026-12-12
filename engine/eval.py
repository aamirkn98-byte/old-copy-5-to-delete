"""Stage 4 - Validate the engine against a hand-labelled golden set.

Input:  data/golden_human.csv  (gid, human_return, human_drivers, ...)
        - export it from the golden-set labeller page, or fill
          data/golden_set_TO_LABEL.csv by hand and save it under that name.
        data/golden_ai.csv     (Claude labels for the same items)
Output: out/golden_eval.json + a per-item disagreement table on stdout.

Agreement measures
  * return signal: exact match rate
  * drivers: per-item Jaccard overlap, and exact-set match rate
  * rules layer is scored the same way, so you can see what the LLM adds
"""
import json
import sys
from pathlib import Path

import pandas as pd

from classify import rules_label

ROOT = Path(__file__).parent


def s(x):
    return set(v.strip() for v in str(x if isinstance(x, str) else "").replace(",", "|").split("|") if v.strip())


def jacc(a, b):
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def main():
    hp = ROOT / "data" / "golden_human.csv"
    if not hp.exists():
        sys.exit("data/golden_human.csv not found: label the golden set first.")
    h = pd.read_csv(hp)
    a = pd.read_csv(ROOT / "data" / "golden_ai.csv")
    m = a.merge(h[["gid", "human_return", "human_drivers"]], on="gid")
    rows = []
    for r in m.itertuples():
        rl = rules_label(r.text)
        H, A, R = s(r.human_drivers), s(r.l_drivers), s(rl["r_drivers"])
        rows.append({
            "gid": r.gid, "human_return": r.human_return, "ai_return": r.l_return, "rules_return": rl["r_return"],
            "human_drivers": "|".join(sorted(H)), "ai_drivers": "|".join(sorted(A)), "rules_drivers": "|".join(sorted(R)),
            "ai_return_ok": r.human_return == r.l_return, "rules_return_ok": r.human_return == rl["r_return"],
            "ai_jacc": jacc(H, A), "rules_jacc": jacc(H, R), "ai_exact": H == A, "rules_exact": H == R,
        })
    e = pd.DataFrame(rows)
    res = {
        "n": int(len(e)),
        "ai_return_agreement": round(e.ai_return_ok.mean(), 2),
        "rules_return_agreement": round(e.rules_return_ok.mean(), 2),
        "ai_driver_jaccard": round(e.ai_jacc.mean(), 2),
        "rules_driver_jaccard": round(e.rules_jacc.mean(), 2),
        "ai_driver_exact": round(e.ai_exact.mean(), 2),
        "rules_driver_exact": round(e.rules_exact.mean(), 2),
        "disagreements": e[(~e.ai_return_ok) | (e.ai_jacc < 1)].to_dict("records"),
    }
    (ROOT / "out" / "golden_eval.json").write_text(json.dumps(res, indent=2, default=str))
    print({k: v for k, v in res.items() if k != "disagreements"})
    print(e[["gid", "human_return", "ai_return", "human_drivers", "ai_drivers", "ai_jacc"]].to_string(index=False))


if __name__ == "__main__":
    main()
