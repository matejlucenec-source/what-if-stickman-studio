"""Nori Short: 'Why planes get sprayed with orange and green liquid before a winter takeoff' (EN Get New Infos + SK Naučíme sa).
python3 examples/deice_scenes.py en|sk
Trend: Christmas-week US snowstorm / Czech cold snap (Google Trends 2026-12-21). Sources: FAA AC 20-117 + NASA Glenn 'A Pilot's Guide to Ground
Icing' (frost/ice as rough as medium-coarse sandpaper can cut wing lift by as much as 30 %), FAA Holdover Time Guidelines 2026-27 (Type I thin,
orange if dyed, applied heated; holdover time), Flightradar24 explainer (Type I orange, heated; Type IV bright green, much thicker),
Wikipedia 'Aircraft deicing fluid' (thickened fluids slough off during the takeoff run). Frame 0: night apron, a de-icing truck sprays
orange fluid on an airliner + ORANGE SHOWER? + Nori points. Loop: '...watching' -> 'That orange shower on your plane's wings?'"""
import json, sys
TR = {'ORANGE SHOWER?': 'ORANŽOVÁ SPRCHA?', 'SANDPAPER': 'BRÚSNY PAPIER', '−30 % LIFT': '−30 % SILY', 'HOT': 'HORÚCA', 'GREEN COAT': 'ZELENÁ VRSTVA',
      'TIME LIMIT': 'LEN NA ČAS', 'CLEAN!': 'ČISTÉ!'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/deice_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, x=0.5, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    ORANGE, GREEN = '#ff8c1a', '#38b000'
    APRON = lambda **k: dict(type='road', y=0.45, h=0.06, speed=0, color='#6c757d', **k)
    PLANE = lambda **k: dict(type='airliner', **{'x': 0.6, 'y': 0.33, 's': 0.92, 'facing': -1, 'tilt': 0, 'livery': '#e63946', **k})
    WING = lambda **k: dict(type='wing', **{'x': 0.5, 'y': 0.39, 's': 0.84, **k})
    FL = lambda x, y, s=0.06, **k: E('❄️', x, y, s, **{'wobble': 1, **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = night apron, the truck sprays hot orange fluid onto the airliner's wing + ORANGE SHOWER? + Nori points at it
    f0 = [APRON(instant=True), PLANE(instant=True),
          dict(type='truck', kind='deice', x=0.2, y=0.48, s=0.36, facing=1, aim=-5, boom_angle=-60, boom=0.6, reach=0.75, fluid=ORANGE, instant=True, kf={'spray': [(None, 1)]}),
          PU('ORANGE SHOWER?', y=0.1, size=0.08, instant=True, box=ORANGE, color='#ffffff'), M(pose='point', look=-1, expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#14213d', zoom=0.05)
    # 1: overnight, thin frost grows on the wing (moon, frost builds up)
    add(S(1), [E('🌙', 0.84, 0.07, 0.11), WING(lift=False, kf={'flow': [(None, 0)], 'frost': [(S(1), 0), (F(1, 1.0), 1)]}), FL(0.25, 0.1), M(pose='think', expr='think')],
        '#0b1d3a', transition='iris', iris_at=[0.5, 0.39])
    # 2a: looks harmless (Nori shrugs, smiles)
    add(S(2), [WING(lift=False, kf={'flow': [(None, 0)], 'frost': [(None, 1)]}), M(pose='shrug', expr='happy')], '#0b1d3a', transition=C)
    # 2b: but it is as rough as sandpaper: push in, a red circle draws round the bumps
    add(F(2, 0.3), [WING(lift=False, kf={'flow': [(None, 0)], 'frost': [(None, 1)]}),
                    dict(type='draw', kind='circle', pts=[[0.42, 0.33], [0.2, 0.07]], color='#ff006e', width=0.012, dur=0.5, at=F(2, 0.45)),
                    PU('SANDPAPER', y=0.13, size=0.08, box='#d4a373', at=F(2, 0.6), sound='thud'), M(pose='up', expr='wow')], '#0b1d3a', transition=C,
        cam={'z': [(F(2, 0.3), 1.0), (F(2, 1.0), 1.18)], 'x': [(F(2, 0.3), 0.0), (F(2, 1.0), -0.05)]})
    # 3: lift drops by up to 30 %: air flows, the frost grows, the lift arrow shrinks, the upper flow goes wavy
    add(S(3), [WING(y=0.35, kf={'flow': [(None, 1)], 'frost': [(S(3), 0), (F(3, 0.6), 1)]}), PU('−30 % LIFT', y=0.11, size=0.085, box='#e63946', color='#ffffff', at=F(3, 0.6), sound='thud'),
               M(pose='nono', expr='wow')], '#023e8a', transition='flash', shake_at=[F(3, 0.62)])
    # 4a: a truck sprays hot orange fluid
    add(S(4), [APRON(), PLANE(x=0.66),
               dict(type='truck', kind='deice', x=0.22, y=0.48, s=0.4, facing=1, aim=-5, boom_angle=-60, boom=0.6, reach=0.75, fluid=ORANGE, kf={'spray': [(F(4, 0.2), 0), (F(4, 0.3), 1)]}),
               PU('HOT', y=0.12, size=0.09, box='#e63946', color='#ffffff', at=F(4, 0.25), sound='whoosh'), M(pose='point', look=-1, expr='happy')], '#14213d', transition='whip',
        cam={'z': [(S(4), 1.0), (F(4, 0.5), 1.1)], 'x': [(S(4), 0.0), (F(4, 0.5), 0.04)]})
    # 4b: it melts the frost and washes it off: frost goes, the orange coat runs over the wing
    add(F(4, 0.55), [WING(lift=False, coat_color=ORANGE, kf={'flow': [(None, 0)], 'frost': [(F(4, 0.55), 1), (F(4, 1.0), 0)], 'coat': [(F(4, 0.55), 0), (F(4, 0.95), 1)]}),
                     dict(type='smoke', x=0.5, y=0.2, s=0.2, color='#ffffff', rate=1.5), M(pose='cheer', expr='happy', sound='ding')], '#0b1d3a', transition=C)
    # 5: still snowing? a thick green coat goes on
    add(S(5), [APRON(), PLANE(x=0.66), FL(0.2, 0.05), FL(0.85, 0.12),
               dict(type='truck', kind='deice', x=0.22, y=0.48, s=0.4, facing=1, aim=-5, boom_angle=-60, boom=0.6, reach=0.75, fluid=GREEN, steam=False, kf={'spray': [(F(5, 0.3), 0), (F(5, 0.4), 1)]}),
               PU('GREEN COAT', y=0.11, size=0.08, box=GREEN, color='#ffffff', at=F(5, 0.5), sound='pop'), M(pose='present', expr='happy')], '#1b263b', transition='whip')
    # 6: it catches new snow, but only for a limited time: green coat + flakes landing + a stopwatch running
    add(S(6), [WING(y=0.35, lift=False, coat_color=GREEN, kf={'flow': [(None, 0)], 'coat': [(None, 1)]}),
               FL(0.35, 0.06, ys=[(S(6), 0.0), (F(6, 0.5), 0.16)]), FL(0.6, 0.04, 0.05, ys=[(S(6), 0.0), (F(6, 0.6), 0.17)]),
               dict(type='timer', x=0.84, y=0.1, s=0.2, color='#e63946', kf={'run': [(F(6, 0.4), 0), (F(6, 1.0), 0.8)]}, sound='tick'),
               M(pose='think', expr='think')], '#0b1d3a', transition='zoom')
    # 7a: on the runway the rushing air peels the coat off (flow runs, coat shrinks)
    add(S(7), [WING(y=0.35, coat_color=GREEN, kf={'flow': [(None, 1)], 'coat': [(S(7), 1), (F(7, 0.5), 0)]}), M(pose='hips', expr='happy', sound='whoosh')], '#023e8a', transition='whip')
    # 7b: and you take off clean
    add(F(7, 0.55), [dict(type='road', y=0.44, h=0.07, speed=2.0, color='#495057'),
                     PLANE(x=0.5, y=0.33, s=0.7, facing=1, ys=[(F(7, 0.55), 0.0), (F(7, 1.0), -0.15)], tilt=-12, kf={'trail': [(F(7, 0.6), 0), (F(7, 1.0), 1)]}),
                     PU('CLEAN!', y=0.1, size=0.085, box='#06d6a0', at=F(7, 0.75), sound='ding'), M(pose='cheer', expr='happy')], '#4cc9f0', transition=C)
    # 8: loop line: stuck at the gate, watching... -> back into frame 0
    add(S(8), [APRON(), PLANE(), dict(type='truck', kind='deice', x=0.2, y=0.48, s=0.36, facing=1, aim=-5, boom_angle=-60, boom=0.6, reach=0.75, fluid=ORANGE, kf={'spray': [(None, 1)]}),
               M(pose='point', look=-1, expr='smug')], '#14213d', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#14213d', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/deice_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
