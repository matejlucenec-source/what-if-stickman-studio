#!/usr/bin/env python3
"""nowMation 'warm night' look, STILL SAMPLES ONLY (owner 2026-12-29: reference reel by Kernwerte, 'Niemand steht einem Mann näher...').
No video in this look before the owner says yes. Own drawings, own story (Gabi Mann and the Seattle crows, BBC 2015), own words.
What we take from the reference: flat vector people with soft gradient shading and a warm rim light, night streets with lit windows,
one warm lamp per picture, symbolic objects instead of text, a short caption at the top with ONE keyword in a red outlined box,
a ranked card list as the big reveal, the last picture = the first picture (loop).
    python3 nowmation/kern/sample.py      writes nowmation/kern/sample_*.jpg (1080x1920)"""
import math, os, random
import numpy as np
try: import cairo
except ImportError: import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
FONT = next((p for p in ('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', os.path.join(HERE, '..', 'fonts', 'Montserrat-Black.ttf')) if os.path.exists(p)))


def new(): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)
def lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1); [g.add_color_stop_rgb(p, *col) for p, col in stops]; c.set_source(g)
def rad(c, x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r); [g.add_color_stop_rgba(p, *col) for p, col in stops]; c.set_source(g)
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def rr(c, x, y, w, h, r): c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def sky(c, top='#0d1630', mid='#2a2a4a', low='#c9733a'):
    lin(c, 0, 0, 0, H, [(0, hexc(top)), (.55, hexc(mid)), (1, hexc(low))]); c.paint()


def houses(c, y, seed, lit=.45, scale=1.0, col='#121a2c'):
    r = random.Random(seed); x = -40
    while x < W + 40:
        w = r.uniform(170, 300) * scale; h = r.uniform(260, 520) * scale; c.set_source_rgb(*hexc(col)); c.rectangle(x, y - h, w, h + 400); c.fill()
        if r.random() < .5: c.move_to(x - 10, y - h); c.line_to(x + w / 2, y - h - w * .32); c.line_to(x + w + 10, y - h); c.close_path(); c.fill()
        for wy in np.arange(y - h + 40 * scale, y - 60 * scale, 90 * scale):
            for wx in np.arange(x + 30 * scale, x + w - 60 * scale, 80 * scale):
                if r.random() < lit:
                    rad(c, wx + 22 * scale, wy + 28 * scale, 90 * scale, [(0, (1, .75, .35, .35)), (1, (1, .75, .35, 0))]); c.paint()
                    lin(c, 0, wy, 0, wy + 56 * scale, [(0, hexc('#ffd27a')), (1, hexc('#f39a3c'))]); c.rectangle(wx, wy, 44 * scale, 56 * scale); c.fill()
                    c.set_source_rgba(.4, .2, .05, .6); c.rectangle(wx + 20 * scale, wy, 4 * scale, 56 * scale); c.fill(); c.rectangle(wx, wy + 26 * scale, 44 * scale, 4 * scale); c.fill()
        x += w + r.uniform(0, 30)


def ground(c, y, col='#1a1420'):
    lin(c, 0, y, 0, H, [(0, hexc(col)), (1, (0.03, 0.02, 0.04))]); c.rectangle(0, y, W, H - y); c.fill()


