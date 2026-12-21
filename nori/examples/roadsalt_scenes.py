"""Nori Short: 'Why road salt stops working when it gets really cold' (EN Get New Infos + SK Naučíme sa). python3 examples/roadsalt_scenes.py en|sk
Trend: Christmas-week US snowstorm / Czech cold snap (Google Trends 2026-12-21). Sources: Minnesota LTAP SmartWinterSalt (rock salt effective
down to about 15 °F / -9 °C, below that it works very slowly; calcium chloride practical to -20 °F; sand only gives traction), Maine DOT
'Understanding Salt' 2023 (peak performance above 15 °F; eutectic 23.3 % brine at -6 °F), FHWA 'Manual of Practice for an Effective
Anti-icing Program' (NaCl eutectic -21 °C at 23.3 %). Frame 0: a salt truck spreads salt on an icy night road, a car slides, the thermometer
is deep in the blue + SALT QUIT? + Nori says no-no. Loop: '...remember:' -> 'The salt on your road quits when you need it most.'"""
import json, sys
TR = {'SALT QUIT?': 'SOĽ ZLYHALA?', 'NO HEAT': 'ŽIADNE TEPLO', 'BRINE': 'SLANÁ VODA', 'SLOWER': 'POMALŠIE', 'CALCIUM CHLORIDE': 'CHLORID VÁPENATÝ',
      'SAND': 'PIESOK', 'GRIP!': 'NEŠMÝKA SA!'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/roadsalt_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.1, size=0.075, x=0.5, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    # US viewers hear Fahrenheit, Slovak viewers Celsius: practical limit 15 °F = -9 °C, NaCl brine eutectic -6 °F = -21 °C
    EN = lang == 'en'
    TH = dict(lo=-20, hi=40, unit='F', cold_at=32) if EN else dict(lo=-30, hi=5, unit='C', cold_at=0)
    T0, T_PRAC, T_EUT, T_DEEP = (32, 15, -6, -15) if EN else (0, -9, -21, -26)
    ROAD = lambda **k: dict(type='road', **{'y': 0.44, 'h': 0.07, 'speed': 0, 'color': '#adb5bd', **k})   # pale grey = icy road
    SNOW = lambda **k: [dict(type='hills', x=0.5, y=0.33, color='#f4f8ff', color2='#dce8f5', **k), dict(type='tree', kind='pine', x=0.12, y=0.33, s=0.18, color='#2d6a4f', **k)]
    THERMO = lambda x=0.85, y=0.2, s=0.34, **k: dict(type='thermo', x=x, y=y, s=s, **{'label_side': -1, 'show': False, **TH, **k})
    SALT = lambda **k: dict(type='truck', kind='salt', **{'x': 0.4, 'y': 0.47, 's': 0.5, 'facing': -1, **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = night, icy road, the salt truck spreads salt but a car still slides; the thermometer is deep in the blue + SALT QUIT? + Nori no-no
    f0 = SNOW(instant=True) + [ROAD(instant=True), SALT(x=0.68, instant=True, kf={'spread': [(None, 1)]}),
          dict(type='car', x=0.2, y=0.47, s=0.34, color='#4361ee', wobble=1, wobble_hz=5, instant=True),
          THERMO(instant=True, kf={'temp': [(None, T_DEEP)]}),
          PU('SALT QUIT?', y=0.08, size=0.09, instant=True, box='#e63946', color='#ffffff'), M(pose='nono', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#14213d', zoom=0.05)
    # 1a: salt doesn't heat the ice: an ice cube + a salt shaker, no flame
    add(S(1), [E('🧊', 0.36, 0.26, 0.24), E('🧂', 0.66, 0.2, 0.16, rot=-30, sound='pop'), PU('NO HEAT', y=0.08, size=0.075, at=F(1, 0.15)),
               M(pose='nono', expr='smug')], '#0077b6', transition='whip')
    # 1b: it mixes with water into brine, and brine freezes colder: the bowl swirls, the thermometer's freezing line drops
    add(F(1, 0.4), [dict(type='mixbowl', x=0.36, y=0.34, s=0.42, a='#ffffff', b='#4cc9f0', result='#00b4d8', color='#ffbe0b', kf={'fill': [(None, 1)], 'mix': [(F(1, 0.45), 0), (F(1, 0.75), 1)], 'stir': [(F(1, 0.45), 0), (F(1, 0.8), 1)]}),
                    THERMO(x=0.8, y=0.24, s=0.34, kf={'temp': [(F(1, 0.75), T0), (F(1, 1.0), T_PRAC)]}),
                    PU('BRINE', y=0.08, size=0.075, box='#90e0ef', at=F(1, 0.55), sound='ding'), M(pose='point', look=-1, expr='happy')], '#023e8a', transition=C)
    # 2: the colder it gets, the slower salt works: the thermometer sinks, a snail crawls over the ice
    add(S(2), [THERMO(x=0.22, y=0.24, s=0.36, label_side=1, kf={'temp': [(S(2), T0), (F(2, 1.0), T_PRAC)]}),
               dict(type='hills', x=0.5, y=0.4, color='#e0fbfc', color2='#c2dfe3'), E('🐌', 0.55, 0.34, 0.13, xs=[(S(2), 0.5), (F(2, 1.0), 0.66)]),
               PU('SLOWER', y=0.08, x=0.62, size=0.075, at=F(2, 0.4)), M(pose='think', expr='think')], '#1d3557', transition='zoom')
    # 3: below 15 °F / -9 °C rock salt barely melts anything: the truck spreads, the road stays icy; the limit is marked on the thermometer
    add(S(3), SNOW() + [ROAD(), SALT(x=0.55, at=S(3), kf={'spread': [(None, 1)], 'drive': [(S(3), 0), (F(3, 1.0), 1)]}, xs=[(S(3), 0.75), (F(3, 1.0), 0.45)]),
               THERMO(x=0.85, y=0.2, s=0.34, show=True, marks=[[T_PRAC, '#ffbe0b']], kf={'temp': [(S(3), T0), (F(3, 0.4), T_PRAC)]}),
               M(pose='shrug', expr='sad', sound='boing')], '#14213d', transition='whip')
    # 4: at -6 °F / -21 °C even the saltiest brine freezes: big thermometer drops to the line, the bowl freezes over
    add(S(4), [THERMO(x=0.25, y=0.25, s=0.42, label_side=1, show=True, marks=[[T_EUT, '#e63946']], kf={'temp': [(S(4), T_PRAC), (F(4, 0.5), T_EUT)]}),
               dict(type='mixbowl', x=0.7, y=0.36, s=0.38, single='#00b4d8', color='#ffbe0b', kf={'fill': [(None, 1)]}), E('🧊', 0.7, 0.29, 0.14, at=F(4, 0.7), sound='thud'),
               M(pose='up', expr='wow')], '#03045e', transition='flash', shake_at=[F(4, 0.72)])
    # 5: road crews switch tricks: a new truck drives in
    add(S(5), SNOW() + [ROAD(speed=0.8), SALT(color='#06d6a0', grain='#ffd6a5', at=S(5), xs=[(S(5), 1.3), (F(5, 0.8), 0.5)], kf={'drive': [(S(5), 0), (F(5, 1.0), 1.5)]}, sound='engine_rev'),
               M(pose='point', look=-1, expr='happy')], '#1d3557', transition='whip')
    # 6: calcium chloride keeps melting in much deeper cold: its crate, a puddle, the thermometer deep down and still liquid
    add(S(6), [dict(type='crate', x=0.33, y=0.25, s=0.42, label='CaCl2'), dict(type='splash', y=0.44, x=0.33, color='#90e0ef', kf={'splash': [(F(6, 0.4), 0), (F(6, 0.8), 1)]}),
               THERMO(x=0.8, y=0.22, s=0.34, kf={'temp': [(S(6), T_PRAC), (F(6, 0.7), T_DEEP)]}),
               M(pose='present', expr='happy', sound='ding')], '#2a9d8f', transition='zoom')
    # 7a: sand melts nothing: tan grains spread, the ice stays
    add(S(7), SNOW() + [ROAD(), SALT(x=0.55, color='#8d5524', grain='#d4a373', at=S(7), kf={'spread': [(None, 1)]}), PU('SAND', y=0.08, size=0.08, box='#d4a373', at=S(7)),
               M(pose='nono', expr='flat')], '#14213d', transition='whip')
    # 7b: it gives your tyres something to grip: the car drives across steadily
    add(F(7, 0.45), SNOW() + [ROAD(color='#c9a66b', speed=1.0), dict(type='car', x=0.5, y=0.47, s=0.36, color='#4361ee', at=F(7, 0.45), xs=[(F(7, 0.45), 0.75), (F(7, 1.0), 0.3)]),
                             PU('GRIP!', y=0.08, size=0.085, box='#06d6a0', at=F(7, 0.65), sound='ding'), M(pose='cheer', expr='happy')], '#14213d', transition=C)
    # 8: loop line -> back into frame 0
    add(S(8), SNOW() + [ROAD(), SALT(x=0.68, kf={'spread': [(None, 1)]}), dict(type='car', x=0.2, y=0.47, s=0.34, color='#4361ee', wobble=1, wobble_hz=5),
               THERMO(kf={'temp': [(S(8), T_PRAC), (F(8, 1.0), T_DEEP)]}), M(pose='point', look=-1, expr='smug')], '#14213d', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#14213d', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/roadsalt_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
