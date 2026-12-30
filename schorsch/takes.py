"""Casting with whole takes: the same scene played by several pairs of voices. python3 schorsch/takes.py <lines.json> <outdir>
json: prompt (scene and direction), script [[name, text]...], who [S, K], casts [[voice S, voice K]...], models [...]. Finished takes stay. Afterwards words with times, and a listening model ranks the takes."""
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); KEYS = os.environ['GEMINI_API_KEY'].replace(',', ' ').split(); KEY = KEYS[0]; dead = set(); print('keys:', len(KEYS), flush=True)
def post(m, body): return json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY}), timeout=180))
P = L['prompt'] + '\n\n' + '\n'.join(f'{a}: {b}' for a, b in L['script'])
for c in L['casts']:
    f = f"{out}/{'_'.join(c[:2])}{c[2] if len(c) > 2 else ''}.mp3"
    if os.path.exists(f): continue
    for m in L['models']:
        if m in dead: continue
        ok = False
        for k in range(3):
            try:
                r = post(m, {'contents': [{'role': 'user', 'parts': [{'text': P}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'multiSpeakerVoiceConfig': {'speakerVoiceConfigs': [{'speaker': a, 'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': b}}} for a, b in zip(L['who'], c)]}}}})
                pcm = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', '-', '-b:a', '160k', f], input=pcm, check=True); print(f, m, round(len(pcm) / 48000, 1), 's', flush=True); ok = True; break
            except urllib.error.HTTPError as e:
                b = e.read().decode(errors='ignore'); print(m, c, e.code, 'per day' if 'PerDay' in b else '', b[:700].replace(KEY, '***').replace('\n', ' '), flush=True)
                if e.code in (400, 403, 404) or 'PerDay' in b or 'limit: 0' in b: dead.add(m); break
                time.sleep(35 if e.code == 429 else 8)
            except Exception as e: print(m, c, type(e).__name__, flush=True); time.sleep(5)
        if ok: break
from faster_whisper import WhisperModel
import numpy as np
pcm16 = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32)
W = WhisperModel('small', compute_type='int8'); fs = sorted(f for f in os.listdir(out) if f.endswith('.mp3')); wp = out + '/words.json'; J = json.load(open(wp)) if os.path.exists(wp) else {}
for f in fs:
    if f not in J: J[f] = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for q in W.transcribe(pcm16(f'{out}/{f}'), language='de', word_timestamps=True)[0] for w in q.words]
json.dump(J, open(wp, 'w'), ensure_ascii=False, indent=0)
if L.get('ask') and fs:
    parts = []
    for i, f in enumerate(fs): parts += [{'text': f'Aufnahme {i + 1}:'}, {'inlineData': {'mimeType': 'audio/mp3', 'data': base64.b64encode(open(f'{out}/{f}', 'rb').read()).decode()}}]
    for m in ('gemini-flash-latest', 'gemini-3-flash-preview', 'gemini-2.5-flash'):
        try: r = post(m, {'contents': [{'parts': parts + [{'text': L['ask']}]}]}); t = r['candidates'][0]['content']['parts'][0]['text']; open(out + '/urteil.txt', 'w').write(m + '\n' + '\n'.join(f'{i + 1} = {f}' for i, f in enumerate(fs)) + '\n\n' + t); print(t); break
        except Exception as e: print('ask', m, type(e).__name__, getattr(e, 'code', ''), flush=True); time.sleep(5)
