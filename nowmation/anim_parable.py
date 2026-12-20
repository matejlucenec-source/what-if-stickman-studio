#!/usr/bin/env python3
"""ANIMATED Kennwerte-style parables for nowMation (EN) + Príbehobox (SK) - owner 2026-12-20 ("Je výborný... pre každé video").
Every character is drawn ONCE by AI (one storybook style, same look in every scene), cut out of its background (rembg) and
animated as a layer: slither, walk, hop, crawl, fly, rise, lunge, fall, shake, breathe. Backgrounds per place. One sentence
per scene, the characters act out that sentence. One-word captions, piano that stops before the twist, reflection, question.
    python3 anim_parable.py pbank/01_cobra_hen.json out
Story keys: cast{name:{poses:{pose:prompt}, w}}, places{name:prompt}, scenes[{place, en, sk, twist?, hold?, actors[...]}]
actor: {who, pose, x, y, s, face(1 right/-1 left), move: walk|slither|hop|crawl|fly|none, to:[x,y], t:[a,b] (part of the scene),
        fx: {lunge:a, shake:[a,b], fall:[a,b], grow:[a,b], fade_in:[a,b], fade_out:[a,b], up:[a,b]}}"""
import json, os, random, subprocess, sys, wave
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parable as P

W, H, FPS = 1080, 1920, 30
STYLE = (", flat 2D illustration in a calm minimalist storybook style, soft muted warm colours, clean simple shapes, "
         "gentle shading, no text, no letters, no watermark")
CHAR = ", one single character, full body, side view facing right, isolated on a plain pure white background"
PLACE = ", empty scene with no animals and no people, wide open ground in the lower half, vertical composition"
ease = lambda u: 0.0 if u <= 0 else 1.0 if u >= 1 else u * u * (3 - 2 * u)


