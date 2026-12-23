#!/usr/bin/env python3
"""nowMation / Príbehobox video engine: story JSON -> vertical 1080x1920 Short in EN and SK.
    python3 engine.py stories/<slug>.json out [--langs en,sk] [--preview]
Voices: Google Chirp 3 HD (GOOGLE_TTS_KEY, 1M free characters/month), Microsoft Edge voices as fallback. --preview renders without voice (estimated timing)."""
import argparse, asyncio, json, math, os, re, subprocess, sys, time
import numpy as np
import cairocffi as cairo
import draw as D
import brand as B
from music import music, SR

W, H, FPS = D.W, D.H, 30
GY = 1360                         # ground line
VOICES = {'en': os.environ.get('VOICE_EN', 'en-US-AndrewNeural'), 'sk': os.environ.get('VOICE_SK', 'sk-SK-LukasNeural'), 'de': os.environ.get('VOICE_DE', 'de-DE-ConradNeural')}
RATE = {'en': '+8%', 'sk': '+8%', 'de': '+8%'}
FONT = os.environ.get('CAPTION_FONT', 'Montserrat')
BRAND = 'story'


# ----------------------------------------------------------------------------- voice
async def _tts(text, voice, rate, path):
    import edge_tts
    try: com = edge_tts.Communicate(text, voice, rate=rate, boundary='WordBoundary')
    except TypeError: com = edge_tts.Communicate(text, voice, rate=rate)
    words = []
    with open(path, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary': words.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    return words


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


GOOGLE_VOICES = {'en': os.environ.get('GVOICE_EN', 'en-US-Chirp3-HD-Charon'), 'sk': os.environ.get('GVOICE_SK', 'sk-SK-Chirp3-HD-Charon'), 'de': os.environ.get('GVOICE_DE', 'de-DE-Chirp3-HD-Charon')}
SPEED = float(os.environ.get('VOICE_SPEED', '1.12'))      # 1.0 = normal, higher = faster
GRATE = {'en': SPEED, 'sk': SPEED, 'de': SPEED}
PAUSE = float(os.environ.get('PAUSE_SCALE', '0.75'))      # shorter / longer pauses between lines


def google_tts(text, lang, path):
    """Google Chirp 3 HD (natural, emotional voice). Key goes in a header, never in the URL."""
    import base64, urllib.request
    key = os.environ.get('GOOGLE_TTS_KEY', '').strip()
    if not key: return None
    name = GOOGLE_VOICES[lang]
    if lang == 'sk':
        import sknum; text = sknum.say(text)   # numbers as separate Slovak words
    body = {'input': {'text': text}, 'voice': {'languageCode': name[:5], 'name': name},
            'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': SR, 'speakingRate': GRATE[lang]}}
    for attempt in range(3):
        try:
            req = urllib.request.Request('https://texttospeech.googleapis.com/v1/text:synthesize', data=json.dumps(body).encode(),
                                         headers={'Content-Type': 'application/json', 'x-goog-api-key': key})
            open(path, 'wb').write(base64.b64decode(json.load(urllib.request.urlopen(req, timeout=60))['audioContent']))
            return decode(path)
        except Exception as e:
            code = getattr(e, 'code', '')
            print('google tts retry', attempt + 1, type(e).__name__, code, flush=True)
            if code in (400, 403): return None
            time.sleep(3 * (attempt + 1))
    return None


def trim(pcm, thr=0.012):
    """cut silence at both ends, keep a tiny natural edge"""
    a = np.abs(pcm); idx = np.where(a > thr * max(1e-6, a.max()) * 4)[0]
    if not len(idx): return pcm
    return pcm[max(0, idx[0] - int(0.04 * SR)): idx[-1] + int(0.10 * SR)]


def syl(w):
    w = re.sub(r'[^\w]', '', w.lower())
    return max(1, len(re.findall(r'[aeiouyáäéíóôúýěůaeiou]+', w))) + len(w) * 0.04


