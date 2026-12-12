"""Stage 2 - Label every feedback item with the codebook.

Two layers:
  * rules  - keyword codebook, runs offline on the full corpus (always)
  * llm    - Claude labels with the codebook prompt. Used when ANTHROPIC_API_KEY
             is set (live API) or when data/llm_labels.jsonl already exists
             (labels produced earlier with the same prompt).

Output: out/labelled.csv - one row per item with both layers and a final label
(final = llm where available, else rules).
"""
import csv
import json
import os
import re
from pathlib import Path

import pandas as pd

from codebook import CATEGORIES, CITIES, RETURN_RULES, RULES, llm_prompt

ROOT = Path(__file__).parent
DATA, OUT = ROOT / "data", ROOT / "out"
OUT.mkdir(exist_ok=True)
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")


def load_corpus():
    rev = pd.read_csv(DATA / "raw_reviews.csv")
    rev["city"] = ""
    rev["category_hint"] = ""
    frames = [rev]
    comm_path = DATA / "community_voices.csv"
    if comm_path.exists():
        c = pd.read_csv(comm_path)
        c = c.rename(columns={"category": "category_hint"})
        c["rating"] = None
        c["thumbs"] = 0
        frames.append(c[["id", "source", "date", "rating", "text", "thumbs", "city", "category_hint"]])
    df = pd.concat(frames, ignore_index=True)
    df["text"] = df["text"].fillna("").astype(str)
    df = df.drop_duplicates("text")
    # Substantive items only: one-word '5 star good' reviews carry no reason.
    df = df[df["text"].str.len() >= 40].reset_index(drop=True)
    return df


def _has(text, words):
    t = " " + text.lower() + " "
    return any(w in t for w in words)


def rules_label(text):
    t = text.lower()
    drivers = [k for k, words in RULES.items() if _has(t, words)]
    ret = "unknown"
    for k in ("lapsed", "repeat", "first"):
        if _has(t, RETURN_RULES[k]):
            ret = k
            break
    cats = [k for k, words in CATEGORIES.items() if _has(t, words)]
    city = next((c for c in CITIES if re.search(r"\b" + c + r"\b", t)), "")
    return {"r_return": ret, "r_drivers": "|".join(drivers), "r_categories": "|".join(cats), "r_city": city}


def call_claude(items):
    import anthropic  # only needed for the live layer
    client = anthropic.Anthropic()  # ANTHROPIC_API_KEY or `ant auth login`
    resp = client.messages.create(
        model=MODEL, max_tokens=16000, output_config={"effort": "low"},
        messages=[{"role": "user", "content": llm_prompt(items)}])
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text[text.index("["): text.rindex("]") + 1])


def llm_layer(df):
    path = DATA / "llm_labels.jsonl"
    labels = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                o = json.loads(line)
                labels[str(o["id"])] = o
    if os.environ.get("ANTHROPIC_API_KEY"):
        todo = [r for r in df.to_dict("records") if str(r["id"]) not in labels]
        with open(path, "a") as f:
            for i in range(0, len(todo), 25):
                for o in call_claude(todo[i:i + 25]):
                    labels[str(o["id"])] = o
                    f.write(json.dumps(o) + "\n")
                print("llm labelled", min(i + 25, len(todo)), "/", len(todo))
    return labels


def main():
    df = load_corpus()
    r = df["text"].apply(rules_label).apply(pd.Series)
    df = pd.concat([df, r], axis=1)
    labels = llm_layer(df)
    df["l_stage"] = df["id"].astype(str).map(lambda i: labels.get(i, {}).get("stage", ""))
    df["l_return"] = df["id"].astype(str).map(lambda i: labels.get(i, {}).get("return", ""))
    df["l_drivers"] = df["id"].astype(str).map(lambda i: "|".join(labels.get(i, {}).get("drivers", [])))
    df["l_categories"] = df["id"].astype(str).map(lambda i: "|".join(labels.get(i, {}).get("categories", [])))
    df["l_city"] = df["id"].astype(str).map(lambda i: labels.get(i, {}).get("city", "") or "")
    df["l_evidence"] = df["id"].astype(str).map(lambda i: labels.get(i, {}).get("evidence", ""))
    df["has_llm"] = df["id"].astype(str).isin(labels)
    for a in ("return", "drivers", "categories", "city"):
        df["f_" + a] = df["l_" + a].where(df["has_llm"], df["r_" + a])
    df.to_csv(OUT / "labelled.csv", index=False, quoting=csv.QUOTE_NONNUMERIC)
    print("items:", len(df), "| with llm labels:", int(df["has_llm"].sum()))


if __name__ == "__main__":
    main()
