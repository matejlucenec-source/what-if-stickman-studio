"""Own voices, designed from a description (Gemini Voice design), each plays all its lines in one request, with a direction per line.
python3 schorsch/design.py <lines.json> <outdir>   json: {"design": {name: {gender, input}}, "lines": [{id, who, say, style}], "play": {who: [names]}, "models": [...], "ask": "..."}. Voice ids stay in schorsch/voices.json (they live a year)."""
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); K = os.environ['GEMINI_API_KEY'].replace(',', ' ').split()[0]; B = 'https://generativelanguage.googleapis.com/v1beta/'; vf = os.path.dirname(os.path.abspath(__file__)) + '/voices.json'; V = json.load(open(vf)) if os.path.exists(vf) else {}
def post(p, body):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(B + p, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': K}), timeout=200))
        except urllib.error.HTTPError as e:
            b = e.read().decode(errors='ignore').replace(K, '***'); print(p, e.code, b[:600].replace('\n', ' '), flush=True)
            if e.code == 429 and 'PerDay' not in b: time.sleep(40); continue
            if e.code >= 500: time.sleep(10); continue
            return None
        except Exception as e: print(p, type(e).__name__, flush=True); time.sleep(6)
def save(d64, f): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '-', '-b:a', '192k', f], input=(lambda d: d if d[:4] == b'RIFF' else __import__('struct').pack('<4sI4s4sIHHIIHH4sI', b'RIFF', 36 + len(d), b'WAVE', b'fmt ', 16, 1, 1, 24000, 48000, 2, 16, b'data', len(d)) + d)(base64.b64decode(d64)), check=True)
for n, d in L['design'].items():
    if n in V and V[n]['input'] == d['input']: continue
    r = post('voices', {'store': True, 'voice': {'model': 'gemini-3.8-flash-tts', 'type': 'prompted', 'display_name': n, 'gender': d['gender'], 'language_code': 'de-DE', 'prompted': {'input': d['input']}}})
    if not r: continue
    v = r.get('voice', r); V[n] = dict(id=v['id'], input=d['input']); json.dump(V, open(vf, 'w'), indent=1, ensure_ascii=False); print('designed', n, flush=True)
    if v.get('sample_audio', {}).get('data'): save(v['sample_audio']['data'], f'{out}/probe_{n}.mp3')
for w, pt, ns in [(w, p, ns) for w, ns in L['play'].items() for p in sorted({l.get('part', '') for l in L['lines'] if l['who'] == w})]:
    ls = [l for l in L['lines'] if l['who'] == w and l.get('part', '') == pt]
    for n in ns:
        for t in range(L.get('takes', 1)):
            f = f'{out}/{w}_{n}_{pt}{t + 1}.mp3'
            if os.path.exists(f) or n not in V: continue
            for m in L['models']:
                r = post(f'models/{m}:generateContent', {'contents': [{'role': 'user', 'parts': [{'text': l['say'] + (' <long pause>' if l is not ls[-1] else ''), 'speech_metadata': {'style': l['style']}} for l in ls]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'voice': V[n]['id']}}}})
                if r:
                    try: save(r['candidates'][0]['content']['parts'][0]['inlineData']['data'], f); print(f, m, flush=True); break
                    except Exception as e: print('no audio', m, str(r)[:300], flush=True)
from faster_whisper import WhisperModel
import numpy as np
pcm16 = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32)
W = WhisperModel('small', compute_type='int8'); fs = sorted(f for f in os.listdir(out) if f[1] == '_' and f.endswith('.mp3')); wp = out + '/words.json'; J = json.load(open(wp)) if os.path.exists(wp) else {}
for f in fs:
    if f not in J: J[f] = [[round(q.start, 2), round(q.end, 2), q.word.strip()] for s in W.transcribe(pcm16(f'{out}/{f}'), language='de', word_timestamps=True)[0] for q in s.words]
json.dump(J, open(wp, 'w'), ensure_ascii=False, indent=0)
if L.get('ask') and fs:
    ps = []
    for i, f in enumerate(fs): ps += [{'text': f'Aufnahme {i + 1} ({"Schorsch" if f[0] == "S" else "Frau Krause"}):'}, {'inlineData': {'mimeType': 'audio/mp3', 'data': base64.b64encode(open(f'{out}/{f}', 'rb').read()).decode()}}]
    for m in ('gemini-flash-latest', 'gemini-3-flash-preview', 'gemini-2.5-flash'):
        r = post(f'models/{m}:generateContent', {'contents': [{'parts': ps + [{'text': L['ask']}]}]})
        if r: t = ''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts']); open(out + '/urteil.txt', 'w').write(m + '\n' + '\n'.join(f'{i + 1} = {f}' for i, f in enumerate(fs)) + '\n\n' + t); break
