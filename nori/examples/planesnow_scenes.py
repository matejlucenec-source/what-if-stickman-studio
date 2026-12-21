"""Nori LONG (16:9): 'How do planes take off in a snowstorm?' (EN Get New Infos + SK Naučíme sa). python3 examples/planesnow_scenes.py en|sk
Writes videos/planesnow_<lang>/scenes.json. Anchors are sentence numbers 0-81 (EN and SK scripts are aligned 1:1) plus a fraction of the
sentence's spoken span (F), so the same generator fits both voices.
Trend: Christmas-week US winter storm (Google Trends US 'snow storm weather forecast', 2026-12-21).
Sources: FAA AC 20-117 + NASA 'A Pilot's Guide to Ground Icing' (frost like medium/coarse sandpaper: up to 30 % less lift, 40 % more drag;
clean aircraft concept), FAA HOT General Information 2026-27 (Type I orange, heated; holdover clock), American Airlines / Delta (orange
de-icing, green anti-icing, 160-180 F, 5-10 + 5-10 min, up to 4 trucks), NTSB (Air Florida 90, 1982, 78 deaths), Denver airport + CBS +
Travel Weekly (hundreds of machines, up to 25 per runway, >2 miles in ~15 min), SKYbrary + FAA TALPA (runway codes 6-0 per third, nil).
New props (props2.py): blizzard, snowrunway, sprayrig, snowbroom, airfoil, depboard.
Frame 0: a jet on a snowy de-icing pad, the truck's boom blasting hot orange fluid on the wing, blizzard, big text, Nori recoils.
Chapters: hook -> why frost matters (airfoil) -> Air Florida 90 (brief, calm) -> orange de-icing -> green anti-icing + holdover clock ->
Myth or Fact (goo on takeoff: FACT) -> subscribe -> runway snow fleet + runway codes -> why delays (line, clock, wrong city) -> what you
can do -> answer -> comment question.
"""
import json, sys

