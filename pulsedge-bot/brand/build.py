"""Makes every PulsEdge logo and social picture:  python build.py OUT_FOLDER
Needs shapely, fonttools, uharfbuzz, pillow, and node with playwright. Downloads the brand font (Anek Latin, OFL)."""
import io, json, os, subprocess, sys, urllib.request
from datetime import datetime
from pathlib import Path
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image
import mark as mk

OUT = Path(sys.argv[1]).resolve()
HERE = Path(__file__).resolve().parent
TMP = OUT / "_work"
TMP.mkdir(parents=True, exist_ok=True)
FONT = "https://raw.githubusercontent.com/google/fonts/main/ofl/aneklatin/AnekLatin%5Bwdth%2Cwght%5D.ttf"
M = mk.build()
BLUE = mk.BLUE


def wordmark(text="PulsEdge", track=-30):
    p = TMP / "anek.ttf"
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(FONT, timeout=40).read())
    f = instantiateVariableFont(TTFont(p), {"wdth": 125, "wght": 700})
    b = io.BytesIO(); f.save(b)
    font = hb.Font(hb.Face(b.getvalue())); buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(font, buf, {"kern": True})
    gs, order, x, d = f.getGlyphSet(), f.getGlyphOrder(), 0, ""
    upm = f["head"].unitsPerEm
    for i, q in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")); gs[order[i.codepoint]].draw(TransformPen(pen, (1, 0, 0, -1, x + q.x_offset, 0)))
        d += pen.getCommands(); x += q.x_advance + track * upm / 1000
    cap = f["OS/2"].sCapHeight
    return {"d": d, "w": x, "cap": cap, "desc": 0.21 * upm}


W = wordmark()


def svg(w, h, body, bg=None):
    r = f'<rect width="{w:.2f}" height="{h:.2f}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}">{r}{body}</svg>'


def mark(c):
    return svg(M["w"], 100, mk.shapes(M, c))


def horizontal(c, ink):
    s = 52 / W["cap"]                      # capitals are 52% of the mark's height
    x = M["w"] + 20
    return svg(x + W["w"] * s, 100, mk.shapes(M, c) + f'<path transform="translate({x:.2f} 76) scale({s:.5f})" d="{W["d"]}" fill="{ink}"/>')


def stacked(c, ink):
    s = 30 / W["cap"]; w = W["w"] * s; x = (w - M["w"]) / 2
    return svg(w, 100 + 22 + 30 + W["desc"] * s, f'<g transform="translate({x:.2f} 0)">{mk.shapes(M, c)}</g><path transform="translate(0 152) scale({s:.5f})" d="{W["d"]}" fill="{ink}"/>')


def tile(bg, c, frac=.62, r=0):
    k = frac; w = M["w"] * k; rect = f'<rect width="100" height="100" rx="{r}" fill="{bg}"/>'
    return svg(100, 100, f'{rect}<g transform="translate({50 - w / 2:.2f} {50 - 50 * k:.2f}) scale({k})">{mk.shapes(M, c)}</g>')


# ---- every picture: (file, width, height, html, transparent) ----
JOBS = []
def add(file, w, h, body, clear=False, bg="transparent"):
    JOBS.append([file, w, h, f'<div style="width:{w}px;height:{h}px;position:relative;overflow:hidden;background:{bg}">{body}</div>', clear])
def fit(s, w=None, h=None, st=""):
    size = (f"width:{w}px;" if w else "") + (f"height:{h}px;" if h else "")
    return s.replace("<svg ", f'<svg style="display:block;{size}{st}" ', 1)
def logo(name, s, px):
    (OUT / "logos").mkdir(exist_ok=True); (OUT / "logos" / f"{name}.svg").write_text(s)
    vb = [float(v) for v in s.split('viewBox="')[1].split('"')[0].split()]
    add(f"logos/{name}.png", px, round(px * vb[3] / vb[2]), fit(s, px), True)


for n, c, ink in (("colour", mk.ON_WHITE, "#000"), ("on-blue", mk.ON_BLUE, "#fff"), ("on-black", mk.ON_BLACK, "#fff"), ("one-colour-black", "#000", "#000"), ("one-colour-white", "#fff", "#fff")):
    logo(f"logo-{n}", horizontal(c, ink), 2400); logo(f"logo-stacked-{n}", stacked(c, ink), 1400); logo(f"mark-{n}", mark(c), 900)
for n, bg, c in (("blue", BLUE, mk.ON_BLUE), ("black", "#000", mk.ON_BLACK), ("white", "#fff", mk.ON_WHITE)):
    logo(f"app-icon-{n}", tile(bg, c), 1024)

