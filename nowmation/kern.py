"""kern: ONE fixed vector cartoon world for the parables (owner 2026-12-20: "sprav jednotný engine, ktorý bude fungovať stále").
Every character is drawn in code, so it looks exactly the same in every scene and every video (no AI pictures, no drift).
Style: thick dark outlines, flat colours with one soft shade, big white eyes, sunset desert / barn / pond sets.
Library (grows over time): snake, hen + props cactus, nest, blanket, pond, rock, icon bubble, counter.
Everything is a function draw_x(cr, t, **params); a scene is a list of such calls with keyframed params (see story.py)."""
import math
import cairocffi as cairo

W, H = 1080, 1920
OUT = (0.13, 0.10, 0.10)            # outline colour
OL = 7                              # outline width


def hx(c, a=1.0):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def fill_ol(cr, col, lw=OL):
    cr.set_source_rgba(*hx(col)); cr.fill_preserve(); cr.set_source_rgb(*OUT); cr.set_line_width(lw); cr.stroke()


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


def caption(cr, word, y=600, size=88):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    xb, yb, ew, eh, *_ = cr.text_extents(word); x = W / 2 - ew / 2 - xb
    cr.move_to(x, y); cr.text_path(word); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgb(*OUT); cr.set_line_width(14); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.fill()


def counter(cr, label, value, y=120):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(40); e = cr.text_extents(label); cr.move_to(W / 2 - e[2] / 2, y); cr.text_path(label)
    cr.set_source_rgb(*OUT); cr.set_line_width(8); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.set_font_size(130); v = str(value); e = cr.text_extents(v); cr.move_to(W / 2 - e[2] / 2 - e[0], y + 130); cr.text_path(v)
    cr.set_source_rgb(*OUT); cr.set_line_width(14); cr.stroke_preserve(); cr.set_source_rgba(*hx('#ffd447')); cr.fill()
