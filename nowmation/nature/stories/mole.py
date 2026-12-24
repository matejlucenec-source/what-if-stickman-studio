"""The worm that fell into a mole's hallway (one continuous shot, EN). Facts: Wikipedia Mole (tunnels are worm traps, the mole senses the fall and runs; saliva paralyses worms),
mammal.org.uk (up to 470 live worms in one chamber), RSPCA 'Living with moles' (moles are sensitive to changes in light and detect when a predator has broken into the tunnels; stoats take moles)."""
import math, random
from nature import *
META = dict(slug='mole_hallway', only='en', mood='tension', hot={'worm': '#ffd23c', 'mistake': '#ff5a4f', 'mole': '#ffd23c', 'running': '#ff5a4f', 'bite': '#ff5a4f', 'alive': '#7ddb5a', 'worms': '#ffd23c', 'light': '#ffd23c', 'broken': '#ff5a4f', 'digs': '#7ddb5a', 'others': '#ff5a4f'},
            post=dict(en=dict(title='The Worst Hallway a Worm Can Fall Into', description='A mole tunnel is a worm trap. What the mole keeps in his pantry, and what happens when something breaks in. The whole story, with a dancing gull, is in the long video. The animals are real, this night is a story.', hashtags='#nature #animals #mole #wildlife', question='Would you leave 470 worms behind?')))
SCENES = [dict(say="This worm just made a terrible mistake. It fell into someone's hallway."), dict(say="Far down the tunnel, a mole feels it land. And he comes running."), dict(say="One bite. But he doesn't eat it. That bite leaves the worm alive, but unable to move."),
          dict(say="Then he drags it down here. To the others."), dict(say="One pantry held four hundred and seventy worms. Most of them still alive.", hold=.25), dict(say="But then, the light changes. Something has broken into his tunnel."), dict(say="He can barely see. But he can sense that light. So he digs."),
          dict(say="The hunter came for a mole. And all it finds is worms."), dict(say="And right above them, another worm is about to make", hold=.35)]
SOUNDS = [('pop', 0, 'fell'), ('hit', 1, 'land'), ('whoosh', 1, 'running'), ('hit', 2, 'bite'), ('whoosh', 3, 'others'), ('hit', 5, 'broken'), ('whoosh', 6, 'digs')]
RUN = Path([(-170, 24), (-110, 30), (-60, 25), (-10, 31), (40, 27), (90, 32), (150, 27), (230, 31)]); DOWN = Path([(48, 28), (56, 38), (52, 50), (60, 64), (66, 74)]); UP = Path([(8, -2), (6, 8), (0, 18), (-8, 30)]); PC = (70, 82, 21, 14)
M1 = Path([(-170, 24), (-110, 30), (-60, 25), (-10, 31), (30, 28.2), (46, 29), (54, 38), (52.5, 50), (59, 63), (67, 77), (76, 84), (88, 85), (104, 90), (124, 97), (150, 94), (190, 102)]); W1 = Path([(-14, -34), (2, -18), (8, -4), (6, 8), (1, 18), (-4, 27), (4, 30.4), (18, 29), (34, 27.6), (47, 29), (54.5, 38), (52.5, 50), (59, 64), (66, 77), (74, 83)])
def near(P, x, y): return P.d[min(range(len(P.p)), key=lambda i: math.dist(P.p[i], (x, y)))]
def world(): return World([(RUN, 13), (DOWN, 12.5), (UP, 12.5)], [PC], [(8, 1.0)])
class Part:
    def __init__(s, P, a, b): s.p = [q for q, d in zip(P.p, P.d) if a <= d < b] + [P.at(b)]
R_ = random.Random(8); HEAP = []
for lay in range(7):
    for i in range(12 - lay): HEAP.append((PC[0] - 14 + lay * 1.2 + i * 2.5 + R_.uniform(-.8, .8), PC[1] + 11.2 - lay * 2.0, R_.uniform(-.35, .35), R_.uniform(7, 10), R_.uniform(0, 6), R_.choice(['#dd8a80', '#cf7a72', '#e79a8d', '#c97068'])))
def glow(c, x, y, r, a=.35, col=(1, .78, .45)):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); ell(c, x, y, r, r); c.fill()
def dirt(c, t, t0, t1, src, seed, n=70, v=16, g=30, dirx=0):
    """soil thrown up while digging"""
    r = random.Random(seed)
    for i in range(n):
        b = r.uniform(t0, t1); u = t - b; vx, vy, z, k = r.uniform(-v, v) * .7 + dirx, -r.uniform(.2, 1) * v, r.uniform(.35, .95), r.random()
        if 0 < u < .75: x, y = src(b); ell(c, x + vx * u, y + vy * u + g * u * u / 2, z, z * .8); rgb(c, '#7a4527' if k > .5 else '#a06a42', 1 - E((u - .5) / .25)); c.fill()