# the day's real headlines as spikes: time across, importance up
def spikes(w, h, base=.88, faint="#7a6bff", strong="#fff", sw=2):
    items = json.loads((HERE.parent.parent / "pulsedge/data/feed.json").read_text())["items"]
    day = {}
    for i in items:
        t = datetime.fromisoformat(i["time"]); day.setdefault(t.date(), []).append(((t.hour * 60 + t.minute) / 1440, i.get("impact") or 0)) if 7 <= t.hour < 20 else None
    pts = sorted(max(day.values(), key=len)); lo, hi = pts[0][0], pts[-1][0]; y0 = h * base
    d, top = "", sorted((p[1] for p in pts), reverse=True)[:7][-1]
    out = f'<path d="M0 {y0}H{w}" stroke="{faint}" stroke-width="{sw}"/>'
    for strongest in (False, True):
        d = ""
        for t, v in pts:
            if (v >= top) != strongest: continue
            x = w * (.04 + .92 * (t - lo) / ((hi - lo) or 1)); k = (v / 100) ** 1.4 * h * .8 + 2
            d += f"M{x - sw * 2.2:.1f} {y0}L{x:.1f} {y0 - k:.1f}L{x + sw * 2.2:.1f} {y0}"
        out += f'<path d="{d}" fill="none" stroke="{strong if strongest else faint}" stroke-width="{sw * (1.5 if strongest else 1)}" stroke-linejoin="round"/>'
    return f'<svg viewBox="0 0 {w} {h}" style="position:absolute;left:0;bottom:0;width:{w}px;height:{h}px">{out}</svg>'

def at(x, y, html, w=None, extra=""):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;{f"width:{w}px;" if w else ""}{extra}">{html}</div>'
def big(t, px, c="#fff"):
    return f'<div style="font:700 {px}px/1 Anek;font-stretch:125%;letter-spacing:-.035em;text-wrap:balance;color:{c}">{t}</div>'
def txt(t, px, c="#e1dcff", w=400):
    return f'<div style="font:{w} {px}px/1.4 Anek;color:{c}">{t}</div>'
HB = horizontal(mk.ON_BLUE, "#fff"); LINE = "Indian stock market news, filtered for the shares you own"; SITE = "adityasawant0503.github.io/pulsedge"
NOTE = "Educational information, not investment advice."
def pic(file, px, bg=BLUE, c=mk.ON_BLUE, frac=.54):
    add(file, px, px, fit(tile(bg, c, frac), px, px), bg=bg)

# profile pictures sit in a circle on every app, so the mark stays inside it
pic("instagram/profile.png", 1080); pic("telegram/channel-photo.png", 1024); pic("telegram/bot-photo.png", 1024, "#000", mk.ON_BLACK)
pic("whatsapp/profile.png", 1024); pic("youtube/profile.png", 800); pic("linkedin/page-logo.png", 800); pic("x/profile.png", 800); pic("facebook/profile.png", 1080)

def banner(file, w, h, box, head, lpx, spike=(1, .5), centre=False):
    x, y, bw = box
    a = "text-align:center;" if centre else ""
    lg = fit(HB, h=round(head * .95), st="margin:0 auto;" if centre else "")
    add(file, w, h, spikes(int(w * spike[0]), int(h * spike[1])) + at(x, y, lg + f'<div style="height:{head * .55}px"></div>' + big(LINE, head) + (f'<div style="height:{lpx * .7}px"></div>' + txt("Every headline marked Act, Watch or Ignore, with the reason.", lpx) if lpx else ""), bw, a), bg=BLUE)
banner("youtube/banner.png", 2560, 1440, (670, 580, 1220), 84, 0, (1, .3), True)
banner("linkedin/page-cover.png", 2256, 382, (640, 62, 1500), 66, 0, (1, .2))
banner("linkedin/personal-cover.png", 1584, 396, (560, 46, 960), 58, 26, (1, .24))
banner("x/header.png", 1500, 500, (90, 62, 1200), 66, 30, (1, .4))
banner("facebook/cover.png", 1640, 624, (200, 110, 1240), 74, 34, (1, .27), True)
banner("whatsapp/cover.png", 1920, 1080, (150, 190, 1500), 112, 46, (1, .42))
banner("website/share.png", 1200, 630, (72, 64, 1000), 72, 30, (1, .38))
banner("telegram/bot-description.png", 1280, 720, (80, 80, 1080), 78, 34, (1, .38))
add("youtube/watermark.png", 150, 150, fit(tile("#000", "#fff", .62), 150, 150), True)
add("email/signature-logo.png", 720, round(720 * 100 / float(horizontal(mk.ON_WHITE, "#000").split('viewBox="0 0 ')[1].split()[0])), fit(horizontal(mk.ON_WHITE, "#000"), 720), True)

# Instagram story highlight covers: a plain word reads better than an icon at that size
for i, t in enumerate(("Start", "Alerts", "Results", "Plans", "Reviews", "Help")):
    bg, c = ((BLUE, "#fff"), ("#000", "#fff"), ("#fff", "#000"))[i % 3]
    add(f"instagram/highlight-{t.lower()}.png", 1080, 1920, at(0, 0, f'<div style="height:1920px;display:grid;place-items:center;text-align:center">{big(t, 150, c)}</div>', 1080), bg=bg)

