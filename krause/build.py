#!/usr/bin/env python3
"""Familie Krause / Rodina Kováčovcov: voices (Gemini TTS, one voice per character) + timeline + scenes.json for engine/render.py.
    python3 build.py ep01.json de engine/videos/krause_de [--fake]     (--fake: silent estimated timing, for layout tests)
env GEMINI_API_KEY. Nothing secret is printed."""
import base64, json, os, re, subprocess, sys, time, urllib.request, urllib.error
import numpy as np

EP, LANG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FAKE = '--fake' in sys.argv
SR = 24000
ep = json.load(open(EP, encoding='utf-8')); B = ep['board'][LANG]; L = ep['lines']

VOICE = {'jens': 'Algenib', 'sabine': 'Kore', 'lea': 'Leda', 'oma': 'Sulafat', 'durchsage': 'Iapetus'}
STYLE = {
 'de': {'jens': 'Sprich das sehr trocken, flegmatisch und monoton, wie ein müder Familienvater, den nichts mehr überrascht. Langsam, null Begeisterung:',
        'sabine': 'Sprich das trocken, ruhig und leicht genervt, wie eine Mutter, die alles im Griff hat:',
        'lea': 'Sprich das gelangweilt und sarkastisch, monoton, wie eine sechzehnjährige Jugendliche, die nicht vom Handy aufschaut:',
        'oma': 'Sprich das laut, fröhlich und aufgeregt, wie eine alte Oma am Telefon:',
        'durchsage': 'Sprich das wie eine gelangweilte, monotone Bahnhofsdurchsage, sachlich und völlig ohne Gefühl:'},
 'sk': {'jens': 'Povedz to po slovensky, veľmi suchopárne, flegmaticky a monotónne, ako unavený otec rodiny, ktorého už nič neprekvapí. Pomaly, bez nadšenia:',
        'sabine': 'Povedz to po slovensky, suchopárne, pokojne a trochu podráždene, ako mama, ktorá má všetko pod kontrolou:',
        'lea': 'Povedz to po slovensky, znudene a sarkasticky, monotónne, ako šestnásťročná tínedžerka, ktorá nezdvihne hlavu od mobilu:',
        'oma': 'Povedz to po slovensky, nahlas, veselo a vzrušene, ako stará babka do telefónu:',
        'durchsage': 'Povedz to po slovensky ako znudené, monotónne hlásenie na železničnej stanici, vecne a úplne bez emócií:'}}
FX = {'oma': 'highpass=f=320,lowpass=f=3300,volume=1.3', 'durchsage': 'highpass=f=260,lowpass=f=4200,aecho=0.8:0.6:70:0.22,volume=1.2'}
MODELS = [m for m in [os.environ.get('GEMINI_TTS_MODEL'), 'gemini-2.5-flash-preview-tts', 'gemini-2.5-pro-preview-tts'] if m]


def gemini_tts(text, who, prompt=None):
    key = os.environ['GEMINI_API_KEY'].strip()
    body = {'contents': [{'parts': [{'text': prompt or f"{STYLE[LANG][who]} {text}"}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': VOICE[who]}}}}}
    last = ''
    for model in MODELS:
        for i in range(6):
            try:
                req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                             json.dumps(body).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': key})
                r = json.load(urllib.request.urlopen(req, timeout=180))
                return np.frombuffer(base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']), np.int16).astype(np.float32) / 32768
            except urllib.error.HTTPError as e:
                last = f'{model} HTTP {e.code}'
                if e.code == 404: break
                time.sleep(30 if e.code in (429, 503) else 5)
            except (KeyError, IndexError) as e:
                last = f'{model} no audio'; time.sleep(3)
            except Exception as e:
                last = f'{model} {e}'; time.sleep(5)
    raise SystemExit('TTS failed: ' + last)


def fx(a, chain):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', chain, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'],
                       input=a.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)


def trim(a, th=0.012):
    idx = np.where(np.abs(a) > th)[0]
    return a if not len(idx) else a[max(0, idx[0] - int(.03 * SR)): idx[-1] + int(.06 * SR)]


# ---------- voices: ONE request per character (all their lines, long pauses between), split at the pauses; cached
import hashlib
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tts_cache'); os.makedirs(CACHE, exist_ok=True)
GAP = {'de': 'Lies die folgenden Sätze nacheinander vor. Mache nach jedem Satz eine lange Pause von drei Sekunden.',
       'sk': 'Prečítaj nasledujúce vety jednu po druhej. Po každej vete urob dlhú pauzu tri sekundy.'}

def ckey(who, txt): return os.path.join(CACHE, hashlib.sha1(f'{LANG}|{who}|{VOICE[who]}|{STYLE[LANG][who]}|{txt}'.encode()).hexdigest()[:20] + '.npy')

def split(a, n):
    """cut a batch recording into n lines at the n-1 longest pauses"""
    hop = int(.02 * SR); e = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a) - hop, hop)])
    quiet = e < max(0.006, np.percentile(e, 60) * 0.12); runs, k = [], 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]: j += 1
            if (j - k) * .02 >= 0.55 and k > 0 and j < len(quiet): runs.append((j - k, k, j))
            k = j
        else: k += 1
    if len(runs) < n - 1: return None
    cuts = sorted(sorted(runs, reverse=True)[:n - 1], key=lambda r: r[1])
    pts = [0] + [int((k + j) / 2 * hop) for _, k, j in cuts] + [len(a)]
    return [trim(a[pts[m]:pts[m + 1]]) for m in range(n)]

