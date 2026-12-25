#!/usr/bin/env python3
"""Living-nature engine: the look of NOWMATION only (owner 2026-12-24, his reference: a flat-vector wildlife story cut open above and below the ground).
Everything is drawn by code: sky, trees, swaying grass, soil with tunnels, animals with a bending spine, one flying camera.
    python3 nature.py stories/mole.py out [--fmt 9x16|16x9] [--preview] [--stills auto|1.0,4.2]
World units: 100 = screen width (9:16) at zoom 1; y = 0 is the ground, y > 0 is below it. A story file = Python: META, SCENES (each "say" + draw(c, S, t))."""
import argparse, importlib.util, json, math, os, random, sys
try: import cairo
except ImportError: import cairocffi as cairo
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT, os.path.join(ROOT, 'collage')]
PI = math.pi; FPS = 60
E = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, u)))
L = lambda a, b, u: a + (b - a) * u
hexc = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
mix = lambda a, b, u: tuple(L(x, y, u) for x, y in zip(a, b))
def rgb(c, h, a=1): c.set_source_rgba(*(hexc(h) if isinstance(h, str) else h), a)
def grad(c, y0, y1, stops, x0=0, x1=0):
    g = cairo.LinearGradient(x0, y0, x1, y1); [g.add_color_stop_rgba(p, *(hexc(h) if isinstance(h, str) else h), a) for p, h, a in stops]; c.set_source(g)
def ell(c, x, y, rx, ry, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * PI); c.restore()


def spline(P, n=10):
    """smooth line through the points"""
    P = [P[0]] + list(P) + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        a, b, d, e = P[i - 1:i + 3]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3) for j in (0, 1)))
    return out + [tuple(P[-2])]


class Path:
    """a tunnel or a route: position at a distance"""
    def __init__(s, P):
        s.p = spline(P, 24); s.d = [0]
        for a, b in zip(s.p, s.p[1:]): s.d.append(s.d[-1] + math.dist(a, b))
        s.len = s.d[-1]
    def at(s, x):
        import bisect
        if x <= 0: a, b = s.p[0], s.p[1]; k = x / max(1e-6, math.dist(a, b)); return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        if x >= s.len: a, b = s.p[-2], s.p[-1]; k = 1 + (x - s.len) / max(1e-6, math.dist(a, b)); return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        i = bisect.bisect_right(s.d, x) - 1; k = (x - s.d[i]) / max(1e-6, s.d[i + 1] - s.d[i]); a, b = s.p[i], s.p[i + 1]; return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k


def outline(c, P, R, k0=1.0, k1=1.0):
    """closed skin around a spine; k0/k1 = share of the radius on the two sides"""
    n = len(P); A, B = [], []
    for i in range(n):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; d = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; A.append((P[i][0] - nx * R[i] * k0, P[i][1] - ny * R[i] * k0)); B.append((P[i][0] + nx * R[i] * k1, P[i][1] + ny * R[i] * k1))
    c.new_path(); c.move_to(*A[0]); [c.line_to(*q) for q in A[1:]]; [c.line_to(*q) for q in B[::-1]]; c.close_path(); return A, B


def radii(prof, n):
    return [float(np.interp(i / (n - 1), [p for p, _ in prof], [r for _, r in prof])) for i in range(n)]


def body(c, P, prof, col, belly=None, side=1, dark=.35, light=.22, fur=0, seed=1):
    """spine skin with belly, light from above and soft shadow below; side = +1 when the belly lies to the right of the walking direction"""
    P = spline(P, 8); R = radii(prof, len(P)); R = [float(x) for x in np.convolve(np.pad(R, 3, 'edge'), np.ones(7) / 7, 'valid')]; R[0] *= .5; w = max(R)
    c.save(); outline(c, P, R); rgb(c, col); c.fill_preserve(); c.clip()
    top = -side
    def band(k0, k1, colr, a):
        Q = []
        for s_ in ((k0, k1)):
            q = []
            for i in range(len(P)):
                u, v = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = math.dist(u, v) or 1; nx, ny = -(v[1] - u[1]) / d, (v[0] - u[0]) / d; q.append((P[i][0] + nx * R[i] * s_ * side, P[i][1] + ny * R[i] * s_ * side))
            Q.append(q)
        c.new_path(); c.move_to(*Q[0][0]); [c.line_to(*z) for z in Q[0][1:]]; [c.line_to(*z) for z in Q[1][::-1]]; c.close_path(); rgb(c, colr, a); c.fill()
    if belly: band(.32, 1.4, belly, 1)
    for j in range(5): band(.45 + j * .13, 1.5, (0, 0, 0), dark * .2)
    for j in range(5): band(-1.5, -.35 - j * .13, (1, 1, 1), light * .2)
    if fur:
        r = random.Random(seed); c.set_line_width(w * .035); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(fur):
            i = r.randrange(1, len(P) - 1); u, v = P[i - 1], P[i + 1]; d = math.dist(u, v) or 1; tx, ty = (v[0] - u[0]) / d, (v[1] - u[1]) / d; o = r.uniform(-.85, .85); x, y = P[i][0] - ty * R[i] * o, P[i][1] + tx * R[i] * o; l_ = w * r.uniform(.12, .26); rgb(c, (1, 1, 1) if o * side < .1 else (0, 0, 0), r.uniform(.05, .13)); c.move_to(x, y); c.line_to(x - tx * l_, y - ty * l_ + l_ * .25); c.stroke()
    c.restore(); return P, R


