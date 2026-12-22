"""Nori LONG (16:9): 'How does your phone warn you about an earthquake before it hits?' (EN Get New Infos + SK Naučíme sa).
python3 examples/quakealert_scenes.py en|sk
Trend: earthquakes in the news (Türkiye / California / China); evergreen angle: the race between seismic waves and the alert.
Sentences 0-85, EN and SK aligned 1:1 (F = fraction of a sentence's spoken span, so one generator fits both voices).
Sources: USGS Earthquake Early Warning overview (P ~3.7 mi/s, S ~2.5 mi/s; ShakeAlert steps; delivery via apps, Android, WEA; trains slow,
valves close; Drop, Cover, Hold On), BGS seismic waves (P 6-7 km/s, S 3.5-4 km/s in the crust), Cal OES earthquake.ca.gov (how it
works; alerts can come before, during or after shaking), ShakeAlert.org Northridge scenario (late alert zone near the epicentre),
Google Research blog 2025 + Allen et al., Science 389 (2025) 254-259 (stationary phone accelerometers; BeAware / TakeAction;
11,231 quakes Apr 2021 - Mar 2024; 98 countries; 3 false of 1,279 alerted events, 2 thunderstorms; Türkiye 2023 first estimate
M4.5, BeAware to 64 km; Philippines 2023 up to ~15 s near, up to a minute+ farther), Live Science 2025 (underestimate in Türkiye,
'supplement official systems'), Google India blog (mini seismometers, needs location + internet), CDC 'During an earthquake'
(Drop/Cover/Hold On; doorway myth; don't run outside; in bed: pillow).
Only existing props (no engine edits): cross-section = sky + shape strips + draw fault; P waves = blue 'waves' rings, S waves =
red 'waves' rings; the phone = props2 wetphone + a text box on its screen; quakes = scene 'shake_at'.
Frame 0: a phone screaming EARTHQUAKE! on a table while red S-wave rings roll in from the left + Nori recoils."""
import json, sys

