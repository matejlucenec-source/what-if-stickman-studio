#!/usr/bin/env python3
"""Kennwerte-style parable Shorts for nowMation (EN) + Príbehobox (SK)  - owner 2026-12-20 ("vzhľad sa mi páči").
One calm AI picture per sentence (Cloudflare flux-1-schnell, one style for the whole video, every noun shown),
slow camera, ONE word caption at a time, emotional piano that stops before the twist, a reflection at the end,
a question for the comments.
    python3 parable.py parable/stories/cobra_hen.json out
Writes out/{slug}_{en|sk}.mp4, _thumb.jpg, _title/_description/_hashtags/_question/_cta.txt (telegram_send.py reads them)."""
import base64, json, os, random, subprocess, sys, time, urllib.request, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
W, H, FPS = 1080, 1920, 30
STYLE = (", minimalist cinematic illustration, soft painterly 2D, muted warm palette, gentle film grain, simple clean shapes, "
         "calm composition, the main subject in the centre, plenty of empty space, no text, no letters, no watermark")
FONT_URL = 'https://raw.githubusercontent.com/google/fonts/main/ofl/lora/Lora%5Bwght%5D.ttf'


def font(size):
    p = '/tmp/Lora.ttf'
    if not os.path.exists(p):
        try: open(p, 'wb').write(urllib.request.urlopen(FONT_URL, timeout=60).read())
        except Exception: p = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
    f = ImageFont.truetype(p, size)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    return f


