---
name: radar-piete
description: Updates, every 4 hours, the "Daily news" site (formerly "Radar Piețe") in this repository (index.html, published by GitHub Pages at https://mmgl-x-news.github.io/radar-piete/), a Romanian-language summary of news posted on X, on three phones - "News" (market news from Romanian accounts), "Top AI news" (AI companies and newsletters) and "Rezultate trading" (paper-trading bots, updated automatically by GitHub Actions) - plus a price ticker and a Fear & Greed gauge. Use it whenever the user asks, in any words, to refresh or update the radar, the site or the news ("actualizează radarul", "fă refresh", "știrile noi", "update"), even if they don't name the skill.
---

# Daily news (cloud run)

The user runs this from the Claude app on their phone, with no computer involved. They speak Romanian: write every message to them in Romanian, short and plain. **A request to refresh means: update the news on both phones, the prices and Fear & Greed, then publish. The design is approved and must not change.** Don't ask design questions; don't ask for confirmation of the steps below.

## Files

| What | Where |
|---|---|
| The site (the only page; source of truth) | `index.html` (published from the `main` branch by GitHub Pages) |
| The news sources, phone 1 "News" | `.claude/skills/radar-piete/sources.md` → `SOURCES` |
| The news sources, phone 2 "Top AI news" | `.claude/skills/radar-piete/sources-ai.md` → `AI_SOURCES` |
| X reader (logged out, headless Chromium) | `scripts/x_collect.py` |
| Prices + Fear & Greed | `scripts/preturi.py` |

## Steps (every 4 hours since 6 Dec 2026)

The user wants the news **as close to real time as possible**: the site is updated every 4 hours, and each run adds only the posts that appeared since the previous run. Items older than 48 hours leave the page by themselves. **Don't edit the news data by hand**: `scripts/stiri.py` reads and writes it (JSON between `/*NEWS-START*/` … `/*NEWS-END*/` and `/*AI-START*/` … `/*AI-END*/` in `index.html`) and computes each item's time and day from its status ID.

1. **Window:** `python3 scripts/stiri.py window` prints `{"since": …, "until": …}`: from shortly before the previous run to now (24 hours on a first run).
2. **Set up the X reader** (skip if already installed): `pip install playwright && python -m playwright install --with-deps chromium`. In the cloud image Playwright may be installed only for `/usr/bin/python3`; use that interpreter if `python3` can't import it. `x_collect.py` falls back to the Chromium preinstalled under `/opt/pw-browsers` if the expected build is missing. The environment's network must allow `x.com`, `*.x.com`, `*.twimg.com` (X) and `api.binance.com`, `data-api.binance.vision`, `api.gateio.ws`, `query1.finance.yahoo.com`, `api.alternative.me`, `mmgl-x-news.github.io` (prices, check); if a host answers with a proxy 403 (`CONNECT tunnel failed`), stop without publishing and say which host is blocked.
3. **Collect both phones** with the window from step 1: `python3 scripts/x_collect.py --since <since> --until <until> --out /tmp/x.json` (phone "News", handles from `sources.md`) and `python3 scripts/x_collect.py --since <since> --until <until> --sources sources-ai.md --out /tmp/ai.json` (phone "Top AI news"). It only reads public pages and never logs in. If an account shows an `error`, retry it once with its handle as argument. Never ask the user for an X password or account, and don't use any other site or app for the news (no YouTube, Telegram, etc.).
4. **Keep only what's new:** `python3 scripts/stiri.py new /tmp/x.json /tmp/ai.json` writes `/tmp/nou.json` with, per phone and source id, only the posts not already on the page (reposts left out), plus `error` / `maybe_incomplete` flags.
5. **Write the summaries** of those new posts into `/tmp/add.json` (format under "Data"). Skip promotions (discount codes, giveaways, affiliate links, prop-firm offers), posts for subscribers only, personal posts unrelated to markets, filler, and short posts that make no sense without context. For every source that gets new items, also give `brief` (3–4 short points covering all of that source's items now on the page, the older ones included: read them in `index.html`) and `note` (what was skipped; "Pot lipsi postări mai vechi" when `maybe_incomplete`). Leave out sources with nothing new. On quiet hours most sources have nothing new: that's normal, and `/tmp/add.json` can be `{}`.
6. **Merge:** `python3 scripts/stiri.py merge /tmp/add.json`. It adds the items, drops those older than 48 hours, sets `NEWS_UPDATED`, `PERIOD` and `AI_PERIOD`, and refuses bad input (missing fields, unknown tag or source): fix `/tmp/add.json` and run it again. Run it on every run, even with nothing new (`python3 scripts/stiri.py merge` with no file), so the update time and the 48-hour window move on.
7. **Prices and Fear & Greed:** `python3 scripts/preturi.py` (it rewrites the ticker block and the `const FNG` line and prints any symbol it couldn't refresh).
8. **Check:** `python3 scripts/stiri.py check`, then that the page script still parses: `awk '/^<script>/{f=1;next}/^<\/script>/{f=0}f' index.html > /tmp/s.js && node --check /tmp/s.js`. Fix any error before publishing.
9. **Publish:** commit only `index.html` (never `trading/`, `scripts/paper_bots.py` or the `/*TRADING-START*/` … `/*TRADING-END*/` block: phone 3 updates itself, see below) with the message `Știri <zi lună, oră>` (for example `Știri 6 dec, 12:00`), ending with the attribution line the environment asks for, and push it to `main` (`git push origin HEAD:main`). GitHub Pages republishes in 1–2 minutes. If the push is refused because `main` moved (the trading workflow also pushes every 4 hours), `git pull --rebase origin main` and push again; if `index.html` conflicts, keep your version (the other change can only be an older news run). Never force-push.
10. **Verify:** after about 2 minutes, `curl -s https://mmgl-x-news.github.io/radar-piete/ | grep -o 'const NEWS_UPDATED = [0-9]*'` must show the value now in `index.html`.
11. **Report** in Romanian, in 2–5 lines: done (with the link), how many new items on each phone and from which sources, anything skipped or possibly missing, any account with an error, any ticker symbol not refreshed.

## Data

`/tmp/add.json`, only sources with new posts (`x` = phone "News", ids from `sources.md`; `ai` = phone "Top AI news", ids from `sources-ai.md`):

```json
{
  "x":  {"cryptoaici": {"items": [{"id": "2129…", "tag": "Crypto", "title": "Titlu scurt", "desc": "Rezumat de 2–4 propoziții."}],
                        "brief": ["…", "…", "…"], "note": "A postat de 2 ori; sărită o reclamă."}},
  "ai": {"openai": {"items": […], "brief": […], "note": "…"}}
}
```

- `id` is the post's status ID from `/tmp/nou.json` (required; it gives the time, the day and the order on the page).
- **Tag**, one word. Phone "News": Crypto, Piață, Companii, Economie, Opinie, Politică, Geopolitică, Tehnologie, Video, Live, IPO (`Crypto`, `Opinie`, `IPO` shown in green). Phone "Top AI news": Lansare, Cercetare, Securitate, Tehnologie, Produs, Modele, Demo, Rezumat (`Lansare` in green). Follow the notes in `sources.md` and `sources-ai.md` (AI: keep launches, research, security, notable demos; skip ads, promo codes and filler).
- **Summaries in Romanian**, 2–4 sentences, written by you. **Never copy a post's full text** (it belongs to the author). Numbers exactly as the author gave them; don't add prices or compute figures they didn't give. Keep the author's caveats ("neconfirmat independent", "potrivit Bloomberg") and attribute opinions ("Daniel crede…"). Translate English posts.
- The page keeps all sources in the order of the sources files; a source with no items in the last 48 hours is hidden by the page itself. To add a source, add its row to the sources file and its object (`id`, `handle`, `name`, `role`, `brief: []`, `note: ""`, `days: []`) to the JSON array in `index.html`.

## Phone 3 "Rezultate trading" (automatic, don't edit by hand)

Since 5 Dec 2026 the page has a third phone with the results of three paper-trading bots (simulated money, real Binance prices). The GitHub Actions workflow `.github/workflows/paper-bots.yml` runs `scripts/paper_bots.py` every 4 hours, 10 minutes after each 4h candle closes (00:10, 04:10 … 20:10 UTC): it simulates every closed 4h candle since the last run and writes `trading/stare.json` (the bots' state) and `trading/rezultate.js` (`window.TRADING_DATA`, loaded by the page with `<script src="trading/rezultate.js">`). The page falls back to `TRADING_FALLBACK` (between `/*TRADING-START*/` and `/*TRADING-END*/`) only where that file can't load. A news run never touches any of this. If the user asks how the bots are doing, read `trading/rezultate.js`; never reset or edit `trading/stare.json` unless the user explicitly asks.

## What the page does (don't change it)

Title "Daily news". Three phone mock-ups stacked like the iPhone app switcher: the one in front is read, the ones behind peek out on the left, zoomed out and dimmed; tapping one (or swiping sideways) brings it to the front. Phone 1 is titled "News" (`SOURCES`, period `PERIOD`), phone 2 "Top AI news" (`AI_SOURCES`, period `AI_PERIOD`), phone 3 "Rezultate trading" (`TRADING`, see above). Each phone's list shows every item as a phone notification, all its sources mixed in chronological order (oldest first by default), grouped by day; tapping one opens only that item; "Citește tot" opens all that phone's items with source filters. No source names or news counts on the home screen, no links to X in the news. A Fear & Greed gauge in the corner and a scrolling price ticker at the bottom. A disclaimer says the figures and opinions belong to the authors and nothing is investment advice. On phones 1 and 2 an item the user opened or listened to to the end leaves the phone list (remembered on that device in `localStorage`, key `dn-seen`); "Citește tot" still shows it, dimmed. The home screen and the phone headers show the update time from `NEWS_UPDATED`. Phones "News" and "Top AI news" can be listened to: an "Ascultă" button next to "Citește tot" reads all that phone's items aloud in list order, and a speaker icon on each item (and "Ascultă știrea" in the single-item view) reads only that item. It uses the browser's Web Speech API with the device's Romanian voice, a female one when there is one; it needs no data and no step on a news run, just keep that code as it is.
