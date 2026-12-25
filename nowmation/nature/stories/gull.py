"""LONG for nowMation: the gull that dances on a lawn plays a mole. One continuous shot, 16:9, EN. Sources in META."""
import math, random
from nature import *
META = dict(slug='gull_mole', kind='long', only='en', mood='wonder', hot={k: v for k, v in [(x, '#ffd23c') for x in ('gull', 'mole', 'dancing', 'half', 'worms', 'up', 'iron', 'stoat', 'twenty', 'thirty', '470')] + [(x, '#ff5a4f') for x in ('trap', 'terrified', 'pretending', 'bite', 'broken', 'others', 'beak', 'running')] + [('alive', '#7ddb5a'), ('digs', '#7ddb5a'), ('trembles', '#ff5a4f'), ('tremble', '#ff5a4f')]},
    sources=['doi.org/10.1371/journal.pone.0003472 (Catania 2008: worms flee to the surface from moles; people and gulls use it)', 'mammal.org.uk/british-mammals/mole (up to 470 worms in one chamber, bite to the head)', 'gwct.org.uk (strong enough to push many times its own weight, fur lies both ways)', 'rspca.org.uk Living with moles (moles notice the light when a predator breaks into the tunnel)', 'en.wikipedia.org/wiki/Mole_(animal) (tunnels are worm traps, the mole senses the fall and runs)'],
    post=dict(en=dict(title="Why Gulls Dance on Grass (It's Not What You Think)", description="A gull is stamping on your lawn. It is most likely playing a mole. Down in the dark, a real mole builds a trap, keeps hundreds of worms alive in a pantry, and has to leave it all behind when a stoat breaks in.\n\nThe animals are real, this one night is a story. That gulls imitate moles is the leading explanation, not a proven fact.", hashtags='#nature #animals #gull #mole #wildlife', question='Have you ever seen a gull do this dance?')))
SAY = ["There's a gull on this lawn. And it's dancing.", "It isn't happy. It isn't crazy. It's pretending to be someone.", "Someone who lives right under its feet. And every worm in this field is terrified of him.",
 "To meet him, you have to go down. Past the grass. Past the roots. Into a tunnel he dug himself.", "This is a mole. He weighs about a hundred grams. And he can push with many times his own weight.", "He can dig up to twenty meters in a single day. Alone. In the dark.", "But this tunnel is not just a home. It's a trap.",
 "This worm is about to find out. It pushes through the soil, like every night. And then, the soil ends.", "It falls into someone's hallway.", "Far down the tunnel, the mole feels it land. And he comes running.", "His fur has no direction. It lies flat both ways. So he can race through here forward, or backward.",
 "One bite. But he doesn't eat it. That bite leaves the worm alive, but unable to move.", "Why wait? Because a mole needs about half his own weight in food. Every single day.", "So he drags it down here. To the others.", "One pantry held four hundred and seventy worms. Most of them still alive.",
 "You'd think worms never learn. They did.", "When a mole digs, the ground trembles. And worms know that feeling. So they do the only thing that works.", "They go up. Out of the soil, onto the grass, where a mole rarely follows.", "It's a perfect escape. Unless somebody up there has noticed.",
 "In the American South, people push a wooden stake into the ground. They rub it with a flat piece of iron. And they wait.", "Worms come out of the earth by the hundreds. People sell them as bait. And for a long time, nobody could say why it works.", "In 2008, a scientist recorded both. The iron, and a digging mole. The worms reacted to both in the same way. They ran.",
 "Meanwhile, back in the tunnel, the light changes.", "Something has broken in. A stoat. Thin enough to follow him home.", "The mole can barely see. But he can sense that light. So what would you do? Protect four hundred and seventy worms? Or run?", "He doesn't wait. He digs.", "The stoat came for a mole. And all it finds is worms.",
 "But his digging makes the ground tremble. And above him, a worm feels it. It knows what that means. Go. Up. Now.", "And that's when it meets the gull.", "Now look at the dance again. Tiny feet, as fast as they can go. The gull seems to be playing a mole.", "So the worm that runs from the mole runs straight into a beak.", "And the worm that stays falls into a hallway.", "Down there, the mole has no idea that somebody is doing an impression of him.", "So next time you see a gull dancing on the grass, look down. Who do you think is really there?"]