# ---------------- pictures
def flux(prompt, path):
    if os.path.exists(path): return
    if os.environ.get('PREVIEW'):
        im = np.full((1024, 1024, 3), (60, 120, 190), np.uint8); cv2.circle(im, (512, 512), 200, (30, 60, 90), -1); cv2.imwrite(path, im); return
    err = []
    for k in ('', '_2', '_3'):
        acc, tok = os.environ.get('CLOUDFLARE_ACCOUNT_ID' + k), os.environ.get('CLOUDFLARE_API_TOKEN' + k)
        if not acc or not tok: continue
        for attempt in range(3):
            try:
                req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell',
                                             json.dumps({'prompt': prompt + STYLE, 'steps': 8}).encode(),
                                             {'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
                r = json.load(urllib.request.urlopen(req, timeout=120))
                open(path, 'wb').write(base64.b64decode(r['result']['image'])); return
            except Exception as e:
                err.append(f'acc{k or 1}: {str(e)[:80]}'); time.sleep(3)
    raise SystemExit('picture failed: ' + ' | '.join(err[-3:]))


def canvas(path):
    """square picture -> 1080x1920: picture in the middle, its own top/bottom edge stretched and blurred above/below"""
    im = cv2.imread(path); S = 1350
    im = cv2.resize(im, (S, S), interpolation=cv2.INTER_LANCZOS4)[:, (S - W) // 2:(S - W) // 2 + W]
    y0 = (H - S) // 2; c = np.zeros((H, W, 3), np.uint8); c[y0:y0 + S] = im
    top = cv2.resize(im[:8], (W, y0 + 60)); bot = cv2.resize(im[-8:], (W, H - y0 - S + 60))
    c[:y0] = cv2.GaussianBlur(top, (0, 0), 18)[:y0]; c[y0 + S:] = cv2.GaussianBlur(bot, (0, 0), 18)[60:]
    for k in range(60):                                     # soft seams
        a = k / 60
        c[y0 + k] = (c[y0 + k] * a + top[min(y0 + k, top.shape[0] - 1)] * (1 - a)).astype(np.uint8)
        c[y0 + S - 1 - k] = (c[y0 + S - 1 - k] * a + bot[59 - k] * (1 - a)).astype(np.uint8)
    return c


def word_img(w, size):
    f = font(size); pad = 30
    tw, th = f.getbbox(w)[2] + 2 * pad, size + 2 * pad
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((pad + 3, pad + 5), w, font=f, fill=(0, 0, 0, 200))
    im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im)
    d.text((pad, pad), w, font=f, fill=(255, 255, 255, 255))
    a = np.array(im); return a[:, :, :3][:, :, ::-1].copy(), a[:, :, 3:4].astype(np.float32) / 255


def paste(fr, wimg, cx, cy):
    rgb, al = wimg; h, w = rgb.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x0 = max(0, min(W - w, x0)); y0 = max(0, min(H - h, y0))
    roi = fr[y0:y0 + h, x0:x0 + w]
    fr[y0:y0 + h, x0:x0 + w] = (roi * (1 - al) + rgb * al).astype(np.uint8)


def kb(c, u, k):
    """slow push in / pull out, alternating per shot"""
    z = 1.0 + 0.07 * (u if k % 2 == 0 else 1 - u)
    M = cv2.getRotationMatrix2D((W / 2, H * 0.47), 0, z)
    return cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------- story
def main(story_path, out):
    st = json.load(open(story_path, encoding='utf-8')); slug = st['slug']
    os.makedirs(os.path.join(out, 'img'), exist_ok=True)
    shots = []
    for i, sc in enumerate(st['scenes']):
        p = os.path.join(out, 'img', f'{i:02d}.jpg'); flux(sc['shot'], p); shots.append(canvas(p))
    end_bg = cv2.GaussianBlur((shots[-1] * 0.32).astype(np.uint8), (0, 0), 9)
    import engine
    from music import music, SR
    for lang in ('en', 'sk'):
        lines = [(sc[lang], i, sc.get('twist', False), False) for i, sc in enumerate(st['scenes'])]
        lines += [(r[lang], -1, False, True) for r in st['reflection']] + [(st['question'][lang], -1, False, True)]
        t, parts, words = 0.25, [], []
        for j, (txt, shot, twist, refl) in enumerate(lines):
            pcm, ws = engine.voice(txt, lang, os.path.join(out, f'v_{lang}_{j}'), preview=bool(os.environ.get('PREVIEW')))
            gap = 1.1 if twist else (1.3 if refl and not lines[j - 1][3] else (0.45 if refl else 0.3))
            if j: t += gap
            parts.append((t, pcm, shot, twist, refl)); words += [(t + a, t + b, w, shot, refl) for a, b, w in ws]
            t += len(pcm) / SR
        total = t + 1.6
        # audio: piano bed, ducked under the voice, silent right before the twist line
        mus = music(total, st.get('mood', 'reflect'), random.Random(slug).randint(0, 999))[:int(total * SR)]
        mus = np.pad(mus, (0, max(0, int(total * SR) - len(mus))))
        vo = np.zeros(int(total * SR), np.float32)
        for t0, pcm, *_ in parts: vo[int(t0 * SR):int(t0 * SR) + len(pcm)] += pcm
        env = np.convolve((np.abs(vo) > 0.01).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
        g = 0.30 - 0.17 * np.clip(env * 3, 0, 1)
        for t0, pcm, shot, twist, refl in parts:
            if twist:
                a, b = int((t0 - 1.0) * SR), int((t0 + len(pcm) / SR + 1.2) * SR)
                ramp = np.ones(b - a, np.float32); n = int(0.35 * SR); ramp[:n] = np.linspace(1, 0, n); ramp[n:-n] = 0; ramp[-n:] = np.linspace(0, 1, n)
                g[a:b] *= ramp
        mix = np.clip(vo + mus * g, -1, 1)
        wav = os.path.join(out, f'{slug}_{lang}.wav')
        with wave.open(wav, 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
        # video
        starts = {}
        for t0, pcm, shot, twist, refl in parts:
            if shot >= 0 and shot not in starts: starts[shot] = t0 - (0.25 if shot else 0.25)
        order = sorted(starts.items(), key=lambda x: x[1]); refl_t = next(t0 for t0, _, s, _, r in parts if r) - 0.6
        cache = {}
        mp4 = os.path.join(out, f'{slug}_{lang}.mp4')
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                               '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
        for fi in range(int(total * FPS)):
            tt = fi / FPS
            if tt >= refl_t:
                fr = end_bg.copy() if tt > refl_t + 0.6 else cv2.addWeighted(kb(shots[order[-1][0]], 1, order[-1][0]), 1 - (tt - refl_t) / 0.6, end_bg, (tt - refl_t) / 0.6, 0)
            else:
                k = max(i for i, (s, t0) in enumerate(order) if t0 <= tt or i == 0)
                s, t0 = order[k]; t1 = order[k + 1][1] if k + 1 < len(order) else refl_t
                fr = kb(shots[s], (tt - t0) / max(0.5, t1 - t0), s)
                if k and tt - t0 < 0.35:                     # soft dissolve from the previous shot
                    ps, pt0 = order[k - 1]; a = (tt - t0) / 0.35
                    fr = cv2.addWeighted(kb(shots[ps], 1, ps), 1 - a, fr, a, 0)
            cur = [w for w in words if w[0] - 0.02 <= tt < w[1] + 0.12]
            if cur:
                a, b, w, shot, refl = cur[-1]
                key = (w, refl)
                if key not in cache: cache[key] = word_img(w.strip('"„“'), 118 if refl else 96)
                paste(fr, cache[key], W / 2, 930 if refl else 1250)
            ff.stdin.write(fr.tobytes())
        ff.stdin.close(); ff.wait()
        # cover / thumbnail: first picture + the hook words
        cov = Image.fromarray(cv2.cvtColor(shots[st.get('cover_shot', 0)], cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(cov, 'RGBA')
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 70))
        lines_c = st['cover'][lang].upper().split('|'); f = font(130)
        for k, ln in enumerate(lines_c):
            while f.getlength(ln) > W - 120: f = font(f.size - 6)
            d.text((W / 2, 560 + k * (f.size + 24)), ln, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        cov.save(os.path.join(out, f'{slug}_{lang}_thumb.jpg'), quality=92)
        for k in ('title', 'description', 'hashtags', 'question'):
            v = st[k][lang] if k != 'question' else st['question'][lang]
            open(os.path.join(out, f'{slug}_{lang}_{k}.txt'), 'w', encoding='utf-8').write(v)
        open(os.path.join(out, f'{slug}_{lang}_cta.txt'), 'w', encoding='utf-8').write(st.get('cta', {}).get(lang, ''))
        print('ok', mp4, f'{total:.1f}s', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
