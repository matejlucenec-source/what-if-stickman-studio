#!/usr/bin/env python3
"""Schorsch, episode 'pruef' (Hauptuntersuchung): timing from the voices. python3 schorsch/make2.py [voice dir] -> schorsch/pruef.json"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
CAP = {'1': 'UND WO IST JETZT DAS AUTO?', '2': 'DES IS DES AUTO.', '3': 'WAS DAVON IST NOCH ORIGINAL?', '4': 'DA WACKELDACKEL.', '5': 'WAR.', '6': 'UND DIE BREMSEN?', '7': 'DES BREMST IMMER.', '8': 'HERR SCHORSCH …|ICH KLEBE.', '9': 'SIEHGST?|HOIT.', '10': 'AAAH!|HERR SCHORSCH!', '11': 'MACHST DE PLAKETTN|HOID UNTERWEGS.'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}; who = lambda i: 'K' if i in ('1', '3', '6', '8', '10') else 'S'; dur = lambda i: rep[i]['dur'] if i in rep else {'1': 1.7, '2': 1.2, '3': 1.8, '4': 1.2, '5': .5, '6': 1.1, '7': 1.2, '8': 2.2, '9': 1.4, '10': 1.8, '11': 1.9}[i]
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):       # ls: [(line, pause before it)]
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l, p in ls: x += p; lines.append(dict(id=l, who=who(l), t0=round(x, 3), t1=round(x + dur(l), 3))); s['l' + l] = round(x - t, 3); x += dur(l)
    s['t1'] = round(x + post, 3); shots.append(s); t = s['t1']
shot('wo', .4, [('1', 0)], .2); shot('des', .55, [('2', 0)], .3); shot('orig', .12, [('3', 0)], .15); shot('denk', 1.75, [('4', 0)], .25); shot('dackel', 1.95, [('5', 0)], .55, off=1.05); shot('brems', .15, [('6', 0)], .1); shot('immer', .15, [('7', 0)], .25); shot('schieb', 2.7, [], 0); shot('kleb', .3, [('8', 0)], .3); shot('hoit', .15, [('9', 0)], .3); shot('fahrt', .15, [('10', 0), ('11', .15)], .5); shot('foto', 2.6, [], 0)
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SKH'}; caps = []
for l in lines:
    f = vd and f"{vd}/{l['id']}_{rep[l['id']]['voice']}.mp3" if l['id'] in rep else None
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); L = l['t1'] - l['t0']; cut = L
    if len(c) == 2: lo, hi = int(len(e) * .2), max(int(len(e) * .2) + 1, int(len(e) * .8)); q = np.convolve(e, np.ones(4) / 4, 'same')[lo:hi]; cut = (lo + int(np.argmin(q)) + 1) / FPS
    caps.append(dict(s=c[0], who=l['who'], t0=l['t0'], t1=round(l['t0'] + (cut if len(c) == 2 else L + .2), 3)))
    if len(c) == 2: caps.append(dict(s=c[1], who=l['who'], t0=round(l['t0'] + cut, 3), t1=round(l['t1'] + .2, 3)))
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{l['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/pruef.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