HOLD = {0: .5, 6: .35, 8: .3, 13: .2, 14: .4, 15: .2, 18: .3, 23: .2, 24: .7, 25: .4, 26: .4, 28: .4, 29: .3, 33: 1.6}
CH = {0: 'The dance', 3: 'Who lives below', 7: 'The hallway', 15: 'Worms fight back', 22: 'The light', 27: 'The dance, again'}
SCENES = [dict(say=x, hold=HOLD.get(i, .12), **({'chapter': CH[i]} if i in CH else {})) for i, x in enumerate(SAY)]
SOUNDS = [('pop', 8, 'falls'), ('hit', 9, 'land'), ('whoosh', 9, 'running'), ('hit', 11, 'bite'), ('whoosh', 13, 'others'), ('whoosh', 3, 'down'), ('hit', 23, 'broken'), ('whoosh', 25, 'digs'), ('pop', 28, 'meets'), ('hit', 30, 'beak')]
RUN = Path([(-170, 24), (-110, 30), (-60, 25), (-10, 31), (40, 27), (90, 32), (150, 27), (230, 31)]); DOWN = Path([(48, 28), (56, 38), (52, 50), (60, 64), (66, 74)]); UP = Path([(8, -2), (6, 8), (0, 18), (-8, 30)]); PC = (70, 82, 21, 14); GX = 104; ST = -66
M1 = Path([(-170, 24), (-110, 30), (-60, 25), (-10, 31), (30, 28.2), (46, 29), (54, 38), (52.5, 50), (59, 63), (67, 77), (76, 84), (88, 80), (98, 70), (104, 56), (112, 48), (130, 50), (160, 56), (200, 52), (260, 60)]); W1 = Path([(-14, -34), (2, -18), (8, -4), (6, 8), (1, 18), (-4, 27), (4, 30.4), (18, 29), (34, 27.6), (47, 29), (54.5, 38), (52.5, 50), (59, 64), (66, 77), (74, 83)])
def near(P, x, y): return P.d[min(range(len(P.p)), key=lambda i: math.dist(P.p[i], (x, y)))]
def world(): return World([(RUN, 13), (DOWN, 12.5), (UP, 12.5)], [PC], [(8, 1.0)])
class Part:
    def __init__(s, P, a, b): s.p = [q for q, d in zip(P.p, P.d) if a <= d < b] + [P.at(b)]
R_ = random.Random(8); HEAP = []
for lay in range(7):
    for i in range(12 - lay): HEAP.append((PC[0] - 14 + lay * 1.2 + i * 2.5 + R_.uniform(-.8, .8), PC[1] + 11.2 - lay * 2.0, R_.uniform(-.35, .35), R_.uniform(7, 10), R_.uniform(0, 6), R_.choice(['#dd8a80', '#cf7a72', '#e79a8d', '#c97068'])))
UPW = [(ST + R_.uniform(-46, 46), R_.uniform(0, 1), R_.uniform(-.5, .5), R_.uniform(8, 11), R_.uniform(0, 6)) for _ in range(26)]
def glow(c, x, y, r, a=.35, col=(1, .78, .45)):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); ell(c, x, y, r, r); c.fill()
def dirt(c, t, t0, t1, src, seed, n=70, v=16, g=30, dirx=0):
    if t < t0 or t > t1 + .8: return
    r = random.Random(seed)
    for i in range(n):
        b = r.uniform(t0, t1); u = t - b; vx, vy, z, k = r.uniform(-v, v) * .7 + dirx, -r.uniform(.2, 1) * v, r.uniform(.35, .95), r.random()
        if 0 < u < .75: x, y = src(b); ell(c, x + vx * u, y + vy * u + g * u * u / 2, z, z * .8); rgb(c, '#7a4527' if k > .5 else '#a06a42', 1 - E((u - .5) / .25)); c.fill()
def waves(c, x, y, t, a, R=26):
    """trembling ground"""
    if a <= .02: return
    for i in range(4): u = (t * 1.3 + i / 4) % 1; rgb(c, '#ffe2b0', a * (1 - u) * .5); c.set_line_width(.55); c.new_sub_path(); c.arc(x, y, 3 + R * u, 0, 2 * PI); c.stroke()
