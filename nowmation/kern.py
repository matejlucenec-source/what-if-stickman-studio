"""kern: ONE fixed vector cartoon world for the parables (owner 2026-12-20: "sprav jednotný engine, ktorý bude fungovať stále").
Every character is drawn in code, so it looks exactly the same in every scene and every video (no AI pictures, no drift).
Style: thick dark outlines, flat colours with one soft shade, big white eyes, sunset desert / barn / pond sets.
Library (grows over time): characters snake, hen, person, horse (walk/gallop/rear/lie, col/mane colours), scorpion (walk/sting/claw),
frog (swim/hop/carry); riders sit on a horse or frog with the actor key "on" (BACK anchors); sets desert, barn, pond, river
(two banks + water, prop 'water' in front = things below the surface look under water), square, bufet, court, cell, room, press,
village, garage, forest, gym, office, road, classroom, beach; props cactus, nest, blanket, bubble, car, bus, tv, card, fence, pot... + counter.
Everything is a function draw_x(cr, t, **params); a scene is a list of such calls with keyframed params (see story.py)."""
import math, os
import cairocffi as cairo

LONG = os.environ.get('KFMT') == 'long'          # long 16:9 video: square world 1920x1920, output 1920x1080
W, H = (1920, 1920) if LONG else (1080, 1920)
OW, OH = (1920, 1080) if LONG else (1080, 1920)
OUT = (0.13, 0.10, 0.10)            # outline colour
OL = 7                              # outline width


def hx(c, a=1.0):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


SIL = [None]                                     # noir silhouettes: every fill becomes this colour while set


def fill_ol(cr, col, lw=OL):
    cr.set_source_rgba(*hx(SIL[0] or col)); cr.fill_preserve(); cr.set_source_rgb(*OUT); cr.set_line_width(lw); cr.stroke()


def ell(cr, x, y, rx, ry, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(max(rx, .1), max(ry, .1)); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()


def lerp(a, b, u): return a + (b - a) * u


def ease(u): return 0.0 if u <= 0 else 1.0 if u >= 1 else u * u * (3 - 2 * u)


# ------------------------------------------------------------------ sets
def bg_desert(cr, t, sun=1.0, night=0.0):
    g = cairo.LinearGradient(0, 0, 0, H * 0.75)
    g.add_color_stop_rgba(0, *hx('#e8613f')); g.add_color_stop_rgba(0.55, *hx('#f39566')); g.add_color_stop_rgba(1, *hx('#f6b886'))
    cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()
    for y, x0, L in ((420, 40, 260), (470, 700, 300), (300, 520, 200)):          # thin cloud streaks
        cr.move_to(x0, y); cr.line_to(x0 + L, y); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(16); cr.set_source_rgba(1, 0.85, 0.7, 0.35); cr.stroke()
    cr.arc(W * 0.72, H * 0.56 + (1 - sun) * 300, 230, 0, 2 * math.pi); cr.set_source_rgba(*hx('#fde3a7')); cr.fill()
    cr.move_to(-50, H * 0.66); cr.line_to(W * 0.18, H * 0.55); cr.line_to(W * 0.42, H * 0.63); cr.line_to(W * 0.62, H * 0.57)
    cr.line_to(W * 0.85, H * 0.64); cr.line_to(W + 50, H * 0.6); cr.line_to(W + 50, H); cr.line_to(-50, H); cr.close_path()
    cr.set_source_rgba(*hx('#8c4a6b')); cr.fill()
    cr.move_to(-50, H * 0.7); cr.curve_to(W * 0.3, H * 0.67, W * 0.7, H * 0.72, W + 50, H * 0.69); cr.line_to(W + 50, H); cr.line_to(-50, H); cr.close_path()
    cr.set_source_rgba(*hx('#6b3b4e')); cr.fill()
    g = cairo.LinearGradient(0, H * 0.74, 0, H)
    g.add_color_stop_rgba(0, *hx('#6a4030')); g.add_color_stop_rgba(1, *hx('#3f2620'))
    cr.move_to(-50, H * 0.745); cr.curve_to(W * 0.4, H * 0.735, W * 0.6, H * 0.75, W + 50, H * 0.74); cr.line_to(W + 50, H); cr.line_to(-50, H); cr.close_path()
    cr.set_source(g); cr.fill()
    for k in range(18):                                     # pebbles
        x = (k * 263) % W; y = H * 0.78 + (k * 97) % int(H * 0.2)
        ell(cr, x, y, 9 + k % 3 * 3, 5 + k % 2 * 2); cr.set_source_rgba(0.25, 0.14, 0.12, 0.6); cr.fill()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.08, 0.05, 0.2, 0.55 * night); cr.fill()


def bg_barn(cr, t, door=0.0):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#a46d45')); cr.fill()
    for k in range(9):
        x = k * W / 8
        cr.move_to(x, 0); cr.line_to(x, H * 0.76); cr.set_source_rgba(*hx('#7a4b2d')); cr.set_line_width(6); cr.stroke()
        for y in (H * 0.2, H * 0.48):
            cr.arc(x + 40, y + (k % 3) * 30, 6, 0, 2 * math.pi); cr.set_source_rgba(*hx('#5b3520')); cr.fill()
    cr.rectangle(W * 0.68, H * 0.1, W * 0.3, H * 0.13); fill_ol(cr, '#bfe3f2', 10)
    cr.move_to(W * 0.83, H * 0.1); cr.line_to(W * 0.83, H * 0.23); cr.move_to(W * 0.68, H * 0.165); cr.line_to(W * 0.98, H * 0.165); cr.set_source_rgb(*OUT); cr.set_line_width(8); cr.stroke()
    g = cairo.LinearGradient(W * 0.83, H * 0.23, W * 0.4, H * 0.8)                 # light beam
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.22); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    cr.move_to(W * 0.7, H * 0.23); cr.line_to(W * 0.96, H * 0.23); cr.line_to(W * 0.75, H * 0.85); cr.line_to(W * 0.2, H * 0.85); cr.close_path(); cr.set_source(g); cr.fill()
    if door > 0:
        cr.rectangle(0, H * 0.4, W * 0.2 * door, H * 0.36); cr.set_source_rgba(1, 0.97, 0.88, 1); cr.fill()
    cr.rectangle(0, H * 0.76, W, H); cr.set_source_rgba(*hx('#6e472e')); cr.fill()
    cr.move_to(0, H * 0.76); cr.line_to(W, H * 0.76); cr.set_source_rgb(*OUT); cr.set_line_width(6); cr.stroke()


def bg_pond(cr, t):
    bg_desert(cr, t)
    ell(cr, W * 0.58, H * 0.86, W * 0.55, H * 0.07); fill_ol(cr, '#3f7fa8', 8)
    for k in range(4):
        y = H * 0.84 + k * 18; x = W * 0.35 + (k * 157) % 400 + 30 * math.sin(t + k)
        cr.move_to(x, y); cr.line_to(x + 90, y); cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(5); cr.stroke()


SETS = {'desert': bg_desert, 'barn': bg_barn, 'pond': bg_pond}


# ------------------------------------------------------------------ props
def cactus(cr, x, y, s=1.0, spines=0, flower=True, **k):
    w, h = 240 * s, 300 * s
    cr.move_to(x - w / 2, y); cr.curve_to(x - w / 2 - 10 * s, y - h, x + w / 2 + 10 * s, y - h, x + w / 2, y); cr.close_path(); fill_ol(cr, '#4f9a5a')
    for k_ in (-0.25, 0, 0.25):
        cr.move_to(x + w * k_, y - 4); cr.curve_to(x + w * k_ * 1.1, y - h * 0.6, x + w * k_ * 0.9, y - h * 0.7, x + w * k_ * 0.6, y - h * 0.74); cr.set_source_rgba(0.2, 0.45, 0.25, 0.7); cr.set_line_width(5); cr.stroke()
    for i in range(14):                                   # spines
        a = i / 14; px = x + (a - 0.5) * w * 0.9; py = y - h * (0.15 + 0.55 * ((i * 7) % 10) / 10)
        cr.move_to(px, py); cr.line_to(px - 12 * s, py - 14 * s); cr.move_to(px, py); cr.line_to(px + 12 * s, py - 14 * s)
        cr.set_source_rgba(1, 0.97, 0.9, 1); cr.set_line_width(3); cr.stroke()
    if flower:
        for k_ in range(5):
            a = k_ * 2 * math.pi / 5; ell(cr, x + 20 * s * math.cos(a), y - h * 0.74 + 20 * s * math.sin(a), 18 * s, 18 * s); fill_ol(cr, '#f07aa8', 4)
        cr.arc(x, y - h * 0.74, 12 * s, 0, 2 * math.pi); fill_ol(cr, '#ffd447', 4)


def nest(cr, x, y, s=1.0, **k):
    ell(cr, x, y, 300 * s, 55 * s); fill_ol(cr, '#e5b25d')
    for i in range(26):
        a = i / 26 * math.pi * 2; px = x + 260 * s * math.cos(a) * ((i % 5) / 5); py = y + 40 * s * math.sin(a) * 0.6
        cr.move_to(px - 40 * s, py); cr.line_to(px + 40 * s, py + (i % 3 - 1) * 6); cr.set_source_rgba(0.6, 0.4, 0.15, 0.8); cr.set_line_width(4); cr.stroke()


def blanket(cr, x, y, s=1.0, **k):
    cr.move_to(x - 260 * s, y); cr.curve_to(x - 240 * s, y - 120 * s, x + 240 * s, y - 120 * s, x + 260 * s, y); cr.close_path(); fill_ol(cr, '#d9473f')
    cr.save(); cr.move_to(x - 260 * s, y); cr.curve_to(x - 240 * s, y - 120 * s, x + 240 * s, y - 120 * s, x + 260 * s, y); cr.close_path(); cr.clip()
    for i in range(-6, 7):
        cr.move_to(x + i * 45 * s, y - 130 * s); cr.line_to(x + i * 45 * s, y); cr.move_to(x - 270 * s, y - i * 20 * s); cr.line_to(x + 270 * s, y - i * 20 * s)
    cr.set_source_rgba(1, 1, 1, 0.45); cr.set_line_width(6); cr.stroke(); cr.restore()


def bubble(cr, x, y, s=1.0, icon='leaf', **k):
    cr.arc(x, y, 95 * s, 0, 2 * math.pi); fill_ol(cr, '#ffffff', 5)
    cr.arc(x - 60 * s, y + 95 * s, 16 * s, 0, 2 * math.pi); fill_ol(cr, '#ffffff', 4); cr.arc(x - 85 * s, y + 130 * s, 9 * s, 0, 2 * math.pi); fill_ol(cr, '#ffffff', 3)
    if icon == 'leaf':
        for a in (-0.6, 0, 0.6):
            cr.save(); cr.translate(x, y + 30 * s); cr.rotate(a); ell(cr, 0, -40 * s, 18 * s, 42 * s); fill_ol(cr, '#5fb36b', 4); cr.restore()
    elif icon == 'drop':
        cr.move_to(x, y - 55 * s); cr.curve_to(x + 50 * s, y + 10 * s, x + 35 * s, y + 50 * s, x, y + 50 * s); cr.curve_to(x - 35 * s, y + 50 * s, x - 50 * s, y + 10 * s, x, y - 55 * s); fill_ol(cr, '#5fb6e8', 5)
    elif icon == 'heart':
        cr.move_to(x, y + 45 * s); cr.curve_to(x - 80 * s, y - 10 * s, x - 40 * s, y - 70 * s, x, y - 25 * s); cr.curve_to(x + 40 * s, y - 70 * s, x + 80 * s, y - 10 * s, x, y + 45 * s); fill_ol(cr, '#e84a5f', 5)


PROPS = {'cactus': cactus, 'nest': nest, 'blanket': blanket, 'bubble': bubble}


