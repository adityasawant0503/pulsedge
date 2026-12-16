# Builds reel.html + cover.html (1080x1920, light cream) for the FD story from the shared illustrations.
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

hook_inner = f'''<g {P(0,1,0)}><text x="340" y="420" text-anchor="middle" font-size="150" font-weight="700" fill="#e0503a">?</text></g>
  <g {P(0,0,0.9)}><text x="340" y="590" text-anchor="middle" font-size="30" font-weight="700" fill="#fff" letter-spacing="1">WHAT YOUR FD</text>
  <text x="340" y="628" text-anchor="middle" font-size="30" font-weight="700" fill="#fff" letter-spacing="1">EARNED</text></g>'''
reveal_inner = f'''<g {P(4,1,0.15)}><rect x="222" y="312" width="236" height="118" rx="14" fill="#f4efe6" opacity=".94"/>
  <text x="340" y="382" text-anchor="middle" font-size="70" font-weight="700" fill="#e0503a">₹4,568</text>
  <text x="340" y="418" text-anchor="middle" font-size="26" font-weight="700" fill="#16182d" letter-spacing="2">STILL SHORT</text></g>
  <g {P(4,0,0.7)}><text x="340" y="612" text-anchor="middle" font-size="66" font-weight="700" fill="#fff">+₹4,472</text>
  <text x="340" y="652" text-anchor="middle" font-size="24" font-weight="700" fill="#fff" letter-spacing="2">YOUR FD, AFTER TAX</text></g>'''
swing = lambda inner, l, c, d: f'<g {TW("rot:-40:0", l, c, d, 0.8, True)} style="transform-box:view-box;transform-origin:418px 150px">{inner}</g>'
food_tag0 = swing(tag("FOOD BILL", "+₹9,040"), 0, 0, 0.5)
food_tag4 = swing(tag("FOOD BILL", "+₹9,040"), 4, 0, 0.1)
kitchen_tag = swing(tag("SAME GROCERIES", '₹<tspan data-count="100000,109040,0" data-l="3" data-c="2" data-dur="1.0">1,00,000</tspan>', struck="₹1,00,000", w=262), 3, 2, -0.3)
veg = leaves(330, 214, .9) + onion(222, 196, .62) + tomato(424, 206, .9)
badge = f'''<g {P(3,1,0)}><circle cx="92" cy="118" r="50" fill="#e0503a"/><text x="92" y="136" text-anchor="middle" font-size="48" font-weight="700" fill="#fff">×2</text>
  <text x="92" y="200" text-anchor="middle" font-size="24" font-weight="700" fill="#16182d" letter-spacing="2">ONIONS</text></g>'''

def wrap_stack(svg, spec_l, c, d):
    return f'<g {TW("sy:0:1", spec_l, c, d, 0.7)} style="transform-box:fill-box;transform-origin:50% 100%">{svg}</g>'
stacks = (wrap_stack(stack(250, 560, 160), 1, 0, 0.0) + wrap_stack(stack(630, 560, 160), 1, 0, 0.25)
          + f'<g {P(1,1,0)}>' + stack(630, 160, 134, face="#2bb27c", side="#1c9467", line="#137a52") + "</g>")
coin = coin_pie().replace('class="bite" data-to="40,-26"', TW("txy:0,0:40,-26", 2, 0, 0.55, 0.45))
coin = coin.replace('<text x="286" y="420"', f'<g {P(2,1,0)}><text x="286" y="420"').replace('you keep</text>', 'you keep</text></g>')

