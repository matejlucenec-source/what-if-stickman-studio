#!/usr/bin/env python3
"""Parables in the fixed vector cartoon world (kern.py) - nowMation (EN) + Príbehobox (SK).
Story file: kbank/*.json. One sentence = one scene: set, camera, characters and props with keyframes, optional counter.
Keyframes: any number param may be a value or a list [[u, v], ...] (u = 0..1 progress of the scene), eased between keys.
Riders: an actor with "on": <index of a horse/frog actor in the same scene> sits on its back and moves with it (its x/y are ignored;
"on_dx"/"on_dy" shift it, in fractions of W/H; "on" may be keyframed to null to let it fall off, then x/y apply again).
    python3 kern_story.py kbank/01_cobra_hen.json out        (PREVIEW=1: no voice/music, estimated timing)"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
import cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kern as K

W, H, FPS = K.W, K.H, 30
OW, OH = K.OW, K.OH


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
    s = kv(it.get('s', 1.0), u)
    if it['type'] == 'horse':
        if kv(it.get('lie', 0), u) > 0.5: return (x - 430 * s, y - 560 * s, x + 430 * s, y)
        return (x - 400 * s, y - (790 + 200 * kv(it.get('rear', 0), u)) * s, x + 400 * s, y)
    if it['type'] == 'scorpion': return (x - 260 * s, y - 290 * s, x + 330 * s, y)
    if it['type'] == 'frog': return (x - 230 * s, y - 330 * s, x + 230 * s, y)
    if it['type'] == 'monkey': return (x - 230 * s, y - 400 * s, x + 260 * s, y)
    if it['type'] == 'rodent': return (x - 330 * s, y - 190 * s, x + 230 * s, y)
    if it['type'] == 'person': return (x - 150 * s, y - 870 * s, x + 150 * s, y + 20)
    if it['type'] == 'car': return (x - 340 * s, y - 270 * s, x + 340 * s, y)
    if it['type'] == 'bus': return (x - 520 * s, y - 370 * s, x + 520 * s, y)
    return (x - 200 * s, y - 280 * s, x + 200 * s, y)


def riding(sc, it, u):
    """the host actor this actor sits on (key "on"), or None"""
    if 'on' not in it: return None
    on = kv(it['on'], u); acts = sc.get('actors', [])
    if on is None or on is False or isinstance(on, bool): return None
    return acts[int(on)] if 0 <= int(on) < len(acts) and acts[int(on)]['type'] in K.BACK else None


def auto_cam(sc):
    """frame all characters tightly (Kennwerte-like close shots), the same box for the whole scene"""
    bs = [extent(it, u) for it in [a_ for a_ in sc.get('actors', []) if 'on' not in a_] + [p for p in sc.get('props', []) if p['type'] in ('cactus', 'nest', 'car', 'bus')] for u in (0.0, 0.5, 1.0)]
    bs = [b for b in bs if b[2] > -100 and b[0] < W + 100] or [(0, H * 0.5, W, H * 0.85)]
    x0, y0 = max(-50, min(b[0] for b in bs)), min(b[1] for b in bs); x1, y1 = min(W + 50, max(b[2] for b in bs)), max(b[3] for b in bs)
    if K.LONG:
        z = min(OW * 0.8 / max(1, x1 - x0), OH * 0.72 / max(1, y1 - y0)); z = max(1.0, min(2.0, z))
        return [((x0 + x1) / 2) / W, ((y0 + y1) / 2 + 0.03 * OH / z) / H, z]
    z = min(W * 1.0 / max(1, x1 - x0), H * 0.36 / max(1, y1 - y0)); z = max(1.3, min(2.6, z))
    return [((x0 + x1) / 2) / W, ((y0 + y1) / 2 - 0.08 * H / z) / H, z]


STAGE = [None]


def make_stage():
    """dark overlay with a soft light cone from the top (precomputed once)"""
    ys, xs = np.mgrid[0:OH, 0:OW].astype(np.float32)
    yn, xn = ys / OH, (xs - OW / 2) / OW
    half = 0.10 + 0.24 * yn                           # cone widens toward the floor
    cone = np.clip(1 - (np.abs(xn) - half) / 0.2, 0, 1) ** 1.5
    vig = np.clip(((xs / OW - 0.5) ** 2 + (ys / OH - 0.55) ** 2) * 1.6, 0, 1)
    a = np.clip(0.74 - 0.58 * cone + 0.22 * vig, 0, 0.9)
    img = np.zeros((OH, OW, 4), np.uint8)
    img[..., 0] = (14 * a).astype(np.uint8); img[..., 1] = (12 * a).astype(np.uint8); img[..., 2] = (12 * a).astype(np.uint8)
    img[..., 3] = (255 * a).astype(np.uint8)          # premultiplied BGRA
    surf = cairo.ImageSurface.create_for_data(bytearray(img.tobytes()), cairo.FORMAT_ARGB32, OW, OH)
    return surf


def draw_scene(cr, sc, u, t, flash=0.0, lang='en'):
    if sc.get('set') == 'photo':                       # real photo, screen space
        K.photo_bg(cr, sc['_photo'], u, tuple(sc.get('move', (-0.3, 0.3, 1.0, 1.12))))
        if sc.get('sign'): K.town_sign(cr, sc['sign'], u)
        if sc.get('lower'): K.lower_third(cr, sc['lower'][lang] if isinstance(sc['lower'], dict) else sc['lower'], sc.get('lower_sub', ''))
        if sc.get('tag'): K.tag(cr, sc['tag'], lang)
        if sc.get('counter'):
            c = sc['counter']; lb = c['label'][lang] if isinstance(c['label'], dict) else c['label']; K.counter(cr, lb, int(round(kv(c['value'], u))), 90 if K.LONG else 170)
        if flash > 0: cr.rectangle(0, 0, OW, OH); cr.set_source_rgba(1, 1, 1, flash); cr.fill()
        return
    if 'cam' not in sc or sc['cam'] == 'auto':
        sc['cam'] = auto_cam(sc)
        if sc.get('_close'):                           # big close-up on the main character (head and chest)
            main = next((a_ for a_ in sc['actors'] if a_['type'] in ('person', 'hen', 'snake', 'horse', 'frog', 'scorpion', 'wolf', 'monkey') and 'on' not in a_), sc['actors'][0])
            x0, y0, x1, y1 = extent(main, 0.5)
            hh = max(1, y1 - y0); z = max(1.6, min(3.2, H * 0.38 / (hh * 0.55)))
            sc['cam'] = [((x0 + x1) / 2) / W, (y0 + hh * 0.12 + 0.26 * H / z) / H, z]
    cam = kv(sc['cam'], u)
    if not (isinstance(sc['cam'], list) and sc['cam'] and isinstance(sc['cam'][0], list)):   # owner 2026-12-23 (best channels): the camera never
        cam = [cam[0], cam[1], cam[2] * (1 + 0.06 * u)]                                       # stands still: a slow push-in on every still shot
        g_it = next((q for q in sc.get('props', []) + sc.get('actors', []) if q.get('glow')), None)
        if g_it is not None:                                     # the thing that matters ('glow'): the camera drifts toward it and closes in
            gx, gy = kv(g_it.get('x', 0.5), u), kv(g_it.get('y', 0.8), u) - 0.08; e_ = K.ease(min(1.0, u * 1.4))
            cam = [cam[0] + (gx - cam[0]) * 0.55 * e_, cam[1] + (gy - cam[1]) * 0.35 * e_, cam[2] * (1 + 0.14 * e_)]
    cr.save()
    cx, cy, z = cam[0] * W, cam[1] * H, max(1.0, cam[2])
    if K.LONG:
        cx = min(max(cx, OW / 2 / z), W - OW / 2 / z); cy = min(max(cy, OH / 2 / z), H - OH / 2 / z)
        cr.translate(OW / 2, OH / 2); cr.scale(z, z); cr.translate(-cx, -cy)
    else:
        cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H * 0.6 / z), H - H * 0.4 / z)   # never show outside the set
        cr.translate(W / 2, H * 0.6); cr.scale(z, z); cr.translate(-cx, -cy)
    K.SETS[sc.get('set', 'desert')](cr, t, **{k: kv(v, u) for k, v in sc.get('set_args', {}).items()})
    if STAGE[0] is not None:                          # Kennwerte stage: dark set, one soft light cone, people stay bright
        cr.save(); cr.identity_matrix(); cr.set_source_surface(STAGE[0], 0, 0); cr.paint(); cr.restore()
    items = sc.get('props', []) + sc.get('actors', [])
    def zkey(q):
        h = riding(sc, q, u)
        if h is not None: return zkey(h) + 0.001                 # a rider is drawn right after its host
        return kv(q.get('y', 0.8), u) + (0.5 if q.get('front') else 0)
    def params(q):
        return {k: kv(v[lang] if isinstance(v, dict) and lang in v else v, u) for k, v in q.items() if k not in ('type', 'front', 'on', 'on_dx', 'on_dy')}
    for it in sorted(items, key=zkey):
        p = params(it)
        host = riding(sc, it, u)
        if host is not None:                                   # sit on the host's back (horse / frog)
            hp = params(host); hp.pop('glow', None); hp.pop('tear', None); hp.pop('sil', None)
            bx, by, ang = K.BACK[host['type']](hp.pop('x', 0.5) * W, hp.pop('y', 0.8) * H, t, **hp)
            if it['type'] == 'person': by += 290 * p.get('s', 1.0); p['rot'] = p.get('rot', 0.0) + ang
            p['x'] = bx / W + kv(it.get('on_dx', 0.0), u); p['y'] = by / H + kv(it.get('on_dy', 0.0), u)
        if 'look' in p and p['look'] is not None: p['look'] = tuple(p['look'])
        x, y = p.pop('x', 0.5) * W, p.pop('y', 0.8) * H
        g_ = p.pop('glow', None)
        if g_:                                         # warm glow behind the thing that matters (Kennwerte fruit bowl)
            rr = 260 * p.get('s', 1.0) * (1 + 0.06 * math.sin(t * 3)); yy = y - rr * 0.35
            gr = cairo.RadialGradient(x, yy, 0, x, yy, rr); gr.add_color_stop_rgba(0, 1, 0.92, 0.6, 0.85); gr.add_color_stop_rgba(0.45, 1, 0.8, 0.35, 0.35); gr.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
            cr.arc(x, yy, rr, 0, 2 * math.pi); cr.set_source(gr); cr.fill()
        if it['type'] in K.CHARS:
            if 'tear' in p: p['tear_'] = p.pop('tear')
            sil = p.pop('sil', False); K.SIL[0] = '#17171c' if sil else None
            K.CHARS[it['type']](cr, x, y, t, **p); K.SIL[0] = None
        else:
            K.PROPS[it['type']](cr, x, y, **p)
    cr.restore()
    if sc.get('tag'): K.tag(cr, sc['tag'], lang)
    if sc.get('place'): K.place_label(cr, sc['place'][lang] if isinstance(sc['place'], dict) else sc['place'])
    if sc.get('key'): K.keyword(cr, sc['key'][lang] if isinstance(sc['key'], dict) else sc['key'], u)
    if sc.get('chapter') and u < 0.35:
        a_ = min(1, u / 0.05) * min(1, (0.35 - u) / 0.08)
        cr.rectangle(0, OH * 0.38, OW, OH * 0.2); cr.set_source_rgba(0, 0, 0, 0.6 * a_); cr.fill()
        cr.push_group(); K.caption(cr, sc['chapter'][lang], OH * 0.5, 110 if K.LONG else 100); cr.pop_group_to_source(); cr.paint_with_alpha(a_)
    if sc.get('counter'):
        c = sc['counter']; lb = c['label'][lang] if isinstance(c['label'], dict) else c['label']; K.counter(cr, lb, int(round(kv(c['value'], u))), 90 if K.LONG else 170)
    if sc.get('lower'): K.lower_third(cr, sc['lower'][lang] if isinstance(sc['lower'], dict) else sc['lower'], sc.get('lower_sub', ''))
    if sc.get('sign'): K.town_sign(cr, sc['sign'], u)
    if flash > 0: cr.rectangle(0, 0, OW, OH); cr.set_source_rgba(1, 1, 1, flash); cr.fill()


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
HEAD = {'en': 'You are the narrator of a gripping animated story, like a great storyteller telling it to a friend: warm, clear, lively, '
              'at a natural brisk pace, never slow or sleepy, with real emotion on the key words. Follow the short note in square brackets '
              'for the feeling of each line. Never whisper, never shout, never sing. '
              'After EVERY line make a clear pause of one full second. Never read the notes in brackets aloud.',
        'sk': 'Si rozprávač napínavého animovaného príbehu, ako dobrý rozprávač, ktorý ho rozpráva kamarátovi: teplý, zreteľný, živý hlas, '
              'prirodzené svižné tempo, nikdy nie pomaly ani ospalo, so skutočnou emóciou na dôležitých slovách. Hovor čistou spisovnou '
              'SLOVENČINOU so slovenskou výslovnosťou (nie česky). Pri každej vete sa riaď krátkou poznámkou v hranatých zátvorkách. Nikdy nešepkaj, nekrič a nespievaj. Po KAŽDEJ vete urob '
              'zreteľnú pauzu jednu celú sekundu. Poznámky v zátvorkách nikdy nečítaj nahlas.'}


HEAD_CRIME = {'en': 'You are the narrator of a gripping true-crime documentary about the 1990s mafia: low, tense, confident, FAST-PACED and '
                    'urgent, like a crime podcast host telling a dark story, never slow or drawn out. Follow the short note in square brackets '
                    'for each line. Lean into the dialogue lines in quotes like a scene. Never whisper, never shout, never sing. After EVERY '
                    'line make a clear pause of one full second. Never read the notes in brackets aloud.',
              'sk': 'Si rozprávač napínavého kriminálneho dokumentu o mafii z 90. rokov: hlboký, napätý, sebaistý hlas, RÝCHLE a naliehavé tempo, '
                    'ako moderátor true-crime podcastu, ktorý rozpráva temný príbeh kamarátovi: živo, s emóciami a dôrazom na dôležité slová, '
                    'nikdy nie odrecitované ani monotónne. Nikdy nehovor pomaly ani rozťahane. Hovor čistou spisovnou SLOVENČINOU so slovenskou '
                    'výslovnosťou (nie česky): prevzaté slová ako deka, dekou, telefón, nervy, lekár, televízia, detail vyslovuj s tvrdým d, t, n, l. '
                    'Čísla a roky čítaj presne tak, ako sú napísané slovami. Pri každej vete sa riaď poznámkou v hranatých zátvorkách. '
                    'Repliky v úvodzovkách zahraj ako scénu. Nikdy nešepkaj, nekrič a nespievaj. Po KAŽDEJ vete urob zreteľnú pauzu jednu '
                    'celú sekundu. Poznámky v zátvorkách nikdy nečítaj nahlas.'}
STYLE = os.environ.get('KSTYLE', '')


def gemini_take(texts, tones, lang, SR):
    import base64, urllib.request, urllib.error, time
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not key: return None
    prompt = (HEAD_CRIME if STYLE == 'crime' else HEAD)[lang] + '\n\n' + '\n'.join(f'[{tn}] {tx}' for tx, tn in zip(texts, tones))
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
    """long scripts: several takes of <= 20 lines (a single take gets too long); a failed take -> None lines (Chirp)"""
    if lang == 'sk':                                   # numbers as Slovak words, so the voice never misreads a year
        import sknum; texts = [sknum.say(t) for t in texts]
    if len(texts) <= 22: return acted_one(texts, tones, lang, SR)
    n = -(-len(texts) // 20); k = -(-len(texts) // n); out = []
    for i in range(0, len(texts), k):
        r = acted_one(texts[i:i + k], tones[i:i + k], lang, SR)
        out += r if r else [None] * len(texts[i:i + k])
    return out if any(out) else None


def acted_one(texts, tones, lang, SR):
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
    def sane(sg):
        if sg is None: return False
        for x, tx in zip(sg, texts):
            exp = max(0.8, len(tx.split()) / 2.6); d = len(x) / SR
            if d > exp * 2.3 + 1.5 or d < exp * 0.35: return False
        return True
    def prop_cut():                                    # third way: cut where the text says, snapped to the nearest quiet spot
        k = int(0.03 * SR); e = np.convolve(np.abs(pcm), np.ones(k) / k, 'same'); tot = len(pcm)
        w = np.array([len(t) + 8 for t in texts], float); cum = np.cumsum(w) / w.sum(); cuts = [0]
        for c in cum[:-1]:
            i0 = int(c * tot); lo, hi = max(cuts[-1] + int(0.4 * SR), i0 - int(1.5 * SR)), min(tot - 1, i0 + int(1.5 * SR))
            cuts.append(lo + int(np.argmin(e[lo:hi])) if hi > lo else i0)
        cuts.append(tot); print('voice: take cut by text length + quiet spots', flush=True)
        return [pcm[a:b] for a, b in zip(cuts, cuts[1:])]
    if segs is not None and not sane(segs): segs = None
    if segs is None:                                   # second way: align the whole take, cut between the lines
        full = ' '.join(texts); ws = align.align(pcm, SR, lang, full)
        if not ws or len(ws) != len(full.split()): ws = None
        segs, k = ([], 0) if ws else (prop_cut(), -1)
        for i, tx in enumerate(texts if ws else []):
            n = len(tx.split()); seg = ws[k:k + n]; k += n
            a = max(0.0, seg[0][0] - 0.06); b = seg[-1][1] + 0.12
            if k < len(ws): b = min(b, ws[k][0] - 0.02)
            segs.append(pcm[int(a * SR):int(b * SR)])
        print('voice: take cut by whole-take alignment', flush=True)
        if not sane(segs): segs = prop_cut()
    tempo = float(os.environ.get('KTEMPO', '1.08') if STYLE != 'crime' else '1.1')
    def tight(x):
        e = np.abs(x); k = int(0.02 * SR); env = np.convolve(e, np.ones(k) / k, 'same'); on = np.where(env > max(0.01, env.max() * 0.04))[0]
        if len(on): x = x[max(0, on[0] - int(0.04 * SR)):on[-1] + int(0.08 * SR)]
        if tempo != 1.0:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={tempo}', '-f', 'f32le', '-'],
                               input=x.astype(np.float32).tobytes(), capture_output=True)
            if r.returncode == 0: x = np.frombuffer(r.stdout, np.float32).copy()
        return x
    segs = [tight(x) for x in segs]
    out = []
    for x, tx in zip(segs, texts):
        ws = align.align(x, SR, lang, tx)
        if not ws or len(ws) != len(tx.split()):
            d = len(x) / SR; toks = tx.split(); tot = sum(len(w) + 1 for w in toks); t0 = 0.0; ws = []
            for w in toks: dd = d * (len(w) + 1) / tot; ws.append((t0, t0 + dd, w)); t0 += dd
        out.append((x, ws))
    print('voice: acted take cut into', len(out), 'lines', flush=True)
    return out

def sfx(name, SR):
    """small synthesized sound effects (no licences needed)"""
    r = np.random.default_rng(abs(hash(name)) % 999)
    def env(n, a, d): e = np.exp(-np.arange(n) / (d * SR)); e[:int(a * SR)] *= np.linspace(0, 1, int(a * SR)); return e
    def noise(n, lp):
        x = r.standard_normal(n).astype(np.float32); k = max(1, int(SR / lp)); return np.convolve(x, np.ones(k) / k, 'same') * np.sqrt(k)
    def thud(d=0.35, f=70):
        n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t * (1 - 0.3 * t)) * env(n, 0.003, 0.09) + noise(n, 900) * env(n, 0.001, 0.03) * 0.5).astype(np.float32)
    if name == 'door': return thud() * 0.9
    if name == 'gavel': return np.concatenate([thud(0.25, 220) * 0.8, np.zeros(int(0.12 * SR)), thud(0.4, 200)]).astype(np.float32)
    if name == 'car':
        n = int(2.6 * SR); t = np.arange(n) / SR; f = 38 + 10 * np.clip(1 - t / 2.2, 0, 1)
        eng = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * 0.35 + noise(n, 300) * 0.15
        e = np.minimum(1, t / 0.4) * np.clip((2.6 - t) / 0.6, 0, 1); x = eng * e
        x[int(1.9 * SR):int(1.9 * SR) + int(0.35 * SR)] += thud() * 0.9; return x.astype(np.float32)
    if name == 'bell':
        n = int(1.4 * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1568, 0.5), (2350, 0.3), (3136, 0.15))) * env(n, 0.002, 0.35) * 0.6).astype(np.float32)
    if name == 'clang':
        n = int(1.8 * SR); t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((180, 0.5), (437, 0.4), (912, 0.25), (1530, 0.15))) * env(n, 0.002, 0.5)
        return (x * 0.7 + thud(0.4, 60)[:n].tolist() + [0] * 0 if False else x * 0.7).astype(np.float32)
    if name == 'glass':
        n = int(1.2 * SR); t = np.arange(n) / SR; x = np.diff(noise(n + 1, 12000)) * env(n, 0.001, 0.08) * 0.8
        for k_ in range(9):
            i = int(r.uniform(0.02, 0.8) * SR); m = int(0.25 * SR); f = r.uniform(2500, 6000)
            x[i:i + m] += np.sin(2 * np.pi * f * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.04 * SR)) * 0.25
        return x.astype(np.float32)
    if name == 'paper': n = int(0.5 * SR); return (noise(n, 5000) * env(n, 0.02, 0.12) * 0.25).astype(np.float32)
    if name == 'heart':
        b = np.concatenate([thud(0.2, 50), np.zeros(int(0.12 * SR)), thud(0.25, 45) * 0.7, np.zeros(int(0.5 * SR))])
        return np.tile(b, 3).astype(np.float32) * 0.9
    if name == 'hit':
        n = int(2.5 * SR); t = np.arange(n) / SR; return ((np.sin(2 * np.pi * 42 * t) * 0.8 + noise(n, 200) * 0.4) * env(n, 0.002, 0.7)).astype(np.float32)
    return np.zeros(1, np.float32)


def main(story_path, out):
    global STYLE
    st = json.load(open(story_path, encoding='utf-8')); slug = st['slug']; os.makedirs(out, exist_ok=True)
    if st.get('stage', 'spot' if '/kbank/' in os.path.abspath(story_path) else None) == 'spot':   # all fables: Kennwerte stage look
        STAGE[0] = make_stage()
        for i_, sc_ in enumerate(st['scenes']):
            if 'cam' not in sc_ and i_ % 3 == 2 and any(a_['type'] == 'person' and not isinstance(a_.get('x', 0.5), list) for a_ in sc_.get('actors', [])): sc_['_close'] = True
    STYLE = st.get('style', STYLE)
    prev = bool(os.environ.get('PREVIEW'))
    if not prev:
        import engine
        from music import music, SR
    else:
        SR = 48000
    for lang in (os.environ.get('LANGS', '').replace(',', ' ').split() or st.get('langs', ['en', 'sk'])):
        if st.get('tempo'): os.environ['KTEMPO'] = str(st['tempo'])   # owner 2026-12-23: 'rozprávač nemusí byť pomalý', per story
        lines = [(sc[lang], i, sc.get('twist', False), False, sc.get('hold', 0.15)) for i, sc in enumerate(st['scenes'])]
        lines += [(r[lang], -1, False, True, 0) for r in st['reflection']] + [(st['question'][lang], -1, False, True, 0)]
        acted = None if prev else acted_lines([l[0] for l in lines], [(st['scenes'][l[1]].get('tone', 'calm storyteller') if l[1] >= 0 else ('slow, warm, thoughtful' if l[3] else 'calm')) for l in lines], lang, SR)
        if not prev and os.environ.get('REQUIRE_ACTED') and (not acted or not all(acted)):
            raise SystemExit('no acted voice today (Gemini quota) - not sending a robotic voice')
        t, parts, words = 0.4, [], []
        for j, (txt, sc, twist, refl, hold) in enumerate(lines):
            if acted and acted[j]:
                pcm, ws = acted[j]
            elif prev and not acted:
                toks = txt.split(); ws, d = [], 0.0
                for w in toks: ws.append((d, d + 0.32, w)); d += 0.36
                pcm = np.zeros(int(d * SR), np.float32)
            else:
                pcm, ws = engine.voice(txt, lang, os.path.join(out, f'v_{lang}_{j}'))
            if j: t += (0.55 if twist else (0.7 if refl and not lines[j - 1][3] else 0.3)) if STYLE == 'crime' else (0.7 if twist else (0.9 if refl and not lines[j - 1][3] else (0.35 if refl else 0.25)))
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
            mus = mus / max(1e-6, float(np.sqrt(np.mean(mus[:int(min(total, 60) * SR)] ** 2)))) * 0.2   # same loudness for every track
            vo = np.zeros(int(total * SR), np.float32)
            for t0, pcm, *_ in parts: vo[int(t0 * SR):int(t0 * SR) + len(pcm)] += pcm
            env = np.convolve((np.abs(vo) > 0.01).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
            gap, under = st.get('music_level', [0.17, 0.085])   # Kennwerte: a quiet bed ~20 dB under the voice, felt more than heard
            g = gap - (gap - under) * np.clip(env * 3, 0, 1)
            if twist_t is not None:
                tp = next(p for p in parts if p[3]); a = int((tp[0] - 1.0) * SR); b = min(len(g), int((tp[0] + len(tp[1]) / SR + tp[5] + 1.2) * SR)); n = int(0.35 * SR)
                ramp = np.zeros(b - a, np.float32); ramp[:n] = np.linspace(1, 0, n); ramp[-n:] = np.linspace(0, 1, n); g[a:b] *= ramp
            fx = np.zeros_like(vo)
            for t0w, (sc_i, a, b) in [(0, w_) for w_ in win]:
                for u_, name in st['scenes'][sc_i].get('sfx', []):
                    snd = sfx(name, SR); i0 = int((a + u_ * (b - a)) * SR)
                    if i0 < len(fx): fx[i0:i0 + len(snd)] += snd[:len(fx) - i0]
            mix = np.clip(vo + mus * g + fx * 0.55, -1, 1)
        with wave.open(wav, 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, OW, OH); cr = cairo.Context(surf)
        dark = None
        mp4 = os.path.join(out, f'{slug}_{lang}.mp4')
        stills = [float(x) for x in os.environ.get('STILLS', '').split(',') if x]
        ff = None if stills else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-', '-i', wav,
                               *(['-vf', 'eq=saturation=0.6:contrast=1.12:brightness=-0.025,vignette=PI/5,noise=alls=6:allf=t+u'] if st.get('grade') else []),
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                               '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
        frames = [int(x * FPS) for x in stills] if stills else range(int(total * FPS))
        for fi in frames:
            tt = fi / FPS
            if tt >= refl_t:
                sc_i, a, b = win[-1]; draw_scene(cr, st['scenes'][sc_i], 1.0, tt, 0.0, lang)
                cr.rectangle(0, 0, OW, OH); cr.set_source_rgba(0.05, 0.03, 0.06, min(0.5, (tt - refl_t) / 0.6 * 0.5)); cr.fill()
            else:
                k = max(i for i, w_ in enumerate(win) if w_[1] <= tt or i == 0); sc_i, a, b = win[k]
                fl = max(0.0, 0.7 - abs(tt - (twist_t + 0.12)) * 5) if twist_t is not None else 0.0
                draw_scene(cr, st['scenes'][sc_i], (tt - a) / max(0.5, b - a), tt, fl, lang)
            cur = [w for w in words if w[0] - 0.02 <= tt < w[1] + 0.12]
            if cur and not st.get('captions', True) and not cur[-1][3]: cur = []
            if cur:
                a_, b_, w, refl = cur[-1]; K.caption(cr, w.strip('"„“'), (OH * 0.55 if refl else OH * 0.88) if K.LONG else (930 if refl else 640), 100 if refl else 90)
            surf.flush(); buf = bytes(surf.get_data())
            if st.get('whip') and tt < refl_t:                 # whip-pan blur across every cut (Ujo Hugo style)
                dcut = min((abs(tt - w_[1]) for w_ in win[1:]), default=9)
                if dcut < 0.14:
                    import cv2
                    k_ = int(9 + (0.14 - dcut) / 0.14 * 140) | 1
                    arr = np.frombuffer(buf, np.uint8).reshape(OH, OW, 4)
                    buf = cv2.blur(arr, (k_, 1)).tobytes()
            if ff: ff.stdin.write(buf)
            else:
                from PIL import Image
                Image.frombuffer('RGBA', (OW, OH), buf, 'raw', 'BGRA', 0, 1).convert('RGB').save(os.path.join(out, f'still_{lang}_{tt:05.1f}.jpg'), quality=85)
        if ff: ff.stdin.close(); ff.wait()
        # cover
        if st.get('cover_frame'):
            cf = dict(st['cover_frame']); [cf.pop(k_, None) for k_ in ('tag', 'counter', 'chapter')]; draw_scene(cr, cf, 0.5, 3.0, 0.0, lang)
        else:
            ci = st.get('cover_scene', 0); k = next(i for i, w_ in enumerate(win) if w_[0] == ci); sc_i, a, b = win[k]
            draw_scene(cr, st['scenes'][sc_i], st.get('cover_u', 0.6), a + 1, 0.0, lang)
        surf.flush()
        from PIL import Image
        import thumbstyle                                  # owner 2026-12-23: own look per channel: dark cinematic + serif + one red word
        ctext = '|'.join(l.strip()[:1].upper() + l.strip()[1:] for l in st['cover'][lang].split('|'))
        thumbstyle.compose(Image.frombuffer('RGBA', (OW, OH), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB'), ctext, 'story') \
            .save(os.path.join(out, f'{slug}_{lang}_thumb.jpg'), quality=92)
        chap = '\n'.join('%d:%02d %s' % (int(a) // 60, int(a) % 60, st['scenes'][sc_i]['chapter'][lang]) for sc_i, a, b in win if st['scenes'][sc_i].get('chapter'))
        if chap and not chap.startswith('0:00'): chap = '0:00 Úvod\n' + chap if lang == 'sk' else '0:00 Intro\n' + chap
        if st.get('ai_thumb') and not prev:                  # AI picture + punchy words (owner 2026-12-21: 'náhľadovka vygenerovaná AI, úderná')
            try:
                import thumbai; at = st['ai_thumb']
                img = thumbai.make({'prompt': at['prompt'], 'l1': at['l1'][lang], 'l2': at.get('l2', {}).get(lang, ''), 'fmt': '16x9' if K.LONG else '9x16',
                                    'accent': at.get('accent', '#ffd400'), 'arrow': at.get('arrow', False)}, seed=at.get('seed', 7))
                img.resize((OW, OH) if K.LONG else (1080, 1920)).save(os.path.join(out, f'{slug}_{lang}_thumb.jpg'), quality=92); st = dict(st, thumb=None)
                print('ai thumb ok', flush=True)
            except Exception as e: print('ai thumb failed', str(e)[:200], flush=True)
        if st.get('thumb'):                                  # hand-composed thumbnail (mbank/thumbs.py)
            sys.path.insert(0, os.path.join(HERE, 'mbank')); import thumbs
            thumbs.MAKE[st['thumb']](os.path.join(out, f'{slug}_{lang}_thumb.jpg'), lang)
        for key in ('title', 'description', 'hashtags', 'question', 'social'):
            if key in st: open(os.path.join(out, f'{slug}_{lang}_{key}.txt'), 'w', encoding='utf-8').write(st[key][lang].replace('{CHAPTERS}', chap))
        open(os.path.join(out, f'{slug}_{lang}_cta.txt'), 'w', encoding='utf-8').write(st.get('cta', {}).get(lang, ''))
        print('ok', mp4, f'{total:.1f}s', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
