# Builds the 5-slide light-cream carousel from the shared illustrations.
# usage: python3 -I build_carousel.py <out.html>
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import *

HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Your FD vs your kitchen: story carousel</title>
<!-- 5 slides, 1080x1350, light cream. Flat vector infographics drawn to scale: bag fill = 4,472/9,040 = 49.5%; coin wedge = 31.2%; coin-stack green slice = 6.5% of the stack. Example, not a forecast. Figures as of 15 Dec 2026. Smallest text 20px. -->
<style>
@font-face{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-500-normal.woff2) format("woff2");font-weight:500}
@font-face{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-600-normal.woff2) format("woff2");font-weight:600}
@font-face{font-family:Plex;src:url(fonts/ibm-plex-sans-latin-700-normal.woff2) format("woff2");font-weight:700}
@font-face{font-family:PlexMono;src:url(fonts/ibm-plex-mono-latin-600-normal.woff2) format("woff2");font-weight:600}
@font-face{font-family:Rupee;src:local("Inter Bold"),local("Inter-Bold"),local("Inter");unicode-range:U+20B9}
@page{size:1080px 1350px;margin:0}
html,body{margin:0;background:#f4efe6}
*{box-sizing:border-box}
.s{--bg:#f4efe6;--ink:#16182d;--mute:#585b70;--dim:#7d7f91;--line:rgba(22,24,45,.16);--acc:#5b3fd6;--green:#1c9467;--red:#e0503a;
  width:1080px;height:1350px;padding:64px 80px 54px;background:var(--bg);color:var(--ink);font-family:Rupee,Plex,sans-serif;display:flex;flex-direction:column;position:relative;overflow:hidden;break-after:page;-webkit-font-smoothing:antialiased}
.top{display:flex;justify-content:space-between;align-items:center;font:600 22px/1 PlexMono,monospace;letter-spacing:.16em}
.top .b{display:flex;align-items:center;gap:14px}
.top .b i{width:12px;height:12px;border-radius:50%;background:var(--acc)}
.top .b span{color:var(--mute);letter-spacing:.12em}
.dots{display:flex;gap:10px}
.dots u{width:34px;height:6px;border-radius:3px;background:var(--line)}
.dots u.on{background:var(--ink)}
.h{margin:48px 0 0;font-weight:700;font-size:80px;line-height:1.04;letter-spacing:-.03em}
.sub{margin:18px 0 0;font-size:34px;line-height:1.32;color:var(--mute);font-weight:500}
.sub b{color:var(--ink);font-weight:700}
.art{flex:1 1 auto;display:flex;align-items:center;justify-content:center}
.pill{align-self:flex-start;display:inline-flex;align-items:center;gap:14px;font:600 24px/1 PlexMono,monospace;letter-spacing:.1em;padding:18px 28px;border-radius:999px;background:var(--ink);color:var(--bg)}
.src{font-size:20px;line-height:1.42;color:var(--dim);margin:14px 0 18px}
.foot{margin-top:auto;padding-top:18px;border-top:1px solid var(--line);display:flex;justify-content:space-between;font-size:20px;color:var(--dim)}
.foot b{color:var(--ink);font-weight:600}
.r{color:var(--red)}.g{color:var(--green)}
svg text{font-family:Rupee,Plex,sans-serif}
</style></head><body>
"""
TOP = lambda n: ('<div class="top"><div class="b"><i></i>PULSEDGE <span>· MONEY STORIES</span></div><div class="dots">'
                 + "".join(f'<u class="on"></u>' if i < n else "<u></u>" for i in range(5)) + "</div></div>")
FOOT = '<div class="foot"><span><b>PulsEdge</b> · Educational, not investment advice</span><span>@pulsedge.in</span></div>'
STATIC_BITE = lambda s: s.replace('data-to="40,-26"', 'transform="translate(40 -26)"')

hook_inner = '''<text x="340" y="420" text-anchor="middle" font-size="150" font-weight="700" fill="#e0503a">?</text>
  <text x="340" y="590" text-anchor="middle" font-size="30" font-weight="700" fill="#fff" letter-spacing="1">WHAT YOUR FD</text>
  <text x="340" y="628" text-anchor="middle" font-size="30" font-weight="700" fill="#fff" letter-spacing="1">EARNED</text>'''
reveal_inner = '''<rect x="222" y="312" width="236" height="118" rx="14" fill="#f4efe6" opacity=".94"/>
  <text x="340" y="382" text-anchor="middle" font-size="70" font-weight="700" fill="#e0503a">₹4,568</text>
  <text x="340" y="418" text-anchor="middle" font-size="26" font-weight="700" fill="#16182d" letter-spacing="2">STILL SHORT</text>
  <text x="340" y="612" text-anchor="middle" font-size="66" font-weight="700" fill="#fff">+₹4,472</text>
  <text x="340" y="652" text-anchor="middle" font-size="24" font-weight="700" fill="#fff" letter-spacing="2">YOUR FD, AFTER TAX</text>'''
food_tag = tag("FOOD BILL", "+₹9,040")
veg = leaves(330, 214, .9) + onion(222, 196, .62) + tomato(424, 206, .9)
badge = '''<circle cx="92" cy="118" r="50" fill="#e0503a"/><text x="92" y="136" text-anchor="middle" font-size="48" font-weight="700" fill="#fff">×2</text>
  <text x="92" y="200" text-anchor="middle" font-size="24" font-weight="700" fill="#16182d" letter-spacing="2">ONIONS</text>'''

stacks = (stack(250, 560, 160) + stack(630, 560, 160) + stack(630, 160, 134, face="#2bb27c", side="#1c9467", line="#137a52"))

slides = [
# 1 · hook
f'''<section class="s">{TOP(1)}
  <h1 class="h">Your FD is growing.<br><span class="r">So why is it buying less?</span></h1>
  <div class="art"><svg width="850" height="760" viewBox="-40 0 850 760">{bag(0.495, hook_inner, tag_svg=food_tag)}</svg></div>
  <div class="pill">SWIPE FOR THE ₹1 LAKH STORY →</div>
  <div style="height:30px"></div>{FOOT}</section>''',
# 2 · the FD
f'''<section class="s">{TOP(2)}
  <h2 class="h">Put ₹1 lakh in an FD<br>at 6.5%.</h2>
  <p class="sub">A year later, the bank adds <b class="g">₹6,500</b>. So far, so good.</p>
  <div class="art"><svg width="900" height="720" viewBox="0 0 900 720">
    <ellipse cx="440" cy="596" rx="380" ry="20" fill="rgba(22,24,45,.10)"/>
    {stacks}
    <text x="630" y="78" text-anchor="middle" font-size="58" font-weight="700" fill="#1c9467">+₹6,500</text>
    <text x="250" y="652" text-anchor="middle" font-size="24" font-weight="700" fill="#7d7f91" letter-spacing="2">TODAY</text>
    <text x="250" y="700" text-anchor="middle" font-size="44" font-weight="700" fill="#16182d">₹1,00,000</text>
    <text x="630" y="652" text-anchor="middle" font-size="24" font-weight="700" fill="#7d7f91" letter-spacing="2">A YEAR LATER</text>
    <text x="630" y="700" text-anchor="middle" font-size="44" font-weight="700" fill="#16182d">₹1,06,500</text>
  </svg></div>
  <p class="src">SBI 1-year FD rate, effective 15 Dec 2026. Stacks drawn to scale.</p>{FOOT}</section>''',
# 3 · tax
f'''<section class="s">{TOP(3)}
  <h2 class="h">Then tax takes<br>a bite.</h2>
  <p class="sub">Your ₹6,500 of interest, sliced.</p>
  <div class="art"><svg width="880" height="680" viewBox="0 0 880 680"><g transform="translate(40 50)">
    {STATIC_BITE(coin_pie())}
    <line x1="520" y1="150" x2="600" y2="110" stroke="#16182d" stroke-width="3"/>
    <text x="610" y="96" font-size="30" font-weight="700" fill="#e0503a" letter-spacing="1">TAX</text>
    <text x="610" y="146" font-size="56" font-weight="700" fill="#e0503a">−₹2,028</text>
    <text x="610" y="186" font-size="26" font-weight="500" fill="#585b70">31.2% of it</text>
  </g></svg></div>
  <p class="src">At the 30% tax slab + 4% cess. In a lower slab, the bite is smaller.</p>{FOOT}</section>''',
# 4 · kitchen
f'''<section class="s">{TOP(4)}
  <h2 class="h">Meanwhile, in<br>your kitchen…</h2>
  <p class="sub">Food prices rose <b class="r">9%</b> in a year. Onions more than doubled.</p>
  <div class="art"><svg width="900" height="720" viewBox="0 0 900 760"><g transform="translate(60 0)">
    {bag(None, badge, top_extra=veg, tag_svg=tag("SAME GROCERIES", "₹1,09,040", struck="₹1,00,000", w=262))}
  </g></svg></div>
  <p class="src">Food inflation 9.04%, onions about +118%: year on year, Nov 2026 (MoSPI, Crisil). The price tag assumes that pace holds for a year.</p>{FOOT}</section>''',
# 5 · reveal
f'''<section class="s">{TOP(5)}
  <h2 class="h" style="font-size:72px">Your money grew.<br>Your groceries grew <span class="r">faster.</span></h2>
  <div class="art"><svg width="738" height="660" viewBox="-40 0 850 760">{bag(0.495, reveal_inner, tag_svg=food_tag)}</svg></div>
  <p class="sub" style="margin:0;font-size:34px;color:#16182d;font-weight:700">Before your next FD, ask: what's left after tax and rising prices?</p>
  <p class="src" style="margin-top:22px">Example, not a forecast: ₹1 lakh at 6.5% (SBI, 1 year), 30% slab + cess, food prices +9.04% a year (Nov 2026, MoSPI). Save this for your next FD renewal.</p>{FOOT}</section>''',
]
html = HEAD + defs() + "\n".join(slides) + "\n</body></html>\n"
open(sys.argv[1], "w").write(html)
print("ok", len(slides), "slides")
