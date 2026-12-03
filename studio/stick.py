"""Stickman character + props + scene pieces for 'What if' Shorts (cairo, 1080x1920)."""
import math, os, functools, cairo

INK = (0.07, 0.07, 0.09)
HERE = os.path.dirname(os.path.abspath(__file__))
TWEMOJI = os.path.join(HERE, 'twemoji', 'assets', 'svg')

def hx(c, a=1.0):
    c = c.lstrip('#'); return (int(c[0:2], 16) / 255, int(c[2:4], 16) / 255, int(c[4:6], 16) / 255, a)

def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def back(u):
    u = max(0.0, min(1.0, u)); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2

def stroke(cr, w, col=INK):
    cr.set_source_rgba(*col[:3], col[3] if len(col) > 3 else 1); cr.set_line_width(w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()

def ell(cr, x, y, rx, ry):
    cr.save(); cr.translate(x, y); cr.scale(max(rx, 0.01), max(ry, 0.01)); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()

# ------------------------------------------------------------------ emoji props (Twemoji)
@functools.lru_cache(maxsize=64)
def emoji_surface(e, px):
    import cairosvg
    code = '-'.join(f'{ord(c):x}' for c in e if ord(c) != 0xfe0f)
    path = os.path.join(TWEMOJI, code + '.svg')
    if not os.path.exists(path):
        path = os.path.join(TWEMOJI, '-'.join(f'{ord(c):x}' for c in e) + '.svg')
    if not os.path.exists(path): return None
    png = cairosvg.svg2png(url=path, output_width=px, output_height=px)
    import io
    return cairo.ImageSurface.create_from_png(io.BytesIO(png))

STICKERS = {}   # 'img:<n>' -> cairo surface of an AI-drawn prop (see props.py)

def emoji(cr, e, x, y, size, rot=0.0, alpha=1.0):
    if e in STICKERS:   # concrete drawn object, keep its aspect ratio, fit into size x size
        s = STICKERS[e]; w, h = s.get_width(), s.get_height(); k = size * 1.25 / max(w, h)
        cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(k, k); cr.translate(-w / 2, -h / 2)
        cr.set_source_surface(s, 0, 0); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint_with_alpha(alpha); cr.restore(); return
    s = emoji_surface(e, max(8, int(size)))
    if s is None: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.translate(-size / 2, -size / 2)
    cr.set_source_surface(s, 0, 0); cr.paint_with_alpha(alpha); cr.restore()

# ------------------------------------------------------------------ the stickman
POSES = {   # shoulder/elbow per arm (deg from straight down, + = outward), hip/knee per leg, lean, head tilt
    'idle': dict(la=(18, 10), ra=(18, 10), ll=(8, 0), rl=(8, 0)),
    'talk': dict(la=(25, 30), ra=(70, -60), ll=(8, 0), rl=(8, 0)),
    'wave': dict(la=(18, 10), ra=(155, 25), ll=(8, 0), rl=(8, 0)),
    'point': dict(la=(18, 10), ra=(95, 0), ll=(8, 0), rl=(8, 0)),
    'eat': dict(la=(18, 10), ra=(-35, -125), ll=(8, 0), rl=(8, 0)),
    'hold': dict(la=(-30, -90), ra=(-30, -90), ll=(8, 0), rl=(8, 0)),
    'belly': dict(la=(-20, -110), ra=(-20, -110), ll=(10, 0), rl=(10, 0), lean=6),
    'shock': dict(la=(140, 20), ra=(140, 20), ll=(22, 0), rl=(22, 0), lean=-6),
    'happy': dict(la=(150, -20), ra=(150, -20), ll=(14, 0), rl=(14, 0)),
    'think': dict(la=(-20, -110), ra=(-40, -140), ll=(8, 0), rl=(8, 0), tilt=8),
    'sick': dict(la=(-25, -100), ra=(10, 0), ll=(14, 15), rl=(14, 15), lean=14, tilt=12),
    'run': dict(la=(40, -80), ra=(-40, -80), ll=(35, -40), rl=(-30, -60), lean=12),
    'sit': dict(la=(20, -40), ra=(20, -40), ll=(85, -85), rl=(85, -85)),
    'lie': dict(la=(10, 0), ra=(10, 0), ll=(4, 0), rl=(4, 0)),
    'faint': dict(la=(100, 30), ra=(100, 30), ll=(20, 20), rl=(20, 20)),
}

def blend(p, q, u):
    out = {}
    for k in set(p) | set(q):
        a, b = p.get(k, (0, 0) if k in ('la', 'ra', 'll', 'rl') else 0), q.get(k, (0, 0) if k in ('la', 'ra', 'll', 'rl') else 0)
        out[k] = tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u
    return out

def animate_pose(name, t):
    p = dict(POSES.get(name, POSES['idle'])); s = math.sin
    if name == 'talk':
        p['ra'] = (70 + 25 * s(t * 4.4), -60 + 30 * s(t * 5.3)); p['la'] = (25 + 10 * s(t * 3.1), 30)
    elif name == 'eat':   # hand goes to mouth and back
        u = 0.5 + 0.5 * s(t * 6.5); p['ra'] = (-35 + 40 * (1 - u), -125 + 70 * (1 - u))
    elif name == 'run':
        k = s(t * 14); p['la'] = (40 * k, -80); p['ra'] = (-40 * k, -80); p['ll'] = (35 * k, -40 - 30 * max(0, -k)); p['rl'] = (-35 * k, -40 - 30 * max(0, k))
    elif name == 'happy':
        k = s(t * 8); p['la'] = (150 + 15 * k, -20); p['ra'] = (150 - 15 * k, -20)
    elif name == 'wave':
        p['ra'] = (155, 25 + 30 * s(t * 10))
    elif name == 'shock':
        k = s(t * 30) * 4; p['la'] = (140 + k, 20); p['ra'] = (140 - k, 20)
    return p

def limb(start, a1, l1, a2, l2, side):
    a = math.radians(a1 * side); e = (start[0] + math.sin(a) * l1, start[1] + math.cos(a) * l1)
    b = math.radians((a1 + a2) * side); h = (e[0] + math.sin(b) * l2, e[1] + math.cos(b) * l2)
    return e, h

def draw_face(cr, x, y, r, face, t, mouth, tint):
    lw = r * 0.11
    ell(cr, x, y, r, r)
    cr.set_source_rgba(*tint); cr.fill_preserve(); stroke(cr, r * 0.14)
    blink = (t % 3.3) < 0.1 and face in ('normal', 'happy', 'talk')
    ex, ey, es = r * 0.36, -r * 0.08, r * 0.13
    if face == 'x':   # knocked out
        for sx in (-1, 1):
            cx = x + sx * ex
            cr.move_to(cx - es, y + ey - es); cr.line_to(cx + es, y + ey + es); cr.move_to(cx + es, y + ey - es); cr.line_to(cx - es, y + ey + es); stroke(cr, lw)
    elif face == 'spiral':
        for sx in (-1, 1):
            cx = x + sx * ex; cr.new_path()
            for k in range(40):
                a = k * 0.45 + t * 8 * sx; rr = es * 1.4 * k / 40
                (cr.line_to if k else cr.move_to)(cx + math.cos(a) * rr, y + ey + math.sin(a) * rr)
            stroke(cr, lw * 0.6)
    elif face in ('wide', 'scared'):
        for sx in (-1, 1):
            ell(cr, x + sx * ex, y + ey, es * 1.7, es * 1.9); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); stroke(cr, lw * 0.7)
            ell(cr, x + sx * ex, y + ey, es * 0.7, es * 0.8); cr.set_source_rgba(*INK, 1); cr.fill()
    elif blink or face == 'sleep':
        for sx in (-1, 1): cr.move_to(x + sx * ex - es, y + ey); cr.line_to(x + sx * ex + es, y + ey); stroke(cr, lw)
    else:
        for sx in (-1, 1): ell(cr, x + sx * ex, y + ey, es, es * 1.25); cr.set_source_rgba(*INK, 1); cr.fill()
    if face in ('angry', 'sick'):
        for sx in (-1, 1):
            cr.move_to(x + sx * (ex - es * 1.6), y + ey - es * (2.6 if face == 'angry' else 1.8)); cr.line_to(x + sx * (ex + es * 1.3), y + ey - es * (1.6 if face == 'angry' else 2.6)); stroke(cr, lw)
    my = y + r * 0.42
    if mouth > 0.05 or face in ('scared', 'wide'):
        m = max(mouth, 0.5 if face in ('scared', 'wide') else 0)
        ell(cr, x, my, r * (0.18 + 0.1 * m), r * (0.06 + 0.22 * m)); cr.set_source_rgba(0.45, 0.06, 0.1, 1); cr.fill_preserve(); stroke(cr, lw * 0.7)
    elif face in ('happy', 'normal', 'talk'):
        cr.arc(x, my - r * 0.18, r * 0.3, 0.2 * math.pi, 0.8 * math.pi); stroke(cr, lw)
    elif face in ('sick', 'sad', 'x', 'spiral'):
        cr.arc(x, my + r * 0.22, r * 0.25, 1.2 * math.pi, 1.8 * math.pi); stroke(cr, lw)
    else:
        cr.move_to(x - r * 0.2, my); cr.line_to(x + r * 0.2, my); stroke(cr, lw)
    if face == 'sick':   # green cheeks
        for sx in (-1, 1): ell(cr, x + sx * r * 0.55, y + r * 0.25, r * 0.16, r * 0.1); cr.set_source_rgba(0.4, 0.75, 0.3, 0.55); cr.fill()

