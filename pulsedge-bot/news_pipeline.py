#!/usr/bin/env python3
"""PulsEdge news pipeline: collect -> de-duplicate -> classify -> write pulsedge/data/feed.json.

Runs on a schedule in GitHub Actions (.github/workflows/pulsedge-news.yml).

  python pulsedge-bot/news_pipeline.py              # normal run
  python pulsedge-bot/news_pipeline.py --dry-run    # fetch + classify, print, write nothing

Classification uses Claude when ANTHROPIC_API_KEY is set (model from PULSEDGE_MODEL,
default claude-opus-5-5). Without a key it falls back to simple keyword rules so the
feed still updates.
"""
import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from companies import match_tickers, wrong_tags

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "pulsedge", "data")
STATE = os.path.join(HERE, "state", "seen.json")
IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime.now(IST)
MAX_AGE = timedelta(hours=36)        # ignore older headlines
KEEP_DAYS = 3                        # how long items stay in feed.json
BATCH = 25                           # headlines per Claude request
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- fetching
def get(url, accept="*/*", referer=None):
    headers = {"User-Agent": UA, "Accept": accept, "Accept-Language": "en-IN,en;q=0.9"}
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()


def clean(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    return re.sub(r"\s+", " ", text).strip()


def parse_time(s):
    if not s:
        return None
    s = s.strip()
    for fn in (parsedate_to_datetime, lambda v: datetime.fromisoformat(v.replace("Z", "+00:00"))):
        try:
            t = fn(s)
            return (t if t.tzinfo else t.replace(tzinfo=IST)).astimezone(IST)
        except Exception:
            pass
    for fmt in ("%d-%b-%Y %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=IST)
        except ValueError:
            pass
    return None


def fetch_rss(src):
    root = ET.fromstring(get(src["url"], "application/rss+xml, application/xml, text/xml"))
    out = []
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in ("item", "entry"):
            continue
        f = {c.tag.split("}")[-1]: c for c in it}

        def txt(*names):
            for n in names:
                if n in f and (f[n].text or "").strip():
                    return f[n].text
            return ""
        title = clean(txt("title"))
        link = (txt("link") or (f["link"].get("href") if "link" in f else "") or "").strip()
        when = parse_time(txt("pubDate", "published", "updated", "date"))
        desc = clean(txt("description", "summary"))
        if title:
            out.append({"headline": title, "url": link, "time": when, "summary": desc[:400]})
    return out


def fetch_bse(src):
    url = src["url"].replace("{date}", NOW.strftime("%Y%m%d"))
    data = json.loads(get(url, "application/json", referer="https://www.bseindia.com/"))
    out = []
    for row in data.get("Table", []) or []:
        title = clean(row.get("HEADLINE") or row.get("NEWSSUB") or "")
        company = clean(row.get("SLONGNAME") or "")
        if not title:
            continue
        att = row.get("ATTACHMENTNAME")
        out.append({
            "headline": title if company.lower() in title.lower() else f"{company}: {title}" if company else title,
            "url": f"https://www.bseindia.com/xml-data/corpfiling/AttachLive/{att}" if att else "",
            "time": parse_time(row.get("NEWS_DT") or row.get("DissemDT")),
            "summary": clean(row.get("CATEGORYNAME") or ""),
        })
    return out


def fetch_telegram(src):
    """A public Telegram channel through its web view (t.me/s/<channel>): the latest ~20 posts, no API key.
    Each post becomes one item: its first line is the headline, the rest a short summary, linked to the post."""
    page = get(src["url"], "text/html").decode("utf-8", "replace")
    out = []
    for chunk in page.split('class="tgme_widget_message ')[1:]:
        post = re.search(r'data-post="([^"]+)"', chunk)
        body = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', chunk, re.S)
        when = re.search(r'<time[^>]+datetime="([^"]+)"', chunk)
        if not post or not body:
            continue                                  # photo or poll with no text
        lines = [clean(x) for x in re.split(r"<br\s*/?>", body.group(1))]
        lines = [x for x in lines if x]
        if not lines:
            continue
        head, rest = lines[0], lines[1:]
        if len(head) < 25 and rest:                   # a short tag line like "BREAKING" joins the next line
            head, rest = f"{head} {rest[0]}", rest[1:]
        out.append({"headline": head[:220], "url": f"https://t.me/{post.group(1)}",
                    "time": parse_time(when.group(1)) if when else None, "summary": " ".join(rest)[:400]})
    return out


def collect(sources):
    items = []
    for src in sources:
        if src.get("enabled") is False:
            continue
        try:
            got = {"bse": fetch_bse, "telegram": fetch_telegram}.get(src["kind"], fetch_rss)(src)
            for g in got:
                g["source"], g["section_hint"] = src["name"], src.get("section", "news")
                if src.get("title_is_company") and g["summary"]:
                    # NSE's feed titles are just the company name; the news is in the description
                    g["headline"], g["summary"] = f"{g['headline']}: {g['summary'][:220]}", ""
            items += got
            log(f"  {src['name']}: {len(got)} items")
        except Exception as e:                       # one bad source never stops the run
            log(f"  {src['name']}: skipped ({type(e).__name__}: {e})")
    return items


# ---------------------------------------------------------------- de-dup
def key_of(headline):
    norm = re.sub(r"[^a-z0-9 ]", "", headline.lower())
    norm = " ".join(w for w in norm.split() if len(w) > 2)[:140]
    return hashlib.sha1(norm.encode()).hexdigest()[:16]


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


# ---------------------------------------------------------------- universe / tickers
NIFTY500_CSV = ["https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv",
                "https://archives.nseindia.com/content/indices/ind_nifty500list.csv",
                "https://www.niftyindices.com/IndexConstituent/ind_nifty500list.csv"]


def refresh_universe(dry):
    """Download the official Nifty 500 list weekly into data/universe.json."""
    path = os.path.join(DATA, "universe.json")
    old = load_json(path, {}) or {}
    upd = old.get("updated", "")
    # weekly, or now if the stored list predates ISINs (the add-a-stock search shows and matches them)
    if upd and upd > (NOW - timedelta(days=6)).strftime("%Y-%m-%d") and all("isin" in s for s in old.get("stocks", [])[:5]):
        return
    import csv, io
    for url in NIFTY500_CSV:
        try:
            rows = list(csv.DictReader(io.StringIO(get(url, "text/csv,*/*", referer="https://www.nseindia.com/").decode("utf-8-sig"))))
            stocks = [{"symbol": r["Symbol"].strip().upper(), "name": r["Company Name"].strip(), "sector": r["Industry"].strip(),
                       "isin": (r.get("ISIN Code") or "").strip().upper()}
                      for r in rows if r.get("Symbol")]
            if len(stocks) < 400:
                raise ValueError(f"only {len(stocks)} rows")
            break
        except Exception as e:
            log(f"  Nifty 500 list: {url.split('/')[2]} failed ({type(e).__name__}: {e})")
    else:
        return
    try:
        log(f"  Nifty 500 list: {len(stocks)} stocks")
        if not dry:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"name": "NIFTY 500", "updated": NOW.strftime("%Y-%m-%d"), "stocks": stocks}, fh, ensure_ascii=False, indent=1)
    except Exception as e:
        log(f"  Nifty 500 list: not refreshed ({type(e).__name__}: {e})")