def estimate_words(pcm, toks):
    """No word timings from Google: split the audio into phrases at its pauses and spread the words of each phrase over it."""
    n = len(pcm); hop = int(0.01 * SR)
    e = np.array([np.sqrt(np.mean(pcm[i:i + hop] ** 2)) for i in range(0, max(hop, n - hop), hop)])
    loud = e > max(1e-6, e.max()) * 0.06
    # speech segments separated by >= 160 ms of quiet
    segs, i, m = [], 0, len(loud)
    while i < m:
        if loud[i]:
            j = i
            while j < m:
                if not loud[j]:
                    k = j
                    while k < m and not loud[k]: k += 1
                    if k - j >= 16 or k >= m: break
                    j = k
                else: j += 1
            segs.append((i * 0.01, j * 0.01)); i = j
        else: i += 1
    # phrases of the script split at punctuation
    phrases, cur = [], []
    for t in toks:
        cur.append(t)
        if re.search(r'[.,!?;:…—–-]["”“»]?$', t): phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    dur = n / SR
    if not segs: segs = [(0.0, dur)]
    if len(segs) != len(phrases):  # can not match: spread words over the speaking time only (skip the pauses)
        speech = sum(b - a for a, b in segs); tot = sum(syl(w) for w in toks); out, acc = [], 0.0

        def real(x):
            for a, b in segs:
                if x <= b - a: return a + x
                x -= b - a
            return segs[-1][1]
        for w in toks:
            d = speech * syl(w) / tot; out.append((real(acc), real(acc + d * 0.98), w)); acc += d
        return out
    out = []
    for (a, b), ph in zip(segs, phrases):
        tot = sum(syl(w) for w in ph); t = a
        for w in ph:
            d = (b - a) * syl(w) / tot; out.append((t, t + d, w)); t += d
    return out


def voice(text, lang, path, preview=False):
    """Returns (pcm float32, [(start, end, word)])."""
    toks = text.split()
    if preview:
        t, words = 0.0, []
        for w in toks:
            d = 0.16 + 0.055 * len(re.sub(r'\W', '', w)) + (0.25 if w[-1] in '.,!?…:' else 0)
            words.append((t, t + d * 0.9, w)); t += d
        return np.zeros(int(t * SR), np.float32), words
    pcm = google_tts(text, lang, path + '.wav')
    if pcm is not None and len(pcm) > SR * 0.3:
        print('voice: google', GOOGLE_VOICES[lang], flush=True) if not getattr(voice, 'said', 0) else None; voice.said = 1
        pcm = trim(pcm)
        import align
        words = align.align(pcm, SR, lang, text)
        if words: return pcm, words
        return pcm, estimate_words(pcm, toks)
    print('voice: microsoft (fallback)', flush=True) if not getattr(voice, 'saidm', 0) else None; voice.saidm = 1
    for attempt in range(5):
        try:
            wb = asyncio.run(_tts(text, VOICES[lang], RATE[lang], path)); pcm = decode(path)
            if len(pcm) > SR * 0.3: break
        except Exception as e:
            print('edge tts retry', attempt + 1, str(e)[:80], flush=True); time.sleep(2 + 3 * attempt)
    else:
        raise SystemExit('voice failed: ' + text[:60])
    a = np.abs(pcm); idx = np.where(a > 0.012 * max(1e-6, a.max()) * 4)[0]
    cut = max(0, idx[0] - int(0.04 * SR)) if len(idx) else 0
    pcm = trim(pcm); off = cut / SR
    # map boundaries back onto the original tokens (keeps punctuation and *emphasis* marks)
    words, j = [], 0
    for tok in toks:
        core = re.sub(r'\W', '', tok).lower()
        while j < len(wb) and re.sub(r'\W', '', wb[j][2]).lower() == '': j += 1
        if j < len(wb):
            s_, e_ = wb[j][0] - off, wb[j][1] - off
            if re.sub(r'\W', '', wb[j][2]).lower() == core or not core: j += 1
            words.append((max(0, s_), max(0, e_), tok))
        else:
            last = words[-1][1] if words else 0; words.append((last, last + 0.3, tok))
    return pcm, words


