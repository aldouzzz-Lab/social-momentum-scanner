#!/usr/bin/env bash
# ============================================================
# run.sh  —  run the whole pipeline in one command
# ------------------------------------------------------------
# Steps:
#   1. Load config.env (optional — Reddit needs no key)
#   2. Fetch Reddit posts
#   3. Count + compute momentum -> data/briefing.md
#   4. Tell you to have an LLM analyze the briefing
#
# Usage:  bash run.sh
# ============================================================
set -u
cd "$(dirname "$0")"

# ---- 1. Load settings (optional) ----
# Reddit uses RSS and needs no key, so this runs fine with no config.env.
if [ -f config.env ]; then
  set -a; source config.env; set +a
fi

PY="$(command -v python3 || true)"
if [ -z "$PY" ]; then
  echo "x python3 not found. Install Python 3 first (see SETUP.md)."
  exit 1
fi

echo "> [1/2] Fetching Reddit (RSS, no key)..."
"$PY" scripts/fetch_reddit.py >/dev/null || {
  echo "x Could not fetch Reddit — most likely your IP (a VPN) is rate-limited."
  echo "  Try a normal residential network (see SETUP.md)."; exit 1; }

echo "> [2/2] Counting + building briefing..."
"$PY" scripts/build_watchlist.py >/dev/null || { echo "x Failed to build briefing."; exit 1; }

echo ""
echo "OK Done. Briefing is at: data/briefing.md"
echo ""
echo "Next (for your LLM):"
echo "  Tell your assistant:"
echo "  \"Read social-momentum-scanner/data/briefing.md and follow"
echo "   prompt/analyst-prompt.md to produce a watchlist report.\""
