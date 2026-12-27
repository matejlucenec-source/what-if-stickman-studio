#!/usr/bin/env python3
"""nowMation thumbnails for the magpie / cuckoo set in the channel's OWN style (owner 2026-12-27: "každý kanál má mať iné náhľadovky"):
nowmation/thumbstyles.py night(): the tree in deep blue night, the bird extremely close with warm rim light, cream serif + one orange word.
python3 poster_magpie.py  -> stories/magpie_thumb.jpg, magpie_mafia_s1_thumb.jpg, magpie_choice_thumb.jpg, magpie_number_thumb.jpg"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'stories'), os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), 'collage')]
import nature; sys.modules['nature'] = nature
from nature import *
from magpie_lib import *
import thumbstyles as T
ST = os.path.join(HERE, 'stories')


def surf(W, H, draw, rgba=True):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32 if rgba else cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); draw(c, W, H); s.flush()
    return Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).copy()


def scene(W, H, cam, eggs=True):
    """the tree with the cut-open nest (no birds, no words) as the picture behind"""
    def d(c, W, H):
        box = begin(c, W, H, cam); wd = world(); wd.back(c, cam, 'day', 1.0, box); ground(c, box); tree(c, CT[0], 0, CT[1], 22, 1.0, seed=3); tree(c, 0, 0, -62, 30, 1.0, seed=1); nest(c, *N, 1.0)
        if eggs: [egg(c, x, y) for x, y in EGGS]
        nest_front(c, *N, 1.0); tree(c, 0, 0, -62, 30, 1.0, seed=1, back=False, hole=(N[0], N[1], NR[0] + 2.5, NR[1] + 2.5)); perches(c)
    return surf(W, H, d).convert('RGB')


def bird(draw, k=40):
    """a bird drawn at scale k on a big transparent canvas (cropped later by sticker)"""
    def d(c, W, H): c.translate(W / 2, H * .82); c.scale(k, k); draw(c)
    return surf(1800, 1400, d)


def front(im, frac=.58):
    """head and chest only (the long tail would make the bird small)"""
    bb = im.split()[-1].getbbox(); im = im.crop(bb); return im.crop((0, 0, int(im.width * frac), im.height))


MAG = lambda **kw: bird(lambda c: magpie(c, 0, 0, .3, 1, -1, 'stand', blink=0, **kw))
CUC = lambda **kw: bird(lambda c: cuckoo(c, 0, 0, .3, 1, -1, 'stand', **kw))


def chicks(n_m=1):
    def d(c, W, H):
        c.translate(W * .38, H * .9); c.scale(150, 150); chick(c, 0, 0, .3, 1, 'c', gape=1)
        for i in range(n_m): c.save(); c.translate(3.2 + i * 1.8, .1); c.scale(.45, .45); chick(c, 0, 0, .3 + i, 1, 'm', gape=.5); c.restore()
    return surf(1800, 1200, d)


def broken():
    """the wrecked nest: flying sticks + cracked eggs"""
    def d(c, W, H): c.translate(W / 2, H * .55); c.scale(26, 26); nest(c, 0, 0, 1.0, build=1, burst=.18); [egg(c, x, 4.5, 1.6, r, 'm', crack=1) for x, r in ((-5, .7), (2, -.5), (6, .3))]
    return surf(1400, 1000, d)


def main():
    J = lambda n: os.path.join(ST, n)
    T.night(scene(1920, 1080, (4, -64, 2.2)), front(MAG(hold='egg')), 'Keep it.', 'Or else.', J('magpie_thumb.jpg'), second=front(CUC(crest=1, mean=1), .62))
    T.night(scene(1080, 1920, (4, -64, 2.6)), front(CUC(crest=1, mean=1), .62), 'She threw', 'it out', J('magpie_mafia_s1_thumb.jpg'), tall=True)
    T.night(scene(1080, 1920, (4, -64, 2.6)), front(MAG(hold='egg')), 'Throw it', 'or keep?', J('magpie_choice_thumb.jpg'), tall=True)
    T.night(scene(1080, 1920, (4, -64, 2.6)), chicks(1), 'Whose', 'chick?', J('magpie_number_thumb.jpg'), tall=True, rimcol=(255, 200, 90))


if __name__ == '__main__': main()