def eye(c, x, y, r, col='#17110f', look=(0, 0), blink=0):
    if blink > .5: rgb(c, col); c.set_line_width(r * .5); c.arc(x, y - r * .4, r, .3, PI - .3); c.stroke(); return
    ell(c, x, y, r, r); rgb(c, col); c.fill(); ell(c, x - r * .3 + look[0] * r, y - r * .35 + look[1] * r, r * .34, r * .34); rgb(c, (1, 1, 1)); c.fill(); ell(c, x + r * .3, y + r * .35, r * .16, r * .16); rgb(c, (1, 1, 1), .5); c.fill()


def frame_of(P):
    a, b = P[-3], P[-1]; return P[-1], math.atan2(b[1] - a[1], b[0] - a[0])


# ---------------- animals. pts = spine from tail to nose; flip = belly side ----------------
def paw(c, x, y, rot, s=1, col='#f0a79d', claws=5):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); rgb(c, '#fbeee0')
    for i in range(claws): a = -.75 + i * 1.5 / max(1, claws - 1); c.save(); c.rotate(a); c.move_to(2.2, -.38); c.curve_to(3.8, -.4, 4.6, -.1, 4.9, .15); c.curve_to(4, .4, 3, .45, 2.2, .38); c.close_path(); c.fill(); c.restore()
    c.move_to(-1.8, -1.1); c.curve_to(.4, -2.4, 2.6, -2.3, 3.1, -1); c.curve_to(3.5, 0, 3.3, 1.4, 2.4, 1.9); c.curve_to(.8, 2.4, -1, 1.7, -1.8, 1.1); c.close_path(); rgb(c, col); c.fill_preserve(); c.save(); c.clip(); ell(c, .6, 1.9, 3.4, 1.4); rgb(c, '#c9736d', .55); c.fill(); c.restore(); c.new_path(); c.restore()


def mole(c, pts, t, walk=0, mouth=0, s=1, sniff=1, side=1, blink=0):
    n_, ang = frame_of(spline(pts, 6)); far = .8
    q = spline(pts, 8); m = len(q); j = int(m * .72); sx, sy = q[j]; h = int(m * .2); hx, hy = q[h]; dn = ang + side * PI / 2; ph = walk * 2 * PI
    for (x, y, sc, pp, cl) in ((sx, sy, .85, PI, 5),): paw(c, x + math.cos(dn) * 3.6 * s + math.cos(ang) * 2.4 * math.sin(ph + pp) * s, y + math.sin(dn) * 3.6 * s + math.sin(ang) * 2.4 * math.sin(ph + pp) * s, ang + side * .55 + .4 * math.sin(ph + pp), s * sc, '#c98580', cl)
    tl = q[0]; ta = math.atan2(q[0][1] - q[4][1], q[0][0] - q[4][0]); c.set_line_cap(cairo.LINE_CAP_ROUND); rgb(c, '#6e5560'); c.set_line_width(1.1 * s); c.move_to(*q[1]); c.curve_to(tl[0] + math.cos(ta) * 2 * s, tl[1] + math.sin(ta) * 2 * s, tl[0] + math.cos(ta + .3) * 4 * s, tl[1] + math.sin(ta + .3) * 4 * s, tl[0] + math.cos(ta + .5 + .15 * math.sin(t * 3)) * 5.5 * s, tl[1] + math.sin(ta + .5) * 5.5 * s); c.stroke()
    paw(c, hx + math.cos(dn) * 4 * s + math.cos(ang) * 1.6 * math.sin(ph + 1) * s, hy + math.sin(dn) * 4 * s, ang + side * .15, s * .5, '#e39a91', 4)
    body(c, pts, [(0, 2.2 * s), (.1, 4.4 * s), (.3, 5.5 * s), (.55, 5.4 * s), (.74, 4.5 * s), (.86, 2.9 * s), (.95, 1.3 * s), (1, .8 * s)], '#474552', None, side, .5, .3, 170, 4)
    # snout
    c.save(); c.translate(*n_); c.rotate(ang); c.scale(s, s * side); sn = .35 * math.sin(t * 13) * sniff
    if mouth > .05: c.save(); c.rotate(.5 * mouth); c.move_to(-5, 1.2); c.curve_to(-3, 2.6, -1, 2.2, -.2, 1.5); c.line_to(-4, .4); c.close_path(); rgb(c, '#d77a78'); c.fill(); rgb(c, (1, 1, 1)); [(c.move_to(-1 - i, 1.35), c.line_to(-1.3 - i, .6), c.line_to(-1.6 - i, 1.4), c.fill()) for i in range(3)]; c.restore()
    c.move_to(-3.4, -1.7); c.curve_to(-1.6, -1.9, .4, -1.5 + sn, 1.5, -.8 + sn); c.curve_to(2.2, -.2 + sn, 1.9, .8 + sn, 1, 1.05 + sn); c.curve_to(-.6, 1.4, -2, 1.5, -3.2, 1.6); c.curve_to(-2.4, .6, -2.6, -.8, -3.4, -1.7); rgb(c, '#f2a9a0'); c.fill(); ell(c, 1.5, -.1 + sn, .75, .95); rgb(c, '#e07f80'); c.fill(); ell(c, 1.2, -.5 + sn, .3, .22); rgb(c, (1, 1, 1), .7); c.fill()
    rgb(c, '#d9d3d8', .75); c.set_line_width(.13)
    for i in range(4): a = -.5 + i * .33; c.move_to(-1.4, .1 + i * .25); c.curve_to(-1.2, a * 3, -.6, a * 6, .4 + .4 * math.sin(t * 9 + i), a * 9); c.stroke()
    eye(c, -4.7, -1.7, .62, blink=blink); c.restore()
    paw(c, sx + math.cos(dn) * 3.9 * s + math.cos(ang) * 2.8 * math.sin(ph) * s, sy + math.sin(dn) * 3.9 * s + math.sin(ang) * 2.8 * math.sin(ph) * s, ang + side * .5 + .45 * math.sin(ph), s * 1.05)
    c.new_path()