def load_universe():
    for name in ("universe.json", "universe.sample.json"):
        u = load_json(os.path.join(DATA, name), None)
        if u:
            return u.get("stocks", [])
    return []


# ---------------------------------------------------------------- classification
SCHEMA = {
    "type": "object",
    "properties": {"items": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "i": {"type": "integer"},
            "section": {"type": "string", "enum": ["trading", "news", "macro"]},
            "call": {"type": "string", "enum": ["buy", "sell", "watch", "ignore"]},
            "horizon": {"type": "string", "enum": ["intraday", "swing", "positional"]},
            "direction": {"type": "string", "enum": ["up", "down", "mixed"]},
            "tickers": {"type": "array", "items": {
                "type": "object",
                "properties": {"symbol": {"type": "string"}, "direction": {"type": "string", "enum": ["up", "down"]}},
                "required": ["symbol", "direction"], "additionalProperties": False}},
            "sectors": {"type": "array", "items": {"type": "string"}},
            "impact": {"type": "integer"},
            "confidence": {"type": "integer"},
            "category": {"type": "string"},
            "action": {"type": "string"},
            "reason": {"type": "array", "items": {"type": "string"}},
            "risks": {"type": "array", "items": {"type": "string"}},
            "plain": {"type": "string"},
            "why": {"type": "string"},
            "check": {"type": "string"},
        },
        "required": ["i", "section", "call", "horizon", "direction", "tickers", "sectors", "impact",
                     "confidence", "category", "action", "reason", "risks", "plain", "why", "check"],
        "additionalProperties": False}}},
    "required": ["items"], "additionalProperties": False,
}

GUIDE = """You triage Indian stock market news for PulsEdge, an educational news-impact tool.
For each numbered headline, decide how it affects listed Indian stocks (NSE symbols from the list below).

- call: "ignore" for routine filings (Reg 74(5), trading window, investor meet intimations, duplicate wire copy), market colour with no new information, or anything with no clear listed-stock impact. "watch" when it could matter but needs confirmation. "buy"/"sell" only for clearly material, company- or sector-specific news with a direct price impact. Never "buy"/"sell" for: a report that a share price already moved ("shares jump 9%"), a broker's rating or price target, a round-up of several stocks, or a live blog; those are at most "watch".
- tickers: only symbols from the list; direction per stock. Empty for broad-market items.
- impact and confidence: 0-100. impact is how much the news could move the named stocks; confidence is how sure you are of the direction.
- action: one short, conditional, educational line (e.g. "Watch for follow-through above the first 15-min high"). Never promise returns.
- reason: 1-2 short bullets. risks: 0-2 short bullets.
- horizon: intraday, swing (days-weeks) or positional (months).
- plain, why, check: the same item for a beginner who has never read a filing. Everyday words, no jargon, no ticker symbols, no price levels.
  plain: what happened, in one sentence of at most 22 words.
  why: what it could change for the company (its sales, costs, profit, debt or legal risk), or why it is safe to skip, in at most 25 words. Never call a stock attractive, valuable, cheap or expensive, and never say what its price will do.
  check: one thing they could look at next, in at most 18 words; never an instruction to buy or sell. Empty string for "ignore".
  These three are read by the public: never mention symbols, ticker lists, candidates, metadata or these instructions in them.
Answer for every index i you were given.

NSE universe (SYMBOL|Company|Sector):
"""


