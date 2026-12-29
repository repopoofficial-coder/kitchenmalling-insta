"""레시피 표지용 완성 요리 손그림 (1080x640). `python3 generator/illust_hero.py` → assets/illust/<메뉴>_hero.svg"""
import math
import random
from pathlib import Path

from illust import DEFS, INK, green, napa, place

W, H = 1080, 640
HDEFS = DEFS


def hero(*parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{HDEFS}'
            f'<g filter="url(#rough)" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
            + "".join(parts) + '</g></svg>')


def shadow(x, y, rx, ry):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#B9705E" fill-opacity=".35" stroke="none"/>'


def mat(fill, x=130, y=300, w=820, h=310):
    return f'<path d="M{x+50} {y} L{x+w-50} {y-6} L{x+w} {y+h} L{x} {y+h+4} Z" fill="url(#{fill})"/>'


def berry_half(s=1):
    """세로로 자른 딸기 단면"""
    return (f'<g transform="scale({s})">'
            '<path d="M0 72 Q-62 28 -56 -22 Q-48 -56 0 -48 Q48 -56 56 -22 Q62 28 0 72 Z" fill="#E23B2E"/>'
            '<path d="M0 50 Q-38 18 -35 -16 Q-26 -34 0 -30 Q26 -34 35 -16 Q38 18 0 50 Z" fill="#F9A79A" stroke="none"/>'
            '<path d="M0 32 Q-15 8 0 -16 Q15 8 0 32 Z" fill="#FFF1EA" stroke="none"/>'
            '<path d="M-38 -48 Q-22 -72 -4 -52 Q6 -80 16 -52 Q34 -68 42 -44 Q0 -34 -38 -48 Z" fill="#6FA64C"/></g>')


def berry_whole(s=1):
    seeds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="3.5" ry="5" fill="#FFE08A" stroke="none"/>'
                    for x, y in [(-28, -14), (0, -20), (28, -12), (-14, 10), (16, 12), (0, 38), (-34, 8), (36, 10)])
    return (f'<g transform="scale({s})"><path d="M0 72 Q-66 26 -58 -22 Q-48 -56 0 -48 Q48 -56 58 -22 Q66 26 0 72 Z" fill="#E23B2E"/>{seeds}'
            '<path d="M-42 -46 Q-24 -76 -4 -52 Q6 -84 16 -52 Q38 -70 46 -42 Q20 -30 0 -36 Q-22 -28 -42 -46 Z" fill="#6FA64C"/></g>')


def cloud(pts, fill="#FFFAEE"):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>' for x, y, r in pts) + \
           "".join(f'<circle cx="{x}" cy="{y}" r="{r-4}" fill="{fill}" stroke="none"/>' for x, y, r in pts)


def shard(s=1):
    return (f'<g transform="scale({s})"><path d="M-44 18 L-30 -30 L12 -42 L46 -10 L32 26 L-10 34 Z" fill="#FFFFFF"/>'
            '<path d="M-24 -14 L8 -22 M-20 6 L22 0" fill="none" stroke="#D9C7B4" stroke-width="4"/></g>')


def mint():
    leaf = '<path d="M0 0 Q-24 -28 0 -62 Q24 -28 0 0 Z" fill="#7DB65A"/><path d="M0 -6 L0 -46" stroke-width="3"/>'
    return place(leaf, 0, 0, -38) + place(leaf, 0, 0, 34)