def worm(c, x, y, L_, t, rot=0, wig=1, r=1.05, seed=0, col='#dd8a80', limp=0):
    n = 9; P = [((i / (n - 1) - .5) * L_, math.sin(i * .95 + t * 3.2 * wig + seed) * L_ * (.1 * wig + .035) + limp * ((i / (n - 1) - .5) * 2) ** 2 * L_ * .35) for i in range(n)]
    c.save(); c.translate(x, y); c.rotate(rot); q, R = body(c, P, [(0, r * .4), (.08, r * .9), (.5, r), (.92, r * .8), (1, r * .3)], col, None, 1, .45, .45)
    m = len(q); c.set_line_width(r * .11); rgb(c, '#a4504f', .4)
    for i in range(2, m - 2, 2): a, b = q[i - 1], q[i + 1]; d = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; c.move_to(q[i][0] - nx * R[i] * .85, q[i][1] - ny * R[i] * .85); c.line_to(q[i][0] + nx * R[i] * .85, q[i][1] + ny * R[i] * .85); c.stroke()
    k = int(m * .66); outline(c, q[k:k + 8], [R[i] * 1.12 for i in range(k, k + 8)]); rgb(c, '#f0b3a4', .95); c.fill(); c.restore()


def leg(c, x, y, a, ph, len_, w, col, foot):
    """two-bone running leg"""
    s = math.sin(ph); u = a + PI / 2 - .55 * s; k = u + .75 * max(0, math.cos(ph)) + .25; x1, y1 = x + math.cos(u) * len_ * .5, y + math.sin(u) * len_ * .5; x2, y2 = x1 + math.cos(k) * len_ * .55, y1 + math.sin(k) * len_ * .55
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); rgb(c, col); c.set_line_width(w * 1.35); c.move_to(x, y); c.line_to(x1, y1); c.stroke(); c.set_line_width(w); c.move_to(x1, y1); c.line_to(x2, y2); c.stroke(); rgb(c, foot); c.set_line_width(w * .9); c.move_to(x2, y2); c.line_to(x2 + math.cos(a) * w * .8, y2 + math.sin(a) * w * .3); c.stroke()


def weasel(c, pts, t, run=0, s=1, side=1, mouth=0, look=0, legs=None):
    q = spline(pts, 8); m = len(q); n_, ang = frame_of(q); ph = run * 2 * PI
    A = lambda i: math.atan2(q[min(m - 1, i + 2)][1] - q[max(0, i - 2)][1], q[min(m - 1, i + 2)][0] - q[max(0, i - 2)][0])
    hi, fi = int(m * .36), int(m * .74)
    def lg(i, p, col, ft):
        a = A(i); c.save(); c.translate(*q[i]); c.rotate(a); c.scale(1, side); leg(c, 0, 1 * s, 0, p, (6 if legs is None else legs) * s, 1.15 * s, col, ft); c.restore()
    lg(hi - 1, ph + .7, '#7d431d', '#6a3614'); lg(fi + 1, ph + PI + .7, '#7d431d', '#6a3614')
    body(c, pts, [(0, .5 * s), (.1, 1 * s), (.24, 1.2 * s), (.3, 2.3 * s), (.4, 3 * s), (.55, 2.6 * s), (.72, 2.8 * s), (.82, 2.2 * s), (.9, 2.2 * s), (1, 2 * s)], '#b4672c', '#f6e6c8', side, .3, .3, 150, 6)
    lg(hi, ph, '#a65c25', '#7d431d'); lg(fi, ph + PI, '#a65c25', '#7d431d')
    c.save(); c.translate(*n_); c.rotate(ang + look); c.scale(s, s * side)
    for ex, k in ((-1.4, .8), (-.2, 1)): ell(c, ex, -2.3, 1.15 * k, 1.25 * k); rgb(c, '#9a5522'); c.fill(); ell(c, ex + .1, -2.2, .65 * k, .75 * k); rgb(c, '#e7a08c'); c.fill()
    if mouth > .05: c.save(); c.translate(2, 1.1); c.rotate(.55 * mouth); c.move_to(-1.5, 0); c.curve_to(0, 1.6, 2.6, 1.3, 3.3, .2); c.line_to(0, -.4); c.close_path(); rgb(c, '#f1dfc0'); c.fill(); rgb(c, '#b94a4a'); c.move_to(-.6, -.1); c.line_to(2.8, .1); c.line_to(0, .9); c.fill(); c.restore()
    c.move_to(-2.8, 1.6); c.curve_to(-3.4, -1.6, -1.2, -2.9, 1, -2.6); c.curve_to(3.2, -2.3, 5.4, -1, 6, 0); c.curve_to(6.1, .9, 5, 1.3, 4, 1.4); c.curve_to(2, 2.3, -.8, 2.8, -2.8, 1.6); rgb(c, '#bd6f31'); c.fill_preserve(); c.save(); c.clip(); c.move_to(-3, 1); c.curve_to(0, .8, 3, .4, 6.4, .5); c.line_to(6, 4); c.line_to(-3, 4); c.close_path(); rgb(c, '#fbeed4'); c.fill(); ell(c, .5, -3, 4, 1.4); rgb(c, (1, 1, 1), .16); c.fill(); c.restore(); c.new_path()
    if mouth > .05: rgb(c, (1, 1, 1)); [(c.move_to(3.4 + i * .8, 1.1), c.line_to(3.6 + i * .8, 2.1), c.line_to(3.9 + i * .8, 1), c.fill()) for i in (0, 1.4)]
    ell(c, 5.9, -.05, .62, .55); rgb(c, '#2a1714'); c.fill(); ell(c, 5.75, -.25, .2, .14); rgb(c, (1, 1, 1), .7); c.fill(); eye(c, 2.1, -.85, .72); rgb(c, (1, 1, 1), .6); c.set_line_width(.09)
    for i in range(3): c.move_to(4.6, .6 + i * .15); c.curve_to(5, 1 + i * .5, 4.8, 1.6 + i * .7, 4 - i * .3, 2.2 + i * .8); c.stroke()
    c.restore(); c.new_path()