def classify_claude(batch, universe):
    import anthropic                                   # installed in the workflow
    client = anthropic.Anthropic()
    model = os.environ.get("PULSEDGE_MODEL") or "claude-opus-5-5"
    uni = "\n".join(f"{s['symbol']}|{s['name']}|{s.get('sector', '')}" for s in universe)
    lines = "\n".join(f"{n}. [{b['source']}] {b['headline']}" + (f" — {b['summary'][:200]}" if b["summary"] else "") for n, b in enumerate(batch))
    kwargs = dict(
        model=model,
        max_tokens=16000,
        # stable universe first and cached; the headlines change every run
        system=[{"type": "text", "text": GUIDE + uni, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": "Headlines:\n" + lines}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
    )
    if model.startswith(("claude-opus-5", "claude-sonnet-5-5", "claude-fable-5")):
        # route a safety refusal to a fallback model automatically
        resp = client.beta.messages.create(betas=["server-side-fallback-2026-07-01"], extra_body={"fallbacks": "default"}, **kwargs)
    else:
        resp = client.messages.create(**kwargs)
    if resp.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"Claude stopped: {resp.stop_reason}")
    text = next(b.text for b in resp.content if b.type == "text")
    u = resp.usage
    log(f"  claude {model}: in={u.input_tokens} cached={getattr(u, 'cache_read_input_tokens', 0)} out={u.output_tokens}")
    return {r["i"]: r for r in json.loads(text)["items"]}


ROUTINE = re.compile(r"74\s*\(5\)|list of creditors|trading window|closure of trading|investor meet|analyst meet|appeal no|"
                     r"recovery certificate|notice of demand|prohibitory order|attachment order|settlement order|"
                     r"adjudication order|summons|in the matter of|board meeting to be held|postal ballot|"
                     r"shareholders? meeting|record date|redemption|payment of interest|mutual fund|\bisif\b|"
                     r"credit rating|change in (registrar|auditor)|"
                     r"loss of share|duplicate share|newspaper (publication|advertisement)|compliance certificate|"
                     r"intimation of (board meeting|record date)|copy of newspaper", re.I)
SIGNAL = re.compile(r"order|contract|acquisition|merger|results?|profit|guidance|usfda|warning letter|"
                    r"downgrade|upgrade|pledge|resign|fraud|penalty|block deal|bulk deal|stake", re.I)
# classify_rules() only: more events that move a share price, and notices that sound like one but rarely do.
# When no AI has read a headline it is Watch only if it has such an event; just naming a listed company is not enough.
EVENT = re.compile(r"buy-?back|bonus (issue|shares?)|stock split|demerger|delist|insolvency|\bdefault(s|ed)?\b|cyber|"
                   r"\bsebi (issues|warns|bars|bans|imposes|probe)|received from sebi|investigat|\braids?\b|search operation|"
                   r"\b(appoints?|names|quits|steps down|removes)\b.{0,60}\b(ceo|managing director|chief executive)\b|"
                   r"capital expenditure|\bcapex\b|capacity (expansion|addition|enhancement)|\bto supply\b|"
                   r"show.?cause|tax (demand|notice|penalty)|clarification on (a |the )?news|receives? (\w+ )?approval|biosimilar|"
                   r"explosion|\baccident\b|\bfire\b|incident at|shut ?down|investment (round|of)\b|"
                   r"fund ?rais|\bqip\b|rights issue|preferential (issue|allotment)|"
                   r"\b(shares?|stock)\b.{0,90}\b[1-9]\d(\.\d+)?\s?(%|per cent)", re.I | re.S)      # a move of 10% or more
MINOR = re.compile(r"sought clarification from .{0,120}\bregulation 33\b|monetary penalty of (₹|rs\.?)\s?[\d.,]+ lakh|"
                   r"\bto consider .{0,30}\bresults?\b|allotment of securities", re.I | re.S)
NOT_ORDERS = re.compile(r"\bin order (to|that)\b|\b\w+order\w*|\border(ly|ed by)\b", re.I)


GH_MODELS_URL = "https://models.github.ai/inference/chat/completions"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GH_FIELDS = "i, section, call, horizon, direction, tickers[{symbol,direction}], sectors[], impact, confidence, category, action, reason[], risks[], plain, why, check"


# Free tiers get busy and run out, so the classifier has several models to fall back on, tried in this order
# for every batch. Gemini first (the "latest" aliases follow Google's current Flash models), then Groq if
# GROQ_API_KEY is set, then GitHub Models if PULSEDGE_USE_GITHUB_MODELS is set.
GEMINI_MODELS = ["gemini-3.8-flash", "gemini-flash-latest", "gemini-flash-lite-latest"]
GROQ_MODELS = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
GH_MODELS = ["openai/gpt-4.1-mini", "openai/gpt-4o-mini"]

# Filings that are never news. They are set aside by rule, so the AI's free quota goes on headlines that might matter.
PREFILTER = re.compile(r"74\s*\(5\)|list of creditors|trading window|loss of share|duplicate share|newspaper (publication|advertisement)|"
                       r"copy of newspaper|compliance certificate|appeal no|recovery certificate|notice of demand|"
                       r"investor meet|analyst meet", re.I)


def ai_candidates():
    """The models to try, best first, as (url, key, model)."""
    env, out, gem, groq = os.environ.get, [], [], []
    if env("AI_API_KEY"):
        gem = [(env("AI_BASE_URL") or GEMINI_URL, env("AI_API_KEY"), m) for m in ([env("AI_MODEL")] if env("AI_MODEL") else GEMINI_MODELS)]
    if env("GROQ_API_KEY"):
        names = [env("GROQ_MODEL")] if env("GROQ_MODEL") else GROQ_MODELS
        if not env("GROQ_MODEL"):
            try:                       # Groq's catalogue changes; take its current chat models (see reports.py)
                from reports import groq_models
                names = groq_models(env("GROQ_API_KEY"))[:2] or GROQ_MODELS
            except Exception as e:
                log(f"  Groq model list unavailable ({type(e).__name__}); trying {', '.join(names)}")
        groq = [(GROQ_URL, env("GROQ_API_KEY"), m) for m in names]
    # Gemini's best model first; Groq next, so it shares the load while Gemini's other free models are over
    # their daily quota; then the rest of Gemini's models
    out = gem[:1] + groq + gem[1:]
    if env("GH_MODELS_TOKEN") and env("PULSEDGE_USE_GITHUB_MODELS"):
        out += [(GH_MODELS_URL, env("GH_MODELS_TOKEN"), m) for m in ([env("PULSEDGE_GH_MODEL")] if env("PULSEDGE_GH_MODEL") else GH_MODELS)]
    return out


AI_TIMEOUT = 75            # seconds to wait for a model; the fast lane sets it much lower
DAILY = re.compile(r"per day|\bRPD\b|\bTPD\b|current quota|daily", re.I)


def retry_after(msg, default):
    """Seconds a provider asks us to wait ("try again in 7.66s" / "in 1m3s" / "in 850ms"), capped at 70."""
    m = re.search(r"try again in (?:(\d+)m)?([\d.]+)(ms|s)", msg)
    if not m:
        return default
    secs = (int(m.group(1) or 0) * 60) + float(m.group(2)) / (1000 if m.group(3) == "ms" else 1)
    return min(70.0, secs + 1)


def brief(msg):
    """The readable part of a provider's error, for the log and state/ai.json."""
    m = re.search(r'"message\W{1,6}(.{0,170})', msg)
    return ((msg[:8] + " " + m.group(1)) if m else msg[:120]).replace("\\n", " ").strip()


def classify_compat(batch, universe, url, key, model):
    """Classification through any OpenAI-compatible chat API with a free tier
    (Google Gemini by default, or GitHub Models). Free tiers cap request size, so
    instead of the whole Nifty 500 list each headline carries only the stocks
    whose names it mentions.
    """
    rows = []
    for n, b in enumerate(batch):
        text = b["headline"] + " " + b["summary"]
        cands = match_tickers(text, universe, b["headline"])
        rows.append(f"{n}. [{b['source']}] {b['headline']}" + (f" — {b['summary'][:160]}" if b["summary"] else "")
                    + (f"  (candidate NSE symbols: {', '.join(cands)})" if cands else "  (no listed company named)"))
    guide = GUIDE.split("NSE universe")[0] + (
        "Only use the candidate symbols given for a headline; if none fit, return an empty tickers list.\n"
        "A company with no candidate symbol is still a listed company: judge its news on its merits all the same.\n"
        f'Reply with JSON only: {{"items": [{{{GH_FIELDS}}}, ...]}} using exactly these field names. '
        'section is trading|news|macro; call buy|sell|watch|ignore; horizon intraday|swing|positional; direction up|down|mixed.')
    payload = {
        "model": model, "temperature": 0.2, "max_tokens": 8000,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": guide}, {"role": "user", "content": "Headlines:\n" + "\n".join(rows)}],
    }
    if "generativelanguage.googleapis.com" in url:
        payload["reasoning_effort"] = "low"      # newer Gemini models think at length by default; sorting headlines doesn't need it

    def send(body):
        # a browser-like User-Agent: Groq's API sits behind Cloudflare, which refuses Python's default one (HTTP 403)
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json", "Accept": "application/json", "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=AI_TIMEOUT) as r:
            return r.read().decode("utf-8", "replace")
    try:
        raw = send(payload)
    except urllib.error.HTTPError as e:
        detail = e.read()[:900]
        if e.code == 400 and "reasoning_effort" in payload and b"reasoning" in detail.lower():
            payload.pop("reasoning_effort")      # a model that doesn't take the setting
            try:
                raw = send(payload)
            except urllib.error.HTTPError as e2:
                raise RuntimeError(f"HTTP {e2.code} {e2.read()[:800]!r}")
        else:
            raise RuntimeError(f"HTTP {e.code} {detail[:800]!r}")
    try:
        data = json.loads(raw)
        content = data["choices"][0]["message"]["content"] or ""
        content = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", content)      # some models fence their JSON
        parsed = json.loads(content[content.find("{"):content.rfind("}") + 1])
    except (ValueError, KeyError, IndexError, TypeError):
        raise RuntimeError(f"unreadable reply {raw[:160]!r}")
    out = {}
    for x in parsed.get("items", []):
        try:
            n = int(x["i"])
            tk = [{"symbol": str(t["symbol"]).upper(), "direction": "down" if t.get("direction") == "down" else "up"}
                  for t in x.get("tickers") or [] if isinstance(t, dict) and t.get("symbol")]
            out[n] = {
                "i": n,
                "section": x.get("section") if x.get("section") in ("trading", "news", "macro") else batch[n]["section_hint"],
                "call": x.get("call") if x.get("call") in ("buy", "sell", "watch", "ignore") else "watch",
                "horizon": x.get("horizon") if x.get("horizon") in ("intraday", "swing", "positional") else "swing",
                "direction": x.get("direction") if x.get("direction") in ("up", "down", "mixed") else "mixed",
                "tickers": tk, "sectors": [str(v) for v in x.get("sectors") or []],
                "impact": int(x.get("impact") or 0), "confidence": int(x.get("confidence") or 0),
                "category": str(x.get("category") or ""), "action": str(x.get("action") or ""),
                "reason": [str(v) for v in x.get("reason") or []], "risks": [str(v) for v in x.get("risks") or []],
                "plain": str(x.get("plain") or ""), "why": str(x.get("why") or ""), "check": str(x.get("check") or ""),
            }
        except (KeyError, ValueError, TypeError, IndexError):
            continue
    u = data.get("usage", {})
    log(f"  {url.split('/')[2]} {model}: in={u.get('prompt_tokens')} out={u.get('completion_tokens')} items={len(out)}/{len(batch)}")
    return out


