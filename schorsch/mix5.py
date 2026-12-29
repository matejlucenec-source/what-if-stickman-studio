"""Sound + encode for statik.json: python3 schorsch/mix5.py <voice dir> <frames dir> <out.mp4>. All effects are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/statik.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
def f(x, lo=None, hi=None):
    if lo: x = sosfilt(butter(2, lo, 'hp', fs=SR, output='sos'), x)
    return sosfilt(butter(2, hi, 'lp', fs=SR, output='sos'), x) if hi else x
t_ = lambda d: np.arange(int(d * SR)) / SR; N = lambda d: R.standard_normal(int(d * SR))
def put(b, x, at, g=1.): a = max(0, int(at * SR)); m = min(len(x), len(b) - a); b[a:a + m] += g * x[:m]
def note(q, d, k=6): t = t_(d); return sum(np.sin(2 * np.pi * q * h * t) / h ** 1.3 for h in (1, 2, 3, 4)) * np.minimum(1, t * 60) * np.exp(-t * k)
def rip(d=.42): t = t_(d); return f(N(d), 900, 7500) * (.45 + .55 * (np.sin(2 * np.pi * (70 + 160 * t / d) * t) > 0)) * np.minimum(1, t * 50) * np.minimum(1, (d - t) * 30)
def thump(d=.5, a=120, b=42): t = t_(d); return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-t * 18)) / SR) * np.exp(-t * 7)
for l in ep['lines']:
    if l['id'] not in ep['files']: continue
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{ep['files'][l['id']]}", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); put(vo, x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6) * {'26': .05, '9': .13}.get(l['id'], .14), l['t0'])

C0 = s['tach']['t0']; K0 = s['karte']['t0']
def room(a, z, lo, hi, g): put(fx, f(N(z - a), lo, hi), a, g)
def knock(d=.09, a=900, b=300): return thump(d, a, b) + .4 * f(N(d), 600, 5000) * np.exp(-t_(d) * 60)
def groan(d, q=70, g=1.): t = t_(d); w = np.cumsum(q + 16 * np.sin(2 * np.pi * 1.7 * t) + 9 * np.sin(2 * np.pi * 5.3 * t)) / SR; return g * f(np.sign(np.sin(2 * np.pi * w)) * (.5 + .5 * np.sin(2 * np.pi * 23 * t)), 90, 900) * np.sin(np.pi * t / d) ** .6
def rumble(d): t = t_(d); return f(N(d), 28, 170) * np.minimum(1, t * 5) * np.minimum(1, (d - t) * 4)
def rubble(d, n): x = np.zeros(int((d + .3) * SR)); [x.__setitem__(slice(i, i + 2400), x[i:i + 2400] + f(N(.05), 700, 6000) * np.exp(-t_(.05) * 90) * R.uniform(.2, 1)) for i in R.integers(0, int(d * SR), n)]; return x
# flat: a clock, the television next to us, street far away. cellar: hum, drops, the slab working
room(0, C0, 90, 500, .012); [put(fx, thump(.03, 2600, 1500), a, .05) for a in np.arange(.3, C0, .5)]
t = t_(C0); put(fx, f(N(C0)[:len(t)], 350, 1700) * np.clip(np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * .83 * t + 1) + .25, 0, 1), 0, .02)
def cel(a, z): t = t_(z - a); put(fx, .5 * np.sin(2 * np.pi * 50 * t) + .3 * np.sin(2 * np.pi * 100 * t), a, .02); room(a, z, 60, 260, .03); [put(fx, thump(.12, 1500, 800) * np.exp(-t_(.12) * 20), q, .05) for q in np.arange(a + .7, z, 2.3)]
S0, S1 = s['suppe']['t0'], s['suppe']['t1']; cel(C0, S0); cel(S1, K0); cel(s['feier']['t0'], s['dunkel']['t0'])
put(fx, knock(.1, 500, 200), .02, .35)
r0 = s['riss']['t0']; put(mu, note(55, 1.6, 2.2) + .7 * note(58.3, 1.6, 2.2), r0, .3); [put(fx, thump(.05, 2900, 2300), r0 + q, .1) for q in (.22, .5)]
put(mu, note(49, 1.6, 2) + .6 * note(73.4, 1.6, 2), C0, .3); put(fx, groan(1.0), C0 + .1, .1); put(fx, groan(.8, 60), s['jahre']['t0'] + .1, .07)
k0 = s['kreuz']['t0']; put(mu, note(110, .5, 5), k0 + .25, .1); put(mu, note(98, .5, 5), k0 + .55, .1); put(mu, note(73.4, 1.2, 3), k0 + .92, .26)
p0 = s['probe']['t0']; put(fx, groan(1.2, 85), p0 + .3, .26); put(fx, rumble(s['darum']['t0'] + .3 - p0 - .5), p0 + .5, .9); put(fx, rubble(.9, 60), p0 + .55, .22)
t = t_(.5); put(fx, f(N(.5), 500, 3000) * np.sin(np.pi * t / .5), S0 + .08, .2); put(fx, thump(.3, 240, 90), S0 + .56, .8)
for a, q in ((.62, 2100), (.66, 2900), (.71, 3700), (.8, 2500)): t = t_(.35); put(fx, np.sin(2 * np.pi * q * t) * np.exp(-t * 16), S0 + a, .09)
put(fx, f(N(.3), 900, 7000) * np.exp(-t_(.3) * 16), S0 + .62, .35); d0 = s['darum']['t0']; put(fx, thump(.5, 130, 45), d0 + .08, 1.0); put(fx, rubble(.3, 14), d0 + .15, .2)
q0 = s['leute']['t0']; [put(fx, rip(.13), q0 + .02 + i * .13, .7) for i in range(4)]; [put(fx, knock(.06, 420, 200), q0 + .15 + i * .13, .3) for i in range(4)]
j0 = s['junge']['t1']; put(fx, rip(.34), j0 - .42, .55); f0 = s['fuss']['t0']; put(fx, rip(.12), f0, .7); put(fx, knock(.1, 300, 120), f0 + .13, .9); put(mu, note(73.4, 1.4, 2.6) + .7 * note(77.8, 1.4, 2.6), s['blick']['t0'] + .55, .3)
h0 = s['feier']['t0']; [put(fx, knock(.07, 260, 130), h0 + i * .45, .3) for i in range(5)]; put(fx, groan(.9, 75), h0 + .2, .12); put(fx, groan(.9, 80), s['nase']['t0'] + .4, .12); put(fx, rubble(.6, 12), s['nase']['t0'] + .3, .12)
e0 = s['haelt']['t0']; put(fx, thump(.03, 2400, 900) + f(N(.03), 2000, 9000) * .5, e0 + s['haelt']['l25'] + .55, .5)
put(fx, thump(.05, 2900, 2300), s['dunkel']['t0'] + .5, .06)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1 - .62 * np.clip(E / .04, 0, 1); m = (vo * 1.5 + mu * du * .5 + fx * du * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'music', lv(mu * du * .5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
