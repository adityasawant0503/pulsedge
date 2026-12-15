#!/usr/bin/env python3
"""My stocks on Telegram: each client's own stocks, matched against PulsEdge's news.

Clients add their stocks in the terminal and press "Turn on" under My stocks. The browser saves the list to a small hosted
database (Supabase; schema in supabase/schema.sql) under a private random key, and opens Telegram with that key, so pressing
Start links the chat to the list. This script is the bot's side:

  python pulse_digest ... link       # pick up Telegram /start, /stop and /delete messages (the fast lane also does this every 30 s)
  python portfolio_digest.py digest [--dry-run] [--any-hour]   # once a trading day after the close: what happened on your stocks
  (instant)                          # fast_lane.py calls instant(items): an Act item on a client's stock goes to them at once

It needs SUPABASE_URL and SUPABASE_SERVICE_KEY (repository secrets) and TELEGRAM_BOT_TOKEN. Without the first two it does
nothing, so the rest of the bot is unaffected. The service key bypasses row level security: keep it in secrets, never in the page.
Only what the client agreed to is stored: the key, the stock list, the Telegram chat id. /delete in Telegram, or "Stop and delete"
in the terminal, removes it.
"""
import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "pulsedge", "data"))
IST = timezone(timedelta(hours=5, minutes=30))
SITE = "https://adityasawant0503.github.io/pulsedge/"
TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{24,64}$")
MAX_ITEMS = 8


def cfg():
    return os.environ.get("SUPABASE_URL", "").rstrip("/"), os.environ.get("SUPABASE_SERVICE_KEY", ""), os.environ.get("TELEGRAM_BOT_TOKEN", "")


def enabled():
    u, k, t = cfg()
    return bool(u and k and t)


