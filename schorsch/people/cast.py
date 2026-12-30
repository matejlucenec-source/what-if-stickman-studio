# the cast: shapes + painted skin and cloth (read by build.py)
def skin(p, n, c, li, P, base, red, age, stubble=0, makeup=0, seed=1):
    e = [P['eyeL'], P['eyeR']]; mo = P['mouth']; no = P['nose']; x, y, z = p.T; ph = P.get('ph'); ph = ph if ph is not None and len(ph) == len(p) else None; age = age * (.4 if ph is not None else 1); red = red * (.8 if ph is not None else 1); col = np.tile(base, (len(p), 1)) * (0.86 + .28 * fbm(p, 2.2, seed)[:, None]) if ph is None else ph * (base / np.array([.86, .68, .54])) ** .55 * (.92 + .16 * fbm(p, 2.2, seed)[:, None]); f1, f2 = fbm(p, 9, seed + 3), fbm(p, 30, seed + 5, 2)
    col *= (.9 + .2 * f1)[:, None]; col *= (.93 + .14 * f2)[:, None]; R = lambda q, s: np.exp(-(((p - q) / s) ** 2).sum(1))
    rd = 1.15 * R(no + [0, .02, -.1], [.2, .19, .3]) + .75 * sum(R(np.array([s * .43, no[1] - .05, no[2] - .45]), [.27, .24, .45]) for s in (-1, 1)) + .5 * sm(.62, .8, np.abs(x)); rd = np.clip(rd * (.65 + .7 * f1), 0, 1) * red; col = col * (1 - .62 * rd[:, None] * (1 - np.array([1.02, .56, .5])))
    v = sm(.60, .72, vnoise(p * [1, 1.6, 1], 26, seed + 9)) * rd; col *= 1 - .3 * v[:, None] * np.array([0.1, 1, .9])
    cr = np.clip(c[:, 0] * 26, 0, 1) + np.clip(c[:, 1] * 5.5, 0, 1); col *= np.exp(-.62 * cr)[:, None] * np.array([1, .93, .9]) ** cr[:, None]; col *= (1 + np.clip(-c[:, 1] * 2.2, 0, .16))[:, None]
    fr = (z > no[2] - .75) & (n[:, 2] > .1)
    for q in e:              # bags, crow's feet, sockets
        dx, dy = (x - q[0]) * np.sign(q[0]), y - q[1]; k = np.exp(-(dx / .24) ** 2 - ((dy + .17) / .07) ** 2) + .8 * np.exp(-(dx / .2) ** 2 - ((dy + .25 - .25 * dx * dx) / .022) ** 2) * age + .55 * np.exp(-((dx + .12) / .13) ** 2 - ((dy - .1) / .1) ** 2); col *= 1 - np.outer(np.clip(k, 0, 1) * fr * (.34 if age > .1 or ph is None else .1), [.55, .85, .78])
        for a in (-.45, -.1, .25, .55): rr = np.hypot(dx - .2, dy); th = np.arctan2(dy, dx - .2); col *= 1 - (.22 * age * fr * np.exp(-((th - a) * rr / .012) ** 2) * sm(.06, .12, rr) * (1 - sm(.2, .3, rr)) * (dx > .2))[:, None]
        lid = np.exp(-((np.hypot(dx / 1.55, dy) - .105) / .02) ** 2) * fr; col *= 1 - np.outer(lid, [.22, .34, .34]) * (1 + .4 * makeup)
        if makeup: col = col * (1 - (s_ := (.55 * makeup * np.exp(-(dx / .2) ** 2 - ((dy - .13) / .06) ** 2) * fr))[:, None]) + s_[:, None] * np.array([.32, .55, .68])
    yb = np.mean([q[1] for q in e])
    for i, h in enumerate((.42, .5, .585, .67)): w = yb + h + .035 * np.sin(x * 7 + i) + .03 * np.cos(x * 3); col *= 1 - (.36 * age * fr * np.exp(-((y - w) / .013) ** 2) * (1 - sm(.33, .5, np.abs(x))) * (.5 + .7 * vnoise(p, 5, i + 40)))[:, None]
    for s in (-1, 1):        # nose-to-mouth folds, frown lines
        t = np.clip((no[1] + .02 - y) / (no[1] - mo[1] + .16), 0, 1.25); fx = s * (.17 + .22 * t ** .8); col *= 1 - (.46 * age * fr * np.exp(-((x - fx) / .02) ** 2) * sm(0, .15, t) * (1 - sm(.95, 1.2, t)))[:, None]; col *= 1 - (.35 * age * fr * np.exp(-((x - s * .055) / .012) ** 2 - ((y - yb - .19) / .075) ** 2))[:, None]
    L = sm(.05, .2, li) * (np.abs(y - mo[1]) < .2); lc = np.array([.62, .3, .28]) if not makeup else np.array([.72, .1, .16]); lw = .72 if ph is None else .42 * makeup + .1; col = col * (1 - lw * L[:, None]) + lw * L[:, None] * lc * (.8 + .4 * f2[:, None])
    if stubble: b = (1 - sm(no[1] - .16, no[1] - .02, y)) * sm(-1.0, -.35, y - mo[1]) * (1 - L) * sm(no[2] - 1.35, no[2] - 1.0, z); g_ = vnoise(p, 60, seed + 2) > .52; col = col * (1 - (b * stubble * (.3 + .32 * g_))[:, None]) + (b * stubble * (.3 + .32 * g_))[:, None] * np.array([.36, .35, .36])
    return col
