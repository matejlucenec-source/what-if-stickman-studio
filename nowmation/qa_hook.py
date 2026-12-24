#!/usr/bin/env python3
"""Quick picture check of a finished video (owner 2026-12-24, ideas from the best channels):
  1. the first second: frame 0 must not be an empty / flat picture, and something must move between 0.0 s and 1.0 s;
  2. no frozen stretch: no 1.5 s (or longer) where the picture does not change at all.
    python3 qa_hook.py video.mp4            -> prints problems (Slovak, for the Telegram note), exit 1 if any
Used by telegram_send.py: problems are sent as one warning line before the video (the video is still delivered)."""
import subprocess, sys
import numpy as np

W, H = 96, 170          # tiny grey frames are enough


def frames(path, fps=4.0, seconds=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if seconds: cmd += ['-t', str(seconds)]
    cmd += ['-vf', f'fps={fps},scale={W}:{H},format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (W * H)
    return np.frombuffer(raw[:n * W * H], np.uint8).reshape(n, H, W).astype(np.float32)


def problems(path):
    out = []
    f = frames(path)
    if len(f) < 4: return ['video sa nedá prečítať']
    f0 = f[0]
    if f0.std() < 12: out.append('prvý záber je skoro prázdny (jedna farba)')
    if np.abs(f[min(4, len(f) - 1)] - f0).mean() < 1.0: out.append('v prvej sekunde sa nič nehýbe')
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))[:-16]   # change between 0.25 s steps (the last 4 s = end card, may hold)
    still, worst, at = 0, 0, 0.0
    for i, v in enumerate(d):
        still = still + 1 if v < 0.15 else 0
        if still > worst: worst, at = still, (i + 1) / 4.0
    if worst * 0.25 >= 1.5: out.append(f'obraz stojí {worst * 0.25:.1f} s (okolo {at:.0f}. sekundy)')
    dd = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2)); dur = len(f) / 4.0      # pacing: big picture changes (cuts) per minute
    cuts = int(((dd > 18) & (np.r_[0, dd[:-1]] <= 18)).sum()); cpm = cuts / max(dur / 60, 0.1)
    if dur > 20 and cpm < 8: out.append(f'málo nových záberov ({cpm:.0f} za minútu, najlepšie kanály majú 10 až 30)')
    return out


if __name__ == '__main__':
    p = problems(sys.argv[1])
    print('\n'.join(p) or 'ok'); sys.exit(1 if p else 0)
