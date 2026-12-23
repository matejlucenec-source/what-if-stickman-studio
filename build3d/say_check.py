#!/usr/bin/env python3
"""Listen to the Slovak voice clips before any frame is rendered (owner, 2026-12-23: "chyby vo výslovnosti... rozlišuj D a Ď").
    python3 build3d/say_check.py <voicefirst outdir> [--lang sk] [--batch 12]
Gemini (GEMINI_API_KEY, audio understanding) hears every clip next to its text and lists the words it hears pronounced wrongly:
hard/soft d-ď t-ť n-ň l-ľ, wrong stress, misread numbers, units or abbreviations, swallowed endings. Writes <outdir>/say_check_<lang>.json
and prints one line per problem. It never fails the build by itself (a listening model can be wrong): read the report, fix the
'say' spelling of the beat (episode md/json) and voice again."""
import argparse, base64, glob, json, os, re, subprocess, sys, time, urllib.request
import numpy as np

SR = 48000      # nowmation/music.py SR (the voice clips are at it)
PROMPT = {'sk': """You are a strict native Slovak speech editor. Below are numbered Slovak sentences; the audio contains the SAME sentences in the same
order, read by a text-to-speech voice, separated by short beeps. Listen carefully and list EVERY word that a native Slovak listener would
hear as pronounced wrongly. Check especially:
- hard vs soft consonants (d/ď, t/ť, n/ň, l/ľ): write in "heard" exactly what you hear. Do not assume an error because a word is a loan
  word: report it only if you clearly hear the wrong sound;
- stress not on the first syllable, wrong vowel length, a swallowed or wrong ending, a wrong case ending;
- numbers, years, units (m², m³, cm, mm, °C), abbreviations (XPS, EPS) read wrongly or in English;
- any word that sounds English, Czech or garbled.
Answer ONLY with JSON: {"problems": [{"n": <sentence number>, "word": "<word as written>", "heard": "<what you heard, in Slovak spelling>",
"should": "<how it must sound, in Slovak spelling with ď ť ň ľ / hard d t n l marked as 'tvrdé d' etc.>", "sure": <0-100>}]}.
Report only real errors you can hear; an empty list is fine.""",
          'en': """You are a strict English speech editor. Numbered sentences below; the audio has the same sentences in order, separated by
beeps. List every word pronounced wrongly (wrong stress, misread numbers/units/abbreviations, garbled words). Answer ONLY with JSON:
{"problems": [{"n": <number>, "word": "...", "heard": "...", "should": "...", "sure": <0-100>}]}."""}


def beep():
    x = np.arange(int(.18 * SR)) / SR; return (np.sin(2 * np.pi * 880 * x) * .15 * np.hanning(len(x))).astype(np.float32)


MODELS = []


def models(key):
    """text+audio models this key can use right now, newest flash first (fixed names went 404 when Google retired them)"""
    try:
        req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200', headers={'x-goog-api-key': key})
        ms = [m['name'].split('/')[-1] for m in json.load(urllib.request.urlopen(req, timeout=60)).get('models', [])
              if 'generateContent' in m.get('supportedGenerationMethods', [])]
        ms = [m for m in ms if m.startswith('gemini') and not re.search(r'tts|image|embed|live|audio|thinking-exp|robotics|computer', m)]
        def rank(m):
            v = re.findall(r'gemini-(\d+(?:\.\d+)?)', m); return (-(float(v[0]) if v else 0), 'flash' not in m, 'lite' in m, 'preview' in m or 'exp' in m, m)
        ms = sorted(ms, key=rank); print('say_check models:', ', '.join(ms[:5]), flush=True)
        return ms[:4] or ['gemini-2.5-flash']
    except Exception as e:
        print('say_check: model list failed', type(e).__name__, getattr(e, 'code', ''), flush=True); return ['gemini-2.5-flash', 'gemini-flash-latest']


def ask(key, audio_mp3, text):
    body = {'contents': [{'parts': [{'text': text}, {'inline_data': {'mime_type': 'audio/mp3', 'data': base64.b64encode(audio_mp3).decode()}}]}],
            'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    global MODELS
    MODELS = MODELS or models(key)
    for model in list(MODELS):
        for attempt in range(3):
            try:
                req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', json.dumps(body).encode(),
                                             {'Content-Type': 'application/json', 'x-goog-api-key': key})
                r = json.load(urllib.request.urlopen(req, timeout=180)); t = r['candidates'][0]['content']['parts'][0]['text']
                MODELS.remove(model); MODELS.insert(0, model)       # remember the one that works
                return json.loads(re.sub(r'^```(json)?|```$', '', t.strip())).get('problems', []), model
            except Exception as e:
                code = getattr(e, 'code', ''); print('gemini', model, type(e).__name__, code, flush=True)
                if code in (400, 404, 429): break          # 429 = this model's quota: try the next one at once
                time.sleep(5 * (attempt + 1))
    return None, None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--lang', default='sk'); ap.add_argument('--batch', type=int, default=12)
    a = ap.parse_args(); key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not key: print('say_check: no GEMINI_API_KEY, skipped'); return
    vd = os.path.join(a.out, 'voice', a.lang); n = len(glob.glob(os.path.join(vd, 'v*.npy'))); report = []
    for b0 in range(0, n, a.batch):
        idx = list(range(b0, min(n, b0 + a.batch))); parts = []; lines = []
        for i in idx:
            meta = json.load(open(os.path.join(vd, f'v{i}.json'), encoding='utf-8'))
            parts += [beep(), np.zeros(int(.25 * SR), np.float32), np.load(os.path.join(vd, f'v{i}.npy')), np.zeros(int(.5 * SR), np.float32)]
            lines.append(f'{i}. {meta["text"]}')
        pcm = np.concatenate(parts); raw = os.path.join(a.out, f'chk_{a.lang}.f32'); mp3 = raw[:-4] + '.mp3'; pcm.astype(np.float32).tofile(raw)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', raw, '-b:a', '96k', mp3], check=True)
        probs, model = ask(key, open(mp3, 'rb').read(), PROMPT[a.lang] + '\n\n' + '\n'.join(lines))
        if probs is None: print(f'say_check: beats {idx[0]}-{idx[-1]} not checked (Gemini unavailable)', flush=True); continue
        for p in probs:
            report.append(p); print(f'SAY {a.lang} beat {p.get("n")}: "{p.get("word")}" heard "{p.get("heard")}" -> "{p.get("should")}" ({p.get("sure")} %)', flush=True)
        print(f'say_check: beats {idx[0]}-{idx[-1]} checked by {model}, {len(probs)} problems', flush=True)
    json.dump(report, open(os.path.join(a.out, f'say_check_{a.lang}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'say_check {a.lang}: {len(report)} problems in {n} clips', flush=True)


if __name__ == '__main__':
    main()
