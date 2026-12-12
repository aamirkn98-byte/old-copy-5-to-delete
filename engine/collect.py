"""Stage 1 - Collect public customer feedback about Urban Company.

Sources (all public, no login, no Urban Company app/website scraping):
  * Google Play public reviews (google-play-scraper, package com.urbanclap.urbanclap)
  * Apple App Store public customer-review RSS feed (India storefront)
Community sources (Reddit, complaint forums) are collected separately into
data/community_voices.csv and merged in stage 2.

Output: data/raw_reviews.csv  (id, source, date, rating, text, thumbs)
"""
import csv
import json
import time
import urllib.request
from pathlib import Path

from google_play_scraper import Sort, reviews

DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)
PLAY_ID = "com.urbanclap.urbanclap"
APPSTORE_ID = "1032480595"


def play_reviews(target=4000):
    out, token = [], None
    # Pull newest reviews; Play returns up to ~200 per page.
    while len(out) < target:
        batch, token = reviews(PLAY_ID, lang="en", country="in", sort=Sort.NEWEST,
                               count=200, continuation_token=token)
        if not batch:
            break
        out.extend(batch)
        if token is None:
            break
        time.sleep(0.5)
    rows = []
    for r in out:
        rows.append({
            "id": "gp_" + r["reviewId"][:12],
            "source": "play_store",
            "date": r["at"].strftime("%Y-%m-%d"),
            "rating": r["score"],
            "text": (r["content"] or "").replace("\n", " ").strip(),
            "thumbs": r.get("thumbsUpCount", 0),
        })
    return rows


def appstore_reviews():
    rows = []
    for page in range(1, 11):  # feed exposes max 10 pages x 50
        url = (f"https://itunes.apple.com/in/rss/customerreviews/page={page}/"
               f"id={APPSTORE_ID}/sortby=mostrecent/json")
        try:
            with urllib.request.urlopen(url, timeout=20) as f:
                feed = json.load(f)["feed"]
        except Exception as e:  # noqa: BLE001
            print("appstore page", page, "failed:", e)
            break
        entries = feed.get("entry", [])
        if isinstance(entries, dict):
            entries = [entries]
        for e in entries:
            if "im:rating" not in e:
                continue
            text = (e["title"]["label"] + ". " + e["content"]["label"]).replace("\n", " ")
            rows.append({
                "id": "as_" + e["id"]["label"],
                "source": "app_store",
                "date": e["updated"]["label"][:10],
                "rating": int(e["im:rating"]["label"]),
                "text": text.strip(),
                "thumbs": int(e.get("im:voteCount", {}).get("label", 0) or 0),
            })
        time.sleep(0.5)
    return rows


if __name__ == "__main__":
    gp = play_reviews()
    print("play_store:", len(gp))
    ap = appstore_reviews()
    print("app_store:", len(ap))
    rows = gp + ap
    with open(DATA / "raw_reviews.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "source", "date", "rating", "text", "thumbs"])
        w.writeheader()
        w.writerows(rows)
    print("wrote", len(rows), "rows")
