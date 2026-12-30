"""Acted dialect voices: python3 schorsch/voice.py <lines.json> <outdir>. Gemini TTS with a stage direction per line. Finished clips are kept, only missing ones are asked for again
(free quota is small). Empty answers happen: try again with a shorter direction, at last the Chirp3-HD voice of the same name reads the dialect spelling."""
import base64, json, os, subprocess, sys, time, urllib.request
import numpy as np
os.environ['GEMINI_TTS_MODEL'] = 'gemini-2.5-flash-preview-tts'
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); rf = out + '/report.json'; _say = {l['id']: l['say'] for l in L['lines']}; rep = {(r['id'], r['voice']): r for r in (json.load(open(rf)) if os.path.exists(rf) else []) if _say.get(r['id'], r['say']) == r['say']}      # changed text = record again
from faster_whisper import WhisperModel
W = WhisperModel('small', compute_type='int8'); KEY = os.environ['GEMINI_API_KEY'].split()[0]
def post(url, body, hdr): return json.load(urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **hdr}), timeout=120))
MODELS = ['gemini-2.5-flash-preview-tts', 'gemini-3.1-flash-tts-preview', 'gemini-2.5-pro-preview-tts']      # each has its own free daily quota; one that says "used up" is not asked again
class Empty(Exception): pass
def acted(prompt, v, w, two=None):
    while MODELS:
        try: r = post(f'https://generativelanguage.googleapis.com/v1beta/models/{MODELS[0]}:generateContent', {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'multiSpeakerVoiceConfig': {'speakerVoiceConfigs': [{'speaker': a, 'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': b}}} for a, b in two]}} if two else {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': v}}}}}, {'x-goog-api-key': KEY})
        except urllib.error.HTTPError as e:
            b = e.read().decode(errors='ignore'); print(MODELS[0], 'HTTP', e.code, b[:0] if e.code != 404 else 'unknown', 'per day' if 'PerDay' in b else '', flush=True)
            if e.code in (400, 403, 404) or 'PerDay' in b or 'limit: 0' in b: MODELS.pop(0); continue
            if e.code == 429: time.sleep(40)
            raise
        pcm = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', '-', w], input=pcm, check=True); return
    raise Empty
def by_words(x, ls):      # no clean pauses: align the recognised words with the script and cut at the quietest point between two lines
    import difflib, re
    nz = lambda q: re.sub(r'[^a-zäöüß]', '', q.lower()); a = np.interp(np.arange(0, len(x), 1.5), np.arange(len(x)), x).astype(np.float32); W_ = [y for q in W.transcribe(a, language='de', word_timestamps=True)[0] for y in q.words]; sc = [(nz(q), i) for i, l in enumerate(ls) for q in l['say'].split() if nz(q)]; h = [nz(y.word) for y in W_]; line = [None] * len(h)
    for b in difflib.SequenceMatcher(None, [q for q, _ in sc], h, autojunk=False).get_matching_blocks():
        for k in range(b.size): line[b.b + k] = sc[b.a + k][1]
    if set(q for q in line if q is not None) != set(range(len(ls))): return None
    lo = [min(k for k, q in enumerate(line) if q == i) for i in range(len(ls))]; hi = [max(k for k, q in enumerate(line) if q == i) for i in range(len(ls))]; cut = [0]
    for i in range(len(ls) - 1):
        A, B = int(W_[hi[i]].end * 50) - 4, int(W_[lo[i + 1]].start * 50) + 4; e = np.array([np.sqrt(np.mean(x[k * 480:(k + 3) * 480] ** 2)) for k in range(A, max(A + 1, B))]); cut.append(A + int(np.argmin(e)) + 1)
    cut.append(len(x) // 480); return [[a, b] for a, b in zip(cut, cut[1:])]
def chirp(text, v, w): r = post('https://texttospeech.googleapis.com/v1/text:synthesize?key=' + os.environ['GOOGLE_TTS_KEY'].strip(), {'input': {'text': text}, 'voice': {'languageCode': 'de-DE', 'name': 'de-DE-Chirp3-HD-' + v}, 'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 48000, 'speakingRate': .95}}, {}); open(w, 'wb').write(base64.b64decode(r['audioContent']))
def block(who, v, ls=None):      # one request for all lines of a figure (saves the small quota), cut apart at the long pauses
    if ls is None:
        ls = [l for l in L['lines'] if l['who'] == who and (l['id'], v) not in rep]; k = -(-len(ls) // 12)
        if k > 1: n = -(-len(ls) // k); [block(who, v, ls[i:i + n]) for i in range(0, len(ls), n)]; return
    if len(ls) < 2: return
    p = L['style'][who] + '. Lies die folgenden einzelnen Sätze aus einem Sketch vor. Mach nach jedem nummerierten Satz drei Sekunden vollkommene Stille. Lies weder Nummern noch Regieanweisungen in Klammern vor.\n' + '\n'.join(f"{i + 1}. ({l['how']}) {l['say']}" for i, l in enumerate(ls)); w = f'/tmp/block_{who}.wav'
    for k in range(3):
        try: acted(p, v, w)
        except Empty: return
        except Exception as e: print('block', who, type(e).__name__, flush=True); time.sleep(4); continue
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', w, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 480; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); on = e > max(.004, np.percentile(e, 95) * .05)
        for gap in (100, 80, 65, 50, 40, 33):        # frames of 20 ms
            seg = []; last = -999
            for i, o in enumerate(on):
                if not o: continue
                if i - last > gap: seg.append([i, i])
                seg[-1][1] = last = i
            seg = [q for q in seg if q[1] - q[0] > 6]
            if len(seg) == len(ls): break
        print('block', who, 'pieces', len(seg), 'of', len(ls), 'gap', gap, flush=True)
        if len(seg) != len(ls): seg = by_words(x, ls); print('   by words:', bool(seg), flush=True)
        if not seg: continue
        for l, (a, b) in zip(ls, seg): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '24000', '-ac', '1', '-i', '-', f"/tmp/{l['id']}_{v}.wav"], input=x[max(0, a - 4) * n:(b + 6) * n].tobytes(), check=True); ready.add((l['id'], v))
        return
ready = set()
def dialog(sc):      # two people really talk to each other in one take; cut apart afterwards
    ls = [next(l for l in L['lines'] if l['id'] == i) for i in sc['lines']]; vo = {k: v[0] for k, v in L['voices'].items()}
    if all((l['id'], vo[l['who']]) in rep for l in ls): return
    ws = list(dict.fromkeys(l['who'] for l in ls)); p = f"Spiele diese Szene aus einer trockenen deutschen Comedy-Serie. Kein Vorlesen: zwei echte Menschen reden spontan miteinander, normales umgangssprachliches Hochdeutsch ohne Dialekt, mit Atmern und echtem Tempo. Zwischen den Sätzen immer eine kurze Pause, niemand fällt dem anderen ins Wort.\nSituation: {sc['setting']}\n" + '\n'.join(L['style'][w] + '.' for w in ws) + '\n\n' + '\n'.join(f"{L['names'][l['who']]}: {l['say']}" for l in ls)
    for k in range(4):
        w = f"/tmp/d_{sc['id']}.wav"
        try: acted(p, None, w, [(L['names'][q], vo[q]) for q in ws])
        except Empty: return
        except Exception as e: print('dialog', sc['id'], type(e).__name__, flush=True); time.sleep(8); continue
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', w, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-b:a', '128k', f"{out}/szene_{sc['id']}.mp3"], check=True); e = np.array([np.sqrt(np.mean(x[i:i + 480] ** 2)) for i in range(0, len(x), 480)]); on = e > max(.003, np.percentile(e, 95) * .04); seg = by_words(x, ls)
        if not seg:
            for gap in range(40, 7, -1):
                sg = []; last = -999
                for i, o in enumerate(on):
                    if o:
                        if i - last > gap: sg.append([i, i])
                        sg[-1][1] = last = i
                sg = [q for q in sg if q[1] - q[0] > 6]
                if len(sg) == len(ls): seg = sg; break
        print('dialog', sc['id'], round(len(x) / 24000, 1), 's', 'cut:', bool(seg), flush=True)
        if not seg:
            if L.get('keep'): return      # the whole take is saved, it is cut by hand (saves the quota)
            continue
        for l, (a, b) in zip(ls, seg): v = vo[l['who']]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '24000', '-ac', '1', '-i', '-', f"/tmp/{l['id']}_{v}.wav"], input=x[a * 480:b * 480].tobytes(), check=True); ready.add((l['id'], v))
        return
