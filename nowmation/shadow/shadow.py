#!/usr/bin/env python3
"""Shadow theatre engine: the look of PRÍBEHOBOX only (owner 2026-12-24: every channel its own engine).
    python3 shadow.py item.json out [--fmt 9x16|16x9] [--preview] [--stills 1.0,...]
Paper scenery in layers with a lantern behind it, jointed black puppets with a warm rim, ONE red thing that matters.
Item: {"slug","mood","post":{"sk":{..}},"scenes":[{"say","set":"town|townnight|tavern|church|night|room|gate|citygate|gateshut|road|lazaret","cam":[x,y,zoom0,zoom1],
  "puppets":[{"kind":"kat|richtar|zena|chlapec|muz|turek|napoleon|pan", "yfrom"+"spin" (thrown: falls from yfrom to y), "sit", "crown", "open"|"cut" (turek),"x","s","face":-1|1,"from":x0,"at","arm":[a0,a1],"arm_at","lean","walk":true,"hold":"sword|purse|lantern|bread"}],
  "red":{"x","y","kind":"purse|heart|candle|door"}, "sfx":[["knock","@word"]]}]}      x in frame widths, s = puppet height in frame heights"""
import argparse, json, math, os, random, sys
import cairocffi as cairo, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT, os.path.join(ROOT, 'collage')]
from collage import at_time, blend, paper, phrases, produce, texts
PI = math.pi
DARK = (20, 7, 9)
MOOD = {'dusk': ((255, 190, 84), (150, 50, 16)), 'night': ((150, 190, 235), (18, 30, 66)), 'fire': ((255, 176, 70), (96, 24, 12)), 'holy': ((255, 224, 160), (72, 40, 84))}


def surf(W, H): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); return s, c
def arr(s): s.flush(); return np.frombuffer(bytes(s.get_data()), np.uint8).reshape(s.get_height(), s.get_width(), 4)[:, :, [2, 1, 0, 3]].copy()
def poly(c, pts, close=True): c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; close and c.close_path()
def fill(c, pts): poly(c, pts); c.fill()


# ------------------------------------------------------------------ puppets: unit = 1/100 of the body height, feet at (0, 0), looking LEFT
def head(c, x, y, r, nose=.3, chin=.1):
    c.move_to(x + r * .2, y - r); c.curve_to(x - r * .7, y - r * 1.05, x - r * .95, y - r * .5, x - r * .9, y - r * .12); c.line_to(x - r * (1 + nose), y + r * .24); c.line_to(x - r * .92, y + r * .36)
    c.line_to(x - r, y + r * .5); c.line_to(x - r * .9, y + r * .58); c.curve_to(x - r * (.95 + chin), y + r * .95, x - r * .5, y + r * 1.1, x - r * .1, y + r * .95); c.line_to(x - r * .1, y + r * 1.7); c.line_to(x + r * .85, y + r * 1.7)
    c.curve_to(x + r * .7, y + r * .9, x + r * 1.15, y + r * .3, x + r * 1.05, y - r * .2); c.curve_to(x + r * .95, y - r * .8, x + r * .6, y - r, x + r * .2, y - r); c.close_path(); c.fill()


def limb(c, x, y, a, b, l1, l2, w1, w2, hand=True):
    """two-joint arm: a, b = angles (0 = hanging down, + = forward / left); returns the hand position"""
    ex, ey = x - math.sin(a) * l1, y + math.cos(a) * l1; hx, hy = ex - math.sin(a + b) * l2, ey + math.cos(a + b) * l2; c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_width(w1); c.move_to(x, y); c.line_to(ex, ey); c.stroke(); c.set_line_width(w2); c.move_to(ex, ey); c.line_to(hx, hy); c.stroke()
    if hand:
        for d in (-.35, 0, .35): c.set_line_width(1.5); c.move_to(hx, hy); c.line_to(hx - math.sin(a + b + d) * 4.6, hy + math.cos(a + b + d) * 4.6); c.stroke()
    return hx, hy


def legs(c, walk, t, y=-42, w=6.5):
    st = math.sin(t * 7) * .38 if walk else .1; c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(w)
    for s in (st, -st):
        kx, ky = -math.sin(s) * 20, y + math.cos(s) * 20; k = s - (.45 * max(0, -math.sin(t * 7)) if walk else 0); fx, fy = kx - math.sin(k) * 20, ky + math.cos(k) * 19; c.move_to(0, y); c.line_to(kx, ky); c.line_to(fx, fy); c.stroke(); c.move_to(fx + 1, fy + 1); c.line_to(fx - 6, fy + 1.5); c.stroke()


