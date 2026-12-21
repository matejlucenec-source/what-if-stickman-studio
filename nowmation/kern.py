"""kern: ONE fixed vector cartoon world for the parables (owner 2026-12-20: "sprav jednotný engine, ktorý bude fungovať stále").
Every character is drawn in code, so it looks exactly the same in every scene and every video (no AI pictures, no drift).
Style: thick dark outlines, flat colours with one soft shade, big white eyes, sunset desert / barn / pond sets.
Library (grows over time): snake, hen + props cactus, nest, blanket, pond, rock, icon bubble, counter.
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


def caption(cr, word, y=600, size=88, col=(1, 1, 1), left=None):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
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
