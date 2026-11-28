---
name: radar-piete
description: Updates the "Radar Piețe" site in this repository (index.html, published by GitHub Pages at https://mmgl-x-news.github.io/radar-piete/), a Romanian-language summary of the market news posted on X by a list of Romanian accounts, plus a price ticker and a Fear & Greed gauge. Use it whenever the user asks, in any words, to refresh or update the radar or the news ("actualizează radarul", "fă refresh", "știrile noi", "update"), even if they don't name the skill.
---

# Radar Piețe (cloud run)

The user runs this from the Claude app on their phone, with no computer involved. They speak Romanian: write every message to them in Romanian, short and plain. **A request to refresh means: update only the news, the prices and Fear & Greed, then publish. The design is approved and must not change.** Don't ask design questions; don't ask for confirmation of the steps below.

## Files

| What | Where |
|---|---|
| The site (the only page; source of truth) | `index.html` (published from the `main` branch by GitHub Pages) |
| The news sources | `.claude/skills/radar-piete/sources.md` |
| X reader (logged out, headless Chromium) | `scripts/x_collect.py` |
| Prices + Fear & Greed | `scripts/preturi.py` |

## Steps

1. **Period:** the last 2 days including today, in Romanian time (UTC+2 in winter, UTC+3 in summer). Example: on Saturday 28 Nov the period is 27–28 Nov and `--since` is `2026-11-27T00:00+02:00`.
2. **Set up the X reader** (skip if already installed): `pip install playwright && python -m playwright install --with-deps chromium`.
3. **Collect:** `python3 scripts/x_collect.py --since <start> --out /tmp/x.json` (handles come from `sources.md`; it prints a line per account). It only reads public pages and never logs in. Logged out, X shows each account's latest few posts: when an account has `"maybe_incomplete": true`, older posts in the period may be missing; mention that in the account's `note` ("Pot lipsi postări mai vechi din perioadă"). If an account shows an `error`, retry it once; if it still fails, keep it with `days: []` and tell the user. Never ask the user for an X password or account, and don't use any other site or app for the news (no YouTube, Telegram, etc.).
4. **Write the news** into the `SOURCES` array in `index.html` (from the line `const SOURCES = [` to the line `const PERIOD = "…";`), following "Data" below. Skip reposts (`"repost": true`), promotions (discount codes, giveaways, affiliate links, prop-firm offers), posts for subscribers only, personal posts unrelated to markets, and short posts that make no sense without context; say in `note` what was skipped.
5. **Change the period** in three places: `const DAY_LABELS = ["27 nov", "28 nov"];`, `const PERIOD = "27–28 noiembrie";` and the eyebrow in the HTML `Rezumat · 27 – 28 noiembrie 2026`.
6. **Prices and Fear & Greed:** `python3 scripts/preturi.py` (it rewrites the ticker block and the `const FNG` line and prints any symbol it couldn't refresh).
7. **Check** that the page script still parses: `awk '/^<script>/{f=1;next}/^<\/script>/{f=0}f' index.html > /tmp/s.js && node --check /tmp/s.js`. Fix any syntax error before publishing.
8. **Publish:** commit only `index.html` with the message `Știri <perioada>` (for example `Știri 28–29 noiembrie`), ending with the attribution line the environment asks for, and push it to `main` (`git push origin HEAD:main`). GitHub Pages republishes in 1–2 minutes. If the push is refused because `main` moved, `git pull --rebase origin main`; if the other change is an older news update, keep your `index.html`; if it changed the design, keep its design and redo only your data. Never force-push.
9. **Verify:** after about 2 minutes, `curl -s https://mmgl-x-news.github.io/radar-piete/ | grep -o 'Rezumat · [^<]*'` must show the new period.
10. **Tell the user** in Romanian, in 3–5 lines: done (with the link), how many news items from how many sources, which sources had no posts, anything skipped or possibly missing, and any ticker symbol not refreshed.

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

## What the page does (don't change it)

One phone mock-up whose news list shows every item as a phone notification, all sources mixed in chronological order (oldest first by default), grouped by day; tapping one opens only that item; "Citește tot" opens all items with source filters. No source names or news counts on the home screen, no links to X in the news. A Fear & Greed gauge in the corner and a scrolling price ticker at the bottom. A disclaimer says the figures and opinions belong to the authors and nothing is investment advice.