NIGHT, NAVY = '#0b0d1f', '#14213d'
ORANGE, GREEN = '#ff8c1a', '#38b000'
TR = {'THIS DECIDES YOUR TAKEOFF': 'OD TOHTO ZÁVISÍ TVOJ LET', 'ON PURPOSE!': 'NASCHVÁL!', 'WHY FROST?': 'PREČO NÁMRAZA?',
      '-30 % LIFT': '-30 % VZTLAKU', '+40 % DRAG': '+40 % ODPORU', 'CLEAN WING ONLY': 'LEN ČISTÉ KRÍDLO', '160–180 °F': '70–80 °C',
      'ROUND 2': '2. KOLO', 'HOLDOVER TIME': 'ČAS OCHRANY', 'MYTH OR FACT?': 'MÝTUS ALEBO FAKT?', 'FACT!': 'FAKT!',
      'SUBSCRIBE': 'ODBERAŤ', 'HUNDREDS': 'STOVKY', 'UP TO 25': 'AŽ 25', '~15 MIN': '~15 MIN.', '10–20 MIN': '10–20 MIN.',
      'CLOSED': 'ZATVORENÉ', 'REFUND': 'PEŇAZE SPÄŤ', 'DEPARTURES': 'ODLETY', 'ON TIME': 'VČAS', 'DELAYED': 'MEŠKÁ',
      'CANCELLED': 'ZRUŠENÝ', 'DE-ICING': 'ODMRAZOVANIE', 'ANTI-ICING': 'OCHRANA', '2 H+': '2 HOD.+', '5 MIN': '5 MIN.',
      'NEW YORK': 'NEW YORK', 'CHICAGO': 'CHICAGO', 'DENVER': 'DENVER', 'BOSTON': 'BOSTON'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    words = json.load(open(f'videos/planesnow_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in words: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.87, 'y': 0.98, 's': 0.17, **k})
    VEST = {'vest': '#ffd60a', 'hat': 'hardhat'}
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.98, 's': 0.15, 'talk': False, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, x=0.5, y=0.1, size=0.055, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    APRON = lambda **k: dict(type='snowrunway', kind='apron', **{'snow': 0.7, **k})
    RWY = lambda **k: dict(type='snowrunway', kind='runway', **{'snow': 0.5, **k})
    SNOW = lambda **k: dict(type='blizzard', **{'density': 0.6, **k})
    PLANE = lambda x=0.36, y=0.56, s=0.62, **k: dict(type='airliner', x=x, y=y, s=s, **{'tilt': 0, 'livery': '#3a86ff', **k})
    RIG = lambda x=0.78, y=0.93, s=0.4, **k: dict(type='sprayrig', x=x, y=y, s=s, **k)
    WING = lambda **k: dict(type='airfoil', **{'x': 0.4, 'y': 0.5, 's': 0.56, **k})
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.8, 'sun': False, 'top': '#6c7a91', 'mid': '#a9b4c2',
                                                                              'bottom': '#dde3ea', 'ground': '#f1f3f5', **k})
    CLASS = lambda: dict(type='room', kind='classroom')
    BOARD = lambda flip=0.0, **k: dict(type='depboard', **{'x': 0.42, 'y': 0.42, 's': 0.56, 'title': tr('DEPARTURES'),
                                                          'rows': [[tr('CHICAGO'), '09:40', tr('ON TIME'), tr('DELAYED')], [tr('DENVER'), '10:15', tr('ON TIME'), tr('CANCELLED')],
                                                                   [tr('NEW YORK'), '11:05', tr('ON TIME'), tr('CANCELLED')], [tr('BOSTON'), '11:50', tr('ON TIME'), tr('DELAYED')]],
                                                          **({'flip': flip} if not isinstance(flip, list) else {'kf': {'flip': flip}}), **k})
    TIMER = lambda x=0.4, y=0.45, s=0.3, **k: dict(type='timer', x=x, y=y, s=s, **k)
    BROOM = lambda x, y=0.95, s=0.3, **k: dict(type='snowbroom', x=x, y=y, s=s, **k)
    sc = []
    def add(at, items, bg=NAVY, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.06)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    X = 'cut'

    # ---------------- 0-5 HOOK (frame 0 = the orange shower in the blizzard) + promises
    add(None, [APRON(instant=True), PLANE(instant=True), RIG(spray=1, to=[0.33, 0.62], instant=True, sound='whoosh'), SNOW(instant=True, density=0.8),
               PU('THIS DECIDES YOUR TAKEOFF', y=0.13, size=0.05, instant=True, box='#ff8c1a', color='#ffffff'),
               M(x=0.08, s=0.15, pose='up', expr='wow', instant=True, sound='record_scratch')], zoom=0.04,
        cam={'z': [(None, 1.0), (F(0, 1.0), 1.1)], 'x': [(None, 0.0), (F(0, 1.0), 0.03)]})
    add(S(1), [dict(type='cabin'), M(x=0.5, s=0.2, pose='think', expr='wow', look=1), E('❄️', 0.78, 0.3, 0.06, wobble=8, wobble_hz=2)], transition='whip')
    add(S(2), [APRON(snow=1), PLANE(), SNOW(kf={'storm': [(S(2), 0.3), (F(2, 0.4), 1)]}), M(x=0.88, pose='nono', expr='smug')], transition=X,
        cam={'z': [(S(2), 1.0), (F(2, 0.45), 1.15)]})
    add(F(2, 0.5), [WING(kf={'frost': [(F(2, 0.55), 0), (F(2, 0.9), 1)]}, sound='crinkle'), M(pose='up', expr='wow', look=-1)], bg='#1d3557', transition='zoom')
    add(S(3), [RWY(), SNOW(density=0.4), M(x=0.5, s=0.22, pose=[(S(3), 'wave'), (F(3, 0.35), 'talk')], expr='grin', spec=VEST)], transition='whip')
    add(S(4), [WING(goo=1), M(pose=[(S(4), 'point'), (F(4, 0.8), 'hips')], expr='smug', look=-1), PU('ON PURPOSE!', 0.44, 0.12, at=F(4, 0.82), box='#38b000', color='#ffffff')],
        bg='#1b4332', transition='zoom')
    add(S(5), [BOARD(flip=[(F(5, 0.4), 0), (F(5, 1.0), 1)], sound='tick'), M(pose='up', expr='wow', look=-1)], bg='#264653', transition='whip')

    # ---------------- 6-16 why frost matters
    add(S(6), [CLASS(), M(x=0.5, s=0.22, pose='think', expr='think'), PU('WHY FROST?', 0.5, 0.12, box='#4cc9f0')], transition='wipe')
    add(S(7), [SKY(horizon=0.86), dict(type='hills', y=0.86, color='#f8f9fa', color2='#dee2e6'),
               PLANE(0.5, 0.45, 0.55, tilt=-8, kf={'trail': [(S(7), 0), (F(7, 1.0), 0.6)]}, xs=[(S(7), 0.35), (F(7, 1.0), 0.6)]),
               M(x=0.12, s=0.15, pose='point', expr='happy')], transition='whip')
    add(S(8), [WING(), M(pose='present', expr='grin', look=-1)], bg='#1d3557', transition='zoom', cam={'z': [(S(8), 0.9), (F(8, 1.0), 1.05)]})
    add(S(9), [WING()], bg='#1d3557', transition=X, cam={'z': [(S(9), 1.3), (F(9, 1.0), 1.5)], 'y': [(S(9), -0.06), (F(9, 1.0), -0.08)], 'x': [(S(9), 0.04), (F(9, 1.0), 0.0)]})
    add(S(10), [WING(kf={'frost': [(F(10, 0.2), 0), (F(10, 0.5), 1)]}, sound='glass_tinkle'), M(pose='shrug', expr='wow', look=-1)], bg='#023e8a', transition='whip')
    add(S(11), [WING(frost=1)], bg='#023e8a', transition=X, cam={'z': [(S(11), 1.2), (F(11, 1.0), 1.6)], 'x': [(S(11), -0.02), (F(11, 1.0), -0.12)], 'y': [(S(11), -0.05), (F(11, 1.0), -0.1)]})
    add(S(12), [WING(frost=1), PU('-30 % LIFT', 0.4, 0.14, at=F(12, 0.75), box='#06d6a0'), M(pose='point', expr='wow', look=-1)], bg='#3a0ca3', transition='zoom')
    add(S(13), [WING(frost=1), PU('+40 % DRAG', 0.4, 0.14, at=F(13, 0.75), box='#ff4d6d', color='#ffffff'), M(pose='hips', expr='angry', look=-1)], bg='#3a0ca3', transition=X)
    add(S(14), [SKY(horizon=0.8), dict(type='hills', y=0.8, color='#f8f9fa', color2='#dee2e6'), PLANE(0.45, 0.55, 0.5, tilt=-4, bump=1, ys=[(S(14), 0.0), (F(14, 1.0), 0.04)]),
                SNOW(density=0.8), M(pose='shrug', expr='sad')], transition='whip')
    add(S(15), [PU('CLEAN WING ONLY', 0.42, 0.14, box='#ffffff'), WING(arrows=False, kf={'frost': [(S(15), 1), (F(15, 0.6), 0)]}),
                M(pose='nono', expr='smug', look=-1)], bg='#1d3557', transition='zoom')
    add(S(16), [APRON(snow=0.3), PLANE(0.42, 0.56, 0.6), P('pilot', 0.85, s=0.17, pose='present', expr='happy', talk=True), E('✨', 0.42, 0.4, 0.06, sound='ding')],
        transition='whip', sparkles=True)

    # ---------------- 17-20 Air Florida 90 (brief, calm, no crash picture)
    add(S(17), [dict(type='scroll', x=0.4, y=0.48, s=0.36, kf={'open': [(S(17), 0), (F(17, 0.25), 1)]}), PU('1982', 0.4, 0.14, box='#adb5bd'), SNOW(density=0.5),
                M(pose='down', expr='sad', talk=True)], bg='#1b263b', transition='wipe')
    add(S(18), [dict(type='city', y=0.7, rows=1, color='#2b3a55'), SNOW(density=0.5), E('🕯️', 0.4, 0.5, 0.08), M(pose='down', expr='sad')], bg=NIGHT, transition=X,
        cam={'z': [(S(18), 1.0), (F(18, 1.0), 1.08)]})
    add(S(19), [WING(frost=1, arrows=False), dict(type='draw', kind='circle', pts=[[0.38, 0.42], [0.25, 0.1]], color='#ff4d6d', at=F(19, 0.4)),
                M(pose='point', expr='think', look=-1)], bg='#1b263b', transition='zoom')
    add(S(20), [APRON(), PLANE(), RIG(kf={'spray': [(F(20, 0.6), 0), (F(20, 0.75), 1)]}, to=[0.33, 0.62]), SNOW(density=0.5),
                M(x=0.08, s=0.15, pose='hips', expr='cool')], transition='whip')

    # ---------------- 21-30 orange de-icing
    add(S(21), [APRON(), PLANE(), RIG(spray=1, to=[0.33, 0.62], sound='whoosh'), SNOW()], transition='zoom',
        cam={'z': [(S(21), 1.15), (F(21, 1.0), 1.35)], 'x': [(S(21), 0.08), (F(21, 1.0), 0.12)], 'y': [(S(21), 0.08), (F(21, 1.0), 0.1)]})
    add(S(22), [WING(arrows=False, kf={'frost': [(F(22, 0.3), 1), (F(22, 0.9), 0)]}, goo_color=ORANGE),
                RIG(0.9, 1.05, 0.45, spray=1, to=[0.3, 0.4]), PU('DE-ICING', 0.42, 0.1, at=F(22, 0.2), box=ORANGE, color='#ffffff')], bg='#3d405b', transition=X)
    add(S(23), [dict(type='room', kind='lab'), dict(type='desk', x=0.4, y=0.84, s=0.44), dict(type='waterbottle', x=0.33, y=0.6, s=0.24, fill=0.8, label=ORANGE),
                dict(type='waterbottle', x=0.5, y=0.6, s=0.24, fill=0.8, label='#4cc9f0', at=F(23, 0.3), sound='pop'), E('🚗', 0.68, 0.32, 0.07, at=F(23, 0.7)),
                M(pose='present', expr='grin', look=-1)], transition='whip')
    add(S(24), [APRON(), PLANE(0.4, 0.56, 0.7), RIG(spray=1, to=[0.4, 0.63]), SNOW(density=0.4), M(x=0.08, s=0.15, pose='point', expr='happy')], transition='zoom',
        cam={'z': [(S(24), 1.0), (F(24, 1.0), 1.12)]})
    add(S(25), [APRON(), PLANE(), RIG(spray=1, to=[0.33, 0.62], hot=True, sound='steam'), PU('160–180 °F', 0.36, 0.12, at=F(25, 0.45), box='#e63946', color='#ffffff'),
                M(x=0.08, s=0.15, pose='up', expr='wow')], transition=X)
    add(S(26), [WING(arrows=False, kf={'frost': [(S(26), 1), (F(26, 0.8), 0)]}), RIG(0.9, 1.05, 0.45, spray=1, to=[0.26, 0.42]),
                dict(type='smoke', x=0.3, y=0.4, s=0.2, color='#ffffff', rate=3)], bg='#3d405b', transition='whip')
    add(S(27), [APRON(snow=0.4), RIG(0.55, 0.95, 0.72, kf={'boom': [(S(27), 0), (F(27, 0.6), 1)]}, sound='engine_rev'), M(pose='cheer', expr='grin', spec=VEST)],
        transition='zoom')
    add(S(28), [APRON(), PLANE(0.5, 0.56, 0.75), RIG(spray=1, to=[0.5, 0.6], xs=[(S(28), 0.95), (F(28, 1.0), 0.6)], kf={'drive': [(S(28), 1)]})], transition=X,
        cam={'x': [(S(28), -0.1), (F(28, 1.0), 0.1)], 'z': [(S(28), 1.2), (F(28, 1.0), 1.2)]})
    add(S(29), [WING(arrows=False, goo_color=ORANGE, kf={'goo': [(F(29, 0.3), 0.6), (F(29, 1.0), 0)]}), M(pose='shrug', expr='sad', look=-1),
                E('💧', 0.5, 0.62, 0.05, ys=[(F(29, 0.4), 0.0), (F(29, 1.0), 0.2)])], bg='#3d405b', transition='whip')
    add(S(30), [WING(arrows=False, kf={'frost': [(F(30, 0.3), 0), (F(30, 1.0), 0.8)]}), SNOW(kf={'storm': [(S(30), 0.5)]}),
                TIMER(0.8, 0.3, 0.2, kf={'run': [(S(30), 0), (F(30, 1.0), 1)]}, sound='tick')], bg='#1d3557', transition=X)

    # ---------------- 31-38 green anti-icing + holdover clock
    add(S(31), [APRON(), PLANE(), RIG(spray=1, fluid=GREEN, hot=False, to=[0.33, 0.62], sound='whoosh'), SNOW(), PU('ROUND 2', 0.36, 0.12, at=F(31, 0.25), box=GREEN, color='#ffffff')],
        transition='zoom')
    add(S(32), [WING(arrows=False, kf={'goo': [(F(32, 0.2), 0), (F(32, 0.7), 1)]}, sound='slosh'), E('🍯', 0.8, 0.26, 0.07, at=F(32, 0.45)), M(pose='hips', expr='smug', look=-1)],
        bg='#1b4332', transition=X)
    add(S(33), [WING(arrows=False, goo=1), SNOW(density=0.9), M(pose='present', expr='grin', look=-1)], bg='#1b4332', transition='whip',
        cam={'z': [(S(33), 1.0), (F(33, 1.0), 1.25)], 'y': [(S(33), 0.0), (F(33, 1.0), -0.05)]})
    add(S(34), [TIMER(0.42, 0.45, 0.32, kf={'run': [(S(34), 0), (F(34, 1.0), 0.3)]}), M(pose='think', expr='think', look=-1)], bg='#264653', transition=X)
    add(S(35), [TIMER(0.42, 0.5, 0.34, kf={'run': [(F(35, 0.1), 0), (F(35, 1.0), 0.5)]}, sound='tick'), PU('HOLDOVER TIME', 0.42, 0.1, at=F(35, 0.7), box='#ffbe0b'),
                M(pose='point', expr='grin', look=-1)], bg='#264653', transition='zoom')
    add(S(36), [TIMER(0.28, 0.38, 0.26, color='#38b000', label=tr('2 H+'), kf={'run': [(S(36), 0), (F(36, 1.0), 0.25)]}),
                TIMER(0.62, 0.38, 0.2, color='#e63946', label=tr('5 MIN'), kf={'run': [(F(36, 0.6), 0), (F(36, 1.0), 1)]}, at=F(36, 0.6), sound='tick'),
                SNOW(kf={'storm': [(F(36, 0.6), 0), (F(36, 0.9), 1)]})], bg='#264653', transition=X)
    add(S(37), [APRON(), PLANE(), TIMER(0.36, 0.2, 0.16, color='#e63946', run=1), RIG(kf={'spray': [(F(37, 0.55), 0), (F(37, 0.7), 1)]}, to=[0.33, 0.62], sound='boing'),
                SNOW(), M(x=0.08, s=0.15, pose='shrug', expr='sad')], transition='whip')
    add(S(38), [APRON(snow=0.4), PLANE(0.4, 0.56, 0.5, xs=[(S(38), 0.25), (F(38, 1.0), 0.6)]), TIMER(0.85, 0.22, 0.16, kf={'run': [(S(38), 0.2), (F(38, 1.0), 0.9)]}, sound='tick'),
                SNOW()], transition=X, cam={'z': [(S(38), 1.0), (F(38, 1.0), 1.1)]})

    # ---------------- 39-46 Myth or Fact
    add(S(39), [dict(type='beam', x=0.5, y=-0.02, len=0.85, angle=90, spread=12, color='#fff3b0'), PU('MYTH OR FACT?', 0.4, 0.16, 0.055, rot=-4),
                M(x=0.86, s=0.2, pose='cheer', expr='grin')], bg=NIGHT, transition='zoom', pattern='rays')
    add(S(40), [RWY(snow=0.3), PLANE(0.45, 0.6, 0.6), WING(x=0.45, y=0.3, s=0.36, goo=1, arrows=False, at=F(40, 0.5), sound='slosh'), M(pose='think', expr='think', look=-1)],
        transition=X)
    add(S(41), [RWY(snow=0.3), PLANE(0.45, 0.6, 0.6), WING(x=0.45, y=0.3, s=0.36, goo=1, arrows=False), M(pose='think', expr='smug', look=-1),
                *[E(e, 0.66, 0.24, 0.12, at=F(41, 1.0, 0.25 + 1.1 * i), out=F(41, 1.0, 1.25 + 1.1 * i), anim='bounce', sound='tap') for i, e in enumerate(['3️⃣', '2️⃣', '1️⃣'])]],
        transition=X, cam={'z': [(F(41, 1.0), 1.0), (F(41, 1.0, 3.4), 1.12)]})
    add(S(42), [PU('FACT!', 0.42, 0.2, 0.09, box=GREEN, color='#ffffff', rot=-4), M(x=0.8, s=0.22, pose='cheer', expr='wow')], bg='#ffbe0b', pattern='rays', transition='zoom')
    add(S(43), [WING(goo=1, kf={'shear': [(F(43, 0.55), 0), (F(43, 1.0), 1)]}), M(pose='present', expr='grin', look=-1)], bg='#1b4332', transition='whip')
    add(S(44), [RWY(snow=0.2, speed=10), SNOW(density=0.5, wind=-1.5), M(x=0.1, s=0.15, pose='cheer', expr='wow', sound='engine_pass')], transition=X,
        cam={'z': [(S(44), 1.0), (F(44, 0.5), 1.15)]})
    add(F(44, 0.5), [WING(goo=1, kf={'shear': [(F(44, 0.5), 0.3), (F(44, 1.0), 1)]}, sound='whoosh')], bg='#1b4332', transition='zoom')
    add(S(45), [dict(type='cabin'), M(x=0.3, s=0.2, pose='point', expr='happy', look=-1), E('👀', 0.66, 0.3, 0.06, at=F(45, 0.4))], transition='wipe')
    add(S(46), [WING(goo=1, shear=1, arrows=False), M(pose='hips', expr='cool', look=-1, sound='ding')], bg='#1b4332', transition=X)

    # ---------------- 47-48 subscribe (middle, ~57 %)
    add(S(47), [dict(type='subbutton', x=0.42, y=0.42, s=0.42, text=tr('SUBSCRIBE'), kf={'press': [(F(47, 0.8), 0), (F(47, 0.88), 1)], 'bell': [(F(47, 0.88), 0), (F(47, 0.98), 1)]}),
                M(pose='point', expr='grin', look=-1)], bg='#e63946', pattern='rays', transition='whip')
    add(S(48), [dict(type='subbutton', x=0.42, y=0.3, s=0.36, text=tr('SUBSCRIBE'), press=1, bell=1), PLANE(0.42, 0.68, 0.4, bump=1),
                M(pose='hips', expr='happy')], bg='#e63946', transition=X)

    # ---------------- 49-59 the runway: snow fleet + runway codes
    add(S(49), [RWY(snow=1), SNOW(), M(x=0.5, s=0.22, pose='present', expr='grin', spec=VEST)], transition='wipe')
    add(S(50), [RWY(kf={'snow': [(S(50), 1), (F(50, 1.0), 0.5)]}), BROOM(0.2, 0.8, 0.3, xs=[(S(50), -0.1), (F(50, 1.0), 0.35)], sound='engine_pass'),
                BROOM(0.45, 0.72, 0.22, xs=[(S(50), 0.05), (F(50, 1.0), 0.5)]), SNOW(density=0.5)], transition=X)
    add(S(51), [RWY(snow=0.8), *[BROOM(0.14 + 0.15 * i, 0.74, 0.2, facing=1, drive=0, at=F(51, 0.1 + 0.08 * i)) for i in range(5)],
                PU('HUNDREDS', 0.5, 0.12, at=F(51, 0.5), box='#ff9f1c')], transition='zoom')
    add(S(52), [RWY(kf={'snow': [(S(52), 0.9), (F(52, 1.0), 0.3)]}), *[BROOM(0.1 + 0.16 * i, 0.66 + 0.04 * i, 0.2 + 0.03 * i, xs=[(S(52), 0.05 + 0.15 * i - 0.2), (F(52, 1.0), 0.25 + 0.15 * i)])
                                                                        for i in range(4)], PU('UP TO 25', 0.5, 0.12, at=F(52, 0.2), box='#ff9f1c')], transition=X)
    add(S(53), [RWY(kf={'snow': [(S(53), 0.5), (F(53, 1.0), 0)]}), TIMER(0.8, 0.28, 0.2, kf={'run': [(S(53), 0), (F(53, 1.0), 0.25)]}, sound='tick'),
                PU('~15 MIN', 0.5, 0.12, at=F(53, 0.7), box='#ffffff')], transition='whip', cam={'z': [(S(53), 1.0), (F(53, 1.0), 1.1)]})
    add(S(54), [SKY(horizon=0.72, ground='#adb5bd'), dict(type='city', y=0.72, rows=2, color='#6d597a'), dict(type='road', y=0.84, h=0.12, speed=0),
                dict(type='car', x=0.35, y=0.8, s=0.22, xs=[(S(54), 0.2), (F(54, 0.5), 0.4), (F(54, 1.0), 0.3)]), E('🅿️', 0.6, 0.42, 0.06), M(pose='shrug', expr='smug')],
        transition='zoom')
    add(S(55), [RWY(snow=0.1), M(x=0.5, s=0.22, pose='up', expr='wow', wobble=8, wobble_hz=6, sound='boing')], transition='whip')
    add(S(56), [RWY(snow=0.3), PU('5 / 5 / 4', 0.5, 0.12, at=F(56, 0.5), box='#ffffff'),
                dict(type='draw', kind='underline', pts=[[0.3, 0.9], [0.7, 0.9]], color='#ffbe0b', at=F(56, 0.75)), M(pose='point', expr='happy', look=-1)], transition=X)
    add(S(57), [RWY(snow=0), PU('6', 0.5, 0.2, 0.09, box='#80ed99'), M(pose='cheer', expr='happy')], transition='zoom')
    add(F(57, 0.45), [RWY(snow=0.2, night=True), dict(type='rain', density=0.3, angle=10), PU('0', 0.5, 0.2, 0.09, box='#ff4d6d', color='#ffffff'), M(pose='up', expr='wow')],
        transition=X)
    add(S(58), [RWY(snow=0.4), P('pilot', 0.22, s=0.2, pose='talk', expr='happy', talk=True), PLANE(0.5, 0.25, 0.3, tilt=4, xs=[(S(58), 0.85), (F(58, 1.0), 0.55)], ys=[(S(58), 0.0), (F(58, 1.0), 0.12)])],
        transition='whip')
    add(S(59), [RWY(snow=0.9), dict(type='signpost', x=0.5, y=0.6, s=0.22, text=tr('CLOSED'), color='#e63946', text_color='#ffffff', sound='thud'),
                BROOM(0.8, 0.8, 0.28, xs=[(F(59, 0.5), 1.2), (F(59, 1.0), 0.8)]), SNOW()], transition=X)

    # ---------------- 60-70 why your flight is late
    add(S(60), [BOARD(flip=[(S(60), 0), (F(60, 1.0), 1)]), M(pose='rant', expr='angry', look=-1)], bg='#264653', transition='wipe')
    add(S(61), [APRON(), *[PLANE(0.18 + 0.28 * i, 0.58, 0.28) for i in range(3)], PU('1', 0.5, 0.17, 0.075, box='#ffbe0b')], transition='zoom')
    add(S(62), [APRON(), RIG(0.86, 0.92, 0.3, spray=1, to=[0.7, 0.6]), *[PLANE(0.12 + 0.26 * i, 0.58, 0.26, at=F(62, 0.1 * i)) for i in range(3)], SNOW()], transition=X)
    add(S(63), [APRON(), *[PLANE(0.1 + 0.22 * i, 0.58, 0.2, xs=[(S(63), 0.1 + 0.22 * i - 0.2), (F(63, 1.0), 0.1 + 0.22 * i)]) for i in range(4)],
                PU('10–20 MIN', 0.5, 0.12, at=F(63, 0.3), box='#ffffff'), SNOW()], transition='whip', cam={'z': [(S(63), 1.1), (F(63, 1.0), 0.95)]})
    add(S(64), [TIMER(0.42, 0.55, 0.3, kf={'run': [(S(64), 0.4)]}), PU('2', 0.42, 0.15, 0.07, box='#ffbe0b'), M(pose='point', expr='grin', look=-1)], bg='#264653', transition='zoom')
    add(S(65), [APRON(), PLANE(0.4, 0.56, 0.5, xs=[(F(65, 0.5), 0.55), (F(65, 1.0), 0.3)]), TIMER(0.85, 0.22, 0.16, color='#e63946', kf={'run': [(S(65), 0.3), (F(65, 0.5), 1)]}, sound='tick'),
                SNOW(kf={'storm': [(S(65), 1)]}), RIG(0.12, 0.93, 0.3, facing=-1, kf={'spray': [(F(65, 0.85), 0), (F(65, 0.95), 1)]}, to=[0.3, 0.62])], transition=X)
    add(S(66), [dict(type='city', y=0.78, rows=2, color='#3a0ca3'), PU('3', 0.42, 0.17, 0.075, box='#ffbe0b'), M(x=0.75, s=0.2, pose='think', expr='smug')], bg=NIGHT, transition='whip')
    add(S(67), [SKY(horizon=0.75, ground='#e9ecef'), dict(type='city', y=0.75, rows=1, color='#495057'), PLANE(0.3, 0.68, 0.4), SNOW(density=0.9),
                dict(type='signpost', x=0.12, y=0.72, s=0.14, text=tr('CHICAGO'), color='#14213d', text_color='#ffffff'),
                M(x=0.82, s=0.17, pose='hips', expr='sad', look=-1), E('⏳', 0.82, 0.3, 0.06, at=F(67, 0.5), spin=90)], transition=X)
    add(S(68), [dict(type='cabin'), P('pilot', 0.3, s=0.18, pose='down', expr='sad'), P('attendant', 0.55, s=0.18, pose='shrug', expr='sad'),
                TIMER(0.82, 0.3, 0.18, kf={'run': [(S(68), 0.7), (F(68, 0.7), 1)]}, sound='ding')], transition='zoom')
    add(S(69), [SKY(horizon=0.78, sun=True, sun_x=0.8, sun_y=0.2, top='#4cc9f0', mid='#90e0ef', bottom='#caf0f8', ground='#a7c957'), BOARD(flip=1, x=0.42, y=0.42, s=0.5),
                M(pose='shrug', expr='sad', look=-1)], transition='whip')
    add(S(70), [dict(type='globe', x=0.42, y=0.5, s=0.5, spin=0.3, wobble=4, wobble_hz=6), SNOW(density=0.4), M(pose='up', expr='wow', look=-1)], bg=NIGHT, transition=X,
        sparkles=True)

    # ---------------- 71-77 what you can do
    add(S(71), [dict(type='room', kind='room', wall='#dbe9f6'), BOARD(flip=1, x=0.3, y=0.4, s=0.36), M(x=0.68, s=0.22, pose='cheer', expr='grin')], transition='wipe')
    add(S(72), [dict(type='room', kind='room', wall='#dbe9f6'), dict(type='phone', x=0.4, y=0.5, s=0.18, mode='play'), E('🔔', 0.48, 0.28, 0.06, at=F(72, 0.2), wobble=14, wobble_hz=8, sound='ding'),
                M(pose='point', expr='happy', look=-1)], transition=X)
    add(S(73), [dict(type='cabin'), M(x=0.5, s=0.2, pose='cheer', expr='grin', xs=[(S(73), 0.9), (F(73, 0.6), 0.5)], sound='whoosh')], transition='whip')
    add(S(74), [dict(type='room', kind='room', wall='#e9f5db'), dict(type='chest', x=0.4, y=0.6, s=0.3, kf={'open': [(F(74, 0.6), 0), (F(74, 0.8), 1)]}, sound='coins'),
                PU('REFUND', 0.4, 0.12, at=F(74, 0.75), box='#80ed99'), M(pose='hips', expr='happy', look=-1)], transition='zoom')
    add(S(75), [dict(type='room', kind='room', wall='#e9f5db'), dict(type='desk', x=0.4, y=0.84, s=0.5), dict(type='sandwich', x=0.3, y=0.64, s=0.16, unwrap=0),
                dict(type='phone', x=0.52, y=0.58, s=0.14, mode='play', at=F(75, 0.6)), E('💊', 0.41, 0.6, 0.07, at=F(75, 0.45)), M(pose='present', expr='grin', look=-1)],
        transition=X)
    add(S(76), [APRON(), PLANE(), RIG(spray=1, fluid=GREEN, hot=False, to=[0.33, 0.62]), SNOW(), M(x=0.08, s=0.15, pose='hips', expr='cool')], transition='whip')
    add(S(77), [WING(goo=1, arrows=False), M(pose='cheer', expr='happy', look=-1), E('👍', 0.44, 0.2, 0.07, at=F(77, 0.6), sound='ding')], bg='#1b4332', transition=X, sparkles=True)

    # ---------------- 78-81 the answer + comment question
    add(S(78), [RWY(snow=0.2, speed=4), SNOW(density=0.5), M(x=0.5, s=0.22, pose='present', expr='grin', spec=VEST)], transition='wipe')
    add(S(79), [RWY(kf={'snow': [(S(79), 1), (F(79, 0.25), 0.1)]}), BROOM(0.5, 0.78, 0.32, xs=[(S(79), 0.2), (F(79, 0.25), 0.7)], sound='engine_pass')], transition='zoom')
    add(F(79, 0.25), [APRON(), PLANE(), RIG(spray=1, to=[0.33, 0.62], sound='whoosh'), SNOW()], transition=X)
    add(F(79, 0.5), [APRON(), PLANE(), RIG(spray=1, fluid=GREEN, hot=False, to=[0.33, 0.62]), SNOW()], transition=X)
    add(F(79, 0.75), [RWY(snow=0.2), PLANE(0.5, 0.6, 0.55, xs=[(F(79, 0.75), 0.3), (F(79, 1.0), 0.6)]), TIMER(0.85, 0.22, 0.16, kf={'run': [(F(79, 0.75), 0.5), (F(79, 1.0), 0.9)]})],
        transition=X)
    add(S(80), [SKY(horizon=0.86), dict(type='hills', y=0.86, color='#f8f9fa', color2='#dee2e6'), PLANE(0.5, 0.5, 0.55, tilt=-10, xs=[(S(80), 0.3), (F(80, 1.0), 0.65)], ys=[(S(80), 0.1), (F(80, 1.0), -0.1)]),
                WING(x=0.25, y=0.25, s=0.3, goo=1, arrows=False, kf={'shear': [(F(80, 0.3), 0), (F(80, 0.8), 1)]}), SNOW(density=0.4)], transition='whip')
    add(S(81), [dict(type='room', kind='room', wall='#dbe9f6'), BOARD(flip=1, x=0.3, y=0.4, s=0.34), M(x=0.68, s=0.22, pose='talk', expr='grin'),
                E('💬', 0.82, 0.2, 0.07, at=F(81, 0.5), anim='bounce', sound='pop')], transition='zoom')

    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'},
               'pilot': {'shirt': '#ffffff', 'hair': '#3d2b1f', 'tie': '#14213d', 'hat': 'cap', 'cap': '#14213d'},
               'attendant': {'shirt': '#e63946', 'hair': '#6f4518', 'tie': '#ffbe0b'}}
    return dict(format='long', mascots=mascots, music={'level': 0.09}, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/planesnow_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
