#!/usr/bin/env python3
"""30 s sample of THEY SEALED THE DOOR. python3 sealed/episodes/supermarket_sample.py [voiced dir] -> supermarket_sample.json (timed when voiced)"""
import json, os, sys, re
H = os.path.dirname(os.path.abspath(__file__)); sim = json.load(open(H + '/supermarket_sim.json'))
SAY = ["One hundred people. One supermarket. And they sealed the door.",
 "The shelves hold enough food for five months.",
 "So on day one, nobody is worried.",
 "Day three. Everybody has a headache, and nobody knows why.",
 "It's not the food. It's not the water. It's the air!",
 "Every breath they take makes it worse.",
 "Day four, the first one falls. By the end of day six, only thirty-four are still standing.",
 "On day seven, nobody is. Unless somebody looks up."]
SHOT = [
 dict(mode='door', cam0=[[0.6, 3.9, 0.5], [0, 1.6, -13]], cam1=[[0, 2.9, -3.6], [0, 1.7, -14]], fov=46, day0=0, day1=0, light=1, roof=1, hud=False),
 dict(mode='walk', cam0=[[0, 20, 8], [0, 0, -5]], cam1=[[0, 35, 26], [0, 0, -1.2]], fov=42, day0=0, day1=0, light=1),
 dict(mode='walk', cam0=[[0.2, 1.75, 10.6], [0, 1.4, 0]], cam1=[[-0.2, 1.65, 5.2], [0, 1.4, -8]], fov=55, day0=0.3, day1=0.5, light=1, roof=1, lin=1),
 dict(mode='walk', cam0=[[-4.4, 2.5, 9.6], [-3.9, 1.1, 2]], cam1=[[-3.7, 2.2, 7.4], [-4, 1.0, 0]], fov=52, day0=2.3, day1=2.6, light=.55, roof=1, sick=.75, gas=.12, lin=1),
 dict(mode='walk', cam0=[[9, 27, 24], [0, 0, 0]], cam1=[[0, 32, 24], [0, 0, -1.2]], fov=42, day0=2.7, day1=2.95, light=.95, sick=.6, gas=[0, 1], co2=1),
 dict(mode='walk', cam0=[[0.9, 2.3, 10.2], [0, 1.3, 2]], cam1=[[0.1, 2.0, 8.2], [0, 1.4, 0]], fov=50, day0=2.95, day1=3.3, light=.6, roof=1, sick=.5, gas=.3, breath=1, near=1.7, co2=1, lin=1),
 dict(mode='walk', cam0=[[0, 33, 25], [0, 0, -1.2]], cam1=[[0, 23, 15], [0, 0, -.5]], fov=42, day0=3.5, day1=5.999, dayEnd=.93, pow=1.7, light=[.85, .5], sick=.7, gas=.6, co2=1),
 dict(mode='walk', cam0=[[0, 3.0, 9.4], [0, .3, 1.5]], cam1=[[0, 1.1, 5.2], [0, 5.0, 2.0]], fov=50, day0=6.0, day1=7.0, dayEnd=.42, light=.2, roof=1, sick=.8, gas=.25, hatch=2.6, co2=1)]
ep = dict(slug='supermarket_sample', format='short', fps=30, tail=1.6, langs=['en'], sim=sim, beats=[], shots=[]); t = .5
for i, s in enumerate(SAY):
    ep['beats'].append(dict(at=round(t, 2), text=dict(en=s))); d = len(s.split()) / 2.7 + .5; ep['shots'].append(dict(SHOT[i], t0=round(t - .15, 2) if i else 0, t1=round(t + d - .15, 2))); t += d
ep['video_seconds'] = round(t + 1.6, 2); ep['shots'][-1]['t1'] = ep['video_seconds']
if len(sys.argv) > 1:                                   # after voicefirst.py: its times + captions from the word times
    v = sys.argv[1]; te = json.load(open(v + '/episode.json')); ep['beats'] = te['beats']; ep['video_seconds'] = te['video_seconds']; ep['caps'] = []
    for a, b in zip(ep['shots'], te['shots']): a['t0'], a['t1'] = b['t0'], b['t1']
    for i, b in enumerate(ep['beats']):
        ws = json.load(open(f'{v}/voice/en/v{i}.json'))['words']; g = []
        for j, (x, y, w) in enumerate(ws):
            g.append(dict(s=w.upper().replace('.', '').replace(',', ''), a=round(b['at'] + x, 3))); 
            left = next((k for k in range(j, len(ws)) if re.search(r'[.,!?]$', ws[k][2])), len(ws) - 1) - j   # words left in the phrase: never a lonely last word
            if len(g) == 3 or (len(g) == 2 and left == 2) or re.search(r'[.,!?]$', w) or j == len(ws) - 1:
                end = b['at'] + (ws[j + 1][0] if j + 1 < len(ws) else y + .25); ep['caps'].append(dict(t0=g[0]['a'], t1=round(end, 3), w=g)); g = []
    out = v + '/sealed.json'
else: out = H + '/supermarket_sample.json'
json.dump(ep, open(out, 'w'), indent=1); print(out, ep['video_seconds'], [round(s['t0'], 1) for s in ep['shots']])
