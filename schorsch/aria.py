"""Puts his spoken-sung take exactly on the tune of "La donna e mobile" (Verdi 1851, public domain): python3 schorsch/aria.py <voice dir>. Writes l1..l3 and corrects report.json"""
import json, os, subprocess, sys, numpy as np, pyworld as pw
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; SR = 24000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', H + '/voice/werk2o/S_S4b_opera1.mp3', '-f', 'f64le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float64); f, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=600); sp = pw.cheaptrick(x, f, t, SR); ap = pw.d4c(x, f, t, SR); Q = .4
# syllable: from, to in the take, length in eighths, semitones above A2
N = [(.16, .60, 1, 11), (.60, 1.37, 1, 11), (1.37, 1.70, 1, 11), (1.70, 2.09, 1.5, 14), (2.09, 2.22, .5, 12), (2.22, 2.78, 1, 9), (2.95, 3.07, .5, 9), (3.07, 3.31, .5, 9), (3.31, 3.48, 1, 9), (3.48, 3.65, 1, 9), (3.65, 3.83, 1.5, 12), (3.83, 4.05, .5, 11), (2.22, 2.80, 2.4, 7)]
ix, F = [], []
for a, b, d, m in N:
    n = int(round(d * Q / .005)); s = np.linspace(a, b, n, endpoint=False); i = np.clip((s / .005).astype(int), 0, len(f) - 1); ix += list(i); tt = np.arange(n) * .005; vib = .45 * np.sin(2 * np.pi * 5.6 * tt) * np.clip((tt - .16) * 5, 0, 1); F += list(np.where(f[i] > 0, 1, 0) * 110 * 2 ** ((m + vib) / 12))
ix = np.array(ix); F = np.array(F); L = np.log2(np.maximum(F, 1)); v = F > 0; g = np.interp(np.arange(len(F)), np.flatnonzero(v), L[v]); g = np.convolve(np.pad(g, 5, 'edge'), np.ones(11) / 11, 'valid'); F = np.where(v, 2 ** g, 0)
y = pw.synthesize(F, sp[ix].copy(order='C'), ap[ix].copy(order='C'), SR); y /= np.abs(y).max() * 1.1; y[-2400:] *= np.linspace(1, 0, 2400)
R = [r for r in json.load(open(out + '/report.json')) if r['id'] not in ('l1', 'l2', 'l3')]
for k, a, b in (('l1', 0, 3 * Q), ('l2', 3 * Q, 6 * Q), ('l3', 6 * Q, len(y) / SR)): z = y[int(a * SR):int(b * SR)]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', f'{out}/{k}_S4b.wav'], input=z.tobytes(), check=True); os.replace(f'{out}/{k}_S4b.wav', f'{out}/{k}_S4b.mp3'); R.append(dict(id=k, voice='S4b', say='', heard='', dur=round(len(z) / SR, 3), route='aria', words=[]))
json.dump(R, open(out + '/report.json', 'w'), ensure_ascii=False); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', H + '/voice/werk2o/aria_fertig.mp3'], input=y.tobytes(), check=True); print(len(y) / SR)