def gull(c, x, y, t, s=1, face=-1, dance=0, peck=0, look=0):
    """herring gull standing at x, y (feet on the ground); dance = feet paddling"""
    c.save(); c.translate(x, y); c.scale(-face * -s, s); bob = -.5 * abs(math.sin(t * 22)) * dance; c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, lx in ((0, -1.2), (1, 1.4)):
        up = max(0, math.sin(t * 22 + i * PI)) * 1.9 * dance; rgb(c, '#e9a39a' if i else '#cf8880'); c.set_line_width(.75); c.move_to(lx, -8 + bob); c.line_to(lx - .5, -4 - up * .7); c.line_to(lx, -.5 - up); c.stroke(); c.move_to(lx - .4, -.7 - up); c.line_to(lx + 2.7, .1 - up); c.line_to(lx - .6, .35 - up); c.close_path(); c.fill()
    c.translate(0, bob); pk = E(peck); c.save(); c.translate(0, -8); c.rotate(.62 * pk)
    c.move_to(-14, .2); c.curve_to(-9, 1.6, -4, 2.6, 2, 2); c.curve_to(7, 1.2, 8.4, -2, 7.6, -6); c.curve_to(6, -9, 0, -8.6, -5, -5.6); c.curve_to(-9, -3.2, -12, -1.6, -14, .2); rgb(c, '#ffffff'); c.fill_preserve(); c.save(); c.clip(); ell(c, 0, 3.2, 12, 3.4); rgb(c, '#b9c6d6', .7); c.fill(); c.restore(); c.new_path()
    c.move_to(5, -5.6); c.curve_to(1, -7.6, -5, -5.8, -9, -3); c.curve_to(-12, -1.2, -15, -.6, -18, -.4); c.curve_to(-13, 1.2, -6, 1.4, 0, -.2); c.curve_to(3.4, -1.2, 5.4, -3, 5, -5.6); rgb(c, '#9fb0c4'); c.fill(); c.move_to(-9.4, -2.7); c.curve_to(-12, -1.3, -15, -.6, -18.4, -.4); c.curve_to(-15, .8, -12, .9, -9, .6); c.close_path(); rgb(c, '#20242c'); c.fill()
    for i in range(3): ell(c, -11.5 - i * 2, -.4 + i * .1, .5, .4); rgb(c, (1, 1, 1)); c.fill()
    c.save(); c.translate(6, -6.4); c.rotate(.9 * pk + look); c.move_to(-3.6, 3.4); c.curve_to(-3, -1, -2, -5, .2, -7.4); c.line_to(4.2, -4.4); c.curve_to(3.6, -1, 2.6, 1.4, 2, 4); c.close_path(); rgb(c, '#ffffff'); c.fill(); ell(c, 2.1, -7, 3.4, 3); c.fill(); g = .55 * E(peck - .6)
    c.move_to(4.7, -8); c.curve_to(7.5, -8.2, 9.8, -7.4, 10.4, -5.7); c.curve_to(9.6, -5.9, 8, -6.2, 5, -6.4); c.close_path(); rgb(c, '#f5b82e'); c.fill(); c.move_to(4.9, -6.4); c.line_to(9.6, -5.7 + g); c.curve_to(8.6, -5 + g, 6.4, -5.2 + g, 4.8, -5.7); c.close_path(); rgb(c, '#dd9c1e'); c.fill(); ell(c, 8.3, -5.6 + g * .8, .7, .45); rgb(c, '#d8382c'); c.fill()
    ell(c, 3.1, -7.6, .85, .85); rgb(c, '#f3d04a'); c.fill(); ell(c, 3.2, -7.6, .45, .45); rgb(c, '#1b1512'); c.fill(); ell(c, 3.05, -7.8, .15, .15); rgb(c, (1, 1, 1)); c.fill(); rgb(c, '#3a3f49', .8); c.set_line_width(.28); c.move_to(2.1, -8.6); c.line_to(4.1, -8.1); c.stroke(); c.restore(); c.restore(); c.restore(); c.new_path()


