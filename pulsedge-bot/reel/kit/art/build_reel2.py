# Builds reel.html + cover.html (1080x1920, light cream) for FD vs kitchen PART 2 (Tax / Time / Mix).
# Safe zones: nothing important above y=220, below y=1480, or right of x=930.
# usage: python3 -I build_reel.py <reel_dir>
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import *
D = sys.argv[1]

def P(l, c, d=0.0):  # pop attributes
    return f'class="pop" data-l="{l}" data-c="{c}" data-d="{d}"'
def TW(spec, l, c, d=0.0, dur=0.6, fade=False):
    return f'class="tw" data-tw="{spec}" data-l="{l}" data-c="{c}" data-d="{d}" data-dur="{dur}"' + (' data-fade="1"' if fade else "")

def anim_bag(frac, inner, tagsvg, l, cfill, dfill=0.0):
    s = bag(frac, inner, tag_svg=tagsvg)
    h = re.search(r'data-h="(\d+)"', s).group(1)
    return s.replace('<g class="fill"', f'<g {TW(f"ty:{h}:0", l, cfill, dfill, 1.1)}', 1)

import math
# ---- Part 2 scenes: "So how do people fight back?"  Tax / Time / Mix. Same engine as Part 1.
MONO = 'font-family="PlexMono,monospace" font-weight="600" letter-spacing="2"'
def lever(n, words, col):
    return (f'<div style="display:flex;align-items:center;gap:20px;margin-bottom:34px;font:600 32px/1 PlexMono,monospace;letter-spacing:.14em">'
            f'<i style="font-style:normal;width:64px;height:64px;border-radius:50%;background:{col};color:#fff;display:flex;align-items:center;justify-content:center;font:700 36px/1 Plex,sans-serif;letter-spacing:0">{n}</i>{words}</div>')
def lock(x, y, col):
    return (f'<path d="M{x+5} {y+12} v-5 a7 7 0 0 1 14 0 v5" fill="none" stroke="{col}" stroke-width="3.5"/>'
            f'<rect x="{x}" y="{y+11}" width="24" height="19" rx="4" fill="{col}"/>')

inner0 = f'''<g {P(0,0,0.3)}><rect x="222" y="312" width="236" height="118" rx="14" fill="#f4efe6" opacity=".94"/>
  <text x="340" y="382" text-anchor="middle" font-size="70" font-weight="700" fill="#e0503a">₹4,568</text>
  <text x="340" y="418" text-anchor="middle" font-size="26" font-weight="700" fill="#16182d" letter-spacing="2">STILL SHORT</text></g>
  <text x="340" y="612" text-anchor="middle" font-size="66" font-weight="700" fill="#fff">+₹4,472</text>
  <text x="340" y="652" text-anchor="middle" font-size="24" font-weight="700" fill="#fff" letter-spacing="2">YOUR FD, AFTER TAX</text>'''
chips = '<div style="display:flex;gap:18px;margin-top:8px">' + "".join(
    f'<div {P(0,1,0.15+0.18*i)} style="background:#16182d;color:#f4efe6;border-radius:999px;padding:18px 34px;font-size:42px;font-weight:700"><span style="color:#a7a9bb">{i+1}</span> {w}</div>'
    for i, w in enumerate(("Tax", "Time", "Mix"))) + "</div>"