def prep(st, out):
    from PIL import Image
    if not os.environ.get('PREVIEW'): from rembg import remove
    P.STYLE = STYLE
    img = os.path.join(out, 'img'); os.makedirs(img, exist_ok=True)
    places = {}
    for k, pr in st['places'].items():
        p = os.path.join(img, f'place_{k}.jpg'); P.flux(pr + PLACE, p)
        im = cv2.resize(cv2.imread(p), (H, H)); places[k] = im[:, (H - W) // 2:(H - W) // 2 + W]
    cast = {}
    for who, c in st['cast'].items():
        for pose, pr in c['poses'].items():
            p = os.path.join(img, f'{who}_{pose}.jpg'); P.flux(pr + CHAR, p)
            if os.environ.get('PREVIEW'):
                cut = Image.new('RGBA', (600, 400), (0, 0, 0, 0)); from PIL import ImageDraw as _D; _D.Draw(cut).ellipse((20, 60, 580, 380), fill=(90, 120, 60, 255))
            else: cut = remove(Image.open(p).convert('RGB'))
            bb = cut.getbbox(); cut = np.array(cut.crop(bb))
            cut = cv2.cvtColor(cut, cv2.COLOR_RGBA2BGRA); k = c.get('w', 420) / cut.shape[1]
            if cut.shape[0] * k > c.get('maxh', 900): k = c.get('maxh', 900) / cut.shape[0]
            cast[(who, pose)] = cv2.resize(cut, (int(cut.shape[1] * k), int(cut.shape[0] * k)), interpolation=cv2.INTER_AREA)
    return places, cast


def over(fr, im, x, y, alpha=1.0):
    """paste BGRA image with its bottom-centre at (x, y)"""
    h, w = im.shape[:2]; x0, y0 = int(x - w / 2), int(y - h)
    a0, b0 = max(0, -x0), max(0, -y0); a1, b1 = min(w, W - x0), min(h, H - y0)
    if a1 <= a0 or b1 <= b0 or alpha <= 0: return
    roi = fr[y0 + b0:y0 + b1, x0 + a0:x0 + a1].astype(np.float32); src = im[b0:b1, a0:a1]
    al = src[:, :, 3:4].astype(np.float32) / 255 * alpha
    fr[y0 + b0:y0 + b1, x0 + a0:x0 + a1] = (roi * (1 - al) + src[:, :, :3] * al).astype(np.uint8)


def shadow(fr, x, y, w, a=0.22):
    ov = fr.copy(); cv2.ellipse(ov, (int(x), int(y)), (max(4, int(w / 2)), max(2, int(w / 11))), 0, 0, 360, (0, 0, 0), -1)
    cv2.addWeighted(ov, a, fr, 1 - a, 0, fr)


def warp_slither(im, ph, amp):
    h, w = im.shape[:2]; xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    ys = ys + amp * np.sin(xs / w * 2 * np.pi * 1.5 + ph) * (1 - xs / w)          # the tail (left) moves most, the head stays calm
    return cv2.remap(im, xs, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def transform(im, sx, sy, rot):
    """scale + rotate around the bottom-centre; returns a BGRA image whose bottom-centre is the anchor"""
    h, w = im.shape[:2]; im = cv2.resize(im, (max(2, int(w * sx)), max(2, int(h * sy))), interpolation=cv2.INTER_LINEAR)
    if abs(rot) < 0.3: return im
    h, w = im.shape[:2]; D = int(np.hypot(w, h)) + 4; big = np.zeros((2 * D, 2 * D, 4), np.uint8)
    big[D - h:D, D - w // 2:D - w // 2 + w] = im
    M = cv2.getRotationMatrix2D((D, D), rot, 1.0); big = cv2.warpAffine(big, M, (2 * D, 2 * D), borderValue=(0, 0, 0, 0))
    ys, xs = np.where(big[:, :, 3] > 8)
    if not len(ys): return im
    y1 = max(D, ys.max() + 1); x0, x1 = xs.min(), xs.max() + 1
    cx = D; half = max(cx - x0, x1 - cx)
    return big[ys.min():y1, cx - half:cx + half]


def actor_frame(fr, a, cast, u, t, sdur, prev_pose=None):
    """draw one actor at scene progress u (0..1); t = seconds since scene start"""
    who = a['who']; pose = a.get('pose', next(iter(k[1] for k in cast if k[0] == who)))
    im = cast[(who, pose)]; fx = a.get('fx', {}); face = a.get('face', 1); s = a.get('s', 1.0)
    x0, y0 = a.get('x', 0.5), a.get('y', 0.74)
    ta, tb = a.get('t', [0, 1]); m = ease((u - ta) / max(1e-3, tb - ta)) if 'to' in a else 0
    x = (x0 + (a['to'][0] - x0) * m) if 'to' in a else x0
    y = (y0 + (a['to'][1] - y0) * m) if 'to' in a else y0
    moving = 'to' in a and ta <= u <= tb
    mv = a.get('move', 'none'); sx = sy = s; rot = 0.0; dy = 0.0; dx = 0.0; alpha = 1.0
    sy *= 1 + 0.012 * np.sin(t * 2.6 + hash(who) % 7)                       # always alive: breathing
    if mv == 'slither':
        im = warp_slither(im, t * 7, 0.06 * im.shape[0] + 6 if moving else 3)
    elif mv == 'walk' and moving:
        dy = -abs(np.sin(t * 9)) * 0.022 * im.shape[0] * s; rot = np.sin(t * 9) * 3
    elif mv == 'hop' and moving:
        dy = -abs(np.sin(t * 6)) * 0.18 * im.shape[0] * s; sy *= 1 - 0.06 * (1 - abs(np.sin(t * 6)))
    elif mv == 'crawl' and moving:
        dy = -abs(np.sin(t * 14)) * 0.03 * im.shape[0] * s; dx = np.sin(t * 14) * 4
    elif mv == 'fly':
        dy = -np.sin(t * 5) * 18 - (0 if not moving else 0); sy *= 1 - 0.18 * abs(np.sin(t * 11))
    if 'grow' in fx: g = ease((u - fx['grow'][0]) / max(1e-3, fx['grow'][1] - fx['grow'][0])); sx *= 0.75 + 0.25 * g; sy *= 0.55 + 0.45 * g
    if 'up' in fx: g = ease((u - fx['up'][0]) / max(1e-3, fx['up'][1] - fx['up'][0])); sy *= 1 + 0.35 * g
    if 'shake' in fx and fx['shake'][0] <= u <= fx['shake'][1]: dx += np.sin(t * 60) * 9
    if 'lunge' in fx:
        l0 = fx['lunge']; k = ease((u - l0) / 0.06) - 0.6 * ease((u - l0 - 0.1) / 0.25); dx += face * 150 * k * s
    if 'fall' in fx: g = ease((u - fx['fall'][0]) / max(1e-3, fx['fall'][1] - fx['fall'][0])); rot += -face * 80 * g; dy += 0
    if 'fade_in' in fx: alpha *= ease((u - fx['fade_in'][0]) / max(1e-3, fx['fade_in'][1] - fx['fade_in'][0]))
    if 'fade_out' in fx: alpha *= 1 - ease((u - fx['fade_out'][0]) / max(1e-3, fx['fade_out'][1] - fx['fade_out'][0]))
    if face < 0: im = cv2.flip(im, 1)
    img = transform(im, sx, sy, rot)
    X, Y = x * W + dx, y * H
    shadow(fr, X, Y - 4, img.shape[1] * 0.85, 0.22 * alpha * (0.4 if mv == 'fly' else 1))
    over(fr, img, X, Y + dy, alpha)


def main(story_path, out):
    st = json.load(open(story_path, encoding='utf-8')); slug = st['slug']
    places, cast = prep(st, out)
    import engine
    from music import music, SR
    for lang in ('en', 'sk'):
        lines = [(sc[lang], i, sc.get('twist', False), False, sc.get('hold', 0.6)) for i, sc in enumerate(st['scenes'])]
        lines += [(r[lang], -1, False, True, 0) for r in st['reflection']] + [(st['question'][lang], -1, False, True, 0)]
        t, parts, words = 0.4, [], []
        for j, (txt, sc, twist, refl, hold) in enumerate(lines):
            pcm, ws = engine.voice(txt, lang, os.path.join(out, f'v_{lang}_{j}'), preview=bool(os.environ.get('PREVIEW')))
            if j: t += 1.1 if twist else (1.3 if refl and not lines[j - 1][3] else (0.45 if refl else 0.35))
            parts.append((t, pcm, sc, twist, refl, hold)); words += [(t + a, t + b, w, refl) for a, b, w in ws]
            t += len(pcm) / SR + (hold if not refl else 0)
        total = t + 1.6
        # scene windows: a scene starts a little before its sentence and lasts until the next one starts
        win = []
        for k, (t0, pcm, sc, twist, refl, hold) in enumerate(parts):
            if refl: break
            win.append([sc, (t0 - (0.9 if twist else 0.35)) if k else 0.0])
        refl_t = next(p[0] for p in parts if p[4]) - 0.7
        for k in range(len(win)): win[k].append(win[k + 1][1] if k + 1 < len(win) else refl_t)
        # audio
        mus = music(total, st.get('mood', 'reflect'), random.Random(slug).randint(0, 999))[:int(total * SR)]
        mus = np.pad(mus, (0, max(0, int(total * SR) - len(mus))))
        vo = np.zeros(int(total * SR), np.float32)
        for t0, pcm, *_ in parts: vo[int(t0 * SR):int(t0 * SR) + len(pcm)] += pcm
        env = np.convolve((np.abs(vo) > 0.01).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
        g = 0.30 - 0.17 * np.clip(env * 3, 0, 1)
        for t0, pcm, sc, twist, refl, hold in parts:
            if twist:
                a, b = int((t0 - 1.0) * SR), min(len(g), int((t0 + len(pcm) / SR + hold + 1.2) * SR)); n = int(0.35 * SR)
                ramp = np.zeros(b - a, np.float32); ramp[:n] = np.linspace(1, 0, n); ramp[-n:] = np.linspace(0, 1, n); g[a:b] *= ramp
        mix = np.clip(vo + mus * g, -1, 1)
        wav = os.path.join(out, f'{slug}_{lang}.wav')
        with wave.open(wav, 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())

        def scene_frame(k, tt):
            sc_i, a, b = win[k]; sc = st['scenes'][sc_i]; u = (tt - a) / max(0.5, b - a)
            z = 1.0 + 0.04 * min(1, max(0, (tt - a) / 8)) * (1 if k % 2 == 0 else -1) + (0.04 if k % 2 else 0)
            fr = cv2.warpAffine(places[sc['place']], cv2.getRotationMatrix2D((W / 2, H * 0.6), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
            for act in sorted(sc.get('actors', []), key=lambda q: q.get('y', 0.74)):
                actor_frame(fr, act, cast, u, tt - a, b - a)
            return fr

        mp4 = os.path.join(out, f'{slug}_{lang}.mp4'); cache = {}; last = None
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                               '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
        for fi in range(int(total * FPS)):
            tt = fi / FPS
            if tt >= refl_t:
                if last is None: last = cv2.GaussianBlur((scene_frame(len(win) - 1, refl_t - 0.01) * 0.32).astype(np.uint8), (0, 0), 9)
                a_ = min(1, (tt - refl_t) / 0.6)
                fr = last.copy() if a_ >= 1 else cv2.addWeighted(scene_frame(len(win) - 1, refl_t - 0.01), 1 - a_, last, a_, 0)
            else:
                k = max(i for i, w_ in enumerate(win) if w_[1] <= tt or i == 0)
                fr = scene_frame(k, tt)
                prev_place = st['scenes'][win[k - 1][0]]['place'] if k else None
                if k and tt - win[k][1] < 0.3 and prev_place != st['scenes'][win[k][0]]['place']:
                    fr = cv2.addWeighted(scene_frame(k - 1, win[k][1] - 0.01), 1 - (tt - win[k][1]) / 0.3, fr, (tt - win[k][1]) / 0.3, 0)
                tw = [p for p in parts if p[3]]
                if tw and 0 <= tt - (tw[0][0] + 0.15) < 0.1: fr = cv2.addWeighted(fr, 0.55, np.full_like(fr, 255), 0.45, 0)   # flash on the twist
            cur = [w for w in words if w[0] - 0.02 <= tt < w[1] + 0.12]
            if cur:
                a_, b_, w, refl = cur[-1]; key = (w, refl)
                if key not in cache: cache[key] = P.word_img(w.strip('"„“'), 118 if refl else 100)
                P.paste(fr, cache[key], W / 2, 930 if refl else 520)
            ff.stdin.write(fr.tobytes())
        ff.stdin.close(); ff.wait()
        # cover: a moment of the cover scene + the hook words
        from PIL import Image, ImageDraw
        ci = st.get('cover_scene', 0); k = next(i for i, w_ in enumerate(win) if w_[0] == ci)
        cov = Image.fromarray(cv2.cvtColor(scene_frame(k, win[k][1] + 0.6 * (win[k][2] - win[k][1])), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(cov, 'RGBA')
        d.rectangle((0, 0, W, 900), fill=(0, 0, 0, 60))
        f = P.font(130)
        for j, ln in enumerate(st['cover'][lang].upper().split('|')):
            while f.getlength(ln) > W - 120: f = P.font(f.size - 6)
            d.text((W / 2, 470 + j * (f.size + 24)), ln, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        cov.save(os.path.join(out, f'{slug}_{lang}_thumb.jpg'), quality=92)
        for key in ('title', 'description', 'hashtags', 'question'):
            open(os.path.join(out, f'{slug}_{lang}_{key}.txt'), 'w', encoding='utf-8').write(st[key][lang])
        open(os.path.join(out, f'{slug}_{lang}_cta.txt'), 'w', encoding='utf-8').write(st.get('cta', {}).get(lang, ''))
        print('ok', mp4, f'{total:.1f}s', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