# ------------------------------------------------------------------ eyes
def eye(cr, x, y, r, look=(0.3, 0.0), mood='normal', blink=False):
    if blink or mood == 'closed':
        cr.move_to(x - r, y); cr.curve_to(x - r * 0.5, y + r * 0.5, x + r * 0.5, y + r * 0.5, x + r, y); cr.set_source_rgb(*OUT); cr.set_line_width(max(3, r * 0.22)); cr.stroke(); return
    cr.arc(x, y, r, 0, 2 * math.pi); fill_ol(cr, '#ffffff', max(3, r * 0.18))
    px, py = x + look[0] * r * 0.45, y + look[1] * r * 0.45
    cr.arc(px, py, r * 0.48, 0, 2 * math.pi); cr.set_source_rgb(*OUT); cr.fill()
    cr.arc(px + r * 0.16, py - r * 0.18, r * 0.14, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill()
    if mood == 'angry':
        cr.move_to(x - r * 1.1, y - r * 1.15); cr.line_to(x + r * 1.0, y - r * 0.55); cr.set_source_rgb(*OUT); cr.set_line_width(max(4, r * 0.3)); cr.stroke()
    if mood == 'sad':
        cr.move_to(x - r * 1.0, y - r * 0.6); cr.line_to(x + r * 1.0, y - r * 1.15); cr.set_source_rgb(*OUT); cr.set_line_width(max(4, r * 0.28)); cr.stroke()
    if mood == 'evil':
        cr.arc(x, y, r * 0.95, 0, 2 * math.pi); cr.set_source_rgba(*hx('#ffcc22')); cr.fill()
        ell(cr, x + look[0] * r * 0.2, y, r * 0.16, r * 0.75); cr.set_source_rgb(*OUT); cr.fill()


def tear(cr, x, y, r):
    cr.move_to(x, y - r); cr.curve_to(x + r, y + r * 0.3, x + r * 0.6, y + r, x, y + r); cr.curve_to(x - r * 0.6, y + r, x - r, y + r * 0.3, x, y - r); fill_ol(cr, '#6cc3f0', 3)


# ------------------------------------------------------------------ snake
def snake_spine(hx_, hy_, face, length, t, wave=1.0, rear=0.0, step=6.0):
    """points from the head backwards. rear 0..1 lifts the front third into an S-curve standing up"""
    pts = []; n = int(length / step); Lr = length * 0.34
    for i in range(n + 1):
        s = i * step
        if rear > 0 and s < Lr:                                   # raised part: from head (top) down to the ground
            u = s / Lr
            bx = hx_ - face * (math.sin(u * math.pi * 0.9) * 0.22 * Lr)
            by = hy_ - (1 - u) * Lr * 0.95
            gx = hx_ - face * s; gy = hy_
            pts.append((lerp(gx, bx, rear), lerp(gy, by, rear)))
        else:
            sx = s - (Lr * rear * 0.55)
            x = hx_ - face * sx
            amp = 30 * wave * min(1.0, s / 150)
            y = hy_ + amp * math.sin(s / 130.0 - t * 6.5)
            pts.append((x, y))
    return pts


def snake(cr, x, y, t, face=1, length=1000, w=118, wave=1.0, rear=0.0, mouth=0.0, mood='normal', look=None, tear_=False, spines=0, blink=None):
    pts = snake_spine(x, y, face, length, t, wave, rear)
    n = len(pts)
    rad = lambda i: (w / 2) * (1.0 if i < n * 0.55 else max(0.18, 1 - (i - n * 0.55) / (n * 0.45)))
    for i in range(n - 1, -1, -1):                                # outline pass (tail first)
        cr.arc(pts[i][0], pts[i][1], rad(i) + OL * 0.8, 0, 2 * math.pi); cr.set_source_rgb(*OUT); cr.fill()
    for i in range(n - 1, -1, -1):
        cr.arc(pts[i][0], pts[i][1], rad(i), 0, 2 * math.pi); cr.set_source_rgba(*hx('#7f8a3f')); cr.fill()
    for i in range(n - 1, 0, -1):                                 # cream belly stripe
        dx, dy = pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1]; L = math.hypot(dx, dy) or 1
        nx_, ny_ = -dy / L, dx / L
        if ny_ < 0: nx_, ny_ = -nx_, -ny_
        cr.arc(pts[i][0] + nx_ * rad(i) * 0.55, pts[i][1] + ny_ * rad(i) * 0.55, rad(i) * 0.34, 0, 2 * math.pi); cr.set_source_rgba(*hx('#efe2b4')); cr.fill()
    for i in range(6, n, 9):                                      # dark spots
        cr.arc(pts[i][0], pts[i][1] - rad(i) * 0.25, rad(i) * 0.28, 0, 2 * math.pi); cr.set_source_rgba(*hx('#4f5a23')); cr.fill()
    for k in range(int(round(spines))):                           # cactus spines stuck in the body
        i = int(n * (0.15 + 0.6 * ((k * 37) % 100) / 100)); px, py = pts[i]
        cr.move_to(px, py - rad(i) * 0.3); cr.line_to(px + (k % 3 - 1) * 10, py - rad(i) - 34); cr.set_source_rgba(*hx('#f6e7c8')); cr.set_line_width(5); cr.stroke()
        cr.arc(px + (k % 3 - 1) * 10, py - rad(i) - 34, 4, 0, 2 * math.pi); cr.set_source_rgba(*hx('#d63a3a')); cr.fill()
    # head
    hx_, hy_ = pts[0]; ang = math.atan2(pts[0][1] - pts[3][1], pts[0][0] - pts[3][0]) if n > 3 else (0 if face > 0 else math.pi)
    if rear > 0.5: ang = 0 if face > 0 else math.pi
    cr.save(); cr.translate(hx_, hy_); cr.rotate(ang)
    hl, hh = w * 1.4, w * 0.8
    if mouth > 0:
        cr.save(); cr.rotate(0.55 * mouth)
        cr.move_to(0, 0); cr.curve_to(hl * 0.4, hh * 0.1, hl * 0.9, hh * 0.2, hl * 1.05, hh * 0.15); cr.line_to(hl * 1.0, hh * 0.45); cr.curve_to(hl * 0.6, hh * 0.6, hl * 0.2, hh * 0.6, 0, hh * 0.45); cr.close_path(); fill_ol(cr, '#7f8a3f')
        cr.restore()
        cr.move_to(hl * 0.1, 0); cr.line_to(hl * 0.95, hh * 0.1 + hh * 0.4 * mouth); cr.line_to(hl * 0.1, hh * 0.35); cr.close_path(); cr.set_source_rgba(*hx('#b8262f')); cr.fill()
        for fx_ in (0.75, 0.9):
            cr.move_to(hl * fx_, hh * 0.12); cr.line_to(hl * (fx_ + 0.04), hh * 0.45); cr.line_to(hl * (fx_ + 0.08), hh * 0.12); cr.close_path(); fill_ol(cr, '#ffffff', 3)
    cr.move_to(-hl * 0.15, -hh * 0.55); cr.curve_to(hl * 0.5, -hh * 0.95, hl * 1.15, -hh * 0.55, hl * 1.12, -hh * 0.05)
    cr.curve_to(hl * 1.1, hh * 0.3, hl * 0.5, hh * 0.45, -hl * 0.15, hh * 0.5); cr.close_path(); fill_ol(cr, '#8a963f')
    cr.move_to(hl * 0.05, hh * 0.2); cr.curve_to(hl * 0.5, hh * 0.35, hl * 0.9, hh * 0.25, hl * 1.1, hh * 0.05); cr.set_source_rgb(*OUT); cr.set_line_width(4); cr.stroke()
    for sx_, sy_ in ((0.2, -0.35), (0.42, -0.55), (0.7, -0.45)):
        ell(cr, hl * sx_, hh * sy_, hh * 0.12, hh * 0.09); cr.set_source_rgba(*hx('#4f5a23')); cr.fill()
    cr.arc(hl * 1.0, -hh * 0.25, 3, 0, 2 * math.pi); cr.set_source_rgb(*OUT); cr.fill()
    cr.restore()
    ex, ey = hx_ + math.cos(ang) * hl * 0.55 - math.sin(ang) * (-hh * 0.5), hy_ + math.sin(ang) * hl * 0.55 + math.cos(ang) * (-hh * 0.5)
    bl = blink if blink is not None else ((t * 0.9 + 0.3) % 3.7 < 0.12)
    lk = look if look is not None else (0.5 * (1 if face > 0 else -1), 0.0)
    eye(cr, ex, ey, w * 0.4, lk, mood, bl)
    if tear_: tear(cr, ex, ey + w * 0.55 + (t * 60) % 40, w * 0.14)


# ------------------------------------------------------------------ hen
def hen(cr, x, y, t, face=1, s=1.0, walk=0.0, flap=0.0, mood='normal', look=None, tear_=False, lie=0.0, peck=0.0, blink=None, hold=None):
    cr.save(); cr.translate(x, y)
    if lie > 0: cr.translate(0, -10 * lie); cr.rotate(-face * 1.35 * ease(lie))
    cr.scale(face * s, s)
    bob = abs(math.sin(t * 9)) * 10 * walk
    step = math.sin(t * 9) * walk
    for lx, ph in ((-22, 0), (22, math.pi)):                     # legs
        k = math.sin(t * 9 + ph) * walk
        cr.move_to(lx, -95); cr.line_to(lx + 18 * k, -8); cr.set_source_rgba(*hx('#e99a2c')); cr.set_line_width(9); cr.stroke()
        for d in (-1, 0, 1):
            cr.move_to(lx + 18 * k, -8); cr.line_to(lx + 18 * k + 22 * d + 8, 0); cr.set_line_width(6); cr.stroke()
    cr.translate(0, -bob); cr.rotate(0.25 * peck)
    cr.move_to(-120, -180); cr.curve_to(-170, -260, -150, -320, -105, -300); cr.curve_to(-100, -250, -95, -230, -90, -210); cr.close_path(); fill_ol(cr, '#f3f1ea')  # tail
    ell(cr, -10, -175, 125, 100); fill_ol(cr, '#ffffff')                                   # body
    cr.save(); cr.translate(-20, -180); cr.rotate(-0.9 * flap * abs(math.sin(t * 14)) - 0.1)
    ell(cr, -10, 10, 75, 45, 0.3); fill_ol(cr, '#f1efe8'); cr.restore()                     # wing
    ell(cr, 70, -285, 62, 64); fill_ol(cr, '#ffffff')                                       # head
    for cx_, cy_, r in ((50, -350, 19), (75, -358, 22), (100, -345, 18)):                     # comb
        cr.arc(cx_, cy_, r, 0, 2 * math.pi); fill_ol(cr, '#e5373b', 5)
    cr.move_to(122, -292); cr.line_to(165, -278); cr.line_to(122, -262); cr.close_path(); fill_ol(cr, '#f2a33a', 5)   # beak
    ell(cr, 112, -245, 13, 21); fill_ol(cr, '#e5373b', 4)                                     # wattle
    if hold == 'leaf':
        cr.save(); cr.translate(165, -270); cr.rotate(0.4); ell(cr, 30, 0, 34, 15); fill_ol(cr, '#5fb36b', 4); cr.restore()
        cr.arc(205, -245, 9, 0, 2 * math.pi); fill_ol(cr, '#6cc3f0', 3)
    bl = blink if blink is not None else ((t * 0.8 + 1.1) % 3.3 < 0.12)
    lk = look if look is not None else (0.5, 0.0)
    cr.save(); cr.translate(88, -298)
    eye(cr, 0, 0, 22, lk, mood, bl)
    if tear_: tear(cr, 6, 34 + (t * 60) % 40, 9)
    cr.restore()
    cr.restore()


CHARS = {'snake': snake, 'hen': hen}


CAP_FONT = os.environ.get('KFONT', 'Crimson Text')     # owner 2026-12-24: the stories' own caption look (serif, cream), like their thumbnails


def caption(cr, word, y=600, size=88, col=(1, 0.96, 0.88), left=None):
    if CAP_FONT != 'Poppins': size *= 1.18                # a serif needs a little more size to read as well
    cr.select_font_face(CAP_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    xb, yb, ew, eh, *_ = cr.text_extents(word)
    if left is None and ew > W * 0.92: size *= W * 0.92 / ew; cr.set_font_size(size); xb, yb, ew, eh, *_ = cr.text_extents(word)
    x = W / 2 - ew / 2 - xb if left is None else left - xb
    cr.move_to(x, y); cr.text_path(word); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgb(*OUT); cr.set_line_width(max(14, size * 0.16)); cr.stroke_preserve(); cr.set_source_rgb(*col); cr.fill()


def counter(cr, label, value, y=120):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(40); e = cr.text_extents(label); cr.move_to(W / 2 - e[2] / 2, y); cr.text_path(label)
    cr.set_source_rgb(*OUT); cr.set_line_width(8); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.set_font_size(130); v = str(value); e = cr.text_extents(v); cr.move_to(W / 2 - e[2] / 2 - e[0], y + 130); cr.text_path(v)
    cr.set_source_rgb(*OUT); cr.set_line_width(14); cr.stroke_preserve(); cr.set_source_rgba(*hx('#ffd447')); cr.fill()


# ================================================================== people + the 90s city (mafia stories, owner 2026-12-20)
def person(cr, x, y, t, face=1, s=1.0, skin='#f1c7a5', hair='short', hair_col='#3b2a20', top='#3a3f4b', pants='#23262d',
           apron=False, sunglasses=False, chain=False, mood='normal', look=None, walk=0.0, arms='down', talk=0.0, big=1.0,
           tear_=False, blink=None, hold=None, tie=None, cap=None, rot=0.0):
    """a cartoon person in the kern style; big = body width (1 normal, 1.35 heavy thug); sil = noir silhouette"""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(face * s, s)
    bob = abs(math.sin(t * 8)) * 8 * walk
    for lx, ph in ((-28, 0), (28, math.pi)):                        # legs
        k = math.sin(t * 8 + ph) * walk
        cr.move_to(lx * big - 18, -300); cr.line_to(lx * big + 18, -300); cr.line_to(lx * big + 16 + 30 * k, -14); cr.line_to(lx * big - 16 + 30 * k, -14); cr.close_path(); fill_ol(cr, pants)
        ell(cr, lx * big + 30 * k + 12, -10, 34, 15); fill_ol(cr, '#1d1b1c')
    cr.translate(0, -bob)
    bw = 120 * big
    cr.move_to(-bw, -290); cr.curve_to(-bw - 10, -470, -bw * 0.7, -560, 0, -565); cr.curve_to(bw * 0.7, -560, bw + 10, -470, bw, -290); cr.close_path(); fill_ol(cr, top)
    if apron:
        cr.move_to(-bw * 0.6, -520); cr.line_to(bw * 0.6, -520); cr.line_to(bw * 0.75, -280); cr.line_to(-bw * 0.75, -280); cr.close_path(); fill_ol(cr, '#f4f1e8')
    if tie:
        cr.move_to(-30, -560); cr.line_to(0, -520); cr.line_to(30, -560); cr.close_path(); fill_ol(cr, '#f4f1e8', 4)
        cr.move_to(-14, -530); cr.line_to(14, -530); cr.line_to(22, -390); cr.line_to(0, -365); cr.line_to(-22, -390); cr.close_path(); fill_ol(cr, tie, 5)
    if chain:
        cr.move_to(-35, -555); cr.curve_to(-30, -505, 30, -505, 35, -555); cr.set_source_rgba(*hx('#e9c44a')); cr.set_line_width(9); cr.stroke()
    def arm(side, pose):                                             # side -1 back arm, +1 front arm
        sx = side * (bw - 8)
        cr.save(); cr.translate(sx, -530)
        a = {'down': 0.12 * side, 'crossed': -1.15 * side, 'point': -1.45, 'up': -2.6, 'out': -0.9}.get(pose, 0.1)
        if pose in ('point', 'out', 'talk') and side < 0: a = 0.1; pose = 'down'
        if pose == 'talk': a = -0.5 - 0.25 * abs(math.sin(t * 5))
        cr.rotate(a if side > 0 else -a if pose not in ('point', 'up') else a)
        cr.move_to(-26, 0); cr.line_to(26, 0); cr.line_to(22, 215); cr.line_to(-22, 215); cr.close_path(); fill_ol(cr, top)
        cr.arc(0, 232, 28, 0, 2 * math.pi); fill_ol(cr, skin)
        if hold == 'envelope' and side > 0:
            cr.rectangle(-75, 225, 150, 95); fill_ol(cr, '#f3e3b5', 5); cr.move_to(-75, 225); cr.line_to(0, 280); cr.line_to(75, 225); cr.set_source_rgb(*OUT); cr.set_line_width(4); cr.stroke()
        cr.restore()
    arm(-1, arms)
    cr.rectangle(-30, -600, 60, 50); fill_ol(cr, skin)                 # neck
    hw = 95 * (1.08 if big > 1.2 else 1)
    ell(cr, 0, -680, hw, 108); fill_ol(cr, skin)                       # head
    ell(cr, -hw + 4, -675, 18, 26); fill_ol(cr, skin, 5)               # ear
    if hair == 'short':
        cr.move_to(-hw - 2, -690); cr.curve_to(-hw, -800, hw, -810, hw + 2, -700); cr.curve_to(hw * 0.5, -760, -hw * 0.4, -755, -hw - 2, -690); cr.close_path(); fill_ol(cr, hair_col)
    elif hair == 'long':
        cr.move_to(-hw - 10, -560); cr.curve_to(-hw - 30, -820, hw + 30, -820, hw + 12, -640); cr.curve_to(hw * 0.4, -760, -hw * 0.5, -760, -hw + 20, -600); cr.close_path(); fill_ol(cr, hair_col)
    elif hair == 'bald':
        cr.arc(-25, -745, 24, 3.3, 4.6); cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(8); cr.stroke()
    if cap:
        cr.move_to(-hw - 4, -715); cr.curve_to(-hw, -830, hw, -830, hw + 4, -715); cr.close_path(); fill_ol(cr, cap)
        cr.move_to(hw - 10, -720); cr.line_to(hw + 70, -712); cr.line_to(hw + 60, -695); cr.line_to(hw - 10, -700); cr.close_path(); fill_ol(cr, cap, 5)
    ex, ey = hw * 0.42, -690
    if sunglasses:
        cr.move_to(ex - 60, ey - 22); cr.line_to(ex + 55, ey - 22); cr.line_to(ex + 48, ey + 20); cr.line_to(ex - 52, ey + 20); cr.close_path(); fill_ol(cr, '#141416', 5)
        cr.move_to(ex - 40, ey - 14); cr.line_to(ex - 15, ey - 14); cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(5); cr.stroke()
    else:
        bl = blink if blink is not None else ((t * 0.7 + x * 0.001) % 3.9 < 0.12)
        cr.save(); cr.translate(ex, ey); eye(cr, 0, 0, 24, look or (0.5, 0.0), mood, bl)
        if tear_: tear(cr, 4, 40 + (t * 60) % 40, 10)
        cr.restore()
    cr.move_to(hw - 4, -660); cr.line_to(hw + 22, -628); cr.line_to(hw - 2, -620); cr.set_source_rgb(*OUT); cr.set_line_width(6); cr.stroke()    # nose
    m = talk * abs(math.sin(t * 14))
    mx, my = hw * 0.55, -605
    if m > 0.05: ell(cr, mx, my, 22, 6 + 16 * m); fill_ol(cr, '#5a1d22', 5)
    else:
        cr.move_to(mx - 22, my + (6 if mood == 'sad' else 0)); cr.curve_to(mx - 5, my + (-8 if mood == 'sad' else 8), mx + 5, my + (-8 if mood == 'sad' else 8), mx + 22, my + (6 if mood == 'sad' else 0))
        cr.set_source_rgb(*OUT); cr.set_line_width(6); cr.stroke()
    arm(1, arms)
    cr.restore()


CHARS['person'] = person


def bg_square(cr, t, night=0.0):
    """a 1990s town square: pastel burgher houses, a clock tower, cobblestones"""
    g = cairo.LinearGradient(0, 0, 0, H * 0.6); g.add_color_stop_rgba(0, *hx('#9fc4dd')); g.add_color_stop_rgba(1, *hx('#d9e6ea'))
    cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()
    cols = ['#e7c98f', '#d99b84', '#c7d3a6', '#e3b4a3', '#b9c9d6', '#e9d6a7']
    for i in range(int(W / 200) + 1):
        x0 = -40 + i * 200; hh = H * (0.26 + 0.05 * ((i * 3) % 4))
        cr.move_to(x0, H * 0.72); cr.line_to(x0, H * 0.72 - hh); cr.line_to(x0 + 100, H * 0.72 - hh - 90); cr.line_to(x0 + 200, H * 0.72 - hh); cr.line_to(x0 + 200, H * 0.72); cr.close_path(); fill_ol(cr, cols[i % 6])
        for r in range(3):
            for c in range(2):
                cr.rectangle(x0 + 40 + c * 80, H * 0.72 - hh + 60 + r * 150, 45, 80); fill_ol(cr, '#5f7a8c', 5)
    tx = W * 0.82                                                   # clock tower
    cr.rectangle(tx - 80, H * 0.1, 160, H * 0.62); fill_ol(cr, '#d8cdb5')
    cr.move_to(tx - 100, H * 0.1); cr.line_to(tx, H * 0.02); cr.line_to(tx + 100, H * 0.1); cr.close_path(); fill_ol(cr, '#7b4b3a')
    cr.arc(tx, H * 0.17, 55, 0, 2 * math.pi); fill_ol(cr, '#ffffff', 6)
    for a, L in ((t * 0.2, 38), (t * 0.02 + 1, 26)):
        cr.move_to(tx, H * 0.17); cr.line_to(tx + L * math.sin(a), H * 0.17 - L * math.cos(a)); cr.set_source_rgb(*OUT); cr.set_line_width(6); cr.stroke()
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#9a9188')); cr.fill()
    for r in range(14):
        for c in range(int(W / 85) + 2):
            ell(cr, c * 85 + (r % 2) * 40, H * 0.73 + r * 40, 36, 14); cr.set_source_rgba(0.45, 0.42, 0.4, 0.5); cr.set_line_width(3); cr.stroke()
    cr.move_to(0, H * 0.72); cr.line_to(W, H * 0.72); cr.set_source_rgb(*OUT); cr.set_line_width(6); cr.stroke()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.18, 0.6 * night); cr.fill()


