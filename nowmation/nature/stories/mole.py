"""The mole's living pantry (sample 9:16, EN). Facts: mammal.org.uk (470 worms in one chamber, bite to the head segment), Wikipedia European mole (about half its weight a day), Landscape magazine (tunnels work as pitfall traps)."""
import math, random
from nature import *
META = dict(slug='mole_pantry', only='en', mood='tension', hot={'mole': '#ffd23c', 'alive': '#ff5a4f', 'bite': '#ff5a4f', 'worms': '#ffd23c', '470': '#ffd23c', 'half': '#ffd23c', 'trap': '#ff5a4f', 'fits': '#ff5a4f', 'fresh': '#7ddb5a'},
            post=dict(en=dict(title='This Mole Keeps 470 Worms Alive in Its Pantry', description='', hashtags='#nature #animals #mole #wildlife', question='')))
RUN = Path([(-170, 24), (-110, 30), (-60, 25), (-10, 31), (40, 27), (90, 32), (150, 27), (230, 31)]); DOWN = Path([(48, 28), (56, 38), (52, 50), (60, 64), (66, 74)]); UP = Path([(8, -2), (6, 8), (0, 18), (-8, 30)]); PC = (70, 82, 21, 14)
def world(): return World([(RUN, 13), (DOWN, 12.5), (UP, 12.5)], [PC], [(8, 1.0)])
def on(P, x, n=26, k=6, rev=False): return [P.at(x - n * (1 - i / (k - 1))) for i in range(k)]
def base(c, S, t, cam, tod, gap=((8, 8),)):
    c.save(); box = begin(c, S.W, S.H, cam); S.world.back(c, cam, tod, S.T, box); S.world.soil(c, tod, box); return box
def end(c, S, box, tod, gap=((8, 8),)):
    S.world.grass(c, tod, S.T, box, True, gap); q = TOD[tod]['tint']
    if q: c.rectangle(box[0], box[1], box[2] - box[0], box[3] - box[1]); c.set_source_rgba(*q[0], q[1]); c.fill()
    c.restore()
R_ = random.Random(8); HEAP = []
for lay in range(7):
    for i in range(12 - lay): HEAP.append((PC[0] - 15 + lay * 1.2 + i * 2.6 + R_.uniform(-.8, .8), PC[1] + 11.4 - lay * 2.0 - abs(i - 5.5 + lay / 2) * .12 * lay, R_.uniform(-.35, .35), R_.uniform(7, 10), R_.uniform(0, 6), R_.choice(['#dd8a80', '#cf7a72', '#e79a8d', '#c97068'])))
def heap(c, t, n, wig=.35):
    ell(c, PC[0], PC[1] + PC[3] * .94, PC[2] * .8, 2); rgb(c, (0, 0, 0), .35); c.fill()
    for x, y, r, l_, s, col in HEAP[:int(n)]: worm(c, x, y, l_, t * .7, r, wig, 1.15, s, col)
def glow(c, x, y, r, a=.35):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, 1, .78, .45, a); g.add_color_stop_rgba(1, 1, .7, .4, 0); c.set_source(g); ell(c, x, y, r, r); c.fill()
def s1(c, S, t):
    p = S.w('pantry'); cam = keys(t, [(0, 34, -28, 1.05), (p + .5, 70, 78, 2.0), (S.dur, 70, 80, 2.35)]); b = base(c, S, t, cam, 'day'); glow(c, 70, 80, 26); heap(c, S.T, 60, .9 if t > S.w('alive') else .4); end(c, S, b, 'day')
def s2(c, S, t):
    x = 60 + t * 27; h = RUN.at(x); b = base(c, S, t, (h[0] - 4, h[1] + 2, 2.1 + .1 * t), 'day'); glow(c, h[0] - 8, h[1], 24, .3); mole(c, on(RUN, x), S.T, S.T * 2.6); end(c, S, b, 'day')
def s3(c, S, t):
    f = S.w('falls'); u = min(1, max(0, (t - f) / .45)); wx, wy = 34, 19 + 14.2 * u * u; m = 187 + 7 * E((t - S.w('feels')) / .5); b = base(c, S, t, keys(t, [(0, 10, 22, 1.7), (f, 26, 25, 2.2), (S.dur, 24, 27, 2.7)]), 'day'); glow(c, 26, 28, 24, .3)
    if t > f - .5: worm(c, wx, wy, 10, S.T * 1.6, 1.45 * (1 - u) + .05, 1.1, 1.25)
    if f - .2 < t < f + .55: [(ell(c, 34 + (i - 3) * 1.1, 21 + min(12.5, 26 * max(0, t - f + .2 - i * .03) ** 2 * 1.4), .5, .4), rgb(c, '#8a5230'), c.fill()) for i in range(7)]
    mole(c, on(RUN, m), S.T, .1 * t, sniff=2); end(c, S, b, 'day')
