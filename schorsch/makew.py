#!/usr/bin/env python3
"""Schorsch, episode 'beene' (Beim Waxing): shots cut on the voices. python3 schorsch/makew.py [voice dir] -> schorsch/idiot.json. *word* = coloured caption word"""
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); vd = sys.argv[1] if len(sys.argv) > 1 else None; FPS = 30
L = {l['id']: l for l in json.load(open(H + '/werk1_story.json'))['lines']}
CAP = {'h1': 'Hörste dit, Junge?|Dit klingt nach *Jeld.*', 'h2': 'Guten Tag, ich ...', 'h3': 'Motor? *Im Arsch.*', 'h4': 'Jetriebe? *Im Arsch.*', 'h5': 'Bremsen? *Im Arsch.*', 'h6': 'Sitze? *Ooch im Arsch.*', 'h7': 'Ich wollte nur fragen,|wo die *Post* ist.', 'h8': 'Die Post?|*Ooch im Arsch.*', 'm1': 'Er *quietscht*|ein bisschen.', 'm2': 'Ach du *Scheiße.*|Wer hat denn *dit* jemacht?', 'm3': 'Die Werkstatt *Müller.*', 'm4': '*Stümper.*', 'm5': 'Und die *Bremsen?*', 'm6': 'Mein *Schwager.*', 'm7': '*Stümper.*', 'm8': 'Und *dit* hier?', 'm9': 'Das ist *ab Werk.*', 'm10': '*Ooch* Stümper.', 'm11': 'Merk dir dit, Junge.|In janz Berlin jibt et|nur *een’* richtijen Mechaniker.', 'm12': 'Und wo *arbeitet* der?', 'r1': 'So. *Fertig.*', 'r2': 'Ist er *repariert?*', 'r3': 'Nee.|Jetzt hab ich’n|*komplett kaputt* jemacht.', 'r4': 'Er hat doch nur|*gequietscht!*', 'r5': 'Und?|*Quietscht* er noch?', 'r6': '*Nein.*', 'r7': 'Na *also.*', 'r8': 'Und was *kostet* das?', 'r9': 'Reparieren *hundert.*|Kaputt machen *zweehundert.*|Is ja ooch *mehr Arbeit.*', 'r10': 'Und wie komm ich jetzt|nach *Hause?*', 'r11': 'Mit’m *Bus.*|Uff Autos is ja|keen *Verlass.*', 'e1': '*Dreitausend.*', 'e2': 'Aber der ist *NEU!*', 'e3': 'Denn is er|*neu* im Arsch.'}
rep = {r['id']: r for r in json.load(open(vd + '/report.json'))} if vd else {}
dur = lambda i: rep[i]['dur'] if i in rep else .35 + .062 * len(L[i]['say'])
t = 0; shots, lines = [], []
def shot(id, pre, ls, post, **k):
    global t; s = dict(id=id, t0=round(t, 3), **k); x = t + pre
    for l in ls: s['l' + l] = round(x - t, 3); lines.append(dict(id=l, who=L[l]['who'], t0=round(x, 3), t1=round(x + dur(l), 3))); x += dur(l) + .12
    s['t1'] = round((x - .12 if ls else x) + post, 3); shots.append(s); t = s['t1']
P = .22      # breath between two lines, neither long nor extremely short
shot('kommt', .3, ['h1'], .35); shot('tag', .12, ['h2'], .0); shot('motor', .03, ['h3'], .02); shot('getriebe', .03, ['h4'], .02); shot('bremsen', .03, ['h5'], .02); shot('sitze', .05, ['h6'], .12); shot('post', .15, ['h7'], .2); shot('postarsch', .3, ['h8'], .45)
shot('titel', 1.5, [], 0); shot('quietscht', .25, ['m1'], .4); shot('scheisse', .3, ['m2'], .12); shot('mueller', .1, ['m3'], .12); shot('stuemper1', .14, ['m4'], .16); shot('undbremsen', .1, ['m5'], .1); shot('schwager', .1, ['m6'], .12); shot('stuemper2', .1, ['m7'], .16)
shot('unddit', .2, ['m8'], .15); shot('abwerk', .1, ['m9'], .15); shot('stuemper3', .3, ['m10'], .6); shot('merk', .25, ['m11'], .2); shot('wo', .2, ['m12'], .25); shot('blickben', 1.1, [], 0)
shot('arbeit', 2.2, [], 0); shot('fertig', .15, ['r1'], .15); shot('repariert', .1, ['r2'], .2); shot('kaputt', .75, ['r3'], .35); shot('nurgequ', .1, ['r4'], .15); shot('quietschtnoch', .15, ['r5'], .15); shot('nein', .75, ['r6'], .2); shot('naalso', .12, ['r7'], .3)
shot('waskostet', .15, ['r8'], .15); shot('preis', .2, ['r9'], .3); shot('nachhause', .15, ['r10'], .15); shot('bus', .25, ['r11'], 1.0); shots[-1]['dr11'] = round(dur('r11'), 3)
shot('dreit', .15, ['e1'], .15); shot('neu', .1, ['e2'], .15); shot('neuarsch', .4, ['e3'], .5); shot('schwarz', .7, [], 0)
VO = set()      # told by him, nobody moves the lips
env = {k: np.zeros(int(t * FPS) + 2) for k in 'SLKF'}; caps = []
for l in lines:
    r = rep.get(l['id']); f = r and f"{vd}/{r['id']}_{r['voice']}.mp3"
    if f: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32); n = 24000 // FPS; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .8 * (l['id'] not in VO)
    else: e = np.abs(np.sin(np.arange(int((l['t1'] - l['t0']) * FPS)) * .9))
    a = int(l['t0'] * FPS); m = min(len(e), len(env['S']) - a); env[l['who']][a:a + m] = np.maximum(env[l['who']][a:a + m], e[:m]); c = CAP[l['id']].split('|'); D = l['t1'] - l['t0']; nw = [len(q.split()) for q in c]; W = r['words'] if r else []; cuts = [0]; done = 0
    for q in nw[:-1]: done += q; cuts.append(W[done][0] if len(W) == sum(nw) else D * sum(len(z) for z in c[:len(cuts)]) / sum(len(z) for z in c))
    # two parts share one picture when both fit
    for i, q in enumerate(c): caps.append(dict(s=q, who=l['who'], t0=round(l['t0'] + cuts[i], 3), t1=round(l['t0'] + (cuts[i + 1] if i + 1 < len(c) else D + .2), 3)))
q_ = next(q for q in shots if q['id'] == 'titel'); caps.append(dict(s='*Zwei Stunden vorher*', who='', t0=q_['t0'] + .1, t1=q_['t1'])); caps.sort(key=lambda c: c['t0'])
for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
for c in caps: c['t1'] = min([c['t1']] + [q['t1'] for q in shots if q['t0'] <= c['t0'] < q['t1']])      # no caption hangs over into the next shot
json.dump(dict(format='short', fps=FPS, video_seconds=round(t, 3), files={l['id']: f"{rep[l['id']]['id']}_{rep[l['id']]['voice']}.mp3" for l in lines if l['id'] in rep}, shots=shots, lines=lines, caps=caps, env={k: [round(float(v), 3) for v in x] for k, x in env.items()}), open(H + '/werk1.json', 'w'), ensure_ascii=False); print(round(t, 2), [(s['id'], s['t0']) for s in shots])