def bg_bufet(cr, t, night=0.0):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#e6d2a8')); cr.fill()
    for k in range(0, W, 60):
        cr.rectangle(k, H * 0.5, 30, H * 0.22); cr.set_source_rgba(*hx('#d7bf8e')); cr.fill()
    cr.rectangle(W * 0.08, H * 0.12, W * 0.55, H * 0.25); fill_ol(cr, '#a9cde3', 10)                 # window to the square
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(70)
    cr.move_to(W * 0.14, H * 0.2); cr.set_source_rgba(0.75, 0.15, 0.15, 0.75); cr.show_text('BUFET')
    cr.rectangle(W * 0.7, H * 0.18, W * 0.2, H * 0.16); fill_ol(cr, '#8a8f96')                     # coffee machine
    cr.rectangle(W * 0.74, H * 0.22, W * 0.12, H * 0.04); fill_ol(cr, '#2d2f33', 5)
    cr.rectangle(0, H * 0.6, W, H * 0.12); fill_ol(cr, '#9c5b35', 8)                                 # counter
    cr.rectangle(0, H * 0.58, W, H * 0.025); fill_ol(cr, '#c98a54', 6)
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#6d5a4c')); cr.fill()
    for k in range(-H, W, 90):
        cr.move_to(k, H); cr.line_to(k + H * 0.28, H * 0.72); cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4); cr.stroke()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.18, 0.55 * night); cr.fill()


def bg_court(cr, t):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#8c5a3c')); cr.fill()
    for k in range(int(W / 160) + 1):
        cr.rectangle(k * 160 + 20, H * 0.08, 120, H * 0.5); cr.set_source_rgba(*hx('#7a4c31')); cr.fill_preserve(); cr.set_source_rgba(*hx('#5c3822')); cr.set_line_width(6); cr.stroke()
    cr.rectangle(W * 0.1, H * 0.45, W * 0.8, H * 0.27); fill_ol(cr, '#6b3f27', 10)                  # judges' bench
    cr.rectangle(W * 0.08, H * 0.43, W * 0.84, H * 0.03); fill_ol(cr, '#a0673f', 6)
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#4b3428')); cr.fill()


def bg_cell(cr, t):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#8f9496')); cr.fill()
    for r in range(12):
        for c in range(int(W / 190) + 2):
            cr.rectangle(c * 190 + (r % 2) * 95 - 40, r * 110, 180, 100); cr.set_source_rgba(0, 0, 0, 0.06); cr.set_line_width(4); cr.stroke()
    cr.rectangle(W * 0.6, H * 0.12, W * 0.24, H * 0.12); fill_ol(cr, '#c9dbe6', 8)
    for k in range(5):
        cr.move_to(W * 0.6 + k * W * 0.06, H * 0.12); cr.line_to(W * 0.6 + k * W * 0.06, H * 0.24); cr.set_source_rgb(*OUT); cr.set_line_width(9); cr.stroke()
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#5d6163')); cr.fill()


def bars(cr, x, y, s=1.0, **k):
    for i in range(9):
        cr.rectangle(i * W / 8 - 14, -10, 28, H + 20); fill_ol(cr, '#4a4d52', 6)
    cr.rectangle(-10, H * 0.3, W + 20, 30); fill_ol(cr, '#4a4d52', 6)


def car(cr, x, y, s=1.0, col='#1c1d22', **k):
    """a dark 1990s sedan, side view"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-330, -40); cr.line_to(-330, -150); cr.line_to(-200, -165); cr.line_to(-120, -260); cr.line_to(150, -260); cr.line_to(230, -165)
    cr.line_to(330, -150); cr.line_to(340, -40); cr.close_path(); fill_ol(cr, col)
    for x0, x1 in ((-105, 10), (30, 140)):
        cr.move_to(x0, -170); cr.line_to(x0 + (15 if x0 < 0 else 0), -245); cr.line_to(x1 - (0 if x0 < 0 else 10), -245); cr.line_to(x1 + (0 if x0 < 0 else 60), -170); cr.close_path(); fill_ol(cr, '#5d6f80', 5)
    for wx in (-200, 210):
        cr.arc(wx, -40, 62, 0, 2 * math.pi); fill_ol(cr, '#141416'); cr.arc(wx, -40, 28, 0, 2 * math.pi); fill_ol(cr, '#9aa0a6', 5)
    cr.rectangle(300, -130, 30, 25); fill_ol(cr, '#ffe9a6', 4)
    cr.restore()


def tag(cr, kind, lang='sk'):
    """FAKT / HYPOTÉZA badge at the top: what is proven vs. what is our 'what if'"""
    txt = {'fact': {'sk': 'FAKT', 'en': 'FACT'}, 'hyp': {'sk': 'HYPOTÉZA', 'en': 'WHAT IF'}}[kind][lang]
    col = '#2e9e5b' if kind == 'fact' else '#d98a1f'
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(46)
    e = cr.text_extents(txt); w = e[2] + 60
    ty = 50 if LONG else 330; tx = 50 + w / 2 if LONG else W / 2
    cr.rectangle(tx - w / 2, ty, w, 76); fill_ol(cr, col, 6)
    cr.move_to(tx - e[2] / 2 - e[0], ty + 56); cr.set_source_rgb(1, 1, 1); cr.show_text(txt)


def headline(cr, x, y, s=1.0, text='', src='', **k):
    """a newspaper clipping with the source name"""
    cr.save(); cr.translate(x, y); cr.rotate(-0.04); cr.scale(s, s)
    cr.rectangle(-380, -230, 760, 330); fill_ol(cr, '#f3efe4', 6)
    cr.select_font_face('DejaVu Serif', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(46)
    words = text.split(); lines, cur = [], ''
    for w in words:
        if cr.text_extents((cur + ' ' + w).strip())[2] > 680: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    for i, l in enumerate(lines[:3]):
        cr.move_to(-345, -150 + i * 62); cr.set_source_rgb(*OUT); cr.show_text(l)
    for i in range(3):
        cr.rectangle(-345, -150 + len(lines[:3]) * 62 + i * 30, 690 - (i == 2) * 260, 12); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(28)
    cr.move_to(-345, 75); cr.set_source_rgba(0.6, 0.1, 0.1, 1); cr.show_text(src.upper())
    cr.restore()


SETS.update({'square': bg_square, 'bufet': bg_bufet, 'court': bg_court, 'cell': bg_cell})
PROPS.update({'car': car, 'bars': bars, 'headline': headline})


def bus(cr, x, y, s=1.0, col='#d8a531', **k):
    """a 1980s city bus, side view"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-520, -360, 1040, 320); fill_ol(cr, col)
    cr.rectangle(-520, -130, 1040, 40); cr.set_source_rgba(*hx('#f4f1e8')); cr.fill()
    for i in range(6):
        cr.rectangle(-480 + i * 160, -320, 120, 150); fill_ol(cr, '#7f9bb0', 5)
    cr.rectangle(420, -320, 80, 260); fill_ol(cr, '#5d6f80', 5)
    for wx in (-330, 330):
        cr.arc(wx, -40, 62, 0, 2 * math.pi); fill_ol(cr, '#141416'); cr.arc(wx, -40, 26, 0, 2 * math.pi); fill_ol(cr, '#9aa0a6', 5)
    cr.restore()


PROPS['bus'] = bus


def bg_room(cr, t, night=0.0):
    """a 90s living room: wallpaper, window, a lamp"""
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#c9b38c')); cr.fill()
    for k in range(0, int(W) + 80, 80):
        cr.move_to(k, 0); cr.line_to(k, H * 0.72); cr.set_source_rgba(0.55, 0.42, 0.3, 0.18); cr.set_line_width(14); cr.stroke()
    cr.rectangle(W * 0.08, H * 0.16, W * 0.26, H * 0.22); fill_ol(cr, '#26304d' if night > 0.5 else '#a9cde3', 10)
    cr.move_to(W * 0.21, H * 0.16); cr.line_to(W * 0.21, H * 0.38); cr.set_source_rgb(*OUT); cr.set_line_width(8); cr.stroke()
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#7a5a3e')); cr.fill()
    cr.move_to(0, H * 0.72); cr.line_to(W, H * 0.72); cr.set_source_rgb(*OUT); cr.set_line_width(6); cr.stroke()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.18, 0.5 * night); cr.fill()


def bg_press(cr, t, flash=0.0):
    """press conference: blue backdrop, table, camera flashes"""
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#2f4f7a')); cr.fill()
    for k in range(0, int(W), 240):
        cr.rectangle(k + 30, H * 0.1, 180, H * 0.5); cr.set_source_rgba(1, 1, 1, 0.05); cr.fill()
    cr.rectangle(W * 0.1, H * 0.62, W * 0.8, H * 0.12); fill_ol(cr, '#6b3f27', 8)
    for k in range(3):
        mx = W * (0.4 + k * 0.1); cr.move_to(mx, H * 0.62); cr.line_to(mx + 10, H * 0.55); cr.set_source_rgb(*OUT); cr.set_line_width(8); cr.stroke()
        ell(cr, mx + 12, H * 0.545, 22, 30); fill_ol(cr, '#2a2a2e', 5)
    cr.rectangle(0, H * 0.74, W, H); cr.set_source_rgba(*hx('#1f2c40')); cr.fill()
    if (t * 2.3) % 1.7 < 0.08:
        cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()


def tv(cr, x, y, s=1.0, on=1.0, **k):
    """an old CRT television; the screen shows a man in a suit"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-260, -420, 520, 400); fill_ol(cr, '#4a3b30', 8)
    cr.rectangle(-220, -385, 360, 300); fill_ol(cr, '#20262b', 6)
    if on > 0:
        cr.save(); cr.rectangle(-220, -385, 360, 300); cr.clip()
        cr.rectangle(-220, -385, 360, 300); cr.set_source_rgba(*hx('#2f4f7a')); cr.fill()
        person(cr, -40, 120, 0, face=1, s=0.55, top='#1f2024', tie='#8c1c22', hair='short')
        cr.rectangle(-220, -385, 360, 300); cr.set_source_rgba(0.7, 0.9, 1, 0.12 + 0.05 * on); cr.fill()
        cr.restore()
    for k in range(2):
        cr.arc(185, -330 + k * 70, 18, 0, 2 * math.pi); fill_ol(cr, '#b9a58a', 4)
    cr.rectangle(-180, -20, 40, 40); fill_ol(cr, '#2d2420', 5); cr.rectangle(140, -20, 40, 40); fill_ol(cr, '#2d2420', 5)
    cr.restore()


def sofa(cr, x, y, s=1.0, **k):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-330, -330, 660, 200); fill_ol(cr, '#7b3f3a'); cr.rectangle(-360, -170, 720, 150); fill_ol(cr, '#8f4a43')
    cr.rectangle(-400, -260, 80, 240); fill_ol(cr, '#7b3f3a'); cr.rectangle(320, -260, 80, 240); fill_ol(cr, '#7b3f3a')
    cr.restore()


def window_broken(cr, x, y, s=1.0, **k):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-200, -300, 400, 300); fill_ol(cr, '#9fc0d4', 8)
    for a, L in ((0.3, 220), (1.4, 180), (2.5, 200), (3.6, 170), (4.8, 210), (5.7, 160)):
        cr.move_to(-20, -160); cr.line_to(-20 + L * math.cos(a), -160 + L * math.sin(a) * 0.8); cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
    cr.restore()


def card(cr, x, y, s=1.0, text='', sub='', **k):
    """a big number/text card on a paper slip (Kennwerte number cards)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-360, -260, 720, 360); fill_ol(cr, '#f3efe4', 8)
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(150)
    e = cr.text_extents(text)
    if e[2] > 640: cr.set_font_size(150 * 640 / e[2]); e = cr.text_extents(text)
    cr.move_to(-e[2] / 2 - e[0], -40); cr.set_source_rgba(0.7, 0.12, 0.12, 1); cr.show_text(text)
    cr.set_font_size(46); e = cr.text_extents(sub); cr.move_to(-e[2] / 2 - e[0], 50); cr.set_source_rgb(*OUT); cr.show_text(sub)
    cr.restore()


