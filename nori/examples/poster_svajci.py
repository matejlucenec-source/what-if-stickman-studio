#!/usr/bin/env python3
"""Poster thumbnails for the Swiss gold set (owner 2026-12-27: back to the strong look: red picture of the event, ONE huge cut-out subject with a
white edge, giant words on torn gold paper; nowmation/poster_kit.py). Background: Merkers mine 1945 (NARA, public domain).
python3 examples/poster_svajci.py  -> videos/svajcizlato_sk/thumb.jpg, thumb_b.jpg, thumb_c.jpg and thumb.jpg of the three Shorts"""
import math, os, sys
import cairo
from PIL import Image
H0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H0, os.path.join(H0, '..', 'nowmation')]; os.chdir(H0)
import render as R, props as PROPS
from poster_kit import red_bg, glow, sticker, words, save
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


def bg(W, H, focus=(.5, .6), zoom=1.15): return red_bg(PH + 'merkers_0.jpg', W, H, focus, zoom)


def main():
    W, H = 1920, 1080
    # A: ZLATO Z BERLÍNA?  huge gold stack + shocked Nori
    im = glow(bg(W, H), W * .62, H * .62, W * .42); im = sticker(im, pyramid((3, 2, 1), text_at=1), W * .56, H * 1.0, h=H * .6)
    im = sticker(im, mascot(NORI, 'wow', 'shrug', .62), W * .86, H * .99, h=H * .86); save(words(im, 'ZLATO', 'Z BERLÍNA?'), V + 'svajcizlato_sk/thumb.jpg', (1280, 720))
    # B: FALOŠNÝ ROK  one giant bar stamped 1937
    im = glow(bg(W, H, (.4, .5)), W * .66, H * .6, W * .45); im = sticker(im, gold(1, '1937'), W * .75, H * .86, w=W * .44)
    save(words(im, 'FALOŠNÝ', 'ROK'), V + 'svajcizlato_sk/thumb_b.jpg', (1280, 720))
    # C: VRÁTILI PÄTINU  one gold bar, four empty outlines
    im = glow(bg(W, H, (.6, .5)), W * .66, H * .66, W * .4); im = sticker(im, pyramid((3, 2), grey=(0, 1, 2, 3), text_at=4, text=None, swiss=False), W * .72, H * .96, w=W * .5)
    save(words(im, 'VRÁTILI', 'PÄTINU'), V + 'svajcizlato_sk/thumb_c.jpg', (1280, 720))
    W, H = 1080, 1920
    # Short 1: the guard and the shredder
    im = glow(red_bg(PH + 'snb_0.jpg', W, H, (.5, .5), 1.2), W * .5, H * .58, W * .7)
    im = sticker(im, layer(prop({'type': 'shredder', 'shred': 1.0, 'save': 1.0}, .5, .5, .5)), W * .7, H * .97, h=H * .36)
    im = sticker(im, mascot(GUARD, 'wow', 'point', .7), W * .36, H * .99, h=H * .56); save(words(im, 'VYŠETROVALI', 'JEHO?'), V + 'svajcistraznik_sk/thumb.jpg')
    # Short 2: KÚPIŠ TO ZLATO?
    im = glow(bg(W, H, (.5, .55), 1.2), W * .5, H * .56, W * .7); im = sticker(im, pyramid((3, 2, 1), text_at=1), W * .5, H * .7, w=W * .9)
    im = sticker(im, mascot(NORI, 'wow', 'think', .55), W * .5, H * 1.0, h=H * .34); save(words(im, 'KÚPIŠ', 'TO ZLATO?'), V + 'svajcivolba_sk/thumb.jpg')
    # Short 3: IBA PÄTINA?
    im = glow(bg(W, H, (.55, .5), 1.2), W * .5, H * .55, W * .7); im = sticker(im, pyramid((3, 2), grey=(0, 1, 2, 3), text_at=4, text=None, swiss=False), W * .5, H * .7, w=W * .9)
    im = sticker(im, mascot(NORI, 'wow', 'shrug', .55), W * .5, H * 1.0, h=H * .3); save(words(im, 'IBA', 'PÄTINA?'), V + 'svajcicislo_sk/thumb.jpg')


if __name__ == '__main__': main()