def sb(method, path, body=None, prefer=None):
    url, key, _ = cfg()
    req = urllib.request.Request(f"{url}/rest/v1/{path}", method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                          **({"Prefer": prefer} if prefer else {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    return json.loads(raw) if raw else None


def tg(method, payload):
    _, _, token = cfg()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read())


def say(chat_id, text):
    return tg("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True})


# ---------- linking: /start <key>, /stop, /delete ----------

def link_once(offset=None):
    """Handle the messages people sent the bot since `offset`. Returns the next offset. Safe to repeat: every action is idempotent."""
    if not enabled():
        return offset
    try:
        upd = tg("getUpdates", {"timeout": 0, "allowed_updates": ["message"], **({"offset": offset} if offset else {})}).get("result", [])
    except Exception as e:  # noqa: BLE001
        print(f"  link: getUpdates failed ({type(e).__name__}: {str(e)[:100]})")
        return offset
    nxt = offset
    for u in upd:
        nxt = max(nxt or 0, u["update_id"] + 1)
        m = u.get("message") or {}
        chat = m.get("chat") or {}
        text = str(m.get("text") or "").strip()
        if chat.get("type") != "private" or not text.startswith("/"):
            continue
        cid, cmd = chat["id"], text.split()
        try:
            if cmd[0].split("@")[0] == "/start":
                key = cmd[1] if len(cmd) > 1 else ""
                if not TOKEN_RE.match(key):
                    say(cid, f"Hello. To get news on your own stocks here, add them in the terminal under My stocks and press "
                             f'"Turn on": <a href="{SITE}terminal.html?tab=mine">open My stocks</a>.')
                    continue
                rows = sb("PATCH", f"portfolios?token=eq.{urllib.parse.quote(key)}", {"chat_id": cid, "digest": True}, "return=representation")
                if rows:
                    n = len(rows[0].get("holdings") or [])
                    say(cid, f"✅ <b>Connected.</b> You will get a summary of the news on your {n} stock{'s' if n != 1 else ''} after each "
                             "market close, and a message at once when PulsEdge flags an Act item on one of them.\n"
                             "/stop pauses the messages. /delete removes your stock list from PulsEdge.")
                else:
                    say(cid, "That link is not recognised. Open My stocks in the terminal and press the Telegram button again.")
            elif cmd[0].split("@")[0] == "/stop":
                sb("PATCH", f"portfolios?chat_id=eq.{cid}", {"digest": False})
                say(cid, "Paused. Open My stocks in the terminal, or send /start with your link again, to resume.")
            elif cmd[0].split("@")[0] == "/delete":
                sb("DELETE", f"portfolios?chat_id=eq.{cid}")
                say(cid, "Done. Your stock list and chat link have been deleted from PulsEdge.")
        except Exception as e:  # noqa: BLE001
            print(f"  link: could not handle a message ({type(e).__name__}: {str(e)[:100]})")
    if nxt and nxt != offset:                      # confirm them with Telegram, so a later run never handles them twice
        try:
            tg("getUpdates", {"timeout": 0, "offset": nxt, "limit": 1, "allowed_updates": ["message"]})
        except Exception:  # noqa: BLE001
            pass
    return nxt


# ---------- matching ----------

def ev(x):
    tk = [(m if isinstance(m, str) else str(m.get("symbol", ""))).upper() for m in (x.get("tickers") or x.get("impacts") or [])]
    call = str(x.get("call") or "").lower()
    if call not in ("buy", "sell", "watch", "ignore"):
        v, d = str(x.get("verdict") or "").lower(), str(x.get("direction") or "")
        call = ("sell" if d == "down" else "buy") if v == "act" else "ignore" if v == "ignore" else "watch"
    try:
        t = datetime.fromisoformat(str(x.get("time")))
    except (TypeError, ValueError):
        t = None
    return {"id": str(x.get("id") or ""), "tickers": [s for s in tk if s], "call": call, "time": t, "impact": x.get("impact") or 0,
            "headline": str(x.get("headline") or ""), "plain": str(x.get("plain") or ""), "why": str(x.get("why") or ""),
            "url": x.get("url") if str(x.get("url", "")).startswith("http") else ""}


def clean(h):
    h = h.split(" |SUBJECT")[0]
    m = re.match(r"^(.+?):\s+(.+)$", h)
    if m:
        co, rest = m.group(1), m.group(2)
        rest = re.sub(r"^" + re.escape(co) + r"\s+has\s+(informed the Exchange|submitted to the Exchange)\s*(about|regarding|,)?\s*", "", rest, flags=re.I)
        h = f"{co}: {rest[:1].upper() + rest[1:]}"
    return h[:140] + ("…" if len(h) > 140 else "")


def symbols(holdings):
    return {str(h.get("s", "")).upper() for h in holdings or [] if isinstance(h, dict) and h.get("s")}


def mine(item, syms):
    return sorted(set(item["tickers"]) & syms)


def upcoming(events, syms, today, days=7):
    end = (today + timedelta(days=days)).isoformat()
    return sorted((e for e in events if e.get("s") in syms and today.isoformat() <= e.get("d", "") <= end), key=lambda e: e["d"])


def digest_text(items, events, syms, now):
    lines = [f"📒 <b>Your stocks · {now:%a} {now.day} {now:%b}</b>"]
    acts = sum(i["call"] in ("buy", "sell") for i in items)
    if items:
        lines.append(f"{len(items)} item{'s' if len(items) != 1 else ''} on your stocks" + (f", {acts} Act" if acts else "") + ":")
        for i in items[:MAX_ITEMS]:
            tag = "🟢 ACT" if i["call"] in ("buy", "sell") else "🟡 WATCH"
            lines.append(f"{tag} <b>{', '.join(mine(i, syms))}</b>: {html.escape(clean(i['headline']))}")
        if len(items) > MAX_ITEMS:
            lines.append(f"…and {len(items) - MAX_ITEMS} more in the terminal.")
    else:
        lines.append("Nothing new on your stocks today.")
    if events:
        lines += ["", "<b>Coming up this week</b>"]
        for e in events[:6]:
            d = datetime.fromisoformat(e["d"])
            lines.append(f"• {d:%a} {d.day} {d:%b}: <b>{html.escape(e['s'])}</b> {html.escape(str(e.get('t', '')))}")
    lines += ["", f'<a href="{SITE}terminal.html?tab=mine">Open My stocks</a> · /stop to pause',
              "<i>Educational information only. Not investment advice.</i>"]
    return "\n".join(lines)


def load(name, default):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def clients():
    return sb("GET", "portfolios?select=token,holdings,chat_id,last_digest_at&chat_id=not.is.null&digest=eq.true") or []


def trading_day(day):
    hol = set(load("calendar.json", {}).get("holidays", []))
    return day.weekday() < 5 and day.isoformat() not in hol


def run_digest(now=None, dry=False, any_hour=False):
    now = now or datetime.now(IST)
    if not enabled() and not dry:
        print("SUPABASE_URL, SUPABASE_SERVICE_KEY or TELEGRAM_BOT_TOKEN isn't set; skipping.")
        return 0
    if not any_hour and (not trading_day(now.date()) or not (15 * 60 + 45 <= now.hour * 60 + now.minute < 21 * 60 + 30)):
        print("The portfolio digest goes out on trading days between 15:45 and 21:30 IST.")
        return 0
    items_all = [ev(x) for x in load("feed.json", {}).get("items", []) if x.get("headline")]
    events = load("events.json", {}).get("events", [])
    sent = 0
    for c in clients():
        last = None
        try:
            last = datetime.fromisoformat(str(c.get("last_digest_at"))) if c.get("last_digest_at") else None
        except ValueError:
            pass
        if last and last.astimezone(IST).date() == now.date():
            continue                                                     # already had today's
        since = max(last, now - timedelta(hours=36)) if last else now - timedelta(hours=24)
        syms = symbols(c.get("holdings"))
        if not syms:
            continue
        got = sorted((i for i in items_all if i["call"] != "ignore" and i["time"] and i["time"] > since and mine(i, syms)),
                     key=lambda i: (i["call"] not in ("buy", "sell"), -(i["impact"] or 0)))
        soon = upcoming(events, syms, now.date())
        if not got and not soon:
            if not dry:
                sb("PATCH", f"portfolios?token=eq.{urllib.parse.quote(c['token'])}", {"last_digest_at": now.isoformat()})
            continue
        text = digest_text(got, soon, syms, now)
        if dry:
            print(f"--- would send to chat {c['chat_id']}\n{text}\n")
            continue
        try:
            say(c["chat_id"], text)
            sent += 1
        except urllib.error.HTTPError as e:
            if e.code in (400, 403):                                     # they blocked the bot: stop trying
                sb("PATCH", f"portfolios?token=eq.{urllib.parse.quote(c['token'])}", {"digest": False})
                continue
            print(f"  digest not sent ({e.code})")
            continue
        sb("PATCH", f"portfolios?token=eq.{urllib.parse.quote(c['token'])}", {"last_digest_at": now.isoformat()})
    print(f"portfolio digests sent: {sent}")
    return sent


def instant(items, dry=False):
    """Items the fast lane has just sorted: an Act item on a client's stock goes to that client at once."""
    if not enabled() and not dry:
        return 0
    acts = [i for i in (ev(x) for x in items if x.get("headline")) if i["call"] in ("buy", "sell") and i["tickers"]]
    if not acts:
        return 0
    n = 0
    for c in clients():
        syms = symbols(c.get("holdings"))
        for i in acts:
            hit = mine(i, syms)
            if not hit:
                continue
            why = i["why"] or i["plain"]
            text = (f"🔔 <b>Act · {', '.join(hit)}</b>\n{html.escape(clean(i['headline']))}"
                    + (f"\n<i>Why it matters:</i> {html.escape(why[:220])}" if why else "")
                    + (f'\n<a href="{html.escape(i["url"], quote=True)}">Source</a> · ' if i["url"] else "\n")
                    + f'<a href="{SITE}terminal.html?tab=mine">Open My stocks</a>\n<i>Educational information only. Not investment advice.</i>')
            if dry:
                print(f"--- would send to chat {c['chat_id']}\n{text}\n")
                continue
            try:
                say(c["chat_id"], text)
                n += 1
            except Exception as e:  # noqa: BLE001
                print(f"  instant not sent ({type(e).__name__})")
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["link", "digest"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--any-hour", action="store_true")
    a = ap.parse_args()
    if a.cmd == "link":
        print("next offset:", link_once())
    else:
        run_digest(dry=a.dry_run, any_hour=a.any_hour)


if __name__ == "__main__":
    sys.exit(main())
