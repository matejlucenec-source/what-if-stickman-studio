"""Flat 2D infographic icons for Get New Infos / Naučíme sa explainer videos (cairocffi).
Every icon is drawn centred at (x, y) with size s (pixels, roughly the icon height) and local time t (seconds),
so it can animate by itself (smoke rises, gears turn, water waves...).
    draw_icon(cr, kind, x, y, s, t, color=None, value=None)
ICONS lists every kind that exists."""
import math, random
import draw as D

PAL = {'navy': '#0f1b2d', 'ink': '#0b1320', 'white': '#f4f1ea', 'yellow': '#ffc83d', 'orange': '#ff8a3d', 'red': '#ef4b4b',
       'green': '#3ccf8e', 'teal': '#22b5c4', 'blue': '#3a86ff', 'sky': '#8ecae6', 'purple': '#9b6bff', 'pink': '#ff6fa8',
       'grey': '#8a94a6', 'dark': '#3a4458', 'brown': '#8b5a3c', 'sand': '#e9c46a', 'water': '#2f80ed', 'lava': '#ff5a1f'}
OUT = '#0b1320'


def C(c): return D.rgb(PAL.get(c, c))


def fill(cr, c, a=1.0):
    r, g, b = C(c); cr.set_source_rgba(r, g, b, a); cr.fill_preserve()


def line(cr, w=4, c=OUT, a=1.0):
    r, g, b = C(c); cr.set_source_rgba(r, g, b, a); cr.set_line_width(w); cr.set_line_join(1); cr.set_line_cap(1); cr.stroke()


def shape(cr, c, w=4, a=1.0):
    fill(cr, c, a); line(cr, w, OUT, a)