clips = [None] * len(L)
for who in dict.fromkeys(ln['who'] for ln in L):
    idx = [i for i, ln in enumerate(L) if ln['who'] == who]
    if FAKE:
        for i in idx: clips[i] = np.zeros(int(len(L[i][LANG].split()) / 2.3 * SR) + int(.3 * SR), np.float32)
        continue
    todo = [i for i in idx if not os.path.exists(ckey(who, L[i][LANG]))]
    if todo:
        parts = None
        if len(todo) > 1:
            prompt = f"{STYLE[LANG][who]} {GAP[LANG]}\n\n" + "\n\n".join(L[i][LANG] for i in todo)
            parts = split(gemini_tts('', who, prompt), len(todo))
            print(who, 'batch', 'ok' if parts else 'split failed -> one by one', flush=True)
        if parts is None: parts = [trim(gemini_tts(L[i][LANG], who)) for i in todo]
        for i, a in zip(todo, parts):
            if who in FX: a = fx(a, FX[who])
            np.save(ckey(who, L[i][LANG]), a.astype(np.float32))
    for i in idx:
        clips[i] = np.load(ckey(who, L[i][LANG])); print(f'line {i + 1} {who}: {len(clips[i]) / SR:.1f}s', flush=True)
t = 0.35; starts, ends = [], []
for i, (ln, a) in enumerate(zip(L, clips)):
    t += ln.get('pause', 0.28) if i else 0
    starts.append(t); t += len(a) / SR; ends.append(t)
END = t + 2.4
vo = np.zeros(int((END + .5) * SR), np.float32)
for s, a in zip(starts, clips): vo[int(s * SR): int(s * SR) + len(a)] += a
os.makedirs(os.path.join(OUT, 'audio'), exist_ok=True)
import wave
with wave.open(os.path.join(OUT, 'audio', 'vo.wav'), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(vo, -1, 1) * 32767).astype(np.int16).tobytes())
words = []
for i, (ln, s, e) in enumerate(zip(L, starts, ends)):
    ws = ln[LANG].split(); tot = sum(len(w) + 1 for w in ws); acc = s
    for w in ws:
        d = (e - s) * (len(w) + 1) / tot; words.append({'w': w, 's': round(acc, 3), 'e': round(acc + d, 3), 'sent': i}); acc += d
json.dump(words, open(os.path.join(OUT, 'audio', 'vo.words.json'), 'w'), ensure_ascii=False)

# ---------- scenes
PEOPLE = {
    'jens':   {'skin': '#eab796', 'hair_style': 'short', 'hair': '#6b4f3a', 'stubble': '#5a4636', 'coat': '#3f5b46', 'pants': '#2d3340', 'scarf': '#b23a48', 'shoes': '#2a2420'},
    'sabine': {'skin': '#f2c9a9', 'hair_style': 'bun', 'hair': '#c99a5b', 'coat': '#7a2e3a', 'pants': '#2b2b33', 'scarf': '#e9c46a', 'blush': True},
    'lea':    {'skin': '#f0c4a3', 'hair_style': 'long', 'hair': '#2f2219', 'top': '#5b5f97', 'pants': '#1f2433', 'shoes': '#e8e8e8'}}
