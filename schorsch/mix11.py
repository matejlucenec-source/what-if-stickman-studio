"""Sound + encode for beene.json: python3 schorsch/mix11.py <voice dir> <frames dir> <out.mp4>. All effects are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/salon5.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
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
T0 = lambda k: s[k]['t0']; T1 = lambda k: s[k]['t1']; OUT = [(T0('wagen'), T1('ben')), (T0('haus'), T1('haus')), (T0('nacht'), T)]
for l in ep['lines']:
    if l['id'] not in ep['files']: continue
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{ep['files'][l['id']]}", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6)
    x = x + (.42 if l['who'] == 'S' else .12) * f(x, 95, 280) + .16 * f(x, 2300, 5200)      # chest and presence, then an even level like a close microphone
    ev = np.sqrt(np.convolve(x ** 2, np.ones(1440) / 1440, 'same')) + 1e-4; x = x * (np.maximum(ev, .35) / 1.0) ** -.42; x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6)
    if l['id'] == '16': x = wet(f(x, 180, 2400), STREET, .55) * .12          # behind the shop window
    elif any(a <= l['t0'] < b for a, b in OUT): x = wet(x, STREET, .08) * .14
    else: x = wet(x, ROOM, .22) * .14
    put(vo, x, l['t0'])
def air(a, z, lo, hi, g): n_ = int((z - a) * SR); x = f(N(z - a + .1), lo, hi)[:n_]; k = min(600, n_ // 2); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); put(fx, x, a, g)
air(0, T1('vor'), 50, 420, .016); air(T0('birne'), T0('haus'), 50, 420, .016); air(T0('pferd'), T0('nacht'), 50, 420, .016)
for i_, (a, b) in enumerate(OUT): air(a, b, 40, 650, .05 if i_ < 2 else .028); t = t_(b - a); put(fx, f(N(b - a)[:len(t)], 90, 500) * (.5 + .5 * np.sin(2 * np.pi * .17 * t + 1)), a, .06 if i_ < 2 else .03)
b0 = T0('birne'); [play('creak', b0 + q, .16, 2.1) for q in (.12, .42)]; play('wood', b0 + .74, .16, 2.4)
k0 = T0('klinke') + s['klinke']['lc1']; [play('steps', k0 - .5 + q, .22, 1.2) for q in (0, .32, .64, .96)]; play('cloth', T0('klinke') + .1, .15)
[play('steps', T1('bein') - .5 + q, .22, 1.2) for q in (0, .33, .66)]
b0 = T0('beide'); [play('creak', b0 + q, .5, 1.0 + .1 * (i % 2)) for i, q in enumerate((.1, .8, 1.5, 2.2, 2.85))]; [play('wood', b0 + q, .22, 1.3) for q in np.arange(.2, 3.1, .7)]; play('cloth', b0 + .85, .18); play('cloth', T0('frage') + .05, .18)
play('cloth', T0('erst') + .1, .2); k0 = T0('wickel'); [play('tape', k0 + .02 + i * .2, .75 + .1 * (i % 2), 1.05 + .07 * (i % 3), .24) for i in range(9)]; i0 = T0('immer'); [play('slap', i0 + q, .35, 1.1) if 'slap' in S_ else play('cloth', i0 + q, .3) for q in (.2, .5)]
[play('steps', T0('nicht') - .7 + q, .25, 1.15) for q in (0, .3, .6)]; [play('creak', T0('das') + q, .55, 1.05) for q in (.05, .7)]; [play('wood', T0('das') + q, .3, 1.2) for q in (.2, .85)]; play('cloth', T0('abmach') + .3, .2); play('fabric2', T1('wasab') - .3, .3)
e0 = T0('ratsch'); play('tape', e0 - .03, 1.7, .95); play('tear2', e0 - .02, 1.0, 1.25, .38)
h0 = T0('haus'); play('wing1', h0 + .1, .5); play('wing2', h0 + .32, .35, 1.1); play('wing2', h0 + .5, .3, .92)
play('cloth', T0('glatt') + .3, .15); play('cloth', T0('nochmal') + .3, .2); play('cloth', T0('kleben') + .1, .22); play('tape', T0('ab') + .08, 1.5, .85)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1.; m = (vo * 1.5 + fx * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
