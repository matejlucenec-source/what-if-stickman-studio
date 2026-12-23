#!/usr/bin/env python3
"""Voiceover + word timings for a cartoon project.

    python3 voice.py <project> [--lang en|sk] [--voice NAME] [--speed 0.85] [--kspeed 1.08] [--align whisper|fast] [--no-studio] [--dry off|medium|strong]

Voices: Google Chirp 3 HD for Slovak (sk-SK-Chirp3-HD-<Name>, key in ~/.config/kreslene/google_tts_key; --grate speaking rate),
Kokoro for English (am_michael, af_heart, ...), Piper as an offline fallback (sk_SK-lili-medium).

Reads <project>/script.json (a list of sentences; a sentence may be {"text": "...", "voice": "name", "pause": 3.5}).
Writes <project>/audio/vo.wav, <project>/audio/vo.words.json ([{w, s, e, sent}]) and prints the pace.
Each sentence is spoken with Piper (voices in ~/piper-voices), then Whisper times its words.
"""
import json, os, re, subprocess, sys, difflib, wave
import numpy as np

VOICES = os.path.expanduser('~/piper-voices')
DEFAULT = {'en': 'en-US-Chirp3-HD-Puck', 'sk': 'sk-SK-Chirp3-HD-Puck'}   # owner 2026-12-23: Nori = Puck in both languages (Charon is the story narrator)
GKEY = os.path.expanduser('~/.config/kreslene/google_tts_key')
KOKORO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
# studio chain: clean lows, cut the boxy 250-300 Hz, add presence and air, de-ess, gentle compression
STUDIO = 'highpass=f=75,afftdn=nf=-30,equalizer=f=280:t=q:w=1.2:g=-4,equalizer=f=3500:t=q:w=1.5:g=3,highshelf=f=9000:g=4,deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=4'
GAP = 0.18   # seconds of silence between sentences
RATE = 24000


def gemini_tts(text, voice, out, style=''):
    """Gemini TTS (owner 2026-12-12: natural voice with emotion). Key: env GEMINI_API_KEY or ~/.config/kreslene/gemini_api_key.
    Tries the AI Studio endpoint and the Vertex AI endpoint (keys bound to a service account, "AQ." keys) with several model names.
    Writes 24 kHz mono 16-bit wav; returns 'endpoint model' that worked."""
    import urllib.request, base64, wave, time
    key = os.environ.get('GEMINI_API_KEY') or open(os.path.expanduser('~/.config/kreslene/gemini_api_key')).read().strip()
    key = key.strip().split()[0]   # the secret may contain extra words after the key
    models = [m for m in [os.environ.get('GEMINI_TTS_MODEL'), 'gemini-2.5-flash-preview-tts', 'gemini-2.5-flash-tts', 'gemini-2.5-pro-preview-tts', 'gemini-2.5-pro-tts'] if m]
    proj = os.environ.get('GCP_PROJECT', '787961822366')
    ends = [('studio', 'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', {'x-goog-api-key': key}),
            ('vertex', 'https://aiplatform.googleapis.com/v1/publishers/google/models/{m}:generateContent', {'x-goog-api-key': key}),
            ('vertexp', 'https://aiplatform.googleapis.com/v1/projects/' + proj + '/locations/global/publishers/google/models/{m}:generateContent', {'x-goog-api-key': key})]
    prompt = (style.strip() + ': ' if style.strip() else '') + text
    body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    errs = []
    pref = os.environ.get('GEMINI_TTS_ROUTE')
    combos = [(e, m) for e in ends for m in models]
    if pref:
        combos.sort(key=lambda c: 0 if f'{c[0][0]} {c[1]}' == pref else 1)
    for (name, url, hdr), m in combos:
        for attempt in range(4):
            try:
                req = urllib.request.Request(url.format(m=m), data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **hdr})
                r = json.load(urllib.request.urlopen(req, timeout=180))
                pcm = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
                with wave.open(out, 'wb') as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
                os.environ['GEMINI_TTS_ROUTE'] = f'{name} {m}'
                return f'{name} {m}'
            except urllib.error.HTTPError as e:
                msg = e.read()[:160].decode('utf8', 'ignore').replace('\n', ' ')
                if e.code == 429 and attempt < 3: time.sleep(20 * (attempt + 1)); continue
                errs.append(f'{name} {m}: {e.code} {msg}'); break
            except Exception as e:
                errs.append(f'{name} {m}: {str(e).replace(key, "***")}'); break
    raise RuntimeError(('Gemini TTS failed: ' + ' | '.join(errs)).replace(key, '***'))


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default

