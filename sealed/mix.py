"""Sound + encode: python3 sealed/mix.py <sealed.json> <voice dir> <frames dir> <out.mp4>. Everything except the voice is synthesized here (no licences)."""
import json, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; ep = json.load(open(sys.argv[1])); vd, fr, out = sys.argv[2:5]; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(3)
mus, sfx, vo = (np.zeros(n + SR * 6) for _ in range(3)); sh = ep['shots']
def f(x, lo=None, hi=None): 
    if lo: x = sosfilt(butter(2, lo, 'hp', fs=SR, output='sos'), x)
    return sosfilt(butter(2, hi, 'lp', fs=SR, output='sos'), x) if hi else x
def put(b, x, at, g=1): a = int(at * SR); b[a:a + len(x)] += g * x[:max(0, len(b) - a)]
t_ = lambda d: np.arange(int(d * SR)) / SR
def boom(d=2.2, f0=95, f1=34): t = t_(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 14)) / SR) * np.exp(-t * 2.6)
def slam(): t = t_(1.6); return boom(1.6) + .7 * f(R.standard_normal(len(t)), 90, 2600) * np.exp(-t * 16) + .22 * sum(np.sin(2 * np.pi * q * t + q) * np.exp(-t * (3 + q / 500)) for q in (212, 347, 561, 893, 1270))
def thud(): t = t_(.35); return np.sin(2 * np.pi * 70 * t * np.exp(-t * 2)) * np.exp(-t * 18) + .4 * f(R.standard_normal(len(t)), 60, 700) * np.exp(-t * 30)
def riser(d): t = t_(d); u = t / d; return (f(R.standard_normal(len(t)), 500, 5000) * .3 + np.sin(2 * np.pi * np.cumsum(90 + 300 * u ** 2) / SR) * .35) * u ** 2.5
for i in range(len(ep['beats'])):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{vd}/v{i}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); put(vo, x, ep['beats'][i]['at'])
# score: low drone in D minor, a clock-like pulse that speeds up, a heartbeat once the air turns bad
t = t_(T + 5); air = sh[4]['t0']; amp = np.interp(t, [0, 1, sh[1]['t0'], sh[3]['t0'], air, sh[7]['t0'], T], [.2, .6, .35, .6, .85, .7, .3])
dr = sum(a * np.sin(2 * np.pi * q * t + 2 * np.sin(2 * np.pi * .07 * t + q)) for q, a in ((36.7, .5), (73.4, .5), (73.9, .35), (110, .22), (146.8, .12), (174.6, .1))); mus[:len(t)] += .16 * dr * amp
for k, (a, b) in enumerate([(1.2, air), (air, sh[7]['t0'] + .8)]):
    x = a
    while x < b:
        tt = t_(.5); q = [293.7, 349.2, 440, 349.2][int(x * 4) % 4]; put(mus, (np.sin(2 * np.pi * q * tt) + .3 * np.sin(4 * np.pi * q * tt)) * np.exp(-tt * 13), x, .085); x += .5 if not k else .25
x = sh[3]['t0']
while x < sh[7]['t0'] + 1.2: put(mus, boom(.45, 70, 45), x, .42); put(mus, boom(.4, 62, 42), x + .2, .28); x += .92 if x < sh[6]['t0'] else .66
put(sfx, slam(), .9, .95); c = t_(2.2); cr = f(R.standard_normal(len(c)) * (R.random(len(c)) > .9), 1800, 9000) * (.4 + .6 * (np.sin(2 * np.pi * 23 * c) > -.2)); put(sfx, cr * np.minimum(1, (2.2 - c) * 3), 1.15, .22)
put(sfx, riser(1.6), air - 1.6 + 2.0, .25); put(sfx, boom(), air + 2.0, .6); D = lambda s: (s['t1'] - s['t0']) * s.get('dayEnd', 1)
for s in sh[6:]:
    for d in sorted(ep['sim']['down']):
        if s['day0'] < d <= s['day1']: put(sfx, thud(), s['t0'] + ((d - s['day0']) / (s['day1'] - s['day0'])) ** (1 / s.get('pow', 1)) * D(s) + .5, .2 + .1 * R.random())
h = sh[7]['t0'] + sh[7]['hatch']; put(sfx, riser(1.5), h - 1.3, .35); put(sfx, boom(2.6, 80, 30), h + .2, .8); tt = t_(3); put(sfx, sum(np.sin(2 * np.pi * q * tt) for q in (587.3, 880, 1174.7)) * np.exp(-tt * 1.3) * np.minimum(1, tt * 5), h + .2, .07)
env = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); duck = 1 - .5 * np.clip(env / .05, 0, 1)
vo /= np.abs(vo).max(); m = (vo * .85 + mus * duck * .55 + sfx * (1 - .35 * np.clip(env / .05, 0, 1)) * .6)[:n]; m[-SR // 2:] *= np.linspace(1, 0, SR // 2); m = np.tanh(m * 1.05); st = np.stack([m, m], 1).astype('<f4')
cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
subprocess.run(cmd, input=st.tobytes(), check=True)
