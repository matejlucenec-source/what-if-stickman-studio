"""Nori Short: 'Astronauts drink recycled pee: how the ISS does it' (EN Get New Infos + SK Naučíme sa). python3 examples/spacewater_scenes.py en|sk
Trend: 'Dune: Part Three' #2 in Wikipedia top-read (2026-12-21): the stillsuit recycles sweat and urine. Dune only as one spoken line, no film images.
Sources: NASA 2023 'NASA Achieves Water Recovery Milestone on International Space Station' (98 % with the Brine Processor Assembly, before 93-94 %;
dehumidifiers catch breath + sweat; Urine Processor Assembly = vacuum distillation; brine dried with warm air; Jill Williamson: 'cleaner than what we
drink here on Earth'), Space.com 2023, ABC7 2023 (same facts). Frame 0: astronaut Nori in space with a drink pouch + YESTERDAY'S PEE? + the station.
Loop: the last line 'So raise your cup, and remember:' flows into the first line. New prop (props2.py): station."""
import json, sys
TR = {"YESTERDAY'S PEE?": 'VČERAJŠÍ MOČ?', 'DEHUMIDIFIER': 'ODVLHČOVAČ', 'URINE': 'MOČ', 'SALTY': 'SLANÉ', 'CLEANER': 'ČISTEJŠIA', 'H2O': 'H2O',
      'LOW PRESSURE': 'NÍZKY TLAK', 'DUNE': 'DUNA'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/spacewater_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    ASTRO = {'helmet': '#dee2e6'}
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, x=0.5, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    SPACE = lambda **k: dict(type='space', nebula='#3a0ca3', **k)
    ST = lambda **k: dict(type='station', **{'x': 0.5, 'y': 0.27, 's': 0.8, **k})
    POUCH = lambda x=0.74, y=0.77, s=0.19, **k: dict(type='waterbottle', x=x, y=y, s=s, fill=0.8, label='#06d6a0', **k)
    LAB = lambda **k: dict(type='room', kind='lab', x=0.5, y=0.46, s=1.0, wall='#dee2e6', floor='#8d99ae', **k)
    DROP = lambda x, y, s=0.07, **k: E('💧', x, y, s, **{'wobble': 2, **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = astronaut Nori in space, a drink pouch in the hand, the station behind + YESTERDAY'S PEE?
    f0 = [SPACE(instant=True), ST(instant=True, y=0.3, s=0.75), PU("YESTERDAY'S PEE?", y=0.09, size=0.085, instant=True, box='#ffd60a'),
          POUCH(instant=True, kf={'shake': [(None, 0.3)]}), M(pose='present', expr='wow', spec=ASTRO, instant=True, sound='record_scratch')]
    add(None, f0, '#070818', zoom=0.05)
    # 1a: like the stillsuit in Dune: desert dunes under a hot sun, one drop saved
    add(S(1), [dict(type='hills', x=0.5, y=0.3, color='#e9c46a', color2='#d4a373'), E('☀️', 0.2, 0.1, 0.18), DROP(0.6, 0.18, 0.1, at=F(1, 0.25), sound='pop'),
               PU('DUNE', y=0.07, x=0.66, size=0.07, box='#bc6c25', color='#ffffff'), M(pose='think', expr='think')], '#f4a261', transition='whip')
    # 1b: ... but real, on the space station
    add(F(1, 0.55), [SPACE(), dict(type='planet', kind='earth', x=0.82, y=0.42, s=0.32, spin=4), ST(s=0.85, y=0.22, kf={'glow': [(None, 1.0)]}),
                     M(pose='cheer', expr='happy', spec=ASTRO, sound='whoosh')], '#070818', transition='zoom', cam={'z': [(F(1, 0.55), 1.0), (F(1, 1.0), 1.1)]})
    # 2: breath and sweat end up as moisture in the cabin air (Nori works out, drops float up)
    add(S(2), [LAB(), dict(type='smoke', x=0.42, y=0.42, s=0.25, color='#ffffff', rate=2),
               DROP(0.3, 0.4, ys=[(S(2), 0.0), (F(2, 1.0), -0.25)]), DROP(0.7, 0.42, 0.06, ys=[(F(2, 0.3), 0.0), (F(2, 1.0), -0.25)], at=F(2, 0.3)),
               M(pose='cheer', expr='flat')], '#dee2e6', transition='whip')
    # 3: machines pull it back out, like a giant dehumidifier (drops fly into the box)
    add(S(3), [LAB(), dict(type='crate', x=0.5, y=0.33, s=0.55, label=tr('DEHUMIDIFIER')), dict(type='smoke', x=0.5, y=0.17, s=0.25, color='#bde0fe', rate=3),
               DROP(0.15, 0.1, xs=[(S(3), 0.15), (F(3, 0.6), 0.45)], ys=[(S(3), 0.0), (F(3, 0.6), 0.18)], sound='whoosh'),
               DROP(0.85, 0.08, 0.06, xs=[(F(3, 0.2), 0.85), (F(3, 0.8), 0.55)], ys=[(F(3, 0.2), 0.0), (F(3, 0.8), 0.2)]),
               M(pose='point', look=-1, expr='happy')], '#8ecae6', transition='zoom', cam={'z': [(S(3), 1.0), (F(3, 1.0), 1.15)]})
    # 4: your pee goes into a machine that boils it under vacuum (barrel rattles over a flame, steam rises)
    add(S(4), [dict(type='barrel', x=0.5, y=0.27, s=0.34, kf={'shake': [(F(4, 0.45), 0.0), (F(4, 0.6), 1.0)]}), dict(type='fire', x=0.5, y=0.43, s=0.26, at=F(4, 0.5), sound='steam'),
               dict(type='smoke', x=0.5, y=0.1, s=0.25, color='#ffffff', rate=3, at=F(4, 0.6)), PU('URINE', y=0.1, x=0.25, size=0.06, box='#ffd60a'),
               M(pose='hips', expr='flat')], '#6a4c93', transition='whip')
    # 5: but that leaves a salty sludge that still holds water
    add(S(5), [dict(type='mixbowl', x=0.5, y=0.3, s=0.7, single='#b08968', kf={'fill': [(S(5), 0.2), (F(5, 0.4), 0.8)]}), E('🧂', 0.22, 0.15, 0.14, at=F(5, 0.3), sound='pop'),
               DROP(0.5, 0.17, 0.08, at=F(5, 0.7), sound='ding'), PU('SALTY', y=0.1, x=0.62, size=0.07, box='#e63946', color='#ffffff', at=F(5, 0.3)),
               M(pose='shrug', expr='sad')], '#8d5524', transition='zoom', cam={'z': [(S(5), 1.0), (F(5, 1.0), 1.15)]})
    # 6: so NASA added one more machine that dries out even that (hair dryer blows, the water rises out of the bowl)
    add(S(6), [dict(type='mixbowl', x=0.6, y=0.33, s=0.6, single='#b08968', kf={'fill': [(F(6, 0.4), 0.8), (F(6, 1.0), 0.15)]}),
               dict(type='hairdryer', x=0.2, y=0.2, s=0.38, kf={'blow': [(F(6, 0.3), 0.0), (F(6, 0.4), 1.0)]}, sound='whoosh'),
               DROP(0.6, 0.3, 0.08, at=F(6, 0.5), ys=[(F(6, 0.5), 0.0), (F(6, 1.0), -0.22)]), M(pose='point', look=-1, expr='happy')], '#e76f51', transition='whip')
    # 7: payoff: about 98 out of every 100 drops come back (counter + the pouch fills up)
    add(S(7), [dict(type='halo', x=0.5, y=0.27, s=0.45), dict(type='waterbottle', x=0.5, y=0.29, s=0.34, fill=0.98, label='#06d6a0', at=F(7, 0.2), sound='pop'),
               dict(type='counter', x=0.5, y=0.08, to=98, dur=1.6, suffix=' / 100', size=0.11, box='#ffbe0b', color='#1b1712'),
               M(pose='cheer', expr='wow')], '#0077b6', transition='zoom', pattern='rays', shake_at=[F(7, 0.75)])
    # 8: NASA's engineers say it's cleaner than what we drink on Earth (station water sparkles, Earth tap beside it)
    add(S(8), [SPACE(), ST(x=0.3, y=0.14, s=0.5), dict(type='planet', kind='earth', x=0.75, y=0.3, s=0.3, spin=4),
               dict(type='waterbottle', x=0.3, y=0.33, s=0.22, fill=0.9, label='#06d6a0'), E('✨', 0.42, 0.26, 0.1, at=F(8, 0.5), sound='ding'), E('🚰', 0.75, 0.1, 0.12),
               PU('CLEANER', y=0.44, x=0.3, size=0.06, box='#06d6a0', at=F(8, 0.55)), M(pose='present', expr='smug', spec=ASTRO)], '#070818', transition='whip')
    # 9: loop line: raise your cup -> back into frame 0
    add(S(9), [SPACE(), ST(y=0.3, s=0.75), POUCH(x=0.69, y=0.66, s=0.17), M(pose='up', expr='grin', spec=ASTRO, sound='ding')], '#070818', transition='zoom')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(9, 1.0, 0.02), tail, '#070818', transition=C, cam={'z': [(F(9, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/spacewater_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
