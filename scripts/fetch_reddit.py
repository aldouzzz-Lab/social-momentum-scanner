#!/usr/bin/env python3
# ============================================================
# fetch_reddit.py  —  pull raw stock-discussion posts from Reddit
# ------------------------------------------------------------
# This script does one thing: grab the newest posts from several
# stock subreddits and record "who posted, when, and what they said"
# into a raw JSON file. All analysis happens in build_watchlist.py.
#
# Why RSS (not the official API):
#   Reddit's RSS feeds are free — no API key, no app registration,
#   no CAPTCHA. The official Data API requires registering an app,
#   and that step can loop forever on flagged/proxy IPs.
#
# Why a "multireddit" (sub1+sub2+... in one feed):
#   Fetching each subreddit as a separate request can trigger HTTP 429
#   (rate limit) on some IPs after the first request succeeds. A single
#   combined `r/a+b+c/new/.rss` feed covers every sub in ONE request,
#   which avoids the rate-limit cascade. Trade-off: ~100 newest posts
#   total across all subs (breadth over depth). The real signal is
#   run-over-run velocity, so consistent sampling matters more than volume.
#
# If even one request returns 403/429, your IP is being rate-limited
# (common on VPNs / datacenter IPs) — wait a few minutes or switch networks.
# ============================================================
import os
import sys
import json
import time
import html
import re
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

# Subreddits to scan. They are combined into ONE feed, so the number of
# subs does not change the request count. Edit this list freely.
SUBREDDITS = [
    "wallstreetbets", "stocks", "pennystocks",
    "options", "smallstreetbets", "StockMarket",
]

# Max posts for the combined feed (Reddit RSS caps around 100).
LIMIT = 100

USER_AGENT = "social-momentum-scanner/1.0 (personal stock research)"
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
ATOM = "{http://www.w3.org/2005/Atom}"  # RSS (Atom) XML namespace


def strip_html(raw):
    """RSS <content> is escaped HTML; turn it back into plain text."""
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fetch_multireddit():
    """Fetch the newest posts across all subreddits in a single request."""
    joined = "+".join(SUBREDDITS)
    url = f"https://www.reddit.com/r/{joined}/new/.rss?limit={LIMIT}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_bytes = resp.read()

    root = ET.fromstring(xml_bytes)
    records = []
    for entry in root.findall(f"{ATOM}entry"):
        title = (entry.findtext(f"{ATOM}title") or "").strip()
        content_raw = entry.findtext(f"{ATOM}content") or ""
        author_el = entry.find(f"{ATOM}author/{ATOM}name")
        author = author_el.text if author_el is not None else None
        updated = entry.findtext(f"{ATOM}updated") or ""
        entry_id = entry.findtext(f"{ATOM}id") or ""
        # Which sub a post came from lives in <category label="r/stocks">.
        cat_el = entry.find(f"{ATOM}category")
        sub = ""
        if cat_el is not None:
            sub = (cat_el.get("label") or cat_el.get("term") or "").lstrip("r/")
        text = (title + " " + strip_html(content_raw)).strip()
        records.append({
            "source": "reddit",
            "subreddit": sub,
            "id": entry_id,
            "author": author,
            "created_utc": updated,
            "text": text,
        })
    return records


def main():
    try:
        records = fetch_multireddit()
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            print(f"x Reddit blocked the request (HTTP {e.code}) — your IP "
                  "(often a VPN) is being rate-limited.", file=sys.stderr)
            print("  Wait a few minutes, or run from a normal residential network.",
                  file=sys.stderr)
            sys.exit(1)
        print(f"x Reddit returned HTTP {e.code}. Try again later or switch networks.",
              file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        # DNS failure / no network / connection refused / timeout — print a clean
        # message instead of a scary traceback.
        print(f"x Could not reach Reddit ({e.reason}). Check your connection and retry.",
              file=sys.stderr)
        sys.exit(1)
    except (ET.ParseError, TimeoutError, OSError) as e:
        print(f"x Reddit returned an invalid response or the connection failed ({e}). "
              "Switch networks or try again later.", file=sys.stderr)
        sys.exit(1)

    if not records:
        print("x Got 0 posts. Your IP may be blocked; try another network.",
              file=sys.stderr)
        sys.exit(1)

    subs = sorted({r["subreddit"] for r in records if r["subreddit"]})
    os.makedirs(DATA_DIR, exist_ok=True)
    ts = int(time.time())
    out_path = os.path.join(DATA_DIR, f"raw_reddit_{ts}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"OK Reddit: fetched {len(records)} posts covering {len(subs)} subs "
          f"({', '.join(subs)}) in one request", file=sys.stderr)
    print(out_path)


if __name__ == "__main__":
    main()
