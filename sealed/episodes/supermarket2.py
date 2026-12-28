#!/usr/bin/env python3
"""Short 'You vs 99 strangers in a sealed supermarket'. python3 sealed/episodes/supermarket2.py [voice dir]. Numbers come from supermarket2_sim.json (sim2.py):
party costs 10 h, candles out on day 3, first one down on day 4, 20 standing on day 7 when the hatch opens, 54 alive."""
import json, os, sys, re
H = os.path.dirname(os.path.abspath(__file__)); sim = json.load(open(H + '/supermarket2_sim.json')); Y = sim['you']
S = lambda say, *shots: (say, shots)
top = [[0, 31, 24], [0, 0, -1.2]]
B = [
 S("They just sealed you in a supermarket with ninety-nine strangers.",
   dict(w=.42, mode='front', cam0=[[.25, 1.75, -13.6], [0, 1.6, -11]], cam1=[[.1, 1.72, -13.05], [0, 1.62, -11]], fov=52, light=.5, roof=1, hud=False, gap=.1, slam=1.25, you=dict(at='front', ry=3.1416, mood='shock'), tag=1, out=1),
   dict(w=.58, mode='door', cam0=[[0, 3.1, -5.2], [0, 1.7, -14]], cam1=[[0, 2.9, -4.0], [0, 1.7, -14]], fov=48, light=.8, roof=1, hud=False, gap=1, slam=.01, you=dict(at='front', ry=3.1416))),
 S("But there's food for five months. So you party!",
   dict(w=.55, mode='walk', cam0=[[0, 14, 5], [0, 0, -5]], cam1=[top[0], top[1]], fov=42, day0=.02, day1=.1, light=1, out=1, you=dict(at='aisle', mood='happy'), tag=1),
   dict(w=.45, mode='party', cam0=[[.5, 1.5, 12.0], [0, 1.45, 8]], cam1=[[-.3, 1.75, 11.1], [0, 1.5, 8]], fov=50, day0=.4, day1=.45, light=.22, roof=1, nocake=1, you=dict(at=[0, 9.3], dance=1), tag=1, cutflash=1)),
 S("Bad idea. That party just cost you ten hours of your life.",
   dict(w=1, mode='party', cam0=[[-.3, 1.75, 11.1], [0, 1.6, 9.3]], cam1=[[-.05, 1.72, 10.15], [0, 1.66, 9.3]], fov=50, day0=.45, day1=.5, light=.3, roof=1, nocake=1, stop=.35, you=dict(at=[0, 9.3], dance=1), pop=["-10 HOURS", 1.75])),
 S("Day three. Everyone's head is pounding.",
   dict(w=1, mode='walk', cam0=[[.7, 1.75, 6.3], [0, 1.5, 3]], cam1=[[.25, 1.7, 5.3], [0, 1.58, 3]], fov=48, day0=2.2, day1=2.3, light=.6, roof=1, sick=.75, near=1.6, dizzy=1, roll=.07, dark=.6, you=dict(at='aisle', mood='sick', arms='hold', sick=1, head=.2))),
 S("Then the candles go out. All of them. And there's no wind.",
   dict(w=1, mode='candle', cam0=[[1.95, 1.72, 13.9], [1.65, 1.5, 12.3]], cam1=[[1.62, 1.66, 13.35], [1.65, 1.54, 12.3]], fov=36, near=3, day0=2.4, day1=2.45, light=[.3, .12], roof=1, sick=.6)),
 S("That's when you get it. The doors are airtight!",
   dict(w=.45, mode='walk', cam0=[[.2, 1.7, 5.4], [0, 1.6, 3.6]], cam1=[[.05, 1.68, 4.55], [0, 1.65, 3.6]], fov=44, day0=2.5, day1=2.5, light=.5, roof=1, sick=.6, near=1.9, dark=.5, you=dict(at='aisle', mood='shock'), out=1),
   dict(w=.55, mode='shut', cam0=[[.9, 2.2, -9.4], [0, 1.8, -15]], cam1=[[.25, 1.9, -12.4], [0, 1.8, -15]], fov=44, day0=2.5, day1=2.5, light=.45, roof=1, sick=.6, empty=1, weld=.5, nospark=1, cutflash=1)),
 S("A hundred people are breathing the same air. Over and over.",
   dict(w=1, mode='walk', cam0=[[5, 17, 17], [0, 0, 2]], cam1=[[0, 27, 23], [0, 0, -.5]], fov=42, day0=2.6, day1=2.95, light=.85, sick=.55, gas=[.1, 1], breath=1, air=1, you=dict(at='aisle', mood='sick'), tag=1)),
 S("Day four. The first one drops.",
   dict(w=1, mode='walk', cam0=[[1.0, 1.5, 8.0], [.1, 1.1, 4.2]], cam1=[[.5, .95, 6.7], [.1, .6, 4.2]], fov=50, day0=3.2, day1=3.45, light=.5, roof=1, sick=.75, near=1.6, gas=.2, air=1, dark=.5, drop=next(i for i, d in enumerate(sim['down']) if d == min(sim['down'])), dropAt=1.0)),
 S("Day seven. A hundred became twenty. And you're next.",
   dict(w=.62, mode='walk', cam0=[top[0], top[1]], cam1=[[0, 17, 13], [0, 0, 2.5]], fov=42, day0=3.5, day1=6.0, dayEnd=.92, pow=.8, light=[.75, .5], sick=.75, gas=.65, air=1, you=dict(at='aisle', mood='sick', arms='hold', sick=1), tag=1),
   dict(w=.38, mode='walk', cam0=[[.3, 1.2, 6.2], [0, 1.35, 3.6]], cam1=[[.1, 1.25, 5.3], [0, 1.5, 3.6]], fov=48, day0=6.0, day1=6.0, light=.32, roof=1, sick=.8, gas=.25, air=1, near=1.3, dizzy=.8, dark=.8, roll=.08, you=dict(at='aisle', mood='sick', sick=1, head=.35))),
 S("Then you look up.",
   dict(w=1, mode='walk', cam0=[[.45, .95, 6.0], [0, 1.6, 3.4]], cam1=[[.35, .7, 5.3], [0, 4.4, 2.2]], fov=58, day0=6.0, day1=6.0, light=.2, roof=1, sick=.8, near=1.3, hatch=.55, ladder=1, air=1, dark=.5, you=dict(at='aisle', ry=3.1416, mood='shock', lookUp=.1, sick=1))),
 S("A hatch! You climb. You push.",
   dict(w=1, mode='walk', cam0=[[1.35, 1.2, 4.9], [0, 2.2, 1.7]], cam1=[[1.0, 1.9, 4.2], [0, 4.3, 1.9]], fov=56, day0=6.0, day1=6.0, light=.2, roof=1, sick=.8, near=1.6, hatch=-1, ladder=1, air=1, you=dict(at='ladder', ry=3.1416, arms='climb', y0=.25, y1=2.75, dur=1.5, push=1.6, mood='shock'), lin=1, hand=1)),
 S("Air!",
   dict(w=1, mode='walk', cam0=[[.5, 1.5, 4.6], [0, 4.7, 2.1]], cam1=[[.3, 1.9, 4.0], [0, 5, 2.1]], fov=56, day0=6.0, day1=6.01, light=[.2, .6], roof=1, sick=.6, hatch=-1, open=.06, flash=.38, ladder=1, air=1, near=1.6, you=dict(at='ladder', ry=3.1416, arms='up', y=2.75, mood='happy'))),
 S("Fifty-four of you make it out.",
   dict(w=1, mode='walk', cam0=[[0, 16, 12], [0, 0, 2]], cam1=[top[0], top[1]], fov=42, day0=6.02, day1=6.5, dayEnd=.75, light=[.6, 1.05], gas=[.5, 0], sick=.1, air=1, fresh=1, ladder=1)),
 S("Forty-six don't. And that hatch? It was never locked.",
   dict(w=.35, mode='walk', cam0=[[0, 2.6, 9.6], [0, .6, 2]], cam1=[[0, 2.3, 8.4], [0, .7, 2]], fov=50, day0=6.5, day1=6.55, light=.7, roof=1, opened=1, nocone=1, ladder=1, fresh=1, near=1.6),
   dict(w=.65, mode='walk', cam0=[[.2, 2.2, 3.6], [0, 5, 2.1]], cam1=[[.05, 3.0, 2.8], [0, 5, 2.1]], fov=54, day0=6.55, day1=6.6, light=.4, roof=1, hatch=-1, opened=1, nocone=1, ladder=1, fresh=1, near=3))]