def brows(col, p, P, c, h, th, seed=3):
    for q in (P['eyeL'], P['eyeR']):
        dx, dy = (p[:, 0] - q[0]) * np.sign(q[0]), p[:, 1] - q[1]; a = h + .05 * np.sin((dx + .2) * 4.6); t = th * (1 - sm(.12, .33, dx) * .55); k = np.exp(-((dy - a) / t) ** 2) * sm(-.26, -.18, dx) * (1 - sm(.27, .36, dx)) * (p[:, 2] > P['nose'][2] - .8); k *= .55 + .75 * sm(.3, .6, vnoise(p * [1, .45, 1] + dx[:, None] * .3, 38, seed)); k = np.clip(k * 1.1, 0, .92); col = col * (1 - k[:, None]) + k[:, None] * c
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
def h_cap(p, P):      # knitted cap: over the brow, across the ear tips, down to the neck
    x, y, z = p.T; yb = P['eyeL'][1]; d = np.clip((P['nose'][2] - z) / 2.2, 0, 1); return sm(-.02, .03, y - (yb + .5 - .42 * d + .03 * np.sin(x * 3)))
def p_schorsch(r, p, n, c, li, P):
    x, y, z = p.T; J = P['J']; yb = P['eyeL'][1]; blue = hexc('#3f5f86')
    if r in ('head', 'hand'):
        col = skin(p, n, c, li, P, hexc('#cc987a'), .62, .8, stubble=.9 if r == 'head' else 0, seed=2); col = np.clip((col - .45) * 1.12 + .45, 0, 1)
        if r == 'hand': return grime(col, p, .5, 3)
        side = sm(P['nose'][2] - .95, P['nose'][2] - 1.15, z) * sm(yb - .8, yb - .5, y) * ~((np.abs(x) > .7) & (y < yb + .16) & (y > yb - .5)); col = hairmix(col, p, P, .8 * side, np.array([.3, .29, .28]), np.array([.72, .71, .69])); col = brows(col, p, P, np.array([.19, .17, .16]), .19, .06)
        k = h_cap(p, P); d = np.clip((P['nose'][2] - z) / 2.2, 0, 1); rim = y - (yb + .5 - .42 * d); rib = .5 + .5 * np.sin(np.arctan2(x, z - P['nose'][2] + 1.1) * 46); wool = hexc('#c08a2c') * (.55 + .5 * rib * (rim < .3) + .3 * (rim >= .3))[:, None] * (.75 + .5 * vnoise(p, 24, 6))[:, None]; wool = np.where(((rim > .27) & (rim < .32))[:, None], wool * .45, wool); return col * (1 - k[:, None]) + grime(wool, p, .6, 9) * k[:, None]
    shirt = hexc('#a59f90')
    if r == 'arm': col = grime(cloth(p, n, c, shirt, 13), p, .8, 21); cu = np.abs(np.abs(x) - abs(J['wrist.L____head'][0]) + .25) < .1; col[cu] *= .6; return col
    if r == 'torso':
        neck = J['neck01____head'][1]; col = grime(cloth(p, n, c, shirt, 13), p, .5, 21); bib = (z > 0) & (np.abs(x) < .92) & (y < neck - 1.5) | (y < neck - 2.9) & (z > 0) | (z <= 0) & (y < neck - 2.6); st = (np.abs(np.abs(x) - (.78 if True else 0)) < .15); bib |= st & (y > neck - 2.9); col[bib] = grime(cloth(p[bib], n[bib], c[bib], blue, 11), p[bib], .7, 22)
        e = (z > 0) & (np.abs(x) < .92) & (np.abs(y - (neck - 1.55)) < .06); col[e] *= .5; bk = (z > 0) & (np.hypot(np.abs(x) - .78, y - (neck - 1.62)) < .13); col[bk] = [.8, .68, .36]
        pk = (z > 0) & (np.abs(x) < .5) & (np.abs(y - (neck - 2.45)) < .42); ed = pk & ((np.abs(np.abs(x) - .47) < .05) | (np.abs(np.abs(y - (neck - 2.45)) - .39) < .05)); col[ed] *= .45; pc = (z > 0) & (np.abs(x - .22) < .06) & (y > neck - 2.1) & (y < neck - 1.72); col[pc] = [.85, .2, .12]
        th = (z > 0) & (np.abs(x) < .06) & (y > neck - 1.5) & (((y - neck) % .5) < .1); col[th] *= .4; return col
    if r == 'leg': kn = J['lowerleg01.L____head'][1]; col = grime(cloth(p, n, c, blue, 15), p, .8, 23); pt = (z > 0) & (np.abs(y - kn) < .5) & (np.abs(np.abs(x) - abs(J['lowerleg01.L____head'][0])) < .42); col[pt] = grime(cloth(p[pt], n[pt], c[pt], blue * .72, 16), p[pt], .8, 24); return col
    col = cloth(p, n, c, hexc('#4a3626'), 17); so = y < P['X'][:, 1].min() + .32; col[so] = [.1, .09, .08]; return col
