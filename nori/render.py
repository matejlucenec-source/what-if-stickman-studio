#!/usr/bin/env python3
"""Render a punchy flat-cartoon explainer from scenes.json + the voiceover.

    python3 render.py <project> [--scenes scenes.json] [--out video.mp4] [--from 0 --to 10] [--still t1,t2 --sheet out.jpg]

Needs <project>/audio/vo.wav and vo.words.json (voice.py). Scene format: SCENES.md next to this file.
"""
import json, math, os, re, subprocess, sys, wave, hashlib, time
import numpy as np
import props as PROPS
import props2 as PROPS2
import motion as M
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'audio'))
EMOJI_DIR = os.path.join(HERE, 'assets', 'twemoji', 'assets', 'svg')
CACHE = os.path.join(HERE, 'assets', 'cache'); os.makedirs(CACHE, exist_ok=True)
FPS = 30
INK = (0.106, 0.09, 0.07)
FONT = 'Poppins'
ACCENTS = ['#ff4d6d', '#3a86ff', '#ffbe0b', '#8338ec', '#06d6a0', '#fb5607']

def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default

def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def mix(h, k, a=1.0):   # k > 1 lightens toward white, k < 1 darkens
    r, g, b, _ = hexc(h)
    if k >= 1: f = k - 1; return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f, a)
    return (r * k, g * k, b * k, a)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def back_out(u, s=1.9):
    u = clamp(u); u -= 1; return u * u * ((s + 1) * u + s) + 1
def elastic(u):
    u = clamp(u)
    return 1 if u >= 1 else 1 - math.exp(-7 * u) * math.cos(u * 14)

# ---------------------------------------------------------------- timing
class Timing:
    def __init__(self, words, end):
        self.words, self.end = words, end
        self.sent_start = {}
        for w in words: self.sent_start.setdefault(w['sent'], w['s'])
    def norm(self, w): return re.sub(r"[^\w']", '', w.lower())
    def word(self, text, after=0.0):
        k = self.norm(text)
        for w in self.words:
            if w['s'] >= after - 0.01 and self.norm(w['w']) == k: return w['s']
        for w in self.words:
            if w['s'] >= after - 0.01 and self.norm(w['w']).startswith(k): return w['s']
        raise SystemExit(f'word not found after {after:.2f}s: {text!r}')
    def resolve(self, at, base=0.0):
        if at is None: return base
        if isinstance(at, (int, float)): return base + at
        if isinstance(at, str): return self.word(at, base)
        after = self.sent_start[at['sent']] if 'sent' in at else base
        t = self.word(at['word'], after) if 'word' in at else after
        return t + at.get('plus', 0)

# ---------------------------------------------------------------- primitives
def ink_stroke(cr, w, a=1.0):
    cr.set_source_rgba(*INK, a); cr.set_line_width(w); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def round_rect(cr, x, y, w, h, r):
    r = max(0.1, min(r, w / 2, h / 2))
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def set_font(cr, size, bold=True):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)

def wrap(cr, text, maxw):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split():
            test = (line + ' ' + w).strip()
            if cr.text_extents(test).x_advance > maxw and line: out.append(line); line = w
            else: line = test
        out.append(line)
    return out

def draw_text(cr, text, cx, cy, size, color='#1b1712', maxw=None, box=None, outline=None, align='center', shadow=True):
    set_font(cr, size); lines = wrap(cr, text, maxw or 1e9); lh = size * 1.16
    widths = [cr.text_extents(l).x_advance for l in lines]; tw = max(widths) if widths else 0; th = lh * len(lines)
    if box:
        pad = size * 0.5
        if shadow: round_rect(cr, cx - tw / 2 - pad + size * 0.12, cy - th / 2 - pad * 0.65 + size * 0.16, tw + 2 * pad, th + pad * 1.3, size * 0.4); cr.set_source_rgba(0, 0, 0, 0.22); cr.fill()
        round_rect(cr, cx - tw / 2 - pad, cy - th / 2 - pad * 0.65, tw + 2 * pad, th + pad * 1.3, size * 0.4)
        cr.set_source_rgba(*hexc(box)); cr.fill_preserve(); ink_stroke(cr, size * 0.1)
    for i, l in enumerate(lines):
        x = cx - widths[i] / 2 if align == 'center' else cx
        y = cy - th / 2 + lh * (i + 0.8)
        if outline:
            if shadow: cr.move_to(x + size * 0.06, y + size * 0.1); cr.text_path(l); cr.set_source_rgba(*INK, 1); cr.set_line_width(size * 0.2); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve(); cr.fill()
            cr.move_to(x, y); cr.text_path(l); cr.set_source_rgba(*hexc(outline)); cr.set_line_width(size * 0.2); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        else: cr.move_to(x, y); cr.text_path(l)
        cr.set_source_rgba(*hexc(color)); cr.fill()
    return tw, th

