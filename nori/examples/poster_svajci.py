#!/usr/bin/env python3
"""Naučíme sa thumbnails for the Swiss gold set in the channel's OWN style (owner 2026-12-27: "každý kanál má mať iné náhľadovky"):
nowmation/thumbstyles.py nori(): bright cyan->violet, Nori huge with a shocked face, a giant glowing object, black cartoon edge, slanted
white + yellow words, red arrow. NAHLADOVKY.md has the rules.
python3 examples/poster_svajci.py  -> videos/svajcizlato_sk/thumb.jpg, thumb_b.jpg, thumb_c.jpg and thumb.jpg of the three Shorts"""
import math, os, sys
import cairo
from PIL import Image
H0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H0, os.path.join(H0, '..', 'nowmation')]; os.chdir(H0)
import render as R, props as PROPS
import thumbstyles as T
PH = 'assets/photos/swiss/'; V = 'videos/'
NORI = {'shirt': '#ffbe0b', 'hair': '#2b1a12'}; GUARD = {'shirt': '#1d3557', 'hair': '#6f4518', 'hat': 'cap', 'badge': True}


def layer(draw, W=1600, H=1600):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); draw(cr, W, H); s.flush()
    return Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).copy()


def prop(it, x, y, s):
    def d(cr, W, H): PROPS.draw(cr, {**it, 'x': x, 'y': y, 's': s}, 1.0, x * W, y * H, s * W, W, H, lambda k, dv: it.get(k, dv), 0.0)
    return d


def mascot(spec, expr='wow', pose='shrug', keep=1.0):
    def d(cr, W, H): R.draw_mascot(cr, W / 2, H * .22, W * .17, spec, 1.0, 0.0, expr=expr, pose=pose)
    im = layer(d); return im.crop((0, 0, im.width, int(im.height * (.22 + .17 * (3.6 * keep - 1)))))


def gold(n, text=None, swiss=False):
    return layer(prop({'type': 'goldbar', 'n': n, 'text': text, 'swiss': swiss, 'glow': 0.0}, .5, .78, .7))


def ghosts(n_real, n=5):
    """n bars in a row: n_real gold, the others only dashed outlines (what was never given back)"""
    def d(cr, W, H):
        bw, h = W / (n + .4), W / (n + .4) * .34
        for i in range(n):
            cx, cy = W * .2 / (n + .4) * 2 + bw * (i + .5) - W * .02, H * .6
            if i < n_real: PROPS.draw(cr, {'type': 'goldbar', 'n': 1, 'x': 0, 'y': 0, 's': 0, 'glow': 0.0}, 1.0, cx, cy, bw * .95, W, H, lambda k, dv: dv, 0.0)
            else:
                dd = h * .45; cr.move_to(cx - bw * .47, cy); cr.line_to(cx + bw * .47, cy); cr.line_to(cx + bw * .47 - dd, cy - h); cr.line_to(cx - bw * .47 + dd, cy - h); cr.close_path()
                cr.set_source_rgba(1, 1, 1, .18); cr.fill_preserve(); cr.set_dash([W * .012, W * .008]); cr.set_line_width(W * .006); cr.set_source_rgba(1, 1, 1, .9); cr.stroke(); cr.set_dash([])
    return layer(d, 2000, 900)