def s4(c, S, t):
    k = S.w('bite'); g = E((t - S.w('one')) / .5); snap = E((t - k + .12) / .14); b = base(c, S, t, keys(t, [(0, 24, 27, 3.0), (k, 31, 28.5, 3.9), (S.dur, 30.5, 28.5, 4.2)]), 'day'); glow(c, 30, 29, 18, .32); lim = E((t - k - .1) / .7)
    worm(c, 39.5 - 4.6 * snap, 32.4 - 1.5 * snap, 10.5, S.T * 1.8, .05 - .1 * snap, 1.1 * (1 - .92 * lim), 1.3, 0, limp=.18 * lim); mole(c, on(RUN, 197 + 9.6 * g), S.T, 0, mouth=g * (1 - .8 * snap)); end(c, S, b, 'day')
    if 0 < t - k < .1: c.set_source_rgba(1, 1, 1, .25); c.paint()
def s5(c, S, t):
    x = -4 + t * 21; q = on(DOWN, x); h = q[-1]; b = base(c, S, t, (h[0] + 1, h[1] + 1, 2.3), 'day'); glow(c, *h, 24, .3); heap(c, S.T, 34, .3); a = math.atan2(q[-1][1] - q[-2][1], q[-1][0] - q[-2][0]); worm(c, h[0] + math.cos(a) * 1.5, h[1] + math.sin(a) * 1.5 + 1, 10, S.T, a + 1.4, .08, 1.25, limp=.3); mole(c, q, S.T, S.T * 2.2, mouth=.3); end(c, S, b, 'day')
def s6(c, S, t):
    n = S.w('four'); b = base(c, S, t, keys(t, [(0, 70, 80, 2.3), (S.dur, 70, 76, 1.75)]), 'dusk'); glow(c, 70, 80, 28, .4); heap(c, S.T, 20 + 52 * E(t / max(.5, n + .4)), .35); q = [(51 + i * 1.2 + (4.2 * i), 88 - 15 * math.sin(min(1, i / 5) * .5) - 1.5 * i) for i in range(6)]
    if t > n - .1: v = E((t - n) / .9); tag(c, 70, 52, 70, 70, f'{int(470 * v)} worms', 1, s=1.25)
    end(c, S, b, 'dusk')
def s7(c, S, t):
    k = S.w('something'); u = E((t - k + .9) / 1.7); x = -48 + 42 * u; st = 1 - E((t - k - .6) / .3); hop = abs(math.sin(S.T * 6)) * 1.6 * st; q = [(x - 31 + i * 6.4, -10.5 - hop - 2.6 * math.sin(i * 1.05 + .6 + S.T * 6 * st) * (1 if i < 4 else .25) + (1.5 * E((t - S.w('smells')) / .4) * (i - 3) if i > 3 else 0)) for i in range(6)]; b = base(c, S, t, keys(t, [(0, 4, -24, 1.0), (S.dur, -2, -12, 1.75)]), 'night'); glow(c, 70, 80, 26, .3); heap(c, S.T, 72, .3)
    end(c, S, b, 'night'); c.save(); begin(c, S.W, S.H, keys(t, [(0, 4, -24, 1.0), (S.dur, -2, -12, 1.75)])); weasel(c, q, S.T, S.T * 2.2 * st + .1, 1.45); S.world.grass(c, 'night', S.T, (b[0], 0, b[2], 0), True, [(g, 0) for g in ()] + [(8, 9)] + [(zx, .35) for zx in range(-120, 130, 1)]); c.restore()
def s8(c, S, t):
    x = 4 + t * 25; J = Path([(9, -20), (8, -2), (6, 8), (0, 18), (-5, 26), (0, 30.4), (12, 30.2), (26, 28.4), (44, 27.6), (62, 29), (80, 31.5), (110, 31)]); q = on(J, x, 29, 7); h = J.at(x - 6); cam = (h[0] + 5, h[1] + 1, 2.0 + .25 * t / S.dur); b = base(c, S, t, cam, 'night'); glow(c, h[0], h[1], 26, .4); end(c, S, b, 'night'); c.save(); begin(c, S.W, S.H, cam); weasel(c, q, S.T, S.T * 2.6, 1.2, legs=4.2, mouth=E((t - S.w('tunnel')) / .4)); c.restore()
SCENES = [dict(say="Under this lawn there is a pantry. And everything inside is still alive.", draw=s1), dict(say="It belongs to a mole. Every day, he eats about half his own weight.", draw=s2), dict(say="So his tunnel is a trap. A worm falls in, and he feels it.", draw=s3, sfx=[['pop', '@falls']]), dict(say="But he doesn't eat it. One bite to the head, and the worm can't crawl away.", draw=s4, sfx=[['hit', '@bite']]), dict(say="Still alive. Still fresh.", draw=s5, hold=.5), dict(say="He does it again and again. One pantry held four hundred and seventy worms.", draw=s6), dict(say="But tonight, something else smells the food.", draw=s7, sfx=[['whoosh', '@something']]), dict(say="And it fits through the tunnel.", draw=s8, hold=1.0, sfx=[['hit', '@fits']])]