SCENES = [
f'''<svg width="800" height="715" viewBox="-40 0 850 760">{anim_bag(0.495, hook_inner, food_tag0, 0, 0, 0.1)}</svg>''',
f'''<svg width="860" height="688" viewBox="0 0 900 720">
    <ellipse cx="440" cy="596" rx="380" ry="20" fill="rgba(22,24,45,.10)"/>{stacks}
    <g {P(1,1,0.1)}><text x="630" y="78" text-anchor="middle" font-size="58" font-weight="700" fill="#1c9467">+₹<tspan data-count="0,6500,0" data-l="1" data-c="1" data-dur="0.9">0</tspan></text></g>
    <g {P(1,0,0.4)}><text x="250" y="652" text-anchor="middle" font-size="24" font-weight="700" fill="#7d7f91" letter-spacing="2">TODAY</text>
    <text x="250" y="700" text-anchor="middle" font-size="44" font-weight="700" fill="#16182d">₹1,00,000</text></g>
    <g {P(1,1,0.3)}><text x="630" y="652" text-anchor="middle" font-size="24" font-weight="700" fill="#7d7f91" letter-spacing="2">A YEAR LATER</text>
    <text x="630" y="700" text-anchor="middle" font-size="44" font-weight="700" fill="#16182d">₹1,06,500</text></g></svg>''',
f'''<svg width="860" height="665" viewBox="0 0 880 680"><g transform="translate(40 50)">{coin}
    <g {P(2,0,0.75)}><line x1="520" y1="150" x2="600" y2="110" stroke="#16182d" stroke-width="3"/>
    <text x="610" y="96" font-size="30" font-weight="700" fill="#e0503a" letter-spacing="1">TAX</text>
    <text x="610" y="146" font-size="56" font-weight="700" fill="#e0503a">−₹2,028</text>
    <text x="610" y="186" font-size="26" font-weight="500" fill="#585b70">31.2% of it</text></g></g></svg>''',
f'''<svg width="820" height="692" viewBox="0 0 900 760"><g transform="translate(60 0)">{bag(None, badge, top_extra=veg, tag_svg=kitchen_tag)}</g></svg>''',
f'''<svg width="800" height="715" viewBox="-40 0 850 760">{anim_bag(0.495, reveal_inner, food_tag4, 4, 0, 0.0)}</svg>''',
f'''<div {P(5,0,0.1)} style="background:#16182d;color:#f4efe6;border-radius:28px;padding:56px 54px">
    <div style="font:600 30px/1 PlexMono,monospace;letter-spacing:.14em;color:#a7a9bb">PART 2 · COMING NEXT</div>
    <div style="font-size:96px;font-weight:700;line-height:1.04;letter-spacing:-.03em;margin-top:26px">So how do you<br><span style="color:#ff8a76">beat this?</span></div>
    <div style="display:flex;gap:16px;margin-top:40px"><div style="border:2px solid #4a4d6a;border-radius:999px;padding:14px 26px;font-size:34px;font-weight:600"><span style="color:#a7a9bb">1</span> Tax</div><div style="border:2px solid #4a4d6a;border-radius:999px;padding:14px 26px;font-size:34px;font-weight:600"><span style="color:#a7a9bb">2</span> Time</div><div style="border:2px solid #4a4d6a;border-radius:999px;padding:14px 26px;font-size:34px;font-weight:600"><span style="color:#a7a9bb">3</span> Mix</div></div></div>
  <div {P(5,1,0)} style="margin-top:50px;display:flex;align-items:center;gap:24px">
    <div style="font:600 34px/1 PlexMono,monospace;letter-spacing:.16em;display:flex;align-items:center;gap:14px"><i style="width:16px;height:16px;border-radius:50%;background:#5b3fd6;display:inline-block"></i>PULSEDGE</div>
    <div style="background:#5b3fd6;color:#fff;font-weight:700;font-size:40px;border-radius:999px;padding:22px 38px">Follow @pulsedge.in</div></div>''',
]

