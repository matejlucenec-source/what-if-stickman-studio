"""Nori Short: 'You're closer to the Sun in winter' (EN Get New Infos + SK Naučíme sa). python3 examples/sunclose_scenes.py en|sk
Trend: winter solstice (SK Wikipedia top-read 'Slnovrat', 2026-12-21/22); perihelion is two weeks later (3 Jan 2027, 147.1 million km).
Sources: EarthSky 'Earth comes closest to the sun every year in early January' (perihelion 3 Jan 2027, 147,104,592 km), timeanddate.com
perihelion/aphelion (aphelion ~152.1 million km in early July: ~5 million km / ~3 million miles farther), NASA Space Place 'What causes the
seasons?' (tilt of 23.4 degrees, not distance). Frame 0: Nori freezing on a tiny Earth right next to a giant Sun + 3 MILLION MILES CLOSER.
Loop: the last line 'So next time you freeze, remember:' flows into the first line."""
import json, sys
TR = {'3 MILLION MILES CLOSER': 'O 5 MILIÓNOV KM BLIŽŠIE', 'JANUARY': 'JANUÁR', 'JULY': 'JÚL', 'WHY SO COLD?': 'PREČO TAKÁ ZIMA?',
      'LOW SUN': 'NÍZKE SLNKO', 'SHORT DAYS': 'KRÁTKE DNI', 'AUSTRALIA': 'AUSTRÁLIA', 'TILT WINS': 'VYHRÁVA SKLON'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/sunclose_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, **k: dict(type='punch', text=tr(text), x=0.5, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    SPACE = lambda **k: dict(type='space', nebula='#3a0ca3', **k)
    SUN = lambda x, y, s, **k: dict(type='planet', kind='sun', x=x, y=y, s=s, spin=0.2, **k)
    EARTH = lambda x, y, s, **k: dict(type='planet', kind='earth', x=x, y=y, s=s, spin=4, **k)
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.8, 'sun_x': 0.75, 'sun_y': 0.55, 'sun_r': 0.05, 'ground': '#e9f5ff', **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = a giant Sun, tiny Earth close to it, Nori freezing + the big number
    f0 = [SPACE(instant=True), SUN(0.15, 0.3, 0.7, instant=True), EARTH(0.72, 0.3, 0.18, instant=True, xs=[(None, 0.8), (F(0, 1.0), 0.66)]),
          E('❄️', 0.72, 0.18, 0.08, instant=True, wobble=1), PU('3 MILLION MILES CLOSER', y=0.08, size=0.07, instant=True, box='#e63946', color='#ffffff'),
          M(pose='nono', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#1b1446', zoom=0.05)
    # 1: early January = closest point, July = farthest: Earth slides away along its orbit
    add(S(1), [SPACE(), SUN(0.5, 0.3, 0.3), EARTH(0.25, 0.3, 0.12, xs=[(S(1), 0.28), (F(1, 0.5), 0.28), (F(1, 0.95), 0.92)], sound='whoosh'),
               PU('JANUARY', y=0.08, size=0.07, out=F(1, 0.55)), PU('JULY', y=0.08, size=0.07, at=F(1, 0.55), box='#4cc9f0', sound='ding'),
               M(pose='point', look=-1, expr='happy')], '#1b1446', transition='whip', cam={'z': [(S(1), 1.0), (F(1, 1.0), 0.92)]})
    # 2: so why are you freezing? Nori shivers in the snow
    add(S(2), [SKY(), dict(type='tree', kind='pine', x=0.2, y=0.62, s=0.3, color='#2d6a4f'), dict(type='tree', kind='pine', x=0.85, y=0.66, s=0.24, color='#2d6a4f'),
               E('🥶', 0.75, 0.2, 0.13, sound='boing'), PU('WHY SO COLD?', y=0.08, size=0.075), M(pose='shrug', expr='sad', wobble=1)], '#8ecae6', transition='zoom')
    # 3: the tilt: a tilted Earth with its axis
    add(S(3), [SPACE(), dict(type='globe', x=0.5, y=0.3, s=0.42, spin=0.3, rot=23), dict(type='shape', shape='rect', x=0.5, y=0.3, w=0.012, h=0.62, r=0, color='#ffffff', rot=23, at=F(3, 0.3)),
               PU('23°', y=0.08, size=0.11, at=F(3, 0.5), sound='thud'), M(pose='pointL', look=-1, expr='smug', x=0.78)], '#3a0ca3', transition='whip',
        cam={'z': [(S(3), 1.0), (F(3, 1.0), 1.15)]})
    # 4: your half leans away: the light comes in low and spreads thin (beam at a low angle over snowy ground)
    add(S(4), [SKY(sun_x=0.08, sun_y=0.68), dict(type='beam', x=0.05, y=0.6, len=1.0, angle=12, spread=10, color='#fff3b0', at=F(4, 0.4), sound='whoosh'),
               PU('LOW SUN', y=0.08, size=0.075), M(pose='point', look=-1, expr='happy', x=0.62)], '#457b9d', transition='zoom',
        cam={'x': [(S(4), 0.0), (F(4, 1.0), 0.03)]})
    # 5: short days: the sun sets early, a clock runs
    add(S(5), [SKY(sun_x=0.5, sun_y=0.78, ground='#dbe9f6'), E('⏳', 0.78, 0.22, 0.13, wobble=1, sound='tick'), PU('SHORT DAYS', y=0.08, size=0.075),
               M(pose='hips', expr='sad')], '#f77f00', transition=C, cam={'y': [(S(5), 0.0), (F(5, 1.0), 0.03)]})
    # 6: Australia leans toward the Sun: Christmas on the beach
    add(S(6), [dict(type='sea', y=0.5, color='#00b4d8'), dict(type='island', x=0.5, y=0.48, s=0.6), SUN(0.82, 0.12, 0.2), E('🎄', 0.3, 0.36, 0.12, at=F(6, 0.5), sound='ding'),
               PU('AUSTRALIA', y=0.08, size=0.075), M(pose='cheer', expr='happy', x=0.62)], '#48cae4', transition='whip')
    # 7: distance barely matters, the tilt makes the seasons
    add(S(7), [SPACE(), SUN(0.2, 0.32, 0.3), dict(type='globe', x=0.72, y=0.32, s=0.3, spin=0.3, rot=23), PU('TILT WINS', y=0.08, size=0.08, at=F(7, 0.45), sound='thud', box='#e63946', color='#ffffff'),
               M(pose='present', expr='smug', x=0.4)], '#1b1446', transition='zoom', pattern='rays')
    # 8: loop line -> back into frame 0
    add(S(8), [SKY(), E('❄️', 0.3, 0.22, 0.1, wobble=1), M(pose='think', expr='smug')], '#8ecae6', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#1b1446', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/sunclose_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
