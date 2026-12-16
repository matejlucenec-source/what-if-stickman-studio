"""Background music for nowMation. If music/<mood>/*.mp3|wav files exist (tracks you are allowed to use), one is picked.
Otherwise a soft, original piano + pad score is synthesized (no licence issues, never the same twice)."""
import glob, os, random, subprocess
import numpy as np
from scipy.signal import fftconvolve

SR = 48000
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
MOODS = {   # chord progressions (root names + minor flag), tempo in seconds per chord
    'tension':  ([('A', 1), ('F', 0), ('D', 1), ('E', 0)], 3.2),
    'sad':      ([('A', 1), ('F', 0), ('C', 0), ('G', 0)], 3.6),
    'wonder':   ([('C', 0), ('G', 0), ('A', 1), ('F', 0)], 3.4),
    'warm':     ([('F', 0), ('C', 0), ('G', 0), ('A', 1)], 3.4),
    'mystery':  ([('D', 1), ('A#', 0), ('G', 1), ('A', 0)], 3.8),
}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def piano(f, dur, vel=0.5):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 2.2) * (1 - np.exp(-t * 400))
    s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * k * 0.8) for k, a in ((1, 1), (2, 0.45), (3, 0.18), (4, 0.08)))
    return (s * env * vel).astype(np.float32)


def pad(f, dur):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2)
    s = sum(np.sin(2 * np.pi * f * d * t + d) for d in (0.996, 1.0, 1.004)) / 3
    return (s * env * 0.12).astype(np.float32)


def reverb(x, secs=2.8, mix=0.35, seed=0):
    rng = np.random.default_rng(seed); n = int(secs * SR)
    ir = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / SR * 3.0).astype(np.float32)
    ir /= np.abs(ir).sum() ** 0.5 * 6
    wet = fftconvolve(x, ir)[:len(x)]
    return (1 - mix) * x + mix * wet.astype(np.float32)


def synth(total, mood='sad', seed=0):
    rnd = random.Random(seed)
    prog, step = MOODS.get(mood, MOODS['sad'])
    n = int((total + 4) * SR); out = np.zeros(n, np.float32)
    i, t0 = 0, 0.0
    while t0 < total + 2:
        root, minor = prog[i % len(prog)]
        r = NOTE[root]; third = r + (3 if minor else 4); fifth = r + 7
        names = list(NOTE)
        chord = [names[r], names[third % 12], names[fifth % 12]]
        # pad (low chord)
        for k, nm in enumerate(chord):
            seg = pad(hz(nm, 3 if k else 2), step + 1.5); a = int(t0 * SR); out[a:a + len(seg)] += seg[:max(0, n - a)]
        # piano arpeggio, gentle and sparse
        pattern = [0, 1, 2, 1] if mood != 'tension' else [0, 2, 0, 2]
        for j in range(4):
            if rnd.random() < 0.15: continue
            nm = chord[pattern[j]]; octv = 4 + (1 if (j == 2 and rnd.random() < 0.5) else 0)
            seg = piano(hz(nm, octv), 2.6, 0.22 + rnd.random() * 0.08)
            a = int((t0 + j * step / 4) * SR); out[a:a + len(seg)] += seg[:max(0, n - a)]
        if mood == 'tension':   # soft low pulse
            for j in range(4):
                seg = piano(hz(chord[0], 1), 0.8, 0.35); a = int((t0 + j * step / 4) * SR); out[a:a + len(seg)] += seg[:max(0, n - a)]
        t0 += step; i += 1
    out = reverb(out, seed=seed)
    out /= max(1e-6, np.abs(out).max()); out *= 0.5
    fade = int(2.5 * SR); out[int(total * SR) - fade:int(total * SR)] *= np.linspace(1, 0, fade); out[int(total * SR):] = 0
    return out[:int(total * SR)]


def load_track(path, total):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    if len(x) < total * SR: x = np.tile(x, int(total * SR / max(1, len(x))) + 1)
    x = x[:int(total * SR)]; fade = int(2.5 * SR); x[-fade:] *= np.linspace(1, 0, fade)
    return x / max(1e-6, np.abs(x).max()) * 0.5


def music(total, mood, seed, root='music'):
    files = sorted(glob.glob(os.path.join(root, mood, '*.mp3')) + glob.glob(os.path.join(root, mood, '*.wav')))
    if files: return load_track(random.Random(seed).choice(files), total)
    return synth(total, mood, seed)
