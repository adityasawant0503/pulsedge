# Shared flat-vector illustrations for the "Your FD vs your kitchen" story (carousel + reel).
# Every shape that shows a number is drawn to scale.
INK, CREAM, GREEN, RED, AMBER = "#16182d", "#f4efe6", "#1c9467", "#e0503a", "#e3a12f"

BODY = "M150 200 L530 200 L508 690 Q506 712 484 712 L196 712 Q174 712 172 690 Z"   # bag body; inside runs y 236..712
INSIDE_TOP, INSIDE_BOT = 236, 712

def defs():
    return f'''<svg width="0" height="0" style="position:absolute"><defs>
  <clipPath id="bagclip"><path d="{BODY}"/></clipPath>
  <pattern id="hatch" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="18" height="18" fill="#e9c79c"/><rect width="5" height="18" fill="#dcb07c"/></pattern>
  <clipPath id="keep"><path d="M300 300 L512.8 387.4 A230 230 0 1 1 300 70 Z"/></clipPath>
  <clipPath id="bite"><path d="M300 300 L300 70 A230 230 0 0 1 512.8 387.4 Z"/></clipPath>
</defs></svg>'''

def level(frac):
    return INSIDE_BOT - (INSIDE_BOT - INSIDE_TOP) * frac

def tag(l1, l2, struck=None, cls="", dark=True, w=218):
    bg, hole, t1, t2 = (INK, CREAM, CREAM, "#ff8a76") if dark else (CREAM, INK, INK, RED)
    h = 96 if struck is None else 128
    s = f'<text x="{(40+w)/2+4:.0f}" y="54" text-anchor="middle" font-size="30" font-weight="600" fill="#a7a9bb" text-decoration="line-through">{struck}</text>' if struck else ""
    y2 = 52 if struck is None else 94
    return f'''<g class="{cls}" style="transform-box:view-box;transform-origin:548px 150px">
  <path d="M418 150 C470 150, 520 170, 548 214" fill="none" stroke="{INK}" stroke-width="3"/>
  <g transform="translate(548 214) rotate(14)">
    <path d="M0 0 L40 -26 H{w-12} Q{w} -26 {w} -14 V{h-26-12} Q{w} {h-26} {w-12} {h-26} H40 Z" fill="{bg}"/>
    <circle cx="26" cy="22" r="7" fill="{hole}"/>
    <text x="{(40+w)/2+4:.0f}" y="14" text-anchor="middle" font-size="22" font-weight="600" fill="{t1}" letter-spacing="1">{l1}</text>
    {s}<text x="{(40+w)/2+4:.0f}" y="{y2}" text-anchor="middle" font-size="34" font-weight="700" fill="{t2}">{l2}</text>
  </g></g>'''

def bag(frac=None, inner="", top_extra="", tag_svg="", shadow="rgba(22,24,45,.10)", fill_cls="fill"):
    """frac: share of the inside filled green (None = no fill). inner: svg drawn over the bag body."""
    fill = ""
    if frac is not None:
        y = level(frac)
        fill = f'''<g clip-path="url(#bagclip)"><g class="{fill_cls}" data-h="{INSIDE_BOT - y:.0f}">
      <path d="M140 {y:.0f} C220 {y-14:.0f}, 280 {y+14:.0f}, 360 {y:.0f} S 480 {y-14:.0f}, 540 {y:.0f} L540 730 L140 730 Z" fill="{GREEN}"/></g>
      <path d="M470 200 L530 200 L508 690 Q506 712 484 712 L452 712 Z" fill="rgba(0,0,0,.10)"/></g>'''
    else:
        fill = '<path d="M470 200 L530 200 L508 690 Q506 712 484 712 L452 712 Z" fill="rgba(0,0,0,.08)"/>'
    return f'''<ellipse cx="340" cy="728" rx="230" ry="18" fill="{shadow}"/>
  {top_extra}
  <path d="M262 210 C262 92, 418 92, 418 210" fill="none" stroke="#8b5a2b" stroke-width="20" stroke-linecap="round"/>
  <path d="{BODY}" fill="url(#hatch)"/>
  {fill}
  <path d="M150 200 L530 200 L528 236 L152 236 Z" fill="#c98f55"/>
  {inner}
  {tag_svg}'''

