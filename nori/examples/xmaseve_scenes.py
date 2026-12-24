"""Nori Short: 'Who invented Christmas, and why do presents come on the 24th?' (EN Get New Infos + SK Naučíme sa).
python3 examples/xmaseve_scenes.py en|sk   (owner 2026-12-24: punchy, 'Vianoce' in the title, who invented it, why the 24th, why 'Štedrý',
why presents). Sources in meta.json: Wikipedia 'Christmas Eve' (feast starts at sunset; Protestants moved the gift-bringer to the Christ
Child and the date from 6 Dec to Christmas Eve), Univ. of Liverpool (Chronograph of 354, list back to 336), evangelisch.de (Luther, 1531),
SITA (Štedrý = rich table, vilija from Latin vigilia), St Nicholas Center.
Sentences 0-8, EN and SK aligned 1:1. Frame 0: a lit tree with presents, a calendar page DEC 6 slammed over DEC 24, WHO INVENTED
CHRISTMAS? / KTO VYMYSLEL VIANOCE?, Nori recoils. Loop: '...Because...' runs back into the first line."""
import json, sys
TR = {'WHO INVENTED CHRISTMAS?': 'KTO VYMYSLEL VIANOCE?', 'DEC': 'DEC', 'ROME': 'RÍM', 'SUNSET': 'ZÁPAD SLNKA', 'EVE = VIGIL': 'VILIJA = VIGÍLIA',
      'GENEROUS EVENING': 'ŠTEDRÝ VEČER', '1500s': '16. STOROČIE', 'YEAR': 'ROK', 'CHRIST CHILD': 'JEŽIŠKO', 'FEAST STARTS': 'SVIATOK ZAČÍNA'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/xmaseve_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.99, 's': 0.3, 'talk': False, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, **k: dict(type='punch', text=tr(text), x=0.5, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    HUD = lambda v, y=0.1, **k: dict(type='hud', value=tr(v), label='', x=0.5, y=y, **{'size': 0.045, **k})
    DATE = lambda m, d, x=0.5, y=0.3, s=0.3, **k: dict(type='datepage', text=tr(m), day=str(d), x=x, y=y, s=s, **k)
    TREE = lambda x, y, s, st='modern', **k: dict(type='xmastree', style=st, x=x, y=y, s=s, **k)
    NSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'top': '#03045e', 'mid': '#023e8a', 'bottom': '#0077b6', 'sun': False,
                                                                                'stars': True, 'horizon': 0.44, 'ground': '#e9f5f9', **k})
    DSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.44, 'sun_x': 0.75, 'sun_y': 0.1, 'sun_r': 0.05, 'ground': '#d8c99b', **k})
    ROOM = lambda kind='room', **k: dict(type='room', kind=kind, **{'y': 0.46, **k})
    GIFTS = lambda y=0.44, **k: [dict(type='gift', x=x_, y=y, s=0.12, color=c, **k) for x_, c in ((0.62, '#e63946'), (0.76, '#4361ee'), (0.9, '#06d6a0'))]
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C, X = 'cut', 'whip'

    # 0: frame 0 = lit tree + presents, DEC 24 page with DEC 6 slammed over it, WHO INVENTED CHRISTMAS?, Nori recoils
    f0 = [ROOM('room', wall='#9d0208', instant=True), TREE(0.24, 0.46, 0.4, instant=True), *GIFTS(instant=True),
          DATE('DEC', '24', x=0.6, y=0.24, s=0.26, instant=True), E('❓', 0.82, 0.14, 0.1, instant=True, wobble=10, wobble_hz=3),
          PU('WHO INVENTED CHRISTMAS?', y=0.07, size=0.07 if lang == 'en' else 0.068, instant=True, box='#e63946', color='#ffffff'),
          M(pose='nono', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#9d0208', zoom=0.05)
    add(F(0, 0.42), [ROOM('room', wall='#9d0208'), TREE(0.24, 0.46, 0.4), *[dict(g, kf={'shake': [(F(0, 0.42), 1)]}) for g in GIFTS()],
                     DATE('DEC', '24', x=0.6, y=0.24, s=0.26), DATE('DEC', '6', x=0.62, y=0.26, s=0.3, at=F(0, 0.7), color='#4361ee', sound='thud'),
                     M(pose='up', expr='wow')], '#9d0208', transition=C, cam={'z': [(F(0, 0.42), 1.0), (F(0, 1.0), 1.15)]})
    # 1: Rome picked December 25th, by 336
    add(S(1), [DSKY(), dict(type='building', kind='museum', x=0.36, y=0.44, s=0.85), DATE('DEC', '25', x=0.76, y=0.22, s=0.24, sound='pop'),
               DATE('YEAR', '336', x=0.76, y=0.22, s=0.24, at=F(1, 0.65), color='#6a4c93', sound='ding'), M(x=0.78, s=0.28, pose='point', look=-1, expr='happy')], '#f4d58d', transition=X,
        cam={'z': [(S(1), 1.12), (F(1, 1.0), 1.0)]})
    # 2: so why the 24th? page 25 -> 24
    add(S(2), [ROOM('studio'), DATE('DEC', '25', x=0.5, y=0.28, s=0.34, out=F(2, 0.5)), DATE('DEC', '24', x=0.5, y=0.28, s=0.34, at=F(2, 0.5), sound='whoosh'),
               E('❓', 0.78, 0.14, 0.11, at=F(2, 0.6), wobble=10, wobble_hz=3, sound='boing'), M(pose='think', expr='think')], '#3d405b', transition=X)
    # 3: for the church a feast begins the evening before, at sunset
    add(S(3), [DSKY(sun=False, top='#ff7b00', mid='#ff9e00', bottom='#ffd6a5', ground='#e9f5f9'), dict(type='church', x=0.3, y=0.44, s=0.5),
               dict(type='planet', kind='sun', x=0.74, y=0.3, s=0.18, spin=0.1, ys=[(S(3), -0.12), (F(3, 1.0), 0.12)]), DATE('DEC', '24', x=0.78, y=0.15, s=0.16, at=F(3, 0.6), sound='pop'),
               HUD('SUNSET', y=0.06, at=F(3, 0.8), sound='ding'), M(pose='point', look=-1, expr='happy')], '#ff7b00', transition=C)
    # 4: the evening was called vigil / vilija
    add(S(4), [NSKY(), dict(type='church', x=0.3, y=0.44, s=0.5), dict(type='rain', density=0.25, angle=6, color='#ffffff'), E('⭐', 0.72, 0.12, 0.08, at=F(4, 0.2), sound='ding'),
               dict(type='halo', x=0.72, y=0.12, s=0.12, at=F(4, 0.2)), PU('EVE = VIGIL', y=0.26, size=0.06, at=F(4, 0.45)), M(pose='cheer', expr='happy')], '#03045e', transition=X, sparkles=True)
    # 5: why 'Štedrý' / generous: a table full of food
    add(S(5), [ROOM('room', wall='#ffe8d6'), dict(type='desk', x=0.5, y=0.38, s=0.8), dict(type='candle', x=0.12, y=0.33, s=0.09), dict(type='soupbowl', x=0.3, y=0.325, s=0.18, color='#e9c46a', sound='pop'),
               dict(type='carp', x=0.55, y=0.31, s=0.2, color='#bc6c25', at=F(5, 0.45), sound='pop'), dict(type='fruit', x=0.76, y=0.315, s=0.08, at=F(5, 0.6), sound='pop'), dict(type='fruit', x=0.86, y=0.315, s=0.08, at=F(5, 0.65)),
               PU('GENEROUS EVENING', y=0.08, size=0.065, at=F(5, 0.2)), M(pose='cheer', expr='grin')], '#ffe8d6', transition=C, sparkles=True)
    # 6: presents? Saint Nicholas brought them on December 6th
    add(S(6), [NSKY(), dict(type='building', kind='house', x=0.66, y=0.44, s=0.7, color='#ffd6a5'), P('nick', 0.28, pose='present', expr='happy', sound='pop'),
               dict(type='gift', x=0.56, y=0.42, s=0.1, at=F(6, 0.35), arc_from=[0.36, 0.5], sound='pop'), DATE('DEC', '6', x=0.8, y=0.14, s=0.16, color='#4361ee', at=F(6, 0.6), sound='ding')],
        '#03045e', transition=X)
    # 7: in the 1500s many Protestants moved the gifts to Christmas: DEC 6 -> DEC 24, the Christ Child brings them
    add(S(7), [ROOM('library'), HUD('1500s', y=0.06), DATE('DEC', '6', x=0.24, y=0.24, s=0.22, color='#4361ee'),
               dict(type='draw', kind='arrow', pts=[[0.38, 0.24], [0.6, 0.24]], bend=-0.3, color='#e63946', width=0.008, at=F(7, 0.3), dur=0.6),
               DATE('DEC', '24', x=0.76, y=0.24, s=0.22, at=F(7, 0.5), sound='ding'), M(pose='point', look=1, expr='wow')], '#e9d8a6', transition=C)
    add(F(7, 0.66), [ROOM('room', wall='#ffe8d6'), TREE(0.24, 0.46, 0.4, kf={'star': [(F(7, 0.66), 0), (F(7, 0.85), 1)]}), *GIFTS(at=F(7, 0.7), sound='pop'),
                     E('👼', 0.62, 0.16, 0.13, anim='bounce', sound='choir'), dict(type='halo', x=0.62, y=0.16, s=0.2), M(pose='cheer', expr='grin')], '#ffe8d6', transition=X, sparkles=True)
    # 8: loop line -> back into frame 0
    add(S(8), [ROOM('room', wall='#9d0208'), TREE(0.24, 0.46, 0.4), *GIFTS(), DATE('DEC', '24', x=0.6, y=0.24, s=0.26),
               E('❓', 0.82, 0.14, 0.1, at=F(8, 0.5), wobble=10, wobble_hz=3, sound='boing'), M(pose='shrug', expr='smug')], '#9d0208', transition=X)
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#9d0208', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}, 'nick': {'shirt': '#9d0208', 'beard': '#dee2e6', 'hat': 'mitre'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/xmaseve_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