SETS.update({'room': bg_room, 'press': bg_press})
PROPS.update({'tv': tv, 'sofa': sofa, 'window_broken': window_broken, 'card': card})


# ------------------------------------------------------------------ documentary pieces (crime style, owner 2026-12-21)
_IMG = {}
def photo_bg(cr, path, u, move=(0.0, 0.0, 1.0, 1.12)):
    """a real photo filling the frame with a slow Ken Burns move (x0, x1 pan as fraction, z0, z1 zoom)"""
    if path not in _IMG:
        from PIL import Image
        im = Image.open(path).convert('RGBA'); w, h = im.size
        sf = max(OW / w, OH / h) * 1.15; im = im.resize((int(w * sf), int(h * sf)))
        r, g, b, a = im.split(); data = bytearray(Image.merge('RGBA', (b, g, r, a)).tobytes())
        _IMG[path] = cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, im.size[0], im.size[1]), data
    surf = _IMG[path][0]; iw, ih = surf.get_width(), surf.get_height()
    z = move[2] + (move[3] - move[2]) * u; px = move[0] + (move[1] - move[0]) * u
    cr.save(); cr.translate(OW / 2, OH / 2); cr.scale(z, z)
    cr.translate(-iw / 2 + px * (iw - OW / z) / 2, -ih / 2)
    cr.set_source_surface(surf, 0, 0); cr.paint(); cr.restore()


def town_sign(cr, text, u, x=None, y=None):
    """Slovak town entry sign: white board, black frame, black capitals"""
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(110 if LONG else 100)
    e = cr.text_extents(text); w, h = e[2] + 120, 190
    x = OW / 2 if x is None else x; y = (OH * 0.42 if LONG else OH * 0.36) if y is None else y
    a = min(1, u / 0.08)
    cr.save(); cr.translate(x, y); cr.scale(0.85 + 0.15 * a, 0.85 + 0.15 * a)
    cr.rectangle(-w / 2 + 12, -h / 2 + 12, w, h); cr.set_source_rgba(0, 0, 0, 0.45 * a); cr.fill()
    cr.rectangle(-w / 2, -h / 2, w, h); cr.set_source_rgba(1, 1, 1, a); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(14); cr.stroke()
    cr.rectangle(-w / 2 + 22, -h / 2 + 22, w - 44, h - 44); cr.set_line_width(5); cr.stroke()
    cr.move_to(-e[2] / 2 - e[0], e[3] / 2 - 8); cr.set_source_rgba(0, 0, 0, a); cr.show_text(text)
    cr.restore()


def lower_third(cr, text, sub=''):
    """documentary label bottom-left: place / date"""
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(54)
    e = cr.text_extents(text); y = OH - 150 if LONG else OH * 0.26
    cr.rectangle(60, y - 62, e[2] + 50, 82); cr.set_source_rgba(0.75, 0.08, 0.08, 0.92); cr.fill()
    cr.move_to(85, y); cr.set_source_rgb(1, 1, 1); cr.show_text(text)
    if sub:
        cr.set_font_size(36); cr.move_to(85, y + 58); cr.set_source_rgba(1, 1, 1, 0.9); cr.show_text(sub)


# ------------------------------------------------------------------ explainer pieces (Ujo Hugo-style long videos, owner 2026-12-21)
def place_label(cr, text):
    """small dark box top-left with the place / year, like a documentary caption"""
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(50 if LONG else 46)
    e = cr.text_extents(text); x, y = 50, 50
    cr.rectangle(x, y, e[2] + 44, 84); cr.set_source_rgba(0.1, 0.1, 0.12, 0.85); cr.fill()
    cr.move_to(x + 22 - e[0], y + 58); cr.set_source_rgb(1, 1, 1); cr.show_text(text)
    cr.rectangle(x + 22, y + 68, e[2], 4); cr.fill()


def keyword(cr, text, u):
    """one big word at the top that names what the sentence is about"""
    a = min(1, u / 0.06)
    cr.save(); y = 150 if LONG else 420; s = 0.7 + 0.3 * (1 - (1 - a) ** 3)
    cr.translate(OW / 2, y); cr.scale(s, s); cr.translate(-OW / 2, -y)
    cr.push_group(); caption(cr, text.upper(), y, 130 if LONG else 120); cr.pop_group_to_source(); cr.paint_with_alpha(a)
    cr.restore()


def bg_village(cr, t, night=0.0):
    """a small Slovak village under the mountains (Telgárt / Brezno)"""
    g = cairo.LinearGradient(0, 0, 0, H * 0.55); g.add_color_stop_rgba(0, *hx('#9cc7e6')); g.add_color_stop_rgba(1, *hx('#dcebf2'))
    cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()
    for k, (col, base, amp) in enumerate([('#8fa6b8', 0.42, 0.16), ('#5f8a5b', 0.52, 0.1)]):
        cr.move_to(0, H); cr.line_to(0, H * base)
        for i in range(0, int(W) + 80, 80): cr.line_to(i, H * base - H * amp * abs(math.sin(i * 0.004 + k * 2.1)) - H * 0.03 * math.sin(i * 0.013))
        cr.line_to(W, H); cr.close_path(); fill_ol(cr, col)
    cr.move_to(W * 0.33, H * 0.27); cr.line_to(W * 0.38, H * 0.2); cr.line_to(W * 0.43, H * 0.27); cr.close_path(); fill_ol(cr, '#f4f4f4', 4)   # snow peak
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#7a9a55')); cr.fill()
    cr.move_to(0, H * 0.86); cr.curve_to(W * 0.3, H * 0.8, W * 0.6, H * 0.84, W, H * 0.78); cr.line_to(W, H * 0.84); cr.curve_to(W * 0.6, H * 0.9, W * 0.3, H * 0.86, 0, H * 0.92); cr.close_path(); fill_ol(cr, '#8c8c86', 5)
    cols = ['#f2e6c9', '#e8d2b0', '#f6efe0', '#dcc8a5', '#efe1c0']
    for i in range(int(W / 260) + 1):
        x0 = 40 + i * 260; y0 = H * (0.72 + 0.01 * (i % 2)); w_, h_ = 170, 120
        cr.rectangle(x0, y0 - h_, w_, h_); fill_ol(cr, cols[i % 5])
        cr.move_to(x0 - 20, y0 - h_); cr.line_to(x0 + w_ / 2, y0 - h_ - 90); cr.line_to(x0 + w_ + 20, y0 - h_); cr.close_path(); fill_ol(cr, '#9a4a35')
        cr.rectangle(x0 + 30, y0 - h_ + 30, 40, 40); fill_ol(cr, '#6f8ca0', 4); cr.rectangle(x0 + 100, y0 - 70, 40, 70); fill_ol(cr, '#7a5230', 4)
    cx = W * 0.62                                                   # church
    cr.rectangle(cx, H * 0.5, 110, H * 0.22); fill_ol(cr, '#f4f1e8'); cr.move_to(cx - 10, H * 0.5); cr.line_to(cx + 55, H * 0.4); cr.line_to(cx + 120, H * 0.5); cr.close_path(); fill_ol(cr, '#5e6b75')
    cr.rectangle(cx + 50, H * 0.355, 10, 50); cr.set_source_rgb(*OUT); cr.fill()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.18, 0.55 * night); cr.fill()


def bg_garage(cr, t, night=0.0):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#b9b4a6')); cr.fill()
    for k in range(0, int(W), 300): cr.rectangle(k, 0, 18, H * 0.72); cr.set_source_rgba(0, 0, 0, 0.08); cr.fill()
    cr.rectangle(W * 0.05, H * 0.15, W * 0.35, H * 0.2); fill_ol(cr, '#7d6f5c', 8)                    # tool wall
    for i in range(7):
        x = W * 0.07 + i * W * 0.045; cr.move_to(x, H * 0.18); cr.line_to(x, H * 0.3); cr.set_source_rgba(*hx('#c8ccd0')); cr.set_line_width(14); cr.stroke()
    cr.rectangle(W * 0.6, H * 0.12, W * 0.3, H * 0.12); fill_ol(cr, '#d6a52a', 6)
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(70)
    cr.move_to(W * 0.63, H * 0.2); cr.set_source_rgb(*OUT); cr.show_text('AUTOSERVIS')
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#6e6a63')); cr.fill()
    for k in range(5): ell(cr, W * (0.15 + k * 0.2), H * 0.85, 90, 18); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.18, 0.5 * night); cr.fill()


def bg_forest(cr, t, night=0.0):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#cfe0d8')); cr.fill()
    import random as _r
    R = _r.Random(3)
    for layer, (col, sc_) in enumerate([('#5d8a6a', 0.7), ('#3f6e4c', 1.0), ('#2c5238', 1.3)]):
        for i in range(int(W / 120) + 2):
            x = i * 120 + R.uniform(-40, 40); base = H * (0.6 + layer * 0.06); h_ = R.uniform(300, 480) * sc_
            cr.move_to(x, base - h_); cr.line_to(x - 70 * sc_, base); cr.line_to(x + 70 * sc_, base); cr.close_path(); fill_ol(cr, col, 4)
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#6b5a3c')); cr.fill()
    for i in range(4):                                                # cut logs
        x = W * (0.15 + i * 0.22); cr.rectangle(x, H * 0.76, 220, 60); fill_ol(cr, '#a0703f', 5); ell(cr, x + 220, H * 0.79, 22, 30); fill_ol(cr, '#d9b27a', 5)
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.18, 0.55 * night); cr.fill()


def bg_gym(cr, t, night=0.0):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#e5d9c3')); cr.fill()
    cr.rectangle(W * 0.05, H * 0.15, W * 0.5, H * 0.35); fill_ol(cr, '#bcd3df', 8)                     # mirror
    cr.move_to(W * 0.1, H * 0.45); cr.line_to(W * 0.25, H * 0.18); cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(14); cr.stroke()
    cr.rectangle(W * 0.62, H * 0.4, W * 0.32, H * 0.2); fill_ol(cr, '#4b4b52', 6)                      # solarium bed
    cr.rectangle(W * 0.64, H * 0.43, W * 0.28, H * 0.05); cr.set_source_rgba(0.6, 0.5, 1.0, 0.9); cr.fill()
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(64)
    cr.move_to(W * 0.64, H * 0.36); cr.set_source_rgba(*hx('#c0392b')); cr.show_text('SOLÁRIUM')
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#3d3d44')); cr.fill()
    for i in range(3):                                                # dumbbells
        x = W * (0.1 + i * 0.12); cr.rectangle(x, H * 0.8, 120, 16); fill_ol(cr, '#888888', 4)
        for dx in (0, 100): cr.rectangle(x + dx - 6, H * 0.77, 32, 70); fill_ol(cr, '#222222', 4)


def bg_office(cr, t, night=0.0):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#d9cdb3')); cr.fill()
    cr.rectangle(W * 0.6, H * 0.12, W * 0.3, H * 0.25); fill_ol(cr, '#9ec1d8', 8)
    for i in range(4): cr.rectangle(W * 0.06 + i * W * 0.1, H * 0.2, W * 0.07, H * 0.3); fill_ol(cr, ['#7a5a3a', '#5a4a3a', '#7a5a3a', '#5a4a3a'][i], 5)
    cr.rectangle(W * 0.2, H * 0.58, W * 0.6, H * 0.06); fill_ol(cr, '#6b4428', 8)                     # desk
    for i in range(3): cr.rectangle(W * (0.3 + i * 0.12), H * 0.555, W * 0.08, H * 0.025); fill_ol(cr, '#f4f1e8', 4)
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#5a4636')); cr.fill()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.18, 0.5 * night); cr.fill()


def bg_road(cr, t, night=1.0):
    """an empty road at night, street lamps"""
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#141a33')); cr.fill()
    for i in range(40): cr.arc((i * 137) % W, (i * 89) % (H * 0.5), 3, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.6); cr.fill()
    cr.move_to(0, H * 0.6); cr.line_to(W, H * 0.6); cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.set_source_rgba(*hx('#22262e')); cr.fill()
    cr.rectangle(0, H * 0.6, W, H * 0.12); cr.set_source_rgba(*hx('#1c3a24')); cr.fill()
    for i in range(0, int(W), 220): cr.rectangle(i, H * 0.85, 120, 14); cr.set_source_rgba(0.9, 0.9, 0.8, 0.7); cr.fill()
    for i in range(3):
        x = W * (0.2 + i * 0.3); cr.rectangle(x, H * 0.3, 14, H * 0.42); cr.set_source_rgb(0.1, 0.1, 0.1); cr.fill()
        g = cairo.RadialGradient(x, H * 0.31, 0, x, H * 0.31, 260); g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.5); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
        cr.arc(x, H * 0.31, 260, 0, 2 * math.pi); cr.set_source(g); cr.fill()


def recorder(cr, x, y, s=1.0, **k):
    """a 1980s tape recorder (magnetofón)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-170, -120, 340, 120); fill_ol(cr, '#3a3a40'); cr.rectangle(-150, -100, 300, 50); fill_ol(cr, '#26262b', 4)
    for dx in (-80, 80): cr.arc(dx, -75, 20, 0, 2 * math.pi); fill_ol(cr, '#c8c8c8', 4)
    cr.move_to(-120, -120); cr.curve_to(-100, -180, 100, -180, 120, -120); cr.set_source_rgb(*OUT); cr.set_line_width(10); cr.stroke()
    cr.restore()


SETS.update({'village': bg_village, 'garage': bg_garage, 'forest': bg_forest, 'gym': bg_gym, 'office': bg_office, 'road': bg_road})
PROPS.update({'recorder': recorder})


def linecard(cr, x, y, s=1.0, mark=None, **k):
    """Asch experiment card: one line on the left, three lines A B C on the right; mark = 'A'/'B'/'C' circles an answer"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-430, -300, 860, 420); fill_ol(cr, '#f6f2e6', 8)
    cr.move_to(-30, -280); cr.line_to(-30, 100); cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(4); cr.stroke()
    def ln(xx, h): cr.rectangle(xx - 10, 60 - h, 20, h); cr.set_source_rgb(*OUT); cr.fill()
    ln(-230, 230)
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(56)
    for i, (lab, h) in enumerate((('A', 150), ('B', 230), ('C', 300))):
        xx = 80 + i * 120; ln(xx, h); cr.move_to(xx - 18, 110); cr.set_source_rgb(*OUT); cr.show_text(lab)
        if mark == lab:
            cr.arc(xx, 90, 48, 0, 2 * math.pi); cr.set_source_rgb(0.85, 0.1, 0.1); cr.set_line_width(8); cr.stroke()
    cr.restore()