v = sys.argv[1] if len(sys.argv) > 1 else None; te = json.load(open(v + '/episode.json')) if v else None
ep = dict(slug='supermarket2', format='short', fps=30, tail=.5, langs=['en'], sim=sim, beats=[], shots=[], caps=[]); t = .12
for i, (say, shots) in enumerate(B):
    if v: ws = json.load(open(f'{v}/voice/en/v{i}.json')); d = ws['dur'] + (.12 if i < len(B) - 1 else .5)
    else: d = len(say.split()) / 2.9 + .35
    ep['beats'].append(dict(at=round(t, 3), text=dict(en=say))); x = t - .06 if i else 0; tot = t + d - .06 - x
    for q in shots: q = dict(q); w = q.pop('w') * tot; q.setdefault('day0', 0); q.setdefault('day1', 0); ep['shots'].append(dict(q, t0=round(x, 3), t1=round(x + w, 3), beat=i)); x += w
    if v:
        W = ws['words']; g = []
        for j, (a, b, word) in enumerate(W):
            g.append(dict(s=re.sub(r'[.,]', '', word.upper()), a=round(t + a, 3))); left = next((k for k in range(j, len(W)) if re.search(r'[.,!?]$', W[k][2])), len(W) - 1) - j
            if len(g) == 3 or (len(g) == 2 and left == 2) or left == 0: ep['caps'].append(dict(t0=g[0]['a'], t1=round(t + (W[j + 1][0] if j + 1 < len(W) else b + .1), 3), w=g)); g = []
    t += d
ep['video_seconds'] = round(t, 2); ep['shots'][-1]['t1'] = ep['video_seconds']; out = v + '/sealed.json' if v else H + '/supermarket2.json'; json.dump(ep, open(out, 'w'), indent=1); print(out, ep['video_seconds'], len(ep['shots']), 'shots')