for sc in L.get('scenes', []): dialog(sc)
if L.get('block'): [block(w_, v) for w_, vs in L['voices'].items() for v in vs]
for l in L['lines']:
    for v in L['voices'][l['who']]:
        if (l['id'], v) in rep: continue
        w = f"/tmp/{l['id']}_{v}.wav"; m = f"{out}/{l['id']}_{v}.mp3"; st = L['style'][l['who']]; route = None
        if (l['id'], v) in ready: route = 'gemini block'
        for k, p in enumerate(() if L.get('dialog') or (l.get('chirp') and not L.get('block')) or route or not MODELS else (f"{st}. Sprich diesen Satz {l['how']}: {l['say']}", f"Sag {l['how']}: {l['say']}")):
            try: acted(p, v, w); route = f'gemini {k}'; break
            except Empty: break
            except Exception as e: print(l['id'], v, 'empty answer', type(e).__name__, flush=True); time.sleep(4)
        if not route and L.get('acted'): print(l['id'], v, 'left open: only the acted voice counts', flush=True); continue
        if not route:
            try: chirp(l.get('chirp', l['say']), v, w); route = 'chirp'
            except Exception as e: print(l['id'], v, 'no voice:', type(e).__name__, getattr(e, 'code', '')); continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-2', '-ar', '48000', '-b:a', '160k', m], check=True)
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', m, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32); s, _ = W.transcribe(a, language='de', word_timestamps=True); s = list(s)
        rep[(l['id'], v)] = dict(id=l['id'], voice=v, say=l['say'], heard=' '.join(x.text.strip() for x in s), dur=round(len(a) / 16000, 2), route=route, words=[[round(y.start, 2), round(y.end, 2), y.word.strip()] for x in s for y in x.words]); print(rep[(l['id'], v)], flush=True); json.dump(list(rep.values()), open(rf, 'w'), ensure_ascii=False, indent=1)

