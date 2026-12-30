#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/make6.py [voice dir] -> schorsch/waxing.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/schorsch1_lines.json'))['lines']}
CAP = {'6a': 'Wie lange is dit|schon *so?*', '6b': 'Seit der *Hochzeit.*', '8a': 'Da is der|*Wurm* drin.', '8b': '*WAT?!*', 'i1': 'Montag, *elf Uhr.*', 'i2': 'Wir wechseln ’ne *Glühbirne*|im Kosmetiksalon.', 'i3': '*Schneller,* Junge!', 'i4': 'Mir is *schlecht.*', 'i5': 'Dit war der *Junge.*', 'i6': 'Ick mach|*keene* Fehler.', '21d': 'Ick mach|*keene* Fehler.', '21c': '*Welcher* Junge?!', '25c': 'Dit war der *Junge.*', '21a': 'Und *wer* hat|dit jemacht?!', '21b': 'Der *Junge.*', '25a': 'Und die *Glühbirne?*', '25b': '*Welche* Glühbirne?', '1': '*Wachs* is alle!|Ick bin gleich wieder da.', '1b': 'Nich *weglaufen!*', '2': 'So! Wir können|*anfangen.*', '3': '*Womit* denn?', '4': 'Na, mit den *Beenen.*|Die sind total *verwahrlost.*', '5': 'Ach du *Scheiße!*|Die sind ja völlig|im *Arsch!*', '6': '*Wie bitte?!*', '7': 'Dit linke is|janz *krumm.*', '8': 'Dit kommt|vom *Reiten.*', '9': 'Soll ick’s *absägen?*', '10': 'Nee! Nur *abziehen!*', '12': 'Tut dit *weh?*', '13': '*Mir* nich.', '14': 'Aber bei *drei,* ja?', '15': '*Eins.*', '16': '*AAAAAH!*', '17': 'Und wat is mit *zwei?!*', '18': 'Zwei is dit|*andere* Been.', '19': 'Is dit noch|vom *Pferd?*', '20': 'Sie sind jar nich|die *Kosmetikerin.*', '21': 'Nee. *Hausmeister.*', '22': 'Ick *kleb* dir gleich eene!', '23': '*Hier.*', '24': '*Und?*', '25': 'Nette *Frau.*', '26': 'Erst ma *eene kleben.*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: 1.35 if i == '16' else rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
shot('birne', .25, ['i1'], .12); shot('dreh', .08, ['i2'], .1); shot('schnell', .05, ['i3'], .55); shot('schlecht', .25, ['i4'], .15); shot('krach', .5, [], 0); shot('unschuld', .7, ['i5'], .2); shot('motto', .1, ['i6'], .35)
shot('wachs', .25, ['1'], .25); shot('ruhig', .3, ['2'], .15); shot('womit', .7, ['3'], .2); shot('beene', .12, ['4'], .15); shot('schau', 1.5, [], 0); shot('oh', .45, ['5'], .25)
shot('hoer', .05, ['6'], .12); shot('lange', .4, ['6a'], .15); shot('hochzeit', .3, ['6b'], .3); shot('krumm', .35, ['7'], .15); shot('reiten', .25, ['8'], .3); shot('wurm', .35, ['8a'], .2); shot('wat', .12, ['8b'], .2); shot('saege', .45, ['9'], .15); shot('abzieh', .08, ['10'], .1); shot('wickel', 1.7, [], 0)
shot('weh', .15, ['12'], .12); shot('mir', .5, ['13'], .25); shot('drei', .08, ['14'], .1); shot('eins', .3, ['15'], .02); shot('ratsch', .38, [], 0); shot('haus', .05, ['16'], .1)
shot('zwei', .35, ['17'], .08); shot('anders', .45, ['18'], .25); shot('pferd', .25, ['19'], .5); shot('merkt', .85, ['20'], .2); shot('haus2', .4, ['21'], .3); shot('was', .15, ['21a'], .15); shot('dose', .2, ['21b'], .1); shot('wer', .05, ['21c'], .1); shot('leer', 1.1, ['21d'], .25); shot('kleb', .2, ['22'], .15); shot('hier', .6, ['23'], .55); shot('patsch', 1.5, [], 0)
shot('stufe', .75, ['24'], .3); shot('nett', .8, ['25'], .3); shot('steck', .15, ['25a'], .15); shot('welche', .55, ['25b'], .2); shot('bumm', 1.4, [], 0); shot('schuld', .25, ['25c'], .55); shot('ab', .85, [], 0); shot('kleben', .4, ['26'], .75); shot('ende', 1.4, [], 0)
VO = {'i1', 'i2'}      # told by him, nobody moves the lips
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
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/waxing.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
