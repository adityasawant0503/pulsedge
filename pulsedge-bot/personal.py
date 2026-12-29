#!/usr/bin/env python3
"""Data for the personal pages (my-page.html, client-book.html): pulsedge/data/stocks.json.

For every Nifty 500 company: its closing prices on the sessions we hold (adjusted for splits and bonuses, see
corporate_actions.py), and its stories from the last DAYS days. No client data is read or written here: the page matches
a client's shares against this file in the client's own browser.

The stories are facts, not calls: no Act or Watch labels, no arrows, and an explanation that reads like advice is left out.

  python personal.py [--dry-run] [--force]
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corporate_actions as ca  # noqa: E402
import monthly_report as mr  # noqa: E402
from companies import match_tickers, plain, wrong_tags  # noqa: E402
from news_pipeline import load_universe  # noqa: E402

OUT = os.path.join(mr.DATA, "stocks.json")
DAYS = 40             # a little over a month, so a monthly call never misses the start of it
PER_STOCK = 12
BIG = 70              # impact from here is shown as big news
# a story about more companies than this is a round-up, not news on one of them
MAX_NAMES = 3
EVERY_HOURS = 2       # new stories wait this long, so the file isn't committed every few minutes; new closes don't wait
# wording that tells a reader what to do or what a price will do
ADVICE = re.compile(r"attractive|undervalued|overvalued|upside|downside|\bbuy(?:ing|ers)?\b(?! back)|\bsell(?:ing)?\b|should|lift the (?:stock|share)|"
                    r"(?:push|raise|boost|lower|lift|hurt|drag|pressur)\w* (?:the |its |their )?(?:stock|share)s?(?: price)?|good time|expect the stock|rally|re-?rat|"
                    r"bullish|bearish|(?:share|stock)(?:'s)? (?:price|value)|valuable|shareholders may|worth checking|watch the|more appealing", re.I)
COMMON = {"indian", "india", "national", "general", "global", "solar", "bank", "state", "tata", "bajaj", "adani", "reliance", "aditya",
          "godrej", "mahindra", "hindustan", "bharat", "steel", "power", "coal", "life", "central", "united", "star", "jindal", "birla", "page"}
ROUNDUP = re.compile(r"do you own|buy,? sell|experts?\W? views?|top (?:loser|gainer)|driving the stock|stocks? (?:in focus|to watch|hitting|that)|top \d+|among \d+ stocks|\b\d+ stocks\b|opportunity to|52-week|vwap|"
                     r"rally potential|buy or|brokerage|price target|target price|stock (?:rallies|soars|jumps) \d+% in \d+|record high|\bpicks\b|"
                     r"\b(?:MF|mutual fund) - |interval fund|\bbuy\?|(?:shares?|stock) (?:falls?|fell|drops?|gains?|rises?) \d+% in|"
                     r"nifty (?:bias|today|prediction)|^[^:]*(?:limited|ltd)\.?$", re.I)
FILING = re.compile(r"^[^:]{3,60}:\s*(?:general updates?|updates?|disclosure|intimation|copy of newspaper|trading window|certificate|"
                    r"analysts?/institutional|loss of share|esop|allotment of (?:esop|equity shares under|securities)|outcome of board meeting|"
                    r"the disclosure under|change in (?:senior )?management|resignation|cessation|.{0,60}(?:has )+submitted to the exchange)", re.I)


CATEGORY = re.compile(r"^[^:]{3,80}:\s*(?:acquisition|credit rating|disruption of|bagging|press release|action\(s\)|memorandum of|incorporation|"
                      r"sale of|scheme of|amalgamation|agreement|updates?|commissioning)[^:;,0-9\u20b9]{0,70}$", re.I)


def stories(today):
    """The month files' stories since DAYS ago, newest first, each once."""
    start = (today - timedelta(days=DAYS)).isoformat()
    folder = os.path.join(mr.DATA, "newscal")
    items = []
    for f in sorted(os.listdir(folder)):
        if re.fullmatch(r"\d{4}-\d\d\.json", f) and f[:7] >= start[:7]:
            items += (mr.load(os.path.join(folder, f), {}) or {}).get("items", [])
    return sorted((r for r in items if r["t"][:10] >= start and r["s"]), key=lambda r: r["t"], reverse=True)


def named(h, sym, name):
    """Does the headline itself name this company? On someone's own page a story that doesn't is worse than a missing one."""
    words = f" {plain(h)} "
    first = plain(name).split()[0]
    return f" {plain(sym)} " in words or (len(first) > 3 and first not in COMMON and f" {first} " in words)


PRESS = re.compile(r"^.*?press release dated [A-Za-z0-9 ]+,? \d{4},? (?:titled|regarding|on|about)\s*[\"\u201c']*\s*(.{20,})$", re.I)
CRASH = re.compile(r"crash|plunge|tank|tumble|nosediv|(?:fall|fell|drop|down|slump)\w* (?:by )?\d\d", re.I)