R_FD = 230 * .66; R_PPF = R_FD * math.sqrt(7100 / 6500)   # coins drawn to scale by area
fd_coin = coin_pie(keep_label=False).replace('class="bite" data-to="40,-26"', TW("txy:0,0:40,-26", 1, 0, 0.7, 0.45))
tax_svg = f'''<svg width="870" height="600" viewBox="0 0 920 640">
  <g {P(1,0,0.2)}><text x="228" y="40" text-anchor="middle" {MONO} font-size="28" fill="#585b70">FD · 6.5%</text>
  <g transform="translate(30 70) scale(.66)">{fd_coin}</g>
  <text x="219" y="347" text-anchor="middle" font-size="52" font-weight="700" fill="#16182d">₹4,472</text>
  <text x="219" y="380" text-anchor="middle" font-size="26" font-weight="600" fill="#16182d">you keep</text></g>
  <g {P(1,0,1.0)}><text x="228" y="520" text-anchor="middle" font-size="42" font-weight="700" fill="#e0503a">Tax −₹2,028</text></g>
  <g {P(1,1,0)}><text x="690" y="40" text-anchor="middle" {MONO} font-size="28" fill="#585b70">PPF · 7.1%</text>
  <ellipse cx="690" cy="452" rx="{R_PPF*.95:.0f}" ry="11" fill="rgba(22,24,45,.10)"/>
  <circle cx="690" cy="268" r="{R_PPF:.1f}" fill="#e3a12f"/>
  <circle cx="690" cy="268" r="{R_PPF*192/230:.1f}" fill="none" stroke="#f3c766" stroke-width="4"/>
  <circle cx="690" cy="268" r="{R_PPF:.1f}" fill="none" stroke="#c4831a" stroke-width="9"/>
  <text x="690" y="276" text-anchor="middle" font-size="64" font-weight="700" fill="#16182d">₹7,100</text>
  <text x="690" y="316" text-anchor="middle" font-size="26" font-weight="600" fill="#16182d">you keep</text></g>
  <g {P(1,1,0.6)}><text x="690" y="520" text-anchor="middle" font-size="42" font-weight="700" fill="#1c9467">Tax ₹0</text></g>
  <g {P(1,2,0)}><g transform="translate(512 568)"><rect width="356" height="56" rx="28" fill="#16182d"/>{lock(24, 9, "#f4efe6")}
    <text x="62" y="37" {MONO} font-size="24" fill="#f4efe6">CATCH: 15-YR LOCK</text></g></g>
</svg>'''

bumps = "M470 250 L505 202 L535 232 L570 155 L600 240 L635 186 L668 268 L705 176 L740 132 L772 196 L808 146 L840 160"
time_svg = f'''<svg width="870" height="568" viewBox="0 0 920 600">
  <g {P(2,0,0.2)}><rect x="40" y="70" width="340" height="320" rx="26" fill="#ebe4d6"/>
  <text x="70" y="120" {MONO} font-size="24" fill="#585b70">NEED IT SOON</text>
  <path d="M80 270 L340 238" stroke="#1c9467" stroke-width="8" stroke-linecap="round" fill="none"/>
  <text x="70" y="336" font-size="36" font-weight="700" fill="#16182d">Keep it steady</text>
  <text x="70" y="370" font-size="26" font-weight="500" fill="#585b70">e.g. FD, savings</text></g>
  <g {P(2,0,0.45)}><line x1="40" y1="470" x2="868" y2="470" stroke="#16182d" stroke-width="4"/>
  <path d="M856 458 L880 470 L856 482 Z" fill="#16182d"/><circle cx="40" cy="470" r="9" fill="#16182d"/>
  <path d="M40 492 v12 h340 v-12" stroke="#1c9467" stroke-width="4" fill="none"/>
  <text x="40" y="546" {MONO} font-size="24" fill="#585b70">NOW</text>
  <text x="880" y="546" text-anchor="end" {MONO} font-size="24" fill="#585b70">YEARS LATER</text></g>
  <g {P(2,1,0)}><rect x="420" y="70" width="460" height="320" rx="26" fill="#e6e0f4"/>
  <text x="450" y="120" {MONO} font-size="24" fill="#585b70">NEED IT IN YEARS</text>
  <path d="{bumps}" stroke="#5b3fd6" stroke-width="7" stroke-linejoin="round" stroke-linecap="round" fill="none"/>
  <text x="450" y="336" font-size="36" font-weight="700" fill="#16182d">Can ride the bumps</text>
  <text x="450" y="370" font-size="26" font-weight="500" fill="#585b70">e.g. stock index funds</text>
  <path d="M420 492 v12 h460 v-12" stroke="#5b3fd6" stroke-width="4" fill="none"/></g>
  <g {P(2,3,0)}><path d="M635 186 L668 268 L705 176" stroke="#e0503a" stroke-width="9" stroke-linejoin="round" stroke-linecap="round" fill="none"/>
  <circle cx="668" cy="268" r="11" fill="#e0503a"/></g>
</svg>'''

def jar(cx, label, inner, tint):
    return f'''<rect x="{cx-112}" y="118" width="224" height="44" rx="12" fill="#16182d"/>
  <rect x="{cx-150}" y="160" width="300" height="370" rx="48" fill="{tint}" stroke="#16182d" stroke-width="5"/>
  <rect x="{cx-120}" y="200" width="36" height="120" rx="18" fill="#ffffff" opacity=".45"/>
  {inner}
  <text x="{cx}" y="590" text-anchor="middle" {MONO} font-size="28" fill="#16182d">{label}</text>'''
