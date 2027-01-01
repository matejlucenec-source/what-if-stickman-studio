#!/usr/bin/env python3
"""Schorsch 4 new cut (owner 2027-01-01: bucket, steering wheel tray, horn; REZIA.md: pause before the punch line, hold the reaction): python3 schorsch/makew.py [voice dir] -> schorsch/idiot.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/werk4n_story.json'))['lines']}
CAP = {'f1': 'Ist mein Auto *fertig?*', 's1': '*Fünf Minuten* noch!|Die sind innen noch *roh.*', 'f2': 'Ich wollte nur *Luft*|in die Reifen!', 's2': 'Is *drin!*', 'f3': 'Wo ist mein *Kühlergrill?!*', 's3': 'Heeßt doch *Grill!*', 'f4': 'Und die ganzen *Schrauben?!*', 's4': 'Die *Stümper* im Werk!|Machen da mit *Absicht*|zu ville rin!', 's5': 'Erst ma *eene roochen.*', 's6': 'Merk dir dit, Junge!|Wat *nich drin* is,|kann ooch nich *kaputtjehn!*', 'b1': 'Stimmt!|Is ja nu *nüscht mehr* drin.', 'b2': '*Senf?*', 'f5': 'Au!|Da ist eine *Schraube* drin!', 's7': 'Ach, *DA* is die!|Die war *wichtig!*', 's1': '*Fünf Minuten* noch.|Die sind innen noch *roh.*', 's2': 'Is *drin.*', 's3': 'Heeßt doch *Grill.*', 'f6': 'Aber das ist ein ganzer|*Eimer* voll Schrauben!', 's8': 'Dit sind nur die *unwichtijen.*|Die *wichtije* hab ick drinjelassen.', 'f7': 'Und wo ist mein *Lenkrad?!*', 's9': 'Wat denn?|Soll ick die Würstchen etwa|in der *Hand* halten?|Dit is doch *unhygienisch.*', 'b4': '*Hupe* jeht noch.', 's5': 'So. Erst ma *eeene roochen.*', 's6': 'Merk dir dit, *Junge!*|Wat nich drin is,|kann ooch nich *kaputtjehn.*', 'b1': '*Stimmt.*|Is ja nu nüscht mehr drin.', 's7': 'Ach, *DA* is die.|Die war *wichtig.*', 's4': 'Die *Stümper* im Werk!|Machen da mit Absicht|zu ville rin.'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
P = .22      # breath between two lines, neither long nor extremely short
shot('qwurst', .75, ['f1'], .1); shot('qfuenf', .15, ['s1'], .2); shot('qluft', .1, ['f2'], .12); shot('qdrin', .15, ['s2'], .3); shot('qreifen', 1.25, [], 0); shot('qwo', .15, ['f3'], .1); shot('qblick', 2.1, [], 0); shot('qdoch', .15, ['s3'], .3); shot('qschrauben', .12, ['f4'], .15); shot('qstuemper', .1, ['s4'], .25)
shot('qeimer', .12, ['f6'], .2); shot('qunwichtig', .35, ['s8'], .7); shot('qlenk', .15, ['f7'], .4); shot('qteller', .2, [], 1.5); shot('qhand', .25, ['s9'], .55); shot('qhupe', 1.4, ['b4'], .8)
shot('qroochen', .2, ['s5'], 2.32); shots[-1]['d5'] = dur('s5'); shot('qmerk', .25, ['s6'], 1.6); shots[-1].update(d6=dur('s6'), cr=round(.25 + dur('s6') + .3, 3)); shot('qstimmt', .8, ['b1'], .45); q = shots[-3:]; [s.update(a=q[0]['t0'], b=q[-1]['t1']) for s in q]
shot('qsenf', .9, ['b2'], .7); shot('qau', .85, ['f5'], .15); shot('qwichtig', .2, ['s7'], 1.0); shot('schwarz', .5, [], 0)
VO = {'f1', 'f7'}      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLKF'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    G = None
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
caps.sort(key=lambda c: c['t0'])
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
for c in caps: c['t1'] = min([c['t1']] + [q['t1'] for q in shots if q['t0'] <= c['t0'] < q['t1']])      # no caption hangs over into the next shot
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/werk4n.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
