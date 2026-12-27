#!/usr/bin/env python3
"""Poster thumbnails for the magpie / cuckoo set (owner 2026-12-27: back to the strong look, nowmation/poster_kit.py):
red picture of the tree and the cut-open nest behind, ONE huge cut-out bird with a white edge, giant words on torn gold paper.
python3 poster_magpie.py  -> stories/magpie_thumb.jpg, magpie_mafia_s1_thumb.jpg, magpie_choice_thumb.jpg, magpie_number_thumb.jpg"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'stories'), os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), 'collage')]
import nature; sys.modules['nature'] = nature
from nature import *
from magpie_lib import *
from poster_kit import red_bg, glow, sticker, words, save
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
    W, H = 1920, 1080
    bgL = lambda cam=(4, -64, 2.2): red_bg(scene(W, H, cam), W, H)
    im = glow(bgL(), W * .64, H * .55, W * .45); im = sticker(im, front(CUC(crest=1, mean=1), .62), W * .9, H * .46, h=H * .42)
    im = sticker(im, front(MAG(hold='egg')), W * .62, H * 1.04, h=H * .98); save(words(im, 'KEEP IT.', 'OR ELSE'), os.path.join(ST, 'magpie_thumb.jpg'), (1280, 720))
    W, H = 1080, 1920
    bgS = lambda cam=(4, -64, 2.6): red_bg(scene(W, H, cam), W, H)
    im = glow(bgS(), W * .5, H * .62, W * .7); im = sticker(im, broken(), W * .5, H * .86, w=W * .95); im = sticker(im, CUC(crest=1, mean=1), W * .52, H * .7, h=H * .32)
    save(words(im, 'SHE THREW', 'IT OUT'), os.path.join(ST, 'magpie_mafia_s1_thumb.jpg'))
    im = glow(bgS(), W * .5, H * .62, W * .7); im = sticker(im, front(MAG(hold='egg')), W * .54, H * .99, h=H * .56); save(words(im, 'THROW IT', 'OR KEEP?'), os.path.join(ST, 'magpie_choice_thumb.jpg'))
    im = glow(bgS(), W * .5, H * .62, W * .7); im = sticker(im, chicks(1), W * .5, H * .98, w=W * .98); save(words(im, 'WHOSE', 'CHICK?'), os.path.join(ST, 'magpie_number_thumb.jpg'))


if __name__ == '__main__': main()