def puppet(c, p, t, a, b):
    k = p['kind']; hold = p.get('hold'); sw = math.sin(t * 1.7) * 1.2
    if k == 'kat':
        c.move_to(-9, -80); c.curve_to(-16, -60, -19, -30, -24 + sw, 0); c.line_to(25 + sw, 0); c.curve_to(20, -30, 18, -60, 11, -82); c.close_path(); c.fill()          # cloak
        for i in range(5): fill(c, [(-22 + i * 10 + sw, -1), (-17 + i * 10 + sw, 3.5), (-12 + i * 10 + sw, -1)])
        head(c, 0, -90, 7, .28, .15); c.move_to(-7.4, -92); c.curve_to(-7, -101, 0, -104, 7, -104); c.curve_to(16, -106, 24, -102, 30, -93); c.curve_to(22, -97, 16, -95, 13, -90); c.curve_to(12, -84, 14, -80, 20, -73); c.line_to(16, -66); c.line_to(11, -70); c.line_to(6, -64.5); c.line_to(1, -69.5); c.line_to(-4, -64.5); c.line_to(-9, -69); c.line_to(-14, -66); c.line_to(-13, -75); c.curve_to(-8, -79, -4, -80, -1.5, -81); c.curve_to(3, -85, 1, -91, -7.4, -92); c.close_path(); c.fill()   # hood
        h = limb(c, -4, -76, a, b, 17, 17, 8, 6)
        if hold == 'sword':
            c.save(); c.translate(*h); c.rotate(p.get('sword', 0)); fill(c, [(-1.7, 0), (1.7, 0), (1.7, 58), (0, 63), (-1.7, 58)]); fill(c, [(-10, -1), (10, -1), (10, 1.6), (-10, 1.6)]); fill(c, [(-1.3, -13), (1.3, -13), (1.3, 0), (-1.3, 0)]); c.arc(0, -14, 2.6, 0, 2 * PI); c.fill(); c.restore()
    elif k == 'richtar':
        legs(c, p.get('walk'), t, -34, 7); c.move_to(-7, -81); c.curve_to(-24, -70, -27, -46, -19, -28); c.line_to(15, -26); c.curve_to(19, -50, 17, -70, 9, -82); c.close_path(); c.fill()       # belly and coat
        for i in range(7): c.arc(-9 + i * 3.1, -80 + abs(i - 3) * .4, 2.6, 0, 2 * PI); c.fill()                                                                            # ruff
        head(c, 0, -90, 7, .42, .05); fill(c, [(-15, -96), (15, -96), (13, -93.5), (-13, -93.5)]); fill(c, [(-7, -96), (8, -96), (6, -108), (-5, -107)])                        # hat
        c.set_line_width(2.2); c.move_to(5, -100); c.curve_to(16, -112, 22, -108, 27, -100); c.stroke(); h = limb(c, -6, -74, a, b, 16, 15, 8, 6)
    elif k == 'cisar':
        c.move_to(-7, -80); c.curve_to(-20, -60, -26, -30, -30 + sw, 0); c.line_to(30 + sw, 0); c.curve_to(24, -30, 18, -60, 9, -82); c.close_path(); c.fill(); head(c, 0, -90, 7, .32, .1); c.move_to(-6, -86); c.curve_to(-10, -78, -8, -70, -4, -67); c.curve_to(0, -72, 1, -78, 0, -84); c.close_path(); c.fill()
        fill(c, [(-8, -95), (-10, -107), (-5, -102), (-2, -110), (2, -102), (6, -110), (8, -101), (12, -106), (9, -94)]); h = limb(c, -5, -75, a, b, 16, 16, 9, 6)
    elif k == 'zena':
        c.move_to(-6, -78); c.curve_to(-9, -66, -7, -56, -6, -52); c.curve_to(-16, -34, -20, -14, -23 + sw, 0); c.line_to(23 + sw, 0); c.curve_to(18, -20, 12, -40, 7, -53); c.curve_to(9, -66, 9, -72, 7, -78); c.close_path(); c.fill()
        head(c, 0, -87, 6.4, .25, 0); c.move_to(-6.5, -91); c.curve_to(-3, -99, 8, -97, 9, -88); c.line_to(15, -76); c.line_to(3, -80); c.close_path(); c.fill(); h = limb(c, -3, -73, a, b, 14, 14, 5.5, 4.4)
    elif k in ('banik', 'martin', 'permonik'):
        legs(c, p.get('walk'), t, -40, 7); c.move_to(-8, -80); c.curve_to(-13, -64, -12, -48, -12, -33); c.line_to(12, -33); c.curve_to(12, -52, 12, -68, 9, -81); c.close_path(); c.fill(); fill(c, [(6, -48), (15 + sw * .3, -46), (17 + sw * .4, -20), (7, -24)])      # coat + leather apron worn at the back
        head(c, 0, -89, 7, .32, .12)
        tip = -122 if k == 'permonik' else -105; c.move_to(-8.5, -93); c.curve_to(-7, -100, -1, -103, 4 if k != 'permonik' else 7, tip); c.curve_to(10, -101, 12, -96, 10.5, -90); c.curve_to(10, -84, 12, -80, 13, -75); c.curve_to(6, -73, -4, -73, -9, -76); c.curve_to(-6, -80, 0, -80, 1.5, -84); c.curve_to(3, -88, 0, -92, -8.5, -93); c.close_path(); c.fill()     # miner's hood (perkytľa) tight around the neck
        if k != 'banik': n_ = -50 if k == 'permonik' else -62; c.move_to(-7.5, -86); c.curve_to(-15, -78, -14, -68, -9, n_); c.curve_to(-1, -68, 3, -76, 2, -85); c.close_path(); c.fill()   # beard
        h = limb(c, -4, -75, a, b, 16, 16, 7, 5.4)
    elif k == 'straz':                                                                  # town-gate guard: long coat, morion helmet with a crest (mor, 2027-01-04)
        legs(c, p.get('walk'), t, -40, 6.5); c.move_to(-8, -80); c.curve_to(-13, -64, -13, -48, -15, -30); c.line_to(14, -30); c.curve_to(12, -50, 12, -66, 9, -81); c.close_path(); c.fill(); fill(c, [(-14, -52), (13, -52), (13, -49), (-14, -49)])
        head(c, 0, -89, 7, .3, .08); c.move_to(-16, -92); c.curve_to(-10, -95, -9, -96, -8, -98); c.curve_to(-7, -106, 8, -107, 9, -98); c.curve_to(11, -96, 13, -95, 17, -93); c.curve_to(10, -91, -9, -90, -16, -92); c.close_path(); c.fill()
        c.move_to(-6, -102); c.curve_to(-4, -111, 6, -111, 8, -101); c.close_path(); c.fill(); h = limb(c, -4, -75, a, b, 16, 16, 7, 5.4)
    elif k in ('zbojnik', 'uhorcik'):                                                    # highland outlaw: wide-brim hat, long hair, wide belt (janosik, 2027-01-04)
        legs(c, p.get('walk'), t, -40, 6.5); c.move_to(-8, -80); c.curve_to(-14, -66, -13, -52, -11, -38); c.line_to(11, -38); c.curve_to(12, -52, 13, -66, 9, -81); c.close_path(); c.fill()
        fill(c, [(-12.5, -58), (12.5, -58), (12, -45), (-12, -45)]); fill(c, [(-11, -45), (11, -45), (12, -37), (-12, -37)])
        head(c, 0, -89, 7, .3, .1); fill(c, [(-8, -94), (-11, -80), (-8, -76), (-4, -84), (-3, -93)])                    # hair down to the shoulders
        c.save(); c.translate(0, -95); c.scale(1, .26); c.arc(0, 0, 17, 0, 2 * PI); c.restore(); c.fill(); fill(c, [(-8, -95), (-7, -104), (7, -104), (8, -95)])   # wide brim + low crown
        if k == 'uhorcik': c.move_to(-7.5, -86); c.curve_to(-14, -80, -13, -72, -8, -66); c.curve_to(-1, -72, 3, -78, 2, -85); c.close_path(); c.fill()
        h = limb(c, -4, -75, a, b, 16, 16, 7.5, 5.4)
    elif k == 'turek':                                                                   # Kempelen's chess Turk on its cabinet (turek, 2027-01-04); feet of the cabinet at 0
        fill(c, [(-46, -44), (46, -44), (46, -8), (-46, -8)]); [fill(c, [(x - 3, -9), (x + 3, -9), (x + 2, 0), (x - 2, 0)]) for x in (-42, 42)]
        fill(c, [(-40, -47), (34, -47), (34, -44), (-40, -44)]); [fill(c, [(x - 1.6, -47), (x + 1.6, -47), (x + 1, -51), (x - 1, -51)]) or (c.arc(x, -52, 1.6, 0, 2 * PI), c.fill()) for x in (-32, -22, -6, 8, 20)]   # board + pieces
        if p.get('open') or p.get('cut'):
            c.set_operator(cairo.OPERATOR_CLEAR); [c.rectangle(*r) or c.fill() for r in ([(-41, -40, 82, 28)] if p.get('cut') else [(-41, -40, 24, 28), (-15, -40, 24, 28)])]; c.set_operator(cairo.OPERATOR_OVER)
            for gx, gy, gr in ((-33, -30, 6), (-24, -20, 4.5), (-8, -29, 5.5)):              # the clockwork you are shown
                c.arc(gx, gy, gr, 0, 2 * PI); c.fill(); [fill(c, [(gx + math.cos(q) * gr, gy + math.sin(q) * gr), (gx + math.cos(q + .2) * (gr + 2.4), gy + math.sin(q + .2) * (gr + 2.4)), (gx + math.cos(q + .4) * gr, gy + math.sin(q + .4) * gr)]) for q in np.arange(0, 2 * PI, .8)]
            if p.get('cut'): fill(c, [(-14, -40), (-12, -40), (-12, -12), (-14, -12)])          # the false back of the clockwork: only a third deep
            else: fill(c, [(-41, -40), (-52, -43), (-52, -9), (-41, -12)]); fill(c, [(9, -40), (20, -43), (20, -9), (9, -12)])
        c.move_to(4, -46); c.curve_to(-6, -60, -4, -76, 4, -82); c.curve_to(14, -82, 22, -70, 24, -46); c.close_path(); c.fill()                 # robe of the seated figure
        head(c, 8, -90, 7, .3, .1); c.move_to(-1, -86); c.curve_to(-6, -78, -3, -72, 2, -70); c.curve_to(6, -76, 7, -82, 6, -86); c.close_path(); c.fill()   # beard
        c.save(); c.translate(9, -99); c.scale(1.2, .9); c.arc(0, 0, 11, 0, 2 * PI); c.restore(); c.fill(); c.arc(9, -110, 3, 0, 2 * PI); c.fill()                    # turban + plume
        c.set_line_width(2.2); c.move_to(20, -62); c.line_to(44, -86); c.stroke(); c.arc(45, -87, 2.6, 0, 2 * PI); c.fill()                     # the long pipe
        h = limb(c, 2, -76, a, b, 16, 16, 7, 5.4)
    elif k == 'pan':                                                                    # 1618 nobleman: wide hat with a plume, short cape, rapier at the hip (okno, 2027-01-04)
        legs(c, p.get('walk'), t, -40, 6.5); c.move_to(-8, -80); c.curve_to(-12, -66, -12, -52, -12, -40); c.line_to(12, -40); c.curve_to(12, -54, 12, -68, 9, -81); c.close_path(); c.fill()
        c.move_to(6, -80); c.curve_to(16 + sw, -66, 20 + sw, -52, 22 + sw * 1.4, -44); c.line_to(8, -46); c.close_path(); c.fill()                    # cape
        c.set_line_width(2.2); c.move_to(-4, -46); c.line_to(-26, -14); c.stroke()                                                                   # rapier
        head(c, 0, -89, 7, .3, .1); c.move_to(-7.5, -86); c.curve_to(-12, -80, -9, -74, -5, -73); c.curve_to(-1, -78, 2, -82, 1, -86); c.close_path(); c.fill()   # pointed beard
        c.save(); c.translate(1, -96); c.scale(1, .3); c.arc(0, 0, 16, 0, 2 * PI); c.restore(); c.fill(); fill(c, [(-8, -96), (-6, -106), (7, -106), (9, -96)])
        c.move_to(6, -104); c.curve_to(16, -116, 24, -110, 28, -100); c.curve_to(22, -106, 16, -106, 9, -101); c.close_path(); c.fill(); h = limb(c, -4, -75, a, b, 16, 16, 7, 5.4)
    elif k == 'otzi' and not p.get('sit'):                                                                 # the man from the ice: fur cap, grass cape, quiver on the back (ladovec, 2027-01-04)
        legs(c, p.get('walk'), t, -40, 6.5); c.move_to(-8, -80); c.curve_to(-12, -66, -12, -52, -12, -38); c.line_to(12, -38); c.curve_to(12, -54, 12, -68, 9, -81); c.close_path(); c.fill()
        fill(c, [(-10, -82), (12, -82), (16 + sw * .4, -44)] + [(16 - i * 4 + sw * .4 * (i % 2), -40 + (i % 2) * 5) for i in range(8)] + [(-14, -44)])     # grass cape with a ragged hem
        c.save(); c.translate(13, -70); c.rotate(.35); c.rectangle(-3, -14, 6, 34); c.fill(); [(c.move_to(x, -14), c.line_to(x + 1, -24)) for x in (-2, 0, 2)]; c.set_line_width(1.2); c.stroke(); c.restore()   # quiver
        head(c, 0, -89, 7, .3, .12); c.move_to(-7.5, -86); c.curve_to(-12, -80, -9, -72, -4, -70); c.curve_to(0, -76, 2, -82, 1, -86); c.close_path(); c.fill()   # beard
        c.arc(0.5, -95, 8.6, PI * 1.02, PI * 1.98); c.fill(); fill(c, [(-8.6, -95), (9.6, -95), (9, -92), (-8, -92)]); h = limb(c, -4, -75, a, b, 16, 16, 7, 5.4)
    elif k == 'napoleon':
        legs(c, p.get('walk'), t, -40, 6.5); c.move_to(-7, -80); c.curve_to(-11, -64, -11, -50, -12, -38); c.line_to(12, -38); c.curve_to(14, -50, 17, -58, 19, -42); c.line_to(13, -66); c.curve_to(12, -72, 11, -78, 8, -81); c.close_path(); c.fill()
        head(c, 0, -89, 7, .26, .08); fill(c, [(-16, -93), (-14, -101), (-8, -108), (0, -111), (8, -108), (14, -101), (16, -93), (0, -96)]); h = limb(c, -4, -75, a, b, 16, 16, 7, 5.4)
    elif p.get('sit'):                                                                   # seated on a low stool (the hidden player in the box)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(6.5); c.move_to(0, -42); c.line_to(-20, -40); c.line_to(-22, -2); c.stroke(); c.move_to(-21, -1); c.line_to(-28, -1); c.stroke()
        if k == 'otzi': fill(c, [(-10, -38), (-6, -44), (8, -45), (16, -36), (20, 0), (-12, 0)])          # a rock on the mountain pass
        else: fill(c, [(-6, -42), (10, -42), (10, -38), (-6, -38)]); [fill(c, [(x - 1.4, -38), (x + 1.4, -38), (x + 1.4, 0), (x - 1.4, 0)]) for x in (-4, 8)]
        c.move_to(-7, -80); c.curve_to(-11, -64, -10, -50, -8, -40); c.line_to(10, -40); c.curve_to(10, -52, 11, -66, 8, -81); c.close_path(); c.fill(); head(c, 0, -89, 7, .25, 0); c.arc(1, -93, 8, PI * .98, PI * 2.02); c.fill()
        h = limb(c, -3, -74, a, b, 15, 15, 6, 4.8)
    else:
        legs(c, p.get('walk'), t, -42, 6); c.move_to(-7, -80); c.curve_to(-11, -64, -10, -50, -11, -36); c.line_to(11, -36); c.curve_to(10, -52, 11, -66, 8, -81); c.close_path(); c.fill()
        head(c, 0, -89, 8.6 if k == 'chlapec' else 7, .25, 0)
        if k == 'chlapec': [fill(c, [(-6 + i * 3, -95), (-5 + i * 3.4, -101 - i % 2 * 2), (-2 + i * 3, -95)]) for i in range(5)]
        else: c.arc(1, -93, 8, PI * .98, PI * 2.02); c.fill(); fill(c, [(-11, -93), (2, -95), (2, -92)])
        h = limb(c, -3, -74, a, b, 15, 15, 6, 4.8)
    if hold == 'purse': c.arc(h[0], h[1] + 7, 5.2, 0, 2 * PI); c.fill(); fill(c, [(h[0] - 3, h[1] + 3), (h[0] + 3, h[1] + 3), (h[0] + 4, h[1] - 1), (h[0] - 4, h[1] - 1)])
    if hold == 'pick': c.save(); c.translate(*h); c.rotate(p.get('sword', .5)); c.set_line_width(2.6); c.move_to(0, 12); c.line_to(0, -34); c.stroke(); c.set_line_width(3.4); c.move_to(-17, -27); c.curve_to(-8, -36, 8, -36, 17, -27); c.stroke(); c.restore()
    if hold == 'kahan': c.set_line_width(1); c.move_to(*h); c.line_to(h[0], h[1] + 6); c.stroke(); fill(c, [(h[0] - 6, h[1] + 6), (h[0] + 6, h[1] + 6), (h[0] + 4, h[1] + 11), (h[0] - 4, h[1] + 11)])
    if hold == 'halberd': c.save(); c.translate(*h); c.rotate(p.get('sword', 0)); c.set_line_width(2.6); c.move_to(0, 40); c.line_to(0, -62); c.stroke(); fill(c, [(0, -70), (1.5, -62), (-1.5, -62)]); fill(c, [(0, -60), (-14, -62), (-16, -52), (-12, -44), (0, -47)]); fill(c, [(0, -58), (9, -54), (0, -51)]); c.restore()
    if hold == 'valaska': c.save(); c.translate(*h); c.rotate(p.get('sword', .2)); c.set_line_width(2.4); c.move_to(0, 30); c.line_to(0, -48); c.stroke(); fill(c, [(0, -50), (-11, -52), (-13, -44), (-9, -40), (0, -43)]); fill(c, [(0, -51), (5, -50), (0, -45)]); c.restore()
    if p.get('crown'): fill(c, [(-6, -95), (-7, -103), (-3.5, -99), (0, -105), (3.5, -99), (7, -103), (6, -95)])
    if hold == 'candle': c.rectangle(h[0] - 2, h[1] - 10, 4, 10); c.fill(); c.move_to(h[0], h[1] - 18); c.curve_to(h[0] + 3, h[1] - 13, h[0] + 2, h[1] - 10, h[0], h[1] - 10); c.curve_to(h[0] - 2, h[1] - 10, h[0] - 3, h[1] - 13, h[0], h[1] - 18); c.fill()
    if hold == 'quill': c.save(); c.translate(*h); c.rotate(-.5); c.set_line_width(1.2); c.move_to(0, 4); c.line_to(0, -20); c.stroke(); c.move_to(0, -20); c.curve_to(5, -14, 5, -4, 0, 2); c.curve_to(-1, -8, -1, -14, 0, -20); c.fill(); c.restore()
    if hold == 'bow': c.save(); c.translate(*h); c.set_line_width(2.4); c.arc(26, 0, 30, PI * .6, PI * 1.4); c.stroke(); c.set_line_width(.8); c.move_to(26 + 30 * math.cos(PI * .6), 30 * math.sin(PI * .6)); c.line_to(26 + 30 * math.cos(PI * 1.4), 30 * math.sin(PI * 1.4)); c.stroke(); c.restore()
    if hold == 'cane': c.set_line_width(2.4); c.move_to(*h); c.line_to(h[0] - 1, 0); c.stroke()
    return h


