#!/usr/bin/env python3
"""Prepare a '60 SEKÚND' episode for the Remotion renderer: AI pictures (one set for EN + SK), voice placed on its seconds,
tense library music + sound hits, data.json per language.   cd nowmation && python3 ../remotion/prep.py rbank/<ep>.json en,sk"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.getcwd())   # run from nowmation/
import engine as E
import whatif as WF
import thumbai as TA
from music import music, SR

ep = json.load(open(sys.argv[1], encoding='utf-8')); langs = sys.argv[2].split(',') if len(sys.argv) > 2 else ['en', 'sk']
PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public'); os.makedirs(PUB, exist_ok=True)
secs, beats, seed = ep['seconds'], ep['beats'], sum(map(ord, ep['slug']))
MOVES = ['in', 'left', 'out', 'right', 'up', 'in', 'out', 'left', 'in', 'up', 'right', 'out']

# pictures (shared)
style, char = ep.get('style', ''), ep.get('character', '')
TA.STYLE = ''                                      # the episode carries its own style
for i, b in enumerate(beats):
    f = os.path.join(PUB, f'img_{i}.jpg')
    if os.path.exists(f): continue
    pr = b.get('image_prompt', b['text']['en']).replace('{c}', char) + ', ' + style
    try:
        img = TA.flux(pr); img = TA.cover(img, 1080, 1920, 0.5); img.save(f, quality=90); print('img', i, flush=True)
    except Exception as e:
        print('img failed', i, str(e)[:200], flush=True)
        from PIL import Image; Image.new('RGB', (1080, 1920), (12, 40, 60)).save(f)

for lang in langs:
    tmp = f'/tmp/rm_{lang}'; os.makedirs(tmp, exist_ok=True); os.makedirs(os.path.join(PUB, lang), exist_ok=True)
    starts, pcms, words, t_free = [], [], [], 0.0
    for i, b in enumerate(beats):
        pcm, wb = E.voice(b['text'][lang], lang, os.path.join(tmp, f'v{i}.mp3'))
        st = max(b['at'], t_free); d = len(pcm) / SR
        if st - b['at'] > .6: print(f'WARNING {lang} beat {i} late {st - b["at"]:.1f}s', flush=True)
        starts.append(st); pcms.append(pcm); t_free = st + d + .12
        hits = set(w.lower() for w in b.get('emph', []))
        words += [{'s': round(st + s_, 3), 'e': round(st + e_, 3), 'w': w.strip('*').upper(), 'hit': w.strip('*.,!?').lower() in hits} for s_, e_, w in wb]
    epcm, ewb = E.voice(ep['ending'][lang], lang, os.path.join(tmp, 'vend.mp3'))
    es = max(secs + .4, t_free + .2); words += [{'s': round(es + s_, 3), 'e': round(es + e_, 3), 'w': w.upper()} for s_, e_, w in ewb]
    total = es + len(epcm) / SR + .6
    n = int(total * SR) + SR; vt = np.zeros(n, np.float32)
    for st, pcm in zip(starts + [es], pcms + [epcm]):
        a = int(st * SR); vt[a:a + len(pcm)] += pcm[:max(0, n - a)]
    fx = np.zeros(n, np.float32)
    def add(name, at, g=1.0):
        s_ = WF.sfx(name); a = int(max(0, at) * SR); fx[a:a + len(s_)] += g * s_[:max(0, n - a)]
    for s in range(secs + 1): add('tick', s, .14 if s % 10 else .32)
    for b in beats:
        for nm in b.get('sfx', []) or ['whoosh']: add(nm, b['at'], .6)
    for at, _ in ep.get('booms', {}).get(lang, []): add('thud', at, 1.0)
    add('thud', secs, 1.0)
    env = np.convolve(np.abs(vt), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total + 1, ep.get('mood', 'tension'), seed)[:n]; mus = np.pad(mus, (0, n - len(mus)))
    mix = (vt + mus * (0.30 - 0.18 * env) + fx * 0.8)[:int(total * SR)]
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
    import wave
    with wave.open(os.path.join(PUB, lang, 'audio.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    bt = [{'start': (0 if i == 0 else round(starts[i], 3)), 'end': round(starts[i + 1] if i + 1 < len(starts) else total, 3),
           'img': f'img_{i}.jpg', 'move': MOVES[i % len(MOVES)]} for i in range(len(beats))]
    data = {'fps': 30, 'duration': round(total, 2), 'lang': lang, 'audio': f'{lang}/audio.wav', 'hook': ep.get('hook', {}).get(lang, ''),
            'series': {'en': '60 SECONDS', 'sk': '60 SEKÚND'}[lang], 'seconds': secs, 'beats': bt, 'words': words,
            'gauges': [{'label': g['label'][lang], 'unit': g.get('unit', ''), 'max': g.get('max', 1), 'color': g.get('color', '#ffd24a'),
                        'kf': g['kf'], 'pct': g.get('fmt') == 'pct'} for g in ep.get('gauges', [])],
            'tags': [{'at': round(starts[i], 2), 'text': b['tag'][lang]} for i, b in enumerate(beats) if b.get('tag')],
            'booms': [{'at': at, 'text': tx} for at, tx in ep.get('booms', {}).get(lang, [])]}
    json.dump(data, open(os.path.join(PUB, lang, 'data.json'), 'w'), ensure_ascii=False)
    for k, v in (('title', ep['title']), ('description', ep['description']), ('hashtags', ep['hashtags']), ('question', ep['ending']), ('thumbtext', ep['thumb_text'])):
        open(f"/tmp/rmout/{ep['slug']}_{lang}_{k}.txt", "w", encoding="utf-8").write(v[lang])
    print(lang, f'{total:.1f}s', flush=True)