coins = "".join(f'<ellipse cx="250" cy="{488-i*26}" rx="92" ry="24" fill="#e3a12f" stroke="#c4831a" stroke-width="5"/>' for i in range(6))
jar_bumps = "M570 430 L604 380 L632 410 L664 330 L694 400 L726 350 L756 372 L780 300"
mix_svg = f'''<svg width="840" height="566" viewBox="0 0 920 620">
  <g {P(3,0,0.3)}>{jar(250, "STEADY", coins, "#f7f2e8")}</g>
  <g {P(3,1,0)}><text x="460" y="380" text-anchor="middle" font-size="80" font-weight="700" fill="#7d7f91">+</text></g>
  <g {P(3,1,0.3)}>{jar(670, "GROWTH", f'<path d="{jar_bumps}" stroke="#5b3fd6" stroke-width="9" stroke-linejoin="round" stroke-linecap="round" fill="none"/>', "#f1edf9")}</g>
</svg>'''

recap = "".join(f'''<div style="display:flex;align-items:baseline;gap:22px;margin-top:{26 if i else 30}px">
      <span style="font-size:52px;font-weight:700;color:#ff8a76;width:40px">{i+1}</span>
      <span style="font-size:52px;font-weight:700">{a}</span><span style="font-size:36px;font-weight:500;color:#a7a9bb">{b}</span></div>'''
    for i, (a, b) in enumerate((("Tax", "pay less of it"), ("Time", "match money to when you need it"), ("Mix", "some steady, some growth"))))

SCENES = [
f'''<svg width="690" height="616" viewBox="-40 0 850 760"><g {P(0,0,0)}>{bag(0.495, inner0, tag_svg=tag("FOOD BILL", "+₹9,040"))}</g></svg>{chips}''',
f'''{lever(1, "SHRINK THE TAX BITE", "#1c9467")}{tax_svg}''',
f'''{lever(2, "GIVE MONEY TIME", "#5b3fd6")}{time_svg}''',
f'''{lever(3, "DON'T USE ONE BASKET", "#5b3fd6")}{mix_svg}''',
f'''<div {P(4,0,0.1)} style="background:#16182d;color:#f4efe6;border-radius:28px;padding:52px 54px;width:820px">
    <div style="font:600 30px/1 PlexMono,monospace;letter-spacing:.14em;color:#a7a9bb">YOUR MIX = YOUR TIMELINE</div>{recap}</div>
  <div {P(4,1,0)} style="margin-top:34px;font-size:34px;font-weight:500;color:#585b70;text-align:center;line-height:1.3">Not advice. A SEBI-registered investment<br>adviser can help you set your mix.</div>
  <div {P(4,2,0)} style="margin-top:36px;display:flex;align-items:center;gap:24px">
    <div style="font:600 34px/1 PlexMono,monospace;letter-spacing:.16em;display:flex;align-items:center;gap:14px"><i style="width:16px;height:16px;border-radius:50%;background:#5b3fd6;display:inline-block"></i>PULSEDGE</div>
    <div style="background:#5b3fd6;color:#fff;font-weight:700;font-size:40px;border-radius:999px;padding:22px 38px">Follow @pulsedge.in</div></div>''',
]

CAPS = [
 ["Your FD lost to your kitchen.", "So how do people fight back?"],
 ["1: shrink the tax bite.", "PPF interest, for example, is tax-free.", "The catch? It's locked for 15 years."],
 ["2: give money time.", "Money you won't need for years", "can take more risk, like stock index funds.", "No fixed return. They can fall hard."],
 ["3: don't use one basket.", "Keep some steady. Let some grow."],
 ["Your mix depends on when you need the money.", "Not advice. A registered adviser can help.", "Follow PulsEdge."],
]
HI = ["#e0503a", ["#1c9467", "#1c9467", "#e0503a"], ["#5b3fd6", "#5b3fd6", "#5b3fd6", "#e0503a"], "#5b3fd6", "#5b3fd6"]  # per line, or per phrase

