#!/usr/bin/env python3
"""Schorsch, episode 'rohr': timing from the voices. python3 schorsch/make.py [voice dir] [S voice] -> schorsch/rohr.json"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; SV = sys.argv[2] if len(sys.argv) > 2 else 'Algenib'; FPS = 30
CAP = {'1': [('SCHORSCH! SCHORSCH!', .5), ('DAS ROHR IST GEPLATZT!', 1)], '2': [('JA MEI.', .33), ('DO BRAUCHST KOAN KLEMPNER.', 1)], '3': [('DO BRAUCHST A PANZERTAPE!', 1)], '4': [('SO.', .3), ('DES HOIT SCHO.', 1)], '5': [('UND WENN NICHT?', 1)], '6': [('DES HOIT LÄNGER', .45), ('WIA DES GANZE HAUS!', 1)], '7': [('SIEHGST?', .5), ('HOIT.', 1)]}
rep = {(r['id'], r['voice']): r for r in json.load(open(vd + '/report.json'))} if vd else {}
who = {'1': 'H', '5': 'H'}; dur = lambda i: rep[(i, 'Gacrux' if i in who else SV)]['dur'] if vd else {'1': 2.4, '2': 2.4, '3': 1.8, '4': 1.5, '5': 1.0, '6': 2.4, '7': 1.7}[i]
t = 0; shots, lines = [], []
def shot(id, pre, line, post, **k):
    global t; d = dur(line) if line else 0; s = dict(id=id, t0=round(t, 3), t1=round(t + pre + d + post, 3), **k)
    if line: lines.append(dict(id=line, who=who.get(line, 'S'), t0=round(t + pre, 3), t1=round(t + pre + d, 3)))
    shots.append(s); t = s['t1']
shot('burst', .12, '1', .08); shot('calm', .62, '2', .12); shot('hero', .12, '3', .22); shot('wrap', 0, None, 2.0); shot('done', .22, '4', .3); shot('doubt', .08, '5', .12); shot('boast', .06, '6', .3); shot('creak', 0, None, 1.15); shot('fall', 0, None, 2.1)
d7 = dur('7'); shot('ruin', 1.35, '7', 1.9, say=1.35, done=round(1.35 + d7 + .25, 2))
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SH'}; caps = []
for l in lines:
    if vd:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{l['id']}_{'Gacrux' if l['who'] == 'H' else SV}.mp3", '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m])
    c = CAP[l['id']]; L = l['t1'] - l['t0']; p = 0; cut = None
    if len(c) == 2 and vd:              # split the caption at the longest pause of the line
        lo, hi = int(len(e) * .15), int(len(e) * .8); q = np.convolve(e, np.ones(4) / 4, 'same')[lo:hi]; cut = (lo + int(np.argmin(q)) + 1) / FPS
    for i, (s, f) in enumerate(c): f_ = (cut if (cut and i == 0) else f * L); caps.append(dict(s=s, who=l['who'], t0=round(l['t0'] + p, 3), t1=round(l['t0'] + f_ + (.25 if i == len(c) - 1 else 0), 3))); p = f_
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), voiceS=SV, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/rohr.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
