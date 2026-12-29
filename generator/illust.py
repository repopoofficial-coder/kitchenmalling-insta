"""손그림 레시피 일러스트 (크레용 느낌 SVG)

소품 함수는 원점 기준으로 그린 SVG 조각을 돌려주고, place()로 위치·회전·크기를 정한다.
SCENES 에 장면을 정의하고 `python3 generator/illust.py` 로 assets/illust/<이름>.svg 를 만든다.
캔버스 920x800.
"""
from pathlib import Path

INK = "#3B3332"
W, H = 920, 800

DEFS = """<defs>
<filter id="rough" x="-5%" y="-5%" width="110%" height="110%">
<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="7" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="8" result="g"/>
<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.3 1.15" result="ga"/>
<feComposite in="d" in2="ga" operator="in"/>
</filter>
<pattern id="check" width="56" height="56" patternUnits="userSpaceOnUse">
<rect width="56" height="56" fill="#FBF3E6"/><rect width="28" height="56" fill="#F4B9A8" opacity=".55"/><rect width="56" height="28" fill="#F4B9A8" opacity=".55"/></pattern>
<pattern id="checkg" width="56" height="56" patternUnits="userSpaceOnUse">
<rect width="56" height="56" fill="#F6F3E8"/><rect width="28" height="56" fill="#B9CFA0" opacity=".55"/><rect width="56" height="28" fill="#B9CFA0" opacity=".55"/></pattern>
<pattern id="checky" width="56" height="56" patternUnits="userSpaceOnUse">
<rect width="56" height="56" fill="#FBF6E6"/><rect width="28" height="56" fill="#F3D28A" opacity=".55"/><rect width="56" height="28" fill="#F3D28A" opacity=".55"/></pattern>
<pattern id="wood" width="120" height="40" patternUnits="userSpaceOnUse">
<rect width="120" height="40" fill="#D9A877"/>
<path d="M0 14 Q30 8 60 14 T120 14" stroke="#C48F5E" stroke-width="3" fill="none"/>
<path d="M0 32 Q40 27 80 32 T160 32" stroke="#C48F5E" stroke-width="2" fill="none"/></pattern>
</defs>"""


def place(svg, x=0, y=0, rot=0, s=1):
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{svg}</g>'


def scene(*parts, seeds=""):
    body = "".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}'
            f'<g filter="url(#rough)" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
            f'<g stroke="none">{seeds}</g></svg>')


# ---------- 바닥 ----------
def cloth(w=430, h=370, fill="check"):
    return f'<path d="M0 20 L{w} 0 L{w+5} {h-20} L10 {h} Z" fill="url(#{fill})"/>'


def board(w=510, h=330):
    return (f'<path d="M0 30 Q0 2 30 0 L{w-30} -8 Q{w} -8 {w+2} 22 L{w+8} {h-30} Q{w+8} {h} {w-22} {h+2} '
            f'L40 {h+12} Q6 {h+14} 6 {h-18} Z" fill="url(#wood)"/>'
            f'<circle cx="{w-35}" cy="40" r="14" fill="#FBF7F0"/>')


# ---------- 도구 ----------
def knife():
    return ('<path d="M0 80 L270 0 Q300 -8 295 15 L30 110 Z" fill="#E7E5E1"/>'
            '<path d="M270 0 L360 -28 Q390 -34 387 -16 L300 20 Z" fill="#3B3332"/>')


def whisk():
    wires = "".join(f'<path d="M0 0 Q{dx} 120 0 230 Q{-dx} 120 0 0" fill="none" stroke-width="4"/>'
                    for dx in (30, 55, 80))
    return (f'<g transform="translate(0 150)">{wires}</g>'
            '<path d="M0 150 L0 -40" stroke-width="16"/>'
            '<rect x="-14" y="-60" width="28" height="90" rx="12" fill="#F4B9A8"/>')


def spoon():
    return ('<ellipse cx="0" cy="0" rx="38" ry="52" fill="#E7E5E1"/>'
            '<path d="M0 52 L0 280" stroke-width="16"/>')


def spatula():
    return ('<path d="M-45 0 Q-48 -90 0 -95 Q48 -90 45 0 Q40 30 0 32 Q-40 30 -45 0 Z" fill="#F4B9A8"/>'
            '<path d="M0 30 L0 260" stroke-width="16"/>')


