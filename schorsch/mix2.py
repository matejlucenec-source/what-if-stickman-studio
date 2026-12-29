"""Sound + encode for pruef.json: python3 schorsch/mix2.py <voice dir> <frames dir> <out.mp4>. All effects and the little tuba tune are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/pruef.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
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
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{ep['files'][l['id']]}", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); put(vo, x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6) * (.12 if l['id'] == '10' else .14), l['t0'])
F0, P0 = s['fahrt']['t0'], s['foto']['t0']; tt = t_(F0)          # the hall: neon hum, far compressor, a drip. No music: the silence is the joke
put(fx, (.5 * np.sin(2 * np.pi * 100 * tt) + .3 * np.sin(2 * np.pi * 200 * tt) + .12 * np.sin(2 * np.pi * 400 * tt)) * (.85 + .15 * np.sin(2 * np.pi * .7 * tt)) + .5 * f(N(F0)[:len(tt)], 80, 420), 0, .028)
def drip(): t = t_(.16); return np.sin(2 * np.pi * np.cumsum(900 + 900 * np.exp(-t * 30)) / SR) * np.exp(-t * 34)
[put(fx, drip(), a, .1) for a in (.25, 1.95, 3.0, 5.9, s['denk']['t0'] + .55, s['denk']['t0'] + 1.2, s['brems']['t0'] + .1, s['hoit']['t0'] + .05)]
put(fx, thump(.7, 150, 40), 0, .8); put(fx, rip(.3), 0, .4)
[put(fx, thump(.05, 1400, 700) * .6, s['denk']['t0'] + a, .25) for a in (.35, .75, 1.15)]; put(mu, note(1046.5, .9, 5), s['denk']['t0'] + s['denk']['l4'] - .16, .16)      # idea: ping
d0 = s['dackel']['t0']; off = s['dackel']['off']
for k in range(3): t = t_(.13); q = 1500 + 350 * np.sin(np.pi * t / .13) * (1 if k % 2 else -1); put(fx, np.sin(2 * np.pi * np.cumsum(q) / SR) * np.sin(np.pi * t / .13), d0 + .12 + k * .35, .13)          # squeaky neck
put(fx, thump(.05, 2200, 900), d0 + off, .5); put(fx, thump(.3, 260, 110), d0 + off + .24, 1.1); [put(fx, thump(.12, 300, 150), d0 + off + a, g) for a, g in ((.42, .5), (.55, .3), (.64, .18))]; put(mu, note(130.8, 1.1, 3.5), d0 + off + .3, .32)
h0 = s['schieb']['t0']
for a in (.25, .55, .85): t = t_(.26); put(fx, f(N(.26), 250, 1500) * np.sin(np.pi * t / .26), h0 + a, .22); put(fx, f(np.sign(np.sin(2 * np.pi * np.cumsum(170 + 60 * np.sin(2 * np.pi * 9 * t)) / SR)), 200, 1200) * np.sin(np.pi * t / .26), h0 + a, .06)
put(fx, thump(.18, 280, 110), h0 + .1, .5); [put(fx, rip(.14) * .8, h0 + 1.4 + k * .29, .5) for k in range(4)]; [put(fx, thump(.12, 520, 300), h0 + 1.52 + k * .29, .3) for k in range(4)]
t = t_(.5); put(fx, f(N(.5), 1800, 7000) * np.sin(np.pi * t / .5) ** 2, s['hoit']['t0'] + s['hoit']['l9'] - .02 + .0, .0)
# the road: engine of tape, wind, oompah at full speed; the radar cuts it all off
L = P0 - F0; t = t_(L); en = f(np.sign(np.sin(2 * np.pi * np.cumsum(62 + 5 * np.sin(2 * np.pi * .9 * t)) / SR)) + .6 * np.sign(np.sin(2 * np.pi * 93 * t)), 40, 700); put(fx, en, F0, .13); put(fx, f(N(L)[:len(t)], 300, 2600) * (.7 + .3 * np.sin(2 * np.pi * 1.35 * t)), F0, .13); put(fx, thump(.5, 170, 45), F0, .9); [put(fx, thump(.09, 160, 70), a, .35) for a in np.arange(F0 + .1, P0, .245)]
b = .2; k = 0; x = F0; bass = [87.3, 65.4, 87.3, 65.4, 98, 65.4, 87.3, 65.4]; mel = [698.5, 698.5, 880, 1046.5, 880, 698.5, 784, 659.3, 784, 932.3, 784, 659.3, 698.5, 880, 698.5, 523.3]
while x < P0 - .05:
    if k % 2 == 0: put(mu, note(bass[k // 2 % 8], .26, 8), x, .42)
    else: [put(mu, note(q, .12, 18), x, .07) for q in ((349.2, 440, 523.3) if k // 2 % 8 < 4 or k // 2 % 8 > 5 else (392, 466.2, 587.3))]
    put(mu, note(mel[k % 16], .2, 9), x, .09); k += 1; x += b
[z.__setitem__(slice(int(P0 * SR), int(P0 * SR) + 3 * SR), 0) for z in (mu, vo)]; fx[int(P0 * SR):] = 0
t = t_(.5); put(fx, f(N(.5), 2500, 12000) * np.exp(-t * 26), P0, .9); q = t_(.9); put(fx, np.sin(2 * np.pi * (2200 + 5200 * q) * q) * np.exp(-q * 5), P0 + .05, .09); put(fx, thump(.12, 900, 300), P0 + .02, .7)
put(fx, thump(.5, 210, 60), P0 + .95, 1.5); put(fx, f(N(.12), 300, 3000) * np.exp(-t_(.12) * 40), P0 + .95, .8); [put(mu, note(q, .8, 4), P0 + 1.45 + i * .1, .2) for i, q in enumerate((349.2, 440, 523.3, 698.5))]; put(mu, note(87.3, .7, 4), P0 + 1.75, .4)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1 - .62 * np.clip(E / .04, 0, 1); m = (vo * 1.5 + mu * du * .5 + fx * du * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'music', lv(mu * du * .5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
