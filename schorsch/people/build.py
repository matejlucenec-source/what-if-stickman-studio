#!/usr/bin/env python3
"""Real human figures for the retro-game look. Body, face shapes, rig: MakeHuman base mesh + targets (CC0). Skin, cloth, hair: painted here from the 3D position of every texel.
python3 build.py <makehuman/data dir> -> build3d/people/<name>.json + <name>.png. Own invented people, nobody real."""
import heapq, json, math, os, sys
import numpy as np
from PIL import Image, ImageFilter
D = sys.argv[1]; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); OUT = os.path.join(ROOT, 'build3d', 'people')
V, UV, F, FT, G = [], [], [], [], []; g = ''
for l in open(D + '/3dobjs/base.obj'):
    p = l.split()
    if not p: continue
    if p[0] == 'v': V.append([float(x) for x in p[1:4]])
    elif p[0] == 'vt': UV.append([float(x) for x in p[1:3]])
    elif p[0] == 'g': g = p[1]
    elif p[0] == 'f': a = [q.split('/') for q in p[1:]]; F.append([int(q[0]) - 1 for q in a]); FT.append([int(q[1]) - 1 for q in a]); G.append(g)
V = np.array(V); UV = np.array(UV); nV = len(V)
def target(n):
    d = np.zeros((nV, 3))
    for l in open(f'{D}/targets/{n}.target'):
        if l[0] in '#\n': continue
        p = l.split(); d[int(p[0])] = [float(x) for x in p[1:4]]
    return d
UV0 = UV.copy(); rig = json.load(open(D + '/rigs/default.mhskel')); wts = json.load(open(D + '/rigs/default_weights.mhw'))['weights']
UNITS = {'open': [('mouth-open', 1)], 'oo': [('mouth-pursing', .8), ('mouth-open', .25)], 'ee': [('mouth-retraction', .7), ('mouth-parling', .5)], 'smile': [('mouth-corner-puller', 1)], 'frown': [('mouth-depression', .9)],
 'blink': [('eye-left-closure', 1), ('eye-right-closure', 1)], 'wide': [('eye-left-opened-up', 1), ('eye-right-opened-up', 1)], 'browup': [('eyebrows-left-up', 1), ('eyebrows-right-up', 1)], 'worry': [('eyebrows-left-inner-up', 1), ('eyebrows-right-inner-up', 1)], 'angry': [('eyebrows-left-down', 1), ('eyebrows-right-down', 1)], 'browR': [('eyebrows-right-up', 1), ('eyebrows-right-extern-up', .8)]}
def vnoise(P, s, seed):      # smooth 3D value noise, 0..1
    P = P * s + seed * 17.31; i = np.floor(P).astype(np.int64); f = P - i; f = f * f * (3 - 2 * f); r = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); k = i + o; h = (k[..., 0] * 374761393 + k[..., 1] * 668265263 + k[..., 2] * 2147483647 + seed * 974711) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 16)) & 0xffff) / 65535.; w = np.prod(np.where(o, f, 1 - f), -1); r = r + h * w
    return r
