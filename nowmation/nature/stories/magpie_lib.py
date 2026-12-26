"""Drawn cast and set for the magpie / great spotted cuckoo story (nowMation, nature engine). Everything is vector, drawn by code.
World: y = 0 is the ground; the oak with the magpie nest stands at x = 0, the cuckoo's tree at x = -78. Birds face +x when face = 1, feet at (x, y)."""
import math, random
from nature import *

N = (4, -66)            # nest centre
NR = (11.5, 10.5)       # nest dome radii
CAV = (8.2, 6.6)        # cut-open cavity radii
DOOR = (13.2, -65.5)
PERCH = (21.5, -59.6)   # branch outside the door (magpie feet)
CT = (-78, -50)         # cuckoo tree crown centre
CPERCH = (-66, -55.5)   # cuckoo branch (feet)
EGGS = [(-4.2, -61.4), (-1.6, -61.0), (1.0, -60.9), (3.6, -61.0), (6.1, -61.4)]
CEGG = (2.4, -63.0)
GBLUE, GSPOT = '#9fd2c4', '#6b4a30'


def egg(c, x, y, s=1, rot=0, kind='m', crack=0, glow_=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if glow_ > .01:
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 3.6); g.add_color_stop_rgba(0, 1, .9, .4, .7 * glow_); g.add_color_stop_rgba(1, 1, .9, .4, 0); c.set_source(g); ell(c, 0, 0, 3.6, 3.6); c.fill()
    rx, ry = (1.05, 1.3) if kind == 'm' else (1.12, 1.3)
    c.move_to(0, -ry); c.curve_to(rx * .95, -ry, rx * 1.05, ry * .2, rx * .8, ry * .6); c.curve_to(rx * .5, ry, -rx * .5, ry, -rx * .8, ry * .6); c.curve_to(-rx * 1.05, ry * .2, -rx * .95, -ry, 0, -ry); c.close_path()
    rgb(c, GBLUE if kind == 'm' else '#b7d8c4'); c.fill_preserve(); c.save(); c.clip()
    r = random.Random(7 if kind == 'm' else 11)
    for _ in range(14 if kind == 'm' else 22): ell(c, r.uniform(-1, 1), r.uniform(-1.2, 1.2), r.uniform(.08, .2), r.uniform(.06, .15)); rgb(c, GSPOT if kind == 'm' else '#8a6a4a', .8); c.fill()
    ell(c, -.35, -.55, .35, .5); rgb(c, (1, 1, 1), .35); c.fill(); ell(c, .3, .7, 1.1, .5); rgb(c, (0, 0, 0), .15); c.fill(); c.restore()
    if crack > .01:
        rgb(c, '#3a2a1a'); c.set_line_width(.12); c.move_to(-1, -.1); [c.line_to(-1 + 2 * crack * i / 6, -.1 + (.3 if i % 2 else -.25)) for i in range(1, 7)]; c.stroke()
    c.restore(); c.new_path()


def wing(c, sx, sy, flap, L_, col, spots=None, white=None, far=False):
    """flying wing from the shoulder; flap 0..1 = one beat (tip up -> down)"""
    th = -2.05 + 1.9 * (.5 - .5 * math.cos(flap * 2 * PI)) + (.15 if far else 0)
    tx, ty = sx + math.cos(th) * L_, sy + math.sin(th) * L_; nx, ny = -math.sin(th), math.cos(th)
    c.move_to(sx - 1.6, sy + .4); c.curve_to(sx + math.cos(th + .25) * L_ * .5 + nx * .8, sy + math.sin(th + .25) * L_ * .5 + ny * .8, tx + nx * 1.4, ty + ny * 1.4, tx, ty)
    c.curve_to(tx - nx * 2.6 - math.cos(th) * 1.5, ty - ny * 2.6 - math.sin(th) * 1.5, sx - math.cos(th) * 0 - nx * 3.4 + math.cos(th) * L_ * .4, sy - ny * 3.4 + math.sin(th) * L_ * .4, sx + 1.6, sy + .2); c.close_path()
    rgb(c, col if not far else mix(hexc(col), (0, 0, 0), .35)); c.fill_preserve(); c.save(); c.clip()
    if white: ell(c, tx - math.cos(th) * L_ * .22, ty - math.sin(th) * L_ * .22, L_ * .26, L_ * .2, th); rgb(c, white, .95 if not far else .5); c.fill()
    if spots:
        r = random.Random(3)
        for _ in range(12): u = r.uniform(.2, .9); w_ = r.uniform(-1.6, 1); ell(c, sx + math.cos(th) * L_ * u - nx * w_, sy + math.sin(th) * L_ * u - ny * w_, .3, .3); rgb(c, (1, 1, 1), .9 if not far else .4); c.fill()
    c.restore(); c.new_path()