# Global themes and the Indian sectors they usually move (used for global sources)
THEMES = [
    ("AI and chips", re.compile(r"\b(AI|artificial intelligence|Nvidia|OpenAI|Anthropic|semiconductors?|chips?|chipmakers?|GPUs?|data cent(?:er|re)s?)\b", re.I), ["IT"]),
    ("US tech", re.compile(r"\b(Nasdaq|tech stocks|Big Tech|Apple|Microsoft|Alphabet|Google|Meta|Amazon|Accenture|Cognizant)\b"), ["IT"]),
    ("Oil", re.compile(r"\b(crude|oil prices?|OPEC\+?|Brent|WTI)\b", re.I), ["Oil & Gas", "Paints", "Aviation"]),
    ("US rates", re.compile(r"\b(Fed|Federal Reserve|Powell|Treasury yields?|bond yields?|rate cuts?|rate hikes?|inflation|CPI|jobs report|payrolls)\b"), ["Banks", "IT", "Realty"]),
    ("China and metals", re.compile(r"\b(China|Chinese|steel|copper|aluminium|aluminum|iron ore|metals?)\b", re.I), ["Metals"]),
    ("US pharma", re.compile(r"\b(FDA|drug pricing|drugmakers?|pharma(?:ceutical)?s?|generic drugs?)\b", re.I), ["Pharma"]),
    ("Trade and tariffs", re.compile(r"\b(tariffs?|trade war|trade deal|export controls?|sanctions)\b", re.I), ["IT", "Pharma", "Auto"]),
    ("Dollar", re.compile(r"\b(dollar index|DXY|greenback|strong dollar|weak dollar)\b", re.I), ["IT", "Pharma"]),
    ("Gold", re.compile(r"\b(gold prices?|bullion)\b", re.I), ["Gold & jewellery"]),
]


