"""Nori LONG (16:9): 'How do you store electricity inside a mountain?' (EN Get New Infos + SK Naučíme sa). python3 examples/mountainbattery_scenes.py en|sk
Trend: SK Google Trends 2026-12-21 (debate about a planned pumped-storage plant; told neutrally: only 'Slovakia is debating another one').
Sentences 0-83, EN and SK aligned 1:1 (F = fraction of a sentence's spoken span, so one generator fits both voices).
Sources: First Hydro Company (Dinorwig: full power in under 16 s, 16 km of tunnels, 750 m inside Elidir mountain, 5 h generating), Wikipedia /
Dinorwig (9.1 GWh, 1,728 MW, 74-76 % efficiency, 51 m hall, 636 m vs ~100 m lakes, 1984, TV pickup up to 2,800 MW), EIA via Renewable
Energy World 2021 (US pumped storage 79 % round trip), IHA 2026 (201 GW, 11.7 GW in 2025; >90 % of long-duration storage), BNEF/IHA via
oEnergetice 2026 (batteries 257 GW > pumped hydro 202 GW in 2025), SITA / Slovak Spectator (Čierny Váh 735 MW, 1982, 1,160 m vs 733 m),
Energy UK 2026 (typical home 2,500 kWh a year).
New props (props.py): pumpmountain (cutaway water battery), powerline, battgauge, teakettle, windturbine, solarpanel.
Frame 0: the cutaway mountain with water rushing through the turbine + a big battery gauge charging + IT'S A BATTERY! + Nori recoils."""
import json, sys