def magpie(c, x, y, t, s=1, face=1, pose='stand', flap=0, peck=0, beak=0, look=0, hold=None, blink=None, tilt=0):
    """Eurasian magpie: black, white belly and shoulder patch, long green-blue tail. pose stand | sit | fly"""
    c.save(); c.translate(x, y); c.scale(face * s, s); c.rotate(tilt); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    br = .12 * math.sin(t * 2.3)                       # breathing
    bl = blink if blink is not None else (1 if (t * .9) % 3.7 < .1 else 0)
    if pose == 'stand':
        rgb(c, '#15161a'); c.set_line_width(.7)
        for lx in (-.6, .9): c.move_to(lx, -2.6); c.line_to(lx + .2, -.3); c.stroke(); c.move_to(lx - .9, 0); c.line_to(lx + 1.6, 0); c.stroke()
    lift = -2.4 if pose == 'stand' else (-.4 if pose == 'sit' else -1.5)
    c.translate(0, lift)
    # tail
    tw = .25 * math.sin(t * 1.7) if pose != 'fly' else 0
    c.save(); c.translate(-3.6, -2.4); c.rotate(-.42 + tw * .2 + (.38 if pose == 'fly' else 0) + (.2 if pose == 'sit' else 0))
    c.move_to(0, -.9); c.curve_to(-4, -1.1, -8, -1.0, -11, -.6); c.curve_to(-11.6, -.2, -11.6, .4, -11, .7); c.curve_to(-8, .9, -4, 1, 0, 1.0); c.close_path()
    g = cairo.LinearGradient(0, 0, -11, 0); g.add_color_stop_rgb(0, .08, .14, .18); g.add_color_stop_rgb(.5, .12, .36, .38); g.add_color_stop_rgb(1, .2, .22, .45); c.set_source(g); c.fill(); rgb(c, (1, 1, 1), .18); c.set_line_width(.18); c.move_to(-1, -.4); c.curve_to(-5, -.6, -8, -.5, -10.6, -.3); c.stroke(); c.restore()
    # far wing when flying
    if pose == 'fly': wing(c, .6, -4.4, flap + .06, 10.5, '#14151a', white='#f4f4f4', far=True)
    # body
    c.move_to(-4.2, -2.6); c.curve_to(-3.4, -5.6 - br, 2.6, -6.6 - br, 4.4, -4.6); c.curve_to(5.6, -3.2, 4.6, -.4, 2.2, .1); c.curve_to(-.6, .5, -3.6, -.6, -4.2, -2.6); c.close_path(); rgb(c, '#16171c'); c.fill_preserve(); c.save(); c.clip()
    c.move_to(-2.8, -1.6); c.curve_to(-1, -3.2, 2.6, -3.4, 4.6, -2.8); c.line_to(5, 1); c.line_to(-3, 1); c.close_path(); rgb(c, '#f6f4ef'); c.fill()
    ell(c, 1, -.3, 5, 1.2); rgb(c, '#cfd6de', .55); c.fill(); c.restore(); c.new_path()
    # near wing
    if pose == 'fly': wing(c, 1.0, -4.4, flap, 11, '#14151a', white='#f4f4f4')
    else:
        c.move_to(-3.6, -3.4); c.curve_to(-1.4, -5.4, 2.4, -5.4, 3.4, -3.8); c.curve_to(1.6, -2.4, -1.6, -2.2, -3.6, -3.4); c.close_path(); rgb(c, '#0e0f13'); c.fill()
        ell(c, 1.2, -4.3, 2.0, .85, -.08); rgb(c, '#f7f6f2'); c.fill()
        c.move_to(-3.8, -3.2); c.curve_to(-2.6, -2.6, -.6, -2.4, .6, -2.6); rgb(c, (.2, .35, .6), .7); c.set_line_width(.35); c.stroke()
    # head
    pk = E(peck); c.save(); c.translate(3.9, -5.0); c.rotate(.75 * pk - .15 * pk * pk + look)
    ell(c, 1.0, -1.7, 2.15, 2.0); rgb(c, '#16171c'); c.fill(); ell(c, .5, -2.6, 1.2, .6); rgb(c, (.4, .45, .9), .25); c.fill()
    ob = .5 * E(beak)
    c.move_to(2.6, -2.2); c.curve_to(3.8, -2.3, 5, -2.0, 5.6, -1.5 + ob * .2); c.curve_to(4.6, -1.5, 3.6, -1.5, 2.8, -1.4); c.close_path(); rgb(c, '#0b0b0e'); c.fill()
    c.move_to(2.8, -1.3); c.curve_to(3.8, -1.2 + ob, 4.8, -1.2 + ob, 5.3, -1.3 + ob * 1.2); c.curve_to(4.4, -.8 + ob, 3.4, -.8, 2.6, -.9); c.close_path(); c.fill()
    if hold == 'egg': egg(c, 5.1, -1.2 + ob * .6, .85, 1.45, 'c', glow_=.55)
    elif hold == 'bug': rgb(c, '#6d8a2a'); ell(c, 5.6, -1.1, .9, .45, .3); c.fill(); rgb(c, '#3e5414'); c.set_line_width(.15); c.move_to(5, -1.4); c.line_to(4.7, -2.2); c.stroke()
    elif hold == 'stick': rgb(c, '#6b4527'); c.set_line_width(.42); c.move_to(1.4, -2.6); c.line_to(9.4, -.4); c.stroke(); c.set_line_width(.22); c.move_to(6.2, -1.3); c.line_to(7.4, -2.6); c.stroke()
    eye(c, 1.6, -2.1, .52, blink=bl)
    c.restore(); c.restore(); c.new_path()


