#!/usr/bin/env python3
"""They Sealed the Door, plane v2 (realistic Blender look): shot list timed on the recorded voice.
python3 sealed/episodes/plane2.py sealed/voice/plane2   -> sealed/voice/plane2/sealed.json  (render: sealed/blender/render_plane.py)
Numbers from plane_sim.json (sealed/sim_plane.py): +1 F a minute for the first 20 min, ~35 l sweat/h, 108 F / heat index 142 F,
first faint at 2:14, 29 out cold at 3:00 with the shades down (39 with the shades up)."""
import json, os, sys, re
H = os.path.dirname(os.path.abspath(__file__)); sim = json.load(open(H + '/plane_sim.json')); Y = sim['you']
assert (200 - sim['awake_end'], 200 - sim['awake_open']) == (29, 39)
SX = [-1.42, -.96, -.5, .5, .96, 1.42]; ROWS = [-13.6 + r * .8 for r in range(34)]; SEATS = [(x, y) for y in ROWS for x in SX]; HERO = (SX[3], ROWS[14])
others = [i for i in range(len(sim['down'])) if i != Y]; seat_of = {}; k = 0
for s in SEATS:
    if s == HERO: continue
    if k < len(others): seat_of[others[k]] = s; k += 1
FIRST = min(others, key=lambda i: sim['down'][i]); fx, fy = seat_of[FIRST]
# the first one to faint should be in view next to the aisle: swap him with an aisle passenger near YOU if needed
Hy = HERO[1]
face = lambda d=1.0, z=.02, x=-.62: [{'rel': [x * d, -1.05 * d, z]}, {'rel': [0, 0, .04]}]
wide = [[.05, -16.0, 1.62], [0, -2, 1.0]]; wide2 = [[.05, -15.0, 1.58], [0, -2, 1.0]]
sun0 = [[-1.25, Hy - 3.4, 1.35], [-.7, Hy + 4, 1.15]]; sun1 = [[-1.2, Hy - 2.2, 1.38], [-.7, Hy + 4, 1.15]]
win0 = [[-1.25, Hy - .2, 1.36], [-1.92, Hy - 1.0, 1.3]]; win1 = [[-1.4, Hy - .5, 1.34], [-1.92, Hy - 1.0, 1.3]]
fa0 = [[0.0, fy - 2.0, 1.55], [fx, fy, 1.0]]; fa1 = [[0.0, fy - 1.4, 1.5], [fx, fy, .95]]
dr0 = [[.25, -9.5, 1.6], [-.95, -16.9, 1.0]]; dr1 = [[.2, -11.5, 1.55], [-.95, -16.9, 1.0]]
S = lambda say, *shots: (say, shots)
B = [
 S("The AC just died. You're stuck in this plane for three hours.",
   dict(w=.55, cam0=face(1.1), cam1=face(.85), lens=42, dof=1.8, acOn=1, ac=1.25, you=dict(shock=1, shockAt=1.2, turn=12), m0=0, m1=0, hud=False),
   dict(w=.45, cam0=wide, cam1=wide2, lens=24, m0=0, m1=1, pop=["3 HOURS", .4, '#ffc21a'])),
 S("A hundred and fourteen degrees outside. Two hundred people inside.",
   dict(w=.5, cam0=win0, cam1=win1, lens=28, m0=1, m1=2, pop=["114°F", .3, '#ff3b26'], temp_out=1, expo=-1.3),
   dict(w=.5, cam0=[[.05, -16.2, 1.7], [0, -2, .95]], cam1=wide, lens=22, m0=2, m1=5)),
 S("Every minute, the cabin gets one degree hotter.",
   dict(w=1, cam0=sun0, cam1=sun1, lens=30, m0=5, m1=20, pop=["+1° / MIN", .8, '#ffc21a'])),
 S("You've got water. You'll be fine. Right?",
   dict(w=1, cam0=face(1.0, .03), cam1=face(.82, .03), lens=42, dof=1.8, m0=20, m1=30, you=dict(shock=.15, turn=22), expo=.3)),
 S("Wrong. Two hundred people sweat thirty-five liters an hour into this air.",
   dict(w=1, cam0=wide2, cam1=[[.05, -13.5, 1.5], [0, -2, 1.05]], lens=24, m0=30, m1=60, shake=1, shakeAt=.1, pop=["35 L / HOUR", 1.4, '#ffc21a'])),
 S("The air can't take your sweat anymore. It's one hundred eight in here. Your body feels one hundred forty-two.",
   dict(w=.5, cam0=face(.8, .03, -.5), cam1=face(.62, .03, -.45), lens=50, dof=1.6, m0=60, m1=90, you=dict(shock=.35, turn=8, swing=4), expo=.3),
   dict(w=.5, cam0=sun1, cam1=[[-1.1, Hy - 1.4, 1.4], [-.6, Hy + 4, 1.15]], lens=30, m0=90, m1=110, pop=["FEELS 142°F", .9, '#ff3b26'])),
 S("Hour two. The first one goes limp.",
   dict(w=1, cam0=fa0, cam1=fa1, lens=34, dof=2.4, m0=128, m1=133.9, drop=FIRST, dropAt=.8)),
 S("You close every window shade. It keeps ten more people awake.",
   dict(w=1, cam0=sun0, cam1=[[-1.0, Hy - 4.2, 1.45], [-.6, Hy + 4, 1.1]], lens=28, m0=140, m1=141, shadesAt=.25, wave=.07, pop=["+10 AWAKE", 2.6, '#59e36b'])),
 S("Hour three. The door opens. Twenty-nine are out cold.",
   dict(w=.5, cam0=dr0, cam1=dr1, lens=28, m0=178, m1=180, down=1, open=.7, fresh=1),
   dict(w=.5, cam0=[[.05, -16.2, 1.75], [0, -3, .9]], cam1=wide, lens=24, m0=180, m1=180, down=1, opened=1, fresh=1, pop=["29 OUT COLD", .2, '#ff3b26'])),
 S("And the scariest part? There's a rule for how long. There's no rule for how hot.",
   dict(w=1, cam0=face(1.25, .05, -.4), cam1=face(1.05, .03, -.55), lens=36, dof=2.2, m0=180, m1=180, down=1, you=dict(shock=1, hands=1, turn=6), pop=["NO HEAT LIMIT", 2.6, '#ff3b26'], expo=.7))]