build('schorsch', [('macrodetails/caucasian-male-old', 1), ('macrodetails/universal-male-old-averagemuscle-maxweight', .85), ('macrodetails/universal-male-old-averagemuscle-averageweight', .15)],
 [('stomach/stomach-pregnant-incr', .6), ('nose/nose-volume-incr', .9), ('nose/nose-scale-horiz-incr', .9), ('nose/nose-base-down', .35), ('head/head-fat-incr', .45), ('head/head-square', .4), ('chin/chin-width-incr', .5), ('neck/neck-double-incr', .7), ('eyes/l-eye-bag-incr', .8), ('eyes/r-eye-bag-incr', .8), ('ears/l-ear-scale-incr', .7), ('ears/r-ear-scale-incr', .7), ('mouth/mouth-angles-down', .35), ('head/head-age-incr', .4), ('nose/nose-hump-incr', .5), ('eyes/l-eye-corner1-down', .5), ('eyes/r-eye-corner1-down', .5)],
 p_schorsch, dict(torso=.16, arm=.2, leg=.24, foot=.16, fold=.2, collar=.05, hair=h_cap, hairh=.2, px=9), 3950, .1, 'old_caucasian_male')
# ---- Frau Huber: thin, about 70, dyed copper hair in curlers, blue eye shadow, quilted lilac dressing gown
def p_huber(r, p, n, c, li, P):
    if r in ('head', 'hand', 'leg'):
        col = skin(p, n, c, li, P, hexc('#d9b097'), .42, .95, makeup=1 if r == 'head' else 0, seed=6)
        if r != 'head': return col
        k = h_huber(p, P); return hairmix(brows(col, p, P, np.array([.3, .16, .1]), .24, .022), p, P, k, np.array([.32, .13, .06]), np.array([.66, .32, .16]))
    x, y, z = p.T; J = P['J']; neck = J['neck01____head'][1]
    if r == 'foot': return cloth(p, n, c, hexc('#c98fae'), 31)
    u, v = x + z, y - z * .4; q = np.minimum(np.abs(((u + v) * 1.55) % 1 - .5), np.abs(((u - v) * 1.55) % 1 - .5)); col = cloth(p, n, c, hexc('#a58cc0'), 27) * (1 - .34 * np.exp(-((.5 - np.maximum(np.abs(((u + v) * 1.55) % 1 - .5), np.abs(((u - v) * 1.55) % 1 - .5))) / .035) ** 2))[:, None]
    if r == 'torso': w = .05 + np.clip((y - (neck - 1.7)) / 1.7, 0, 1) * .5; o = (z > 0) & (np.abs(x) < w) & (y > neck - 1.7); col[o] = skin(p[o], n[o], c[o], li[o], dict(P, ph=None if P.get('ph') is None else P['ph'][o]), hexc('#dcb094'), .2, .4, seed=6); b = (z > 0) & (np.abs(np.abs(x) - w - .09) < .1); col[b] = cloth(p[b], n[b], c[b], hexc('#e8dfe6'), 29)
    return grime(col, p, .35, 33)
build('huber', [('macrodetails/caucasian-female-old', 1), ('macrodetails/universal-female-old-averagemuscle-averageweight', .55), ('macrodetails/universal-female-old-averagemuscle-minweight', .45)],
 [('nose/nose-scale-vert-incr', .4), ('nose/nose-hump-incr', .6), ('nose/nose-point-down', .4), ('chin/chin-prominent-incr', .5), ('cheek/l-cheek-volume-decr', .5), ('cheek/r-cheek-volume-decr', .5), ('head/head-oval', .4), ('head/head-age-incr', .6), ('mouth/mouth-lowerlip-volume-incr', .5), ('mouth/mouth-upperlip-volume-incr', .5), ('neck/neck-scale-vert-incr', .4), ('eyes/l-eye-scale-incr', .35), ('eyes/r-eye-scale-incr', .35)],
 p_huber, dict(torso=.12, arm=.2, foot=.14, skirt=.14, hem=-1.6, fold=.1, collar=.1, hair=h_huber, hairh=.08, px=9), 3950, .094, 'old_caucasian_female')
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
            bd = (z > 0) & (np.abs(x + .85) < .3) & (np.abs(y - (neck - 1.6)) < .2); col[bd] = [.93, .92, .88]; col[bd & (np.abs(y - (neck - 1.6)) < .035)] = [.3, .45, .62]; py = J['pelvis.L____head'][1]; low = y < py + .42; col[low] = cloth(p[low], n[low], c[low], hexc('#4b4a47'), 45); belt = (y >= py + .42) & (y < py + .62); col[belt] = [.12, .09, .07]
        return col
    if r == 'leg': return cloth(p, n, c, hexc('#4b4a47'), 45)
    return cloth(p, n, c, hexc('#241f1d'), 47)
