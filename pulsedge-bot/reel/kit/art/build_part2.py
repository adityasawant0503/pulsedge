# Part 2 carousel (5 slides): "So how do people fight back?"  Tax / Time / Mix. Light cream, 1080x1350.
# Coins drawn to scale by area: PPF coin radius = FD coin radius x sqrt(7,100 / 6,500) = x1.045.
# usage: python3 -I build_part2.py <out.html>
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import *
import build_carousel as bc  # reuses HEAD/FOOT styles (its own write to argv[1] is overwritten below)

TOP = lambda n: ('<div class="top"><div class="b"><i></i>PULSEDGE <span>· MONEY STORIES · PART 2</span></div><div class="dots">'
                 + "".join('<u class="on"></u>' if i < n else "<u></u>" for i in range(5)) + "</div></div>")
FOOT = bc.FOOT
MONO = 'font-family="PlexMono,monospace" font-weight="600" letter-spacing="2"'

def lock(x, y, col="#16182d"):
    return (f'<path d="M{x+5} {y+12} v-5 a7 7 0 0 1 14 0 v5" fill="none" stroke="{col}" stroke-width="3.5"/>'
            f'<rect x="{x}" y="{y+11}" width="24" height="19" rx="4" fill="{col}"/>')

R_FD = 230 * .66; R_PPF = R_FD * math.sqrt(7100 / 6500)
fd = bc.STATIC_BITE(coin_pie(keep_label=False))
tax_svg = f'''<svg width="920" height="640" viewBox="0 0 920 640">
  <text x="228" y="40" text-anchor="middle" {MONO} font-size="26" fill="#585b70">FD · 6.5%</text>
  <g transform="translate(30 70) scale(.66)">{fd}</g>
  <text x="219" y="347" text-anchor="middle" font-size="52" font-weight="700" fill="#16182d">₹4,472</text>
  <text x="219" y="378" text-anchor="middle" font-size="24" font-weight="600" fill="#16182d">you keep</text>
  <text x="690" y="40" text-anchor="middle" {MONO} font-size="26" fill="#585b70">PPF · 7.1%</text>
  <ellipse cx="690" cy="452" rx="{R_PPF*.95:.0f}" ry="11" fill="rgba(22,24,45,.10)"/>
  <circle cx="690" cy="268" r="{R_PPF:.1f}" fill="#e3a12f"/>
  <circle cx="690" cy="268" r="{R_PPF*192/230:.1f}" fill="none" stroke="#f3c766" stroke-width="4"/>
  <circle cx="690" cy="268" r="{R_PPF:.1f}" fill="none" stroke="#c4831a" stroke-width="9"/>
  <text x="690" y="276" text-anchor="middle" font-size="64" font-weight="700" fill="#16182d">₹7,100</text>
  <text x="690" y="316" text-anchor="middle" font-size="26" font-weight="600" fill="#16182d">you keep</text>
  <text x="228" y="520" text-anchor="middle" font-size="40" font-weight="700" fill="#e0503a">Tax −₹2,028</text>
  <text x="690" y="520" text-anchor="middle" font-size="40" font-weight="700" fill="#1c9467">Tax ₹0</text>
  <text x="228" y="564" text-anchor="middle" font-size="24" font-weight="500" fill="#585b70">taxed at your slab</text>
  <g transform="translate(512 576)"><rect width="356" height="52" rx="26" fill="#16182d"/>{lock(24, 7, "#f4efe6")}
    <text x="62" y="35" {MONO} font-size="22" fill="#f4efe6">CATCH: 15-YR LOCK</text></g>
</svg>'''

bumps = "M470 250 L505 202 L535 232 L570 155 L600 240 L635 186 L668 268 L705 176 L740 132 L772 196 L808 146 L840 160"
time_svg = f'''<svg width="920" height="600" viewBox="0 0 920 600">
  <rect x="40" y="70" width="340" height="320" rx="26" fill="#ebe4d6"/>
  <text x="70" y="120" {MONO} font-size="24" fill="#585b70">NEED IT SOON</text>
  <path d="M80 270 L340 238" stroke="#1c9467" stroke-width="8" stroke-linecap="round" fill="none"/>
  <text x="70" y="336" font-size="36" font-weight="700" fill="#16182d">Keep it steady</text>
  <text x="70" y="370" font-size="24" font-weight="500" fill="#585b70">e.g. FD, savings</text>
  <rect x="420" y="70" width="460" height="320" rx="26" fill="#e6e0f4"/>
  <text x="450" y="120" {MONO} font-size="24" fill="#585b70">NEED IT IN YEARS</text>
  <path d="{bumps}" stroke="#5b3fd6" stroke-width="7" stroke-linejoin="round" stroke-linecap="round" fill="none"/>
  <text x="450" y="336" font-size="36" font-weight="700" fill="#16182d">Can ride the bumps</text>
  <text x="450" y="370" font-size="24" font-weight="500" fill="#585b70">e.g. stock index funds</text>
  <line x1="40" y1="470" x2="868" y2="470" stroke="#16182d" stroke-width="4"/>
  <path d="M856 458 L880 470 L856 482 Z" fill="#16182d"/>
  <circle cx="40" cy="470" r="9" fill="#16182d"/>
  <path d="M40 492 v12 h340 v-12" stroke="#1c9467" stroke-width="4" fill="none"/>
  <path d="M420 492 v12 h460 v-12" stroke="#5b3fd6" stroke-width="4" fill="none"/>
  <text x="40" y="546" {MONO} font-size="22" fill="#585b70">NOW</text>
  <text x="880" y="546" text-anchor="end" {MONO} font-size="22" fill="#585b70">YEARS LATER</text>
</svg>'''

