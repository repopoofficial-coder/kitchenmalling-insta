"""키친몰링 오리지널 마스코트 SVG 생성기.

mascot(name, expr) -> SVG 문자열 (viewBox 0 0 400 400)
name: "pot"(냄냄이) | "board"(도마리) | "pan"(팬팬이)
expr: "happy" | "cry" | "shock" | "cool"
"""

INK = "#3B3332"
BLUSH = "#F2B8A8"
TEAR = "#8EC5E8"


def _face(cx, cy, s, expr, ink=INK):
    """얼굴 파츠. (cx, cy)=얼굴 중심, s=스케일."""
    ex = 34 * s  # 눈 간격(반)
    ey = cy - 6 * s
    parts = []
    # 볼터치
    for sx in (-1, 1):
        parts.append(f'<ellipse cx="{cx + sx*(ex+18*s)}" cy="{cy+18*s}" rx="{13*s}" ry="{8*s}" fill="{BLUSH}" opacity="0.9"/>')
    sw = 7 * s
    if expr == "happy":
        for sx in (-1, 1):
            x = cx + sx * ex
            parts.append(f'<path d="M{x-12*s},{ey+4*s} Q{x},{ey-14*s} {x+12*s},{ey+4*s}" stroke="{ink}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>')
        parts.append(f'<path d="M{cx-20*s},{cy+14*s} Q{cx},{cy+44*s} {cx+20*s},{cy+14*s} Z" fill="{ink}"/>')
        parts.append(f'<path d="M{cx-10*s},{cy+30*s} Q{cx},{cy+40*s} {cx+10*s},{cy+30*s}" fill="#E8836F"/>')
    elif expr == "cry":
        for sx in (-1, 1):
            x = cx + sx * ex
            parts.append(f'<path d="M{x-13*s},{ey-4*s} L{x+sx*0},{ey+6*s} L{x+13*s},{ey-4*s}" stroke="{ink}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
            parts.append(f'<path d="M{x-7*s},{ey+12*s} L{x-7*s},{ey+70*s} Q{x},{ey+80*s} {x+7*s},{ey+70*s} L{x+7*s},{ey+12*s} Z" fill="{TEAR}" opacity="0.95"/>')
        parts.append(f'<path d="M{cx-18*s},{cy+32*s} Q{cx-9*s},{cy+20*s} {cx},{cy+30*s} Q{cx+9*s},{cy+20*s} {cx+18*s},{cy+32*s}" stroke="{ink}" stroke-width="{sw*0.9}" fill="none" stroke-linecap="round"/>')
    elif expr == "shock":
        for sx in (-1, 1):
            x = cx + sx * ex
            parts.append(f'<circle cx="{x}" cy="{ey}" r="{14*s}" fill="#fff" stroke="{ink}" stroke-width="{sw*0.8}"/>')
            parts.append(f'<circle cx="{x}" cy="{ey+2*s}" r="{6*s}" fill="{INK}"/>')
        parts.append(f'<ellipse cx="{cx}" cy="{cy+28*s}" rx="{10*s}" ry="{13*s}" fill="{ink}"/>')
        # 땀방울
        dx, dy = cx + ex + 40 * s, ey - 30 * s
        parts.append(f'<path d="M{dx},{dy} Q{dx+16*s},{dy+26*s} {dx},{dy+32*s} Q{dx-16*s},{dy+26*s} {dx},{dy} Z" fill="{TEAR}" stroke="{ink}" stroke-width="{3*s}"/>')
    elif expr == "cool":
        parts.append(f'<path d="M{cx-ex-26*s},{ey-12*s} H{cx+ex+26*s} L{cx+ex+20*s},{ey+12*s} Q{cx+ex},{ey+22*s} {cx+8*s},{ey+6*s} H{cx-8*s} Q{cx-ex},{ey+22*s} {cx-ex-20*s},{ey+12*s} Z" fill="{ink}"/>')
        parts.append(f'<path d="M{cx-ex-12*s},{ey-6*s} L{cx-ex},{ey-6*s}" stroke="#fff" stroke-width="{4*s}" stroke-linecap="round"/>')
        parts.append(f'<path d="M{cx-14*s},{cy+24*s} Q{cx+4*s},{cy+36*s} {cx+20*s},{cy+18*s}" stroke="{ink}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>')
    return "".join(parts)


def _arms(expr, lx, rx, y, ink=INK, fill="#fff"):
    """팔. happy/cool=만세·엄지, cry=눈가, shock=양손 볼."""
    if expr in ("happy", "cool"):
        l = f'M{lx},{y} Q{lx-40},{y-20} {lx-50},{y-70}'
        r = f'M{rx},{y} Q{rx+40},{y-20} {rx+50},{y-70}'
        hands = [(lx - 50, y - 78), (rx + 50, y - 78)]
    elif expr == "cry":
        l = f'M{lx},{y} Q{lx-30},{y+30} {lx-20},{y+60}'
        r = f'M{rx},{y} Q{rx+30},{y+30} {rx+20},{y+60}'
        hands = [(lx - 20, y + 66), (rx + 20, y + 66)]
    else:  # shock
        l = f'M{lx},{y} Q{lx-36},{y-10} {lx-36},{y-50}'
        r = f'M{rx},{y} Q{rx+36},{y-10} {rx+36},{y-50}'
        hands = [(lx - 36, y - 56), (rx + 36, y - 56)]
    out = [f'<path d="{d}" stroke="{ink}" stroke-width="9" fill="none" stroke-linecap="round"/>' for d in (l, r)]
    out += [f'<circle cx="{x}" cy="{yy}" r="14" fill="{fill}" stroke="{ink}" stroke-width="7"/>' for x, yy in hands]
    return "".join(out)


def _legs(cx, y, ink=INK):
    return (f'<path d="M{cx-35},{y} v26 h-14" stroke="{ink}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{cx+35},{y} v26 h14" stroke="{ink}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def pot(expr):
    """냄냄이: 스텐 냄비 (로고의 냄비 모티프)."""
    b = []
    b.append(_legs(200, 318))
    b.append(_arms(expr, 92, 308, 220))
    # 손잡이
    b.append(f'<rect x="62" y="170" width="40" height="22" rx="11" fill="{INK}"/>')
    b.append(f'<rect x="298" y="170" width="40" height="22" rx="11" fill="{INK}"/>')
    # 몸통
    b.append(f'<path d="M92,150 H308 V280 Q308,322 266,322 H134 Q92,322 92,280 Z" fill="#E4E1DC" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>')
    b.append('<path d="M112,170 V280 Q112,300 130,304" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.9"/>')
    # 뚜껑
    b.append(f'<path d="M78,150 Q200,92 322,150 Z" fill="#CFCAC2" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>')
    b.append(f'<rect x="178" y="96" width="44" height="22" rx="11" fill="{INK}"/>')
    b.append(_face(200, 232, 1.0, expr))
    return "".join(b)


def board(expr):
    """도마리: 원목 도마."""
    b = []
    b.append(_legs(200, 330))
    b.append(_arms(expr, 108, 292, 230))
    b.append(f'<path d="M170,40 h60 a14,14 0 0 1 14,14 v40 h-88 v-40 a14,14 0 0 1 14,-14 z" fill="#C89B6D" stroke="{INK}" stroke-width="9"/>')
    b.append(f'<circle cx="200" cy="66" r="11" fill="#F4F1EC" stroke="{INK}" stroke-width="6"/>')
    b.append(f'<rect x="108" y="92" width="184" height="240" rx="34" fill="#D4A776" stroke="{INK}" stroke-width="9"/>')
    for d in ("M132,130 Q170,120 196,138", "M210,300 Q240,290 268,304", "M240,130 Q262,124 272,140"):
        b.append(f'<path d="{d}" stroke="#A97B4E" stroke-width="5" fill="none" stroke-linecap="round"/>')
    b.append(_face(200, 220, 0.95, expr))
    return "".join(b)


def pan(expr):
    """팬팬이: 프라이팬."""
    b = []
    b.append(_legs(170, 316))
    b.append(f'<path d="M262,218 L372,140" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>')
    b.append(f'<path d="M330,170 L372,140" stroke="#C89B6D" stroke-width="20" stroke-linecap="round"/>')
    b.append(_arms(expr, 70, 270, 236))
    b.append(f'<circle cx="170" cy="216" r="112" fill="{INK}"/>')
    b.append(f'<circle cx="170" cy="216" r="92" fill="#5A504D"/>')
    b.append('<path d="M98,180 Q110,140 150,128" stroke="#7C716D" stroke-width="10" fill="none" stroke-linecap="round"/>')
    b.append(_face(170, 216, 0.9, expr, ink="#FFFFFF"))
    return "".join(b)


MASCOTS = {
    "pot": ("냄냄이", pot),
    "board": ("도마리", board),
    "pan": ("팬팬이", pan),
}


def mascot(name, expr="happy", size=400):
    _, fn = MASCOTS[name]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="{size}" height="{size}">'
            f'{fn(expr)}</svg>')
