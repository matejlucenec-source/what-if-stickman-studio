"""Nori LONG (16:9): 'Who invented Christmas? The real story behind 25 December, the tree and Santa' (EN Get New Infos + SK Naučíme sa).
python3 examples/xmaslong_scenes.py en|sk
Trend: Christmas 2026 (Wikipedia top-read 'Christmas', Google Trends 'who invented Christmas', 'why is Christmas on December 25').
Sentences 0-71, EN and SK aligned 1:1 (F = fraction of a sentence's spoken span). Sentence 42 = the Myth-or-Fact pause (3.6 s countdown).
Sources (checked 2026-12-24 by an independent fact-check pass): Britannica 'Christmas', 'Chronograph of 354', 'Christmas tree', 'Santa Claus';
Biblical Archaeology Society (A. McGowan, 'How December 25 became Christmas'); UK Parliament / History.com (1647 ban, restored 1660);
Massachusetts Bay law 1659-1681 (5 shillings); US Senate / National Archives (Grant 1870 federal holiday); Strasbourg 1605 account
(Britannica); Illustrated London News 1848; Edison Papers / Smithsonian (Edward H. Johnson 1882, 80 bulbs); St Nicholas Center
(Myra, ~1700 years ago, secret gifts); Library of Congress (1823 'A Visit from St. Nicholas', Nast 1863/1866); The Coca-Cola Company
'Coke lore' + Snopes (red Santa before 1931, Sundblom from 1931); Smithsonian (Robert L. May 1939, Montgomery Ward, ~2.4 M copies);
V&A / Postal Museum (Henry Cole 1843, ~1000 cards, 1 shilling); Silent Night Society Oberndorf (1818, ~300 languages); Rauhes Haus
Hamburg (Wichern 1839 wheel); Britannica (Gerhard Lang, Advent calendar); Oxford English Dictionary / Merriam-Webster (Xmas, 1021);
Smithsonian NASM (Gemini 6, 16 Dec 1965, harmonica + bells); ÚĽUV / SME (Slovak Štedrý večer, carp since the inter-war years).
New props in props.py: xmastree (modern / old / candles), gift, candle, wreath (classic / wheel), xcard, datepage, sleigh, carp, bathtub,
soupbowl, church; mascot hats santa + mitre.
Frame 0: a snowy village at night, a calendar page with '?' instead of a day, a lit tree, NOBODY KNOWS, Nori shrugs."""
import json, sys

