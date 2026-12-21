"""Nori Short: 'Skeleton: what 130 km/h head-first does to you' (EN Get New Infos + SK Naučíme sa). python3 examples/skeleton_scenes.py en|sk
Trend: skeleton racer Tabby Stoecker in Wikipedia top-read (2026-12-21); the subject is the sport, not the athlete.
Sources: Team GB 'Skeleton explained' (up to 140 km/h, ~5 g, chin almost touching the ice, steer with head/shoulders/knees/toes),
The Conversation 2022 (130 km/h, centimetres between chin and ice, knee/shoulder pressure, ~20 corners), The Independent 2026
(4-5 g in corners, chin barely above the ice), Scientific American (shoulders + knee flex the sled; a small head movement pushes it off the line).
Frame 0: the slider face-down on the ice, chin ring + HEAD FIRST! + Nori recoils. Loop: last line = first line.
New props (props2.py): sledder, icetrack."""
import json, sys
TR = {'HEAD FIRST!': 'HLAVOU DOPREDU!', 'NO WHEEL': 'BEZ VOLANTU', 'CURVES!': 'ZÁKRUTY!', '×5 HEAVIER': '×5 ŤAŽŠIE', 'SKELETON': 'SKELETON',
      'GO!': 'ŠTART!', 'FASTEST LINE': 'NAJRÝCHLEJŠIA STOPA', 'km/h': 'km/h'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/skeleton_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, x=0.5, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    SL = lambda **k: dict(type='sledder', **{'x': 0.45, 'y': 0.34, 's': 1.05, 'color': shirt, 'helmet': '#e63946', **k})
    TRK = lambda **k: dict(type='icetrack', **{'x': 0.5, 'y': 0.25, 's': 0.55, 'color': shirt, **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = you, face-down on the sled at speed, chin ring on the ice + HEAD FIRST! + Nori recoils
    f0 = [SL(instant=True, kf={'speed': [(None, 1.0)], 'gap': [(None, 1.0)]}),
          PU('HEAD FIRST!', y=0.08, size=0.085, instant=True, box='#e63946', color='#ffffff'), M(pose='nono', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#14213d', zoom=0.05, cam={'z': [(None, 1.0), (F(0, 1.0), 1.08)]})
    # 1a: skeleton = you sprint (Nori runs in from the left toward the empty sled)
    add(S(1), [dict(type='hills', x=0.5, y=0.33, color='#f4f8ff', color2='#dce8f5'), dict(type='tree', kind='pine', x=0.15, y=0.28, s=0.16, color='#2d6a4f'),
               SL(y=0.4, s=0.6, x=0.72, rider=False, ice=False), PU('SKELETON', y=0.08, size=0.08, box='#4361ee', color='#ffffff', sound='whoosh'),
               M(x=0.3, pose='cheer', expr='happy', spec={'hat': 'cap', 'cap': '#e63946'}, xs=[(S(1), 0.15), (F(1, 0.45), 0.5)])], '#8ecae6', transition='whip')
    # 1b: dive onto the sled and race down the ice
    add(F(1, 0.5), [SL(kf={'speed': [(F(1, 0.5), 0.0), (F(1, 1.0), 1.0)]}), PU('GO!', y=0.1, size=0.09, at=F(1, 0.55), sound='boing'),
                    M(pose='point', look=-1, expr='happy')], '#023e8a', transition=C)
    # 2: about 130 km/h: the counter climbs, full speed
    add(S(2), [SL(kf={'speed': [(None, 1.0)]}), dict(type='counter', x=0.5, y=0.12, to=130, dur=1.6, suffix=' km/h', size=0.12, box='#ffbe0b', color='#1b1712'),
               M(pose='up', expr='wow', sound='whoosh')], '#3a0ca3', transition='zoom', shake_at=[F(2, 0.7)],
        cam={'z': [(S(2), 1.0), (F(2, 1.0), 1.1)]})
    # 3a: but the speed isn't the worst part (Nori waves it off)
    add(S(3), [TRK(kf={'run': [(S(3), 0.05), (F(3, 1.0), 0.25)]}), M(pose='nono', expr='flat')], '#457b9d', transition='whip')
    # 3b: the curves are: one bend glows, camera pushes into it
    add(F(3, 0.55), [TRK(hl=1, kf={'run': [(F(3, 0.55), 0.25), (F(3, 1.0), 0.4)]}), PU('CURVES!', y=0.1, size=0.07, x=0.62, box='#e63946', color='#ffffff', sound='thud'),
                     M(pose='point', look=-1, expr='wow')], '#457b9d', transition=C,
        cam={'z': [(F(3, 0.55), 1.0), (F(3, 1.0), 1.12)]})
    # 4: in the curves, ~5 g press you into the sled
    add(S(4), [SL(kf={'speed': [(None, 0.8)], 'press': [(S(4), 0.0), (F(4, 0.45), 1.0)]}), PU('5 G', y=0.1, size=0.13, at=F(4, 0.45), box='#ff006e', color='#ffffff', sound='thud'),
               M(pose='up', expr='mad')], '#7209b7', transition='zoom', shake_at=[F(4, 0.45)], pattern='rays')
    # 5a: your body feels five times heavier (Nori on a bathroom scale, needle to the end)
    add(S(5), [dict(type='bathscale', x=0.5, y=0.905, s=0.44, kf={'load': [(S(5), 0.0), (F(5, 0.5), 1.0)]}), PU('×5 HEAVIER', y=0.22, size=0.11, box='#e63946', color='#ffffff', at=F(5, 0.3), sound='boing'),
               M(pose='shrug', expr='wow', y=0.9, s=0.26)], '#f77f00', transition='whip')
    # 5b: even your head: push in on the helmet, pressed down
    add(F(5, 0.65), [SL(kf={'speed': [(None, 0.8)], 'press': [(None, 1.0)]}), dict(type='draw', kind='circle', pts=[[0.75, 0.3], [0.12, 0.07]], color='#ffbe0b', width=0.01, dur=0.4),
                     M(pose='hips', expr='sad')], '#7209b7', transition=C,
        cam={'z': [(F(5, 0.65), 1.05), (F(5, 1.0), 1.15)]})
    # 6a: no steering wheel either
    add(S(6), [E('🛞', 0.5, 0.22, 0.26, wobble=4), E('🚫', 0.5, 0.22, 0.34, at=F(6, 0.2), sound='ding'), PU('NO WHEEL', y=0.06, size=0.07),
               M(pose='shrug', expr='smug')], '#2a9d8f', transition='whip')
    # 6b: you steer with your shoulders ... and knees (two glow rings, one per word)
    add(F(6, 0.5), [SL(x=0.54, y=0.36, s=0.84, hl='shoulder', kf={'speed': [(None, 0.6)], 'steer': [(None, 1.0)]}, out=F(6, 0.78)),
                    SL(x=0.54, y=0.36, s=0.84, hl='knee', at=F(6, 0.78), kf={'speed': [(None, 0.6)], 'steer': [(None, 1.0)]}),
                    M(pose='point', look=-1, expr='happy')], '#264653', transition=C)
    # 7a: lift your head a little
    add(S(7), [SL(kf={'speed': [(None, 1.0)], 'lift': [(S(7), 0.0), (F(7, 0.35), 1.0)]}), M(pose='think', expr='wow')], '#bc4749', transition='whip',
        cam={'z': [(S(7), 1.0), (F(7, 0.5), 1.1)]})
    # 7b: ... and you drift off the fastest line
    add(F(7, 0.5), [TRK(kf={'run': [(F(7, 0.5), 0.45), (F(7, 1.0), 0.6)], 'drift': [(F(7, 0.5), 0.0), (F(7, 0.85), 1.0)]}),
                    PU('FASTEST LINE', y=0.1, size=0.05, box='#ffbe0b'), M(pose='nono', expr='mad', sound='record_scratch')], '#457b9d', transition=C,
        cam={'z': [(F(7, 0.5), 1.1), (F(7, 1.0), 1.25)]})
    # 8: loop line: head down, chin centimetres above the ice -> back into frame 0
    add(S(8), [SL(kf={'speed': [(None, 1.0)], 'lift': [(S(8), 0.6), (F(8, 0.3), 0.0)], 'gap': [(F(8, 0.5), 0.0), (F(8, 0.7), 1.0)]}),
               M(pose='point', look=-1, expr='smug')], '#14213d', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#14213d', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/skeleton_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