# ------------------------------------------------------------------ paper sets: list of (colour 0..1 between glow and dark, draw function)
def house(c, x, y, w, h, win, r):
    fill(c, [(x, y), (x, y - h), (x - w * .08, y - h), (x + w / 2, y - h - w * .62), (x + w * 1.08, y - h), (x + w, y - h), (x + w, y)]); fill(c, [(x + w * .7, y - h - w * .1), (x + w * .7, y - h - w * .55), (x + w * .82, y - h - w * .55), (x + w * .82, y - h - w * .05)])
    if win:
        c.set_operator(cairo.OPERATOR_CLEAR)
        for i in range(2):
            for j in range(max(1, int(h / (w * .55)))):
                if r.random() < .62: c.rectangle(x + w * (.2 + .4 * i), y - h + w * (.18 + .52 * j), w * .17, w * .26); c.fill()
        c.set_operator(cairo.OPERATOR_OVER)


def L_town(y, seed, wmin, wmax, hmin, hmax, win, tower=None):
    def f(c, W, H):
        r = random.Random(seed); x = -.1 * W; c.rectangle(-W, y * H, 3 * W, H); c.fill()
        while x < W * 1.1: w = r.uniform(wmin, wmax) * H; house(c, x, y * H + 2, w, r.uniform(hmin, hmax) * H, win, r); x += w * r.uniform(.94, 1.12)
        if tower: X, w, h = tower[0] * W, tower[1] * H, tower[2] * H; fill(c, [(X, y * H), (X, y * H - h), (X - w * .1, y * H - h), (X + w / 2, y * H - h - w * 2.1), (X + w * 1.1, y * H - h), (X + w, y * H - h), (X + w, y * H)]); c.set_line_width(w * .06); c.move_to(X + w / 2, y * H - h - w * 2.6); c.rel_line_to(0, w * .6); c.move_to(X + w * .35, y * H - h - w * 2.4); c.rel_line_to(w * .3, 0); c.stroke()
    return f
def L_ground(y):
    def f(c, W, H): c.move_to(-W, H * 1.2); c.line_to(-W, y * H); [c.line_to(x, y * H + math.sin(x * .011) * H * .006 + math.sin(x * .031) * H * .002) for x in range(-W // 8, W + W // 8, 10)]; c.line_to(2 * W, H * 1.2); c.close_path(); c.fill()
    return f
def L_arches(n_, y, col=False):
    def f(c, W, H):
        n = n_ if H > W else n_ * 2 + 1
        c.rectangle(-W, -H, 3 * W, H * (1 + y)); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR); w = W / n
        for i in range(n): X = i * w; c.move_to(X + w * .16, y * H); c.line_to(X + w * .16, H * .34); c.curve_to(X + w * .16, H * .22, X + w * .42, H * .17, X + w / 2, H * .13); c.curve_to(X + w * .58, H * .17, X + w * .84, H * .22, X + w * .84, H * .34); c.line_to(X + w * .84, y * H); c.close_path(); c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
        for i in range(n):
            c.set_line_width(w * .035); X = i * w + w / 2; c.move_to(X, H * .1); c.line_to(X, y * H); [(c.move_to(X - w * .4, H * q), c.line_to(X + w * .4, H * q)) for q in (.3, .42, .54)]; c.stroke()
    return f
def L_beams(c, W, H):
    c.rectangle(-W, -H, 3 * W, H * 1.09); c.fill(); [fill(c, [(x * W, H * .08), ((x + .05) * W, H * .08), ((x + .05) * W, H * .76), (x * W, H * .76)]) for x in (-.02, .97)]
    c.set_line_width(H * .012); [(c.move_to(W * x, H * .2), c.line_to(W * x2, H * .08), c.stroke()) for x, x2 in ((.03, .16), (.97, .84))]
    c.set_line_width(3); c.move_to(W * .5, H * .08); c.line_to(W * .5, H * .17); c.stroke(); fill(c, [(W * .5 - H * .025, H * .19), (W * .5, H * .165), (W * .5 + H * .025, H * .19)]); fill(c, [(W * .5 - H * .022, H * .232), (W * .5 + H * .022, H * .232), (W * .5 + H * .022, H * .238), (W * .5 - H * .022, H * .238)])
def L_table(x0, x1, y):
    def f(c, W, H): fill(c, [(x0 * W, y * H), (x1 * W, y * H), (x1 * W, y * H + H * .014), (x0 * W, y * H + H * .014)]); [fill(c, [(q * W, y * H), (q * W + H * .012, y * H), (q * W + H * .012, H * .82), (q * W, H * .82)]) for q in (x0 + .03, x1 - .06)]
    return f
def L_mugs(xs, y):
    def f(c, W, H):
        for x in xs: X = x * W; c.rectangle(X, y * H - H * .026, H * .017, H * .026); c.fill(); c.set_line_width(3); c.arc(X + H * .018, y * H - H * .014, H * .007, -PI / 2, PI / 2); c.stroke()
    return f
def L_pews(y, xs, s):
    def f(c, W, H):
        for x in xs: c.save(); c.translate(x * W, y * H + s * H * .62); c.scale(s * H / 100, s * H / 100); puppet(c, {'kind': random.Random(x).choice(['zena', 'muz', 'zena'])}, 0, .5, 1.2); c.restore()
        fill(c, [(min(xs) * W - H * .06, y * H + H * .01), (W * 1.1, y * H + H * .01), (W * 1.1, H * 1.2), (min(xs) * W - H * .06, H * 1.2)])
    return f
def L_door(open_):
    def f(c, W, H):
        c.rectangle(-W, -H, 3 * W, 3 * H); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR); c.move_to(W * .5, H * .795); c.line_to(W * .5, H * .36); c.curve_to(W * .5, H * .27, W * .92, H * .27, W * .92, H * .36); c.line_to(W * .92, H * .795); c.close_path(); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
        if open_: fill(c, [(W * .92, H * .3), (W * 1.02, H * .27), (W * 1.02, H * .84), (W * .92, H * .795)])
    return f
def L_window(c, W, H):
    c.rectangle(-W, -H, 3 * W, H * 1.8); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR); c.rectangle(W * .13, H * .2, W * .3, H * .2); c.fill(); c.set_operator(cairo.OPERATOR_OVER); c.set_line_width(H * .008); c.move_to(W * .28, H * .2); c.rel_line_to(0, H * .2); c.move_to(W * .13, H * .3); c.rel_line_to(W * .3, 0); c.stroke()
def L_stage(c, W, H):                                    # wooden platform on the square, seen from the crowd
    fill(c, [(W * .22, H * .655), (W * .8, H * .655), (W * .8, H * .675), (W * .22, H * .675)]); [fill(c, [(W * x, H * .67), (W * x + H * .014, H * .67), (W * x + H * .014, H * .9), (W * x, H * .9)]) for x in (.25, .5, .75)]
def L_crowd(y, s, n, seed):
    def f(c, W, H):
        r = random.Random(seed)
        for i in range(n if H > W else int(n * 2.4)):
            x = (i + r.uniform(.1, .7)) / (n if H > W else int(n * 2.4)) * W * 1.1 - W * .03; c.save(); c.translate(x, y * H + s * H * r.uniform(.5, .62)); k = s * H / 100; c.scale(k * r.choice((1, -1)), k); puppet(c, {'kind': r.choice(['zena', 'muz', 'richtar', 'muz'])}, 0, .4, .9); c.restore()
        c.rectangle(-W, (y + s * .4) * H, 3 * W, H); c.fill()
    return f
def L_desk(c, W, H):
    fill(c, [(W * .3, H * .655), (W * 1.1, H * .655), (W * 1.1, H * .672), (W * .3, H * .672)]); fill(c, [(W * .36, H * .67), (W * .4, H * .67), (W * .4, H * .82), (W * .36, H * .82)])
    fill(c, [(W * .52, H * .654), (W * .56, H * .635), (W * .66, H * .648), (W * .76, H * .635), (W * .8, H * .654)])
def L_council(c, W, H):
    fill(c, [(W * .42, H * .665), (W * 1.1, H * .665), (W * 1.1, H * .82), (W * .42, H * .82)])
    for i, x in enumerate((.56, .74, .92)): c.save(); c.translate(x * W, H * .85); k = .3 * H / 100; c.scale(k, k); puppet(c, {'kind': 'richtar'}, i, .8, 1.3); c.restore()
