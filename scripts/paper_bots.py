"""Boții paper care rulează în cloud (GitHub Actions), fără PC și fără chei API.

Simulează, lumânare de 4h cu lumânare, exact regulile din bot/backtest.py:
- semnalul se calculează la închiderea lumânării i și se execută la DESCHIDEREA lumânării i+1 (+ slippage);
- stop-loss-ul se verifică cu minimul lumânării; dacă prețul deschide sub stop, ieșirea e la deschidere;
- comision și slippage la fiecare tranzacție; risc 2% pe tranzacție, pauză după -3% într-o zi (UTC),
  oprire definitivă la -20% de la vârf.

Pentru că lucrează pe lumânări închise, rezultatul e același indiferent dacă scriptul rulează la 4 ore
sau o dată pe zi: fiecare tranzacție e simulată la ora lumânării ei. Bani simulați, prețuri reale (Binance).

Rulare:  python paper_bots.py [--state trading/stare.json] [--out trading/rezultate.js]
Doar biblioteca standard Python. Rulat zilnic de .github/workflows/paper-bots.yml.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request
from datetime import datetime, timedelta, timezone

TF_MS = 4 * 3_600_000
KLINE_URLS = ("https://data-api.binance.vision/api/v3/klines", "https://api.binance.com/api/v3/klines")
MIN_NOTIONAL = 5.0
DAYS_SHOWN = 7

STRAT = dict(ema_fast=20, ema_slow=50, ema_trend=200, atr_period=14, atr_stop_mult=2.0,
             ichi_tenkan=9, ichi_kijun=26, ichi_senkou=52)
RISK = dict(risk_per_trade_pct=2.0, max_position_pct=95.0, max_daily_loss_pct=3.0, max_drawdown_pct=20.0,
            fee_pct=0.1, slippage_pct=0.05)
START_USDT = 100.0
# Filtrul de regim (doar pentru boții cu "regime": True): cumpără doar dacă prețul graficului de semnal e peste
# media simplă pe 300 de lumânări de 4h (~50 de zile) și media e mai sus decât acum 30 de lumânări (5 zile).
# Identic cu regime_ma_bars = 300, regime_slope_bars = 30 din bot/config.py.
REGIME = dict(ma_bars=300, slope_bars=30)

# Boții (aceleași setări ca config.toml, config_ichi_eth.toml, config_ichi_btc.toml, config_ichi_eth_regim.toml, config_ichi_eth_eth_regim.toml din bot_binance).
# "test" = backtestul botului pe ~3 ani (9 ian. 2024 – 5 dec. 2026), doar ca reper.
BOTS = [
    {"id": "bot-trend-btc", "name": ["Trend", "BTC"], "full": "ema_trend · BTC", "strategy": "ema_trend",
     "symbol": "BTCUSDT", "signal": "BTCUSDT",
     "role": "Cumpără BTC când EMA 20 taie în sus EMA 50 și prețul e peste EMA 200; vinde la cross invers sau la stop.",
     "test": "+24% în ~3 ani, scădere maximă 15,2%"},
    {"id": "bot-ichi-eth", "name": ["Ichimoku", "ETH"], "full": "ema_ichi · BTC → ETH", "strategy": "ema_ichi",
     "symbol": "ETHUSDT", "signal": "BTCUSDT",
     "role": "Urmărește graficul BTC (ema_trend + preț deasupra norului Ichimoku) și tranzacționează ETH.",
     "test": "+63% în ~3 ani, scădere maximă 13,4%"},
    {"id": "bot-ichi-btc", "name": ["Ichimoku", "BTC"], "full": "ema_ichi · BTC", "strategy": "ema_ichi",
     "symbol": "BTCUSDT", "signal": "BTCUSDT",
     "role": "ema_trend pe BTC, dar cumpără doar dacă prețul e și deasupra norului Ichimoku.",
     "test": "+37% în ~3 ani, scădere maximă 11,7%"},
    {"id": "bot-ichi-eth-regim", "name": ["Ichimoku+regim", "ETH"], "full": "ema_ichi + regim · BTC → ETH",
     "strategy": "ema_ichi", "regime": True, "symbol": "ETHUSDT", "signal": "BTCUSDT",
     "role": "La fel ca Ichimoku ETH, dar cumpără doar dacă BTC e peste media pe ~50 de zile și media crește. "
             "Pornit pe 8 dec. 2026, ca să fie comparat cu Ichimoku ETH.",
     "test": "+60% în ~3 ani, scădere maximă 9,2%"},
    {"id": "bot-ichi-eth-eth-regim", "name": ["Ichimoku+regim", "ETH pe ETH"], "full": "ema_ichi + regim · ETH",
     "strategy": "ema_ichi", "regime": True, "symbol": "ETHUSDT", "signal": "ETHUSDT",
     "role": "Ca Ichimoku+regim ETH, dar totul pe graficul ETH: semnalul, norul Ichimoku și filtrul de regim "
             "(ETH peste media pe ~50 de zile, în creștere). Pornit pe 8 dec. 2026.",
     "test": "+21% în ~3 ani, scădere maximă 14,7%"},
]


# ---------------- indicatori (identici cu bot/indicators.py) ----------------
def ema(values, period):
    n = len(values)
    if n < period:
        return [None] * n
    k = 2 / (period + 1)
    out = [None] * (period - 1)
    prev = sum(values[:period]) / period
    out.append(prev)
    for v in values[period:]:
        prev = v * k + prev * (1 - k)
        out.append(prev)
    return out


def atr(highs, lows, closes, period):
    n = len(closes)
    if n < period:
        return [None] * n
    trs = [highs[0] - lows[0]] + [max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
                                  for i in range(1, n)]
    out = [None] * (period - 1)
    prev = sum(trs[:period]) / period
    out.append(prev)
    for tr in trs[period:]:
        prev = (prev * (period - 1) + tr) / period
        out.append(prev)
    return out


def sma(values, period):
    out = []
    for i in range(len(values)):
        w = values[i - period + 1:i + 1] if i >= period - 1 else []
        out.append(sum(w) / period if w and None not in w else None)
    return out


def ichimoku_top(highs, lows, tenkan, kijun, senkou):
    n = len(highs)

    def mid(p):
        return [(max(highs[i - p + 1:i + 1]) + min(lows[i - p + 1:i + 1])) / 2 if i >= p - 1 else None for i in range(n)]

    tk, kj, sb_raw = mid(tenkan), mid(kijun), mid(senkou)
    sa_raw = [None if a is None or b is None else (a + b) / 2 for a, b in zip(tk, kj)]
    sa = [sa_raw[i - kijun] if i >= kijun else None for i in range(n)]
    sb = [sb_raw[i - kijun] if i >= kijun else None for i in range(n)]
    return [None if a is None or b is None else max(a, b) for a, b in zip(sa, sb)]


def warmup(regime=False, s=STRAT):
    return max(s["ema_fast"], s["ema_slow"], s["ema_trend"], s["atr_period"], s["ichi_senkou"] + s["ichi_kijun"],
               REGIME["ma_bars"] + REGIME["slope_bars"] if regime else 0) + 2


def indicators(sig_c, trade_c, strategy, s=STRAT, regime=False):
    closes = [c[4] for c in sig_c]
    ind = {"close": closes, "fast": ema(closes, s["ema_fast"]), "slow": ema(closes, s["ema_slow"]),
           "trend": ema(closes, s["ema_trend"]),
           "atr": atr([c[2] for c in trade_c], [c[3] for c in trade_c], [c[4] for c in trade_c], s["atr_period"])}
    ind["top"] = (ichimoku_top([c[2] for c in sig_c], [c[3] for c in sig_c], s["ichi_tenkan"], s["ichi_kijun"],
                               s["ichi_senkou"]) if strategy == "ema_ichi" else None)
    ind["regime_ma"] = sma(closes, REGIME["ma_bars"]) if regime else None
    return ind


def regime_ok(ind, i):
    ma, j = ind["regime_ma"], i - REGIME["slope_bars"]
    return j >= 0 and ma[i] is not None and ma[j] is not None and ind["close"][i] > ma[i] and ma[i] > ma[j]


def signal(ind, i, in_pos, strategy, regime=False):
    """('buy' | 'sell' | 'hold', motiv). Folosește doar date până la lumânarea i inclusiv."""
    f, sl, tr = ind["fast"], ind["slow"], ind["trend"]
    if i < 1 or None in (f[i], sl[i], tr[i], f[i - 1], sl[i - 1]):
        return "hold", "date insuficiente"
    if in_pos:
        return ("sell", "EMA 20 a coborât sub EMA 50") if f[i] < sl[i] else ("hold", "trend încă în sus")
    if not (f[i - 1] <= sl[i - 1] and f[i] > sl[i] and ind["close"][i] > tr[i]):
        return "hold", "niciun semnal de intrare"
    reason = "EMA 20 a tăiat în sus EMA 50, preț peste EMA 200"
    if strategy == "ema_ichi":
        top = ind["top"][i]
        if top is None or ind["close"][i] <= top:
            return "hold", "semnal EMA, dar prețul nu e deasupra norului Ichimoku"
        reason += " și deasupra norului Ichimoku"
    if regime:
        if not regime_ok(ind, i):
            return "hold", "semnal, dar filtrul de regim nu permite (prețul e sub media pe ~50 de zile sau media nu crește)"
        reason += "; preț peste media pe ~50 de zile, în creștere"
    return "buy", reason


def position_size(equity, free_usdt, price, stop, r=RISK):
    if price <= 0 or stop <= 0 or stop >= price or equity <= 0:
        return 0.0
    loss = (price - stop) / price + 2 * r["fee_pct"] / 100 + 2 * r["slippage_pct"] / 100
    return max(min(equity * r["risk_per_trade_pct"] / 100 / loss, equity * r["max_position_pct"] / 100,
                   free_usdt * 0.98), 0.0)


# ---------------- simulare ----------------
def new_bot_state(last_ts):
    return {"usdt": START_USDT, "base": 0.0, "pos": None, "pending": None, "last_ts": last_ts,
            "peak": START_USDT, "max_dd": 0.0, "day": None, "day_start": None, "daily_halt_day": None,
            "halted": False, "halted_reason": "", "events": [], "equity": START_USDT}


def utc_day(ts):
    return datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m-%d")


def step(st, ind, sig_c, trade_c, i, strategy, r=RISK, regime=False):
    """Procesează lumânarea închisă i, exact ca bucla din bot/backtest.py."""
    fee, slip = r["fee_pct"] / 100, r["slippage_pct"] / 100
    ts, o, h, l, c = trade_c[i][:5]
    ev = st["events"]

    def close_pos(price, why, at_ts):
        fill = price * (1 - slip)
        st["usdt"] += st["base"] * fill * (1 - fee)
        pnl = st["usdt"] - st["pos"]["usdt_before"]
        ev.append({"ts": at_ts, "kind": why, "price": fill, "qty": st["base"], "entry": st["pos"]["entry"],
                   "pnl": pnl, "pnl_pct": pnl / st["pos"]["usdt_before"] * 100, "equity": st["usdt"]})
        st["base"], st["pos"] = 0.0, None

    p = st["pending"]
    st["pending"] = None
    if p and p["kind"] == "buy" and st["pos"] is None:
        fill = o * (1 + slip)
        if p["stop"] < fill and p["size"] <= st["usdt"]:
            before = st["usdt"]
            st["base"] = p["size"] * (1 - fee) / fill
            st["usdt"] -= p["size"]
            st["pos"] = {"ts": ts, "entry": fill, "stop": p["stop"], "usdt_before": before}
            ev.append({"ts": ts, "kind": "buy", "price": fill, "qty": st["base"], "size": p["size"], "stop": p["stop"],
                       "reason": p["reason"], "equity": before})
    elif p and p["kind"] == "sell" and st["pos"] is not None:
        close_pos(o, "sell", ts)
    if st["pos"] is not None and l <= st["pos"]["stop"]:
        close_pos(min(o, st["pos"]["stop"]), "stop", ts)

    equity = st["usdt"] + st["base"] * c
    st["equity"] = equity
    day = utc_day(ts)
    if st["day"] != day:
        st["day"], st["day_start"] = day, equity
    st["peak"] = max(st["peak"], equity)
    dd = (st["peak"] - equity) / st["peak"] * 100
    st["max_dd"] = max(st["max_dd"], dd)
    if dd >= r["max_drawdown_pct"]:
        st["halted"], st["halted_reason"] = True, f"scădere de {dd:.1f}% de la vârf (limita {r['max_drawdown_pct']:g}%)"
    if st["day_start"] and (st["day_start"] - equity) / st["day_start"] * 100 >= r["max_daily_loss_pct"]:
        st["daily_halt_day"] = day
    if st["halted"]:
        if st["pos"] is not None:
            close_pos(c, "halt", ts)
            st["equity"] = st["usdt"]
        ev.append({"ts": ts, "kind": "halted", "reason": st["halted_reason"], "equity": st["equity"]})
        return

    action, reason = signal(ind, i, st["pos"] is not None, strategy, regime)
    if action == "sell":
        st["pending"] = {"kind": "sell"}
    elif action == "buy" and st["daily_halt_day"] != day and st["pos"] is None:
        a = ind["atr"][i]
        stop = c - STRAT["atr_stop_mult"] * a if a else 0.0
        size = position_size(equity, st["usdt"], c, stop) if stop > 0 else 0.0
        if size >= MIN_NOTIONAL * 1.05:
            st["pending"] = {"kind": "buy", "size": size, "stop": stop, "reason": reason}


def advance(st, sig_c, trade_c, strategy, regime=False):
    """Procesează toate lumânările închise noi (după st['last_ts']). Listele trebuie aliniate."""
    w = warmup(regime)
    if st["halted"] or len(trade_c) < w:
        return 0
    ind = indicators(sig_c, trade_c, strategy, regime=regime)
    done = 0
    for i in range(w, len(trade_c)):
        if trade_c[i][0] <= st["last_ts"]:
            continue
        step(st, ind, sig_c, trade_c, i, strategy, regime=regime)
        st["last_ts"] = trade_c[i][0]
        done += 1
        if st["halted"]:
            break
    return done


def status_text(st, sig_c, trade_c, strategy, regime=False):
    """Ce „vede” botul la ultima lumânare închisă, în cuvinte simple."""
    ind = indicators(sig_c, trade_c, strategy, regime=regime)
    i = len(sig_c) - 1
    f, sl, tr, cl = ind["fast"][i], ind["slow"][i], ind["trend"][i], ind["close"][i]
    if None in (f, sl, tr):
        return "date insuficiente"
    parts = [f"EMA 20 {'peste' if f > sl else 'sub'} EMA 50", f"preț {'peste' if cl > tr else 'sub'} EMA 200"]
    if strategy == "ema_ichi" and ind["top"][i] is not None:
        parts.append(f"{'deasupra' if cl > ind['top'][i] else 'nu deasupra'} norului Ichimoku")
    if regime and ind["regime_ma"][i] is not None:
        parts.append(f"filtrul de regim {'permite' if regime_ok(ind, i) else 'nu permite'} cumpărări")
    if st["halted"]:
        return "Oprit definitiv: " + st["halted_reason"]
    if st["pos"]:
        return ", ".join(parts) + ". În poziție: iese când EMA 20 coboară sub EMA 50 sau la stop-loss."
    if st["pending"] and st["pending"]["kind"] == "buy":
        return ", ".join(parts) + ". Semnal de cumpărare: cumpără la deschiderea lumânării următoare."
    return ", ".join(parts) + ". Aștept un cross în sus al EMA 20 peste EMA 50."


# ---------------- date ----------------
def fetch_klines(symbol, limit=1000):
    last_err = None
    for base in KLINE_URLS:
        try:
            url = f"{base}?symbol={symbol}&interval=4h&limit={limit}"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "paper-bots"}), timeout=30) as r:
                rows = json.load(r)
            now = int(time.time() * 1000)
            return [[int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in rows if int(x[0]) + TF_MS <= now]
        except Exception as e:  # încearcă adresa următoare
            last_err = e
    raise RuntimeError(f"nu pot descărca lumânările {symbol}: {last_err}")


def align(a, b):
    common = {x[0] for x in a} & {x[0] for x in b}
    return [x for x in a if x[0] in common], [x for x in b if x[0] in common]


# ---------------- text pentru site ----------------
MONTHS = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie",
          "octombrie", "noiembrie", "decembrie"]
WEEKDAYS = ["Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă", "Duminică"]


def _last_sunday(year, month):
    d = datetime(year, month + 1, 1, tzinfo=timezone.utc) - timedelta(days=1) if month < 12 else datetime(year, 12, 31, tzinfo=timezone.utc)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def ro_time(ts):
    """Ora României (UTC+2 iarna, UTC+3 vara: ultima duminică din martie – ultima duminică din octombrie, 01:00 UTC)."""
    u = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
    start = _last_sunday(u.year, 3).replace(hour=1)
    end = _last_sunday(u.year, 10).replace(hour=1)
    return u + timedelta(hours=3 if start <= u < end else 2)


def ro_day(ts):
    d = ro_time(ts)
    return f"{WEEKDAYS[d.weekday()]}, {d.day} {MONTHS[d.month - 1]}"


def num(v, dec=2):
    s = f"{abs(v):,.{dec}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return ("−" if v < 0 else "") + s


def price_txt(p):
    return num(p, 2 if p >= 100 else 4)


def snowflake(ts, k=0):
    """ID în stilul X (timpul e codat în el), ca pagina să ordoneze notificările la fel ca știrile."""
    return str(((int(ts) - 1288834974657) << 22) + k)


def build_site_data(state, now_ms):
    sources = []
    cutoff = now_ms - DAYS_SHOWN * 86_400_000
    first_day_ts = None
    for k, b in enumerate(BOTS):
        st = state["bots"][b["id"]]
        coin = b["symbol"].replace("USDT", "")
        items = []
        # rapoartele fără nicio schimbare (același capital, aceeași poziție ca următorul) nu se mai afișează
        reports = [e for e in st["events"] if e["kind"] == "report"]
        same = {id(a) for a, z in zip(reports, reports[1:])
                if round(a["equity"], 2) == round(z["equity"], 2) and a["position"] == z["position"]}
        for j, e in enumerate(st["events"]):
            if e["ts"] < cutoff or id(e) in same:
                continue
            if e["kind"] == "buy":
                item = ("Cumpărare", f"A cumpărat {coin} la {price_txt(e['price'])}",
                        f"Poziție de {num(e['size'])} USDT ({num(e['size'] / e['equity'] * 100, 0)}% din capital), "
                        f"stop-loss la {price_txt(e['stop'])}. Motiv: {e['reason']}.")
            elif e["kind"] in ("sell", "stop", "halt"):
                why = {"sell": "semnal de ieșire (EMA 20 sub EMA 50)", "stop": "stop-loss atins",
                       "halt": "oprire la limita de scădere"}[e["kind"]]
                tag = "Stop-loss" if e["kind"] == "stop" else "Vânzare"
                item = (tag, f"A vândut {coin} la {price_txt(e['price'])} · {'+' if e['pnl'] >= 0 else ''}{num(e['pnl_pct'], 1)}%",
                        f"Cumpărat la {price_txt(e['entry'])}. Rezultat: {'+' if e['pnl'] >= 0 else ''}{num(e['pnl'])} USDT. "
                        f"Motiv: {why}. Capital după vânzare: {num(e['equity'])} USDT.")
            elif e["kind"] == "halted":
                item = ("Oprit", "Botul s-a oprit definitiv", f"Motiv: {e['reason']}. Repornește doar după ce verifici ce s-a întâmplat.")
            elif e["kind"] == "report":
                ch = (e["equity"] / START_USDT - 1) * 100
                item = ("Raport", f"Capital {num(e['equity'])} USDT · {'+' if ch >= 0 else ''}{num(ch)}%",
                        f"{e['position']} Prețul {coin}: {price_txt(e['price'])}. {e['status']}")
            else:
                continue
            t = ro_time(e["ts"])
            items.append((e["ts"], ro_day(e["ts"]), [f"{t.hour:02d}:{t.minute:02d}", item[0], item[1], item[2],
                                                     snowflake(e["ts"] + k, j % 4096)]))
            first_day_ts = min(first_day_ts or e["ts"], e["ts"])
        days = []
        for _, day, it in sorted(items, key=lambda x: x[0]):
            if days and days[-1][0] == day:
                days[-1][1].append(it)
            else:
                days.append([day, [it]])
        closed = [e for e in st["events"] if e["kind"] in ("sell", "stop", "halt")]
        wins = [e for e in closed if e["pnl"] > 0]
        ch = (st["equity"] / START_USDT - 1) * 100
        started = ro_time(state["started"])
        pos = st["pos"]
        brief = [f"Capital: {num(st['equity'])} USDT ({'+' if ch >= 0 else ''}{num(ch)}%), pornit cu {num(START_USDT, 0)} USDT "
                 f"pe {started.day} {MONTHS[started.month - 1]} {started.year}.",
                 (f"În poziție: cumpărat {coin} la {price_txt(pos['entry'])}, stop-loss la {price_txt(pos['stop'])}."
                  if pos else "Fără poziție deschisă acum."),
                 f"Tranzacții închise: {len(closed)}" + (f", {len(wins)} pe plus" if closed else "")
                 + f". Scădere maximă: {num(st['max_dd'], 1)}%.",
                 f"Reper din backtest: {b['test']}."]
        if st["halted"]:
            brief.insert(0, "OPRIT definitiv: " + st["halted_reason"] + ".")
        sources.append({"id": b["id"], "handle": "", "name": b["name"], "full": b["full"], "role": b["role"],
                        "brief": brief, "note": "Bani simulați (paper trading) pe prețuri reale de la Binance, "
                        "cu comision și slippage. Nimic de aici nu este o recomandare de investiții.",
                        "days": days})
    a = ro_time(first_day_ts or now_ms)
    z = ro_time(now_ms)
    if (a.day, a.month) == (z.day, z.month):
        period = f"{z.day} {MONTHS[z.month - 1]}"
    elif a.month == z.month:
        period = f"{a.day}–{z.day} {MONTHS[z.month - 1]}"
    else:
        period = f"{a.day} {MONTHS[a.month - 1][:3]} – {z.day} {MONTHS[z.month - 1][:3]}"
    return {"updated": f"{z.day} {MONTHS[z.month - 1][:3]}, {z.hour:02d}:{z.minute:02d}", "period": period, "sources": sources}


# ---------------- rulare ----------------
def run(state_path, out_path, fetch=fetch_klines, now_ms=None):
    now_ms = now_ms or int(time.time() * 1000)
    state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else None
    data = {s: fetch(s) for s in {b["symbol"] for b in BOTS} | {b["signal"] for b in BOTS}}
    if state is None:  # prima rulare: pornesc de la ultima lumânare închisă, fără nimic retroactiv
        last = min(data[s][-1][0] for s in data)
        state = {"version": 1, "started": now_ms, "bots": {b["id"]: new_bot_state(last) for b in BOTS}}
    for b in BOTS:
        st = state["bots"].setdefault(b["id"], new_bot_state(data[b["symbol"]][-1][0]))
        sig_c, trade_c = align(data[b["signal"]], data[b["symbol"]])
        n = advance(st, sig_c, trade_c, b["strategy"], b.get("regime", False))
        price = trade_c[-1][4]
        st["equity"] = st["usdt"] + st["base"] * price
        pos = st["pos"]
        position = (f"În poziție de la {price_txt(pos['entry'])}, stop-loss la {price_txt(pos['stop'])}." if pos
                    else "Fără poziție.")
        report = {"ts": now_ms, "kind": "report", "equity": st["equity"], "price": price, "position": position,
                  "status": status_text(st, sig_c, trade_c, b["strategy"], b.get("regime", False)), "candles": n}
        today = ro_day(now_ms)
        st["events"] = [e for e in st["events"] if not (e["kind"] == "report" and ro_day(e["ts"]) == today)] + [report]
        print(f"{b['full']:24s} lumânări noi: {n:3d}  capital: {st['equity']:8.2f}  {position}")
    os.makedirs(os.path.dirname(state_path) or ".", exist_ok=True)
    tmp = state_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, ensure_ascii=False)
    os.replace(tmp, state_path)
    site = build_site_data(state, now_ms)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("/* Generat automat de scripts/paper_bots.py. Nu edita de mână. */\nwindow.TRADING_DATA = "
                + json.dumps(site, ensure_ascii=False, indent=1) + ";\n")
    return state, site


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="trading/stare.json")
    ap.add_argument("--out", default="trading/rezultate.js")
    a = ap.parse_args()
    run(a.state, a.out)
