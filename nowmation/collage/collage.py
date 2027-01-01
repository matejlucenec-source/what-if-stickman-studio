#!/usr/bin/env python3
"""Paper-collage engine: the look of GET NEW INFOS only (owner 2026-12-24: every channel its own engine).
    python3 collage.py item.json out [--fmt 16x9|9x16] [--preview] [--stills 1.0,4.2,...]
Real photos cut out with scissors, halftone, torn paper, labels, marker circles; stop motion on 12 frames a second.
Item: {"slug","mood","post":{"en":{title,description,hashtags}}, "scenes":[{"say","bg":[paper, sheet, side], "items":[...], "labels":[...], "marks":[...]}]}
  item  {"img","x","y","h" (fractions), "rot","in":"slam|left|right|up|down|drop","at", "n","dx","dy" (stack), "bw":true, "idle":"shake"}
  label {"t","x","y","size" (fraction of height),"style":"white|black|yellow|red|type","rot","at","from","to","fmt" (running number, {} in t)}
  mark  {"type":"circle|arrow|cross|under","x","y","r"| "x2","y2","at","col"}
"at": seconds from the scene start, or a word of "say" ("@coffee"): the thing lands exactly when the voice says it."""
import argparse, json, math, os, random, re, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
FONTS = {'block': 'ArchivoBlack-Regular.ttf', 'serif': 'CrimsonText-Bold.ttf', 'tall': 'Anton-Regular.ttf'}
PAPER = {'cream': (244, 232, 208), 'red': (226, 58, 42), 'navy': (24, 52, 92), 'yellow': (250, 200, 32), 'teal': (28, 128, 122), 'pink': (240, 150, 150), 'ink': (26, 26, 32), 'sky': (120, 180, 214)}
INKED = {'white': ((255, 255, 255), (18, 18, 22)), 'black': ((18, 18, 22), (255, 255, 255)), 'yellow': ((255, 214, 0), (18, 18, 22)), 'red': ((226, 48, 36), (255, 255, 255)), 'type': ((250, 244, 230), (40, 34, 30))}
SFPS, FPS = 60, 60          # smooth (owner 2026-12-24: "sekané"); before: 12 pictures a second like stop motion
font = lambda n, s: ImageFont.truetype(os.path.join(ROOT, 'fonts', FONTS[n]), int(s))


def paper(w, h, col, seed=1, amt=8):
    g = np.random.default_rng(seed); n = cv2.GaussianBlur(g.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2) * amt
    n += cv2.resize(g.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * amt * .5
    return np.clip(np.array(col, np.float32)[None, None] + n[..., None], 0, 255).astype(np.uint8)


def torn_mask(w, h, side, frac, seed):
    """mask of a torn sheet that covers `frac` of the frame from one side"""
    r = random.Random(seed); m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); n = 60
    if side in ('right', 'left'):
        e = [(w * ((1 - frac) if side == 'right' else frac) + r.uniform(-9, 9) + 18 * math.sin(i * .35 + seed), h * i / n) for i in range(n + 1)]
        d.polygon(e + ([(w, h), (w, 0)] if side == 'right' else [(0, h), (0, 0)]), fill=255)
    else:
        e = [(w * i / n, h * ((1 - frac) if side == 'bottom' else frac) + r.uniform(-9, 9) + 14 * math.sin(i * .3 + seed)) for i in range(n + 1)]
        d.polygon(e + ([(w, h), (0, h)] if side == 'bottom' else [(w, 0), (0, 0)]), fill=255)
    return m


def background(w, h, bg, seed):
    base, sheet, side = (list(bg) + ['right'])[:3]; im = Image.fromarray(paper(w, h, PAPER[base], seed)); m = torn_mask(w, h, side, .5 if side in ('left', 'right') else (.42 if h > w else .3), seed)
    im.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v * 4 // 10)); im.paste((255, 253, 247), (0, 0), m.filter(ImageFilter.MaxFilter(13))); im.paste(Image.fromarray(paper(w, h, PAPER[sheet], seed + 9)), (0, 0), m)
    return np.asarray(im).copy()