if L.get('judge'):      # a second pair of ears: a listening model describes every voice (nobody here can hear)
    P = 'Du hörst einzelne kurze Sätze einer Figur aus einem deutschen Comedy-Clip. Urteile streng und ehrlich, wie ein Sachse, der den Dialekt spricht. Antworte nur als JSON: {"dialekt": "welcher Dialekt wirklich zu hören ist", "saechsisch_0_10": n, "phlegmatisch_0_10": n, "natuerlich_0_10": n, "klingt_vorgelesen": true/false, "alter_geschaetzt": n, "fehler": "was stört", "schwache_saetze": ["..."]}'
    J = {}
    for who, vs in L['voices'].items():
        for v in vs:
            fs = [f"{out}/{l['id']}_{v}.mp3" for l in L['lines'] if l['who'] == who and os.path.exists(f"{out}/{l['id']}_{v}.mp3")]
            if not fs: continue
            a = f'/tmp/j_{who}_{v}.mp3'; q = []; [q.extend(['-i', f]) for f in fs]; subprocess.run(['ffmpeg', '-v', 'error', '-y', *q, '-filter_complex', ''.join(f'[{i}]apad=pad_dur=0.7[a{i}];' for i in range(len(fs))) + ''.join(f'[a{i}]' for i in range(len(fs))) + f'concat=n={len(fs)}:v=0:a=1', a], check=True)
            for m in ('gemini-flash-latest', 'gemini-3-flash-preview', 'gemini-2.5-flash-lite'):
                try: r = post(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', {'contents': [{'parts': [{'inlineData': {'mimeType': 'audio/mp3', 'data': base64.b64encode(open(a, 'rb').read()).decode()}}, {'text': P + ' Die Sätze: ' + ' | '.join(l['say'] for l in L['lines'] if l['who'] == who)}]}], 'generationConfig': {'responseMimeType': 'application/json'}}, {'x-goog-api-key': KEY}); J[f'{who} {v}'] = dict(model=m, urteil=r['candidates'][0]['content']['parts'][0]['text']); print(who, v, J[f'{who} {v}'], flush=True); break
                except Exception as e: print('judge', who, v, m, type(e).__name__, getattr(e, 'code', ''), flush=True); time.sleep(5)
    json.dump(J, open(out + '/urteil.json', 'w'), ensure_ascii=False, indent=1)
