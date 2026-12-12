"""Summarise the customer survey (n=12) into research/survey/summary.json.

The raw CSV stays private (gitignored); only these aggregates are published.
Data-quality rule: the form showed both "why did you book again" and "why did
you not" to everyone, so each is read only for the group it applies to.
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
COLS = ["ts", "age", "household", "manage", "first_cat", "discover", "why_uc", "bookings", "sat", "expect", "followup",
        "rebook90", "why_rebook", "why_not", "next_need_first", "challenge", "used_local", "history_useful", "reminders", "encourage"]

d = pd.read_csv(HERE / "responses.csv")
d.columns = COLS
yes, no = d[d.rebook90 == "Yes"], d[d.rebook90 == "No"]
REPAIR = {"Plumbing", "Electrical services", "Appliance repair"}
HEAVY = {"4–5", "6–10", "11–20", "More than 20"}


def counts(s):
    return {k: int(v) for k, v in s.value_counts().items()}


out = {
    "n": int(len(d)),
    "fielded": [d.ts.min()[:10], d.ts.max()[:10]],
    "satisfied": int(d.sat.isin(["Satisfied", "Extremely satisfied"]).sum()),
    "rebook": counts(d.rebook90),
    "no_n": int(len(no)), "yes_n": int(len(yes)),
    "no_satisfied": int(no.sat.isin(["Satisfied", "Extremely satisfied"]).sum()),
    "no_used_local": int((no.used_local != "No").sum()),
    "no_said_no_need": int((no.why_not == "No further service requirement").sum()),
    "no_next_local": int((no.next_need_first == "Contact a local professional").sum()),
    "no_next_uc": int((no.next_need_first == "Open Urban Company").sum()),
    "no_repair_first": int(no.first_cat.isin(REPAIR).sum()),
    "yes_heavy": int(yes.bookings.isin(HEAVY).sum()),
    "yes_next_uc": int((yes.next_need_first == "Open Urban Company").sum()),
    "reactive": int((d.manage == "Book only when something breaks or needs repair").sum()),
    "expected_something": int((d.expect != "Nothing specific").sum()),
    "got_followup": int(d.followup.str.startswith("Yes").sum()),
    "history_useful": int(d.history_useful.isin(["Very useful", "Somewhat useful"]).sum()),
    "reminders_yes": int(d.reminders.str.startswith("Yes").sum()),
    "next_need_by_group": {g: counts(x.next_need_first) for g, x in (("Booked again", yes), ("Did not", no))},
    "encourage": counts(d.encourage),
    "challenge": counts(d.challenge),
    "discover": counts(d.discover),
    "age": counts(d.age),
    "form_issue_rows": int(((d.rebook90 == "No") & d.why_rebook.notna()).sum()),
}
(HERE / "summary.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
print(json.dumps({k: v for k, v in out.items() if not isinstance(v, dict)}, ensure_ascii=False))
