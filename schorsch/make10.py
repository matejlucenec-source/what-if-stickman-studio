#!/usr/bin/env python3
"""Schorsch, episode 'stelle' (Vorstellungsgespraech): shots cut on the voices. python3 schorsch/make10.py [voice dir] -> schorsch/stelle4.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/stelle4_story.json'))['lines']}
CAP = {'i1': 'Dienstag, *neun Uhr.*|Vorstellungs*gespräch.*', '4c': 'Ick mach|*keene* Fehler.', '4b': 'Dit war der *Junge.*', '1': 'Warum haben Sie Ihre|letzte *Stelle* nich mehr?', '2': 'Die Stelle|is *weg.*', '3': 'Wie, *weg?*', '4': 'Ach.|*Dit* waren Sie.', '5': 'Ham Se Erfahrung|mit *Feuer?*', '6': '*Ja.*', '7': 'Mit dem *Löschen?*', '8': '*Ach so.*', '9': 'Jibt et|*zufriedene* Kunden?', '10': 'Meine *Frau.*', '11': '*Hilde?*|Hält et *noch?*', '12': '*Hält.*', '13': 'Aber *Mutti*|hat Hunger.', '14': 'Ick *muss* ma!', '15': '*Morgen.*', '16': 'Und wo sehen Sie sich|in *fünf Jahren?*', '17': '*Hier.*', '18': '*Stimmt.*', '19': 'Sie haben|die *Stelle.*', '20': 'Die hab ick *schon.*', '21': 'Ick muss *IMMER NOCH!*', '22': 'Erst ma *eene kleben.*'}
CAP.update({'i1': '*Moin.* Dienstag, neun Uhr.|Vorstellungs*gespräch.*', '4c': 'Ich mach|*keine* Fehler.', '4b': 'Das war der *Junge.*', '1': 'Warum haben Sie Ihre|letzte *Stelle* nicht mehr?', '2': 'Die Stelle|is *weg.*', '4': 'Ach.|*Das* waren Sie.', '5': 'Haben Sie Erfahrung|mit *Feuer?*', '9': 'Gibt es|*zufriedene* Kunden?', '10': 'Joa. Meine *Frau.*', '11': '*Hilde?*|Hält es *noch?*', '14': 'Ich *muss* mal!', 'h1': '*Gleich,* Mutti.', '20': 'Die hab ich *schon.*', '21': 'Ich muss *IMMER NOCH!*', '22': 'So. Erst mal|*eine kleben.*'})
CAP.update({'i1': '*Morjen.* Dienstag, neun Uhr.|Vorstellungs*jespräch.*', '4b': 'Dit war der *Junge.*', '4c': 'Ich mach|*keene* Fehler.', '10': 'Na klar.|Frau *Krause.*', '11': 'Frau *Krause?*|Hält dit *noch?*', '12': '*Hält!*', '13': 'Aber der *Postbote*|will nach Hause.', '14': 'Ich hab noch *Pakete.*', '15': '*Morjen.*', '21': 'Ich hab *IMMER NOCH*|Pakete!', '22': 'Jut. Erst ma|*eene kleben.*'})
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
shot('start', .2, ['i1'], .25); shot('frage1', .35, ['1'], .1); shot('weg', .45, ['2'], .2); shot('wieweg', .1, ['3'], .1); shot('fenster', 1.15, [], 0); shot('krater', 1.9, [], 0); shot('ach', .7, ['4'], .2); shot('junge', .15, ['4b', '4c'], .35)
shot('feuer', .5, ['5'], .1); shot('ja', .3, ['6'], .3); shot('loesch', .15, ['7'], .1); shot('achso', 1.6, ['8'], .3); shot('kunden', .45, ['9'], .1); shot('frau', .35, ['10'], .15); shot('ruf', .6, ['11'], .15)
shot('hilde', .8, ['12'], .15); shot('mutti', 1.7, ['13'], .5); shot('mutti2', .5, ['14'], .4); shot('morgen', .5, ['15'], .4); shot('fuenf', .3, ['16'], .15); shot('kreuz', 1.75, [], 0); shot('hier', .55, ['17'], .7); shot('karte', 1.6, [], 0)
shot('spaeter', 1.7, [], 0); shot('stimmt', 1.0, ['18'], .2); shot('stelle', .25, ['19'], .15); shot('unten', .9, [], 0); shot('hab', .3, ['20'], .35); shot('klingel', 1.0, [], 0); shot('schrei', .05, ['21'], .15); shot('kleben', .8, ['22'], .95)
VO = {'i1'}
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SKHMP'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/stelle4.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