def rrect(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def circ(cr, x, y, r): cr.new_sub_path(); cr.arc(x, y, r, 0, 2 * math.pi)


def poly(cr, pts):
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path()


def puff(cr, x, y, r, c='grey', a=0.8):
    for dx, dy, k in ((-0.6, 0.1, 0.7), (0, -0.2, 1.0), (0.6, 0.1, 0.75), (0.2, 0.35, 0.7), (-0.3, 0.35, 0.65)):
        circ(cr, x + dx * r, y + dy * r, r * k)
    r_, g_, b_ = C(c); cr.set_source_rgba(r_, g_, b_, a); cr.fill()


# ------------------------------------------------------------------------------------------------ icons
def ship(cr, x, y, s, t, c=None, v=None):
    bob = math.sin(t * 1.6) * s * 0.02; y += bob
    w = s * 1.6
    poly(cr, [(x - w / 2, y - s * 0.05), (x + w / 2, y - s * 0.05), (x + w * 0.38, y + s * 0.25), (x - w * 0.42, y + s * 0.25)]); shape(cr, c or 'red')
    cr.rectangle(x - w / 2, y - s * 0.05, w, s * 0.07); fill(cr, 'white'); cr.new_path()
    for i in range(5):    # containers
        for j in range(2):
            cr.rectangle(x - w * 0.36 + i * w * 0.13, y - s * 0.2 - j * s * 0.15, w * 0.12, s * 0.14)
            shape(cr, ['blue', 'yellow', 'green', 'orange', 'teal'][(i + j) % 5], 3)
    cr.rectangle(x + w * 0.3, y - s * 0.45, w * 0.12, s * 0.4); shape(cr, 'white', 3)
    cr.rectangle(x + w * 0.33, y - s * 0.4, w * 0.06, s * 0.06); fill(cr, 'sky'); cr.new_path()


def boat(cr, x, y, s, t, c=None, v=None):
    y += math.sin(t * 2) * s * 0.03
    poly(cr, [(x - s * 0.5, y), (x + s * 0.5, y), (x + s * 0.35, y + s * 0.2), (x - s * 0.35, y + s * 0.2)]); shape(cr, c or 'brown')
    cr.move_to(x, y); cr.line_to(x, y - s * 0.7); line(cr, 5)
    poly(cr, [(x + 4, y - s * 0.68), (x + 4, y - s * 0.08), (x + s * 0.4, y - s * 0.1)]); shape(cr, 'white', 3)


def water(cr, x, y, s, t, c=None, v=None):
    """a block of water: width s*2, height s*(value or 0.5), wavy top"""
    w = s * 2; h = s * (v if v is not None else 0.5)
    cr.move_to(x - w / 2, y)
    for i in range(41):
        xx = x - w / 2 + w * i / 40; cr.line_to(xx, y - h + math.sin(i * 0.6 + t * 3) * s * 0.015)
    cr.line_to(x + w / 2, y); cr.close_path(); shape(cr, c or 'water', 3, 0.92)


def lock(cr, x, y, s, t, c=None, v=None):
    """canal lock chamber with gates; value = water level 0..1 inside"""
    w, h = s * 1.8, s * 1.0; lv = 0.25 + 0.65 * (v if v is not None else 0.5)
    cr.rectangle(x - w / 2, y - h, w, h); fill(cr, '#1b2a40'); cr.new_path()
    water(cr, x, y, w / 2, t, 'water', h * lv / (w / 2))
    for xx in (x - w / 2, x + w / 2):
        cr.rectangle(xx - s * 0.06, y - h * 1.08, s * 0.12, h * 1.08); shape(cr, 'grey')
    cr.rectangle(x - w / 2 - s * 0.3, y - h * 1.08, w + s * 0.6, s * 0.06); shape(cr, 'dark', 3)


def volcano(cr, x, y, s, t, c=None, v=None):
    erupt = v if v is not None else 1
    poly(cr, [(x - s, y), (x - s * 0.18, y - s * 0.8), (x + s * 0.18, y - s * 0.8), (x + s, y)]); shape(cr, c or 'brown')
    poly(cr, [(x - s * 0.18, y - s * 0.8), (x + s * 0.18, y - s * 0.8), (x + s * 0.1, y - s * 0.55), (x - s * 0.05, y - s * 0.62)]); fill(cr, 'lava'); cr.new_path()
    if erupt:
        rnd = random.Random(3)
        for i in range(14):
            ph = (t * 0.35 + i / 14) % 1
            puff(cr, x + (rnd.random() - 0.5) * s * 0.5 * ph * 2, y - s * 0.85 - ph * s * 1.1, s * (0.12 + 0.25 * ph), 'grey', 0.75 * (1 - ph * 0.6))
        for i in range(8):
            ph = (t * 0.9 + i / 8) % 1; ang = -math.pi / 2 + (i - 3.5) * 0.18
            circ(cr, x + math.cos(ang) * ph * s * 0.7, y - s * 0.8 + math.sin(ang) * ph * s * 0.7 + ph * ph * s * 0.6, s * 0.04)
            fill(cr, 'orange'); cr.new_path()


def city(cr, x, y, s, t, c=None, v=None):
    rnd = random.Random(7); xx = x - s * 1.1
    while xx < x + s * 1.1:
        w = s * (0.16 + rnd.random() * 0.14); h = s * (0.35 + rnd.random() * 0.7)
        cr.rectangle(xx, y - h, w, h); shape(cr, c or 'dark', 3)
        for wy in range(int(h / (s * 0.12))):
            for wx in range(2):
                if rnd.random() < 0.6:
                    cr.rectangle(xx + w * (0.2 + wx * 0.4), y - h + s * 0.05 + wy * s * 0.12, w * 0.22, s * 0.05); fill(cr, 'yellow', 0.8); cr.new_path()
        xx += w + s * 0.03


def house(cr, x, y, s, t, c=None, v=None):
    cr.rectangle(x - s * 0.4, y - s * 0.55, s * 0.8, s * 0.55); shape(cr, c or 'sand')
    poly(cr, [(x - s * 0.5, y - s * 0.5), (x, y - s * 0.95), (x + s * 0.5, y - s * 0.5)]); shape(cr, 'red')
    cr.rectangle(x - s * 0.1, y - s * 0.3, s * 0.2, s * 0.3); shape(cr, 'brown', 3)
    cr.rectangle(x + s * 0.17, y - s * 0.42, s * 0.15, s * 0.13); shape(cr, 'sky', 3)


def factory(cr, x, y, s, t, c=None, v=None):
    cr.rectangle(x - s * 0.7, y - s * 0.45, s * 1.4, s * 0.45); shape(cr, c or 'grey')
    for i in range(3):
        poly(cr, [(x - s * 0.7 + i * s * 0.47, y - s * 0.45), (x - s * 0.7 + i * s * 0.47, y - s * 0.7), (x - s * 0.23 + i * s * 0.47, y - s * 0.45)]); shape(cr, 'dark', 3)
    cr.rectangle(x + s * 0.45, y - s * 1.0, s * 0.14, s * 0.55); shape(cr, 'red', 3)
    for i in range(4):
        ph = (t * 0.4 + i / 4) % 1; puff(cr, x + s * 0.52 + ph * s * 0.3, y - s * 1.05 - ph * s * 0.6, s * (0.08 + 0.12 * ph), 'grey', 0.7 * (1 - ph))


def car(cr, x, y, s, t, c=None, v=None):
    rrect(cr, x - s * 0.6, y - s * 0.38, s * 1.2, s * 0.25, s * 0.08); shape(cr, c or 'blue')
    poly(cr, [(x - s * 0.35, y - s * 0.38), (x - s * 0.2, y - s * 0.6), (x + s * 0.25, y - s * 0.6), (x + s * 0.4, y - s * 0.38)]); shape(cr, c or 'blue')
    poly(cr, [(x - s * 0.25, y - s * 0.4), (x - s * 0.15, y - s * 0.55), (x + s * 0.22, y - s * 0.55), (x + s * 0.32, y - s * 0.4)]); fill(cr, 'sky'); cr.new_path()
    for wx in (-0.35, 0.35):
        circ(cr, x + wx * s, y - s * 0.12, s * 0.12); shape(cr, OUT); circ(cr, x + wx * s, y - s * 0.12, s * 0.05); fill(cr, 'grey'); cr.new_path()


def plane(cr, x, y, s, t, c=None, v=None):
    rrect(cr, x - s * 0.8, y - s * 0.1, s * 1.6, s * 0.2, s * 0.1); shape(cr, c or 'white')
    poly(cr, [(x - s * 0.1, y), (x + s * 0.2, y), (x - s * 0.3, y + s * 0.5), (x - s * 0.45, y + s * 0.5)]); shape(cr, 'grey', 3)
    poly(cr, [(x - s * 0.65, y - s * 0.08), (x - s * 0.8, y - s * 0.4), (x - s * 0.7, y - s * 0.4), (x - s * 0.5, y - s * 0.08)]); shape(cr, 'red', 3)
    for i in range(5): circ(cr, x - s * 0.2 + i * s * 0.15, y - s * 0.02, s * 0.03); fill(cr, 'blue'); cr.new_path()


def train(cr, x, y, s, t, c=None, v=None):
    for i in range(3):
        rrect(cr, x - s * 1.0 + i * s * 0.68, y - s * 0.45, s * 0.62, s * 0.38, s * 0.05); shape(cr, c or ['red', 'yellow', 'yellow'][i])
        for wx in (0.15, 0.47): circ(cr, x - s * 1.0 + i * s * 0.68 + wx * s, y - s * 0.05, s * 0.07); shape(cr, OUT, 2)
    cr.move_to(x - s * 1.1, y + s * 0.03); cr.line_to(x + s * 1.1, y + s * 0.03); line(cr, 5, 'grey')


def money(cr, x, y, s, t, c=None, v=None):
    n = int(v) if v else 5
    for i in range(n):
        rrect(cr, x - s * 0.55, y - s * 0.12 - i * s * 0.09, s * 1.1, s * 0.32, s * 0.04); shape(cr, c or 'green', 3)
        circ(cr, x, y + s * 0.04 - i * s * 0.09, s * 0.08); line(cr, 3, '#1d6b45')


def coin(cr, x, y, s, t, c=None, v=None):
    sx = abs(math.cos(t * 2.5)) * 0.8 + 0.2
    cr.save(); cr.translate(x, y); cr.scale(sx, 1); circ(cr, 0, 0, s * 0.4); shape(cr, c or 'yellow', 5)
    circ(cr, 0, 0, s * 0.28); line(cr, 3, 'orange'); cr.restore()


def bank(cr, x, y, s, t, c=None, v=None):
    poly(cr, [(x - s * 0.6, y - s * 0.65), (x, y - s * 0.95), (x + s * 0.6, y - s * 0.65)]); shape(cr, c or 'white')
    for i in range(4): cr.rectangle(x - s * 0.48 + i * s * 0.3, y - s * 0.62, s * 0.12, s * 0.5); shape(cr, 'white', 3)
    cr.rectangle(x - s * 0.65, y - s * 0.12, s * 1.3, s * 0.12); shape(cr, 'grey', 3)


def globe(cr, x, y, s, t, c=None, v=None):
    circ(cr, x, y, s * 0.5); shape(cr, c or 'water')
    cr.save(); circ(cr, x, y, s * 0.5); cr.clip(); off = (t * 25) % (s * 1.2)
    for bx, by, r in ((-0.3, -0.15, 0.22), (0.25, 0.1, 0.18), (-0.05, 0.3, 0.14), (0.45, -0.25, 0.12)):
        for k in (-1, 0):
            circ(cr, x + bx * s + off + k * s * 1.2, y + by * s, r * s); fill(cr, 'green'); cr.new_path()
    cr.restore(); circ(cr, x, y, s * 0.5); line(cr, 5)


def pin(cr, x, y, s, t, c=None, v=None):
    y -= abs(math.sin(t * 3)) * s * 0.06
    cr.move_to(x, y); cr.curve_to(x - s * 0.5, y - s * 0.5, x - s * 0.3, y - s * 0.95, x, y - s * 0.95)
    cr.curve_to(x + s * 0.3, y - s * 0.95, x + s * 0.5, y - s * 0.5, x, y); shape(cr, c or 'red')
    circ(cr, x, y - s * 0.65, s * 0.13); fill(cr, 'white'); cr.new_path()


def sun(cr, x, y, s, t, c=None, v=None):
    for i in range(12):
        a = i * math.pi / 6 + t * 0.3
        cr.move_to(x + math.cos(a) * s * 0.42, y + math.sin(a) * s * 0.42); cr.line_to(x + math.cos(a) * s * 0.58, y + math.sin(a) * s * 0.58); line(cr, 6, 'yellow')
    circ(cr, x, y, s * 0.33); shape(cr, c or 'yellow')


def cloud(cr, x, y, s, t, c=None, v=None):
    x += math.sin(t * 0.5) * s * 0.05; puff(cr, x, y, s * 0.35, c or 'white', 0.95)


def rain(cr, x, y, s, t, c=None, v=None):
    cloud(cr, x, y - s * 0.3, s, t, c or 'grey')
    for i in range(9):
        ph = (t * 1.5 + i * 0.37) % 1; xx = x - s * 0.4 + (i % 5) * s * 0.2
        cr.move_to(xx, y - s * 0.1 + ph * s * 0.6); cr.line_to(xx - s * 0.03, y + ph * s * 0.6); line(cr, 4, 'sky', 1 - ph)


def fire(cr, x, y, s, t, c=None, v=None):
    for k, col in ((1.0, 'red'), (0.7, 'orange'), (0.42, 'yellow')):
        h = s * k * (0.9 + 0.1 * math.sin(t * 9 + k * 5)); w = s * 0.32 * k
        cr.move_to(x - w, y); cr.curve_to(x - w * 1.1, y - h * 0.5, x - w * 0.2, y - h * 0.6, x, y - h)
        cr.curve_to(x + w * 0.3, y - h * 0.55, x + w * 1.1, y - h * 0.5, x + w, y); cr.close_path(); fill(cr, col); cr.new_path()


def smoke(cr, x, y, s, t, c=None, v=None):
    for i in range(6):
        ph = (t * 0.3 + i / 6) % 1
        puff(cr, x + math.sin(ph * 6 + i) * s * 0.15, y - ph * s * 1.2, s * (0.1 + 0.25 * ph), c or 'grey', 0.6 * (1 - ph))


def thermometer(cr, x, y, s, t, c=None, v=None):
    lv = v if v is not None else 0.6
    rrect(cr, x - s * 0.1, y - s * 0.9, s * 0.2, s * 0.8, s * 0.1); shape(cr, 'white')
    circ(cr, x, y - s * 0.08, s * 0.17); shape(cr, c or 'red')
    cr.rectangle(x - s * 0.05, y - s * 0.15 - lv * s * 0.68, s * 0.1, lv * s * 0.68); fill(cr, c or 'red'); cr.new_path()


def clock(cr, x, y, s, t, c=None, v=None):
    circ(cr, x, y, s * 0.45); shape(cr, c or 'white', 6)
    for a, l, w in ((t * 2.5, 0.36, 5), (t * 0.2, 0.24, 8)):
        cr.move_to(x, y); cr.line_to(x + math.sin(a) * s * l, y - math.cos(a) * s * l); line(cr, w)


def calendar(cr, x, y, s, t, c=None, v=None):
    rrect(cr, x - s * 0.4, y - s * 0.4, s * 0.8, s * 0.8, s * 0.06); shape(cr, 'white')
    cr.rectangle(x - s * 0.4, y - s * 0.4, s * 0.8, s * 0.2); shape(cr, c or 'red', 3)
    for i in range(3):
        for j in range(3): cr.rectangle(x - s * 0.3 + i * s * 0.22, y - s * 0.12 + j * s * 0.15, s * 0.14, s * 0.09); fill(cr, 'grey', 0.6); cr.new_path()


def gear(cr, x, y, s, t, c=None, v=None):
    cr.save(); cr.translate(x, y); cr.rotate(t * (v or 1.0))
    n = 10; r1, r2 = s * 0.4, s * 0.5; cr.new_path()
    for i in range(n * 2):
        a0 = i * math.pi / n; r = r2 if i % 2 == 0 else r1
        cr.line_to(math.cos(a0) * r, math.sin(a0) * r); cr.line_to(math.cos(a0 + math.pi / n) * r, math.sin(a0 + math.pi / n) * r)
    cr.close_path(); shape(cr, c or 'grey'); circ(cr, 0, 0, s * 0.14); shape(cr, 'dark'); cr.restore()


def battery(cr, x, y, s, t, c=None, v=None):
    lv = v if v is not None else 0.7
    rrect(cr, x - s * 0.5, y - s * 0.25, s * 0.95, s * 0.5, s * 0.06); shape(cr, 'white')
    cr.rectangle(x + s * 0.45, y - s * 0.1, s * 0.08, s * 0.2); shape(cr, 'white', 3)
    cr.rectangle(x - s * 0.44, y - s * 0.19, s * 0.83 * lv, s * 0.38); fill(cr, c or ('green' if lv > 0.3 else 'red')); cr.new_path()


def bulb(cr, x, y, s, t, c=None, v=None):
    glow = 0.25 + 0.15 * math.sin(t * 4)
    circ(cr, x, y - s * 0.2, s * 0.6); fill(cr, 'yellow', glow * 0.5); cr.new_path()
    circ(cr, x, y - s * 0.2, s * 0.33); shape(cr, c or 'yellow')
    cr.rectangle(x - s * 0.14, y + s * 0.1, s * 0.28, s * 0.2); shape(cr, 'grey', 3)


def phone(cr, x, y, s, t, c=None, v=None):
    rrect(cr, x - s * 0.25, y - s * 0.45, s * 0.5, s * 0.9, s * 0.07); shape(cr, c or 'dark')
    rrect(cr, x - s * 0.21, y - s * 0.38, s * 0.42, s * 0.72, s * 0.03); fill(cr, 'teal'); cr.new_path()


def warning(cr, x, y, s, t, c=None, v=None):
    k = 1 + 0.06 * math.sin(t * 6)
    poly(cr, [(x, y - s * 0.5 * k), (x + s * 0.5 * k, y + s * 0.4 * k), (x - s * 0.5 * k, y + s * 0.4 * k)]); shape(cr, c or 'yellow', 6)
    cr.move_to(x, y - s * 0.15); cr.line_to(x, y + s * 0.12); line(cr, s * 0.08); circ(cr, x, y + s * 0.27, s * 0.045); fill(cr, OUT); cr.new_path()


def check(cr, x, y, s, t, c=None, v=None):
    circ(cr, x, y, s * 0.45); shape(cr, c or 'green')
    cr.move_to(x - s * 0.2, y); cr.line_to(x - s * 0.05, y + s * 0.15); cr.line_to(x + s * 0.22, y - s * 0.15); line(cr, s * 0.08, 'white')


def cross(cr, x, y, s, t, c=None, v=None):
    circ(cr, x, y, s * 0.45); shape(cr, c or 'red')
    for a in (1, -1):
        cr.move_to(x - s * 0.17, y - s * 0.17 * a); cr.line_to(x + s * 0.17, y + s * 0.17 * a); line(cr, s * 0.08, 'white')


def question(cr, x, y, s, t, c=None, v=None):
    circ(cr, x, y, s * 0.45); shape(cr, c or 'purple')
    cr.select_font_face('Montserrat', 0, 1); cr.set_font_size(s * 0.6); e = cr.text_extents('?')
    cr.move_to(x - e[2] / 2 - e[0], y + e[3] / 2); cr.set_source_rgb(1, 1, 1); cr.show_text('?')


def explosion(cr, x, y, s, t, c=None, v=None):
    k = 0.85 + 0.15 * math.sin(t * 8)
    for r_, col in ((0.6, 'red'), (0.42, 'orange'), (0.25, 'yellow')):
        pts = []
        for i in range(16):
            a = i * math.pi / 8 + 0.2; rr = s * r_ * k * (1 if i % 2 == 0 else 0.6)
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        poly(cr, pts); fill(cr, col); cr.new_path()


def wave(cr, x, y, s, t, c=None, v=None):
    """big tsunami wave curling to the right"""
    cr.move_to(x - s, y); cr.curve_to(x - s * 0.6, y - s * 0.2, x - s * 0.2, y - s * 1.2, x + s * 0.35, y - s * 1.05)
    cr.curve_to(x + s * 0.7, y - s * 0.95, x + s * 0.6, y - s * 0.6, x + s * 0.35, y - s * 0.62)
    cr.curve_to(x + s * 0.2, y - s * 0.5, x + s * 0.3, y - s * 0.2, x + s, y); cr.close_path(); shape(cr, c or 'water')


def mountain(cr, x, y, s, t, c=None, v=None):
    poly(cr, [(x - s, y), (x - s * 0.2, y - s), (x + s * 0.3, y - s * 0.5), (x + s * 0.5, y - s * 0.7), (x + s, y)]); shape(cr, c or 'grey')
    poly(cr, [(x - s * 0.34, y - s * 0.82), (x - s * 0.2, y - s), (x - s * 0.04, y - s * 0.82), (x - s * 0.13, y - s * 0.78)]); fill(cr, 'white'); cr.new_path()


def tree(cr, x, y, s, t, c=None, v=None):
    cr.rectangle(x - s * 0.06, y - s * 0.4, s * 0.12, s * 0.4); shape(cr, 'brown', 3)
    circ(cr, x + math.sin(t) * s * 0.02, y - s * 0.65, s * 0.32); shape(cr, c or 'green')


def chimney(cr, x, y, s, t, c=None, v=None):
    cr.rectangle(x - s * 0.15, y - s, s * 0.3, s); shape(cr, c or 'red')
    for i in range(6):
        cr.move_to(x - s * 0.15, y - s + i * s * 0.17); cr.line_to(x + s * 0.15, y - s + i * s * 0.17); line(cr, 2, OUT, 0.5)
    smoke(cr, x, y - s * 1.05, s * 0.7, t)


def stove(cr, x, y, s, t, c=None, v=None):
    rrect(cr, x - s * 0.35, y - s * 0.7, s * 0.7, s * 0.7, s * 0.05); shape(cr, c or 'dark')
    rrect(cr, x - s * 0.2, y - s * 0.4, s * 0.4, s * 0.25, s * 0.03); fill(cr, 'ink'); cr.new_path()
    fire(cr, x, y - s * 0.16, s * 0.22, t)
    for i in range(5): circ(cr, x - s * 0.24 + i * s * 0.12, y - s * 0.77, s * 0.06); shape(cr, 'grey', 2)


def stomach(cr, x, y, s, t, c=None, v=None):
    cr.move_to(x - s * 0.1, y - s * 0.6); cr.curve_to(x - s * 0.15, y - s * 0.3, x - s * 0.5, y - s * 0.2, x - s * 0.4, y + s * 0.15)
    cr.curve_to(x - s * 0.3, y + s * 0.45, x + s * 0.35, y + s * 0.4, x + s * 0.4, y + s * 0.05)
    cr.curve_to(x + s * 0.45, y - s * 0.25, x + s * 0.1, y - s * 0.25, x + s * 0.08, y - s * 0.6); cr.close_path(); shape(cr, c or 'pink')


def heart(cr, x, y, s, t, c=None, v=None):
    k = 1 + 0.08 * max(0, math.sin(t * 7))
    cr.save(); cr.translate(x, y); cr.scale(k, k)
    cr.move_to(0, s * 0.35); cr.curve_to(-s * 0.6, -s * 0.05, -s * 0.3, -s * 0.55, 0, -s * 0.2)
    cr.curve_to(s * 0.3, -s * 0.55, s * 0.6, -s * 0.05, 0, s * 0.35); shape(cr, c or 'red'); cr.restore()


def brain(cr, x, y, s, t, c=None, v=None):
    for dx, dy, r in ((-0.2, -0.05, 0.25), (0.15, -0.12, 0.26), (0.25, 0.12, 0.2), (-0.15, 0.15, 0.22), (0.0, -0.25, 0.2)):
        circ(cr, x + dx * s, y + dy * s, r * s)
    fill(cr, c or 'pink'); line(cr, 3, '#c24d7d')


def bacteria(cr, x, y, s, t, c=None, v=None):
    rnd = random.Random(int(s))
    for i in range(int(v or 6)):
        bx = x + (rnd.random() - 0.5) * s * 1.2 + math.sin(t * 2 + i) * s * 0.05; by = y + (rnd.random() - 0.5) * s * 0.8
        cr.save(); cr.translate(bx, by); cr.rotate(rnd.random() * 3 + t * 0.3)
        rrect(cr, -s * 0.15, -s * 0.06, s * 0.3, s * 0.12, s * 0.06); shape(cr, c or 'green', 3)
        for k in (-1, 1): cr.move_to(k * s * 0.15, 0); cr.line_to(k * s * 0.22, math.sin(t * 6 + i) * s * 0.04); line(cr, 2, OUT)
        cr.restore()


def virus(cr, x, y, s, t, c=None, v=None):
    cr.save(); cr.translate(x, y); cr.rotate(t * 0.4)
    for i in range(10):
        a = i * math.pi / 5; cr.move_to(math.cos(a) * s * 0.3, math.sin(a) * s * 0.3); cr.line_to(math.cos(a) * s * 0.45, math.sin(a) * s * 0.45); line(cr, 5)
        circ(cr, math.cos(a) * s * 0.47, math.sin(a) * s * 0.47, s * 0.05); shape(cr, 'red', 2)
    circ(cr, 0, 0, s * 0.32); shape(cr, c or 'purple'); cr.restore()


def food(cr, x, y, s, t, c=None, v=None):
    """plate with food (v: 'pasta' | 'rice' | 'meat')"""
    cr.save(); cr.translate(x, y); cr.scale(1, 0.45); circ(cr, 0, 0, s * 0.55); shape(cr, 'white'); circ(cr, 0, 0, s * 0.38); line(cr, 2, 'grey'); cr.restore()
    rnd = random.Random(5)
    col = {'pasta': 'sand', 'rice': 'white', 'meat': 'brown'}.get(v, 'sand')
    for i in range(14):
        cr.move_to(x - s * 0.3 + rnd.random() * s * 0.6, y - s * 0.12 + rnd.random() * s * 0.12)
        cr.rel_curve_to(s * 0.1, -s * 0.08, s * 0.15, s * 0.05, s * 0.25, -s * 0.02); line(cr, 6, col)


def pipe(cr, x, y, s, t, c=None, v=None):
    """horizontal pipe of length 2s with flowing dots"""
    cr.rectangle(x - s, y - s * 0.1, s * 2, s * 0.2); shape(cr, c or 'grey')
    for i in range(8):
        ph = (t * 0.6 + i / 8) % 1; circ(cr, x - s + ph * 2 * s, y, s * 0.05); fill(cr, 'sky'); cr.new_path()


def anchor(cr, x, y, s, t, c=None, v=None):
    circ(cr, x, y - s * 0.4, s * 0.1); line(cr, 6, c or 'grey')
    cr.move_to(x, y - s * 0.3); cr.line_to(x, y + s * 0.35); line(cr, 8, c or 'grey')
    cr.move_to(x - s * 0.2, y - s * 0.15); cr.line_to(x + s * 0.2, y - s * 0.15); line(cr, 8, c or 'grey')
    cr.arc_negative(x, y, s * 0.35, math.pi * 0.95, math.pi * 0.05); line(cr, 8, c or 'grey')


def rocket(cr, x, y, s, t, c=None, v=None):
    y -= math.sin(t * 2) * s * 0.03
    fire(cr, x, y + s * 0.65, s * 0.35 * (0.9 + 0.1 * math.sin(t * 20)), t)
    cr.move_to(x, y - s * 0.6); cr.curve_to(x + s * 0.2, y - s * 0.4, x + s * 0.2, y + s * 0.2, x + s * 0.15, y + s * 0.4)
    cr.line_to(x - s * 0.15, y + s * 0.4); cr.curve_to(x - s * 0.2, y + s * 0.2, x - s * 0.2, y - s * 0.4, x, y - s * 0.6); shape(cr, c or 'white')
    circ(cr, x, y - s * 0.15, s * 0.08); shape(cr, 'sky', 3)


def moon(cr, x, y, s, t, c=None, v=None):
    circ(cr, x, y, s * 0.45); shape(cr, c or '#d9d4c7')
    for dx, dy, r in ((-0.15, -0.1, 0.08), (0.12, 0.12, 0.1), (0.15, -0.2, 0.05)): circ(cr, x + dx * s, y + dy * s, r * s); fill(cr, 'grey', 0.5); cr.new_path()


def dam(cr, x, y, s, t, c=None, v=None):
    poly(cr, [(x - s * 0.15, y - s), (x + s * 0.15, y - s), (x + s * 0.4, y), (x - s * 0.25, y)]); shape(cr, c or 'grey')
    water(cr, x - s * 0.95, y, s * 0.4, t, 'water', 2.2)


def shield(cr, x, y, s, t, c=None, v=None):
    cr.move_to(x, y - s * 0.5); cr.line_to(x + s * 0.4, y - s * 0.35); cr.curve_to(x + s * 0.4, y + s * 0.1, x + s * 0.2, y + s * 0.35, x, y + s * 0.5)
    cr.curve_to(x - s * 0.2, y + s * 0.35, x - s * 0.4, y + s * 0.1, x - s * 0.4, y - s * 0.35); cr.close_path(); shape(cr, c or 'blue')


def magnifier(cr, x, y, s, t, c=None, v=None):
    x += math.sin(t * 1.2) * s * 0.05
    circ(cr, x - s * 0.1, y - s * 0.1, s * 0.3); fill(cr, 'sky', 0.3); line(cr, s * 0.07, c or 'white')
    cr.move_to(x + s * 0.12, y + s * 0.12); cr.line_to(x + s * 0.4, y + s * 0.4); line(cr, s * 0.1, c or 'white')


def person(cr, x, y, s, t, c=None, v=None):
    D.person(cr, v or 'man', x, y, t, face=1, pose='stand', scale=s / 220)


def people(cr, x, y, s, t, c=None, v=None):
    kinds = ['man', 'woman', 'boy', 'old_man', 'girl', 'young_man', 'old_woman']
    n = int(v or 5)
    for i in range(n):
        D.person(cr, kinds[i % len(kinds)], x - s * 0.8 + i * s * 1.6 / max(1, n - 1), y, t, face=1 if i % 2 else -1, scale=s / 250, phase=i)



# 2026-12-20: darts + hibernation explainers
BOARD = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]


