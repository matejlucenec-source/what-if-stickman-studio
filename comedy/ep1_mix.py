"""Sound for PANZERTAPE PAPA ep1 v3: one language's dialogue on the shared timeline + music box + tape/comic SFX."""
"""Sound for 'Weihnachten bei Klaus': voice lines + synthesized sfx + a music-box 'O Tannenbaum' (traditional, public domain)."""
import json, sys, wave, numpy as np, subprocess
P, LANG, OUTW = sys.argv[1], sys.argv[2], sys.argv[3]
TL = json.load(open(P + '/timeline.json')); LN = TL['lines']; DUR = TL['end']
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
for ln in LN: duck(ln['t'], ln['t'] + ln['dur'], 0.55)
duck(LN[9]['t'] - 1.0, LN[9]['t'] + 1.5, 0.0); duck(LN[13]['t'] + LN[13]['dur'] + 0.3, DUR, 0.0)
mix += music * np.convolve(gain, np.ones(2000) / 2000, 'same')

T = lambda k: LN[k]['t']; E = lambda k: LN[k]['t'] + LN[k]['dur']
for k, ln in enumerate(LN):
    v = rd(f'{P}/{LANG}_{k:02d}.wav'); put(v / max(1e-3, np.abs(v).max()) * 0.85, ln['t'])
put(thump(55, 0.4), T(1) - 0.45, 0.9)                     # the tree lands in his hand
put(sting(), T(2) - 0.3, 0.5)                              # the wedding photo
for t0 in np.arange(T(4) - 0.6, T(4) + 0.2, 0.2): put(rip(0.2) * 0.6, t0)   # taped to the tree
put(tone(1568, 0.5, (1, 0.3), 0.2) * 0.2, E(4) + 0.1)
for i in range(6): put(rip(0.18) * 0.45, T(6) - 1.2 + 0.2 * i)               # lametta strips
for t0 in (E(8) + 0.3, E(8) + 1.4): put(rip(0.9), t0)                       # the door X
for t0 in np.arange(T(9) + 0.4, T(10) + 0.2, 0.6): put(thump(90, 0.15) * 0.4, t0)  # dragging furniture
put(crash(), T(10) - 0.9, 0.8)
put(tone(523, 0.25) * 0.3, T(11) - 1.0); put(tone(392, 0.6) * 0.3, T(11) - 0.7)  # glue reveal: sad toot
put(rip(0.4), T(12) - 0.35, 1.0)                           # mouth tape
put(thump(40, 0.5), E(13) + 0.3, 1.0); put(rip(0.6), E(13) + 0.35, 0.9)       # slap on the lens
mix = np.clip(mix / max(1.0, np.abs(mix).max() / 0.95), -1, 1)
w = wave.open(OUTW, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