def L_throne(c, W, H):
    fill(c, [(W * .66, H * .8), (W * .66, H * .36), (W * .7, H * .32), (W * .78, H * .3), (W * .86, H * .32), (W * .9, H * .36), (W * .9, H * .8)]); [fill(c, [(W * x, H * y), (W * (x + .5), H * y), (W * (x + .5), H * .84), (W * x, H * .84)]) for x, y in ((.52, .77), (.58, .745))]
    c.set_line_width(H * .006); [(c.move_to(W * x, 0), c.curve_to(W * (x + .06), H * .2, W * (x - .03), H * .5, W * (x + .02), H * .8), c.stroke()) for x in (.04, .09, .14)]


def L_rock(top, floor, seed, amp=.03):                       # tunnel: jagged roof and floor
    def f(c, W, H):
        r = random.Random(seed); n = 26 if W > H else 15
        for y0, base, sg in ((-H, top, 1), (2 * H, floor, -1)): c.move_to(-W * .1, y0); [c.line_to((i / n * 1.2 - .1) * W, (base + sg * r.uniform(-amp * .4, amp)) * H) for i in range(n + 1)]; c.line_to(W * 1.1, y0); c.close_path(); c.fill()
    return f
def L_props(xs, top, floor, w, broken=None):                 # pit props: two posts and a cap, the wood that 'speaks'
    def f(c, W, H):
        for i, x in enumerate(xs):
            X, q = x * W, w * H; d = q * 5.2
            for sx in (X, X + d):
                if broken == i and sx > X: c.save(); c.translate(sx, floor * H); c.rotate(.42); fill(c, [(-q / 2, 0), (q / 2, 0), (q * .5, -H * .2), (q * .2, -H * .165), (0, -H * .21), (-q * .3, -H * .17), (-q * .5, -H * .2)]); c.restore(); c.save(); c.translate(sx, top * H); c.rotate(-.35); fill(c, [(-q / 2, 0), (q / 2, 0), (q * .5, H * .16), (q * .1, H * .13), (-q * .2, H * .17), (-q * .5, H * .14)]); c.restore(); continue
                fill(c, [(sx - q * .5, floor * H + 4), (sx - q * .42, top * H), (sx + q * .42, top * H), (sx + q * .5, floor * H + 4)])
            c.save(); c.translate(X + d / 2, top * H); c.rotate(.13 if broken == i else 0); c.rectangle(-d * .72, -q * .55, d * 1.44, q * 1.1); c.fill(); c.restore()
    return f
def L_rubble(y, seed):
    def f(c, W, H):
        r = random.Random(seed)
        for i in range(70):
            x = r.uniform(.42, 1.1); h = (x - .42) * .75; X, Y, R = x * W, (y - r.uniform(0, max(.01, h))) * H, r.uniform(.015, .05) * H; a0 = r.uniform(0, 6); fill(c, [(X + R * r.uniform(.7, 1.1) * math.cos(a0 + j * 1.05), Y + R * r.uniform(.6, 1) * math.sin(a0 + j * 1.05)) for j in range(6)])
    return f
def L_klop(c, W, H):                                         # the knocking tower: shingle roof, open top floor with the hanging board
    X, w = W * .5, H * .15; fill(c, [(X - w, H * .8), (X - w, H * .44), (X + w, H * .44), (X + w, H * .8)]); fill(c, [(X - w * 1.25, H * .45), (X - w * .55, H * .34), (X + w * .55, H * .34), (X + w * 1.25, H * .45)])
    [fill(c, [(X + s * w * .5 - H * .008, H * .35), (X + s * w * .5 + H * .008, H * .35), (X + s * w * .5 + H * .008, H * .2), (X + s * w * .5 - H * .008, H * .2)]) for s in (-1, 1)]; fill(c, [(X - w * .75, H * .205), (X, H * .09), (X + w * .75, H * .205)]); c.set_line_width(H * .006); c.move_to(X, H * .1); c.line_to(X, H * .05); c.stroke()
    c.set_line_width(H * .003); [(c.move_to(X + s * w * .2, H * .2), c.line_to(X + s * w * .2, H * .25), c.stroke()) for s in (-1, 1)]; fill(c, [(X - w * .36, H * .25), (X + w * .36, H * .25), (X + w * .36, H * .275), (X - w * .36, H * .275)])
    c.set_operator(cairo.OPERATOR_CLEAR); [(c.rectangle(X + x * w, H * y, H * .026, H * .045), c.fill()) for x, y in ((-.6, .52), (.4, .52), (-.6, .64), (.4, .64))]; c.set_operator(cairo.OPERATOR_OVER)
def L_mouth(c, W, H):                                        # adit: a hill with the timbered mouth of the mine
    c.move_to(-W, H * 1.2); c.line_to(-W * .1, H * .62); c.curve_to(W * .2, H * .5, W * .45, H * .16, W * .8, H * .14); c.curve_to(W * .95, H * .13, W * 1.1, H * .2, W * 1.4, H * .2); c.line_to(W * 1.4, H * 1.2); c.close_path(); c.fill()
def L_mouth2(c, W, H):
    X = W * .72; c.set_line_width(H * .03); [(c.move_to(X + s * H * .13, H * .8), c.line_to(X + s * H * .11, H * .45), c.stroke()) for s in (-1, 1)]; c.move_to(X - H * .16, H * .44); c.line_to(X + H * .16, H * .44); c.stroke(); fill(c, [(X - H * .11, H * .8), (X - H * .1, H * .45), (X + H * .1, H * .45), (X + H * .11, H * .8)])


def L_shelf(c, W, H):
    r = random.Random(3); fill(c, [(W * .55, H * .33), (W * .97, H * .33), (W * .97, H * .34), (W * .55, H * .34)]); fill(c, [(W * .55, H * .45), (W * .97, H * .45), (W * .97, H * .46), (W * .55, H * .46)])
    for y in (.33, .45):
        x = .57
        while x < .93: w = r.uniform(.03, .055); h = r.uniform(.025, .05); c.rectangle(W * x, H * (y - h), W * w, H * h); c.fill(); c.rectangle(W * (x + w * .3), H * (y - h - .012), W * w * .4, H * .014); c.fill(); x += w + r.uniform(.015, .03)


def L_wall(port, y=.795):                                   # town wall with the gate tower; port = how far the portcullis is down (0 open .. 1 shut)
    def f(c, W, H):
        X = W * .5; tw = H * .3; top = H * .2; wt = H * .42; ah = H * .3; aw = H * .17
        c.rectangle(-W, wt, 3 * W, H); c.fill(); [c.rectangle(x, wt - H * .03, H * .04, H * .031) or c.fill() for x in np.arange(-W * .1, W * 1.1, H * .075)]
        fill(c, [(X - tw / 2, y * H), (X - tw / 2, top), (X - tw * .62, top), (X, top - tw * .8), (X + tw * .62, top), (X + tw / 2, top), (X + tw / 2, y * H)]); c.set_line_width(H * .006); c.move_to(X, top - tw * .8); c.rel_line_to(0, -H * .05); c.stroke()
        c.set_operator(cairo.OPERATOR_CLEAR); c.move_to(X - aw / 2, y * H); c.line_to(X - aw / 2, y * H - ah + aw * .5); c.curve_to(X - aw / 2, y * H - ah - aw * .15, X + aw / 2, y * H - ah - aw * .15, X + aw / 2, y * H - ah + aw * .5); c.line_to(X + aw / 2, y * H); c.close_path(); c.fill()
        for i in (-1, 1): c.rectangle(X + i * tw * .25 - H * .009, top + H * .06, H * .018, H * .05); c.fill()
        c.set_operator(cairo.OPERATOR_OVER); d = y * H - ah - aw * .1 + (ah + aw * .1) * port; c.set_line_width(H * .007)
        for i in range(-3, 4): c.move_to(X + i * aw / 7, y * H - ah - aw * .2); c.line_to(X + i * aw / 7, d); c.stroke()
        for j in range(1, 8):
            q = y * H - ah - aw * .2 + j * (ah + aw * .2) / 8
            if q < d: c.move_to(X - aw / 2, q); c.line_to(X + aw / 2, q); c.stroke()
        if port < .9: [fill(c, [(X + i * aw / 7 - H * .005, d), (X + i * aw / 7 + H * .005, d), (X + i * aw / 7, d + H * .02)]) for i in range(-3, 4)]
    return f
def L_hills(y, seed, amp=.05):
    def f(c, W, H):
        r = random.Random(seed); c.move_to(-W, H * 1.2); c.line_to(-W, y * H); ph = r.uniform(0, 9)
        for x in range(-W // 8, W + W // 8, 12): c.line_to(x, y * H - amp * H * (.6 * math.sin(x / W * 5 + ph) + .4 * math.sin(x / W * 13 + ph * 2)))
        c.line_to(2 * W, H * 1.2); c.close_path(); c.fill()
        for i in range(int(W / H * 9)):
            x = r.uniform(0, W); yy = y * H - amp * H * (.6 * math.sin(x / W * 5 + ph) + .4 * math.sin(x / W * 13 + ph * 2)); h = H * r.uniform(.04, .08); fill(c, [(x - h * .3, yy + 2), (x, yy - h), (x + h * .3, yy + 2)])
    return f
def L_farwall(y, x0=.55, w=.4):                              # the town far away on the hill: a wall, a tower, roofs above it
    def f(c, W, H):
        r = random.Random(4); a, b = x0 * W, (x0 + w) * W; c.rectangle(a, y * H - H * .07, b - a, H * .08); c.fill()
        for x in np.arange(a, b, H * .03): c.rectangle(x, y * H - H * .08, H * .015, H * .012); c.fill()
        x = a + H * .02
        while x < b - H * .06: ww = H * r.uniform(.03, .05); fill(c, [(x, y * H - H * .07), (x + ww / 2, y * H - H * .07 - ww * .7), (x + ww, y * H - H * .07)]); x += ww * 1.1
        X = (a + b) / 2; fill(c, [(X - H * .025, y * H), (X - H * .025, y * H - H * .17), (X, y * H - H * .24), (X + H * .025, y * H - H * .17), (X + H * .025, y * H)])
    return f
def L_huts(y, xs):                                           # the lazaret: plague huts outside the wall
    def f(c, W, H):
        for x in xs: X = x * W; w = H * .16; fill(c, [(X, y * H), (X, y * H - w * .45), (X + w / 2, y * H - w * .85), (X + w, y * H - w * .45), (X + w, y * H)]); c.set_operator(cairo.OPERATOR_CLEAR); c.rectangle(X + w * .38, y * H - w * .3, w * .22, w * .3); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    return f


def L_castle(c, W, H):                                       # Bytča: a square castle with corner towers and a gate, on a low bank
    y = H * .8; x0, x1 = W * .2, W * .8; c.rectangle(x0, y - H * .3, x1 - x0, H * .3); c.fill()
    for X in (x0, x1): c.rectangle(X - H * .06, y - H * .4, H * .12, H * .4); c.fill(); fill(c, [(X - H * .075, y - H * .4), (X, y - H * .5), (X + H * .075, y - H * .4)])
    for X in np.arange(x0 + H * .07, x1 - H * .06, H * .045): c.rectangle(X, y - H * .325, H * .022, H * .03); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); [c.rectangle(X, y - H * .22, H * .018, H * .034) or c.fill() for X in np.arange(x0 + H * .1, x1 - H * .1, H * .09)]; c.arc(W * .5, y - H * .07, H * .05, PI, 2 * PI); c.rectangle(W * .5 - H * .05, y - H * .07, H * .1, H * .07); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
