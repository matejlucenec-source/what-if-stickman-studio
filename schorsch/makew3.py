#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/makew.py [voice dir] -> schorsch/idiot.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/werk3_story.json'))['lines']}
CAP = {'n1': 'Der *zieht* nicht richtig.', 'n2': 'Und da leuchtet so eine *Lampe.*', 'r1': 'Wer hat Ihnen denn|dit *Fahren* beijebracht?', 'n3': 'Mein *Mann.*|Der ist *Fahrlehrer.*', 's2': '*Stümper!*', 's3': 'Da muss die *Autodiagnose* ran.|Dit is *Hightech.*', 'k3': 'Sie *googeln,* wo der Motor ist?!', 's4': 'Dit is een *Spezialmodell.*|Janz selten.', 'k4': 'Das ist das Auto|von meiner *Oma.*', 'r2': 'So.|Erst ma *eene roochen.*', 'r3': "Merk dir dit, Junge.|So'n Computer kennt nur|*Null und Eins.*|Und een Auto hat *vier Räder.*", 't1': '*Fünf.*|Mit Ersatzrad.', 'r4': 'Na siehste.|Noch *schlimmer.*', 's5': 'Siehste?|*Hightech!*', 's8': '*Virus!*', 'k5': 'Die Lampe ist *aus!*', 's9': 'Na *bitte.*', 'k6': 'Mein *Auto!*', 's10': 'Von *Auto* war keene Rede.|Nur von der *Lampe.*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
P = .22      # breath between two lines, neither long nor extremely short
shot('dein1', .95, [], 0); shot('dein2', 1.5, [], 0); shot('dzieht', .12, ['n1'], .12); shot('dlicht', .1, ['n2'], .1); shot('dfahren', .15, ['r1'], .12); shot('dmann', .1, ['n3'], .2); shot('dstuemper', .1, ['s2'], .3); shot('dhigh', .25, ['s3'], .15); shot('dsuche', 2.4, [], 0); shot('dgoogelt', .1, ['k3'], .12); shot('dspez', .25, ['s4'], .34); shot('dauto', 1.45, [], 0); shot('doma', .12, ['k4'], .25); shot('dscan', 1.95, [], 0)
shot('drauch1', .25, ['r2'], 1.35); shot('drauch2', .2, ['r3'], .51); shot('drauch3', .1, ['t1', 'r4'], .49); q = [s for s in shots if s['id'].startswith('drauch')]; [s.update(a=q[0]['t0'], b=q[-1]['t1']) for s in q]
d_ = .35; [z.update(t0=round(z['t0'] + d_, 3), t1=round(z['t1'] + d_, 3)) for z in lines if z['id'] == 'r4']; q[-1]['lr4'] = round(q[-1]['lr4'] + d_, 3); q[-1]['t1'] = t = round(q[-1]['t1'] + d_, 3); [s.update(b=t) for s in q]      # he has to think about it
shot('dvorne', 1.1, [], 0); shot('dsiehste', .12, ['s5'], .37); shot('dfehler', 1.2, [], 0); shot('dvirus', .4, ['s8'], .3); shot('dkein', 1.7, [], 0); shot('dschiel', .65, [], 0); shot('dbremse', 1.65, [], 0); shot('daus', .12, ['k5'], .12); shot('dbitte', .2, ['s9'], 2.05); shot('dknall', 1.95, [], 0); shot('dmein', .1, ['k6'], .15); shot('dlampe', .35, ['s10'], .85); shot('djesagt', 1.95, [], 0); shot('schwarz', .4, [], 0)
VO = {'n2'}      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLKF'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    G = {'r1': [1.25], 'n3': [0.89], 's3': [2.17], 's4': [1.61], 'k4': [1.17], 'r2': [1.23], 'r3': [1.23, 2.4, 3.6], 't1': [1.0], 'r4': [0.89], 's5': [0.76], 's10': [1.41]}.get(l['id']); cuts = [0] + G if G else cuts
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
caps.sort(key=lambda c: c['t0'])
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
for c in caps: c['t1'] = min([c['t1']] + [q['t1'] for q in shots if q['t0'] <= c['t0'] < q['t1']])      # no caption hangs over into the next shot
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/werk3.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