def cuckoo(c, x, y, t, s=1, face=1, pose='stand', flap=0, crest=0, beak=0, look=0, mean=0):
    """great spotted cuckoo: grey crest, dark back with white spots, cream throat, long white-tipped tail"""
    c.save(); c.translate(x, y); c.scale(face * s, s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); br = .1 * math.sin(t * 2.6)
    if pose == 'stand':
        rgb(c, '#5a5560'); c.set_line_width(.65)
        for lx in (-.4, .8): c.move_to(lx, -2.3); c.line_to(lx + .1, -.3); c.stroke(); c.move_to(lx - 1, 0); c.line_to(lx + 1.3, 0); c.stroke()
        c.translate(0, -2.1)
    else: c.translate(0, -1.3)
    c.save(); c.translate(-3.6, -2.4); c.rotate(-.42 + .12 * math.sin(t * 1.3) + (.38 if pose == 'fly' else 0))
    c.move_to(0, -.9); c.curve_to(-4, -1.2, -7.5, -1.3, -10, -1.0); c.curve_to(-10.6, -.3, -10.6, .5, -10, 1.0); c.curve_to(-7, 1.2, -4, 1.1, 0, 1); c.close_path(); rgb(c, '#5d5864'); c.fill_preserve(); c.save(); c.clip()
    for k in range(4): c.rectangle(-10.8 + k * 0, -1.4 + k * .7, 1.3, .36); rgb(c, (1, 1, 1), .95); c.fill()
    c.restore(); c.new_path(); c.restore()
    if pose == 'fly': wing(c, .5, -4.2, flap + .06, 10, '#4a4550', spots=1, far=True)
    c.move_to(-4, -2.4); c.curve_to(-3.2, -5.4 - br, 2.6, -6.2 - br, 4.2, -4.4); c.curve_to(5.2, -3, 4.2, -.4, 2, 0); c.curve_to(-.6, .4, -3.4, -.6, -4, -2.4); c.close_path(); rgb(c, '#57525e'); c.fill_preserve(); c.save(); c.clip()
    c.move_to(-3, -1.4); c.curve_to(-1, -3, 2.6, -3.6, 4.6, -3.2); c.line_to(5, 1); c.line_to(-3, 1); c.close_path(); rgb(c, '#f3ead8'); c.fill(); ell(c, 3.4, -3.2, 2.2, 1.3); rgb(c, '#f2d9a0'); c.fill(); c.restore(); c.new_path()
    if pose == 'fly': wing(c, .9, -4.2, flap, 10.5, '#4a4550', spots=1)
    else:
        c.move_to(-3.6, -3.2); c.curve_to(-1.4, -5.2, 2.4, -5.2, 3.2, -3.6); c.curve_to(1.4, -2.2, -1.6, -2, -3.6, -3.2); c.close_path(); rgb(c, '#433e49'); c.fill_preserve(); c.save(); c.clip(); r = random.Random(5)
        for _ in range(13): ell(c, r.uniform(-3.4, 3), r.uniform(-4.8, -2.4), .26, .24); rgb(c, (1, 1, 1), .92); c.fill()
        c.restore(); c.new_path()
    c.save(); c.translate(3.7, -4.8); c.rotate(look)
    cr = .4 + .9 * E(crest)
    c.move_to(-.6, -2.6); c.curve_to(-1.8, -3.4 - cr, -3.4, -3.6 - cr * 1.4, -4.4, -3.4 - cr * 1.5); c.curve_to(-2.6, -2.4, -1.8, -1.6, -.6, -1.4); c.close_path(); rgb(c, '#8a8794'); c.fill()
    ell(c, .9, -1.6, 2.05, 1.9); rgb(c, '#8f8c99'); c.fill(); ell(c, .5, -2.6, 1.3, .6); rgb(c, (1, 1, 1), .15); c.fill()
    ob = .5 * E(beak); c.move_to(2.5, -2.0); c.curve_to(3.6, -2.2, 4.8, -1.8, 5.3, -1.1); c.curve_to(4.4, -1.3, 3.4, -1.3, 2.6, -1.2); c.close_path(); rgb(c, '#2a2a30'); c.fill(); c.move_to(2.7, -1.1); c.curve_to(3.6, -1 + ob, 4.4, -1 + ob, 4.9, -.9 + ob); c.curve_to(4, -.6 + ob, 3.2, -.6, 2.5, -.8); c.close_path(); c.fill()
    ell(c, 1.5, -1.95, .78, .78); rgb(c, '#e0632a'); c.fill(); eye(c, 1.5, -1.95, .48)
    if mean > .02: rgb(c, '#2a2830'); c.set_line_width(.32); c.move_to(.6, -2.9 + .3 * mean); c.line_to(2.3, -2.5 - .1 * mean); c.stroke()
    c.restore(); c.restore(); c.new_path()


