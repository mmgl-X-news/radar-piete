#!/usr/bin/env python3
"""News data for the "News" and "Top AI news" phones, updated every 4 hours (since 6 Dec 2026).

The page keeps a rolling window: every run adds only the posts that appeared since the last run and drops
items older than KEEP_HOURS. The data sits in index.html as JSON, between /*NEWS-START*/ … /*NEWS-END*/
(NEWS_UPDATED, PERIOD, SOURCES) and /*AI-START*/ … /*AI-END*/ (AI_PERIOD, AI_SOURCES).

    python3 scripts/stiri.py window                  -> prints the --since / --until for x_collect.py
    python3 scripts/stiri.py new X.json AI.json      -> writes /tmp/nou.json (the temp folder): only the posts not yet on the page
    python3 scripts/stiri.py merge ADD.json          -> adds the summaries, drops old items, sets the times; rewrites index.html
    python3 scripts/stiri.py check                   -> checks the data blocks

ADD.json (written by the run, summaries in Romanian):
    {"x":  {"<source id>": {"items": [{"id": "<status id>", "tag": "Crypto", "title": "…", "desc": "…"}],
                             "brief": ["…"], "note": "…"}},
     "ai": {…}}
Time and day of each item come from its status id (Romanian time), so the run never writes them.
Standard library only.
"""
import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

PAGE = Path(os.environ.get("STIRI_PAGE") or Path(__file__).resolve().parent.parent / "index.html")
NOU = Path(tempfile.gettempdir()) / "nou.json"
KEEP_HOURS = 48          # items older than this leave the page
OVERLAP_MIN = 120        # each window starts this long before the previous run's end (duplicates are dropped by id)
FIRST_HOURS = 24         # window when the page has no previous run time (or it is older than KEEP_HOURS)
EPOCH = 1288834974657
WEEKDAYS = ["Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă", "Duminică"]
MONTHS = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august",
          "septembrie", "octombrie", "noiembrie", "decembrie"]
TAGS_X = {"Crypto", "Piață", "Companii", "Economie", "Opinie", "Politică", "Geopolitică", "Tehnologie", "Video", "Live", "IPO"}
TAGS_AI = {"Lansare", "Cercetare", "Securitate", "Tehnologie", "Produs", "Modele", "Demo", "Rezumat"}
PHONES = {"x": ("NEWS", "SOURCES", "PERIOD", TAGS_X), "ai": ("AI", "AI_SOURCES", "AI_PERIOD", TAGS_AI)}


def ms_of(status_id):
    return (int(status_id) >> 22) + EPOCH


def _last_sunday(year, month):
    d = datetime(year, month + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)   # last day of the month (March or October)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def ro_hours(ms):
    """Romanian offset: UTC+3 from the last Sunday of March to the last Sunday of October (01:00 UTC), else UTC+2."""
    u = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    start, end = _last_sunday(u.year, 3).replace(hour=1), _last_sunday(u.year, 10).replace(hour=1)
    return 3 if start <= u < end else 2


def ro_time(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc) + timedelta(hours=ro_hours(ms))


def iso_ro(ms):
    return ro_time(ms).strftime("%Y-%m-%dT%H:%M") + f"+0{ro_hours(ms)}:00"


def day_str(ms):
    d = ro_time(ms)
    return f"{WEEKDAYS[d.weekday()]}, {d.day} {MONTHS[d.month - 1]}"


def period_str(ms_list):
    """'6 decembrie', '5–6 decembrie', '30 noiembrie – 1 decembrie'."""
    if not ms_list:
        return ""
    a, b = ro_time(min(ms_list)), ro_time(max(ms_list))
    if a.date() == b.date():
        return f"{b.day} {MONTHS[b.month - 1]}"
    if a.month == b.month:
        return f"{a.day}–{b.day} {MONTHS[b.month - 1]}"
    return f"{a.day} {MONTHS[a.month - 1]} – {b.day} {MONTHS[b.month - 1]}"