def gap_after(text, last=False):
    """natural pause after a scene: longer after '...', '?' or a dramatic line"""
    t = text.strip()
    if last: g = 0.7
    elif t.endswith(('...', '…')): g = 0.75
    elif t.endswith('?'): g = 0.55
    elif t.endswith('!'): g = 0.45
    else: g = 0.38
    return g * PAUSE


# ----------------------------------------------------------------------------- helpers
class _E:
    def __init__(s, t): s.x_bearing, s.y_bearing, s.width, s.height, s.x_advance, s.y_advance = t


def te(cr, s): return _E(cr.text_extents(s))


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def caption(cr, word, alpha, emph, y=770, size=118):
    if alpha <= 0.01: return
    w = word.strip('*')
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    ext = te(cr, w)
    if ext.width > W * 0.82: size *= W * 0.82 / ext.width; cr.set_font_size(size); ext = te(cr, w)
    x = (W - ext.width) / 2 - ext.x_bearing
    pop = 1 + 0.1 * (1 - alpha)
    cr.save(); cr.translate(W / 2, y); cr.scale(pop, pop); cr.translate(-W / 2, -y)
    if emph:
        cr.save(); cr.translate(W / 2, y - size * 0.36); cr.rotate(-0.03)
        B.rrect(cr, -ext.width / 2 - 26, -size * 0.66, ext.width + 52, size * 1.12, 18)
        cr.set_source_rgba(*B.YELLOW, alpha); cr.fill(); cr.restore()
        cr.move_to(x, y); cr.set_source_rgba(0.05, 0.05, 0.08, alpha); cr.show_text(w)
    else:
        cr.move_to(x, y); cr.text_path(w)
        cr.set_source_rgba(0, 0, 0, 0.85 * alpha); cr.set_line_width(16); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(1, 1, 1, alpha); cr.fill()
    cr.restore()


