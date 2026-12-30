#!/usr/bin/env python3
"""Short 'They sealed you in a plane at the gate. The AC just died.'  python3 sealed/episodes/plane.py [voice dir]
Every number comes from plane_sim.json (sealed/sim_plane.py): cabin 101 F after 30 min, 104 F after 40, about 35 litres of sweat an
hour go into the air, first one faints at minute 134, YOU close the shades at 140, at minute 180 29 are out cold (39 with the shades up).
Picture: build3d/plane.html (js/plane.js)."""
import json, os, sys, re
H = os.path.dirname(os.path.abspath(__file__)); sim = json.load(open(H + '/plane_sim.json')); Y = sim['you']
F = lambda c: round(c * 9 / 5 + 32); LOG = sim['log']
SX = [-1.42, -0.97, -0.52, 0.52, 0.97, 1.42]; YS = 11 * 6 + 3
def seat(i): k = YS if i == Y else Y if i == YS else i; return SX[k % 6], -13.2 + (k // 6) * 0.8
FIRST = min(range(len(sim['down'])), key=lambda i: sim['down'][i]); fx, fz = seat(FIRST); yx, yz = seat(Y)
T30, T40, SWEAT = F(LOG[30]['T']), F(LOG[40]['T']), round(LOG[60]['sweat_kg_h']); OUT_END = 200 - sim['awake_end']; OUT_OPEN = 200 - sim['awake_open']
assert (T30, OUT_END, OUT_OPEN) == (101, 29, 39), (T30, OUT_END, OUT_OPEN)      # the script below says these numbers
face = lambda d=.85, x=.08, y=1.33: [[yx - 0.45 - x, 1.38 + (y - 1.33), yz - 0.4 - d * 0.75], [yx + 0.02, 1.2, yz]]
aisle_back = [[0.05, 1.62, 6.5], [-0.3, 1.1, -15]]
top = [[0.4, 9.5, -2.0], [0, 0, -3.4]]
S = lambda say, *shots: (say, shots)
B = [
 S("They sealed you in a plane at the gate. The AC just died.",
   dict(w=.55, cam0=face(.95), cam1=face(.78), fov=46, light=.75, slam=1.05, you=dict(mood='shock', turn=.55, lookX=-.4), tag=1, clear=.9, hud=False),
   dict(w=.45, cam0=[[yx - .25, 1.45, yz - .35], [yx, 1.74, yz - .15]], cam1=[[yx - .18, 1.5, yz - .3], [yx, 1.75, yz - .15]], fov=40, light=.6, ac=.35, acOn=1, pop=["AC OFF", .55, '#ff3b26', .45, 190], clear=1.2, hud=False, cutflash=1)),
 S("Outside, a hundred and fourteen degrees. Two hundred people.",
   dict(w=.5, out=1, cam0=[[24, 1.8, -36], [0, 3.0, -2]], cam1=[[20, 2.4, -32], [0, 3.0, -2]], fov=44, shimmer=1, m0=1, m1=3),
   dict(w=.5, cut=1, cam0=[[0.6, 12.5, 2], [0, 0, -1]], cam1=top, fov=48, light=.8, m0=3, m1=5, you=dict(mood='calm'), tag=1, cutflash=1)),
 S(f"Thirty minutes in: a hundred and one.",
   dict(w=1, cam0=aisle_back, cam1=[[0.05, 1.55, 3.0], [-0.2, 1.05, -15]], fov=50, light=.62, m0=5, m1=30, pow=.7, steam=[0, .35], clear=1.0)),
 S("But you've got water. You're fine, right?",
   dict(w=1, cam0=face(.9, .2, 1.38), cam1=face(.72, .12, 1.34), fov=46, light=.6, m0=31, m1=36, you=dict(mood='happy', arms='drink', bottle=1, wet=.3, turn=.45), clear=.9, tag=1)),
 S(f"Wrong. Two hundred people sweat thirty-five liters an hour into this air.",
   dict(w=.45, cam0=face(.8, .1, 1.33), cam1=face(.7, .08, 1.32), fov=46, light=.55, m0=37, m1=40, you=dict(mood='shock', wet=.45, turn=.45), clear=.9, cutflash=1),
   dict(w=.55, cut=1, cam0=top, cam1=[[0.3, 7.5, 0.5], [0, 0, -3]], fov=50, light=.55, m0=40, m1=60, steam=[.4, 1], pop=["35 L / HOUR", .25, '#ffc21a', .5, 170])),
 S("Your shirt is soaked. Bad sign. Sweat only cools you when it dries.",
   dict(w=1, cam0=face(.75, .1, 1.3), cam1=face(.6, .06, 1.28), fov=46, light=.5, m0=60, m1=75, you=dict(mood='sick', wet=1, drops=1, turn=.4), clear=.9, dizzy=.4, dark=.4, steam=.5)),
 S("Hour two. The first one goes limp.",
   dict(w=1, cam0=[[0.0, 1.55, fz - 1.9], [fx, 1.0, fz]], cam1=[[0.0, 1.5, fz - 1.4], [fx, .95, fz]], fov=48, light=.45, m0=120, m1=134.9, drop=FIRST, dropAt=.9, clear=1.1, dark=.5, steam=.5)),
 S("Then you see it. Every shade is open.",
   dict(w=.4, cam0=face(.7, .1, 1.3), cam1=face(.62, .06, 1.29), fov=46, light=.45, m0=136, m1=137, you=dict(mood='shock', wet=1, turn=.45, side=.2), clear=.9, dark=.3),
   dict(w=.6, cam0=[[-1.6, 1.42, yz + 2.2], [-1.92, 1.3, yz - 4]], cam1=[[-1.6, 1.42, yz + 1.5], [-1.92, 1.3, yz - 4]], fov=50, light=.45, m0=137, m1=139, clear=1.3, beam=.35, steam=.4, cutflash=1)),
 S("You slam yours down. Then the whole plane does.",
   dict(w=1, cam0=[[-1.6, 1.42, yz + 1.5], [-1.92, 1.3, yz - 4]], cam1=[[-1.3, 1.55, yz + 2.8], [-1.7, 1.2, yz - 6]], fov=52, light=.45, m0=140, m1=141, shadesAt=.15, wave=.055, clear=1.3, beam=.35)),
 S(f"Hour three. The door opens. Twenty-nine are out cold.",
   dict(w=.55, cam0=[[0.15, 1.62, -11.8], [-1.6, 1.05, -15.3]], cam1=[[0.15, 1.6, -12.8], [-1.6, 1.05, -15.3]], fov=50, light=[.45, .8], m0=178, m1=180, down=1, open=.9, fresh=1, clear=1.0),
   dict(w=.45, cut=1, cam0=[[0.4, 8.5, -1], [0, 0, -3.2]], cam1=[[0.2, 11, 0], [0, 0, -2.6]], fov=50, light=.8, m0=180, m1=180, down=1, fresh=1, pop=[f"{OUT_END} OUT COLD", .3, '#ff3b26', .5, 170], cutflash=1)),
 S("Shades up? Thirty-nine.",
   dict(w=1, cut=1, cam0=[[0.2, 11, 0], [0, 0, -2.6]], cam1=[[0.3, 9, -1], [0, 0, -3.2]], fov=50, light=.8, m0=180, m1=180, openSim=1, pop=[f"{OUT_OPEN}", .35, '#ff3b26', .5, 260])),
 S("Las Vegas, twenty twenty-three. It started exactly like this.",
   dict(w=.45, out=1, cam0=[[26, 4.0, -30], [0, 3.0, 0]], cam1=[[23, 4.2, -27], [0, 3.0, 0]], fov=44, shimmer=1, m0=0, m1=0, pop=["LAS VEGAS 2023", .2, '#fff', .45, 150], hud=False),
   dict(w=.55, cam0=face(1.05), cam1=face(.95), fov=46, light=.75, opened=1, you=dict(mood='shock', turn=.55, lookX=-.4), clear=.9, hud=False, cutflash=1))]
v = sys.argv[1] if len(sys.argv) > 1 else None
ep = dict(slug='plane', format='short', fps=30, tail=.5, langs=['en'], sim=dict(sim, you=Y), beats=[], shots=[], caps=[]); t = .12
for i, (say, shots) in enumerate(B):
    if v: ws = json.load(open(f'{v}/voice/en/v{i}.json')); d = ws['dur'] + (.12 if i < len(B) - 1 else .5)
    else: d = len(say.split()) / 2.9 + .35
    ep['beats'].append(dict(at=round(t, 3), text=dict(en=say))); x = t - .06 if i else 0; tot = t + d - .06 - x
    for q in shots: q = dict(q); w = q.pop('w') * tot; ep['shots'].append(dict(q, t0=round(x, 3), t1=round(x + w, 3), beat=i)); x += w
    if v:
        W = ws['words']; g = []
        for j, (a, b, word) in enumerate(W):
            g.append(dict(s=re.sub(r'[.,:?!]', '', word.upper()), a=round(t + a, 3))); left = next((k for k in range(j, len(W)) if re.search(r'[.,!?:]$', W[k][2])), len(W) - 1) - j
            if len(g) == 3 or (len(g) == 2 and left == 2) or left == 0: ep['caps'].append(dict(t0=g[0]['a'], t1=round(t + (W[j + 1][0] if j + 1 < len(W) else b + .1), 3), w=g)); g = []
    t += d
ep['video_seconds'] = round(t, 2); ep['shots'][-1]['t1'] = ep['video_seconds']; out = v + '/sealed.json' if v else H + '/plane.json'
json.dump(ep, open(out, 'w'), indent=1); print(out, ep['video_seconds'], len(ep['shots']), 'shots', sum(len(s.split()) for s, _ in B), 'words', 'first faint', FIRST, (fx, fz))