import json
HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>PulsEdge reel: how people fight back (Part 2)</title>
<!-- 1080x1920, light cream, ~30 s. Safe zones kept clear: top 220, bottom 440, right 150. Figures: PPF 7.1% Oct-Dec 2026 (Finance Ministry), interest tax-free, 15-yr lock-in; FD example from Part 1 (SBI 6.50%, 30% slab + cess). Coins drawn to scale by area. Educational, not a recommendation. -->
<style>
@font-face{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-500-normal.woff2) format("woff2");font-weight:500}
@font-face{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-600-normal.woff2) format("woff2");font-weight:600}
@font-face{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-700-normal.woff2) format("woff2");font-weight:700}
@font-face{font-family:PlexMono;src:url(fonts/ibm-plex-mono-latin-600-normal.woff2) format("woff2");font-weight:600}
@font-face{font-family:Rupee;src:local("Inter Bold"),local("Inter");unicode-range:U+20B9}
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#f4efe6}
#stage{position:relative;width:1080px;height:1920px;overflow:hidden;color:#16182d;font-family:Rupee,Plex,sans-serif;-webkit-font-smoothing:antialiased;background:#f4efe6}
#bar{position:absolute;left:0;top:0;height:8px;background:#5b3fd6}
#brand{position:absolute;left:72px;top:262px;font:600 28px/1 PlexMono,monospace;letter-spacing:.18em;display:flex;align-items:center;gap:14px}
#brand i{width:14px;height:14px;border-radius:50%;background:#5b3fd6}
#brand em{font-style:normal;color:#585b70}
.sc{position:absolute;left:60px;width:870px;top:330px;height:760px;display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:0;transform-origin:50% 50%}
svg text{font-family:Rupee,Plex,sans-serif}
svg .pop,svg .tw{transform-box:fill-box;transform-origin:50% 50%}
#cap{position:absolute;left:60px;width:870px;top:1120px;text-align:center;font:700 62px/1.2 Plex,sans-serif;min-height:150px}
#cap span{display:inline-block;margin:0 .12em}
#foot{position:absolute;left:60px;width:870px;top:1412px;text-align:center;font:500 26px/1 Plex,sans-serif;color:#7d7f91}
</style></head><body>
<div id="stage"><div id="bar"></div>
  <div id="brand"><i></i>PULSEDGE <em>· MONEY STORIES · PART 2</em></div>
"""
body = "".join(f'  <section class="sc" id="s{i}">{s}</section>\n' for i, s in enumerate(SCENES))
JS = """<div id="cap"></div>
  <div id="foot">Educational, not investment advice · Not a recommendation</div>
