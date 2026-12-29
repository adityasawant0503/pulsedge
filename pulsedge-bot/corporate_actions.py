"""Share splits, bonus issues and demergers: closing prices that can be compared across them.

After a 1:1 bonus a share trades at half its old price and nobody has lost anything, so a plain "since the news" figure
would show a 50% fall that never happened. adjusted() returns the closes with every price before such a date scaled down
to match. Where the ratio isn't known (NSE's notice is missing, or two happened on one day and only one was announced),
the earlier prices become None, so no percentage is ever worked out across it.

State: state/splits.json {symbol: {ex-date: factor}}; factor 2 = one old share became two, 0 = happened, ratio unknown.
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state", "splits.json")
EVENTS = os.path.normpath(os.path.join(HERE, "..", "pulsedge", "data", "events.json"))
CRASH, JUMP = 0.6, 1.9       # a day-to-day change beyond these is a change in the share itself, not in its value


def ratio(title):
    """How many shares one old share became, from an NSE ex-date title. None when it isn't a bonus or a split."""
    t = str(title or "").replace("\u20b9", " ")
    m = re.search(r"bonus\D{0,25}(\d+)\s*:\s*(\d+)", t, re.I)
    if m and int(m[2]):
        return (int(m[1]) + int(m[2])) / int(m[2])               # 1:1 = one new share for each one held
    m = re.search(r"(?:split|sub-?division).*?from\D{0,12}(\d+(?:\.\d+)?).*?to\D{0,12}(\d+(?:\.\d+)?)", t, re.I)
    if m and float(m[2]):
        return float(m[1]) / float(m[2])
    return None


def find(sessions, events):
    """{symbol: {date: factor}} seen in these closes. A known ratio counts only when the price moved to match it."""
    ex = {}
    for e in events:
        if e.get("k") == "ex" and e.get("s"):
            ex.setdefault(e["s"], []).append(e)
    out, last = {}, {}
    for day in sorted(sessions):
        for sym, px in sessions[day].items():
            if not px:
                continue
            was = last.get(sym)
            last[sym] = (day, px)
            if not was:
                continue
            move, f, other = px / was[1], 1.0, False
            for e in ex.get(sym, []):
                if was[0] < e["d"] <= day:
                    r = ratio(e.get("t"))
                    f *= r or 1
                    other = other or bool(re.search(r"demerger|scheme of arrangement|spin-?off", str(e.get("t")), re.I))
            if f != 1 and 0.75 <= move * f <= 1.25 and abs(math.log(move * f)) < abs(math.log(move)):
                out.setdefault(sym, {})[day] = round(f, 4)
            elif move < CRASH or move > JUMP or (other and move < 0.95):
                out.setdefault(sym, {})[day] = 0
    return out


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def refresh(sessions, dry=False):
    """Adds what today's closes and events show to state/splits.json (a known ratio is never replaced by "unknown")."""
    book = load(STATE, {})
    before = json.dumps(book, sort_keys=True)
    for sym, days in find(sessions, load(EVENTS, {}).get("events", [])).items():
        for d, f in days.items():
            if f or d not in book.get(sym, {}):
                book.setdefault(sym, {})[d] = f
    if not dry and json.dumps(book, sort_keys=True) != before:
        with open(STATE, "w", encoding="utf-8") as fh:
            json.dump(book, fh, indent=1, sort_keys=True)
            fh.write("\n")
    return book


def adjusted(sessions, book=None):
    """The closes with prices before each split or bonus put on today's footing; None where that can't be known."""
    book = load(STATE, {}) if book is None else book
    out = {d: dict(px) for d, px in sessions.items()}
    for sym, days in book.items():
        for ex_day, f in days.items():
            for d in out:
                if d < ex_day and out[d].get(sym):
                    out[d][sym] = round(out[d][sym] / f, 2) if f else None
    return out
