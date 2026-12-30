#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/make13.py [voice dir] -> schorsch/idiot.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/idiot_story.json'))['lines']}
CAP = {'a1': 'Ach du *Scheiße.*', 'a2': 'Welcher *Idiot*|hat’n dit hier *jeklebt?!*', 'k1': 'Na, *Sie.*', 'a3': '*W... Wann?*', 'k2': 'Zweetausend-|*neunzehn.*', 'a4': '*Hält* doch.', 'k3': 'Et *tropft.*', 'a5': 'Seit *wann?*', 'k4': 'Zweetausend-|*neunzehn.*', 'a6': 'Na jut.|Erst ma|*eene kleben.*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
shot('idiot', .25, ['a1', 'a2'], .12); shot('sie', .22, ['k1'], .4); shot('wann', 1.35, ['a3'], .2); shot('jahr', .15, ['k2'], .15); shot('klebchen', 1.35, [], 0); shot('haelt', 1.6, ['a4'], .35)
shot('tropf', 1.25, [], 0); shot('tropft', .1, ['k3'], .3); shot('seit', .5, ['a5'], .15); shot('jahr2', .15, ['k4'], .3); shot('stumm', 1.5, [], 0); shot('kleben', .35, ['a6'], .1); shot('schwarz', .75, [], 0)
VO = set()      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLZCOK'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
for c in caps: c['t1'] = min([c['t1']] + [q['t1'] for q in shots if q['t0'] <= c['t0'] < q['t1']])      # no caption hangs over into the next shot
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/idiot.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