def fork():
    return ('<path d="M0 0 L0 220" stroke-width="15"/>'
            '<path d="M0 220 Q-24 250 -24 300 M0 220 Q-8 255 -8 305 M0 220 Q8 255 8 305 M0 220 Q24 250 24 300" '
            'stroke-width="7" fill="none"/>')


def chopsticks():
    return ('<path d="M0 0 L300 -60" stroke-width="10"/><path d="M10 26 L310 -24" stroke-width="10"/>')


# ---------- 그릇 ----------
def mixing_bowl(rx=170, fill="#FDFBF8", inner="#F7E4E0", content=""):
    return (f'<ellipse cx="0" cy="0" rx="{rx}" ry="{rx*0.28}" fill="{inner}"/>{content}'
            f'<path d="M{-rx} 0 Q{-rx+15} {rx*0.95} 0 {rx*1.02} Q{rx-15} {rx*0.95} {rx} 0" fill="{fill}"/>'
            f'<ellipse cx="0" cy="0" rx="{rx}" ry="{rx*0.28}" fill="none"/>')


_CLIP = [0]


def glass_bowl(rx=150, layers=()):
    """layers: [(color, height), ...] 아래부터. 그릇 모양 안쪽만 칠한다."""
    _CLIP[0] += 1
    cid = f"gb{_CLIP[0]}"
    body = f"M{-rx} 0 Q{-rx+18} {rx*0.85} 0 {rx*0.88} Q{rx-18} {rx*0.85} {rx} 0 Z"
    out = [f'<clipPath id="{cid}"><path d="{body}"/></clipPath>',
           f'<path d="M-{rx*0.42} {rx*0.86} L-{rx*0.35} {rx*1.08} L{rx*0.35} {rx*1.08} L{rx*0.42} {rx*0.86}" fill="#E4EFF2"/>',
           f'<path d="{body}" fill="#EEF4F6"/>', f'<g clip-path="url(#{cid})" stroke-width="3">']
    y = rx * 0.9
    for color, h in layers:
        out.append(f'<path d="M{-rx} {y} L{-rx} {y-h} Q0 {y-h+16} {rx} {y-h} L{rx} {y} Z" fill="{color}"/>')
        y -= h
    out.append('</g>')
    out.append(f'<path d="{body}" fill="#DDEBEF" fill-opacity=".25"/>')
    out.append(f'<ellipse cx="0" cy="0" rx="{rx}" ry="{rx*0.24}" fill="#FFFDF6" fill-opacity=".9"/>')
    out.append(f'<path d="M{-rx*0.72} {rx*0.18} Q{-rx*0.74} {rx*0.48} {-rx*0.52} {rx*0.68}" stroke="#FFFFFF" stroke-width="9" fill="none"/>')
    return "".join(out)