def chick(c, x, y, t, s=1, kind='m', gape=0, droop=0, a=1):
    """nestling: magpie = small, pink-grey; cuckoo = bigger, dark, red-orange mouth"""
    if a <= .01: return
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    big = kind == 'c'; sk = '#5d5462' if big else '#e8b9a8'; dn = '#3c3640' if big else '#8f8790'; gp = '#e8562a' if big else '#f2cf3c'
    ell(c, 0, -1.2, 2.2, 1.6); rgb(c, sk); c.fill()
    r = random.Random(9 if big else 2)
    for _ in range(14): ell(c, r.uniform(-1.8, 1.8), r.uniform(-2.6, -.4), .3, .5, r.uniform(-1, 1)); rgb(c, dn, .7); c.fill()
    hx, hy = .5, -2.9 + 1.4 * droop; g_ = E(gape) * (1 - droop); ang = L(-.15, -1.35, g_) + droop * .9 + .1 * math.sin(t * 11) * g_
    ell(c, hx, hy, 1.35, 1.2); rgb(c, sk); c.fill(); eye(c, hx - .2, hy - .35, .3, blink=1 if (droop > .3 or (not big and g_ < .3)) else 0)
    ca, sa = math.cos(ang), math.sin(ang); bx, by = hx + ca * 1.0, hy + sa * 1.0; o = .25 + 1.5 * g_; l_ = 1.5 + .8 * g_ * (1.3 if big else 1)
    up = (bx + ca * l_ - sa * o * .5, by + sa * l_ + ca * -o * .5 * -1); P1 = (bx + ca * l_ + sa * o * .5, by + sa * l_ - ca * o * .5); P2 = (bx + ca * l_ - sa * o * .5, by + sa * l_ + ca * o * .5)
    c.move_to(bx, by); c.line_to(*P1); c.line_to(*P2); c.close_path(); rgb(c, '#c4261b' if big else '#ff8a2a'); c.fill()
    rgb(c, gp); c.set_line_width(.42); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(bx + sa * .35, by - ca * .35); c.line_to(*P1); c.stroke(); c.move_to(bx - sa * .35, by + ca * .35); c.line_to(*P2); c.stroke(); ell(c, bx, by, .55, .55); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore(); c.new_path()


