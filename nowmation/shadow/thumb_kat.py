"""Composed thumbnail for shadow/kat: by day an axe, by night a queue of patients. python3 thumb_kat.py out.jpg"""
import sys, math, os, numpy as np, cairocffi as cairo
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import shadow as S
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080; F = os.path.join(S.ROOT, 'fonts', 'Montserrat-Black.ttf')
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
def fill(st, x0, y0, r, box): g = cairo.RadialGradient(x0, y0, 10, x0, y0, r); [g.add_color_stop_rgb(p, *q) for p, q in st]; c.rectangle(*box); c.set_source(g); c.fill()
fill([(0, (1, .86, .4)), (.35, (.98, .5, .1)), (1, (.55, .07, .03))], 470, 430, 900, (0, 0, W, H))
c.save(); c.move_to(1010, 0); c.line_to(W, 0); c.line_to(W, H); c.line_to(860, H); c.close_path(); c.clip(); fill([(0, (.75, .9, 1)), (.3, (.2, .42, .85)), (1, (.02, .05, .2))], 1560, 300, 950, (800, 0, W, H)); c.set_source_rgb(1, 1, .92); c.new_sub_path(); c.arc(1640, 210, 95, 0, 7); c.fill(); c.restore()
c.set_source_rgb(1, .95, .8); c.set_line_width(14); c.move_to(1010, 0); c.line_to(860, H); c.stroke()
c.set_source_rgb(.05, .01, .02); c.rectangle(0, 985, W, 200); c.fill()
def pup(kind, x, k, face, a, b, t=.5, **q): c.save(); c.translate(x, 1000); c.scale(k * (1 if face < 0 else -1), k); c.set_source_rgb(.05, .01, .02); S.puppet(c, dict(kind=kind, **q), t, a, b); c.restore()
pup('kat', 520, 9.6, 1, 1.0, .35, hold='sword', sword=-.95)
pup('kat', 1130, 7.6, 1, 1.25, .15)
for i, (kd, x, k) in enumerate((('muz', 1450, 6.4), ('zena', 1640, 5.9), ('richtar', 1820, 6.2))): pup(kd, x, k, -1, 1.35, .25, i, lean=-.1)
for ex, ey, r in ((556, 134, 11),): c.set_source_rgb(1, .12, .05); c.new_sub_path(); c.arc(ex, ey, r, 0, 7); c.fill()
s.flush(); f = Image.fromarray(np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[..., 2::-1].copy()); d = ImageDraw.Draw(f)
for t, x, y, z, col in (('CEZ DEŇ', 60, 860, 150, (255, 255, 255)), ('V NOCI', 1130, 860, 190, (255, 221, 0))): d.text((x, y), t, font=ImageFont.truetype(F, z), fill=col, stroke_width=z // 10, stroke_fill=(10, 4, 6))
f.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=94)