NIGHT, NAVY = '#0b0d1f', '#14213d'
TR = {"IT'S A BATTERY!": 'JE TO BATÉRIA!', '? HOMES': '? DOMÁCNOSTÍ', '50 Hz': '50 Hz', 'TV PICKUP': 'TV PICKUP',
      '+2 800 MW': '+2 800 MW', 'PUMPED STORAGE': 'PREČERPÁVACIA ELEKTRÁREŇ', 'ELECTRIC MOUNTAIN': 'ELEKTRICKÁ HORA',
      'TUNNELS': 'TUNELY', '16 KM': '16 KM', '51 M': '51 M', '500+ M': '500+ M', 'HEIGHT': 'VÝŠKA', '1984': '1984', '16 S': '16 S',
      '9 GWh': '9 GWh', '5 H': '5 HOD.', '< 7 kWh / DAY': '< 7 kWh / DEŇ', '1 000 000+ HOMES': '1 000 000+ DOMÁCNOSTÍ',
      'SUBSCRIBE': 'ODBERAŤ', 'MYTH OR FACT?': 'MÝTUS ALEBO FAKT?', 'MYTH!': 'MÝTUS!', '79 %': '79 %', 'CHEAP': 'LACNÁ',
      'EXPENSIVE': 'DRAHÁ', 'NIGHT': 'NOC', 'NOON': 'OBED', 'EVENING': 'VEČER', 'WATER': 'VODA', 'BATTERIES': 'BATÉRIE',
      '90 %+': '90 %+', 'ČIERNY VÁH': 'ČIERNY VÁH', '735 MW': '735 MW', '400+ M': '400+ M', 'DINORWIG': 'DINORWIG', 'WALES': 'WALES',
      'IN': 'DNU', 'OUT': 'VON', '3 / 4': '3 / 4'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/mountainbattery_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.88, 'y': 0.98, 's': 0.16, **k})
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.98, 's': 0.14, 'talk': False, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, x=0.5, y=0.16, size=0.06, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    HUD = lambda v, lab='', x=0.5, y=0.1, **k: dict(type='hud', value=tr(v), label=tr(lab), x=min(x, 0.74), y=y, **{'size': 0.04, **k})
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.8, 'sun_x': 0.62, 'sun_y': 0.12, 'sun_r': 0.04, 'ground': '#52b788', **k})
    NSKY = lambda **k: SKY(**{'top': '#03045e', 'mid': '#14213d', 'bottom': '#3a0ca3', 'sun': False, 'stars': True, 'ground': '#1b4332', **k})
    MTN = lambda **k: dict(type='pumpmountain', **{'x': 0.42, 'y': 0.5, 's': 0.66, 'level': 0.8, 'flow': 0.0, **k})
    BAT = lambda **k: dict(type='battgauge', **{'x': 0.5, 'y': 0.4, 's': 0.3, 'charge': 0.8, **k})
    KET = lambda **k: dict(type='teakettle', **{'x': 0.4, 'y': 0.6, 's': 0.24, 'boil': 1, **k})
    TIMER = lambda **k: dict(type='timer', **{'x': 0.2, 'y': 0.35, 's': 0.16, **k})
    WIND = lambda x, **k: dict(type='windturbine', x=x, **{'y': 0.82, 's': 0.42, **k})
    SOLAR = lambda x, **k: dict(type='solarpanel', x=x, **{'y': 0.7, 's': 0.2, **k})
    LINE = lambda **k: dict(type='powerline', **{'x': 0.5, 'y': 0.8, 's': 1.0, 'flow': 1, **k})
    WALES = lambda **k: [SKY(**k), dict(type='hills', y=0.74, color='#74c69d', color2='#40916c')]
    KITCHEN = lambda: [dict(type='room', kind='room', wall='#ffe8d6'), dict(type='desk', x=0.4, y=0.86, s=0.44)]
    LIVING = lambda: [dict(type='room', kind='bedroom', wall='#cdb4db')]
    CONTROL = lambda: [dict(type='room', kind='office', wall='#caf0f8')]
    sc = []
    def add(at, items, bg=NAVY, **k):
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, **k))
    X = 'cut'

    # ---- 0-5 HOOK: the mountain is a battery; open loop (homes)
    add(None, [*WALES(instant=True), MTN(instant=True, level=0.9, flow=1, sound='whoosh'),
               BAT(x=0.8, y=0.3, s=0.2, charge=0.9, charging=1, instant=True),
               PU("IT'S A BATTERY!", 0.42, 0.16, 0.06, instant=True, box='#e63946', color='#ffffff', rot=-4),
               M(pose='up', expr='wow', instant=True, sound='record_scratch', xs=[(None, 0.92), (F(0, 0.4), 0.88)])], bg='#8ecae6', zoom=0.05)
    add(S(1), [NSKY(), dict(type='city', y=0.78, rows=2, color='#3c096c'), LINE(y=0.98, s=1.1, flow=1),
               TIMER(x=0.2, y=0.3, label='16 s', kf={'run': [(S(1), 0), (F(1, 0.9), 1)]}, sound='tick'), M(pose='point', look=-1, expr='grin')],
        bg=NIGHT, transition='whip', cam={'z': [(S(1), 1.0), (F(1, 1.0), 1.12)]})
    add(S(2), [*WALES(), MTN(level=0.9, flow=0.3), E('🔋', 0.78, 0.3, 0.09, at=F(2, 0.1), out=F(2, 0.5)), E('❌', 0.78, 0.3, 0.1, at=F(2, 0.3), out=F(2, 0.5), sound='record_scratch')],
        bg='#8ecae6', transition=X, cam={'z': [(S(2), 1.0), (F(2, 0.5), 1.0), (F(2, 1.0), 1.9)], 'x': [(F(2, 0.5), 0.0), (F(2, 1.0), -0.12)], 'y': [(F(2, 0.5), 0.0), (F(2, 1.0), -0.16)]})
    add(S(3), [*WALES(), MTN(x=0.3, s=0.5, level=0.8, flow=0.5), M(x=0.72, s=0.22, pose=[(S(3), 'wave'), (F(3, 0.3), 'talk')], expr='grin')], bg='#8ecae6', transition='zoom')
    add(S(4), [SKY(horizon=0.82), *[dict(type='building', kind='house', x=0.12 + 0.15 * i, y=0.82, s=0.13, color=c) for i, c in enumerate(['#ffd6a5', '#caffbf', '#a0c4ff', '#ffadad', '#bdb2ff'])],
               PU('? HOMES', 0.42, 0.2, 0.06, at=F(4, 0.3)), M(x=0.88, pose='point', look=-1, expr='smug')], bg='#8ecae6', transition='whip',
        cam={'x': [(S(4), -0.05), (F(4, 0.5), 0.05)]})
    add(F(4, 0.55), [NSKY(), dict(type='city', y=0.8, rows=2, color='#5a189a'), E('🤯', 0.5, 0.3, 0.1, at=F(4, 0.8), anim='bounce', sound='boing'),
                     M(x=0.86, pose='up', expr='wow')], bg=NIGHT, transition='whip', cam={'z': [(F(4, 0.55), 1.0), (F(4, 1.0), 1.15)]})
    add(S(5), [dict(type='room', kind='classroom'), M(x=0.5, s=0.22, pose='think', expr='think'), E('🤫', 0.66, 0.26, 0.07, at=F(5, 0.5), sound='pop')], transition='wipe',
        cam={'z': [(S(5), 1.0), (F(5, 1.0), 1.2)], 'y': [(S(5), 0.0), (F(5, 1.0), 0.06)]})

    # ---- 6-17 why electricity can't wait
    add(S(6), [*KITCHEN(), E('⚡', 0.4, 0.6, 0.1, wobble=8, wobble_hz=3), dict(type='smoke', x=0.4, y=0.52, s=0.1, color='#ffffff', rate=2),
               M(x=0.78, s=0.2, pose='present', look=-1, expr='grin')], transition='whip')
    add(F(6, 0.55), [*KITCHEN(), E('⚡', 0.4, 0.6, 0.1, wobble=8, wobble_hz=3), M(x=0.62, s=0.2, pose='up', expr='wow', sound='boing')], transition=X,
        cam={'z': [(F(6, 0.55), 1.1), (F(6, 1.0), 1.3)]})
    add(S(7), [*KITCHEN(), dict(type='fridge', x=0.3, y=0.55, s=0.5, kf={'open': [(S(7), 0), (F(7, 0.25), 1)]}), M(x=0.7, s=0.2, pose='shrug', expr='sad')],
        transition='wipe')
    add(F(7, 0.45), [dict(type='scale', x=0.42, y=0.5, s=0.5, kf={'tip': [(F(7, 0.45), -0.6), (F(7, 0.7), 0.6), (F(7, 0.9), 0.0)]}),
                     E('🏭', 0.27, 0.3, 0.07), E('🏠', 0.57, 0.3, 0.07), M(pose='point', look=-1, expr='happy')], bg='#2a9d8f', transition=X)
    add(S(8), [*CONTROL(), dict(type='scope', x=0.4, y=0.45, s=0.42, amp=0.7, color='#2dc653'), PU('50 Hz', 0.4, 0.12, 0.06, at=F(8, 0.6), box='#2dc653'),
               M(x=0.82, s=0.18, pose='point', look=-1, expr='happy')], transition='zoom')
    add(S(9), [NSKY(), dict(type='city', y=0.8, rows=2, color='#3c096c'), dict(type='scope', x=0.8, y=0.26, s=0.22, kf={'amp': [(S(9), 0.7), (F(9, 0.5), 1.0)]}, color='#e63946'),
               dict(type='shape', shape='rect', x=0.5, y=0.5, w=1.4, h=1.0, r=0, color='#000000', at=F(9, 0.6), anim='fade', sound='thud')], bg=NIGHT, transition='whip')
    add(S(10), [SKY(), P('p1', 0.18, pose='shrug', expr='think'), P('p2', 0.36, pose='cheer', expr='grin', flip=True), P('p3', 0.54, pose='think', expr='wow'),
                M(x=0.82, s=0.18, pose='shrug', expr='smug')], bg='#8ecae6', transition='wipe', cam={'x': [(S(10), -0.04), (F(10, 1.0), 0.04)]})
    add(S(11), [*LIVING(), P('p1', 0.2, s=0.16, pose='cheer', expr='grin'), P('p2', 0.38, s=0.16, pose='up', expr='wow', flip=True), E('📺', 0.3, 0.3, 0.12, sound='pop'),
                M(x=0.82, s=0.18, pose='talk', expr='grin')], transition='whip')
    add(F(11, 0.5), [*KITCHEN(), KET(x=0.22, y=0.6, s=0.2, kf={'boil': [(F(11, 0.55), 0), (F(11, 0.7), 1)]}), KET(x=0.42, y=0.6, s=0.2, color='#3a86ff', kf={'boil': [(F(11, 0.6), 0), (F(11, 0.75), 1)]}),
                     KET(x=0.62, y=0.6, s=0.2, color='#ffbe0b', kf={'boil': [(F(11, 0.65), 0), (F(11, 0.8), 1)]}, sound='kettle')], transition=X,
        cam={'z': [(F(11, 0.5), 1.0), (F(11, 1.0), 0.85)]})
    add(S(12), [*KITCHEN(), KET(x=0.22, y=0.6, s=0.2), KET(x=0.42, y=0.6, s=0.2, color='#3a86ff'), KET(x=0.62, y=0.6, s=0.2, color='#ffbe0b'),
                PU('TV PICKUP', 0.42, 0.2, 0.065, at=F(12, 0.5 if lang == 'en' else 0.3)), M(x=0.86, s=0.17, pose='hips', expr='smug')], transition=X)
    add(S(13), [NSKY(), dict(type='city', y=0.8, rows=2, color='#3c096c'), LINE(y=0.99, flow=1), dict(type='altimeter', x=0.5, y=0.5, s=0.26, kf={'alt': [(S(13), 0.1), (F(13, 0.8), 0.95)], 'danger': [(F(13, 0.6), 0), (F(13, 0.9), 1)]}),
                PU('+2 800 MW', 0.5, 0.18, 0.055, at=F(13, 0.6), box='#e63946', color='#ffffff'), M(pose='up', expr='wow')], bg=NIGHT, transition='zoom')
    nf = 2 if lang == 'en' else 6
    add(S(14), [SKY(ground='#adb5bd'), *[dict(type='factory', x=(0.22 + i * 0.36) if nf == 2 else (0.08 + i * 0.125), y=0.8, s=0.3 if nf == 2 else 0.17, at=F(14, 0.2 + 0.1 * i), sound='pop') for i in range(nf)],
                M(pose='cheer', expr='wow')], bg='#8ecae6', transition='whip')
    add(S(15), [SKY(ground='#adb5bd', warm=0.3), dict(type='factory', x=0.36, y=0.8, s=0.36), TIMER(x=0.74, y=0.3, s=0.14, turns=0.05, label='?', kf={'run': [(S(15), 0), (F(15, 1.0), 1)]}),
                E('🐢', 0.58, 0.7, 0.08, xs=[(S(15), 0.55), (F(15, 1.0), 0.62)]), M(pose='nono', expr='smug')], bg='#8ecae6', transition=X)
    add(S(16), [BAT(x=0.42, y=0.45, s=0.4, kf={'charge': [(S(16), 0.1), (F(16, 0.45), 1.0), (F(16, 0.55), 1.0), (F(16, 0.8), 0.05)], 'charging': [(S(16), 1), (F(16, 0.5), 0)]}),
                M(pose='point', look=-1, expr='happy')], bg='#3a0ca3', transition='zoom', pattern='rays')
    add(S(17), [BAT(x=0.45, y=0.45, s=0.62, charge=1, charging=1, sound='boing'), M(x=0.9, s=0.12, pose='up', expr='wow')], bg='#2a9d8f', transition='whip', pattern='rays',
        cam={'z': [(S(17), 0.8), (F(17, 1.0), 1.05)]})

    # ---- 18-28 the trick: pump up, let it fall
    add(S(18), [M(x=0.5, s=0.24, pose='cheer', expr='grin'), E('💡', 0.5, 0.18, 0.1, at=F(18, 0.3), sound='ding')], bg='#ff006e', pattern='rays', transition='zoom')
    add(S(19), [*WALES(), MTN(level=0.5), dict(type='draw', kind='circle', pts=[[0.27, 0.36], [0.1, 0.06]], color='#ffbe0b', at=F(19, 0.35), dur=0.5),
                dict(type='draw', kind='circle', pts=[[0.64, 0.6], [0.1, 0.06]], color='#ffbe0b', at=F(19, 0.75), dur=0.5), M(pose='point', look=-1, expr='happy')],
        bg='#8ecae6', transition='whip', cam={'z': [(S(19), 1.15), (F(19, 1.0), 1.0)]})
    add(S(20), [*WALES(), MTN(kf={'level': [(F(20, 0.3), 0.2), (F(20, 1.0), 0.9)], 'flow': [(S(20), 0), (F(20, 0.3), -1)]}),
                M(pose='present', look=-1, expr='grin', x=0.9)], bg='#8ecae6', transition=X,
        cam={'z': [(S(20), 1.0), (F(20, 0.45), 1.0), (F(20, 1.0), 1.35)], 'x': [(F(20, 0.45), 0.0), (F(20, 1.0), -0.06)], 'y': [(F(20, 0.45), 0.0), (F(20, 1.0), 0.02)]})
    add(S(21), [*WALES(), MTN(level=0.92), E('⏳', 0.3, 0.24, 0.06, spin=90)], bg='#8ecae6', transition=X,
        cam={'z': [(S(21), 1.0), (F(21, 1.0), 1.7)], 'x': [(S(21), 0.0), (F(21, 1.0), -0.14)], 'y': [(S(21), 0.0), (F(21, 1.0), -0.12)]})
    add(S(22), [*WALES(), MTN(level=0.92, kf={'flow': [(F(22, 0.5), 0), (F(22, 0.7), 1)]}), M(pose='cheer', expr='grin', sound='whoosh')], bg='#8ecae6', transition='whip')
    add(S(23), [*WALES(), MTN(kf={'level': [(S(23), 0.9), (F(23, 1.0), 0.6)]}, flow=1, sound='slosh')], bg='#8ecae6', transition=X,
        cam={'z': [(S(23), 1.6), (F(23, 1.0), 2.2)], 'x': [(S(23), -0.1), (F(23, 1.0), 0.04)], 'y': [(S(23), -0.08), (F(23, 1.0), 0.12)]})
    add(S(24), [*WALES(), MTN(kf={'flow': [(F(24, 0.3), 1), (F(24, 0.38), -1), (F(24, 0.62), -1), (F(24, 0.7), 1)]})], bg='#8ecae6', transition=X,
        cam={'z': [(S(24), 2.6)], 'x': [(S(24), 0.03)], 'y': [(S(24), 0.14)]})
    add(S(25), [*WALES(), MTN(flow=1), PU('PUMPED STORAGE', 0.42, 0.18, 0.05 if lang == 'en' else 0.04, at=F(25, 0.2))], bg='#8ecae6', transition='zoom')
    add(F(25, 0.55), [BAT(x=0.4, y=0.42, s=0.4, charge=0.85, charging=1), E('💧', 0.4, 0.15, 0.08, wobble=10, wobble_hz=3), M(pose='hips', expr='smug')], bg='#0077b6', transition='whip', pattern='rays')
    add(S(26), [SKY(sun=False), MTN(x=0.26, y=0.52, s=0.44, kf={'level': [(S(26), 0.2), (F(26, 0.5), 0.9)]}, flow=-1), BAT(x=0.26, y=0.12, s=0.14, kf={'charge': [(S(26), 0.2), (F(26, 0.5), 0.9)]}, charging=1),
                MTN(x=0.7, y=0.52, s=0.44, kf={'level': [(F(26, 0.5), 0.9), (F(26, 1.0), 0.2)]}, flow=1, at=F(26, 0.5)),
                BAT(x=0.7, y=0.12, s=0.14, kf={'charge': [(F(26, 0.5), 0.9), (F(26, 1.0), 0.2)]}, at=F(26, 0.5))], bg='#8ecae6', transition=X)
    add(S(27), [*WALES(), MTN(level=0.9, flow=1), dict(type='draw', kind='arrow', pts=[[0.2, 0.32], [0.2, 0.75]], color='#e63946', at=F(27, 0.2), dur=0.7),
                E('💧', 0.27, 0.3, 0.06, ys=[(F(27, 0.3), 0.0), (F(27, 0.9), 0.32)], sound='whoosh'), M(pose='point', look=-1, expr='happy')], bg='#8ecae6', transition='whip')
    add(S(28), [SKY(horizon=0.85), dict(type='hills', y=0.82, color='#95d5b2', color2='#74c69d'), M(x=0.5, s=0.2, pose='nono', expr='smug'),
                E('⛰️', 0.78, 0.3, 0.14, at=F(28, 0.6), sound='boing')], bg='#8ecae6', transition=X, cam={'z': [(S(28), 1.0), (F(28, 1.0), 1.1)]})

    # ---- 29-46 Dinorwig, Electric Mountain
    add(S(29), [*WALES(), dict(type='signpost', x=0.24, y=0.8, s=0.16, text=tr('DINORWIG'), color='#e63946', text_color='#ffffff'),
                dict(type='tree', x=0.62, y=0.8, s=0.12, kind='pine'), M(x=0.8, s=0.2, pose='point', look=-1, expr='grin', xs=[(S(29), 1.1), (F(29, 0.4), 0.8)], sound='whoosh_soft')],
        bg='#8ecae6', transition='wipe')
    add(S(30), [NSKY(), MTN(level=0.85, flow=1), LINE(x=0.89, y=0.82, s=0.22, flow=1), PU('ELECTRIC MOUNTAIN', 0.42, 0.14, 0.05, at=F(30, 0.3), box='#ffd60a')],
        bg=NIGHT, transition='zoom', sparkles=True)
    add(S(31), [*WALES(), dict(type='tree', x=0.12, y=0.78, s=0.12, kind='pine'), dict(type='crate', x=0.36, y=0.74, s=0.12, label=''),
                E('🐑', 0.55, 0.76, 0.07, at=F(31, 0.6), anim='bounce', sound='boing'), E('🐑', 0.66, 0.78, 0.06, at=F(31, 0.75), anim='bounce'),
                M(pose='shrug', expr='happy')], bg='#8ecae6', transition='whip', cam={'x': [(S(31), -0.05), (F(31, 1.0), 0.05)]})
    add(S(32), [*WALES(), MTN(level=0.85, flow=1)], bg='#8ecae6', transition=X,
        cam={'z': [(S(32), 1.0), (F(32, 1.0), 2.4)], 'x': [(S(32), 0.0), (F(32, 1.0), 0.03)], 'y': [(S(32), 0.0), (F(32, 1.0), 0.14)]})
    add(S(33), [*WALES(), MTN(level=0.85, flow=1), dict(type='draw', kind='path', pts=[[0.26, 0.42], [0.35, 0.52], [0.46, 0.6], [0.55, 0.62], [0.62, 0.63]], color='#ffbe0b', at=F(33, 0.1), dur=1.2),
                HUD('16 KM', 'TUNNELS', 0.8, 0.2, at=F(33, 0.4)), M(pose='point', look=-1, expr='wow')], bg='#8ecae6', transition='whip')
    add(S(34), [dict(type='block', x=0.4, y=0.92, w=0.16, h=0.7, cols=4, rows=15, at=F(34, 0.45), anim='slide', from_='left', sound='thud'), PU('51 M', 0.68, 0.2, 0.07, at=F(34, 0.15)),
                M(x=0.84, s=0.12, pose='up', expr='wow')], bg='#3d2b1f', transition='zoom', cam={'z': [(S(34), 1.0), (F(34, 1.0), 0.9)]})
    add(S(35), [*WALES(), MTN(level=0.85), dict(type='draw', kind='arrow', pts=[[0.13, 0.62], [0.13, 0.33]], color='#ffbe0b', at=F(35, 0.2), dur=0.6),
                HUD('500+ M', 'HEIGHT', 0.8, 0.2, at=F(35, 0.4))], bg='#8ecae6', transition=X)
    add(S(36), [SKY(ground='#adb5bd'), dict(type='hills', y=0.78, color='#adb5bd', color2='#6c757d'), P('w1', 0.2, s=0.16, pose='scoop', expr='grin'), P('w2', 0.4, s=0.16, pose='dig', expr='happy', flip=True),
                PU('1984', 0.5, 0.12, 0.07, at=F(36, 0.7)), M(x=0.84, s=0.17, pose='talk', expr='grin')], bg='#8ecae6', transition='wipe')
    add(S(37), [M(x=0.5, s=0.24, pose='cheer', expr='grin'), dict(type='halo', x=0.5, y=0.2, s=0.12, at=F(37, 0.4), sound='choir')], bg='#7209b7', sparkles=True, transition='zoom', pattern='rays')
    add(S(38), [SKY(ground='#adb5bd', warm=0.3), dict(type='factory', x=0.3, y=0.8, s=0.34), TIMER(x=0.7, y=0.3, s=0.14, label='?', kf={'run': [(S(38), 0), (F(38, 0.45), 0.08)]}),
                E('😴', 0.3, 0.3, 0.06), M(pose='nono', expr='smug')], bg='#8ecae6', transition='whip')
    add(F(38, 0.5), [*WALES(), MTN(level=0.9, kf={'flow': [(F(38, 0.5), 0), (F(38, 0.7), 1)]}), TIMER(x=0.84, y=0.3, s=0.14, label='16 s', kf={'run': [(F(38, 0.5), 0), (F(38, 0.95), 1)]}, sound='tick'),
                     PU('16 S', 0.42, 0.17, 0.07, at=F(38, 0.8), box='#e63946', color='#ffffff')], bg='#8ecae6', transition=X)
    add(S(39), [*LIVING(), E('📺', 0.24, 0.42, 0.13), TIMER(x=0.5, y=0.3, s=0.12, label='16 s', kf={'run': [(S(39), 0), (F(39, 0.9), 1)]}),
                M(x=0.78, s=0.2, pose=[(S(39), 'think'), (F(39, 0.6), 'shrug')], expr=[(S(39), 'think'), (F(39, 0.6), 'sad')])], transition='whip')
    add(S(40), [*KITCHEN(), KET(x=0.2, y=0.62, s=0.18), KET(x=0.38, y=0.62, s=0.18, color='#3a86ff'), MTN(x=0.76, y=0.48, s=0.4, level=0.9, flow=1, at=F(40, 0.5), sound='whoosh')],
        transition='wipe')
    add(S(41), [M(x=0.5, s=0.24, pose='present', expr='grin'), E('🥁', 0.72, 0.5, 0.1, at=F(41, 0.4), wobble=10, wobble_hz=12, sound='tap')], bg='#ff006e', pattern='rays', transition='zoom')
    add(S(42), [*WALES(), MTN(level=1.0), BAT(x=0.82, y=0.3, s=0.22, charge=1, charging=1), PU('9 GWh', 0.42, 0.17, 0.07, at=F(42, 0.6), box='#2dc653')], bg='#8ecae6', transition='whip')
    add(S(43), [*WALES(), MTN(kf={'level': [(S(43), 1.0), (F(43, 1.0), 0.15)]}, flow=1), TIMER(x=0.84, y=0.3, s=0.14, label='5 h', kf={'run': [(S(43), 0), (F(43, 1.0), 1)]})],
        bg='#8ecae6', transition=X, cam={'z': [(S(43), 1.0), (F(43, 1.0), 1.1)]})
    add(S(44), [SKY(horizon=0.82), dict(type='building', kind='house', x=0.36, y=0.82, s=0.3, color='#ffd6a5'), PU('< 7 kWh / DAY', 0.5, 0.17, 0.055, at=F(44, 0.65)),
                M(pose='point', look=-1, expr='happy')], bg='#8ecae6', transition='wipe', cam={'z': [(S(44), 1.1), (F(44, 1.0), 1.0)]})
    add(F(44, 0.45), [*KITCHEN(), KET(x=0.3, y=0.6, s=0.22), BAT(x=0.64, y=0.48, s=0.2, kf={'charge': [(F(44, 0.5), 1.0), (F(44, 1.0), 0.1)]}),
                      PU('< 7 kWh / DAY', 0.5, 0.17, 0.055, at=F(44, 0.65)), M(x=0.88, s=0.15, pose='point', look=-1, expr='happy')], transition='whip')
    add(S(45), [NSKY(), dict(type='city', y=0.8, rows=2, color='#5a189a'), LINE(y=0.99, flow=1), PU('1 000 000+ HOMES', 0.5, 0.17, 0.055, at=F(45, 0.7), box='#ffd60a'),
                dict(type='confetti', at=F(45, 0.75))], bg=NIGHT, transition='zoom', cam={'z': [(S(45), 1.3), (F(45, 1.0), 1.0)]})
    add(S(46), [*WALES(), MTN(level=1.0, flow=0.4), M(pose='cheer', expr='grin', sound='choir')], bg='#8ecae6', sparkles=True, transition='whip', cam={'z': [(S(46), 1.2), (F(46, 1.0), 0.95)]})

    # ---- 47-48 subscribe ask (~52 % in)
    add(S(47), [dict(type='subbutton', x=0.42, y=0.42, s=0.42, text=tr('SUBSCRIBE'), kf={'press': [(F(47, 0.8), 0), (F(47, 0.9), 1)], 'bell': [(F(47, 0.9), 0), (F(47, 1.0), 1)]}),
                M(x=0.84, s=0.2, pose='point', look=-1, expr='grin')], bg='#e63946', pattern='rays', transition='whip')
    add(S(48), [dict(type='subbutton', x=0.42, y=0.42, s=0.42, text=tr('SUBSCRIBE'), press=1, bell=1), E('🏔️', 0.2, 0.22, 0.08, at=F(48, 0.4), anim='bounce', sound='pop'),
                M(x=0.84, s=0.2, pose='hips', expr='happy')], bg='#e63946', transition=X)

    # ---- 49-61 Myth or Fact: more energy back? Myth, ~3/4; why it still pays
    add(S(49), [PU('MYTH OR FACT?', 0.42, 0.3, 0.07 if lang == 'en' else 0.055, rot=-4), M(x=0.84, s=0.18, pose='cheer', expr='grin')], bg='#ff006e', pattern='rays', transition='zoom')
    add(S(50), [BAT(x=0.26, y=0.4, s=0.26, charge=0.6), BAT(x=0.62, y=0.4, s=0.34, charge=1, charging=1, at=F(50, 0.6), sound='boing'),
                dict(type='draw', kind='arrow', pts=[[0.4, 0.4], [0.46, 0.4]], color='#ffffff', at=F(50, 0.5), dur=0.3), M(pose='think', expr='think')], bg='#8338ec', transition=X)
    add(S(51), [BAT(x=0.26, y=0.4, s=0.26, charge=0.6), BAT(x=0.62, y=0.4, s=0.34, charge=1), M(pose='think', expr='smug'),
                *[E(e, 0.44, 0.72, 0.12, at=F(51, 1.0, 0.25 + 1.1 * i), out=F(51, 1.0, 1.25 + 1.1 * i), anim='bounce', sound='tap') for i, e in enumerate(['3️⃣', '2️⃣', '1️⃣'])]],
        bg='#8338ec', transition=X)
    add(S(52), [PU('MYTH!', 0.42, 0.32, 0.1, box='#e63946', color='#ffffff', rot=-4), M(x=0.84, s=0.2, pose='nono', expr='grin')], bg='#ffbe0b', pattern='rays', transition='zoom')
    add(S(53), [*WALES(), MTN(level=0.6, flow=1), *[dict(type='steamburst', x=x_, y=y_, s=0.08, at=F(53, f_), sound='steam') for x_, y_, f_ in ((0.62, 0.62, 0.2), (0.38, 0.48, 0.5), (0.4, 0.6, 0.8))]],
        bg='#8ecae6', transition='whip', cam={'z': [(S(53), 1.3), (F(53, 1.0), 1.5)], 'y': [(S(53), 0.06), (F(53, 1.0), 0.08)]})
    add(S(54), [BAT(x=0.42, y=0.45, s=0.42, kf={'charge': [(F(54, 0.1), 1.0), (F(54, 0.45), 0.75)]}), PU('3 / 4', 0.42, 0.17, 0.07, at=F(54, 0.4)), M(pose='present', look=-1, expr='happy')],
        bg='#264653', transition=X)
    add(F(54, 0.55), [SKY(ground='#e9c46a'), dict(type='hills', y=0.78, color='#e9c46a', color2='#f4a261'), PU('79 %', 0.42, 0.3, 0.09, box='#2dc653'),
                      E('🇺🇸', 0.7, 0.5, 0.08), M(pose='point', look=-1, expr='grin')], bg='#8ecae6', transition='wipe')
    add(S(55), [MTN(x=0.3, y=0.5, s=0.5, level=0.7, flow=1), BAT(x=0.74, y=0.42, s=0.3, kf={'charge': [(F(55, 0.2), 1.0), (F(55, 0.7), 0.75)]}), M(pose='hips', expr='smug', x=0.9, s=0.14)],
        bg='#2a9d8f', transition='whip')
    add(S(56), [dict(type='room', kind='lab'), M(x=0.5, s=0.22, pose='shrug', expr='think'), E('❓', 0.5, 0.2, 0.09, at=F(56, 0.5), wobble=10, wobble_hz=3, sound='boing')], transition='zoom')
    add(S(57), [dict(type='bars', x=0.42, y=0.62, w=0.5, h=0.38, values=[2, 6, 3, 9], labels=[tr('NIGHT'), tr('NOON'), '', tr('EVENING')], fmt=' ', colors=['#4361ee', '#2dc653', '#ffbe0b', '#e63946']),
                M(pose='point', look=-1, expr='happy')], bg='#3a0ca3', transition='whip')
    add(S(58), [NSKY(), WIND(0.24, kf={'spin': [(S(58), 1)]}), WIND(0.46, phase=1.0), E('🌙', 0.8, 0.2, 0.08),
                PU('CHEAP', 0.7, 0.4, 0.065, at=F(58, 0.8), box='#2dc653', sound='coins')], bg=NIGHT, transition=X)
    add(F(58, 0.45), [SKY(sun_x=0.5, sun_y=0.14), WIND(0.18), WIND(0.36, phase=1.0), SOLAR(0.62), SOLAR(0.82), PU('CHEAP', 0.5, 0.4, 0.065, at=F(58, 0.8), box='#2dc653', sound='coins')],
        bg='#8ecae6', transition='wipe')
    add(S(59), [*LIVING(), E('📺', 0.24, 0.42, 0.12), KET(x=0.46, y=0.62, s=0.18), PU('EXPENSIVE', 0.5, 0.2, 0.065, at=F(59, 0.7), box='#e63946', color='#ffffff', sound='cash_register'),
                M(x=0.82, s=0.18, pose='up', expr='wow')], transition='whip')
    add(S(60), [*WALES(warm=0.0), MTN(level=0.5, kf={'flow': [(S(60), -1), (F(60, 0.35), -1), (F(60, 0.42), 1)], 'level': [(S(60), 0.3), (F(60, 0.38), 0.9), (F(60, 1.0), 0.4)]}),
                E('💰', 0.84, 0.3, 0.1, at=F(60, 0.45), anim='bounce', sound='cash_register'), M(pose='hips', expr='smug', x=0.9, s=0.14)], bg='#8ecae6', transition=X,
        cam={'z': [(S(60), 1.0), (F(60, 0.6), 1.15)]})
    add(F(60, 0.62), [BAT(x=0.36, y=0.42, s=0.36, kf={'charge': [(F(60, 0.65), 1.0), (F(60, 0.85), 0.75)]}), E('👍', 0.7, 0.4, 0.1, at=F(60, 0.85), anim='bounce', sound='ding'),
                      M(pose='hips', expr='grin')], bg='#2a9d8f', transition='whip', pattern='rays')
    add(S(61), [*KITCHEN(), E('🍓', 0.3, 0.62, 0.08, wobble=10, wobble_hz=2), E('🫙', 0.5, 0.6, 0.1, at=F(61, 0.6), sound='pop'), M(x=0.8, s=0.2, pose='present', look=-1, expr='grin')],
        transition='wipe')

    # ---- 62-73 sun, wind and batteries
    add(S(62), [*WALES(), MTN(level=0.8, flow=1), M(pose='present', look=-1, expr='happy')], bg='#8ecae6', transition='zoom', cam={'z': [(S(62), 0.9), (F(62, 1.0), 1.05)]})
    add(S(63), [SKY(sun_x=0.2, sun_y=0.2, sun_r=0.09), WIND(0.5), WIND(0.68, phase=1.5), WIND(0.86, phase=0.7), M(x=0.2, s=0.15, pose='cheer', expr='grin', y=0.98)], bg='#8ecae6', transition='whip')
    add(S(64), [SKY(sun_x=0.5, sun_y=0.12), SOLAR(0.3), SOLAR(0.5), SOLAR(0.7), M(pose='point', look=-1, expr='happy')], bg='#8ecae6', transition=X)
    add(F(64, 0.5), [SKY(warm=1, sun_x=0.85, sun_y=0.72), dict(type='city', y=0.8, rows=2, color='#5a189a'), SOLAR(0.2, shine=0), M(pose='shrug', expr='sad')], bg='#f72585', transition='wipe')
    add(S(65), [SKY(sun=False, ground='#74c69d'), WIND(0.28, kf={'spin': [(S(65), 1.0), (F(65, 0.4), 0.0), (F(65, 0.7), 1.0)]}), E('🍳', 0.62, 0.5, 0.08), M(pose='rant', expr='angry')],
        bg='#adb5bd', transition='whip')
    add(S(66), [SKY(sun_x=0.15, sun_y=0.16), WIND(0.3), SOLAR(0.12, y=0.74), LINE(x=0.7, y=0.82, s=0.42, flow=1), E('⚠️', 0.7, 0.2, 0.08, at=F(66, 0.6), wobble=10, wobble_hz=6, sound='ding')],
        bg='#8ecae6', transition=X)
    add(S(67), [SKY(sun=False), WIND(0.24, kf={'spin': [(S(67), 1.0), (F(67, 0.5), 1.0), (F(67, 0.85), 0.0)]}), WIND(0.46, phase=1.2, kf={'spin': [(S(67), 1.0), (F(67, 0.55), 1.0), (F(67, 0.9), 0.0)]}),
                WIND(0.68, phase=0.4, kf={'spin': [(S(67), 1.0), (F(67, 0.6), 1.0), (F(67, 0.95), 0.0)]}), M(pose='shrug', expr='sad', sound='record_scratch')], bg='#adb5bd', transition='wipe')
    add(S(68), [SKY(sun_x=0.6, sun_y=0.14), MTN(kf={'level': [(S(68), 0.3), (F(68, 0.5), 0.9)]}, flow=-1), SOLAR(0.86, y=0.74, s=0.16)], bg='#8ecae6', transition='whip')
    add(F(68, 0.55), [NSKY(), MTN(kf={'level': [(F(68, 0.55), 0.9), (F(68, 1.0), 0.6)]}, flow=1), E('🌙', 0.84, 0.2, 0.08), M(pose='cheer', expr='grin', x=0.9, s=0.13)], bg=NIGHT, transition='wipe')
    add(S(69), [CONTROL()[0], BAT(x=0.2, y=0.4, s=0.18, charge=0.9), BAT(x=0.42, y=0.4, s=0.18, charge=0.9), BAT(x=0.64, y=0.4, s=0.18, charge=0.9),
                M(pose='think', expr='think')], transition='zoom')
    add(S(70), [dict(type='bars', x=0.42, y=0.6, w=0.4, h=0.36, values=[202, 257], labels=[tr('WATER'), tr('BATTERIES')], fmt='{} GW', colors=['#3a86ff', '#2dc653']),
                M(pose='point', look=-1, expr='wow')], bg='#264653', transition='whip', cam={'z': [(S(70), 1.0), (F(70, 1.0), 1.12)]})
    add(S(71), [BAT(x=0.42, y=0.42, s=0.42, kf={'charge': [(S(71), 1.0), (F(71, 0.9), 0.05)]}), TIMER(x=0.82, y=0.3, s=0.13, label='4 h', kf={'run': [(S(71), 0), (F(71, 0.9), 1)]})],
        bg='#9d0208', transition=X)
    add(S(72), [*WALES(), MTN(level=0.85, flow=1), BAT(x=0.82, y=0.3, s=0.2, charge=1, charging=1), M(pose='hips', expr='happy', x=0.9, s=0.13)], bg='#8ecae6', transition='whip')
    add(S(73), [*WALES(), MTN(level=0.85, flow=0.6), PU('90 %+', 0.42, 0.17, 0.08, at=F(73, 0.6), box='#2dc653'), M(pose='cheer', expr='grin')], bg='#8ecae6', transition=X, sparkles=True)

    # ---- 74-77 Slovakia: Čierny Váh
    add(S(74), [SKY(warm=0.5, ground='#2d6a4f'), dict(type='hills', y=0.74, color='#40916c', color2='#2d6a4f'), dict(type='tree', x=0.6, y=0.76, s=0.12, kind='pine'),
                dict(type='signpost', x=0.3, y=0.78, s=0.17, text=tr('ČIERNY VÁH'), color='#3a86ff', text_color='#ffffff', at=F(74, 0.55), sound='pop'),
                M(x=0.82, s=0.2, pose='wave', expr='grin')], bg='#8ecae6', transition='wipe')
    add(S(75), [SKY(warm=0.5, ground='#2d6a4f'), MTN(level=0.75, flow=1), PU('735 MW', 0.42, 0.17, 0.07, at=F(75, 0.65)), M(pose='point', look=-1, expr='happy')], bg='#8ecae6', transition='zoom')
    add(S(76), [SKY(warm=0.5, ground='#2d6a4f'), MTN(level=0.75), dict(type='draw', kind='arrow', pts=[[0.13, 0.62], [0.13, 0.33]], color='#ffbe0b', at=F(76, 0.3), dur=0.6),
                HUD('400+ M', 'HEIGHT', 0.8, 0.2, at=F(76, 0.5))], bg='#8ecae6', transition=X, cam={'z': [(S(76), 1.0), (F(76, 1.0), 1.1)]})
    add(S(77), [SKY(warm=0.5, ground='#2d6a4f'), dict(type='hills', y=0.74, color='#40916c', color2='#2d6a4f'), dict(type='scroll', x=0.4, y=0.45, s=0.24, kf={'open': [(S(77), 0), (F(77, 0.5), 1)]}),
                M(pose='think', expr='think'), E('❓', 0.88, 0.32, 0.06, at=F(77, 0.6), wobble=10, wobble_hz=3)], bg='#8ecae6', transition='whip')

    # ---- 78-83 the answer, the kettle callback, comment question
    add(S(78), [M(x=0.5, s=0.22, pose='present', expr='grin'), E('❓', 0.5, 0.18, 0.1, at=F(78, 0.4), wobble=10, wobble_hz=3, sound='boing')], bg='#3a0ca3', pattern='rays', transition='zoom')
    add(S(79), [*WALES(), MTN(level=1.0)], bg='#8ecae6', transition='whip',
        cam={'z': [(S(79), 1.0), (F(79, 1.0), 1.8)], 'x': [(S(79), 0.0), (F(79, 1.0), -0.14)], 'y': [(S(79), 0.0), (F(79, 1.0), -0.12)]})
    add(S(80), [*WALES(), MTN(kf={'flow': [(S(80), -1), (F(80, 0.4), -1), (F(80, 0.48), 1)], 'level': [(S(80), 0.3), (F(80, 0.42), 0.9), (F(80, 1.0), 0.5)]}),
                BAT(x=0.84, y=0.28, s=0.18, kf={'charge': [(S(80), 0.3), (F(80, 0.42), 0.9), (F(80, 1.0), 0.5)]})], bg='#8ecae6', transition=X,
        cam={'z': [(S(80), 1.0), (F(80, 0.45), 1.0), (F(80, 0.7), 1.6), (F(80, 1.0), 1.6)], 'x': [(F(80, 0.45), 0.0), (F(80, 0.7), 0.04)], 'y': [(F(80, 0.45), 0.0), (F(80, 0.7), 0.1)]})
    add(S(81), [BAT(x=0.36, y=0.42, s=0.38, charge=0.75, charging=1), TIMER(x=0.76, y=0.4, s=0.16, label='16 s', kf={'run': [(S(81), 0), (F(81, 0.7), 1)]})], bg='#2a9d8f', transition='zoom', pattern='rays')
    add(S(82), [*KITCHEN(), KET(x=0.36, y=0.6, s=0.24, kf={'boil': [(F(82, 0.25), 0), (F(82, 0.4), 1)]}, sound='kettle'), M(x=0.74, s=0.2, pose='talk', expr='grin')], transition='whip')
    add(F(82, 0.62), [NSKY(), MTN(level=0.85, flow=1), E('☕', 0.84, 0.22, 0.08, at=F(82, 0.8), anim='bounce', sound='pop'), M(pose='cheer', expr='grin', x=0.9, s=0.13)], bg=NIGHT, transition='wipe')
    add(S(83), [*WALES(), MTN(x=0.3, s=0.46, level=0.8, flow=0.6), M(x=0.7, s=0.22, pose='talk', expr='grin'), E('💬', 0.86, 0.22, 0.08, at=F(83, 0.6), anim='bounce', sound='pop')],
        bg='#8ecae6', transition='zoom', cam={'z': [(S(83), 1.0), (F(83, 1.0), 1.12)], 'x': [(S(83), 0.0), (F(83, 1.0), 0.04)]})

    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'},
               'p1': {'shirt': '#ff006e', 'hair': '#6f4518'}, 'p2': {'shirt': '#06d6a0', 'hair': '#1b1712', 'hat': 'cap', 'cap': '#3a86ff'},
               'p3': {'shirt': '#ffbe0b', 'hair': '#adb5bd', 'glasses': True},
               'w1': {'shirt': '#fb8500', 'hat': 'hardhat', 'vest': '#ffd60a'}, 'w2': {'shirt': '#fb8500', 'hat': 'hardhat', 'vest': '#ffd60a', 'stubble': '#3d2b1f'}}
    for s_ in sc:
        for it in s_['items']:
            if 'from_' in it: it['from'] = it.pop('from_')
    return dict(format='long', mascots=mascots, music={'level': 0.09}, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/mountainbattery_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