def flower_plate(rx=230, content=""):
    ry = rx * 0.42
    scallop = " ".join(f"{rx*1.0*__import__('math').cos(t*0.2618):.1f},{ry*__import__('math').sin(t*0.2618):.1f}"
                       for t in range(24))
    import math
    tulips = ""
    for k in range(10):
        a = k * math.pi * 2 / 10
        x, y = rx * 0.78 * math.cos(a), ry * 0.78 * math.sin(a)
        tulips += (f'<path d="M{x:.0f} {y:.0f} l-8 14" stroke="#8FB27A" stroke-width="4"/>'
                   f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="10" ry="8" fill="#F2A6A0" stroke-width="3"/>')
    return (f'<ellipse cx="0" cy="12" rx="{rx}" ry="{ry}" fill="#E9E1D8"/>'
            f'<polygon points="{scallop}" fill="#FFFDF8"/>'
            f'<ellipse cx="0" cy="0" rx="{rx*0.62}" ry="{ry*0.62}" fill="none" stroke-width="3" stroke-opacity=".5"/>'
            f'{tulips}{content}')


def ttukbaegi(rx=200, stew=True, lid=False):
    ry = rx * 0.3
    inner = ""
    if stew:
        inner = (f'<ellipse cx="0" cy="6" rx="{rx*0.88}" ry="{ry*0.8}" fill="#D9573E"/>'
                 + place(cabbage_bit(), -90, 0, -15) + place(cabbage_bit(), 70, 12, 20)
                 + place(tofu(46), -20, -4, 8) + place(tofu(46), 50, -14, -10) + place(tofu(46), -110, 18, 0)
                 + place(scallion(), 10, 22) + place(scallion(), -60, -12) + place(scallion(), 110, -6))
    body = (f'<path d="M{-rx} 0 Q{-rx+10} {rx*0.75} 0 {rx*0.8} Q{rx-10} {rx*0.75} {rx} 0" fill="#2F2B2B"/>'
            f'<path d="M{-rx} 6 Q{-rx-60} 10 {-rx-50} 44 Q{-rx-10} 50 {-rx+12} 36" fill="#2F2B2B"/>'
            f'<path d="M{rx} 6 Q{rx+60} 10 {rx+50} 44 Q{rx+10} 50 {rx-12} 36" fill="#2F2B2B"/>')
    for k in range(-4, 5):
        body += f'<path d="M{k*rx*0.2:.0f} {ry*1.0:.0f} L{k*rx*0.18:.0f} {rx*0.72:.0f}" stroke="#5a5252" stroke-width="3"/>'
    rim = f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" fill="#2F2B2B"/><ellipse cx="0" cy="0" rx="{rx*0.92}" ry="{ry*0.85}" fill="#3a3434"/>'
    return body + rim + inner


def bibim_bowl(rx=230, content=""):
    ry = rx * 0.32
    return (f'<path d="M{-rx} 0 Q{-rx+20} {rx*0.42} 0 {rx*0.46} Q{rx-20} {rx*0.42} {rx} 0" fill="#F4EEE4"/>'
            f'<path d="M-70 {rx*0.45} L-60 {rx*0.53} L60 {rx*0.53} L70 {rx*0.45}" fill="#E9E1D3"/>'
            f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" fill="#FBF8F2"/>'
            f'<ellipse cx="0" cy="6" rx="{rx*0.86}" ry="{ry*0.78}" fill="#EEE6DA" stroke-width="3"/>{content}')


def small_bowl(rx=80, fill="#D9483B"):
    return (f'<path d="M{-rx} 0 Q{-rx+8} {rx*0.8} 0 {rx*0.85} Q{rx-8} {rx*0.8} {rx} 0" fill="#FDFBF8"/>'
            f'<ellipse cx="0" cy="0" rx="{rx}" ry="{rx*0.3}" fill="#FDFBF8"/>'
            f'<ellipse cx="0" cy="2" rx="{rx*0.82}" ry="{rx*0.22}" fill="{fill}"/>')


def pan(r=170, content=""):
    return (f'<path d="M{r-10} -10 L{r+230} -60" stroke-width="22"/>'
            f'<ellipse cx="0" cy="0" rx="{r}" ry="{r*0.45}" fill="#4A4444"/>'
            f'<ellipse cx="0" cy="-4" rx="{r*0.86}" ry="{r*0.37}" fill="#5C5555" stroke-width="3"/>{content}')


def microwave():
    return ('<rect x="0" y="0" width="420" height="270" rx="26" fill="#F1E7DA"/>'
            '<rect x="28" y="30" width="270" height="210" rx="16" fill="#C9D6D8"/>'
            '<path d="M60 70 L120 50 M60 110 L170 70" stroke="#FFFFFF" stroke-width="8"/>'
            '<circle cx="355" cy="80" r="22" fill="#FBF7F0"/><circle cx="355" cy="145" r="22" fill="#FBF7F0"/>'
            '<rect x="325" y="190" width="60" height="22" rx="8" fill="#D9483B"/>'
            '<path d="M40 270 L40 292 M380 270 L380 292" stroke-width="8"/>')


# ---------- 재료 ----------
STRAW = ('<path d="M-50 -20 Q-90 -50 -70 -80 Q-40 -100 0 -80 Q40 -100 62 -70 Q75 -35 30 10 Q5 40 -10 45 Q-30 25 -50 -20 Z" fill="#E8543F"/>'
         '<path d="M-50 -80 Q-30 -110 -4 -84 Q15 -115 40 -82" fill="#7BAE5A"/>')


def strawberry():
    return STRAW


def straw_seeds(x, y, s=1):
    pts = [(-25, -35), (15, -40), (-5, -5), (30, -15), (-40, -60), (5, -62), (-20, 15)]
    return "".join(f'<circle cx="{x+px*s:.0f}" cy="{y+py*s:.0f}" r="{4*s:.1f}" fill="#FFE9A8"/>' for px, py in pts)


def straw_quarter():
    return '<path d="M0 0 Q30 -30 65 0 L35 65 Z" fill="#F07A66"/>'


def mash(rx=140):
    return (f'<path d="M{-rx} 6 Q{-rx*0.7} -24 {-rx*0.4} -4 Q{-rx*0.1} -34 {rx*0.2} -8 Q{rx*0.55} -34 {rx*0.85} -10 '
            f'Q{rx*1.05} -6 {rx} 10 Q{rx*0.4} 38 0 36 Q{-rx*0.6} 38 {-rx} 6 Z" fill="#E04B3A"/>')


def cream(rx=140):
    return (f'<path d="M{-rx} 10 Q{-rx*0.8} -40 {-rx*0.4} -20 Q{-rx*0.2} -70 {rx*0.1} -30 Q{rx*0.3} -80 {rx*0.5} -30 '
            f'Q{rx*0.9} -50 {rx} 10 Q0 40 {-rx} 10 Z" fill="#FFF3D6"/>'
            f'<path d="M{rx*0.1} -30 Q{rx*0.18} -62 {rx*0.05} -90" fill="none" stroke-width="5"/>')


def meringue(s=1):
    return (f'<g transform="scale({s})"><path d="M-45 20 Q-50 -10 -20 -20 Q-25 -45 0 -50 Q5 -75 -5 -90 Q30 -70 25 -45 '
            'Q50 -35 42 -10 Q55 15 40 22 Q0 34 -45 20 Z" fill="#FFF8F0"/>'
            '<path d="M-20 -20 Q5 -12 25 -45 M-38 5 Q0 10 42 -10" fill="none" stroke-width="3"/></g>')


def meringue_bits():
    return ('<path d="M0 0 L30 -20 L50 6 L22 26 Z" fill="#FFF8F0"/><path d="M70 10 L95 -6 L110 18 L84 30 Z" fill="#FFF8F0"/>'
            '<path d="M-40 30 L-16 18 L-6 42 L-30 50 Z" fill="#FFF8F0"/><path d="M40 40 L60 34 L64 54 L44 58 Z" fill="#FFF8F0"/>')


def mochi(r=70, cut=False):
    if not cut:
        return (f'<path d="M{-r} 20 Q{-r} {-r} 0 {-r} Q{r} {-r} {r} 20 Q{r*0.6} {r*0.55} 0 {r*0.55} Q{-r*0.6} {r*0.55} {-r} 20 Z" fill="#FFFDF8"/>'
                f'<ellipse cx="{-r*0.35}" cy="{-r*0.45}" rx="{r*0.18}" ry="{r*0.1}" fill="#FFFFFF" stroke="none"/>')
    dome = lambda k: f"M{-r*k} 0 Q{-r*k} {-r*1.15*k} 0 {-r*1.15*k} Q{r*k} {-r*1.15*k} {r*k} 0 Q0 {r*0.18*k} {-r*k} 0 Z"
    return (f'<path d="{dome(1)}" fill="#FFFDF8"/>'
            f'<path d="{dome(0.8)}" fill="#EBD9BF" stroke-width="3"/>'
            + place(STRAW, 0, -r*0.62, 180, r/135)
            + f'<path d="M0 {-r*0.85} L0 {-r*0.25}" stroke="#FBD3C8" stroke-width="5"/>')


def dough(rx=150):
    return (f'<path d="M{-rx} 0 Q{-rx} {-rx*0.5} {-rx*0.4} {-rx*0.48} Q0 {-rx*0.62} {rx*0.45} {-rx*0.46} '
            f'Q{rx} {-rx*0.4} {rx} 0 Q{rx*0.8} {rx*0.36} 0 {rx*0.34} Q{-rx*0.8} {rx*0.36} {-rx} 0 Z" fill="#FFFDF6"/>')


def bean_paste_ball(r=34):
    return f'<circle r="{r}" fill="#F1E4CF"/>'


def tofu(s=60):
    return (f'<path d="M{-s/2} {-s/3} L{s/2} {-s/2} L{s/2} {s/3} L{-s/2} {s/2} Z" fill="#FFFBF0"/>'
            f'<path d="M{-s/2} {-s/3} L{-s/2+10} {-s/3-10} L{s/2+10} {-s/2-10} L{s/2} {-s/2}" fill="#F3EBDA" stroke-width="3"/>')


def tofu_block():
    return ('<rect x="-110" y="-60" width="220" height="120" rx="10" fill="#FFFBF0"/>'
            '<path d="M-110 -60 L-80 -90 L140 -90 L110 -60 M110 60 L140 30 L140 -90" fill="#F3EBDA"/>')


def cabbage_bit():
    return '<path d="M-40 0 Q-30 -30 0 -26 Q30 -34 42 -4 Q20 18 -40 0 Z" fill="#E6EFC8"/><path d="M-30 -4 Q0 -14 34 -8" fill="none" stroke-width="3"/>'


def cabbage_leaf(flip=1):
    return (f'<path d="M0 0 Q{-90*flip} -40 {-70*flip} -150 Q{-30*flip} -230 {40*flip} -200 Q{110*flip} -150 {80*flip} -40 Q40 10 0 0 Z" fill="#EEF4D2"/>'
            f'<path d="M0 0 Q{10*flip} -100 {10*flip} -190" fill="none" stroke-width="4"/>'
            f'<path d="M{8*flip} -60 L{-40*flip} -90 M{10*flip} -110 L{50*flip} -140" stroke-width="3"/>')


def onion_slices():
    return ('<path d="M0 0 Q40 -40 80 0" fill="none"/><path d="M20 20 Q60 -20 100 20" fill="none"/>'
            '<path d="M-20 30 Q20 -10 60 30" fill="none" stroke="#C9A5D6"/>')


def scallion():
    return '<circle r="9" fill="#9CC57A" stroke-width="3"/><circle r="3" fill="#E8F3D8" stroke="none"/>'


def scallion_stalk():
    return ('<path d="M0 0 L260 -40" stroke="#3B3332" stroke-width="26"/><path d="M0 0 L260 -40" stroke="#F4F7EC" stroke-width="16"/>'
            '<path d="M150 -24 L260 -40" stroke="#8DBE6C" stroke-width="16"/>')


def bomdong(r=120):
    import math
    leaves = ""
    for k in range(7):
        a = k * 360 / 7
        leaves += place(f'<path d="M0 0 Q-40 -{r*0.6} 0 -{r} Q40 -{r*0.6} 0 0 Z" fill="#9CC57A"/>'
                        f'<path d="M0 -6 L0 -{r*0.8}" stroke-width="3" stroke="#E8F3D8"/>', 0, 0, a)
    return leaves + f'<circle r="{r*0.2}" fill="#F3EFB8"/>'


def leaf_pieces():
    return "".join(place('<path d="M0 0 Q-20 -30 0 -50 Q22 -30 0 0 Z" fill="#9CC57A"/>', x, y, r)
                   for x, y, r in [(0, 0, -20), (40, 10, 30), (80, -8, -40), (20, 40, 60), (70, 40, 10), (-30, 30, 100)])


def rice(rx=110):
    return (f'<path d="M{-rx} 10 Q{-rx} {-rx*0.55} 0 {-rx*0.6} Q{rx} {-rx*0.55} {rx} 10 Q0 30 {-rx} 10 Z" fill="#FFFFFF"/>'
            + "".join(f'<path d="M{x} {y} l8 -4" stroke-width="3"/>' for x, y in [(-50, -20), (-10, -40), (30, -24), (60, -4), (-70, 0), (0, -6)]))


def fried_egg(r=80):
    return (f'<path d="M{-r} 0 Q{-r} {-r*0.6} {-r*0.2} {-r*0.55} Q{r*0.4} {-r*0.75} {r} {-r*0.2} Q{r*1.05} {r*0.4} {r*0.3} {r*0.5} '
            f'Q{-r*0.7} {r*0.6} {-r} 0 Z" fill="#FFFFFF"/><ellipse cx="0" cy="-6" rx="{r*0.38}" ry="{r*0.3}" fill="#F7B733"/>'
            f'<ellipse cx="-8" cy="-14" rx="8" ry="5" fill="#FFE6A0" stroke="none"/>')


def gochujang_blob():
    return '<path d="M-30 0 Q-28 -26 0 -28 Q30 -26 30 0 Q0 14 -30 0 Z" fill="#C7372A"/>'


def sesame(x, y):
    return "".join(f'<ellipse cx="{x+dx}" cy="{y+dy}" rx="5" ry="3" fill="#F6E7C1" transform="rotate({r} {x+dx} {y+dy})"/>'
                   for dx, dy, r in [(0, 0, 20), (18, 8, -30), (-16, 12, 60), (6, 20, 0), (28, -6, 45), (-26, -4, -20)])


def bottle(color="#E9B24A"):
    return ('<path d="M-40 0 L-40 -180 Q-40 -220 -14 -230 L-14 -280 L14 -280 L14 -230 Q40 -220 40 -180 L40 0 Q0 12 -40 0 Z" '
            f'fill="{color}" fill-opacity=".85"/><rect x="-18" y="-310" width="36" height="34" rx="6" fill="#3B3332"/>'
            '<rect x="-30" y="-150" width="60" height="70" rx="6" fill="#FFFDF8"/>')


def steam(x, y):
    return "".join(f'<path d="M{x+dx} {y} q-18 -30 0 -60 q18 -30 0 -60" fill="none" stroke-width="5" stroke-opacity=".7"/>'
                   for dx in (-50, 0, 50))


def sparkle(x, y, s=1):
    return f'<path d="M{x} {y-24*s} L{x} {y+24*s} M{x-24*s} {y} L{x+24*s} {y}" stroke-width="5"/>'


def drops(x, y):
    return "".join(f'<path d="M{x+dx} {y+dy} q-8 14 0 20 q8 -6 0 -20 Z" fill="#BFE0EA" stroke-width="3"/>'
                   for dx, dy in [(0, 0), (30, 20), (-26, 30)])


def bowl_label(x, y, text):
    return ""


# ---------- 장면 ----------
SCENES = {
    # 딸기 이튼 메스
    "eton_2": lambda: scene(
        place(cloth(560, 420), 300, 330),
        place(mixing_bowl(220, content=place(cream(185), 0, -18)), 520, 470),
        place(whisk(), 560, 150, 18),
        place(small_bowl(70, "#FFFFFF"), 150, 560),
        sparkle(760, 210), sparkle(820, 300, .7)),
    "eton_3": lambda: scene(
        place(board(520, 340), 60, 330),
        place(meringue(1.2), 200, 470), place(meringue(1), 330, 520, 20), place(meringue(.9), 270, 600, -15),
        place(meringue_bits(), 430, 600, 0, 1.3),
        place(small_bowl(110, "#FFF8F0"), 740, 520),
        place(meringue_bits(), 700, 500, 0, .8)),
    "eton_4": lambda: scene(
        place(cloth(600, 380, "checky"), 160, 400),
        place(glass_bowl(190, [("#E04B3A", 60), ("#FFFDF6", 70), ("#F07A66", 40), ("#FFFDF6", 60)]), 470, 380),
        place(meringue(.8), 420, 330, -10), place(meringue(.7), 520, 320, 15),
        place(straw_quarter(), 450, 290, 20), place(straw_quarter(), 540, 300, -30),
        place(spoon(), 740, 230, -28),
        sparkle(250, 260), sparkle(720, 560, .7)),
    # 딸기 찹쌀떡
    "mochi_1": lambda: scene(
        place(board(520, 330), 40, 340),
        place(strawberry(), 170, 480), place(strawberry(), 300, 470, 10),
        place(bean_paste_ball(40), 420, 560), place(bean_paste_ball(40), 330, 600),
        place(mochi(78, False).replace("#FFFDF8", "#F1E4CF"), 650, 560),
        place(strawberry(), 650, 520, 0, .7)),
    "mochi_2": lambda: scene(
        place(microwave(), 380, 220),
        place(mixing_bowl(150, inner="#FFFDF6"), 220, 560),
        place(spatula(), 260, 400, 30),
        steam(220, 470)),
    "mochi_3": lambda: scene(
        place(board(560, 340), 60, 320),
        place(dough(120), 240, 520), place(dough(80), 470, 490), place(dough(80), 470, 600),
        place(spatula(), 730, 330, -20)),
    "mochi_4": lambda: scene(
        place(cloth(620, 360, "check"), 150, 420),
        place(flower_plate(260, place(mochi(84, True), -95, 10) + place(mochi(84, True), 95, 10)
                           + place(mochi(60), 0, 70)), 460, 560),
        place(knife(), 80, 260, 8, .8),
        sparkle(760, 260), sparkle(820, 340, .6)),
    # 배추 두부 짜글이
    "jjageuli_1": lambda: scene(
        place(board(560, 340), 40, 330),
        place(cabbage_leaf(1), 180, 620), place(cabbage_leaf(-1), 300, 640, 10),
        place(tofu_block(), 450, 460, 0, .8),
        place(onion_slices(), 420, 590),
        place(scallion_stalk(), 560, 220, 0, .9),
        place(knife(), 600, 640, -10, .8)),
    "jjageuli_2": lambda: scene(
        place(cloth(520, 330, "checkg"), 380, 450),
        place(ttukbaegi(220, stew=False) + '<ellipse cx="0" cy="6" rx="190" ry="54" fill="#C9472F"/>'
              + place(onion_slices(), -70, -10, 0, 1.1), 470, 420),
        place(spatula(), 620, 260, 25),
        place(small_bowl(70, "#C7372A"), 140, 620)),
    "jjageuli_3": lambda: scene(
        place(cloth(560, 330, "checkg"), 320, 470),
        place(ttukbaegi(230), 470, 440),
        steam(470, 300),
        place(spoon(), 790, 330, 25, .8)),
    "jjageuli_4": lambda: scene(
        place(cloth(620, 330, "checkg"), 140, 470),
        place(ttukbaegi(210), 330, 470),
        place(small_bowl(120, "#FFFFFF") + place(rice(80), 0, 0), 720, 540),
        place(chopsticks(), 560, 380, -10, .8),
        steam(330, 340)),
    # 봄동 비빔밥
    "bomdong_1": lambda: scene(
        place(board(520, 330), 50, 340),
        place(bomdong(150), 230, 480),
        place(leaf_pieces(), 400, 520, 0, 1.2),
        place(knife(), 380, 300, 10, .8),
        place(mixing_bowl(120, inner="#DCEFF5"), 760, 560), drops(760, 420)),
    "bomdong_2": lambda: scene(
        place(cloth(520, 340, "check"), 360, 440),
        place(small_bowl(150, "#C7372A") + sesame(-20, -2) + sesame(40, 6), 560, 520),
        place(spoon(), 700, 260, 30, .8),
        place(bottle("#E9B24A"), 180, 700, 0, .9)),
    "bomdong_3": lambda: scene(
        place(pan(190, place(fried_egg(90), 0, -10)), 330, 480),
        steam(330, 380)),
    "bomdong_4": lambda: scene(
        place(cloth(640, 340, "checkg"), 140, 460),
        place(bibim_bowl(260, place(rice(150), 0, 10) + place(leaf_pieces(), -150, -20, 0, 1.1)
                         + place(leaf_pieces(), 60, -10, 30, 1.1) + place(fried_egg(70), -10, -30)
                         + place(gochujang_blob(), 70, -40) + sesame(-40, -60) + sesame(60, 0)), 470, 470),
        place(spoon(), 780, 280, 25, .8)),
}

SEEDS = {
    "mochi_1": straw_seeds(170, 480) + straw_seeds(300, 470) + straw_seeds(650, 520, .7),
}


def build_all(names=None):
    out = Path(__file__).resolve().parent.parent / "assets" / "illust"
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        if names and name not in names:
            continue
        svg = fn()
        if name in SEEDS:
            svg = svg.replace('<g stroke="none"></g>', f'<g stroke="none">{SEEDS[name]}</g>')
        (out / f"{name}.svg").write_text(svg, encoding="utf-8")
    return out


if __name__ == "__main__":
    import sys
    print(build_all(sys.argv[1:] or None))
