"""Nori Short: 'Why is snow white if ice is clear?' (EN Get New Infos + SK Naučíme sa). python3 examples/snowwhite_scenes.py en|sk
Trend: Christmas-week snowstorms (Google Trends US 'snow storm', 2026-12-21). Sources: NSIDC (snow albedo up to ~0.9), USGS (blue glacier ice),
Scientific American. Frame 0: snowy hills + WHITE? + Nori shrugs. Loop: last line points back to the first."""
import json, sys
TR = {'WHITE?': 'BIELY?', 'CLEAR ICE': 'ČISTÝ ĽAD', '+ AIR': '+ VZDUCH', '1000×': '1000×', '= WHITE': '= BIELA', 'GLACIER': 'ĽADOVEC', 'RED OUT': 'ČERVENÁ PREČ',
      'UP TO 90 %': 'AŽ 90 %', 'ALL COLOURS': 'VŠETKY FARBY'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/snowwhite_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, x=0.5, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    SNOW = lambda **k: [dict(type='hills', x=0.5, y=0.3, color='#f4f8ff', color2='#dce8f5', **k), dict(type='tree', kind='pine', x=0.2, y=0.27, s=0.2, color='#2d6a4f', **k),
                        dict(type='tree', kind='pine', x=0.82, y=0.29, s=0.16, color='#2d6a4f', **k)]
    FL = lambda x, y, s=0.07, **k: E('❄️', x, y, s, **{'wobble': 1, **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    f0 = SNOW(instant=True) + [FL(0.3, 0.12, instant=True, ys=[(None, 0.08), (F(0, 1.0), 0.2)]), FL(0.65, 0.06, 0.06, instant=True, ys=[(None, 0.04), (F(0, 1.0), 0.16)]),
          PU('WHITE?', y=0.1, size=0.1, instant=True, box='#4361ee', color='#ffffff'), M(pose='shrug', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#8ecae6', zoom=0.05)
    add(S(1), [FL(0.5, 0.22, 0.42, sound='pop'), dict(type='halo', x=0.5, y=0.22, s=0.5), PU('CLEAR ICE', y=0.06, size=0.07), M(pose='point', look=-1, expr='happy')], '#023e8a', transition='zoom',
        cam={'z': [(S(1), 1.0), (F(1, 1.0), 1.2)]})
    add(S(2), [FL(0.15 + 0.14 * (i % 6), 0.1 + 0.07 * (i // 6), 0.07, at=F(2, 0.05 * i)) for i in range(24)] + [PU('+ AIR', y=0.34, size=0.07, at=F(2, 0.6), sound='whoosh'), M(pose='up', expr='wow')], '#0077b6', transition='whip')
    add(S(3), [E('☀️', 0.15, 0.08, 0.16), FL(0.55, 0.22, 0.3), E('✨', 0.75, 0.12, 0.1, at=F(3, 0.5), sound='ding'), E('✨', 0.35, 0.32, 0.08, at=F(3, 0.6)),
               M(pose='point', look=-1, expr='happy')], '#219ebc', transition='whip')
    add(S(4), SNOW() + [E('🌈', 0.5, 0.12, 0.26, wobble=1), PU('1000×', y=0.34, size=0.09, box='#e63946', color='#ffffff', at=F(4, 0.3), sound='thud'), M(pose='cheer', expr='wow')], '#3a86ff', transition='zoom')
    add(S(5), [E('🌈', 0.3, 0.2, 0.2), PU('= WHITE', y=0.2, size=0.09, x=0.68, at=F(5, 0.4), sound='ding'), M(pose='present', expr='happy')], '#8338ec', transition='whip')
    add(S(6), [dict(type='hills', x=0.5, y=0.3, color='#7ec8e3', color2='#4a9cc7'), E('🧊', 0.5, 0.17, 0.3, at=F(6, 0.4), sound='pop'), PU('GLACIER', y=0.06, size=0.08), M(pose='up', expr='wow')], '#0a3d62', transition=C,
        cam={'z': [(S(6), 1.0), (F(6, 1.0), 1.15)]})
    add(S(7), [E('🧊', 0.5, 0.2, 0.28), E('🔴', 0.25, 0.2, 0.08, xs=[(S(7), 0.25), (F(7, 0.6), 0.47)], at=S(7)), E('🔵', 0.5, 0.2, 0.08, xs=[(F(7, 0.4), 0.5), (F(7, 1.0), 0.8)], at=F(7, 0.4)),
               PU('RED OUT', y=0.06, size=0.07), M(pose='point', look=-1, expr='happy')], '#1d3557', transition='whip')
    add(S(8), SNOW() + [E('☀️', 0.8, 0.06, 0.14), E('⛷️', 0.35, 0.2, 0.18, xs=[(S(8), 0.25), (F(8, 1.0), 0.6)]), PU('UP TO 90 %', y=0.33, size=0.08, box='#e63946', color='#ffffff', at=F(8, 0.25), sound='thud'),
               M(pose='nono', expr='wow')], '#fb8500', transition='zoom')
    add(S(9), SNOW() + [E('🌈', 0.5, 0.1, 0.22), FL(0.3, 0.18), FL(0.7, 0.22), PU('ALL COLOURS', y=0.33, size=0.07), M(pose='present', expr='smug')], '#8ecae6', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(9, 1.0, 0.02), tail, '#8ecae6', transition=C, cam={'z': [(F(9, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/snowwhite_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
