#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/make8.py [voice dir] -> schorsch/salon.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/salon3_lines.json'))['lines']}
CAP = {'i1': 'Montag, *elf Uhr.*', 'i2': '*Glühbirne* wechseln|im Kosmetiksalon.', 'i3': '*Schneller,* Junge!', 'i4': 'Mir ist *schlecht.*', 'i5': 'Das war der *Junge.*', 'i6': 'Ich mach|*keine* Fehler.', '1': 'Das *Wachs* ist alle!|Ich bin gleich wieder da.', '2': 'So! Wir können|*anfangen.*', '3': '*Womit* denn?', '4': 'Na, mit den *Beinen.*|Die sind total *verwahrlost.*', '5': 'Ach du *Scheiße!*|Die sind ja völlig|im *Arsch!*', '6': '*Wie bitte?!*', '6a': 'Wie lange ist das|schon *so?*', '6b': 'Seit der *Hochzeit.*', '7': 'Das linke ist|ganz *krumm.*', '8': 'Das kommt vom *Reiten.*|Ich hab ein *Pferd.*', 'h1': 'Sind die Haare|noch vom *Pferd?*', 'h2': 'Das sind *MEINE!*', '8c': 'Ein *Pferd?!*|Hier *drauf?!*', '8d': '*Dreimal* die Woche.', '8e': 'Na, *kein Wunder.*', '8a': 'Da ist der|*Wurm* drin.', '8b': '*WAS?!*', '9': 'Soll ich es *absägen?*', '10': 'Nein! Nur *abziehen!*', '10a': 'Erst mal *eine kleben.*', '12': 'Tut das *weh?*', '13': '*Mir* nicht.', '14': 'Aber erst bei *drei,* ja?', '15': '*Eins.*', '16': '*AAAAAH!*', '17': 'Und was ist mit *zwei?!*', '18': '*Zwei.*', '19': 'Huch! Hier *zieht*|es aber.', 'g1': 'Schönen *Tag* noch.', '20': '*Drei.*', '21': 'So, das *Wachs!*|Wo ist denn die *Kundin?*', '22': '*Fertig.*', '23': 'Und die *Liege?!*', '24': '*Auch* fertig.', '25': 'Und *wer* war das?!', '26': 'Der *Junge.*', '27': 'Ich war draußen.|*Kotzen.*', '28': 'Ich mach|*keine* Fehler.', '29': 'Und das *andere* Bein?', '30': 'Erst mal *eine kleben.*'}
CAP.update({'i1': '*Moin.* Montag, elf Uhr.', 'i2': 'Wir wechseln grad|’ne *Glühbirne.*|Im Kosmetiksalon.', '6a': 'Wie lange is’n das|schon *so?*', '7': 'Das linke is|ja ganz *krumm.*', '8c': '’n *Pferd?!*|Hier *drauf?!*', '8e': 'Tja. *Kein Wunder,* ne.', '8a': 'Da is der|*Wurm* drin.', '9': 'Soll ich’s *absägen?*', '10a': 'So. Erst mal|*eine kleben.*', '13': '*Mir* nich.', '30': 'Joa. Erst mal|*eine kleben.*', 'g1': 'Schönen *Tach* noch!', '26': 'Na, der *Junge.*'})
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: 1.35 if i == '16' else rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
shot('birne', .25, ['i1'], .1); shot('dreh', .05, ['i2'], .1); shot('schnell', .05, ['i3'], .5); shot('schlecht', .2, ['i4'], .15); shot('krach', .5, [], 0); shot('unschuld', .7, ['i5'], .2); shot('motto', .1, ['i6'], .35)
shot('wachs', .25, ['1'], .25); shot('ruhig', .3, ['2'], .15); shot('womit', .65, ['3'], .2); shot('beene', .1, ['4'], .15); shot('schau', 1.4, [], 0); shot('oh', .35, ['5'], .25)
shot('hoer', .05, ['6'], .12); shot('lange', .35, ['6a'], .15); shot('hochzeit', .25, ['6b'], .25); shot('krumm', .3, ['7'], .15); shot('reiten', .2, ['8'], .15); shot('ding', .35, ['8c'], .2); shot('dreimal', .1, ['8d'], .25); shot('wunder', .35, ['8e'], .25); shot('wurm', .3, ['8a'], .2); shot('wat', .1, ['8b'], .2); shot('saege', .4, ['9'], .15); shot('abzieh', .06, ['10'], .1); shot('erst', .35, ['10a'], .25); shot('wickel', 1.5, [], 0)
shot('weh', .15, ['12'], .1); shot('mir', .45, ['13'], .25); shot('drei', .08, ['14'], .1); shot('eins', .35, ['15'], .02); shot('ratsch', .38, [], 0); shot('haus', .05, ['16'], .1)
shot('zwei', .25, ['17'], .1); shot('pferd', .55, ['h1'], .3); shot('meine', .08, ['h2'], .2); shot('bein', .95, ['18'], .35); shot('kipp', 1.25, [], 0); shot('raus', 1.5, [], 0); shot('zieht', .35, ['19'], .35); shot('weg_', 1.5, [], 0); shot('tag', .3, ['g1'], .3); shot('drei_', 1.75, ['20'], .7)
shot('zurueck', .15, ['21'], .15); shot('fertig', .55, ['22'], .35); shot('liege', .1, ['23'], .15); shot('auch', .5, ['24'], .3); shot('werwar', .05, ['25'], .1); shot('derjunge', .3, ['26'], .3); shot('draussen', .35, ['27'], .35); shot('fehler', .3, ['28'], .4)
shot('klopf', 1.0, [], 0); shot('tuer', .9, ['29'], .5); shot('blick', 1.1, [], 0); shot('kleben', .5, ['30'], .5); shot('ab', 1.1, [], 0)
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
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/salon.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