LATE = []
def surface_worm(*q): LATE.append(q)
def _surface(c, x, u, t, rot, l_, s):
    """climbs out of the soil: u 0..1"""
    if u <= 0: return
    k = E(u); y = L(13, -3.2, k); worm(c, x + 3 * k * math.sin(rot * 9), y, l_, t * 1.8 + s, L(1.5, rot * .5, E((u - .72) / .28)), 1, 1.2, s)
Q = {}
def prepare(S, n):
    a, en = S.at, S.end; fell, land = a(8, 'falls'), a(8, 'falls', .55); bite = a(11, 'bite'); wx = near(M1, 34, 28); ch = near(M1, 78, 84); st = near(M1, -78, 27); oth, lig, brk, digs = a(13, 'others'), a(22, 'light'), a(23, 'broken'), a(25, 'digs'); dg0 = near(M1, -130, 28)
    Q.update(fell=fell, land=land, bite=bite, lig=lig, brk=brk, digs=digs, ch=ch, drop=a(13, 'others', .5), upw=a(17), stake=a(19, 'stake', -.6), iron=a(19, 'rub'), pour=a(20, 'worms', -.2), s17=a(17, 'up', -.3), t27=a(27, 'feels'), meet=a(28, 'meets'), beak=a(30, 'beak'), last=a(31, 'falls'))
    Q['m'] = track([(0, dg0 - 24), (a(4), dg0 - 8), (en(6), st - 6), (a(9, 'feels'), st), (a(9, 'running', -.9), st), (a(9, 'running', -.6), st + 5), (bite - .25, wx - 9.5), (bite, wx - 4), (a(12), wx - 4), (oth + .5, ch), (digs - .5, ch), (a(26, 'came', -.3), ch + 24), (en(26), ch + 40), (en(27), ch + 64), (en(32), ch + 64), (en(33), ch + 74)], n, .22)
    hole = near(W1, 8, -4); Q['w'] = track([(lig - .6, 0), (lig + .2, hole + 4), (brk, hole + 9), (en(23), near(W1, 4, 30)), (a(24, 'protect'), near(W1, 40, 28)), (digs + .1, near(W1, 53, 44)), (a(26, 'came'), W1.len - 7), (en(33) + 1, W1.len - 5.5)], n, .22)
    mx = lambda t: M1.at(float(np.interp(t * FPS, range(n), Q['m']))); wq = lambda t: W1.at(float(np.interp(t * FPS, range(n), Q['w'])))
    follow = lambda t0, t1, f, dx, dy, z0, z1: [(t, f(t)[0] + dx, f(t)[1] + dy, L(z0, z1, (t - t0) / max(.1, t1 - t0))) for t in np.arange(t0, t1, .1)]
    K = [(0, GX - 3, -13.5, 2.5), (a(1), GX - 2, -13, 2.2), (a(1, 'pretending'), GX - 7, -19, 3.1), (a(2), GX, -9, 1.75), (a(2, 'under'), GX - 4, 3, 1.4), (en(2), GX - 10, -2, 1.25), (a(3, 'down'), 60, -2, 1.5), (a(3, 'roots'), 10, 12, 1.9), (a(3, 'tunnel'), -70, 26, 2.1)]
    K += follow(a(4), en(6) - .8, mx, 3, 0, 2.5, 2.0) + [(a(6, 'trap', .1), -30, 24, 1.5), (a(7), 34, 19, 2.4), (fell, 36, 21, 2.7), (land + .1, 36, 27, 2.8), (a(9, 'far'), 26, 26, 2.2), (a(9, 'mole', -.1), mx(a(9, 'mole'))[0] + 6, mx(a(9, 'mole'))[1], 2.4)]
    K += follow(a(9, 'mole', .1), bite - .45, mx, 6, 0, 2.4, 2.7) + [(bite - .05, 33, 28, 3.7), (a(11, 'alive'), 33, 28.4, 4.0), (en(11), 32, 28.4, 3.6)] + follow(a(12, 'why', .5), oth - .1, mx, 1, 2, 2.6, 2.4) + [(oth + .35, 70, 79, 2.4), (a(14, 'four'), 70, 78, 2.2), (en(14), 69, 74, 1.8)]
    K += [(a(15, 'learn'), 70, 60, 1.5), (a(16), 30, 24, 1.7), (a(16, 'worms'), 4, 12, 2.0), (a(17, 'up'), 0, 4, 2.0), (en(17), 0, -4, 1.7), (en(18), 6, -14, 1.35), (a(19, 'people'), ST + 14, -8, 1.8), (a(19, 'rub'), ST, -9, 2.7), (en(19), ST, -8, 2.5), (a(20, 'earth'), ST, -3, 1.7), (en(20), ST, -5, 1.55), (a(21, 'iron'), ST, -4, 2.0), (a(21, 'digging'), ST + 20, 14, 1.6), (en(21), -30, 10, 1.5), (lig - .1, 12, -3, 1.7), (brk - .1, 8, 0, 2.0)]
    K += follow(brk + .1, en(23), wq, 2, 3, 2.1, 2.3) + [(a(24, 'he', .55), 73, 79, 2.8), (a(24, 'protect'), 71, 80, 2.4), (digs - .4, 76, 80, 2.9)] + follow(digs, a(26, 'came', -.5), mx, -2, 0, 2.4, 2.1) + [(a(26, 'came', .3), 70, 79, 2.2), (a(26, 'worms', .3), 71, 80, 2.8), (a(27), 96, 50, 1.7), (a(27, 'worm', .2), GX - 9, 11, 2.0), (a(27, 'up'), GX - 7, 1, 1.9), (a(28, 'meets'), GX - 5, -10, 2.1), (en(28), GX - 4, -13, 2.3), (a(29, 'feet'), GX - 1, -4.5, 4.0), (a(29, 'playing'), GX - 3, -13, 2.3), (a(30, 'straight'), GX - 5, -10, 2.2), (a(30, 'beak', .3), GX - 8, -8, 2.7), (a(31), 60, 12, 1.8), (a(31, 'falls'), 36, 24, 2.5), (en(31), 36, 27, 2.6), (a(32, 'mole', .4), 80, 40, 1.35), (en(32), 96, 14, 1.15), (a(33, 'gull', .3), GX - 4, -11, 1.9), (a(33, 'down', .3), GX + 2, 11, 1.2), (en(33), GX + 4, 14, 1.1), (en(33) + 1, GX + 4, 14, 1.1)]
    K.sort(key=lambda k: k[0]); Q['cam'] = [track([(k[0], k[1]) for k in K], n, .32), track([(k[0], k[2]) for k in K], n, .32), np.exp(track([(k[0], math.log(k[3])) for k in K], n, .36))]