def dartboard(cr, x, y, s, t, c=None, v=None):
    """standard 'clock' board centred at (x, y); v = number (or list) to highlight"""
    R = s * 0.5; hl = v if isinstance(v, list) else ([v] if v else [])
    circ(cr, x, y, R * 1.18); shape(cr, 'ink', 4)
    for i, n in enumerate(BOARD):
        a0 = -math.pi / 2 + (i - .5) * math.pi / 10; a1 = a0 + math.pi / 10
        for r0, r1, col in ((0, 1, ('ink', 'sand')), (.58, .64, ('red', 'green')), (.94, 1, ('red', 'green'))):
            cr.move_to(x + r0 * R * math.cos(a0), y + r0 * R * math.sin(a0)); cr.arc(x, y, r1 * R, a0, a1)
            cr.arc_negative(x, y, r0 * R, a1, a0) if r0 else cr.line_to(x, y)
            cr.close_path(); fill(cr, col[i % 2]); cr.new_path()
        if n in hl:
            cr.move_to(x, y); cr.arc(x, y, R, a0, a1); cr.close_path()
            fill(cr, 'yellow', .45 + .35 * math.sin(t * 6)); cr.new_path()
        am = (a0 + a1) / 2; cr.select_font_face('Montserrat', 0, 1); cr.set_font_size(R * .14); e = cr.text_extents(str(n))
        cr.move_to(x + R * 1.09 * math.cos(am) - e[2] / 2 - e[0], y + R * 1.09 * math.sin(am) + e[3] / 2)
        r_, g_, b_ = C('yellow' if n in hl else 'white'); cr.set_source_rgb(r_, g_, b_); cr.show_text(str(n))
    circ(cr, x, y, R * .09); shape(cr, 'green', 3); circ(cr, x, y, R * .04); shape(cr, 'red', 2)


