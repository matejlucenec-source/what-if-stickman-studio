"""Sound for 'Weihnachten bei Klaus': voice lines + synthesized sfx + a music-box 'O Tannenbaum' (traditional, public domain)."""
import json, sys, wave, numpy as np, subprocess
P, OUTW, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3])
SR = 44100; N = int(DUR * SR); mix = np.zeros(N, np.float32); rng = np.random.default_rng(3)


def put(x, t, g=1.0):
    a = int(t * SR); b = min(N, a + len(x))
    if a < N:
        mix[a:b] += x[:b - a] * g


def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x


def env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-t / r); return e


def rip(d=0.6):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
    crack = (rng.random(n) < 0.004).astype(np.float32) * rng.standard_normal(n) * 6
    x = np.convolve(x + crack, np.ones(6) / 6, 'same')
    e = np.minimum(1, np.arange(n) / (0.02 * SR)) * np.clip(1.2 - np.arange(n) / n, 0, 1)
    return x * e * 0.35


def thump(f=60, d=0.35):
    t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t * (1 - t)) * np.exp(-t / 0.08) * 0.9


def tone(f, d, harm=(1, 0.4, 0.2), r=0.6):
    t = np.arange(int(d * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm)) * env(len(t), 0.004, r)


def sting():
    t = np.arange(int(2.2 * SR)) / SR; x = np.zeros_like(t)
    for f in (55, 65.4, 82.4, 110):
        x += np.sign(np.sin(2 * np.pi * f * t)) * 0.12
    x = np.convolve(x, np.ones(30) / 30, 'same'); return x * np.minimum(1, t / 0.03) * np.exp(-t / 0.9)


def crash():
    n = int(1.4 * SR); x = rng.standard_normal(n).astype(np.float32) * env(n, 0.002, 0.35)
    x = np.convolve(x, np.ones(4) / 4, 'same') * 0.7
    y = thump(45, 0.6); x[:len(y)] += y
    for k in range(9):  # baubles
        put_t = rng.uniform(0.05, 0.9); f = rng.uniform(1800, 3400); y = tone(f, 0.4, (1, 0.3), 0.08) * 0.25
        a = int(put_t * SR); x[a:a + len(y)] += y[:max(0, min(len(y), n - a))]
    return x


# music box O Tannenbaum (traditional melody), 92 bpm, quiet bed
MEL = [(62, 1), (67, 1.5), (67, .5), (67, 1.5), (69, .5), (71, 1.5), (71, .5), (71, 1.5), (71, .5), (69, .5), (71, .5), (72, 1), (66, 1), (69, 1), (67, 2),
       (74, .5), (74, .5), (71, .5), (76, 1.5), (74, .5), (74, .5), (72, .5), (72, 1.5), (72, .5), (72, .5), (69, .5), (74, 1.5), (72, .5), (72, .5), (71, .5), (71, 2)]
beat = 60 / 92; music = np.zeros(N, np.float32); t = 0.2
while t < DUR:
    for m, b in MEL:
        if t >= DUR:
            break
        f = 440 * 2 ** ((m + 12 - 69) / 12); y = tone(f, 1.6, (1, 0.25, 0.12, 0.05), 0.45) * 0.09
        a = int(t * SR); e = min(N, a + len(y)); music[a:e] += y[:e - a]; t += b * beat
gain = np.ones(N, np.float32)
def duck(t0, t1, g):
    gain[int(t0 * SR):int(t1 * SR)] = g
duck(27.0, 29.0, 0.0); duck(37.1, 38.2, 0.0)
mix += music * np.convolve(gain, np.ones(2000) / 2000, 'same')

L = json.load(open(P + '/lines.json'))
for ln in L:
    v = rd(P + '/' + ln['file']); put(v / max(1e-3, np.abs(v).max()) * 0.8, ln['t'])
# sfx
for k in range(5):
    put(rng.standard_normal(int(0.3 * SR)).astype(np.float32) * env(int(0.3 * SR), 0.05, 0.1) * 0.05, 0.05 + 0.25 * k)  # creak
put(thump(70, 0.3), 1.62, 0.8)
put(rip(0.5), 5.0, 1.0)
for t0 in (5.42, 6.33, 7.25):
    put(rip(0.75), t0, 0.9)
put(tone(1568, 0.6, (1, 0.3), 0.25) * 0.25, 8.4); put(tone(2093, 0.6, (1, 0.3), 0.25) * 0.2, 8.55)
for t0 in np.arange(19.2, 22.8, 0.45):
    put(rip(0.25) * 0.5, t0)
put(sting(), 27.0, 0.9)
put(tone(659, 1.2, (1, 0.3, 0.1), 0.5) * 0.35, 33.0); put(tone(523, 1.4, (1, 0.3, 0.1), 0.6) * 0.35, 33.45)
for t0 in np.arange(35.2, 36.6, 0.35):
    put(rip(0.3) * 0.4, t0)
put(crash(), 37.15, 1.0)
mix = np.clip(mix / max(1.0, np.abs(mix).max() / 0.95), -1, 1)
w = wave.open(OUTW, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print('MIX OK', DUR)
