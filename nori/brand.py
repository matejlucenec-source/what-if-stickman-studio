#!/usr/bin/env python3
"""The channel's sound: one music bed used under every video, and a short signature sting (sonic logo).

    python3 brand.py            # writes assets/brand/music_loop.wav and assets/brand/sting.wav

Both are original, synthesized here (no samples), so they are the same in every video and free to use.
Music: C major, 112 bpm, C-G-Am-F pop progression; plucked bass, marimba-like plucks, glockenspiel hook,
soft pad, kick, clap and shaker. 8 bars, built to loop seamlessly.
Sting: a rising glockenspiel arpeggio with a shimmer and a soft whoosh, about 2 s.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'audio'))
from dsp import SR, ns, tt, rng, pan, place, lp, hp, write_wav, make_ir, convolve_st, fades
import instruments as I

OUT = os.path.join(HERE, 'assets', 'brand'); os.makedirs(OUT, exist_ok=True)
BPM = 112; BEAT = 60 / BPM; BAR = 4 * BEAT
PROG = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [57, 60, 64]), (41, [57, 60, 65])]   # C G Am F
HOOK = [[72, None, 76, None, 79, 76, None, 74], [74, None, 71, None, 74, None, None, None],
        [72, None, 76, None, 81, 79, 76, None], [77, None, 76, None, 74, 72, None, None]]
m2f = I.m2f

def kick(r):
    t = tt(0.35); f = 45 + 90 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * 0.9

def clap(r):
    t = tt(0.25); n = r.standard_normal(len(t))
    env = sum(np.exp(-np.clip(t - d, 0, None) / 0.012) * (t >= d) for d in (0, 0.011, 0.022)) * 0.5 + np.exp(-t / 0.08) * 0.4
    return hp(lp(n, 3500), 900) * env * 0.5

def shaker(r):
    t = tt(0.09); return hp(r.standard_normal(len(t)), 6000) * np.exp(-t / 0.025) * 0.18

def music(bars=8, seed=5):
    r = rng(seed); dur = bars * BAR; buf = np.zeros((2, ns(dur + 2)))
    for b in range(bars):
        t0 = b * BAR; root, chord = PROG[b % 4]
        for k, semi in enumerate([0, 0, 7, 12, 0, 7, 0, 12]):   # bass on eighths
            if k in (1, 5): continue
            place(buf, I.pluck(m2f(root - 12 + semi), 0.75, r, 0.6, 0.3), t0 + k * BEAT / 2, 0.55)
        for k in range(8):   # off-beat chord plucks
            if k % 2 == 1:
                for j, n in enumerate(chord): place(buf, pan(I.pluck(m2f(n), 0.4, r, 0.5, 0.75), (j - 1) * 0.5), t0 + k * BEAT / 2 + j * 0.006, 0.28)
        place(buf, I.pad([m2f(n - 12) for n in chord], BAR, 0.35, r, att=0.3, rel=0.4, warm=1200), t0, 0.12)
        if b >= 4 or True:
            mel = HOOK[b % 4]
            for k, n in enumerate(mel):
                if n is not None and b >= 2: place(buf, pan(I.glock(m2f(n), 0.5, r, 1.2), 0.25), t0 + k * BEAT / 2, 0.16)
        for q in range(4):
            place(buf, kick(r), t0 + q * BEAT, 0.6)
            if q in (1, 3): place(buf, pan(clap(r), -0.1), t0 + q * BEAT, 0.45)
            for e in (0, 1): place(buf, pan(shaker(r), 0.35), t0 + q * BEAT + e * BEAT / 2, 0.5 if e else 0.3)
    ir = make_ir(0.9, seed, pre=0.01, hf=0.6)
    wet = convolve_st(buf, ir)[:, :buf.shape[1]]
    y = buf + 0.12 * wet
    # wrap the tail into the start so the loop is seamless
    L = ns(dur); tail = y[:, L:]; y = y[:, :L].copy(); y[:, :tail.shape[1]] += tail
    return y / np.abs(y).max() * 0.85

def sting(seed=9):
    r = rng(seed); buf = np.zeros((2, ns(2.6)))
    for k, n in enumerate([72, 76, 79, 84, 88]):
        place(buf, pan(I.glock(m2f(n), 0.75, r, 1.6), -0.5 + k * 0.25), 0.05 + k * 0.075, 0.5)
        place(buf, pan(I.pluck(m2f(n - 12), 0.6, r, 0.6, 0.8), 0.4 - k * 0.2), 0.05 + k * 0.075, 0.25)
    place(buf, I.triangle(0.5, r, 1.8, 2640.0), 0.42, 0.35)
    place(buf, I.pad([m2f(60), m2f(64), m2f(67), m2f(72)], 1.6, 0.5, r, att=0.25, rel=0.9, warm=2500), 0.35, 0.3)
    w = hp(lp(r.standard_normal(ns(0.5)), 4000), 400) * np.sin(np.linspace(0, np.pi, ns(0.5))) ** 2 * 0.25
    place(buf, w, 0.0, 1.0)
    place(buf, kick(r), 0.35, 0.5)
    ir = make_ir(1.4, seed, pre=0.015, hf=0.7)
    y = buf + 0.25 * convolve_st(buf, ir)[:, :buf.shape[1]]
    return fades(y / np.abs(y).max() * 0.9, 0.002, 0.4)

if __name__ == '__main__':
    write_wav(os.path.join(OUT, 'music_loop.wav'), music(), bits=16)
    write_wav(os.path.join(OUT, 'sting.wav'), sting(), bits=16)
    print('->', OUT)