def bubble_txt(cr, x, y, s=1.0, text='', **k):
    """a speech bubble with one short word (an answer said out loud)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(80)
    e = cr.text_extents(text); w = e[2] + 80
    cr.rectangle(-w / 2, -150, w, 130); fill_ol(cr, '#ffffff', 6)
    cr.move_to(-20, -22); cr.line_to(0, 20); cr.line_to(20, -22); cr.close_path(); fill_ol(cr, '#ffffff', 6)
    cr.rectangle(-w / 2 + 3, -28, w - 6, 10); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.move_to(-e[2] / 2 - e[0], -60); cr.set_source_rgb(*OUT); cr.show_text(text)
    cr.restore()


def bg_classroom(cr, t, night=0.0):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#e3dccb')); cr.fill()
    cr.rectangle(W * 0.06, H * 0.12, W * 0.88, H * 0.3); fill_ol(cr, '#2f4a3c', 10)                    # blackboard
    for i in range(5): cr.move_to(W * (0.12 + i * 0.15), H * (0.2 + 0.03 * (i % 2))); cr.line_to(W * (0.2 + i * 0.15), H * (0.2 + 0.03 * (i % 2))); cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(6); cr.stroke()
    cr.rectangle(0, H * 0.72, W, H); cr.set_source_rgba(*hx('#8a6a48')); cr.fill()
    cr.rectangle(0, H * 0.66, W, H * 0.07); fill_ol(cr, '#6b4a2c', 8)                                   # long table
SETS['classroom'] = bg_classroom
PROPS.update({'linecard': linecard, 'bubble_txt': bubble_txt})


def treat(cr, x, y, s=1.0, n=1, gone=0, **k):
    """a plate with n marshmallows (gone = how many are already eaten)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ell(cr, 0, 0, 150, 34); fill_ol(cr, '#f4f4f4', 6)
    for i in range(int(n) - int(gone)):
        dx = (i - (int(n) - int(gone) - 1) / 2) * 90
        cr.rectangle(dx - 36, -78, 72, 70); fill_ol(cr, '#fffaf0', 6); ell(cr, dx, -78, 36, 12); fill_ol(cr, '#ffffff', 5)
    cr.restore()


def clock(cr, x, y, s=1.0, m=0.0, **k):
    """a wall clock; m = minutes passed (the minute hand moves)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.arc(0, 0, 90, 0, 2 * math.pi); fill_ol(cr, '#ffffff', 8)
    for i in range(12): a = i * math.pi / 6; cr.move_to(70 * math.sin(a), -70 * math.cos(a)); cr.line_to(80 * math.sin(a), -80 * math.cos(a)); cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
    a = m / 60 * 2 * math.pi; cr.move_to(0, 0); cr.line_to(68 * math.sin(a), -68 * math.cos(a)); cr.set_line_width(7); cr.stroke()
    cr.move_to(0, 0); cr.line_to(0, -40); cr.set_line_width(9); cr.stroke()
    cr.restore()


def doorway(cr, x, y, s=1.0, **k):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-170, -560, 340, 560); fill_ol(cr, '#7a5a3a', 8); cr.rectangle(-130, -520, 260, 520); fill_ol(cr, '#4a3420', 6)
    cr.rectangle(-200, -600, 400, 50); fill_ol(cr, '#9a7a5a', 6)
    cr.restore()
PROPS.update({'treat': treat, 'clock': clock, 'doorway': doorway})


# ------------------------------------------------------------------ fable props (owner 2026-12-21: Kennwerte = invented stories that lead to a reflection)
def fence(cr, x, y, s=1.0, nails=0, holes=0, **k):
    """a wooden fence; nails = hammered nails, holes = nail holes left after pulling them out"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-520, -330, 1040, 40); fill_ol(cr, '#a8794a', 6); cr.rectangle(-520, -150, 1040, 40); fill_ol(cr, '#a8794a', 6)
    for i in range(7):
        px = -480 + i * 160; cr.move_to(px - 50, 0); cr.line_to(px - 50, -420); cr.line_to(px, -470); cr.line_to(px + 50, -420); cr.line_to(px + 50, 0); cr.close_path(); fill_ol(cr, '#c99a64', 6)
    import random as _r
    R = _r.Random(5); pts = [(R.uniform(-460, 460), R.uniform(-420, -60)) for _ in range(40)]
    for i, (px, py) in enumerate(pts[:int(holes)]):
        cr.arc(px, py, 7, 0, 2 * math.pi); cr.set_source_rgb(0.15, 0.1, 0.06); cr.fill()
    for i, (px, py) in enumerate(pts[:int(nails)]):
        cr.arc(px, py, 11, 0, 2 * math.pi); fill_ol(cr, '#9aa0a6', 4)
    cr.restore()


def hammer(cr, x, y, s=1.0, swing=0.0, **k):
    cr.save(); cr.translate(x, y); cr.rotate(-0.6 + 0.9 * swing); cr.scale(s, s)
    cr.rectangle(-12, -10, 24, 200); fill_ol(cr, '#8a5a2a', 5); cr.rectangle(-55, -40, 110, 45); fill_ol(cr, '#5f656b', 5)
    cr.restore()


def pot(cr, x, y, s=1.0, crack=False, leak=0.0, t=0.0, **k):
    """a clay water pot; crack + leak = drops falling"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-70, -180); cr.curve_to(-150, -140, -150, -20, -80, 0); cr.line_to(80, 0); cr.curve_to(150, -20, 150, -140, 70, -180); cr.close_path(); fill_ol(cr, '#c4693b', 6)
    cr.rectangle(-75, -200, 150, 30); fill_ol(cr, '#b25a30', 5)
    if crack:
        cr.move_to(40, -150); cr.line_to(70, -110); cr.line_to(55, -80); cr.line_to(90, -40); cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
        for i in range(4 if leak > 0 else 0):
            dy = ((leak * 900 + i * 70) % 260); ell(cr, 92, -40 + dy, 10, 16); cr.set_source_rgba(0.35, 0.6, 0.95, 0.9); cr.fill()
    cr.restore()


def flowers(cr, x, y, s=1.0, n=8, grow=1.0, **k):
    """a row of flowers along a path; grow 0..1"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cols = ['#e84a5f', '#f9c74f', '#9b5de5', '#f15bb5', '#ffffff']
    for i in range(int(n)):
        g = max(0.0, min(1.0, grow * n - i)); 
        if g <= 0: continue
        fx = -500 + i * 1000 / max(1, n - 1); h = 120 * g
        cr.move_to(fx, 0); cr.line_to(fx, -h); cr.set_source_rgba(*hx('#3f7a3a')); cr.set_line_width(8); cr.stroke()
        for a in range(5):
            ang = a * 2 * math.pi / 5; ell(cr, fx + 22 * math.cos(ang) * g, -h + 22 * math.sin(ang) * g, 16 * g, 16 * g); fill_ol(cr, cols[i % 5], 3)
        cr.arc(fx, -h, 10 * g, 0, 2 * math.pi); fill_ol(cr, '#f9a826', 3)
    cr.restore()


def yoke(cr, x, y, s=1.0, **k):
    """a pole over the shoulders"""
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.rectangle(-330, -10, 660, 22); fill_ol(cr, '#8a5a2a', 5); cr.restore()


def starfish(cr, x, y, s=1.0, rot=0.0, col='#f28c28', **k):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    for i in range(10):
        a = i * math.pi / 5 - math.pi / 2; r = 60 if i % 2 == 0 else 24
        (cr.move_to if i == 0 else cr.line_to)(r * math.cos(a), r * math.sin(a))
    cr.close_path(); fill_ol(cr, col, 5); cr.restore()


def bg_beach(cr, t, night=0.0):
    g = cairo.LinearGradient(0, 0, 0, H * 0.5); g.add_color_stop_rgba(0, *hx('#f6b26b')); g.add_color_stop_rgba(1, *hx('#fde2c0'))
    cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()
    cr.arc(W * 0.7, H * 0.36, 120, 0, 2 * math.pi); cr.set_source_rgba(1, 0.9, 0.6, 0.95); cr.fill()
    cr.rectangle(0, H * 0.42, W, H * 0.2); cr.set_source_rgba(*hx('#3d7ea6')); cr.fill()
    for i in range(6):
        yy = H * (0.47 + i * 0.025) + 6 * math.sin(t * 2 + i); cr.move_to(0, yy)
        for xx in range(0, int(W) + 40, 40): cr.line_to(xx, yy + 6 * math.sin(xx * 0.02 + t * 2 + i))
        cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(4); cr.stroke()
    cr.move_to(0, H * 0.62); 
    for xx in range(0, int(W) + 40, 40): cr.line_to(xx, H * 0.62 + 10 * math.sin(xx * 0.01 + t * 1.5))
    cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.set_source_rgba(*hx('#e9cf9a')); cr.fill()


SETS['beach'] = bg_beach
PROPS.update({'fence': fence, 'hammer': hammer, 'pot': pot, 'flowers': flowers, 'yoke': yoke, 'starfish': starfish})