NIGHT, NAVY = '#0b0d1f', '#14213d'
TR = {'EARTHQUAKE!': 'ZEMETRASENIE!', 'P WAVES': 'P VLNY', 'S WAVES': 'S VLNY', '6 KM/S': '6 KM/S', '4 KM/S': '4 KM/S',
      'EPICENTRE': 'EPICENTRUM', 'CALIFORNIA': 'KALIFORNIA', 'OREGON': 'OREGON', 'WASHINGTON': 'WASHINGTON', 'USGS': 'USGS',
      'ALERT!': 'VAROVANIE!', 'SPEED OF LIGHT': 'RÝCHLOSŤ SVETLA', 'LIGHT WINS': 'SVETLO VYHRÁ', 'MINI SEISMOMETER': 'MALÝ SEIZMOMETER',
      'BE AWARE': 'SLABÉ OTRASY', 'TAKE ACTION': 'ZEMETRASENIE!', 'LOCATION + INTERNET': 'POLOHA + INTERNET', 'SCIENCE 2025': 'SCIENCE 2025',
      '98 COUNTRIES': '98 KRAJÍN', 'ALERTS': 'VAROVANIA', 'FALSE': 'PLANÉ', 'SUBSCRIBE': 'ODBERAŤ', 'TÜRKIYE 2023': 'TURECKO 2023',
      'M 7.8': 'M 7,8', 'FIRST GUESS': 'PRVÝ ODHAD', 'M 4.5': 'M 4,5', '~60 KM': '~60 KM', 'LATE ALERT ZONE': 'ZÓNA NESKORÉHO VAROVANIA',
      'PHILIPPINES 2023': 'FILIPÍNY 2023', '~15 S': '~15 S', '1 MIN+': '1 MIN+', 'DROP': 'K ZEMI', 'COVER': 'KRYŤ SA',
      'HOLD ON': 'DRŽAŤ SA', 'MYTH OR FACT?': 'MÝTUS ALEBO FAKT?', 'MYTH!': 'MÝTUS!', 'NOT MINUTES': 'NIE MINÚTY', '10 S': '10 S',
      'STAY': 'ZOSTAŇ', '?': '?', 'GOOGLE': 'GOOGLE', 'SHAKEALERT': 'SHAKEALERT', 'SECONDS': 'SEKUNDY'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/quakealert_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    SH = lambda n, *fr: [F(n, f) for f in fr]   # shake_at list
    M = lambda **k: dict(type='mascot', **{'x': 0.88, 'y': 0.98, 's': 0.16, **k})
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.98, 's': 0.14, 'talk': False, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, x=0.5, y=0.16, size=0.06, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    HUD = lambda v, lab='', x=0.5, y=0.1, **k: dict(type='hud', value=tr(v), label=tr(lab), x=min(x, 0.74), y=y, **{'size': 0.04, **k})
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.8, 'sun_x': 0.8, 'sun_y': 0.14, 'sun_r': 0.04, 'ground': '#52b788', **k})
    NSKY = lambda **k: SKY(**{'top': '#03045e', 'mid': '#14213d', 'bottom': '#3a0ca3', 'sun': False, 'stars': True, 'ground': '#1b4332', **k})
    HY = 0.42   # surface line of the cross-section
    def HOUSE(x, s=0.08, **k): return dict(type='building', kind='house', x=x, y=HY - 0.2 * s * 1920 / 1080, s=s, **k)
    def XS(fault=True, **k):   # earth cross-section: sky above, rock layers below, a fault line
        it = [SKY(horizon=HY, ground='#b07d4f', sun_x=0.9, sun_y=0.1, sun_r=0.03, **k),
              dict(type='shape', shape='rect', x=0.5, y=0.66, w=1.6, h=0.05, r=0, color='#9c6644', anim='fade', sfx=False),
              dict(type='shape', shape='rect', x=0.5, y=0.9, w=1.6, h=0.09, r=0, color='#7f5539', anim='fade', sfx=False)]
        if fault: it.append(dict(type='draw', kind='path', pts=[[0.22, 1.02], [0.25, 0.9], [0.23, 0.8], [0.27, 0.7], [0.25, 0.62]], color='#3d2b1f', width=0.006, dur=0.01, at=None))
        return it
    PW = lambda x=0.2, y=0.78, **k: dict(type='waves', x=x, y=y, **{'s': 0.75, 'n': 5, 'hz': 1.5, 'dir': 0, 'arc': 360, 'color': '#4cc9f0', **k})
    SW = lambda x=0.2, y=0.78, **k: dict(type='waves', x=x, y=y, **{'s': 0.45, 'n': 3, 'hz': 0.6, 'dir': 0, 'arc': 360, 'color': '#e63946', **k})
    def PHONE(x=0.42, y=0.46, s=0.4, text=None, box='#e63946', tsize=0.03, at=None, **k):   # phone + optional alert box on its screen
        out = [dict(type='wetphone', x=x, y=y, s=s, **({'at': at} if at is not None else {}), **k)]
        if text:
            out.append(dict(type='text', text=tr(text), x=x, y=y, size=tsize, color='#ffffff', box=box, maxw=s * 0.42 * 1.05,
                            **({'at': at} if at is not None else {}), **{kk: v for kk, v in k.items() if kk in ('instant', 'xs', 'out')}))
        return out
    TIMER = lambda **k: dict(type='timer', **{'x': 0.2, 'y': 0.35, 's': 0.16, **k})
    SCOPE = lambda **k: dict(type='scope', **{'x': 0.4, 'y': 0.45, 's': 0.42, 'amp': 0.6, 'color': '#2dc653', **k})
    ROOM = lambda **k: [dict(type='room', kind='room', wall='#ffe8d6', **k)]
    OFFICE = lambda: [dict(type='room', kind='office', wall='#caf0f8')]
    LAB = lambda: [dict(type='room', kind='lab')]
    DESK = lambda x=0.5, y=0.72, s=0.5, **k: dict(type='desk', x=x, y=y, s=s, **k)
    COAST = lambda **k: [SKY(horizon=0.74, ground='#2a9d8f', sea=True, **k), dict(type='hills', y=0.74, color='#74c69d', color2='#40916c')]
    sc = []
    def add(at, items, bg=NAVY, **k):
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, **k))
    X = 'cut'

    # ---- 0-5 HOOK: the phone knows first; open loop (the place no warning reaches)
    add(None, [*ROOM(instant=True), DESK(x=0.4, y=0.72, s=0.5, instant=True), *PHONE(0.4, 0.47, 0.3, 'EARTHQUAKE!', tsize=0.03, instant=True, sound='ding', wobble=3, wobble_hz=18),
               SW(x=-0.1, y=0.6, s=0.6, instant=True), M(x=0.84, pose='up', expr='wow', instant=True, sound='record_scratch', xs=[(None, 0.9), (F(0, 0.4), 0.84)])],
        bg='#ffe8d6', zoom=0.05, shake_at=SH(0, 0.55, 0.75, 0.9))
    add(S(1), [M(x=0.5, s=0.22, pose='nono', expr='smug'), E('🔮', 0.25, 0.3, 0.1, at=F(1, 0.05), out=F(1, 0.45)), E('🏁', 0.75, 0.3, 0.1, at=F(1, 0.6), anim='bounce', sound='ding')],
        bg='#3a0ca3', pattern='rays', transition='whip')
    add(S(2), [*XS(), HOUSE(0.55), HOUSE(0.85, color='#caffbf'), SW(x=0.24, y=0.78, s=0.5, xs=[(S(2), 0.24), (F(2, 1.0), 0.4)]),
               E('⚡', 0.3, 0.3, 0.08, xs=[(F(2, 0.4), 0.28), (F(2, 0.75), 0.86)], sound='whoosh')], bg='#8ecae6', transition=X)
    add(S(3), [*ROOM(), DESK(x=0.3, y=0.74, s=0.4), *PHONE(0.3, 0.55, 0.26, angle=-8), M(x=0.68, s=0.22, pose=[(S(3), 'wave'), (F(3, 0.3), 'talk')], expr='grin')],
        bg='#ffe8d6', transition='zoom')
    add(S(4), [*XS(), HOUSE(0.3, s=0.1), dict(type='draw', kind='circle', pts=[[0.3, 0.36], [0.09, 0.12]], color='#e63946', at=F(4, 0.3), dur=0.6),
               E('❓', 0.3, 0.16, 0.07, at=F(4, 0.6), wobble=10, wobble_hz=3, sound='boing'), M(x=0.85, s=0.13, pose='point', look=-1, expr='smug')],
        bg='#8ecae6', transition='whip', cam={'z': [(S(4), 1.0), (F(4, 1.0), 1.08)]})
    add(S(5), [*XS(), PW(x=0.25, s=0.6), SW(x=0.25, s=0.35), M(x=0.85, s=0.13, pose='think', expr='think')], bg='#8ecae6', transition='wipe')

    # ---- 6-18 two waves
    add(S(6), [*XS(fault=False), dict(type='shape', shape='rect', x=0.12, y=0.8, w=0.25, h=0.2, r=0.01, color='#6f4518', xs=[(F(6, 0.6), 0.12), (F(6, 0.7), 0.14)]),
               dict(type='shape', shape='rect', x=0.38, y=0.8, w=0.25, h=0.2, r=0.01, color='#8d5524', ys=[(F(6, 0.6), 0.0), (F(6, 0.7), -0.03)]),
               E('💥', 0.25, 0.78, 0.07, at=F(6, 0.7), sound='thud'), M(x=0.85, s=0.13, pose='present', look=-1, expr='wow')],
        bg='#8ecae6', transition='whip', shake_at=SH(6, 0.72), cam={'z': [(S(6), 1.1), (F(6, 1.0), 1.0)], 'y': [(S(6), 0.06), (F(6, 1.0), 0.03)]})
    add(S(7), [*XS(), PW(x=0.25, s=0.9), SW(x=0.25, s=0.5), HOUSE(0.6), HOUSE(0.82, color='#a0c4ff')], bg='#8ecae6', transition=X, shake_at=SH(7, 0.1))
    add(S(8), [*XS(), PW(x=0.25, s=0.9), HOUSE(0.7), PU('P WAVES', 0.55, 0.14, 0.06, at=F(8, 0.2), box='#4cc9f0'),
               E('🥇', 0.88, 0.25, 0.07, at=F(8, 0.75), anim='bounce', sound='ding')], bg='#8ecae6', transition='whip')
    add(S(9), [dict(type='shape', shape='rect', x=0.45, y=0.5, w=0.7, h=0.012, r=0.005, color='#adb5bd'),
               *[dict(type='shape', shape='rect', x=0.12 + 0.05 * i, y=0.5, w=0.012, h=0.12, r=0.004, color='#4cc9f0',
                      xs=[(S(9), 0.12 + 0.05 * i), (F(9, 0.3), 0.12 + 0.05 * i + (0.03 if i < 3 else 0.0)), (F(9, 0.5), 0.12 + 0.05 * i + (0.03 if 3 <= i < 6 else 0.0)), (F(9, 0.7), 0.12 + 0.05 * i + (0.03 if 6 <= i < 9 else 0.0)), (F(9, 0.9), 0.12 + 0.05 * i + (0.03 if i >= 9 else 0.0))]) for i in range(13)],
               dict(type='draw', kind='arrow', pts=[[0.2, 0.32], [0.7, 0.32]], color='#4cc9f0', at=F(9, 0.3), dur=0.8), M(x=0.88, s=0.15, pose='point', look=-1, expr='happy')],
        bg='#264653', transition='zoom')
    add(S(10), [*XS(), PW(x=0.2, s=1.0, hz=2.2), PU('6 KM/S', 0.6, 0.16, 0.07, at=F(10, 0.5), box='#4cc9f0', sound='whoosh'), M(x=0.85, s=0.13, pose='cheer', expr='wow')],
        bg='#8ecae6', transition=X, cam={'x': [(S(10), -0.04), (F(10, 1.0), 0.04)]})
    add(S(11), [*ROOM(), DESK(x=0.36, y=0.72, s=0.44), E('☕', 0.3, 0.56, 0.06, wobble=4, wobble_hz=18), E('🖼️', 0.6, 0.25, 0.08, wobble=3, wobble_hz=14),
                M(x=0.8, s=0.18, pose='shrug', expr='think')], bg='#ffe8d6', transition='whip', shake_at=SH(11, 0.35))
    add(S(12), [*XS(), PW(x=0.25, s=0.9), SW(x=0.25, s=0.55), HOUSE(0.7), PU('S WAVES', 0.55, 0.14, 0.06, at=F(12, 0.25), box='#e63946', color='#ffffff')],
        bg='#8ecae6', transition=X)
    add(S(13), [*[dict(type='shape', shape='rect', x=0.12 + 0.05 * i, y=0.5, w=0.012, h=0.12, r=0.004, color='#e63946', wobble=25, wobble_hz=6 + 0.3 * i) for i in range(13)],
                PU('4 KM/S', 0.42, 0.2, 0.07, at=F(13, 0.65), box='#e63946', color='#ffffff'), E('🐢', 0.7, 0.72, 0.08, at=F(13, 0.6), xs=[(F(13, 0.6), 0.6), (F(13, 1.0), 0.7)]),
                M(x=0.88, s=0.15, pose='shrug', expr='smug')], bg='#264653', transition='whip')
    add(S(14), [*XS(), SW(x=0.25, s=0.8, hz=0.9), HOUSE(0.5, s=0.1, wobble=8, wobble_hz=14), HOUSE(0.75, s=0.1, color='#caffbf', wobble=8, wobble_hz=12),
                dict(type='smoke', x=0.5, y=0.38, s=0.08, color='#adb5bd', rate=2, at=F(14, 0.6))], bg='#8ecae6', transition='zoom', shake_at=SH(14, 0.2, 0.45, 0.7))
    add(S(15), [*XS(), PW(x=0.25, s=0.9), SW(x=0.25, s=0.3), E('📨', 0.4, 0.3, 0.07, xs=[(S(15), 0.3), (F(15, 0.5), 0.75)]), E('😈', 0.3, 0.6, 0.06, at=F(15, 0.7), sound='boing'),
                M(x=0.85, s=0.13, pose='point', look=-1, expr='grin')], bg='#8ecae6', transition='whip')
    add(S(16), [*XS(), PW(x=0.2, s=1.1), SW(x=0.2, s=0.6), HOUSE(0.3, s=0.06), HOUSE(0.62, s=0.06, color='#caffbf'), HOUSE(0.92, s=0.06, color='#a0c4ff'),
                dict(type='draw', kind='arrow', pts=[[0.3, 0.2], [0.9, 0.2]], color='#ffbe0b', at=F(16, 0.4), dur=0.8), HUD('EPICENTRE', '', 0.2, 0.08, at=F(16, 0.15))],
        bg='#8ecae6', transition=X, cam={'z': [(S(16), 1.0), (F(16, 1.0), 0.92)]})
    add(S(17), [NSKY(horizon=0.85), dict(type='cloud', kind='puff', x=0.3, y=0.3, s=0.42, color='#adb5bd'), dict(type='rain', density=0.5), E('⚡', 0.3, 0.52, 0.11, at=F(17, 0.3), sound='thud'), dict(type='flash', x=0.3, at=F(17, 0.35)),
                dict(type='city', y=0.86, rows=1, color='#3c096c'), E('🔊', 0.72, 0.3, 0.08, at=F(17, 0.75), anim='bounce', sound='thud'), M(x=0.88, s=0.14, pose='up', expr='wow')],
        bg=NIGHT, transition='whip')
    add(S(18), [*XS(), PW(x=0.2, s=1.0), SW(x=0.2, s=0.4), dict(type='draw', kind='circle', pts=[[0.45, 0.6], [0.05, 0.08]], color='#4cc9f0', at=F(18, 0.3), dur=0.5),
                E('📢', 0.72, 0.28, 0.08, at=F(18, 0.6), anim='bounce', sound='pop'), HOUSE(0.86)], bg='#8ecae6', transition='zoom')

    # ---- 19-29 ShakeAlert
    add(S(19), [*COAST(), dict(type='city', y=0.75, rows=1, color='#5a189a', seed=7), dict(type='signpost', x=0.3, y=0.6, s=0.22, text=tr('SHAKEALERT'), color='#e63946', text_color='#ffffff', at=F(19, 0.3), sound='pop'), M(x=0.82, s=0.18, pose='point', look=-1, expr='grin')], bg='#8ecae6', transition='wipe')
    add(S(20), [*COAST(), *[dict(type='signpost', x=0.2 + 0.24 * i, y=0.66, s=0.17, text=tr(n), color=c, text_color='#ffffff', at=F(20, 0.45 + 0.15 * i), sound='pop')
                           for i, (n, c) in enumerate((('CALIFORNIA', '#ffb703'), ('OREGON', '#2a9d8f'), ('WASHINGTON', '#3a86ff')))],
                HUD('USGS', '', 0.5, 0.1, at=F(20, 0.15)), M(x=0.85, s=0.13, pose='present', look=-1, expr='happy')], bg='#8ecae6', transition=X)
    add(S(21), [*XS(fault=False), *[dict(type='scope', x=0.15 + 0.23 * i, y=0.3, s=0.13, amp=0.15, color='#2dc653', at=F(21, 0.1 + 0.12 * i), sound='pop') for i in range(4)],
                *[dict(type='shape', shape='rect', x=0.15 + 0.23 * i, y=0.5, w=0.02, h=0.08, r=0.005, color='#495057') for i in range(4)]], bg='#8ecae6', transition='whip',
        cam={'x': [(S(21), -0.04), (F(21, 1.0), 0.04)]})
    add(S(22), [*XS(fault=False), PW(x=0.1, y=0.8, s=0.9), *[dict(type='scope', x=0.15 + 0.23 * i, y=0.3, s=0.13, color='#2dc653', kf={'amp': [(F(22, 0.15 * i), 0.1), (F(22, 0.15 * i + 0.1), 1.0)]}) for i in range(4)],
                dict(type='draw', kind='arrow', pts=[[0.5, 0.18], [0.85, 0.08]], color='#ffbe0b', at=F(22, 0.65), dur=0.5), E('🏢', 0.9, 0.12, 0.07, at=F(22, 0.7), sound='pop')],
        bg='#8ecae6', transition=X)
    add(S(23), [*OFFICE(), SCOPE(x=0.32, y=0.42, s=0.38, amp=0.9, color='#e63946'), dict(type='shape', shape='rect', x=0.66, y=0.36, w=0.18, h=0.12, r=0.01, color='#14213d'),
                dict(type='text', text='M ?', x=0.66, y=0.36, size=0.05, color='#ffffff', at=F(23, 0.2), out=F(23, 0.7)), dict(type='text', text='M 6.0' if lang == 'en' else 'M 6,0', x=0.66, y=0.36, size=0.05, color='#ffbe0b', at=F(23, 0.72), sound='ding'),
                TIMER(x=0.86, y=0.3, s=0.12, label='', kf={'run': [(S(23), 0), (F(23, 1.0), 0.3)]}), P('sci', 0.5, s=0.15, pose='think', expr='think')], transition='zoom')
    add(S(24), [*OFFICE(), dict(type='subbutton', x=0.42, y=0.42, s=0.32, text=tr('ALERT!'), kf={'press': [(F(24, 0.5), 0), (F(24, 0.6), 1)]}), P('sci', 0.78, s=0.17, pose='point', look=-1, expr='grin')],
        transition='whip')
    add(S(25), [M(x=0.5, s=0.24, pose='present', expr='grin'), E('💡', 0.5, 0.18, 0.09, at=F(25, 0.4), sound='ding')], bg='#ff006e', pattern='rays', transition='zoom')
    add(S(26), [*XS(), HOUSE(0.9, s=0.08), E('⚡', 0.25, 0.3, 0.08, xs=[(S(26), 0.25), (F(26, 0.3), 0.88)], sound='whoosh'),
                SW(x=0.25, y=0.78, s=0.45, xs=[(S(26), 0.25), (F(26, 1.0), 0.36)]), E('🐌', 0.3, 0.5, 0.06, at=F(26, 0.6), xs=[(F(26, 0.6), 0.3), (F(26, 1.0), 0.36)])],
        bg='#8ecae6', transition='whip')
    add(S(27), [PU('LIGHT WINS', 0.42, 0.3, 0.08, box='#ffd60a', rot=-4), E('🏆', 0.42, 0.62, 0.12, at=F(27, 0.5), anim='bounce', sound='choir'), M(x=0.84, s=0.2, pose='cheer', expr='grin')],
        bg='#ffbe0b', pattern='rays', transition='zoom')
    add(S(28), [*ROOM(), *PHONE(0.25, 0.46, 0.3, 'ALERT!', at=F(28, 0.1), sound='ding'), *PHONE(0.5, 0.46, 0.3, 'ALERT!', at=F(28, 0.35), sound='ding', color='#3a0ca3'),
                *PHONE(0.75, 0.46, 0.3, 'EARTHQUAKE!', at=F(28, 0.65), sound='ding', color='#6a040f')], bg='#ffe8d6', transition='whip')
    add(S(29), [SKY(horizon=0.6, ground='#adb5bd'), dict(type='shape', shape='rect', x=0.5, y=0.74, w=1.6, h=0.012, r=0, color='#495057', anim='fade', sfx=False),
                *[dict(type='shape', shape='rect', x=0.1 + 0.17 * j, y=0.66, w=0.16, h=0.08, r=0.015, color='#e63946' if j == 2 else '#3a86ff', anim='fade', sfx=False,
                       xs=[(S(29), 0.1 + 0.17 * j - 0.6), (F(29, 0.55), 0.1 + 0.17 * j)]) for j in range(3)],
                *[dict(type='shape', shape='rect', x=0.1 + 0.17 * j + 0.045 * (q - 1), y=0.64, w=0.03, h=0.025, r=0.005, color='#caf0f8', anim='fade', sfx=False,
                       xs=[(S(29), 0.1 + 0.17 * j + 0.045 * (q - 1) - 0.6), (F(29, 0.55), 0.1 + 0.17 * j + 0.045 * (q - 1))]) for j in range(3) for q in range(3)], dict(type='factory', x=0.82, y=0.6, s=0.2, at=F(29, 0.6), sound='steam'),
                E('🛑', 0.42, 0.3, 0.07, at=F(29, 0.35), anim='bounce', sound='pop')], bg='#8ecae6', transition=X)

    # ---- 30-46 phones become the sensors
    add(S(30), [dict(type='globe', x=0.4, y=0.48, s=0.6, spin=0.06), E('💸', 0.75, 0.3, 0.09, at=F(30, 0.6), anim='bounce', sound='cash_register'), M(x=0.88, s=0.15, pose='shrug', expr='sad')],
        bg=NIGHT, transition='wipe', sparkles=True)
    add(S(31), [M(x=0.5, s=0.24, pose='cheer', expr='grin'), E('💡', 0.5, 0.18, 0.09, at=F(31, 0.3), sound='ding'), *PHONE(0.2, 0.45, 0.28, at=F(31, 0.6), angle=-10), *PHONE(0.8, 0.45, 0.28, at=F(31, 0.7), angle=10)],
        bg='#06d6a0', pattern='rays', transition='zoom')
    add(S(32), [*ROOM(), dict(type='wetphone', x=0.42, y=0.46, s=0.4, out=F(32, 0.6)), dict(type='wetphone', x=0.42, y=0.46, s=0.4, angle=90, at=F(32, 0.62), sound='whoosh_soft'),
                dict(type='draw', kind='circle', pts=[[0.42, 0.5], [0.06, 0.06]], color='#ffbe0b', at=F(32, 0.2), dur=0.5), M(x=0.84, s=0.18, pose='point', look=-1, expr='happy')],
        bg='#ffe8d6', transition='whip')
    add(S(33), [*PHONE(0.35, 0.47, 0.34), SCOPE(x=0.35, y=0.47, s=0.15, amp=0.5, color='#2dc653'), PU('MINI SEISMOMETER', 0.5, 0.14, 0.05 if lang == 'en' else 0.045, at=F(33, 0.4)),
                M(x=0.84, s=0.18, pose='hips', expr='smug')], bg='#3a0ca3', pattern='rays', transition='zoom')
    add(S(34), [*ROOM(), DESK(x=0.42, y=0.72, s=0.5), dict(type='wetphone', x=0.42, y=0.62, s=0.2, angle=90, wobble=3, wobble_hz=20, at=None),
                PW(x=0.0, y=0.9, s=0.9, hz=1.8), M(x=0.84, s=0.18, pose='point', look=-1, expr='wow')], bg='#ffe8d6', transition=X, shake_at=SH(34, 0.65))
    add(S(35), [*ROOM(), DESK(x=0.4, y=0.72, s=0.5), dict(type='wetphone', x=0.3, y=0.5, s=0.18, ys=[(F(35, 0.25), 0.0), (F(35, 0.45), 0.4)], spin=200),
                E('🐕', 0.56, 0.58, 0.1, at=F(35, 0.62), arc_from=[0.9, 0.9], arc_h=0.25, sound='boing'), M(x=0.86, s=0.16, pose='shrug', expr='smug')], bg='#ffe8d6', transition='whip')
    add(S(36), [NSKY(horizon=0.88), dict(type='city', y=0.9, rows=2, color='#3c096c'), *PHONE(0.2, 0.55, 0.2), dict(type='draw', kind='arrow', pts=[[0.27, 0.45], [0.66, 0.2]], color='#ffbe0b', at=F(36, 0.2), dur=0.7),
                E('📍', 0.45, 0.24, 0.06, at=F(36, 0.5), sound='pop'), dict(type='building', kind='lab', x=0.78, y=0.32, s=0.22, color='#e9ecef')], bg=NIGHT, transition=X)
    add(S(37), [dict(type='room', kind='bedroom'), *[dict(type='wetphone', x=0.1 + 0.115 * i, y=0.45 + 0.08 * (i % 2), s=0.16, wobble=6, wobble_hz=20, at=F(37, 0.15 + 0.03 * i)) for i in range(8)],
                E('🐕', 0.85, 0.75, 0.08, at=F(37, 0.55), out=F(37, 0.7)), E('🌍', 0.85, 0.25, 0.09, at=F(37, 0.78), anim='bounce', sound='thud')],
        transition='whip', shake_at=SH(37, 0.3, 0.45, 0.8))
    add(S(38), [NSKY(horizon=0.88), dict(type='city', y=0.9, rows=2, color='#3c096c'), dict(type='building', kind='lab', x=0.2, y=0.32, s=0.22, color='#e9ecef'),
                *[dict(type='draw', kind='arrow', pts=[[0.3, 0.3], [0.5 + 0.15 * i, 0.55 + 0.05 * (i % 2)]], color='#e63946', at=F(38, 0.55 + 0.08 * i), dur=0.4) for i in range(3)],
                *[dict(type='wetphone', x=0.55 + 0.15 * i, y=0.66 + 0.05 * (i % 2), s=0.14, at=F(38, 0.7 + 0.08 * i), sound='ding') for i in range(3)]],
        bg=NIGHT, transition=X)
    add(S(39), [*ROOM(), *PHONE(0.4, 0.48, 0.38, 'BE AWARE', box='#ffb703', at=F(39, 0.4), sound='pop'), M(x=0.82, s=0.18, pose='think', expr='happy')], bg='#ffe8d6', transition='zoom')
    add(S(40), [*ROOM(), *PHONE(0.4, 0.48, 0.38, 'TAKE ACTION', box='#e63946', tsize=0.03, wobble=4, wobble_hz=16), E('📢', 0.7, 0.3, 0.09, at=F(40, 0.75), anim='bounce', sound='record_scratch'),
                M(x=0.86, s=0.17, pose='up', expr='wow')], bg='#ffe8d6', transition='whip', cam={'z': [(S(40), 1.0), (F(40, 1.0), 1.08)]})
    add(S(41), [*PHONE(0.4, 0.46, 0.42), E('📍', 0.35, 0.4, 0.06, at=F(41, 0.45), sound='pop'), E('📶', 0.45, 0.52, 0.06, at=F(41, 0.65), sound='pop'),
                PU('LOCATION + INTERNET', 0.42, 0.12, 0.045, at=F(41, 0.5)), M(x=0.84, s=0.17, pose='point', look=-1, expr='happy')], bg='#2a9d8f', transition='whip')
    add(S(42), [*LAB(), dict(type='scroll', x=0.38, y=0.45, s=0.3, kf={'open': [(S(42), 0), (F(42, 0.6), 1)]}), PU('SCIENCE 2025', 0.38, 0.14, 0.05, at=F(42, 0.6)),
                M(x=0.82, s=0.18, pose='present', look=-1, expr='grin')], transition='wipe')
    add(S(43), [dict(type='globe', x=0.3, y=0.5, s=0.5, spin=0.08), dict(type='counter', x=0.68, y=0.42, to=11231, dur=1.6, size=0.09, prefix='', suffix='', sep=' '),
                E('🌋', 0.68, 0.66, 0.08, at=F(43, 0.6))], bg=NIGHT, transition='zoom', sparkles=True)
    add(S(44), [dict(type='globe', x=0.4, y=0.5, s=0.62, spin=0.1), PU('98 COUNTRIES', 0.42, 0.16, 0.065, at=F(44, 0.5), box='#2dc653'), M(x=0.88, s=0.14, pose='cheer', expr='wow')],
        bg=NIGHT, transition='whip', sparkles=True)
    add(S(45), [dict(type='bars', x=0.42, y=0.66, w=0.4, h=0.4, values=[1279, 3], labels=[tr('ALERTS'), tr('FALSE')], fmt='{}', colors=['#2dc653', '#e63946']),
                M(x=0.84, s=0.18, pose='point', look=-1, expr='wow')], bg='#264653', transition='whip')
    add(S(46), [NSKY(horizon=0.85), dict(type='cloud', kind='puff', x=0.3, y=0.3, s=0.42, color='#adb5bd'), dict(type='rain', density=0.5), E('⚡', 0.3, 0.52, 0.11, at=F(46, 0.3), sound='thud'), dict(type='flash', x=0.3, at=F(46, 0.2)),
                *PHONE(0.62, 0.62, 0.22, angle=90), M(x=0.86, s=0.15, pose='shrug', expr='grin')], bg=NIGHT, transition=X, shake_at=SH(46, 0.22))

    # ---- 47-48 subscribe ask (~55 % in)
    add(S(47), [dict(type='subbutton', x=0.42, y=0.42, s=0.42, text=tr('SUBSCRIBE'), kf={'press': [(F(47, 0.8), 0), (F(47, 0.9), 1)], 'bell': [(F(47, 0.9), 0), (F(47, 1.0), 1)]}),
                M(x=0.84, s=0.2, pose='point', look=-1, expr='grin')], bg='#e63946', pattern='rays', transition='whip')
    add(S(48), [dict(type='subbutton', x=0.42, y=0.42, s=0.42, text=tr('SUBSCRIBE'), press=1, bell=1), E('📱', 0.2, 0.22, 0.08, at=F(48, 0.4), anim='bounce', sound='pop'),
                M(x=0.84, s=0.2, pose='hips', expr='happy')], bg='#e63946', transition=X)

    # ---- 49-55 honest: Türkiye 2023
    add(S(49), [dict(type='room', kind='classroom'), M(x=0.5, s=0.22, pose='shrug', expr='sad'), E('⚠️', 0.7, 0.25, 0.08, at=F(49, 0.6), wobble=8, wobble_hz=4, sound='ding')], transition='zoom')
    add(S(50), [SKY(ground='#adb5bd', warm=0.4), dict(type='city', y=0.8, rows=2, color='#6c757d', wobble=2, wobble_hz=18), PU('TÜRKIYE 2023', 0.3, 0.14, 0.05, at=F(50, 0.1)),
                PU('M 7.8', 0.7, 0.3, 0.08, at=F(50, 0.7), box='#e63946', color='#ffffff')], bg='#8ecae6', transition='whip', shake_at=SH(50, 0.65, 0.8, 0.95))
    add(S(51), [*OFFICE(), SCOPE(x=0.32, y=0.42, s=0.4, amp=1.0, color='#e63946'), dict(type='scale', x=0.7, y=0.45, s=0.32, kf={'tip': [(F(51, 0.4), 0), (F(51, 0.8), -0.8)]}),
                E('🤦', 0.86, 0.2, 0.07, at=F(51, 0.75), sound='record_scratch')], transition=X)
    add(S(52), [*OFFICE(), dict(type='shape', shape='rect', x=0.42, y=0.42, w=0.4, h=0.2, r=0.02, color='#14213d'), HUD('M 4.5', 'FIRST GUESS', 0.42, 0.12, at=F(52, 0.2)),
                dict(type='text', text='M 4.5' if lang == 'en' else 'M 4,5', x=0.42, y=0.42, size=0.08, color='#ffbe0b', at=F(52, 0.4), sound='ding'),
                M(x=0.84, s=0.18, pose='shrug', expr='wow')], transition='whip')
    add(S(53), [*XS(fault=False), HOUSE(0.2, s=0.06), HOUSE(0.5, s=0.06, color='#caffbf'), HOUSE(0.82, s=0.06, color='#a0c4ff'),
                *PHONE(0.2, 0.66, 0.2, 'BE AWARE', box='#ffb703', tsize=0.017, at=F(53, 0.55), sound='pop'), *PHONE(0.5, 0.66, 0.2, 'BE AWARE', box='#ffb703', tsize=0.017, at=F(53, 0.6)),
                *PHONE(0.82, 0.66, 0.2, at=F(53, 0.85)), dict(type='draw', kind='arrow', pts=[[0.1, 0.3], [0.62, 0.3]], color='#ffbe0b', at=F(53, 0.75), dur=0.5), PU('~60 KM', 0.36, 0.16, 0.05, at=F(53, 0.8))],
        bg='#8ecae6', transition=X)
    add(S(54), [dict(type='room', kind='lab'), dict(type='crate', x=0.25, y=0.6, s=0.18, label='v2'), *PHONE(0.55, 0.46, 0.34, 'TAKE ACTION', tsize=0.022, at=F(54, 0.55), sound='ding'),
                E('🔧', 0.25, 0.4, 0.07, wobble=25, wobble_hz=5), P('sci', 0.82, s=0.16, pose='cheer', expr='grin')], transition='whip')
    add(S(55), [dict(type='building', kind='capitol', x=0.3, y=0.66, s=0.32), dict(type='text', text='+', x=0.5, y=0.48, size=0.1, color='#ffffff', at=F(55, 0.3)),
                *PHONE(0.65, 0.46, 0.3, at=F(55, 0.35)), M(x=0.88, s=0.15, pose='nono', expr='smug')], bg='#3a0ca3', transition='zoom')

    # ---- 56-65 the late alert zone + how many seconds
    add(S(56), [*XS(), HOUSE(0.26, s=0.08), dict(type='draw', kind='circle', pts=[[0.26, 0.36], [0.07, 0.1]], color='#e63946', at=F(56, 0.4), dur=0.5),
                M(x=0.85, s=0.13, pose='point', look=-1, expr='think')], bg='#8ecae6', transition='whip', cam={'z': [(S(56), 1.0), (F(56, 1.0), 1.2)], 'x': [(S(56), 0.0), (F(56, 1.0), -0.06)]})
    add(S(57), [*XS(), PW(x=0.25, s=0.5), SW(x=0.25, s=0.3), E('⏱️', 0.7, 0.2, 0.08, at=F(57, 0.6), sound='tick'), M(x=0.85, s=0.13, pose='hips', expr='smug')],
        bg='#8ecae6', transition=X, shake_at=SH(57, 0.1))
    add(S(58), [*OFFICE(), SCOPE(x=0.25, y=0.42, s=0.28, amp=0.6, color='#4cc9f0'), TIMER(x=0.55, y=0.4, s=0.18, label='', kf={'run': [(S(58), 0), (F(58, 1.0), 0.5)]}, sound='tick'),
                dict(type='subbutton', x=0.82, y=0.42, s=0.2, text=tr('ALERT!'), kf={'press': [(F(58, 0.85), 0), (F(58, 0.95), 1)]})], transition='whip')
    add(S(59), [*XS(), SW(x=0.25, s=0.3, xs=[(S(59), 0.25), (F(59, 1.0), 0.32)]), HOUSE(0.3), E('😬', 0.3, 0.27, 0.06, at=F(59, 0.5), sound='boing')], bg='#8ecae6', transition=X,
        cam={'z': [(S(59), 1.15), (F(59, 1.0), 1.3)], 'x': [(S(59), -0.12), (F(59, 1.0), -0.12)]})
    add(S(60), [*XS(), HOUSE(0.26, s=0.08, wobble=10, wobble_hz=14), SW(x=0.25, s=0.4, hz=1.0), dict(type='draw', kind='circle', pts=[[0.26, 0.38], [0.12, 0.14]], color='#e63946', at=F(60, 0.45), dur=0.5),
                PU('LATE ALERT ZONE', 0.55, 0.14, 0.05 if lang == 'en' else 0.04, at=F(60, 0.6), box='#e63946', color='#ffffff'), *PHONE(0.62, 0.62, 0.18, 'ALERT!', tsize=0.012, at=F(60, 0.85))],
        bg='#8ecae6', transition='whip', shake_at=SH(60, 0.2, 0.35, 0.5))
    add(S(61), [SKY(ground='#adb5bd', warm=0.6), dict(type='city', y=0.8, rows=2, color='#6c757d', wobble=3, wobble_hz=16), dict(type='smoke', x=0.4, y=0.6, s=0.1, color='#adb5bd', rate=2),
                M(x=0.86, s=0.15, pose='shrug', expr='sad')], bg='#8ecae6', transition=X, shake_at=SH(61, 0.1, 0.3, 0.5))
    add(S(62), [*XS(), PW(x=0.15, s=1.1), SW(x=0.15, s=0.5), HOUSE(0.3, s=0.06), HOUSE(0.6, s=0.06, color='#caffbf'), HOUSE(0.9, s=0.06, color='#a0c4ff'),
                *[TIMER(x=0.3 + 0.3 * i, y=0.2, s=0.09, label='', kf={'run': [(F(62, 0.2), 0), (F(62, 1.0), 0.1 + 0.4 * i)]}) for i in range(3)]], bg='#8ecae6', transition='whip')
    add(S(63), [COAST()[0], dict(type='island', x=0.3, y=0.76, s=0.3), PU('PHILIPPINES 2023', 0.42, 0.14, 0.05, at=F(63, 0.1)),
                TIMER(x=0.7, y=0.42, s=0.16, label='15 s', kf={'run': [(F(63, 0.6), 0), (F(63, 1.0), 0.25)]}, sound='tick')], bg='#8ecae6', transition='wipe')
    add(S(64), [COAST()[0], dict(type='island', x=0.2, y=0.76, s=0.22), HUD('~15 S', '', 0.2, 0.3, at=F(64, 0.05)), dict(type='draw', kind='arrow', pts=[[0.3, 0.5], [0.66, 0.5]], color='#ffbe0b', at=F(64, 0.2), dur=0.6),
                TIMER(x=0.78, y=0.42, s=0.18, label='1 min', kf={'run': [(F(64, 0.3), 0), (F(64, 1.0), 1)]}, sound='tick'), HUD('1 MIN+', '', 0.74, 0.12, at=F(64, 0.7))], bg='#8ecae6', transition=X)
    add(S(65), [TIMER(x=0.3, y=0.45, s=0.26, label='', kf={'run': [(S(65), 0), (F(65, 1.0), 0.5)]}, sound='tick'), PU('SECONDS', 0.3, 0.13, 0.05, at=F(65, 0.3), box='#2dc653'),
                PU('NOT MINUTES', 0.62, 0.55, 0.05, at=F(65, 0.75), box='#e63946', color='#ffffff'), M(x=0.88, s=0.15, pose='nono', expr='smug')], bg='#264653', transition='zoom')

    # ---- 66-71 Drop, Cover, Hold On
    add(S(66), [TIMER(x=0.4, y=0.4, s=0.24, label='10 s', kf={'run': [(S(66), 0), (F(66, 1.0), 1)]}, sound='tick'), M(x=0.82, s=0.2, pose='think', expr='think')], bg='#3a0ca3', pattern='rays', transition='whip')
    add(S(67), [*ROOM(), DESK(x=0.36, y=0.72, s=0.5), M(x=0.74, s=0.2, pose=[(S(67), 'shrug'), (F(67, 0.5), 'present')], look=-1, expr=[(S(67), 'think'), (F(67, 0.5), 'grin')])],
        bg='#ffe8d6', transition=X)
    add(S(68), [*ROOM(), M(x=0.62, s=0.15, pose='down', expr='wow', ys=[(F(68, 0.15), 0.0), (F(68, 0.35), 0.18)]), DESK(x=0.4, y=0.72, s=0.5),
                PU('DROP', 0.3, 0.16, 0.08, at=F(68, 0.15), box='#ffbe0b')], bg='#ffe8d6', transition='whip', shake_at=SH(68, 0.6, 0.8))
    add(S(69), [*ROOM(), M(x=0.62, s=0.15, pose='up', expr='flat', y=1.2, xs=[(F(69, 0.2), 0.62), (F(69, 0.5), 0.42)]), DESK(x=0.4, y=0.72, s=0.5),
                PU('COVER', 0.7, 0.16, 0.08, at=F(69, 0.1), box='#2dc653')], bg='#ffe8d6', transition=X, shake_at=SH(69, 0.3, 0.6, 0.9))
    add(S(70), [*ROOM(), M(x=0.42, s=0.15, pose='up', expr='flat', y=1.2), DESK(x=0.4, y=0.72, s=0.5, wobble=3, wobble_hz=16), E('🖼️', 0.75, 0.25, 0.08, ys=[(F(70, 0.5), 0.0), (F(70, 0.7), 0.5)], spin=120, sound='thud'),
                PU('HOLD ON', 0.72, 0.14, 0.07, at=F(70, 0.1), box='#4cc9f0')], bg='#ffe8d6', transition=X, shake_at=SH(70, 0.1, 0.3, 0.5, 0.7))
    add(S(71), [PU('DROP', 0.15, 0.2, 0.05, at=F(71, 0.0), box='#ffbe0b'), PU('COVER', 0.4, 0.32, 0.05, at=F(71, 0.15), box='#2dc653'), PU('HOLD ON', 0.66, 0.44, 0.05, at=F(71, 0.3), box='#4cc9f0'),
                TIMER(x=0.25, y=0.62, s=0.16, label='3 s', kf={'run': [(F(71, 0.5), 0), (F(71, 1.0), 1)]}), M(x=0.88, s=0.15, pose='cheer', expr='grin')], bg='#7209b7', pattern='rays', transition='zoom')

    # ---- 72-78 Myth or Fact: the doorway
    DOOR = lambda: [dict(type='shape', shape='rect', x=0.34, y=0.42, w=0.02, h=0.34, r=0.004, color='#8b5e34'), dict(type='shape', shape='rect', x=0.54, y=0.42, w=0.02, h=0.34, r=0.004, color='#8b5e34'),
                    dict(type='shape', shape='rect', x=0.44, y=0.115, w=0.22, h=0.025, r=0.004, color='#8b5e34'), dict(type='shape', shape='rect', x=0.44, y=0.42, w=0.18, h=0.32, r=0.0, color='#cdb4db', anim='fade', sfx=False)]
    add(S(72), [PU('MYTH OR FACT?', 0.42, 0.3, 0.07 if lang == 'en' else 0.055, rot=-4), M(x=0.84, s=0.18, pose='cheer', expr='grin')], bg='#ff006e', pattern='rays', transition='zoom')
    add(S(73), [*ROOM(), *DOOR(), P('p1', 0.44, s=0.13, pose='hips', expr='smug', y=0.72), M(x=0.86, s=0.16, pose='think', expr='think')], bg='#ffe8d6', transition='whip')
    add(S(74), [*ROOM(), *DOOR(), P('p1', 0.44, s=0.13, pose='hips', expr='smug', y=0.72), M(x=0.86, s=0.16, pose='think', expr='smug'),
                *[E(e, 0.7, 0.4, 0.12, at=F(74, 1.0, 0.25 + 1.1 * i), out=F(74, 1.0, 1.25 + 1.1 * i), anim='bounce', sound='tap') for i, e in enumerate(['3️⃣', '2️⃣', '1️⃣'])]],
        bg='#ffe8d6', transition=X)
    add(S(75), [PU('MYTH!', 0.42, 0.32, 0.1, box='#e63946', color='#ffffff', rot=-4), M(x=0.84, s=0.2, pose='nono', expr='grin')], bg='#ffbe0b', pattern='rays', transition='zoom')
    add(S(76), [*ROOM(), *DOOR(), P('p1', 0.44, s=0.13, pose='up', expr='wow', y=0.72), E('🖼️', 0.62, 0.15, 0.07, ys=[(F(76, 0.2), 0.0), (F(76, 0.4), 0.45)], spin=90, sound='thud'),
                E('📚', 0.2, 0.2, 0.07, xs=[(F(76, 0.3), 0.1), (F(76, 0.5), 0.3)], spin=200), DESK(x=0.8, y=0.72, s=0.3, at=F(76, 0.65), sound='pop'), E('✅', 0.8, 0.5, 0.06, at=F(76, 0.8), sound='ding')],
        bg='#ffe8d6', transition='whip', shake_at=SH(76, 0.2, 0.4))
    add(S(77), [SKY(horizon=0.8, ground='#adb5bd'), dict(type='block', x=0.3, y=0.8, w=0.3, h=0.5, cols=5, rows=7), E('🧱', 0.42, 0.3, 0.06, ys=[(F(77, 0.2), 0.0), (F(77, 0.45), 0.42)], spin=150),
                E('🏃', 0.6, 0.72, 0.08, at=F(77, 0.1), out=F(77, 0.5)), E('❌', 0.6, 0.6, 0.08, at=F(77, 0.35), out=F(77, 0.5), sound='record_scratch'),
                M(x=0.82, s=0.18, pose='nono', expr='flat', at=F(77, 0.55))], bg='#8ecae6', transition=X, shake_at=SH(77, 0.15, 0.3, 0.45))
    add(S(78), [dict(type='room', kind='bedroom'), M(x=0.5, s=0.2, pose='up', expr='flat', at=F(78, 0.1)),
                dict(type='shape', shape='rect', x=0.5, y=0.17, w=0.17, h=0.05, r=0.025, color='#ffffff', at=F(78, 0.55), sound='pop')], transition='whip', shake_at=SH(78, 0.3, 0.6))

    # ---- 79-85 the answer + comment question
    add(S(79), [M(x=0.5, s=0.22, pose='present', expr='grin'), E('❓', 0.5, 0.18, 0.1, at=F(79, 0.4), wobble=10, wobble_hz=3, sound='boing')], bg='#3a0ca3', pattern='rays', transition='zoom')
    add(S(80), [*XS(), PW(x=0.25, s=0.6), SW(x=0.25, s=0.3), E('🔮', 0.7, 0.24, 0.08, at=F(80, 0.1), out=F(80, 0.45)), E('❌', 0.7, 0.24, 0.08, at=F(80, 0.3), out=F(80, 0.5), sound='record_scratch')],
        bg='#8ecae6', transition='whip', shake_at=SH(80, 0.6))
    add(S(81), [*XS(fault=False), PW(x=0.1, y=0.8, s=1.0), *[dict(type='scope', x=0.2 + 0.2 * i, y=0.25, s=0.11, color='#2dc653', kf={'amp': [(F(81, 0.1 * i), 0.1), (F(81, 0.1 * i + 0.1), 1.0)]}) for i in range(2)],
                *[dict(type='wetphone', x=0.62 + 0.12 * i, y=0.26, s=0.14, at=F(81, 0.4 + 0.08 * i), wobble=5, wobble_hz=18) for i in range(3)]], bg='#8ecae6', transition=X)
    add(S(82), [*XS(), HOUSE(0.9, s=0.08), SW(x=0.25, s=0.5, xs=[(S(82), 0.25), (F(82, 1.0), 0.45)]), E('⚡', 0.3, 0.3, 0.08, xs=[(F(82, 0.45), 0.3), (F(82, 0.7), 0.88)], sound='whoosh'),
                *PHONE(0.76, 0.22, 0.2, 'ALERT!', tsize=0.016, at=F(82, 0.72), sound='ding')], bg='#8ecae6', transition='whip')
    add(S(83), [*ROOM(), M(x=0.42, s=0.15, pose='up', expr='grin', y=1.2), DESK(x=0.4, y=0.72, s=0.5), TIMER(x=0.82, y=0.3, s=0.14, label='', kf={'run': [(S(83), 0), (F(83, 1.0), 0.6)]}, sound='tick')],
        bg='#ffe8d6', transition='zoom', shake_at=SH(83, 0.7, 0.9))
    add(S(84), [*ROOM(), DESK(x=0.4, y=0.72, s=0.5, wobble=3, wobble_hz=16), *PHONE(0.4, 0.6, 0.18, angle=90), M(x=0.78, s=0.18, pose='nono', expr='flat'),
                E('⏳', 0.4, 0.3, 0.07, at=F(84, 0.4), out=F(84, 0.6)), E('❌', 0.4, 0.3, 0.08, at=F(84, 0.55), out=F(84, 0.75), sound='record_scratch')],
        bg='#ffe8d6', transition='whip', shake_at=SH(84, 0.1, 0.25, 0.4))
    add(S(85), [*XS(), HOUSE(0.4, s=0.1), PW(x=0.25, s=0.5), M(x=0.85, s=0.13, pose='talk', expr='grin'), E('💬', 0.86, 0.14, 0.07, at=F(85, 0.6), anim='bounce', sound='pop')],
        bg='#8ecae6', transition='zoom', cam={'z': [(S(85), 1.0), (F(85, 1.0), 1.1)]})

    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'},
               'p1': {'shirt': '#ff006e', 'hair': '#6f4518'},
               'sci': {'shirt': '#ffffff', 'hair': '#adb5bd', 'glasses': True, 'tie': '#3a86ff'}}
    for s_ in sc:
        for it in s_['items']:
            if 'from_' in it: it['from'] = it.pop('from_')
            if it.get('at', 1) is None: it.pop('at')
    return dict(format='long', mascots=mascots, music={'level': 0.09}, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/quakealert_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