def finish(rgb, mask, edge, shadow=12):
    """white scissor edge + soft shadow -> premultiplied float-free sprite (uint8 rgb, uint8 alpha)"""
    p = edge + shadow * 3; w, h = mask.width + 2 * p, mask.height + 2 * p; m = Image.new('L', (w, h)); m.paste(mask, (p, p)); c = Image.new('RGB', (w, h)); c.paste(rgb, (p, p))
    out = Image.new('RGBA', (w, h)); s = Image.new('L', (w, h)); s.paste(m, (shadow * 2 // 3, shadow)); out.paste((0, 0, 0, 120), (0, 0), s.filter(ImageFilter.GaussianBlur(shadow * .7)).point(lambda v: v))
    sh = s.filter(ImageFilter.GaussianBlur(shadow * .7)).point(lambda v: int(v * .45)); out = Image.merge('RGBA', (*Image.new('RGB', (w, h)).split(), sh))
    if edge: e = m.filter(ImageFilter.MaxFilter(edge * 2 + 1)).filter(ImageFilter.GaussianBlur(1)); out.paste((255, 253, 247, 255), (0, 0), e)
    out.paste(c, (0, 0), m.filter(ImageFilter.GaussianBlur(.6))); return np.asarray(out).copy()


_sess = [None]
def cutout(path):
    """scissors: background removed once, cached next to the photo"""
    c = path.rsplit('.', 1)[0] + '_cut.png'
    if not os.path.exists(c):
        from rembg import new_session, remove
        _sess[0] = _sess[0] or new_session('u2net'); im = Image.open(path).convert('RGB'); im.thumbnail((1400, 1400)); o = remove(im, session=_sess[0])
        g = np.asarray(im).min(2); edge = np.concatenate([g[0], g[:, 0], g[:, -1]])
        if np.median(edge) > 238:                          # studio photo on white: flood fill keeps thin parts (fingers) that the model drops
            ff = np.where(g > 236, 255, 0).astype(np.uint8); fm = np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8)
            for x_, y_ in [(x, 0) for x in range(0, g.shape[1], 9)] + [(0, y) for y in range(0, g.shape[0], 9)] + [(g.shape[1] - 1, y) for y in range(0, g.shape[0], 9)]:
                if ff[y_, x_] == 255: cv2.floodFill(ff, fm, (x_, y_), 128)
            o = im.convert('RGBA'); o.putalpha(Image.fromarray(np.where(ff == 128, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)))
        a = np.asarray(o.split()[3]); n, lab, st, _ = cv2.connectedComponentsWithStats((a > 110).astype(np.uint8)); keep = [i for i in range(1, n) if st[i, 4] > .04 * st[1:, 4].max()] if n > 1 else []
        o.putalpha(Image.fromarray(np.where(np.isin(lab, keep), a, 0).astype(np.uint8))); o.crop(o.getbbox()).save(c)
    return Image.open(c)


def photo_sprite(path, h, bw, H):
    if bw == 'print':                                    # the whole photo as a white-framed print
        o = Image.open(path).convert('L'); o = ImageOps.autocontrast(o.resize((int(o.width * h / o.height), int(h)), Image.LANCZOS), cutoff=1).convert('RGB'); return finish(o, Image.new('L', o.size, 255), max(8, int(H * .016)))
    o = cutout(path); o = o.resize((max(2, int(o.width * h / o.height)), int(h)), Image.LANCZOS); m = o.split()[3].point(lambda v: 255 if v > 120 else 0); c = o.convert('RGB')
    if bw and bw != 'raw':
        g = np.asarray(ImageOps.autocontrast(c.convert('L'), cutoff=1), np.float32); Y, X = np.mgrid[0:g.shape[0], 0:g.shape[1]]; k = .75 * 1080 / H
        c = Image.fromarray(np.clip(g * 1.06 + (np.sin((X + Y) * k) + np.sin((X - Y) * k)) * 20 * (g < 215), 0, 255).astype(np.uint8)).convert('RGB')
    elif bw != 'raw': c = ImageOps.autocontrast(c, cutoff=1)
    return finish(c, m, max(4, int(H * .008)))


def label_sprite(text, size, style, H, seed=0):
    col, fg = INKED[style]; f = font('serif' if style == 'type' else 'block', size); pad = int(size * .32); lines = text.split('|'); w = int(max(f.getlength(l) for l in lines)) + 2 * pad; h = int(size * 1.22 * len(lines) + size * .3)
    m = Image.new('L', (w, h)); r = random.Random(seed + len(text)); j = lambda k: r.uniform(0, k)
    ImageDraw.Draw(m).polygon([(j(6), j(8)), (w - j(6), j(8)), (w - j(10), h - j(8)), (j(8), h - j(8))], fill=255); im = Image.fromarray(paper(w, h, col, seed + 3, 4)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text((pad, size * .15 + size * 1.22 * (i + .5)), l, font=f, fill=fg, anchor='lm')
    return finish(im, m, 0, max(6, int(H * .009)))


def blend(frame, spr, cx, cy, rot=0.0, k=1.0, alpha=1.0):
    h, w = spr.shape[:2]; H, W = frame.shape[:2]; a = math.radians(rot); c, s = math.cos(a) * k, math.sin(a) * k
    bw, bh = int(abs(w * c) + abs(h * s)) + 2, int(abs(w * s) + abs(h * c)) + 2; x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + bw), min(H, y0 + bh)
    if X1 <= X0 or Y1 <= Y0: return
    M = np.float32([[c, s, bw / 2 - c * w / 2 - s * h / 2 + x0 - X0], [-s, c, bh / 2 + s * w / 2 - c * h / 2 + y0 - Y0]])
    r = cv2.warpAffine(spr, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR if k <= 1.3 else cv2.INTER_NEAREST); al = r[..., 3:].astype(np.uint16)
    if alpha < 1: al = (al * alpha).astype(np.uint16)
    roi = frame[Y0:Y1, X0:X1]; roi[:] = ((r[..., :3].astype(np.uint16) * al + roi.astype(np.uint16) * (255 - al) + 127) // 255).astype(np.uint8)


def enter(kind, u, W, H):
    """offset, scale, extra rotation at u seconds after the entrance (None = not there yet)"""
    if u < 0: return None
    p = min(1, u / .25); e = 1 - (1 - p) ** 3; o = math.sin(p * math.pi) * .06
    if kind == 'slam': return 0, 0, 1 + .75 * (1 - e) - o * .5, (1 - e) * 9
    d = {'left': (-1, 0), 'right': (1, 0), 'up': (0, 1), 'down': (0, -1), 'drop': (0, -1)}[kind]
    if kind == 'drop': b = abs(math.cos(min(u / .5, 1) * math.pi * 1.5)) * (1 - min(u / .5, 1)); return 0, -b * H * .9, 1, b * 14
    return d[0] * W * (1 - e - o), d[1] * H * (1 - e - o), 1, (1 - e) * 8


def marker(frame, mk, u, W, H, seed):
    if u < 0: return
    p = min(1, u / .35); S = 4; col = {'yellow': (255, 214, 0), 'red': (226, 40, 32), 'white': (255, 255, 255), 'ink': (18, 18, 22)}[mk.get('col', 'yellow')]; r = random.Random(seed); wd = max(4, int(H * .011)); P = []
    x, y = mk['x'] * W, mk['y'] * H
    if mk['type'] == 'circle': R = mk['r'] * H; n = int(120 * p); P = [[(x + R * (1.12 + .0006 * i) * math.cos(i * .062 - 2), y + R * (.94 + .0008 * i) * math.sin(i * .062 - 2)) for i in range(n)]]
    elif mk['type'] == 'cross': R = mk['r'] * H; P = [[(x - R, y - R * .8), (x - R + 2 * R * min(1, p * 2), y - R * .8 + 1.6 * R * min(1, p * 2))]] + ([[(x + R, y - R * .85), (x + R - 2 * R * (p * 2 - 1), y - R * .85 + 1.7 * R * (p * 2 - 1))]] if p > .5 else []); wd *= 2
    else:
        x2, y2 = mk['x2'] * W, mk['y2'] * H; b = 0 if mk['type'] == 'under' else .22; mx, my = (x + x2) / 2 - (y2 - y) * b, (y + y2) / 2 + (x2 - x) * b; q = lambda t: ((1 - t) ** 2 * x + 2 * t * (1 - t) * mx + t * t * x2, (1 - t) ** 2 * y + 2 * t * (1 - t) * my + t * t * y2)
        P = [[q(p * i / 30) for i in range(31)]]
        if mk['type'] == 'arrow' and p >= 1: a = math.atan2(y2 - q(.9)[1], x2 - q(.9)[0]); L = H * .05; P += [[(x2 - L * math.cos(a + s), y2 - L * math.sin(a + s)), (x2, y2)] for s in (.55, -.55)]
    for l in P:
        if len(l) > 1:
            pts = np.int32([[(a + r.uniform(-1, 1)) * S, (b_ + r.uniform(-1, 1)) * S] for a, b_ in l])
            cv2.polylines(frame, [pts], False, (20, 20, 24), wd + 5, cv2.LINE_AA, 2); cv2.polylines(frame, [pts], False, col, wd, cv2.LINE_AA, 2)


def phrases(words, n=5):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or (sum(len(x[2]) for x in cur) > 17 and n < 5) or re.search(r'[.!?:…]$', w[2]) or (len(cur) >= 3 and w[2].endswith(',')): out.append(cur); cur = []
    if cur: out[-1 if out and len(cur) == 1 else len(out):] = [out[-1] + cur] if out and len(cur) == 1 else [cur]
    return [(p[0][0], p[-1][1], ' '.join(x[2] for x in p)) for p in out]


def at_time(v, words, dflt=0.0):
    if v is None: return dflt
    if isinstance(v, (int, float)): return float(v)
    k = re.sub(r'\W', '', v).lower()
    for a, b, w in words:
        if re.sub(r'\W', '', w).lower().startswith(k): return max(0, a - .06)
    print('word not found:', v); return dflt


def sprites(it, W, H, photos):
    S = []
    for i, sc in enumerate(it['scenes']):
        S.append(([photo_sprite(photos[q['img']], q['h'] * H, q.get('bw', True), H) for q in sc.get('items', [])], [None if 'to' in q else label_sprite(q['t'], q['size'] * H, q.get('style', 'white'), H, i * 7 + j) for j, q in enumerate(sc.get('labels', []))]))
    return S


def draw(it, S, i, lt, dur, W, H, words, bgs, caps, seed):
    sc = it['scenes'][i]; f = bgs[i].copy(); n = int(lt * 12); jit = random.Random(n // 3 * 31 + i)
    for q in sc.get('items', []) + sc.get('labels', []):
        if q.get('burst'): burst(f, q['x'] * W, q['y'] * H, max(W, H) * .8, PAPER[q['burst']], lt - at_time(q.get('at'), words), lt * .14)
    for qi, (q, sp) in enumerate(zip(sc.get('items', []), S[i][0])):
        t0 = at_time(q.get('at'), words)
        for k in range(q.get('n', 1)):
            e = enter(q.get('in', 'slam'), lt - t0 - k * q.get('gap', .09), W, H)
            if not e: continue
            r = q.get('rot', 0) + (random.Random(k * 7 + 1).uniform(-14, 14) if k else 0); jx = 11 * math.sin(lt * 62) * (.6 + .4 * math.sin(lt * 7)) if q.get('idle') == 'shake' else 0; r += 2.2 * math.sin(lt * 1.9 + qi * 2 + k); wv = lt - at_time(q['whip'], words) - q.get('lag', 0) if q.get('whip') else -1; r += q.get('amp', 34) * math.exp(-wv * 3.2) * math.sin(wv * 15) if wv > 0 else 0
            e = (e[0], e[1] + H * .006 * math.sin(lt * 2.3 + qi + k), e[2] * (1 + q.get('grow', .05) * min(1, max(0, lt - t0) / 2.5)), e[3])
            blend(f, sp, q['x'] * W + k * q.get('dx', 0) * W + (random.Random(k).uniform(-.5, .5) * q.get('spread', 0) * W if k else 0) + e[0] + jx, q['y'] * H + k * q.get('dy', 0) * H + (random.Random(k + 50).uniform(-.5, .5) * q.get('spready', 0) * H if k else 0) + e[1], r + e[3], e[2])
    for j, mk in enumerate(sc.get('marks', [])): marker(f, mk, lt - at_time(mk.get('at'), words), W, H, n // 3 + j)
    for j, (q, sp) in enumerate(zip(sc.get('labels', []), S[i][1])):
        u = lt - at_time(q.get('at'), words); e = enter(q.get('in', 'slam'), u, W, H)
        if not e: continue
        if sp is None: p = min(1, u / q.get('dur', 1.4)); p = 1 - (1 - p) ** 3; v = q['from'] + (q['to'] - q['from']) * p; sp = label_sprite(q['t'].replace('{}', format(int(round(v)), '' if q.get('year') else ',')), q['size'] * H, q.get('style', 'white'), H, i * 7 + j)
        hw = sp.shape[1] / 2 * 1.02 - H * .02; lx = min(max(q['x'] * W, hw + W * .02), W * .98 - hw) if hw * 2 < W * .96 else W / 2      # a label is never cut by the frame
        blend(f, sp, lx + e[0], q['y'] * H + e[1], q.get('rot', 0) + .5 * math.sin(lt * 2.1 + j) + e[3], e[2])
    pz = 0                                              # the camera flinches at every hit
    for q in sc.get('items', []) + sc.get('labels', []):
        v = lt - at_time(q.get('at'), words) - .1
        if q.get('in', 'slam') in ('slam', 'drop') and 0 <= v < .3: pz = max(pz, (1 - v / .3) ** 2)
    z = 1 + .06 * lt / max(.1, dur) + .035 * pz; M = np.float32([[z, 0, W / 2 * (1 - z) + pz * 7 * math.sin(lt * 70)], [0, z, H * .45 * (1 - z) + pz * 7 * math.cos(lt * 63)]]); f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    c = next((c for c in caps if c[0] <= lt <= c[1] + .35), None)
    if c: blend(f, c[3], W / 2, H * (.925 if W > H else .775), 0, 1)
    return f


def burst(frame, cx, cy, R, col, u, turn, n=18):
    """paper sunburst behind the main thing"""
    if u < 0: return
    k = min(1, u / .3); k = (1 - (1 - k) ** 3) * R; S = 8; lay = np.zeros(frame.shape[:2], np.uint8)
    for i in range(n):
        a = 2 * math.pi * i / n + turn; pts = np.int32([[cx * S, cy * S]] + [[(cx + k * math.cos(a + d)) * S, (cy + k * math.sin(a + d)) * S] for d in (-.085, .085)]); cv2.fillPoly(lay, [pts], 255, cv2.LINE_AA, 3)
    al = (lay.astype(np.uint16) * 215 // 255)[..., None]; frame[:] = ((np.array(col, np.uint16) * al + frame.astype(np.uint16) * (255 - al)) // 255).astype(np.uint8)


def wipe(a, b, u, W, H, k):
    """a torn sheet with the next picture is thrown over the old one"""
    e = 1 - (1 - u) ** 3; m = np.float32([[1, 0, (1 - e) * W * (1 if k % 2 else -1)], [0, 1, 0]]); out = a.copy(); s = cv2.warpAffine(b, m, (W, H)); al = cv2.warpAffine(np.full((H, W), 255, np.uint8), m, (W, H)); sh = cv2.GaussianBlur(al, (0, 0), 18); out = (out.astype(np.uint16) * (255 - (sh // 3)[..., None]) // 255).astype(np.uint8); out[al > 0] = s[al > 0]; return out


def produce(it, pcms, hits, total, frame, W, H, out, lang, seed, tmp, sfps=SFPS):
    """voice + ducked music + paper hits + frames -> mp4 (shared by the collage and the shadow theatre)"""
    from music import music, SR
    from longform import sfx
    N = int(total * SR); vt = np.zeros(N + SR * 3, np.float32)
    for a, p in pcms: k = int(a * SR); vt[k:k + len(p)] += p
    vt = vt[:N]; env = np.convolve(np.abs(vt), np.ones(SR // 4) / (SR // 4), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1); mus = music(total, it.get('mood', 'tension'), seed)[:N]; mix = vt.copy(); mix[:len(mus)] += mus * (.30 - .19 * env[:len(mus)])
    for a, name, g in hits: s = sfx(name) * g; k = int(a * SR); s = s[:max(0, N - k)]; mix[k:k + len(s)] += s
    wav = os.path.join(tmp, 'mix.f32'); mix.astype(np.float32).tofile(wav); mp4 = os.path.join(out, f"{it['slug']}_{lang}.mp4")
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(sfps), '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-r', str(max(FPS, sfps)),
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    for k in range(int(total * sfps)): ff.stdin.write(frame(k / sfps).tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg failed')


def render(it, out, lang, fmt, photos, preview=False, stills=None):
    import engine as E
    from music import SR
    W, H = (1920, 1080) if fmt == '16x9' else (1080, 1920); seed = sum(map(ord, it['slug'])); tmp = os.path.join(out, 'tmp'); os.makedirs(tmp, exist_ok=True); T = [];
    t, pcms, hits = .15, [], []
    for i, sc in enumerate(it['scenes']):
        pcm, wb = E.voice(sc['say'], lang, os.path.join(tmp, f'v{i}.mp3'), preview); d = (len(pcm) / SR if not preview else wb[-1][1]) + sc.get('hold', .12); T.append((t, d, wb)); pcms.append((t, pcm))
        for q in sc.get('items', []) + sc.get('labels', []):
            for k in range(min(q.get('n', 1), 8)): hits.append((t + at_time(q.get('at'), wb) + k * q.get('gap', .09), 'hit' if q.get('in', 'slam') in ('slam', 'drop') else 'whoosh', .12 if k else .22))   # owner 2027-01-01: fly-in sounds were far too loud
        for q in sc.get('marks', []): hits.append((t + at_time(q.get('at'), wb), 'whoosh', .12))
        if i: hits.append((t - .05, 'whoosh', .2))
        t += d
    total = t + .5; print(f'{lang} {fmt}: {len(T)} scenes, {total:.1f} s', flush=True); S = sprites(it, W, H, photos); bgs = [background(W, H, sc.get('bg', ['cream', 'red']), seed + i) for i, sc in enumerate(it['scenes'])]
    caps = [[(a, b, x, label_sprite(x, H * (.045 if W > H else .04), 'black', H, 5)) for a, b, x in phrases(wb, 6 if W > H else 3)] for _, _, wb in T]
    def frame(tt):
        i = next((k for k, (a, d, _) in enumerate(T) if tt < a + d), len(T) - 1); a, d, wb = T[i]; lt = max(0, tt - a); f = draw(it, S, i, lt, d, W, H, wb, bgs, caps[i], seed)
        if i and lt < .22: pa, pd, pw = T[i - 1]; f = wipe(draw(it, S, i - 1, pd, pd, W, H, pw, bgs, [], seed), f, lt / .22, W, H, i)
        return f
    if stills:
        for s in stills: Image.fromarray(frame(s)).save(os.path.join(out, f'still_{s:05.1f}.jpg'), quality=88)
        return T, total
    global _FR; _FR = frame; cv2.setNumThreads(1); from multiprocessing import get_context
    from framepool import frames
    with get_context('fork').Pool(os.cpu_count()) as pool: it_ = frames(pool, _one, int(total * SFPS)); produce(it, pcms, hits, total, lambda t: next(it_), W, H, out, lang, seed, tmp)
    return T, total


_FR = None
def _one(k): return _FR(k / SFPS)


def texts(it, out, lang, T, long_):
    """title / description (+ chapters and sources) / hashtags / question for telegram_send.py"""
    p = it.get('post', {}).get(lang, {}); d = p.get('description', '').strip()
    if long_:
        ch = [(a, sc['chapter']) for (a, _, _), sc in zip(T, it['scenes']) if sc.get('chapter')]
        if ch: ch[0] = (0, ch[0][1]); d += '\n\n' + '\n'.join(f'{int(a) // 60}:{int(a) % 60:02d} {n}' for a, n in ch)
        if it.get('sources'): d += '\n\n' + ('Zdroje:' if lang == 'sk' else 'Sources:') + '\n' + '\n'.join(it['sources'])
    for k, v in dict(p, description=d).items(): open(os.path.join(out, f"{it['slug']}_{lang}_{k}.txt"), 'w', encoding='utf-8').write(v)


def thumbnail(it, out, lang, W, H, photos):
    """the thumbnail is a picture of the video's own world: item key "thumb" = one scene without captions"""
    sc = it.get('thumb') or max(it['scenes'], key=lambda s: len(s.get('items', [])) + len(s.get('labels', []))); one = {'scenes': [json.loads(json.dumps(sc))]}
    for q in one['scenes'][0].get('items', []) + one['scenes'][0].get('labels', []) + one['scenes'][0].get('marks', []): q['at'] = 0; q.pop('idle', None)
    for q in one['scenes'][0].get('labels', []):                     # owner 2026-12-25: no words under the length badge / the Shorts title (week/thumbguard.py)
        q['y'] = min(max(q['y'], .11), .66) if H > W else (min(q['y'], .62) if q['x'] > .45 else q['y'])
    f = draw(one, sprites(one, W, H, photos), 0, 8.0, 8.0, W, H, [], [background(W, H, sc.get('bg', ['yellow', 'red']), 5)], [], 5); size = (1280, 720) if W > H else (1080, 1920)
    Image.fromarray(f).resize(size, Image.LANCZOS).save(os.path.join(out, f"{it['slug']}_{lang}_thumb.jpg"), quality=93)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('item'); ap.add_argument('out'); ap.add_argument('--lang', default='en'); ap.add_argument('--fmt', default='16x9'); ap.add_argument('--preview', action='store_true'); ap.add_argument('--stills', default=''); a = ap.parse_args()
    it = json.load(open(a.item, encoding='utf-8')); os.makedirs(a.out, exist_ok=True); d = os.path.join(HERE, 'photos'); ph = {q['img']: os.path.join(d, q['img'] + '.jpg') for sc in it['scenes'] for q in sc.get('items', [])}
    if it.get('thumb'): ph.update({q['img']: os.path.join(d, q['img'] + '.jpg') for q in it['thumb'].get('items', [])})
    T, total = render(it, a.out, a.lang, a.fmt, ph, a.preview, [float(x) for x in a.stills.split(',') if x]); W_, H_ = (1920, 1080) if a.fmt == '16x9' else (1080, 1920)
    thumbnail(it, a.out, a.lang, W_, H_, ph); texts(it, a.out, a.lang, T, a.fmt == '16x9')
