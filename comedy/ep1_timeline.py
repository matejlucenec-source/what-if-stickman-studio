"""Split the two dialogue tracks (de.wav, sk.wav) into the 14 lines and build one shared timeline (seconds) for the picture.
python3 ep1_timeline.py vo_dir out_dir"""
import json, sys, wave, numpy as np, subprocess, os
VO, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = json.load(open(VO + '/lines.json'))
PRE = [0.5, 0.35, 0.5, 0.15, 1.2, 0.6, 1.4, 0.6, 0.25, 2.6, 4.2, 0.35, 1.5, 0.25]   # action time before each line
TAIL = 2.6                                                                                  # the camera slap after the last line
SR = 44100


def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def split(x, texts):
    hop = int(0.02 * SR); n = len(x) // hop
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1)); sil = rms < 10 ** (-38 / 20)
    gaps = []; i = 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            if i > 0 and j < n and j - i >= 4: gaps.append(((i + j) / 2 * hop, (j - i) * hop))
            i = j
        else: i += 1
    lens = np.array([max(4, len(t)) for t in texts], float); exp = np.cumsum(lens)[:-1] / lens.sum() * len(x)
    cuts, used = [], set()
    for e in exp:   # nearest free silent gap to where the text length says the line should end; longer gaps preferred
        best = min((g for g in gaps if g[0] not in used and (not cuts or g[0] > cuts[-1])), key=lambda g: abs(g[0] - e) - 0.6 * g[1], default=None)
        if best is None: best = (e, 0)
        used.add(best[0]); cuts.append(best[0])
    b = [0] + [int(c) for c in cuts] + [len(x)]
    segs = []
    for a, c in zip(b[:-1], b[1:]):
        s = x[a:c]; nz = np.where(np.abs(s) > 0.02)[0]
        segs.append(s[max(0, nz[0] - 800):min(len(s), nz[-1] + 1600)] if len(nz) else s)
    return segs


durs = {}
for lang, col in (('de', 1), ('sk', 2)):
    x = rd(f'{VO}/{lang}.wav'); segs = split(x, [l[col] for l in LINES]); durs[lang] = [len(s) / SR for s in segs]
    for k, s in enumerate(segs):
        w = wave.open(f'{OUT}/{lang}_{k:02d}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(s, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    print(lang, [round(d, 2) for d in durs[lang]])
t, T = 0.0, []
for k in range(len(LINES)):
    t += PRE[k]; d = max(durs['de'][k], durs['sk'][k]); T.append({'who': LINES[k][0], 'de': LINES[k][1], 'sk': LINES[k][2], 't': round(t, 3),
                                                                   'dur': round(d, 3), 'dde': round(durs['de'][k], 3), 'dsk': round(durs['sk'][k], 3)}); t += d
json.dump({'lines': T, 'end': round(t + TAIL, 3)}, open(f'{OUT}/timeline.json', 'w'), ensure_ascii=False, indent=1)
print('TOTAL', round(t + TAIL, 2))
