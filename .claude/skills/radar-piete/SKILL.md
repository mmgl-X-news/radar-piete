---
name: radar-piete
description: Updates the "Daily news" site (formerly "Radar Piețe") in this repository (index.html, published by GitHub Pages at https://mmgl-x-news.github.io/radar-piete/), a Romanian-language summary of news posted on X, on three phones - "News" (market news from Romanian accounts), "Top AI news" (AI companies and newsletters) and "Rezultate trading" (paper-trading bots, updated automatically by GitHub Actions) - plus a price ticker and a Fear & Greed gauge. Use it whenever the user asks, in any words, to refresh or update the radar, the site or the news ("actualizează radarul", "fă refresh", "știrile noi", "update"), even if they don't name the skill.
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

## Steps

1. **Period: the previous day only** (the site is called "Daily news"; the user's decision, 29 Nov 2026), from 00:00 to 24:00 Romanian time (UTC+2 in winter, UTC+3 in summer), for **both phones**. Example: on Monday 30 Nov the period is Sunday 29 Nov: `--since 2026-11-29T00:00+02:00 --until 2026-11-30T00:00+02:00`. Today's posts wait for tomorrow's run.
2. **Set up the X reader** (skip if already installed): `pip install playwright && python -m playwright install --with-deps chromium`. In the cloud image Playwright may be installed only for `/usr/bin/python3`; use that interpreter if `python3` can't import it. `x_collect.py` falls back to the Chromium preinstalled under `/opt/pw-browsers` if the expected build is missing. The environment's network must allow `x.com`, `*.x.com`, `*.twimg.com` (X) and `api.binance.com`, `data-api.binance.vision`, `api.gateio.ws`, `query1.finance.yahoo.com`, `api.alternative.me`, `mmgl-x-news.github.io` (prices, check); if a host answers with a proxy 403 (`CONNECT tunnel failed`), stop without publishing and say which host is blocked.
3. **Collect:** `python3 scripts/x_collect.py --since <start> --until <end> --out /tmp/x.json` (handles come from `sources.md`; it prints a line per account). It only reads public pages and never logs in. Logged out, X shows each account's latest few posts: when an account has `"maybe_incomplete": true`, older posts in the period may be missing; mention that in the account's `note` ("Pot lipsi postări mai vechi din perioadă"). If an account shows an `error`, retry it once; if it still fails, keep it with `days: []` and tell the user. Never ask the user for an X password or account, and don't use any other site or app for the news (no YouTube, Telegram, etc.).
4. **Write the news** into the `SOURCES` array in `index.html` (from the line `const SOURCES = [` to the line `const PERIOD = "…";`), following "Data" below. Skip reposts (`"repost": true`), promotions (discount codes, giveaways, affiliate links, prop-firm offers), posts for subscribers only, personal posts unrelated to markets, and short posts that make no sense without context; say in `note` what was skipped.
5. **Change the period** in three places: `const DAY_LABELS = ["29 nov"];`, `const PERIOD = "29 noiembrie";` and the eyebrow in the HTML `Rezumat · 29 noiembrie 2026` (one day; `activity` arrays then have one number).
5b. **Top AI news (second phone):** the same day. Collect with `python3 scripts/x_collect.py --since <start> --until <end> --sources sources-ai.md --out /tmp/ai.json`, then replace the `AI_SOURCES` array and `const AI_PERIOD = "29 noiembrie";` between the lines `/*AI-START*/` and `/*AI-END*/`, with the same data format and rules as `SOURCES` (follow the notes in `sources-ai.md`). Keep the important items: launches, research results, security, notable demos; skip ads, promo codes, reposts and filler. On quiet days (weekends, US holidays) the AI companies may post nothing: then all AI sources keep `days: []`, the phone shows "Nicio știre în …", and you say so in the report. Tags for this phone: Lansare, Cercetare, Securitate, Tehnologie, Produs, Modele, Demo, Rezumat (`Lansare` is shown in green).
6. **Prices and Fear & Greed:** `python3 scripts/preturi.py` (it rewrites the ticker block and the `const FNG` line and prints any symbol it couldn't refresh).
7. **Check** that the page script still parses: `awk '/^<script>/{f=1;next}/^<\/script>/{f=0}f' index.html > /tmp/s.js && node --check /tmp/s.js`. Fix any syntax error before publishing.
8. **Publish:** commit only `index.html` (never `trading/`, `scripts/paper_bots.py` or the `/*TRADING-START*/` … `/*TRADING-END*/` block: phone 3 updates itself, see below) with the message `Știri <perioada>` (for example `Știri 29 noiembrie`), ending with the attribution line the environment asks for, and push it to `main` (`git push origin HEAD:main`). GitHub Pages republishes in 1–2 minutes. If the push is refused because `main` moved, `git pull --rebase origin main`; if the other change is an older news update, keep your `index.html`; if it changed the design, keep its design and redo only your data. Never force-push.
9. **Verify:** after about 2 minutes, `curl -s https://mmgl-x-news.github.io/radar-piete/ | grep -o 'Rezumat · [^<]*'` must show the new period.
10. **Tell the user** in Romanian, in 3–6 lines: done (with the link), how many news items from how many sources on each phone (News and Top AI news), which sources had no posts, anything skipped or possibly missing, and any ticker symbol not refreshed.

## Data

```js
{
  id: "cryptoaici", handle: "CryptoAici", name: ["Crypto", "Aici"],
  role: "Știri din economie, crypto, bursă și geopolitică",
  tiles: [["5", "", "Postări", "doc"], ["4", "", "Teme", "grid"]],   // not shown; keep, with the post count
  extraTile: ["2", "/2", "Zile active", "cal"],                       // not shown; keep
  activity: [2, 3],                                                   // posts per day, in DAY_LABELS order; not shown
  brief: ["…", "…", "…"],                                             // 3–4 points for "Pe scurt"
  note: "A postat în ambele zile.",
  days: [["Sâmbătă, 28 noiembrie", [["09:45", "Crypto", "Titlu", "Rezumat de 2–4 propoziții.", "statusId"], …]],
         ["Vineri, 27 noiembrie", […]]]
}
```

- Keep **all 9 sources** in the order of `sources.md`. A source with no posts in the period stays with `days: []` and `activity` zeros; the page hides it by itself.
- **Every item needs its status ID** (the `id` from the collector): it sets the time order on the page.
- **Time** = Romanian local time of the post (from `utc` in the collector output, +2 or +3 h), `HH:MM`. Day strings exactly like `"Sâmbătă, 28 noiembrie"` (capitalised weekday, comma, day, month), identical across sources; inside a source, newest day first and newest item first.
- **Tag** (one word): Crypto, Piață, Companii, Economie, Opinie, Politică, Geopolitică, Tehnologie, Video, Live. `Crypto` and `Opinie` are shown in green.
- **Summaries in Romanian**, 2–4 sentences, written by you. **Never copy a post's full text** (it belongs to the author). Numbers exactly as the author gave them; don't add prices or compute figures they didn't give. Keep the author's caveats ("neconfirmat independent", "potrivit Bloomberg") and attribute opinions ("Daniel crede…"). Translate English posts.
- Strings use double quotes: escape `"` inside them, or use the Romanian quotes „…”.

## Phone 3 "Rezultate trading" (automatic, don't edit by hand)

Since 5 Dec 2026 the page has a third phone with the results of three paper-trading bots (simulated money, real Binance prices). The GitHub Actions workflow `.github/workflows/paper-bots.yml` runs `scripts/paper_bots.py` every day at 05:15 UTC: it simulates every closed 4h candle since the last run and writes `trading/stare.json` (the bots' state) and `trading/rezultate.js` (`window.TRADING_DATA`, loaded by the page with `<script src="trading/rezultate.js">`). The page falls back to `TRADING_FALLBACK` (between `/*TRADING-START*/` and `/*TRADING-END*/`) only where that file can't load. A news run never touches any of this. If the user asks how the bots are doing, read `trading/rezultate.js`; never reset or edit `trading/stare.json` unless the user explicitly asks.

## What the page does (don't change it)

Title "Daily news". Three phone mock-ups stacked like the iPhone app switcher: the one in front is read, the ones behind peek out on the left, zoomed out and dimmed; tapping one (or swiping sideways) brings it to the front. Phone 1 is titled "News" (`SOURCES`, period `PERIOD`), phone 2 "Top AI news" (`AI_SOURCES`, period `AI_PERIOD`), phone 3 "Rezultate trading" (`TRADING`, see above). Each phone's list shows every item as a phone notification, all its sources mixed in chronological order (oldest first by default), grouped by day; tapping one opens only that item; "Citește tot" opens all that phone's items with source filters. No source names or news counts on the home screen, no links to X in the news. A Fear & Greed gauge in the corner and a scrolling price ticker at the bottom. A disclaimer says the figures and opinions belong to the authors and nothing is investment advice. Phones "News" and "Top AI news" can be listened to: an "Ascultă" button next to "Citește tot" reads all that phone's items aloud in list order, and a speaker icon on each item (and "Ascultă știrea" in the single-item view) reads only that item. It uses the browser's Web Speech API with the device's Romanian voice, a female one when there is one; it needs no data and no step on a news run, just keep that code as it is.
