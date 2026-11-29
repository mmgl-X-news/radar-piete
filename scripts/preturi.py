#!/usr/bin/env python3
"""Refresh the price ticker and the Fear & Greed gauge in index.html.

Crypto: Binance daily candle (change since 00:00 UTC, like TradingView); CHEX from Gate.io.
Stocks and indices: Yahoo Finance (change against the previous close).
Fear & Greed: alternative.me (crypto index).
Rewrites the block between /*MARKET-START*/ and /*MARKET-END*/ and the `const FNG = {...};` line.
A symbol that fails keeps its old value. Standard library only.

Usage: python3 scripts/preturi.py [path/to/index.html]
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

# (name shown, source, id at the source) - the user's 19 symbols, in their order
SYMBOLS = [
    ("BTCUSDT", "binance", "BTCUSDT"), ("ETHUSDT", "binance", "ETHUSDT"), ("CHEXUSDT", "gate", "CHEX_USDT"),
    ("ARBUSDT", "binance", "ARBUSDT"), ("LINKUSDT", "binance", "LINKUSDT"), ("HYPEUSDT", "binance", "HYPEUSDT"),
    ("AMD", "yahoo", "AMD"), ("SP500", "yahoo", "^GSPC"), ("MSFT", "yahoo", "MSFT"), ("ERO", "yahoo", "ERO.TO"),
    ("INOD", "yahoo", "INOD"), ("AMZN", "yahoo", "AMZN"), ("STRL", "yahoo", "STRL"), ("VRT", "yahoo", "VRT"),
    ("MU", "yahoo", "MU"), ("MRVL", "yahoo", "MRVL"), ("GOOGL", "yahoo", "GOOGL"), ("NVDA", "yahoo", "NVDA"),
    ("688825", "yahoo", "688825.SS"),
]
MONTHS = ["ian", "feb", "mar", "apr", "mai", "iun", "iul", "aug", "sep", "oct", "nov", "dec"]


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def quote(src, ident):
    """Return (last, reference) where reference is the day's open or the previous close."""
    if src == "binance":
        # api.binance.com refuses some regions (cloud servers in the US get HTTP 451);
        # data-api.binance.vision is Binance's public market-data mirror with the same data
        for host in ("api.binance.com", "data-api.binance.vision"):
            try:
                k = get_json(f"https://{host}/api/v3/klines?symbol={ident}&interval=1d&limit=1")
                return float(k[0][4]), float(k[0][1])
            except Exception:
                if host == "data-api.binance.vision":
                    raise
    if src == "gate":
        k = get_json(f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair={ident}&interval=1d&limit=1")
        return float(k[0][2]), float(k[0][5])
    if src == "yahoo":
        r = get_json("https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(ident) + "?range=1d&interval=1d")
        m = r["chart"]["result"][0]["meta"]
        return float(m["regularMarketPrice"]), float(m["chartPreviousClose"])
    raise ValueError(src)


def fmt_price(p, src):
    if src == "yahoo" or p >= 1000:
        d = 2
    elif p >= 1:
        d = 3
    elif p >= 0.01:
        d = 4
    else:
        d = 6
    return f"{p:.{d}f}"


def romania_now():
    now = datetime.now(timezone.utc)
    # EU summer time: last Sunday of March 01:00 UTC to last Sunday of October 01:00 UTC
    def last_sunday(month):
        d = datetime(now.year, month, 31, 1, tzinfo=timezone.utc)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    offset = 3 if last_sunday(3) <= now < last_sunday(10) else 2
    return now + timedelta(hours=offset)


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "index.html")
    html = path.read_text(encoding="utf-8")
    block = re.search(r"/\*MARKET-START\*/.*?/\*MARKET-END\*/", html, re.S)
    if not block:
        sys.exit(f"Missing /*MARKET-START*/ ... /*MARKET-END*/ block in {path}")
    old = {m.group(1): m.group(0) for m in re.finditer(r'\["([^"]+)", "[^"]*", -?[\d.]+\]', block.group(0))}

    lines, failed = [], []
    for name, src, ident in SYMBOLS:
        try:
            last, ref = quote(src, ident)
            pct = round((last / ref - 1) * 100, 2)
            lines.append(f'["{name}", "{fmt_price(last, src)}", {pct:.2f}]')
        except Exception as e:  # keep the old value
            failed.append(f"{name} ({e.__class__.__name__})")
            if name in old:
                lines.append(old[name])

    ro = romania_now()
    stamp = f"{ro.day} {MONTHS[ro.month - 1]}, {ro:%H:%M}"
    new_block = ("/*MARKET-START*/\nconst MARKET_TIME = \"" + stamp + "\";\nconst MARKET = [\n  "
                 + ",\n  ".join(lines) + "\n];\n/*MARKET-END*/")
    html = html[:block.start()] + new_block + html[block.end():]

    fng_msg = "Fear & Greed: unchanged (fetch failed)"
    try:
        d = get_json("https://api.alternative.me/fng/?limit=1")["data"][0]
        fng = f'const FNG = {{ value: {int(d["value"])}, label: "{d["value_classification"]}", date: "{ro.day} {MONTHS[ro.month - 1]}" }};'
        html, n = re.subn(r"const FNG = \{[^}]*\};", fng, html)
        fng_msg = f'Fear & Greed: {d["value"]} {d["value_classification"]}' if n else "Fear & Greed: line not found"
    except Exception as e:
        fng_msg += f" {e.__class__.__name__}"

    path.write_text(html, encoding="utf-8", newline="\n")
    print(f"Prices updated ({stamp}): {len(SYMBOLS) - len(failed)} of {len(SYMBOLS)}.")
    if failed:
        print("Kept old value for: " + ", ".join(failed))
    print(fng_msg)
    for line in lines:
        print("  " + line)


if __name__ == "__main__":
    main()
