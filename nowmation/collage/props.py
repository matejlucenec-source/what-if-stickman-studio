#!/usr/bin/env python3
"""Paper props drawn in code for the collage engine (own work, no licence needed): python3 props.py -> photos/<name>.jpg + <name>_cut.png"""
import cairocffi as C, math, os, random
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos'); N = 1000
INK, CREAM, RED, YEL, TEAL, NAVY, BRO, GRY, WHT, SKY = [tuple(v / 255 for v in c) for c in ((26, 26, 32), (244, 232, 208), (214, 52, 40), (250, 200, 32), (28, 128, 122), (24, 52, 92), (134, 84, 48), (150, 150, 158), (255, 255, 255), (120, 180, 214))]
class P:
    def __init__(s): s.s = C.ImageSurface(C.FORMAT_ARGB32, N, N); s.c = C.Context(s.s); s.c.set_line_join(C.LINE_JOIN_ROUND); s.c.set_line_cap(C.LINE_CAP_ROUND)
    def f(s, col, line=9, lc=INK): s.c.set_source_rgb(*col); s.c.fill_preserve() if line else s.c.fill(); line and (s.c.set_source_rgb(*lc), s.c.set_line_width(line), s.c.stroke())
    def r(s, x, y, w, h, col, line=9): s.c.rectangle(x, y, w, h); s.f(col, line)
    def p(s, pts, col, line=9): s.c.move_to(*pts[0]); [s.c.line_to(*q) for q in pts[1:]]; s.c.close_path(); s.f(col, line)
    def o(s, x, y, rx, ry, col, line=9): s.c.save(); s.c.translate(x, y); s.c.scale(rx, ry); s.c.new_sub_path(); s.c.arc(0, 0, 1, 0, 7); s.c.restore(); s.f(col, line)
    def l(s, pts, w=12, col=INK): s.c.new_path(); s.c.move_to(*pts[0]); [s.c.line_to(*q) for q in pts[1:]]; s.c.set_source_rgb(*col); s.c.set_line_width(w); s.c.stroke()
    def t(s, x, y, txt, z, col=INK):
        s.c.select_font_face('DejaVu Sans', C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); s.c.set_font_size(z); e = s.c.text_extents(txt); s.c.move_to(x - e[2] / 2 - e[0], y); s.c.set_source_rgb(*col); s.c.show_text(txt); s.c.new_path()
    def save(s, name):
        s.s.flush(); im = Image.frombuffer('RGBA', (N, N), bytes(s.s.get_data()), 'raw', 'BGRa', 0, 1); im = im.crop(im.getbbox()); im.save(f'{D}/{name}_cut.png'); b = Image.new('RGB', im.size, 'white'); b.paste(im, (0, 0), im); b.save(f'{D}/{name}.jpg', quality=92)
def person(c, x, y, h, col):      # a paper child without a face, feet at y
    k = h / 100; c.o(x, y - 88 * k, 11 * k, 12 * k, (.93, .76, .62)); c.p([(x - 12 * k, y - 90 * k), (x - 9 * k, y - 103 * k), (x + 9 * k, y - 104 * k), (x + 12 * k, y - 89 * k), (x + 5 * k, y - 95 * k)], INK, 0)
    c.p([(x - 13 * k, y - 74 * k), (x + 13 * k, y - 74 * k), (x + 23 * k, y - 42 * k), (x + 16 * k, y - 40 * k), (x + 13 * k, y - 36 * k), (x - 13 * k, y - 36 * k), (x - 16 * k, y - 40 * k), (x - 23 * k, y - 42 * k)], col); c.p([(x - 12 * k, y - 37 * k), (x + 12 * k, y - 37 * k), (x + 11 * k, y - 3 * k), (x + 2 * k, y - 3 * k), (x, y - 26 * k), (x - 2 * k, y - 3 * k), (x - 11 * k, y - 3 * k)], NAVY); [c.o(x + d * k, y - 2 * k, 8 * k, 4 * k, INK, 0) for d in (-8, 8)]