def draw_stickman(cr, x, y, s, pose, face='normal', t=0.0, mouth=0.0, tint=(1, 1, 1, 1), xray=None, flip=False, extras=()):
    """x, y = feet on the ground; s = body height in px. Returns hand positions."""
    cr.save()
    if flip: cr.translate(x, 0); cr.scale(-1, 1); cr.translate(-x, 0)
    lw = s * 0.045; head_r = s * 0.16
    lean = math.radians(pose.get('lean', 0)); hip = (x, y - s * 0.42)
    neck = (hip[0] + math.sin(lean) * s * 0.36, hip[1] - math.cos(lean) * s * 0.36)
    bob = math.sin(t * 3) * s * 0.006
    hip = (hip[0], hip[1] + bob); neck = (neck[0], neck[1] + bob)
    for key, side in (('ll', -1), ('rl', 1)):   # legs
        a1, a2 = pose[key]; k, f = limb(hip, a1, s * 0.22, a2, s * 0.21, side)
        cr.move_to(*hip); cr.line_to(*k); cr.line_to(*f); stroke(cr, lw)
        cr.move_to(f[0], f[1]); cr.line_to(f[0] + side * s * 0.05, f[1]); stroke(cr, lw)
    cr.move_to(*hip); cr.line_to(*neck); stroke(cr, lw)   # body
    if xray:   # see-through belly: an oval window showing the stomach and what is inside
        bx, by = (hip[0] + neck[0]) / 2, (hip[1] + neck[1]) / 2 + s * 0.04
        ell(cr, bx, by, s * 0.17, s * 0.15); cr.set_source_rgba(0.25, 0.75, 0.95, 0.25); cr.fill_preserve(); stroke(cr, lw * 0.5, (0.2, 0.6, 0.9, 1))
        sw = xray.get('swell', 1.0)
        ell(cr, bx + s * 0.02, by, s * 0.11 * sw, s * 0.08 * sw); cr.set_source_rgba(*hx(xray.get('color', '#ff8fa3'))); cr.fill_preserve(); stroke(cr, lw * 0.5)
        if xray.get('prop'):
            n = xray.get('n', 3)
            for k in range(n):   # props tumbling inside the stomach (golden-angle spread fills the oval)
                rr = math.sqrt((k + 0.5) / n) * 0.8; a = k * 2.399 + t * 0.6
                emoji(cr, xray['prop'], bx + s * 0.02 + math.cos(a) * rr * s * 0.1 * sw, by + math.sin(a) * rr * s * 0.07 * sw,
                      s * (0.07 if n <= 4 else 0.05) * sw, math.sin(t * 3 + k) * 0.4)
        if xray.get('bubbles'):
            for k in range(5):
                u = (t * 0.8 + k / 5) % 1.0
                cr.arc(bx - s * 0.05 + k * s * 0.025, by + s * 0.05 - u * s * 0.1, s * 0.008 * (1 + u), 0, 2 * math.pi); cr.set_source_rgba(0.7, 1, 0.4, 1 - u); cr.fill()
    hands = {}
    for key, side in (('la', -1), ('ra', 1)):   # arms
        a1, a2 = pose[key]; e, h = limb(neck, a1, s * 0.19, a2, s * 0.18, side)
        cr.move_to(*neck); cr.line_to(*e); cr.line_to(*h); stroke(cr, lw); hands[key] = h
    hc = (neck[0], neck[1] - head_r * 0.95)
    cr.save(); cr.translate(*hc); cr.rotate(math.radians(pose.get('tilt', 0))); cr.translate(-hc[0], -hc[1])
    draw_face(cr, hc[0], hc[1], head_r, face, t, mouth, tint)
    for ex_ in extras:
        if ex_ == 'sweat':
            u = (t * 1.3) % 1.0; ell(cr, hc[0] + head_r * 1.05, hc[1] - head_r * 0.2 + u * head_r * 0.8, head_r * 0.12, head_r * 0.18); cr.set_source_rgba(0.45, 0.75, 1, 1 - u * 0.6); cr.fill()
        if ex_ == 'steam':
            for k in range(3):
                u = (t * 1.5 + k / 3) % 1.0; cr.arc(hc[0] + (k - 1) * head_r * 0.5, hc[1] - head_r * (1.2 + u), head_r * (0.12 + 0.2 * u), 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.95, 0.97, 1 - u); cr.fill()
        if ex_ == 'cap_doctor':
            cr.rectangle(hc[0] - head_r * 0.7, hc[1] - head_r * 1.15, head_r * 1.4, head_r * 0.35); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); stroke(cr, head_r * 0.08)
            cr.rectangle(hc[0] - head_r * 0.06, hc[1] - head_r * 1.1, head_r * 0.12, head_r * 0.25); cr.set_source_rgba(0.85, 0.15, 0.2, 1); cr.fill()
    cr.restore()
    cr.restore()
    if flip: hands = {k: (2 * x - v[0], v[1]) for k, v in hands.items()}
    return hands

