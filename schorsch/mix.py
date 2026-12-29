"""Sound + encode: python3 schorsch/mix.py <voice dir> <frames dir> <out.mp4>. All effects and the little tuba tune are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/rohr.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
def f(x, lo=None, hi=None):
    if lo: x = sosfilt(butter(2, lo, 'hp', fs=SR, output='sos'), x)
    return sosfilt(butter(2, hi, 'lp', fs=SR, output='sos'), x) if hi else x
t_ = lambda d: np.arange(int(d * SR)) / SR; N = lambda d: R.standard_normal(int(d * SR))
def put(b, x, at, g=1.): a = max(0, int(at * SR)); m = min(len(x), len(b) - a); b[a:a + m] += g * x[:m]
def note(q, d, k=6): t = t_(d); return sum(np.sin(2 * np.pi * q * h * t) / h ** 1.3 for h in (1, 2, 3, 4)) * np.minimum(1, t * 60) * np.exp(-t * k)
def rip(d=.42): t = t_(d); return f(N(d), 900, 7500) * (.45 + .55 * (np.sin(2 * np.pi * (70 + 160 * t / d) * t) > 0)) * np.minimum(1, t * 50) * np.minimum(1, (d - t) * 30)
def thump(d=.5, a=120, b=42): t = t_(d); return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-t * 18)) / SR) * np.exp(-t * 7)
for l in ep['lines']: v = 'Gacrux' if l['who'] == 'H' else ep['voiceS']; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{l['id']}_{v}.mp3", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); put(vo, x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6) * .14, l['t0'])
w0, w1 = s['wrap']['t0'], s['wrap']['t1']; tt = t_(w1); wa = f(N(w1)[:len(tt)], 350, 6000) * (.8 + .2 * np.sin(2 * np.pi * 5 * tt)); wa *= np.interp(tt, [0, .05, s['burst']['t1'], s['calm']['t0'] + .1, s['hero']['t0'], s['hero']['t0'] + .02, w0, w0 + .02, w1 - .5, w1], [.3, 1, 1, .5, .45, .04, .04, .9, .1, 0]); put(fx, wa, 0, .16); put(fx, thump(.6, 200, 50), 0, .8)
# oompah: runs under the calm part, stops dead at the creak
b = .27; k = 0; x = s['calm']['t0']; bass = [87.3, 65.4, 87.3, 65.4, 98, 65.4, 87.3, 65.4]
while x < s['creak']['t0'] - .05:
    if not s['hero']['t0'] - .1 < x < s['hero']['t0'] + .3:
        if k % 2 == 0: put(mu, note(bass[k // 2 % 8], .3, 7), x, .34)
        else: [put(mu, note(q, .14, 16), x, .07) for q in ((349.2, 440, 523.3) if k // 2 % 4 != 2 else (392, 466.2, 587.3))]
    k += 1; x += b
[put(mu, note(q, 1.5, 2.2), s['hero']['t0'] + .22 + i * .045, .13) for i, q in enumerate((349.2, 440, 523.3, 698.5, 880))]; put(fx, thump(.5), s['hero']['t0'] + .25, .9); put(fx, f(N(.35), 500, 4000) * np.linspace(0, 1, int(.35 * SR)) ** 2, s['hero']['t0'] - .08, .3)
d = (w1 - w0) / 4; [(put(fx, rip(d * .82), w0 + i * d + .02, .75), put(fx, thump(.18, 300, 120), w0 + i * d + d * .84, .55)) for i in range(4)]
[put(fx, thump(.16, 260, 130), s['done']['t0'] + .15 + .175 + i * .7, .5) for i in range(2)]
c = s['creak']['t0']
for a_, g_ in ((.3, .5), (.62, .8), (.9, 1.)): t = t_(.38); q = 190 + 120 * np.sin(2 * np.pi * 2.3 * t) + 40 * np.sin(2 * np.pi * 21 * t); put(fx, f(np.sign(np.sin(2 * np.pi * np.cumsum(q) / SR)), 200, 1500) * np.sin(np.pi * t / .38) ** 1.5, c + a_, .16 * g_)
F = s['fall']['t0']; t = t_(3.2); e = np.interp(t, [0, .25, .7, 1.2, 1.9, 3.2], [.15, .5, 1, .8, .25, 0]); put(fx, (f(N(3.2), 30, 260) * 2.6 + f(N(3.2), 200, 3200) * .55) * e, F, .75); [put(fx, thump(.5, R.uniform(90, 190), R.uniform(35, 60)), F + .3 + abs(R.normal(.5, .4)), R.uniform(.25, .7)) for _ in range(24)]; [put(fx, f(N(.2), 1500, 9000) * np.exp(-t_(.2) * 25), F + .4 + R.uniform(0, 1.2), .3) for _ in range(12)]
r0 = s['ruin']['t0']
for a_ in (.35, .55, .8, r0 * 0 + s['ruin']['say'] + 1.75): t = t_(.16); put(fx, np.sin(2 * np.pi * np.cumsum(3000 + 1100 * np.sin(2 * np.pi * 13 * t)) / SR) * np.sin(np.pi * t / .16), r0 + a_, .1)
t = t_(.5); put(fx, np.sin(2 * np.pi * np.cumsum(np.full(len(t), 1900.) - 900 * t) / SR) * np.exp(-t * 8), r0 + .95, .12)                       # one last tile, ping
D = r0 + s['ruin']['done']; [put(mu, note(q, .9, 4), D + i * .11, .2) for i, q in enumerate((349.2, 440, 523.3, 698.5))]; put(mu, note(87.3, .8, 4), D + .33, .4); put(fx, thump(.25, 240, 90), D, .6)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1 - .62 * np.clip(E / .04, 0, 1); m = (vo * 1.5 + mu * du * .5 + fx * du * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'music', lv(mu * du * .5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
