#!/usr/bin/env python3
"""Checks EVERY line of a take on its own (a whole-file average hides a whispered word): python3 schorsch/takecheck.py <take.mp3>... Segments between pauses: voiced share, pitch, loudness, low/high energy. Bad = voiced < .7, quieter than -16 dB or low/high < 7."""
import sys, subprocess, json, os, numpy as np, pyworld as pw
for p in sys.argv[1:]:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f64le', '-ac', '1', '-ar', '24000', '-'], capture_output=True).stdout, np.float64); x = np.append(x, np.zeros(480)); f, t = pw.harvest(x, 24000, f0_floor=60, f0_ceil=500); e = np.array([np.sqrt(np.mean(x[int(q * 24000):int(q * 24000) + 480] ** 2) + 1e-12) for q in t]); on = e > 10 ** (-42 / 20); W = json.load(open(os.path.dirname(p) + '/words.json')).get(os.path.basename(p), []); g = []; print(p)
    for i in np.flatnonzero(on):
        if g and (i - g[-1][1]) * .005 < .3: g[-1][1] = i
        else: g.append([i, i])
    for a, b in g:
        if (b - a) * .005 < .12: continue
        ee, ff = e[a:b + 1], f[a:b + 1]; o = ee > np.percentile(ee, 95) * .15; v = (ff > 0) & o; z = x[int(t[a] * 24000):int(t[b] * 24000) + 480]; X = np.abs(np.fft.rfft(z)); q = np.fft.rfftfreq(len(z), 1 / 24000); lh = 10 * np.log10((X[(q > 80) & (q < 900)] ** 2).sum() / (X[(q > 2000) & (q < 8000)] ** 2).sum()); vs = v.sum() / max(1, o.sum()); db = 20 * np.log10(np.percentile(ee, 95)); print('  %5.2f-%5.2f  voiced %.2f  %4.0f Hz  %5.1f dB  l/h %5.1f %s %s' % (t[a], t[b], vs, np.median(ff[v]) if v.any() else 0, db, lh, 'BAD' if vs < .7 or db < -16 or lh < 7 else '   ', ' '.join(w[2] for w in W if w[1] > t[a] + .05 and w[0] < t[b] - .05)))
