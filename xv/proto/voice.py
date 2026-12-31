#!/usr/bin/env python3
"""Voices every prototype line with the channel's Chirp 3 HD voice (GitHub runner: GOOGLE_TTS_KEY secret).
Writes films/<name>/voice/l<i>.mp3 + l<i>.json (text, dur, words [[start, end, word]]).   python3 xv/proto/voice.py [name ...]"""
import glob, json, os, subprocess, sys
X = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(X), 'nowmation'))
import numpy as np
import engine as E
names = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(X, 'films', '*', 'lines.json')))
for n in names:
    d = os.path.join(X, 'films', n); L = json.load(open(os.path.join(d, 'lines.json'), encoding='utf-8'))
    E.GOOGLE_VOICES[L['lang']] = L['voice']; E.GRATE[L['lang']] = 1.05
    vd = os.path.join(d, 'voice'); os.makedirs(vd, exist_ok=True)
    for i, l in enumerate(L['lines']):
        pcm, wb = E.voice(l['text'], L['lang'], os.path.join(vd, f'tmp{i}.mp3'))
        x = (np.clip(pcm, -1, 1) * 32767).astype('<i2').tobytes()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(E.SR), '-ac', '1', '-i', '-', '-b:a', '160k', os.path.join(vd, f'l{i}.mp3')], input=x, check=True)
        json.dump(dict(text=l['text'], dur=len(pcm) / E.SR, words=[list(w) for w in wb]), open(os.path.join(vd, f'l{i}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        for t in glob.glob(os.path.join(vd, 'tmp*')): os.remove(t)
        print(n, i, f'{len(pcm) / E.SR:.2f}s', l['text'], flush=True)
