"""Sound + encode for beene.json: python3 schorsch/mix12.py <voice dir> <frames dir> <out.mp4>. All effects are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/salon6.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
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
def sawing(d, up, seed):      # one stroke of a hand saw in dry wood: teeth hitting the edge, fuller in the middle of the stroke
    r = np.random.default_rng(seed); t = t_(d); n = len(t); ph = np.cumsum(np.sin(np.pi * t / d) ** .7 * (175 if up else 150)) / SR; teeth = np.exp(-((ph % 1) * 7)) ; x = f(r.standard_normal(n), 500, 3800) * (.25 + teeth) + .7 * f(r.standard_normal(n) * teeth, 180, 620); x *= np.sin(np.pi * t / d) ** .5; return x / np.abs(x).max()
S_['saw_a'], S_['saw_b'] = sawing(.3, 1, 1), sawing(.27, 0, 2) * .75
_q = t_(.7); S_['ting'] = sum(a * np.sin(2 * np.pi * q * _q * (1 + .004 * np.sin(2 * np.pi * 6 * _q))) for q, a in ((1130, 1), (1720, .6), (2890, .35))) * np.exp(-_q * 6) * .5      # the blade swings
def ir(d, lo, hi, seed): r = np.random.default_rng(seed); t = t_(d); x = f(r.standard_normal(len(t)) * np.exp(-t * 6.9 / d), lo, hi); return x / np.sqrt((x ** 2).sum())
ROOM, STREET = ir(.28, 220, 4200, 1), ir(.75, 250, 2600, 2)
wet = lambda x, h, g: np.concatenate([x, np.zeros(len(h) - 1)]) + g * np.convolve(x, h) if len(x) < SR // 2 else np.concatenate([x, np.zeros(len(h) - 1)]) + g * np.fft.irfft(np.fft.rfft(x, len(x) + len(h) - 1) * np.fft.rfft(h, len(x) + len(h) - 1), len(x) + len(h) - 1)
T0 = lambda k: s[k]['t0']; T1 = lambda k: s[k]['t1']; OUT = [(T0('haus'), T1('haus'))]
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
air(0, T0('haus'), 50, 420, .016); air(T0('pferd'), T0('schwarz'), 50, 420, .016)
for i_, (a, b) in enumerate(OUT): air(a, b, 40, 650, .05); t = t_(b - a); put(fx, f(N(b - a)[:len(t)], 90, 500) * (.5 + .5 * np.sin(2 * np.pi * .17 * t + 1)), a, .06)
# nothing on top of a punch line; the table is his partner and answers in the pauses
b0 = T0('beide'); [play('creak', b0 + q, .3, 1.1 + .1 * i) for i, q in enumerate((.05, .32))]; play('cloth', b0 + .1, .2)
b0 = T0('blick'); [play('creak', b0 + q, .6, .95 + .12 * (i % 2)) for i, q in enumerate((.12, .5))]; play('wood', b0 + .8, .25, 1.4)
play('cloth', T0('reiten') + .1, .15); b0 = T0('stumm'); play('creak', b0 + .48, .7, .85); play('wood', b0 + .95, .6, 1.7); play('wood', b0 + 1.12, .3, 2.0); play('wood', b0 + 1.24, .16, 2.2)
play('cloth', T0('erst') + .08, .2); k0 = T0('wickel'); [play('tape', k0 + .02 + i * .16, .75 + .1 * (i % 2), 1.05 + .07 * (i % 3), .2) for i in range(9)]
i0 = T0('immer'); [play('wood', i0 + q, .35, 1.2) for q in (.1, .3, .52)]
w0 = T0('weg'); [play('wood', w0 + q, .5, 1.05) for q in (.95, 1.72, 2.5) if q < T1('weg') - w0]; [play('creak', w0 + q, .4, 1.1) for q in (.35, 1.15)]
play('fabric2', T1('wasab') - .25, .3); e0 = T0('ratsch'); play('tape', e0 - .03, 1.7, .95); play('tear2', e0 - .02, 1.0, 1.25, .34)
h0 = T0('haus'); play('wing1', h0 + .1, .5); play('wing2', h0 + .32, .35, 1.1); play('wing2', h0 + .5, .3, .92)
s0 = T0('starr'); play('creak', s0 + .55, .25, 1.3)
n0 = T0('naechste'); [play('steps', n0 + q, .22, 1.05) for q in (.02, .36)]; play('creak', n0 + 1.15, .8, .8); play('creak', n0 + 1.4, .5, .95); b0 = T0('lehne'); play('creak', b0 + .1, .7, .8); play('wood', b0 + .55, .25, 1.6)
play('cloth', T0('muss') + .15, .25); play('ting', T0('muss') + .38, .25)
play('saw1', T0('schwarz') + .03, .95, 1., 1.12)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1.; m = (vo * 1.5 + fx * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
