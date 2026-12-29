"""Sound + encode for beene.json: python3 schorsch/mix6.py <voice dir> <frames dir> <out.mp4>. All effects are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/beene.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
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
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{ep['files'][l['id']]}", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6)
    if l['id'] == '16':       # the scream: held longer, heard from outside, with the echo of the street
        g = 5; w = 2400; k = np.hanning(w); o = np.zeros(int(1.75 * SR) + w); W_ = np.zeros_like(o)
        for i in range(0, len(o) - w, w // 4): j = int(i / (len(o) - w) * (len(x) - w)); o[i:i + w] += x[j:j + w] * k; W_[i:i + w] += k
        x = f(o / np.maximum(W_, .3), 250, 5200); x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); y = np.zeros(len(x) + SR); [y.__setitem__(slice(int(d * SR), int(d * SR) + len(x)), y[int(d * SR):int(d * SR) + len(x)] + q * x) for d, q in ((0, 1), (.13, .32), (.27, .2), (.45, .12))]; x = y
    put(vo, x * {'5': .12, '16': .17}.get(l['id'], .14), l['t0'])

def room(a, z, lo, hi, g): put(fx, f(N(z - a), lo, hi), a, g)
def knock(d=.09, a=900, b=300): return thump(d, a, b) + .4 * f(N(d), 600, 5000) * np.exp(-t_(d) * 60)
def groan(d, q=70, g=1.): t = t_(d); w = np.cumsum(q + 16 * np.sin(2 * np.pi * 1.7 * t) + 9 * np.sin(2 * np.pi * 5.3 * t)) / SR; return g * f(np.sign(np.sin(2 * np.pi * w)) * (.5 + .5 * np.sin(2 * np.pi * 23 * t)), 90, 900) * np.sin(np.pi * t / d) ** .6
def rumble(d): t = t_(d); return f(N(d), 28, 170) * np.minimum(1, t * 5) * np.minimum(1, (d - t) * 4)
def rubble(d, n): x = np.zeros(int((d + .3) * SR)); [x.__setitem__(slice(i, i + 2400), x[i:i + 2400] + f(N(.05), 700, 6000) * np.exp(-t_(.05) * 90) * R.uniform(.2, 1)) for i in R.integers(0, int(d * SR), n)]; return x

T0 = lambda k: s[k]['t0']; T1 = lambda k: s[k]['t1']
def sal(a, z): room(a, z, 70, 380, .008)
def street(a, z): room(a, z, 60, 700, .02); [put(fx, f(N(1.6), 120, 900) * np.sin(np.pi * t_(1.6) / 1.6) ** 2, q, .035) for q in np.arange(a + .2, z - .6, 1.9)]
sal(0, T0('haus')); sal(T0('zwei'), T0('patsch')); street(T0('haus'), T1('haus')); street(T0('patsch'), T)
# spa music of the salon: soft slow bells. It stops dead at the first look at the leg, comes back while he works, stops for good at "Eins."
def spa(a, z):
    q = [523.3, 659.3, 784, 1046.5, 880, 659.3, 587.3, 784]; i = 0; x = a
    while x < z - .1: put(mu, note(q[i % 8] , 1.3, 2.6) * .6, x, .085); (i % 4 == 0) and put(mu, note(q[0] / (2 if i % 8 else 4) * (1 if i % 8 else 1.0), 2.2, 1.4), x, .13); x += .42; i += 1
spa(0, T0('schau')); spa(T0('abzieh'), T0('griff'))
for a, z in ((0, T0('schau')), (T0('abzieh'), T0('griff'))): mu[int((z - .02) * SR):int((z + 1.6) * SR)] = 0
def squeak(q=900, d=.16): t = t_(d); return np.sin(2 * np.pi * np.cumsum(q + 260 * np.sin(np.pi * t / d)) / SR) * np.sin(np.pi * t / d)
c0 = T0('schau'); [put(fx, squeak(820 + 130 * (i % 2)), c0 + .1 + i * .34, .07) for i in range(4)]; put(mu, note(65.4, 1.6, 2.2) + .6 * note(69.3, 1.6, 2.2), c0 + .55, .26)
[put(fx, knock(.05, 700, 400), T0('krumm') + q, .28) for q in (.06, .2)]
w0 = T0('saege'); t = t_(.8); put(fx, np.sin(2 * np.pi * np.cumsum(620 + 90 * np.sin(2 * np.pi * 6 * t) + 160 * t) / SR) * np.exp(-t * 4), w0 + .02, .12)          # the wobbling blade
r0 = T0('rolle'); put(fx, rip(.4), r0 + .33, .9)
k0 = T0('wickel'); [put(fx, rip(.2), k0 + .03 + i * .29, .6) for i in range(6)]; [put(fx, knock(.05, 380, 190), k0 + .2 + i * .29, .3) for i in range(6)]
g0 = T0('griff'); t = t_(.5); put(fx, f(N(.5), 1500, 5200) * (.3 + .7 * t / .5) * (np.sin(2 * np.pi * 34 * t) > .2), g0 + .04, .16)
e0 = T0('ratsch'); x = rip(.52); put(fx, x, e0 - .02, 1.15); put(fx, thump(.3, 260, 70), e0 + .02, 1.1)
h0 = T0('haus'); t = t_(1.3); fl = f(N(1.3), 500, 3200) * (np.sin(2 * np.pi * 15 * t) > .1) * np.exp(-t * 1.6); put(fx, fl, h0 + .15, .2)
def alarm(d): t = t_(d); return f(np.sign(np.sin(2 * np.pi * np.where((t * 4) % 1 < .5, 760, 560) * t)), 300, 2600)
put(fx, alarm(1.5), h0 + .38, .075); put(fx, squeak(1500, .1) * 0, h0, 0)
def dog(): t = t_(.13); return f(np.sign(np.sin(2 * np.pi * np.cumsum(420 - 900 * t) / SR)) + N(.13)[:len(t)] * .5, 250, 2200) * np.sin(np.pi * t / .13)
[put(fx, dog(), h0 + q, .1) for q in (.95, 1.15, 1.5)]
m0 = T0('merkt'); put(mu, note(73.4, 1.8, 1.8) + .6 * note(77.8, 1.8, 1.8), m0 + .85, .22); t = t_(.09); put(fx, f(N(.09), 300, 2500) * np.exp(-t * 50), m0 + .62, .3)
p0 = T0('patsch'); put(fx, f(N(.16), 500, 7500) * np.exp(-t_(.16) * 34), p0 + .4, 2.1); put(fx, thump(.14, 420, 150), p0 + .4, 1.7); [put(fx, f(N(.1), 500, 4000) * np.exp(-t_(.1) * 40), p0 + .4 + d, q) for d, q in ((.14, .5), (.29, .25))]; put(fx, fl, p0 + .48, .2); put(fx, squeak(480, .4), p0 + .5, .1); put(fx, thump(.3, 200, 90), p0 + .68, .6); put(fx, alarm(.75), p0 + .72, .05)
put(fx, rip(.45), T0('ab') + .06, 1.0); put(fx, knock(.08, 420, 180), T0('kleben') + .2, .6)
z0 = T0('ende'); [put(mu, note(q, .5, 7), z0 + .1 + i * .16, g) for i, (q, g) in enumerate(((261.6, .16), (329.6, .16), (392, .16), (523.3, .26)))]; put(mu, note(130.8, .9, 4), z0 + .58, .3); put(fx, squeak(420, .3), z0 + .95, .05)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1 - .62 * np.clip(E / .04, 0, 1); m = (vo * 1.5 + mu * du * .5 + fx * du * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'music', lv(mu * du * .5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