def dart(cr, x, y, s, t, c=None, v=None):
    cr.save(); cr.translate(x, y); cr.rotate(-0.15)
    cr.move_to(-s * .5, 0); cr.line_to(s * .35, 0); line(cr, s * .07, 'grey')
    cr.move_to(s * .35, 0); cr.line_to(s * .55, 0); line(cr, s * .025, 'white')
    poly(cr, [(-s * .5, 0), (-s * .62, -s * .16), (-s * .34, 0)]); shape(cr, c or 'red', 3)
    poly(cr, [(-s * .5, 0), (-s * .62, s * .16), (-s * .34, 0)]); shape(cr, c or 'red', 3)
    cr.restore()


def zz(cr, x, y, s, t):
    cr.select_font_face('Montserrat', 0, 1)
    for i in range(3):
        k = (t * .6 + i / 3) % 1; cr.set_font_size(s * (.12 + .08 * k)); cr.move_to(x + s * .2 * k, y - s * .5 * k)
        cr.set_source_rgba(1, 1, 1, 1 - k); cr.show_text('z')


def lemur(cr, x, y, s, t, c=None, v=None):
    """small grey-brown lemur with a fat tail; v='sleep' = curled up, eyes shut"""
    sleep = v == 'sleep'; br = math.sin(t * (1 if sleep else 3)) * s * .01
    cr.save(); cr.translate(x, y); cr.scale(s / 300, s / 300)
    cr.move_to(60, 40); cr.curve_to(220, 40, 200, -150, 110, -120); cr.curve_to(60, -110, 120, 0, 40, 10)
    cr.set_line_width(46 if v != 'thin' else 22); r_, g_, b_ = C(c or '#8a7a68'); cr.set_source_rgb(r_, g_, b_); cr.set_line_cap(1); cr.stroke_preserve()
    cr.set_line_width(50 if v != 'thin' else 26); cr.new_path()
    cr.save(); cr.scale(1, .8); circ(cr, 0, 20 / .8 + br, 85); shape(cr, c or '#8a7a68', 5); cr.restore()
    circ(cr, -60, -50, 58); shape(cr, c or '#8a7a68', 5)
    for ex in (-85, -40):
        circ(cr, ex, -55, 9 if sleep else 17); shape(cr, 'ink' if sleep else '#ffb347', 3)
        if not sleep: circ(cr, ex, -55, 8); fill(cr, 'ink'); cr.new_path()
    circ(cr, -100, -100, 16); shape(cr, c or '#8a7a68', 4); circ(cr, -25, -102, 16); shape(cr, c or '#8a7a68', 4)
    circ(cr, -64, -30, 6); fill(cr, 'ink'); cr.new_path()
    cr.restore()
    if sleep: zz(cr, x + s * .05, y - s * .25, s, t)