NOT_MARKETS = re.compile(r"\b(pleads?|suspects?|arrested|charged with|sentenced|murder|trial|lawsuit|sues|court)\b", re.I)


def global_themes(text):
    names, sectors = [], []
    if NOT_MARKETS.search(text):          # crime and court stories that merely mention a company
        return names, sectors
    for name, rx, secs in THEMES:
        if rx.search(text):
            names.append(name)
            sectors += [x for x in secs if x not in sectors]
    return names, sectors


def classify_rules(batch, universe):
    out = {}
    for n, b in enumerate(batch):
        text = b["headline"] + " " + b["summary"]
        if b["section_hint"] == "global":
            names, secs = global_themes(text)
            out[n] = {
                "i": n, "section": "global", "call": "watch" if names else "ignore", "horizon": "intraday",
                "direction": "mixed", "tickers": [], "sectors": secs[:4], "impact": 35 if names else 8, "confidence": 30,
                "category": ("Global: " + ", ".join(names[:2])) if names else "Global: no clear India link",
                "action": "Check how these sectors open" if names else "No action",
                "reason": ([f"{names[0]} news usually moves Indian {', '.join(secs[:3])}"] if names else [])
                + ["Keyword rules (AI classification is off)"], "risks": [],
                "plain": "",
                "why": (f"News about {names[0]} abroad often moves Indian {', '.join(secs[:3])} shares the next day." if names
                        else "World news with no clear link to Indian shares."),
                "check": "See how these sectors open in the morning." if names else "",
            }
            continue
        tk = [{"symbol": s, "direction": "up"} for s in match_tickers(text, universe, b["headline"])]
        routine = bool(ROUTINE.search(text))
        noteworthy = not routine and not MINOR.search(text) and bool(
            SIGNAL.search(NOT_ORDERS.sub(" ", text)) or EVENT.search(text))
        out[n] = {
            "i": n, "section": b["section_hint"], "call": "watch" if noteworthy else "ignore",
            "horizon": "swing", "direction": "mixed", "tickers": tk, "sectors": [],
            "impact": 45 if noteworthy else 15 if tk and not routine else 8, "confidence": 30,
            "category": "Routine filing" if routine else b["section_hint"].title() if noteworthy
            else "Low importance" if tk else "No listed-stock impact",
            "action": "Read the source before acting" if noteworthy else "No action",
            "reason": ["Keyword rules (AI classification is off)"], "risks": [],
            "plain": "",
            "why": ("A routine notice that companies must file. It rarely affects the share price." if routine
                    else "It names a listed company or a kind of event that often moves share prices." if noteworthy
                    else "It names a listed company, but nothing in it usually moves a share price." if tk
                    else "No listed company is clearly affected."),
            "check": "Open the source and read what the company actually said." if noteworthy else "",
        }
    return out


# ---------------------------------------------------------------- main
# ---------------------------------------------------------------- Act checks
# An Act call (buy/sell) goes to the Telegram channel and the "Act now" tab, so it must pass two checks.
# 1. temper(): rules. Broker views, live blogs, round-ups and keyword-rule labels are at most Watch.
# 2. review_act(): a second AI model re-reads each remaining Act call against stricter questions (new,
#    company-specific, material, clear direction, not already in the price) and can only downgrade it.
# On the alerts posted from 10 Nov (pulsedge-bot/eval/act_alerts.json, eval_act.py) broker views were right
# about the next day's move 33% of the time against 44% for all Act alerts.
BROKER = re.compile(r"target price|price target|\btarget of\b|\b(upgrade|downgrade)[sd]?\b|initiat\w* coverage|"
                    r"\b(overweight|underweight|outperform|underperform)\b|\b(buy|sell|hold|neutral|add|reduce|accumulate) (rating|call)\b|"
                    r"maintains? (buy|sell)|\bbrokerages\b|\d+% upside|upside potential|top picks|"
                    r"\b(jefferies|morgan stanley|goldman sachs|nomura|clsa|citi|jp ?morgan|macquarie|bernstein|ubs|hsbc|"
                    r"icici (direct|securities)|motilal oswal|kotak institutional)\b"
                    r"(?=.{0,60}\b(target|upside|rating|sees|flags|lists|picks|bullish|bearish|overweight|underweight)\b)", re.I)
LIVE_BLOG = re.compile(r"\blive\b[: ]|live updates|live blog|highlights", re.I)
# a list of three or more names ("Sai, Gland, Divi's, Laurus") or a market round-up
ROUNDUP = re.compile(r"(?i:\b(top (gainers|losers)|stocks? to (buy|watch)|buzzing stocks|stocks? in (focus|news)|hot stocks|"
                     r"stock market today|market (wrap|close|today))\b)"
                     r"|(\b[A-Z][\w'’&.-]*(\s[A-Z][\w'’&.-]*){0,2},\s*){2,}[A-Z]")


WATCH_MIN = 40          # a Watch the AI itself scored below this, out of 100, is Ignore


