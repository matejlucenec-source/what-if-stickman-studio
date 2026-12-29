#!/usr/bin/env python3
"""Schorsch, episode 'statik' (Der Statiker): shots cut on the voices. python3 schorsch/make5.py [voice dir] -> schorsch/statik.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/statik_lines.json'))['lines']}
CAP = {'1': "Mein *erster* Tag.|Frau Huber hat ’nen|*Riss* in der Wand.", '2': "Is nur ’n *kleener.*", '3': '*Mahlzeit!*', '4': 'Da sitzt *einer.*', '5': 'Der *wohnt* da.', '6': 'Der guckt immer bei mir|mit *Fernsehen!*', '7': 'Und sie schaltet|immer *um.*', '8': 'Müsste sich das nicht|mal ein *Statiker* angucken?', '9': 'Macht er *ja.*', '10': 'Wo *denn?*', '11': 'Im *Keller.*', '12': '*Tach.*', '13': 'Wie lange stehen Sie|denn schon *hier?*', '14': '*Fünf* Jahre.', '15': 'Er hat mich gefragt,|wo ich mich in|*fünf Jahren* sehe.', '16': 'Warum *gehen* Sie|nicht einfach?', '17': 'Meine *Suppe!*', '18': '*Darum.*', '19': 'Kann man da nicht|einfach *Klebeband* nehmen?', '20': 'Klebeband hält doch|keen *Haus.*', '21': 'Dit hält *Leute.*', '22': 'Sag mal, *Junge …*|Wo siehst *du* dich denn|in fünf Jahren?', '23': 'Schönen *Feierabend!*', '24': 'Herr Schorsch?|Mir juckt die *Nase.*', '25': '*Hält.*', '26': '*Mahlzeit!*'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}; L['26'] = dict(L['3'], id='26'); rep.update({'26': rep['3']} if vd else {})
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
shot('tag', .1, ['1'], .08); shot('kleener', .1, ['2'], .12); shot('riss', .75, ['3'], .35); shot('sitzt', .25, ['4'], .1); shot('wohnt', .1, ['5'], .15); shot('fern', .08, ['6'], .06); shot('um', .08, ['7'], .25)
shot('frage', .1, ['8'], .08); shot('ja', .12, ['9'], .08); shot('denn', .06, ['10'], .06); shot('keller', .2, ['11'], .3); shot('tach', .85, ['12'], .4); shot('lange', .08, ['13'], .08); shot('jahre', .45, ['14'], .3); shot('sehe', .1, ['15'], .1); shot('kreuz', 1.5, [], 0); shot('gehen', .1, ['16'], .1)
shot('probe', 1.35, [], 0); shot('suppe', .25, ['17'], .55); shot('darum', .5, ['18'], .35); shot('band', .1, ['19'], .1); shot('haus', .35, ['20'], .15); shot('leute', .7, ['21'], .4); shot('junge', .25, ['22'], .15); shot('fuss', 1.0, [], 0); shot('blick', 1.5, [], 0); shot('karte', 1.5, [], 0)
shot('feier', .45, ['23'], .45); shot('nase', .3, ['24'], .35); shot('haelt', .55, ['25'], .35); shot('dunkel', .75, ['26'], .6)
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLHKT'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/statik.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