def seed(cr, x, y, s=1.0, n=1, steam=0.0, t=0.0, **k):
    """n seeds on an open palm-sized cloth; steam 0..1 = wavy steam rising (cooked seeds, 'The empty pot')"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ell(cr, 0, 10, 150, 34); fill_ol(cr, '#e9dcc0', 6)
    for i in range(int(n)):
        dx = (i - (int(n) - 1) / 2) * 70
        ell(cr, dx, -14, 26, 38, 0.5); fill_ol(cr, '#8a5a2a', 5)
        ell(cr, dx - 8, -26, 7, 12, 0.5); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()
    if steam > 0:
        for j in range(3):
            sx = -60 + j * 60; cr.move_to(sx, -60)
            for q in range(1, 9): cr.line_to(sx + 18 * math.sin(q * 0.9 + t * 4 + j), -60 - q * 22)
            cr.set_source_rgba(1, 1, 1, 0.75 * steam); cr.set_line_width(9); cr.stroke()
    cr.restore()


PROPS['seed'] = seed


# ================================================================== fable animals 2 (owner 2026-12-22: "v bájkach vytvor také postavy, aké máme v príbehoch")
def _limb(cr, pts, w, col, lw=OL):
    """a thick rounded limb through pts: dark outline pass, then the colour (same ink look as the snake)"""
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for width, c in ((w + 2 * lw, None), (w, col)):
        cr.move_to(*pts[0])
        for p in pts[1:]: cr.line_to(*p)
        cr.set_line_width(width)
        if c is None: cr.set_source_rgb(*OUT)
        else: cr.set_source_rgba(*hx(SIL[0] or c))
        cr.stroke()
    cr.restore()


def _shade(cr, path, col='#000000', a=0.16, dy=0.0, clip_path=None):
    """one soft shade: path drawn darker inside the clip of clip_path"""
    cr.save(); clip_path(); cr.clip(); path(); cr.set_source_rgba(*(hx(col)[:3] + (a,))); cr.fill(); cr.restore()


# ------------------------------------------------------------------ horse
def _horse_mat(x, y, t, face=1, s=1.0, walk=0.0, gallop=0.0, rear=0.0, lie=0.0):
    m = cairo.Matrix(); m.translate(x, y); m.scale(face * s, s)
    bob = abs(math.sin(t * 11)) * 26 * gallop + abs(math.sin(t * 7)) * 6 * walk
    m.translate(0, -bob + 215 * ease(lie))
    if rear > 0: m.translate(-150, 0); m.rotate(-0.62 * ease(rear)); m.translate(150, 0)
    return m


def horse_back(x, y, t, face=1, s=1.0, walk=0.0, gallop=0.0, rear=0.0, lie=0.0, **k):
    """where a rider sits on the horse's back (world px) and the back's angle"""
    bx, by = _horse_mat(x, y, t, face, s, walk, gallop, rear, lie).transform_point(-10, -500)
    return bx, by, -0.62 * ease(rear) * face


def horse(cr, x, y, t, face=1, s=1.0, walk=0.0, gallop=0.0, rear=0.0, lie=0.0, mood='normal', look=None, blink=None, tear_=False,
          col='#a0623a', mane='#3b2419', muzzle=None, sock=None, blaze=False, **k):
    """side-view horse. walk / gallop 0..1 move the legs, rear 0..1 = up on the hind legs (front legs kick), lie 0..1 = lying down"""
    cr.save(); cr.transform(_horse_mat(x, y, t, face, s, walk, gallop, rear, lie))
    rr, lie_ = ease(rear), ease(lie)
    dark = tuple(max(0, c * 0.78) for c in hx(col)[:3]); darkc = '#%02x%02x%02x' % tuple(int(c * 255) for c in dark)
    muz = muzzle or ('#%02x%02x%02x' % tuple(int(min(1, c * 1.22 + 0.06) * 255) for c in hx(col)[:3]))

    def leg(hx_, ph, front, near):
        c = col if near else darkc
        if gallop > 0.01: sw = math.sin(t * 11 + ph) * 0.75 * gallop; kn = max(0, math.sin(t * 11 + ph + 1.2)) * 1.1 * gallop
        else: sw = math.sin(t * 7 + ph) * 0.38 * walk; kn = max(0, math.sin(t * 7 + ph + 1.0)) * 0.8 * walk
        if front and rr > 0:                                      # front legs up, pawing the air
            sw = lerp(sw, 1.0 + 0.35 * math.sin(t * 10 + ph), rr); kn = lerp(kn, 1.7 + 0.3 * math.sin(t * 10 + ph), rr)
        if lie_ > 0: sw = lerp(sw, 1.45, lie_); kn = lerp(kn, 2.85, lie_)
        top = (hx_, -360)                                         # sw > 0 = leg swings forward, kn folds the lower leg back
        kx, ky = top[0] + 170 * math.sin(sw), top[1] + 170 * math.cos(sw)
        a2 = sw - kn
        fx, fy = kx + 165 * math.sin(a2), ky + 165 * math.cos(a2)
        _limb(cr, [top, (kx, ky), (fx, fy)], 54, c)
        cr.save(); cr.translate(fx, fy); cr.rotate(-a2); cr.rectangle(-31, -6, 62, 32)
        fill_ol(cr, '#2a1d17', 5); cr.restore()
        if sock and near:
            cr.save(); cr.translate(fx, fy); cr.rotate(-a2); cr.rectangle(-24, -46, 48, 40); fill_ol(cr, sock, 4); cr.restore()

    # far legs (darker), tail
    leg(-140, 0.6, False, False); leg(165, math.pi + 0.6, True, False)
    sw_ = math.sin(t * 3) * 18; st = gallop; lo = max(lie_, rr * 0.8)
    ex_t, ey_t = lerp(lerp(-300, -560, st), -470, lo), lerp(lerp(-150, -360, st), -235, lo)
    cr.move_to(-235, -440); cr.curve_to(lerp(-330, -400, st), lerp(-400, -470, st) + sw_, lerp(-330, -520, st), lerp(lerp(-260, -420, st), -300, lo) + sw_, ex_t, ey_t + sw_)
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*OUT); cr.set_line_width(64 + 2 * OL); cr.stroke_preserve()
    cr.set_source_rgba(*hx(SIL[0] or mane)); cr.set_line_width(64); cr.stroke(); cr.restore()
    # neck
    def neck_p():
        cr.move_to(120, -455); cr.curve_to(170, -560, 230, -660, 285, -715); cr.line_to(385, -640)
        cr.curve_to(330, -560, 300, -460, 255, -350); cr.close_path()
    neck_p(); fill_ol(cr, col)
    # body
    def body_p(): ell(cr, 0, -385, 255, 122)
    body_p(); fill_ol(cr, col)
    _shade(cr, lambda: ell(cr, 0, -300, 270, 75), clip_path=body_p)
    cr.move_to(-60, -330); cr.curve_to(0, -300, 80, -300, 140, -335); cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(6); cr.stroke()
    # mane on the neck + forelock
    cr.move_to(300, -735)
    for i, (mx, my) in enumerate(((255, -700), (262, -650), (210, -640), (220, -585), (170, -575), (178, -515), (130, -505), (140, -455), (105, -470))):
        cr.line_to(mx + (6 * math.sin(t * 4 + i) if gallop else 0), my)
    cr.curve_to(150, -560, 215, -660, 300, -735); cr.close_path(); fill_ol(cr, mane)
    # near legs
    leg(-110, 0.0, False, True); leg(195, math.pi, True, True)
    # head
    cr.save(); cr.translate(345, -650); cr.rotate(0.62)
    cr.move_to(-95, -55); cr.curve_to(-30, -85, 80, -70, 125, -40); cr.curve_to(160, -15, 155, 45, 110, 55)
    cr.curve_to(40, 70, -60, 70, -100, 35); cr.curve_to(-125, 10, -120, -40, -95, -55); cr.close_path(); fill_ol(cr, col)
    ell(cr, 112, 6, 50, 46); fill_ol(cr, muz, 6)                                                 # muzzle
    ell(cr, 128, -12, 9, 6, 0.3); cr.set_source_rgb(*OUT); cr.fill()                            # nostril
    if blaze:
        cr.move_to(-40, -62); cr.curve_to(20, -70, 70, -50, 95, -30); cr.curve_to(60, -35, 10, -45, -40, -50); cr.close_path(); fill_ol(cr, '#f4efe6', 4)
    mo = 1 if mood in ('sad', 'scared') else 0
    cr.move_to(95, 38); cr.curve_to(115, 48 - 12 * mo, 135, 48 - 12 * mo, 150, 30); cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
    cr.restore()
    for ex_, a_ in ((290, -0.25), (318, 0.05)):                                                 # ears
        cr.save(); cr.translate(ex_, -722); cr.rotate(a_ + (0.5 if mood in ('sad', 'scared') else 0) * -1)
        cr.move_to(-20, 0); cr.curve_to(-22, -50, -6, -80, 2, -92); cr.curve_to(14, -70, 24, -40, 20, 0); cr.close_path(); fill_ol(cr, col, 6)
        cr.restore()
    cr.move_to(305, -742); cr.curve_to(330, -730, 352, -712, 360, -690); cr.curve_to(335, -700, 315, -712, 290, -715); cr.close_path(); fill_ol(cr, mane, 5)   # forelock
    bl = blink if blink is not None else ((t * 0.75 + x * 0.0013) % 3.6 < 0.12)
    lk = look if look is not None else (0.5, 0.0)
    cr.save(); cr.translate(318, -668); eye(cr, 0, 0, 34, lk, 'evil' if mood == 'evil' else mood if mood != 'scared' else 'normal', bl)
    if mood == 'scared':
        cr.arc(0, 0, 34, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill(); cr.arc(0, 0, 34, 0, 2 * math.pi); cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
        cr.arc(lk[0] * 10, lk[1] * 10, 9, 0, 2 * math.pi); cr.fill()
    if tear_: tear(cr, 4, 38 + (t * 60) % 40, 10)
    cr.restore()
    cr.restore()


# ------------------------------------------------------------------ scorpion
def scorpion(cr, x, y, t, face=1, s=1.0, walk=0.0, sting=0.0, mood='normal', look=None, blink=None, tear_=False, claw=0.0,
             col='#93391f', **k):
    """side-view scorpion: segmented tail curled over the back with a stinger; sting 0..1 = the tail strikes forward and down"""
    cr.save(); cr.translate(x, y); cr.scale(face * s, s)
    sg = ease(sting)
    cr.translate(40 * sg, 0); cr.rotate(0.12 * sg)
    dark = '#%02x%02x%02x' % tuple(int(c * 0.72 * 255) for c in hx(col)[:3])

    def legs(near):
        for i in range(4):
            bx = -120 + i * 62 + (10 if near else -14); ph = i * 1.7 + (0 if near else math.pi)
            sw = math.sin(t * 13 + ph) * 16 * walk; lift = max(0, math.sin(t * 13 + ph + 1.4)) * 14 * walk
            out_ = (i - 1.5) * (30 if near else 22)
            _limb(cr, [(bx, -56), (bx + out_ + sw * 0.5, -78 - lift), (bx + out_ * 1.9 + sw, -4 - lift)], 14 if near else 12, col if near else dark, 5)

    def claw_arm(near):
        c = col if near else dark; dy = 0 if near else -26; dx = 0 if near else -18
        op = 0.22 + 0.25 * claw + 0.12 * abs(math.sin(t * 3.5 + (0 if near else 1)))
        _limb(cr, [(115 + dx, -78 + dy), (178 + dx, -132 + dy), (236 + dx, -104 + dy)], 24, c, 6)
        cr.save(); cr.translate(268 + dx, -100 + dy)
        ell(cr, 0, 0, 50, 32, -0.15); fill_ol(cr, c, 6)                                             # hand
        cr.save(); cr.translate(30, -12); cr.rotate(-op)
        cr.move_to(0, -10); cr.curve_to(40, -30, 80, -20, 96, 6); cr.curve_to(70, -2, 40, 2, 0, 12); cr.close_path(); fill_ol(cr, c, 5); cr.restore()
        cr.save(); cr.translate(34, 10); cr.rotate(op * 0.5)
        cr.move_to(0, -8); cr.curve_to(36, -2, 70, 6, 88, 22); cr.curve_to(60, 22, 30, 18, 0, 10); cr.close_path(); fill_ol(cr, c, 5); cr.restore()
        cr.restore()

    legs(False); legs(True); claw_arm(False)
    # tail: a chain of segments from the back of the body
    a0, curl, L = lerp(-1.95, -1.25, sg), lerp(0.52, 0.42, sg), lerp(52, 118, sg)
    wig = 0.05 * math.sin(t * 2.2)
    pts = [(-200, -92)]; a = a0
    for i in range(6):
        px, py = pts[-1]; pts.append((px + L * math.cos(a), py + L * math.sin(a))); a += curl + wig
    for i in range(6):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; r = 30 - i * 2.2
        ell(cr, (x0 + x1) / 2, (y0 + y1) / 2, max(r, L * 0.58), r, math.atan2(y1 - y0, x1 - x0)); fill_ol(cr, col, 6)
    tx_, ty_ = pts[-1]; ta = a - curl
    cr.save(); cr.translate(tx_, ty_); cr.rotate(ta)
    ell(cr, 18, 0, 34, 24); fill_ol(cr, '#b4502c', 6)                                               # venom bulb
    cr.move_to(40, -14); cr.curve_to(70, -12, 92, 8, 96, 40); cr.curve_to(80, 20, 62, 10, 42, 12); cr.close_path(); fill_ol(cr, '#2a1a15', 5)  # stinger
    if sg > 0.6:
        cr.arc(98, 48 + (t * 80) % 30, 7, 0, 2 * math.pi); fill_ol(cr, '#b8e04a', 3)
    cr.restore()
    # abdomen segments (back to front) + head
    for i in range(5):
        cx_ = -185 + i * 46; r = 40 + i * 3
        ell(cr, cx_, -80, 38, r); fill_ol(cr, col, 6)
        cr.move_to(cx_ + 14, -80 - r * 0.8); cr.curve_to(cx_ + 22, -80, cx_ + 22, -80, cx_ + 14, -80 + r * 0.8); cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(5); cr.stroke()
    def head_p(): ell(cr, 70, -84, 92, 56)
    head_p(); fill_ol(cr, col)
    _shade(cr, lambda: ell(cr, 70, -40, 100, 30), clip_path=head_p)
    mo = -1 if mood in ('sad', 'scared') else (0.4 if mood == 'evil' else 1)
    cr.move_to(122, -62); cr.curve_to(135, -62 + 8 * mo, 148, -62 + 8 * mo, 158, -70); cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
    bl = blink if blink is not None else ((t * 0.85 + 0.6) % 3.4 < 0.12)
    lk = look if look is not None else (0.5, 0.0)
    for ex_, ey_, r in ((54, -146, 27), (104, -142, 31)):
        cr.save(); cr.translate(ex_, ey_); eye(cr, 0, 0, r, lk, mood, bl)
        if tear_ and ex_ > 80: tear(cr, 4, 34 + (t * 60) % 40, 9)
        cr.restore()
    claw_arm(True)
    cr.restore()


# ------------------------------------------------------------------ frog
def _frog_lift(t, s, swim, hop):
    return -260 * s * math.sin(math.pi * min(1, max(0, hop))) + 120 * s * ease(swim)


def frog_back(x, y, t, face=1, s=1.0, swim=0.0, hop=0.0, carry=0.0, **k):
    """where a rider sits on the frog's back (world px)"""
    return x - face * 55 * s, y + _frog_lift(t, s, swim, hop) - 228 * s + 3 * s * math.sin(t * 3), 0.0


def frog(cr, x, y, t, face=1, s=1.0, swim=0.0, hop=0.0, carry=0.0, mood='normal', look=None, blink=None, tear_=False, talk=0.0,
         col='#5fb54f', **k):
    """side-view frog with big eyes on top. swim 0..1 = legs kick, body lower (in water); hop 0..1 = in the air;
    carry 0..1 = a flat back where a rider sits (kern_story: actor key "on")"""
    cr.save(); cr.translate(x, y + _frog_lift(t, s, swim, hop)); cr.scale(face * s, s)
    sw = ease(swim); hp = math.sin(math.pi * min(1, max(0, hop))); cy_ = 3 * math.sin(t * 3)
    dark = '#%02x%02x%02x' % tuple(int(c * 0.74 * 255) for c in hx(col)[:3])
    kick = sw * (0.5 + 0.5 * math.sin(t * 6)) + hp

    def hind(near):
        c = col if near else dark; ox = 0 if near else 26
        th = lerp(0.0, 1.0, kick)                                     # 0 folded under, 1 stretched back
        hip = (-110 + ox, -70)
        knee = (lerp(-40, -230, th) + ox, lerp(-25, -40, th))
        foot = (lerp(-150, -390, th) + ox, lerp(-8, -30, th))
        _limb(cr, [hip, knee, foot], 46, c)
        cr.save(); cr.translate(*foot); cr.rotate(lerp(0, -0.25, th) + (math.pi if th < 0.5 else 0) * 0)
        for j in (-1, 0, 1):                                          # webbed toes
            cr.move_to(0, 0); cr.line_to(lerp(60, -70, th), 10 * j + 4); cr.line_to(lerp(70, -80, th), 10 * j + 14)
        cr.move_to(0, 0); cr.line_to(lerp(64, -74, th), -8); cr.line_to(lerp(64, -74, th), 26); cr.close_path(); fill_ol(cr, c, 5)
        cr.restore()

    def front(near):
        c = col if near else dark; ox = 0 if near else -22
        pad = sw * math.sin(t * 6 + (0 if near else 2))
        sh = (110 + ox, -80); hand = (lerp(135, 215, sw) + ox + 20 * pad, lerp(-4, -60, sw) + 12 * pad)
        _limb(cr, [sh, ((sh[0] + hand[0]) / 2 + 10, (sh[1] + hand[1]) / 2 + 8), hand], 26, c, 6)
        for j in (-1, 0, 1):
            cr.arc(hand[0] + 16 + j * 4, hand[1] + j * 12, 9, 0, 2 * math.pi); fill_ol(cr, c, 4)

    cr.translate(0, cy_)
    cr.rotate(0.12 * sw - 0.15 * hp)
    hind(False); front(False)
    fl = ease(carry)
    def body_p():
        cr.move_to(-175, -40)
        cr.curve_to(-205, lerp(-190, -205, fl), lerp(-90, -80, fl), lerp(-250, -232, fl), 70, -238)
        cr.curve_to(175, -232, 225, -175, 215, -125)
        cr.curve_to(205, -60, 140, -20, 60, -18); cr.curve_to(-40, -14, -140, -12, -175, -40); cr.close_path()
    body_p(); fill_ol(cr, col)
    _shade(cr, lambda: ell(cr, 40, -10, 230, 70), clip_path=body_p)
    cr.save(); body_p(); cr.clip(); ell(cr, 95, -38, 120, 46); cr.set_source_rgba(*hx(SIL[0] or '#d7ec9e')); cr.fill(); cr.restore()   # pale belly
    for sx_, sy_, r in ((-90, -165, 20), (-30, -195, 15), (-130, -110, 13), (10, -150, 11)):                                       # spots
        ell(cr, sx_, sy_, r * 1.2, r); cr.set_source_rgba(*hx(SIL[0] or dark)); cr.fill()
    m = talk * abs(math.sin(t * 13))
    if m > 0.08:
        cr.move_to(212, -118); cr.curve_to(170, -95 + 20 * m, 120, -100 + 26 * m, 80, -122); cr.curve_to(120, -112, 170, -112, 212, -118); fill_ol(cr, '#7a2430', 5)
    mo = -1 if mood in ('sad', 'scared') else (1 if mood in ('normal', 'happy') else 0)
    cr.move_to(214, -120); cr.curve_to(180, -110 + 8 * mo, 130, -108 + 10 * mo, 76, -126 + 4 * mo); cr.set_source_rgb(*OUT); cr.set_line_width(6); cr.stroke()
    ell(cr, 196, -168, 6, 4); cr.set_source_rgb(*OUT); cr.fill()                                                                    # nostril
    bl = blink if blink is not None else ((t * 0.7 + 1.7) % 3.5 < 0.13)
    lk = look if look is not None else (0.5, 0.0)
    for ex_, ey_, r, c in ((58, -262, 46, dark), (128, -256, 52, col)):                                                              # eyes on top
        cr.arc(ex_, ey_, r, 0, 2 * math.pi); fill_ol(cr, c)
        cr.save(); cr.translate(ex_ + 4, ey_ - 4); eye(cr, 0, 0, r * 0.72, lk, mood, bl)
        if tear_ and ex_ > 100: tear(cr, 6, r * 0.9 + (t * 60) % 40, 11)
        cr.restore()
    hind(True); front(True)
    cr.restore()