def jar(cx, label, inner, tint):
    return f'''<rect x="{cx-112}" y="118" width="224" height="44" rx="12" fill="#16182d"/>
  <rect x="{cx-150}" y="160" width="300" height="370" rx="48" fill="{tint}" stroke="#16182d" stroke-width="5"/>
  <rect x="{cx-120}" y="200" width="36" height="120" rx="18" fill="#ffffff" opacity=".45"/>
  {inner}
  <text x="{cx}" y="590" text-anchor="middle" {MONO} font-size="26" fill="#16182d">{label}</text>'''
coins = "".join(f'<ellipse cx="250" cy="{488-i*26}" rx="92" ry="24" fill="#e3a12f" stroke="#c4831a" stroke-width="5"/>' for i in range(6))
jar_bumps = "M570 430 L604 380 L632 410 L664 330 L694 400 L726 350 L756 372 L780 300"
mix_svg = f'''<svg width="920" height="620" viewBox="0 0 920 620">
  {jar(250, "STEADY", coins, "#f7f2e8")}
  <text x="460" y="380" text-anchor="middle" font-size="80" font-weight="700" fill="#7d7f91">+</text>
  {jar(670, "GROWTH", f'<path d="{jar_bumps}" stroke="#5b3fd6" stroke-width="9" stroke-linejoin="round" stroke-linecap="round" fill="none"/>', "#f1edf9")}
</svg>'''

slides = [
f'''<section class="s">{TOP(1)}
  <h2 class="h">Your FD lost to<br>your kitchen.</h2>
  <p class="sub"><b>So how do people fight back?</b><br>Three moves, each with a catch.</p>
  <div class="art"><svg width="690" height="616" viewBox="-40 0 850 760">{bag(0.495, bc.reveal_inner, tag_svg=bc.food_tag)}</svg></div>
  <div class="pill">SWIPE FOR 3 WAYS →</div>
  <p class="src">From Part 1: ₹1 lakh FD at 6.5% (SBI, 1 year), 30% slab + cess, against food prices +9.04% a year (Nov 2026, MoSPI).</p>{FOOT}</section>''',
f'''<section class="s">{TOP(2)}
  <h2 class="h">1. Shrink the<br>tax bite.</h2>
  <p class="sub">Same ₹1 lakh, one year's interest.<br><b>Some options are taxed less.</b></p>
  <div class="art">{tax_svg}</div>
  <p class="src">PPF rate 7.1% for Oct–Dec 2026, set by the government each quarter; PPF interest is tax-free. FD at 6.5%, 30% slab + cess. Coins drawn to scale. Not a recommendation: each option has trade-offs.</p>{FOOT}</section>''',
f'''<section class="s">{TOP(3)}
  <h2 class="h">2. Give money<br>time.</h2>
  <p class="sub">Money you won't touch for years can take more risk, <b>for a chance at more growth.</b></p>
  <div class="art">{time_svg}</div>
  <p class="src">Illustration, not real data. Index funds have no fixed return and can fall sharply. Not a recommendation.</p>{FOOT}</section>''',
f'''<section class="s">{TOP(4)}
  <h2 class="h">3. Don't use one<br>basket.</h2>
  <p class="sub">Keep some steady. Let some grow. <b>Your split depends on when you need the money.</b></p>
  <div class="art">{mix_svg}</div>
  <p class="src">Not a recommendation. The jars show the idea, not a split.</p>{FOOT}</section>''',
f'''<section class="s">{TOP(5)}
  <h2 class="h">Your mix = your<br>timeline.</h2>
  <div class="art" style="flex-direction:column;gap:34px"><div style="background:#16182d;color:#f4efe6;border-radius:28px;padding:48px 52px;width:880px">
    <div style="font:600 26px/1 PlexMono,monospace;letter-spacing:.14em;color:#a7a9bb">3 WAYS PEOPLE FIGHT BACK</div><div style="display:flex;align-items:baseline;gap:22px;margin-top:30px"><span style="font-size:52px;font-weight:700;color:#ff8a76;width:40px">1</span><span style="font-size:52px;font-weight:700">Tax</span><span style="font-size:34px;font-weight:500;color:#a7a9bb">pay less of it</span></div><div style="display:flex;align-items:baseline;gap:22px;margin-top:26px"><span style="font-size:52px;font-weight:700;color:#ff8a76;width:40px">2</span><span style="font-size:52px;font-weight:700">Time</span><span style="font-size:34px;font-weight:500;color:#a7a9bb">match money to when you need it</span></div><div style="display:flex;align-items:baseline;gap:22px;margin-top:26px"><span style="font-size:52px;font-weight:700;color:#ff8a76;width:40px">3</span><span style="font-size:52px;font-weight:700">Mix</span><span style="font-size:34px;font-weight:500;color:#a7a9bb">some steady, some growth</span></div></div>
    <p class="sub" style="margin:0;text-align:center">Not advice. <b>A SEBI-registered investment adviser can help you set your mix.</b></p></div>
  <div class="pill" style="background:#5b3fd6;color:#fff">FOLLOW @PULSEDGE.IN</div>
  <p class="src">PPF 7.1% for Oct–Dec 2026 (Finance Ministry; reset every quarter). Educational, not investment advice. Save this for your next money decision.</p>{FOOT}</section>''',
]
open(sys.argv[1], "w").write(bc.HEAD.replace("Your FD vs your kitchen: story carousel", "Part 2: how people fight back") + defs() + "\n".join(slides) + "\n</body></html>\n")
print("ok", len(slides), "slides")
