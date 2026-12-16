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
    for i, (a, b) in enumerate((("Tax", "pay less of it"), ("Time", "match money to when"), ("Mix", "some steady, some growth"))))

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
HI = ["#e0503a", "#1c9467", "#5b3fd6", "#5b3fd6", "#5b3fd6"]