fbm = lambda P, s, seed, n=4: sum(vnoise(P, s * 2 ** k, seed + k) * .5 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def simplify(pos, tri, tuv, reg, keep, goal):
    """half-edge collapse (quadric error): vertices are only removed, never moved, so weights and face shapes stay valid"""
    n = len(pos); fs = [list(t) for t in tri]; us = [list(t) for t in tuv]; alive = [True] * len(fs); vf = [set() for _ in range(n)]; Qd = np.zeros((n, 4, 4)); uvof = [set() for _ in range(n)]; rg = [set() for _ in range(n)]
    for i, t in enumerate(fs):
        a, b, c = pos[t]; m = np.cross(b - a, c - a); A = np.linalg.norm(m) + 1e-12; m = m / A; q = np.append(m, -m @ a); K = np.outer(q, q) * A
        for k, v in enumerate(t): vf[v].add(i); Qd[v] += K; uvof[v].add(us[i][k]); rg[v].add(reg[i])
    border = [False] * n; E = {}
    for t in fs:
        for k in range(3): e = tuple(sorted((t[k], t[(k + 1) % 3]))); E[e] = E.get(e, 0) + 1
    for (a, b), c in E.items():
        if c != 2: border[a] = border[b] = True
    fixed = [border[v] or len(uvof[v]) > 1 or len(rg[v]) > 1 for v in range(n)]
    def nb(v): return {w for i in vf[v] for w in fs[i]} - {v}
    def best(v):
        if fixed[v]: return None
        o = None
        for u in nb(v):
            p = np.append(pos[u], 1); c = (p @ Qd[v] @ p + 3e-4 * ((pos[u] - pos[v]) ** 2).sum() ** 2) * keep[v]
            if o is None or c < o[0]: o = (c, u)
        return o
    H = []; ver = [0] * n
    for v in range(n):
        if vf[v]: o = best(v); o and H.append((o[0], v, o[1], 0))
    heapq.heapify(H); cnt = len(fs)
    while H and cnt > goal:
        c, v, u, k = heapq.heappop(H)
        if k != ver[v] or not vf[v] or not vf[u]: continue
        if len(nb(v) & nb(u)) != 2: continue
        uvu = next((us[i][fs[i].index(u)] for i in vf[v] if u in fs[i]), None); ok = True
        for i in vf[v]:
            if u in fs[i]: continue
            t = fs[i]; q = [u if w == v else w for w in t]; n0 = np.cross(pos[t[1]] - pos[t[0]], pos[t[2]] - pos[t[0]]); n1 = np.cross(pos[q[1]] - pos[q[0]], pos[q[2]] - pos[q[0]])
            if n0 @ n1 <= .25 * np.linalg.norm(n0) * np.linalg.norm(n1): ok = False; break
        if not ok: continue
        for i in list(vf[v]):
            if u in fs[i]:
                alive[i] = False; cnt -= 1
                for w in fs[i]: vf[w].discard(i)
            else: k_ = fs[i].index(v); fs[i][k_] = u; us[i][k_] = uvu; vf[u].add(i)
        vf[v] = set(); Qd[u] += Qd[v]
        for w in nb(u) | {u}:
            ver[w] += 1; o = best(w)
            if o: heapq.heappush(H, (o[0], w, o[1], ver[w]))
    ix = [i for i in range(len(fs)) if alive[i]]; return np.array([fs[i] for i in ix]), np.array([us[i] for i in ix]), np.array([reg[i] for i in ix])
def raster(pos, tri, tuv, attrs, N):
    out = [np.zeros((2 * N, N, a.shape[1])) for a in attrs]; mask = np.zeros((2 * N, N), bool)
    for t, u in zip(tri, tuv):
        q = UV[u] * [N, -N] + [0, N]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, [N, 2 * N]); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = q; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        l0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d; l1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; l2 = 1 - l0 - l1; m = (l0 > -.06) & (l1 > -.06) & (l2 > -.06)
        for o, at in zip(out, attrs): o[y0:y1, x0:x1][m] = l0[m][:, None] * at[t[0]] + l1[m][:, None] * at[t[1]] + l2[m][:, None] * at[t[2]]
        mask[y0:y1, x0:x1] |= m
    return out, mask
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
def build(name, macro, detail, paint, puff, goal, scale, photo=None):
    if len(sys.argv) > 2 and name not in sys.argv[2:]: return
    global UV; UV = UV0.copy(); X = V.copy(); [X.__iadd__(target(n) * w) for n, w in macro + detail]; J = {k: X[v].mean(0) for k, v in rig['joints'].items()}; morph = {k: sum(target('expression/units/caucasian/' + n) * w for n, w in u) for k, u in UNITS.items()}
    dom = np.full(nV, '', object); dw = np.zeros(nV)
    for b, l in wts.items():
        for v, w in l:
            if w > dw[v]: dw[v] = w; dom[v] = b
    def region(f):
        d = [dom[v] for v in f]; c = X[f].mean(0); b = max(set(d), key=d.count)
        if c[1] > J['neck01____head'][1] + puff.get('collar', .25): return 'head'
        if any(k in b for k in ('finger', 'metacarpal', 'wrist')): return 'hand'
        if any(k in b for k in ('foot', 'toe')): return 'foot'
        if 'leg' in b or 'pelvis' in b and c[1] < J['pelvis.L____head'][1]: return 'leg'
        if 'arm' in b or 'shoulder' in b and abs(c[0]) > abs(J['upperarm01.L____head'][0]) * .93: return 'arm'
        return 'torso'
    bf = [i for i, q in enumerate(G) if q == 'body']; sk = [i for i, q in enumerate(G) if q == 'helper-skirt'] if puff.get('skirt') else []; tri, tuv, reg, qy = [], [], [], []
    for i in bf + sk:
        r = 'skirt' if i in sk else region(F[i]); a, t = F[i], FT[i]
        for k in range(1, len(a) - 1): tri.append([a[0], a[k], a[k + 1]]); tuv.append([t[0], t[k], t[k + 1]]); reg.append(r); qy.append(X[a][:, 1].mean())
    tri = np.array(tri); tuv = np.array(tuv); reg = np.array(reg); knee = J['lowerleg01.L____head'][1]; hem = puff.get('hem')
    if sk:      # coat or gown: cut at the hem, drop the thighs under it, give it a texture strip of its own (lower third of the sheet)
        hy = knee + hem; cy = np.array(qy); k = ~((reg == 'skirt') & (cy < hy)) & ~((reg == 'leg') & (cy > hy + 1.2)); tri, tuv, reg = tri[k], tuv[k], reg[k]; new = []; base = len(UV); s_ = reg == 'skirt'; q = X[tri[s_]]; an = np.arctan2(q[:, :, 0], q[:, :, 2]) / (2 * np.pi) + .5; wr = np.ptp(an, 1) > .5; an[wr] = np.where(an[wr] < .5, an[wr] + 1, an[wr]); hi, lo_ = q[:, :, 1].max(), q[:, :, 1].min(); vv = (q[:, :, 1] - lo_) / (hi - lo_); keys = {}; nt = []
        for tr, aa, hh in zip(tri[s_], an, vv):
            row = []
            for v_, a_, h_ in zip(tr, aa, hh):
                kk = (v_, round(a_, 4))
                if kk not in keys: keys[kk] = base + len(new); new.append([.02 + a_ * .9, -.98 + h_ * .94])
                row.append(keys[kk])
            nt.append(row)
        tuv[s_] = nt; UV = np.vstack([UV, new])
    N = np.zeros((nV, 3)); m = np.cross(X[tri[:, 1]] - X[tri[:, 0]], X[tri[:, 2]] - X[tri[:, 0]]); [np.add.at(N, tri[:, k], m) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    # creases: how far a vertex lies under the smoothed surface, at two scales
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); S = X.copy(); cur = []
    for it in range(1, 25):
        A = np.zeros((nV, 3)); c = np.zeros(nV); np.add.at(A, e[:, 0], S[e[:, 1]]); np.add.at(A, e[:, 1], S[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); k = c > 0; S[k] = .5 * S[k] + .5 * A[k] / c[k, None]
        if it in (4, 24): cur.append(((S - X) * N).sum(1))
    cur = np.stack(cur, 1); Y = X.copy(); off = np.zeros(nV)
    for r in set(reg): np.maximum.at(off, tri[reg == r].ravel(), puff.get(r, 0))
    cl = np.unique(tri[np.isin(reg, ['torso', 'arm', 'leg', 'foot', 'skirt'])]); Y[cl] += N[cl] * off[cl][:, None]; lo = fbm(X[cl], 1.1, 5, 2) - .5; Y[cl] += N[cl] * (lo * puff.get('fold', .16))[:, None]
    ft = np.unique(tri[reg == 'foot'])      # toes -> shoe
    fe = np.concatenate([tri[reg == 'foot'][:, [0, 1]], tri[reg == 'foot'][:, [1, 2]], tri[reg == 'foot'][:, [2, 0]]]); Z = Y.copy()
    for _ in range(26): A = np.zeros((nV, 3)); c = np.zeros(nV); np.add.at(A, fe[:, 0], Z[fe[:, 1]]); np.add.at(A, fe[:, 1], Z[fe[:, 0]]); np.add.at(c, fe[:, 0], 1); np.add.at(c, fe[:, 1], 1); k = (c > 0) & (Y[:, 1] < J['foot.L____head'][1] + .1); Z[k] = .5 * Z[k] + .5 * A[k] / c[k, None]
    k = np.zeros(nV, bool); k[ft] = 1; k &= Y[:, 1] < J['foot.L____head'][1] + .1; Y[k] = Z[k] + N[k] * .2; Y[k, 1] = np.maximum(Y[k, 1], X[ft][:, 1].min() - .1)
    rid = {r: i for i, r in enumerate(sorted(set(reg)))}; R1 = np.array([rid[r] for r in reg]); NN = 1024
    P = dict(eyeL=J['eye.L____head'], eyeR=J['eye.R____head'], J=J, X=X); hv = np.unique(tri[reg == 'head']); fr = hv[np.abs(X[hv][:, 0]) < .15]; P['nose'] = X[fr[np.argmax(X[fr][:, 2])]]; P['top'] = X[hv][:, 1].max(); lp = [target('mouth/' + q) for q in ('mouth-lowerlip-volume-incr', 'mouth-upperlip-volume-incr')]; li = np.minimum(1, sum(np.linalg.norm(q, axis=1) / np.linalg.norm(q, axis=1).max() for q in lp)); lv = li > .5; P['mouth'] = X[lv].mean(0); hr = puff.get('hair'); P['hairk'] = None
    if hr is not None:      # hair has volume: push the scalp out where the painter puts hair
        hk = hr(X[hv], P); q = X[hv]; nr = (np.abs(q[:, 0]) > .56) & (q[:, 1] < P['eyeL'][1] + .28); hk = np.where(nr, 0, hk) * sm(P['eyeL'][1] - .75, P['eyeL'][1] - .1, q[:, 1]); Y[hv] += (N[hv] * [1, 1.05, 1]) * (hk * puff['hairh'])[:, None]
    img = np.zeros((NN * 2, NN, 3)); full = np.zeros((NN * 2, NN), bool)
    if photo:       # real skin photo (MakeHuman skins, CC0) on the original UVs, with stronger local contrast: pores, wrinkles, blotches
        ph = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skins', photo + '.jpg')).convert('RGB').resize((NN, NN), Image.LANCZOS); a = np.asarray(ph) / 255.; b1 = np.asarray(ph.filter(ImageFilter.GaussianBlur(4))) / 255.; b2 = np.asarray(ph.filter(ImageFilter.GaussianBlur(22))) / 255.; PH = np.zeros((NN * 2, NN, 3)); PH[:NN] = np.clip(a + (1.1 if 'old' in photo else .6) * (a - b1) + (.75 if 'old' in photo else .35) * (b1 - b2), 0, 1)
    rmap = np.zeros((NN * 2, NN), np.uint8)
    for r in rid:
        k = reg == r; (p, n, c, l), mk = raster(X, tri[k], tuv[k], [X, N, cur, li[:, None]], NN); P['ph'] = PH[mk] if photo else None; col = paint(r, p[mk], n[mk], c[mk], l[mk][:, 0], P); img[mk] = np.clip(col, 0, 1); full |= mk; rmap[mk] = {'head': 1, 'hand': 3}.get(r, puff.get('px', 1))
    im = Image.fromarray((img * 255).astype('uint8'))
    for _ in range(12):       # bleed over the seams
        a = np.asarray(im).copy(); b = np.asarray(im.filter(ImageFilter.MaxFilter(3))); a[~full] = b[~full]; full |= (a.sum(-1) > 0); im = Image.fromarray(a)
    if puff.get('px'):       # the retro look: cloth in big square texels, face stays a sharp photo
        a = np.asarray(im).copy(); yy, xx = np.mgrid[0:2 * NN, 0:NN]; rr = np.asarray(Image.fromarray(rmap).filter(ImageFilter.MaxFilter(9))).astype(int); rr = np.where(rmap == 1, 1, np.maximum(rr, 1)); a = a[np.minimum(yy // rr * rr + rr // 2, 2 * NN - 1), np.minimum(xx // rr * rr + rr // 2, NN - 1)]; im = Image.fromarray(a)
    im.resize((1024, 2048) if photo else (512, 1024), Image.LANCZOS).save(f'{OUT}/{name}.png')
    keep = np.ones(nV); face = np.max([np.abs(q).sum(1) for q in morph.values()], 0) > .004; keep[hv] = 30; keep[face] = 26; keep[hv[X[hv][:, 1] > P['eyeL'][1] + .25]] = 600 if puff.get('px') else 30; keep[li > .3] = 80; keep[hv[(np.abs(X[hv][:, 0]) > .62) & (np.abs(X[hv][:, 1] - P['eyeL'][1] + .15) < .5)]] = 160; ed = np.linalg.norm(X - P['eyeL'], axis=1) < .32; ed |= np.linalg.norm(X - P['eyeR'], axis=1) < .32; keep[ed] = 90
    t2, u2, r2 = simplify(Y, tri, tuv, R1, keep, goal); print(name, 'triangles', len(tri), '->', len(t2))
    # hair: the scalp once more, pushed out
    corner = {}; vi, ui, idx = [], [], []
    for a, u in zip(t2, u2):
        for x, y in zip(a, u):
            if (x, y) not in corner: corner[(x, y)] = len(vi); vi.append(x); ui.append(y)
            idx.append(corner[(x, y)])
    vi = np.array(vi); ui = np.array(ui)
    # rig: fold the tiny bones into their big parents
    BIG = ['root', 'spine05', 'spine04', 'spine03', 'spine02', 'spine01', 'neck01', 'neck02', 'neck03', 'head', 'clavicle.L', 'clavicle.R', 'shoulder01.L', 'shoulder01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R', 'upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'foot.L', 'foot.R'] + [f'finger{i}-{j}.{s}' for i in range(1, 6) for j in (1, 2, 3) for s in 'LR']
    ALT = {f'{a}02.{s}': f'{a}01.{s}' for a in ('upperarm', 'lowerarm', 'upperleg', 'lowerleg') for s in 'LR'}; bones = rig['bones']
    def up(b):
        if b in ALT: return ALT[b]
        while b not in BIG: b = bones[b]['parent']; b = ALT.get(b, b)
        return b
    BI = {b: i for i, b in enumerate(BIG)}; W = np.zeros((nV, len(BIG)))
    for b, l in wts.items():
        j = BI[up(b)]
        for v, w in l: W[v, j] += w
    o = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, o, 1); ww /= ww.sum(1, keepdims=True) + 1e-9
    par = lambda b: None if bones[b]['parent'] is None else up(bones[b]['parent'])
    eyes = [dict(c=P[k].tolist(), r=float(np.ptp(X[np.unique([q for i, h in enumerate(G) if h == f'helper-{s}-eye' for q in F[i]])][:, 1]) / 2), ctr=X[np.unique([q for i, h in enumerate(G) if h == f'helper-{s}-eye' for q in F[i]])].mean(0).tolist()) for k, s in (('eyeL', 'l'), ('eyeR', 'r'))]
    rd = lambda a, n=4: np.round(np.asarray(a, float), n).ravel().tolist(); mo = {}
    for k, q in morph.items(): mo[k] = rd(q[vi] * scale)
    scalp = [i for i in range(len(tri)) if reg[i] == 'head']; hs = dict(p=rd(X * scale)) if False else None
    teeth = {}
    for nme in ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue'):
        fs = [F[i] for i, q in enumerate(G) if q == nme]; ids = sorted({v for q in fs for v in q}); mp = {v: i for i, v in enumerate(ids)}; teeth[nme[7:]] = dict(p=rd(X[ids] * scale), open=rd(morph['open'][ids] * scale), i=[mp[q[k]] for q in fs for a in range(1, len(q) - 1) for k in (0, a, a + 1)])
    json.dump(dict(name=name, p=rd(Y[vi] * scale), uv=rd(UV[ui] * [1, .5] + [0, .5]), i=idx, reg=[int(x) for x in r2], regs=rid, si=o[vi].ravel().tolist(), sw=rd(ww[vi], 3), morph=mo, teeth=teeth, bones=[dict(n=b, par=par(b), h=rd(J[bones[b]['head']] * scale), t=rd(J[bones[b]['tail']] * scale)) for b in BIG], eyes=[dict(c=rd(np.array(q['ctr']) * scale), r=round(q['r'] * scale, 4)) for q in eyes], nose=rd(P['nose'] * scale), top=round(P['top'] * scale, 4), foot=round(float(X[np.unique(tri)][:, 1].min() * scale), 4)), open(f'{OUT}/{name}.json', 'w'), separators=(',', ':'))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cast.py')).read())
