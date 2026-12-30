"""Composed thumbnails for shadow/turek (thumbstyles.shadow: amber screen, one huge black silhouette, ONE red thing). python3 thumb_turek.py"""
import sys, os, math, numpy as np, cairocffi as cairo
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.dirname(D)]
import shadow as S, thumbstyles as T
from PIL import Image
INK, RED = (0, 0, 0), (.9, .12, .1)


def layer(draw, W=1600, H=1600):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); draw(c); s.flush()
    return Image.fromarray(np.frombuffer(bytes(s.get_data()), np.uint8).reshape(H, W, 4)[:, :, [2, 1, 0, 3]].copy())
def pup(c, kind, x, y, k, face, a, b, col=INK, lean=0, **q):
    c.save(); c.translate(x, y); c.rotate(lean); c.scale(k * (1 if face < 0 else -1), k); c.set_source_rgb(*col); S.puppet(c, dict(kind=kind, **q), .5, a, b); c.restore()


def long_(c):                                        # the Turk with its cabinet cut open, a red man crouched inside
    pup(c, 'turek', 800, 1560, 13, -1, 1.6, .3, cut=True); pup(c, 'muz', 1010, 1402, 3.4, -1, 1.9, .3, RED, lean=.12, sit=True)
def nap(c):                                          # Napoleon face to face with the Turk, the red king between them
    pup(c, 'napoleon', 330, 1560, 12, 1, 1.5, .2); pup(c, 'turek', 1150, 1560, 12, -1, 1.55, .25)
    c.save(); c.translate(740, 900); c.scale(1.6, 1.6); c.set_source_rgb(*RED); S.fill(c, [(-46, 90), (46, 90), (40, 70), (24, 62), (18, 0), (30, -12), (14, -22), (12, -52), (-12, -52), (-14, -22), (-30, -12), (-18, 0), (-24, 62), (-40, 70)]); c.rectangle(-5, -96, 10, 40); c.fill(); c.rectangle(-20, -82, 40, 10); c.fill(); c.restore()
def hot(c):                                          # you, slumping in the box, the red candle
    c.set_source_rgb(*INK); c.rectangle(0, 0, 1600, 140); c.fill(); c.rectangle(0, 1460, 1600, 140); c.fill(); c.rectangle(0, 0, 90, 1600); c.fill(); c.rectangle(1510, 0, 90, 1600); c.fill()
    for i in range(7): x = 220 + i * 190; c.set_line_width(5); c.move_to(x, 140); c.line_to(x, 230 + (i % 3) * 40); c.stroke(); c.arc(x, 250 + (i % 3) * 40, 22, 0, 7); c.fill()
    pup(c, 'muz', 760, 1470, 13, -1, .2, .3, lean=.45, sit=True)
    c.set_source_rgb(*RED); c.rectangle(1240, 1100, 70, 300); c.fill(); c.move_to(1275, 960); c.curve_to(1340, 1040, 1320, 1100, 1275, 1100); c.curve_to(1230, 1100, 1210, 1040, 1275, 960); c.fill()
def n87(c):                                          # the Turk huge, a red question mark over the box
    pup(c, 'turek', 800, 1560, 14, -1, 1.6, .3); c.set_source_rgb(*RED); c.set_line_width(60); c.arc(330, 380, 110, math.pi * 1.05, math.pi * 2.3); c.stroke(); c.rectangle(300, 500, 60, 110); c.fill(); c.arc(330, 680, 38, 0, 7); c.fill()


if __name__ == '__main__':
    bad = []
    bad += T.shadow(layer(long_), 'KTO JE', 'VNÚTRI?', os.path.join(D, 'turek_thumb.jpg')) or []
    bad += T.shadow(layer(nap), 'NAPOLEON', 'PREHRAL', os.path.join(D, 'turek_napoleon_thumb.jpg'), tall=True) or []
    bad += T.shadow(layer(hot), 'OMDLIEŠ', 'ALEBO VYJDEŠ?', os.path.join(D, 'turek_horucava_thumb.jpg'), tall=True) or []
    bad += T.shadow(layer(n87), 'PRAVDA', 'NESTAČILA', os.path.join(D, 'turek_dvakrat_thumb.jpg'), tall=True) or []
    print('WRONG' if bad else 'all OK')
