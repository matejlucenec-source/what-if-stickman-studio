#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/makew.py [voice dir] -> schorsch/idiot.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/werk2_story.json'))['lines']}
CAP = {'p1': 'So. Probefahrt war *super.*', 'p2': 'Ist das mein *Lenkrad?*', 'p3': 'Dit war *übrig.*', 'p4': 'Und wo ist mein *Auto?*', 'p5': '*Da.*', 'p6': 'Da sitzt ja *keiner* drin!', 'p7': 'Selbstfahrend.|Kostet bei *Tesla* extra.', 'p8': 'Was haben Sie denn *gemacht?*', 'p9': 'Nüscht.|Janz *normal* jefahren.', 'l1': '♪ *BREMSENLOS* ... ♪', 'l2': '♪ ... durch die *Stadt!* ♪', 'l3': '♪ Weil der *Schorsch* ...|... *keene Bremsen* hat! ♪', 'p10': 'Da ist ja die *Polizei* hinter!', 'p11': 'Die kriegen den *ooch* nich.', 'p12': 'Und wie *hält* der wieder an?', 'p13': 'Bremsen mach ich *morjen.*', 'p14': 'Na also.|*Hält doch.*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
P = .22      # breath between two lines, neither long nor extremely short
shot('pkommt', .45, ['p1'], .25); shot('plenk', .2, ['p2'], .15); shot('puebrig', .25, ['p3'], .25); shot('pwo', .12, ['p4'], .15); shot('pda', .3, ['p5'], 1.35); shot('pkeiner', .12, ['p6'], .15); shot('ptesla', .13, ['p7'], .2); shot('pgemacht', .12, ['p8'], .15); shot('pnormal', .2, ['p9'], .25)
shot('psing1', 0, ['l1'], 0); shot('psing2', 0, ['l2'], 0); shot('psing3', 0, ['l3'], .32); shots[-1]['off'] = 1.56
shot('ppolizei', .25, ['p10'], .45); shot('pkriegen', .15, ['p11'], .2); shot('phaelt', .12, ['p12'], .25); shot('pmorjen', .22, ['p13'], .03); shot('pknall', 2.2, [], 0); shot('pdoch', .2, ['p14'], .5); shot('schwarz', .5, [], 0)
VO = set()      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLKF'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    if l['id'] == 'l3': cuts[1] = 1.66
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
caps.sort(key=lambda c: c['t0'])
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
for c in caps: c['t1'] = min([c['t1']] + [q['t1'] for q in shots if q['t0'] <= c['t0'] < q['t1']])      # no caption hangs over into the next shot
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/werk2.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
