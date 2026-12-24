"""Nori Short: 'Who picked December 25th?' (EN Get New Infos + SK Naučíme sa). python3 examples/xmasshort_scenes.py en|sk
Trend: Christmas Eve / Christmas Day 2026 (Wikipedia top-read 'Christmas', Google Trends 'who invented Christmas').
Sources: Britannica 'Christmas' + 'Chronograph of 354' (Philocalian calendar, oldest record of 25 Dec, solstice + Natalis Invicti),
Biblical Archaeology Society 'How December 25 became Christmas' (Andrew McGowan: calculation hypothesis, 25 March conception),
History.com / St Nicholas Center (Nicholas of Myra, 4th century, secret gifts), Coca-Cola Company 'Coke lore: Santa' + Snopes
(red Santa before 1931; Sundblom ads from 1931).
Sentences 0-8, EN and SK aligned 1:1. Frame 0: a calendar page DEC 25 with a big question mark next to a candle-lit tree,
NOBODY KNOWS + Nori shrugs. Loop: the last line ('Nobody knows for sure, because...') runs back into the first line."""
import json, sys
TR = {'NOBODY KNOWS': 'NIKTO NEVIE', 'DEC': 'DEC', 'MAR': 'MAR', 'NO DATE': 'ŽIADNY DÁTUM', 'ROME': 'RÍM', 'YEAR 354': 'ROK 354',
      'SOLSTICE': 'SLNOVRAT', '+9 MONTHS': '+9 MESIACOV', '?': '?', '1700 YEARS AGO': 'PRED 1700 ROKMI', 'NOT COCA-COLA': 'NIE COCA-COLA',
      'BEFORE 1931': 'PRED ROKOM 1931', 'IDEA 1': 'TEÓRIA 1', 'IDEA 2': 'TEÓRIA 2'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/xmasshort_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.99, 's': 0.3, 'talk': False, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, **k: dict(type='punch', text=tr(text), x=0.5, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    HUD = lambda v, y=0.1, **k: dict(type='hud', value=tr(v), label='', x=0.5, y=y, **{'size': 0.045, **k})
    DATE = lambda m, d, x=0.5, y=0.3, s=0.36, **k: dict(type='datepage', text=tr(m), day=d, x=x, y=y, s=s, **k)
    NSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'top': '#03045e', 'mid': '#023e8a', 'bottom': '#0077b6', 'sun': False,
                                                                                'stars': True, 'horizon': 0.44, 'ground': '#e9f5f9', **k})
    DSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.44, 'sun_x': 0.75, 'sun_y': 0.1, 'sun_r': 0.05, 'ground': '#d8c99b', **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C, X = 'cut', 'whip'

    # 0: frame 0 = DEC 25 page + a big wobbling ? next to a candle-lit tree in a snowy night, NOBODY KNOWS, Nori shrugs
    f0 = [NSKY(instant=True), dict(type='church', x=0.84, y=0.44, s=0.34, instant=True),
          dict(type='xmastree', style='candles', x=0.17, y=0.44, s=0.36, instant=True),
          DATE('DEC', '25', x=0.55, y=0.32, s=0.34, instant=True), E('❓', 0.75, 0.2, 0.13, instant=True, wobble=10, wobble_hz=3),
          PU('NOBODY KNOWS', y=0.08, size=0.085, instant=True, box='#e63946', color='#ffffff'), M(pose='shrug', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#03045e', zoom=0.05)
    add(F(0, 0.5), [NSKY(), dict(type='xmastree', style='candles', x=0.17, y=0.44, s=0.36), DATE('DEC', '25', x=0.5, y=0.3, s=0.46, sound='thud'),
                    dict(type='draw', kind='circle', pts=[[0.5, 0.33], [0.2, 0.1]], color='#e63946', width=0.008, at=F(0, 0.7), dur=0.5),
                    M(pose='point', look=-1, expr='smug')], '#03045e', transition=C, cam={'z': [(F(0, 0.5), 1.0), (F(0, 1.0), 1.18)]})
    # 1: the Bible: an open book (scroll) and a calendar page with no date at all ... not even the season (four trees: winter, spring, summer, autumn)
    add(S(1), [dict(type='room', kind='library'), dict(type='scroll', x=0.32, y=0.32, s=0.4, kf={'open': [(S(1), 0), (F(1, 0.4), 1)]}, sound='whoosh'),
               DATE('???', '?', x=0.7, y=0.3, s=0.28, at=F(1, 0.3), sound='boing'), E('🚫', 0.7, 0.3, 0.2, at=F(1, 0.5), sound='thud'),
               M(pose='nono', expr='flat')], '#e9d8a6', transition=X)
    add(F(1, 0.62), [DSKY(), dict(type='hills', y=0.44, color='#95d5b2', color2='#52b788'),
                     *[dict(type='tree', x=0.14 + 0.24 * i, y=0.42, s=0.26, color=c, at=F(1, 0.62, 0.15 * i), sound='pop') for i, c in enumerate(['#ffffff', '#ffafcc', '#2d6a4f', '#f4a261'])],
                     E('❓', 0.5, 0.14, 0.12, at=F(1, 0.85), wobble=10, wobble_hz=3), M(pose='shrug', expr='sad')], '#bde0fe', transition=C)
    # 2: Rome, a temple, the calendar of 354: DEC 25 written on it
    add(S(2), [DSKY(), dict(type='building', kind='museum', x=0.36, y=0.44, s=0.85), HUD('YEAR 354', y=0.08, at=F(2, 0.55), sound='ding'),
               DATE('DEC', '25', x=0.75, y=0.3, s=0.26, at=F(2, 0.3), sound='pop'), M(x=0.78, s=0.28, pose='point', look=-1, expr='happy')], '#f4d58d', transition=X,
        cam={'z': [(S(2), 1.15), (F(2, 1.0), 1.0)]})
    # 3: why that day? the shortest day: the low winter sun rising again, the sun festival
    add(S(3), [DSKY(sun=False, top='#ff9e00', mid='#ffb703', bottom='#ffd6a5'), dict(type='building', kind='museum', x=0.3, y=0.44, s=0.7),
               dict(type='planet', kind='sun', x=0.72, y=0.4, s=0.26, spin=0.2, ys=[(S(3), 0.02), (F(3, 1.0), -0.24)], sound='whoosh'),
               PU('SOLSTICE', y=0.08, at=F(3, 0.45)), M(x=0.8, s=0.26, pose='up', expr='wow')], '#ff9e00', transition=C, sparkles=True)
    # 4: the calculation: MAR 25 + nine months = DEC 25
    add(S(4), [dict(type='room', kind='studio'), DATE('MAR', '25', x=0.28, y=0.3, s=0.3, color='#2a9d8f', sound='pop'),
               dict(type='draw', kind='arrow', pts=[[0.42, 0.3], [0.6, 0.3]], bend=-0.3, color='#ffffff', at=F(4, 0.45), dur=0.6),
               HUD('+9 MONTHS', y=0.17, at=F(4, 0.5), sound='tick'), DATE('DEC', '25', x=0.74, y=0.3, s=0.3, at=F(4, 0.75), sound='ding'),
               M(pose='present', expr='grin')], '#3d405b', transition=X)
    # 5: historians still argue: two scholars, a tipping scale
    add(S(5), [dict(type='room', kind='library'), dict(type='scale', x=0.5, y=0.3, s=0.36, kf={'tip': [(S(5), -1), (F(5, 0.5), 1), (F(5, 1.0), -1)]}),
               P('p1', 0.2, pose='rant', expr='angry', talk=True), P('p2', 0.8, pose='nono', expr='angry', talk=True, sound='boing')], '#e9d8a6', transition='zoom')
    # 6: Santa grew out of Saint Nicholas, a bishop leaving a gift in secret at night
    add(S(6), [NSKY(horizon=0.44), dict(type='building', kind='house', x=0.68, y=0.44, s=0.7, color='#ffd6a5'),
               P('santa', 0.3, s=0.32, pose='cheer', expr='grin', sound='pop', out=F(6, 0.28))], '#03045e', transition=C)
    add(F(6, 0.3), [NSKY(horizon=0.44), dict(type='building', kind='house', x=0.68, y=0.44, s=0.7, color='#ffd6a5'),
                    P('nick', 0.3, s=0.32, pose='point', expr='happy', xs=[(F(6, 0.3), 0.22), (F(6, 0.8), 0.42)]),
                    dict(type='gift', x=0.6, y=0.43, s=0.1, at=F(6, 0.6), sound='pop'), HUD('1700 YEARS AGO', y=0.08, at=F(6, 0.75))], '#03045e', transition=X,
        cam={'z': [(F(6, 0.3), 1.0), (F(6, 1.0), 1.12)]})
    # 7: the red suit is not from Coca-Cola: an old red Santa card, BEFORE 1931
    add(S(7), [dict(type='room', kind='room', wall='#9d0208'), P('santa', 0.5, s=0.36, pose='hips', expr='smug'),
               PU('NOT COCA-COLA', y=0.08, at=F(7, 0.15), box='#e63946', color='#ffffff', sound='record_scratch')], '#9d0208', transition='zoom')
    add(F(7, 0.5), [NSKY(horizon=0.5), dict(type='sleigh', x=0.5, y=0.28, s=0.72, n=4, kf={'fly': [(F(7, 0.5), 1)]}, xs=[(F(7, 0.5), 0.42), (F(7, 1.0), 0.58)], sound='whoosh'),
                    P('santa', 0.3, y=0.3, s=0.1, xs=[(F(7, 0.5), 0.27), (F(7, 1.0), 0.43)]), HUD('BEFORE 1931', y=0.08, at=F(7, 0.6), sound='ding'), M(pose='up', expr='happy')], '#03045e', transition=X, sparkles=True)
    # 8: loop line -> back into frame 0
    add(S(8), [NSKY(), dict(type='church', x=0.84, y=0.44, s=0.34), dict(type='xmastree', style='candles', x=0.17, y=0.44, s=0.36),
               DATE('DEC', '25', x=0.55, y=0.32, s=0.34), E('❓', 0.75, 0.2, 0.13, at=F(8, 0.5), wobble=10, wobble_hz=3, sound='boing'),
               M(pose='shrug', expr='smug')], '#03045e', transition=X)
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#03045e', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'},
               'santa': {'shirt': '#d62828', 'beard': '#ffffff', 'hat': 'santa'}, 'nick': {'shirt': '#9d0208', 'beard': '#dee2e6', 'hat': 'mitre'},
               'p1': {'shirt': '#6a4c93', 'hair': '#adb5bd', 'glasses': True}, 'p2': {'shirt': '#2a9d8f', 'hair': '#6f4518', 'beard': '#6f4518'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/xmasshort_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