# ---------------- world ----------------
TOD = {'day': dict(sky=('#5aa7dd', '#cfeaf0'), tree=('#a9cfae', '#6fa67c', '#3f7a52'), field=('#a9cf6a', '#5f9a3c'), blade=('#2f6b2a', '#4f9a35', '#86c24a'), tint=None, sun=('#fff6d2', .95)),
       'dusk': dict(sky=('#f0a45e', '#fbdcae'), tree=('#c4a778', '#7f8a56', '#4b6539'), field=('#bdb35a', '#6c8a36'), blade=('#3b5f24', '#66872c', '#a5a744'), tint=((.98, .55, .2), .12), sun=('#fff0c0', 1)),
       'night': dict(sky=('#0e1a44', '#31508a'), tree=('#2b4670', '#213c5c', '#16304a'), field=('#3f7268', '#24544c'), blade=('#123230', '#1d4a3c', '#2f6a50'), tint=((.04, .09, .34), .27), sun=('#e6eeff', .9))}


class World:
    def __init__(s, tunnels, chambers, hill=(), seed=5):
        s.T = tunnels; s.C = chambers; s.hill = hill; r = random.Random(seed); s.r = r
        s.stones = [(r.uniform(-160, 260), r.uniform(9, 190), r.uniform(.8, 3.2), r.uniform(.55, .85), r.uniform(-.6, .6), r.choice(['#a08a72', '#8d7660', '#b39d84'])) for _ in range(190)]
        s.dots = [(r.uniform(-160, 260), r.uniform(4, 200), r.uniform(.12, .5), r.random()) for _ in range(1500)]
        s.tufts = sorted([(r.uniform(-200, 300), r.random() ** 1.3, r.uniform(.8, 1.5), r.random()) for _ in range(1100)], key=lambda q: q[1])
        s.blades = [(i * .62 - 170 + r.uniform(-.3, .3), r.uniform(3.2, 8.2), r.uniform(-1.6, 1.6), r.randrange(3), r.uniform(0, 6)) for i in range(760)]
        s.trees = [[(r.uniform(-200, 300), r.uniform(5, 11) * k, r.uniform(.8, 1.25)) for _ in range(n)] for n, k in ((80, 1.25), (66, 1), (50, .8))]
        s.roots = [(r.uniform(-150, 250), r.uniform(8, 22), r.uniform(-6, 6), r.uniform(.25, .6)) for _ in range(90)]
        def inside(x, y, m): return any(min(math.dist((x, y), q) for q in T.p[::4]) < w / 2 + m for T, w in s.T) or any(((x - a) / (rx + m)) ** 2 + ((y - b) / (ry + m)) ** 2 < 1 for a, b, rx, ry in s.C)
        s.stones = [q for q in s.stones if not inside(q[0], q[1], q[2] + 1.5)]; s.roots = [q for q in s.roots if not inside(q[0], q[1] * .7, 2)]

    def back(s, c, cam, tod, t, box):
        T = TOD[tod]; x0, y0, x1, y1 = box; hz = -58; c.rectangle(x0, y0, x1 - x0, 5 - y0); grad(c, -170, hz, [(0, T['sky'][0], 1), (1, T['sky'][1], 1)]); c.fill(); px = cam[0]
        sx, sy = px * .97 + (16 if tod == 'night' else -18), -112 if tod != 'dusk' else -72; g = cairo.RadialGradient(sx, sy, 0, sx, sy, 34); col = hexc(T['sun'][0]); g.add_color_stop_rgba(0, *col, .55); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.rectangle(x0, y0, x1 - x0, -y0); c.fill(); ell(c, sx, sy, 5.4, 5.4); rgb(c, T['sun'][0], T['sun'][1]); c.fill()
        if tod == 'night':
            r = random.Random(3); [(ell(c, px * .97 + r.uniform(-90, 90), r.uniform(-165, -66), .2 + .25 * r.random(), .2 + .25 * r.random()), rgb(c, (1, 1, 1), .35 + .4 * abs(math.sin(t * .8 + i))), c.fill()) for i in range(70)]; ell(c, sx + 1.5, sy - 1.2, 1.2, 1.2); rgb(c, '#b9c6e4', .6); c.fill()
        else:
            for i, (cx, cy, k) in enumerate(((-30, -126, 1), (34, -98, .75), (90, -128, 1.2), (-85, -92, .8))):
                X = px * .93 + cx + t * .5; rgb(c, (1, 1, 1), .8 if tod == 'day' else .45); [(ell(c, X + a * k, cy - b * k, e * k, e * .72 * k), c.fill()) for a, b, e in ((-9, 0, 5), (-3, 3, 7), (5, 2, 6), (11, 0, 4.4), (1, -.6, 8))]
        for i, (TR, par, base) in enumerate(zip(s.trees, (.8, .66, .5), (hz + 3, hz + 6, hz + 10))):
            col = hexc(T['tree'][i]); off = px * par; rgb(c, col)
            for x, h, w in TR:
                X = x * (1 - par * .3) + off
                if X < x0 - 20 or X > x1 + 20: continue
                rgb(c, col)
                for a, b, e in ((0, .62, .62), (-.5, .35, .5), (.5, .35, .5), (0, .2, .7)): ell(c, X + a * h * w, base - h * b, h * e * w, h * e); c.fill()
                g = cairo.LinearGradient(0, base - h * 1.2, 0, base); g.add_color_stop_rgba(0, 1, 1, 1, .1); g.add_color_stop_rgba(1, 0, 0, 0, .1); c.set_source(g); ell(c, X, base - h * .62, h * .62 * w, h * .62); c.fill()
            c.rectangle(x0, base - 1, x1 - x0, 14); rgb(c, col); c.fill()
        c.rectangle(x0, hz + 9, x1 - x0, 5 - hz - 9); grad(c, hz + 9, 0, [(0, T['field'][0], 1), (1, T['field'][1], 1)]); c.fill()
        for x, d, k, f in s.tufts:
            y = hz + 12 + d * (-hz - 13); z = .3 + 1.25 * d; X = x * (.5 + .5 * d) + px * (.5 - .5 * d) * .9
            if X < x0 - 4 or X > x1 + 4 or y > y1: continue
            sw = math.sin(t * 1.5 + x * .1) * .5 * z; rgb(c, T['blade'][1], .55)
            for a in (-1.1, -.4, .4, 1.1): c.move_to(X + a * .5 * z - .22 * z, y); c.curve_to(X + a * z, y - 2 * z * k, X + a * 1.6 * z + sw, y - 3 * z * k, X + a * 2 * z + sw, y - 4.2 * z * k); c.line_to(X + a * .5 * z + .22 * z, y); c.fill()
            if f > .8 and tod != 'night': ell(c, X, y - 4 * z * k, .55 * z, .5 * z); rgb(c, '#fff7e0' if f > .9 else '#ffd84d'); c.fill()

    def soil(s, c, tod, box):
        x0, y0, x1, y1 = box; T = TOD[tod]
        if y1 < -3: return
        def edge(y, amp, k): c.move_to(x0 - 2, y1 + 3); c.line_to(x0 - 2, y); n = 40; [c.line_to(L(x0 - 2, x1 + 2, i / n), y + amp * math.sin(L(x0, x1, i / n) * k) + amp * .5 * math.sin(L(x0, x1, i / n) * k * 2.3 + 1)) for i in range(n + 1)]; c.line_to(x1 + 2, y1 + 3); c.close_path()
        edge(0, .5, .12); grad(c, 0, 150, [(0, '#8a5230', 1), (.35, '#744226', 1), (1, '#472717', 1)]); c.fill()
        for y, a, col in ((34, 2.4, '#9c6238'), (70, 3, '#5f3620'), (112, 3, '#3f2214')):
            if y < y1: edge(y, a, .045); rgb(c, col, .34); c.fill()
        for x, y, r, k in s.dots:
            if x0 < x < x1 and y < y1: ell(c, x, y, r, r * .8); rgb(c, '#caa27a' if k > .5 else '#2b160c', .32); c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x, l_, b, w in s.roots:
            if x0 - 8 < x < x1 + 8: rgb(c, '#c79a6b', .5); c.set_line_width(w); c.move_to(x, 0); c.curve_to(x + b * .3, l_ * .4, x - b * .5, l_ * .6, x + b, l_); c.stroke(); c.set_line_width(w * .5); c.move_to(x + b * .05, l_ * .4); c.curve_to(x + 2, l_ * .5, x + 3, l_ * .6, x + 4, l_ * .75); c.stroke()
        for x, y, r, k, a, col in s.stones:
            if x0 - 5 < x < x1 + 5 and y < y1 + 4: ell(c, x + .3, y + .5, r, r * k, a); rgb(c, (0, 0, 0), .28); c.fill(); ell(c, x, y, r, r * k, a); rgb(c, col); c.fill(); ell(c, x - r * .22, y - r * k * .3, r * .55, r * k * .4, a); rgb(c, (1, 1, 1), .2); c.fill()
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        def run(w, colr, a=1, dy=0):
            rgb(c, colr, a)
            for P, wd in s.T: c.set_line_width(max(.1, wd + w)); c.move_to(P.p[0][0], P.p[0][1] + dy); [c.line_to(x, y + dy) for x, y in P.p[1:]]; c.stroke()
            for x, y, rx, ry in s.C: ell(c, x, y + dy, rx + w / 2, ry + w / 2); c.fill()
        run(3.4, '#4a2613'); run(1.3, '#a56a3e', .5, 1.0); run(0, '#21110b'); run(-2.6, '#2e180f', 1, -.4); run(-6, '#38200f' if tod != 'night' else '#2b1a18', .8, -.7)
        for hx, hs in s.hill:
            for i, (a, b, e) in enumerate(((0, 1.2, 7), (-5, .6, 4.6), (5, .6, 4.8), (-2, 3.6, 4.6), (2.6, 3.4, 4.2), (0, 5.4, 3))): ell(c, hx + a * hs, -b * hs, e * hs, e * .72 * hs); rgb(c, ('#7a4527', '#6d3c21', '#855031')[i % 3]); c.fill()
            r = random.Random(int(hx)); [(ell(c, hx + r.uniform(-8, 8) * hs, -r.uniform(0, 6) * hs, .7 * hs, .55 * hs), rgb(c, r.choice(['#5c321b', '#96603c'])), c.fill()) for _ in range(26)]

    def grass(s, c, tod, t, box, front=True, gap=()):
        T = TOD[tod]
        for x, h, b, k, ph in s.blades:
            if x < box[0] - 4 or x > box[2] + 4 or any(abs(x - g) < w for g, w in gap): continue
            sw = (math.sin(t * 1.7 + x * .09) * .9 + math.sin(t * 3.1 + ph) * .35) * h / 6; w = .42 + .05 * h; rgb(c, T['blade'][k]); c.move_to(x - w, .9); c.curve_to(x - w * .6, -h * .5, x + b * .5 + sw * .5, -h * .8, x + b + sw, -h); c.curve_to(x + b * .5 + sw * .5 + w, -h * .7, x + w, -h * .4, x + w, .9); c.close_path(); c.fill()