def adult(c, x, y, h, col, robe=None, bag=False):
    person(c, x, y, h, col); k = h / 100
    if robe: c.p([(x - 14 * k, y - 75 * k), (x + 14 * k, y - 75 * k), (x + 30 * k, y - 8 * k), (x - 30 * k, y - 8 * k)], robe); c.p([(x - 7 * k, y - 75 * k), (x + 7 * k, y - 75 * k), (x, y - 58 * k)], WHT, 6); c.l([(x, y - 58 * k), (x, y - 10 * k)], 6)
    if bag: c.r(x - 33 * k, y - 72 * k, 18 * k, 32 * k, YEL); c.r(x - 31 * k, y - 56 * k, 14 * k, 13 * k, BRO, 6)
def make():
    c = P(); adult(c, 520, 960, 580, SKY, bag=True); c.save('kid_bag')
    c = P(); adult(c, 500, 960, 600, INK, robe=(.3, .16, .42)); c.save('kid_robe')
    c = P(); adult(c, 500, 960, 880, GRY); [c.o(500 + dx, 960 - 80.5 * 8.8 + dy, 5, 5, BRO, 0) for dx in range(-60, 61, 15) for dy in (8, 24, 38) if abs(dx) < 70 - dy]; c.save('man')
    c = P(); adult(c, 500, 960, 880, INK, robe=(.3, .16, .42)); [c.o(500 + dx, 960 - 80.5 * 8.8 + dy, 5, 5, BRO, 0) for dx in range(-60, 61, 15) for dy in (8, 24, 38) if abs(dx) < 70 - dy]; c.save('man_robe')
    c = P(); c.r(200, 420, 480, 330, INK, 12); c.p([(680, 520), (850, 440), (850, 730), (680, 650)], GRY); [(c.o(x, 290, 135, 135, NAVY), c.o(x, 290, 36, 36, CREAM), [c.o(x + 78 * math.cos(a), 290 + 78 * math.sin(a), 24, 24, CREAM, 5) for a in (0, 1.57, 3.14, 4.71)]) for x in (290, 575)]; c.l([(440, 750), (260, 950)], 24); c.l([(440, 750), (620, 950)], 24); c.o(290, 590, 22, 22, RED, 5); c.save('camera')
    c = P(); c.r(150, 160, 700, 720, (.86, .82, .74), 12); c.r(130, 130, 700, 720, WHT, 12); c.r(130, 130, 700, 150, RED, 12); [c.o(x, 130, 22, 36, GRY) for x in (300, 660)]; c.p([(620, 850), (830, 650), (830, 850)], CREAM); c.save('page')
    c = P(); c.r(90, 400, 820, 60, BRO); [c.r(x, 460, 50, 420, BRO) for x in (140, 810)]; [(c.o(x, 385, 60, 14, WHT, 6), c.r(x - 14, 250, 28, 125, CREAM, 5), c.o(x, 225, 14, 26, YEL, 4)) for x in (220, 500, 780)]; c.r(60, 180, 0.1, 0.1, INK, 0); c.save('table')
    c = P(); c.r(120, 130, 760, 780, WHT, 12); c.r(120, 130, 760, 170, RED, 12); [c.o(x, 130, 26, 40, GRY) for x in (270, 500, 730)]
    for i in range(5):
        for j in range(4): c.r(170 + i * 135, 350 + j * 132, 112, 108, CREAM, 5)
    [c.l([(180 + i * 135, 360 + j * 132), (272 + i * 135, 448 + j * 132)], 14, RED) for i, j in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (0, 1), (1, 1), (2, 1))]; c.save('calendar')
    c = P(); c.c.move_to(300, 180); c.c.curve_to(420, 100, 460, 210, 500, 210); c.c.curve_to(540, 210, 590, 100, 700, 180); c.c.curve_to(860, 300, 760, 520, 720, 640); c.c.curve_to(690, 860, 610, 900, 590, 760); c.c.curve_to(570, 600, 430, 600, 410, 760); c.c.curve_to(390, 900, 310, 860, 280, 640); c.c.curve_to(240, 520, 140, 300, 300, 180); c.f(WHT, 14); c.l([(330, 270), (300, 350), (310, 430)], 20, SKY); c.save('tooth')
    c = P(); [c.r(x, y, w, 900 - y, col) for x, y, w, col in ((90, 480, 150, GRY), (760, 420, 150, GRY), (240, 560, 520, (.6, .6, .64)), (330, 300, 130, GRY), (560, 380, 120, GRY))]; [c.p([(x - 20, y), (x + w / 2, y - h), (x + w + 20, y)], NAVY) for x, y, w, h in ((90, 480, 150, 190), (760, 420, 150, 210), (330, 300, 130, 200), (560, 380, 120, 170))]
    [c.r(x, y, 34, 56, YEL, 6) for x, y in ((148, 560), (148, 700), (818, 520), (818, 680), (378, 400), (378, 640), (603, 460), (603, 640), (290, 660), (680, 660))]; c.c.move_to(440, 900); c.c.line_to(440, 790); c.c.arc(500, 790, 60, math.pi, 0); c.c.line_to(560, 900); c.c.close_path(); c.f(BRO); c.save('castle')
    c = P(); c.c.move_to(280, 160); c.c.line_to(720, 160); c.c.curve_to(720, 400, 540, 440, 535, 500); c.c.curve_to(540, 560, 720, 600, 720, 840); c.c.line_to(280, 840); c.c.curve_to(280, 600, 460, 560, 465, 500); c.c.curve_to(460, 440, 280, 400, 280, 160); c.f((.85, .93, .97), 10); c.p([(345, 330), (655, 330), (515, 480), (485, 480)], YEL, 0); c.p([(310, 830), (690, 830), (500, 660)], YEL, 0); c.l([(500, 480), (500, 700)], 10, YEL); [c.r(230, y, 540, 60, BRO) for y in (100, 840)]; c.save('hourglass')
    c = P(); c.c.save(); c.c.translate(500, 500); c.c.rotate(-.7); c.p([(-400, -26), (380, -9), (380, 9), (-400, 26)], BRO); c.r(-400, -36, 170, 72, INK); c.c.restore(); [c.p([(x + (r if i % 2 == 0 else r * .4) * math.cos(i * math.pi / 5 - 1.57), y + (r if i % 2 == 0 else r * .4) * math.sin(i * math.pi / 5 - 1.57)) for i in range(10)], YEL, 7) for x, y, r in ((835, 215, 105), (680, 130, 50), (900, 420, 55))]; c.save('wand')
    c = P(); c.r(110, 420, 780, 470, (.76, .36, .26)); c.p([(70, 430), (500, 200), (930, 430)], NAVY); c.r(430, 640, 140, 250, TEAL); [c.r(x, y, 110, 110, SKY) for x in (170, 290, 600, 720) for y in (490, 680)]; c.o(500, 350, 52, 52, WHT); c.l([(500, 350), (500, 318)], 8); c.l([(500, 350), (524, 356)], 8); c.r(360, 520, 280, 78, CREAM); c.t(500, 580, 'SCHOOL', 56); c.save('school')
    c = P(); c.p([(430, 120), (570, 120), (570, 400), (800, 840), (760, 900), (240, 900), (200, 840), (430, 400)], (.88, .95, .97), 12); c.p([(335, 600), (665, 600), (785, 835), (750, 885), (250, 885), (215, 835)], (.35, .78, .42), 0); [c.o(x, y, r, r, (.75, .95, .75), 0) for x, y, r in ((420, 720, 30), (560, 790, 42), (610, 680, 22), (470, 830, 20))]; c.r(405, 95, 190, 50, WHT); c.save('flask')
    c = P(); c.p([(170, 90), (720, 90), (840, 210), (840, 920), (170, 920)], WHT, 12); c.p([(720, 90), (720, 210), (840, 210)], GRY); c.t(480, 230, 'PLANNING', 72); [c.l([(240, y), (240 + w, y)], 15, GRY) for y, w in ((310, 520), (370, 470), (430, 520), (490, 300))]; c.c.save(); c.c.translate(600, 720); c.c.rotate(-.25); c.r(-170, -70, 340, 140, WHT, 0); c.c.rectangle(-170, -70, 340, 140); c.c.set_source_rgb(*RED); c.c.set_line_width(14); c.c.stroke(); c.t(0, 28, 'APPROVED', 58, RED); c.c.restore(); c.save('permit')
    c = P(); c.r(250, 60, 90, 880, BRO); c.r(340, 60, 330, 880, (.93, .87, .74)); c.r(670, 60, 90, 880, BRO)
    for i, (y, n) in enumerate(((760, '8'), (640, '9'), (540, '10'), (430, '11'), (210, '12'))): c.l([(340, y), (500, y)], 14, RED if i == 4 else INK); c.t(580, y + 26, n, 74, RED if i == 4 else INK)
    c.save('marks')
    for n, h, col in (('kid_small', 560, TEAL), ('kid_tall', 860, RED)): c = P(); person(c, 500, 960, h, col); c.save(n)
    c = P(); c.r(180, 520, 640, 330, (.98, .8, .82)); c.c.move_to(180, 520); [c.c.curve_to(180 + i * 107 + 10, 640, 180 + i * 107 + 97, 640, 180 + i * 107 + 107, 520) for i in range(6)]; c.c.close_path(); c.f(WHT); c.o(500, 860, 400, 40, GRY)
    for i in range(7): x = 250 + i * 83; c.r(x - 12, 400, 24, 125, [RED, SKY, YEL][i % 3], 6); c.o(x, 365, 15, 28, YEL, 5)
    c.save('cake')
    c = P(); c.c.save(); c.c.translate(500, 480); c.c.rotate(.6); c.p([(-55, -60), (55, -60), (36, 420), (-36, 420)], INK); c.o(0, -170, 130, 150, GRY); [c.l([(-120, y), (120, y)], 6) for y in (-230, -170, -110)]; [c.l([(x, -300), (x, -45)], 6) for x in (-60, 0, 60)]; c.r(-75, -70, 150, 44, YEL); c.c.restore(); c.save('mic')
    c = P(); c.l([(380, 200), (270, 60)], 14); c.l([(600, 200), (720, 60)], 14); c.r(90, 200, 820, 620, BRO); c.r(150, 260, 560, 500, (.55, .75, .86)); [c.o(810, y, 38, 38, CREAM) for y in (330, 440)]; [c.l([(765, y), (855, y)], 9) for y in (560, 600, 640, 680)]; [c.r(x, 820, 60, 90, INK) for x in (200, 740)]; c.save('tv')
    c = P(); c.p([(240, 380), (760, 380), (740, 460), (260, 460)], NAVY); c.r(230, 130, 540, 150, NAVY); [c.l(q, 30, BRO) for q in ([(250, 110), (250, 640)], [(750, 110), (750, 640)], [(230, 480), (780, 920)], [(770, 480), (220, 920)], [(210, 400), (330, 400)], [(670, 400), (790, 400)])]; c.t(500, 232, 'DIRECTOR', 74, CREAM); c.save('chair')
    c = P(); [(c.r(200 + (i % 2) * 26, 790 - i * 112, 560, 100, INK), c.r(290 + (i % 2) * 26, 806 - i * 112, 380, 66, [CREAM, YEL, SKY][i % 3], 5)) for i in range(7)]; c.save('tapes')
    c = P(); c.c.save(); c.c.translate(500, 500); c.c.rotate(-.5); c.r(-40, -120, 80, 560, SKY); c.r(-230, -260, 460, 130, GRY); c.r(-230, -260, 460, 34, WHT); c.c.restore(); c.save('razor')
    c = P(); c.p([(80, 900)] + [q for i in range(6) for q in ((80 + i * 140, 900 - (i + 1) * 120), (80 + (i + 1) * 140, 900 - (i + 1) * 120))] + [(920, 900)], CREAM, 12); c.save('stairs')
    c = P(); c.c.save(); c.c.translate(480, 420); c.c.rotate(-.6); c.r(-240, -110, 480, 220, BRO); [c.r(x, -140, 60, 280, YEL) for x in (-240, 180)]; c.r(-30, 110, 60, 480, BRO); c.c.restore(); c.r(120, 830, 420, 90, BRO); c.save('gavel')
if __name__ == '__main__': make()