build('kniesel', [('macrodetails/caucasian-male-old', .62), ('macrodetails/caucasian-male-young', .38), ('macrodetails/universal-male-old-averagemuscle-minweight', .6), ('macrodetails/universal-male-old-averagemuscle-averageweight', .4)],
 [('head/head-scale-vert-incr', .6), ('head/head-oval', .8), ('head/head-fat-decr', .5), ('nose/nose-scale-vert-incr', .7), ('nose/nose-point-down', .3), ('nose/nose-width2-decr', .5), ('chin/chin-prominent-decr', .5), ('chin/chin-height-incr', .3), ('ears/l-ear-scale-incr', .6), ('ears/r-ear-scale-incr', .6), ('ears/l-ear-wing-incr', .9), ('ears/r-ear-wing-incr', .9), ('eyes/l-eye-bag-incr', .5), ('eyes/r-eye-bag-incr', .5), ('neck/neck-scale-vert-incr', .6), ('neck/neck-scale-horiz-decr', .4)],
 p_kniesel, dict(torso=.09, arm=.13, leg=.12, foot=.12, fold=.1, collar=.1, hair=h_kniesel, hairh=.035, px=9), 3950, .102, 'middleage_caucasian_male')
# the same man five years later: grey, more wrinkles
def p_kniesel_alt(r, p, n, c, li, P):
    if r not in ('head', 'hand'): return p_kniesel(r, p, n, c, li, P) * .93
    col = skin(p, n, c, li, P, hexc('#d3b09b'), .4, 1.7, stubble=.3 if r == 'head' else 0, seed=9)
    if r == 'hand': return col
    x, y, z = p.T; yb = P['eyeL'][1]; mo = P['mouth']; m = np.exp(-((y - mo[1] - .125 + .1 * np.abs(x)) / .04) ** 2) * (np.abs(x) < .3) * (np.abs(x) > .02) * (z > P['nose'][2] - .6) * (.55 + .6 * (vnoise(p, 60, 4) > .42)); m = np.clip(m, 0, 1)[:, None]; col = col * (1 - m) + m * np.array([.74, .73, .7]); k = np.maximum(h_kniesel(p, P), .8 * np.exp(-((z - (P['nose'][2] - 1.0)) / .07) ** 2) * (y > yb - .12) * (y < yb + .6) * (np.abs(x) < .72)); return hairmix(brows(col, p, P, np.array([.6, .59, .57]), .2, .04), p, P, np.clip(k, 0, 1), np.array([.5, .5, .5]), np.array([.88, .88, .87]), dirv=(.2, 1, 1))
build('kniesel_alt', [('macrodetails/caucasian-male-old', .62), ('macrodetails/caucasian-male-young', .38), ('macrodetails/universal-male-old-averagemuscle-minweight', .6), ('macrodetails/universal-male-old-averagemuscle-averageweight', .4)],
 [('head/head-scale-vert-incr', .6), ('head/head-oval', .8), ('head/head-fat-decr', .5), ('nose/nose-scale-vert-incr', .7), ('nose/nose-point-down', .3), ('nose/nose-width2-decr', .5), ('chin/chin-prominent-decr', .5), ('chin/chin-height-incr', .3), ('ears/l-ear-scale-incr', .6), ('ears/r-ear-scale-incr', .6), ('ears/l-ear-wing-incr', .9), ('ears/r-ear-wing-incr', .9), ('eyes/l-eye-bag-incr', .5), ('eyes/r-eye-bag-incr', .5), ('neck/neck-scale-vert-incr', .6), ('neck/neck-scale-horiz-decr', .4)],
 p_kniesel_alt, dict(torso=.09, arm=.13, leg=.12, foot=.12, fold=.1, collar=.1, hair=h_kniesel, hairh=.035, px=9), 3950, .102, 'old_caucasian_male')