def person(c, x, y, s, shirt='#3b6fd8', pants='#1d2433', hair='#3a2416', skin='#e7a77f', dress=False, face=1, arm=(.15, .2), arm2=None, light=(-1, -1)):
    """flat person with gradient shading, feet at (x, y), height about 560*s px"""
    c.save(); c.translate(x, y); c.scale(s * face, s); lx = light[0] * face
    def shade(x0, x1, col): lin(c, x0, 0, x1, 0, [(0, tuple(min(1, v * 1.18 + .04) for v in hexc(col))), (1, tuple(v * .7 for v in hexc(col)))]) if lx < 0 else lin(c, x1, 0, x0, 0, [(0, tuple(min(1, v * 1.18 + .04) for v in hexc(col))), (1, tuple(v * .7 for v in hexc(col)))])
    c.set_source_rgba(0, 0, 0, .35); c.save(); c.scale(1, .18); c.arc(0, 0, 70, 0, 7); c.restore(); c.fill()
    if dress:
        shade(-60, 60, shirt); c.move_to(-34, -330); c.curve_to(-46, -250, -70, -120, -78, -40); c.line_to(78, -40); c.curve_to(70, -120, 46, -250, 34, -330); c.close_path(); c.fill()
        c.set_source_rgb(*hexc(skin)); [c.rectangle(dx - 9, -44, 18, 40) or c.fill() for dx in (-24, 24)]
    else:
        shade(-40, 40, pants); [(c.move_to(dx - 17, -250), c.line_to(dx + 17, -250), c.line_to(dx + 13, -8), c.line_to(dx - 13, -8), c.close_path(), c.fill()) for dx in (-18, 18)]
        shade(-50, 50, shirt); c.move_to(-46, -420); c.curve_to(-52, -360, -48, -300, -44, -240); c.line_to(44, -240); c.curve_to(48, -300, 52, -360, 46, -420); c.curve_to(20, -432, -20, -432, -46, -420); c.fill()
    c.set_source_rgb(.08, .07, .09); [(c.save(), c.translate(dx, -6), c.scale(1, .45), c.arc(0, 0, 22, 0, 7), c.restore(), c.fill()) for dx in (-22, 22)]
    if dress: shade(-42, 42, shirt); c.move_to(-38, -420); c.curve_to(-42, -380, -36, -340, -34, -320); c.line_to(34, -320); c.curve_to(36, -340, 42, -380, 38, -420); c.curve_to(15, -430, -15, -430, -38, -420); c.fill()
    for i, (a, b) in enumerate([arm] + ([arm2] if arm2 else [(-arm[0], arm[1])])):        # arms: shoulder angle a, elbow bend b
        sx = 40 if i == 0 else -40; c.set_line_cap(cairo.LINE_CAP_ROUND); ex, ey = sx + math.sin(a) * 95, -410 + math.cos(a) * 95; hx, hy = ex + math.sin(a + b) * 90, ey + math.cos(a + b) * 90
        c.set_source_rgb(*[v * (.85 if i else 1) for v in hexc(shirt)]); c.set_line_width(30); c.move_to(sx, -410); c.line_to(ex, ey); c.stroke(); c.set_source_rgb(*hexc(skin)); c.set_line_width(22); c.move_to(ex, ey); c.line_to(hx, hy); c.stroke(); c.arc(hx, hy, 14, 0, 7); c.fill()
    c.set_source_rgb(*[v * .85 for v in hexc(skin)]); c.rectangle(-12, -462, 24, 46); c.fill()
    shade(-40, 40, skin); c.save(); c.translate(0, -500); c.scale(.86, 1); c.arc(0, 0, 44, 0, 7); c.restore(); c.fill()
    c.set_source_rgb(*hexc(hair)); c.move_to(-40, -500); c.curve_to(-46, -560, 40, -568, 42, -512); c.curve_to(30, -530, -10, -540, -28, -520); c.curve_to(-34, -505, -36, -490, -40, -470); c.close_path(); c.fill()
    if dress: c.move_to(-40, -510); c.curve_to(-60, -460, -54, -420, -40, -400); c.line_to(-26, -470); c.close_path(); c.fill()
    c.restore()


def crow(c, x, y, s, face=1, peck=0):
    c.save(); c.translate(x, y); c.scale(s * face, s); c.rotate(peck)
    lin(c, -60, -60, 60, 40, [(0, hexc('#3a3f52')), (1, hexc('#0b0c12'))])
    c.move_to(-70, -20); c.curve_to(-40, -70, 40, -60, 56, -30); c.curve_to(62, 0, 30, 18, -10, 16); c.line_to(-96, 30); c.line_to(-84, 8); c.close_path(); c.fill()
    c.arc(52, -48, 24, 0, 7); c.fill(); c.set_source_rgb(.1, .1, .12); c.move_to(70, -54); c.line_to(104, -44); c.line_to(70, -38); c.close_path(); c.fill()
    c.set_source_rgb(1, .85, .55); c.arc(60, -54, 4, 0, 7); c.fill(); c.set_source_rgb(.1, .1, .12); c.set_line_width(5); [(c.move_to(dx, 14), c.line_to(dx, 44), c.stroke()) for dx in (-8, 12)]
    c.restore()


def glow(c, x, y, r, col=(1, .78, .4), a=.55): rad(c, x, y, r, [(0, (*col, a)), (1, (*col, 0))]); c.paint()


def caption(img, words, y=.2, z=56):
    """top caption: white semibold, the keyword (*word*) inside a red outlined box"""
    im = Image.fromarray(img); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, z); parts = words.split(); sp = f.getlength(' ')
    lines, cur = [], []
    for w in parts:
        if f.getlength(' '.join(x.strip('*') for x in cur + [w])) > W * .78: lines.append(cur); cur = []
        cur.append(w)
    lines.append(cur); yy = H * y
    for ln in lines:
        tot = sum(f.getlength(w.strip('*')) for w in ln) + sp * (len(ln) - 1); x = (W - tot) / 2
        for w in ln:
            t = w.strip('*'); wl = f.getlength(t)
            if w.startswith('*'): d.rounded_rectangle((x - 10, yy - 4, x + wl + 10, yy + z * 1.18), radius=8, outline=(226, 52, 52), width=5)
            d.text((x + 2, yy + 3), t, font=f, fill=(0, 0, 0, 120)); d.text((x, yy), t, font=f, fill=(255, 255, 255)); x += wl + sp
        yy += z * 1.35
    return np.asarray(im)


def grab(s): s.flush(); return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[..., [2, 1, 0]].copy()
def grain(img, k=7): r = np.random.RandomState(1); return np.clip(img.astype(np.int16) + r.randint(-k, k + 1, img.shape[:2])[..., None], 0, 255).astype(np.uint8)
def vignette(img): yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .5 * np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.6 - .3, 0, 1); return (img * v[..., None]).astype(np.uint8)
def save(img, name): Image.fromarray(grain(vignette(img))).save(os.path.join(HERE, name), quality=92); print(name)


