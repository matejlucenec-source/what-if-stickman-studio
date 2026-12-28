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
# score and effects follow the shots: door, party (+ record stop), dizzy, candle, gas, falls, hatch, climb, open, fresh
t = t_(T + 5); at = lambda f_: [x for x in sh if f_(x)]; D = lambda s: (s['t1'] - s['t0']) * s.get('dayEnd', 1); C = lambda fs, d, k=1.3: sum(np.sin(2 * np.pi * q * t_(d)) + .3 * np.sin(4 * np.pi * q * t_(d)) for q in fs) * np.exp(-t_(d) * k)
fr_ = [x['t0'] for x in at(lambda x: x.get('fresh'))]; bright = fr_[0] if fr_ else T; pa = at(lambda x: x['mode'] == 'party'); p0 = pa[0]['t0'] if pa else 0; p1 = next((x['t0'] + x['stop'] for x in pa if x.get('stop')), p0)
dark = np.interp(t, [0, .4, max(.5, p0 - .3), p0, p1, p1 + .8, bright - .4, bright], [.5, .8, .6, 0, 0, .8, 1, 0]) if pa else np.interp(t, [0, 1, bright - .4, bright], [.3, .7, 1, 0])
mus[:len(t)] += .17 * dark * sum(a * np.sin(2 * np.pi * q * t + 2 * np.sin(2 * np.pi * .07 * t + q)) for q, a in ((36.7, .5), (73.4, .5), (73.9, .35), (110, .25), (146.8, .14), (155.6, .08)))
x = p1 + 1.0
while x < bright - .3: put(mus, C([[293.7], [349.2], [440], [415.3]][int(round((x - p1) * 4)) % 4], .5, 13), x, .07); x += .25                    # ticking clock
if pa:                                                                                    # party: four on the floor, claps, bass, lead; then it chokes
    b = .28; L_ = np.zeros(int((p1 - p0 + 1) * SR)); k = 0
    while k * b < p1 - p0 + .5:
        put(L_, boom(.25, 130, 48), k * b, .9)
        if k % 2: q = t_(.12); put(L_, f(R.standard_normal(len(q)), 900, 6000) * np.exp(-q * 40), k * b, .5)
        put(L_, C([[110], [110], [130.8], [98]][k // 2 % 4], .2, 9), k * b + b / 2, .3); put(L_, C([[880, 1108.7], [987.8], [1318.5], [1108.7]][k % 4], .25, 12), k * b, .13); k += 1
    n1 = int((p1 - p0) * SR); put(mus, L_[:n1], p0, 1.0); m_ = int(.5 * SR); u = np.arange(m_) / m_; idx = (np.cumsum((1 - u) ** 1.5)).astype(int); put(mus, L_[n1 - m_:n1][np.minimum(idx, m_ - 1)] * (1 - u), p1, 1.0)   # record stop
    crowd = f(R.standard_normal(n1), 400, 2200) * (.6 + .4 * np.sin(2 * np.pi * 1.7 * np.arange(n1) / SR)); put(sfx, crowd, p0, .06)
for s in at(lambda x: x.get('pop')): put(sfx, slam(), s['t0'] + s['pop'][1], .7)
bad = [x for x in at(lambda x: x.get('sick')) if x['t0'] < bright]
if bad:
    x = bad[0]['t0']
    while x < bright - .2: put(mus, boom(.45, 70, 45), x, .5); put(mus, boom(.4, 62, 42), x + .2, .32); x += .95 if x < bright - 9 else .62
for s in at(lambda x: x.get('dizzy')): q = t_(1.6); put(sfx, np.sin(2 * np.pi * 3150 * q) * np.exp(-q * 1.6), s['t0'], .045)
for s in at(lambda x: x['mode'] == 'front'): put(sfx, slam(), s['t0'] + s['slam'], 1.0); put(sfx, f(R.standard_normal(int(s['slam'] * SR)), 60, 500) * np.linspace(.2, 1, int(s['slam'] * SR)), s['t0'], .35)
for s in at(lambda x: x['mode'] == 'door'): c = t_(min(1.9, D(s))); cr = f(R.standard_normal(len(c)) * (R.random(len(c)) > .9), 1800, 9000); put(sfx, cr * np.minimum(1, (c[-1] - c) * 3), s['t0'] + max(0, s['slam'] - .2) + .1, .24)
for s in at(lambda x: x['mode'] == 'candle'):
    for i in range(5): q = t_(.3); put(sfx, f(R.standard_normal(len(q)), 300, 1800) * np.exp(-q * 14), s['t0'] + D(s) * (.3 + [1, 3, 0, 4, 2][i] * .115) - .1, .3)
for s in at(lambda x: x.get('breath')): q = t_(D(s)); put(sfx, f(R.standard_normal(len(q)), 250, 1300) * np.maximum(0, np.sin(2 * np.pi * .75 * q)) ** 2, s['t0'], .16)
for s in at(lambda x: x.get('drop') is not None): put(sfx, thud(), s['t0'] + s['dropAt'] + .55, 1.0); put(sfx, boom(1.5), s['t0'] + s['dropAt'] + .55, .55)
for s in sh:
    if s['day1'] > s['day0'] and s.get('drop') is None and s['t0'] < bright:
        for d in sorted(ep['sim']['down']):
            if s['day0'] < d <= s['day1']: put(sfx, thud(), s['t0'] + ((d - s['day0']) / (s['day1'] - s['day0'])) ** (1 / s.get('pow', 1)) * D(s) + .5, .18 + .1 * R.random())
for s in at(lambda x: (x.get('hatch') or -1) > 0): h = s['t0'] + s['hatch']; put(sfx, riser(.9), h - .8, .35); put(sfx, boom(2.2, 80, 30), h + .1, .7); put(sfx, C([587.3, 880], 2.5, 1.6) * np.minimum(1, t_(2.5) * 6), h + .1, .06)
for s in at(lambda x: (x.get('you') or {}).get('arms') == 'climb'):
    for i in range(6): put(sfx, C([620 + 60 * (i % 2), 1410], .25, 28), s['t0'] + .1 + i * .24, .12)
    put(sfx, f(R.standard_normal(int(.5 * SR)), 200, 900) * np.linspace(0, 1, int(.5 * SR)), s['t1'] - .5, .25)
for s in at(lambda x: x.get('open')):
    o = s['t0'] + s['open']; put(sfx, slam(), o, .5); q = t_(2.2); put(sfx, f(R.standard_normal(len(q)), 300, 4500) * np.minimum(1, q * 6) * np.exp(-q * 1.7), o + .1, .45)
    w = t_(T - o + 3); pad = sum(np.sin(2 * np.pi * q_ * w * dt + q_) for q_ in (146.8, 220, 293.7, 370, 440) for dt in (.997, 1.003)) / 10 * np.minimum(1, w * 2.5); put(mus, pad, o + .2, .42)
    for i, q_ in enumerate([587.3, 740, 880, 1174.7, 880, 740] * 3): put(mus, C([q_], .9, 5), o + .6 + i * .28, .06)
# last line: the warmth breaks off, one dark hit; the video then loops back to the slam
last = ep['beats'][-1]['at']; x0 = int((sh[-1]['t0'] + .9) * SR); mus[x0:] *= np.exp(-np.arange(len(mus) - x0) / SR * 2.2); put(sfx, boom(2.0, 85, 32), T - .95, .8)
env = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); duck = 1 - .5 * np.clip(env / .05, 0, 1)
vo /= np.abs(vo).max(); m = (vo * .85 + mus * duck * .4 + sfx * (1 - .35 * np.clip(env / .05, 0, 1)) * .6)[:n]; m[-SR // 12:] *= np.linspace(1, 0, SR // 12); m = np.tanh(m * 1.05); st = np.stack([m, m], 1).astype('<f4')
cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(ep['fps']), '-i', fr + '/f_%05d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
subprocess.run(cmd, input=st.tobytes(), check=True)
