"""Hand-made cut list of the played salon scenes: python3 schorsch/cut8.py <out dir> <salon3|stelle3>. Every line = pieces of a take [scene, from, to]; between pieces a short breath."""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; os.makedirs(out, exist_ok=True); SR = 48000
EP = sys.argv[2]      # salon3 | stelle3
CUTS = {'salon3': {'i1': 'a .48 .82 1.66 2.24 2.56 3.14', 'i2': 'a 3.72 5.54 6.1 7.1', 'i3': 'a 8.02 8.76', 'i4': 'a 9.1 9.94', 'i5': 'a 10.3 11.3', 'i6': 'a 11.66 13.0', '2': 'b .1 1.5', '3': 'b 1.76 2.3', '4': 'b 2.8 5.76', '5': 'b 6.06 9.02', '6': 'b 9.32 9.9', '6a': 'b 10.26 11.38', '6b': 'b 11.62 12.52', '7': 'b 12.8 14.2', '8': 'b 14.46 16.32', '8c': 'b 16.6 18.54', '8d': 'b 18.78 19.66', '8e': 'b 19.92 21.22', '8a': 'b 21.48 22.38', '8b': 'b 22.68 23.18', '9': 'b 23.44 24.36', '10': 'b 24.64 26.64', '10a': 'b 26.9 28.36', '12': 'c .28 .96', '13': 'c 1.64 2.2', '14': 'c 2.98 4.12', '15': 'c 6.08 6.62', '16': 'c 8.0 10.9', '17': 'c 12.92 14.16', 'h1': 'c 15.48 17.3', 'h2': 'c 18.78 20.22', '18': 'c 22.9 23.32', 'g1': 'g .3 1.14', '19': 'g 1.84 2.18 2.86 3.74', '20': 'g 6.14 6.58', '1': 'd .26 1.26 1.58 2.72', '21': 'd 3.64 5.36 6.24 6.5 8.7 9.7', '22': 'd 10.94 11.3', '23': 'd 12.42 13.18', '24': 'd 14.04 14.86', '25': 'd 15.84 16.84', '26': 'd 17.88 18.58', '27': 'e .16 1.36 2.32 2.82', '28': 'e 3.72 4.98', '29': 'f .26 1.32', '30': 'f 2.88 3.62 5.2 6.02'},
 'stelle3': {'i1': 'a .34 .76 2.36 2.94 4.32 5.12 6.3 7.7', '1': 'a 8.46 10.8', '2': 'a 12.16 12.92', '3': 'a 13.62 13.9 14.94 15.24', '4': 'a 16.08 16.38 18.82 19.68', '4b': 'a 20.94 21.8', '4c': 'a 22.7 23.54', '5': 'a 24.42 25.96', '6': 'a 26.9 27.12', '7': 'a 27.94 28.95', '8': 'a 29.58 29.94', '9': 'a 30.92 32.68', '10': 'a 33.6 33.98 35.4 35.88', '11': 'b .34 .88 1.64 2.24', '12': 'b 3.22 4.04', '13': 'b 5.38 6.62', '15': 'b 8.62 9.26', '14': 'd .58 2.04', 'h1': 'd 2.68 4.24', '21': 'd 5.14 6.34'}}[EP]; CUT = CUTS
GAP = {('salon3', 'i1'): .24, ('salon3', '30'): .3, ('salon3', '21'): .3, ('salon3', '27'): .45, ('stelle3', 'i1'): .24, ('stelle3', '3'): .16, ('stelle3', '4'): .5, ('stelle3', '10'): .3, ('stelle3', '11'): .4}
rd = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
A = {k: rd(f'{H}/voice/{EP}/szene_{k}.mp3') for k in 'abcdefg' if os.path.exists(f'{H}/voice/{EP}/szene_{k}.mp3')}; rep = []; J = json.load(open(f'{H}/{EP}_lines.json')); V = {k: v[0] for k, v in J['voices'].items()}
L = J['lines']; R0 = {r['id']: r for r in json.load(open(f'{H}/voice/{EP}/report.json'))}
for l in L:
    c = CUT.get(l['id'])
    if not c:
        f = f"{l['id']}_{V[l['who']]}.mp3"; subprocess.run(['cp', f'{H}/voice/{EP}/{f}', out], check=True); rep.append({**R0[l['id']], 'words': []}); continue
    q = c.split(); x = A[q[0]]; b = [float(v) for v in q[1:]]; y = []
    for i in range(0, len(b), 2):
        z = x[max(0, int((b[i] - .06) * SR)):int((b[i + 1] + .1) * SR)].copy(); k = SR // 50; z[:k // 2] *= np.linspace(0, 1, k // 2); kk = SR // 3 if l['id'] == '16' else k; z[-kk:] *= np.linspace(1, 0, kk)
        if i: y.append(np.zeros(int(GAP.get((EP, l['id']), .22) * SR), np.float32))
        y.append(z)
    y = np.concatenate(y); f = f"{l['id']}_{V[l['who']]}.mp3"; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', f'{out}/{f}'], input=y.astype(np.float32).tobytes(), check=True); rep.append(dict(id=l['id'], voice=V[l['who']], say=l['say'], heard='', dur=round(len(y) / SR, 2), route='take', words=[]))
json.dump(rep, open(out + '/report.json', 'w'), ensure_ascii=False)
