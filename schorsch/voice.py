"""Acted dialect voices: python3 schorsch/voice.py <lines.json> <outdir>. Gemini TTS with a stage direction per line. Finished clips are kept, only missing ones are asked for again
(free quota is small). Empty answers happen: try again with a shorter direction, at last the Chirp3-HD voice of the same name reads the dialect spelling."""
import base64, json, os, subprocess, sys, time, urllib.request
import numpy as np
os.environ['GEMINI_TTS_MODEL'] = 'gemini-2.5-flash-preview-tts'
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); rf = out + '/report.json'; rep = {(r['id'], r['voice']): r for r in (json.load(open(rf)) if os.path.exists(rf) else [])}
from faster_whisper import WhisperModel
W = WhisperModel('small', compute_type='int8'); KEY = os.environ['GEMINI_API_KEY'].split()[0]
def post(url, body, hdr): return json.load(urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **hdr}), timeout=120))
def acted(prompt, v, w):
    r = post('https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent', {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': v}}}}}, {'x-goog-api-key': KEY})
    pcm = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', '-', w], input=pcm, check=True)
def chirp(text, v, w): r = post('https://texttospeech.googleapis.com/v1/text:synthesize?key=' + os.environ['GOOGLE_TTS_KEY'].strip(), {'input': {'text': text}, 'voice': {'languageCode': 'de-DE', 'name': 'de-DE-Chirp3-HD-' + v}, 'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 48000, 'speakingRate': .95}}, {}); open(w, 'wb').write(base64.b64decode(r['audioContent']))
def block(who, v):      # one request for all lines of a figure (saves the small quota), cut apart at the long pauses
    ls = [l for l in L['lines'] if l['who'] == who and (l['id'], v) not in rep]
    if len(ls) < 2: return
    p = L['style'][who] + '. Lies die folgenden einzelnen Sätze aus einem Sketch vor. Mach nach jedem nummerierten Satz drei Sekunden vollkommene Stille. Lies weder Nummern noch Regieanweisungen in Klammern vor.\n' + '\n'.join(f"{i + 1}. ({l['how']}) {l['say']}" for i, l in enumerate(ls)); w = f'/tmp/block_{who}.wav'
    for k in range(3):
        try: acted(p, v, w)
        except urllib.error.HTTPError as e: print('block', who, 'HTTP', e.code, flush=True); time.sleep(30); continue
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
        if len(seg) != len(ls): continue
        for l, (a, b) in zip(ls, seg): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '24000', '-ac', '1', '-i', '-', f"/tmp/{l['id']}_{v}.wav"], input=x[max(0, a - 4) * n:(b + 6) * n].tobytes(), check=True); ready.add((l['id'], v))
        return
ready = set()
if L.get('block'): [block(w_, v) for w_, vs in L['voices'].items() for v in vs]
for l in L['lines']:
    for v in L['voices'][l['who']]:
        if (l['id'], v) in rep: continue
        w = f"/tmp/{l['id']}_{v}.wav"; m = f"{out}/{l['id']}_{v}.mp3"; st = L['style'][l['who']]; route = None
        if (l['id'], v) in ready: route = 'gemini block'
        for k, p in enumerate(() if l.get('chirp') or route else (f"{st}. Sprich diesen Satz {l['how']}: {l['say']}", f"Sag {l['how']}: {l['say']}")):
            try: acted(p, v, w); route = f'gemini {k}'; break
            except urllib.error.HTTPError as e: print(l['id'], v, 'HTTP', e.code, flush=True); time.sleep(35 if e.code == 429 else 3)
            except Exception as e: print(l['id'], v, 'empty answer', type(e).__name__, flush=True); time.sleep(4)
        if not route:
            try: chirp(l.get('chirp', l['say']), v, w); route = 'chirp'
            except Exception as e: print(l['id'], v, 'no voice:', type(e).__name__, getattr(e, 'code', '')); continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-2', '-ar', '48000', '-b:a', '160k', m], check=True)
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', m, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32); s, _ = W.transcribe(a, language='de', word_timestamps=True); s = list(s)
        rep[(l['id'], v)] = dict(id=l['id'], voice=v, say=l['say'], heard=' '.join(x.text.strip() for x in s), dur=round(len(a) / 16000, 2), route=route, words=[[round(y.start, 2), round(y.end, 2), y.word.strip()] for x in s for y in x.words]); print(rep[(l['id'], v)], flush=True); json.dump(list(rep.values()), open(rf, 'w'), ensure_ascii=False, indent=1)
