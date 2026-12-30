"""Voices led by recordings of a real man (Thorsten-Voice, CC0, given away for speech synthesis) with Chatterbox Multilingual (MIT). No daily quota.
python3 schorsch/human.py <lines.json> <out>. A line: {id, say, ref: emotion, ex: 0..1.5, cfg}. Best of several takes, judged by whisper and by length."""
import difflib, glob, io, json, os, re, subprocess, sys, time, urllib.request
if json.load(open(sys.argv[1])).get('transcribe'):      # only write down what is said in finished takes
    from faster_whisper import WhisperModel
    m = WhisperModel('medium', compute_type='int8'); os.makedirs(sys.argv[2], exist_ok=True)
    for p in json.load(open(sys.argv[1]))['transcribe']:
        r = [[round(w.start, 2), round(w.end, 2), w.word] for q in m.transcribe(p, language='de', word_timestamps=True, vad_filter=False, condition_on_previous_text=False)[0] for w in q.words]; json.dump(r, open(sys.argv[2] + '/' + p.split('/')[-2] + '_' + os.path.basename(p)[:-4] + '.json', 'w'), ensure_ascii=False); print(p, ' '.join(w[2] for w in r), flush=True)
    sys.exit()
import numpy as np, torch, torchaudio
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); torch.set_num_threads(4); W0 = '/tmp/thorsten'; os.makedirs(W0, exist_ok=True)
if any(not l['ref'].endswith('.mp3') for l in L['lines']) and not glob.glob(W0 + '/**/*.wav', recursive=True):
    for u in ('https://openslr.trmal.net/resources/110/thorsten-emotional_v02.tgz', 'https://www.openslr.org/resources/110/thorsten-emotional_v02.tgz', 'https://zenodo.org/record/5525023/files/thorsten-emotional_v02.tgz'):
        try: subprocess.run(f'curl -sSfL {u} | tar xz -C {W0}', shell=True, check=True); break
        except Exception as e: print('source', u, e, flush=True)
D = {}
for f in glob.glob(W0 + '/**/*.wav', recursive=True): D.setdefault(f.split('/')[-2].lower(), []).append(f)
print({k: len(v) for k, v in D.items()}, flush=True)
def ref(em):      # about ten seconds of him in this mood
    w = f'/tmp/ref_{em}.wav'
    if os.path.exists(w): return w
    if em.endswith('.mp3'): w = f"/tmp/ref_{os.path.basename(em)[:-4]}.wav"; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', em, '-ac', '1', '-ar', '24000', w], check=True); return w
    if em == 'hessisch':
        import pandas as pd; api = json.load(urllib.request.urlopen('https://huggingface.co/api/datasets/Thorsten-Voice/TV-44kHz-Full/tree/main/TV-2023.09-Hessisch')); p = next(q['path'] for q in api if q['path'].endswith('.parquet')); urllib.request.urlretrieve('https://huggingface.co/datasets/Thorsten-Voice/TV-44kHz-Full/resolve/main/' + p, '/tmp/h.parquet'); fs = []
        for i, a in enumerate(pd.read_parquet('/tmp/h.parquet', columns=['audio'])['audio'][40:60]): open(f'/tmp/h{i}.wav', 'wb').write(a['bytes']); fs.append(f'/tmp/h{i}.wav')
    else: fs = sorted(next(v for k, v in D.items() if em in k))[30:60]
    xs, n = [], 0
    for f in fs:
        x, sr = torchaudio.load(f); x = torchaudio.functional.resample(x.mean(0, keepdim=True), sr, 24000)
        if x.shape[1] < 36000: continue
        xs += [x, torch.zeros(1, 4800)]; n += x.shape[1]
        if n > 24000 * 10: break
    torchaudio.save(w, torch.cat(xs, 1), 24000); return w
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
_l = torch.load; torch.load = lambda *a, **k: _l(*a, **{**k, 'map_location': 'cpu'}); M = ChatterboxMultilingualTTS.from_pretrained(device=torch.device('cpu'))
from faster_whisper import WhisperModel
W = WhisperModel('small', compute_type='int8'); nz = lambda q: re.sub(r'[^a-zäöüß ]', '', q.lower()); rp = out + '/report.json'; rep = {r['id']: r for r in (json.load(open(rp)) if os.path.exists(rp) else [])}
for l in L['lines']:
    if rep.get(l['id'], {}).get('say') == l['say']: continue
    best = None; t0 = time.time()
    for k in range(l.get('takes', L.get('takes', 3))):
        torch.manual_seed(11 + 37 * k)
        try: x = M.generate(l.get('text', l['say']), language_id='de', audio_prompt_path=ref(l['ref']), exaggeration=l.get('ex', .6), cfg_weight=l.get('cfg', .4), temperature=l.get('temp', .8))
        except Exception as e: print(l['id'], 'take', k, type(e).__name__, str(e)[:120], flush=True); continue
        y = torchaudio.functional.resample(x, M.sr, 16000)[0].numpy(); s = ' '.join(q.text for q in W.transcribe(y, language='de')[0]).strip(); sc = difflib.SequenceMatcher(None, nz(l['say']), nz(s)).ratio() - .03 * max(0, len(y) / 16000 - .6 - .085 * len(l['say'])); torchaudio.save(f"{out}/{l['id']}_{k}.wav", x, M.sr); print(l['id'], k, round(sc, 2), round(len(y) / 16000, 1), s, flush=True)
        if best is None or sc > best[0]: best = (sc, k, s, len(y) / 16000)
        if k >= 1 and best[0] > .95: break
    if best is None: continue
    for k in range(9):
        w = f"{out}/{l['id']}_{k}.wav"
        if os.path.exists(w): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-b:a', '160k', w[:-4] + '.mp3'], check=True); os.remove(w)
    rep[l['id']] = dict(id=l['id'], say=l['say'], heard=best[2], take=best[1], score=round(best[0], 2), dur=round(best[3], 2)); json.dump(list(rep.values()), open(rp, 'w'), ensure_ascii=False, indent=1); print(l['id'], 'done', round(time.time() - t0), 's', flush=True)