v = sys.argv[1] if len(sys.argv) > 1 else None
ep = dict(slug='plane2', format='short', fps=24, tail=.5, langs=['en'], sim=dict(sim, you=Y), beats=[], shots=[], caps=[]); t = .12
for i, (say, shots) in enumerate(B):
    if v: ws = json.load(open(f'{v}/voice/en/v{i}.json')); d = ws['dur'] + (.15 if i < len(B) - 1 else .45)
    else: d = len(say.split()) / 2.9 + .35
    ep['beats'].append(dict(at=round(t, 3), text=dict(en=say))); x = t - .06 if i else 0; tot = t + d - .06 - x
    for q in shots: q = dict(q); w = q.pop('w') * tot; ep['shots'].append(dict(q, t0=round(x, 3), t1=round(x + w, 3), beat=i, mode='in')); x += w
    if v:
        W_ = ws['words']; g = []
        for j, (a, b, word) in enumerate(W_):
            g.append(dict(s=re.sub(r'[.,:?!]', '', word.upper()), a=round(t + a, 3))); left = next((k for k in range(j, len(W_)) if re.search(r'[.,!?:]$', W_[k][2])), len(W_) - 1) - j
            if len(g) == 3 or (len(g) == 2 and left == 2) or left == 0: ep['caps'].append(dict(t0=g[0]['a'], t1=round(t + (W_[j + 1][0] if j + 1 < len(W_) else b + .1), 3), w=g)); g = []
    t += d
ep['video_seconds'] = round(t, 2); ep['shots'][-1]['t1'] = ep['video_seconds']; out = (v or H) + ('/sealed.json' if v else '/plane2_timed.json')
json.dump(ep, open(out, 'w'), indent=1); print(out, ep['video_seconds'], 's', len(ep['shots']), 'shots', round(ep['video_seconds'] * 24), 'frames', 'first faint', FIRST, (fx, fy))