# stickers: any PNG or emoji gets a white die-cut border, a thin ink edge and a drop shadow
_stk = {}
def sticker(surf, key, border):
    if key in _stk: return _stk[key]
    w, h = surf.get_width(), surf.get_height(); b = max(2, int(border)); off = int(b * 1.1); pad = b * 2 + off
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 2 * pad, h + 2 * pad); cr = cairo.Context(out)
    ring = lambda r, col: [cr.set_source_rgba(*col) or cr.mask_surface(surf, pad + math.cos(a) * r, pad + math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    cr.set_source_rgba(0, 0, 0, 0.18)
    for a in np.linspace(0, 2 * math.pi, 12, endpoint=False): cr.mask_surface(surf, pad + off * 0.6 + math.cos(a) * b, pad + off + math.sin(a) * b)
    ring(b + 2.5, (*INK, 1)); ring(b, (1, 1, 1, 1))
    cr.set_source_surface(surf, pad, pad); cr.paint()
    _stk[key] = (out, pad); return _stk[key]

_emoji = {}
def emoji_surface(e, px):
    px = int(max(32, min(1600, px)))
    key = (e, px)
    if key in _emoji: return _emoji[key]
    cps = [f'{ord(c):x}' for c in e]
    names = ['-'.join(cps), '-'.join(c for c in cps if c != 'fe0f')]
    path = next((os.path.join(EMOJI_DIR, n + '.svg') for n in names if os.path.exists(os.path.join(EMOJI_DIR, n + '.svg'))), None)
    if not path: raise SystemExit(f'no twemoji for {e!r} ({names[0]})')
    png = os.path.join(CACHE, f'{names[1]}_{px}.png')
    if not os.path.exists(png):
        import cairosvg; cairosvg.svg2png(url=path, write_to=png, output_width=px, output_height=px)
    s = cairo.ImageSurface.create_from_png(png); _emoji[key] = s; return s

_imgs = {}
def image_surface(path, maxpx=1400):
    if path not in _imgs:
        png = os.path.join(CACHE, hashlib.md5(path.encode()).hexdigest() + '.png')
        if not os.path.exists(png): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-vf', f"scale='min({maxpx},iw)':-1", png], check=True)
        _imgs[path] = cairo.ImageSurface.create_from_png(png)
    return _imgs[path]

def blit_center(cr, surf, x, y, size, rot=0.0, key=None, border_frac=0.045):
    """draw `surf` centred at x, y with width `size`, as a sticker"""
    sc = size / surf.get_width()
    if key is not None:
        st, pad = sticker(surf, key, surf.get_width() * border_frac); surf = st
    else: pad = 0
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(sc, sc)
    cr.set_source_surface(surf, -surf.get_width() / 2, -surf.get_height() / 2); cr.paint(); cr.restore()

# ---------------------------------------------------------------- the mascot
EXPR = {'happy': (0.0, 'smile', 1.0), 'talk': (0.0, 'smile', 1.0), 'wow': (-0.25, 'o', 1.35), 'sad': (0.3, 'frown', 0.9),
        'think': (0.15, 'side', 0.9), 'angry': (-0.45, 'flat', 0.9), 'smug': (0.1, 'smirk', 0.75), 'flat': (0.0, 'flat', 0.85),
        'grin': (0.0, 'grin', 1.0), 'cool': (0.0, 'smirk', 1.0), 'blow': (-0.1, 'blow', 1.1), 'mad': (-0.5, 'frown', 0.85)}
POSES = {'down': [(-0.55, 1.15), (0.55, 1.15)], 'wave': [(-0.55, 1.15), (0.85, -0.45)], 'point': [(-0.55, 1.15), (1.35, 0.2)],
         'pointL': [(-1.35, 0.2), (0.55, 1.15)], 'up': [(-0.95, -0.6), (0.95, -0.6)], 'hips': [(-0.75, 0.75), (0.75, 0.75)],
         'think': [(-0.55, 1.15), (0.25, -0.15)], 'shrug': [(-0.95, 0.25), (0.95, 0.25)], 'present': [(-0.55, 1.15), (1.25, 0.55)],
         'cheer': [(-0.8, -0.75), (0.8, -0.75)]}
def draw_police_cap(cr, R, lw):
    cr.save()
    cr.move_to(-R * 1.0, -R * 0.35); cr.line_to(-R * 1.12, -R * 1.05); cr.curve_to(-R * 0.6, -R * 1.35, R * 0.6, -R * 1.35, R * 1.12, -R * 1.05); cr.line_to(R * 1.0, -R * 0.35); cr.close_path()
    cr.set_source_rgba(*hexc('#16181d')); cr.fill_preserve(); ink_stroke(cr, lw)
    cr.rectangle(-R * 1.02, -R * 0.58, R * 2.04, R * 0.17); cr.set_source_rgba(*hexc('#e0b000')); cr.fill_preserve(); ink_stroke(cr, lw * 0.6)
    cr.save(); cr.translate(R * 0.75, -R * 0.36); cr.scale(R * 0.6, R * 0.14); cr.arc(0, 0, 1, 0, math.pi); cr.close_path(); cr.restore(); cr.set_source_rgba(*hexc('#0c0d10')); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
    cr.arc(0, -R * 0.82, R * 0.14, 0, 2 * math.pi); cr.set_source_rgba(*hexc('#e0b000')); cr.fill_preserve(); ink_stroke(cr, lw * 0.5)
    cr.restore()


def draw_mascot(cr, x, y, R, spec, t, mouth_open, expr='happy', pose='down', look=0.0, seed=0, pop=0.0):
    shirt, hair, skin = spec.get('shirt', '#ff4d6d'), spec.get('hair', '#2b1a12'), spec.get('skin', '#fff6e8')
    lw = R * 0.095
    hop = abs(math.sin(t * 5.5 + seed)) * R * 0.05 * (1 if mouth_open > 0.1 else 0.35)
    sq = 1 + 0.06 * pop * math.sin(pop * 9)   # squash on expression change
    # ground shadow
    cr.save(); cr.translate(x, y + R * 3.55); cr.scale(R * 1.1 * (1 - hop / R), R * 0.18); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
    y -= hop
    cr.save(); cr.translate(x, y + R * 3.4); cr.scale(1 / sq, sq); cr.translate(-x, -(y + R * 3.4))
    hip = (x, y + R * 2.35)
    for s in (-1, 1):
        cr.move_to(hip[0] + s * R * 0.22, hip[1] - R * 0.1); cr.line_to(hip[0] + s * R * 0.3, hip[1] + R * 1.0); ink_stroke(cr, R * 0.19)
        cr.save(); cr.translate(hip[0] + s * R * 0.42, hip[1] + R * 1.05); cr.scale(R * 0.2, R * 0.12); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*INK, 1); cr.fill()
    sh = (x, y + R * 1.25); wv = math.sin(t * 9) * 0.25
    hands = POSES.get(pose, POSES['down'])
    if pose == 'talk':   # lively hand gestures while talking
        a1, a2 = math.sin(t * 5.3 + seed), math.sin(t * 4.1 + seed * 2)
        hands = [(-0.75 + 0.2 * a2, 0.75 + 0.3 * a2), (1.05 + 0.25 * a1, 0.15 + 0.4 * a1)]
    elif pose == 'scoop':   # digging with a shovel: down, lift, toss over the shoulder
        sw_ = math.sin(((t * 1.25) % 1.0) * 2 * math.pi)
        hands = [(0.15, 0.55 - 0.45 * sw_), (1.0, 0.75 - 0.75 * sw_)]
    elif pose == 'blow':   # both hands hold the breath tester at the mouth
        hands = [(-0.2, -0.55), (0.25, -0.5)]
    elif pose == 'show':   # holds the tester out to show the screen
        hands = [(-0.55, 1.15), (1.05, -0.05)]
    elif pose == 'rant':   # angry fist shaking + other hand chopping
        a1 = math.sin(t * 11 + seed); a2 = math.sin(t * 6.5 + seed)
        hands = [(-1.0 + 0.15 * a2, 0.2 + 0.35 * a2), (1.0, -0.65 + 0.18 * a1)]
    elif pose == 'nono':   # waving a flat hand: "nie a nie"
        hands = [(-0.55, 1.15), (0.95 + 0.25 * math.sin(t * 12), -0.25)]
    for (s, (hx, hy)) in zip((-1, 1), hands):
        if pose in ('wave',) and s == 1: hx += wv
        if pose == 'cheer': hy += math.sin(t * 10 + s) * 0.12
        sx, sy = sh[0] + s * R * 0.5, sh[1]; ex, ey = x + hx * R, y + R * 1.25 + hy * R
        mx, my = (sx + ex) / 2 + s * R * 0.12, (sy + ey) / 2 + R * 0.08
        cr.move_to(sx, sy); cr.curve_to(mx, my, mx, my, ex, ey); ink_stroke(cr, R * 0.19)
        cr.arc(ex, ey, R * 0.16, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
        if spec.get('hands_skin'): cr.arc(ex, ey, R * 0.12, 0, 2 * math.pi); cr.set_source_rgba(*hexc(skin)); cr.fill()
    round_rect(cr, x - R * 0.66, y + R * 0.75, R * 1.32, R * 1.72, R * 0.55)
    cr.set_source_rgba(*hexc(shirt)); cr.fill_preserve(); ink_stroke(cr, lw * 1.3)
    round_rect(cr, x - R * 0.5, y + R * 0.95, R * 0.25, R * 1.2, R * 0.12); cr.set_source_rgba(1, 1, 1, 0.22); cr.fill()   # sheen
    if spec.get('vest'):   # open vest over a shirt
        for sgn in (-1, 1):
            cr.move_to(x + sgn * R * 0.16, y + R * 0.78); cr.line_to(x + sgn * R * 0.62, y + R * 0.9); cr.line_to(x + sgn * R * 0.62, y + R * 2.3); cr.line_to(x + sgn * R * 0.2, y + R * 2.4); cr.close_path()
            cr.set_source_rgba(*hexc(spec['vest'])); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
    if spec.get('tie'):
        cr.move_to(x - R * 0.08, y + R * 0.85); cr.line_to(x + R * 0.08, y + R * 0.85); cr.line_to(x + R * 0.12, y + R * 1.7); cr.line_to(x, y + R * 1.85); cr.line_to(x - R * 0.12, y + R * 1.7); cr.close_path()
        cr.set_source_rgba(*hexc(spec['tie'])); cr.fill_preserve(); ink_stroke(cr, lw * 0.6)
    if spec.get('badge'):   # police shirt: badge + stripe
        cr.arc(x - R * 0.3, y + R * 1.2, R * 0.11, 0, 2 * math.pi); cr.set_source_rgba(*hexc('#ffc300')); cr.fill_preserve(); ink_stroke(cr, lw * 0.6)
        cr.rectangle(x + R * 0.12, y + R * 1.05, R * 0.4, R * 0.13); cr.set_source_rgba(*hexc('#1d3557')); cr.fill()
    if spec.get('tee'):   # open jacket over a t-shirt
        round_rect(cr, x - R * 0.24, y + R * 0.8, R * 0.48, R * 1.62, R * 0.12); cr.set_source_rgba(*hexc(spec['tee'])); cr.fill_preserve(); ink_stroke(cr, lw * 0.7)
        cr.arc(x, y + R * 1.55, R * 0.13, 0, 2 * math.pi); cr.set_source_rgba(*hexc('#7b8cc4')); cr.fill()
    if spec.get('collar'):   # fur collar
        for sgn in (-1, 1):
            cr.move_to(x + sgn * R * 0.12, y + R * 0.78); cr.curve_to(x + sgn * R * 0.75, y + R * 0.7, x + sgn * R * 0.8, y + R * 1.05, x + sgn * R * 0.3, y + R * 1.35); cr.close_path()
            cr.set_source_rgba(*hexc(spec['collar'])); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
    else: cr.move_to(x - R * 0.22, y + R * 0.85); cr.line_to(x, y + R * 1.12); cr.line_to(x + R * 0.22, y + R * 0.85); ink_stroke(cr, lw * 0.8)
    cr.save(); cr.translate(x, y); cr.scale(1.0, 0.95)
    cr.arc(0, 0, R, 0, 2 * math.pi); cr.set_source_rgba(*hexc(skin)); cr.fill_preserve(); ink_stroke(cr, lw * 1.3)
    if spec.get('style', 'cap') != 'bald':
        cr.arc(0, 0, R, math.pi * 1.06, math.pi * 1.94); cr.curve_to(R * 0.62, -R * 0.5, -R * 0.15, -R * 0.3, -R * 0.99, -R * 0.2)
        cr.close_path(); cr.set_source_rgba(*hexc(hair)); cr.fill_preserve(); ink_stroke(cr, lw * 1.1)
        cr.arc(-R * 0.35, -R * 0.72, R * 0.12, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.25); cr.fill()
    if spec.get('hat') == 'cap':   # baseball cap, visor to the front (right)
        cr.save()
        cr.arc(0, -R * 0.12, R * 1.0, math.pi * 1.02, math.pi * 1.98); cr.close_path(); cr.set_source_rgba(*hexc(spec.get('cap', '#1d1d22'))); cr.fill_preserve(); ink_stroke(cr, lw * 1.1)
        cr.save(); cr.translate(R * 0.95, -R * 0.2); cr.scale(R * 0.62, R * 0.14); cr.arc(0, 0, 1, math.pi, 2 * math.pi); cr.close_path(); cr.restore()
        cr.set_source_rgba(*hexc(spec.get('cap', '#1d1d22'))); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.arc(R * 0.05, -R * 0.55, R * 0.11, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.8); cr.fill()   # logo
        cr.arc(-R * 0.35, -R * 0.75, R * 0.08, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.2); cr.fill()
        cr.restore()
    if spec.get('hat') == 'police': draw_police_cap(cr, R, lw)
    if spec.get('fringe'):   # grey hair on the sides of a bald head
        for sgn in (-1, 1):
            cr.save(); cr.translate(sgn * R * 0.9, -R * 0.15); cr.scale(R * 0.16, R * 0.32); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(*hexc(spec['fringe'])); cr.fill_preserve(); ink_stroke(cr, lw * 0.6)
        cr.save(); cr.translate(-R * 0.25, -R * 0.65); cr.rotate(-0.5); cr.scale(R * 0.25, R * 0.12); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 1, 1, 0.45); cr.fill()   # head shine
    if spec.get('stubble'):
        rs_ = np.random.RandomState(9)
        for k in range(40):
            a = math.pi * (0.15 + 0.7 * rs_.rand()); rr = R * (0.55 + 0.35 * rs_.rand())
            cr.arc(math.cos(a) * rr, math.sin(a) * rr * 0.95, R * 0.022, 0, 2 * math.pi); cr.set_source_rgba(*hexc(spec['stubble'], 0.6)); cr.fill()
    cr.restore()
    b, mouth, es = EXPR.get(expr, EXPR['happy'])
    lx = look * R * 0.18
    for s in (-1, 1):   # blush
        cr.save(); cr.translate(x + s * R * 0.58, y + R * 0.3); cr.scale(R * 0.17, R * 0.09); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 0.42, 0.5, 0.45); cr.fill()
    blink = (t * 1.0 + seed * 0.37) % 3.7 < 0.12
    for s in (-1, 1):
        ex, ey = x + s * R * 0.32 + lx, y - R * 0.02
        if blink: cr.move_to(ex - R * 0.11, ey); cr.line_to(ex + R * 0.11, ey); ink_stroke(cr, lw)
        elif expr == 'wow':
            cr.arc(ex, ey, R * 0.18, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
            cr.arc(ex, ey, R * 0.07, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
        else:
            cr.save(); cr.translate(ex, ey); cr.scale(0.1 * es * R, 0.14 * es * R); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*INK, 1); cr.fill()
            cr.arc(ex + R * 0.03, ey - R * 0.05, R * 0.035, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill()   # eye shine
            if expr in ('smug', 'flat', 'cool'): cr.rectangle(ex - R * 0.14, ey - R * 0.17, R * 0.28, R * 0.13); cr.set_source_rgba(*hexc(skin)); cr.fill(); cr.move_to(ex - R * 0.14, ey - R * 0.04); cr.line_to(ex + R * 0.14, ey - R * 0.04); ink_stroke(cr, lw)
        by = ey - R * 0.32; cr.move_to(ex - R * 0.15, by - s * b * R * 0.12); cr.line_to(ex + R * 0.15, by + s * b * R * 0.12); ink_stroke(cr, lw * 1.4)
    if expr == 'cool':   # sunglasses
        for s in (-1, 1): round_rect(cr, x + s * R * 0.32 - R * 0.2, y - R * 0.15, R * 0.4, R * 0.25, R * 0.08); cr.set_source_rgba(*INK, 1); cr.fill()
        cr.move_to(x - R * 0.12, y - R * 0.06); cr.line_to(x + R * 0.12, y - R * 0.06); ink_stroke(cr, lw)
    my = y + R * 0.42
    if mouth_open > 0.05:
        cr.save(); cr.translate(x + lx * 0.5, my); cr.scale(R * 0.24, R * (0.07 + 0.22 * mouth_open)); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0.42, 0.08, 0.12, 1); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.save(); cr.translate(x + lx * 0.5, my + R * (0.04 + 0.12 * mouth_open)); cr.scale(R * 0.13, R * 0.06 * mouth_open + 0.01); cr.arc(0, 0, 1, math.pi, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 0.45, 0.5, 1); cr.fill()
    elif mouth == 'smile': cr.arc(x + lx * 0.5, my - R * 0.12, R * 0.23, 0.2 * math.pi, 0.8 * math.pi); ink_stroke(cr, lw * 1.2)
    elif mouth == 'grin':
        cr.arc(x, my - R * 0.06, R * 0.25, 0, math.pi); cr.close_path(); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); ink_stroke(cr, lw)
    elif mouth == 'frown': cr.arc(x + lx * 0.5, my + R * 0.16, R * 0.2, 1.2 * math.pi, 1.8 * math.pi); ink_stroke(cr, lw * 1.2)
    elif mouth == 'blow': cr.arc(x + lx * 0.5, my, R * 0.06, 0, 2 * math.pi); cr.set_source_rgba(0.42, 0.08, 0.12, 1); cr.fill_preserve(); ink_stroke(cr, lw)
    elif mouth == 'o': cr.arc(x + lx * 0.5, my, R * 0.11, 0, 2 * math.pi); cr.set_source_rgba(0.42, 0.08, 0.12, 1); cr.fill_preserve(); ink_stroke(cr, lw)
    elif mouth == 'side': cr.move_to(x + R * 0.02, my); cr.line_to(x + R * 0.24, my - R * 0.05); ink_stroke(cr, lw * 1.2)
    elif mouth == 'smirk': cr.move_to(x - R * 0.15, my); cr.curve_to(x, my + R * 0.05, x + R * 0.15, my, x + R * 0.24, my - R * 0.1); ink_stroke(cr, lw * 1.2)
    else: cr.move_to(x - R * 0.18, my); cr.line_to(x + R * 0.18, my); ink_stroke(cr, lw * 1.2)
    if expr in ('wow', 'sad'):
        cr.move_to(x + R * 0.85, y - R * 0.55); cr.curve_to(x + R * 0.95, y - R * 0.35, x + R * 0.98, y - R * 0.25, x + R * 0.85, y - R * 0.22)
        cr.curve_to(x + R * 0.72, y - R * 0.25, x + R * 0.75, y - R * 0.35, x + R * 0.85, y - R * 0.55); cr.set_source_rgba(0.45, 0.75, 1, 1); cr.fill_preserve(); ink_stroke(cr, lw * 0.6)
    draw_accessories(cr, x, y, R, spec, t, lw)
    if mouth == 'blow' and mouth_open <= 0.05:   # puffed cheeks
        pf = 1 + 0.25 * spec.get('puff', 0)
        for sgn in (-1, 1):
            cr.save(); cr.translate(x + sgn * R * 0.42, y + R * 0.4); cr.scale(R * 0.28 * pf, R * 0.24 * pf); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(*hexc(skin)); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
            cr.save(); cr.translate(x + sgn * R * 0.45, y + R * 0.38); cr.scale(R * 0.12, R * 0.07); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 0.35, 0.4, 0.55); cr.fill()
    if spec.get('steam', 0) > 0:   # steam puffs from the ears
        for sgn in (-1, 1):
            for k in range(3):
                u = ((t * 1.8 + k / 3 + (0.5 if sgn > 0 else 0)) % 1.0)
                px, py = x + sgn * (R * 1.0 + u * R * 0.5), y - R * 0.1 - u * R * 0.9
                cr.arc(px, py, R * (0.12 + 0.26 * u) * min(1.3, spec['steam']), 0, 2 * math.pi); cr.set_source_rgba(0.96, 0.96, 0.98, 0.95 * (1 - u * 0.7)); cr.fill_preserve(); cr.set_source_rgba(*INK, 0.7 * (1 - u * 0.7)); cr.set_line_width(lw * 0.6); cr.stroke()
    if pose in ('blow', 'show'):   # the breath tester
        (h1x, h1y), (h2x, h2y) = [(x + hx * R, y + R * 1.25 + hy * R) for hx, hy in hands]
        cx_, cy_ = ((h1x + h2x) / 2, (h1y + h2y) / 2 - R * 0.1) if pose == 'blow' else (h2x, h2y - R * 0.35)
        if pose == 'blow' and mouth_open > 0.05: cy_ += R * 0.45   # pulled down while talking
        cr.save(); cr.translate(cx_, cy_); cr.rotate(-0.15 if pose == 'blow' else 0.1)
        round_rect(cr, -R * 0.2, -R * 0.55, R * 0.4, R * 0.95, R * 0.12); cr.set_source_rgba(*hexc('#f4f6f8')); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
        round_rect(cr, -R * 0.14, -R * 0.38, R * 0.28, R * 0.2, R * 0.04); cr.set_source_rgba(*hexc('#9ef01a' if spec.get('result') else '#2b3a42')); cr.fill_preserve(); ink_stroke(cr, lw * 0.4)
        if spec.get('result'):
            set_font(cr, R * 0.13); tw_ = cr.text_extents(spec['result']).x_advance; cr.move_to(-tw_ / 2, -R * 0.24); cr.set_source_rgba(*INK, 1); cr.show_text(spec['result'])
        cr.rectangle(-R * 0.05, -R * 0.75, R * 0.1, R * 0.22); cr.set_source_rgba(*hexc('#d8dde3')); cr.fill_preserve(); ink_stroke(cr, lw * 0.5)   # mouthpiece
        cr.restore()
        for hx_, hy_ in ((h1x, h1y), (h2x, h2y)):   # fingers over the device
            cr.arc(hx_, hy_, R * 0.15, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill(); cr.arc(hx_, hy_, R * 0.11, 0, 2 * math.pi); cr.set_source_rgba(*hexc(skin)); cr.fill()
    if pose == 'scoop':
        (h1x, h1y), (h2x, h2y) = [(x + hx * R, y + R * 1.25 + hy * R) for hx, hy in hands]
        draw_shovel(cr, h1x, h1y, R * 1.3, math.atan2(h2y - h1y, h2x - h1x) + 0.75)
    cr.restore()


def draw_accessories(cr, x, y, R, spec, t, lw):
    """extra costume pieces so Nori-style figures can play other people: beard, eyepatch, glasses, hats"""
    if spec.get('beard'):
        cr.move_to(x - R * 0.75, y + R * 0.15); cr.curve_to(x - R * 0.7, y + R * 1.05, x + R * 0.7, y + R * 1.05, x + R * 0.75, y + R * 0.15)
        cr.curve_to(x + R * 0.45, y + R * 0.55, x - R * 0.45, y + R * 0.55, x - R * 0.75, y + R * 0.15); cr.close_path()
        cr.set_source_rgba(*hexc(spec['beard'])); cr.fill_preserve(); ink_stroke(cr, lw * 0.9)
    if spec.get('glasses'):
        for s in (-1, 1): cr.arc(x + s * R * 0.32, y - R * 0.02, R * 0.2, 0, 2 * math.pi); ink_stroke(cr, lw * 0.9)
        cr.move_to(x - R * 0.12, y - R * 0.02); cr.line_to(x + R * 0.12, y - R * 0.02); ink_stroke(cr, lw * 0.9)
    if spec.get('eyepatch'):
        cr.move_to(x - R * 0.95, y - R * 0.45); cr.line_to(x + R * 0.9, y + R * 0.1); ink_stroke(cr, lw * 0.8)
        cr.save(); cr.translate(x + R * 0.32, y - R * 0.02); cr.scale(R * 0.22, R * 0.18); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*INK, 1); cr.fill()
    if spec.get('helmet'):   # astronaut: glass bubble helmet and a suit collar ring
        cr.save(); cr.translate(x, y + R * 1.0); cr.scale(R * 0.95, R * 0.28); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*hexc(spec['helmet'] if isinstance(spec['helmet'], str) else '#adb5bd')); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.arc(x, y + R * 0.05, R * 1.32, 0, 2 * math.pi); cr.set_source_rgba(0.75, 0.9, 1.0, 0.18); cr.fill_preserve(); ink_stroke(cr, lw * 1.1)
        cr.arc(x, y + R * 0.05, R * 1.18, math.pi * 1.15, math.pi * 1.45); cr.set_source_rgba(1, 1, 1, 0.75); cr.set_line_width(lw * 1.2); cr.stroke()
        cr.arc(x + R * 0.75, y - R * 0.6, R * 0.1, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.7); cr.fill()
    hat = spec.get('hat')
    if hat == 'pirate':   # black tricorn with a skull
        cr.move_to(x - R * 1.25, y - R * 0.55); cr.curve_to(x - R * 0.9, y - R * 1.75, x + R * 0.9, y - R * 1.75, x + R * 1.25, y - R * 0.55)
        cr.curve_to(x + R * 0.6, y - R * 0.85, x - R * 0.6, y - R * 0.85, x - R * 1.25, y - R * 0.55); cr.close_path()
        cr.set_source_rgba(*hexc(spec.get('hat_color', '#1b1712'))); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.arc(x, y - R * 1.12, R * 0.17, 0, 2 * math.pi); cr.set_source_rgba(0.96, 0.96, 0.96, 1); cr.fill()
        for s in (-1, 1): cr.arc(x + s * R * 0.06, y - R * 1.14, R * 0.045, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
    elif hat == 'tricorn':   # 18th-century gentleman
        cr.move_to(x - R * 1.15, y - R * 0.6); cr.curve_to(x - R * 0.8, y - R * 1.45, x + R * 0.8, y - R * 1.45, x + R * 1.15, y - R * 0.6)
        cr.curve_to(x + R * 0.5, y - R * 0.82, x - R * 0.5, y - R * 0.82, x - R * 1.15, y - R * 0.6); cr.close_path()
        cr.set_source_rgba(*hexc(spec.get('hat_color', '#3d2b1f'))); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.move_to(x - R * 1.05, y - R * 0.66); cr.curve_to(x - R * 0.5, y - R * 0.86, x + R * 0.5, y - R * 0.86, x + R * 1.05, y - R * 0.66); cr.set_source_rgba(*hexc('#ffbe0b')); cr.set_line_width(lw * 0.8); cr.stroke()
    elif hat == 'tophat':
        round_rect(cr, x - R * 0.55, y - R * 1.75, R * 1.1, R * 1.0, R * 0.08); cr.set_source_rgba(*hexc(spec.get('hat_color', '#1b1712'))); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.rectangle(x - R * 0.55, y - R * 0.98, R * 1.1, R * 0.16); cr.set_source_rgba(*hexc('#e63946')); cr.fill()
        cr.save(); cr.translate(x, y - R * 0.78); cr.scale(R * 1.0, R * 0.14); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*hexc(spec.get('hat_color', '#1b1712'))); cr.fill_preserve(); ink_stroke(cr, lw)
    elif hat == 'hardhat':
        cr.arc(x, y - R * 0.55, R * 0.85, math.pi, 2 * math.pi); cr.close_path(); cr.set_source_rgba(*hexc('#ffbe0b')); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.rectangle(x - R * 1.0, y - R * 0.6, R * 2.0, R * 0.14); cr.set_source_rgba(*hexc('#ffbe0b')); cr.fill_preserve(); ink_stroke(cr, lw)
    elif hat == 'santa':   # red Santa hat with white trim and a bobble flopping to the side
        cr.move_to(x - R * 1.0, y - R * 0.62); cr.curve_to(x - R * 0.6, y - R * 1.9, x + R * 0.9, y - R * 1.7, x + R * 1.35, y - R * 0.9 + math.sin(t * 3) * R * 0.05)
        cr.curve_to(x + R * 0.7, y - R * 1.05, x + R * 0.5, y - R * 0.9, x + R * 1.0, y - R * 0.62); cr.close_path(); cr.set_source_rgba(*hexc('#d62828')); cr.fill_preserve(); ink_stroke(cr, lw)
        round_rect(cr, x - R * 1.08, y - R * 0.78, R * 2.16, R * 0.3, R * 0.14); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
        cr.arc(x + R * 1.38, y - R * 0.88 + math.sin(t * 3) * R * 0.05, R * 0.2, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
    elif hat == 'mitre':   # a bishop's mitre (Saint Nicholas): tall pointed hat with a gold cross
        cr.move_to(x - R * 0.75, y - R * 0.6); cr.line_to(x - R * 0.7, y - R * 1.6); cr.line_to(x, y - R * 2.2); cr.line_to(x + R * 0.7, y - R * 1.6); cr.line_to(x + R * 0.75, y - R * 0.6); cr.close_path()
        cr.set_source_rgba(*hexc(spec.get('hat_color', '#f8f9fa'))); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.move_to(x, y - R * 1.75); cr.line_to(x, y - R * 1.05); cr.move_to(x - R * 0.22, y - R * 1.45); cr.line_to(x + R * 0.22, y - R * 1.45); cr.set_source_rgba(*hexc('#ffbe0b')); cr.set_line_width(lw * 1.6); cr.stroke()
    elif hat == 'bandana':
        cr.arc(x, y - R * 0.2, R * 1.0, math.pi * 1.05, math.pi * 1.95); cr.close_path(); cr.set_source_rgba(*hexc(spec.get('hat_color', '#e63946'))); cr.fill_preserve(); ink_stroke(cr, lw)
        for i in range(5): cr.arc(x - R * 0.6 + i * R * 0.3, y - R * 0.6 - (i % 2) * R * 0.15, R * 0.05, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
        cr.move_to(x - R * 0.95, y - R * 0.35); cr.line_to(x - R * 1.35, y - R * 0.1 + math.sin(t * 5) * R * 0.08); cr.line_to(x - R * 1.2, y - R * 0.45); cr.close_path(); cr.set_source_rgba(*hexc(spec.get('hat_color', '#e63946'))); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)


# ---------------------------------------------------------------- critters (frog, toad, tadpole)
def draw_shovel(cr, hx, hy, L, ang):
    """a shovel held at (hx, hy): handle of length L, blade at the far end, rotated by ang"""
    cr.save(); cr.translate(hx, hy); cr.rotate(ang)
    cr.move_to(-L * 0.25, 0); cr.line_to(L * 0.75, 0); ink_stroke(cr, L * 0.11)
    cr.move_to(-L * 0.25, 0); cr.line_to(L * 0.75, 0); cr.set_source_rgba(*hexc('#b07a45')); cr.set_line_width(L * 0.06); cr.stroke()
    cr.move_to(-L * 0.25, -L * 0.09); cr.line_to(-L * 0.25, L * 0.09); ink_stroke(cr, L * 0.09)   # grip
    cr.save(); cr.translate(L * 0.95, 0)
    cr.move_to(-L * 0.22, -L * 0.17); cr.line_to(L * 0.12, -L * 0.2); cr.curve_to(L * 0.32, -L * 0.1, L * 0.32, L * 0.1, L * 0.12, L * 0.2); cr.line_to(-L * 0.22, L * 0.17); cr.close_path()
    cr.set_source_rgba(*hexc('#c9d3dc')); cr.fill_preserve(); ink_stroke(cr, L * 0.05)
    cr.move_to(-L * 0.12, -L * 0.08); cr.line_to(L * 0.1, -L * 0.1); cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(L * 0.04); cr.stroke()
    cr.restore(); cr.restore()

def draw_frog(cr, x, y, R, t, mo, it):
    col = it.get('color', '#5cc461'); dark = mix(col, 0.72); lw = R * 0.08
    toad = it.get('kind') == 'toad'; pose = it.get('_pose', 'down'); look = it.get('look', 0.0) * R * 0.1
    stand = pose in ('stand', 'proud'); seed = it.get('seed', 0)
    hop = abs(math.sin(t * 6 + seed)) * R * 0.05 * (1 if mo > 0.1 else 0.2)
    cr.save(); cr.translate(x, y); cr.scale(R * 1.15, R * 0.16); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0, 0, 0, 0.2); cr.fill()
    y -= hop
    if stand:   # long legs, body lifted
        by = y - R * 1.75; bw, bh = R * 0.85, R * 0.95
        for sgn in (-1, 1):
            cr.move_to(x + sgn * R * 0.3, by + bh * 0.6); cr.line_to(x + sgn * R * 0.4, y - R * 0.08); ink_stroke(cr, R * 0.26)
            cr.move_to(x + sgn * R * 0.3, by + bh * 0.6); cr.line_to(x + sgn * R * 0.4, y - R * 0.08); cr.set_source_rgba(*hexc(col)); cr.set_line_width(R * 0.16); cr.stroke()
            cr.save(); cr.translate(x + sgn * R * 0.55, y - R * 0.05); cr.scale(R * 0.3, R * 0.1); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*dark); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
    else:
        by = y - R * 0.8; bw, bh = R, R * 0.78
        for sgn in (-1, 1):
            cr.save(); cr.translate(x + sgn * R * 0.72, y - R * 0.25); cr.scale(R * 0.42, R * 0.27); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*dark); cr.fill_preserve(); ink_stroke(cr, lw)
            cr.save(); cr.translate(x + sgn * R * 0.95, y - R * 0.04); cr.scale(R * 0.3, R * 0.09); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); ink_stroke(cr, lw * 0.8)
    # body
    cr.save(); cr.translate(x, by); cr.scale(bw, bh); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); ink_stroke(cr, lw * 1.2)
    cr.save(); cr.translate(x, by + bh * 0.3); cr.scale(bw * 0.62, bh * 0.55); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*mix(col, 1.45)); cr.fill()
    if toad:
        rs = np.random.RandomState(4)
        for k in range(9):
            a = rs.rand() * math.pi * 2; rr = rs.rand() * 0.8
            cr.arc(x + math.cos(a) * bw * rr, by + math.sin(a) * bh * rr * 0.8 - bh * 0.1, R * 0.05, 0, 2 * math.pi); cr.set_source_rgba(*mix(col, 0.6)); cr.fill()
    # arms
    sh_y = by + bh * 0.05; sw = math.sin(t * 7 + seed)
    hands = {'down': [(-1.05, 0.55), (1.05, 0.55)], 'talk': [(-1.25, 0.1 + 0.25 * sw), (1.3, -0.1 - 0.3 * math.sin(t * 5.5))],
             'point': [(-1.0, 0.55), (1.6, -0.35)], 'dig': [(-0.9, 0.2), (1.1, 0.25)], 'stand': [(-1.25, -0.6 + 0.1 * sw), (1.25, -0.6 - 0.1 * sw)],
             'proud': [(-0.9, 0.35), (0.9, 0.35)], 'shrug': [(-1.35, -0.25), (1.35, -0.25)], 'up': [(-1.2, -1.1), (1.2, -1.1)]}[pose]
    if pose == 'dig':   # the scoop: swing down, lift, toss
        ph = (t * 1.6 + seed) % 1.0; swing = math.sin(ph * 2 * math.pi)
        hands = [(-0.75, 0.15 - 0.35 * swing), (1.1, 0.3 - 0.45 * swing)]
    for sgn, (hx, hy) in zip((-1, 1), hands):
        sx, sy = x + sgn * bw * 0.8, sh_y; ex, ey = x + hx * R, sh_y + hy * R
        cr.move_to(sx, sy); cr.curve_to((sx + ex) / 2, sy + R * 0.25, (sx + ex) / 2, ey, ex, ey); ink_stroke(cr, R * 0.2)
        cr.move_to(sx, sy); cr.curve_to((sx + ex) / 2, sy + R * 0.25, (sx + ex) / 2, ey, ex, ey); cr.set_source_rgba(*hexc(col)); cr.set_line_width(R * 0.11); cr.stroke()
        for f in (-0.5, 0, 0.5):
            cr.arc(ex + math.cos(f - (0.4 if sgn < 0 else -0.4) + (math.pi if sgn < 0 else 0)) * R * 0.1, ey + math.sin(f) * R * 0.1, R * 0.075, 0, 2 * math.pi)
            cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); ink_stroke(cr, lw * 0.5)
    if it.get('shovel'):
        lx_, ly_ = x + hands[0][0] * R, sh_y + hands[0][1] * R; rx_, ry_ = x + hands[1][0] * R, sh_y + hands[1][1] * R
        ang = math.atan2(ry_ - ly_, rx_ - lx_) + 0.35
        if pose == 'dig': ang += 0.5 * math.sin(((t * 1.6 + seed) % 1.0) * 2 * math.pi)
        draw_shovel(cr, lx_, ly_, R * 1.35, ang)
    # eyes on top
    blink = (t * 0.9 + seed * 0.41) % 3.3 < 0.12
    for sgn in (-1, 1):
        ex, ey = x + sgn * bw * 0.45, by - bh * 0.78; er = R * 0.3
        cr.arc(ex, ey, er, 0, 2 * math.pi); cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.arc(ex, ey, er * 0.74, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
        if blink: cr.move_to(ex - er * 0.6, ey); cr.line_to(ex + er * 0.6, ey); ink_stroke(cr, lw)
        else:
            pr = er * (0.46 if it.get('expr') == 'wow' else 0.36)
            cr.arc(ex + look + sgn * er * 0.08, ey + er * 0.05, pr, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
            cr.arc(ex + look + sgn * er * 0.08 + pr * 0.35, ey - pr * 0.3, pr * 0.3, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
            if toad or it.get('expr') in ('smug', 'flat'):   # heavy sleepy lids
                cr.save(); cr.arc(ex, ey, er * 0.78, 0, 2 * math.pi); cr.clip(); cr.rectangle(ex - er, ey - er, er * 2, er * 1.0); cr.set_source_rgba(*mix(col, 0.9)); cr.fill(); cr.restore()
                cr.move_to(ex - er * 0.74, ey); cr.line_to(ex + er * 0.74, ey); ink_stroke(cr, lw)
        if it.get('expr') == 'angry' or it.get('expr') == 'serious':
            cr.move_to(ex - er * 0.8, ey - er * (1.1 if sgn < 0 else 0.75)); cr.line_to(ex + er * 0.8, ey - er * (0.75 if sgn < 0 else 1.1)); ink_stroke(cr, lw * 1.3)
    for sgn in (-1, 1):
        cr.save(); cr.translate(x + sgn * bw * 0.62, by - bh * 0.05); cr.scale(R * 0.14, R * 0.07); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 0.42, 0.5, 0.45); cr.fill()
    my = by - bh * 0.12
    if mo > 0.05:
        cr.save(); cr.translate(x + look * 0.5, my + R * 0.05); cr.scale(R * 0.42, R * (0.05 + 0.26 * mo)); cr.arc(0, 0, 1, 0, math.pi); cr.close_path(); cr.restore()
        cr.set_source_rgba(0.42, 0.08, 0.12, 1); cr.fill_preserve(); ink_stroke(cr, lw)
        cr.save(); cr.translate(x + look * 0.5, my + R * (0.05 + 0.18 * mo)); cr.scale(R * 0.2, R * 0.07 * mo + 0.01); cr.arc(0, 0, 1, math.pi, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 0.45, 0.5, 1); cr.fill()
    elif toad: cr.move_to(x - R * 0.45, my + R * 0.06); cr.line_to(x + R * 0.45, my + R * 0.06); ink_stroke(cr, lw * 1.2)
    else: cr.arc(x, my - R * 0.15, R * 0.42, 0.22 * math.pi, 0.78 * math.pi); ink_stroke(cr, lw * 1.2)

def draw_tadpole(cr, x, y, R, t, seed=0):
    cr.move_to(x + R * 0.8, y)
    for k in range(1, 9):
        u = k / 8; cr.line_to(x + R * (0.8 + u * 1.8), y + math.sin(t * 14 + u * 5 + seed) * R * 0.35 * u)
    ink_stroke(cr, R * 0.35)
    cr.save(); cr.translate(x, y); cr.scale(R, R * 0.8); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0.2, 0.2, 0.27, 1); cr.fill_preserve(); ink_stroke(cr, R * 0.15)
    cr.arc(x - R * 0.35, y - R * 0.25, R * 0.3, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
    cr.arc(x - R * 0.42, y - R * 0.25, R * 0.14, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
    cr.arc(x - R * 0.2, y + R * 0.3, R * 0.25, 0.1, math.pi - 0.1); ink_stroke(cr, R * 0.1)

# ---------------------------------------------------------------- items
def float_off(t, x, amt):
    return math.sin(t * 1.7 + x * 9.1) * amt, math.sin(t * 1.3 + x * 5.3) * 0.03

def draw_item(cr, it, t, ctx):
    W, H = ctx['W'], ctx['H']
    t_in, t_out = it['_in'], it['_out']
    u = (t - t_in) / 0.38
    if u < 0 or t >= t_out + 0.25: return
    anim = it.get('anim', 'fade' if (it['type'] in PROPS.FULLFRAME or it['type'] in PROPS2.FULLFRAME or it['type'] in ('draw', 'clip')) else 'pop')
    pop = back_out(u, 2.4) if anim == 'pop' else elastic(u) if anim == 'bounce' else smooth(u)
    leave = smooth((t - t_out) / 0.25) if t > t_out else 0.0
    x, y = it.get('x', 0.5) * W, it.get('y', 0.5) * H
    if it.get('_xs'):   # walk: x keyframes
        xs = it['_xs']; x = xs[0][1] * W
        for (ta, va), (tb, vb) in zip(xs, xs[1:]):
            if ta <= t < tb: x = (va + (vb - va) * smooth((t - ta) / max(0.01, tb - ta))) * W
            elif t >= tb: x = vb * W
    if it.get('_ys'):   # vertical keyframes (offset, fraction of H)
        ys = it['_ys']; dy = ys[0][1]
        for (ta, va), (tb, vb) in zip(ys, ys[1:]):
            if ta <= t < tb: dy = va + (vb - va) * smooth((t - ta) / max(0.01, tb - ta))
            elif t >= tb: dy = vb
        y += dy * H
    if it.get('arc_from') and t - t_in < 0.7:   # fly in along a hop from another point
        g = ease_out((t - t_in) / 0.7); x0, y0 = it['arc_from'][0] * W, it['arc_from'][1] * H
        x, y = x0 + (x - x0) * g, y0 + (y - y0) * g - math.sin(math.pi * g) * H * it.get('arc_h', 0.2)
    s = it.get('s', 0.2) * W
    k = it['type']
    fl = it.get('float', k in ('emoji', 'img', 'text', 'counter', 'sticker'))
    dy, drot = float_off(t, it.get('x', 0.5) + it.get('y', 0.5), H * 0.006) if fl else (0, 0)
    y += dy
    cr.save()
    if it.get('spin') or it.get('wobble'):
        ang = math.radians(it.get('spin', 0) * (t - t_in) + it.get('wobble', 0) * math.sin((t - t_in) * it.get('wobble_hz', 8)))
        cr.translate(x, y); cr.rotate(ang); cr.translate(-x, -y)
    sc = max(0.001, pop * (1 - leave))
    if anim in ('pop', 'bounce'): cr.translate(x, y); cr.rotate((1 - min(1, pop)) * 0.35 + drot * 0.5); cr.scale(sc, sc); cr.translate(-x, -y)
    elif anim == 'slide': cr.translate((1 - ease_out(u)) * W * 0.7 * (1 if it.get('from', 'right') == 'right' else -1), 0)
    elif anim == 'drop': cr.translate(0, -(1 - back_out(u, 1.3)) * H * 0.6)
    elif anim == 'fade': pass
    if k == 'emoji' and it.get('_reveal') and t < it['_reveal']:   # a guessing-game silhouette
        surf = emoji_surface(it['e'], s * 1.0); sc2 = s / surf.get_width()
        cr.translate(x, y); cr.rotate(math.sin(t * 3) * 0.04); cr.scale(sc2, sc2)
        cr.set_source_rgba(*hexc(it.get('shadow_color', '#1d2350'))); cr.mask_surface(surf, -surf.get_width() / 2, -surf.get_height() / 2)
    elif k == 'emoji':
        if it.get('_reveal'):
            b = 1 + 0.35 * math.exp(-(t - it['_reveal']) * 6) * math.cos((t - it['_reveal']) * 18); cr.translate(x, y); cr.scale(b, b); cr.translate(-x, -y)
        surf = emoji_surface(it['e'], s * 1.0)
        if it.get('talk_sents') is not None and ctx['cur_sent'](t) in it['talk_sents']:   # an emoji character bobs while it speaks
            m = ctx['mouth'](t); cr.translate(x, y + s * 0.5); cr.scale(1 - 0.05 * m, 1 + 0.1 * m); cr.rotate(math.sin(t * 9) * 0.04 * m); cr.translate(-x, -(y + s * 0.5))
        blit_center(cr, surf, x, y, s, math.radians(it.get('rot', 0)), key=('e', it['e'], int(s)) if it.get('sticker', True) else None, border_frac=0.07)
    elif k == 'img':
        surf = image_surface(it['path'])
        blit_center(cr, surf, x, y, s, math.radians(it.get('rot', 0)), key=('i', it['path'], int(s)) if it.get('sticker', True) else None, border_frac=0.03)
    elif k == 'text':
        draw_text(cr, it['text'], x, y, it.get('size', 0.06) * W, it.get('color', '#1b1712'), maxw=it.get('maxw', 0.86) * W, box=it.get('box'), outline=it.get('outline'))
    elif k == 'punch':   # a word slammed onto the screen
        g = clamp((t - t_in) / 0.16); scl = 2.8 - 1.8 * ease_out(g) + (0.08 * math.sin((t - t_in - 0.16) * 30) * math.exp(-(t - t_in) * 8) if g >= 1 else 0)
        cr.translate(x, y); cr.rotate(math.radians(it.get('rot', -5))); cr.scale(scl / max(0.001, sc), scl / max(0.001, sc)); cr.translate(-x, -y)
        bx_ = it.get('box', ctx['accent'](it)); draw_text(cr, it['text'], x, y, it.get('size', 0.11) * W, it.get('color', '#1b1712' if str(bx_).lower() in ('#ffffff', '#fff', '#ffbe0b', '#ffd166') else '#ffffff'), maxw=0.9 * W, box=it.get('box', ctx['accent'](it)), outline=None if it.get('box', 1) else '#1b1712')
    elif k == 'list':
        size = it.get('size', 0.05) * W; gap = size * it.get('gap', 2.0)
        for i, line in enumerate(it['items']):
            ti = it['_times'][i]
            if t < ti: continue
            v = max(0.001, back_out((t - ti) / 0.3, 2.2)); yy = y + i * gap; xx = x + (1 - ease_out((t - ti) / 0.3)) * -W * 0.3
            cr.save(); cr.translate(xx, yy)
            tw = cr.text_extents(line).x_advance if False else None
            set_font(cr, size); tw = cr.text_extents(line).x_advance
            round_rect(cr, -size * 0.4 + size * 0.1, -size * 0.85 + size * 0.14, tw + size * 2.4, size * 1.7, size * 0.5); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
            round_rect(cr, -size * 0.4, -size * 0.85, tw + size * 2.4, size * 1.7, size * 0.5); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); ink_stroke(cr, size * 0.09)
            cr.arc(size * 0.5, 0, size * 0.5, 0, 2 * math.pi); cr.set_source_rgba(*hexc(ACCENTS[i % len(ACCENTS)])); cr.fill_preserve(); ink_stroke(cr, size * 0.08)
            if it.get('bullet'): es = emoji_surface(it['bullet'], size); blit_center(cr, es, size * 0.5, 0, size * 0.75)
            else: draw_text(cr, str(i + 1), size * 0.5, 0, size * 0.62, '#ffffff', shadow=False)
            draw_text(cr, line, size * 1.4, 0, size, it.get('color', '#1b1712'), align='left', shadow=False)
            cr.restore()
    elif k == 'arrow':
        (x0, y0), (x1, y1) = [(p[0] * W, p[1] * H) for p in (it['from'], it['to'])]
        g = ease_out((t - t_in) / 0.4); xe, ye = x0 + (x1 - x0) * g, y0 + (y1 - y0) * g
        bend = it.get('bend', 0.15); mx, my = (x0 + xe) / 2 - (ye - y0) * bend, (y0 + ye) / 2 + (xe - x0) * bend
        lw = it.get('w', 0.014) * W; col = hexc(it.get('color', '#1b1712'))
        for pas in (0, 1):
            cr.move_to(x0, y0); cr.curve_to(mx, my, mx, my, xe, ye)
            cr.set_source_rgba(*(INK + (1,)) if pas == 0 else col); cr.set_line_width(lw * (1.6 if pas == 0 else 1)); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            a = math.atan2(ye - my, xe - mx); hl = lw * 3.4 * (1.15 if pas == 0 else 1)
            cr.move_to(xe + math.cos(a) * lw * 0.6 * (1 - pas), ye + math.sin(a) * lw * 0.6 * (1 - pas)); cr.line_to(xe - hl * math.cos(a - 0.55), ye - hl * math.sin(a - 0.55)); cr.line_to(xe - hl * math.cos(a + 0.55), ye - hl * math.sin(a + 0.55)); cr.close_path(); cr.fill()
    elif k == 'counter':
        g = ease_out((t - t_in) / it.get('dur', 1.2)); v = it.get('from', 0) + (it['to'] - it.get('from', 0)) * g
        dec = it.get('decimals', 0); num = f'{v:,.{dec}f}'.replace(',', it.get('sep', ' '))
        bump = 1 + 0.12 * math.exp(-max(0, t - t_in - it.get('dur', 1.2)) * 10) * (g >= 1)
        cr.translate(x, y); cr.scale(bump, bump); cr.translate(-x, -y)
        draw_text(cr, it.get('prefix', '') + num + it.get('suffix', ''), x, y, it.get('size', 0.12) * W, it.get('color', '#ffffff'), box=it.get('box'), outline=it.get('outline', '#1b1712' if not it.get('box') else None))
    elif k == 'bars':
        bw, bh = it.get('w', 0.7) * W, it.get('h', 0.3) * H; vals = it['values']; n = len(vals); mx = max(vals) or 1
        cols = it.get('colors', ACCENTS); slot = bw / n; x0 = x - bw / 2
        round_rect(cr, x0 - slot * 0.25, y - bh - W * 0.09, bw + slot * 0.5, bh + W * 0.17, W * 0.03); cr.set_source_rgba(1, 1, 1, 0.85); cr.fill_preserve(); ink_stroke(cr, W * 0.006)
        cr.move_to(x0 - slot * 0.1, y); cr.line_to(x0 + bw + slot * 0.1, y); ink_stroke(cr, W * 0.006)
        for i, v in enumerate(vals):
            g = elastic((t - t_in - i * 0.18) / 0.9); hh = bh * v / mx * max(0, g)
            round_rect(cr, x0 + slot * (i + 0.15), y - hh, slot * 0.7, max(1, hh), min(slot * 0.14, max(1, hh) / 2))
            cr.set_source_rgba(*hexc(cols[i % len(cols)])); cr.fill_preserve(); ink_stroke(cr, W * 0.006)
            if hh > 4: round_rect(cr, x0 + slot * (i + 0.22), y - hh + W * 0.01, slot * 0.12, max(1, hh - W * 0.03), slot * 0.06); cr.set_source_rgba(1, 1, 1, 0.3); cr.fill()
            if g > 0.5:
                draw_text(cr, it.get('labels', [''] * n)[i], x0 + slot * (i + 0.5), y + W * 0.04, W * 0.034, shadow=False)
                draw_text(cr, it.get('fmt', '{}').format(v), x0 + slot * (i + 0.5), y - hh - W * 0.035, W * 0.045, shadow=False)
    elif k == 'mascot':
        R = s * 0.5
        spec = {**ctx['mascots'].get(it.get('who', 'host'), {}), **it.get('spec', {})}
        sents = it.get('talk_sents'); speaking = it.get('talk', True) and (sents is None or ctx['cur_sent'](t) in sents)
        mo = ctx['mouth'](t) if speaking else 0.0
        expr, ep = it.get('expr', 'happy'), 0.0
        if isinstance(expr, list):
            past = [(tt, e) for (tt, e) in it['_exprs'] if tt <= t]; expr = past[-1][1] if past else it['_exprs'][0][1]
            if past: ep = clamp(1 - (t - past[-1][0]) / 0.35)
        pose = it.get('pose', 'down')
        if isinstance(pose, list):
            past = [(tt, p) for (tt, p) in it['_poses'] if tt <= t]; pose = past[-1][1] if past else it['_poses'][0][1]
        for key, kf in it.get('_kf', {}).items():   # keyframed spec values, linear between keys
            v = kf[0][1]
            for (ta, va), (tb, vb) in zip(kf, kf[1:]):
                if ta <= t < tb: v = va + (vb - va) * clamp((t - ta) / max(0.01, tb - ta)) if isinstance(va, (int, float)) else va
                elif t >= tb: v = vb
            spec[key] = v
        if spec.get('red'):
            r0, g0, b0, _ = hexc(spec.get('skin', '#fff6e8')); k_ = clamp(spec['red']) * 0.72
            spec['skin'] = '#%02x%02x%02x' % (int(255 * (r0 + (1.0 - r0) * k_ * 0.9)), int(255 * g0 * (1 - 0.55 * k_)), int(255 * b0 * (1 - 0.55 * k_)))
        if it.get('flip'): cr.translate(x, 0); cr.scale(-1, 1); cr.translate(-x, 0)
        draw_mascot(cr, x, y - R * 3.55, R, spec, t, mo, expr, pose, it.get('look', 0.0), seed=sum(map(ord, it.get('who', 'host'))) % 7, pop=ep)
    elif k == 'car':   # white hatchback, side view, nose to the left; door: 0 closed .. 1 open
        L = s; lw2 = L * 0.012; col = it.get('color', '#f4f4f2'); door = it.get('_door', it.get('door', 0))
        if it.get('_kf'):
            for key, kf in it['_kf'].items():
                v = kf[0][1]
                for (ta, va), (tb, vb) in zip(kf, kf[1:]):
                    if ta <= t < tb: v = va + (vb - va) * smooth((t - ta) / max(0.01, tb - ta))
                    elif t >= tb: v = vb
                if key == 'door': door = v
                if key == 'dx': x += v * W
        bump = math.sin(t * 20) * L * 0.004 * it.get('shake', 0)
        cr.translate(x, y + bump)
        cr.save(); cr.scale(L * 0.55, L * 0.05); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0, 0, 0, 0.22); cr.fill()
        cr.move_to(-L * 0.5, -L * 0.09); cr.line_to(-L * 0.5, -L * 0.2); cr.curve_to(-L * 0.48, -L * 0.25, -L * 0.4, -L * 0.26, -L * 0.28, -L * 0.27)
        cr.line_to(-L * 0.16, -L * 0.4); cr.line_to(L * 0.3, -L * 0.41); cr.curve_to(L * 0.42, -L * 0.4, L * 0.47, -L * 0.34, L * 0.48, -L * 0.26); cr.line_to(L * 0.5, -L * 0.09); cr.close_path()
        cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); ink_stroke(cr, lw2 * 1.4)
        for (a0, a1) in ((-0.15, 0.08), (0.11, 0.38)):   # windows
            cr.move_to(L * a0 + (L * 0.02 if a0 < 0 else 0), -L * 0.28); cr.line_to(L * a0 + (L * 0.05 if a0 < 0 else 0), -L * 0.38); cr.line_to(L * a1, -L * 0.385); cr.line_to(L * a1 + L * 0.04, -L * 0.28); cr.close_path()
            cr.set_source_rgba(*hexc('#8ecae6')); cr.fill_preserve(); ink_stroke(cr, lw2)
        cr.arc(-L * 0.46, -L * 0.19, L * 0.022, 0, 2 * math.pi); cr.set_source_rgba(*hexc('#ffd166')); cr.fill_preserve(); ink_stroke(cr, lw2 * 0.6)
        for wx in (-0.3, 0.3):
            cr.arc(L * wx, -L * 0.1, L * 0.1, 0, 2 * math.pi); cr.set_source_rgba(*hexc('#22252b')); cr.fill_preserve(); ink_stroke(cr, lw2)
            cr.arc(L * wx, -L * 0.1, L * 0.045, 0, 2 * math.pi); cr.set_source_rgba(*hexc('#c9d3dc')); cr.fill()
        if door > 0.02:   # the driver's door swings open toward the viewer
            cr.rectangle(-L * 0.12, -L * 0.38, L * 0.23, L * 0.27); cr.set_source_rgba(0.22, 0.24, 0.28, 1); cr.fill_preserve(); ink_stroke(cr, lw2)
            round_rect(cr, L * 0.0, -L * 0.33, L * 0.08, L * 0.2, L * 0.02); cr.set_source_rgba(*hexc('#6b4f3f')); cr.fill_preserve(); ink_stroke(cr, lw2 * 0.7)   # seat
            cr.arc(-L * 0.06, -L * 0.3, L * 0.035, 0, 2 * math.pi); ink_stroke(cr, lw2 * 1.2)   # steering wheel
            w_ = L * 0.23 * (1 - 0.6 * door); x0 = -L * 0.12 - L * 0.02 * door
            cr.move_to(x0, -L * 0.11); cr.line_to(x0, -L * 0.38); cr.line_to(x0 - w_, -L * 0.38 + L * 0.05 * door); cr.line_to(x0 - w_, -L * 0.11 + L * 0.04 * door); cr.close_path()
            cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); ink_stroke(cr, lw2 * 1.2)
            cr.move_to(x0 - w_ * 0.15, -L * 0.36); cr.line_to(x0 - w_ * 0.85, -L * 0.355 + L * 0.04 * door); cr.line_to(x0 - w_ * 0.85, -L * 0.28 + L * 0.03 * door); cr.line_to(x0 - w_ * 0.15, -L * 0.28); cr.close_path()
            cr.set_source_rgba(*hexc('#8ecae6')); cr.fill_preserve(); ink_stroke(cr, lw2 * 0.8)
        else:
            cr.move_to(-L * 0.12, -L * 0.11); cr.line_to(-L * 0.12, -L * 0.28); ink_stroke(cr, lw2); cr.move_to(L * 0.11, -L * 0.11); cr.line_to(L * 0.11, -L * 0.28); ink_stroke(cr, lw2)
            cr.move_to(L * 0.0, -L * 0.24); cr.line_to(L * 0.06, -L * 0.24); ink_stroke(cr, lw2 * 1.5)
    elif k == 'policecap':
        R = s * 0.5; cr.translate(x, y); draw_police_cap(cr, R, R * 0.095)
    elif k == 'tumbleweed':
        R = s * 0.5; rs_ = np.random.RandomState(3)
        for kk in range(26):
            a0 = rs_.rand() * 6.28; r0 = R * (0.3 + 0.7 * rs_.rand())
            cr.arc(x + math.cos(a0) * R * 0.15, y + math.sin(a0) * R * 0.15, r0, a0, a0 + 2.2 + rs_.rand() * 2); cr.set_source_rgba(*hexc('#a3753c' if kk % 2 else '#7f5a2e')); cr.set_line_width(R * 0.06); cr.stroke()
    elif k == 'halo':
        R = s * 0.5; g = 0.5 + 0.5 * math.sin(t * 6)
        cr.save(); cr.translate(x, y); cr.scale(R, R * 0.28); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(1, 0.86, 0.2, 0.25 + 0.2 * g); cr.set_line_width(R * 0.5); cr.stroke_preserve(); cr.set_source_rgba(1, 0.8, 0.1, 1); cr.set_line_width(R * 0.14); cr.stroke()
    elif k == 'bottle':   # an empty clear bottle with a label
        R = s * 0.5; cr.translate(x, y); cr.rotate(math.radians(it.get('rot', 0)))
        cr.move_to(-R * 0.12, -R * 1.0); cr.line_to(R * 0.12, -R * 1.0); cr.line_to(R * 0.12, -R * 0.55); cr.curve_to(R * 0.38, -R * 0.45, R * 0.38, -R * 0.35, R * 0.38, -R * 0.2)
        cr.line_to(R * 0.38, R * 0.9); cr.line_to(-R * 0.38, R * 0.9); cr.line_to(-R * 0.38, -R * 0.2); cr.curve_to(-R * 0.38, -R * 0.35, -R * 0.38, -R * 0.45, -R * 0.12, -R * 0.55); cr.close_path()
        cr.set_source_rgba(0.85, 0.93, 0.95, 0.9); cr.fill_preserve(); ink_stroke(cr, R * 0.07)
        cr.rectangle(-R * 0.38, R * 0.05, R * 0.76, R * 0.4); cr.set_source_rgba(*hexc('#e63946')); cr.fill_preserve(); ink_stroke(cr, R * 0.04)
        cr.rectangle(-R * 0.14, -R * 1.12, R * 0.28, R * 0.14); cr.set_source_rgba(*hexc('#ffc300')); cr.fill_preserve(); ink_stroke(cr, R * 0.04)
        cr.move_to(-R * 0.25, -R * 0.15); cr.line_to(-R * 0.25, R * 0.7); cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(R * 0.07); cr.stroke()
    elif k == 'steamburst':   # a big angry puff that blows up and fades
        R = s * 0.5; u = clamp((t - t_in) / 0.7)
        for kk, (dx_, dy_) in enumerate(((-1, 0), (1, 0), (-0.7, -0.6), (0.7, -0.6))):
            px, py = x + dx_ * R * (0.4 + 0.9 * u), y + dy_ * R * (0.4 + 0.9 * u) - u * R * 0.4
            cr.arc(px, py, R * (0.18 + 0.32 * u), 0, 2 * math.pi); cr.set_source_rgba(0.97, 0.97, 0.99, 0.95 * (1 - u)); cr.fill_preserve(); cr.set_source_rgba(*INK, 0.7 * (1 - u)); cr.set_line_width(R * 0.03); cr.stroke()
    elif k == 'block':   # a prefab apartment block (panelák)
        bw, bh = it.get('w', 0.3) * W, it.get('h', 0.25) * H; col = it.get('color', '#e9ecef')
        cr.rectangle(x - bw / 2, y - bh, bw, bh); cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); ink_stroke(cr, W * 0.003)
        nx, ny = it.get('cols', 6), it.get('rows', 8)
        for i in range(nx):
            for j in range(ny):
                cr.rectangle(x - bw / 2 + bw * (i + 0.25) / nx, y - bh + bh * (j + 0.3) / ny, bw * 0.5 / nx, bh * 0.45 / ny)
                cr.set_source_rgba(*hexc('#a9c6de' if (i * 7 + j * 3) % 5 else '#ffe8a3')); cr.fill()
        for j in range(ny): cr.rectangle(x - bw / 2, y - bh + bh * (j + 0.85) / ny, bw, bh * 0.04 / ny); cr.set_source_rgba(0, 0, 0, 0.12); cr.fill()
    elif k == 'newsmic':   # a TV microphone held by a reporter's arm from off screen
        ang = math.radians(it.get('angle', 0)) + math.sin(t * 2.1 + x) * 0.03; L = s
        cr.translate(x + math.sin(t * 1.7 + y) * W * 0.004, y + math.cos(t * 1.3 + x) * W * 0.004); cr.rotate(ang)
        sl = it.get('sleeve', '#f3f3f3')
        cr.rectangle(L * 0.95, -L * 0.22, L * 3, L * 0.44); cr.set_source_rgba(*hexc(sl)); cr.fill_preserve(); ink_stroke(cr, L * 0.03)
        if it.get('stripe'): cr.rectangle(L * 1.25, -L * 0.22, L * 0.18, L * 0.44); cr.set_source_rgba(*hexc(it['stripe'])); cr.fill()
        cr.arc(L * 0.88, 0, L * 0.2, 0, 2 * math.pi); cr.set_source_rgba(*hexc(it.get('hand', '#e9b48c'))); cr.fill_preserve(); ink_stroke(cr, L * 0.03)
        round_rect(cr, L * 0.15, -L * 0.07, L * 0.75, L * 0.14, L * 0.05); cr.set_source_rgba(0.2, 0.2, 0.22, 1); cr.fill_preserve(); ink_stroke(cr, L * 0.025)
        round_rect(cr, L * 0.12, -L * 0.13, L * 0.2, L * 0.26, L * 0.04); cr.set_source_rgba(*hexc(it.get('color', '#e63946'))); cr.fill_preserve(); ink_stroke(cr, L * 0.025)
        cr.arc(0, 0, L * 0.17, 0, 2 * math.pi); cr.set_source_rgba(*hexc(it.get('color', '#e63946'))); cr.fill_preserve(); ink_stroke(cr, L * 0.03)
        cr.arc(-L * 0.05, -L * 0.06, L * 0.05, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()
    elif k == 'critter':
        R = s * 0.5; kind = it.get('kind', 'frog')
        if kind == 'tadpole': draw_tadpole(cr, x, y, R * 0.3, t, it.get('seed', 0))
        else:
            sents = it.get('talk_sents'); mo = ctx['mouth'](t) if (sents is not None and ctx['cur_sent'](t) in sents) else 0.0
            pose = it.get('pose', 'down')
            if isinstance(pose, list):
                past = [(tt, p) for (tt, p) in it['_poses'] if tt <= t]; pose = past[-1][1] if past else it['_poses'][0][1]
            it['_pose'] = pose
            if it.get('flip'): cr.translate(x, 0); cr.scale(-1, 1); cr.translate(-x, 0)
            draw_frog(cr, x, y, R, t, mo, it)
    elif k in ('cateye', 'beam', 'waves'):
        def kfv(key, default):   # keyframed numeric value, smooth between keys
            kf = it.get('_kf', {}).get(key)
            if not kf: return it.get(key, default)
            v = kf[0][1]
            for (ta, va), (tb, vb) in zip(kf, kf[1:]):
                if ta <= t < tb: v = va + (vb - va) * smooth((t - ta) / max(0.01, tb - ta))
                elif t >= tb: v = vb
            return v
        if k == 'cateye':   # a big almond cat eye; open: 0 = thin slit .. 1 = wide round pupil; glow: eyeshine
            R = s * 0.5; op = clamp(kfv('open', 0.3)); gl = clamp(kfv('glow', 0.0)); lw = R * 0.07
            look = kfv('look', 0.0) * R * 0.15
            cr.translate(x, y)
            def almond():
                cr.move_to(-R, 0); cr.curve_to(-R * 0.5, -R * 0.78, R * 0.5, -R * 0.78, R, 0); cr.curve_to(R * 0.5, R * 0.78, -R * 0.5, R * 0.78, -R, 0); cr.close_path()
            if gl > 0.01:
                rg = cairo.RadialGradient(0, 0, R * 0.2, 0, 0, R * 1.6); rg.add_color_stop_rgba(0, 0.75, 1, 0.45, 0.55 * gl); rg.add_color_stop_rgba(1, 0.75, 1, 0.45, 0)
                cr.arc(0, 0, R * 1.6, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
            almond(); cr.set_source_rgba(*hexc(it.get('color', '#f2c14e'))); cr.fill_preserve(); cr.save(); cr.clip()
            ir = cairo.RadialGradient(look, 0, R * 0.05, look, 0, R * 0.75); ir.add_color_stop_rgba(0, *mix(it.get('color', '#f2c14e'), 1.25)); ir.add_color_stop_rgba(1, *mix(it.get('color', '#f2c14e'), 0.7))
            cr.arc(look, 0, R * 0.74, 0, 2 * math.pi); cr.set_source(ir); cr.fill()
            for a in range(18):   # iris fibres
                aa = a * math.pi / 9; cr.move_to(look + math.cos(aa) * R * 0.25, math.sin(aa) * R * 0.25); cr.line_to(look + math.cos(aa) * R * 0.7, math.sin(aa) * R * 0.7)
            cr.set_source_rgba(*INK, 0.12); cr.set_line_width(R * 0.02); cr.stroke()
            pw, ph = R * (0.06 + 0.5 * op), R * (0.62 - 0.1 * op)
            cr.save(); cr.translate(look, 0); cr.scale(pw, ph); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
            if gl > 0.01: cr.set_source_rgba(0.2 + 0.6 * gl, 0.25 + 0.75 * gl, 0.2 + 0.3 * gl, 1)
            else: cr.set_source_rgba(*INK, 1)
            cr.fill()
            cr.arc(look - R * 0.22, -R * 0.25, R * 0.12, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.85); cr.fill()
            cr.restore(); almond(); ink_stroke(cr, lw)
        elif k == 'beam':   # a flashlight / light cone from (x, y) toward angle deg
            L = it.get('len', 0.6) * W; ang = math.radians(kfv('angle', 0)); spread = math.radians(it.get('spread', 14))
            cr.translate(x, y); cr.rotate(ang)
            g = cairo.LinearGradient(0, 0, L, 0); c = hexc(it.get('color', '#fff3b0'))
            g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.8); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0.0)
            cr.move_to(0, -W * 0.012); cr.line_to(L, -L * math.tan(spread)); cr.line_to(L, L * math.tan(spread)); cr.line_to(0, W * 0.012); cr.close_path(); cr.set_source(g); cr.fill()
            round_rect(cr, -W * 0.07, -W * 0.016, W * 0.07, W * 0.032, W * 0.008); cr.set_source_rgba(*hexc(it.get('body', '#3a86ff'))); cr.fill_preserve(); ink_stroke(cr, W * 0.004)
        else:   # waves: sound rings spreading from a point; dir deg, arc width deg
            R = s; n = it.get('n', 4); hz = it.get('hz', 1.2); d0 = math.radians(it.get('dir', 0)); wd = math.radians(it.get('arc', 70))
            for kk in range(n):
                u = ((t - t_in) * hz + kk / n) % 1.0; r = R * (0.15 + 0.85 * u)
                cr.new_path(); cr.arc(x, y, r, d0 - wd / 2, d0 + wd / 2)
                cr.set_source_rgba(*INK, 0.9 * (1 - u)); cr.set_line_width(W * 0.011); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
                cr.new_path(); cr.arc(x, y, r, d0 - wd / 2, d0 + wd / 2)
                cc = hexc(it.get('color', '#ffbe0b')); cr.set_source_rgba(cc[0], cc[1], cc[2], 1 - u); cr.set_line_width(W * 0.006); cr.stroke()
    elif k in ('sky', 'cloud', 'skyring'):
        def kfv2(key, default):   # keyframed numeric value, smooth between keys
            kf = it.get('_kf', {}).get(key)
            if not kf: return it.get(key, default)
            v = kf[0][1]
            for (ta, va), (tb, vb) in zip(kf, kf[1:]):
                if ta <= t < tb: v = va + (vb - va) * smooth((t - ta) / max(0.01, tb - ta))
                elif t >= tb: v = vb
            return v
        def lerpc(a, b, u): ca, cb = hexc(a), hexc(b); return tuple(ca[i] + (cb[i] - ca[i]) * u for i in range(4))
        if k == 'sky':   # a full-frame sky: gradient (warm 0 = day colours, 1 = sunset colours), sun, horizon with land or sea
            warm = clamp(kfv2('warm', 0.0)); hy = it.get('horizon', 0.72) * H
            g = cairo.LinearGradient(0, 0, 0, hy)
            g.add_color_stop_rgba(0, *lerpc(it.get('top', '#4cc9f0'), it.get('top2', '#3a0ca3'), warm))
            g.add_color_stop_rgba(0.6, *lerpc(it.get('mid', '#90e0ef'), it.get('mid2', '#f72585'), warm))
            g.add_color_stop_rgba(1, *lerpc(it.get('bottom', '#caf0f8'), it.get('bottom2', '#ffb703'), warm))
            cr.rectangle(-W * 0.3, -H * 0.3, W * 1.6, hy + H * 0.3); cr.set_source(g); cr.fill()
            if it.get('stars'):
                rs_ = np.random.RandomState(5)
                for kk in range(60):
                    sx, sy = rs_.rand() * W, rs_.rand() * hy * 0.8; tw_ = 0.5 + 0.5 * math.sin(t * 2 + kk)
                    cr.arc(sx, sy, W * 0.0018 * (1 + tw_), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.4 + 0.5 * tw_); cr.fill()
            if it.get('sun', True):
                sx, sy = kfv2('sun_x', 0.5) * W, kfv2('sun_y', 0.3) * H; sr = it.get('sun_r', 0.06) * W
                scol = lerpc(it.get('sun_color', '#fff3b0'), it.get('sun_color2', '#ff6d00'), warm)
                rg = cairo.RadialGradient(sx, sy, sr * 0.5, sx, sy, sr * 3.2); rg.add_color_stop_rgba(0, scol[0], scol[1], scol[2], 0.55); rg.add_color_stop_rgba(1, scol[0], scol[1], scol[2], 0)
                cr.arc(sx, sy, sr * 3.2, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
                cr.save(); cr.rectangle(-W, -H, W * 3, hy + H); cr.clip()
                cr.arc(sx, sy, sr, 0, 2 * math.pi); cr.set_source_rgba(*scol); cr.fill_preserve(); ink_stroke(cr, W * 0.004); cr.restore()
            gcol = it.get('ground', '#2a9d8f')
            cr.rectangle(-W * 0.3, hy, W * 1.6, H * 1.3 - hy); cr.set_source_rgba(*lerpc(gcol, it.get('ground2', '#264653'), warm * 0.7)); cr.fill()
            if it.get('sea'):
                for kk in range(5):
                    yy = hy + (kk + 1) * (H - hy) / 6; off = (t * W * 0.02 * (1 + kk * 0.3)) % (W * 0.12)
                    for xx in np.arange(-W * 0.12, W * 1.1, W * 0.12):
                        cr.move_to(xx + off, yy); cr.curve_to(xx + off + W * 0.02, yy - H * 0.01, xx + off + W * 0.04, yy - H * 0.01, xx + off + W * 0.06, yy)
                    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(W * 0.003); cr.stroke()
                if it.get('sun', True) and warm > 0.2:   # sun glitter on the water
                    sx = kfv2('sun_x', 0.5) * W
                    for kk in range(6):
                        yy = hy + (kk + 0.5) * (H - hy) / 6; ww = W * (0.12 - kk * 0.012) * (0.8 + 0.2 * math.sin(t * 3 + kk))
                        cr.rectangle(sx - ww / 2, yy, ww, H * 0.006); cr.set_source_rgba(1, 0.75, 0.3, 0.6 * warm); cr.fill()
            cr.move_to(-W * 0.3, hy); cr.line_to(W * 1.3, hy); ink_stroke(cr, W * 0.004)
        elif k == 'cloud':   # kind puff (fair-weather cumulus), anvil (cumulonimbus; grow 0..1), veil (thin high sheet)
            kind = it.get('kind', 'puff'); L = s; col = hexc(it.get('color', '#ffffff')); shade = mix(it.get('color', '#ffffff'), 0.82)
            drift = it.get('drift', 0.0) * (t - t_in) * W; cr.translate(x + drift, y)
            if kind == 'veil':
                a_ = it.get('alpha', 0.55)
                for kk in range(5):
                    cr.save(); cr.translate(0, (kk - 2) * L * 0.03); cr.scale(L * 0.5, L * 0.04); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
                    cr.set_source_rgba(col[0], col[1], col[2], a_ * (0.5 if kk % 2 else 0.8)); cr.fill()
                for kk in range(7):   # fibres
                    yy = (kk - 3) * L * 0.022; cr.move_to(-L * 0.45, yy); cr.curve_to(-L * 0.15, yy - L * 0.02, L * 0.15, yy + L * 0.02, L * 0.45, yy)
                cr.set_source_rgba(1, 1, 1, a_ * 0.6); cr.set_line_width(L * 0.004); cr.stroke()
            elif kind == 'anvil':   # cauliflower tower that grows (grow 0..1) and spreads into a flat anvil top
                gr = clamp(kfv2('grow', 1.0)); hgt = L * (0.18 + 0.8 * gr); top = -hgt; tw = L * (0.2 + 0.06 * gr)
                spread = L * 0.62 * smooth((gr - 0.6) / 0.4)
                def shapes():
                    cr.new_path(); cr.rectangle(-tw, top + L * 0.08, tw * 2, hgt - L * 0.08)
                    n_ = max(2, int(hgt / (L * 0.13)))
                    for kk in range(n_ + 1):
                        yy = -kk * hgt / n_
                        for sx_ in (-1, 1): cr.new_sub_path(); cr.arc(sx_ * tw * (0.92 + 0.08 * (kk % 2)), yy - L * 0.02, L * (0.1 + 0.02 * ((kk + (sx_ > 0)) % 2)), 0, 2 * math.pi)
                    for kk in range(3): cr.new_sub_path(); cr.arc((kk - 1) * tw * 0.75, top + L * 0.06, L * 0.11, 0, 2 * math.pi)
                    for kk in range(5): cr.new_sub_path(); cr.arc((kk - 2) * L * 0.13, -L * 0.03, L * 0.1, 0, 2 * math.pi)
                    if spread > 0.01:
                        th = L * 0.1; cr.new_sub_path(); cr.move_to(-tw * 0.8, top + th * 1.6); cr.curve_to(-spread * 0.5, top + th * 0.9, -spread * 0.9, top + th * 0.4, -spread - L * 0.04, top)
                        cr.line_to(-spread * 0.95, top - th * 0.5); cr.line_to(spread * 1.1, top - th * 0.6); cr.line_to(spread * 1.2 + L * 0.04, top - th * 0.1)
                        cr.curve_to(spread * 0.9, top + th * 0.4, spread * 0.5, top + th * 0.9, tw * 0.8, top + th * 1.6); cr.close_path()
                cr.save(); cr.rectangle(-W * 2, -H * 2, W * 4, H * 2 + L * 0.02); cr.clip()
                shapes(); cr.set_source_rgba(*INK, 1); cr.set_line_width(L * 0.024); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
                shapes(); cr.set_source_rgba(*col); cr.fill()
                cr.rectangle(-L * 0.4, -L * 0.07, L * 0.8, L * 0.09); cr.clip(); shapes(); cr.set_source_rgba(*shade); cr.fill(); cr.restore()
                cr.move_to(-L * 0.36, L * 0.01); cr.line_to(L * 0.36, L * 0.01); ink_stroke(cr, L * 0.012)
                if it.get('rain'):
                    for kk in range(12):
                        xx = -L * 0.26 + kk * L * 0.047; ph = ((t * 2.2 + kk * 0.37) % 1.0)
                        cr.move_to(xx - L * 0.01 * ph, L * 0.02 + ph * L * 0.3); cr.line_to(xx - L * 0.02 - L * 0.01 * ph, L * 0.07 + ph * L * 0.3)
                    cr.set_source_rgba(*hexc('#4361ee')); cr.set_line_width(L * 0.008); cr.stroke()
                if it.get('bolt') and (int(t * 3) % 3 == 0):
                    cr.move_to(L * 0.02, -L * 0.02); cr.line_to(-L * 0.06, L * 0.14); cr.line_to(L * 0.01, L * 0.14); cr.line_to(-L * 0.05, L * 0.3)
                    cr.line_to(L * 0.09, L * 0.11); cr.line_to(L * 0.02, L * 0.11); cr.line_to(L * 0.08, -L * 0.02); cr.close_path(); cr.set_source_rgba(*hexc('#ffd60a')); cr.fill_preserve(); ink_stroke(cr, L * 0.006)
            else:   # puff
                bub = [(-0.3, -0.02, 0.15), (-0.13, -0.13, 0.2), (0.08, -0.16, 0.22), (0.27, -0.05, 0.15)]
                breath = 1 + 0.02 * math.sin(t * 1.5 + x)
                cr.save(); cr.scale(breath, breath)
                for bx_, by_, br_ in bub: cr.new_sub_path(); cr.arc(bx_ * L, by_ * L, br_ * L, 0, 2 * math.pi)
                cr.new_sub_path(); round_rect(cr, -L * 0.42, -L * 0.1, L * 0.84, L * 0.14, L * 0.07)
                cr.set_source_rgba(*col); cr.fill()
                for bx_, by_, br_ in bub: cr.new_sub_path(); cr.arc(bx_ * L, by_ * L, br_ * L, math.pi * 1.0, math.pi * 2.0)
                cr.set_source_rgba(*INK, 1); cr.set_line_width(L * 0.012); cr.stroke()
                cr.move_to(-L * 0.42, L * 0.03); cr.line_to(L * 0.42, L * 0.03); ink_stroke(cr, L * 0.012)
                cr.rectangle(-L * 0.4, -L * 0.03, L * 0.8, L * 0.05); cr.set_source_rgba(*shade); cr.fill()
                if it.get('face'):
                    for ex in (-0.08, 0.08): cr.arc(ex * L, -L * 0.07, L * 0.018, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
                    cr.arc(0, -L * 0.04, L * 0.04, 0.2, math.pi - 0.2); ink_stroke(cr, L * 0.008)
                cr.restore()
        else:   # skyring: a 22-degree halo around a light; inside a bit darker, a reddish inner edge
            R = s * 0.5; a_ = clamp(kfv2('alpha', 1.0)) * clamp((t - t_in) / 0.6)
            cr.arc(x, y, R * 0.96, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0.1, 0.12 * a_); cr.fill()
            for kk, (rr, c_, w_) in enumerate(((0.97, '#ff8fab', 0.035), (1.0, '#fff1b8', 0.03), (1.04, '#ffffff', 0.05), (1.1, '#ffffff', 0.05))):
                cr.new_path(); cr.arc(x, y, R * rr, 0, 2 * math.pi); cc = hexc(c_); cr.set_source_rgba(cc[0], cc[1], cc[2], a_ * (0.9 if kk < 3 else 0.35)); cr.set_line_width(R * w_); cr.stroke()
            if it.get('light', True):
                lc = hexc(it.get('light_color', '#fff8d6')); rg = cairo.RadialGradient(x, y, R * 0.02, x, y, R * 0.3)
                rg.add_color_stop_rgba(0, lc[0], lc[1], lc[2], 1); rg.add_color_stop_rgba(1, lc[0], lc[1], lc[2], 0)
                cr.arc(x, y, R * 0.3, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
                cr.arc(x, y, R * 0.1, 0, 2 * math.pi); cr.set_source_rgba(*lc); cr.fill_preserve(); ink_stroke(cr, R * 0.015)
    elif k in PROPS.ITEMS:   # drawn, animated props and sets (props.py)
        def kfv_p(key, default):
            kf = it.get('_kf', {}).get(key)
            if not kf: return it.get(key, default)
            v = kf[0][1]
            for (ta, va), (tb, vb) in zip(kf, kf[1:]):
                if ta <= t < tb: v = va + (vb - va) * smooth((t - ta) / max(0.01, tb - ta))
                elif t >= tb: v = vb
            return v
        PROPS.draw(cr, it, t, x, y, s, W, H, kfv_p, t_in)
    elif k == 'clip':   # v2: a pre-rendered PNG sequence (blender3d.py 3D inserts); covers the frame (or width s), holds the last frame
        d = os.path.join(HERE, it['dir']); files = _clip_files(d)
        if files:
            idx = min(len(files) - 1, max(0, int((t - t_in) * it.get('fps', 30) * it.get('speed', 1.0))))
            surf = _clip_frame(files[idx]); sw, sh = surf.get_width(), surf.get_height()
            k_ = max(W / sw, H / sh) if it.get('cover', True) else s / sw
            cr.save(); cr.translate(x, y); cr.scale(k_, k_); cr.set_source_surface(surf, -sw / 2, -sh / 2)
            cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint(); cr.restore()
    elif k in PROPS2.ITEMS:   # video maker v2 props (props2.py)
        PROPS2.draw(cr, it, t, x, y, s, W, H, lambda key, d: M.kf_value(it.get('_kf', {}).get(key), t, it.get('ease', 'cubic_inout'), it.get(key, d)), t_in)
    elif k == 'confetti':
        d = t - t_in; rs = np.random.RandomState(int(t_in * 100) % 9999)
        if d < 3.0:
            for i in range(90):
                px, sp, rot, col, sz = rs.rand() * W, 0.5 + rs.rand(), rs.rand() * 6, ACCENTS[i % len(ACCENTS)], W * (0.006 + rs.rand() * 0.01)
                yy = -H * 0.05 + d * sp * H * 0.55 + d * d * H * 0.06; xx = px + math.sin(d * 4 + i) * W * 0.02
                cr.save(); cr.translate(xx, yy); cr.rotate(rot + d * 6 * sp); cr.rectangle(-sz, -sz * 0.5, sz * 2, sz); cr.set_source_rgba(*hexc(col, max(0, 1 - d / 3))); cr.fill(); cr.restore()
    elif k == 'shape':
        kind = it.get('shape', 'circle'); w2, h2 = it.get('w', 0.2) * W, it.get('h', 0.2) * W
        if kind == 'circle': cr.arc(x, y, w2 / 2, 0, 2 * math.pi)
        else: round_rect(cr, x - w2 / 2, y - h2 / 2, w2, h2, it.get('r', 0.03) * W)
        cr.set_source_rgba(*hexc(it.get('color', '#ffffff'))); cr.fill_preserve(); ink_stroke(cr, W * 0.006)
    elif k == 'burst':   # a starburst badge behind a short text
        r0 = s * 0.5; n = 14; cr.translate(x, y); cr.rotate(t * 0.6)
        for i in range(2 * n): a = i * math.pi / n; rr = r0 if i % 2 == 0 else r0 * 0.78; (cr.move_to if i == 0 else cr.line_to)(math.cos(a) * rr, math.sin(a) * rr)
        cr.close_path(); cr.set_source_rgba(*hexc(it.get('color', '#ffbe0b'))); cr.fill_preserve(); ink_stroke(cr, W * 0.007)
        cr.rotate(-t * 0.6); cr.translate(-x, -y)
        draw_text(cr, it.get('text', ''), x, y, it.get('size', 0.06) * W, it.get('text_color', '#1b1712'), maxw=s * 0.8, shadow=False)
    cr.restore()

# ---------------------------------------------------------------- background
def draw_bg(cr, sc, W, H, t):
    bg = sc.get('bg', '#ffd166')
    g = cairo.LinearGradient(0, 0, W * 0.3, H); g.add_color_stop_rgba(0, *mix(bg, 1.18)); g.add_color_stop_rgba(1, *mix(bg, 0.86))
    cr.set_source(g); cr.paint()
    pat = sc.get('pattern', 'dots'); d = mix(bg, 0.9, 0.55)
    if pat == 'rays':
        cr.save(); cr.translate(W / 2, H * 0.42); cr.rotate(t * 0.12)
        for i in range(18): cr.move_to(0, 0); cr.arc(0, 0, H * 1.3, i * math.pi / 9, i * math.pi / 9 + math.pi / 18); cr.close_path()
        cr.set_source_rgba(*mix(bg, 1.12, 0.5)); cr.fill(); cr.restore()
    elif pat == 'dots':
        step = W * 0.055; off = (t * W * 0.015) % step; cr.set_source_rgba(*d)
        for j, yy in enumerate(np.arange(-step, H + step, step)):
            for xx in np.arange(-step, W + step, step): cr.arc(xx + off + (step / 2 if j % 2 else 0), yy - off, W * 0.005, 0, 2 * math.pi); cr.fill()
    elif pat == 'grid':
        step = W * 0.08; off = (t * W * 0.02) % step; cr.set_source_rgba(*d); cr.set_line_width(W * 0.002)
        for xx in np.arange(-step, W + step, step): cr.move_to(xx + off, 0); cr.line_to(xx + off, H)
        for yy in np.arange(-step, H + step, step): cr.move_to(0, yy + off); cr.line_to(W, yy + off)
        cr.stroke()
    elif pat == 'stripes':
        cr.save(); cr.translate((t * W * 0.03) % (W * 0.12), 0); cr.set_source_rgba(*mix(bg, 1.08, 0.6))
        for i in range(-20, 30): cr.move_to(i * W * 0.12, 0); cr.line_to(i * W * 0.12 + W * 0.06, 0); cr.line_to(i * W * 0.12 + W * 0.06 - H * 0.5, H); cr.line_to(i * W * 0.12 - H * 0.5, H); cr.close_path()
        cr.fill(); cr.restore()
    # soft floating blobs and twinkles for depth
    rs = np.random.RandomState(sc.get('_i', 0) * 7 + 3)
    for i in range(6):
        bx, by, br, sp = rs.rand() * W, rs.rand() * H, (0.12 + rs.rand() * 0.2) * W, 0.2 + rs.rand() * 0.3
        cr.arc(bx + math.sin(t * sp + i) * W * 0.05, by + math.cos(t * sp * 0.8 + i) * H * 0.03, br, 0, 2 * math.pi); cr.set_source_rgba(*mix(bg, 1.25, 0.22)); cr.fill()
    if sc.get('sparkles', True):
        for i in range(10):
            sx, sy = rs.rand() * W, rs.rand() * H * 0.8; tw = max(0, math.sin(t * 2.5 + i * 1.7)); r = W * 0.012 * tw
            if r < 1: continue
            cr.move_to(sx, sy - r * 2); cr.curve_to(sx, sy, sx, sy, sx + r * 2, sy); cr.curve_to(sx, sy, sx, sy, sx, sy + r * 2); cr.curve_to(sx, sy, sx, sy, sx - r * 2, sy); cr.curve_to(sx, sy, sx, sy, sx, sy - r * 2)
            cr.set_source_rgba(1, 1, 1, 0.85); cr.fill()
    if sc.get('floor'):
        fy = sc.get('floor_y', 0.86) * H
        cr.rectangle(0, fy, W, H - fy); cr.set_source_rgba(*mix(sc.get('floor_color', bg), 0.82)); cr.fill()
        cr.move_to(0, fy); cr.line_to(W, fy); ink_stroke(cr, W * 0.005)
    # vignette
    rg = cairo.RadialGradient(W / 2, H * 0.45, min(W, H) * 0.3, W / 2, H * 0.45, max(W, H) * 0.75)
    rg.add_color_stop_rgba(0, 0, 0, 0, 0); rg.add_color_stop_rgba(1, 0, 0, 0, 0.22); cr.set_source(rg); cr.paint()

_CLIPF, _CLIPS = {}, {}
def _clip_files(d):
    if d not in _CLIPF: _CLIPF[d] = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.png')) if os.path.isdir(d) else []
    return _CLIPF[d]
def _clip_frame(path):
    if path not in _CLIPS:
        if len(_CLIPS) > 6: _CLIPS.pop(next(iter(_CLIPS)))
        _CLIPS[path] = cairo.ImageSurface.create_from_png(path)
    return _CLIPS[path]

_GRAIN = {}
def grain_surface(W, H, k):
    """precomputed paper-grain + soft vignette layer (4 variants that cycle on twos so the texture lives)"""
    if (W, H, k) not in _GRAIN:
        rs = np.random.RandomState(11 + k); n = rs.randint(0, 256, (H // 2, W // 2)).astype(np.uint8)
        a = np.zeros((H // 2, W // 2, 4), np.uint8); a[..., 0] = a[..., 1] = a[..., 2] = (n.astype(np.uint16) * 10 // 255).astype(np.uint8); a[..., 3] = 10   # very light, premultiplied
        small = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, W // 2, H // 2)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); c.scale(2, 2); c.set_source_surface(small, 0, 0); c.paint()
        c.identity_matrix(); rg = cairo.RadialGradient(W / 2, H * 0.47, min(W, H) * 0.45, W / 2, H * 0.47, max(W, H) * 0.72)
        rg.add_color_stop_rgba(0, 0, 0, 0, 0); rg.add_color_stop_rgba(1, 0, 0, 0, 0.16); c.set_source(rg); c.paint()
        _GRAIN[(W, H, k)] = surf
    return _GRAIN[(W, H, k)]

# ---------------------------------------------------------------- captions
def caption_chunks(words, max_words=3, max_chars=18):
    merged = []   # v2: '2 400' / '10 700' spoken as one number stays one caption word
    for w in words:
        if merged and re.fullmatch(r'\d{1,3}', merged[-1]['w']) and re.fullmatch(r'\d{3}\W?', w['w']) and w['sent'] == merged[-1]['sent']:
            merged[-1] = dict(merged[-1], w=merged[-1]['w'] + '\u00a0' + w['w'], e=w['e']); continue
        merged.append(w)
    words = merged
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(' '.join(x['w'] for x in cur + [w])) > max_chars or w['sent'] != cur[-1]['sent']):
            chunks.append(cur); cur = []
        cur.append(w)
        if re.search(r'[.!?,:;]$', w['w']): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks

def draw_caption(cr, chunks, t, W, H, y_frac, hl='#ffbe0b'):
    cur = None
    for i, c in enumerate(chunks):
        end = chunks[i + 1][0]['s'] if i + 1 < len(chunks) else c[-1]['e'] + 0.5
        end = min(end, c[-1]['e'] + 0.6)
        if c[0]['s'] - 0.05 <= t < end: cur = c; break
    if not cur: return
    short = W < H; size = W * (0.082 if short else 0.046)
    set_font(cr, size)
    parts = [re.sub(r'[,.;:]$', '', w['w']) for w in cur]
    if short: parts = [p.upper() for p in parts]
    space = size * 0.36; widths = [cr.text_extents(p).x_advance for p in parts]; total = sum(widths) + space * (len(parts) - 1)
    if total > W * 0.72:   # a long chunk (e.g. Slovak capitals) must never run off the screen: shrink it to fit
        k = W * 0.72 / total; size *= k; set_font(cr, size); space = size * 0.36
        widths = [cr.text_extents(p).x_advance for p in parts]; total = sum(widths) + space * (len(parts) - 1)
    x = W / 2 - total / 2; y = y_frac * H
    pop = max(0.001, back_out((t - cur[0]['s']) / 0.16, 2.5))
    cr.save(); cr.translate(W / 2, y); cr.scale(pop, pop); cr.rotate(math.radians(-1.5)); cr.translate(-W / 2, -y)
    for w, p, wd in zip(cur, parts, widths):
        active = w['s'] - 0.03 <= t < w['e'] + 0.08
        bump = 1 + 0.12 * math.exp(-max(0, t - w['s']) * 12) if active else 1
        cr.save(); cx = x + wd / 2; cr.translate(cx, y - size * 0.35); cr.scale(bump, bump); cr.translate(-cx, -(y - size * 0.35))
        if active:
            round_rect(cr, x - size * 0.22 + size * 0.08, y - size * 0.95 + size * 0.12, wd + size * 0.44, size * 1.25, size * 0.22); cr.set_source_rgba(0, 0, 0, 0.3); cr.fill()
            round_rect(cr, x - size * 0.22, y - size * 0.95, wd + size * 0.44, size * 1.25, size * 0.22); cr.set_source_rgba(*hexc(hl)); cr.fill_preserve(); ink_stroke(cr, size * 0.09)
            cr.move_to(x, y); cr.text_path(p); cr.set_source_rgba(*INK, 1); cr.fill()
        else:
            cr.move_to(x + size * 0.05, y + size * 0.09); cr.text_path(p); cr.set_source_rgba(*INK, 1); cr.set_line_width(size * 0.22); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve(); cr.fill()
            cr.move_to(x, y); cr.text_path(p); cr.set_source_rgba(*INK, 1); cr.set_line_width(size * 0.22); cr.stroke_preserve(); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
        cr.restore(); x += wd + space
    cr.restore()

# ---------------------------------------------------------------- audio
def read_mono(path, rate):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(rate), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768

def mouth_track(path, n):
    a = read_mono(path, 16000); hop = 16000 // FPS; m = np.zeros(n)
    for i in range(n):
        seg = a[i * hop:(i + 1) * hop]
        if len(seg): m[i] = np.sqrt(np.mean(seg ** 2))
    m = m / (np.percentile(m[m > 0], 95) if (m > 0).any() else 1)
    return np.where(m > 0.12, np.clip(m, 0, 1) * (0.55 + 0.45 * np.abs(np.sin(np.arange(n) * 1.3))), 0)

def build_audio(proj, events, music_cfg, t0, t1, out, sting_at=()):
    from dsp import SR
    import sfx_lib
    vp = os.path.join(proj, 'audio', 'vo.wav')
    voice = read_mono(vp, SR)[int(t0 * SR):int(t1 * SR)] if os.path.exists(vp) else np.zeros(1, np.float32)
    n = int((t1 - t0) * SR) + SR; mixbuf = np.zeros((2, n), dtype=np.float32)
    mixbuf[:, :len(voice)] += voice
    lv = {'pop': 0.16, 'whoosh': 0.22, 'whoosh_soft': 0.2, 'thud': 0.35, 'ding': 0.18, 'boing': 0.18, 'cash_register': 0.2, 'coins': 0.2, 'record_scratch': 0.25, 'choir': 0.3, 'kettle': 0.14, 'tick': 0.15, 'steam': 0.1, 'bass_car': 0.5, 'tyre_screech': 0.25, 'brake_squeal': 0.25, 'glass_tinkle': 0.3, 'car_door': 0.4, 'engine_rev': 0.35, 'engine_pass': 0.35, 'growl': 0.45, 'slosh': 0.22, 'crinkle': 0.18}
    for k, (tt, name) in enumerate(events):
        if not (t0 <= tt < t1): continue
        x = sfx_lib.render(name, None, seed=k).astype(np.float32); i = int((tt - t0) * SR); m = min(x.shape[1], n - i)
        if m > 0: mixbuf[:, i:i + m] += x[:, :m] * lv.get(name, 0.2)
    if music_cfg is not False:
        dur = t1 - t0
        if music_cfg.get('track', 'brand') == 'brand':   # the channel's own loop, the same in every video
            lp_ = read_mono(os.path.join(HERE, 'assets', 'brand', 'music_loop.wav'), SR)
            reps = int(np.ceil((t1 + 1) * SR / len(lp_))) + 1; full = np.tile(lp_, reps)[int(t0 * SR):int(t0 * SR) + n]
            fade = np.ones(n); fo = int(1.5 * SR); end_i = int((dur) * SR); fade[max(0, end_i - fo):end_i] = np.linspace(1, 0, min(fo, end_i)); fade[end_i:] = 0
            mus = np.stack([full * fade, full * fade]).astype(np.float32)
        else:
            import score as SC
            mus = SC.score(dur, [(0, dur, music_cfg.get('mood', 'day'))], bpm=music_cfg.get('bpm', 118), seed=music_cfg.get('seed', 3)).astype(np.float32)
            mus = mus[:, :n]
        mus /= (np.abs(mus).max() + 1e-6)
        env = np.convolve(np.abs(voice), np.ones(SR // 10) / (SR // 10), mode='same'); duck = np.ones(n, dtype=np.float32)
        duck[:len(env)] = np.where(env > 0.01, 0.6, 1.0); duck = np.convolve(duck, np.ones(SR // 5) / (SR // 5), mode='same')
        mixbuf[:, :mus.shape[1]] += mus * duck[:mus.shape[1]] * max(music_cfg.get('level', 0.3), 0.3 if os.path.exists(vp) else 0.4)
    if sting_at:
        stg = read_mono(os.path.join(HERE, 'assets', 'brand', 'sting.wav'), SR)
        for ts in sting_at:
            i = int((ts - t0) * SR)
            if 0 <= i < n: m = min(len(stg), n - i); mixbuf[:, i:i + m] += stg[:m] * 0.32
    tmp = out + '.raw.wav'
    with wave.open(tmp, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mixbuf.T, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000', out], check=True); os.remove(tmp)

# ---------------------------------------------------------------- main
def main():
    proj = sys.argv[1]
    S = json.load(open(os.path.join(proj, arg('--scenes', 'scenes.json')), encoding='utf8'))
    silent = S.get('silent', False)
    words = [] if silent else json.load(open(os.path.join(proj, 'audio', 'vo.words.json'), encoding='utf8'))
    fmt = S.get('format', 'short'); W, H = (1080, 1920) if fmt == 'short' else (1920, 1080)
    scenes = S['scenes']
    END = sum(sc['dur'] for sc in scenes) if silent else words[-1]['e'] + S.get('tail', 0.9)
    tm = Timing(words, END); acc_t = 0.0
    for i, sc in enumerate(scenes):
        sc['_i'] = i
        if silent: sc['_t'] = acc_t; acc_t += sc['dur']
        else: sc['_t'] = 0.0 if i == 0 else tm.resolve(sc.get('at', {'sent': sc.get('sent', 0)}))
    TRANS = ['wipe', 'whip', 'zoom', 'slice']
    punches, events = [], []
    for i, sc in enumerate(scenes):
        sc['_end'] = scenes[i + 1]['_t'] if i + 1 < len(scenes) else END
        sc['_tr'] = sc.get('transition', TRANS[i % len(TRANS)])
        if i > 0 and sc['_tr'] != 'cut': events.append((sc['_t'] - 0.12, 'whoosh'))
        for j, it in enumerate(sc.get('items', [])):
            it['_in'] = max(sc['_t'], tm.resolve(it.get('at'), sc['_t']) if it.get('at') is not None else sc['_t'] + 0.15 + 0.12 * j)
            if it.get('instant'): it['_in'] = sc['_t'] - 1.0   # already fully on screen at the scene's first frame (hook frame 0)
            it['_out'] = tm.resolve(it['out'], sc['_t']) if it.get('out') is not None else 1e9
            if it['type'] == 'list':
                ats = it.get('ats') or [None] * len(it['items'])
                it['_times'] = [tm.resolve(a, sc['_t']) if a is not None else it['_in'] + k * 0.6 for k, a in enumerate(ats)]
                events += [(tt, 'pop') for tt in it['_times']]
            if it.get('kf'): it['_kf'] = {k2: [(tm.resolve(a, sc['_t']) if a is not None else sc['_t'], v) for a, v in lst] for k2, lst in it['kf'].items()}
            if it.get('ys'): it['_ys'] = [(tm.resolve(a, sc['_t']) if a is not None else sc['_t'], v) for a, v in it['ys']]
            if it.get('xs'): it['_xs'] = [(tm.resolve(a, sc['_t']) if a is not None else sc['_t'], v) for a, v in it['xs']]
            for key in ('expr', 'pose'):
                if isinstance(it.get(key), list): it['_' + key + 's'] = [(tm.resolve(a, sc['_t']) if a is not None else sc['_t'], v) for a, v in it[key]]
            if it.get('reveal') is not None: it['_reveal'] = tm.resolve(it['reveal'], sc['_t']); events.append((it['_reveal'], 'boing'))
            if it['type'] == 'confetti': events.append((it['_in'], 'cash_burst' if False else 'paper_burst'))
            if it['type'] == 'punch': punches.append(it['_in']); events.append((it['_in'], 'thud'))
            elif it['type'] == 'counter': events.append((it['_in'] + it.get('dur', 1.2), 'ding'))
            elif it['type'] not in ('mascot', 'list', 'critter', 'newsmic', 'car', 'block', 'shape', 'steamburst', 'halo', 'policecap', 'tumbleweed', 'bottle', 'cateye', 'beam', 'waves', 'sky', 'cloud', 'skyring') and it['type'] not in PROPS.ITEMS and it['type'] not in PROPS2.ITEMS and it['type'] != 'clip' and it.get('sfx', True) and it['_in'] > sc['_t'] + 0.05: events.append((it['_in'], 'pop'))
            if it.get('sound'): events.append((max(sc['_t'], it['_in']), it['sound']))
        sc['_punch'] = [(tm.resolve(a, sc['_t']), amt) for a, amt in sc.get('punch_at', [])]
        sc['_shake'] = [tm.resolve(a, sc['_t']) for a in sc.get('shake_at', [])]
        for tp in sc['_shake']: events.append((tp, 'thud'))
        if sc.get('cam'): sc['_cam'] = {k2: [(tm.resolve(a, sc['_t']) if a is not None else sc['_t'], v) for a, v in lst] for k2, lst in sc['cam'].items()}
    sent_bounds = sorted(tm.sent_start.items()) or [(0, 0.0)]
    def cur_sent(t):
        c = sent_bounds[0][0]
        for k, s in sent_bounds:
            if s <= t + 0.02: c = k
        return c
    nframes = int(END * FPS)
    mouth = np.zeros(nframes + 2) if silent else mouth_track(os.path.join(proj, 'audio', 'vo.wav'), nframes + 2)
    chunks = caption_chunks(words)
    acc_i = {}
    def accent(it):
        k = id(it)
        if k not in acc_i: acc_i[k] = ACCENTS[len(acc_i) % len(ACCENTS)]
        return acc_i[k]
    ctx = {'W': W, 'H': H, 'tm': tm, 'mascots': S.get('mascots', {'host': {}}), 'mouth': lambda t: mouth[min(len(mouth) - 1, int(t * FPS))], 'cur_sent': cur_sent, 'accent': accent}
    cap_y = S.get('caption_y', 0.53 if fmt == 'short' else 0.88)
    TR = 0.32

    def scene_at(t):
        for i in range(len(scenes) - 1, -1, -1):
            if t >= scenes[i]['_t']: return i
        return 0

    def camera(cr, t, sc):
        lt = t - sc['_t']; z = 1 + sc.get('zoom', 0.04) * smooth(lt / max(0.5, sc['_end'] - sc['_t']))
        dx, dy, rot = math.sin(t * 0.7) * W * 0.004, math.cos(t * 0.55) * H * 0.003, math.sin(t * 0.4) * 0.006
        for p in punches:
            d = t - p
            if 0 <= d < 0.45:
                k = math.exp(-d * 9); z += 0.07 * k; dx += math.sin(d * 70) * W * 0.012 * k; dy += math.cos(d * 63) * H * 0.008 * k; rot += math.sin(d * 50) * 0.02 * k
        for tp, amt in sc.get('_punch', []): z += M.punch(t, tp - 0.12, amt)   # v2: word-anchored punch-in (lands just before the word)
        for tp in sc.get('_shake', []):
            a, b, c = M.shake(t, tp); dx += a * W * 0.02; dy += b * H * 0.014; rot += c * 0.02
        for key, kf in sc.get('_cam', {}).items():   # scene camera moves: x / y pan (fractions of the frame), z zoom factor
            v = M.kf_value(kf, t, sc.get('cam_ease', 'cubic_inout'))
            if key == 'x': dx -= v * W * z
            elif key == 'y': dy -= v * H * z
            elif key == 'z': z *= v
        cr.translate(W / 2 + dx, H * 0.45 + dy); cr.rotate(rot); cr.scale(z, z); cr.translate(-W / 2, -H * 0.45)

    def draw_scene(cr, sc, t):
        cr.save(); camera(cr, t, sc); draw_bg(cr, sc, W, H, t)
        for it in sc.get('items', []): draw_item(cr, it, t, ctx)
        cr.restore()

    def frame(t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
        i = scene_at(t); sc = scenes[i]; lt = t - sc['_t']; tr = sc['_tr']
        if i > 0 and lt < TR and tr != 'cut':
            u = smooth(lt / TR); prev = scenes[i - 1]
            if tr == 'wipe':
                draw_scene(cr, prev, t); r = u * math.hypot(W, H) * 0.62
                cr.save(); cr.arc(W / 2, H * 0.45, max(1, r), 0, 2 * math.pi); cr.clip(); draw_scene(cr, sc, t); cr.restore()
                cr.arc(W / 2, H * 0.45, max(1, r), 0, 2 * math.pi); ink_stroke(cr, W * 0.014)
            elif tr == 'whip':
                cr.save(); cr.translate(-u * W, 0); draw_scene(cr, prev, t); cr.restore()
                cr.save(); cr.translate((1 - u) * W, 0); draw_scene(cr, sc, t); cr.restore()
                for k in range(14):   # speed lines
                    yy = (k * 0.137 % 1) * H; cr.rectangle(0, yy, W, H * 0.004); cr.set_source_rgba(1, 1, 1, 0.5 * math.sin(u * math.pi)); cr.fill()
            elif tr == 'zoom':
                draw_scene(cr, sc, t)   # new scene underneath, settling from 1.12 to 1
                cr.save(); z = 1 + u * 0.35; cr.translate(W / 2, H * 0.45); cr.scale(z, z); cr.translate(-W / 2, -H * 0.45); cr.push_group(); draw_scene(cr, prev, t); cr.pop_group_to_source(); cr.paint_with_alpha(1 - u); cr.restore()
                cr.set_source_rgba(1, 1, 1, 0.5 * math.sin(u * math.pi)); cr.paint()
            elif tr in ('push_up', 'push_down', 'push_left'):   # v2: motivated push in the story's direction (expo)
                e = M.expo_inout(lt / TR); dxv, dyv = {'push_up': (0, -H), 'push_down': (0, H), 'push_left': (W, 0)}[tr]
                cr.save(); cr.translate(-dxv * e if tr == 'push_left' else 0, dyv * e if tr != 'push_left' else 0); draw_scene(cr, prev, t); cr.restore()
                cr.save(); cr.translate(dxv * (1 - e) if tr == 'push_left' else 0, -dyv * (1 - e) if tr != 'push_left' else 0); draw_scene(cr, sc, t); cr.restore()
            elif tr == 'iris':   # v2: clean circle reveal from a point (it 'iris_at': [x, y])
                draw_scene(cr, prev, t); cx_, cy_ = [v * d for v, d in zip(sc.get('iris_at', [0.5, 0.45]), (W, H))]
                r = M.cubic_out(lt / TR) * math.hypot(W, H); cr.save(); cr.arc(cx_, cy_, max(1, r), 0, 2 * math.pi); cr.clip(); draw_scene(cr, sc, t); cr.restore()
            elif tr == 'flash':   # v2: hard cut with a white flash (for the turn)
                draw_scene(cr, sc, t); cr.set_source_rgba(1, 1, 1, 0.85 * (1 - lt / TR)); cr.paint()
            elif tr == 'slice':
                draw_scene(cr, prev, t); n = 6
                for k in range(n):
                    v = smooth((lt / TR) * 1.6 - k * 0.1); cr.save(); cr.rectangle(0, k * H / n, W * v, H / n + 1); cr.clip(); draw_scene(cr, sc, t); cr.restore()
                    cr.rectangle(W * v - W * 0.01, k * H / n, W * 0.02, H / n); cr.set_source_rgba(*hexc(ACCENTS[k % len(ACCENTS)])); cr.fill()
        else: draw_scene(cr, sc, t)
        for p in punches:   # white flash on a punch
            d = t - p
            if 0 <= d < 0.12: cr.set_source_rgba(1, 1, 1, 0.35 * (1 - d / 0.12)); cr.paint()
        if S.get('grain', True): cr.set_source_surface(grain_surface(W, H, int(t * 12) % 4), 0, 0); cr.paint()   # v2: paper grain on twos
        if S.get('captions', not silent): draw_caption(cr, chunks, t, W, H, cap_y, S.get('caption_color', '#ffbe0b'))
        if S.get('progress', fmt == 'short'):
            cr.rectangle(0, 0, W, H * 0.006); cr.set_source_rgba(0, 0, 0, 0.25); cr.fill()
            cr.rectangle(0, 0, W * t / END, H * 0.006); cr.set_source_rgba(*hexc(S.get('caption_color', '#ffbe0b'))); cr.fill()
        return surf

    if arg('--still'):
        times = [float(x) for x in arg('--still').split(',')]; tmpd = os.path.join(proj, 'review'); os.makedirs(tmpd, exist_ok=True); files = []
        for t in times:
            f = os.path.join(tmpd, f'still_{t:06.2f}.png'); frame(t).write_to_png(f); files.append(f)
        if arg('--sheet'):
            cols = int(arg('--cols', '6')); tw = 260 if fmt == 'short' else 420; th = int(tw * H / W)
            inputs = sum([['-i', f] for f in files], []); rows = math.ceil(len(files) / cols); pads = rows * cols - len(files)
            fc = ';'.join(f'[{k}:v]scale={tw}:{th}[v{k}]' for k in range(len(files)))
            if pads: fc += ';' + ';'.join(f'color=black:s={tw}x{th}:d=1[p{k}]' for k in range(pads))
            ins = ''.join(f'[v{k}]' for k in range(len(files))) + ''.join(f'[p{k}]' for k in range(pads))
            lay = '|'.join(f'{(k % cols) * tw}_{(k // cols) * th}' for k in range(rows * cols))
            if rows * cols > 1: fc += f';{ins}xstack=inputs={rows * cols}:layout={lay}[o]'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[o]' if rows * cols > 1 else '[v0]', '-frames:v', '1', arg('--sheet')], check=True)
            print('sheet ->', arg('--sheet'))
        return

    t0, t1 = float(arg('--from', 0)), float(arg('--to', END))
    out = os.path.join(proj, arg('--out', 'video.mp4')); picture = out + '.picture.mp4'; aud = out + '.audio.wav'
    if '--audio-only' in sys.argv:   # just the mixed soundtrack (for renders split into parallel picture chunks)
        build_audio(proj, sorted(events), S.get('music', {}), t0, t1, out, (S['sting'] if isinstance(S.get('sting'), list) else [0.0, END - 2.3] if S.get('sting', True) else []))
        print(out); return
    if '--no-audio' in sys.argv: picture = out
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', picture], stdin=subprocess.PIPE)
    st = time.time()
    for n in range(int(t0 * FPS), int(t1 * FPS)):
        ff.stdin.write(bytes(frame(n / FPS).get_data()))
        if n % 300 == 0: print(f'  frame {n}/{int(t1 * FPS)}  {time.time() - st:.0f}s', flush=True)
    ff.stdin.close(); ff.wait()
    if '--no-audio' in sys.argv: print(out); return
    build_audio(proj, sorted(events), S.get('music', {}), t0, t1, aud, (S['sting'] if isinstance(S.get('sting'), list) else [0.0, END - 2.3] if S.get('sting', True) else []))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', picture, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    os.remove(picture); os.remove(aud)
    print(f'{out}  {t1 - t0:.1f} s  {W}x{H}  rendered in {time.time() - st:.0f}s')

if __name__ == '__main__':
    main()