def bar_img(text=None, swiss=False, grey=False):
    im = gold(1, text, swiss); a = im.split()[-1]; bb = a.getbbox(); im = im.crop(bb)
    if grey:
        from PIL import ImageOps, ImageEnhance
        g = ImageEnhance.Brightness(ImageOps.grayscale(im.convert('RGB'))).enhance(.55).convert('RGBA'); g.putalpha(im.split()[-1].point(lambda v: v * 7 // 10)); im = g
    return im


def pyramid(rows=(3, 2, 1), grey=(), text_at=None, text='1937', swiss=True):
    """bars stacked into a solid pyramid (no gaps); grey = indexes of greyed bars (counted bottom-left first)"""
    b = bar_img(); w, h = b.size; step_x, step_y = int(w * .9), int(h * .72); Wc = step_x * rows[0] + w; Hc = step_y * (len(rows) - 1) + h
    out = Image.new('RGBA', (Wc, Hc)); k = 0
    for r, n in enumerate(rows):
        x0 = (Wc - (step_x * (n - 1) + w)) // 2; y = Hc - h - r * step_y
        for j in range(n):
            out.alpha_composite(bar_img(text if k == text_at else None, swiss and k == text_at, k in grey), (x0 + j * step_x, y)); k += 1
    return out


def swiss(front, flag=True, alps=True):
    """owner 2027-01-01: "prečo tam nie je vlajka švajčiarska, prečo nie je nakreslené zlato a Švajčiarsko": Alps + a huge Swiss flag behind the gold"""
    from PIL import ImageDraw
    W, H = 2000, 1500; im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); K = (20, 20, 24, 255)
    if alps:
        for pts, snow in (([(0, 1150), (420, 520), (760, 1150)], [(420, 520), (330, 700), (390, 660), (450, 720), (500, 660)]),
                          ([(560, 1150), (1060, 380), (1560, 1150)], [(1060, 380), (950, 570), (1020, 530), (1080, 600), (1150, 540)]),
                          ([(1300, 1150), (1700, 600), (2000, 1000), (2000, 1150)], [(1700, 600), (1620, 720), (1680, 690), (1740, 740), (1790, 700)])):
            d.polygon(pts, fill=(120, 132, 160, 255), outline=K, width=14); d.polygon(snow, fill=(255, 255, 255, 255), outline=K, width=10)
    if flag:
        x0, y0, s_ = 1300, 60, 520; d.rectangle([x0 - 34, y0 - 20, x0 - 6, 1160], fill=(90, 60, 40, 255), outline=K, width=10)
        d.rectangle([x0, y0, x0 + s_, y0 + s_], fill=(218, 41, 28, 255), outline=K, width=16); b = s_ * .094
        cx, cy = x0 + s_ / 2, y0 + s_ / 2; d.rectangle([cx - b, cy - s_ * .3, cx + b, cy + s_ * .3], fill=(255, 255, 255, 255)); d.rectangle([cx - s_ * .3, cy - b, cx + s_ * .3, cy + b], fill=(255, 255, 255, 255))
    f = front.copy(); k = 1500 / max(f.width, 1); f = f.resize((int(f.width * k), int(f.height * k)))
    f = f.crop((0, 0, f.width, min(f.height, H))); im.alpha_composite(f, ((W - f.width) // 2, H - f.height)); return im


def main():
    N = lambda pose='shrug', keep=.62, expr='wow': mascot(NORI, expr, pose, keep)
    L = V + 'svajcizlato_sk/'
    T.nori(swiss(pyramid((3, 2, 1), text_at=1)), N(), 'ZLATO', 'Z BERLÍNA?', L + 'thumb.jpg', arrow_to=(1920 * .24, 1080 * .55))
    T.nori(gold(1, '1937'), N('point'), 'FALOŠNÝ', 'ROK', L + 'thumb_b.jpg', arrow_to=(1920 * .26, 1080 * .6), bg=((255, 120, 90), (110, 10, 60)))
    T.nori(pyramid((3, 2), grey=(0, 1, 2, 3), text_at=4, text=None, swiss=False), N('nono'), 'VRÁTILI', 'PÄTINU', L + 'thumb_c.jpg', arrow_to=(1920 * .46, 1080 * .55), bg=((120, 255, 170), (10, 70, 110)))
    T.nori(layer(prop({'type': 'shredder', 'shred': 1.0, 'save': 1.0}, .5, .5, .5)), mascot(GUARD, 'wow', 'point', .62), 'VYŠETROVALI', 'JEHO?', V + 'svajcistraznik_sk/thumb.jpg', tall=True, bg=((255, 120, 90), (110, 10, 60)))
    T.nori(swiss(pyramid((3, 2, 1), text_at=1)), N('think', .55), 'KÚPIŠ', 'TO ZLATO?', V + 'svajcivolba_sk/thumb.jpg', tall=True)
    T.nori(swiss(pyramid((3, 2), grey=(0, 1, 2, 3), text_at=4, text=None, swiss=False), alps=False), N('shrug', .55), 'IBA', 'PÄTINA?', V + 'svajcicislo_sk/thumb.jpg', tall=True, bg=((120, 255, 170), (10, 70, 110)))


if __name__ == '__main__': main()
