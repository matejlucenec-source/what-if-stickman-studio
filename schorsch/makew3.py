#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/makew.py [voice dir] -> schorsch/idiot.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/werk3_story.json'))['lines']}
CAP = {'k1': 'Da leuchtet so eine *Lampe.*', 's1': "Wer war'n da *zuletzt* dran?", 'k2': 'Niemand.|Der war noch *nie* kaputt.', 's2': '*Stümper.*', 's3': 'Da muss die *Autodiagnose* ran.|Dit is *Hightech.*', 'k3': 'Sie *googeln,* wo der Motor ist?!', 's4': 'Dit is een *Spezialmodell.*|Janz selten.', 'k4': 'Das ist das Auto|von meiner *Oma.*', 's5': 'Siehste? *Hightech.*', 's6': 'So.|Erst ma *eene roochen.*', 's7': "Hör ma zu, Junge.|So'n Computer is nur so *klug*|wie der, der *davor* sitzt.", 'b1': 'Dit *erklärt* allet.', 's8': '*Virus.*|Allet *Stümper.*', 'k5': 'Die Lampe ist *aus!*', 's9': 'Na *bitte.*', 'k6': 'Mein *Auto!*', 's10': 'Von *Auto* war keene Rede.|Nur von der *Lampe.*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
P = .22      # breath between two lines, neither long nor extremely short
shot('dlicht', .3, ['k1'], .12); shot('dzuletzt', .15, ['s1'], .15); shot('dnie', .15, ['k2'], .15); shot('dstuemper', .12, ['s2'], 0.21); shot('dhigh', .25, ['s3'], .25); shot('dsuche', 1.8, [], 0); shot('dgoogelt', .12, ['k3'], .15); shot('dspez', .3, ['s4'], .25); shot('dauto', 1.8, [], 0); shot('doma', .15, ['k4'], .35); shot('dscan', 2.3, [], 0); shot('dsiehste', .15, ['s5'], .3)
shot('drauch1', .3, ['s6'], 1.5); shot('drauch2', .5, ['s7'], .4); shot('dben', .3, ['b1'], 0.23); shot('dschiel', .8, [], 0); shot('dfehler', 1.5, [], 0); shot('dvirus', .3, ['s8'], .2); shot('dbremse', 1.9, [], 0); shot('daus', .15, ['k5'], .15); shot('dbitte', .25, ['s9'], 2.2); shot('dknall', 2.3, [], 0); shot('dmein', .1, ['k6'], .25); shot('dlampe', .4, ['s10'], 1.1); shot('schwarz', .5, [], 0)
VO = {'k1'}      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLKF'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    G = {'k2': [.72], 's3': [2.4], 's4': [1.7], 's6': [.95], 's7': [1.2, 2.55], 's8': [.8], 's10': [2.0]}.get(l['id']); cuts = [0] + G if G else cuts
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
caps.sort(key=lambda c: c['t0'])
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
for c in caps: c['t1'] = min([c['t1']] + [q['t1'] for q in shots if q['t0'] <= c['t0'] < q['t1']])      # no caption hangs over into the next shot
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/werk3.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