def L_cellwall(c, W, H):                                     # a stone cell: block wall, a small barred window high up
    r = random.Random(3); wx, wy, ww, wh = W * .62, H * .14, H * .16, H * .2
    for j, Y in enumerate(np.arange(0, H * .86, H * .07)):
        for X in np.arange(-H * .05 * (j % 2), W, H * .14): c.rectangle(X + 2, Y + 2, H * .14 - 4 - r.uniform(0, 3), H * .07 - 4); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.rectangle(wx, wy, ww, wh); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    for k in range(1, 4): c.rectangle(wx + ww * k / 4 - H * .006, wy, H * .012, wh); c.fill()
    c.rectangle(wx, wy + wh * .5 - H * .006, ww, H * .012); c.fill()
def L_bars(c, W, H):                                         # cell bars in front of the lens
    for X in np.arange(W * .04, W, H * .11): c.rectangle(X, 0, H * .014, H); c.fill()
    c.rectangle(0, H * .12, W, H * .018); c.fill()
def L_planks(c, W, H):                                       # inside the Turk's cabinet: the back wall, boards with thin gaps
    c.rectangle(-W, -H, 3 * W, 3 * H); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR)
    for X in np.arange(W * .05, W, W * .16): c.rectangle(X, H * .27, max(2, H * .004), H * .54); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
def L_boxframe(c, W, H):                                     # the box around you: the chessboard over your head, discs hanging on threads
    fill(c, [(-W, -H), (2 * W, -H), (2 * W, H * .25), (-W, H * .25)]); fill(c, [(-W, H * .82), (2 * W, H * .82), (2 * W, 2 * H), (-W, 2 * H)]); fill(c, [(-W, -H), (W * .04, -H), (W * .04, 2 * H), (-W, 2 * H)]); fill(c, [(W * .96, -H), (2 * W, -H), (2 * W, 2 * H), (W * .96, 2 * H)])
    n = 8; c.set_line_width(max(1.5, H * .0016))
    for i in range(n):
        X = W * (.1 + .8 * (i + .5) / n); L = H * (.05 + .03 * ((i * 5) % 3)); c.move_to(X, H * .25); c.line_to(X, H * .25 + L); c.stroke(); c.arc(X, H * .25 + L + H * .012, H * .012, 0, 2 * PI); c.fill()
    c.rectangle(W * .1, H * .25, W * .8, H * .008); c.fill()
def L_chandelier(c, W, H):                                   # palace hall: two hanging candelabra
    for X in ((.25, .75) if W > H else (.5,)):
        X *= W; c.set_line_width(H * .004); c.move_to(X, 0); c.line_to(X, H * .12); c.stroke(); c.save(); c.translate(X, H * .14); c.scale(1, .3); c.arc(0, 0, H * .07, 0, 2 * PI); c.restore(); c.fill()
        for d in (-1, -.5, 0, .5, 1): c.rectangle(X + d * H * .06 - H * .004, H * .1, H * .008, H * .04); c.fill()
def L_museum(c, W, H):                                       # a big town building with columns (Philadelphia museum)
    x0, x1 = W * (.2 if W > H else .05), W * (.8 if W > H else .95); fill(c, [(x0, H * .8), (x0, H * .42), (x1, H * .42), (x1, H * .8)]); fill(c, [(x0 - H * .02, H * .42), ((x0 + x1) / 2, H * .3), (x1 + H * .02, H * .42)])
    c.set_operator(cairo.OPERATOR_CLEAR)
    for i in range(6): X = x0 + (x1 - x0) * (i + .5) / 6; c.rectangle(X - (x1 - x0) * .035, H * .5, (x1 - x0) * .07, H * .14); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
def L_bigwin(c, W, H):                                        # the Bohemian chancellery: dark wall, one tall arched window, a tiled stove (okno 2027-01-04)
    c.rectangle(-W, -H, 3 * W, H * 1.8); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR); x0, x1 = (W * .5, W * .86) if H > W else (W * .55, W * .78)
    c.move_to(x0, H * .62); c.line_to(x0, H * .3); c.curve_to(x0, H * .2, x1, H * .2, x1, H * .3); c.line_to(x1, H * .62); c.close_path(); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    c.set_line_width(H * .009); xm = (x0 + x1) / 2; c.move_to(xm, H * .22); c.line_to(xm, H * .62); c.move_to(x0, H * .42); c.line_to(x1, H * .42); c.stroke(); fill(c, [(x0 - H * .02, H * .62), (x1 + H * .02, H * .62), (x1 + H * .02, H * .64), (x0 - H * .02, H * .64)])
def L_stove(c, W, H):
    X = W * (.04 if H > W else .1); w = H * .14; fill(c, [(X, H * .8), (X, H * .42), (X + w * .1, H * .4), (X + w * .9, H * .4), (X + w, H * .42), (X + w, H * .8)]); fill(c, [(X + w * .2, H * .4), (X + w * .3, H * .33), (X + w * .7, H * .33), (X + w * .8, H * .4)])
def L_facade(c, W, H):                                       # the castle wall from the moat: rows of windows, the open one up high, the steep slope under it
    x0 = W * (.42 if H > W else .5); c.rectangle(x0, -H * .1, W * 1.2, H * .78); c.fill(); fill(c, [(x0 - H * .02, -H * .1), (x0, -H * .1), (x0, H * .68), (x0 - H * .02, H * .68)])
    c.set_operator(cairo.OPERATOR_CLEAR)
    for j, yy in enumerate((.12, .3, .48)):
        for i in range(6):
            X = x0 + H * (.05 + i * .11)
            if X < W * 1.05: c.rectangle(X, H * yy, H * .045, H * .09); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.move_to(-W, H * 1.2); c.line_to(-W, H * .86); c.line_to(W * .1, H * .86); c.curve_to(W * .25, H * .84, x0 - W * .08, H * .7, x0 + W * .05, H * .66); c.line_to(W * 2, H * .66); c.line_to(W * 2, H * 1.2); c.close_path(); c.fill()