def stake(c, t, on, rub):
    if on <= 0: return
    y = L(-34, 0, E(on)); c.save(); c.translate(ST, y); rgb(c, '#8d623c'); c.move_to(-1.9, -17); c.line_to(1.9, -17); c.line_to(1.7, 4); c.line_to(0, 12); c.line_to(-1.7, 4); c.close_path(); c.fill(); rgb(c, '#b98a5c'); c.rectangle(-1.9, -17, 1.4, 20); c.fill(); ell(c, 0, -17, 1.95, .7); rgb(c, '#d7ae7f'); c.fill(); q = 9 * math.sin(t * 5.4) * rub
    if rub > .02: c.translate(q, -18.2 - 9 * (1 - rub)); rgb(c, '#5b6470'); c.rectangle(-13, -1.1, 26, 2.1); c.fill(); rgb(c, '#98a4b3'); c.rectangle(-13, -1.1, 26, .7); c.fill(); [(rgb(c, col), ell(c, hx, .1, 2.5, 1.9), c.fill(), [(ell(c, hx - 1.7 + i * 1.1, 1.1, .62, 1.1), c.fill()) for i in range(4)], rgb(c, '#3e6fa8'), c.set_line_width(4.6), c.set_line_cap(cairo.LINE_CAP_ROUND), c.move_to(hx + sg * 2.6, -1.5), c.curve_to(hx + sg * 9, -9, hx + sg * 14, -24, hx + sg * 15, -60), c.stroke()) for hx, sg, col in ((-9, -1, '#e2a988'), (9, 1, '#eab696'))]
    c.restore(); c.new_path()