def norm(w): return re.sub(r"[^\w']", '', w.lower())

def read_wav(path):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(RATE), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.int16)

def main():
    proj = sys.argv[1]; lang = arg('--lang', 'en'); speed = float(arg('--speed', '0.85'))
    voice = arg('--voice', DEFAULT[lang]); model_name = arg('--whisper', 'small' if lang == 'sk' else 'base')
    script = json.load(open(os.path.join(proj, 'script.json'), encoding='utf8'))
    os.makedirs(os.path.join(proj, 'audio', 'parts'), exist_ok=True)
    fast = arg('--align', 'whisper') == 'fast'   # whisper by default: captions must hit the spoken word (fast is only for drafts)
    if not fast:
        import whisper
        model = whisper.load_model(model_name)
    pieces, words, t = [], [], 0.0
    gap = np.zeros(int(GAP * RATE), dtype=np.int16)
    for i, s in enumerate(script):
        text = s['text'] if isinstance(s, dict) else s
        v = (s.get('voice') if isinstance(s, dict) else None) or voice
        part = os.path.join(proj, 'audio', 'parts', f'vo_{i + 1:02d}.wav')
        spoken = text.strip('"“”„')
        if isinstance(s, dict) and s.get('say'): spoken = s['say']   # pronunciation override (captions keep 'text')
        if lang == 'sk':   # numbers as separate Slovak words (owner 2026-12-17)
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'nowmation')); import sknum; spoken = sknum.say(spoken)
        if v.startswith('gemini:'):   # Gemini TTS (AI Studio key; acts the text from a style prompt). v = 'gemini:<Voice>'
            gemini_tts(spoken, v.split(':', 1)[1], part, arg('--style', ''))
            studio_ok = False
        elif 'Chirp3' in v or 'Wavenet' in v or 'Neural2' in v:   # Google Cloud TTS (studio voices, key in ~/.config/kreslene)
            import urllib.request, base64
            key = open(GKEY).read().strip()
            body = json.dumps({'input': {'text': spoken}, 'voice': {'languageCode': v[:5], 'name': v},
                               'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 48000, 'speakingRate': float(arg('--grate', '1.05'))}}).encode()
            req = urllib.request.Request(f'https://texttospeech.googleapis.com/v1/text:synthesize?key={key}', data=body, headers={'Content-Type': 'application/json'})
            open(part, 'wb').write(base64.b64decode(json.load(urllib.request.urlopen(req, timeout=120))['audioContent']))
            studio_ok = False
        elif '_' in v and not v.count('-'):   # a Kokoro voice name like am_michael
            global _kok
            if '_kok' not in globals():
                from kokoro_onnx import Kokoro; _kok = Kokoro(os.path.join(KOKORO, 'kokoro-v1.0.onnx'), os.path.join(KOKORO, 'voices-v1.0.bin'))
            import soundfile as sf
            a, sr = _kok.create(spoken, voice=v, speed=float(arg('--kspeed', '1.08')), lang='en-us' if v[0] == 'a' else 'en-gb'); sf.write(part, a, sr)
        else:
            subprocess.run(['python3', '-m', 'piper', '-m', os.path.join(VOICES, v + '.onnx'), '--length-scale', str(speed), '--noise-scale', '0.35', '--noise-w-scale', '0.5', '-f', part],
                           input=spoken.encode('utf8'), check=True, capture_output=True)
            dry = arg('--dry', 'medium')   # remove the room echo baked into the Piper voice
            if dry != 'off':
                rt, stg = {'medium': ('0.6', '1.0'), 'strong': ('0.8', '1.6')}[dry]
                subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dereverb.py'), part, part + '.dry.wav', '--rt60', rt, '--strength', stg], check=True)
                os.replace(part + '.dry.wav', part)
        pitch = float(s.get('pitch', 1.0)) if isinstance(s, dict) else 1.0
        if pitch != 1.0:   # cartoon voices: shift the pitch, keep the length
            sr0 = int(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate', '-of', 'csv=p=0', part], capture_output=True, text=True).stdout.split()[0])
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', part, '-af', f'asetrate={int(sr0 * pitch)},aresample={sr0},atempo={1 / pitch:.4f}', part + '.p.wav'], check=True)
            os.replace(part + '.p.wav', part)
        pcm = read_wav(part); dur = len(pcm) / RATE
        # word times inside this sentence: Whisper, aligned to the script's own words
        if fast:   # spread the words over the voiced span by length (+ a pause after commas)
            env = np.abs(pcm.astype(np.float32)); hop = RATE // 100
            fr = np.array([env[k:k + hop].mean() for k in range(0, len(env), hop)]); on = np.where(fr > fr.max() * 0.06)[0]
            v0, v1 = (on[0] / 100, (on[-1] + 1) / 100) if len(on) else (0.0, dur)
            sw0 = text.split(); wts = [len(norm(x)) + 2 + (3 if re.search(r'[,;:]$', x) else 0) for x in sw0]; tot = sum(wts); c = v0; hw = []
            for x, wt in zip(sw0, wts):
                d = (v1 - v0) * wt / tot; hw.append((norm(x), c, c + d * (0.8 if re.search(r'[,;:]$', x) else 0.95))); c += d
        else:
            res = model.transcribe(part, language=lang, word_timestamps=True, fp16=False, condition_on_previous_text=False)
            hw = [(norm(w['word']), w['start'], w['end']) for seg in res['segments'] for w in seg.get('words', [])]
        sw = text.split()
        times = [None] * len(sw)
        sm = difflib.SequenceMatcher(a=[norm(x) for x in sw], b=[h[0] for h in hw], autojunk=False)
        for a0, b0, n in sm.get_matching_blocks():
            for k in range(n): times[a0 + k] = (hw[b0 + k][1], hw[b0 + k][2])
        # fill the gaps by spreading unmatched words between their neighbours, weighted by length
        k = 0
        while k < len(sw):
            if times[k] is not None: k += 1; continue
            j = k
            while j < len(sw) and times[j] is None: j += 1
            lo = times[k - 1][1] if k > 0 else 0.05
            hi = times[j][0] if j < len(sw) else dur - 0.05
            lens = [len(x) + 1 for x in sw[k:j]]; tot = sum(lens); c = lo
            for q in range(k, j):
                d = (hi - lo) * lens[q - k] / tot; times[q] = (c, c + d); c += d
            k = j
        for q, w in enumerate(sw):
            s0, e0 = times[q]; words.append({'w': w, 's': round(t + max(0, s0), 3), 'e': round(t + min(dur, max(e0, s0 + 0.05)), 3), 'sent': i})
        extra = float(s.get('pause', 0)) if isinstance(s, dict) else 0.0   # {"text": ..., "pause": 3.5}: silence after the line (quiz thinking time)
        pieces += [pcm, gap, np.zeros(int(extra * RATE), dtype=np.int16)]; t += dur + GAP + extra
    allpcm = np.concatenate(pieces)
    out = os.path.join(proj, 'audio', 'vo.wav'); raw = os.path.join(proj, 'audio', 'vo_raw.wav')
    with wave.open(raw, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(allpcm.tobytes())
    google = 'Chirp3' in voice or 'Wavenet' in voice or 'Neural2' in voice
    chain = 'highpass=f=60,acompressor=threshold=-18dB:ratio=2:attack=5:release=80:makeup=2' if google else (STUDIO if '--no-studio' not in sys.argv else 'anull')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'aresample=48000,{chain},loudnorm=I=-16:TP=-1.5', '-ar', '48000', out], check=True)
    json.dump(words, open(os.path.join(proj, 'audio', 'vo.words.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    span = words[-1]['e'] - words[0]['s']
    print(f'{len(script)} sentences, {len(words)} words, {t:.1f} s, {len(words) / span:.2f} words/s -> {out}')

if __name__ == '__main__':
    main()