def L_peaks(y, seed, n, hmin, hmax, snow=False):              # Alpine ridge: sharp peaks; snow = pale ice tongues cut out of the dark (ladovec 2027-01-04)
    def f(c, W, H):
        r = random.Random(seed); pts = [(-W * .2, H * 1.2), (-W * .2, y * H)]; k = n if H > W else max(3, n // 2)
        for i in range(k + 1): x = -W * .1 + i * W * 1.2 / k; pts += [(x - W * .6 / k, y * H - r.uniform(hmin, hmax) * H * .35), (x, y * H - r.uniform(hmin, hmax) * H)]
        pts += [(W * 1.2, y * H), (W * 1.2, H * 1.2)]; fill(c, pts)
        if snow:
            c.set_operator(cairo.OPERATOR_CLEAR); r = random.Random(seed + 1)
            for i in range(k + 1): x = -W * .1 + i * W * 1.2 / k; h = r.uniform(hmin, hmax) * H * .3; fill(c, [(x, y * H - h * 2.6), (x + W * .05 / k * 4, y * H - h * 1.6), (x + W * .02, y * H - h * 1.9), (x - W * .03, y * H - h * 1.5)])
            c.set_operator(cairo.OPERATOR_OVER)
    return f


def L_firs(y, seed, n, hmin, hmax):                          # spruce forest of the Fatra
    def f(c, W, H):
        r = random.Random(seed)
        for _ in range(n):
            x = r.uniform(-.05, 1.05) * W; h = H * r.uniform(hmin, hmax); b = y * H + r.uniform(0, H * .02)
            for k in range(4): w = h * (.34 - k * .07); top = b - h * (.25 + k * .22); fill(c, [(x - w, top + h * .3), (x, top - h * .05), (x + w, top + h * .3)])
            c.rectangle(x - h * .02, b - h * .3, h * .04, h * .3); c.fill()
    return f


MINE = [(.45, L_rock(.2, .74, 5, .05)), (.62, L_props((.3, .58), .24, .77, .022)), (.93, L_rock(.13, .8, 9))]
SETS = {'mine': ('fire', (.5, .5), MINE), 'minelow': ('fire', (.42, .56), [(.5, L_rock(.3, .72, 15, .05)), (.93, L_rock(.24, .8, 19, .04))]),
        'crash': ('fire', (.24, .5), [(.45, L_rock(.2, .74, 5, .05)), (.93, L_rock(.13, .8, 9))]), 'minedark': ('night', (.3, .45), MINE),
        'klopacka': ('night', (.5, .24), [(.42, L_town(.66, 3, .05, .08, .05, .1, 0)), (.7, L_town(.74, 8, .08, .12, .06, .1, 0)), (.88, L_klop), (.95, L_ground(.795))]),
        'mouth': ('dusk', (.3, .4), [(.45, L_town(.66, 31, .04, .07, .03, .06, 1)), (.74, L_mouth), (.97, L_mouth2), (.95, L_ground(.795))]),
        'town': ('dusk', (.62, .36), [(.42, L_town(.66, 3, .05, .08, .05, .1, 0, (.68, .05, .2))), (.68, L_town(.73, 8, .08, .12, .08, .14, 1)), (.93, L_ground(.795))]),
        'townnight': ('night', (.62, .3), [(.42, L_town(.66, 3, .05, .08, .05, .1, 1, (.68, .05, .2))), (.68, L_town(.73, 8, .08, .12, .08, .14, 1)), (.93, L_ground(.795))]),
        'square': ('dusk', (.5, .4), [(.42, L_town(.6, 21, .06, .1, .08, .14, 1, (.14, .06, .2))), (.8, L_stage), (.95, L_ground(.86))]),
        'council': ('holy', (.5, .36), [(.7, L_arches(2, .62)), (.94, L_ground(.795))]),
        'desk': ('fire', (.6, .52), [(.6, L_window), (.94, L_ground(.795))]),
        'throne': ('holy', (.6, .38), [(.7, L_arches(2, .62)), (.88, L_throne), (.95, L_ground(.81))]),
        'gate': ('dusk', (.5, .5), [(.4, L_town(.62, 5, .05, .07, .04, .08, 0)), (.8, L_arches(1, .8)), (.94, L_ground(.795))]),
        'citygate': ('dusk', (.5, .6), [(.42, L_hills(.66, 2, .04)), (.86, L_wall(0)), (.95, L_ground(.795))]),
        'gateshut': ('night', (.5, .6), [(.42, L_hills(.66, 2, .04)), (.86, L_wall(1)), (.95, L_ground(.795))]),
        'road': ('dusk', (.7, .45), [(.38, L_hills(.62, 6, .05)), (.62, L_farwall(.6)), (.8, L_hills(.74, 9, .02)), (.95, L_ground(.82))]),
        'lazaret': ('fire', (.3, .55), [(.42, L_farwall(.6, .45, .5)), (.74, L_huts(.79, (.08, .62, .84))), (.95, L_ground(.795))]),
        'tavern': ('fire', (.5, .27), [(.72, L_beams), (.93, L_ground(.795))]),
        'church': ('holy', (.5, .3), [(.74, L_arches(2, .62)), (.94, L_ground(.795))]),
        'night': ('night', (.72, .5), [(.4, L_town(.7, 11, .06, .1, .06, .12, 1)), (.9, L_door(True)), (.96, L_ground(.795))]),
        'room': ('fire', (.52, .52), [(.6, L_window), (.82, L_shelf), (.94, L_ground(.795))]),
        'castle': ('night', (.66, .26), [(.42, L_hills(.66, 3, .03)), (.86, L_castle), (.95, L_ground(.8))]),
        'cell': ('night', (.69, .24), [(.62, L_cellwall), (.95, L_ground(.83))]),
        'salon': ('holy', (.5, .4), [(.7, L_arches(2, .62)), (.94, L_ground(.82))]),
        'skrina': ('fire', (.62, .6), [(.55, L_planks), (.95, L_boxframe)]),
        'burn': ('fire', (.5, .5), [(.42, L_town(.7, 13, .05, .09, .05, .1, 0)), (.86, L_museum), (.95, L_ground(.8))]),
        'kancel': ('dusk', (.68, .4), [(.6, L_bigwin), (.88, L_stove), (.95, L_ground(.8))]),
        'hradokno': ('dusk', (.7, .3), [(.42, L_hills(.7, 4, .03)), (.9, L_facade)]),
        'ladovec': ('night', (.6, .3), [(.4, L_peaks(.62, 3, 7, .2, .34, True)), (.7, L_peaks(.74, 8, 5, .06, .14)), (.95, L_ground(.8))]),
        'sedlo': ('dusk', (.7, .3), [(.4, L_peaks(.66, 5, 6, .14, .3, True)), (.95, L_ground(.8))]),
        'udolie': ('dusk', (.5, .4), [(.4, L_peaks(.5, 9, 5, .1, .2)), (.7, L_firs(.72, 5, 14, .14, .24)), (.95, L_ground(.82))]),
        'forest': ('dusk', (.5, .4), [(.4, L_firs(.6, 2, 26, .1, .18)), (.7, L_firs(.72, 5, 14, .18, .28)), (.95, L_ground(.8))])}
EXTRA = {'salon': [(.97, L_chandelier)], 'cell': [(.98, L_bars)], 'mine': [(.97, L_props((-.02, .86), .15, .81, .034))], 'minedark': [(.97, L_props((-.02, .86), .15, .81, .034))], 'crash': [(.97, L_props((.3,), .15, .81, .034, 0)), (.97, L_rubble(.82, 4))], 'square': [(.97, L_crowd(.74, .3, 6, 5))], 'council': [(.96, L_council)], 'desk': [(.97, L_desk)], 'tavern': [(.97, L_table(.06, .4, .655)), (.97, L_mugs((.14,), .655))], 'church': [(.95, L_pews(.665, (.72, .86, 1.0), .2))], 'room': []}


def build_set(name, W, H, seed):
    mood, (lx, ly), layers = SETS[name]; hi, lo = MOOD[mood]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rad = np.exp(-(((xx - lx * W) / (H * .3)) ** 2 + ((yy - ly * H) / (H * .3)) ** 2))[..., None]
    bg = np.clip(paper(W, H, (0, 0, 0), seed, 1).astype(np.float32) * 0 + np.array(lo, np.float32) * (1 - rad) + np.array(hi, np.float32) * rad + (paper(W, H, (128, 128, 128), seed, 9).astype(np.float32) - 128), 0, 255).astype(np.uint8)
    if name in ('church', 'council', 'throne'):                                        # stained glass
        r = random.Random(2)
        nw = 2 if H > W else 5
        for i in range(nw):
            for j in range(9):
                for k in range(4): c = r.choice([(214, 60, 44), (60, 110, 200), (240, 180, 60), (90, 160, 110)]); x0, y0 = int((i + .16 + k * .17) / nw * W), int((.13 + j * .055) * H); roi = bg[y0:y0 + int(.055 * H), x0:x0 + int(.17 / nw * W) + 1]; roi[:] = (roi * .45 + np.array(c) * .55 * np.clip(rad[y0:y0 + roi.shape[0], x0:x0 + roi.shape[1]] + .35, 0, 1)).astype(np.uint8)
    out = [(bg, 0.0)]; lo_ = np.array(DARK, np.float32); mid = np.array(hi, np.float32) * .45 + np.array(lo, np.float32) * .55
    def add(shade, f, depth):
        s, c = surf(W, H); c.set_source_rgb(0, 0, 0); f(c, W, H); m = arr(s)[..., 3]; col = mid * (1 - shade) + lo_ * shade; tex = np.clip(paper(W, H, tuple(col), seed + int(shade * 99), 4), 0, 255); out.append((np.dstack([tex, m]), depth))
    for i, (sh, f) in enumerate(layers): add(sh, f, .3 + .35 * i)
    return out, [(lambda q: (lambda s, c: (c.set_source_rgb(0, 0, 0), q[1](c, W, H), arr(s)[..., 3])[2])(*surf(W, H)))(e) for e in EXTRA.get(name, [])], (hi, lx, ly)


def shade(frame, m, dy, k):
    q = cv2.GaussianBlur(cv2.resize(m, None, fx=.2, fy=.2, interpolation=cv2.INTER_AREA), (0, 0), 3.2); q = cv2.resize(q, (m.shape[1], m.shape[0])); q = np.roll(q, dy, 0); frame[:] = (frame.astype(np.uint16) * (255 - (q.astype(np.uint16) * k // 100))[..., None] // 255).astype(np.uint8)


def over(frame, rgb, m): a = m.astype(np.uint16)[..., None]; frame[:] = ((rgb.astype(np.uint16) if rgb.ndim == 3 else np.array(rgb, np.uint16)) * a + frame.astype(np.uint16) * (255 - a)) // 255 if True else 0


def solid(frame, m, col, hi):
    """puppet: warm paper rim from the lantern + dark body"""
    rim = cv2.dilate(m, np.ones((5, 5), np.uint8)); a = (rim.astype(np.uint16) * 150 // 255)[..., None]; frame[:] = ((np.array(hi, np.uint16) * a + frame.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8); over(frame, np.array(col), m)


t_ = [0]
def red(frame, q, W, H, lt, hi):
    t_[0] = lt
    x, y = q['x'] * W, q['y'] * H; R = H * .13 * (1 + .06 * math.sin(lt * 6)); x0, x1, y0, y1 = int(max(0, x - R)), int(min(W, x + R)), int(max(0, y - R)), int(min(H, y + R)); yy, xx = np.mgrid[y0:y1, x0:x1]; g = (np.clip(1 - np.hypot(xx - x, yy - y) / R, 0, 1) ** 1.6 * 175).astype(np.uint16)[..., None]
    roi = frame[y0:y1, x0:x1]; roi[:] = ((np.array((255, 196, 96), np.uint16) * g + roi.astype(np.uint16) * (255 - g)) // 255).astype(np.uint8); s, c = surf(W, H); c.translate(x, y); u = H / 1920 * (1 if H > W else 1.8); c.scale(u, u); c.set_source_rgb(.86, .13, .1); k = q['kind']
    if k == 'permonik': c.save(); c.scale(1.9, 1.9); c.translate(0, 78); puppet(c, {'kind': 'permonik', 'hold': 'kahan'}, t_[0], .9, .5); c.restore()
    elif k == 'lamp': c.set_line_width(5); c.arc(0, -34, 22, PI, 2 * PI); c.stroke(); fill(c, [(-46, -20), (46, -20), (28, 22), (-28, 22)]); c.set_source_rgb(1, .86, .4); c.move_to(-40, -22); c.curve_to(-66, -36, -52, -60, -50, -74 - 7 * math.sin(lt * 17)); c.curve_to(-34, -56, -26, -38, -40, -22); c.fill()
    elif k == 'crack': c.set_line_width(13); c.set_line_join(cairo.LINE_JOIN_MITER); c.move_to(-14, -170); [c.line_to(x, y) for x, y in ((22, -110), (-20, -60), (26, -8), (-16, 44), (20, 100), (-8, 165))]; c.stroke()
    elif k == 'silver': r_ = random.Random(6); c.set_line_width(30); c.move_to(-120, 60); c.curve_to(-50, -30, 40, 50, 130, -60); c.stroke(); c.set_source_rgb(1, .95, .85); [fill(c, [(x, y - q), (x + q * .3, y), (x, y + q), (x - q * .3, y)]) for x, y, q in ((-70, 10, 26), (10, 12, 34), (88, -20, 28))]
    elif k == 'splint': fill(c, [(-110, 14), (-70, -18), (60, -24), (96, -52), (88, -20), (118, -18), (86, 4), (110, 22), (60, 22), (-60, 30)]); c.set_source_rgb(.45, .04, .04); c.set_line_width(5); c.move_to(-80, 6); c.line_to(60, -4); c.stroke()
    elif k == 'letter': fill(c, [(-62, -40), (62, -40), (62, 40), (-62, 40)]); c.set_source_rgb(1, .9, .7); c.set_line_width(5); c.move_to(-62, -40); c.line_to(0, 8); c.line_to(62, -40); c.stroke()
    elif k == 'glove': [fill(c, [(x, -50 + abs(x + 6) * .5), (x + 15, -50 + abs(x + 6) * .5), (x + 15, 10), (x, 10)]) for x in (-34, -16, 2, 20)]; fill(c, [(-36, 0), (36, 0), (30, 62), (-30, 62)]); fill(c, [(34, 4), (58, -20), (66, -8), (34, 36)])
    elif k == 'bone': c.save(); c.rotate(-.6); c.rectangle(-46, -9, 92, 18); c.fill(); [(c.arc(x, y, 15, 0, 2 * PI), c.fill()) for x in (-48, 48) for y in (-10, 10)]; c.restore()
    elif k == 'purse': c.arc(0, 18, 42, 0, 2 * PI); c.fill(); fill(c, [(-24, -14), (24, -14), (34, -46), (-34, -46)]); c.set_source_rgb(.45, .04, .04); c.set_line_width(8); c.move_to(-26, -16); c.line_to(26, -16); c.stroke()
    elif k == 'candle': c.rectangle(-16, 0, 32, 92); c.fill(); c.set_source_rgb(1, .86, .4); c.move_to(0, -58 - 8 * math.sin(lt * 17)); c.curve_to(24, -20, 16, -4, 0, -4); c.curve_to(-16, -4, -24, -20, 0, -58 - 8 * math.sin(lt * 17)); c.fill()
    elif k == 'bale': c.save(); c.rotate(-.12); c.rectangle(-96, -52, 192, 104); c.fill(); c.set_source_rgb(.45, .04, .04); c.set_line_width(7); [(c.move_to(x, -52), c.line_to(x, 52), c.stroke()) for x in (-48, 48)]; c.set_line_width(4); [(c.move_to(-96, y), c.curve_to(-40, y + 6, 40, y - 6, 96, y), c.stroke()) for y in (-22, 0, 22)]; c.restore()
    elif k == 'flea':
        c.save(); c.scale(1.4, 1.4); c.move_to(-50, 6); c.curve_to(-48, -40, 20, -52, 44, -18); c.curve_to(56, 4, 40, 26, 6, 28); c.curve_to(-30, 30, -50, 24, -50, 6); c.fill(); c.arc(-56, 0, 13, 0, 2 * PI); c.fill(); c.set_line_width(4)
        for x0, a1, b1 in ((-30, -.5, .9), (-6, -.2, .6), (22, .4, -.2)): c.move_to(x0, 22); c.line_to(x0 - 10, 42); c.line_to(x0 - 4 + 30 * a1, 62); c.stroke()
        c.set_line_width(6); c.move_to(30, 18); c.line_to(54, 40); c.line_to(42 + 18 * math.sin(lt * 9), 74); c.stroke(); c.set_line_width(3); c.move_to(-66, 6); c.line_to(-80, 26); c.stroke(); c.restore()
    elif k == 'pass': fill(c, [(-70, -86), (70, -86), (70, 86), (-70, 86)]); c.set_source_rgb(1, .9, .7); c.set_line_width(5); [(c.move_to(-48, y), c.line_to(48, y), c.stroke()) for y in (-56, -34, -12, 10)]; c.set_source_rgb(.55, .03, .03); c.arc(26, 50, 22, 0, 2 * PI); c.fill()
    elif k == 'rat': c.scale(1.7, 1.7); c.move_to(-70, 20); c.curve_to(-70, -30, 30, -44, 60, 4); c.line_to(86, 10); c.line_to(60, 22); c.close_path(); c.fill(); c.arc(30, -14, 10, 0, 2 * PI); c.fill(); c.set_line_width(6); c.move_to(-70, 14); c.curve_to(-120, 10, -110, -40, -150, -30); c.stroke()
    elif k == 'tongs':
        c.save(); c.rotate(-.3); c.set_line_width(6); c.move_to(-130, 20); c.line_to(-20, 2); c.move_to(-130, 30); c.line_to(-20, 12); c.stroke(); fill(c, [(-24, -30), (76, -30), (76, 40), (-24, 40)]); c.restore()
        c.set_source_rgba(1, .9, .75, .55); [(c.arc(30 + 14 * math.sin(lt * 2 + i), -70 - i * 34 - (lt * 30 % 34), 16 + i * 5, 0, 2 * PI), c.fill()) for i in range(4)]
    elif k == 'key': c.set_line_width(16); c.arc(-60, 0, 34, 0, 2 * PI); c.stroke(); c.rectangle(-28, -8, 130, 16); c.fill(); [c.rectangle(x, 8, 14, 30) or c.fill() for x in (60, 84)]
    elif k == 'wig':                                         # a powdered officer's wig: rolled curls and a tied tail
        [(c.arc(x, y, 26, 0, 2 * PI), c.fill()) for x, y in ((-62, 20), (-58, -22), (-30, -50), (10, -58), (48, -44), (64, -6), (60, 30))]; c.arc(0, -4, 58, 0, 2 * PI); c.fill(); c.set_source_rgb(.45, .04, .04); c.set_line_width(10); c.move_to(56, 40); c.curve_to(90, 70, 80, 110, 110, 130); c.stroke()
    elif k == 'cheese':                                      # a smoked sheep cheese and a fox fur
        c.save(); c.scale(1, .62); c.arc(-40, 30, 62, 0, 2 * PI); c.fill(); c.restore(); c.set_source_rgb(.45, .04, .04); c.set_line_width(5); [(c.move_to(-96, y), c.curve_to(-60, y + 12, -20, y + 12, 16, y), c.stroke()) for y in (6, 24, 42)]
        c.set_source_rgb(.86, .13, .1); c.move_to(40, 50); c.curve_to(60, -10, 120, -40, 150, -20); c.curve_to(120, 0, 110, 40, 140, 70); c.curve_to(100, 90, 60, 80, 40, 50); c.fill(); fill(c, [(140, -24), (156, -50), (162, -18)])
    elif k == 'valaska': c.save(); c.rotate(.5); c.set_line_width(14); c.move_to(0, 150); c.line_to(0, -120); c.stroke(); fill(c, [(0, -126), (-70, -132), (-84, -86), (-58, -62), (0, -80)]); fill(c, [(0, -128), (34, -122), (0, -96)]); c.restore()
    elif k == 'book': fill(c, [(-100, -60), (-6, -48), (-6, 70), (-100, 58)]); fill(c, [(6, -48), (100, -60), (100, 58), (6, 70)]); c.set_source_rgb(1, .9, .7); c.set_line_width(4); [(c.move_to(-88, y), c.line_to(-18, y + 10), c.stroke(), c.move_to(18, y + 10), c.line_to(88, y), c.stroke()) for y in (-34, -14, 6, 26)]
    elif k == 'king':                                        # a chess king
        fill(c, [(-46, 90), (46, 90), (40, 70), (24, 62), (18, 0), (30, -12), (14, -22), (12, -52), (-12, -52), (-14, -22), (-30, -12), (-18, 0), (-24, 62), (-40, 70)]); c.rectangle(-5, -96, 10, 40); c.fill(); c.rectangle(-20, -82, 40, 10); c.fill()
    elif k == 'magnet': c.set_line_width(34); c.arc(0, 0, 58, PI, 2 * PI); c.stroke(); c.rectangle(-75, 0, 34, 66); c.fill(); c.rectangle(41, 0, 34, 66); c.fill(); c.set_source_rgb(1, .9, .7); c.rectangle(-75, 46, 34, 20); c.fill(); c.rectangle(41, 46, 34, 20); c.fill()
    elif k == 'gear':
        c.arc(0, 0, 70, 0, 2 * PI); c.fill(); [fill(c, [(math.cos(q) * 66, math.sin(q) * 66), (math.cos(q + .12) * 96, math.sin(q + .12) * 96), (math.cos(q + .3) * 96, math.sin(q + .3) * 96), (math.cos(q + .42) * 66, math.sin(q + .42) * 66)]) for q in np.arange(0, 2 * PI, .785) + lt * .6]; c.set_source_rgb(.45, .04, .04); c.arc(0, 0, 22, 0, 2 * PI); c.fill()
    elif k == 'flames':
        for i, (dx, hh) in enumerate(((-90, 150), (-30, 230), (40, 190), (100, 130))):
            w_ = hh * .3 + 6 * math.sin(lt * 9 + i); c.move_to(dx - w_, 80); c.curve_to(dx - w_, 0, dx + 10 * math.sin(lt * 7 + i), -hh * .5, dx + 6 * math.sin(lt * 11 + i), -hh); c.curve_to(dx + w_ * .4, -hh * .5, dx + w_, 0, dx + w_, 80); c.close_path(); c.fill()
    elif k == 'bellows':                                     # Kempelen's speaking machine: bellows (the lungs), a box, a mouth
        k_ = 1 + .12 * math.sin(lt * 3); fill(c, [(-130, -40 * k_), (-40, -10), (-40, 10), (-130, 40 * k_)]); c.rectangle(-40, -36, 80, 72); c.fill(); fill(c, [(40, -14), (110, -40), (110, 40), (40, 14)])
        c.set_source_rgb(1, .9, .7); c.set_line_width(4); [(c.move_to(-130 + d, -40 * k_ * (1 - d / 90) - 10 * d / 90), c.line_to(-130 + d, 40 * k_ * (1 - d / 90) + 10 * d / 90), c.stroke()) for d in (22, 45, 68)]
    elif k == 'okno':                                        # the window of the chancellery: an arched frame with a cross
        c.set_line_width(16); c.move_to(-60, 110); c.line_to(-60, -40); c.curve_to(-60, -110, 60, -110, 60, -40); c.line_to(60, 110); c.close_path(); c.stroke(); c.set_line_width(9); c.move_to(0, -96); c.line_to(0, 110); c.move_to(-60, 10); c.line_to(60, 10); c.stroke()
    elif k == 'pero':                                        # a goose quill
        c.save(); c.rotate(.5); c.move_to(0, -130); c.curve_to(44, -80, 40, 20, 4, 90); c.curve_to(-30, 20, -34, -80, 0, -130); c.fill(); c.set_source_rgb(.45, .04, .04); c.set_line_width(4); c.move_to(0, -120); c.line_to(4, 120); c.stroke(); c.restore()
    elif k == 'axe':                                         # the copper axe: a yew haft, the small bright blade
        c.save(); c.rotate(-.5); c.set_line_width(16); c.move_to(0, 130); c.curve_to(10, 40, -6, -40, 4, -110); c.stroke(); fill(c, [(0, -118), (60, -134), (74, -96), (62, -66), (0, -84)]); c.restore()
    elif k == 'arrow':                                       # a flint arrowhead on a broken shaft
        c.save(); c.rotate(.7); fill(c, [(0, -120), (34, -40), (12, -30), (12, -20), (-12, -20), (-12, -30), (-34, -40)]); c.set_line_width(12); c.move_to(0, -20); c.line_to(0, 80); c.stroke(); c.restore()
    elif k == 'heart': c.scale(1 + .08 * abs(math.sin(lt * 4)), 1 + .08 * abs(math.sin(lt * 4))); c.move_to(0, 52); c.curve_to(-88, -10, -46, -72, 0, -28); c.curve_to(46, -72, 88, -10, 0, 52); c.fill()
    m = arr(s); over(frame, m[..., :3], m[..., 3])


def draw(sc, st, lt, dur, W, H, words, cap, t):
    layers, extra, (hi, lx, ly) = st; cam = sc.get('cam', [.5, .5, 1.0, 1.12]); u = lt / max(.1, dur); u = u * u * (3 - 2 * u) * .6 + u * .4; drift = math.sin(t * .5) * W * .006 + (u - .5) * W * .03; f = layers[0][0].copy(); fl = 1 + .035 * math.sin(t * 11) + .025 * math.sin(t * 17.3)
    f = cv2.convertScaleAbs(f, alpha=fl)
    for rgba, dep in layers[1:]:
        dx = drift * dep * 2; M = np.float32([[1.04, 0, -.02 * W + dx], [0, 1.04, -.02 * H]]); r = cv2.warpAffine(rgba, M, (W, H), borderMode=cv2.BORDER_REPLICATE); shade(f, r[..., 3], -int(H * .006), 42); over(f, r[..., :3], r[..., 3])
    for m in extra: solid(f, m, DARK, hi)
    for i, p in enumerate(sc.get('puppets', [])):
        t0 = at_time(p.get('at'), words); v = lt - t0
        if v < 0: continue
        e = 1 - (1 - min(1, v / p.get('dur', .8))) ** 3; x = p.get('from', p['x']) + (p['x'] - p.get('from', p['x'])) * e; mov = e < .97 and 'from' in p; aa = p.get('arm', [.3, .5]); t1 = at_time(p.get('arm_at'), words); k = min(1, max(0, (lt - t1) / .35)); k = k * k * (3 - 2 * k); a2 = p.get('arm2', aa)
        a, b = aa[0] + (a2[0] - aa[0]) * k, aa[1] + (a2[1] - aa[1]) * k; a += .05 * math.sin(t * 2.2 + i) + p.get('beat', 0) * abs(math.sin(lt * 9)) * (1 if k > .5 or 'arm_at' not in p else 0)
        y_ = p.get('y', .802); sp = 0
        if 'yfrom' in p: ef = min(1, v / p.get('dur', .8)) ** 2; y_ = p['yfrom'] + (y_ - p['yfrom']) * ef; sp = p.get('spin', 0) * ef; mov = False    # thrown: falls with gravity, turns over (okno 2027-01-04)
        s, c = surf(W, H); sc_ = p['s'] * H / 100; bob = abs(math.sin(t * 7)) * 1.2 if mov else .3 * math.sin(t * 1.9 + i); c.translate(x * W, y_ * H - bob * sc_); c.rotate((p.get('lean', 0) + sp + .012 * math.sin(t * 1.6 + i * 2)) * (1 if p.get('face', -1) < 0 else -1)); c.scale(sc_ * (1 if p.get('face', -1) < 0 else -1), sc_); c.set_source_rgb(0, 0, 0); q = dict(p); q['walk'] = mov and p.get('walk', True)
        puppet(c, q, t, a, b); m = arr(s)[..., 3]; solid(f, m, DARK, hi)
    if sc.get('red') and lt >= at_time(sc['red'].get('at'), words): red(f, sc['red'], W, H, t, hi)
    z = cam[2] + (cam[3] - cam[2]) * u; cx = min(max(cam[0] * W, W / 2 / z), W - W / 2 / z); cy = min(max(cam[1] * H, H / 2 / z), H - H / 2 / z); f = cv2.warpAffine(f, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if sc.get('quake'):                                      # the mountain moves: shaking and dust from its word on
        v = lt - at_time(sc['quake'], words)
        if v >= 0:
            k = max(.25, 1 - v / 1.6) * H * .011; f = cv2.warpAffine(f, np.float32([[1.03, 0, -.015 * W + k * math.sin(t * 61)], [0, 1.03, -.015 * H + k * math.cos(t * 53)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); g = random.Random(8); lay = np.zeros((H // 4, W // 4), np.uint8)
            for _ in range(130): x, d, sp, rr = g.random(), g.random() * .9, g.uniform(.5, 1.3), g.choice((1, 1, 2, 3)); y = (v - d) * sp; 0 < y < 1 and cv2.circle(lay, (int((x + .01 * math.sin(t * 3 + d * 9)) * W / 4), int((.16 + y * y * 1.1) * H / 4)), rr, 255, -1)
            fog = int(min(1, v / .8) * 95); a = cv2.resize(cv2.GaussianBlur(lay, (0, 0), .8), (W, H)).astype(np.uint16)[..., None] * 190 // 255 + fog; f = ((np.array((150, 104, 70), np.uint16) * a + f.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)
    f = (f.astype(np.uint16) * VIG[0] >> 8).astype(np.uint8)
    for b in sc.get('big', []):                              # a number or two words cut out of red paper, popping in on its own word
        v = lt - at_time(b.get('at'), words)
        if v < 0: continue
        key = (b['t'], H, W > H)
        if key not in BIG: BIG[key] = bigtext(b['t'], W, H)
        k = 1 + .45 * max(0, 1 - v / .16) ** 2; m = cv2.resize(BIG[key], None, fx=k, fy=k); blend(f, m, b.get('x', .5) * W, b.get('y', .2) * H)
    c = next((c for c in cap if c[0] <= lt <= c[1] + .35), None)
    if c: blend(f, c[3], W / 2, H * (.9 if W > H else .775))
    return f


VIG = [None]; BIG = {}
def bigtext(t, W, H):
    p = os.path.join(ROOT, 'fonts', 'CrimsonText-Bold.ttf'); z = int(H * (.12 if H > W else .2))
    while ImageFont.truetype(p, z).getlength(t) > W * .8: z -= 4
    f = ImageFont.truetype(p, z); im = Image.new('RGBA', (int(f.getlength(t)) + 80, int(z * 1.4))); ImageDraw.Draw(im).text((im.width / 2, im.height / 2), t, font=f, fill=(226, 40, 28, 255), anchor='mm', stroke_width=max(5, z // 16), stroke_fill=(255, 236, 196, 255)); a = np.asarray(im).copy(); a[a[..., 3] == 0] = 0; return a


def caption(text, H, tall):
    f = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'CrimsonText-Bold.ttf'), int(H * (.05 if tall else .072))); mx = H * (.53 if tall else 1.6)
    while f.getlength(text) + 60 > mx: f = f.font_variant(size=f.size - 2)
    w = int(f.getlength(text)) + 60; h = int(f.size * 1.6); im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); d.text((w / 2, h / 2), text, font=f, fill=(255, 240, 208, 255), anchor='mm', stroke_width=max(4, int(H * .005)), stroke_fill=(18, 5, 7, 255)); a = np.asarray(im).copy(); a[a[..., 3] == 0] = 0; return a


def render(it, out, lang, fmt, preview=False, stills=None):
    import engine as E
    from music import SR
    W, H = (1920, 1080) if fmt == '16x9' else (1080, 1920); seed = sum(map(ord, it['slug'])); tmp = os.path.join(out, 'tmp'); os.makedirs(tmp, exist_ok=True); yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * .62), (yy - H * .48) / (H * .6)); VIG[0] = (256 * (1 - .78 * np.clip(r - .45, 0, 1) ** 1.3)).clip(0, 256).astype(np.uint16)[..., None]
    T, pcms, hits, t = [], [], [], .1
    for i, sc in enumerate(it['scenes']):
        pcm, wb = E.voice(sc['say'], lang, os.path.join(tmp, f'v{i}.mp3'), preview); d = (len(pcm) / SR if not preview else wb[-1][1]) + sc.get('hold', .15); T.append((t, d, wb)); pcms.append((t, pcm))
        for n, w in sc.get('sfx', []): t0 = t + at_time(w, wb); hits += [(t0 + k * .2, 'hit', 1.0) for k in range(3)] if n == 'knock' else [(t0, n, .8)]
        if i: hits.append((t - .1, 'whoosh', .45))
        t += d
    total = t + (.2 if H > W else .6); print(f'{lang} {fmt}: {len(T)} scenes, {total:.1f} s', flush=True); sets = {n: build_set(n, W, H, seed + k) for k, n in enumerate(sorted({s['set'] for s in it['scenes']}))}; caps = [[(a, b, x, caption(x, H, H > W)) for a, b, x in phrases(wb, 6 if W > H else 4)] for _, _, wb in T]
    def frame(tt):
        i = next((k for k, (a, d, _) in enumerate(T) if tt < a + d), len(T) - 1); a, d, wb = T[i]; lt = max(0, tt - a); f = draw(it['scenes'][i], sets[it['scenes'][i]['set']], lt, d, W, H, wb, caps[i], tt)
        k = min(1, lt / .22) if i else 1 if H > W else min(1, .55 + lt / .3); k = k if H > W else min(k, max(0, (total - tt) / .25));   # Shorts loop: no dark first or last picture (retention curve 2026-12-25)
        return cv2.convertScaleAbs(f, alpha=k) if k < 1 else f      # the lantern dims between the pictures
    if stills:
        for s in stills: Image.fromarray(frame(s)).save(os.path.join(out, f'still_{s:05.1f}.jpg'), quality=88)
        return T
    global _FR; _FR = frame; cv2.setNumThreads(1); n = int(total * FPS60)      # 60 pictures a second on all processors (owner 2026-12-24: "sekané")
    from multiprocessing import get_context
    from framepool import frames
    with get_context('fork').Pool(os.cpu_count()) as pool: it_ = frames(pool, _one, n); produce(it, pcms, hits, total, lambda t: next(it_), W, H, out, lang, seed, tmp, FPS60)
    return T


FPS60 = 60; _FR = None
def _one(k): return _FR(k / FPS60)


def thumbnail(it, out, lang, W, H):
    """own world, own letters: item key "thumb" = one scene + "words": ["bielo", "*červeno*"]"""
    if it.get('thumb_file'):                                # composed picture (thumb_kat.py)
        import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), it['thumb_file']), os.path.join(out, f"{it['slug']}_{lang}_thumb.jpg")); return
    sc = json.loads(json.dumps(it.get('thumb') or it['scenes'][0]))
    for p in sc.get('puppets', []): p.pop('from', None); p['at'] = -9; p['arm'] = p.get('arm2', p.get('arm', [.3, .5]))
    if sc.get('red'): sc['red']['at'] = -9
    f = Image.fromarray(draw(sc, build_set(sc['set'], W, H, 7), 6.0, 6.0, W, H, [], [], 6.0)); d = ImageDraw.Draw(f); tall = H > W; ws = sc.get('words') or []; y = H * (.07 if tall else .1)
    for w in ws:
        hot = w.startswith('*'); w = w.strip('*'); z = int(H * (.11 if tall else .24))
        while z > 30 and ImageFont.truetype(os.path.join(ROOT, 'fonts', 'CrimsonText-Bold.ttf'), z).getlength(w) > W * (.88 if tall else .52): z -= 4
        d.text((W / 2 if tall else W * .045, y), w, font=ImageFont.truetype(os.path.join(ROOT, 'fonts', 'CrimsonText-Bold.ttf'), z), fill=(238, 44, 30) if hot else (255, 240, 208), anchor='ma' if tall else 'la', stroke_width=max(4, z // 18), stroke_fill=(18, 5, 7)); y += z * 1.02
    f.resize((1280, 720) if not tall else (1080, 1920), Image.LANCZOS).save(os.path.join(out, f"{it['slug']}_{lang}_thumb.jpg"), quality=93)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('item'); ap.add_argument('out'); ap.add_argument('--lang', default='sk'); ap.add_argument('--fmt', default='9x16'); ap.add_argument('--preview', action='store_true'); ap.add_argument('--stills', default=''); a = ap.parse_args(); it = json.load(open(a.item, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    T = render(it, a.out, a.lang, a.fmt, a.preview, [float(x) for x in a.stills.split(',') if x])
    W_, H_ = (1920, 1080) if a.fmt == '16x9' else (1080, 1920); thumbnail(it, a.out, a.lang, W_, H_); texts(it, a.out, a.lang, T, a.fmt == '16x9')