def tidy(r, names, universe, splits):
    h = re.sub(r"\s+", " ", r["h"]).strip(" '")
    m = PRESS.match(h)
    if m:
        h = m.group(1).rstrip(" .\"\u201d'")
    for s in r["s"]:                       # "Did X shares crash 50%?" on the day of a bonus issue: nobody lost anything
        if CRASH.search(h) and any(abs((datetime.fromisoformat(d) - datetime.fromisoformat(r["t"])).days) <= 4 for d in splits.get(s, {})):
            return None
    r = {**r, "s": [s for s in r["s"] if s not in set(wrong_tags(h, r["s"], universe) or [])]}
    h = re.sub(r"\s*\((?:sub-?para|para|schedule|regulation)[^)]*\)|\s*\(\s*[A-Z&-]{3,14}\s*\)\s*$|:\s*(?:et|et now|cnbc|sources)\s*$", "", h, flags=re.I).strip()
    hits = match_tickers(h, universe)
    r["s"] = [s for s in r["s"] if s in hits or named(h, s, names.get(s, s))]
    if not r["s"] or len(r["s"]) > MAX_NAMES or mr.TIPS.search(h) or ROUNDUP.search(h) or FILING.search(h) or len(h) < 24:
        return None
    if any(h.lower().rstrip(".") == n.lower().rstrip(".") for n in (names.get(s, "") for s in r["s"])):
        return None                                                    # only the company's name: nothing to read
    why = r.get("w", "")
    out = {"t": r["t"], "h": h, "s": r["s"], "src": r["src"], "u": r["u"]}
    if why and not ADVICE.search(why):
        out["w"] = why
    elif CATEGORY.match(h):
        return None                                                    # NSE's label for the filing, with nothing in it
    if r["v"] == "a" or r.get("m", 0) >= BIG:
        out["b"] = 1
    out["m"] = r.get("m", 0)
    return out


def build():
    today = datetime.now(mr.IST).date()
    closes = ca.adjusted(mr.load(os.path.join(HERE, "state", "closes.json"), {}).get("sessions", {}))
    uni = mr.load(os.path.join(mr.DATA, "universe.json"), {}).get("stocks", [])
    flows = mr.load(os.path.join(mr.DATA, "flows.json"), {}).get("index_history") or {}
    names = {s["symbol"]: s["name"] for s in uni}
    days = sorted(closes)[-64:]                                        # about three months
    nifty = [((flows.get(d) or {}).get("Nifty 50") or [None])[0] for d in days]
    old = mr.load(OUT, {})
    was = dict(zip(old.get("days", []), old.get("nifty", [])))
    nifty = [n or was.get(d) for d, n in zip(days, nifty)]
    px = {s["symbol"]: [re.sub(r"\s+(Limited|Ltd\.?)$", "", s["name"]), s.get("sector") or "Other", [closes[d].get(s["symbol"]) for d in days]] for s in uni}
    per, kept, universe, splits = {}, [], load_universe(), ca.load(ca.STATE, {})
    ranked = sorted(filter(None, (tidy(r, names, universe, splits) for r in stories(today))), key=lambda r: (r.get("b", 0), r["t"]), reverse=True)
    for r in ranked:
        syms = [s for s in r["s"] if s in px]
        if not syms or all(len(per.get(s, [])) >= PER_STOCK for s in syms):
            continue
        if any(mr.same_story(r["h"], o["h"]) and abs((datetime.fromisoformat(r["t"]) - datetime.fromisoformat(o["t"])).days) <= 3
               for s in syms for o in per.get(s, [])):
            continue
        for s in syms:
            per.setdefault(s, []).append(r)
        kept.append({k: v for k, v in r.items() if k != "s"} | {"s": syms})
    kept.sort(key=lambda r: r["t"], reverse=True)
    return {"days": days, "nifty": nifty, "s": px, "news": kept, "since": (today - timedelta(days=DAYS)).isoformat(),
            "note": "Closing prices (NSE, adjusted for splits and bonuses) and recent stories for each Nifty 500 company, for the "
                    "personal pages. s[symbol] = [name, sector, closes on days]. Information only, not investment advice."}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="write even if the file is less than EVERY_HOURS old")
    a = ap.parse_args()
    new, old = build(), mr.load(OUT, {})
    same = {k: v for k, v in old.items() if k != "updated"} == json.loads(json.dumps(new))
    with_news = len({s for r in new["news"] for s in r["s"]})
    print(f"personal pages: {len(new['s'])} companies on {len(new['days'])} sessions, {len(new['news'])} stories on {with_news} of them"
          f"{' (no change)' if same else ''}{' [dry run]' if a.dry_run else ''}")
    try:
        fresh = datetime.now(mr.IST) - datetime.fromisoformat(old["updated"]) < timedelta(hours=EVERY_HOURS)
    except (KeyError, ValueError):
        fresh = False
    if fresh and old.get("days") == new["days"] and not a.force:
        return
    if not same and not a.dry_run:
        new["updated"] = datetime.now(mr.IST).isoformat(timespec="minutes")
        with open(OUT, "w", encoding="utf-8") as fh:
            json.dump(new, fh, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
