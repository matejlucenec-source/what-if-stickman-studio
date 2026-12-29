# the cast: shapes + painted skin and cloth (read by build.py)
def skin(p, n, c, li, P, base, red, age, stubble=0, makeup=0, seed=1):
    e = [P['eyeL'], P['eyeR']]; mo = P['mouth']; no = P['nose']; x, y, z = p.T; col = np.tile(base, (len(p), 1)) * (0.86 + .28 * fbm(p, 2.2, seed)[:, None]); f1, f2 = fbm(p, 9, seed + 3), fbm(p, 30, seed + 5, 2)
    col *= (.9 + .2 * f1)[:, None]; col *= (.93 + .14 * f2)[:, None]; R = lambda q, s: np.exp(-(((p - q) / s) ** 2).sum(1))
    rd = 1.15 * R(no + [0, .02, -.1], [.2, .19, .3]) + .75 * sum(R(np.array([s * .43, no[1] - .05, no[2] - .45]), [.27, .24, .45]) for s in (-1, 1)) + .5 * sm(.62, .8, np.abs(x)); rd = np.clip(rd * (.65 + .7 * f1), 0, 1) * red; col = col * (1 - .62 * rd[:, None] * (1 - np.array([1.02, .56, .5])))
    v = sm(.60, .72, vnoise(p * [1, 1.6, 1], 26, seed + 9)) * rd; col *= 1 - .3 * v[:, None] * np.array([0.1, 1, .9])
    cr = np.clip(c[:, 0] * 26, 0, 1) + np.clip(c[:, 1] * 5.5, 0, 1); col *= np.exp(-.62 * cr)[:, None] * np.array([1, .93, .9]) ** cr[:, None]; col *= (1 + np.clip(-c[:, 1] * 2.2, 0, .16))[:, None]
    fr = (z > no[2] - .75) & (n[:, 2] > .1)
    for q in e:              # bags, crow's feet, sockets
        dx, dy = (x - q[0]) * np.sign(q[0]), y - q[1]; k = np.exp(-(dx / .24) ** 2 - ((dy + .17) / .07) ** 2) + .8 * np.exp(-(dx / .2) ** 2 - ((dy + .25 - .25 * dx * dx) / .022) ** 2) * age + .55 * np.exp(-((dx + .12) / .13) ** 2 - ((dy - .1) / .1) ** 2); col *= 1 - np.outer(np.clip(k, 0, 1) * fr * .34, [.55, .85, .78])
        for a in (-.45, -.1, .25, .55): rr = np.hypot(dx - .2, dy); th = np.arctan2(dy, dx - .2); col *= 1 - (.22 * age * fr * np.exp(-((th - a) * rr / .012) ** 2) * sm(.06, .12, rr) * (1 - sm(.2, .3, rr)) * (dx > .2))[:, None]
        lid = np.exp(-((np.hypot(dx / 1.55, dy) - .105) / .02) ** 2) * fr; col *= 1 - np.outer(lid, [.22, .34, .34]) * (1 + .4 * makeup)
        if makeup: col = col * (1 - (s_ := (.55 * makeup * np.exp(-(dx / .2) ** 2 - ((dy - .13) / .06) ** 2) * fr))[:, None]) + s_[:, None] * np.array([.32, .55, .68])
    yb = np.mean([q[1] for q in e])
    for i, h in enumerate((.42, .5, .585, .67)): w = yb + h + .035 * np.sin(x * 7 + i) + .03 * np.cos(x * 3); col *= 1 - (.36 * age * fr * np.exp(-((y - w) / .013) ** 2) * (1 - sm(.33, .5, np.abs(x))) * (.5 + .7 * vnoise(p, 5, i + 40)))[:, None]
    for s in (-1, 1):        # nose-to-mouth folds, frown lines
        t = np.clip((no[1] + .02 - y) / (no[1] - mo[1] + .16), 0, 1.25); fx = s * (.17 + .22 * t ** .8); col *= 1 - (.46 * age * fr * np.exp(-((x - fx) / .02) ** 2) * sm(0, .15, t) * (1 - sm(.95, 1.2, t)))[:, None]; col *= 1 - (.35 * age * fr * np.exp(-((x - s * .055) / .012) ** 2 - ((y - yb - .19) / .075) ** 2))[:, None]
    L = sm(.05, .2, li) * (np.abs(y - mo[1]) < .2); lc = np.array([.62, .3, .28]) if not makeup else np.array([.72, .1, .16]); col = col * (1 - .72 * L[:, None]) + .72 * L[:, None] * lc * (.8 + .4 * f2[:, None])
    if stubble: b = (1 - sm(no[1] - .16, no[1] - .02, y)) * sm(-1.0, -.35, y - mo[1]) * (1 - L) * sm(no[2] - 1.35, no[2] - 1.0, z); g_ = vnoise(p, 60, seed + 2) > .52; col = col * (1 - (b * stubble * (.3 + .32 * g_))[:, None]) + (b * stubble * (.3 + .32 * g_))[:, None] * np.array([.36, .35, .36])
    return col