def bear(cr, x, y, s, t, c=None, v=None):
    sleep = v == 'sleep'; br = 1 + .02 * math.sin(t * (1 if sleep else 3))
    cr.save(); cr.translate(x, y); cr.scale(s / 300 * br, s / 300)
    cr.save(); cr.scale(1.5, 1); circ(cr, 30, 40, 95); shape(cr, c or 'brown', 5); cr.restore()
    circ(cr, -110, -20, 70); shape(cr, c or 'brown', 5)
    circ(cr, -150, -80, 24); shape(cr, c or 'brown', 4); circ(cr, -70, -82, 24); shape(cr, c or 'brown', 4)
    cr.save(); cr.scale(1, .75); circ(cr, -125, 10 / .75, 30); shape(cr, 'sand', 4); cr.restore()
    circ(cr, -128, 0, 9); fill(cr, 'ink'); cr.new_path()
    for ex in (-140, -90):
        if sleep: cr.move_to(ex - 12, -38); cr.curve_to(ex - 4, -30, ex + 4, -30, ex + 12, -38); line(cr, 5)
        else: circ(cr, ex, -38, 8); fill(cr, 'ink'); cr.new_path()
    cr.restore()
    if sleep: zz(cr, x - s * .2, y - s * .3, s, t)


ICONS = {f.__name__: f for f in (ship, boat, water, lock, volcano, city, house, factory, car, plane, train, money, coin, bank, globe, pin,
                                  sun, cloud, rain, fire, smoke, thermometer, clock, calendar, gear, battery, bulb, phone, warning, check, cross,
                                  question, explosion, wave, mountain, tree, chimney, stove, stomach, heart, brain, bacteria, virus, food, pipe,
                                  anchor, rocket, moon, dam, shield, magnifier, person, people,
                                  dartboard, dart, lemur, bear)}


def draw_icon(cr, kind, x, y, s, t, color=None, value=None):
    f = ICONS.get(kind)
    if f: f(cr, x, y, s, t, color, value)
    cr.new_path()
