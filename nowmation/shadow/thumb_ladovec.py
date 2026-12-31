"""Composed thumbnails for shadow/ladovec (thumbstyles.shadow: amber screen, one huge black silhouette, ONE red thing). python3 thumb_ladovec.py"""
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
def arrowhead(c, x, y, k, rot):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.set_source_rgb(*RED); S.fill(c, [(0, -120), (34, -40), (12, -30), (12, -20), (-12, -20), (-12, -30), (-34, -40)]); c.set_line_width(12); c.move_to(0, -20); c.line_to(0, 60); c.stroke(); c.restore()


def long_(c):                                        # the man from the ice, huge, a red arrowhead stuck in his back
    pup(c, 'otzi', 820, 1560, 14, 1, .4, .5); arrowhead(c, 610, 560, 2.4, 2.2)
def sip(c):                                          # he sinks into the ice, the huge red arrowhead over his shoulder
    pup(c, 'otzi', 800, 1700, 14, 1, .3, .4, lean=.25); c.set_source_rgb(*INK); S.fill(c, [(0, 1600), (0, 1380), (500, 1320), (1100, 1360), (1600, 1300), (1600, 1600)]); arrowhead(c, 560, 520, 3.0, 2.3)
def obzri(c):                                        # he looks back over his shoulder, the archer far behind him
    pup(c, 'otzi', 620, 1560, 13, -1, .3, .5); pup(c, 'muz', 1420, 1560, 4.4, -1, 1.6, .2, hold='bow'); arrowhead(c, 1170, 1180, 1.2, -1.57)
def metre(c):                                        # the man from the ice and a red border line right behind him
    pup(c, 'otzi', 520, 1560, 10, 1, .4, .5); c.set_source_rgb(*RED); c.set_line_width(30)
    for y in range(500, 1560, 120): c.move_to(1300, y); c.line_to(1300, y + 70)
    c.stroke()


if __name__ == '__main__':
    bad = []
    bad += T.shadow(layer(long_), 'KTO', 'STRIEĽAL?', os.path.join(D, 'ladovec_thumb.jpg')) or []
    bad += T.shadow(layer(sip), 'ZIMA?', 'NIE. ŠÍP', os.path.join(D, 'ladovec_sip_thumb.jpg'), tall=True) or []
    bad += T.shadow(layer(obzri), 'OBZRI', 'SA!', os.path.join(D, 'ladovec_obzri_thumb.jpg'), tall=True) or []
    bad += T.shadow(layer(metre), '92 METROV', 'ZA HRANICOU', os.path.join(D, 'ladovec_metre_thumb.jpg'), tall=True) or []
    print('WRONG' if bad else 'all OK', bad)