def eton():
    cx, ry0, rx = 540, 330, 235
    body = f"M{cx-rx} {ry0} Q{cx-rx+20} {ry0+190} {cx} {ry0+205} Q{cx+rx-20} {ry0+190} {cx+rx} {ry0} Z"
    inside = (f'<clipPath id="g"><path d="{body}"/></clipPath><path d="{body}" fill="#F4FAFB"/><g clip-path="url(#g)">'
              f'<rect x="{cx-rx}" y="{ry0+128}" width="{2*rx}" height="100" fill="#E23B2E"/>'
              + cloud([(cx-150, ry0+90, 62), (cx-50, ry0+104, 66), (cx+60, ry0+98, 66), (cx+160, ry0+84, 60)])
              + place(berry_half(.8), cx-120, ry0+42, 20) + place(berry_half(.8), cx+20, ry0+44, -14) + place(berry_half(.8), cx+140, ry0+36, 28)
              + '</g>')
    flowers = "".join(f'<g transform="translate({cx+dx} {ry0+dy})" stroke="#4E74B8" stroke-width="4" fill="none">'
                      '<g stroke="none" fill="#5F82C4"><circle cx="-9" r="7"/><circle cx="9" r="7"/><circle cy="-9" r="7"/><circle cy="9" r="7"/><circle r="5" fill="#FFFFFF"/></g></g>'
                      for dx, dy in [(-170, 60), (-90, 84), (0, 92), (90, 84), (170, 60)])
    return hero(
        mat("checky"), shadow(cx, 602, 170, 18),
        f'<path d="M{cx-44} {ry0+198} L{cx-88} {ry0+262} Q{cx} {ry0+282} {cx+88} {ry0+262} L{cx+44} {ry0+198} Z" fill="#E6F1F4"/>',
        inside, flowers,
        f'<path d="{body}" fill="none"/>',
        # 그릇 위로 수북하게
        cloud([(cx-150, ry0-24, 66), (cx+150, ry0-24, 66), (cx-60, ry0-70, 78), (cx+66, ry0-66, 76), (cx, ry0-20, 82), (cx+4, ry0-140, 60)]),
        f'<path d="M{cx-120} {ry0-70} Q{cx-60} {ry0-20} {cx-10} {ry0-74} Q{cx+40} {ry0-16} {cx+96} {ry0-60} Q{cx+130} {ry0-30} {cx+170} {ry0-40}" fill="none" stroke="#E23B2E" stroke-width="18"/>',
        place(shard(1.05), cx-168, ry0-62, -20), place(shard(.95), cx+152, ry0-90, 24), place(shard(.75), cx+30, ry0-20, 8),
        place(berry_half(1.05), cx-82, ry0-112, -20), place(berry_half(.95), cx+84, ry0-118, 22),
        place(berry_half(.7), cx-60, ry0-6, 40), place(berry_half(.7), cx+110, ry0-4, -30),
        place(berry_whole(1.05), cx, ry0-200, 6), place(mint(), cx+58, ry0-226, 30),
        f'<path d="M{cx-rx} {ry0} Q{cx} {ry0+62} {cx+rx} {ry0}" fill="none" stroke-width="6"/>',
        f'<path d="M{cx-rx+34} {ry0+46} Q{cx-rx+44} {ry0+110} {cx-rx+92} {ry0+150}" fill="none" stroke="#FFFFFF" stroke-width="12"/>',
        place(berry_whole(.85), 210, 540, -60), place(shard(.8), 850, 560, 10), place(shard(.5), 910, 520, 40))


def mochi_cut(s=1):
    dome = lambda k, b=0: (f"M{-130*k} {40*k+b} Q{-142*k} {-112*k+b} 0 {-116*k+b} Q{142*k} {-112*k+b} {130*k} {40*k+b} "
                           f"Q{110*k} {84*k+b} 0 {86*k+b} Q{-110*k} {84*k+b} {-130*k} {40*k+b} Z")
    return (f'<g transform="scale({s})"><path d="{dome(1)}" fill="#FFFFFF"/>'
            f'<path d="{dome(.8, -3)}" fill="#EFD9B4" stroke-width="4"/>'
            + place(berry_half(1.0).replace('<path d="M-38 -48 Q-22 -72 -4 -52 Q6 -80 16 -52 Q34 -68 42 -44 Q0 -34 -38 -48 Z" fill="#6FA64C"/>', ''), 0, 0, 180)
            + '</g>')


def mochi_whole(s=1):
    return (f'<g transform="scale({s})"><path d="M-130 40 Q-142 -112 0 -116 Q142 -112 130 40 Q110 84 0 86 Q-110 84 -130 40 Z" fill="#FFFFFF"/>'
            '<path d="M96 30 Q70 62 10 66" fill="none" stroke="#EFE4D6" stroke-width="12"/>'
            '<path d="M-92 -30 Q-82 -72 -46 -88" fill="none" stroke="#E8DDD0" stroke-width="7"/></g>')