CHARS.update({'horse': horse, 'scorpion': scorpion, 'frog': frog})
BACK = {'horse': horse_back, 'frog': frog_back}           # rider anchors: kern_story actor key "on": <index of the host actor>


# ------------------------------------------------------------------ river (scorpion and frog)
RIVER = (0.20, 0.80)                                       # water between the two banks (fraction of W)
WATER_Y = 0.80                                             # water surface (fraction of H)


def _water_path(cr, yl, left=None, right=None):
    x0, x1 = (RIVER[0] if left is None else left) * W, (RIVER[1] if right is None else right) * W
    cr.move_to(x0, yl); cr.line_to(x1, yl); cr.curve_to(x1 + 10, yl + 120, x1 - 40, H - 80, x1 - 70, H + 10)
    cr.line_to(x0 + 70, H + 10); cr.curve_to(x0 + 40, H - 80, x0 - 10, yl + 120, x0, yl); cr.close_path()


def bg_river(cr, t, sun=1.0, night=0.0, left=None, right=None):
    """a calm river between two banks, seen from the side (cross-section): left bank, water, right bank; sunset sky of bg_desert.
    left / right = where the water starts and ends (fraction of W; e.g. left 0.55 = a wide left bank for scenes on the shore)"""
    left = RIVER[0] if left is None else left; right = RIVER[1] if right is None else right
    bg_desert(cr, t, sun, 0.0)
    yl = H * WATER_Y
    g = cairo.LinearGradient(0, yl, 0, H); g.add_color_stop_rgba(0, *hx('#4a8fb8')); g.add_color_stop_rgba(1, *hx('#24506e'))
    _water_path(cr, yl, left, right); cr.set_source(g); cr.fill()
    for k_ in range(9):                                                         # slow light streaks under the surface
        xx = W * (left + 0.05 + (right - left - 0.1) * ((k_ * 0.37) % 1)) + 20 * math.sin(t * 0.8 + k_); yy = yl + 40 + (k_ * 61) % int(H * 0.17)
        cr.move_to(xx, yy); cr.line_to(xx + 70, yy); cr.set_source_rgba(1, 1, 1, 0.12); cr.set_line_width(5); cr.stroke()
    for side in (-1, 1):                                                        # the banks
        xe = left * W if side < 0 else right * W; xo = -60 if side < 0 else W + 60
        cr.move_to(xo, H * 0.755); cr.line_to(xe - side * 60, H * 0.755)
        cr.curve_to(xe - side * 15, H * 0.758, xe, yl - 10, xe, yl); cr.curve_to(xe - side * 10, yl + 120, xe + side * 40, H - 80, xe + side * 70, H + 10)
        cr.line_to(xo, H + 10); cr.close_path()
        g = cairo.LinearGradient(0, H * 0.75, 0, H); g.add_color_stop_rgba(0, *hx('#7a4a32')); g.add_color_stop_rgba(1, *hx('#3f2620'))
        cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*OUT); cr.set_line_width(OL); cr.stroke()
        cr.move_to(xo, H * 0.755); cr.line_to(xe - side * 60, H * 0.755); cr.set_source_rgba(*hx('#5f8f45')); cr.set_line_width(16); cr.stroke()   # grass edge
        for j in range(5):                                                      # reeds at the water's edge
            rx = xe - side * (20 + j * 26); hgt = 120 + (j * 37) % 70
            cr.move_to(rx, H * 0.757); cr.curve_to(rx, H * 0.757 - hgt * 0.5, rx + side * 10 + 8 * math.sin(t * 1.5 + j), H * 0.757 - hgt * 0.8, rx + side * 18 + 10 * math.sin(t * 1.5 + j), H * 0.757 - hgt)
            cr.set_source_rgb(*OUT); cr.set_line_width(13); cr.stroke_preserve(); cr.set_source_rgba(*hx('#6e9a3c')); cr.set_line_width(7); cr.stroke()
            if j % 2 == 0:
                ell(cr, rx + side * 18 + 10 * math.sin(t * 1.5 + j), H * 0.757 - hgt + 10, 9, 24); fill_ol(cr, '#7a4a2a', 4)
        for j in range(6):                                                      # pebbles in the bank
            ell(cr, (xo + xe) / 2 + ((j * 97) % 200 - 100) * (1 if side > 0 else -1), H * (0.8 + 0.03 * j), 10 + j % 3 * 3, 6); cr.set_source_rgba(0.2, 0.12, 0.1, 0.55); cr.fill()
    cr.move_to(left * W, yl); cr.line_to(right * W, yl); cr.set_source_rgba(*hx('#bfe3f2')); cr.set_line_width(8); cr.stroke()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.08, 0.05, 0.2, 0.55 * night); cr.fill()


def water(cr, x, y, s=1.0, a=0.62, rip=None, t=0.0, left=None, right=None, **k):
    """the river's water in FRONT of the actors (put it in props with "front": true): whatever is below the surface looks
    under water. rip = x (fraction of W) of a swimmer: rings on the surface there; left / right as in bg_river (use the same values)"""
    yl = H * WATER_Y; left = RIVER[0] if left is None else left; right = RIVER[1] if right is None else right
    cr.save(); _water_path(cr, yl, left, right); cr.clip()
    g = cairo.LinearGradient(0, yl, 0, H); g.add_color_stop_rgba(0, *(hx('#3f86b2')[:3] + (a * 0.85,))); g.add_color_stop_rgba(1, *(hx('#1d4560')[:3] + (min(1, a * 1.3),)))
    cr.rectangle(0, yl, W, H); cr.set_source(g); cr.fill()
    cr.restore()
    for k_ in range(4):
        xx = W * (left + 0.06 + (right - left - 0.2) * k_ / 3) + 30 * math.sin(k_ * 2.0 + y * 0.01); cr.move_to(xx, yl + 26 + 14 * (k_ % 2)); cr.line_to(xx + 80, yl + 26 + 14 * (k_ % 2))
        cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(5); cr.stroke()
    for rx in ([rip] if isinstance(rip, (int, float)) else (rip or [])):
        for j in range(2):
            ell(cr, rx * W, yl + 4, 150 + j * 70, 16 + j * 6); cr.set_source_rgba(1, 1, 1, 0.55 - j * 0.2); cr.set_line_width(6); cr.stroke()
    cr.move_to(left * W, yl); cr.line_to(right * W, yl); cr.set_source_rgba(*hx('#d6f0fa')); cr.set_line_width(7); cr.stroke()


SETS['river'] = bg_river
PROPS['water'] = water


# ------------------------------------------------------------------ lab animals (owner 2026-12-23: Kennwerte experiments, monkeys + rats/mice)
def _item(cr, kind, s=1.0):
    """a small food item / token drawn at the origin (held in a hand, in a bowl or on the floor)"""
    if kind == 'cucumber':
        cr.save(); cr.rotate(-0.35); ell(cr, 0, 0, 62 * s, 20 * s); fill_ol(cr, '#4f9a3e', 5)
        for j in range(-2, 3): ell(cr, j * 22 * s, -4 * s, 4 * s, 3 * s); cr.set_source_rgba(*hx('#9fd07a')); cr.fill()
        cr.restore()
    elif kind == 'grape':
        for j, (gx, gy) in enumerate(((-16, -14), (0, -16), (16, -14), (-8, 0), (8, 0), (0, 15))):
            cr.arc(gx * s, gy * s, 11 * s, 0, 2 * math.pi); fill_ol(cr, '#7b3fa0', 4)
            cr.arc(gx * s - 3 * s, gy * s - 4 * s, 3 * s, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.55); cr.fill()
        cr.move_to(0, -30 * s); cr.line_to(4 * s, -44 * s); cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
    elif kind == 'stone':
        ell(cr, 0, 0, 20 * s, 14 * s); fill_ol(cr, '#9a958c', 4)
    elif kind == 'banana':
        cr.move_to(-50 * s, -10 * s); cr.curve_to(-20 * s, 30 * s, 30 * s, 30 * s, 55 * s, -15 * s); cr.curve_to(30 * s, 5 * s, -15 * s, 8 * s, -50 * s, -10 * s); fill_ol(cr, '#f3cf3a', 5)
    elif kind == 'pellet':
        ell(cr, 0, 0, 12 * s, 9 * s); fill_ol(cr, '#c49a5a', 3)


def monkey(cr, x, y, t, face=1, s=1.0, arm='rest', reach=0.0, throw=0.0, bang=0.0, eat=0.0, hold=None, mood='normal', look=None,
           blink=None, tear_=False, talk=0.0, jump=0.0, **k):
    """a sitting capuchin monkey (side view, facing right when face=1). arm: rest / reach (0..1 toward the front) / throw (0..1 the
    arm swings forward and the held item flies) / bang (0..1 hits the floor, repeated) / eat (0..1 hand to the mouth). hold = item
    in the front hand: cucumber, grape, stone, banana. jump 0..1 = bounces up (anger)"""
    cr.save(); cr.translate(x, y - 120 * s * math.sin(math.pi * min(1, max(0, jump))) * (0.5 + 0.5 * abs(math.sin(t * 9)))); cr.scale(face * s, s)
    br, fc, dk = '#7a4b2a', '#f0d2a8', '#4e2e19'
    breath = 4 * math.sin(t * 2.4)
    cr.move_to(-95, -40); cr.curve_to(-230, -30, -250, -200, -170, -260); cr.curve_to(-140, -280, -120, -250, -140, -235)   # tail
    cr.set_source_rgb(*OUT); cr.set_line_width(30); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*hx(SIL[0] or br)); cr.set_line_width(18); cr.stroke(); cr.set_line_cap(cairo.LINE_CAP_BUTT)
    _limb(cr, [(-70, -70), (-10, -40), (-30, -6)], 46, dk)                                       # back leg (folded)
    ell(cr, -20, -150 - breath, 105, 125, -0.15); fill_ol(cr, br)                                # body
    ell(cr, 15, -120 - breath, 55, 80, -0.2); cr.set_source_rgba(*hx(SIL[0] or '#b07a4c')); cr.fill()   # chest
    _limb(cr, [(-10, -60), (60, -40), (55, -8)], 46, br)                                         # front leg
    ell(cr, 75, -8, 34, 14); fill_ol(cr, dk, 5)
    # front arm: shoulder -> elbow -> hand, poses blended
    sh = (40, -215 - breath)
    rch, thr, bg, et = ease(reach), throw, bang, ease(eat)
    sw = math.sin(math.pi * min(1, max(0, thr)))                                                  # throw: back, then forward
    ang = -1.2 * sw if thr < 0.5 else lerp(-1.2, 1.4, min(1, (thr - 0.5) * 2.5))
    hand = (lerp(95, 230, rch), lerp(-60, -190, rch))
    if bg > 0: hand = (110, -20 - 70 * abs(math.sin(t * 11)))
    if et > 0: hand = (lerp(hand[0], 125, et), lerp(hand[1], -300, et))
    if thr > 0:
        r = 150; hand = (sh[0] + r * math.sin(ang + 1.6), sh[1] - r * math.cos(ang + 1.6) * 0.8)
    elbow = ((sh[0] + hand[0]) / 2 - 20, (sh[1] + hand[1]) / 2 + 30)
    _limb(cr, [sh, elbow, hand], 36, br)
    cr.arc(hand[0], hand[1], 20, 0, 2 * math.pi); fill_ol(cr, dk, 5)
    if hold and not (thr > 0.62):
        cr.save(); cr.translate(hand[0] + 10, hand[1] - 8); _item(cr, hold, 0.9); cr.restore()
    # head: dark cap, cream face, small ears
    hx_, hy_ = 95, -305 - breath
    ell(cr, hx_ - 40, hy_ + 5, 26, 30); fill_ol(cr, fc, 5)                                        # ear
    ell(cr, hx_, hy_, 82, 76); fill_ol(cr, br)
    cr.save(); ell(cr, hx_, hy_, 82, 76); cr.clip(); ell(cr, hx_ - 10, hy_ - 70, 90, 50); cr.set_source_rgba(*hx(SIL[0] or '#2a1a10')); cr.fill(); cr.restore()   # cap
    ell(cr, hx_ + 26, hy_ + 18, 60, 52); fill_ol(cr, fc, 5)                                       # face
    ell(cr, hx_ + 60, hy_ + 36, 30, 22); fill_ol(cr, '#e9bf8e', 4)                               # muzzle
    m = max(talk * abs(math.sin(t * 13)), 0.9 if mood == 'angry' else 0, et * abs(math.sin(t * 10)) * 0.6)
    if m > 0.1:
        ell(cr, hx_ + 66, hy_ + 50, 14, 6 + 12 * m); fill_ol(cr, '#7a2430', 4)
        if mood == 'angry':
            cr.rectangle(hx_ + 56, hy_ + 40, 20, 6); cr.set_source_rgb(1, 1, 1); cr.fill()
    else:
        mo = -1 if mood in ('sad', 'scared') else (1 if mood in ('happy',) else 0)
        cr.move_to(hx_ + 52, hy_ + 52 - 2 * mo); cr.curve_to(hx_ + 62, hy_ + 52 + 6 * mo, hx_ + 72, hy_ + 52 + 6 * mo, hx_ + 82, hy_ + 50 - 2 * mo)
        cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
    bl = blink if blink is not None else ((t * 0.9 + 0.4) % 3.1 < 0.12)
    lk = look if look is not None else (0.5, 0.0)
    cr.save(); cr.translate(hx_ + 40, hy_ + 6); eye(cr, 0, 0, 19, lk, mood, bl)
    if tear_: tear(cr, 4, 30 + (t * 60) % 40, 8)
    cr.restore()
    cr.restore()


