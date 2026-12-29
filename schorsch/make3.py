#!/usr/bin/env python3
"""Schorsch, the channel opener: his own cheap TV spot. python3 schorsch/make3.py [voice dir] -> schorsch/werbung.json"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
CAP = {'1': 'SERVUS. I BIN DA SCHORSCH.', '2': 'I REPARIER ALLES.', '3': 'ROHR HI?', '4': 'HOIT.', '4b': 'HOIT.', '4c': 'HOIT.', '5': 'STUI HI?', '6': 'EHE HI?', '7': 'ANDERE BRAUCHAN|AN WERKZEUGKASTEN.', '8': 'I BRAUCH DES.', '9': 'DAS HAUS IST WEG.|ABER DAS ROHR HÄLT!', '10': 'ICH KLEBE SEIT DIENSTAG.', '11': 'GARANTIE?|LEBENSLANG.', '12': 'AUFS BAND.', '13': 'IS WOS HI?|RUAF O!', '14': 'IS BESETZT.'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}; src = lambda i: i[0] if i in ('4b', '4c') else i; who = lambda i: {'9': 'H', '10': 'K'}.get(i, 'S')
dur = lambda i: rep[src(i)]['dur'] if src(i) in rep else {'1': 1.7, '2': 1.2, '7': 1.8, '9': 2.6, '10': 1.6, '11': 1.7, '13': 1.6}.get(src(i), .8)
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l, p in ls: x += p; lines.append(dict(id=l, who=who(l), t0=round(x, 3), t1=round(x + dur(l), 3))); s['l' + l] = round(x - t, 3); x += dur(l)
    s['t1'] = round(x + post, 3); shots.append(s); t = s['t1']
shot('hallo', .3, [('1', 0)], 1.0); shot('ois', .55, [('2', 0)], .35)
shot('rohr1', .12, [('3', 0)], .12); shot('rohr2', .45, [('4', 0)], .25); shot('stui1', .12, [('5', 0)], .12); shot('stui2', .45, [('4b', 0)], .3); shot('ehe1', .15, [('6', 0)], .2); shot('ehe2', 1.0, [('4c', 0)], .6)
shot('kasten', .2, [('7', 0)], .3); shot('band', .5, [('8', 0)], .45); shot('huber', .25, [('9', 0)], .35); shot('kniesel', .75, [('10', 0)], .75); shot('garantie', .2, [('11', 0), ('12', 1.15)], .45); shot('anruf', .2, [('13', 0), ('14', 1.25)], .6); shot('schild', 3.7, [], 0)
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SKH'}; caps = []
for l in lines:
    r = rep.get(src(l['id'])); 
    if r: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{r['id']}_{r['voice']}.mp3", '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8
    else: e = np.abs(np.sin(np.arange(max(4, int((l['t1'] - l['t0']) * FPS))) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); L = l['t1'] - l['t0']; cut = L
    if len(c) == 2: lo = int(len(e) * .2); hi = max(lo + 1, int(len(e) * .8)); q = np.convolve(e, np.ones(4) / 4, 'same')[lo:hi]; cut = (lo + int(np.argmin(q)) + 1) / FPS
    caps.append(dict(s=c[0], who=l['who'], t0=l['t0'], t1=round(l['t0'] + (cut if len(c) == 2 else L + .2), 3)))
    if len(c) == 2: caps.append(dict(s=c[1], who=l['who'], t0=round(l['t0'] + cut, 3), t1=round(l['t1'] + .2, 3)))
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{src(l['id'])}_{rep[src(l['id'])]['voice']}.mp3" for l in lines if src(l['id']) in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/werbung.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