def mochi():
    cx, cy, rx, ry = 540, 440, 400, 150
    n = 26
    edge = "".join(f'<circle cx="{cx+rx*math.cos(2*math.pi*k/n):.0f}" cy="{cy+ry*math.sin(2*math.pi*k/n):.0f}" r="34" fill="#FFFDF8"/>' for k in range(n))
    tulips = ""
    for k in range(14):
        a = 2 * math.pi * (k + .5) / 14
        x, y = cx + rx * .86 * math.cos(a), cy + ry * .86 * math.sin(a)
        tulips += (f'<g transform="translate({x:.0f} {y:.0f}) scale(.9)"><path d="M0 8 L0 30 M0 26 Q-20 22 -22 4 M0 26 Q20 22 22 4" fill="none" stroke="#8FB27A" stroke-width="6"/>'
                   '<path d="M-13 -14 L-5 -5 L0 -17 L5 -5 L13 -14 Q17 11 0 13 Q-17 11 -13 -14 Z" fill="#F29C98" stroke="none"/></g>')
    return hero(
        mat("check", y=330, h=280), shadow(cx, 588, 380, 28), edge,
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx+8}" ry="{ry+8}" fill="#FFFDF8" stroke="none"/>',
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*.72}" ry="{ry*.7}" fill="none" stroke="#D8CCBE" stroke-width="4"/>', tulips,
        shadow(cx, 400, 260, 40),
        place(mochi_whole(1.12), cx, 196, 0),
        place(mochi_cut(1.22), cx-168, 372, -3), place(mochi_cut(1.22), cx+168, 372, 3),
        place(berry_whole(.72), cx, 500, 80))


def opening(cid, cx, cy, rx, ry, content):
    return (f'<clipPath id="{cid}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{content}</g>')


def tofu_slab(s=1):
    return (f'<g transform="scale({s})"><path d="M-62 -26 L30 -44 L66 -8 L-28 14 Z" fill="#FFFBEF"/>'
            '<path d="M-62 -26 L-28 14 L-28 46 L-62 8 Z" fill="#EFE3CB"/><path d="M-28 14 L66 -8 L66 24 L-28 46 Z" fill="#F8EFDC"/>'
            '<path d="M-20 -22 Q6 -34 26 -22 Q14 -8 -8 -8 Z" fill="#E4573B" fill-opacity=".8" stroke="none"/></g>')


def ring(x, y, r=13):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#86BC5C" stroke-width="4"/><circle cx="{x}" cy="{y}" r="{r*.45}" fill="#EEF6DA" stroke="none"/>')


def chili(x, y, rot=0):
    return f'<g transform="translate({x} {y}) rotate({rot})"><ellipse rx="17" ry="11" fill="#D42A20" stroke-width="4"/><ellipse rx="7" ry="4" fill="#FFE3B8" stroke="none"/></g>'


def jjageuli():
    cx, cy, rx, ry = 540, 300, 330, 138
    bubbles = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#F0805F" stroke="#A8301F" stroke-width="3"/>'
                      for x, y, r in [(310, 330, 11), (330, 352, 7), (770, 330, 11), (748, 356, 8), (600, 412, 9), (470, 408, 8), (420, 214, 8), (690, 220, 9)])
    stew = (f'<rect x="{cx-rx}" y="{cy-ry}" width="{2*rx}" height="{2*ry}" fill="#D4412B" stroke="none"/>' + bubbles
            + place(napa(1.15), 366, 262, -12) + place(napa(1.15), 706, 262, 14) + place(napa(1.0), 530, 212, 0)
            + place(napa(1.0), 420, 372, 8) + place(napa(1.0), 668, 374, -10)
            + place(tofu_slab(1.15), 456, 292, 4) + place(tofu_slab(1.15), 610, 272, -4) + place(tofu_slab(1.15), 546, 356, 2)
            + "".join(ring(x, y) for x, y in [(520, 250), (548, 262), (506, 272), (700, 318), (388, 312), (640, 336), (590, 214), (468, 340)])
            + chili(568, 240, 20) + chili(400, 336, -20) + chili(662, 304, 40) + chili(490, 388, 0))
    ribs = "".join(f'<path d="M{cx+dx} {cy+ry+34-abs(dx)*.12:.0f} L{cx+dx*.9:.0f} {cy+252-abs(dx)*.1:.0f}" stroke="#5E5656" stroke-width="5"/>' for dx in range(-240, 241, 48))
    steam = "".join(f'<path d="M{x} 132 q-22 -22 0 -43 q22 -22 0 -43" fill="none" stroke="#FFFFFF" stroke-width="12"/>' for x in (430, 540, 650))
    return hero(
        mat("checkg", y=340, h=270), shadow(cx, 588, 300, 26),
        '<path d="M212 288 Q120 280 118 326 Q130 366 232 352 Z M868 288 Q960 280 962 326 Q950 366 848 352 Z" fill="#3A3434"/>',
        f'<path d="M{cx-rx-14} {cy} Q{cx-rx+20} {cy+250} {cx-190} {cy+276} L{cx+190} {cy+276} Q{cx+rx-20} {cy+250} {cx+rx+14} {cy} Z" fill="#3A3434"/>', ribs,
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx+18}" ry="{ry+16}" fill="#4A4343"/>',
        opening("p", cx, cy, rx-12, ry-8, stew),
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx-12}" ry="{ry-8}" fill="none"/>', steam)


