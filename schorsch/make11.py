#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/make11.py [voice dir] -> schorsch/salon5.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/salon5_story.json'))['lines']}
CAP = {'n1': 'Um eins wollt ich|*Feierabend* machen.', 'v1': 'Nur ’ne *Birne.*|*Fünf* Minuten.', 'v2': 'Dit haste *jestern*|ooch jesagt.', 'a1': 'So. *Fertig.*', 'n2': 'Mein *Fehler* war:|Ich hab mich *umjedreht.*', 'c1': 'Ach! Wo Sie|*schon mal da* sind.', 'c2': 'Das *Bein* wackelt.|Das *linke.*', 'c2b': 'Ich hol nur|schnell das Wachs.', 's1': 'Dit *linke?*', 'z1': 'Ja. *Schlimm,* ne?', 's2': 'Ach. Hab schon|*Schlimmeret* jesehn.', 'z2': 'Das kommt|vom *Reiten.*', 's3': 'Erst ma|*eene kleben.*', 'z3': 'Machen Sie das|schon *lange?*', 's4': '*Dreißig* Jahre.', 'z4': 'Und wie lange|*hält* das?', 's5': 'Dit? Für *immer.*', 'c3': 'Doch nicht *DAS* Bein!', 'c3b': '*DAS* hier!', 's6': 'Ach, *DIT* Been.', 's7': 'Na, denn mach ich|dit wieder *ab.*', 'z5': 'Was heißt denn *ab?*', '16': '*AAAAAH!*', 's8': 'Sind die|vom *Pferd?*', 'z6': 'Ist ja ganz *glatt!*', 'z7': 'Wo Sie|*schon mal da* sind.', 'b2': '*Fünf* Minuten, wa?', 's9': 'Erst ma|*eene kleben.*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
shot('vor', .45, ['n1'], .45); shot('wagen', .45, ['v1'], .2); shot('ben', .3, ['v2'], .45); shot('birne', 1.15, ['a1'], .3)
shot('klinke', .35, ['n2'], 0); t += .55; shots[-1]['lc1'] = round(t - shots[-1]['t0'], 3); lines.append(dict(id='c1', who='C', t0=round(t, 3), t1=round(t + dur('c1'), 3))); t += max(dur('c1') + .25, 1.75); shots[-1]['t1'] = round(t, 3)
shot('bein', .1, ['c2', 'c2b'], .15); shot('beide', 3.3, [], 0); shot('frage', .25, ['s1'], .15); shot('schlimm', .1, ['z1'], .15); shot('schonschl', .3, ['s2'], .3); shot('reiten', .1, ['z2'], .3); shot('erst', .45, ['s3'], .2); shot('wickel', 1.9, [], 0)
shot('lange', .1, ['z3'], .15); shot('dreissig', .3, ['s4'], .3); shot('hielt', .1, ['z4'], .15); shot('immer', .55, ['s5'], .5); shot('nicht', .25, ['c3'], .1); shot('das', .1, ['c3b'], .7)
shot('ach', .75, ['s6'], .3); shot('abmach', .25, ['s7'], .15); shot('wasab', .05, ['z5'], .02); shot('ratsch', .38, [], 0); shot('haus', .05, ['16'], .1); shot('pferd', .7, ['s8'], .6)
shot('glatt', .9, ['z6'], .3); shot('stille', 1.0, [], 0); shot('nochmal', .55, ['z7'], .3); shot('augen', 1.5, [], 0); shot('nacht', 2.7, [], 0); shot('bennacht', .4, ['b2'], .4); shot('kleben', .6, ['s9'], .5); shot('ab', 1.1, [], 0)
VO = {'n1', 'n2'}      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLZC'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/salon5.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