def brows(col, p, P, c, h, th, seed=3):
    for q in (P['eyeL'], P['eyeR']):
        dx, dy = (p[:, 0] - q[0]) * np.sign(q[0]), p[:, 1] - q[1]; a = h + .05 * np.sin((dx + .2) * 4.6); t = th * (1 - sm(.12, .33, dx) * .55); k = np.exp(-((dy - a) / t) ** 2) * sm(-.26, -.18, dx) * (1 - sm(.27, .36, dx)) * (p[:, 2] > P['nose'][2] - .8); k *= .45 + .9 * (vnoise(p * [1, .35, 1] + dx[:, None] * .3, 42, seed) > .4); k = np.clip(k * 1.25, 0, 1); col = col * (1 - k[:, None]) + k[:, None] * c
    return col
def hairmix(col, p, P, k, c1, c2, seed=4, dirv=(1, .16, 1)):
    s = vnoise(p * dirv, 34, seed) * .6 + vnoise(p * dirv, 80, seed + 1) * .4; h = c1 + (c2 - c1) * s[:, None]; return col * (1 - k[:, None]) + h * k[:, None]
def cloth(p, n, c, base, seed, weave=1.):
    f = fbm(p * [1, .5, 1], 1.7, seed, 5); fold = np.abs(vnoise(p * [1.1, .42, 1.1] + .5 * fbm(p, 1.1, seed + 4)[:, None], 1.15, seed + 8) - .5) * 2; col = np.tile(base, (len(p), 1)) if np.ndim(base) == 1 else base; col = col * (.74 + .42 * f)[:, None] * (1 - .2 * np.exp(-(fold / .13) ** 2))[:, None] * (1 + .12 * np.exp(-((fold - .3) / .12) ** 2))[:, None]; col *= (.93 + .14 * weave * vnoise(p, 48, seed + 1))[:, None]; return col * np.exp(-.3 * np.clip(c[:, 1] * 5, 0, 1))[:, None] * (.88 + .16 * np.clip(n[:, 1] * .6 + .5, 0, 1))[:, None]
def plaid(p, a, b, d, s=5.2):
    u, v = p[:, 0] + .35 * np.sign(p[:, 0]) * np.abs(p[:, 2]), p[:, 1]; w = lambda t, k, o=0: ((t * s + o) % 1 < k); col = np.tile(a, (len(p), 1)); k1, k2 = w(u, .42), w(v, .42); col[k1] = .5 * col[k1] + .5 * b; col[k2] = .5 * col[k2] + .5 * b; l = w(u, .08, .3) | w(v, .08, .3); col[l] = d; return col