class Take:
    """one continuous film: story time in seconds, words found by (scene, word)"""
    def __init__(s, world, T, W, H): s.world, s.T_, s.W, s.H, s.T = world, T, W, H, 0
    def at(s, i, word=None, d=0):
        from collage import at_time
        a, dur, wb = s.T_[i]; return a + d + (at_time('@' + word, wb) if word else 0)
    def end(s, i): a, d, _ = s.T_[i]; return a + d


def track(K, n, sm=.4):
    """[(time, value), ...] -> smooth curve on every frame: no jerk at the start or the end of a move"""
    t = np.arange(-FPS * 2, n + FPS * 2) / FPS; v = np.interp(t, [k[0] for k in K], [k[1] for k in K]); r = int(sm * FPS * 3); g = np.exp(-(np.arange(-r, r + 1) / (sm * FPS)) ** 2 / 2); g /= g.sum(); v = np.convolve(np.pad(v, r, 'edge'), g, 'valid'); return v[FPS * 2:FPS * 2 + n]


class Shot:
    """what a scene function gets: time, words, world, format"""
    def __init__(s, w, words, dur, W, H, t): s.world, s.words, s.dur, s.W, s.H, s.T = w, words, dur, W, H, t
    def w(s, word, d=0):
        from collage import at_time
        return at_time('@' + word, s.words) + d


