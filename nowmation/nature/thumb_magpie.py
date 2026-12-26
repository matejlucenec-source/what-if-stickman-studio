"""Composed thumbnails for the magpie / cuckoo set (never a frame with text). python3 thumb_magpie.py   -> stories/magpie*_thumb.jpg
long: the magpie holds the stranger's egg, the cuckoo glares behind her (KEEP IT. OR ELSE)
mafia (Short 1): the cuckoo stands over a wrecked nest; choice (Short 2): the egg in the beak, THROW OR KEEP?; number (Short 3): a huge cuckoo chick and a tiny magpie chick."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'stories')]
import nature; sys.modules['nature'] = nature
from nature import *
from magpie_lib import *
from collage import blend


def canvas(W, H, top='#0f2a4a', bot='#2f6d6a'):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); grad(c, 0, H, [(0, top, 1), (1, bot, 1)]); c.paint(); return s, c


def light(c, x, y, r, col=(1, .85, .5), a=.45):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.paint()


def leaves(c, W, H, seed, y0, y1, k=1):
    r = random.Random(seed)
    for col in ('#16352a', '#1f4a36', '#2b5e40'):
        for _ in range(26): x, y = r.uniform(-50, W + 50), r.uniform(y0, y1); e = r.uniform(60, 140) * k; ell(c, x, y, e * 1.2, e); rgb(c, col); c.fill()


def sticks(c, cx, cy, rx, ry, n, seed, w=6):
    r = random.Random(seed); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n): a_ = r.uniform(-PI, PI); k = math.sqrt(r.uniform(.4, 1)); x, y = cx + math.cos(a_) * rx * k, cy + math.sin(a_) * ry * k; l_ = r.uniform(.25, .5) * rx; rot = a_ + PI / 2 + r.uniform(-.7, .7); rgb(c, r.choice(['#6b4527', '#7d5432', '#58381f', '#8c6040'])); c.set_line_width(w); c.move_to(x - math.cos(rot) * l_ / 2, y - math.sin(rot) * l_ / 2); c.line_to(x + math.cos(rot) * l_ / 2, y + math.sin(rot) * l_ / 2); c.stroke()


def vignette(f):
    H, W = f.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * .7), (yy - H / 2) / (H * .7)); v = (1 - .55 * np.clip(r - .45, 0, 1) ** 1.2)[..., None]; return (f * v).astype(np.uint8)


def done(s, W, H): s.flush(); return vignette(np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[..., 2::-1].copy())


def words(f, lines, x, y, size, left=True):
    """lines: [(text, hot)] stacked; x = left edge (left=True) or centre"""
    for txt, hot in lines:
        im = text_img([txt], size, {''.join(q for q in txt.lower() if q.isalnum()): (255, 214, 0)} if hot else {}, 4000); blend(f, im, x + im.shape[1] / 2 if left else x, y + im.shape[0] / 2); y += im.shape[0] * .8
    return y


def long_thumb(out):
    W, H = 1920, 1080; s, c = canvas(W, H, '#0b1f3a', '#355e5a'); light(c, 1250, 420, 900, (1, .8, .45), .55); leaves(c, W, H, 3, 700, 1150, 1.1)
    c.save(); c.translate(1760, 330); c.scale(27, 27); cuckoo(c, 0, 0, .4, 1, -1, 'stand', crest=1, mean=1); c.restore()
    sticks(c, 1350, 1010, 560, 120, 140, 5, 9); light(c, 1000, 520, 260, (1, .9, .5), .6)
    c.save(); c.translate(1560, 960); c.scale(58, 58); magpie(c, 0, 0, .3, 1, -1, 'stand', hold='egg', look=-.05, blink=0); c.restore()
    f = done(s, W, H); words(f, [("KEEP IT.", 0), ("OR ELSE", 1)], 70, 90, 230)
    Image.fromarray(f).resize((1280, 720), Image.LANCZOS).save(out, quality=94)


def mafia_thumb(out):
    W, H = 1080, 1920; s, c = canvas(W, H, '#14101f', '#5a2a22'); light(c, 540, 1150, 900, (1, .45, .2), .5); leaves(c, W, H, 8, 1500, 2000, 1.2)
    r = random.Random(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(70): x, y = 540 + r.uniform(-460, 460), 1300 + r.uniform(-420, 200); a_ = r.uniform(0, PI); l_ = r.uniform(60, 170); rgb(c, r.choice(['#6b4527', '#8c6040', '#58381f'])); c.set_line_width(12); c.move_to(x, y); c.line_to(x + math.cos(a_) * l_, y + math.sin(a_) * l_); c.stroke()
    sticks(c, 540, 1440, 420, 150, 120, 9, 14)
    for x, y, rt in ((360, 1420, .8), (720, 1440, -.6)): egg(c, x, y, 55, rt, 'm', crack=1)
    c.save(); c.translate(560, 1330); c.scale(46, 46); cuckoo(c, 0, 0, .2, 1, -1, 'stand', crest=1, mean=1); c.restore()
    f = done(s, W, H); words(f, [("SHE THREW", 0), ("IT OUT", 1)], 540, 230, 165, left=False)
    Image.fromarray(f).save(out, quality=94)


def choice_thumb(out):
    W, H = 1080, 1920; s, c = canvas(W, H, '#0d2440', '#2e6a5c'); light(c, 540, 1000, 800, (1, .85, .5), .5); leaves(c, W, H, 12, 1480, 2000, 1.1)
    sticks(c, 540, 1480, 520, 140, 120, 11, 13)
    c.save(); c.translate(720, 1430); c.scale(62, 62); magpie(c, 0, 0, .3, 1, -1, 'stand', hold='egg', blink=0); c.restore()
    f = done(s, W, H); words(f, [("THROW IT", 0), ("OR KEEP?", 1)], 540, 230, 190, left=False)
    Image.fromarray(f).save(out, quality=94)


def number_thumb(out):
    W, H = 1080, 1920; s, c = canvas(W, H, '#1b1430', '#6a4a2a'); light(c, 540, 1150, 800, (1, .7, .4), .55)
    c.save(); c.translate(540, 1420); c.scale(60, 60); ell(c, 0, 1.4, 8.6, 3.2); rgb(c, '#4a2f1b'); c.fill(); c.restore(); sticks(c, 540, 1500, 560, 150, 120, 2, 14)
    c.save(); c.translate(470, 1450); c.scale(130, 130); chick(c, 0, 0, .3, 1, 'c', gape=1); c.restore()
    c.save(); c.translate(860, 1470); c.scale(48, 48); chick(c, 0, 0, .3, 1, 'm', gape=.4); c.restore()
    f = done(s, W, H); words(f, [("WHOSE", 0), ("CHICK?", 1)], 540, 230, 210, left=False)
    Image.fromarray(f).save(out, quality=94)


if __name__ == '__main__':
    st = os.path.join(HERE, 'stories')
    long_thumb(f'{st}/magpie_thumb.jpg'); mafia_thumb(f'{st}/magpie_mafia_s1_thumb.jpg'); choice_thumb(f'{st}/magpie_choice_thumb.jpg'); number_thumb(f'{st}/magpie_number_thumb.jpg')