def post(file, h, bg, parts, ink="#fff", faint=None, spike=0):
    c = {BLUE: mk.ON_BLUE, "#000": mk.ON_BLACK, "#fff": mk.ON_WHITE}[bg]; soft = {"#fff": "#5c5c5c", "#000": "#b5b5b5"}.get(bg, "#e1dcff")
    s = spikes(1080, spike, .8, faint or "#7a6bff", ink, 2) if spike else ""
    add(file, 1080, h, (f'<div style="position:absolute;left:0;bottom:150px;width:1080px;height:{spike}px">{s}</div>' if s else "") + at(80, 84, fit(horizontal(c, ink), h=78)) + at(80, 250, parts(ink, soft), 920) + at(80, h - 108, f'<div style="display:flex;justify-content:space-between">{txt("@pulsedge.in", 30, ink, 600)}{txt(NOTE, 26, soft)}</div>', 920), bg=bg)
label = lambda t, bg, c, say, soft, ink: f'<div style="display:flex;align-items:center;gap:36px;padding:34px 0;border-top:3px solid {ink}"><span style="width:250px;text-align:center;background:{bg};color:{c};font:700 46px/1 Anek;padding:22px 0 16px;border-radius:10px;box-sizing:border-box;{"box-shadow:inset 0 0 0 3px #b5b5b5;" if t == "Ignore" else ""}">{t}</span>{txt(say, 44, ink)}</div>'
post("instagram/post-1-what-it-is.png", 1350, BLUE, lambda i, s: big("Hundreds of headlines a day. Which ones are about your shares?", 96, i) + '<div style="height:44px"></div>' + txt("PulsEdge reads them all and tells you which to read first, in plain words.", 42, s), spike=360)
post("instagram/post-2-labels.png", 1350, "#fff", lambda i, s: big("Three labels. That’s it.", 104, i) + '<div style="height:70px"></div>' + label("Act", BLUE, "#fff", "Read this now", s, i) + label("Watch", "#000", "#fff", "Keep an eye on it", s, i) + label("Ignore", "#fff", "#5c5c5c", "Safe to skip", s, i) + '<div style="height:30px"></div>' + txt("Every label comes with the reason. What you do about it is always your decision.", 38, s), "#000")
post("instagram/post-3-track-record.png", 1350, "#000", lambda i, s: big("We publish our misses.", 124, i) + '<div style="height:48px"></div>' + txt("Every alert with an up or down arrow is checked against the closing price 1 and 5 trading days later. Right or wrong, it stays on the page.", 44, s) + '<div style="height:44px"></div>' + txt("Track record: link in bio", 44, i, 600), faint="#4a4a4a", spike=330)
post("instagram/story.png", 1920, BLUE, lambda i, s: '<div style="height:180px"></div>' + big("See today’s news on your shares.", 128, i) + '<div style="height:48px"></div>' + txt("Free for 5 trading days. No card needed.", 48, s), spike=520)
add("youtube/thumbnail-blank.png", 1280, 720, spikes(1280, 300) + at(60, 54, fit(HB, h=74)) + at(60, 190, big("Your title here, in six words", 120), 1100), bg=BLUE)

# website icons
for n, px, bg, frac in (("apple-touch-icon", 180, BLUE, .66), ("icon-192", 192, BLUE, .66), ("icon-512", 512, BLUE, .66), ("icon-512-maskable", 512, BLUE, .52)):
    add(f"website/{n}.png", px, px, fit(tile(bg, mk.ON_BLUE, frac), px, px), bg=bg)
add("website/favicon-256.png", 256, 256, fit(tile(BLUE, mk.ON_BLUE, .84, 18), 256, 256), True)

(TMP / "jobs.json").write_text(json.dumps(JOBS)); (TMP / "shoot.js").write_text("""
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{const D=__dirname,J=JSON.parse(fs.readFileSync(D+'/jobs.json'));const b=await chromium.launch();
const css="<style>@font-face{font-family:Anek;src:url(file://"+D+"/anek.ttf);font-weight:100 800;font-stretch:75% 125%}body{margin:0}</style>";
await Promise.all([0,1,2,3].map(async k=>{const p=await b.newPage();for(let i=k;i<J.length;i+=4){const [f,w,h,html,clear]=J[i];const t=D+'/p'+k+'.html';fs.writeFileSync(t,'<!DOCTYPE html><meta charset=utf-8>'+css+html);
await p.setViewportSize({width:w,height:h});await p.goto('file://'+t);await p.evaluate(()=>document.fonts.ready);const o=path.join(D,'..',f);fs.mkdirSync(path.dirname(o),{recursive:true});await p.screenshot({path:o,omitBackground:clear});}}));await b.close()})();""")
subprocess.run(["node", str(TMP / "shoot.js")], check=True)
fav = Image.open(OUT / "website/favicon-256.png")
for px in (16, 32, 48, 64): fav.resize((px, px), Image.LANCZOS).save(OUT / f"website/favicon-{px}.png")
fav.save(OUT / "website/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
Image.open(OUT / "website/share.png").convert("RGB").save(OUT / "website/share.jpg", quality=90); (OUT / "website/share.png").unlink()
(OUT / "website/mark.svg").write_text(mark(mk.ON_WHITE))
for f in TMP.iterdir(): f.unlink()
TMP.rmdir(); print(sum(1 for _ in OUT.rglob("*.*")), "files in", OUT)