def take(c, S, t, k):
    cam = tuple(float(q[min(k, len(q) - 1)]) for q in Q['cam']); m, w = float(Q['m'][k]), float(Q['w'][k]); wd = S.world; base = [(RUN, 13), (DOWN, 12.5), (UP, 12.5)]; dig = m > Q['ch'] + 3; en = S.end
    if dig: wd.T = base + [(Part(M1, Q['ch'] - 4, m - 1.5), 11.5)]
    c.save(); box = begin(c, S.W, S.H, cam); wd.back(c, cam, 'day', t, box); wd.soil(c, 'day', box); wd.T = base
    op = E((t - Q['lig']) / .5)
    if op: glow(c, 5, 12, 26, .55 * op, (1, .95, .78)); glow(c, -3, 28, 24, .32 * op, (1, .95, .78)); glow(c, 48, 32, 26, .16 * op, (1, .95, .78))
    h = M1.at(m); glow(c, h[0] - 6, h[1], 26, .26); glow(c, 70, 80, 27, .3); ell(c, PC[0], PC[1] + PC[3] * .94, PC[2] * .8, 2); rgb(c, (0, 0, 0), .35); c.fill()
    if box[3] > 60: [worm(c, x, y, l_, t * .7, r, .45, 1.15, s, col) for x, y, r, l_, s, col in HEAP]
    f, ld, bt = Q['fell'], Q['land'], Q['bite']; lim = E((t - bt - .15) / .8); L2 = Q['last']
    def faller(t, f, ld):
        u = max(0, t - f); y = 15.5 + 2.2 * E((t - f + 3) / 3) + min(15.6, 52 * u * u); b_ = math.exp(-max(0, t - ld) * 5) * abs(math.sin(max(0, t - ld) * 14)) * 2.2 if t > ld else 0; worm(c, 36, y - b_, 10, t * 1.7, L(1.35, .06, E((t - f - .1) / .4)), 1.15, 1.3); dirt(c, t, max(0, f - .5), f + .15, lambda b: (36, 21), 4, 26, 7, 40)
    if S.at(6) < t < bt - .03: faller(t, f, ld)
    elif bt <= t < Q['drop'] + .8: p = M1.at(m + .6); q = M1.at(m - 1); a = math.atan2(p[1] - q[1], p[0] - q[0]); d = E((t - Q['drop']) / .5); worm(c, L(p[0], 74, d), L(p[1] + 1.4, 88, d), 10, t * 1.7, a + L(.1, 1.2, E((t - bt - 1) / .8)) * (1 - d), .05 + 1.0 * (1 - lim), 1.3, limp=.3 * lim * (1 - d))
    if t > S.at(30): faller(t, L2, L2 + .55)
    sp = (float(Q['m'][min(k + 6, len(Q['m']) - 1)]) - float(Q['m'][max(0, k - 6)])) / (12 / FPS); early = t < en(6); dg = (dig and sp > 3) or early; pts = [M1.at(m - 24 * (1 - i / 5)) for i in range(6)]; hb = .35 * math.sin(m * .55) * min(1, abs(sp) / 12); pts = [(x, y + hb * math.sin(i)) for i, (x, y) in enumerate(pts)]
    if dig: dirt(c, t, Q['digs'] - .2, en(27), lambda b: M1.at(float(Q['m'][min(len(Q['m']) - 1, int(b * FPS))]) - 3), 9, 420, 15, 34, -9); waves(c, h[0], h[1], t, .9 if t < S.at(28) else 0, 34)
    if early and t > S.at(4, None, -1): dirt(c, t, S.at(4, None, -1), en(5), lambda b: M1.at(float(Q['m'][int(b * FPS)]) - 3), 12, 460, 12, 34, -7)
    look = E((t - Q['brk'] - .8) / .5) if t < Q['digs'] else 0; bite_m = E((t - bt + .45) / .3) * (1 - .75 * E((t - bt) / .12)) if t < Q['drop'] else 0
    mole(c, pts, t, (t * 3.2 if dg else m * .075), mouth=bite_m, sniff=1 + look)
    if S.at(16) < t < en(17): a_ = E((t - S.at(16)) / .5) * (1 - E((t - en(17) + .5) / .5)); waves(c, -6, 30, t, a_, 40)
    # worms that flee
    for i, (x, d, r, l_, s) in enumerate(UPW[:9]): surface_worm(c, (i - 4) * 11 + 4, min(1, max(0, (t - Q['s17'] - d * 1.4) / 1.5)) if t < S.at(19, 'rub') else 0, t, r, l_, s)
    if t > Q['iron'] and t < S.at(23): waves(c, ST, 9, t, E((t - Q['iron']) / .6) * (1 - E((t - en(21)) / .5)), 46)
    for x, d, r, l_, s in UPW:
        if t < S.at(23): surface_worm(c, x, min(1, max(0, (t - Q['pour'] - d * 3.2) / 1.6)), t, r, l_, s)
    if t > Q['lig'] - .7:
        if t < Q['brk'] + .5: dirt(c, t, Q['lig'] - .1, Q['brk'] + .2, lambda b: (8, -4), 5, 110, 17, 36)
        n_ = 7; wp = [W1.at(w - 29 * (1 - i / (n_ - 1))) for i in range(n_)]; wp = [(x, y + .5 * math.sin(w * .22 - i * .9)) for i, (x, y) in enumerate(wp)]; e7 = S.at(26, 'finds'); weasel(c, wp, t, w * .062 + (.8 * math.sin(t * 9) * (1 if Q['lig'] < t < Q['brk'] else 0)), 1.2, mouth=.6 * E((t - S.at(24, 'see')) / .4) * (1 - E((t - e7) / .3)), look=.28 * math.sin((t - e7) * 2.4) * E((t - e7) / .3), legs=4.3)
        ell(c, *wp[0], 1.5, 1.2); rgb(c, '#2a1a14'); c.fill()
    gx, late = GX, t > S.at(27); wu = min(1, max(0, (t - Q['t27']) / max(.5, Q['meet'] - Q['t27']))) if late else 0; bk = Q['beak']
    if t < S.at(3) or late:
        dn = E((t - .6) / .5) * (1 - .6 * E((t - S.at(1)) / .5) + .6 * E((t - S.at(2)) / .4)) if not late else (1 - E((t - bk + .5) / .3) + E((t - S.at(33)) / .5)); pk = max(0, math.sin(min(1, max(0, (t - bk + .22) / .9)) * PI)) if late else 0
        if dn > .1: waves(c, gx, 2, t, .55 * dn, 20)
        if late and t < bk + .05: surface_worm(c, gx - 12.4, wu, t, .25, 10, 1)
        gull(c, gx, 0, t, 1.15, -1, dance=dn, peck=pk, look=.16 * math.sin(t * 1.6) * (1 - pk))
        if late and bk + .05 <= t < bk + 1.1: v = min(1, (t - bk) / .9); worm(c, gx - 13 + 2 * v, L(-1.4, -15, E((v - .3) / .5)), 10 * (1 - .75 * E((v - .55) / .45)), t * 2.4, 1.2, 1, 1.1)
    stake(c, t, E((t - Q['stake']) / .7) * (1 if t < S.at(23) else 0), E((t - Q['iron'] + .4) / .5))
    wd.grass(c, 'day', t, box, True, ((8, 8),))
    for q in LATE: _surface(*q)
    LATE.clear()
    v = E((t - S.at(14, 'four', -.1)) / 1.0); o = 1 - E((t - en(14) - .1) / .3)
    if v > 0 and o > .02: tag(c, 70, 58, 70, 71, f'{int(470 * v)} worms', o, s=1.0)
    for i, w_, tx, d in ((4, 'hundred', '100 grams', 1), (5, 'twenty', '20 m a day', 1), (12, 'half', '½ his weight, daily', 1)):
        v = E((t - S.at(i, w_, -.1)) / .25) * (1 - E((t - en(i)) / .25))
        if v > .02: tag(c, h[0] + 2, h[1] - 13.5, h[0] - 6, h[1] - 5, tx, v, s=.8)
    c.restore()
def THUMB(S): return S.at(2, 'someone', -.6), ['*WHO*', 'IS IT', 'PLAYING?'], .27
THUMB_FILE = 'gull_thumb.jpg'