# wording that judges the stock instead of explaining the news: "..., making the stock more attractive"
JUDGES = r"(?:un)?attractive|appealing|valuable|undervalued|overvalued"
JUDGE_CLAUSE = re.compile(rf"(?:,\s*|\s+(?=and\s|which\s))(?:(?:and|which|that)\s+)?(?:(?:can|could|may|might|would|often|usually)\s+)*mak(?:e|es|ing)\s+[^,.;]*?\b(?:{JUDGES})\b[^,.;]*", re.I)
JUDGE = re.compile(rf"\b(?:{JUDGES})\b|\bshould (?:buy|sell|hold)\b|\bconsider (?:buying|selling)\b|\bbuying opportunit|\bgood time to\b", re.I)


def no_verdict(text):
    """Explanations say what happened and what it could change, never whether the stock is a good one to own.
    A closing clause that does is cut; a sentence that is only that is dropped."""
    out = []
    for part in re.split(r"(?<=[.!?])\s+", str(text or "").strip()):
        if JUDGE.search(part):
            m = JUDGE_CLAUSE.search(part)
            rest = part[:m.start()].rstrip(" ,;") if m and not part[m.end():].strip(" .") else ""
            part = rest + "." if len(rest.split()) >= 5 and not JUDGE.search(rest) else ""
        if part:
            out.append(part)
    return " ".join(out)


def tidy_words(x):
    for k in ("why", "check"):
        if x.get(k):
            x[k] = no_verdict(x[k])
    return x


def set_aside(x):
    """Watch is for news worth keeping an eye on: an item the AI marked Watch but scored as unimportant becomes Ignore.
    The keyword rules (classify_rules) have a bar of their own, and reported trades (flows.py) aren't scored by the AI."""
    if x.get("call") == "watch" and x.get("kind") != "deal" and (x.get("impact") or 0) < WATCH_MIN \
            and not any("eyword rules" in r for r in x.get("reason") or []):
        x["call"] = "ignore"
        x["reason"] = [f"Low importance: {x.get('impact') or 0} out of 100"] + list(x.get("reason") or [])[:2]
    return x


def temper(x):
    """The rules an Act call must pass; one that fails becomes Watch, with the reason first."""
    if x.get("call") not in ("buy", "sell"):
        return x
    h = x.get("headline", "")
    why = ("sorted by keyword rules only, with no AI reading" if any("eyword rules" in r for r in x.get("reason") or [])
           else "a broker's view, not news from the company" if BROKER.search(h)
           else "a live blog, not a single piece of news" if LIVE_BLOG.search(h)
           else "a round-up of several stocks" if ROUNDUP.search(h)
           else None)
    if why:
        x["call"], x["checked"] = "watch", why
        x["reason"] = [f"Kept at Watch: {why}"] + list(x.get("reason") or [])[:2]
    return x


REVIEW = """You check Act alerts before PulsEdge sends them to retail investors in India. An Act alert says: this news is
worth acting on today. Keep one only if all four hold:
1. New, company-specific information: results, an order or contract, a deal, a fund raise, a regulator's action, a
   management change. Not a report that the share price already moved, not a broker's rating or price target, not a
   market round-up or live blog.
2. Material for that company: large relative to its size, not routine.
3. The direction for the share price follows clearly from the news itself.
4. Not already in the price: if the headline says the stock already jumped or fell sharply on this news, it is too late.
Reply with JSON only: {"items": [{"i": 0, "keep": true, "why": "under 12 words"}]} with one entry per alert.
When unsure, keep is false."""


def ask_json(url, key, model, system, user, max_tokens=2000):
    """One chat request to an OpenAI-compatible API that must answer with a JSON object."""
    body = {"model": model, "temperature": 0, "max_tokens": max_tokens, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if "generativelanguage.googleapis.com" in url:
        body["reasoning_effort"] = "low"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json", "Accept": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=AI_TIMEOUT) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {e.read()[:300]!r}")
    content = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", data["choices"][0]["message"]["content"] or "")
    return json.loads(content[content.find("{"):content.rfind("}") + 1])


def review_act(items, cands=None):
    """Second opinion on Act calls. Each one the reviewing model doesn't confirm becomes Watch. If no model answers,
    the calls stand as they are (the rules in temper() have already run). Returns how many were downgraded."""
    act = [x for x in items if x.get("call") in ("buy", "sell")]
    if not act:
        return 0
    cands = ai_candidates() if cands is None else cands
    # one model judges every batch, so the bar doesn't move from run to run: the largest first (on the past alerts
    # gpt-oss-120b answered consistently; a smaller model confirmed 0 of 15 in one batch and 9 of 15 in the next)
    cands = sorted(cands, key=lambda c: 0 if "120b" in c[2] else 1 if "70b" in c[2] else 2)
    rows = [f"{n}. [{x.get('source', '')}] {x['headline']}"
            + (f" — {x.get('original', '')[:220]}" if x.get("original") and x.get("original") != x["headline"] else "")
            + f"  (alert: {x['call'].upper()} {', '.join(t['symbol'] for t in x.get('tickers') or []) or 'no stock named'})"
            for n, x in enumerate(act)]
    for url, key, model in cands:
        verdict = None
        for attempt in (1, 2):
            try:
                out = ask_json(url, key, model, REVIEW, "Act alerts:\n" + "\n".join(rows))
                verdict = {int(v["i"]): v for v in out.get("items", []) if isinstance(v, dict) and "i" in v}
                break
            except Exception as e:
                msg = str(e)
                log(f"  second check, {model}: {brief(msg)}")
                # over a per-minute limit: wait and ask the same model again, so one model judges every alert
                if attempt == 1 and msg.startswith("HTTP 429") and not DAILY.search(msg):
                    time.sleep(min(15.0, retry_after(msg, 10)))
                    continue
                break
        if not verdict:
            continue
        down = 0
        for n, x in enumerate(act):
            v = verdict.get(n)
            if v is None:
                continue
            if v.get("keep") is True:
                x["checked"] = "confirmed by a second AI check"
            else:
                why = str(v.get("why") or "not confirmed by a second AI check")[:90]
                x["call"], x["checked"] = "watch", why
                x["reason"] = [f"Kept at Watch: {why}"] + list(x.get("reason") or [])[:2]
                down += 1
        log(f"  second check ({model}): {len(act) - down} of {len(act)} Act calls confirmed, {down} kept at Watch")
        return down
    log("  second check: no model answered; Act calls stand after the rules")
    return 0