def s1():                          # the garden at dusk: she puts peanuts out, the crows wait on the fence
    s, c = new(); sky(c, '#141a36', '#4a3050', '#e08a48'); glow(c, W * .5, H * .62, 700, (1, .6, .3), .35); houses(c, H * .66, 4, .5, .9, '#1b1a30')
    c.set_source_rgb(*hexc('#2a1d24')); [c.rectangle(x, H * .6, 22, H * .2) or c.fill() for x in range(20, W, 120)]; c.rectangle(0, H * .62, W, 18); c.fill(); c.rectangle(0, H * .7, W, 18); c.fill()
    ground(c, H * .78, '#2b1e26'); [crow(c, x, H * .62 - 4, 1.35, -1 if i % 2 else 1) for i, x in enumerate((130, 360, 740, 950))]
    person(c, W * .44, H * .9, 1.3, shirt='#7b3fa0', hair='#5a3020', dress=True, arm=(.9, .7), arm2=(-.2, .2))
    c.set_source_rgb(.85, .82, .78); c.save(); c.translate(W * .44 + 210, H * .9 - 6); c.scale(1, .35); c.arc(0, 0, 60, 0, 7); c.restore(); c.fill()
    c.set_source_rgb(.8, .6, .35); [c.arc(W * .44 + 210 + dx, H * .9 - 14, 9, 0, 7) or c.fill() for dx in (-24, 0, 22)]
    img = caption(grab(s), 'She fed the crows *every* day.'); save(img, 'sample_1_garden.jpg')


def s2():                          # the reveal: the gifts in a ranked card list (like the reference's list), the last card lights up
    s, c = new(); sky(c, '#0f1020', '#1c1a2c', '#2a2030'); glow(c, W * .5, H * .5, 800, (1, .7, .4), .18); s.flush(); img = grab(s)
    im = Image.fromarray(img); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 46); fs = ImageFont.truetype(FONT, 30)
    items = ['BUTTON', 'PAPER CLIP', 'BEAD', 'EARRING', 'PIECE OF GLASS', 'LEGO PIECE', 'HEART: "BEST"']
    for i, t in enumerate(items):
        y = H * .3 + i * 118; hot = i == len(items) - 1; x0, x1 = W * .12, W * .88
        d.rounded_rectangle((x0 + 6, y + 8, x1 + 6, y + 98), radius=10, fill=(0, 0, 0)); d.rounded_rectangle((x0, y, x1, y + 90), radius=10, fill=(196, 40, 40) if hot else (236, 232, 226))
        d.text((x0 + 28, y + 45), f'Nr. {i + 1}', font=fs, fill=(255, 220, 220) if hot else (150, 146, 140), anchor='lm'); d.text((x1 - 28, y + 45), t, font=f, fill=(255, 255, 255) if hot else (40, 38, 44), anchor='rm')
    img = caption(np.asarray(im), 'And then the crows *paid* her back.', .14); save(img, 'sample_2_gifts.jpg')


def s3():                          # the symbol: one open hand, the tiny heart in warm light (and the loop back to the first picture)
    s, c = new(); sky(c, '#1a1426', '#3a2230', '#5a3424'); glow(c, W * .5, H * .55, 520, (1, .72, .38), .6)
    lin(c, W * .2, H * .7, W * .8, H * .5, [(0, hexc('#c98b66')), (1, hexc('#f0b48c'))]); c.move_to(-40, H * .86); c.curve_to(W * .25, H * .7, W * .35, H * .62, W * .52, H * .6); c.curve_to(W * .72, H * .58, W * .86, H * .6, W * .9, H * .64)
    c.curve_to(W * .84, H * .67, W * .7, H * .66, W * .62, H * .68); c.curve_to(W * .5, H * .74, W * .3, H * .9, W * .1, H * 1.02); c.line_to(-40, H * 1.02); c.close_path(); c.fill()
    for i, (dx, dy, L) in enumerate(((.62, .6, .2), (.68, .6, .22), (.74, .61, .2), (.8, .62, .17))): c.set_source_rgb(*hexc('#e6a57e')); c.set_line_width(46); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(W * dx, H * dy); c.line_to(W * (dx + L * .5), H * (dy - .015)); c.stroke()
    c.set_source_rgb(.95, .92, .86); c.save(); c.translate(W * .52, H * .56); c.scale(1.4, 1.4); c.move_to(0, 30); c.curve_to(-40, 0, -24, -30, 0, -12); c.curve_to(24, -30, 40, 0, 0, 30); c.fill(); c.restore()
    glow(c, W * .52, H * .555, 140, (1, .95, .8), .5); img = caption(grab(s), 'A tiny heart. It said *"best".*', .2); save(img, 'sample_3_heart.jpg')


if __name__ == '__main__': s1(); s2(); s3()