def begin(c, W, H, cam):
    k = (W / 100 if H > W else H / 100) * cam[2]; c.translate(W / 2, H * .46); c.scale(k, k); c.translate(-cam[0], -cam[1]); return (cam[0] - W / 2 / k, cam[1] - H * .46 / k, cam[0] + W / 2 / k, cam[1] + H * .54 / k)


def keys(t, K):
    """camera: [(time, x, y, zoom), ...] eased"""
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t < b[0]: u = E((t - a[0]) / (b[0] - a[0])); return L(a[1], b[1], u), L(a[2], b[2], u), math.exp(L(math.log(a[3]), math.log(b[3]), u))
    return K[-1][1:]


FONT = os.path.join(ROOT, 'fonts', 'Montserrat-Black.ttf')
def text_img(words, size, hot, W, sw=None):
    f = ImageFont.truetype(FONT, size); sp = f.getlength(' '); wd = [f.getlength(w) for w in words]; tot = sum(wd) + sp * (len(words) - 1)
    if tot > W * .88: return text_img(words, int(size * W * .87 / tot), hot, W, sw)
    im = Image.new('RGBA', (int(tot) + 50, int(size * 1.7))); d = ImageDraw.Draw(im); x = 25
    for w, l_ in zip(words, wd): k = ''.join(q for q in w.lower() if q.isalnum()); d.text((x, im.height / 2), w, font=f, fill=hot.get(k, (255, 255, 255)), anchor='lm', stroke_width=max(3, size // 11), stroke_fill=(16, 14, 16)); x += l_ + sp
    a = np.asarray(im).copy(); a[a[..., 3] == 0] = 0; return a


def tag(c, x, y, tx, ty, text, a=1, col='#ffd23c', s=1):
    """round label with a pointer"""
    c.save(); c.select_font_face('Montserrat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(4.6 * s); e = c.text_extents(text); w, h = e[2] + 5 * s, 7.6 * s; rgb(c, (.07, .06, .06), .88 * a); c.move_to(x - 1.2 * s, y); c.line_to(tx, ty); c.line_to(x + 1.2 * s, y); c.fill(); ell(c, tx, ty, .8 * s, .8 * s); rgb(c, col, a); c.fill(); r = h / 2; c.new_sub_path(); c.arc(x + w / 2 - r, y, r, -PI / 2, PI / 2); c.arc(x - w / 2 + r, y, r, PI / 2, 3 * PI / 2); c.close_path(); rgb(c, (.07, .06, .06), .88 * a); c.fill(); rgb(c, col, a); c.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]); c.show_text(text); c.restore()


def post(f, tod, VIG): f = (f.astype(np.uint16) * VIG >> 8).astype(np.uint8); return f


def render(M, out, fmt, preview, stills):
    import engine as EN
    from music import SR
    from collage import phrases, blend, produce
    W, H = (1080, 1920) if fmt == '9x16' else (1920, 1080); it = M.META; it['scenes'] = M.SCENES; lang = it['only']; tmp = out + '/tmp'; os.makedirs(tmp, exist_ok=True); T, pcms, hits, t = [], [], [], .1
    from collage import at_time
    for i, sc in enumerate(M.SCENES):
        pcm, wb = EN.voice(sc['say'], lang, f'{tmp}/v{i}.mp3', preview); d = (len(pcm) / SR if not preview else wb[-1][1]) + sc.get('hold', .1); T.append((t, d, wb)); pcms.append((t, pcm)); hits += [(t + at_time(w, wb), n, .7) for n, w in sc.get('sfx', [])]; t += d
    total = t + .5; world = M.world(); hot = {k: tuple(int(255 * q) for q in hexc(v)) for k, v in it.get('hot', {}).items()}; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * .72), (yy - H * .47) / (H * .62)); VIG = (256 * (1 - .5 * np.clip(r - .5, 0, 1) ** 1.4)).clip(0, 256).astype(np.uint16)[..., None]
    caps = [[(a, b, text_img(x.split(), int(H * (.045 if H > W else .07)), hot, W)) for a, b, x in phrases(wb, 3)] for _, _, wb in T]; print(fmt, len(T), 'scenes', round(total, 1), 's', flush=True)
    TK = Take(world, T, W, H); n_all = int(total * FPS); M.prepare(TK, n_all)
    def frame(tt):
        i = next((k for k, (a, d, _) in enumerate(T) if tt < a + d), len(T) - 1); lt = max(0, tt - T[i][0]); s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); TK.T = tt; M.take(c, TK, tt, min(n_all - 1, int(round(tt * FPS)))); s.flush(); f = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[..., 2::-1].copy(); f = (f.astype(np.uint16) * VIG >> 8).astype(np.uint8)
        q = next((q for q in caps[i] if q[0] <= lt <= q[1] + .3), None)
        if q: k = 1 + .12 * max(0, 1 - (lt - q[0]) / .12); blend(f, q[2], W / 2, H * (.7 if H > W else .88), 0, k)
        return f
    tf = os.path.join(HERE, 'stories', getattr(M, 'THUMB_FILE', '-'))
    if os.path.exists(tf): import shutil; shutil.copy(tf, f"{out}/{it['slug']}_{lang}_thumb.jpg")      # composed picture (thumb_gull.py)
    elif hasattr(M, 'THUMB'):                              # one moment of the film without captions + huge words
        tt, words, side = M.THUMB(TK); keep = list(caps); caps[:] = [[] for _ in caps]; f = np.ascontiguousarray(frame(tt)); caps[:] = keep; y = H * (.2 if W > H else .13); words = words[:3]        # at most three lines: the lower right corner belongs to YouTube (week/thumbguard.py)
        for w_ in words: key = ''.join(q for q in w_.lower() if q.isalnum()); im = text_img([w_.strip('*')], int(H * ((.2 if len(words) < 3 else .15) if W > H else .1)), {key: (255, 214, 0)} if w_.startswith('*') else {}, int(W * (.55 if W > H else 1))); blend(f, im, W * side if W > H else W / 2, y); y += im.shape[0] * .72
        Image.fromarray(f).resize((1280, 720) if W > H else (1080, 1920), Image.LANCZOS).save(f"{out}/{it['slug']}_{lang}_thumb.jpg", quality=93)
    if stills:
        ts = [a + d * u for a, d, _ in T for u in (.12, .5, .9)] if stills == 'auto' else [float(x) for x in stills.split(',')]
        for x in ts: Image.fromarray(frame(x)).save(f'{out}/still_{x:06.2f}.jpg', quality=90)
        return T
    hits += [(TK.at(*q[1:]), q[0], q[4] if len(q) > 4 else .7) for q in getattr(M, 'SOUNDS', [])]
    from multiprocessing import get_context
    global _FR; _FR = frame; cv2.setNumThreads(1)
    from framepool import frames
    with get_context('fork').Pool(os.cpu_count()) as pool:
        it_ = frames(pool, _one, n_all); produce(it, pcms, hits, total, lambda t: next(it_), W, H, out, lang, 7, tmp, FPS)
    return T


_FR = None
def _one(k): return _FR(k / FPS)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('item'); ap.add_argument('out'); ap.add_argument('--lang', default='en'); ap.add_argument('--fmt', default='9x16'); ap.add_argument('--preview', action='store_true'); ap.add_argument('--stills'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); sys.modules['nature'] = sys.modules['__main__']
    J = json.load(open(a.item)) if a.item.endswith('.json') else None; src = os.path.join(HERE, J['story']) if J else a.item      # the .json next to it is only the card for qc.py and studio_pick.py
    sp = importlib.util.spec_from_file_location('story', src); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); T = render(M, a.out, a.fmt, a.preview, a.stills)
    from collage import texts
    texts(dict(M.META, scenes=M.SCENES), a.out, M.META['only'], T, a.fmt == '16x9')
