"""Which listed companies a headline is about.

match_tickers(text, universe) gives the NSE symbols; the keyword rules use them as they are and the free AI models may
only choose from them, so a wrong name here ends up on the wrong company's page. Three rules keep names apart:
1. A filing ("Indigo Paints Limited: ...", "ATUL: CO TO ...") is about the company that made it and no other.
2. Longer names are read first, so "Reserve Bank of India" is not Bank of India and "PVR Inox" is not Inox India.
3. Names that are also everyday words (oil, solar, supreme, BSE) count only as part of a company's name.
"""
import re

DROP = re.compile(r"\b(limited|ltd|india|industries|corporation|company|co)\b")
END = re.compile(r"(\s+(limited|ltd|company|co|corporation|corp|india))+$")
# well-known names that contain a listed company's name but are not it
OTHERS = ["reserve bank of india", "central bank of india", "south indian bank", "indian banks association", "supreme court",
          "oil and gas", "new india assurance", "government of india", "cyient dlm", "tata motors pv", "tata motors passenger",
          "embassy developments", "embassy one"]
# everyday words, and the exchanges: these need "Ltd", "shares", "Industries" and so on right after them
EVERYDAY = {"oil", "coal", "idea", "clean", "solar", "supreme", "urban", "engineers", "cements", "page", "pi", "rec",
            "inox", "godrej", "aarti", "minda", "balkrishna", "graphite", "persistent", "signature", "choice", "sci",
            "nava", "force", "star", "swan", "apar"}
# two-word names that are also ordinary phrases: every word must be capitalised, outside all-capitals wire lines
PHRASES = {"global health", "power finance", "prime focus", "blue star", "black box", "data patterns"}
AFTER = r"(?= (?:ltd|limited|industries|india|corporation|shares?|stock|q[1-4]|s (?:shares?|q[1-4])) )"
# BSE and MCX are listed companies and also the place things trade: "on BSE", "BSE 500", "NSE, BSE holidays" and
# "MCX gold" are the place; anything else ("BSE gets Sebi's approval", "Angel One, BSE fall 6%") is the company
EXCHANGES = {"bse", "mcx"}
PLACE_BEFORE = (r"(?:(?<= add on)|(?<= bullish on)|(?<! on)(?<! nse)(?<! nse and)(?<! nse or)(?<! nse vs)(?<! nse xx)(?<! from)"
                r"(?<! the)(?<! direct)(?<! against)(?<! a)(?<! for)(?<! prudential)(?<! life)(?<! edelweiss)(?<! zerodha))")
PLACE_AFTER = (r"(?! (?:\d|xx nse|and nse|or nse|nse|sensex|midcap|smallcap|largemid|top \d|total|liquid|sme|main|filing|listing|listed|"
               r"trading|traders|holiday|muhurat|bulk|gold|silver|copper|crude|natural|rates?|prices?|bullion (?!index)) ?)")
# "Emami Paper Mills", "IDBI Trusteeship": the next word makes it another company
OTHER_FIRM = (r"(?! (?:paints?|paper|sugar|trusteeship|infrastructure|infra|engineering|finance|fincorp|capital|power|energy|cements?|"
              r"hotels|pharma\w*|foods?|chemicals?|motors|steels?|textiles?|fashion|realty|housing|insurance|life|securities|amc|"
              r"mutual|prudential|foundation|trust|drugs|aluminium|oil|solar|polymers?|wind|wiring|dlm|gilts|enviro|agro\w*|consumer|properties|logistics|terminals|auto|electricals?|"
              r"polymers?|plastics?|retail|spinning|lifesciences|laboratories|technologies|projects|ventures|bank|petro\w*|invit|reit) )")
FILING = re.compile(r"^\s*(?:the exchange (?:had|has) sought clarification from\s+)?(.{2,90}?)"
                    r"(?:\s*:(?:\s|(?=[A-Z₹]))|\s[-–]\s|\s+(?:has|have) (?:informed|submitted|intimated)\b|\s+(?=with respect to|for the quarter))", re.I)
# everyday names that differ from the registered one
ALSO = {"sbi": "SBIN", "l&t": "LT", "airtel": "BHARTIARTL", "zomato": "ETERNAL", "vedanta aluminium": "VAML",
        # arms that aren't listed themselves: their news is the parent's
        "tata power renewable energy": "TATAPOWER", "iifl home finance": "IIFL", "iifl samasta finance": "IIFL",
        "idbi capital markets & securities": "IDBI", "jm financial services": "JMFINANCIL",
        "signature global": "SIGNATURE", "voda idea": "IDEA",
        "power grid corporation": "POWERGRID", "power grid corp": "POWERGRID", "jio financial": "JIOFIN",
        "dr reddy": "DRREDDY", "dr reddy laboratories": "DRREDDY", "divi": "DIVISLAB", "divi lab": "DIVISLAB", "divi laboratories": "DIVISLAB"}
_cache = {}


def plain(s):
    return " ".join(re.sub(r"[^a-z0-9& ]", " ", re.sub(r"['’]s\b", " ", str(s).lower()).replace("’", " ")).split())