Q = {}
def prepare(S, n):
    a = S.at; fell, land = a(0, 'fell'), a(0, 'fell', .55); run0, bite = a(1, 'running', -.9), a(2, 'bite'); oth, brk, lig, digs = a(3, 'others'), a(5, 'broken'), a(5, 'light'), a(6, 'digs'); wx = near(M1, 34, 28); ch = near(M1, 78, 84); st = near(M1, -78, 27)
    Q.update(fell=fell, land=land, bite=bite, lig=lig, brk=brk, digs=digs, ch=ch, drop=a(3, 'others', .5), W=[])
    Q['m'] = track([(0, st - 6), (a(1, 'feels'), st), (run0, st), (run0 + .25, st + 6), (bite - .25, wx - 9.5), (bite, wx - 4), (a(2, 'alive', .2), wx - 4), (oth + .5, ch), (digs - .55, ch), (S.end(6), ch + 26), (S.end(7), ch + 74), (S.end(8), ch + 82)], n, .2)
    hole = near(W1, 8, -4); Q['w'] = track([(lig - .6, 0), (lig + .2, hole + 4), (brk, hole + 9), (S.end(5), near(W1, 4, 30)), (a(6, 'sense'), near(W1, 40, 28)), (digs + .2, near(W1, 53, 44)), (a(7, 'came'), W1.len - 7), (S.end(8) + 1, W1.len - 5.5)], n, .22)
    mx = lambda t: M1.at(float(np.interp(t * FPS, range(n), Q['m']))); wq = lambda t: W1.at(float(np.interp(t * FPS, range(n), Q['w']))); K = [(0, 36, 20, 2.35), (fell, 36, 21, 2.45), (land + .1, 36, 27, 2.6), (a(1, 'far'), 30, 26, 2.2), (a(1, 'mole', -.1), *(lambda p: (p[0] + 6, p[1], 2.35))(mx(a(1, 'mole'))))]
    follow = lambda t0, t1, f, dx, dy, z0, z1: [(t, f(t)[0] + dx, f(t)[1] + dy, L(z0, z1, (t - t0) / (t1 - t0))) for t in np.arange(t0, t1, .1)]
    K += follow(a(1, 'mole', .1), bite - .45, mx, 7, 0, 2.35, 2.5) + [(bite - .05, 33, 28, 3.7), (a(2, 'alive'), 33, 28.5, 4.0)] + follow(a(2, 'alive', .5), oth - .1, mx, 1, 2, 2.6, 2.3) + [(oth + .35, 70, 79, 2.35), (a(4, 'four'), 70, 78, 2.1), (S.end(4), 69, 74, 1.75), (lig - .1, 12, -3, 1.55), (brk - .1, 8, 0, 1.9)]
    K += follow(brk + .1, S.end(5), wq, 2, 3, 2.0, 2.15) + [(a(6, 'he', .55), 73, 79, 2.7), (digs - .5, 76, 80, 2.8)] + follow(digs, a(7, 'came', -.5), mx, -2, 0, 2.3, 2.0) + [(a(7, 'came', .3), 70, 79, 2.15), (a(7, 'worms', .3), 71, 80, 2.7), (a(8, 'right'), 60, 60, 1.6), (a(8, 'another', .1), 36, 20, 2.2), (S.end(8), 36, 20, 2.35), (S.end(8) + 1, 36, 20, 2.35)]
    K.sort(key=lambda k: k[0]); Q['cam'] = [track([(k[0], k[1]) for k in K], n, .3), track([(k[0], k[2]) for k in K], n, .3), np.exp(track([(k[0], math.log(k[3])) for k in K], n, .34))]