# ------------------------------------------------------------------ set pieces
def toilet(cr, x, y, s):
    lw = s * 0.02
    cr.rectangle(x - s * 0.12, y - s * 0.55, s * 0.24, s * 0.25); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); stroke(cr, lw)
    ell(cr, x, y - s * 0.28, s * 0.22, s * 0.06); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); stroke(cr, lw)
    cr.move_to(x - s * 0.16, y - s * 0.26); cr.line_to(x - s * 0.1, y); cr.line_to(x + s * 0.1, y); cr.line_to(x + s * 0.16, y - s * 0.26); cr.close_path(); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); stroke(cr, lw)

def bed(cr, x, y, s):
    lw = s * 0.02
    cr.rectangle(x - s * 0.55, y - s * 0.28, s * 1.1, s * 0.12); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); stroke(cr, lw)
    cr.rectangle(x - s * 0.58, y - s * 0.5, s * 0.05, s * 0.5); cr.set_source_rgba(0.75, 0.8, 0.85, 1); cr.fill_preserve(); stroke(cr, lw)
    for lx in (-0.5, 0.5): cr.move_to(x + lx * s, y - s * 0.16); cr.line_to(x + lx * s, y); stroke(cr, lw)
    cr.rectangle(x + s * 0.6, y - s * 0.75, s * 0.18, s * 0.14); cr.set_source_rgba(0.1, 0.15, 0.2, 1); cr.fill_preserve(); stroke(cr, lw)

def heart_monitor(cr, x, y, w, h, t, fast=False):
    cr.rectangle(x, y, w, h); cr.set_source_rgba(0.06, 0.1, 0.14, 1); cr.fill_preserve(); stroke(cr, w * 0.02)
    cr.new_path(); per = 0.45 if fast else 1.0
    for i in range(80):
        u = i / 79; ph = ((u * 3 - t / per) % 1.0)
        v = -0.35 if 0.45 < ph < 0.5 else (0.3 if 0.5 < ph < 0.55 else 0)
        (cr.line_to if i else cr.move_to)(x + w * 0.05 + u * w * 0.9, y + h * (0.5 + v))
    stroke(cr, w * 0.015, (0.3, 1, 0.5, 1))

def clock(cr, x, y, r, t):
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); stroke(cr, r * 0.1)
    for a, L, w in ((t * 12, 0.8, 0.07), (t * 1.0, 0.55, 0.1)):
        cr.move_to(x, y); cr.line_to(x + math.sin(a) * r * L, y - math.cos(a) * r * L); stroke(cr, r * w)
