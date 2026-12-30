"""Sound + encode for beene.json: python3 schorsch/mix10.py <voice dir> <frames dir> <out.mp4>. All effects are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/stelle4.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
def f(x, lo=None, hi=None):
    if lo: x = sosfilt(butter(2, lo, 'hp', fs=SR, output='sos'), x)
    return sosfilt(butter(2, hi, 'lp', fs=SR, output='sos'), x) if hi else x
t_ = lambda d: np.arange(int(d * SR)) / SR; N = lambda d: R.standard_normal(int(d * SR))
def put(b, x, at, g=1.): a = max(0, int(at * SR)); m = min(len(x), len(b) - a); b[a:a + m] += g * x[:m]
def note(q, d, k=6): t = t_(d); return sum(np.sin(2 * np.pi * q * h * t) / h ** 1.3 for h in (1, 2, 3, 4)) * np.minimum(1, t * 60) * np.exp(-t * k)
def rip(d=.42): t = t_(d); return f(N(d), 900, 7500) * (.45 + .55 * (np.sin(2 * np.pi * (70 + 160 * t / d) * t) > 0)) * np.minimum(1, t * 50) * np.minimum(1, (d - t) * 30)
def thump(d=.5, a=120, b=42): t = t_(d); return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-t * 18)) / SR) * np.exp(-t * 7)
# Only what the scene itself would make: voices in their room, recorded tape, slap, wings, cloth. NO music, no jingles, no cartoon noises (owner 2026-12-29 22:52).
S_ = {k[:-4]: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/sfx/{k}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32) for k in os.listdir(H + '/sfx') if k.endswith('.mp3')}; S_ = {k: x / np.abs(x).max() for k, x in S_.items()}
def play(k, at, g, rate=1., d=None): x = S_[k]; x = np.interp(np.arange(0, len(x), rate), np.arange(len(x)), x); x = x[:int(d * SR)] if d else x; put(fx, x, at, g)
def ir(d, lo, hi, seed): r = np.random.default_rng(seed); t = t_(d); x = f(r.standard_normal(len(t)) * np.exp(-t * 6.9 / d), lo, hi); return x / np.sqrt((x ** 2).sum())
ROOM, STREET = ir(.28, 220, 4200, 1), ir(.75, 250, 2600, 2)
wet = lambda x, h, g: np.concatenate([x, np.zeros(len(h) - 1)]) + g * np.convolve(x, h) if len(x) < SR // 2 else np.concatenate([x, np.zeros(len(h) - 1)]) + g * np.fft.irfft(np.fft.rfft(x, len(x) + len(h) - 1) * np.fft.rfft(h, len(x) + len(h) - 1), len(x) + len(h) - 1)
T0 = lambda k: s[k]['t0']; T1 = lambda k: s[k]['t1']; OUT = [(T0('krater'), T1('krater')), (T0('hilde'), T1('mutti2')), (T0('schrei'), T1('schrei'))]
for l in ep['lines']:
    if l['id'] not in ep['files']: continue
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{ep['files'][l['id']]}", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6)
    x = x + (.42 if l['who'] == 'S' else .12) * f(x, 95, 280) + .16 * f(x, 2300, 5200)      # chest and presence, then an even level like a close microphone
    ev = np.sqrt(np.convolve(x ** 2, np.ones(1440) / 1440, 'same')) + 1e-4; x = x * (np.maximum(ev, .35) / 1.0) ** -.42; x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6)
    if any(a <= l['t0'] < b for a, b in OUT): x = wet(x, STREET, .10) * .14
    else: x = wet(x, ROOM, .16) * .14
    put(vo, x, l['t0'])
def air(a, z, lo, hi, g): n_ = int((z - a) * SR); x = f(N(z - a + .1), lo, hi)[:n_]; k = min(600, n_ // 2); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); put(fx, x, a, g)
air(0, T0('krater'), 50, 420, .016); air(T0('ach'), T0('karte'), 50, 420, .016); air(T0('spaeter'), T, 50, 420, .016)
[air(p, q, 60, 700, .05) for p, q in OUT[1:]]; a, b = OUT[0]; air(a, b, 35, 500, .06); t = t_(b - a); x = f(N(b - a)[:len(t)], 900, 7000) * (R.random(len(t)) > .9985).astype(float); put(fx, f(np.convolve(x, np.exp(-np.arange(400) / 60))[:len(t)], 300, 6000), a, .5); put(fx, f(N(b - a)[:len(t)], 60, 900) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * t) * np.sin(2 * np.pi * 3.7 * t)), a, .1)
play('door', T0('start') + .1, .3); play('fabric2', T0('frage1') + .15, .25); play('cloth', T0('fenster') + .15, .16); play('cloth', T0('fenster') + .55, .1); play('wood', T0('feuer') + .1, .12, 1.4); play('fabric', T0('kunden') + .1, .14); play('cloth', T0('ruf') + .05, .16)
play('wood', T0('hilde') + .25, .16, 1.3); play('creak', T0('mutti') + .5, .3, .8); play('creak', T0('mutti') + 1.2, .5, .6); play('creak', T0('mutti2') + .05, .25, .9); play('cloth', T0('morgen') + .1, .1)
k = T0('kreuz'); play('cloth', k + .05, .2); play('tape', k + .48, 1.2, .85); play('tape', k + .85, 1.1, .92); play('steps', k + 1.35, .3, .9); play('steps', k + 1.55, .3, .85)
play('creak', T0('stimmt') + .1, .2, .8); play('cloth', T0('unten') + .1, .1)
def ring(): t = t_(.9); return (np.sin(2 * np.pi * 1318 * t) * ((t * 12) % 1 < .5) + np.sin(2 * np.pi * 1568 * t) * ((t * 12) % 1 >= .5)) * np.minimum(1, t * 80) * (t < .75)
put(fx, f(ring(), 500, 5000), T0('klingel') - .45, .07); play('cloth', T0('klingel') + .1, .14); play('creak', T0('schrei') + .02, .3, .9)
play('tape', T0('kleben') + .16, 1.2, .82)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1.; m = (vo * 1.5 + fx * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