def songbird(c, x, y, t, s=1, face=1, body='#1c1a1a', head='#5c3a22', belly=None, gape=0):
    """small generic songbird: cowbird (black, brown head) or warbler (yellow)"""
    c.save(); c.translate(x, y); c.scale(face * s, s); rgb(c, '#444444'); c.set_line_width(.35); c.move_to(0, -1.6); c.line_to(0, 0); c.stroke(); c.move_to(.8, -1.6); c.line_to(.9, 0); c.stroke(); c.translate(0, -1.8)
    c.move_to(-2.6, -1.2); c.line_to(-5.6, -.2); c.line_to(-5.4, .7); c.line_to(-2, -.2); c.close_path(); rgb(c, body); c.fill()
    ell(c, 0, -1.6, 3, 1.9, -.12); rgb(c, body); c.fill()
    if belly: ell(c, .8, -.9, 2.2, 1.1); rgb(c, belly); c.fill()
    ell(c, 2.6, -3.4, 1.4, 1.3); rgb(c, head); c.fill(); rgb(c, '#2a2a2a'); c.move_to(3.8, -3.7); c.line_to(5.2, -3.3 + .3 * gape); c.line_to(3.8, -2.9); c.close_path(); c.fill(); eye(c, 2.9, -3.6, .3)
    c.restore(); c.new_path()


def tree(c, x, base, top, crown, t, seed=1, back=True, hole=None):
    """oak: trunk + branches + leafy crown. back=True draws the crown behind the nest; back=False the front leaves (kept off the hole)"""
    r = random.Random(seed); cx, cy = x, top
    if back:
        c.set_line_cap(cairo.LINE_CAP_ROUND); g = cairo.LinearGradient(x - 4, 0, x + 4, 0); g.add_color_stop_rgb(0, .33, .22, .15); g.add_color_stop_rgb(1, .48, .33, .22); c.set_source(g)
        c.move_to(x - 4.2, base + 1); c.curve_to(x - 3, base - 20, x - 2.6, top + 25, x - 1.6, top + 10); c.line_to(x + 1.6, top + 10); c.curve_to(x + 2.6, top + 25, x + 3, base - 20, x + 4.2, base + 1); c.close_path(); c.fill()
        for a_, l_, y0 in ((-2.4, 18, top + 22), (-.7, 16, top + 14), (2.5, 18, top + 20), (.5, 13, top + 12)):
            c.set_line_width(2.2); c.move_to(x, y0); c.curve_to(x + math.cos(a_ + .3) * l_ * .4, y0 - l_ * .5, x + math.cos(a_) * l_ * .8, y0 - l_ * .6, x + math.cos(a_) * l_, y0 - l_ * .7); c.stroke()
        for col, n_, k in (('#3d6a3a', 26, 1.0), ('#4f7f43', 22, .85)):
            for i in range(n_):
                a_ = r.uniform(0, 2 * PI); d = crown * math.sqrt(r.random()) * .85; ex, ey = cx + math.cos(a_) * d * 1.15, cy + math.sin(a_) * d * .8; e = r.uniform(6, 10) * k * crown / 30
                ell(c, ex + .25 * math.sin(t * 1.1 + i), ey, e * 1.2, e); rgb(c, col); c.fill()
    else:
        for col, n_ in (('#5f9a4c', 16), ('#7bb35a', 12)):
            for i in range(n_):
                a_ = r.uniform(0, 2 * PI); d = crown * (.62 + .38 * math.sqrt(r.random())); ex, ey = cx + math.cos(a_) * d * 1.15, cy + math.sin(a_) * d * .82; e = r.uniform(4, 7) * crown / 30
                if hole and ((ex - hole[0]) / (hole[2] + e)) ** 2 + ((ey - hole[1]) / (hole[3] + e)) ** 2 < 1: continue
                ell(c, ex + .3 * math.sin(t * 1.3 + i * 2), ey, e * 1.2, e); rgb(c, col); c.fill(); ell(c, ex - e * .3, ey - e * .35, e * .6, e * .4); rgb(c, (1, 1, 1), .12); c.fill()


STICKS = []
_r = random.Random(21)
for i in range(240):
    a_ = _r.uniform(-PI, PI); k = math.sqrt(_r.uniform(.55, 1)); STICKS.append((a_, k, _r.uniform(-1.2, 1.2), _r.uniform(2.6, 5.2), _r.choice(['#6b4527', '#7d5432', '#58381f', '#8c6040']), _r.random()))


