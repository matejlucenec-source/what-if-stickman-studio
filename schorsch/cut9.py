"""Hand-made cut list of the played salon scenes: python3 schorsch/cut9.py <out dir> <episode>. Every line = pieces of a take [scene, from, to]; between pieces a short breath."""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; os.makedirs(out, exist_ok=True); SR = 48000
EP = sys.argv[2]
S4 = {'i1': '.28 1.14 1.64 2.44 2.8 3.5', 'i2': '5.36 6.98 7.98 9.04', 'i3': '9.78 10.54', 'i5': '13.86 14.62', 'i6': '15.52 16.62', '3': '20.06 20.48', '5': '25.48 26.62 27.14 28.62', '6a': '30.64 31.74', '7': '34.18 36.0', '8c': '40.22 40.5 41.34 41.86 42.7 43.26', '8e': '45.7 47.0', '8a': '47.7 48.76', '9': '50.98 52.0', '10a': '55.56 55.82 57.1 57.96', '13': '60.3 60.84', '15': '64.32 64.7', 'h1': '69.1 70.5', '18': '73.14 73.4', '20': '74.58 74.86', '22': '77.78 78.38', '26': '82.56 83.14', '28': '86.94 88.06', '30': '90.58 90.84 92.26 93.14'}
# Schorsch = one single take (salon4), the others keep their played scenes (salon3)
CUTS = {'salon4': {**{k: 's ' + v for k, v in S4.items()}, 'i4': 'a 9.1 9.94', '1': 'd .26 1.26 1.58 2.72', '2': 'b .1 1.5', '4': 'b 2.8 5.76', '6': 'b 9.32 9.9', '6b': 'b 11.62 12.52', '8': 'b 14.46 16.32', '8d': 'b 18.78 19.66', '8b': 'b 22.68 23.18', '10': 'b 24.64 26.64', '12': 'c .28 .96', '14': 'c 2.98 4.12', '16': 'c 8.0 10.9', '17': 'c 12.92 14.16', 'h2': 'c 18.78 20.22', '27': 'e .16 1.36 2.32 2.82', '29': 'f .26 1.32', '25': 'd 15.84 16.84'}}
CUTS['stelle4'] = {**{k: 's ' + v for k, v in {'i1': '.14 .82 1.44 2.66 3.14 3.92', '2': '6.66 7.36', '4b': '9.74 10.46', '4c': '10.74 11.74', '6': '13.64 13.92', '8': '15.3 15.66', '10': '17.64 18.72', '11': '19.12 19.68 20.28 20.78', '15': '23.88 24.48', '17': '26.8 27.02', '20': '28.62 29.16', '22': '29.5 29.72 30.02 30.78'}.items()},
 '1': 'a 8.46 10.8', '3': 'a 13.62 13.9 14.94 15.24', '4': 'a 16.08 16.38 18.82 19.68', '5': 'a 24.42 25.96', '7': 'a 27.94 28.95', '9': 'a 30.92 32.68', '16': 'f16 0 2.05', '18': 'f18 0 .8', '19': 'f19 0 1.2', '12': 'k .08 .82', '13': 'k 1.34 3.16', '14': 'k 3.42 4.7', '21': 'k 4.98 5.38 5.58 6.68'}
CUTS['salon5'] = {**{k: 's ' + v for k, v in {'n1': '.18 1.8', 'v1': '2.14 2.9 3.28 3.94', 'a1': '6.0 6.36 6.62 6.94', 'n2': '7.3 8.32 8.58 9.52', 's1': '13.24 13.82', 'z1': '14.06 14.3 14.84 15.36', 's2': '15.6 16.1 16.54 17.7', 'z2': '17.9 18.84', 's3': '19.16 20.24', 'z3': '20.42 21.5', 's4': '21.76 22.44', 'z4': '22.7 23.62', 's5': '23.96 24.36 24.7 25.16', 's6': '26.68 27.24 27.46 28.18', 's7': '28.48 29.7', 'z5': '29.98 30.76', 's8': '31.16 31.98', 'z6': '32.28 33.16', 'z7': '33.46 34.62', 's9': '36.06 37.06'}.items()}, '16': 'c 8.0 10.9', 'v2': 'b .32 2.18', 'c1': 'b 3.22 3.46 4.44 5.92', 'c2': 'b 6.62 6.78 6.96 7.92 9.0 9.68', 'c2b': 'b 12.86 14.04', 'c3': 'b 15.5 15.86 16.2 17.26', 'c3b': 'b 18.56 19.24', 'b2': 'b 20.62 21.62'}
CUT = dict(CUTS[EP])
SRC = {'salon4': {**{k: f'salon3/szene_{k}' for k in 'abcdefg'}, 's': 'salon4/szene_alles', 'h': 'salon4c/szene_h'}, 'salon5': {'s': 'salon5/szene_alles', 'c': 'salon3/szene_c', 'b': 'salon5b/szene_b'}, 'stelle4': {'s': 'stelle4/szene_alles', 'a': 'stelle3/szene_a', 'k': 'stelle4k/szene_k', **{f'f{i}': f'stelle3/{i}_Iapetus' for i in (16, 18, 19)}}}[EP]; EX = f'{H}/voice/{EP}/extra.json'; CUT.update(json.load(open(EX)) if os.path.exists(EX) else {})
GAP = {('salon5', 'c2'): .16, ('salon5', 'c3'): .14, ('salon5', 's6'): .28, ('salon5', 'a1'): .3, ('salon5', 'n2'): .35, ('salon4', 'i1'): .24, ('salon4', '27'): .45, ('salon4', '10a'): .35, ('salon4', '30'): .45, ('salon4', '8c'): .26, ('salon4', '21'): .25, ('salon4', '23'): .12, ('stelle4', 'i1'): .24, ('stelle4', '3'): .16, ('stelle4', '4'): .5, ('stelle4', '11'): .4, ('stelle4', '22'): .35, ('stelle4', '21'): .1}
rd = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
A = {k: rd(f'{H}/voice/{v}.mp3') for k, v in SRC.items() if os.path.exists(f'{H}/voice/{v}.mp3')}; rep = []; J = json.load(open(f'{H}/{EP}_story.json')); V = {k: v[0] for k, v in J['voices'].items()}
L = J['lines']
for l in L:
    c = CUT.get(l['id'])
    if not c: print('open', l['id']); continue
    q = c.split(); x = A[q[0]]; b = [float(v) for v in q[1:]]; y = []
    for i in range(0, len(b), 2):
        z = x[max(0, int((b[i] - .06) * SR)):int((b[i + 1] + .1) * SR)].copy(); k = SR // 50; z[:k // 2] *= np.linspace(0, 1, k // 2); kk = SR // 3 if l['id'] == '16' else k; z[-kk:] *= np.linspace(1, 0, kk)
        if i: y.append(np.zeros(int(GAP.get((EP, l['id']), .22) * SR), np.float32))
        y.append(z)
    y = np.concatenate(y); f = f"{l['id']}_{V[l['who']]}.mp3"; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', f'{out}/{f}'], input=y.astype(np.float32).tobytes(), check=True); rep.append(dict(id=l['id'], voice=V[l['who']], say=l['say'], heard='', dur=round(len(y) / SR, 2), route='take', words=[]))
json.dump(rep, open(out + '/report.json', 'w'), ensure_ascii=False)
