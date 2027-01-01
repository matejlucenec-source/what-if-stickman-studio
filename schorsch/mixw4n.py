"""Sound + encode for beene.json: python3 schorsch/mixw.py <voice dir> <frames dir> <out.mp4>. All effects are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/werk4n.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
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
ROOM, STREET = ir(.42, 300, 5200, 1), ir(.75, 250, 2600, 2)
CARIN, YARD = ir(.12, 250, 4200, 5), ir(.5, 300, 4200, 7)
wet = lambda x, h, g: np.concatenate([x, np.zeros(len(h) - 1)]) + g * np.convolve(x, h) if len(x) < SR // 2 else np.concatenate([x, np.zeros(len(h) - 1)]) + g * np.fft.irfft(np.fft.rfft(x, len(x) + len(h) - 1) * np.fft.rfft(h, len(x) + len(h) - 1), len(x) + len(h) - 1)
T0 = lambda k: s[k]['t0']; T1 = lambda k: s[k]['t1']; OUT = []
for l in ep['lines']:
    if l['id'] not in ep['files']: continue
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{vd}/{ep['files'][l['id']]}", '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6)
    x = x + (.05 if l['who'] == 'S' else .03) * f(x, 95, 280) + .2 * f(x, 1200, 4200)      # chest and presence, then an even level like a close microphone
    ev = np.sqrt(np.convolve(x ** 2, np.ones(1440) / 1440, 'same')) + 1e-4; x = x * (np.maximum(ev, .35) / 1.0) ** -.42; x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-6)
    if l['id'] == '16': x = wet(f(x, 180, 2400), STREET, .55) * .12          # behind the shop window
    elif any(a <= l['t0'] < b for a, b in OUT): x = wet(x, STREET, .08) * .14
    else: x = wet(x, CARIN if any(T0(k) <= l['t0'] < T1(k) for k in ()) else YARD, .16) * .14
    put(vo, x, l['t0'])
def air(a, z, lo, hi, g): n_ = int((z - a) * SR); x = f(N(z - a + .1), lo, hi)[:n_]; k = min(600, n_ // 2); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); put(fx, x, a, g)
# a yard in the city: soft air, far traffic, some sparrows; then only what the scene does. The table... the car answers in the pauses.
Z = T0('schwarz'); air(0, Z, 60, 700, .018); tt = t_(Z); put(fx, f(N(Z)[:len(tt)], 70, 240) * (.55 + .45 * np.sin(2 * np.pi * .11 * tt)), 0, .035)
r_ = np.random.default_rng(3)
def sparrow(): d = .07; t = t_(d); return np.sin(2 * np.pi * np.cumsum(3900 + 900 * np.sin(2 * np.pi * 15 * t + r_.random() * 6)) / SR) * np.sin(np.pi * t / d) ** 2
for a in (T0('qdrin') + .2, T0('qroochen') + 2.4, T0('qsenf') + .15): [put(fx, wet(sparrow(), YARD, .9), a + i * .13, .035) for i in range(3)]
# his car comes in: a real engine, nearer and nearer, then idling
cs = S_['carstart']; mid = cs[int(len(cs) * .16):int(len(cs) * .46)]; k_ = SR // 20; loop = mid.copy(); loop[:k_] *= np.linspace(0, 1, k_); loop[-k_:] *= np.linspace(1, 0, k_)
def engine(a, z, g0, g1, hi): n = int((z - a) * SR); y = np.zeros(n + len(loop)); st = len(loop) - k_; [y.__setitem__(slice(q, q + len(loop)), y[q:q + len(loop)] + loop) for q in range(0, n, st)]; y = f(y[:n], 45, hi) * np.linspace(g0, g1, n); y[-SR // 30:] *= np.linspace(1, 0, SR // 30); put(fx, y, a, 1)
def passby(a, d, g, hi=1800):      # a car goes by behind the gate: loudest in the middle
    n = int(d * SR); y = np.tile(loop, n // len(loop) + 1)[:n]; q = np.linspace(-1, 1, n); put(fx, f(y, 45, hi) * np.exp(-(q * 2.2) ** 2), a, g)
def siren(d): t = t_(d); q = np.where((t % 1.0) < .5, 435., 580.); ph = np.cumsum(q) / SR; y = sum(np.sin(2 * np.pi * ph * h) / h for h in (1, 2, 3, 5)); return f(y, 300, 2600) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8
def click(a, g=.12): put(fx, f(N(.012), 1500, 8000) * np.exp(-t_(.012) * 300), a, g)
def sizzle(a, z, g):      # fat in the fire: hiss plus little pops
    n_ = int((z - a) * SR); r = np.random.default_rng(int(a * 100)); y = f(r.standard_normal(n_), 2800, 11000) * (.55 + .45 * np.abs(np.interp(np.arange(n_), np.arange(0, n_ + 4000, 4000), r.random(n_ // 4000 + 2)))); p = np.zeros(n_); k = r.integers(0, n_, int((z - a) * 16)); p[k] = r.random(len(k)) * 9; y = y * .5 + f(np.convolve(p, np.exp(-np.arange(500) / 60))[:n_], 900, 9000); e = min(400, n_ // 2); y[:e] *= np.linspace(0, 1, e); y[-e:] *= np.linspace(1, 0, e); put(fx, y, a, g)
sizzle(0, T1('qwurst'), .11); sizzle(T1('qwurst'), T0('qreifen'), .03); sizzle(T0('qwo'), T0('qblick') + .3, .022); sizzle(T0('qblick') + .3, T1('qblick'), .085); sizzle(T0('qdoch'), T0('qschrauben'), .025); sizzle(T0('qstuemper'), T0('qlenk'), .024); sizzle(T0('qteller'), T1('qstimmt'), .024)
q = T0('qeimer'); [play('metal3', q + a, g, r) for a, g, r in ((.15, .12, 2.3), (.6, .09,2.6))]
def horn(d):      # an old car horn, two notes at once; then nothing (REZIA.md: the sound on the frame, then silence)
    t = t_(d); y = sum(np.sign(np.sin(2 * np.pi * q * t)) * .5 + np.sin(2 * np.pi * q * 2 * t) * .2 for q in (415, 520)); return f(y, 250, 3200) * np.minimum(1, t * 80) * np.minimum(1, (d - t) * 40)
put(fx, horn(.85), T0('qhupe') + .38, .33)
click(.55, .3); click(.95, .4); play('metal3', .97, .12, 1.8)
q = T0('qreifen'); [put(fx, f(N(.05), 1500, 9000) * np.exp(-t_(.05) * 60), q + a, .16) for a in (.5, .62, .86, 1.05)]
q = T0('qschrauben'); [play('metal3', q + a, g, r) for a, g, r in ((.1, .15, 1.9), (.5, .12, 2.2), (.9, .1, 2.0))]
q = T0('qroochen') + s['qroochen']['ls5'] + s['qroochen']['d5']; put(fx, f(N(.6), 200, 2500) * np.sin(np.pi * t_(.6) / .6), q + .7, .1); put(fx, f(N(.5), 900, 5000) * np.exp(-t_(.5) * 6) * np.minimum(1, t_(.5) * 30), q + 1.0, .05)
q = T0('qmerk') + s['qmerk']['cr']; [play(k, q + a, g, r) for k, a, g, r in (('creak', -.25, .4, .9), ('metal2', .12, .8, .7), ('clang1', .16, .7, .7), ('hammer1', .14, .8, .6), ('metal1', .42, .6, .8), ('clang2', .6, .4, .9), ('metal3', .85, .35, 1.1), ('metal3', 1.2, .22, 1.5))]; put(fx, thump(.5, 95, 36), q + .13, .8)
play('metal3', T0('qstimmt') + .35, .14, 1.4)
q = T0('qau') + .74; [click(q + a, g) for a, g in ((0, 1.), (.012, .9), (.03, .7), (.055, .5))]; play('metal3', q, .35, 2.4); play('wood', q, .4, 2.0)
play('metal3', T0('qwichtig') + .3, .1, 2.6); q = T1('qwichtig') - .9; put(fx, f(N(.8), 500, 3200) * np.sin(np.pi * t_(.8) / .8) ** .7, q, .03)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1.; m = (vo * 1.5 + fx * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