LINES = [
 ["Your FD is growing.", "So why is it buying less?"],
 ["One lakh in an FD, at six and a half percent.", "A year later: six thousand five hundred more."],
 ["Then, tax takes a bite.", "You keep about four and a half thousand."],
 ["Meanwhile, food prices rose nine percent.", "Onions more than doubled.", "Same groceries: about nine thousand more."],
 ["Your money grew.", "Your groceries grew faster."],
 ["So how do you beat this?", "Part two is next. Follow PulsEdge, so you don't miss it."],
]
CAPS = [
 ["Your FD is growing.", "So why is it buying less?"],
 ["₹1 lakh in an FD, at 6.5%.", "A year later: ₹6,500 more."],
 ["Then, tax takes a bite.", "You keep about ₹4,500."],
 ["Meanwhile, food prices rose 9%.", "Onions more than doubled.", "Same groceries: about ₹9,000 more."],
 ["Your money grew.", "Your groceries grew faster."],
 ["So how do you beat this?", "Part 2 is next. Follow so you don't miss it."],
]
HI = ["#e0503a", "#1c9467", "#e0503a", "#e0503a", "#e0503a", "#5b3fd6"]

import json
HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>PulsEdge reel: your FD vs your kitchen</title>
<!-- 1080x1920, light cream, ~28 s. Safe zones kept clear: top 220, bottom 440, right 150. Figures: SBI 1-yr FD 6.50% (15 Dec 2026); food inflation 9.04%, onions ~+118% YoY, Nov 2026 (MoSPI; Crisil). Example, not a forecast. -->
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
  <div id="brand"><i></i>PULSEDGE <em>· MONEY STORIES</em></div>
"""
body = "".join(f'  <section class="sc" id="s{i}">{s}</section>\n' for i, s in enumerate(SCENES))
JS = """<div id="cap"></div>
  <div id="foot">Example, not a forecast · Educational, not investment advice</div>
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
  const n = ch.words.length, span = Math.max(0.2, ch.b - ch.a), hi = HI[ch.li];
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

# cover: hook composition, key content inside y 300..1620 (grid crop) and clear of the right 150px
static_tag = tag("FOOD BILL", "+₹9,040")
cover_inner = '''<text x="340" y="420" text-anchor="middle" font-size="150" font-weight="700" fill="#e0503a">?</text>
  <text x="340" y="590" text-anchor="middle" font-size="30" font-weight="700" fill="#fff" letter-spacing="1">WHAT YOUR FD</text>
  <text x="340" y="628" text-anchor="middle" font-size="30" font-weight="700" fill="#fff" letter-spacing="1">EARNED</text>'''
COVER = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>PulsEdge reel cover: FD vs kitchen</title>
<style>
@font-face{{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-700-normal.woff2) format("woff2");font-weight:700}}
@font-face{{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-600-normal.woff2) format("woff2");font-weight:600}}
@font-face{{font-family:PlexMono;src:url(fonts/ibm-plex-mono-latin-600-normal.woff2) format("woff2");font-weight:600}}
@font-face{{font-family:Rupee;src:local("Inter Bold"),local("Inter");unicode-range:U+20B9}}
*{{box-sizing:border-box}}html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#f4efe6}}
#c{{position:relative;width:1080px;height:1920px;color:#16182d;font-family:Rupee,Plex,sans-serif;-webkit-font-smoothing:antialiased}}
svg text{{font-family:Rupee,Plex,sans-serif}}
</style></head><body>{defs()}<div id="c">
  <div style="position:absolute;left:72px;top:330px;font:600 30px/1 PlexMono,monospace;letter-spacing:.18em;display:flex;align-items:center;gap:14px"><i style="width:14px;height:14px;border-radius:50%;background:#5b3fd6;display:inline-block"></i>PULSEDGE <span style="color:#585b70">· MONEY STORIES</span></div>
  <div style="position:absolute;left:72px;right:150px;top:410px;font-size:104px;font-weight:700;line-height:1.02;letter-spacing:-.035em">Your FD is growing.<br><span style="color:#e0503a">So why is it buying less?</span></div>
  <svg style="position:absolute;left:40px;top:830px" width="850" height="760" viewBox="-40 0 850 760">{bag(0.495, cover_inner, tag_svg=static_tag)}</svg>
</div></body></html>"""
open(os.path.join(D, "cover.html"), "w").write(COVER)

print("ok", len(SCENES), "scenes")