def nest(c, x, y, t, build=1, cut=1, door=True, shake=0, burst=0, sc=1):
    """domed magpie nest of thorny sticks; cut = how far the front is cut open (shows the cavity); burst 0..1 = sticks fly apart"""
    if build <= .01 and burst <= .01: return
    c.save(); c.translate(x + shake * math.sin(t * 60) * .6, y); c.scale(sc, sc); rx, ry = NR; c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (a_, k, rot, l_, col, ord_) in enumerate(STICKS):
        if ord_ > (1 if burst > 0 else build): continue
        px, py = math.cos(a_) * rx * k, math.sin(a_) * ry * k + (1.5 if a_ > 0 else 0)
        if burst > 0: r = random.Random(i); px += r.uniform(-1, 1) * 30 * burst; py += (-r.uniform(5, 15) * burst + 40 * burst * burst); rot += r.uniform(-4, 4) * burst
        rgb(c, col); c.set_line_width(.42); c.move_to(px - math.cos(a_ + PI / 2 + rot) * l_ / 2, py - math.sin(a_ + PI / 2 + rot) * l_ / 2); c.line_to(px + math.cos(a_ + PI / 2 + rot) * l_ / 2, py + math.sin(a_ + PI / 2 + rot) * l_ / 2); c.stroke()
    if burst < .2 and build > .6:
        u = E((build - .6) / .4) * (1 - burst * 5)
        ell(c, 0, .5, rx * .92, ry * .9); rgb(c, '#4a2f1b', .55 * u); c.fill()
        if cut > .01:
            ell(c, 0, 1, CAV[0] + 1.3, CAV[1] + 1.2); rgb(c, '#a07850', u * cut); c.fill()
            ell(c, 0, 1, CAV[0], CAV[1]); g = cairo.RadialGradient(0, 0, 1, 0, 1, CAV[0]); g.add_color_stop_rgba(0, .29, .19, .12, u * cut); g.add_color_stop_rgba(1, .13, .08, .05, u * cut); c.set_source(g); c.fill()
            c.move_to(-CAV[0] + .4, 2.6); c.curve_to(-6, 8.2, 6, 8.2, CAV[0] - .4, 2.6); c.curve_to(5, 5.6, -5, 5.6, -CAV[0] + .4, 2.6); rgb(c, '#6e4c32', u * cut); c.fill()
            r = random.Random(4)
            for _ in range(46): a_ = r.uniform(0, 2 * PI); ell(c, math.cos(a_) * (CAV[0] + .7), 1 + math.sin(a_) * (CAV[1] + .65), .32, .32); rgb(c, '#d8b88a', .9 * u * cut); c.fill()
        if door: ell(c, DOOR[0] - x - .6, DOOR[1] - y, 1.6, 2.3); rgb(c, '#170d07', u); c.fill()
    c.restore(); c.new_path()


def nest_front(c, x, y, t, build=1, burst=0, sc=1):
    """a few sticks in front of the cavity, so birds inside sit IN the nest"""
    if build < .7 or burst > .1: return
    c.save(); c.translate(x, y); c.scale(sc, sc); r = random.Random(31); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(34): a_ = r.uniform(.35, PI - .35); px, py = math.cos(a_) * (CAV[0] + .2), 1 + math.sin(a_) * (CAV[1] + .2); rot = r.uniform(-.6, .6); l_ = r.uniform(2.4, 4); rgb(c, r.choice(['#6b4527', '#8c6040', '#58381f'])); c.set_line_width(.45); c.move_to(px - l_ / 2 * math.cos(rot), py - l_ / 2 * math.sin(rot)); c.line_to(px + l_ / 2 * math.cos(rot), py + l_ / 2 * math.sin(rot)); c.stroke()
    c.restore(); c.new_path()


def mini_nest(c, x, y, s, wrecked=0, egg_=1, red=0):
    """icon for the experiment board"""
    c.save(); c.translate(x, y); c.scale(s, s)
    if wrecked < .5:
        ell(c, 0, 0, 2.2, 1.8); rgb(c, '#6b4527'); c.fill(); ell(c, 0, .3, 1.3, 1); rgb(c, '#2a170c'); c.fill()
        r = random.Random(int(x * 7 + y)); c.set_line_width(.18); rgb(c, '#8c6040')
        for _ in range(7): a_ = r.uniform(0, 2 * PI); c.move_to(math.cos(a_) * 1.8, math.sin(a_) * 1.4); c.line_to(math.cos(a_ + .6) * 2.3, math.sin(a_ + .6) * 1.8); c.stroke()
        if egg_ > .05: ell(c, .2, .5, .5 * egg_, .62 * egg_); rgb(c, '#b7d8c4'); c.fill()
    else:
        r = random.Random(int(x * 7 + y)); c.set_line_width(.24)
        for _ in range(9): a_ = r.uniform(0, 2 * PI); d = r.uniform(.5, 2.6); rgb(c, '#6b4527'); c.move_to(math.cos(a_) * d, math.sin(a_) * d * .5 + 1); c.line_to(math.cos(a_) * d + r.uniform(-1.2, 1.2), math.sin(a_) * d * .5 + 1 + r.uniform(-.6, .6)); c.stroke()
        ell(c, -.4, 1.1, .5, .3); rgb(c, '#9fd2c4'); c.fill(); rgb(c, '#e3221c', .9); c.set_line_width(.32); c.move_to(-1.4, -1.2); c.line_to(1.4, 1.2); c.move_to(1.4, -1.2); c.line_to(-1.4, 1.2); c.stroke()
    c.restore(); c.new_path()


