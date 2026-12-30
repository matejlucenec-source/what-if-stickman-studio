"""Sound + encode for the plane episode: python3 sealed/mix_plane.py <sealed.json> <voice dir> <frames dir> <out.mp4>.
Everything except the voice is synthesized here (no licences): door slam, the air vent dying, a heat drone that grows with the cabin
temperature, a clock, a heartbeat, a body slumping, the shades clacking down one by one, the door opening to fresh air."""
import json, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; ep = json.load(open(sys.argv[1])); vd, fr, out = sys.argv[2:5]; T = ep['video_seconds']; n = int(T * SR); R = np.random.default_rng(3)
mus, sfx, vo = (np.zeros(n + SR * 6) for _ in range(3)); sh = ep['shots']; LOG = ep['sim']['log']
def f(x, lo=None, hi=None):
    if lo: x = sosfilt(butter(2, lo, 'hp', fs=SR, output='sos'), x)
    return sosfilt(butter(2, hi, 'lp', fs=SR, output='sos'), x) if hi else x
def put(b, x, at, g=1): a = int(max(0, at) * SR); b[a:a + len(x)] += g * x[:max(0, len(b) - a)]
t_ = lambda d: np.arange(int(d * SR)) / SR
def boom(d=2.2, f0=95, f1=34): t = t_(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 14)) / SR) * np.exp(-t * 2.6)
def slam(): t = t_(1.6); return boom(1.6) + .7 * f(R.standard_normal(len(t)), 90, 2600) * np.exp(-t * 16) + .22 * sum(np.sin(2 * np.pi * q * t + q) * np.exp(-t * (3 + q / 500)) for q in (212, 347, 561, 893, 1270))
def thud(): t = t_(.35); return np.sin(2 * np.pi * 70 * t * np.exp(-t * 2)) * np.exp(-t * 18) + .4 * f(R.standard_normal(len(t)), 60, 700) * np.exp(-t * 30)
def clack(): t = t_(.12); return f(R.standard_normal(len(t)), 900, 7000) * np.exp(-t * 60) + .5 * np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 70)
C = lambda fs, d, k=1.3: sum(np.sin(2 * np.pi * q * t_(d)) + .3 * np.sin(4 * np.pi * q * t_(d)) for q in fs) * np.exp(-t_(d) * k)
for i in range(len(ep['beats'])):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{vd}/v{i}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); put(vo, x, ep['beats'][i]['at'])
t = t_(T + 5)
# minute of the story at every moment -> cabin temperature -> heat drone loudness and pitch
mins = np.zeros(len(t)); fresh = np.zeros(len(t)); outside = np.zeros(len(t))
for s in sh:
    a, b = int(s['t0'] * SR), int(s['t1'] * SR); u = np.linspace(0, 1, max(1, b - a)) ** s.get('pow', 1); mins[a:b] = s.get('m0', 0) + (s.get('m1', s.get('m0', 0)) - s.get('m0', 0)) * u
    if s.get('fresh'): fresh[a:b] = 1
    if s.get('out'): outside[a:b] = 1
mins[int(sh[-1]['t1'] * SR):] = mins[int(sh[-1]['t1'] * SR) - 1]
temp = np.interp(mins, [x['m'] for x in LOG], [x['T'] for x in LOG]); hot = np.clip((temp - 26) / 16, 0, 1) * (1 - fresh)
drone = sum(a * np.sin(2 * np.pi * q * t + 2 * np.sin(2 * np.pi * .05 * t + q)) for q, a in ((41.2, .5), (82.4, .45), (82.9, .3), (123.5, .2), (164.8, .1)))
mus[:len(t)] += .22 * (.25 + .75 * hot) * drone
hiss = f(R.standard_normal(len(t)), 2500, 9000); mus[:len(t)] += .03 * hot ** 2 * hiss * (1 + .5 * np.sin(2 * np.pi * .3 * t))
apu = f(R.standard_normal(len(t)), 120, 900) + .4 * np.sin(2 * np.pi * 210 * t); sfx[:len(t)] += .06 * outside * apu
# the air vent: a steady whoosh until the AC dies, then it winds down
s1 = next(s for s in sh if s.get('ac') is not None); ac_t = s1['t0'] + s1['ac']; a = int(ac_t * SR); w = f(R.standard_normal(a + SR * 2), 300, 3000)
env = np.ones(len(w)); env[a:] = np.exp(-np.arange(len(w) - a) / SR * 3); put(sfx, w * env * .18, 0)
put(sfx, boom(1.2, 60, 30), ac_t, .5)
# door slam on frame 1 (the hook) and on every slam
for s in [x for x in sh if x.get('slam') is not None]: put(sfx, slam(), s['t0'] + s['slam'], 1.0)
for s in [x for x in sh if x.get('pop')]: put(sfx, slam() * .6, s['t0'] + s['pop'][1], .55)
# clock from minute 5, heartbeat when YOU are wet / sick
x = next(s['t0'] for s in sh if s.get('m1', 0) >= 30); end = next(s['t0'] + s['open'] for s in sh if s.get('open') is not None)
while x < end - .2: put(mus, C([[293.7], [349.2], [440], [415.3]][int(round(x * 4)) % 4], .5, 13), x, .05); x += .25
for s in [x for x in sh if (x.get('you') or {}).get('wet', 0) >= .9 or x.get('drop') is not None]:
    x = s['t0']
    while x < s['t1']: put(mus, boom(.35, 70, 45), x, .45); put(mus, boom(.3, 62, 42), x + .2, .3); x += .7
for s in [x for x in sh if x.get('drop') is not None]: put(sfx, thud(), s['t0'] + s['dropAt'] + .55, 1.0); put(sfx, boom(1.5), s['t0'] + s['dropAt'] + .55, .5)
for s in [x for x in sh if x.get('shadesAt') is not None]:
    for k in range(18): put(sfx, clack(), s['t0'] + s['shadesAt'] + .15 + k * s.get('wave', .05) * 2 + R.random() * .02, .35 * (1 - k / 22))
for s in [x for x in sh if x.get('open') is not None]:
    o = s['t0'] + s['open']; put(sfx, slam(), o, .45); q = t_(2.2); put(sfx, f(R.standard_normal(len(q)), 300, 4500) * np.minimum(1, q * 6) * np.exp(-q * 1.7), o + .1, .45)
    w = t_(T - o + 3); pad = sum(np.sin(2 * np.pi * q_ * w * dt + q_) for q_ in (146.8, 220, 293.7, 370, 440) for dt in (.997, 1.003)) / 10 * np.minimum(1, w * 2.5); put(mus, pad, o + .2, .4)
for s in sh[1:]:
    if s.get('cutflash'): q = t_(.25); put(sfx, f(R.standard_normal(len(q)), 1500, 8000) * np.exp(-q * 20), s['t0'], .12)
# last line: the warmth breaks off, one dark hit; the video then loops back to the slam
x0 = int((sh[-1]['t0'] + .9) * SR); mus[x0:] *= np.exp(-np.arange(len(mus) - x0) / SR * 2.2); put(sfx, boom(2.0, 85, 32), T - .95, .8)
env = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); duck = 1 - .5 * np.clip(env / .05, 0, 1)
vo /= np.abs(vo).max(); m = (vo * .85 + mus * duck * .4 + sfx * (1 - .35 * np.clip(env / .05, 0, 1)) * .6)[:n]; m[-SR // 12:] *= np.linspace(1, 0, SR // 12); m = np.tanh(m * 1.05); st = np.stack([m, m], 1).astype('<f4')
cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
subprocess.run(cmd, input=st.tobytes(), check=True)
