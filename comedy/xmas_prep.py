"""Prep for xmas.py: Poly Haven textures/models + the voice lines (Gemini TTS, deadpan; edge-tts fallback)."""
import json, os, sys, urllib.request, base64, subprocess, time, asyncio
OUT = sys.argv[1]; os.makedirs(OUT + '/ph', exist_ok=True)
if '--squeeze' in sys.argv:  # reuse earlier voice lines: only shorten long pauses inside them
    L = json.load(open(OUT + '/lines.json'))
    for l in L:
        w = OUT + '/' + l['file']
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', 'silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-42dB', w + '.s.wav'])
        os.replace(w + '.s.wav', w)
        l['dur'] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', w]))
        print('LINE', l['who'], round(l['dur'], 2), l['text'])
    json.dump(L, open(OUT + '/lines.json', 'w'), ensure_ascii=False, indent=1)
    sys.exit(0)
H = {'User-Agent': 'nowmation'}
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60))
dl = lambda u, p: urllib.request.urlretrieve(u, p)

tex = sorted(get('https://api.polyhaven.com/assets?t=textures'))
models = sorted(get('https://api.polyhaven.com/assets?t=models'))


def first(names, *rules):
    for r in rules:
        c = [n for n in names if all(w in n.lower() for w in r.split('+'))]
        if c:
            return c[0]


for key, rules in (('floor', ('wood_floor', 'laminate', 'floor+wood', 'parquet')), ('wall', ('painted_plaster', 'plaster', 'beige_wall', 'wall'))):
    n = first(tex, *rules); print('TEX', key, n)
    if n:
        f = get('https://api.polyhaven.com/files/' + n)
        dl(f['Diffuse']['1k']['jpg']['url'], f'{OUT}/{key}_diff.jpg')
        if 'Rough' in f:
            dl(f['Rough']['1k']['jpg']['url'], f'{OUT}/{key}_rough.jpg')
for role, rules in (('sofa', ('sofa',)), ('armchair', ('armchair', 'arm_chair')), ('shelf', ('bookshelf', 'shelf', 'cabinet')),
                    ('plant', ('potted_plant', 'plant')), ('table', ('wooden_table', 'dining_table', 'table'))):
    n = first(models, *rules); print('MODEL', role, n)
    if not n:
        continue
    try:
        g = get('https://api.polyhaven.com/files/' + n)['gltf']['1k']['gltf']
        d = f'{OUT}/ph/{role}'; os.makedirs(d, exist_ok=True)
        dl(g['url'], f'{d}/{role}.gltf')
        for rel, x in g.get('include', {}).items():
            os.makedirs(os.path.join(d, os.path.dirname(rel)), exist_ok=True); dl(x['url'], os.path.join(d, rel))
    except Exception as e:
        print('MODEL FAIL', role, e)

LINES = [('k', 'Hömma… dat hält.', 7.9), ('p', 'Klaus. Die Gans is auseinandergefallen.', 12.0),
         ('k', 'Jetzt is se knusprig.', 16.2), ('k', 'Hömma… dat hält.', 24.2),
         ('k', 'Petra… dat is Fremdgehen.', 29.6), ('k', 'Frohe Weihnachten.', 38.4), ('k', 'Hömma… dat hält.', 40.4)]
STYLE = {'k': ('Charon', 'Read this German line exactly as written, nothing else. You are Klaus, a 55-year-old working-class man from the Ruhr area '
                         'with a light Ruhrpott accent. Speak extremely calm, bored, phlegmatic and deadpan, low energy, slowly, as if nothing in the '
                         'world could ever surprise you. Pause briefly at "…".'),
         'p': ('Kore', 'Read this German line exactly as written, nothing else. You are Petra, a tired, dry and annoyed German wife in her fifties. '
                       'Speak flatly with suppressed irritation.')}
key = os.environ.get('GEMINI_API_KEY', '').strip()


def gemini(text, who):
    voice, style = STYLE[who]
    body = {'contents': [{'parts': [{'text': style + '\n\n' + text}]}], 'generationConfig': {'responseModalities': ['AUDIO'],
            'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    for model in ('gemini-2.5-flash-preview-tts', 'gemini-2.5-pro-preview-tts'):
        for k in range(5):
            try:
                req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                             json.dumps(body).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': key})
                r = json.load(urllib.request.urlopen(req, timeout=200))
                return base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf8', 'ignore')
                print('gemini', model, e.code, msg[:160].replace('\n', ' '))
                if 'PerDay' in msg or 'per day' in msg.lower():
                    break
                time.sleep(65 if e.code in (429, 503) else 3)
                if e.code == 404:
                    break
            except Exception as e:
                print('gemini', str(e)[:80]); time.sleep(3)
    return None


out = []
for i, (who, text, t) in enumerate(LINES):
    if i:
        time.sleep(22)  # free tier: a few requests per minute
    w = f'{OUT}/line{i}.wav'
    pcm = gemini(text, who) if key else None
    if pcm:
        open(w + '.raw', 'wb').write(pcm)
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', w + '.raw',
                               '-af', 'silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.45:stop_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ar', '44100', w])
        src = 'gemini'
    else:
        import edge_tts
        v = 'de-DE-KillianNeural' if who == 'k' else 'de-DE-KatjaNeural'
        asyncio.run(edge_tts.Communicate(text, v, rate='-18%' if who == 'k' else '-5%', pitch='-6Hz' if who == 'k' else '+0Hz').save(w + '.mp3'))
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', w + '.mp3', '-ar', '44100', '-ac', '1', w]); src = 'edge'
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', w]))
    print('LINE', i, who, src, round(d, 2), text)
    out.append({'who': who, 'text': text, 't': t, 'dur': d, 'file': f'line{i}.wav'})
json.dump(out, open(OUT + '/lines.json', 'w'), ensure_ascii=False, indent=1)