</div>
<script>
const CAPS = %s, HI = %s;
let T, CH = [];
const clamp = (x) => Math.max(0, Math.min(1, x));
const eo = (x) => 1 - Math.pow(1 - clamp(x), 3);
const back = (x) => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
function init(timing) {
  T = timing;
  T.lines.forEach((ln, li) => ln.chunks.forEach((c, ci) => {
    const nx = ci + 1 < ln.chunks.length ? ln.chunks[ci + 1] - 0.1 : ln.end;
    CH.push({ li, ci, a: c, b: nx, words: CAPS[li][ci].split(" ") });
  }));
  return { chunks: CH.length };
}
const at = (l, c) => T.lines[l].chunks[c];
const t0of = (el) => at(+el.dataset.l, +el.dataset.c) + (+el.dataset.d || 0);
function render(t) {
  const L = T.lines; let cur = 0;
  L.forEach((ln, i) => { if (t >= ln.start - 0.25) cur = i; });
  for (let i = 0; i < L.length; i++) {
    const el = document.getElementById("s" + i), a = L[i].start - 0.25, b = i + 1 < L.length ? L[i + 1].start - 0.25 : T.end + 1;
    if (t < a || t >= b) { el.style.opacity = 0; continue; }
    const pin = i === 0 ? 1 : eo((t - a) / 0.35);
    el.style.opacity = (i === 0 ? 1 : clamp((t - a) / 0.15)) * (1 - clamp((t - (b - 0.12)) / 0.12));
    el.style.transform = `translateX(${((1 - pin) * 60).toFixed(1)}px) scale(${(1 + 0.015 * clamp((t - a) / (b - a))).toFixed(4)})`;
  }
  document.querySelectorAll(".pop").forEach((el) => {
    const p = (t - t0of(el)) / 0.35;
    el.style.opacity = clamp(p * 2.5);
    el.style.transform = `translateY(${((1 - eo(p)) * 30).toFixed(1)}px) scale(${(0.85 + 0.15 * back(p)).toFixed(4)})`;
  });
  document.querySelectorAll(".tw").forEach((el) => {
    const [prop, f, to] = el.dataset.tw.split(":"), p = (t - t0of(el)) / (+el.dataset.dur || 0.6);
    const e = prop === "rot" ? back(p) : eo(p), lerp = (a, b) => a + (b - a) * e;
    let tf = "";
    if (prop === "ty") tf = `translateY(${lerp(+f, +to).toFixed(1)}px)`;
    if (prop === "sy") tf = `scaleY(${Math.max(0.001, lerp(+f, +to)).toFixed(4)})`;
    if (prop === "rot") tf = `rotate(${lerp(+f, +to).toFixed(2)}deg)`;
    if (prop === "txy") { const [x0, y0] = f.split(",").map(Number), [x1, y1] = to.split(",").map(Number); tf = `translate(${lerp(x0, x1).toFixed(1)}px,${lerp(y0, y1).toFixed(1)}px)`; }
    el.style.transform = tf;
    if (el.dataset.fade) el.style.opacity = clamp(p * 4);
  });
  document.querySelectorAll("[data-count]").forEach((el) => {
    const [f, to, d] = el.dataset.count.split(",").map(Number);
    const v = f + (to - f) * eo((t - t0of(el)) / (+el.dataset.dur || 1));
    el.textContent = d ? v.toFixed(d) : Math.round(v).toLocaleString("en-IN");
  });
  document.getElementById("bar").style.width = (100 * clamp(t / T.end)) + "%%";
  const ch = CH.find((c) => t >= c.a - 0.05 && t < c.b + 0.15) || (t < CH[0].a ? CH[0] : null), cap = document.getElementById("cap");
  if (!ch) { cap.innerHTML = ""; return; }
  const n = ch.words.length, span = Math.max(0.2, ch.b - ch.a), hi = Array.isArray(HI[ch.li]) ? HI[ch.li][ch.ci] : HI[ch.li];
  cap.innerHTML = ch.words.map((w, i) => {
    const ws = ch.a + (span * i) / n, on = t >= ws - 0.02 || t < 0.3;
    return `<span style="color:${on ? (i === n - 1 || /\\d/.test(w) ? hi : "#16182d") : "rgba(22,24,45,.28)"}">${w}</span>`;
  }).join(" ");
  const pa = clamp((t - ch.a + 0.05) / 0.12);
  cap.style.opacity = t < CH[0].a ? 1 : pa; cap.style.transform = `scale(${(0.94 + 0.06 * pa).toFixed(3)})`;
}
</script>
</body></html>
""" % (json.dumps(CAPS, ensure_ascii=False), json.dumps(HI))
open(os.path.join(D, "reel.html"), "w").write(HEAD + defs() + body + JS)

# cover: key content inside y 300..1620 (grid crop) and clear of the right 150px
COVER = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>PulsEdge reel cover: Part 2</title>
<style>
@font-face{{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-700-normal.woff2) format("woff2");font-weight:700}}
@font-face{{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-600-normal.woff2) format("woff2");font-weight:600}}
@font-face{{font-family:PlexMono;src:url(fonts/ibm-plex-mono-latin-600-normal.woff2) format("woff2");font-weight:600}}
@font-face{{font-family:Rupee;src:local("Inter Bold"),local("Inter");unicode-range:U+20B9}}
*{{box-sizing:border-box}}html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#f4efe6}}
#c{{position:relative;width:1080px;height:1920px;color:#16182d;font-family:Rupee,Plex,sans-serif;-webkit-font-smoothing:antialiased}}
svg text{{font-family:Rupee,Plex,sans-serif}}
</style></head><body><div id="c">
  <div style="position:absolute;left:72px;top:330px;font:600 30px/1 PlexMono,monospace;letter-spacing:.18em;display:flex;align-items:center;gap:14px"><i style="width:14px;height:14px;border-radius:50%;background:#5b3fd6;display:inline-block"></i>PULSEDGE <span style="color:#585b70">· PART 2</span></div>
  <div style="position:absolute;left:72px;right:150px;top:410px;font-size:104px;font-weight:700;line-height:1.02;letter-spacing:-.035em">Your FD lost to<br>your kitchen.<br><span style="color:#5b3fd6">3 ways people<br>fight back.</span></div>
  <div style="position:absolute;left:72px;top:920px;display:flex;gap:24px"><div style="width:262px;height:300px;border-radius:28px;background:#1c9467;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px"><div style="font-size:120px;font-weight:700;line-height:1">1</div><div style="font-size:56px;font-weight:700">Tax</div></div><div style="width:262px;height:300px;border-radius:28px;background:#5b3fd6;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px"><div style="font-size:120px;font-weight:700;line-height:1">2</div><div style="font-size:56px;font-weight:700">Time</div></div><div style="width:262px;height:300px;border-radius:28px;background:#16182d;color:#f4efe6;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px"><div style="font-size:120px;font-weight:700;line-height:1">3</div><div style="font-size:56px;font-weight:700">Mix</div></div></div>
</div></body></html>"""
open(os.path.join(D, "cover.html"), "w").write(COVER)

print("ok", len(SCENES), "scenes")
