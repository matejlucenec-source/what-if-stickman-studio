#!/usr/bin/env python3
"""Paper props for the Get New Infos daily Shorts (ship, luggage), own work in code: python3 props_gnid.py -> photos/<name>.jpg + <name>_cut.png"""
import math, random
from props import P, INK, CREAM, RED, YEL, TEAL, NAVY, BRO, GRY, WHT, SKY
def make():
    c = P(); c.o(500, 500, 400, 400, (.98, .9, .62), 12); r = random.Random(3)
    for _ in range(9): c.o(r.uniform(260, 740), r.uniform(260, 740), r.uniform(30, 80), r.uniform(30, 70), (.9, .8, .5), 0)
    c.save('moon')
    c = P(); c.p([(250, 120), (750, 120), (750, 880), (250, 880)], CREAM, 12); c.o(500, 210, 40, 40, WHT, 9); c.l([(500, 170), (500, 20)], 10)       # tag with barcode
    r = random.Random(5); x = 300
    while x < 700: w = r.choice((8, 14, 22)); c.r(x, 330, w, 360, INK, 0); x += w + r.choice((8, 12, 18))
    c.t(500, 790, 'LHR', 110, RED); c.save('tag')
    c = P(); c.p([(420, 60), (560, 60), (560, 300), (820, 360), (840, 900), (420, 900)], RED, 12); c.r(470, 0, 40, 80, GRY, 8)          # rudder blade on its stock
    for y in (420, 560, 700): c.l([(440, y), (820, y + 20)], 8, (.6, .15, .12))
    c.save('rudder')
def make2():
    c = P(); c.r(170, 300, 660, 560, (.85, .22, .18), 14); c.r(170, 300, 660, 560, (.85, .22, .18), 0)                                   # hard-shell suitcase
    for x in (300, 500, 700): c.l([(x, 320), (x, 840)], 10, (.6, .12, .1))
    c.r(400, 200, 200, 110, CREAM, 0); c.r(380, 190, 40, 120, INK, 0); c.r(580, 190, 40, 120, INK, 0); c.r(380, 180, 240, 34, INK, 0)
    c.o(260, 900, 40, 40, INK, 0); c.o(740, 900, 40, 40, INK, 0); c.r(620, 380, 150, 230, CREAM, 8); c.r(645, 430, 100, 12, INK, 0); c.r(645, 470, 100, 12, INK, 0); c.save('suitcase')
    c = P(); c.p([(60, 520), (120, 440), (860, 440), (950, 480), (960, 520), (900, 560), (120, 560)], WHT, 12)                            # airliner, side view
    c.p([(60, 520), (90, 300), (190, 300), (230, 450)], WHT, 12); c.p([(430, 520), (620, 520), (500, 760), (420, 760)], GRY, 10); c.r(470, 600, 90, 50, GRY, 8)
    for x in range(260, 820, 55): c.o(x, 485, 14, 16, SKY, 5)
    c.p([(870, 470), (930, 470), (945, 500), (880, 500)], NAVY, 6); c.l([(120, 540), (900, 540)], 14, RED); c.save('plane')
if __name__ == '__main__': make(); make2()