def grime(col, p, k, seed): m = sm(.52, .75, fbm(p, 1.6, seed, 5)) * k; return col * (1 - .55 * m[:, None])
# ---- Schorsch: heavy caretaker of about 62, thick grey swept-back hair, bushy black brows, broken-veined nose, grey overall coat with pens, plaid shirt
def h_schorsch(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; hl = yb + .56 + .1 * np.cos(x * 3.2) - .12 * np.exp(-((np.abs(x) - .38) / .1) ** 2); back = sm(P['nose'][2] - 1.05, P['nose'][2] - 1.25, z); k = np.maximum(sm(hl - .03, hl + .07, y + .05 * (vnoise(p, 22, 7) - .5)), back * sm(yb - .75, yb - .55, y)); ear = (np.abs(x) > .7) & (y < yb + .16) & (y > yb - .5) & (z > P['nose'][2] - 1.5); return np.where(ear, 0, k)
def h_huber(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; hl = yb + .56 + .06 * np.cos(x * 4); back = sm(P['nose'][2] - .95, P['nose'][2] - 1.15, z); k = np.maximum(sm(hl - .03, hl + .06, y), back * sm(yb - .7, yb - .5, y)); ear = (np.abs(x) > .64) & (y < yb + .14) & (y > yb - .48) & (z > P['nose'][2] - 1.4); return np.where(ear, 0, k)
def p_schorsch(r, p, n, c, li, P):
    if r in ('head', 'hand'):
        col = skin(p, n, c, li, P, hexc('#cb9a7a'), .8, .95, stubble=.95 if r == 'head' else 0, seed=2)
        if r == 'hand': return grime(col * (.9 + .15 * fbm(p, 6, 4))[:, None], p, .6, 3)
        x, y, z = p.T; yb = P['eyeL'][1]; k = np.maximum(h_schorsch(p, P), .85 * np.exp(-((z - (P['nose'][2] - .98)) / .08) ** 2) * (y > yb - .25) * (y < yb + .7) * ~((np.abs(x) > .7) & (y < yb + .1))); return hairmix(brows(col, p, P, np.array([.13, .12, .12]), .19, .062), p, P, np.clip(k, 0, 1), np.array([.24, .24, .25]), np.array([.66, .66, .67]))
    x, y, z = p.T; J = P['J']; coat = hexc('#5b6874')
    if r in ('torso', 'arm', 'skirt'):
        neck = J['neck01____head'][1]; w = .1 + np.clip((y - (neck - 3.1)) / 3.1, 0, 1) * .85; shirt = (r == 'torso') & (z > 0) & (np.abs(x) < w) & (y > neck - 3.0); col = cloth(p, n, c, coat, 11)
        if r == 'torso':
            s = cloth(p, n, c, plaid(p, hexc('#7a2f2a'), hexc('#c9b48c'), hexc('#1f1d22')), 13); col = np.where(shirt[:, None], s, col); lap = (z > 0) & (np.abs(np.abs(x) - w) < .05) & (y > neck - 3.1); col[lap] *= .5; but = (np.hypot(x, ((y - neck) % .62) - .31) < .045) & shirt; col[but] = [.86, .83, .74]
            pk = (z > 0) & (np.abs(x - .98) < .42) & (np.abs(y - (neck - 1.75)) < .5); ed = pk & ((np.abs(np.abs(x - .98) - .4) < .03) | (np.abs(np.abs(y - (neck - 1.75)) - .48) < .035)); col[ed] *= .45
            for q, cc in ((.8, [.75, .1, .1]), (.93, [.1, .2, .6]), (1.06, [.9, .75, .1])): m = (z > 0) & (np.abs(x - q) < .035) & (y > neck - 1.45) & (y < neck - 1.06); col[m] = cc
        cuff = (r == 'arm') and np.abs(np.abs(x) - abs(J['wrist.L____head'][0]) + .22) < .06
        if r == 'arm': col[cuff] *= .55
        return grime(col, p, .75, 21)
    if r == 'leg': return grime(cloth(p, n, c, hexc('#3a3f4a'), 15), p, .9, 23)
    col = cloth(p, n, c, hexc('#3b2c22'), 17) * 1.05; so = y < P['X'][:, 1].min() + .32; col[so] = [.09, .08, .08]; return col
build('schorsch', [('macrodetails/caucasian-male-old', 1), ('macrodetails/universal-male-old-averagemuscle-maxweight', .85), ('macrodetails/universal-male-old-averagemuscle-averageweight', .15)],
 [('stomach/stomach-pregnant-incr', .35), ('nose/nose-volume-incr', .7), ('nose/nose-scale-horiz-incr', .8), ('nose/nose-base-down', .35), ('head/head-fat-incr', .45), ('head/head-square', .4), ('chin/chin-width-incr', .5), ('neck/neck-double-incr', .7), ('l-eye' and 'eyes/l-eye-bag-incr', .8), ('eyes/r-eye-bag-incr', .8), ('ears/l-ear-scale-incr', .7), ('ears/r-ear-scale-incr', .7), ('mouth/mouth-angles-down', .35), ('head/head-age-incr', .4), ('nose/nose-hump-incr', .5)],
 p_schorsch, dict(torso=.13, arm=.15, leg=.13, foot=.12, skirt=.12, hem=.35, collar=.12, hair=h_schorsch, hairh=.17), 4200, .1)
# ---- Frau Huber: thin, about 70, dyed copper hair in curlers, blue eye shadow, quilted lilac dressing gown
def p_huber(r, p, n, c, li, P):
    if r in ('head', 'hand', 'leg'):
        col = skin(p, n, c, li, P, hexc('#d9b097'), .42, .95, makeup=1 if r == 'head' else 0, seed=6)
        if r != 'head': return col
        k = h_huber(p, P); return hairmix(brows(col, p, P, np.array([.3, .16, .1]), .24, .022), p, P, k, np.array([.32, .13, .06]), np.array([.66, .32, .16]))
    x, y, z = p.T; J = P['J']; neck = J['neck01____head'][1]
    if r == 'foot': return cloth(p, n, c, hexc('#c98fae'), 31)
    u, v = x + z, y - z * .4; q = np.minimum(np.abs(((u + v) * 1.55) % 1 - .5), np.abs(((u - v) * 1.55) % 1 - .5)); col = cloth(p, n, c, hexc('#a58cc0'), 27) * (1 - .34 * np.exp(-((.5 - np.maximum(np.abs(((u + v) * 1.55) % 1 - .5), np.abs(((u - v) * 1.55) % 1 - .5))) / .035) ** 2))[:, None]
    if r == 'torso': w = .05 + np.clip((y - (neck - 1.7)) / 1.7, 0, 1) * .5; o = (z > 0) & (np.abs(x) < w) & (y > neck - 1.7); col[o] = skin(p[o], n[o], c[o], li[o], P, hexc('#dcb094'), .2, .4, seed=6); b = (z > 0) & (np.abs(np.abs(x) - w - .09) < .1); col[b] = cloth(p[b], n[b], c[b], hexc('#e8dfe6'), 29)
    return grime(col, p, .35, 33)
build('huber', [('macrodetails/caucasian-female-old', 1), ('macrodetails/universal-female-old-averagemuscle-averageweight', .55), ('macrodetails/universal-female-old-averagemuscle-minweight', .45)],
 [('nose/nose-scale-vert-incr', .4), ('nose/nose-hump-incr', .6), ('nose/nose-point-down', .4), ('chin/chin-prominent-incr', .5), ('cheek/l-cheek-volume-decr', .5), ('cheek/r-cheek-volume-decr', .5), ('head/head-oval', .4), ('head/head-age-incr', .6), ('mouth/mouth-lowerlip-volume-incr', .5), ('mouth/mouth-upperlip-volume-incr', .5), ('neck/neck-scale-vert-incr', .4), ('eyes/l-eye-scale-incr', .35), ('eyes/r-eye-scale-incr', .35)],
 p_huber, dict(torso=.12, arm=.2, foot=.14, skirt=.14, hem=-1.6, fold=.1, collar=.1, hair=h_huber, hairh=.14), 4200, .094)
# ---- Herr Kniesel, inspector: long thin face, about 50, thin brown side parting, pencil moustache, pale, light blue shirt, brown tie, key-card on a ribbon
def h_kniesel(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; hl = yb + .66 + .2 * np.exp(-((x - .38) / .2) ** 2) + .16 * np.exp(-((x + .42) / .14) ** 2); back = sm(P['nose'][2] - 1.05, P['nose'][2] - 1.25, z); k = np.maximum(sm(hl - .02, hl + .05, y), back * sm(yb - .7, yb - .5, y)); ear = (np.abs(x) > .66) & (y < yb + .16) & (y > yb - .5) & (z > P['nose'][2] - 1.5); return np.where(ear, 0, k)
def p_kniesel(r, p, n, c, li, P):
    x, y, z = p.T
    if r in ('head', 'hand'):
        col = skin(p, n, c, li, P, hexc('#dcb9a2'), .38, .7, stubble=.22 if r == 'head' else 0, seed=9)
        if r == 'hand': return col
        yb = P['eyeL'][1]; mo = P['mouth']; m = np.exp(-((y - mo[1] - .125 + .1 * np.abs(x)) / .036) ** 2) * (np.abs(x) < .27) * (np.abs(x) > .02) * (z > P['nose'][2] - .6) * (.55 + .6 * (vnoise(p, 60, 4) > .42)); col = col * (1 - np.clip(m, 0, 1)[:, None]) + np.clip(m, 0, 1)[:, None] * np.array([.24, .15, .09])
        k = np.maximum(h_kniesel(p, P), .8 * np.exp(-((z - (P['nose'][2] - 1.0)) / .07) ** 2) * (y > yb - .12) * (y < yb + .6) * (np.abs(x) < .72)); return hairmix(brows(col, p, P, np.array([.28, .18, .11]), .2, .034), p, P, np.clip(k, 0, 1), np.array([.2, .13, .08]), np.array([.46, .32, .2]), dirv=(.2, 1, 1))
    J = P['J']; neck = J['neck01____head'][1]
    if r in ('torso', 'arm'):
        col = cloth(p, n, c, hexc('#a9bccb'), 41)
        if r == 'torso':
            w = .1 + .1 * np.clip((neck - y) / 3, 0, 1); t = (z > 0) & (np.abs(x) < w) & (y > neck - 3.6); st = ((x + y) * 3.2) % 1 < .3; tie = np.where(st[:, None], hexc('#b08a4a'), hexc('#5a2f22')); col[t] = cloth(p[t], n[t], c[t], tie[t], 43); e = (z > 0) & (np.abs(np.abs(x) - w) < .03) & (y > neck - 3.6); col[e] *= .6
            bd = (z > 0) & (np.abs(x + .85) < .3) & (np.abs(y - (neck - 1.6)) < .2); col[bd] = [.93, .92, .88]; col[bd & (np.abs(y - (neck - 1.5)) < .05)] = [.65, .12, .1]; col[bd & (np.abs(y - (neck - 1.66)) < .03)] = [.2, .2, .22]; py = J['pelvis.L____head'][1]; low = y < py + .42; col[low] = cloth(p[low], n[low], c[low], hexc('#4b4a47'), 45); belt = (y >= py + .42) & (y < py + .62); col[belt] = [.12, .09, .07]
        return col
    if r == 'leg': return cloth(p, n, c, hexc('#4b4a47'), 45)
    return cloth(p, n, c, hexc('#241f1d'), 47)
build('kniesel', [('macrodetails/caucasian-male-old', .62), ('macrodetails/caucasian-male-young', .38), ('macrodetails/universal-male-old-averagemuscle-minweight', .6), ('macrodetails/universal-male-old-averagemuscle-averageweight', .4)],
 [('head/head-scale-vert-incr', .6), ('head/head-oval', .8), ('head/head-fat-decr', .5), ('nose/nose-scale-vert-incr', .7), ('nose/nose-point-down', .3), ('nose/nose-width2-decr', .5), ('chin/chin-prominent-decr', .5), ('chin/chin-height-incr', .3), ('ears/l-ear-scale-incr', .6), ('ears/r-ear-scale-incr', .6), ('ears/l-ear-wing-incr', .9), ('ears/r-ear-wing-incr', .9), ('eyes/l-eye-bag-incr', .5), ('eyes/r-eye-bag-incr', .5), ('neck/neck-scale-vert-incr', .6), ('neck/neck-scale-horiz-decr', .4)],
 p_kniesel, dict(torso=.09, arm=.13, leg=.12, foot=.12, fold=.1, collar=.1, hair=h_kniesel, hairh=.07), 4200, .102)