def feathers(c, t, t0, x, y, n=10, col=(1, 1, 1), seed=1, v=10):
    if t < t0 or t > t0 + 1.6: return
    r = random.Random(seed); u = t - t0
    for i in range(n):
        vx, vy = r.uniform(-v, v), -r.uniform(2, v); px = x + vx * u + math.sin(u * 5 + i) * 1.2; py = y + vy * u + 7 * u * u; a = 1 - E((u - 1.1) / .5)
        c.save(); c.translate(px, py); c.rotate(u * 3 + i); ell(c, 0, 0, .9, .3); rgb(c, col if i % 2 else (.1, .1, .12), a); c.fill(); c.restore()


def ground(c, box):
    x0, y0, x1, y1 = box
    if y1 < 0: return
    c.rectangle(x0, -.5, x1 - x0, y1 + 1); grad(c, 0, 40, [(0, '#b9a26a', 1), (1, '#8c7444', 1)]); c.fill()
    r = random.Random(2)
    for _ in range(160):
        px, py = r.uniform(-220, 260), r.uniform(.5, 60)
        if x0 - 3 < px < x1 + 3: ell(c, px, py, r.uniform(.6, 2.2), r.uniform(.3, .9)); rgb(c, r.choice(['#a68f58', '#cdb980', '#7d6a3d']), .7); c.fill()


def glow(c, x, y, r, a=.35, col=(1, .78, .45)):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); ell(c, x, y, r, r); c.fill()


def ring(c, x, y, r, a, col='#ffd23c'):
    if a <= .02: return
    rgb(c, col, a); c.set_line_width(.5); c.new_sub_path(); c.arc(x, y, r, 0, 2 * PI); c.stroke()


def big(c, x, y, text, a=1, col='#ffffff', s=1):
    """large flat word in the sky (cairo, so it moves with the world)"""
    if a <= .02: return
    c.save(); c.select_font_face('Montserrat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(7 * s); e = c.text_extents(text); c.move_to(x - e[2] / 2 - e[0], y); c.text_path(text)
    rgb(c, (.06, .05, .06), .9 * a); c.set_line_width(1.4 * s); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); rgb(c, col, a); c.fill(); c.restore()


def flash(c, box, a, col=(1, 1, 1)):
    if a <= .01: return
    x0, y0, x1, y1 = box; c.rectangle(x0, y0, x1 - x0, y1 - y0); rgb(c, col, a); c.fill()


def pulse(t, t0, up=.25, hold=.15, down=.4):
    return E((t - t0) / up) * (1 - E((t - t0 - up - hold) / down))


def branch(c, x0, y0, x1, y1, w=1.6):
    c.set_line_cap(cairo.LINE_CAP_ROUND); rgb(c, '#4e3424'); c.set_line_width(w); c.move_to(x0, y0); c.curve_to(L(x0, x1, .4), y0 - 1.5, L(x0, x1, .7), y1 + 1, x1, y1); c.stroke()
    rgb(c, '#6e4c34'); c.set_line_width(w * .35); c.move_to(x0, y0 - w * .2); c.curve_to(L(x0, x1, .4), y0 - 1.5 - w * .2, L(x0, x1, .7), y1 + 1 - w * .2, x1, y1 - w * .2); c.stroke()
    ell(c, L(x0, x1, .6), L(y0, y1, .6) - 1.4, 1.6, 1.0, -.4); rgb(c, '#5f9a4c'); c.fill()


def perches(c):
    branch(c, 2, -50, PERCH[0] + 4.5, PERCH[1] + .55, 1.5); branch(c, CT[0] - 2, -40, CPERCH[0] + 4, CPERCH[1] + .55, 1.4)


def world(): return World([], [], [], seed=8)