def names(universe):
    """[(phrase, symbol or None, needs a company word after it)], longest first; and {symbol: full name}."""
    key = (id(universe), len(universe))
    if key not in _cache:
        rows, full = {}, {}
        for s in universe:
            whole = re.sub(r"(\s+(limited|ltd))+$", "", plain(re.sub(r"\([^)]*\)", " ", s["name"])))
            short = " ".join(DROP.sub(" ", whole).split())
            full[s["symbol"]] = whole
            for p in (whole, short, plain(s["symbol"])):
                if len(p) > 2 and not p.endswith((" of", " and")):
                    rows.setdefault(p, s["symbol"])
        for p, sym in ALSO.items():
            if sym in full:
                rows.setdefault(p, sym)
        for p in OTHERS:
            rows.setdefault(p, None)
        order = sorted(rows.items(), key=lambda kv: -len(kv[0]))

        def tail(p, sym):
            if p in EXCHANGES:
                return PLACE_AFTER
            if p in EVERYDAY:
                return AFTER
            if not sym:
                return ""
            # "Emcure Pharma" is Emcure Pharmaceuticals: the next word of its own name is never another company's
            more = full[sym][len(p) + 1:].split() if full[sym].startswith(p + " ") else []
            return f"(?:(?= {re.escape(more[0][:5])})|{OTHER_FIRM})" if more else OTHER_FIRM
        _cache.clear()
        _cache[key] = ([(p, sym, re.compile((PLACE_BEFORE if p in EXCHANGES else "") + " " + re.escape(p) + tail(p, sym) + "(?= )"))
                        for p, sym in order], full)
    return _cache[key]


def full_first(rows):
    return {p: sym for p, sym, _ in rows if sym and " " not in p}


def filer(headline, universe):
    """(is it a company's own filing or wire line, that company's symbol if it is in the universe)."""
    m = FILING.match(headline)
    if not m:
        return False, None
    raw, rest = m.group(1), headline[m.end():]
    who = re.sub(r"^(the|m s) ", "", plain(raw))
    base = END.sub("", " " + who).strip()
    bare = END.sub("", " " + plain(re.sub(r"\([^)]*\)", " ", raw))).strip()        # "Tata Teleservices (Maharashtra) Limited"
    rows, full = names(universe)
    for p, sym, _ in rows:
        if sym and (p == who or END.sub("", " " + p).strip() in (base, bare)):
            return True, sym
    words = who.split()
    if len(words) > 3 and words[0] in full_first(rows) and re.search(rf" {re.escape(words[0])}( limited| ltd)?$", who):
        return True, full_first(rows)[words[0]]                 # "BEML GETS DEFENCE ORDER BEML LIMITED: ..."
    # "STAR HEALTH: ...", "PAGE IND: ...", "FORTIS HEALTH: ..."
    starts = [sym for sym, w in full.items() if len(base.split()) > 1 and w.startswith(base)]
    if len(starts) == 1:
        return True, starts[0]
    several = re.search(r",| (vs|versus|to|and other|says|on|in) ", " " + raw.lower() + " ")       # a headline, not a name
    own = (len(words) <= 9 and not several and re.search(r"\b(limited|ltd|bank|trust)$", who)) or re.match(r"\s*(co|company)\b", rest, re.I) \
        or re.search(r"\b(has|have) (informed|submitted|intimated)\b", m.group(0), re.I)
    return bool(own), None


def match_tickers(text, universe, headline=None):
    own, sym = filer(headline or text, universe)
    return ([sym] if sym else []) if own else mentions(text, universe)[:6]


def mentions(text, universe):
    """Every listed company named in the text, longer names first."""
    text = re.sub(r"[:;,|]", " xx ", re.sub(r"[’']s\b", " ", text, flags=re.I))       # "to Trident: Textile stocks" is no name
    shout = sum(c.isupper() for c in text) > .6 * max(1, sum(c.isalpha() for c in text))
    big = {w for m in re.findall(r"[A-Z0-9][\w&-]*", text) for w in plain(m).split()}
    t, hits = " " + plain(text) + " ", []
    for p, s, rx in names(universe)[0]:
        if f" {p} " not in t:
            continue
        w = p.split()          # outside all-capitals lines a name starts with a capital: "persistent inflation" isn't one
        if s and not shout and not (set(w) <= big if p in PHRASES else w[0] in big):
            continue
        t, n = rx.subn(" ~", t)
        if n and s and s not in hits:
            hits.append(s)
    return hits


def wrong_tags(text, symbols, universe, headline=None):
    """The symbols an earlier, looser match put on this text although the name in it is someone else's ("Indigo Paints")."""
    head = headline or text
    if re.match(r"\s*(bulk|block) deal", head, re.I):          # tagged from NSE's own list (flows.py)
        return []
    own, sym = filer(head, universe)
    m = FILING.match(head)
    if own and not sym and m:                   # the company that filed isn't in the universe: its name is nobody else's
        text = re.sub(re.escape(END.sub("", " " + re.sub(r"[.,\s]+(limited|ltd)\.?$", "", m.group(1), flags=re.I)).strip()), " ", text, flags=re.I)
        text = text if text.strip() else " "
    real, t, full, out = set(mentions(text, universe)) | {sym}, " " + plain(head + " " + text) + " ", names(universe)[1], []
    for s in symbols:
        if s in full and s not in real:
            loose = " ".join(DROP.sub(" ", full[s]).split())
            if f" {loose} " in t or f" {plain(s)} " in t:
                out.append(s)
    return out
