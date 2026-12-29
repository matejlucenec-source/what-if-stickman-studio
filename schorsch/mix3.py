"""Sound + encode for werbung.json: python3 schorsch/mix3.py <voice dir> <frames dir> <out.mp4>. All effects and the little tuba tune are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/werbung.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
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
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{ep['files'][l['id']]}", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); put(vo, x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6) * .14, l['t0'])
def stop(at, d=.3): a = int(at * SR); n_ = int(d * SR); mu[a:a + n_] = 0
def tune(a, z, g=1.):          # own little brass jingle, two chords, cheap on purpose
    b = .235; k = 0; x = a; bass = [116.5, 87.3, 116.5, 87.3, 130.8, 87.3, 116.5, 87.3]; mel = [466.2, 0, 587.3, 466.2, 698.5, 0, 587.3, 0, 523.3, 0, 622.3, 523.3, 784, 698.5, 587.3, 0]; N_ = np.zeros(int((z - a) * SR) + SR)
    while x < z:
        if k % 2 == 0: put(N_, note(bass[k // 2 % 8], .3, 7), x - a, .36)
        else: [put(N_, note(q, .13, 17), x - a, .06) for q in ((349.2, 466.2, 587.3) if k // 2 % 8 not in (4, 5) else (349.2, 440, 622.3))]
        if mel[k % 16]: put(N_, note(mel[k % 16], .3, 7), x - a, .09)
        k += 1; x += b
    put(mu, N_[:int((z - a) * SR)], a, g)
def smash(at, n_=12, sp=.35, g=.5):
    for _ in range(n_): d = abs(R.normal(0, sp)); put(fx, thump(R.uniform(.1, .28), R.uniform(160, 620), R.uniform(60, 170)), at + d, g * R.uniform(.4, 1)); put(fx, f(N(.12), 900, 7000) * np.exp(-t_(.12) * 38), at + d, g * .4 * R.uniform(.3, 1))
tape_ = lambda at, g=.8: (put(fx, rip(.36), at, g), put(fx, thump(.16, 300, 120), at + .37, g * .7))
h = s['hallo']; F = h['l1'] + .15 + (h['t1'] - h['t0'] - h['l1'] - 1.0) * .82; tune(0, F); put(fx, thump(.06, 1500, 600), F, .4); smash(F + .62, 9, .12, .7)
o = s['ois']['t0']; tape_(o + .02, .9); tune(o + .42, s['ehe1']['t0'])
for a, b in (('rohr1', 'rohr2'), ('stui1', 'stui2')): tape_(s[b]['t0'], .9)
e = s['ehe2']['t0']; [put(fx, rip(.2), e + .02 + i * .2, .8) for i in range(3)]; put(fx, thump(.2, 300, 120), e + .62, .6); tune(s['kasten']['t0'], s['band']['t0'] - .02, .8); k = s['band']['t0']; put(fx, thump(.1, 900, 400), k + .05, .5); [put(mu, note(q, 1.4, 2.4), k + .3 + i * .05, .13) for i, q in enumerate((349.2, 466.2, 587.3, 698.5, 932.3))]
w = s['huber']['t0']; W_ = s['huber']['t1'] - w; put(fx, f(N(W_), 150, 900) * (.6 + .4 * np.sin(2 * np.pi * .5 * t_(W_))), w, .1); [put(fx, np.sin(2 * np.pi * np.cumsum(3000 + 1100 * np.sin(2 * np.pi * 13 * t_(.16))) / SR) * np.sin(np.pi * t_(.16) / .16), w + a, .07) for a in (.1, .35, W_ - .3)]; put(fx, thump(.2, 420, 160), w + s['huber']['l9'] + 1.1, .5)
K_ = s['kniesel']; L = K_['t1'] - K_['t0']; tt = t_(L); put(fx, .5 * np.sin(2 * np.pi * 100 * tt) + .3 * np.sin(2 * np.pi * 200 * tt), K_['t0'], .035); t = t_(.5); put(fx, f(np.sign(np.sin(2 * np.pi * np.cumsum(150 + 40 * np.sin(2 * np.pi * 5 * t)) / SR)), 200, 1300) * np.sin(np.pi * t / .5), K_['t0'] + .2, .05); t = t_(.14); put(fx, np.sin(2 * np.pi * np.cumsum(900 + 900 * np.exp(-t * 30)) / SR) * np.exp(-t * 34), K_['t1'] - .4, .12)
G = s['garantie']; tune(G['t0'], G['t0'] + G['l12'] - .95, .8); smash(G['t0'] + G['l12'] - .95 + .28, 34, .28, .9); put(fx, thump(.7, 130, 40), G['t0'] + G['l12'] - .65, 1.1); q = t_(.5); put(fx, np.sin(2 * np.pi * 1700 * q * (1 + .0 * q)) * np.exp(-q * 9), G['t0'] + G['l12'] - .12, .07)
A = s['anruf']; f0 = A['t0'] + A['l14'] - 1.15; tune(A['t0'], f0 - .05, .9); t = t_(.95); put(fx, (np.sin(2 * np.pi * 1180 * t) + .7 * np.sin(2 * np.pi * 1490 * t)) * (np.sin(2 * np.pi * 21 * t) > 0) * np.minimum(1, (.95 - t) * 12), f0, .1)
C_ = s['schild']; c0 = C_['t0']; put(fx, thump(.08, 1900, 800), c0 + .75, .6); t = t_(.8); put(fx, f(np.sign(np.sin(2 * np.pi * np.cumsum(330 + 110 * np.sin(2 * np.pi * 2.1 * t)) / SR)), 300, 2000) * np.exp(-t * 3), c0 + .8, .07); put(fx, thump(.3, 260, 90), c0 + .92, .7); tape_(c0 + 1.42, 1.0); [put(mu, note(q, 1.3, 2.6), c0 + 2.05 + i * .11, .2) for i, q in enumerate((349.2, 466.2, 587.3, 698.5))]; put(mu, note(116.5, 1.2, 3), c0 + 2.38, .42)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1 - .62 * np.clip(E / .04, 0, 1); m = (vo * 1.5 + mu * du * .5 + fx * du * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'music', lv(mu * du * .5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