by = {}
for i, ln in enumerate(L): by.setdefault(ln['scene'], []).append(i)
TALK = {w: [i for i, ln in enumerate(L) if ln['who'] == w] for w in PEOPLE}
LEAD = {'A': 0.35, 'B': 0.9, 'C': 1.1, 'D': 0.8, 'D2': 0.3, 'E': 0.3, 'F': 1.5, 'G': 1.3, 'H': 1.1, 'H2': 0.4}
order = list(dict.fromkeys(ln['scene'] for ln in L))
SS = {}
for k, sc in enumerate(order):
    first = by[sc][0]
    SS[sc] = 0.0 if k == 0 else max(ends[first - 1] + 0.1, starts[first] - LEAD.get(sc, 0.3))
board_late = [[0, B['late10'], '#ffffff']]
cancel_t = SS['F']
BOARD = [[SS['B'] + 0.5, B['late10'], '#ffffff'], [SS['D'] + 0.4, B['late40'], '#ffffff'], [cancel_t, B['cancel'], '#f4a261', True]]
g16 = by['G'][0]
COMMON = dict(board=BOARD, time=B['time'], train_no=B['train_no'], dest=B['dest'], tapefix=[SS['G'] + 0.6, B['fix']], board_fall=ends[g16] + 0.25,
              bus=[[0, 1.6], [starts[by['H'][1]] + 0.2, 1.6], [starts[by['H'][1]] + 2.4, 0.33]], bus_label=B['bus'])


def rel(x, s0): return round(x - s0, 3)
def BG(**kw): return {'type': 'bgart', 'kind': 'bahnhof', 'opts': {**COMMON, **kw}, 'at': 0, 'anim': 'none', 'sfx': False, 'float': False}
def PR(at, out, **kw): return {'type': 'bgart', 'kind': 'props', 'opts': kw, 'at': at, 'out': out, 'anim': 'none', 'sfx': False, 'float': False}
def P(who, x, y, h, **kw): return {'type': 'person', 'who': who, 'x': x, 'y': y, 'h': h, 'talk_sents': TALK.get(who, []), 'anim': 'none', 'sfx': False, 'float': False, **kw}
def E(e, x, y, s, at, **kw): return {'type': 'emoji', 'e': e, 'x': x, 'y': y, 's': s, 'at': at, 'anim': kw.pop('anim', 'pop'), 'sfx': kw.pop('sfx', False), 'float': False, 'sticker': False, **kw}
def SND(at, name): return {'type': 'burst', 'text': '', 'x': .5, 'y': .5, 's': .0001, 'at': at, 'sound': name, 'anim': 'none', 'sfx': False}
def TX(text, x, y, size, at, out=None, **kw):
    d = {'type': 'text', 'text': text, 'x': x, 'y': y, 'size': size, 'at': at, 'anim': kw.pop('anim', 'pop'), 'sfx': kw.pop('sfx', False), 'float': False, **kw}
    if out is not None: d['out'] = out
    return d


def subs(sc):
    s0 = SS[sc]
    return [TX(L[i][LANG], 0.5, 0.7, 0.054, rel(starts[i], s0), rel(ends[i] + 0.15, s0), color='#ffffff', outline='#111111', anim='fade', maxw=0.86) for i in by[sc]]


def kf(sc, pairs): return [[None if t_ is None else rel(t_, SS[sc]), v] for t_, v in pairs]


def fam(sc, jens_pose='stand', jens_expr='neutral', **over):
    s0 = SS[sc]
    talking = lambda w, base: [[None, base]] + sum([[[rel(starts[i], s0), 'talk'], [rel(ends[i], s0), base]] for i in by[sc] if L[i]['who'] == w], [])
    return [E('🧳', 0.13, 0.9, 0.11, 0, sfx=False, anim='none'), E('🎁', 0.43, 0.93, 0.08, 0, anim='none'), E('🎁', 0.66, 0.94, 0.07, 0, anim='none'),
            P('jens', 0.3, 0.97, 0.5, pose=over.get('jp', talking('jens', jens_pose)), expr=over.get('je', jens_expr), look=0.2),
            P('sabine', 0.56, 0.97, 0.46, pose=over.get('sp', talking('sabine', 'stand')), expr=over.get('se', 'neutral'), look=-0.3),
            P('lea', 0.8, 0.97, 0.42, pose=over.get('lp', 'phone'), expr=over.get('le', 'neutral'))]


def scene(sc, items, zoom=0.03): return {'at': SS[sc], 'transition': 'cut', 'bg': '#000000', 'pattern': 'none', 'sparkles': False, 'floor': False, 'zoom': zoom, 'items': items}


