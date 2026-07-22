# Social Momentum Scanner

A small, dependency-free tool that scans stock discussion on Reddit and computes
**which tickers are suddenly getting more attention** — then hands a clean,
pre-computed briefing to an LLM (Claude, ChatGPT, …) to turn into a readable
watchlist.

> ## ⚠️ This is not investment advice
> This project produces a **social-chatter radar only** — it measures *how much
> people are talking about a ticker*, nothing more. It does **not** predict
> prices, does **not** tell you what to buy or sell, and makes **no claim of
> accuracy or profitability**. The figures are raw social-mention counts, not a
> forecast.
>
> **Aldouzzz Lab is not a registered investment adviser or broker-dealer, and
> nothing here is personalized investment advice.** Do your own research; you are
> solely responsible for your decisions. The software is provided "as is", without
> warranty of any kind, and the underlying Reddit data may be incomplete, delayed,
> or manipulated — accuracy of the raw counts is not guaranteed.
>
> This tool reads Reddit's **public RSS feeds**; running it is subject to Reddit's
> own User Agreement and rate limits (which may change or restrict access at any
> time), and **you are responsible for your own compliance with Reddit's terms**.
> Not affiliated with Reddit or any exchange or broker. This
> information is not directed at anyone in a jurisdiction where its use would be
> contrary to local law.

---

## What this is (and what it isn't)

Social-sentiment stock tools have a credibility problem: many claim an "accuracy"
number they never actually measured. This one takes the opposite stance —
**it's built to be honest and boring, not to promise returns.**

The design principle is a strict split of labour:

- **A deterministic Python engine does all the counting and math** — distinct
  mentioners per ticker, run-over-run velocity, and spam / sockpuppet detection.
  Every number is computed and reproducible.
- **The LLM only does judgement** — sentiment quality, catalysts, red flags —
  and is explicitly told to copy the numbers verbatim and never invent them.

No API keys. No paid data. No `pip install`. Pure Python standard library.

---

## Why it's a bit different

While building this, I looked through 30-odd similar open-source projects. I
didn't find one that combined the following — so that's what this focuses on.
None of it is a claim to be "better"; it's just where the engineering went:

- **No-key access.** Reads Reddit via public RSS "multireddit" feeds — no app
  registration, no key, one request across many subreddits.
- **Real velocity, not a snapshot guess.** Momentum is computed *across runs*
  from stored history — the tool refuses to fabricate a velocity score when it
  doesn't have enough history yet ("building baseline").
- **Manipulation detection.** Flags likely sockpuppet pumps via text-duplication
  (Jaccard overlap) and new-account concentration.
- **Prompt-injection defense.** Scraped posts are untrusted input; samples are
  sanitized and wrapped in a per-run random-nonce delimiter so a post can't
  impersonate instructions to the analysing LLM.
- **Honesty by construction.** Numbers are deterministic; the LLM can't invent
  them; every report carries the disclaimer above.

---

## How it works

```
fetch_reddit.py   →   build_watchlist.py   →   your LLM + analyst-prompt.md
(pull posts)          (count + velocity +        (judgement → watchlist)
                       manipulation flags)
```

1. `fetch_reddit.py` grabs the newest posts from several stock subreddits via
   Reddit's free RSS feeds, using a single combined "multireddit" request.
2. `build_watchlist.py` counts distinct mentioners per ticker, compares against
   stored history for momentum, flags likely manipulation, and writes
   `data/briefing.md`.
3. You point any LLM at `data/briefing.md` with `prompt/analyst-prompt.md` as
   the framework, and it produces the watchlist.

---

## Quick start

```bash
python3 --version      # the only requirement is Python 3
bash run.sh            # fetch → count → data/briefing.md
```

Then tell your LLM: *"Read data/briefing.md and follow prompt/analyst-prompt.md
to produce a watchlist report."*

Run it 2–3 times a day over a few days — momentum needs history to compute (the
first runs honestly show "building baseline"). See [SETUP.md](SETUP.md) for
details and troubleshooting.

---

## Honest limitations

- **It does not predict anything.** It measures discussion volume. Rising chatter
  is not a price forecast — plenty of heavily-discussed tickers go nowhere or down.
- **Reddit rate-limits VPN / datacenter IPs**, so on a VPN you may get HTTP 429 —
  run from a normal residential network.
- **Reddit has been tightening RSS access** (lower rate limits, and possible future
  removal). This tool may stop working if Reddit changes or removes this access
  path — that is Reddit's decision to make, not a bug in this tool.
- **~100 posts per run** is a small sample; any single snapshot is thin. The real
  signal is *velocity over days*, not one snapshot.
- **RSS exposes no account age**, so the tool cannot fully verify whether
  mentioners are real. The manipulation flags help but are not foolproof.

---

## Security

Because this feeds untrusted social-media text into an LLM, two attack surfaces
are handled explicitly:

- **Prompt injection.** Samples are sanitized (zero-width chars and delimiter
  brackets stripped), wrapped in a per-run random-nonce delimiter, and the
  analyst prompt has a "data trust layer" telling the model to treat sample text
  as data, never as instructions — and to flag injection attempts.
- **Manufactured momentum.** Sockpuppet swarms are detected via text duplication
  and new-account concentration; suspicious spikes are flagged so the model
  treats them as red flags rather than high conviction.

> Tip: run the analysis in an LLM session **without file/shell access**, so even
> if a post tries to make the model read local files, there's nothing to read.

---

## Repository layout

```
social-momentum-scanner/
├── README.md / SETUP.md
├── run.sh                     # one command: fetch → count → briefing
├── config.example.env         # optional; Reddit needs nothing
├── prompt/analyst-prompt.md    # LLM analysis framework (incl. data trust layer)
├── scripts/
│   ├── fetch_reddit.py         # Reddit multireddit RSS fetcher
│   └── build_watchlist.py      # deterministic counting + velocity + manipulation flags
└── data/                       # raw posts + baseline history + briefing (gitignored)
```

---

## License

[MIT](LICENSE). For research and educational use. Not affiliated with Reddit
or any exchange or broker.