def phrases(words, maxw=4):
    """Owner 2026-12-17: words popping in one by one are tiring to read. Group the words into short stable phrases
    (max 4 words, broken at punctuation and pauses); the whole phrase stays on screen, only the colour follows the voice."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i); txt = w[2]
        nxt = words[i + 1] if i + 1 < len(words) else None
        if len(cur) >= maxw or txt.rstrip('*')[-1:] in '.,!?;:' or nxt is None or nxt[0] - w[1] > 0.35:
            out.append((words[cur[0]][0], words[cur[-1]][1], cur)); cur = []
    return out


def phrase_caption(cr, words, ph, t, emph, y=770, size=92):
    a0, a1, idx = ph
    alpha = ease((t - a0 + 0.05) / 0.12) * (1 - ease((t - a1 - 0.25) / 0.12))
    if alpha <= 0.01: return
    toks = [words[i][2].strip('*') for i in idx]
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    sp = te(cr, ' ').x_advance or size * 0.28
    full = sum(te(cr, w).x_advance for w in toks) + sp * (len(toks) - 1)
    if full > W * 0.86: size *= W * 0.86 / full; cr.set_font_size(size); sp = te(cr, ' ').x_advance or size * 0.28; full = sum(te(cr, w).x_advance for w in toks) + sp * (len(toks) - 1)
    x = (W - full) / 2
    for i, w in zip(idx, toks):
        said = t >= words[i][0] - 0.02
        key = words[i][2].startswith('*') or re.sub(r'\W', '', w).lower() in emph
        cr.move_to(x, y); cr.text_path(w)
        cr.set_source_rgba(0, 0, 0, 0.8 * alpha); cr.set_line_width(12); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        if said and key: cr.set_source_rgba(*B.YELLOW, alpha)
        elif said: cr.set_source_rgba(1, 1, 1, alpha)
        else: cr.set_source_rgba(1, 1, 1, 0.55 * alpha)
        cr.fill(); x += te(cr, w).x_advance + sp


def wrap_text(cr, text, size, maxw):
    cr.set_font_size(size); lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if te(cr, t).width > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines


def block_text(cr, text, y, size, alpha, color=(1, 1, 1), maxw=W * 0.84):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = wrap_text(cr, text, size, maxw)
    for i, ln in enumerate(lines):
        ext = te(cr, ln); x = (W - ext.width) / 2 - ext.x_bearing; yy = y + i * size * 1.22
        cr.move_to(x, yy); cr.text_path(ln)
        cr.set_source_rgba(0, 0, 0, 0.6 * alpha); cr.set_line_width(12); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(*color, alpha); cr.fill()
    return len(lines) * size * 1.22


def counter(cr, label, value, alpha):
    if alpha <= 0.01: return
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(40); cr.move_to(64, 250); cr.set_source_rgba(0.85, 0.85, 0.85, alpha); cr.show_text(label)
    cr.set_font_size(124); cr.move_to(56, 385); cr.set_source_rgba(0.98, 0.86, 0.36, alpha); cr.show_text(str(value))


def progress(cr, f):
    cr.rectangle(0, H - 10, W * f, 10); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()


# ----------------------------------------------------------------------------- scene drawing
def draw_world(cr, sc, lt, dur, seed):
    bg = sc.get('bg', 'night')
    D.background(cr, bg, lt, seed=seed)
    props = sc.get('props', [])
    if bg != 'indoor' and not any(p['kind'] == 'hills' for p in props): D.hills(cr, GY, seed=seed + 2)
    if bg in ('night', 'dark') and not any(p['kind'] in ('moon', 'sun') for p in props) and sc.get('moon', True): D.moon(cr, 840, 330, 52)
    for p in props:
        k, x = p['kind'], p.get('x', 0.5) * W; s = p.get('scale', 1.0)
        if k == 'house': D.house(cr, x, GY, s, p.get('lit', True))
        elif k == 'fence': D.fence(cr, p.get('x1', 0.2) * W, p.get('x2', 0.8) * W, GY, s)
        elif k == 'tree': D.tree(cr, x, GY, s, math.sin(lt * 0.8))
        elif k == 'wall': D.wall(cr, p.get('x1', 0.0) * W, p.get('x2', 1.0) * W, GY, p.get('h', 150))
        elif k == 'well': D.well(cr, x, GY, s)
        elif k == 'bucket': D.bucket(cr, x, GY, s)
        elif k == 'campfire': D.campfire(cr, x, GY, lt, s)
        elif k == 'coins': D.coins(cr, x, GY, p.get('n', 5), s)
        elif k == 'cage': D.cage(cr, x, GY, s)
        elif k == 'moon': D.moon(cr, x, p.get('y', 0.17) * H, 60 * s)
        elif k == 'sun': D.sun(cr, x, p.get('y', 0.2) * H, 70 * s)
        elif k == 'hills': D.hills(cr, GY, p.get('color', '#161c19'), seed + 5)
        elif k == 'stake_rope':
            tx = p.get('to_x', x / W + 0.2) * W; D.stake_rope(cr, x, GY, tx, GY - 300 * s, s)
    actors = sorted(sc.get('actors', []), key=lambda a: a.get('z', 0))
    for i, a in enumerate(actors):
        x = a.get('x', 0.5); face = a.get('face', 1); pose = a.get('pose', 'stand'); move = a.get('move')
        prog = ease(lt / max(0.1, dur * 0.85))
        alpha = 1.0
        prog = ease(lt / max(0.1, min(2.2, dur * 0.5)))
        if move == 'enter_left': x = (x - 0.55) + 0.55 * prog
        elif move == 'enter_right': x = (x + 0.55) - 0.55 * prog
        elif move == 'exit_right': x = x + (1.6 - x) * ease((lt - 0.8) / max(0.1, dur * 0.7))
        elif move == 'exit_left': x = x - (x + 0.6) * ease((lt - 0.8) / max(0.1, dur * 0.7))
        elif move == 'appear': alpha = ease(lt / 0.6)
        elif move == 'fade_out': alpha = 1 - ease((lt - dur * 0.4) / (dur * 0.5))
        pt = lt / 0.9 if pose == 'fall' else lt
        if move in ('enter_left', 'enter_right', 'exit_left', 'exit_right') and pose == 'stand':
            pose = 'walk'
            if (move.startswith('enter') and prog >= 0.999): pose = 'stand'
        y = GY + a.get('dy', 0)
        D.actor(cr, a['kind'], x * W, y, pt, face=face, pose=pose, scale=a.get('scale', 1.0), alpha=alpha, phase=i * 1.7)


def vignette():
    v = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(v)
    g = cairo.RadialGradient(W / 2, H * 0.5, H * 0.28, W / 2, H * 0.5, H * 0.72)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint(); return v


def frame_of(sc):
    """Automatic framing: fit all actors (their resting positions) big in the frame, ground at ~78% of the height."""
    cam = sc.get('cam', {})
    acts = sc.get('actors', [])
    if cam.get('close'):
        a = next((a for a in acts if a['kind'] == cam['close']), acts[0] if acts else {'kind': 'man', 'x': 0.5})
        h = D.PEOPLE.get(a['kind'], {'h': 300}).get('h', 300) * a.get('scale', 1.0)
        return 2.9, a.get('x', 0.5) * W + 20 * a.get('face', 1), GY - 0.80 * h
    xs = []
    for a in acts:
        x = a.get('x', 0.5); xs.append(x)
        if a.get('pose') in ('fall', 'lie'): xs += [x - 0.3 * a.get('face', 1), x + 0.12 * a.get('face', 1)]
    if not xs: xs = [0.5]
    lo, hi = min(xs), max(xs)
    need = (hi - lo) * W + 430
    z = min(1.75, max(1.05, W / need)) * cam.get('zoom_mul', 1.0)
    fx = (lo + hi) / 2 * W
    fy = GY - 0.23 * H / z
    return z, fx, fy


def camera(sc, lt, dur):
    z, fx, fy = frame_of(sc)
    push = 1 + 0.06 * ease(lt / max(0.5, dur))       # slow push-in
    return z * push, fx, fy + 10 * math.sin(lt * 0.4)


def render(story, lang, out_dir, preview=False):
    scenes = story['scenes']; slug = story['slug']; seed = sum(map(ord, slug))
    tmp = os.path.join(out_dir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    # 1) voice per scene -> timeline
    pcms, words, starts = [], [], []
    t = 0.25
    for i, sc in enumerate(scenes):
        text = sc['text'][lang]
        pcm, wb = voice(text.replace('*', ''), lang, os.path.join(tmp, f'v{i}.mp3'), preview)
        orig = text.split()
        if len(orig) == len(wb): wb = [(s_, e_, o) for (s_, e_, _), o in zip(wb, orig)]
        starts.append(t); pcms.append(pcm)
        words += [(t + s_, t + e_, w) for s_, e_, w in wb]
        t += (len(pcm) / SR if not preview else (wb[-1][1] if wb else 1)) + gap_after(text, i == len(scenes) - 1)
    ends = starts[1:] + [t]
    # the ending question is spoken too (shown as a text card, no word captions)
    epcm, ewb = voice(story['ending'][lang], lang, os.path.join(tmp, 'vend.mp3'), preview)
    end_start = t + 0.25
    edur = len(epcm) / SR if not preview else (ewb[-1][1] if ewb else 2)
    cpcm, cwb = voice(B.CTA[BRAND][lang], lang, os.path.join(tmp, 'vcta.mp3'), preview)
    cta_start = end_start + edur + 0.35
    total = cta_start + (len(cpcm) / SR if not preview else 2.2) + 1.0
    starts_all = starts + [end_start, cta_start]; pcms_all = pcms + [epcm, cpcm]
    print(f'{lang}: {len(scenes)} scenes, {total:.1f}s', flush=True)
    emph = set(re.sub(r'\W', '', w).lower() for sc in scenes for x in sc.get('emph', []) for w in x.split())
    # 2) audio
    vtrack = np.zeros(int(total * SR) + SR, np.float32)
    for st, pcm in zip(starts_all, pcms_all):
        a = int(st * SR); vtrack[a:a + len(pcm)] += pcm[:max(0, len(vtrack) - a)]
    vtrack = vtrack[:int(total * SR)]
    env = np.convolve(np.abs(vtrack), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
    env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total, 'mystery' if story.get('mood') == 'mystery' else 'tension', seed)   # owner 2026-12-17: tense music on nowMation/Príbehobox
    gain = 0.30 - 0.20 * env
    mix = vtrack * 1.0 + mus[:len(vtrack)] * gain[:len(mus)]
    wav = os.path.join(tmp, 'mix.f32')
    mix.astype(np.float32).tofile(wav)
    # 3) video
    mp4 = os.path.join(out_dir, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav,
                           '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    vig = vignette()
    nfr = int(total * FPS)
    wi = 0; phs = phrases(words)
    for fi in range(nfr):
        t = fi / FPS
        s = max(0, min(len(scenes) - 1, next((i for i, e in enumerate(ends) if t < e), len(scenes) - 1)))
        sc = scenes[s]; lt = t - starts[s] + 0.3; dur = ends[s] - starts[s]
        z, fx, fy = camera(sc, lt, dur)
        cr.save(); cr.translate(W / 2, H * 0.55); cr.scale(z, z); cr.translate(-fx, -fy)
        draw_world(cr, sc, lt, dur, seed + s)
        cr.restore()
        cr.set_source_surface(vig); cr.paint()
        # cut flash: quick dark dip at scene start
        if s > 0 and t - starts[s] < 0.16:
            cr.set_source_rgba(0, 0, 0, 1 - (t - starts[s]) / 0.16); cr.paint()
        if sc.get('counter'):
            c = sc['counter']; counter(cr, c.get(lang, c.get('en', '')), c['value'], ease((t - starts[s]) / 0.4))
        # caption: stable phrase, spoken words light up (no jumping)
        while wi + 1 < len(phs) and phs[wi + 1][0] <= t: wi += 1
        if phs and t < ends[-1]: phrase_caption(cr, words, phs[wi], t, emph)
        if t < ends[-1] - 0.1:
            B.hook(cr, story['thumb_text'][lang], t)
            B.tag(cr, B.BRANDS[BRAND][lang], B.BRANDS[BRAND]['accent'], 0.8)
        else:
            B.end_card(cr, story['ending'][lang], BRAND, lang, t - ends[-1], ease((t - ends[-1] + 0.1) / 0.5), cta_start - ends[-1] + 0.5)
        progress(cr, t / total)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg failed')
    # 4) thumbnail
    thumb(story, lang, os.path.join(out_dir, f'{slug}_{lang}_thumb.jpg'), seed)
    open(os.path.join(out_dir, f'{slug}_{lang}_thumbtext.txt'), 'w', encoding='utf-8').write(story['thumb_text'][lang])   # hand-written words for the AI thumbnail
    return mp4, total


def thumb(story, lang, path, seed):
    sc = story['scenes'][story.get('thumb_scene', 0)]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    z, fx, fy = frame_of(sc); z *= 1.3
    cr.save(); cr.translate(W / 2, H * 0.68); cr.scale(z, z); cr.translate(-fx, -fy)
    draw_world(cr, sc, 1.2, 4, seed); cr.restore()
    B.thumb_overlay(cr, story['thumb_text'][lang], BRAND, lang, (W * 0.5, H * 0.66))
    png = path[:-4] + '.png'; surf.write_to_png(png)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-vf', 'eq=saturation=1.35:contrast=1.08:brightness=0.03', '-q:v', '2', path], check=True); os.remove(png)


def post_files(story, lang, out_dir, brand=None):
    p = dict(story['post'][lang]); slug = story['slug']
    e = story.get('ending', {}); p['question'] = e.get(lang, '') if isinstance(e, dict) else str(e)
    p['cta'] = B.CTA[brand or BRAND][lang]
    for k in ('title', 'description', 'hashtags', 'question', 'cta'):
        open(os.path.join(out_dir, f'{slug}_{lang}_{k}.txt'), 'w', encoding='utf-8').write(p[k].strip())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('out'); ap.add_argument('--langs', default='en,sk')
    ap.add_argument('--preview', action='store_true'); a = ap.parse_args()
    story = json.load(open(a.story, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    res = {}
    for lang in a.langs.split(','):
        mp4, dur = render(story, lang, a.out, a.preview); post_files(story, lang, a.out); res[lang] = {'video': mp4, 'duration': dur}
    json.dump(res, open(os.path.join(a.out, 'result.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