# ---------- page blocks ----------

def read_page():
    return PAGE.read_text(encoding="utf-8")


def block(text, name):
    m = re.search(rf"/\*{name}-START\*/\n(.*?)/\*{name}-END\*/", text, re.S)
    if not m:
        sys.exit(f"EROARE: nu găsesc blocul /*{name}-START*/ … /*{name}-END*/ în index.html")
    return m


def js_value(src, var):
    m = re.search(rf"^const {var} = ", src, re.M)
    if not m:
        sys.exit(f"EROARE: lipsește const {var} în index.html")
    val, _ = json.JSONDecoder().raw_decode(src, m.end())
    return val


def load():
    text = read_page()
    news, ai = block(text, "NEWS").group(1), block(text, "AI").group(1)
    return text, {
        "updated": js_value(news, "NEWS_UPDATED"),
        "x": js_value(news, "SOURCES"),
        "ai": js_value(ai, "AI_SOURCES"),
    }


def dump_sources(sources):
    out = []
    for s in sources:
        out.append("  " + json.dumps(s, ensure_ascii=False))
    return "[\n" + ",\n".join(out) + "\n]"


def save(text, data):
    allms = lambda key: [ms_of(it[4]) for s in data[key] for _, items in s["days"] for it in items]
    news = (f"const NEWS_UPDATED = {data['updated']};\n"
            f"const PERIOD = {json.dumps(period_str(allms('x')), ensure_ascii=False)};\n"
            f"const SOURCES = {dump_sources(data['x'])};\n")
    ai = (f"const AI_PERIOD = {json.dumps(period_str(allms('ai')), ensure_ascii=False)};\n"
          f"const AI_SOURCES = {dump_sources(data['ai'])};\n")
    m = block(text, "NEWS")
    text = text[:m.start(1)] + news + text[m.end(1):]
    m = block(text, "AI")
    text = text[:m.start(1)] + ai + text[m.end(1):]
    PAGE.write_text(text, encoding="utf-8")


def items_of(source):
    """[(ms, [time, tag, title, desc, id]), …] of one source."""
    return [(ms_of(it[4]), it) for _, items in source["days"] for it in items]


def regroup(pairs):
    pairs = sorted(pairs, key=lambda p: p[0], reverse=True)
    days = []
    for ms, it in pairs:
        d = day_str(ms)
        it = [ro_time(ms).strftime("%H:%M")] + list(it[1:])
        if days and days[-1][0] == d:
            days[-1][1].append(it)
        else:
            days.append([d, [it]])
    return days


# ---------- commands ----------

def cmd_window():
    _, data = load()
    now = int(time.time() * 1000)
    last = data["updated"] or 0
    if now - last > KEEP_HOURS * 3600_000:
        since = now - FIRST_HOURS * 3600_000
    else:
        since = last - OVERLAP_MIN * 60_000
    print(json.dumps({"since": iso_ro(since), "until": iso_ro(now + 60_000)}))


def cmd_new(paths):
    _, data = load()
    on_page = {it[4] for key in ("x", "ai") for s in data[key] for _, items in s["days"] for it in items}
    out, lines = {}, []
    for key, path in zip(("x", "ai"), paths):
        by_handle = {s["handle"].lower(): s["id"] for s in data[key]}
        out[key] = {}
        for acc in json.loads(Path(path).read_text(encoding="utf-8")):
            sid = by_handle.get(acc["handle"].lower())
            if not sid:
                continue
            posts = [{"id": p["id"], "ora": ro_time(ms_of(p["id"])).strftime("%d.%m %H:%M"), "text": p.get("text") or p.get("preview")}
                     for p in acc.get("posts", []) if not p.get("repost") and p["id"] not in on_page]
            entry = {"posts": posts}
            if acc.get("error"):
                entry["error"] = acc["error"]
            if acc.get("maybe_incomplete"):
                entry["maybe_incomplete"] = True
            out[key][sid] = entry
            lines.append(f"{key}/{sid}: {len(posts)} noi" + (f" (eroare: {acc['error']})" if acc.get("error") else "")
                         + (" (pot lipsi postări mai vechi)" if acc.get("maybe_incomplete") else ""))
    NOU.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(lines))
    print(f"Scris {NOU}")