A, Bs, C, D, D2, Es, F, G, H, H2 = (by[k] for k in order)
scenes = [
    scene('A', [BG(), *fam('A', 'hold_up', 'proud', jp='hold_up'), PR(0, None, tape=[0.31, 0.6, 0.032]), *subs('A')]),
    scene('B', [BG(), *fam('B', je=kf('B', [(None, 'neutral'), (starts[Bs[1]], 'smug')])), SND(0.05, 'ding'), SND(0.45, 'ding'), *subs('B')]),
    scene('C', [BG(board_y=0.16), P('sabine', 0.5, 1.4, 0.98, pose='phone', expr=kf('C', [(None, 'neutral'), (starts[C[1]] - .2, 'deadpan')]), look=0.1),
                SND(0.05, 'phone_ring'), *subs('C')], zoom=0.05),
    scene('D', [BG(), *fam('D', je='deadpan', se='deadpan'), SND(0.05, 'ding'), SND(0.45, 'ding'),
                E('🐄', 0.14, 0.56, 0.15, rel(starts[D[0]] + .9, SS['D']), sfx=True), E('⏳', 0.2, 0.52, 0.05, rel(starts[D[1]] + .5, SS['D']), sfx=True), *subs('D')]),
    scene('D2', [BG(board_y=0.16), P('lea', 0.5, 1.42, 1.0, pose='phone', expr='deadpan', look=0.0), TX('● REC', 0.2, 0.36, 0.04, 0, color='#ff3b30', anim='none'), *subs('D2')], zoom=0.05),
    scene('E', [BG(board_y=0.16), P('sabine', 0.5, 1.4, 0.98, pose=kf('E', [(None, 'stand'), (starts[Es[0]] + .6, 'hold_up')]), expr='smug', look=0.0),
                TX('PLAN B', 0.5, 0.4, 0.075, rel(starts[Es[0]] + .6, SS['E']), color='#1b1712', box='#ffffff', sfx=True),
                *[TX(f'PLAN {c}', x, y, 0.06, rel(starts[Es[2]] + .25 + .18 * k, SS['E']), color='#1b1712', box='#ffffff', sfx=True)
                  for k, (c, x, y) in enumerate((('C', 0.25, 0.33), ('D', 0.76, 0.31), ('E', 0.22, 0.5), ('F', 0.8, 0.48), ('G', 0.5, 0.26), ('K', 0.62, 0.55)))], *subs('E')], zoom=0.05),
    scene('F', [BG(board_y=0.16), P('jens', 0.5, 1.42, 1.0, pose='stand', expr='deadpan', look=0.0),
                E('❄️', 0.52, 0.2, 0.05, 0.2, anim='none', ys=[[0.2, 0.0], [1.1, 0.3]]), SND(0.1, 'record_scratch'), *subs('F')], zoom=0.07),
    scene('G', [BG(), *fam('G', jp=kf('G', [(None, 'point'), (starts[G[0]], 'hero')]), je=kf('G', [(None, 'serious'), (starts[G[0]], 'proud'), (ends[G[0]] + .3, 'deadpan')]),
                    se='deadpan', le='deadpan'),
                SND(0.6, 'tap'), SND(rel(ends[G[0]] + .25, SS['G']), 'whoosh'), SND(rel(ends[G[0]] + .7, SS['G']), 'thud'), SND(rel(ends[G[0]] + .75, SS['G']), 'glass_tinkle'), *subs('G')]),
    scene('H', [BG(board_fall=-99), *fam('H', je='deadpan', sp=kf('H', [(None, 'phone'), (ends[H[0]] + .2, 'stand')]), se='deadpan', le='deadpan'),
                SND(0.05, 'phone_ring'), SND(rel(starts[H[1]] + .2, SS['H']), 'engine_pass'), *subs('H')]),
    scene('H2', [BG(board_fall=-99, board_y=0.16), P('lea', 0.5, 1.42, 1.0, pose='stand', expr='deadpan', look=0.0), TX('● REC', 0.2, 0.36, 0.04, 0, color='#ff3b30', anim='none'), *subs('H2'),
                 TX(B['end'], 0.5, 0.5, 0.07, rel(ends[H2[0]] + .4, SS['H2']), color='#ffffff', outline='#111111', anim='fade')], zoom=0.06),
]
S = {'format': 'short', 'captions': False, 'progress': False, 'music': False, 'sting': False, 'tail': 2.4, 'people': PEOPLE, 'scenes': scenes}
if FAKE: S.update(silent=False)
json.dump(S, open(os.path.join(OUT, 'scenes.json'), 'w'), ensure_ascii=False, indent=1)
open(os.path.join(OUT, 'title.txt'), 'w').write(ep['title'][LANG])
print('ok', OUT, f'{END:.1f}s', {k: round(v, 1) for k, v in SS.items()})
