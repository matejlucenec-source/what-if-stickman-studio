"""Composed thumbnails for shadow/banik. python3 thumb_banik.py  (writes banik_thumb.jpg and the three Shorts)"""
import sys, os, random, numpy as np, cairocffi as cairo
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.dirname(D)]
import shadow as S
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(S.ROOT, 'fonts', 'Montserrat-Black.ttf'); INK = (.05, .01, .02); FIRE = [(0, (1, .9, .5)), (.3, (.98, .55, .12)), (1, (.4, .05, .03))]; COLD = [(0, (.75, .9, 1)), (.3, (.2, .42, .85)), (1, (.02, .05, .2))]
def new(W, H): s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); return s, cairo.Context(s)
def glow(c, st, x, y, r, W, H): g = cairo.RadialGradient(x, y, 10, x, y, r); [g.add_color_stop_rgb(p, *q) for p, q in st]; c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
def pup(c, kind, x, y, k, face, a, b, lean=0, **q): c.save(); c.translate(x, y); c.rotate(lean); c.scale(k * (1 if face < 0 else -1), k); c.set_source_rgb(*INK); S.puppet(c, dict(kind=kind, **q), .5, a, b); c.restore()
def rock(c, pts, seed, j):
    r = random.Random(seed); c.set_source_rgb(*INK); c.new_path()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5 / 70))
        for i in range(n): c.line_to(x0 + (x1 - x0) * i / n + r.uniform(-j, j), y0 + (y1 - y0) * i / n + r.uniform(-j, j))
    c.close_path(); c.fill()
def eye(c, x, y, r=11): c.set_source_rgb(1, .12, .05); c.new_sub_path(); c.arc(x, y, r, 0, 7); c.fill()
def waves(c, x, y, s, col):
    c.set_source_rgb(*col); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in (1, 2, 3): c.new_sub_path(); c.arc(x, y, 62 * i, *((-.6, .6) if s > 0 else (2.54, 3.74))); c.stroke()
def done(s, W, H, texts, out, size):
    s.flush(); f = Image.fromarray(np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[..., 2::-1].copy()); d = ImageDraw.Draw(f)
    for t, x, y, z, col in texts: d.text((x, y), t, font=ImageFont.truetype(F, z), fill=col, stroke_width=z // 10, stroke_fill=(10, 4, 6), anchor='mm')
    f.resize(size, Image.LANCZOS).save(os.path.join(D, out), quality=94)
Y, WH, RD = (255, 221, 0), (255, 255, 255), (255, 60, 40)
# long: a rock wall, on one side the miner listens, on the other somebody knocks
W, H = 1920, 1080; s, c = new(W, H); glow(c, FIRE, 520, 560, 900, W, H); c.save(); c.rectangle(1080, 0, W, H); c.clip(); glow(c, COLD, 1500, 600, 720, W, H); c.restore()
rock(c, [(-60, -60), (1980, -60), (1980, 90), (1190, 120), (1200, 960), (1980, 930), (1980, 1150), (-60, 1150), (-60, 950), (900, 970), (940, 110), (-60, 80)], 4, 22)
pup(c, 'banik', 700, 985, 7.8, 1, 1.75, -.15, .07); pup(c, 'permonik', 1480, 965, 5.0, -1, 1.7, .1, 0, hold=None); eye(c, 1455, 512, 11); waves(c, 1190, 600, 1, (1, .93, .55))
done(s, W, H, [('KTO', 330, 230, 210, WH), ('KLOPE?', 1560, 215, 170, Y)], 'banik_thumb.jpg', (1280, 720))
W, H = 1080, 1920
# short 1: run
s, c = new(W, H); glow(c, FIRE, 620, 900, 1000, W, H); rock(c, [(-60, -60), (1140, -60), (1140, 420), (700, 560), (520, 480), (-60, 640)], 7, 40); rock(c, [(-60, 1560), (1140, 1500), (1140, 2000), (-60, 2000)], 3, 24)
r = random.Random(5)
for _ in range(16): x, y, q = r.uniform(480, 1060), r.uniform(560, 1250), r.uniform(26, 80); rock(c, [(x, y), (x + q, y - q * .5), (x + q * 1.5, y + q * .5), (x + q * .6, y + q)], int(x), 6)
pup(c, 'banik', 420, 1560, 9.2, -1, 1.5, 1.0, -.2, walk=True); done(s, W, H, [('UTEKAJ!', 540, 330, 215, Y)], 'banik_stena_thumb.jpg', (1080, 1920))
# short 2: silver or life
s, c = new(W, H); glow(c, [(0, (1, 1, 1)), (.2, (.8, .9, 1)), (.5, (.25, .4, .75)), (1, (.03, .05, .16))], 760, 860, 1100, W, H); rock(c, [(-60, -60), (1140, -60), (1140, 520), (-60, 600)], 12, 36); rock(c, [(-60, 1560), (1140, 1500), (1140, 2000), (-60, 2000)], 3, 24)
c.set_source_rgb(.97, .98, 1); c.set_line_width(110); c.set_line_join(cairo.LINE_JOIN_BEVEL); c.move_to(1120, 620); [c.line_to(x, y) for x, y in ((930, 800), (1010, 1010), (820, 1200), (900, 1420))]; c.stroke(); pup(c, 'banik', 380, 1560, 8.6, 1, 1.75, .3, 0, hold='pick', sword=.3)
c.set_source_rgb(.9, .13, .08); c.set_line_width(20); c.move_to(300, 520); [c.line_to(x, y) for x, y in ((370, 440), (320, 350), (440, 250), (380, 140), (500, 0))]; c.stroke(); done(s, W, H, [('3', 215, 330, 330, Y), ('SEKUNDY', 560, 1735, 180, WH)], 'banik_striebro_thumb.jpg', (1080, 1920))
# short 3: the tower that knocks at 2:30
s, c = new(W, H); glow(c, COLD, 540, 760, 1100, W, H); c.set_source_rgb(*INK); c.save(); c.translate(-W * .35, -120); c.scale(1.7, 1.0); S.L_klop(c, W, H * 1.05); c.restore(); rock(c, [(-60, 1470), (1140, 1450), (1140, 2000), (-60, 2000)], 3, 14); waves(c, 760, 420, 1, (1, .85, .3)); waves(c, 380, 420, -1, (1, .85, .3))
done(s, W, H, [('2:30', 540, 1690, 330, Y)], 'banik_veza_thumb.jpg', (1080, 1920))
