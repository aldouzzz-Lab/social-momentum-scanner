# Setup

Setup is minimal — Reddit uses free RSS feeds, so there are no keys to obtain.

## 1. Requirements

The only requirement is **Python 3** (standard library only — no `pip install`).

```bash
python3 --version
```

If it's missing:
- **macOS:** `xcode-select --install`, or `brew install python3`
- **Windows:** install from python.org (check "Add Python to PATH")
- **Linux:** use your package manager (e.g. `apt install python3`)

## 2. Reddit — nothing to do

Reddit data comes from public RSS feeds: no API key, no app, no CAPTCHA.

> **Your responsibility:** running this tool reads Reddit's public RSS feeds and
> is subject to Reddit's own User Agreement and rate limits, which may change or
> restrict access at any time without notice. You are responsible for your own
> compliance with Reddit's terms.

> **Note on VPNs / proxies:** Reddit rate-limits VPN and datacenter IPs. If you
> see `HTTP 429` or empty results, run from a normal residential network.

## 3. First run

```bash
bash run.sh
```

You should see something like:
```
> [1/2] Fetching Reddit (RSS, no key)...
OK Reddit: fetched 100 posts covering 6 subs (...)
> [2/2] Counting + building briefing...
OK Done. Briefing is at: data/briefing.md
```

Then open `data/briefing.md` — it should show a ranking table of tickers.
On the first run, the velocity column is blank ("building baseline") — that's
correct; it needs a few runs of history.

**To produce the report**, tell any LLM:
> "Read `data/briefing.md` and follow `prompt/analyst-prompt.md` to produce a
> watchlist report."

> **Security tip:** run that analysis in an LLM session **without file/shell
> access** — the briefing contains untrusted posts, and this way an injection
> attempt has nothing local to reach. The prompt already defends against this;
> this is a second layer.

## 4. Build history (so momentum works)

Momentum = this run's mentioners ÷ the trailing average, so it needs history.
Run `run.sh` **3+ times** (ideally spread out — e.g. pre-market, midday, close).
To automate, schedule it with `cron` (Linux/macOS) or Task Scheduler (Windows).

## Troubleshooting

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| Lots of `429` / no data | VPN / flagged IP | Run on a normal residential network |
| Ranking table often empty | Thin snapshot / niche newest posts | Run again later; momentum builds over time |
| Velocity always "-" | Not enough history | Normal — run 3+ times |