# ---- Ben, the apprentice: 17, long and thin, copper mop, big ears, freckles, orange safety vest two sizes too big over a dark green jumper
def h_ben(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; hl = yb + .4 + .13 * np.sin(x * 9 + 1) + .05 * np.sin(x * 23); back = sm(P['nose'][2] - .95, P['nose'][2] - 1.15, z); k = np.maximum(sm(hl - .03, hl + .07, y), back * sm(yb - .85, yb - .6, y)); ear = (np.abs(x) > .64) & (y < yb + .16) & (y > yb - .5) & (z > P['nose'][2] - 1.5); return np.where(ear, 0, k)
def p_ben(r, p, n, c, li, P):
    x, y, z = p.T
    if r in ('head', 'hand'):
        col = skin(p, n, c, li, P, hexc('#f0c8ae'), .35, .02, seed=19)
        if r == 'hand': return col
        yb = P['eyeL'][1]; fk = .6 * (vnoise(p, 30, 8) > .78) * np.exp(-((y - yb + .22) / .2) ** 2) * (np.abs(x) < .62) * (z > P['nose'][2] - .8); col *= 1 - .3 * fk[:, None] * np.array([.5, 1, 1.2])
        for (a, b) in ((-.36, -.52), (.3, .62), (.12, .7), (-.42, -.4)): k = np.exp(-(((x - a) ** 2 + (y - yb - b) ** 2) / .0011)) * (z > P['nose'][2] - .8); col = col * (1 - .6 * k[:, None]) + .6 * k[:, None] * np.array([.72, .25, .2])
        return hairmix(brows(col, p, P, np.array([.42, .2, .1]), .19, .035), p, P, np.clip(h_ben(p, P), 0, 1), np.array([.3, .12, .05]), np.array([.74, .37, .16]), dirv=(1, .3, 1))
    J = P['J']; neck = J['neck01____head'][1]; jum = hexc('#33473c')
    if r == 'torso':
        col = cloth(p, n, c, jum, 51); w = .12 + np.clip((y - (neck - 2.4)) / 2.4, 0, 1) * .5; v = ~((z > 0) & (np.abs(x) < w) & (y > neck - 2.4)); low = y < J['pelvis.L____head'][1] - .1; v &= ~low; col[v] = cloth(p[v], n[v], c[v], hexc('#e0641e'), 53); st = v & ((np.abs(y - (neck - 2.0)) < .2) | (np.abs(y - (neck - 3.2)) < .2)); col[st] = cloth(p[st], n[st], c[st], hexc('#c9cbc4'), 55); e = v & (z > 0) & (np.abs(np.abs(x) - w - .04) < .05); col[e] = hexc('#5a2b14'); col[low] = cloth(p[low], n[low], c[low], hexc('#3f4d63'), 57); return grime(col, p, .3, 52)
    if r == 'arm': return cloth(p, n, c, jum, 51)
    if r == 'leg': return grime(cloth(p, n, c, hexc('#3f4d63'), 57), p, .4, 54)
    return grime(cloth(p, n, c, hexc('#8a6a3e'), 59), p, .3, 55)
build('ben', [('macrodetails/caucasian-male-young', 1), ('macrodetails/universal-male-young-averagemuscle-minweight', .8), ('macrodetails/universal-male-young-averagemuscle-averageweight', .2)],
 [('head/head-oval', .5), ('head/head-scale-vert-incr', .35), ('nose/nose-scale-vert-incr', .4), ('nose/nose-point-up', .5), ('nose/nose-volume-incr', .35), ('ears/l-ear-scale-incr', .7), ('ears/r-ear-scale-incr', .7), ('ears/l-ear-wing-incr', 1), ('ears/r-ear-wing-incr', 1), ('chin/chin-prominent-decr', .4), ('neck/neck-scale-vert-incr', .6), ('neck/neck-scale-horiz-decr', .4), ('mouth/mouth-lowerlip-volume-incr', .3)],
 p_ben, dict(torso=.2, arm=.15, leg=.14, foot=.14, fold=.16, collar=.1, hair=h_ben, hairh=.1, px=9), 3950, .1, 'young_caucasian_male')
# ---- the structural engineer: about 55, grey suit gone dusty after five years in the cellar, tired eyes; helmet and the long beard are modelled in the scene
def h_wendt(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; hl = yb + .72; back = sm(P['nose'][2] - 1.0, P['nose'][2] - 1.2, z); k = np.maximum(sm(hl - .03, hl + .07, y), back * sm(yb - .85, yb - .6, y)); ear = (np.abs(x) > .68) & (y < yb + .16) & (y > yb - .5) & (z > P['nose'][2] - 1.5); return np.where(ear, 0, k)
def p_wendt(r, p, n, c, li, P):
    x, y, z = p.T
    if r in ('head', 'hand'):
        col = skin(p, n, c, li, P, hexc('#c9a48c'), .5, 1.6, seed=27)
        if r == 'hand': return grime(col, p, .5, 5)
        yb = P['eyeL'][1]; mo = P['mouth']; no = P['nose']; b = np.maximum((1 - sm(no[1] - .2, no[1] - .1, y)) * sm(.02, .1, np.hypot(x / 2.2, y - mo[1]) - .02), sm(.42, .56, np.abs(x)) * (1 - sm(yb - .1, yb + .1, y))) * sm(no[2] - 1.2, no[2] - .95, z) * sm(-.95, -.7, y - mo[1]); return hairmix(brows(col, p, P, np.array([.3, .29, .28]), .2, .055), p, P, np.clip(np.maximum(h_wendt(p, P), b), 0, 1), np.array([.24, .22, .21]), np.array([.68, .66, .62]))
    J = P['J']; neck = J['neck01____head'][1]; su = hexc('#4a4e58')
    if r == 'torso':
        col = cloth(p, n, c, su, 61); w = .06 + np.clip((y - (neck - 2.7)) / 2.7, 0, 1) * .52; o = (z > 0) & (np.abs(x) < w) & (y > neck - 2.7); col[o] = cloth(p[o], n[o], c[o], hexc('#cfcabd'), 63); t = o & (np.abs(x) < .1 + .06 * np.clip((neck - y) / 2.5, 0, 1)); col[t] = cloth(p[t], n[t], c[t], hexc('#7a2430'), 65); la = (z > 0) & (np.abs(np.abs(x) - w - .1) < .11) & (y > neck - 2.7); col[la] *= .78; e = (z > 0) & (np.abs(np.abs(x) - w - .21) < .02) & (y > neck - 2.3); col[e] *= .5; low = y < J['pelvis.L____head'][1] - .2; col[low] = cloth(p[low], n[low], c[low], su * .9, 67); d = sm(.45, .7, fbm(p, 2.4, 71)) * .16; return col * (1 - d[:, None]) + d[:, None] * np.array([.56, .53, .48])
    if r in ('arm', 'leg'): col = cloth(p, n, c, su * (1 if r == 'arm' else .9), 61); d = sm(.45, .7, fbm(p, 2.4, 73)) * .16; return col * (1 - d[:, None]) + d[:, None] * np.array([.56, .53, .48])
    return cloth(p, n, c, hexc('#2a2320'), 69)
build('wendt', [('macrodetails/caucasian-male-old', .75), ('macrodetails/caucasian-male-young', .25), ('macrodetails/universal-male-old-averagemuscle-averageweight', 1)],
 [('head/head-square', .4), ('nose/nose-scale-vert-incr', .4), ('nose/nose-hump-incr', .5), ('nose/nose-volume-incr', .3), ('eyes/l-eye-bag-incr', 1), ('eyes/r-eye-bag-incr', 1), ('head/head-fat-decr', .4), ('mouth/mouth-angles-down', .5)],
 p_wendt, dict(torso=.16, arm=.16, leg=.16, foot=.12, fold=.14, collar=.1, hair=h_wendt, hairh=.06), 4200, .102, 'old_caucasian_male')
# ---- Sabine, the customer: about 52, round friendly face, coral lipstick, white terry robe to the knees, bare and very hairy shins, paper slippers; towel turban and cucumber are modelled in the scene
def h_sabine(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; back = sm(P['nose'][2] - 1.0, P['nose'][2] - 1.2, z); return np.maximum(sm(yb + .5, yb + .6, y), back * sm(yb - .6, yb - .4, y)) * ~((np.abs(x) > .64) & (y < yb + .16) & (y > yb - .5) & (z > P['nose'][2] - 1.5))
def p_sabine(r, p, n, c, li, P):
    x, y, z = p.T
    if r in ('head', 'hand', 'leg'):
        col = skin(p, n, c, li, P, hexc('#e3b698'), .5, .3, makeup=.7 if r == 'head' else 0, seed=33)
        if r == 'head': return hairmix(brows(col, p, P, np.array([.3, .2, .13]), .21, .03), p, P, np.clip(h_sabine(p, P), 0, 1), np.array([.35, .24, .14]), np.array([.62, .46, .28]))
        if r == 'leg':       # the shins: thick short dark hairs, running downwards
            kn = P['J']['lowerleg01.L____head'][1]; m = .12 * (1 - sm(kn - .5, kn + .1, y)) * (.45 + .8 * vnoise(p, 2.2, 90)); s = sm(.66, .76, vnoise(p * [1, .2, 1] + .25 * vnoise(p, 6, 91)[:, None], 48, 92)); s = np.maximum(s, sm(.7, .8, vnoise(p * [1, .16, 1] + .2 * vnoise(p, 5, 93)[:, None], 66, 94))); k = np.clip(m * s, 0, .88)[:, None]; col = col * (1 - k) + k * np.array([.13, .085, .06])
        return col
    J = P['J']; neck = J['neck01____head'][1]
    if r == 'foot': return cloth(p, n, c, hexc('#e59ab0'), 83)
    tw = .84 + .3 * vnoise(p, 30, 85); col = cloth(p, n, c, hexc('#d9d5cb'), 81) * tw[:, None]
    if r == 'torso': w = .05 + np.clip((y - (neck - 1.9)) / 1.9, 0, 1) * .5; o = (z > 0) & (np.abs(x) < w) & (y > neck - 1.9); col[o] = skin(p[o], n[o], c[o], li[o], dict(P, ph=None if P.get('ph') is None else P['ph'][o]), hexc('#e3b698'), .2, .2, seed=33); b = (z > 0) & (np.abs(np.abs(x) - w - .16) < .15); col[b] *= .93; e = (z > 0) & (np.abs(np.abs(x) - w - .32) < .02); col[e] *= .7; be = np.abs(y - (J['pelvis.L____head'][1] + .75)) < .17; col[be] *= .86
    return col
build('sabine', [('macrodetails/caucasian-female-old', .45), ('macrodetails/caucasian-female-young', .55), ('macrodetails/universal-female-old-averagemuscle-averageweight', .5), ('macrodetails/universal-female-young-averagemuscle-maxweight', .5)],
 [('head/head-round', .5), ('nose/nose-volume-incr', .3), ('nose/nose-point-up', .3), ('chin/chin-width-incr', .3), ('mouth/mouth-lowerlip-volume-incr', .4), ('mouth/mouth-upperlip-volume-incr', .3), ('neck/neck-double-incr', .5), ('head/head-fat-incr', .3)],
 p_sabine, dict(torso=.2, arm=.2, foot=.05, skirt=.2, hem=.25, fold=.1, collar=.1, hair=h_sabine, hairh=.04, px=9), 3950, .099, 'middleage_caucasian_female')
# ---- Jacqueline, the beautician: about 32, black hair in a high bun, long lashes, pink tunic, white trousers
def h_jacky(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; hl = yb + .58 + .05 * np.cos(x * 4); back = sm(P['nose'][2] - .95, P['nose'][2] - 1.15, z); k = np.maximum(sm(hl - .03, hl + .06, y), back * sm(yb - .7, yb - .5, y)); ear = (np.abs(x) > .64) & (y < yb + .14) & (y > yb - .48) & (z > P['nose'][2] - 1.4); return np.where(ear, 0, k)
def p_jacky(r, p, n, c, li, P):
    x, y, z = p.T
    if r in ('head', 'hand'):
        col = skin(p, n, c, li, P, hexc('#dcae90'), .25, .02, makeup=1 if r == 'head' else 0, seed=37)
        return col if r == 'hand' else hairmix(brows(col, p, P, np.array([.12, .08, .07]), .2, .04), p, P, np.clip(h_jacky(p, P), 0, 1), np.array([.05, .04, .045]), np.array([.2, .15, .14]))
    J = P['J']; neck = J['neck01____head'][1]; pk = hexc('#d8577f')
    if r in ('torso', 'arm'):
        col = cloth(p, n, c, pk, 87)
        if r == 'torso': w = .05 + np.clip((y - (neck - 1.2)) / 1.2, 0, 1) * .42; o = (z > 0) & (np.abs(x) < w) & (y > neck - 1.2); col[o] = skin(p[o], n[o], c[o], li[o], dict(P, ph=None if P.get('ph') is None else P['ph'][o]), hexc('#dcae90'), .2, .05, seed=37); b = (z > 0) & (np.abs(np.abs(x) - w - .06) < .06) & (y > neck - 1.25); col[b] = hexc('#f1e9ea'); bd = (z > 0) & (np.abs(x + .8) < .3) & (np.abs(y - (neck - 1.6)) < .12); col[bd] = [.95, .94, .92]; low = y < J['pelvis.L____head'][1] - .3; col[low] = cloth(p[low], n[low], c[low], hexc('#e2e0da'), 89)
        return col
    if r == 'leg': return cloth(p, n, c, hexc('#e2e0da'), 89)
    return cloth(p, n, c, hexc('#e8e8e4'), 91)
build('jacky', [('macrodetails/caucasian-female-young', 1), ('macrodetails/universal-female-young-averagemuscle-averageweight', 1)],
 [('head/head-oval', .5), ('nose/nose-scale-vert-incr', .15), ('nose/nose-point-up', .3), ('eyes/l-eye-scale-incr', .35), ('eyes/r-eye-scale-incr', .35), ('mouth/mouth-lowerlip-volume-incr', .5), ('mouth/mouth-upperlip-volume-incr', .5), ('cheek/l-cheek-bones-incr', .3), ('cheek/r-cheek-bones-incr', .3)],
 p_jacky, dict(torso=.14, arm=.15, leg=.14, foot=.14, fold=.12, collar=.1, hair=h_jacky, hairh=.05, px=9), 3950, .098, 'young_caucasian_female')

# ---- Mutti, his mother-in-law: 92, tiny, sunken face, white perm, black cardigan, flowery apron dress
def h_mutti(p, P):
    x, y, z = p.T; yb = P['eyeL'][1]; hl = yb + .55 + .08 * np.sin(x * 8); back = sm(P['nose'][2] - .85, P['nose'][2] - 1.05, z); k = np.maximum(sm(hl - .03, hl + .06, y), back * sm(yb - .55, yb - .35, y)); ear = (np.abs(x) > .64) & (y < yb + .1) & (y > yb - .5) & (z > P['nose'][2] - 1.4); return np.where(ear, 0, k)
def p_mutti(r, p, n, c, li, P):
    x, y, z = p.T
    if r in ('head', 'hand', 'leg'):
        col = skin(p, n, c, li, P, hexc('#dcb39a'), .45, 2.2, seed=41); fl = sm(.7, .8, vnoise(p, 7, 44)) * .3; col *= 1 - fl[:, None] * np.array([.35, .5, .6])
        return hairmix(brows(col, p, P, np.array([.75, .73, .7]), .23, .03), p, P, np.clip(h_mutti(p, P), 0, 1), np.array([.62, .62, .64]), np.array([.95, .95, .95])) if r == 'head' else col
    J = P['J']; neck = J['neck01____head'][1]; blk = hexc('#2e2b33')
    if r == 'arm': return cloth(p, n, c, blk, 95)
    if r == 'foot': return cloth(p, n, c, hexc('#7a5a48'), 97)
    u, v = p[:, 0] * 2.1 + p[:, 2], p[:, 1] * 2.1; base = np.tile(hexc('#5a6f94'), (len(p), 1)); cu, cv = np.floor(u), np.floor(v); fu, fv = u - cu - .5 + .25 * np.sin(cu * 7 + cv * 3), v - cv - .5 + .25 * np.cos(cu * 5 + cv); d = np.hypot(fu, fv); ang = np.arctan2(fv, fu); pet = d < .2 + .07 * np.cos(ang * 5); base[pet] = hexc('#e6d3c2'); base[d < .08] = hexc('#d8a13c'); col = cloth(p, n, c, base, 96)
    if r == 'torso': w = .35 + np.clip((neck - y) / 5, 0, 1) * .25; cd = ~((z > 0) & (np.abs(x) < w)) & (y > J['pelvis.L____head'][1]); col[cd] = cloth(p[cd], n[cd], c[cd], blk, 95)
    return col
build('mutti', [('macrodetails/caucasian-female-old', 1.15), ('macrodetails/universal-female-old-averagemuscle-minweight', 1)],
 [('nose/nose-hump-incr', .8), ('nose/nose-point-down', .7), ('nose/nose-scale-vert-incr', .5), ('chin/chin-prominent-incr', .8), ('cheek/l-cheek-volume-decr', 1), ('cheek/r-cheek-volume-decr', 1), ('head/head-age-incr', 1), ('mouth/mouth-angles-down', .9), ('eyes/l-eye-bag-incr', .8), ('eyes/r-eye-bag-incr', .8), ('neck/neck-scale-horiz-decr', .5)],
 p_mutti, dict(torso=.16, arm=.2, foot=.1, skirt=.16, hem=.1, fold=.12, collar=.1, hair=h_mutti, hairh=.16, px=9), 3950, .086, 'old_caucasian_female')
# ---- the postman who stuck to the wall: tired face, dark blue jacket, yellow shirt
def p_post(r, p, n, c, li, P):
    x, y, z = p.T
    if r in ('head', 'hand'):
        col = skin(p, n, c, li, P, hexc('#c9a48c'), .5, 1.6, seed=27)
        if r == 'hand': return grime(col, p, .5, 5)
        yb = P['eyeL'][1]; mo = P['mouth']; no = P['nose']; b = np.maximum((1 - sm(no[1] - .2, no[1] - .1, y)) * sm(.02, .1, np.hypot(x / 2.2, y - mo[1]) - .02), sm(.42, .56, np.abs(x)) * (1 - sm(yb - .1, yb + .1, y))) * sm(no[2] - 1.2, no[2] - .95, z) * sm(-.95, -.7, y - mo[1]); return hairmix(brows(col, p, P, np.array([.3, .29, .28]), .2, .055), p, P, np.clip(np.maximum(h_wendt(p, P), b), 0, 1), np.array([.24, .22, .21]), np.array([.68, .66, .62]))
    J = P['J']; neck = J['neck01____head'][1]; su = hexc('#26365e')
    if r == 'torso':
        col = cloth(p, n, c, su, 61); w = .06 + np.clip((y - (neck - 2.7)) / 2.7, 0, 1) * .52; o = (z > 0) & (np.abs(x) < w) & (y > neck - 2.7); col[o] = cloth(p[o], n[o], c[o], hexc('#d9a928'), 63); t = o & (np.abs(x) < .1 + .06 * np.clip((neck - y) / 2.5, 0, 1)); col[t] = cloth(p[t], n[t], c[t], hexc('#d9a928'), 65); la = (z > 0) & (np.abs(np.abs(x) - w - .1) < .11) & (y > neck - 2.7); col[la] *= .78; e = (z > 0) & (np.abs(np.abs(x) - w - .21) < .02) & (y > neck - 2.3); col[e] *= .5; low = y < J['pelvis.L____head'][1] - .2; col[low] = cloth(p[low], n[low], c[low], su * .9, 67); d = sm(.45, .7, fbm(p, 2.4, 71)) * .16; return col * (1 - d[:, None]) + d[:, None] * np.array([.56, .53, .48])
    if r in ('arm', 'leg'): col = cloth(p, n, c, su * (1 if r == 'arm' else .9), 61); d = sm(.45, .7, fbm(p, 2.4, 73)) * .16; return col * (1 - d[:, None]) + d[:, None] * np.array([.56, .53, .48])
    return cloth(p, n, c, hexc('#1d1b1a'), 69)
build('post', [('macrodetails/caucasian-male-old', .75), ('macrodetails/caucasian-male-young', .25), ('macrodetails/universal-male-old-averagemuscle-averageweight', 1)],
 [('head/head-square', .4), ('nose/nose-scale-vert-incr', .4), ('nose/nose-hump-incr', .9), ('chin/chin-width-decr', .4), ('nose/nose-volume-incr', .3), ('eyes/l-eye-bag-incr', 1), ('eyes/r-eye-bag-incr', 1), ('head/head-fat-decr', .4), ('mouth/mouth-angles-down', .5)],
 p_post, dict(torso=.16, arm=.16, leg=.16, foot=.12, fold=.14, collar=.1, hair=h_wendt, hairh=.03, px=9), 3950, .102, 'old_caucasian_male')