def cmd_merge(path):
    text, data = load()
    add = json.loads(Path(path).read_text(encoding="utf-8")) if path else {}
    now = int(time.time() * 1000)
    cutoff = now - KEEP_HOURS * 3600_000
    report = []
    for key in ("x", "ai"):
        tags = PHONES[key][3]
        by_id = {s["id"]: s for s in data[key]}
        for sid, upd in (add.get(key) or {}).items():
            if sid not in by_id:
                sys.exit(f"EROARE: sursa {key}/{sid} nu există pe pagină (vezi id-urile din sources*.md)")
            s = by_id[sid]
            pairs = {it[4]: (ms, it) for ms, it in items_of(s)}
            for it in upd.get("items", []):
                iid = str(it.get("id", ""))
                if not iid.isdigit():
                    sys.exit(f"EROARE: {key}/{sid}: id lipsă sau greșit: {iid!r}")
                for f in ("tag", "title", "desc"):
                    if not str(it.get(f, "")).strip():
                        sys.exit(f"EROARE: {key}/{sid}/{iid}: lipsește {f}")
                if it["tag"] not in tags:
                    sys.exit(f"EROARE: {key}/{sid}/{iid}: eticheta {it['tag']!r} nu e în lista {sorted(tags)}")
                ms = ms_of(iid)
                pairs[iid] = (ms, ["", it["tag"].strip(), it["title"].strip(), it["desc"].strip(), iid])
            s["days"] = regroup(pairs.values())
            if "brief" in upd:
                s["brief"] = [b for b in upd["brief"] if str(b).strip()]
            if "note" in upd:
                s["note"] = upd["note"]
        for s in data[key]:
            for old in ("tiles", "extraTile", "activity"):
                s.pop(old, None)
            kept = [(ms, it) for ms, it in items_of(s) if ms >= cutoff]
            dropped = len(items_of(s)) - len(kept)
            s["days"] = regroup(kept)
            if not kept:
                s["brief"], s["note"] = [], ""
            report.append(f"{key}/{s['id']}: {len(kept)} știri" + (f", {dropped} mai vechi de {KEEP_HOURS}h scoase" if dropped else ""))
    data["updated"] = now
    save(text, data)
    print("\n".join(report))
    print(f"Actualizat: {ro_time(now).strftime('%d.%m.%Y %H:%M')} (ora României)")


def cmd_check():
    _, data = load()
    assert isinstance(data["updated"], int), "NEWS_UPDATED trebuie să fie un număr (ms)"
    seen = set()
    for key in ("x", "ai"):
        for s in data[key]:
            for k in ("id", "handle", "name", "role", "brief", "note", "days"):
                assert k in s, f"{key}/{s.get('id')}: lipsește {k}"
            for d, items in s["days"]:
                for it in items:
                    assert len(it) == 5 and it[4].isdigit(), f"{key}/{s['id']}: știre greșită {it[:3]}"
                    assert day_str(ms_of(it[4])) == d, f"{key}/{s['id']}/{it[4]}: ziua nu se potrivește cu id-ul"
                    assert it[4] not in seen, f"știre dublată: {it[4]}"
                    seen.add(it[4])
    print(f"OK: {len(seen)} știri, actualizat {ro_time(data['updated']).strftime('%d.%m %H:%M')}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "window":
        cmd_window()
    elif a[0] == "new" and len(a) == 3:
        cmd_new(a[1:])
    elif a[0] == "merge":
        cmd_merge(a[1] if len(a) > 1 else None)
    elif a[0] == "check":
        cmd_check()
    else:
        sys.exit(__doc__)