def board(c, t, x0, y0, T, a=1):
    """vertical experiment board for Shorts: T = dict(on, out, left_in, three, sixteen, half) times"""
    if a <= .01: return
    c.push_group(); _r = random.Random(5); WL = sorted(_r.sample(range(29), 16)); WR = sorted(_r.sample(range(28), 3))
    G = ((0, 29, WL, 'EGG TAKEN OUT', T['out'], T['sixteen'], '16 of 29', '#ff5a4f', x0 - 19), (1, 28, WR, 'EGG LEFT IN', T['left'], T['three'], '3 of 28', '#7ddb5a', x0 + 19))
    for side, n_, W_, lab, tl, tw, cnt, col, gx in G:
        gy = y0
        for i in range(n_):
            x, y = gx - 13.5 + (i % 6) * 5.4, gy + (i // 6) * 5.2; t1 = T['on'] + i * .02 + side * .3; on = E((t - t1) / .3)
            if on < .01: continue
            eg = 1 if side else 1 - E((t - T['took'] - i * .03) / .25); wr = 1 if i in W_ and t > tw + W_.index(i) * .08 else 0
            mini_nest(c, x, y, 1.15 * on, wrecked=wr, egg_=eg)
        big(c, gx, gy - 6, lab, E((t - tl) / .4), '#ffffff', .44); big(c, gx, gy + 36, cnt, E((t - tw) / .3), col, .8)
    c.pop_group_to_source(); c.paint_with_alpha(a)


def draw_set(c, S, t, box, st):
    """the whole tree set from a state dict (used by the Shorts):
    build, burst, shake, eggs (0..5), cegg (bool), cglow, cuck (chick scale or 0), cgape, mch (magpie chick alpha), mdroop,
    mag: (x, y, face, pose, kw) or None, cu: (x, y, face, pose, kw) or None, sit_m, sit_c, thrown: (t0) or None"""
    g = st.get; S.world.back(c, ((box[0] + box[2]) / 2, 0, 1), 'day', t, box); ground(c, box)
    tree(c, CT[0], 0, CT[1], 22, t, seed=3); tree(c, 0, 0, -62, 30, t, seed=1)
    b, bu = g('build', 1), g('burst', 0); nest(c, *N, t, build=b, burst=bu, shake=g('shake', 0))
    if b > .6 and bu < .05:
        if not g('mch', 0) and not g('cuck', 0):
            for i, (x, y) in enumerate(EGGS[:g('eggs', 5)]): egg(c, x, y)
        if g('cegg'): egg(c, *CEGG, 1, -.1, 'c', glow_=g('cglow', 0)); ring(c, CEGG[0], CEGG[1], 2.4 + .3 * math.sin(t * 6), g('cring', 0))
        if g('mch', 0):
            for j, x in enumerate((-4.6, -1.6, 5.8)): chick(c, x, -59.6, t + j, .62, 'm', gape=g('mgape', .6) * (1 - g('mdroop', 0)) * (.6 + .4 * math.sin(t * 6 + j)), droop=g('mdroop', 0), a=g('mch'))
        if g('cuck', 0): chick(c, 2.0, -59.4, t, g('cuck'), 'c', gape=g('cgape', .8) * (.7 + .3 * math.sin(t * 7)))
        if g('sit_m'): magpie(c, -1.5, -59.3, t, .95, 1, 'sit', peck=g('mpeck', 0))
        if g('sit_c'): cuckoo(c, 6.5, -59.6, t, .9, -1, 'sit', crest=1, mean=.6)
    nest_front(c, *N, t, build=b, burst=bu)
    tree(c, 0, 0, -62, 30, t, seed=1, back=False, hole=(N[0], N[1], NR[0] + 2.5, NR[1] + 2.5)); tree(c, CT[0], 0, CT[1], 22, t, seed=3, back=False); perches(c)
    if g('mag'): x, y, f, p, kw = g('mag'); magpie(c, x, y, t, 1, f, p, **kw)
    if g('cu'): x, y, f, p, kw = g('cu'); cuckoo(c, x, y, t, 1, f, p, **kw)
    if g('thrown') is not None:
        u = t - g('thrown'); x = PERCH[0] + 4 + 9 * u; y = PERCH[1] - 5.5 - 14 * u + 28 * u * u
        if 0 <= u and y < -.6: egg(c, x, y, 1, u * 9, 'c')


def fly(t, t0, t1, A, B, lift=8):
    u = E(min(1, max(0, (t - t0) / max(1e-3, t1 - t0)))); return L(A[0], B[0], u), L(A[1], B[1], u) - lift * math.sin(PI * u)


def seg(t, t0, t1): return min(1, max(0, (t - t0) / max(1e-3, t1 - t0)))


def camtrack(K, n):
    K = sorted(K, key=lambda k: k[0]); return [track([(k[0], k[1]) for k in K], n, .3), track([(k[0], k[2]) for k in K], n, .3), np.exp(track([(k[0], math.log(k[3])) for k in K], n, .34))]