def bomdong():
    cx, cy, rx, ry = 540, 290, 340, 146
    rnd = random.Random(4)
    leaves = ""
    for k in range(17):
        a = 2 * math.pi * k / 17
        x, y = cx + 238 * math.cos(a), cy + 84 * math.sin(a)
        leaves += place(green(1.1, ["#7DB34F", "#9CC75F", "#D6DB72"][k % 3]), f"{x:.0f}", f"{y:.0f}", rnd.randint(-50, 50))
    grains = "".join(f'<ellipse cx="{cx+rnd.randint(-170,170)}" cy="{cy+rnd.randint(-50,62)}" rx="9" ry="5" transform="rotate(0)" fill="#FFFFFF" stroke="#D9CFC2" stroke-width="3"/>' for _ in range(60))
    ses = "".join(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="4" fill="#FFE9B0" stroke="#B98A3E" stroke-width="2"/>'
                  for x, y in [(330, 270), (366, 332), (420, 372), (700, 370), (740, 300), (700, 220), (640, 392), (420, 214), (566, 330), (480, 250), (610, 236), (520, 336)])
    egg = ('<path d="M-150 6 Q-160 -46 -96 -56 Q-50 -92 16 -70 Q90 -86 126 -40 Q176 -8 128 34 Q92 76 24 62 Q-50 84 -96 52 Q-146 50 -150 6 Z" fill="#FFFFFF"/>'
           '<path d="M-126 30 Q-90 58 -40 56 M60 58 Q104 48 124 22" fill="none" stroke="#E3B778" stroke-width="7"/>'
           '<ellipse cx="-6" cy="-6" rx="62" ry="46" fill="#FFB01F"/><ellipse cx="-26" cy="-22" rx="18" ry="10" fill="#FFE7A6" stroke="none"/>')
    sauce = '<path d="M-62 10 Q-66 -26 -20 -32 Q14 -50 44 -24 Q74 -12 58 16 Q30 36 -14 30 Q-50 34 -62 10 Z" fill="#C92A1E"/><path d="M-26 -10 Q0 -26 26 -8" fill="none" stroke="#F08A74" stroke-width="7"/>'
    food = (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#FFFDF6" stroke="none"/>' + leaves
            + f'<ellipse cx="{cx}" cy="{cy+4}" rx="196" ry="76" fill="#FFFFFF"/>' + grains)
    return hero(
        mat("checkg", y=340, h=270), shadow(cx, 584, 270, 26),
        f'<path d="M{cx-rx} {cy} Q{cx-rx-6} {cy+210} {cx-150} {cy+256} L{cx+150} {cy+256} Q{cx+rx+6} {cy+210} {cx+rx} {cy} Z" fill="#F6EFE3"/>',
        f'<path d="M{cx-140} {cy+254} L{cx-128} {cy+284} L{cx+128} {cy+284} L{cx+140} {cy+254} Z" fill="#E6DCCB"/>',
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#FFFDF8"/>',
        opening("b", cx, cy, rx-24, ry-14, food),
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx-24}" ry="{ry-14}" fill="none"/>',
        place(egg, cx-20, cy-12), place(sauce, cx+140, cy+44), ses)


HEROES = {"eton": eton, "mochi": mochi, "jjageuli": jjageuli, "bomdong": bomdong}

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "illust"
    for name, fn in HEROES.items():
        (out / f"{name}_hero.svg").write_text(fn(), encoding="utf-8")