def onion(x, y, s=1.0, cls=""):
    return f'''<g class="{cls}" transform="translate({x} {y}) scale({s})">
  <path d="M0 -120 C 10 -90, 30 -72, 70 -42 C 122 0, 112 82, 0 102 C -112 82, -122 0, -70 -42 C -30 -72, -10 -90, 0 -120 Z" fill="#9c4677"/>
  <path d="M0 -112 C 6 -82, 18 -66, 40 -48 C 78 -14, 72 60, 6 92" fill="none" stroke="#c2709f" stroke-width="7" stroke-linecap="round"/>
  <path d="M0 -112 C -6 -82, -18 -66, -40 -48 C -78 -14, -72 60, -6 92" fill="none" stroke="#7a2f5a" stroke-width="6" stroke-linecap="round" opacity=".7"/>
  <path d="M0 -120 C 4 -142, -4 -162, -16 -178" fill="none" stroke="#6f9440" stroke-width="9" stroke-linecap="round"/>
  <path d="M-22 100 l-10 18 M0 104 l0 20 M22 100 l10 18" stroke="#cdb48c" stroke-width="5" stroke-linecap="round"/>
</g>'''

def leaves(x, y, s=1.0):
    return f'''<g transform="translate({x} {y}) scale({s})">
  <path d="M0 0 C -30 -60, -20 -120, 10 -170 C 30 -120, 34 -60, 0 0 Z" fill="#3f8f4e"/>
  <path d="M10 -6 C 40 -50, 80 -90, 120 -110 C 110 -60, 70 -20, 10 -6 Z" fill="#57a862"/>
  <path d="M-6 -4 C -50 -40, -90 -60, -130 -64 C -110 -20, -60 0, -6 -4 Z" fill="#4c9a57"/>
</g>'''

def tomato(x, y, s=1.0):
    return f'''<g transform="translate({x} {y}) scale({s})">
  <circle r="62" fill="#e0503a"/><path d="M-20 -46 C -26 -30, -40 -22, -52 -20" stroke="#f08a78" stroke-width="7" fill="none" stroke-linecap="round"/>
  <path d="M0 -62 l-16 -10 l12 0 l4 -14 l6 14 l12 -2 l-10 12 Z" fill="#3f8f4e"/>
</g>'''

def stack(cx, base, top, face="#e3a12f", side="#c4831a", line="#a96f12", cls="", rx=120, ry=30, step=20):
    """A coin stack drawn as a cylinder from base (bottom y) up to top (y)."""
    lines = "".join(f'<path d="M{cx-rx} {y} A{rx} {ry} 0 0 0 {cx+rx} {y}" fill="none" stroke="{line}" stroke-width="2.5" opacity=".55"/>'
                    for y in range(base - step, top, -step))
    return f'''<g class="{cls}">
  <path d="M{cx-rx} {top} L{cx-rx} {base} A{rx} {ry} 0 0 0 {cx+rx} {base} L{cx+rx} {top} Z" fill="{side}"/>
  {lines}
  <ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry}" fill="{face}"/>
  <ellipse cx="{cx}" cy="{top}" rx="{rx-22}" ry="{ry-6}" fill="none" stroke="#f3c766" stroke-width="4"/>
</g>'''

def coin_pie(cls_bite="bite", keep_label=True):
    lab = '''<text x="286" y="420" text-anchor="middle" font-size="80" font-weight="700" fill="#16182d">₹4,472</text>
    <text x="286" y="464" text-anchor="middle" font-size="30" font-weight="600" fill="#16182d">you keep</text>''' if keep_label else ""
    return f'''<ellipse cx="300" cy="566" rx="220" ry="16" fill="rgba(22,24,45,.10)"/>
  <g clip-path="url(#keep)">
    <circle cx="300" cy="300" r="230" fill="#e3a12f"/>
    <circle cx="300" cy="300" r="192" fill="none" stroke="#f3c766" stroke-width="6"/>
    <circle cx="300" cy="300" r="230" fill="none" stroke="#c4831a" stroke-width="14"/>
  </g>
  {lab}
  <g class="{cls_bite}" data-to="40,-26">
    <g clip-path="url(#bite)">
      <circle cx="300" cy="300" r="230" fill="#e0503a"/>
      <circle cx="300" cy="300" r="192" fill="none" stroke="#f08a78" stroke-width="6"/>
      <circle cx="300" cy="300" r="230" fill="none" stroke="#b83a27" stroke-width="14"/>
    </g>
  </g>'''