def rodent(cr, x, y, t, face=1, s=1.0, col='#9a9aa2', walk=0.0, sniff=1.0, lie=0.0, groom=0.0, mood='normal', look=None, blink=None,
           tear_=False, bite=0.0, **k):
    """a rat / mouse in side view (s ~0.5 for a mouse). walk = scurry, groom = cleans its face (the 'beautiful ones'), lie = lies on
    its side, bite = lunges forward"""
    cr.save(); cr.translate(x + face * 40 * s * math.sin(math.pi * min(1, max(0, bite))), y)
    if lie > 0: cr.translate(0, -6 * lie); cr.rotate(-face * 0.25 * ease(lie))
    cr.scale(face * s, s)
    bob = abs(math.sin(t * 16)) * 6 * walk
    cr.move_to(-150, -40); cr.curve_to(-260, -30, -300, -10, -360, -40)                          # tail
    cr.set_source_rgb(*OUT); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*hx(SIL[0] or '#e7a6ad')); cr.set_line_width(9); cr.stroke(); cr.set_line_cap(cairo.LINE_CAP_BUTT)
    for lx, ph in ((-90, 0), (60, math.pi)):                                                      # feet
        kk = math.sin(t * 16 + ph) * walk
        ell(cr, lx + 16 * kk, -8, 26, 10); fill_ol(cr, '#e7a6ad', 4)
    cr.translate(0, -bob)
    if groom > 0: cr.rotate(-0.35 * ease(groom))
    def body_p():
        cr.move_to(-160, -40); cr.curve_to(-170, -150, -40, -175, 60, -140); cr.curve_to(140, -115, 175, -80, 185, -55)   # body + head
        cr.curve_to(150, -30, 60, -20, -20, -18); cr.curve_to(-100, -16, -155, -20, -160, -40); cr.close_path()
    body_p(); fill_ol(cr, col)
    _shade(cr, lambda: ell(cr, -20, -20, 170, 40), clip_path=body_p)
    ell(cr, 70, -150, 34, 38); fill_ol(cr, col); ell(cr, 70, -150, 20, 24); cr.set_source_rgba(*hx(SIL[0] or '#e7a6ad')); cr.fill()   # ear
    sn = sniff * math.sin(t * 20) * 3
    cr.arc(188 + sn, -58, 11, 0, 2 * math.pi); fill_ol(cr, '#e07a87', 4)                          # nose
    for j in (-1, 0, 1):                                                                            # whiskers
        cr.move_to(170, -60); cr.line_to(235 + sn, -60 + 16 * j); cr.set_source_rgba(0.15, 0.1, 0.1, 0.7); cr.set_line_width(3); cr.stroke()
    if groom > 0:
        hy = -70 - 25 * abs(math.sin(t * 9)); ell(cr, 150, hy, 18, 12); fill_ol(cr, '#e7a6ad', 4)
    bl = blink if blink is not None else ((t * 0.8 + 2.1) % 2.9 < 0.12) or lie > 0.7
    lk = look if look is not None else (0.5, 0.0)
    cr.save(); cr.translate(125, -95); eye(cr, 0, 0, 15, lk, mood, bl)
    if tear_: tear(cr, 4, 24 + (t * 60) % 30, 7)
    cr.restore()
    cr.restore()


def cage(cr, x, y, s=1.0, w=1.0, h=1.0, door=0.0, t=0.0, **k):
    """wire cage (put it in props with "front": true so the bars are drawn over the animals). x, y = bottom centre"""
    cw, ch = 360 * s * w, 420 * s * h
    cr.rectangle(x - cw, y - 10 * s, 2 * cw, 20 * s); fill_ol(cr, '#8c8f96', 5)                  # tray
    n = int(14 * w)
    for j in range(n + 1):
        xx = x - cw + 2 * cw * j / n
        if door > 0 and abs(xx - x) < cw * 0.25: continue
        cr.move_to(xx, y - 10 * s); cr.line_to(xx, y - ch); cr.set_source_rgb(*OUT); cr.set_line_width(7 * s); cr.stroke_preserve()
        cr.set_source_rgba(*hx('#c9ccd2')); cr.set_line_width(3.5 * s); cr.stroke()
    for yy in (y - ch, y - ch * 0.5):
        cr.move_to(x - cw, yy); cr.line_to(x + cw, yy); cr.set_source_rgb(*OUT); cr.set_line_width(9 * s); cr.stroke_preserve()
        cr.set_source_rgba(*hx('#c9ccd2')); cr.set_line_width(5 * s); cr.stroke()


def hand(cr, x, y, s=1.0, side=1, hold=None, reach=1.0, sleeve='#f2f2f2', **k):
    """a scientist's arm: x, y = where the hand stops (fingertips); the arm comes from the left edge (side=1) or the right edge
    (side=-1); reach 0..1 slides it in (0 = out of the picture); hold = item in the hand"""
    cr.save(); cr.translate(x, y); cr.scale(side * s, s); cr.translate(-700 * (1 - ease(reach)), 0)
    cr.rectangle(-1400, -40, 1260, 80); fill_ol(cr, sleeve)
    cr.rectangle(-150, -30, 90, 60); fill_ol(cr, '#f1c7a5')
    ell(cr, -45, 0, 52, 40); fill_ol(cr, '#f1c7a5')
    ell(cr, -14, -32, 22, 12, 0.3); fill_ol(cr, '#f1c7a5', 5)
    if hold: cr.save(); cr.translate(5, -10); _item(cr, hold, 1.1); cr.restore()
    cr.restore()


def food(cr, x, y, s=1.0, kind='grape', n=1, **k):
    """an item (or a small pile) lying on the floor / table"""
    for j in range(max(1, int(n))):
        cr.save(); cr.translate(x + (j % 4 - 1.5) * 50 * s * (1 if n > 1 else 0), y - 12 * s - (j // 4) * 30 * s); _item(cr, kind, s); cr.restore()


def bowl(cr, x, y, s=1.0, kind='fruit', **k):
    """a bowl piled with fruit (the Kennwerte 'mísa ovocia')"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for j, (fx, fy, it) in enumerate(((-90, -95, 'grape'), (0, -120, 'banana'), (85, -95, 'grape'), (-40, -70, 'grape'), (45, -75, 'banana'))):
        cr.save(); cr.translate(fx, fy); _item(cr, it, 1.6); cr.restore()
    for ax, col in ((-110, '#e5373b'), (110, '#f28c28')):
        cr.arc(ax, -60, 36, 0, 2 * math.pi); fill_ol(cr, col, 5)
    cr.move_to(-190, -60); cr.curve_to(-170, 30, 170, 30, 190, -60); cr.close_path(); fill_ol(cr, '#d9e4ec')
    ell(cr, 0, -60, 190, 22); fill_ol(cr, '#eef4f8', 5)
    cr.restore()


def bg_lab(cr, t, night=0.0):
    """a clean research lab: pale green wall, tiles, a long steel table at y = 0.80 H (animals and cages stand on it)"""
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#cfe0d6')); cr.fill()
    for j in range(0, int(H * 0.62), 80):
        cr.move_to(0, j); cr.line_to(W, j); cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(3); cr.stroke()
    for j in range(0, W, 120):
        cr.move_to(j, 0); cr.line_to(j, H * 0.62); cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(3); cr.stroke()
    cr.rectangle(W * 0.08, H * 0.12, W * 0.3, H * 0.2); fill_ol(cr, '#a9c9de'); cr.rectangle(W * 0.6, H * 0.18, W * 0.3, H * 0.1); fill_ol(cr, '#f3f1ea')
    for j in range(5):
        cr.arc(W * (0.65 + j * 0.05), H * 0.23, 18, 0, 2 * math.pi); fill_ol(cr, ('#e5373b', '#5fb36b', '#6cc3f0', '#f2a33a', '#7b3fa0')[j], 4)
    cr.rectangle(0, H * 0.62, W, H * 0.38); cr.set_source_rgba(*hx('#8a9198')); cr.fill()
    cr.rectangle(0, H * 0.8, W, 26); fill_ol(cr, '#c4cad0')                                     # table top edge
    cr.rectangle(0, H * 0.8 + 26, W, H); cr.set_source_rgba(*hx('#5d646b')); cr.fill()
    light = cairo.RadialGradient(W * 0.5, H * 0.2, 0, W * 0.5, H * 0.2, W * 0.9)
    light.add_color_stop_rgba(0, 1, 1, 1, 0.18); light.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    cr.rectangle(0, 0, W, H); cr.set_source(light); cr.fill()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.15, 0.6 * night); cr.fill()


def bg_enclosure(cr, t, night=0.0, crowd=0.0):
    """Calhoun's 'mouse utopia': a big square pen, walls with nest boxes, food hoppers; crowd 0..1 = dirty, packed floor"""
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#3a4250')); cr.fill()
    cr.rectangle(W * 0.04, H * 0.18, W * 0.92, H * 0.56); fill_ol(cr, '#d9cfb8')
    for r in range(4):
        for c in range(6):
            bx, by = W * (0.08 + c * 0.145), H * (0.22 + r * 0.11)
            cr.rectangle(bx, by, W * 0.1, H * 0.07); fill_ol(cr, '#b59f78', 5)
            cr.arc(bx + W * 0.05, by + H * 0.045, 16, math.pi, 0); cr.set_source_rgb(*OUT); cr.fill()
    cr.rectangle(0, H * 0.74, W, H); cr.set_source_rgba(*hx(lerp_col('#e9dfc6', '#9c8c6a', crowd))); cr.fill()
    for j in range(int(30 * crowd)):
        ell(cr, (j * 137) % W, H * (0.78 + (j * 31 % 20) / 100), 18, 6); cr.set_source_rgba(0.3, 0.22, 0.12, 0.5); cr.fill()
    if night > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.05, 0.15, 0.6 * night); cr.fill()


def lerp_col(a, b, u):
    ca, cb = hx(a), hx(b); return '#%02x%02x%02x' % tuple(int(255 * lerp(ca[i], cb[i], u)) for i in range(3))


CHARS.update({'monkey': monkey, 'rodent': rodent})
PROPS.update({'cage': cage, 'hand': hand, 'food': food, 'bowl': bowl})
SETS.update({'lab': bg_lab, 'enclosure': bg_enclosure})


# ------------------------------------------------------------------ fable 'Sand and stone' (2026-12-24)
def _fit_lines(cr, lines, maxw, size):
    cr.set_font_size(size)
    wmax = max(cr.text_extents(l)[2] for l in lines) if lines else 1
    if wmax > maxw: size *= maxw / wmax; cr.set_font_size(size)
    return size


def sandtext(cr, x, y, s=1.0, text='', reveal=1.0, erase=0.0, t=0.0, **k):
    """words written with a finger in smooth sand, (x, y) = centre on the ground; reveal 0..1 (written letter by letter, left to
    right), erase 0..1 (wind: the letters fade, sand grains and streaks blow away to the right); text lines split by '|'"""
    cr.save(); cr.translate(x, y)
    ell(cr, 0, 0, 470 * s, 120 * s); g = cairo.RadialGradient(0, 0, 0, 0, 0, 470 * s)
    g.add_color_stop_rgba(0, *hx('#d9a36e')); g.add_color_stop_rgba(0.75, *hx('#c48655')); g.add_color_stop_rgba(1, *hx('#a86d45', 0.0)); cr.set_source(g); cr.fill()
    lines = [l for l in str(text).split('|') if l]
    cr.select_font_face(CAP_FONT, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    size = _fit_lines(cr, lines, 860 * s, 112 * s); lh = size * 1.0
    total = sum(len(l) for l in lines); shown = int(round(total * max(0.0, min(1.0, reveal)))); a_ = 1.0 - max(0.0, min(1.0, erase))
    cr.save(); cr.scale(1, 0.72)
    y0 = -(len(lines) - 1) * lh / 2
    for i, l in enumerate(lines):
        part = l[:max(0, shown)]; shown -= len(l)
        if not part: continue
        ext = cr.text_extents(l); lx = -ext[2] / 2; ly = (y0 + i * lh) / 0.72 + size * 0.35
        dx = erase * erase * 260 * s
        cr.move_to(lx + dx + 3, ly + 4); cr.text_path(part); cr.set_source_rgba(1, 0.88, 0.68, 0.5 * a_); cr.fill()
        cr.move_to(lx + dx, ly); cr.text_path(part); cr.set_source_rgba(*hx('#5a3220', 0.92 * a_)); cr.fill()
    cr.restore()
    if erase > 0.01:
        for j in range(26):                                        # grains + wind streaks
            u = (t * 0.9 + j * 0.173) % 1.0; gx = -420 * s + 900 * s * u + erase * 120 * s; gy = -90 * s + (j * 37 % 180) * s - u * 60 * s
            cr.arc(gx, gy, (3 + j % 3 * 2) * s, 0, 2 * math.pi); cr.set_source_rgba(*hx('#e3b07a', min(1, erase * 1.6) * (1 - u))); cr.fill()
            if j % 4 == 0:
                cr.move_to(gx - 120 * s, gy - 40 * s); cr.line_to(gx + 60 * s, gy - 40 * s); cr.set_source_rgba(1, 0.95, 0.85, 0.35 * min(1, erase * 2) * (1 - u))
                cr.set_line_width(6 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()


def stone(cr, x, y, s=1.0, text='', carve=1.0, t=0.0, **k):
    """a big boulder with a flat face, (x, y) = bottom centre; carve 0..1 = the words appear letter by letter as if chiselled
    (a spark at the current letter); text lines split by '|'"""
    cr.save(); cr.translate(x, y)
    cr.move_to(-330 * s, 0); cr.curve_to(-360 * s, -170 * s, -300 * s, -380 * s, -120 * s, -420 * s); cr.curve_to(60 * s, -450 * s, 300 * s, -400 * s, 340 * s, -230 * s)
    cr.curve_to(370 * s, -110 * s, 350 * s, -30 * s, 320 * s, 0); cr.close_path(); fill_ol(cr, '#8d8f96')
    cr.move_to(-260 * s, -40 * s); cr.curve_to(-280 * s, -200 * s, -230 * s, -330 * s, -90 * s, -350 * s); cr.curve_to(80 * s, -370 * s, 250 * s, -330 * s, 270 * s, -190 * s)
    cr.curve_to(285 * s, -100 * s, 270 * s, -50 * s, 250 * s, -40 * s); cr.close_path(); cr.set_source_rgba(*hx('#a9abb1')); cr.fill()
    for (cx_, cy_, rr) in ((-200, -100, 30), (190, -300, 22), (230, -90, 26)):
        ell(cr, cx_ * s, cy_ * s, rr * s, rr * 0.5 * s); cr.set_source_rgba(0, 0, 0, 0.12); cr.fill()
    lines = [l for l in str(text).split('|') if l]
    cr.select_font_face(CAP_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = _fit_lines(cr, lines, 470 * s, 66 * s); lh = size * 1.15
    total = sum(len(l) for l in lines); shown = int(round(total * max(0.0, min(1.0, carve)))); y0 = -200 * s - (len(lines) - 1) * lh / 2
    spark = None
    for i, l in enumerate(lines):
        part = l[:max(0, shown)]; full = shown >= len(l); shown -= len(l)
        if not part: continue
        ext = cr.text_extents(l); lx = -ext[2] / 2; ly = y0 + i * lh + size * 0.35
        cr.move_to(lx + 2, ly + 3); cr.text_path(part); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()
        cr.move_to(lx, ly); cr.text_path(part); cr.set_source_rgba(*hx('#3b3d44')); cr.fill()
        if not full: spark = (lx + cr.text_extents(part)[4], ly - size * 0.3)
    if spark and 0 < carve < 1:
        for j in range(8):
            a = j * math.pi / 4 + t * 7; d = (14 + 10 * abs(math.sin(t * 13 + j))) * s
            cr.move_to(spark[0], spark[1]); cr.line_to(spark[0] + math.cos(a) * d, spark[1] + math.sin(a) * d)
            cr.set_source_rgba(1, 0.9, 0.5, 0.9); cr.set_line_width(4 * s); cr.stroke()
    cr.restore()


PROPS.update({'sandtext': sandtext, 'stone': stone})