NIGHT, RED, GREEN, GOLD = '#03045e', '#e63946', '#2d6a4f', '#ffd166'
TR = {'NOBODY KNOWS': 'NIKTO NEVIE', 'BILLIONS': 'MILIARDY', 'BANNED!': 'ZAKÁZANÉ!', 'DEC': 'DEC', 'MAR': 'MAR', 'JAN': 'JAN', 'YEAR': 'ROK',
      'EASTER': 'VEĽKÁ NOC', 'IDEA 1': 'TEÓRIA 1', 'IDEA 2': 'TEÓRIA 2', 'SATURNALIA': 'SATURNÁLIE', 'SOLSTICE': 'SLNOVRAT',
      'UNCONQUERED SUN': 'NEPORAZITEĽNÉ SLNKO', '+9 MONTHS': '+9 MESIACOV', 'JULIAN CALENDAR': 'JULIÁNSKY KALENDÁR', 'BETHLEHEM': 'BETLEHEM',
      'ENGLAND': 'ANGLICKO', 'BOSTON': 'BOSTON', '5 SHILLINGS': '5 ŠILINGOV', 'HOLIDAY': 'VOĽNO', '~500 YEARS AGO': 'PRED ~500 ROKMI',
      'RIGA': 'RIGA', 'TALLINN': 'TALLINN', 'STRASBOURG': 'ŠTRASBURG', 'REAL FIRE!': 'ŽIVÝ OHEŇ!', 'LONDON 1848': 'LONDÝN 1848',
      '80 BULBS': '80 ŽIAROVIEK', 'SUBSCRIBE': 'ODBERAŤ', 'MYRA': 'MYRA', '~1700 YEARS AGO': 'PRED ~1700 ROKMI', 'NEW YORK': 'NEW YORK',
      '8 REINDEER': '8 SOBOV', 'NORTH POLE': 'SEVERNÝ PÓL', 'MYTH OR FACT?': 'MÝTUS ALEBO FAKT?', 'MYTH!': 'MÝTUS!',
      '2,400,000': '2 400 000', '~1000 CARDS': '~1000 POHĽADNÍC', '1 SHILLING': '1 ŠILING', 'FLOP': 'PROPADÁK', '~300 LANGUAGES': '~300 JAZYKOV',
      'HAMBURG 1839': 'HAMBURG 1839', 'MUNICH': 'MNÍCHOV', 'SLOVAKIA': 'SLOVENSKO', 'CHRISTKIND': 'CHRISTKIND', 'X = CHI': 'X = CHÍ',
      'FIRST SONG IN SPACE': 'PRVÁ PIESEŇ VO VESMÍRE', 'NOBODY. EVERYBODY.': 'NIKTO. VŠETCI.', '1700 YEARS': '1700 ROKOV',
      'MERRY CHRISTMAS!': 'VESELÉ VIANOCE!', 'SANTA CLAUS': 'SANTA CLAUS', 'SINTERKLAAS': 'SINTERKLAAS', '1931': '1931', 'AUG': 'AUG',
      '~100 YEARS': '~100 ROKOV', 'MORNING': 'RÁNO', '2 SURPRISES': '2 PREKVAPENIA', 'XMAS': 'XMAS', 'GEMINI 6': 'GEMINI 6', 'DAY 1': 'DEŇ 1'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/xmaslong_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    for n in range(72):   # the pause line may carry no words of its own in a bad alignment: borrow the gap after the previous one
        if n not in span and n - 1 in span: a, b = span[n - 1]; span[n] = (b + 0.1, b + 3.6)
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.88, 'y': 0.98, 's': 0.16, **k})
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.96, 's': 0.15, 'talk': False, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, x=0.42, y=0.14, size=0.06, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    HUD = lambda v, x=0.42, y=0.1, **k: dict(type='hud', value=tr(v), label='', x=min(x, 0.74), y=y, **{'size': 0.04, **k})
    DATE = lambda m, d, x=0.42, y=0.4, s=0.17, **k: dict(type='datepage', text=tr(m), day=str(d), x=x, y=y, s=s, **k)
    TREE = lambda x, y, s, st='modern', **k: dict(type='xmastree', style=st, x=x, y=y, s=s, **k)
    NSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'top': '#020314', 'mid': '#03045e', 'bottom': '#0077b6', 'sun': False,
                                                                                'stars': True, 'horizon': 0.78, 'ground': '#e9f5f9', **k})
    DSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.78, 'sun_x': 0.7, 'sun_y': 0.14, 'sun_r': 0.04, 'ground': '#d8c99b', **k})
    SNOW = lambda **k: dict(type='rain', density=0.25, angle=6, color='#ffffff', **k)
    ROOM = lambda kind='room', **k: dict(type='room', kind=kind, **k)
    HOUSE = lambda x, y=0.8, s=0.26, **k: dict(type='building', kind='house', x=x, y=y, s=s, **{'color': '#ffd6a5', **k})
    TEMPLE = lambda x=0.4, y=0.8, s=0.5, **k: dict(type='building', kind='museum', x=x, y=y, s=s, **k)
    SUN = lambda x, y, s, **k: dict(type='planet', kind='sun', x=x, y=y, s=s, spin=0.2, **k)
    sc = []
    def add(at, items, bg='#14213d', **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.06)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C, X, Z = 'cut', 'whip', 'zoom'
    VILLAGE = lambda inst=False: [NSKY(instant=inst), dict(type='church', x=0.14, y=0.8, s=0.2, instant=inst), HOUSE(0.3, instant=inst),
                                  HOUSE(0.66, s=0.22, color='#bde0fe', roof='#2b2d42', instant=inst)]

    # ---- 0-4 hook: nobody knows the birthday, yet billions celebrate one day; who invented it; the 1647 teaser
    f0 = [*VILLAGE(True), TREE(0.5, 0.82, 0.38, instant=True, kf={'lights': [(None, 1)]}), SNOW(instant=True),
          DATE('DEC', '?', x=0.34, y=0.36, s=0.15, instant=True), E('❓', 0.45, 0.2, 0.07, instant=True, wobble=10, wobble_hz=3),
          PU('NOBODY KNOWS', 0.42, 0.1, 0.065, instant=True, box=RED, color='#ffffff'), M(pose='shrug', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, NIGHT, zoom=0.04)
    add(F(0, 0.5), [dict(type='space', nebula='#3a0ca3', shooting=False), dict(type='globe', x=0.42, y=0.5, s=0.36, spin=0.12),
                    *[dict(type='gift', x=0.42 + dx, y=0.5 + dy, s=0.06, color=c, at=F(0, 0.55, 0.12 * i), sound='pop')
                      for i, (dx, dy, c) in enumerate([(-0.24, -0.22, RED), (0.24, -0.2, '#4361ee'), (-0.27, 0.2, '#06d6a0'), (0.26, 0.24, '#ffbe0b')])],
                    HUD('BILLIONS', y=0.08, at=F(0, 0.75), sound='ding'), M(pose='up', expr='wow')], '#070818', transition=X)
    add(S(1), [ROOM('room', wall='#3a0ca3'), DATE('DEC', '25', x=0.12, y=0.42, s=0.13, sound='pop'), TREE(0.32, 0.72, 0.3, at=F(1, 0.45), sound='pop'),
               P('santa', 0.52, s=0.16, y=0.74, at=F(1, 0.62), pose='cheer', expr='grin', sound='boing'), dict(type='gift', x=0.7, y=0.7, s=0.1, at=F(1, 0.85), sound='pop'),
               E('❓', 0.42, 0.14, 0.07, wobble=10, wobble_hz=3), M(pose='think', expr='think')], '#3a0ca3', transition=Z)
    add(S(2), [ROOM('room', wall='#ffe8d6'), TREE(0.22, 0.74, 0.34), dict(type='gift', x=0.5, y=0.62, s=0.18, kf={'shake': [(S(2), 1), (F(2, 0.5), 0)], 'open': [(F(2, 0.55), 0), (F(2, 0.8), 1)]}, sound='ding'),
               M(x=0.78, s=0.22, pose='present', expr='grin')], '#ffe8d6', transition=X, sparkles=True)
    add(S(3), [ROOM('library'), TREE(0.36, 0.76, 0.32), dict(type='jail', x=0.36, y=0.6, w=0.24, h=0.52, at=F(3, 0.5), sound='thud'),
               PU('BANNED!', 0.36, 0.14, 0.07, at=F(3, 0.6), box=RED, color='#ffffff'), M(pose='nono', expr='wow')], '#e9d8a6', transition=C,
        cam={'z': [(S(3), 1.0), (F(3, 1.0), 1.15)], 'x': [(S(3), 0.0), (F(3, 1.0), -0.04)]})
    add(S(4), [ROOM('studio'), DATE('DEC', '25', x=0.42, y=0.42, s=0.24, sound='whoosh', anim='bounce'), M(pose='point', look=-1, expr='happy')], '#3d405b', transition=Z)

    # ---- 5-18 the date
    add(S(5), [ROOM('library'), dict(type='scroll', x=0.3, y=0.42, s=0.3, kf={'open': [(S(5), 0), (F(5, 0.25), 1)]}, sound='whoosh'),
               DATE('???', '?', x=0.6, y=0.4, s=0.15, at=F(5, 0.35), sound='boing'), E('🚫', 0.6, 0.42, 0.11, at=F(5, 0.6), sound='thud'),
               M(pose='nono', expr='flat')], '#e9d8a6', transition=X)
    add(S(6), [DSKY(top='#ffafcc', mid='#ffc8dd', bottom='#fde2e4', sun=False), dict(type='church', x=0.3, y=0.8, s=0.26),
               SUN(0.62, 0.5, 0.12, ys=[(S(6), 0.12), (F(6, 0.8), -0.2)], sound='whoosh'), PU('EASTER', 0.62, 0.12, 0.06, at=F(6, 0.3)),
               M(pose='point', look=-1, expr='happy')], '#ffafcc', transition=C)
    add(S(7), [DSKY(), TEMPLE(0.3), dict(type='scroll', x=0.62, y=0.4, s=0.24, sound='whoosh'), DATE('DEC', '25', x=0.62, y=0.4, s=0.1, at=F(7, 0.4), sound='pop'),
               HUD('354', x=0.62, y=0.1, at=F(7, 0.75), sound='ding'), M(pose='point', look=-1, expr='happy')], '#f4d58d', transition=X,
        cam={'z': [(S(7), 1.12), (F(7, 1.0), 1.0)]})
    add(S(8), [DSKY(), TEMPLE(0.18, s=0.34), DATE('YEAR', '354', x=0.62, y=0.4, s=0.15), dict(type='draw', kind='arrow', pts=[[0.53, 0.4], [0.38, 0.4]], bend=0.3, color='#1b1712', at=F(8, 0.3), dur=0.5),
               DATE('YEAR', '336', x=0.3, y=0.4, s=0.15, at=F(8, 0.45), sound='pop'), M(pose='think', expr='smug')], '#f4d58d', transition=C)
    add(S(9), [NSKY(horizon=0.8, ground='#d8c99b'), *[HOUSE(x_, s=0.18, color='#e9d8a6', roof='#bc6c25') for x_ in (0.18, 0.36, 0.56)], E('⭐', 0.42, 0.16, 0.08, at=F(9, 0.3), sound='ding'),
               dict(type='halo', x=0.42, y=0.16, s=0.12, at=F(9, 0.3)), PU('BETHLEHEM', 0.42, 0.34, 0.05, at=F(9, 0.6)), M(pose='up', expr='happy')], NIGHT, transition=X, sparkles=True)
    add(S(10), [ROOM('studio'), DATE('DEC', '25', x=0.42, y=0.4, s=0.18), E('❓', 0.56, 0.2, 0.07, at=F(10, 0.2), wobble=10, wobble_hz=3, sound='boing'),
                PU('IDEA 1', 0.2, 0.3, 0.045, at=F(10, 0.6), sound='pop'), PU('IDEA 2', 0.66, 0.3, 0.045, at=F(10, 0.75), box='#4cc9f0'), M(pose='think', expr='think')], '#3d405b', transition=Z)
    add(S(11), [DSKY(), TEMPLE(0.26, s=0.4), P('p1', 0.5, pose='cheer', expr='grin'), P('p2', 0.64, pose='cheer', expr='happy', at=F(11, 0.3), sound='pop'),
                PU('IDEA 1', 0.42, 0.1, 0.05), M(pose='point', look=-1, expr='happy')], '#f4d58d', transition=X)
    add(S(12), [ROOM('room', wall='#9d0208'), DATE('DEC', '17', x=0.18, y=0.36, s=0.12, sound='pop'), dict(type='soupbowl', x=0.42, y=0.66, s=0.12, at=F(12, 0.55)),
                dict(type='gift', x=0.6, y=0.66, s=0.08, at=F(12, 0.45), sound='pop'), P('p1', 0.3, pose='cheer', expr='grin'), P('p2', 0.7, pose='cheer', expr='grin'),
                PU('SATURNALIA', 0.42, 0.1, 0.05, at=F(12, 0.1)), M(pose='talk', expr='grin')], '#9d0208', transition=C, sparkles=True)
    add(S(13), [DSKY(sun=False, top='#ff9e00', mid='#ffb703', bottom='#ffd6a5'), TEMPLE(0.24, s=0.36), SUN(0.6, 0.62, 0.12, ys=[(S(13), 0.12), (F(13, 1.0), -0.26)], sound='whoosh'),
                PU('SOLSTICE', 0.42, 0.1, 0.05, at=F(13, 0.35)), M(pose='up', expr='wow')], '#ff9e00', transition=X)
    add(S(14), [DSKY(sun=False, top='#ff9e00', mid='#ffb703', bottom='#ffd6a5'), SUN(0.42, 0.42, 0.18), dict(type='halo', x=0.42, y=0.42, s=0.26, at=F(14, 0.5), sound='choir'),
                DATE('DEC', '25', x=0.14, y=0.4, s=0.11, at=F(14, 0.6), sound='pop'), HUD('UNCONQUERED SUN', y=0.08, at=F(14, 0.4)), M(pose='cheer', expr='grin')], '#ff9e00', transition=Z)
    add(S(15), [ROOM('studio'), PU('IDEA 2', 0.42, 0.1, 0.05, box='#4cc9f0'), DATE('MAR', '25', x=0.42, y=0.44, s=0.2, color='#2a9d8f', at=F(15, 0.4), sound='pop'),
                M(pose='point', look=-1, expr='happy')], '#3d405b', transition=X)
    add(S(16), [ROOM('studio'), DATE('MAR', '25', x=0.18, y=0.44, s=0.16, color='#2a9d8f'), dict(type='draw', kind='arrow', pts=[[0.28, 0.44], [0.56, 0.44]], bend=-0.3, color='#ffffff', at=F(16, 0.1), dur=0.6),
                HUD('+9 MONTHS', y=0.2, at=F(16, 0.15), sound='tick'), DATE('DEC', '25', x=0.66, y=0.44, s=0.16, at=F(16, 0.65), sound='ding'), M(pose='present', expr='grin')], '#3d405b', transition=C)
    add(S(17), [ROOM('library'), dict(type='scale', x=0.42, y=0.46, s=0.3, kf={'tip': [(S(17), -1), (F(17, 0.4), 1), (F(17, 0.75), -1), (F(17, 1.0), 0)]}),
                P('p3', 0.18, pose='rant', expr='angry', talk=True), P('p2', 0.66, pose='nono', expr='angry', talk=True, sound='boing'), M(pose='shrug', expr='smug')], '#e9d8a6', transition=Z)
    add(S(18), [NSKY(), dict(type='church', x=0.18, y=0.8, s=0.22), SNOW(), DATE('DEC', '25', x=0.38, y=0.36, s=0.13), dict(type='draw', kind='arrow', pts=[[0.46, 0.36], [0.58, 0.36]], bend=-0.3, color='#ffffff', at=F(18, 0.3), dur=0.5),
                DATE('JAN', '7', x=0.66, y=0.36, s=0.13, color='#4361ee', at=F(18, 0.35), sound='ding'), HUD('JULIAN CALENDAR', y=0.08, at=F(18, 0.65)), M(pose='point', look=-1, expr='happy')], NIGHT, transition=X)

    # ---- 19-25 the ban
    add(S(19), [ROOM('library', wall='#2b2d42'), M(x=0.5, s=0.24, pose='present', expr='smug'), E('🤫', 0.66, 0.3, 0.07, at=F(19, 0.4), sound='pop')], '#2b2d42', transition=Z,
        cam={'z': [(S(19), 1.0), (F(19, 1.0), 1.15)]})
    add(S(20), [DSKY(top='#6c757d', mid='#adb5bd', bottom='#dee2e6', sun=False), dict(type='building', kind='capitol', x=0.28, y=0.8, s=0.44), DATE('YEAR', '1647', x=0.62, y=0.36, s=0.14, sound='thud'),
                PU('BANNED!', 0.42, 0.1, 0.06, at=F(20, 0.7), box=RED, color='#ffffff', sound='record_scratch'), M(pose='nono', expr='wow')], '#6c757d', transition=X)
    add(S(21), [ROOM('room', wall='#495057'), dict(type='soupbowl', x=0.2, y=0.66, s=0.12), dict(type='bottle', x=0.3, y=0.64, s=0.06),
                P('pur', 0.5, s=0.18, pose='rant', expr='angry', talk=True, sound='boing'), dict(type='scroll', x=0.68, y=0.4, s=0.16, at=F(21, 0.6)), E('🚫', 0.25, 0.5, 0.09, at=F(21, 0.5), sound='thud'),
                M(pose='shrug', expr='flat')], '#495057', transition=C)
    add(S(22), [ROOM('room', wall='#ffe8d6'), TREE(0.36, 0.76, 0.32, kf={'lights': [(S(22), 0), (F(22, 0.6), 1)]}),
                dict(type='jail', x=0.36, y=0.6, w=0.24, h=0.52, out=F(22, 0.35), sound='whoosh'), DATE('YEAR', '1660', x=0.64, y=0.38, s=0.13, at=F(22, 0.5), sound='ding'),
                M(pose='cheer', expr='grin')], '#ffe8d6', transition=X, sparkles=True)
    add(S(23), [NSKY(ground='#ced4da'), *[HOUSE(x_, s=0.18, color=c, roof='#495057') for x_, c in ((0.12, '#adb5bd'), (0.3, '#ced4da'), (0.5, '#adb5bd'))],
                PU('BOSTON', 0.32, 0.12, 0.05), HUD('1659-1681', x=0.66, y=0.3, at=F(23, 0.5), sound='ding'), M(pose='point', look=-1, expr='happy')], NIGHT, transition=X)
    add(S(24), [NSKY(ground='#ced4da'), HOUSE(0.18, s=0.22, color='#adb5bd'), P('kid', 0.36, s=0.12, pose='cheer', expr='grin'), P('pur', 0.56, s=0.17, pose='rant', expr='angry', at=F(24, 0.2), sound='boing'),
                E('🪙', 0.46, 0.4, 0.06, at=F(24, 0.6), sound='ding'), HUD('5 SHILLINGS', y=0.1, at=F(24, 0.6)), M(pose='shrug', expr='wow')], NIGHT, transition=C)
    add(S(25), [DSKY(), dict(type='building', kind='capitol', x=0.3, y=0.8, s=0.42), P('grant', 0.58, s=0.17, pose='talk', expr='happy', talk=True),
                DATE('YEAR', '1870', x=0.58, y=0.32, s=0.12, at=F(25, 0.7), sound='pop'), HUD('HOLIDAY', y=0.08, at=F(25, 0.5)), M(pose='cheer', expr='grin')], '#a8dadc', transition=X)

    # ---- 26-33 the tree
    add(S(26), [ROOM('room', wall='#2d6a4f'), TREE(0.42, 0.78, 0.4, sound='pop'), E('❓', 0.58, 0.2, 0.07, at=F(26, 0.5), wobble=10, wobble_hz=3, sound='boing'), M(pose='think', expr='think')],
        '#2d6a4f', transition=Z)
    add(S(27), [DSKY(ground='#e9f5f9', top='#90e0ef', mid='#caf0f8', bottom='#e9f5f9'), dict(type='hills', y=0.66, color='#e9f5f9', color2='#bcd4e6'),
                *[dict(type='tree', kind='pine', x=0.08 + 0.1 * i, y=0.76 - 0.02 * (i % 2), s=0.12, color='#1b4332', at=F(27, 0.05 * i)) for i in range(7)],
                dict(type='sea', y=0.82, color='#0077b6'), HUD('~500 YEARS AGO', y=0.08, at=F(27, 0.6), sound='ding'), M(pose='point', look=-1, expr='happy')], '#90e0ef', transition=X)
    add(S(28), [DSKY(), dict(type='church', x=0.18, y=0.8, s=0.24), dict(type='church', x=0.62, y=0.8, s=0.24), PU('RIGA', 0.18, 0.22, 0.04), PU('TALLINN', 0.62, 0.22, 0.04, box='#4cc9f0'),
                TREE(0.38, 0.8, 0.22, at=F(28, 0.3), sound='pop'), E('❓', 0.38, 0.36, 0.07, at=F(28, 0.6), wobble=10, wobble_hz=3, sound='boing'), M(pose='shrug', expr='smug')], '#a8dadc', transition=C)
    add(S(29), [ROOM('room', wall='#e9d8a6'), TREE(0.32, 0.78, 0.4, 'old', sound='pop'), DATE('YEAR', '1605', x=0.62, y=0.34, s=0.12, at=F(29, 0.15), sound='ding'),
                PU('STRASBOURG', 0.62, 0.1, 0.045, at=F(29, 0.3)), M(pose='present', expr='happy')], '#e9d8a6', transition=X,
        cam={'z': [(F(29, 0.4), 1.0), (F(29, 1.0), 1.18)], 'x': [(F(29, 0.4), 0.0), (F(29, 1.0), -0.06)]})
    add(S(30), [ROOM('room', wall='#3c096c'), TREE(0.38, 0.78, 0.42, 'candles', sound='pop'), dict(type='fire', x=0.5, y=0.5, s=0.08, at=F(30, 0.6), sound='whoosh'),
                PU('REAL FIRE!', 0.4, 0.1, 0.055, at=F(30, 0.55), box=RED, color='#ffffff'), M(pose='nono', expr='wow')], '#3c096c', transition=Z)
    add(S(31), [ROOM('room', wall='#cdb4db'), TREE(0.36, 0.78, 0.34, 'candles'), P('queen', 0.14, s=0.15, pose='present', expr='happy'), P('albert', 0.58, s=0.16, pose='talk', expr='happy'),
                P('kid', 0.24, s=0.09, pose='cheer', expr='grin', at=F(31, 0.5)), P('kid2', 0.48, s=0.09, pose='cheer', expr='grin', at=F(31, 0.55), sound='pop'),
                HUD('LONDON 1848', y=0.08, at=F(31, 0.2))], '#cdb4db', transition=X)
    add(S(32), [NSKY(), SNOW(), *[HOUSE(0.08 + 0.16 * i, s=0.17, color=c) for i, c in enumerate(['#ffd6a5', '#bde0fe', '#ffc8dd', '#caffbf', '#fdffb6'])],
                *[TREE(0.08 + 0.16 * i, 0.63, 0.1, at=F(32, 0.1 + 0.12 * i), sound='pop') for i in range(5)], M(pose='cheer', expr='grin')], NIGHT, transition=C)
    add(S(33), [ROOM('room', wall='#14213d'), TREE(0.36, 0.78, 0.42, kf={'lights': [(S(33), 0), (F(33, 0.55), 0), (F(33, 0.62), 1)], 'star': [(F(33, 0.6), 0), (F(33, 0.7), 1)]}),
                P('johnson', 0.62, s=0.16, pose='present', expr='happy'), dict(type='flash', at=F(33, 0.6), sound='ding'), HUD('80 BULBS', y=0.08, at=F(33, 0.65)), M(pose='up', expr='wow')],
        '#14213d', transition=X, cam={'z': [(S(33), 1.12), (F(33, 1.0), 1.0)]})

    # ---- 34 mid-video subscribe ask: logo + subscribe button gag
    add(S(34), [dict(type='img', path=f'assets/brand/logos/{lang}.png', x=0.22, y=0.4, s=0.22, anim='bounce', sound='pop'),
                dict(type='subbutton', x=0.56, y=0.42, s=0.4, text=tr('SUBSCRIBE'), kf={'press': [(F(34, 0.45), 0), (F(34, 0.55), 1)], 'bell': [(F(34, 0.55), 0), (F(34, 0.7), 1)]}),
                M(pose='point', look=-1, expr='grin')], '#ff006e', pattern='rays', transition=Z)

    # ---- 35-46 Santa
    add(S(35), [ROOM('studio'), P('santa', 0.32, s=0.2, pose='cheer', expr='grin', out=F(35, 0.5)), dict(type='steamburst', x=0.32, y=0.6, s=0.2, at=F(35, 0.48), sound='whoosh'),
                P('nick', 0.32, s=0.2, pose='present', expr='happy', at=F(35, 0.52)), M(pose='point', look=-1, expr='wow')], '#3d405b', transition=X)
    add(S(36), [DSKY(top='#ffb703', mid='#ffd166', bottom='#ffe8d6', sun_x=0.7), dict(type='church', x=0.2, y=0.8, s=0.26), P('nick', 0.46, s=0.17, pose='talk', expr='happy'),
                PU('MYRA', 0.42, 0.12, 0.05), HUD('~1700 YEARS AGO', x=0.66, y=0.3, at=F(36, 0.6)), M(pose='point', look=-1, expr='happy')], '#ffd166', transition=C)
    add(S(37), [NSKY(), HOUSE(0.56, s=0.4), P('nick', 0.2, s=0.16, pose='show', expr='happy', xs=[(S(37), 0.14), (F(37, 0.45), 0.34)]),
                dict(type='gift', x=0.48, y=0.62, s=0.07, at=F(37, 0.5), arc_from=[0.36, 0.6], sound='pop'), E('🤫', 0.34, 0.3, 0.06, at=F(37, 0.3)), M(pose='cheer', expr='happy')], NIGHT,
        transition=X, cam={'z': [(S(37), 1.0), (F(37, 1.0), 1.12)]})
    add(S(38), [dict(type='sea', y=0.62, color='#0077b6'), dict(type='city', y=0.62, at=F(38, 0.5)), dict(type='ship', x=0.3, y=0.6, s=0.26, xs=[(S(38), 0.14), (F(38, 0.6), 0.4)], sound='whoosh'),
                PU('SINTERKLAAS', 0.3, 0.12, 0.045, out=F(38, 0.66)), PU('SANTA CLAUS', 0.42, 0.12, 0.05, at=F(38, 0.7), box=RED, color='#ffffff', sound='ding'), M(pose='point', look=-1, expr='happy')],
        '#90e0ef', transition=C)
    add(S(39), [NSKY(horizon=0.88), dict(type='sleigh', x=0.4, y=0.36, s=0.62, n=8, xs=[(S(39), 0.3), (F(39, 1.0), 0.5)], sound='whoosh'),
                P('santa', 0.2, y=0.38, s=0.07, xs=[(S(39), 0.07), (F(39, 1.0), 0.27)]), HUD('1823', x=0.2, y=0.1, sound='ding'), PU('8 REINDEER', 0.52, 0.66, 0.045, at=F(39, 0.6)),
                M(pose='up', expr='wow')], NIGHT, transition=X, sparkles=True)
    add(S(40), [ROOM('studio', wall='#495057'), dict(type='easel', x=0.32, y=0.56, s=0.34, stripes=[]), P('santa', 0.32, y=0.6, s=0.1, at=F(40, 0.3), sound='pop'),
                dict(type='brush', x=0.46, y=0.46, s=0.12, angle=-30, kf={'paint': [(S(40), 0), (F(40, 0.45), 1)]}), HUD('1863', x=0.62, y=0.1, sound='ding'), M(pose='talk', expr='happy')], '#495057', transition=C)
    add(F(40, 0.55), [dict(type='hills', y=0.66, color='#e9f5f9', color2='#bcd4e6'), SNOW(), HOUSE(0.36, s=0.26, color='#e63946', roof='#ffffff'),
                      P('santa', 0.56, s=0.14, pose='cheer', expr='grin', sound='boing'), PU('NORTH POLE', 0.42, 0.12, 0.05, at=F(40, 0.7)), M(pose='shrug', expr='happy')], '#90e0ef', transition=X)
    add(S(41), [PU('MYTH OR FACT?', 0.5, 0.18, 0.07 if lang == 'en' else 0.055, rot=-4), P('santa', 0.22, s=0.15, y=0.98, pose='hips', expr='smug', at=F(41, 0.4), sound='pop'),
                E('🥤', 0.56, 0.6, 0.08, at=F(41, 0.7), sound='pop'), M(x=0.84, s=0.18, pose='cheer', expr='grin')], '#ff006e', pattern='rays', transition=Z)
    add(S(42), [P('santa', 0.36, s=0.2, y=0.98, pose='hips', expr='smug'), M(pose='think', expr='smug'),
                *[E(e, 0.6, 0.4, 0.12, at=F(42, 1.0, 0.25 + 1.1 * i), out=F(42, 1.0, 1.25 + 1.1 * i), anim='bounce', sound='tap') for i, e in enumerate(['3️⃣', '2️⃣', '1️⃣'])]],
        '#7209b7', transition=X, cam={'z': [(S(42), 1.0), (F(42, 1.0, 3.6), 1.1)]})
    add(S(43), [ROOM('room', wall='#9d0208'), P('santa', 0.36, s=0.2, y=0.98, pose='cheer', expr='grin'), PU('MYTH!', 0.6, 0.3, 0.09, box=RED, color='#ffffff', rot=-6, sound='record_scratch'),
                M(pose='nono', expr='smug')], '#9d0208', transition=Z)
    add(S(44), [ROOM('studio', wall='#6c757d'), dict(type='easel', x=0.3, y=0.56, s=0.34, stripes=[]), P('santa', 0.3, y=0.62, s=0.12, sound='pop'),
                P('santa', 0.6, s=0.21, pose='hips', expr='grin', at=F(44, 0.55), sound='boing'), HUD('1931', x=0.42, y=0.08, at=F(44, 0.3), sound='ding'), M(pose='up', expr='wow')], '#6c757d', transition=X)
    add(S(45), [NSKY(horizon=0.88), dict(type='sleigh', x=0.42, y=0.4, s=0.5, n=4, rednose=True, xs=[(S(45), 0.3), (F(45, 1.0), 0.5)], sound='whoosh'),
                DATE('YEAR', '1939', x=0.14, y=0.3, s=0.11, at=F(45, 0.65), sound='ding'), E('🔴', 0.62, 0.34, 0.03, at=F(45, 0.2)), M(pose='point', look=-1, expr='happy')], NIGHT, transition=C, sparkles=True)
    add(S(46), [ROOM('library'), *[dict(type='scroll', x=0.1 + 0.11 * (i % 6), y=0.36 + 0.18 * (i // 6), s=0.1, at=F(46, 0.04 * i), **({'sound': 'pop'} if i % 3 == 0 else {})) for i in range(12)],
                HUD('2,400,000', y=0.08, at=F(46, 0.5), sound='ding'), M(pose='up', expr='wow')], '#e9d8a6', transition=X)

    # ---- 47-54 cards, Silent Night, Advent
    add(S(47), [ROOM('room', wall='#2d6a4f'), dict(type='xcard', x=0.42, y=0.42, s=0.3, kf={'open': [(S(47), 0), (F(47, 0.6), 1)]}, sound='whoosh'), M(pose='think', expr='think')], '#2d6a4f', transition=Z)
    add(S(48), [ROOM('room', wall='#2d6a4f'), DATE('YEAR', '1843', x=0.12, y=0.32, s=0.1, sound='pop'), P('cole', 0.2, s=0.15, pose='present', expr='happy', at=F(48, 0.1)),
                *[dict(type='xcard', x=0.44 + 0.03 * i, y=0.42 - 0.02 * i, s=0.2, at=F(48, 0.3 + 0.05 * i)) for i in range(5)],
                HUD('~1000 CARDS', x=0.5, y=0.1, at=F(48, 0.35)), PU('1 SHILLING', 0.52, 0.74, 0.045, at=F(48, 0.75), sound='ding'), M(pose='point', look=-1, expr='happy')], '#2d6a4f', transition=C)
    add(S(49), [ROOM('room', wall='#6c757d'), *[dict(type='xcard', x=0.44 + 0.03 * i, y=0.42 - 0.02 * i, s=0.2) for i in range(5)], P('p1', 0.16, pose='nono', expr='sad'),
                PU('FLOP', 0.46, 0.14, 0.06, at=F(49, 0.6), box=RED, color='#ffffff', sound='boing'), M(pose='shrug', expr='sad')], '#6c757d', transition=X)
    add(S(50), [NSKY(), SNOW(), dict(type='church', x=0.36, y=0.82, s=0.36, sound='pop'), E('🎵', 0.5, 0.32, 0.05, at=F(50, 0.4), wobble=8, wobble_hz=2, sound='choir'),
                E('🎶', 0.24, 0.24, 0.05, at=F(50, 0.55), wobble=8, wobble_hz=2), HUD('1818', x=0.66, y=0.1, at=F(50, 0.1)), M(pose='cheer', expr='happy')], NIGHT, transition=X,
        cam={'z': [(S(50), 1.0), (F(50, 1.0), 1.1)]})
    add(S(51), [dict(type='space', nebula='#3a0ca3', shooting=False), dict(type='globe', x=0.42, y=0.5, s=0.36, spin=0.15),
                *[E('🎵', 0.42 + dx, 0.5 + dy, 0.04, at=F(51, 0.1 * i), wobble=8, wobble_hz=2) for i, (dx, dy) in enumerate([(-0.24, -0.2), (0.24, -0.24), (-0.26, 0.22), (0.25, 0.2)][:2])],
                HUD('~300 LANGUAGES', y=0.08, at=F(51, 0.4), sound='ding'), M(pose='up', expr='happy')], '#070818', transition=C)
    add(S(52), [ROOM('room', wall='#e9c46a'), dict(type='wreath', kind='wheel', x=0.38, y=0.44, s=0.34, kf={'lit': [(S(52), 0)]}, at=F(52, 0.55), sound='thud'),
                P('wichern', 0.14, s=0.16, pose='talk', expr='happy', talk=False), HUD('HAMBURG 1839', y=0.08, at=F(52, 0.15)), M(pose='point', look=-1, expr='happy')], '#e9c46a', transition=X)
    add(S(53), [ROOM('room', wall='#264653'), dict(type='wreath', kind='wheel', x=0.38, y=0.42, s=0.34, kf={'lit': [(S(53), 0), (F(53, 1.0), 24)]}),
                *[P(f'k{i}', 0.16 + 0.08 * i, s=0.08, pose='cheer', expr='grin') for i in range(3)], M(pose='cheer', expr='happy')], '#264653', transition=C, sparkles=True)
    add(S(54), [ROOM('room', wall='#ffe8d6'), *[DATE('DEC', str(d + 1), x=0.1 + 0.105 * (d % 6), y=0.26 + 0.22 * (d // 6), s=0.075, at=F(54, 0.03 * d)) for d in range(12)],
                PU('MUNICH', 0.42, 0.08, 0.045, at=F(54, 0.4)), M(pose='present', expr='grin')], '#ffe8d6', transition=X)

    # ---- 55-61 Slovakia and the neighbours
    add(S(55), [dict(type='space', nebula='#3a0ca3', shooting=False), dict(type='globe', x=0.42, y=0.5, s=0.36, spin=0.2), dict(type='draw', kind='circle', pts=[[0.45, 0.36], [0.04, 0.06]], color=RED, at=F(55, 0.5), dur=0.5, sound='ding'),
                PU('SLOVAKIA', 0.42, 0.1, 0.05, at=F(55, 0.6)), M(pose='point', look=-1, expr='grin')], '#070818', transition=Z, cam={'z': [(S(55), 1.0), (F(55, 1.0), 1.35)], 'y': [(S(55), 0.0), (F(55, 1.0), 0.06)]})
    add(S(56), [*VILLAGE(), SNOW(), TREE(0.5, 0.82, 0.3), DATE('DEC', '24', x=0.7, y=0.3, s=0.12, at=F(56, 0.4), sound='ding'), M(x=0.88, pose='cheer', expr='grin')], NIGHT, transition=X)
    add(S(57), [ROOM('room', wall='#ffe8d6'), TREE(0.16, 0.78, 0.3), *[dict(type='gift', x=0.1 + 0.05 * i, y=0.76, s=0.06, color=c, at=F(57, 0.5 + 0.1 * i), sound='pop') for i, c in enumerate([RED, '#4361ee', '#06d6a0'])],
                dict(type='desk', x=0.56, y=0.8, s=0.3), P('mom', 0.46, s=0.14, pose='talk', expr='happy'), P('kid', 0.6, s=0.1, pose='cheer', expr='grin'), E('🔔', 0.2, 0.2, 0.05, at=F(57, 0.75), wobble=12, wobble_hz=4, sound='ding'),
                M(pose='present', expr='happy')], '#ffe8d6', transition=C, sparkles=True)
    add(S(58), [ROOM('room', wall='#fefae0'), dict(type='soupbowl', x=0.3, y=0.6, s=0.22, color='#e9c46a', sound='pop'), dict(type='carp', x=0.6, y=0.56, s=0.22, color='#bc6c25', at=F(58, 0.6), sound='pop'),
                M(pose='cheer', expr='grin')], '#fefae0', transition=X)
    add(S(59), [ROOM('room', wall='#bde0fe'), dict(type='bathtub', x=0.36, y=0.7, s=0.4), dict(type='carp', x=0.36, y=0.6, s=0.18, kf={'flop': [(F(59, 0.4), 0), (F(59, 0.6), 1), (F(59, 0.8), 0)]}),
                HUD('~100 YEARS', y=0.08, at=F(59, 0.3), sound='ding'), M(pose='shrug', expr='smug')], '#bde0fe', transition=C)
    add(S(60), [NSKY(), SNOW(), dict(type='church', x=0.2, y=0.8, s=0.24), HOUSE(0.46, s=0.24, color='#ffc8dd'), E('👼', 0.62, 0.3, 0.07, at=F(60, 0.6), anim='bounce', sound='choir'),
                PU('CHRISTKIND', 0.42, 0.1, 0.05, at=F(60, 0.6)), M(pose='point', look=-1, expr='happy')], NIGHT, transition=X)
    add(S(61), [NSKY(), HOUSE(0.4, s=0.36), dict(type='sleigh', x=0.4, y=0.24, s=0.36, n=4, xs=[(S(61), 0.2), (F(61, 0.45), 0.42)], sound='whoosh'), M(pose='up', expr='happy')], NIGHT, transition=C)
    add(F(61, 0.5), [ROOM('room', wall='#ffe8d6'), TREE(0.24, 0.78, 0.32), dict(type='gift', x=0.46, y=0.7, s=0.12, kf={'open': [(F(61, 0.6), 0), (F(61, 0.9), 1)]}, sound='ding'),
                     E('☀️', 0.66, 0.2, 0.06), P('kid', 0.58, s=0.1, pose='cheer', expr='grin'), M(pose='cheer', expr='grin')], '#ffe8d6', transition=X, sparkles=True)

    # ---- 62-65 two surprises
    add(S(62), [ROOM('studio'), dict(type='gift', x=0.3, y=0.6, s=0.16, kf={'shake': [(S(62), 1)]}, sound='boing'), dict(type='gift', x=0.54, y=0.6, s=0.16, color='#4361ee', kf={'shake': [(S(62), 1)]}),
                M(pose='present', expr='grin')], '#3d405b', transition=Z)
    add(S(63), [ROOM('library'), dict(type='scroll', x=0.3, y=0.42, s=0.26), PU('XMAS', 0.3, 0.4, 0.07, rot=0, at=F(63, 0.1), sound='pop'),
                dict(type='draw', kind='circle', pts=[[0.25, 0.4], [0.035, 0.06]], color=RED, at=F(63, 0.55), dur=0.5, sound='ding'),
                HUD('X = CHI', x=0.62, y=0.3, at=F(63, 0.65)), M(pose='point', look=-1, expr='happy')], '#e9d8a6', transition=X)
    add(S(64), [ROOM('library'), dict(type='scroll', x=0.36, y=0.44, s=0.3, kf={'open': [(S(64), 0), (F(64, 0.4), 1)]}), dict(type='brush', x=0.5, y=0.4, s=0.1, angle=-30, kf={'paint': [(S(64), 0), (F(64, 1.0), 1)]}),
                DATE('YEAR', '1021', x=0.66, y=0.34, s=0.12, at=F(64, 0.6), sound='ding'), M(pose='cheer', expr='wow')], '#e9d8a6', transition=C)
    add(S(65), [dict(type='space', nebula='#3a0ca3', shooting=False), dict(type='globe', x=0.12, y=0.86, s=0.5, spin=0.05),
                dict(type='rocket', x=0.42, y=0.42, s=0.16, angle=60, thrust=0, ys=[(S(65), 0.02), (F(65, 1.0), -0.02)]), DATE('DEC', '16', x=0.14, y=0.24, s=0.09, sound='pop'),
                E('🎵', 0.56, 0.3, 0.05, at=F(65, 0.4), wobble=8, wobble_hz=2, sound='ding'), E('🔔', 0.62, 0.46, 0.05, at=F(65, 0.5), wobble=12, wobble_hz=4),
                HUD('FIRST SONG IN SPACE', y=0.08, at=F(65, 0.75)), M(pose='up', expr='wow')], '#070818', transition=Z)

    # ---- 66-71 the answer, comment question, Merry Christmas
    add(S(66), [ROOM('studio'), M(x=0.5, s=0.24, pose='present', expr='grin'), E('❓', 0.5, 0.18, 0.08, at=F(66, 0.3), wobble=10, wobble_hz=3, sound='boing')], '#3a0ca3', pattern='rays', transition=Z)
    add(S(67), [ROOM('room', wall='#ffe8d6'), TREE(0.42, 0.78, 0.36), *[P(w, x_, s=0.12, pose='cheer', expr='grin', at=F(67, 0.45 + 0.06 * i), **({'sound': 'pop'} if i == 0 else {}))
                                                                       for i, (w, x_) in enumerate([('p1', 0.12), ('nick', 0.24), ('santa', 0.6), ('queen', 0.72)])],
                PU('NOBODY. EVERYBODY.', 0.42, 0.1, 0.05, at=F(67, 0.4)), M(pose='shrug', expr='smug')], '#ffe8d6', transition=X)
    add(S(68), [DSKY(), TEMPLE(0.42, s=0.44), DATE('DEC', '25', x=0.72, y=0.32, s=0.1, sound='pop')], '#f4d58d', transition=C)
    add(F(68, 0.2), [ROOM('room', wall='#2d6a4f'), TREE(0.42, 0.78, 0.38, 'old', sound='pop')], '#2d6a4f', transition=X)
    add(F(68, 0.38), [ROOM('studio'), P('nick', 0.3, s=0.18, pose='present', expr='happy', out=F(68, 0.5)), P('santa', 0.3, s=0.18, pose='cheer', expr='grin', at=F(68, 0.5), sound='boing')], '#3d405b', transition=C)
    add(F(68, 0.6), [NSKY(horizon=0.88), dict(type='sleigh', x=0.42, y=0.38, s=0.56, n=8, xs=[(F(68, 0.6), 0.32), (F(68, 0.8), 0.5)], sound='whoosh')], NIGHT, transition=X, sparkles=True)
    add(F(68, 0.8), [ROOM('room', wall='#2d6a4f'), dict(type='xcard', x=0.42, y=0.42, s=0.3, kf={'open': [(F(68, 0.8), 0), (F(68, 0.95), 1)]}, sound='ding'), M(pose='cheer', expr='grin')], '#2d6a4f', transition=C)
    add(S(69), [DSKY(), TEMPLE(0.1, s=0.24), TREE(0.32, 0.8, 0.26, 'old', at=F(69, 0.2), sound='pop'), P('santa', 0.5, y=0.8, s=0.1, at=F(69, 0.4), sound='pop'),
                TREE(0.68, 0.8, 0.3, at=F(69, 0.6), sound='pop'), dict(type='draw', kind='arrow', pts=[[0.04, 0.9], [0.78, 0.9]], color='#1b1712', at=F(69, 0.1), dur=1.2),
                HUD('1700 YEARS', y=0.08, at=F(69, 0.5), sound='ding')], '#f4d58d', transition=X)
    add(S(70), [ROOM('room', wall='#264653'), TREE(0.2, 0.78, 0.34), M(x=0.62, s=0.24, pose='talk', expr='grin'), E('💬', 0.82, 0.22, 0.08, at=F(70, 0.55), anim='bounce', sound='pop')],
        '#264653', transition=Z, cam={'z': [(S(70), 1.0), (F(70, 1.0), 1.1)]})
    add(S(71), [*VILLAGE(), SNOW(), TREE(0.5, 0.82, 0.4, kf={'lights': [(S(71), 1)], 'star': [(S(71), 0), (F(71, 0.5), 1)]}), PU('MERRY CHRISTMAS!', 0.42, 0.12, 0.06, box=RED, color='#ffffff', sound='choir'),
                P('santa', 0.7, s=0.14, pose='cheer', expr='grin'), M(pose='cheer', expr='grin')], NIGHT, transition=Z, sparkles=True)

    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'},
               'santa': {'shirt': '#d62828', 'beard': '#ffffff', 'hat': 'santa'}, 'nick': {'shirt': '#9d0208', 'beard': '#dee2e6', 'hat': 'mitre'},
               'p1': {'shirt': '#ff006e', 'hair': '#6f4518'}, 'p2': {'shirt': '#2a9d8f', 'hair': '#6f4518', 'beard': '#6f4518'},
               'p3': {'shirt': '#6a4c93', 'hair': '#adb5bd', 'glasses': True},
               'pur': {'shirt': '#212529', 'hair': '#495057', 'hat': 'tophat'}, 'grant': {'shirt': '#14213d', 'hair': '#6f4518', 'beard': '#6f4518', 'tie': '#9d0208'},
               'queen': {'shirt': '#7209b7', 'hair': '#3d2b1f'}, 'albert': {'shirt': '#264653', 'hair': '#3d2b1f', 'beard': '#3d2b1f', 'tie': '#9d0208'},
               'johnson': {'shirt': '#495057', 'hair': '#212529', 'beard': '#212529', 'tie': '#9d0208'}, 'cole': {'shirt': '#606c38', 'hair': '#6f4518', 'tie': '#9d0208'},
               'wichern': {'shirt': '#3d405b', 'hair': '#6f4518', 'beard': '#6f4518'}, 'mom': {'shirt': '#e76f51', 'hair': '#6f4518'},
               'kid': {'shirt': '#4cc9f0', 'hair': '#e9c46a'}, 'kid2': {'shirt': '#f72585', 'hair': '#3d2b1f'},
               'k0': {'shirt': '#4cc9f0', 'hair': '#e9c46a'}, 'k1': {'shirt': '#f72585', 'hair': '#3d2b1f'}, 'k2': {'shirt': '#06d6a0', 'hair': '#6f4518'}}
    return dict(format='long', mascots=mascots, music={'level': 0.09}, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/xmaslong_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
