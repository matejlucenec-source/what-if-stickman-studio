#!/usr/bin/env python3
"""Parables in the fixed vector cartoon world (kern.py) - nowMation (EN) + Príbehobox (SK).
Story file: kbank/*.json. One sentence = one scene: set, camera, characters and props with keyframes, optional counter.
Keyframes: any number param may be a value or a list [[u, v], ...] (u = 0..1 progress of the scene), eased between keys.
    python3 kern_story.py kbank/01_cobra_hen.json out        (PREVIEW=1: no voice/music, estimated timing)"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
import cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kern as K

W, H, FPS = K.W, K.H, 30


def kv(v, u):
    if not isinstance(v, list) or not v or not isinstance(v[0], list): return v
    if u <= v[0][0]: return v[0][1]
    for (u0, a), (u1, b) in zip(v, v[1:]):
        if u <= u1:
            e = K.ease((u - u0) / max(1e-6, u1 - u0))
            if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a + (b - a) * e
            if isinstance(a, list): return [x + (y - x) * e for x, y in zip(a, b)]
            return a if e < 0.5 else b
    return v[-1][1]


def extent(it, u):
    """rough box (x0, y0, x1, y1) in px of a character or prop, for automatic close framing"""
    x, y = kv(it.get('x', 0.5), u) * W, kv(it.get('y', 0.8), u) * H
    if it['type'] == 'snake':
        L = kv(it.get('length', 1000), u) * 0.22; f = kv(it.get('face', 1), u); r = kv(it.get('rear', 0), u)
        return (min(x, x - f * L), y - 120 - 330 * r, max(x, x - f * L) + 60 * f, y + 40)
    if it['type'] == 'hen':
        s = kv(it.get('s', 1.0), u); lie = kv(it.get('lie', 0), u); f = kv(it.get('face', -1), u)
        if lie > 0.5: return (min(x, x - f * 330 * s) - 60, y - 230 * s, max(x, x - f * 330 * s) + 60, y)
        return (x - 175 * s, y - 380 * s, x + 175 * s, y)
    s = kv(it.get('s', 1.0), u); return (x - 200 * s, y - 280 * s, x + 200 * s, y)


def auto_cam(sc):
    """frame all characters tightly (Kennwerte-like close shots), the same box for the whole scene"""
    bs = [extent(it, u) for it in sc.get('actors', []) + [p for p in sc.get('props', []) if p['type'] in ('cactus', 'nest')] for u in (0.0, 0.5, 1.0)]
    bs = [b for b in bs if b[2] > -100 and b[0] < W + 100] or [(0, H * 0.5, W, H * 0.85)]
    x0, y0 = max(-50, min(b[0] for b in bs)), min(b[1] for b in bs); x1, y1 = min(W + 50, max(b[2] for b in bs)), max(b[3] for b in bs)
    z = min(W * 1.0 / max(1, x1 - x0), H * 0.36 / max(1, y1 - y0)); z = max(1.3, min(2.6, z))
    return [((x0 + x1) / 2) / W, ((y0 + y1) / 2 - 0.08 * H / z) / H, z]


def draw_scene(cr, sc, u, t, flash=0.0, lang='en'):
    if 'cam' not in sc or sc['cam'] == 'auto': sc['cam'] = auto_cam(sc)
    cam = kv(sc['cam'], u)
    cr.save()
    cx, cy, z = cam[0] * W, cam[1] * H, max(1.0, cam[2])
    cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H * 0.6 / z), H - H * 0.4 / z)   # never show outside the set
    cr.translate(W / 2, H * 0.6); cr.scale(z, z); cr.translate(-cx, -cy)
    K.SETS[sc.get('set', 'desert')](cr, t, **{k: kv(v, u) for k, v in sc.get('set_args', {}).items()})
    items = sc.get('props', []) + sc.get('actors', [])
    for it in sorted(items, key=lambda q: kv(q.get('y', 0.8), u) + (0.5 if q.get('front') else 0)):
        p = {k: kv(v, u) for k, v in it.items() if k not in ('type', 'front')}
        if 'look' in p and p['look'] is not None: p['look'] = tuple(p['look'])
        x, y = p.pop('x', 0.5) * W, p.pop('y', 0.8) * H
        if it['type'] in K.CHARS:
            if 'tear' in p: p['tear_'] = p.pop('tear')
            K.CHARS[it['type']](cr, x, y, t, **p)
        else:
            K.PROPS[it['type']](cr, x, y, **p)
    cr.restore()
    if sc.get('counter'):
        c = sc['counter']; lb = c['label'][lang] if isinstance(c['label'], dict) else c['label']; K.counter(cr, lb, int(round(kv(c['value'], u))), 170)
    if flash > 0: cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, flash); cr.fill()


# ---------- music: Scott Buckley, CC BY 4.0, emotional piano / strings (owner 2026-12-20: "nájdi free hudbu"; credit goes into the description)
TRACKS = [('Uprising', 'https://www.scottbuckley.com.au/library/wp-content/uploads/2024/07/Uprising.mp3'),       # dark slow cinematic build
          ('Penumbra', 'https://www.scottbuckley.com.au/library/wp-content/uploads/2025/07/Penumbra.mp3'),       # strings, emotional
          ('Unraveling', 'https://www.scottbuckley.com.au/library/wp-content/uploads/2026/05/Unraveling.mp3')]   # strings + synth, grief


def buckley(total, seed, SR, want=None):
    import urllib.request
    order = TRACKS[:] ; random.Random(seed).shuffle(order)
    if want: order.sort(key=lambda x: x[0] != want)
    for title, url in order:
        p = '/tmp/' + url.rsplit('/', 1)[1]
        try:
            if not os.path.exists(p):
                hd = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36',
                      'Accept': '*/*', 'Referer': 'https://www.scottbuckley.com.au/library/'}
                data = urllib.request.urlopen(urllib.request.Request(url, headers=hd), timeout=90).read()
                open(p + '.part', 'wb').write(data); os.replace(p + '.part', p)
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
            a = np.frombuffer(raw, np.float32).copy(); a /= max(1e-6, np.abs(a).max())
            n = int(total * SR)
            while len(a) < n: a = np.concatenate([a, a])
            a = a[:n]; f = int(2.5 * SR); a[-f:] *= np.linspace(1, 0, f)
            open('/tmp/music_credit.txt', 'w').write(f"Music: '{title}' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au")
            print('music: Scott Buckley -', title, flush=True)
            return a
        except Exception as e:
            print('music failed', title, str(e)[:80], flush=True)
    return None


# ---------- voice: ONE expressive Gemini TTS take per language (owner: "hlas vôbec nemení tón"), cut into lines; Google Chirp as fallback
GVOICE = {'en': os.environ.get('GEMINI_VOICE_EN', 'Charon'), 'sk': os.environ.get('GEMINI_VOICE_SK', 'Charon')}
HEAD = {'en': 'You are the narrator of a serious animated fable, like a documentary voice: deep, calm, clear and steady. Follow the short '
              'note in square brackets for the feeling of each line, but keep it subtle and natural. Never whisper, never shout, never sing. '
              'After EVERY line make a clear pause of one full second. Never read the notes in brackets aloud.',
        'sk': 'Si rozprávač vážnej animovanej bájky, hlas ako z dokumentu: hlboký, pokojný, zreteľný a vyrovnaný. Pri každej vete sa riaď '
              'krátkou poznámkou v hranatých zátvorkách, ale jemne a prirodzene. Nikdy nešepkaj, nekrič a nespievaj. Po KAŽDEJ vete urob '
              'zreteľnú pauzu jednu celú sekundu. Poznámky v zátvorkách nikdy nečítaj nahlas.'}


def gemini_take(texts, tones, lang, SR):
    import base64, urllib.request, urllib.error, time
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not key: return None
    prompt = HEAD[lang] + '\n\n' + '\n'.join(f'[{tn}] {tx}' for tx, tn in zip(texts, tones))
    body = {'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'responseModalities': ['AUDIO'],
            'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': GVOICE[lang]}}}}}
    for model in ('gemini-2.5-flash-preview-tts', 'gemini-2.5-pro-preview-tts'):
        for k in range(4):
            try:
                req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                             json.dumps(body).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': key})
                r = json.load(urllib.request.urlopen(req, timeout=300))
                pcm = np.frombuffer(base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']), np.int16).astype(np.float32) / 32768
                from scipy.signal import resample_poly
                print('voice: gemini', model, GVOICE[lang], flush=True)
                return resample_poly(pcm, SR, 24000).astype(np.float32)
            except urllib.error.HTTPError as e:
                print('gemini tts', model, e.code, flush=True)
                if e.code == 404: break
                time.sleep(25 if e.code in (429, 503) else 4)
            except Exception as e:
                print('gemini tts', model, str(e)[:80], flush=True); time.sleep(4)
    return None


def split_pauses(pcm, n, SR):
    """cut a take into n lines at the n-1 longest pauses (the narrator pauses one second after every line)"""
    hop = int(0.02 * SR); e = np.array([np.sqrt(np.mean(pcm[k:k + hop] ** 2)) for k in range(0, len(pcm) - hop, hop)])
    quiet = e < max(0.004, np.percentile(e, 70) * 0.08); runs, k = [], 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]: j += 1
            if (j - k) * 0.02 >= 0.35 and k > 0 and j < len(quiet): runs.append((j - k, k, j))
            k = j
        else: k += 1
    if len(runs) < n - 1: return None
    cuts = sorted(sorted(runs, reverse=True)[:n - 1], key=lambda r: r[1])
    pts = [0] + [int((a + b) / 2 * hop) for _, a, b in cuts] + [len(pcm)]
    segs = []
    for m in range(n):
        x = pcm[pts[m]:pts[m + 1]]; idx = np.where(np.abs(x) > 0.02)[0]
        segs.append(x[max(0, idx[0] - int(0.05 * SR)): idx[-1] + int(0.12 * SR)] if len(idx) else x)
    return segs


def acted_lines(texts, tones, lang, SR):
    """-> [(pcm, [(start, end, word)])] per line, or None (then the caller uses the per-line Chirp voice).
    The take is cut at the pauses, then every line is aligned on its own (short pieces align exactly)."""
    pcm = gemini_take(texts, tones, lang, SR)
    if pcm is None: return None
    import align
    segs = split_pauses(pcm, len(texts), SR)
    if segs is not None:
        lens = [len(x) / SR for x in segs]; wps = [len(t.split()) / max(0.3, d) for t, d in zip(texts, lens)]
        if min(wps) < 0.8 or max(wps) > 5.5:
            print('voice: the cut at the pauses does not match the text (words/s %.1f-%.1f)' % (min(wps), max(wps)), flush=True); segs = None
    if segs is None:                                   # second way: align the whole take, cut between the lines
        full = ' '.join(texts); ws = align.align(pcm, SR, lang, full)
        if not ws or len(ws) != len(full.split()): print('voice: take could not be aligned, fallback', flush=True); return None
        segs, k = [], 0
        for i, tx in enumerate(texts):
            n = len(tx.split()); seg = ws[k:k + n]; k += n
            a = max(0.0, seg[0][0] - 0.06); b = seg[-1][1] + 0.12
            if k < len(ws): b = min(b, ws[k][0] - 0.02)
            segs.append(pcm[int(a * SR):int(b * SR)])
        print('voice: take cut by whole-take alignment', flush=True)
    out = []
    for x, tx in zip(segs, texts):
        ws = align.align(x, SR, lang, tx)
        if not ws or len(ws) != len(tx.split()):
            d = len(x) / SR; toks = tx.split(); tot = sum(len(w) + 1 for w in toks); t0 = 0.0; ws = []
            for w in toks: dd = d * (len(w) + 1) / tot; ws.append((t0, t0 + dd, w)); t0 += dd
        out.append((x, ws))
    print('voice: acted take cut into', len(out), 'lines', flush=True)
    return out

def main(story_path, out):
    st = json.load(open(story_path, encoding='utf-8')); slug = st['slug']; os.makedirs(out, exist_ok=True)
    prev = bool(os.environ.get('PREVIEW'))
    if not prev:
        import engine
        from music import music, SR
    else:
        SR = 48000
    for lang in st.get('langs', ['en', 'sk']):
        lines = [(sc[lang], i, sc.get('twist', False), False, sc.get('hold', 0.5)) for i, sc in enumerate(st['scenes'])]
        lines += [(r[lang], -1, False, True, 0) for r in st['reflection']] + [(st['question'][lang], -1, False, True, 0)]
        acted = None if prev else acted_lines([l[0] for l in lines], [(st['scenes'][l[1]].get('tone', 'calm storyteller') if l[1] >= 0 else ('slow, warm, thoughtful' if l[3] else 'calm')) for l in lines], lang, SR)
        t, parts, words = 0.4, [], []
        for j, (txt, sc, twist, refl, hold) in enumerate(lines):
            if acted:
                pcm, ws = acted[j]
            elif prev:
                toks = txt.split(); ws, d = [], 0.0
                for w in toks: ws.append((d, d + 0.32, w)); d += 0.36
                pcm = np.zeros(int(d * SR), np.float32)
            else:
                pcm, ws = engine.voice(txt, lang, os.path.join(out, f'v_{lang}_{j}'))
            if j: t += 1.1 if twist else (1.3 if refl and not lines[j - 1][3] else (0.45 if refl else 0.3))
            parts.append((t, pcm, sc, twist, refl, hold)); words += [(t + a, t + b, w, refl) for a, b, w in ws]
            t += len(pcm) / SR + (hold if not refl else 0)
        total = t + 1.6
        win = []
        for k, (t0, pcm, sc, twist, refl, hold) in enumerate(parts):
            if refl: break
            win.append([sc, (t0 - (0.9 if twist else 0.3)) if k else 0.0])
        refl_t = next(p[0] for p in parts if p[4]) - 0.7
        for k in range(len(win)): win[k].append(win[k + 1][1] if k + 1 < len(win) else refl_t)
        twist_t = next((p[0] for p in parts if p[3]), None)
        wav = os.path.join(out, f'{slug}_{lang}.wav')
        if prev:
            mix = np.zeros(int(total * SR), np.float32)
        else:
            mus = buckley(total, slug, SR, st.get('music'))
            if mus is None: mus = music(total, st.get('mood', 'reflect'), random.Random(slug).randint(0, 999))[:int(total * SR)]
            mus = np.pad(mus, (0, max(0, int(total * SR) - len(mus))))
            vo = np.zeros(int(total * SR), np.float32)
            for t0, pcm, *_ in parts: vo[int(t0 * SR):int(t0 * SR) + len(pcm)] += pcm
            env = np.convolve((np.abs(vo) > 0.01).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
            g = 0.24 - 0.13 * np.clip(env * 3, 0, 1)
            if twist_t is not None:
                tp = next(p for p in parts if p[3]); a = int((tp[0] - 1.0) * SR); b = min(len(g), int((tp[0] + len(tp[1]) / SR + tp[5] + 1.2) * SR)); n = int(0.35 * SR)
                ramp = np.zeros(b - a, np.float32); ramp[:n] = np.linspace(1, 0, n); ramp[-n:] = np.linspace(0, 1, n); g[a:b] *= ramp
            mix = np.clip(vo + mus * g, -1, 1)
        with wave.open(wav, 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)
        dark = None
        mp4 = os.path.join(out, f'{slug}_{lang}.mp4')
        stills = [float(x) for x in os.environ.get('STILLS', '').split(',') if x]
        ff = None if stills else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                               '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
        frames = [int(x * FPS) for x in stills] if stills else range(int(total * FPS))
        for fi in frames:
            tt = fi / FPS
            if tt >= refl_t:
                sc_i, a, b = win[-1]; draw_scene(cr, st['scenes'][sc_i], 1.0, tt, 0.0, lang)
                cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.05, 0.03, 0.06, min(0.5, (tt - refl_t) / 0.6 * 0.5)); cr.fill()
            else:
                k = max(i for i, w_ in enumerate(win) if w_[1] <= tt or i == 0); sc_i, a, b = win[k]
                fl = max(0.0, 0.7 - abs(tt - (twist_t + 0.12)) * 5) if twist_t is not None else 0.0
                draw_scene(cr, st['scenes'][sc_i], (tt - a) / max(0.5, b - a), tt, fl, lang)
            cur = [w for w in words if w[0] - 0.02 <= tt < w[1] + 0.12]
            if cur:
                a_, b_, w, refl = cur[-1]; K.caption(cr, w.strip('"„“'), 930 if refl else 640, 100 if refl else 90)
            surf.flush()
            if ff: ff.stdin.write(bytes(surf.get_data()))
            else:
                from PIL import Image
                Image.frombuffer('RGBA', (W, H), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').save(os.path.join(out, f'still_{lang}_{tt:05.1f}.jpg'), quality=85)
        if ff: ff.stdin.close(); ff.wait()
        # cover
        ci = st.get('cover_scene', 0); k = next(i for i, w_ in enumerate(win) if w_[0] == ci); sc_i, a, b = win[k]
        draw_scene(cr, st['scenes'][sc_i], st.get('cover_u', 0.6), a + 1, 0.0, lang)
        cr.rectangle(0, 0, W, 900); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
        for j, ln in enumerate(st['cover'][lang].upper().split('|')):
            K.caption(cr, ln, 470 + j * 150, 120)
        surf.flush()
        from PIL import Image
        Image.frombuffer('RGBA', (W, H), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').save(os.path.join(out, f'{slug}_{lang}_thumb.jpg'), quality=92)
        for key in ('title', 'description', 'hashtags', 'question'):
            open(os.path.join(out, f'{slug}_{lang}_{key}.txt'), 'w', encoding='utf-8').write(st[key][lang])
        open(os.path.join(out, f'{slug}_{lang}_cta.txt'), 'w', encoding='utf-8').write(st.get('cta', {}).get(lang, ''))
        print('ok', mp4, f'{total:.1f}s', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