def add_quotes(items, limit=80):
    """While NSE is open, record each named stock's price and its move since the previous close on the items that
    matter (not Ignore): how far it had already moved when the alert went out (pulsedge-bot/quotes.py)."""
    try:
        import quotes
        if not quotes.market_open():
            return 0
        want = [x for x in items if x.get("call") != "ignore" and x.get("tickers")]
        syms = {t["symbol"] for x in want for t in x["tickers"]}
        got = quotes.quotes(sorted(syms)[:limit])
        for x in want:
            q = {t["symbol"]: got[t["symbol"]] for t in x["tickers"] if t["symbol"] in got}
            if q:
                x["quotes"] = q
        if want:
            log(f"  prices at alert time: {len(got)} of {len(syms)} stocks")
        return len(got)
    except Exception as e:                     # prices are a nice-to-have; never stop a run for them
        log(f"  prices at alert time skipped ({type(e).__name__}: {str(e)[:120]})")
        return 0


def to_item(it, r, known):
    """One feed.json entry from a collected headline and its classification (also used by fast_lane.py)."""
    if it.get("section_hint") == "global":
        r["section"] = "global"
        if not r.get("sectors"):
            r["sectors"] = global_themes(it["headline"] + " " + it["summary"])[1]
    tickers = [t for t in r["tickers"] if t["symbol"].upper() in known]
    return tidy_words(set_aside(temper({
        "id": it["key"], "time": it["time"].isoformat(timespec="seconds"), "headline": it["headline"],
        "source": it["source"], "url": it["url"] if it["url"].startswith("http") else "",
        "section": r["section"], "call": r["call"], "horizon": r["horizon"], "direction": r["direction"],
        "tickers": tickers, "sectors": r["sectors"][:4],
        "impact": max(0, min(100, int(r["impact"]))), "confidence": max(0, min(100, int(r["confidence"]))),
        "category": r["category"], "action": r["action"], "reason": r["reason"][:3], "risks": r["risks"][:3],
        # the same item in everyday words, for the terminal's Simple view
        "plain": str(r.get("plain") or "")[:220], "why": str(r.get("why") or "")[:260], "check": str(r.get("check") or "")[:200],
        "original": it["summary"][:300] or it["headline"],
    })))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    sources = load_json(os.environ.get("PULSEDGE_SOURCES") or os.path.join(HERE, "sources.json"), {}).get("sources", [])
    refresh_universe(a.dry_run)
    universe = load_universe()
    seen = load_json(STATE, {})
    log(f"Collecting from {len(sources)} sources at {NOW:%Y-%m-%d %H:%M} IST")
    raw = collect(sources)

    fresh, batch_keys = [], set()
    for it in raw:
        k = key_of(it["headline"])
        t = it["time"] or NOW
        if k in seen or k in batch_keys or NOW - t > MAX_AGE:
            continue
        batch_keys.add(k)
        it["key"], it["time"] = k, t
        fresh.append(it)
    # posts the fast lane (fast_lane.py) already sorted between runs go into the feed as they are: no second AI call
    early = [x for x in load_json(os.path.join(DATA, "fast.json"), {}).get("items", [])
             if x.get("id") and x["id"] not in seen and parse_time(x.get("time", "")) and NOW - parse_time(x["time"]) <= MAX_AGE]
    taken = {x["id"] for x in early}
    fresh = [x for x in fresh if x["key"] not in taken]
    fresh.sort(key=lambda x: x["time"], reverse=True)
    glob = [x for x in fresh if x.get("section_hint") == "global"][:25]   # global news must not crowd out Indian items
    fresh = sorted([x for x in fresh if x.get("section_hint") != "global"][:125] + glob, key=lambda x: x["time"], reverse=True)                                   # cap per run to bound cost
    log(f"{len(raw)} collected, {len(fresh)} new")

    # AI provider: Claude if a key is set, else the free models in ai_candidates(), else keyword rules
    cands = [] if os.environ.get("ANTHROPIC_API_KEY") else ai_candidates()
    provider = "claude" if os.environ.get("ANTHROPIC_API_KEY") else "compat" if cands else None
    use_ai = provider is not None
    batch_size = BATCH if provider == "claude" else 20      # free tiers count requests, so fewer and larger ones go further
    log(f"classifier: {provider or 'keyword rules'}" + (f" ({len(cands)} models to fall back on)" if cands else ""))
    # never-news filings skip the AI; everything else goes to it in batches
    routine = [x for x in fresh if provider == "compat" and PREFILTER.search(x["headline"]) and not SIGNAL.search(x["headline"])]
    ask = [x for x in fresh if not any(x is r for r in routine)]
    batches = [(ask[i:i + batch_size], use_ai) for i in range(0, len(ask), batch_size)] + ([(routine, False)] if routine else [])
    dead, resting = set(), {}                  # models gone for this run; models to leave alone until a given time
    ai_until = time.time() + 7 * 60            # after this the run finishes on keyword rules, to stay inside the job's time limit
    by_ai, used, errors = 0, {}, []
    classified = []

    def try_models(chunk):
        """The first answer from the models in order, skipping those that are gone or resting."""
        for ci, cand in enumerate(cands):
            if ci in dead or resting.get(ci, 0) > time.time():
                continue
            for attempt in (1, 2):
                try:
                    res = classify_compat(chunk, universe, *cand)
                    used[cand[2]] = used.get(cand[2], 0) + len(res)
                    return res
                except Exception as e:
                    msg = str(e)
                    note = f"{cand[2]}: {brief(msg)}"
                    log(f"  {note}")
                    if note not in errors:
                        errors.append(note)
                    if re.match(r"HTTP (400|401|403|404)", msg) or (msg.startswith("HTTP 429") and DAILY.search(msg)):
                        dead.add(ci)                   # retired, not allowed, or out of quota for the day
                    elif msg.startswith("HTTP 429"):   # over a per-minute limit: rest as long as the provider asks
                        resting[ci] = time.time() + retry_after(msg, 60)
                    elif attempt == 1 and msg.startswith("HTTP 5") and time.time() < ai_until:
                        time.sleep(3)                  # busy: one more try before moving on
                        continue
                    else:                              # still busy, or slow (a timeout costs 75 s, so rest longer)
                        resting[ci] = time.time() + (30 if msg.startswith("HTTP 5") else 120)
                    break
        return None

    for bi, (chunk, wants_ai) in enumerate(batches):
        res = None
        if wants_ai and provider == "claude":
            try:
                res = classify_claude(chunk, universe)
            except Exception as e:
                log(f"  AI classification failed ({type(e).__name__}: {e}); using keyword rules for this batch")
        elif wants_ai and time.time() < ai_until:
            res = try_models(chunk)
            if res is None:
                # every model is resting: wait for the first to come back, if that is soon and time allows
                back = min((t for i, t in resting.items() if i not in dead), default=None)
                if back is not None and back - time.time() <= 70 and back < ai_until:
                    wait = max(0.0, back - time.time()) + 0.5
                    log(f"  every model is resting; waiting {wait:.0f} s")
                    time.sleep(wait)
                    res = try_models(chunk)
            if res is None:
                log("  no AI model answered; using keyword rules for this batch")
        by_ai += len(res or {})
        if res is None:
            res = classify_rules(chunk, universe)
        known = {s["symbol"] for s in universe}
        for n, it in enumerate(chunk):
            classified.append(to_item(it, res.get(n) or classify_rules([it], universe)[0], known))
        if wants_ai:
            time.sleep(4 if provider == "compat" else 1)      # stay under the free tiers' requests-per-minute limits
    if provider == "compat":
        review_act(classified, cands)
    add_quotes(classified)
    if use_ai:
        log(f"classified {len(classified)}: {by_ai} by AI, {len(routine)} routine filings set aside by rule, {len(classified) - by_ai - len(routine)} by keyword rules")
        if not a.dry_run and classified:
            # a short history of how the AI step went, so a quota or outage shows up without reading run logs
            path = os.path.join(os.path.dirname(STATE), "ai.json")
            runs = load_json(path, {}).get("runs", [])
            runs.append({"time": NOW.isoformat(timespec="minutes"), "new": len(classified), "ai": by_ai, "routine": len(routine),
                         "rules": len(classified) - by_ai - len(routine), "models": used, "errors": errors[:6]})
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"note": "The last 60 runs of the AI classifier: items sorted by AI, set aside as routine, or left to keyword rules.",
                           "runs": runs[-60:]}, fh, indent=1, ensure_ascii=False)

    if early:
        log(f"{len(early)} items from the fast lane, sorted there already")
        classified += early

    if a.dry_run:
        for c in classified[:20]:
            log(f"  {c['call'].upper():6} {c['impact']:3} {','.join(t['symbol'] for t in c['tickers']) or '-':20} {c['headline'][:90]}")
            if c["plain"] or c["why"]:
                log(f"         plain: {c['plain'][:110]} | why: {c['why'][:110]} | check: {c['check'][:80]}")
        log(f"dry run: {len(classified)} items classified, nothing written")
        return

    # merge into feed.json (newest first, last KEEP_DAYS days, about 400)
    feed_path = os.path.join(DATA, "feed.json")
    feed = load_json(feed_path, {"items": []})
    cutoff = NOW - timedelta(days=KEEP_DAYS)
    old = [x for x in feed.get("items", []) if not x.get("sample") and parse_time(x.get("time", "")) and parse_time(x["time"]) > cutoff]
    # today's rules apply to items already in the feed too, so a better rule tidies them on the next run
    for x in old:
        bad = wrong_tags(x.get("headline", "") + " " + x.get("original", ""), [t["symbol"] for t in x.get("tickers") or []], universe,
                         x.get("headline", "")) if x.get("kind") != "deal" else []
        if bad:
            x["tickers"] = [t for t in x["tickers"] if t["symbol"] not in bad]
        set_aside(x)
        tidy_words(x)
    # keep every flagged item (watch/act, deals) for KEEP_DAYS; "ignore" items fill up to 400 in total,
    # otherwise the flood of routine NSE filings pushes yesterday's important items out within hours
    pool = sorted(classified + old, key=lambda x: x["time"], reverse=True)
    flagged = [x for x in pool if x.get("call") != "ignore"][:400]
    routine = [x for x in pool if x.get("call") == "ignore"][:max(100, 400 - len(flagged))]
    items = sorted(flagged + routine, key=lambda x: x["time"], reverse=True)
    today = [x for x in items if x["time"][:10] == NOW.strftime("%Y-%m-%d")]
    calls = {c: sum(1 for x in today if x["call"] == c) for c in ("buy", "sell", "watch", "ignore")}
    reasons = {}
    for x in today:
        if x["call"] == "ignore":
            reasons[x["category"] or "Other"] = reasons.get(x["category"] or "Other", 0) + 1
    out = {
        "updated": NOW.isoformat(timespec="seconds"),
        "items": items,
        "digest": {"date": NOW.strftime("%Y-%m-%d"), "act": calls["buy"] + calls["sell"], "watch": calls["watch"],
                   "ignored": calls["ignore"],
                   "reasons": [{"label": k, "count": v} for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])[:6]]},
    }
    if classified or not os.path.exists(feed_path):
        with open(feed_path, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)

    for c in classified:
        seen[c["id"]] = NOW.isoformat(timespec="seconds")
    week = (NOW - timedelta(days=7)).isoformat()
    seen = {k: v for k, v in seen.items() if v > week}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(seen, fh)
    log(f"wrote {len(classified)} new items; feed has {len(items)}")


if __name__ == "__main__":
    main()
