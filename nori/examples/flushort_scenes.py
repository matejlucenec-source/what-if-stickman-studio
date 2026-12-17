"""Nori Short: 'Why flu comes in winter' (EN Get New Infos + SK Naučíme sa). python3 examples/flushort_scenes.py en|sk
Trend: flu wave (Google Trends CZ 'chřipka', 2026-12-17). Sources: Lowen et al. 2007 PLoS Pathog (guinea pigs: low humidity 20-35 %
favours transmission, 80 % blocks it), Kudo et al. 2019 PNAS (mice: dry air impairs mucociliary clearance), Yale news 2019 (humidifiers).
Frame 0: virus clouds floating in a dry, heated living room + DRY AIR! + Nori recoils. Loop: last line = first line."""
import json, sys
TR = {'DRY AIR!': 'SUCHÝ VZDUCH!', 'HEATING': 'KÚRENIE', 'HUMIDIFIER': 'ZVLHČOVAČ', '2x': '2×', 'SICK': 'CHORÉ', 'HEALTHY': 'ZDRAVÉ'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/flushort_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, **k: dict(type='punch', text=tr(text), x=0.5, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    VIR = lambda x, y, s=0.14, **k: E('🦠', x, y, s, **{'wobble': 1, **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    room = lambda **k: dict(type='room', kind='bedroom', x=0.5, y=0.25, s=1.0, **k)
    # 0: frame 0 = the dry, heated room full of floating virus + DRY AIR! + Nori recoils
    f0 = [room(instant=True), dict(type='fire', x=0.2, y=0.36, s=0.3, instant=True),
          VIR(0.62, 0.2, instant=True, xs=[(None, 0.62), (F(0, 1.0), 0.7)]), VIR(0.42, 0.3, 0.11, instant=True), VIR(0.8, 0.34, 0.1, instant=True),
          PU('DRY AIR!', y=0.1, size=0.09, instant=True, box='#e63946', color='#ffffff'), M(pose='nono', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#7b2cbf', zoom=0.05)
    # 1: the experiment: two cages, sick and healthy guinea pigs
    add(S(1), [dict(type='room', kind='lab', x=0.5, y=0.25, s=1.0), dict(type='crate', x=0.27, y=0.3, s=0.42, label=tr('SICK')), dict(type='crate', x=0.73, y=0.3, s=0.42, label=tr('HEALTHY')),
               E('🐹', 0.27, 0.13, 0.16, wobble=1), E('🐹', 0.73, 0.13, 0.16, at=F(1, 0.4), sound='pop'), M(pose='point', look=-1, expr='happy')], '#4361ee', transition='whip',
        cam={'z': [(S(1), 1.0), (F(1, 1.0), 1.15)]})
    # 2: dry air (20 %): the virus jumps from cage to cage
    add(S(2), [dict(type='crate', x=0.25, y=0.3, s=0.42, label='20 %'), dict(type='crate', x=0.75, y=0.3, s=0.42, label='20 %'),
               VIR(0.25, 0.16, 0.13, xs=[(S(2), 0.25), (F(2, 0.8), 0.75)], ys=[(S(2), 0.18), (F(2, 0.4), 0.06), (F(2, 0.8), 0.18)], sound='whoosh'),
               M(pose='up', expr='wow', sound='boing')], '#f77f00', transition='zoom')
    # 3: 80 % humidity: nothing spreads
    add(S(3), [dict(type='rain', density=0.4, angle=8), dict(type='crate', x=0.25, y=0.3, s=0.42, label='80 %'), dict(type='crate', x=0.75, y=0.3, s=0.42, label='80 %'),
               VIR(0.25, 0.18, 0.08), E('🚫', 0.5, 0.22, 0.12, at=F(3, 0.6), sound='ding'), M(pose='cheer', expr='happy')], '#0077b6', transition='whip')
    # 4: winter heating dries your home
    add(S(4), [room(), dict(type='fire', x=0.3, y=0.36, s=0.38), dict(type='smoke', x=0.3, y=0.24, s=0.2, color='#ffd6a5', rate=2),
               PU('HEATING', y=0.08, size=0.07), M(pose='shrug', expr='sad')], '#9d0208', transition=C,
        cam={'z': [(S(4), 1.05), (F(4, 1.0), 1.2)], 'x': [(S(4), 0.0), (F(4, 1.0), -0.04)]})
    # 5: twice: the virus survives better (2x + glowing virus)
    add(S(5), [PU('2x', y=0.1, size=0.11, box='#e63946', color='#ffffff', sound='thud'), VIR(0.5, 0.27, 0.2, sound='pop'),
               dict(type='halo', x=0.5, y=0.27, s=0.3), M(pose='hips', expr='angry')], '#3a0ca3', transition='zoom', pattern='rays')
    # 6: the tiny hairs that sweep germs out (a broom) ... slow down in dry air
    add(S(6), [dict(type='broom', x=0.42, y=0.27, s=0.62, kf={'sweep': [(S(6), 0), (F(6, 0.45), 1)]}),
               VIR(0.7, 0.33, 0.12, xs=[(S(6), 0.6), (F(6, 0.45), 0.95)]), M(pose='point', look=-1, expr='happy')], '#2a9d8f', transition='whip')
    add(F(6, 0.5), [dict(type='broom', x=0.42, y=0.27, s=0.62, kf={'sweep': [(F(6, 0.5), 0), (F(6, 1.0), 0.25)]}),
                    VIR(0.62, 0.3, 0.14, wobble=1), VIR(0.78, 0.18, 0.11), M(pose='shrug', expr='sad', sound='boing')], '#e76f51', transition=C,
        cam={'z': [(F(6, 0.5), 1.1), (F(6, 1.0), 1.25)]})
    # 7: a humidifier at home could help
    add(S(7), [room(), dict(type='crate', x=0.6, y=0.34, s=0.34, label=tr('HUMIDIFIER')),
               dict(type='smoke', x=0.6, y=0.22, s=0.35, color='#ffffff', rate=3), M(pose='present', expr='happy', sound='ding')], '#06d6a0', transition='zoom')
    # 8: loop line -> back into frame 0
    add(S(8), [room(), dict(type='fire', x=0.2, y=0.36, s=0.3), VIR(0.62, 0.2), VIR(0.42, 0.3, 0.11, at=F(8, 0.5), sound='pop'),
               M(pose='point', look=-1, expr='smug')], '#7b2cbf', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#7b2cbf', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/flushort_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
