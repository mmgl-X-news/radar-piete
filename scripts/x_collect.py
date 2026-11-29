#!/usr/bin/env python3
"""Collect recent posts from public X profiles without logging in (headless Chromium).

Logged out, X shows a profile's pinned post plus roughly its latest few posts, and full
status pages. That is enough for a 2-day news summary of accounts that post a few times a day;
busier accounts may lose their oldest posts in the period (the output says so).

Setup (once per machine/container):
    pip install playwright && python -m playwright install --with-deps chromium

Usage:
    python3 scripts/x_collect.py --since 2026-11-28T00:00+02:00 --until 2026-11-29T00:00+02:00 CryptoAici realdanielnita ...
    python3 scripts/x_collect.py --since 2026-11-28T00:00+02:00 --until 2026-11-29T00:00+02:00 --sources sources-ai.md
    (with no handles, reads them from .claude/skills/radar-piete/sources.md, or from the --sources file there)
Writes JSON to stdout (or --out file). Only reads public pages; never logs in.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

EPOCH = 1288834974657
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def when(status_id):
    return datetime.fromtimestamp(((int(status_id) >> 22) + EPOCH) / 1000, tz=timezone.utc)


def handles_from_sources(name="sources.md"):
    f = Path(__file__).resolve().parent.parent / ".claude/skills/radar-piete" / name
    return re.findall(r"^\| @(\w+) \|", f.read_text(encoding="utf-8"), re.M)


GRAB = """
() => [...document.querySelectorAll('article')].map(a => {
  const links = [...a.querySelectorAll('a')].map(x => x.getAttribute('href') || '');
  const l = links.find(h => /^\\/[^/]+\\/status\\/\\d+$/.test(h));
  return l ? { href: l, text: a.innerText } : null;
}).filter(Boolean)
"""

MAIN_TEXT = """
() => {
  const a = [...document.querySelectorAll('article')].find(x => /\\d{1,2}:\\d{2} [AP]M · /.test(x.innerText));
  return a ? a.innerText : null;
}
"""


def collect(page, handle, since, until=None):
    page.goto(f"https://x.com/{handle}", wait_until="domcontentloaded", timeout=45000)
    try:
        page.wait_for_selector("article", timeout=20000)
    except Exception:
        return {"handle": handle, "error": "no posts visible (blocked, login wall or empty)", "posts": []}
    seen = {}
    for _ in range(4):
        for item in page.evaluate(GRAB):
            seen[item["href"]] = item
        page.mouse.wheel(0, 2500)
        page.wait_for_timeout(1500)
    posts, oldest = [], None
    for href, item in seen.items():
        author, _, sid = href.strip("/").split("/")
        pinned = item["text"].lstrip().startswith("Pinned")
        t = when(sid)
        if not pinned:
            oldest = t if oldest is None or t < oldest else oldest
        if pinned or t < since or (until and t >= until):
            continue
        posts.append({"id": sid, "author": author, "repost": author.lower() != handle.lower(),
                      "utc": t.isoformat(timespec="minutes"), "preview": item["text"][:200]})
    posts.sort(key=lambda p: p["utc"], reverse=True)
    for p in posts:
        if p["repost"]:
            continue
        try:
            page.goto(f"https://x.com/{handle}/status/{p['id']}", wait_until="domcontentloaded", timeout=45000)
            page.wait_for_selector("article", timeout=20000)
            page.wait_for_timeout(800)
            p["text"] = page.evaluate(MAIN_TEXT)
        except Exception as e:
            p["text"] = None
            p["text_error"] = e.__class__.__name__
    return {
        "handle": handle,
        "oldest_seen_utc": oldest.isoformat(timespec="minutes") if oldest else None,
        # if even the oldest visible post is inside the period, older posts in the period may be missing
        "maybe_incomplete": bool(oldest and oldest >= since),
        "posts": posts,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", required=True, help="start of the period, ISO with offset")
    ap.add_argument("--until", help="end of the period (exclusive), ISO with offset; posts after it are left out")
    ap.add_argument("--out")
    ap.add_argument("--sources", default="sources.md", help="sources table in .claude/skills/radar-piete/ (sources-ai.md for the AI phone)")
    ap.add_argument("handles", nargs="*")
    args = ap.parse_args()
    since = datetime.fromisoformat(args.since).astimezone(timezone.utc)
    until = datetime.fromisoformat(args.until).astimezone(timezone.utc) if args.until else None
    handles = args.handles or handles_from_sources(args.sources)
    results = []
    with sync_playwright() as pw:
        # the full Chromium in new headless mode; the default headless shell gets an empty page from X
        try:
            browser = pw.chromium.launch(headless=True, channel="chromium")
        except Exception:
            # the installed Playwright may expect another Chromium build than the one preinstalled
            # (cloud images ship one under PLAYWRIGHT_BROWSERS_PATH, e.g. /opt/pw-browsers): use the newest found
            import glob, os
            base = os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")
            found = sorted(glob.glob(f"{base}/chromium-*/chrome-linux*/chrome") + glob.glob(f"{base}/chromium-*/chrome-win*/chrome.exe"))
            if not found:
                raise
            browser = pw.chromium.launch(headless=True, executable_path=found[-1], args=["--headless=new"])
        ctx = browser.new_context(user_agent=UA, locale="en-US", viewport={"width": 1280, "height": 2000})
        page = ctx.new_page()
        for h in handles:
            try:
                results.append(collect(page, h, since, until))
            except Exception as e:
                results.append({"handle": h, "error": f"{e.__class__.__name__}: {e}"[:300], "posts": []})
            print(f"{h}: {len(results[-1]['posts'])} posts" + (f" ({results[-1].get('error')})" if results[-1].get("error") else ""),
                  file=sys.stderr)
        browser.close()
    data = json.dumps(results, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(data, encoding="utf-8")
    else:
        print(data)


if __name__ == "__main__":
    main()
