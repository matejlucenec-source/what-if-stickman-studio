"""Hand-made cut list of the played salon scenes: python3 schorsch/cut8.py <out dir>. Every line = pieces of a take [scene, from, to]; between pieces a short breath."""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; os.makedirs(out, exist_ok=True); SR = 48000
CUT = {'i1': 'a .32 1.04 1.64 2.34', 'i2': 'a 2.96 5.64', 'i3': 'a 6.38 7.26', 'i4': 'a 7.96 8.94', 'i5': 'a 10.58 11.26', 'i6': 'a 11.88 12.76', '2': 'b .28 .56 1.28 2.04', '3': 'b 2.62 3.26', '4': 'b 3.82 5.0 5.7 7.82', '5': 'b 8.54 9.78 10.56 12.16', '6': 'b 13.02 13.66', '6a': 'b 14.42 15.76', '6b': 'b 16.54 17.78', '7': 'b 18.62 20.4', '8': 'b 21.1 22.32', '8c': 'b 23.04 23.98', '8d': 'b 24.6 25.64', '8e': 'b 26.52 27.5', '8a': 'b 28.26 29.44', '8b': 'b 30.18 30.7', '9': 'b 31.54 32.68', '10': 'b 33.52 34.16 34.78 35.78', '10a': 'b 36.62 37.72', '12': 'c .26 1.0', '13': 'c 1.9 2.46', '14': 'c 3.54 5.12', '15': 'c 6.02 6.92', '16': 'c 7.52 8.32', '17': 'c 9.1 10.04', '18': 'c 11.02 11.5', '20': 'c 15.34 15.8', '1': 'd .26 1.14 1.48 2.36', '21': 'd 3.32 3.98 9.6 10.7', '22': 'd 12.36 12.98', '23': 'd 14.0 14.18 15.24 15.94', '24': 'd 17.8 18.78', '25': 'd 20.38 20.52 23.3 24.08', '26': 'd 31.72 32.38', '27': 'e .9 1.7 2.56 3.12', '28': 'e 3.86 5.76', '29': 'f .26 1.32', '30': 'f 2.4 3.02 4.58 5.9'}
GAP = {'23': .08, '25': .1, '5': .32, '30': .4, '4': .22}
rd = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
A = {k: rd(f'{H}/voice/salon/szene_{k}.mp3') for k in 'abcdef'}; V = {'S': 'Algenib', 'Z': 'Kore', 'C': 'Aoede', 'L': 'Puck'}; rep = []
L = json.load(open(H + '/salon_lines.json'))['lines']
if os.path.exists(H + '/voice/salonb/szene_g.mp3'): A['g'] = rd(H + '/voice/salonb/szene_g.mp3'); CUT['g1'] = 'g .26 1.14'; CUT['19'] = open(H + '/voice/salonb/cut.txt').read().strip() if os.path.exists(H + '/voice/salonb/cut.txt') else None
for l in L:
    c = CUT.get(l['id'])
    if not c: print('open', l['id']); continue
    q = c.split(); x = A[q[0]]; b = [float(v) for v in q[1:]]; y = []
    for i in range(0, len(b), 2):
        z = x[max(0, int((b[i] - .06) * SR)):int((b[i + 1] + .1) * SR)].copy(); k = SR // 50; z[:k // 2] *= np.linspace(0, 1, k // 2); z[-k:] *= np.linspace(1, 0, k)
        if i: y.append(np.zeros(int(GAP.get(l['id'], .18) * SR), np.float32))
        y.append(z)
    y = np.concatenate(y); f = f"{l['id']}_{V[l['who']]}.mp3"; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', f'{out}/{f}'], input=y.astype(np.float32).tobytes(), check=True); rep.append(dict(id=l['id'], voice=V[l['who']], say=l['say'], heard='', dur=round(len(y) / SR, 2), route='take', words=[]))
json.dump(rep, open(out + '/report.json', 'w'), ensure_ascii=False)
