#!/usr/bin/env python3
"""Does somebody whisper? Share of the loud frames that have a real tone (0..1). Normal speech in these voices: above ~.6. python3 schorsch/voiced.py <mp3>..."""
import subprocess, sys, numpy as np
def load(p, a=None, b=None): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.float32); return x[int((a or 0) * 16000):int(b * 16000) if b else None]
def voiced(x):
    n = 640; fr = [x[i:i + n] - x[i:i + n].mean() for i in range(0, len(x) - n, 320)]; e = np.array([np.sqrt((q ** 2).mean()) for q in fr]); th = np.percentile(e, 95) * .2; r = []
    for q, v in zip(fr, e):
        if v < th: continue
        c = np.correlate(q, q, 'full')[n - 1:] / np.arange(n, 0, -1); r.append(c[45:230].max() / (c[0] + 1e-9))
    return float(np.mean(np.array(r) > .5)) if r else 0., float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9))
if __name__ == '__main__':
    for p in sys.argv[1:]: v, d = voiced(load(p)); print(f'{v:.2f}  {d:.0f} dB  {p}')
