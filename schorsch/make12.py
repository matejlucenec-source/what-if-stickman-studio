#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/make12.py [voice dir] -> schorsch/salon6.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/salon6_story.json'))['lines']}
CAP = {'c1': 'Der kleine Tisch *wackelt.*|Das *linke* Bein.', 's0': '*Fünf* Minuten.', 'z1': 'Mit dem *Bein* ist es|ganz *schlimm.*', 's1': 'Ach du *Scheiße.*', 'z2': 'So *schlimm?*', 's2': 'Janz *krumm.*', 'z3': 'Das hab ich|vom *Reiten.*', 's3': 'Da *REITEN* Sie druff?', 'z4': 'Jeden *Sonntag.*', 's4': '*Alleene?*', 'z5': 'Nein.|*Zu viert.*', 's5': 'Keen *Wunder.*|Da is ja ooch|der *Wurm* drin.', 'z6': 'Der *WURM?!*', 's6': 'Erst ma|*eene kleben.*', 'z7': 'Und das *hält?*', 's7': 'Dit? Für *immer.*', 'z8': 'Ich komm hier|nicht mehr *weg!*', 's8': 'Na, denn mach ich|dit wieder *ab.*', 'z9': 'Was heißt denn *AB?*', '16': '*AAAAAH!*', 's9': 'Sind die|vom *Pferd?*', 'c2': 'Der *Nächste,* bitte!', 'o1': 'Ich hab’s|am *Rücken.*', 's10': 'Ach du *Scheiße.*', 's11': 'Dit muss *ab.*', 'o2': 'Ich spür *gar nichts.*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
shot('auftrag', .12, ['c1'], .05); shot('beide', .55, ['s0'], .35); shot('schlimm', .1, ['z1'], .12); shot('blick', 1.05, [], 0); shot('scheisse', .5, ['s1'], .35); shot('so', .05, ['z2'], .08); shot('krumm', .1, ['s2'], .12)
shot('reiten', .05, ['z3'], .15); shot('druff', 1.15, ['s3'], .1); shot('sonntag', .05, ['z4'], .08); shot('alleene', .4, ['s4'], .2); shot('viert', .12, ['z5'], .1); shot('stumm', 1.9, [], 0); shot('wunder', .1, ['s5'], .08); shot('wurm', .02, ['z6'], .1)
shot('erst', .3, ['s6'], .1); shot('wickel', 1.5, [], 0); shot('haelt', .05, ['z7'], .08); shot('immer', .15, ['s7'], .3); shot('weg', .25, ['z8'], .25); shot('abmach', .3, ['s8'], .08); shot('wasab', .02, ['z9'], 0)
shot('ratsch', .34, [], 0); shot('haus', .03, ['16'], 0); shot('pferd', 1.15, ['s9'], .5); shot('starr', 1.35, [], 0)
shot('naechste', .15, ['c2'], .75); shot('ruecken', .1, ['o1'], .15); shot('lehne', .95, [], 0); shot('scheisse2', .5, ['s10'], .3); shot('muss', .5, ['s11'], .25); shot('schwarz', 1.5, ['o2'], .3)
VO = set()      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLZCO'}; caps = []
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
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/salon6.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
