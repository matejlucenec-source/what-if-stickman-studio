"""Sound + encode for beene.json: python3 schorsch/mixw.py <voice dir> <frames dir> <out.mp4>. All effects are synthesized here (own, no licences)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(H + '/werk3.json')); vd, fr, out = sys.argv[1:4]; SR = 48000; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(5); vo, mu, fx = (np.zeros(n + 4 * SR) for _ in range(3)); s = {q['id']: q for q in ep['shots']}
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
    else: x = wet(x, CARIN if any(T0(k) <= l['t0'] < T1(k) for k in ('dbremse', 'dzieht', 'dmann')) else YARD, .16) * .14
    put(vo, x, l['t0'])
def air(a, z, lo, hi, g): n_ = int((z - a) * SR); x = f(N(z - a + .1), lo, hi)[:n_]; k = min(600, n_ // 2); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); put(fx, x, a, g)
# a yard in the city: soft air, far traffic, some sparrows; then only what the scene does. The table... the car answers in the pauses.
Z = T0('schwarz'); air(0, Z, 60, 700, .018); tt = t_(Z); put(fx, f(N(Z)[:len(tt)], 70, 240) * (.55 + .45 * np.sin(2 * np.pi * .11 * tt)), 0, .035)
r_ = np.random.default_rng(3)
def sparrow(): d = .07; t = t_(d); return np.sin(2 * np.pi * np.cumsum(3900 + 900 * np.sin(2 * np.pi * 15 * t + r_.random() * 6)) / SR) * np.sin(np.pi * t / d) ** 2
for a in (T0('dauto') + .4, T0('dauto') + 1.2, T0('drauch1') + 2.6, T0('drauch2') + .1): [put(fx, wet(sparrow(), YARD, .9), a + i * .13, .035) for i in range(3)]
# his car comes in: a real engine, nearer and nearer, then idling
cs = S_['carstart']; mid = cs[int(len(cs) * .16):int(len(cs) * .46)]; k_ = SR // 20; loop = mid.copy(); loop[:k_] *= np.linspace(0, 1, k_); loop[-k_:] *= np.linspace(1, 0, k_)
def engine(a, z, g0, g1, hi): n = int((z - a) * SR); y = np.zeros(n + len(loop)); st = len(loop) - k_; [y.__setitem__(slice(q, q + len(loop)), y[q:q + len(loop)] + loop) for q in range(0, n, st)]; y = f(y[:n], 45, hi) * np.linspace(g0, g1, n); y[-SR // 30:] *= np.linspace(1, 0, SR // 30); put(fx, y, a, 1)
def passby(a, d, g, hi=1800):      # a car goes by behind the gate: loudest in the middle
    n = int(d * SR); y = np.tile(loop, n // len(loop) + 1)[:n]; q = np.linspace(-1, 1, n); put(fx, f(y, 45, hi) * np.exp(-(q * 2.2) ** 2), a, g)
def siren(d): t = t_(d); q = np.where((t % 1.0) < .5, 435., 580.); ph = np.cumsum(q) / SR; y = sum(np.sin(2 * np.pi * ph * h) / h for h in (1, 2, 3, 5)); return f(y, 300, 2600) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8
def beep(q, d, g, a): t = t_(d); put(fx, wet(f(np.sign(np.sin(2 * np.pi * q * t)), 400, 5000) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 300), YARD, .15), a, g)
def click(a, g=.12): put(fx, f(N(.012), 1500, 8000) * np.exp(-t_(.012) * 300), a, g)
[beep(880, .09, .012, T0('dlicht') + i / 2.6) for i in range(5)]                                   # the warning lamp
def squeal(d):      # locked wheels dragged over stone
    r = np.random.default_rng(9); t = t_(d); w = np.convolve(r.standard_normal(len(t)), np.ones(900) / 900, 'same') * 14; e = np.minimum(1, t * 14) * np.minimum(1, (d - t) * 9) * (.7 + .3 * np.sin(2 * np.pi * 7.3 * t)); y = sum(np.sin(2 * np.pi * np.cumsum(q * (1 + .03 * w - .12 * t / d)) / SR + r.random() * 6) * a for q, a in ((910, 1), (1370, .7), (1845, .5), (2730, .3))); return (y * .5 + f(r.standard_normal(len(t)), 700, 5200) * .9) * e
put(fx, wet(squeal(2.25), YARD, .35), T0('dein1'), .2); engine(T0('dein1'), T1('dein2'), .12, .3, 1600); engine(T0('dzieht'), T1('dmann'), .035, .02, 700); play('creak', T0('dein1') + 2.1, .5, .8); put(fx, thump(.3, 90, 45), T0('dein1') + 2.12, .5)
play('creak', T0('dhigh') + .5, .3, 1.3); [put(fx, thump(.12, 210, 110), T0('dhigh') + .05, .3)]
r_k = np.random.default_rng(4); [click(T0('dsuche') + .1 + i * .11 + r_k.random() * .05, .16) for i in range(12)]
q = T0('dscan'); [beep(660 + 60 * i, .06, .014, q + i * .19) for i in range(4)]; beep(330, .35, .02, q + .77); beep(1047, .1, .02, T0('dvorne') + .02); beep(1397, .25, .02, T0('dvorne') + .14)
q = T0('drauch1') + s['drauch1']['lr2'] + 2.25; [click(q + i * .09, .5) for i in (0, 2)]; put(fx, f(N(.5), 900, 5000) * np.exp(-t_(.5) * 6) * np.minimum(1, t_(.5) * 30), q + .2, .05)          # lighter, first draw
[beep(740, .16, .03, T0('dfehler') + i / 3) for i in range(4)]; [beep(740, .16, .008, T0('dvirus') + i / 3 + .1) for i in range(4)]; put(fx, thump(.35, 120, 50), T0('dkein'), .7); beep(220, .5, .035, T0('dkein')); put(fx, thump(.35, 120, 50), T0('dkein') + .75, .8); [beep(988, .1, .035, T0('dkein') + .75 + i * .16) for i in range(6)]
q = T0('dbremse'); play('creak', q + .3, .6, 1.1); [click(q + .4 + i * .06, .5) for i in range(8)]; play('metal1', q + .95, .8, 1.2); put(fx, thump(.2, 160, 70), q + .95, .6); play('clang2', q + 1.0, .3, 1.5)
q = T0('dbitte'); d = T1('dbitte') - q - .6; t = t_(d); put(fx, f(N(d)[:len(t)], 60, 520) * (t / d) ** 1.2 * (1 + .4 * np.sin(2 * np.pi * (2 + 5 * t / d) * t)), q + .6, .16)      # tyres rolling on stone, nobody starts the engine
[play(k, q + 1.35 + a, g, r) for k, a, g, r in (('fabric2', 0, .3, 1.6), ('wood', .55, .5, 1.3), ('metal3', .62, .2, 1.5))]
q = T0('dknall') + .62; [play(k, q + a, g, r) for k, a, g, r in (('metal2', 0, .9, .6), ('clang1', .03, .9, .6), ('hammer1', 0, 1., .5), ('metal3', .28, .6, .8), ('clang2', .42, .45, .8), ('metal3', 1.0, .25, 1.3))]; put(fx, thump(.7, 85, 30), q, 1.); put(fx, f(N(.5), 1500, 7000) * np.exp(-t_(.5) * 9), q + .05, .22)
e = T0('schwarz'); d = e - T0('dmein'); put(fx, f(N(d), 200, 1500) * (.4 + .6 * (R.random(int(d * SR)) > .9995)), T0('dmein'), .02)
q = T1('dlampe') - .8; put(fx, f(N(.9), 500, 3200) * np.sin(np.pi * t_(.9) / .9) ** .7, q, .035)          # he blows out the smoke
q = T0('djesagt'); [put(fx, f(N(.05), 1500, 9000) * np.exp(-t_(.05) * 60), q + a, .25) for a in (.04, .13, .22, .31, 1.75, 1.86, 1.95)]; beep(1319, .12, .02, q + .36); beep(988, .3, .02, q + .5)
E = np.convolve(np.abs(vo), np.ones(3600) / 3600, 'same'); du = 1.; m = (vo * 1.5 + fx * .62)[:n]; m[-SR // 10:] *= np.linspace(1, 0, SR // 10); m = np.tanh(m); st = np.stack([m, m], 1).astype('<f4')
lv = lambda b, a, z: round(float(20 * np.log10(np.sqrt(np.mean(b[int(a * SR):int(z * SR)] ** 2)) + 1e-6)), 1); [print(q['id'], 'voice', lv(vo * 1.5, q['t0'], q['t1']), 'fx', lv(fx * du * .62, q['t0'], q['t1'])) for q in ep['shots']]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], input=st.tobytes(), check=True)
