#!/usr/bin/env python3
"""Shortens dead air inside the recorded lines. python3 schorsch/tight.py <voice dir> <out dir> [longest pause s]"""
import json, os, subprocess, sys, numpy as np
src, out = sys.argv[1:3]; keep = float(sys.argv[3]) if len(sys.argv) > 3 else .3; SR = 24000; n = SR // 50; os.makedirs(out, exist_ok=True); rep = json.load(open(src + '/report.json'))
for r in rep:
    f = f"{r['id']}_{r['voice']}.mp3"; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{src}/{f}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
    e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x) - n, n)]); loud = e > e.max() * .035; mask = np.ones(len(e), bool); i = 0
    while i < len(e):
        if loud[i]: i += 1; continue
        j = i
        while j < len(e) and not loud[j]: j += 1
        lim = int((.04 if i == 0 else .1 if j == len(e) else keep) * 50)
        if j - i > lim: a = i + (0 if i == 0 else lim // 2 + lim % 2); b = j - (lim if i == 0 else 0 if j == len(e) else lim // 2); mask[(i if i == 0 else i + lim if j == len(e) else a):b] = False
        i = j
    segs = []; k = 0
    while k < len(e):
        if mask[k]:
            s = k
            while k < len(e) and mask[k]: k += 1
            segs.append((s, k))
        else: k += 1
    y = []
    for a, b in segs: z = x[a * n:b * n].copy(); q = 96; z[:q] *= np.linspace(0, 1, q); z[-q:] *= np.linspace(1, 0, q); y.append(z)
    y = np.concatenate(y); at = lambda t: round(float(mask[:int(t * 50)].sum()) / 50, 3); r['was'] = r['dur']; r['dur'] = round(len(y) / SR, 2)
    if r.get('words'): r['words'] = [[at(w[0]), at(w[1]), *w[2:]] if len(w) > 1 and not isinstance(w[1], str) else [at(w[0]), *w[1:]] for w in r['words']]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', f'{out}/{f}'], input=y.astype(np.float32).tobytes(), check=True)
    if r['was'] - r['dur'] > .15: print(r['id'], r['was'], '->', r['dur'])
json.dump(rep, open(out + '/report.json', 'w'), ensure_ascii=False)