def take(c, S, t, k):
    cam = tuple(float(q[min(k, len(q) - 1)]) for q in Q['cam']); m, w = float(Q['m'][k]), float(Q['w'][k]); wd = S.world; base = [(RUN, 13), (DOWN, 12.5), (UP, 12.5)]; dig = m > Q['ch'] + 3
    if dig: wd.T = base + [(Part(M1, Q['ch'] - 4, m - 1.5), 11.5)]
    c.save(); box = begin(c, S.W, S.H, cam); wd.back(c, cam, 'day', t, box); wd.soil(c, 'day', box); wd.T = base
    op = E((t - Q['lig']) / .5)
    if op: glow(c, 5, 12, 26, .55 * op, (1, .95, .78)); glow(c, -3, 28, 24, .32 * op, (1, .95, .78)); glow(c, 48, 32, 26, .16 * op, (1, .95, .78))
    h = M1.at(m); glow(c, h[0] - 6, h[1], 26, .26); glow(c, 70, 80, 27, .3)
    ell(c, PC[0], PC[1] + PC[3] * .94, PC[2] * .8, 2); rgb(c, (0, 0, 0), .35); c.fill(); shown = min(box[3], 200) > 60
    if shown: [worm(c, x, y, l_, t * .7, r, .45, 1.15, s, col) for x, y, r, l_, s, col in HEAP]
    # worm number one: slips out of the soil, falls, gets bitten, is carried down
    f, ld, bt = Q['fell'], Q['land'], Q['bite']; lim = E((t - bt - .15) / .8)
    if t < bt - .03:
        u = max(0, t - f); y = 15.5 + 2.2 * E(t / max(.1, f)) + min(15.6, 52 * u * u) - (0 if t < ld else 0); b_ = math.exp(-max(0, t - ld) * 5) * abs(math.sin(max(0, t - ld) * 14)) * 2.2 if t > ld else 0
        if t < ld: c.save(); c.rectangle(-60, 20.4, 160, 30) if False else None; c.restore()
        worm(c, 36, y - b_, 10, t * 1.7, L(1.35, .06, E((t - f - .1) / .4)), 1.15, 1.3)
        dirt(c, t, max(0, f - .5), f + .15, lambda b: (36, 21), 4, 26, 7, 40)
    elif t < Q['drop'] + .8:
        p = M1.at(m + .6); q = M1.at(m - 1); a = math.atan2(p[1] - q[1], p[0] - q[0]); d = E((t - Q['drop']) / .5); worm(c, L(p[0], 74, d), L(p[1] + 1.4, 88, d), 10, t * 1.7, a + L(.1, 1.2, E((t - bt - 1) / .8)) * (1 - d), .05 + 1.0 * (1 - lim), 1.3, limp=.3 * lim * (1 - d))
    sp = (float(Q['m'][min(k + 6, len(Q['m']) - 1)]) - float(Q['m'][max(0, k - 6)])) / (12 / FPS); dg = dig and sp > 4; pts = [M1.at(m - 24 * (1 - i / 5)) for i in range(6)]
    hb = .35 * math.sin(m * .55) * min(1, abs(sp) / 12); pts = [(x, y + hb * math.sin(i)) for i, (x, y) in enumerate(pts)]
    if dg: dirt(c, t, Q['digs'] - .2, S.end(7), lambda b: M1.at(float(Q['m'][min(len(Q['m']) - 1, int(b * FPS))]) - 3), 9, 260, 15, 34, -9)
    look = E((t - Q['brk'] - .8) / .5) if t < Q['digs'] else 0; bite_m = E((t - bt + .45) / .3) * (1 - .75 * E((t - bt) / .12)) if t < Q['drop'] else 0; mole(c, pts, t, (t * 3.2 if dg else m * .075), mouth=bite_m, sniff=1 + look)
    if t > Q['lig'] - .7:
        if t < Q['brk'] + .5: dirt(c, t, Q['lig'] - .1, Q['brk'] + .2, lambda b: (8, -4), 5, 110, 17, 36)
        n_ = 7; wp = [W1.at(w - 29 * (1 - i / (n_ - 1))) for i in range(n_)]; wp = [(x, y + .5 * math.sin(w * .22 - i * .9)) for i, (x, y) in enumerate(wp)]; e7 = S.at(7, 'finds'); weasel(c, wp, t, w * .062 + (.8 * math.sin(t * 9) * (1 if Q['lig'] < t < Q['brk'] else 0)), 1.2, mouth=.6 * E((t - S.at(6, 'see')) / .4) * (1 - E((t - e7) / .3)), look=.28 * math.sin((t - e7) * 2.4) * E((t - e7) / .3), legs=4.3)
    if t > S.at(8, 'right', -.2): u = t - S.at(8); worm(c, 36, 15.5 + .3 * u, 10, t * 1.7, 1.35, 1.15, 1.3)
    wd.grass(c, 'day', t, box, True, ((8, 8),))
    v = E((t - S.at(4, 'four', -.1)) / 1.0); o = 1 - E((t - S.end(4) - .1) / .3)
    if v > 0 and o > .02: tag(c, 70, 54, 70, 71, f'{int(470 * v)} worms', o, s=1.25)
    c.restore()
def THUMB(S): return S.at(2, 'bite', .5), ['WRONG', '*HALLWAY*'], .5
