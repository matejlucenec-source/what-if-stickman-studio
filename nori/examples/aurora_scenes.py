"""Nori LONG (16:9): 'Northern lights: what really happens up there, and where can you see them?' (EN Get New Infos + SK Naučíme sa).
python3 examples/aurora_scenes.py en|sk
Trend: Google Trends US 'Northern Lights Forecast' (December 2026 week); solar maximum of cycle 25.
Sentences 0-83, EN and SK aligned 1:1 (F = fraction of a sentence's spoken span, so one generator fits both voices).
Sources: NOAA SWPC aurora tutorial (electrons down the field lines, oval round each magnetic pole, northern + southern mirror images,
Kp 0-9, Kp 8-9 reaches the northern US and Europe, best near midnight), SWPC viewing tips (dark sky, Kp 5+ = storm), SWPC CMEs (billions
of tons, fastest 15-18 h, slow ones days, DSCOVR at L1 15-60 min warning), NASA 'Auroras' (green oxygen ~100-200 km, red above ~200 km,
blue nitrogen, ISS ~400 km flies over and through auroras), CSA colours page, NASA/NOAA 15 Oct 2024 solar maximum, Wikipedia + NASA
Earth Observatory (10-11 May 2024 G5, Kp 9, strongest since 2003, phone cameras pick up colours, desaturated far from the poles),
noviny.sk 11 May 2024 (seen over almost all of Slovakia, red to purple), cc.cz / ČHMÚ (sunspot more than ten times larger than Earth),
The Conversation (rods vs cones, longer exposure, stacking).
No new props: the aurora curtains are 'beam' light cones pointing up (bright bottom edge fading upwards, wobble = sway), their lamp
bodies hidden behind 'hills' / 'sea'; red tops are beams pointing down from above the frame; the auroral oval is a 'draw' ellipse on a
'globe' with 'band'; magnetic field lines are 'draw' paths.
Frame 0: green/red/purple curtains over dark hills + PHONE > EYES + Nori recoils from a phone."""
import json, math, sys

NIGHT, NAVY, SPACEBG = '#05071a', '#14213d', '#070818'
GREEN, RED, PURPLE, GREY, PINK = '#3cff9e', '#ff4d6d', '#c77dff', '#b8c4cc', '#ff6fb5'
TR = {'PHONE > EYES': 'MOBIL > OČI', 'MAY 2024': 'MÁJ 2024', '1 NUMBER': '1 ČÍSLO', 'SOLAR WIND': 'SLNEČNÝ VIETOR',
      '150 000 000 KM': '150 000 000 KM', 'BILLIONS': 'MILIARDY', 'TONS': 'TON', '15-18 h': '15-18 h', 'DAYS': 'DNI',
      'SHIELD': 'ŠTÍT', 'AURORAL OVAL': 'OVÁL POLÁRNEJ ŽIARY', 'NORWAY': 'NÓRSKO', 'OPEN': 'OTVORENÉ', 'OXYGEN': 'KYSLÍK',
      '100-200 KM': '100-200 KM', '10 KM': '10 KM', 'PLANE': 'LIETADLO', '200+ KM': '200+ KM', 'NITROGEN': 'DUSÍK',
      '400 KM': '400 KM', 'ISS': 'ISS', 'MYTH OR FACT?': 'MÝTUS ALEBO FAKT?', 'FACT!': 'FAKT!', 'SUBSCRIBE': 'ODBERAŤ',
      'SLOVAKIA': 'SLOVENSKO', 'Kp INDEX': 'INDEX Kp', 'STORM': 'BÚRKA', '10-11 MAY 2024': '10.-11. MÁJ 2024',
      '20+ YEARS': '20+ ROKOV', 'WAIT, WHAT?': 'POČKAJ, ČO?', 'CONES': 'ČAPÍKY', 'COLOUR': 'FARBA', 'RODS': 'TYČINKY',
      'DARK': 'TMA', 'EYE': 'OKO', 'PHONE': 'MOBIL', 'WHERE?': 'KDE?', 'TRY IT YOURSELF': 'SKÚS TO SÁM', '1 500 000 KM': '1 500 000 KM',
      '15-60 min': '15-60 min', '11 YEARS': '11 ROKOV', 'SOLAR MAX': 'SLNEČNÉ MAXIMUM', 'NIGHT MODE': 'NOČNÝ REŽIM', 'LOW': 'NÍZKE'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/aurora_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.88, 'y': 0.98, 's': 0.16, **k})
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.98, 's': 0.14, 'talk': False, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, x=0.5, y=0.16, size=0.06, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    HUD = lambda v, lab='', x=0.5, y=0.1, **k: dict(type='hud', value=tr(v), label=tr(lab), x=min(x, 0.74), y=y, **{'size': 0.04, **k})
    TIMER = lambda **k: dict(type='timer', **{'x': 0.2, 'y': 0.35, 's': 0.16, **k})
    SPACE = lambda **k: dict(type='space', nebula='#3a0ca3', shooting=False, **k)
    SUN = lambda x, y, s, **k: dict(type='planet', kind='sun', x=x, y=y, s=s, spin=0.2, **k)
    GLOBE = lambda x, y, s, **k: dict(type='globe', x=x, y=y, s=s, **{'spin': 0.05, 'band': [64, 78], 'band_color': GREEN, **k})
    def OVAL(x, y, s, south=False, **k):   # the auroral oval: a glowing ellipse round the magnetic pole of a globe at (x, y), size s
        cy = y + (1 if south else -1) * 0.94 * s * 0.5 * 16 / 9
        return dict(type='draw', kind='circle', pts=[[x, cy], [0.17 * s, 0.05 * s]], color=GREEN, width=0.006, **{'dur': 0.6, **k})
    def FIELD(x, y, s, **k):   # magnetic field lines round a globe: curves from the north pole to the south pole
        ry = s * 0.5 * 16 / 9
        return [dict(type='draw', kind='path', pts=[[x, y - ry * 0.98], [x, y + ry * 0.98]], bend=b, color='#80ffdb', width=0.004, **{'dur': 0.8, **k})
                for b in (0.55, 0.95, -0.55, -0.95)]
    WIND = lambda x, y, ang=0, ln=0.55, **k: dict(type='beam', x=x, y=y, angle=ang, len=ln, spread=k.pop('spread', 9), color=k.pop('color', '#ffd166'), body='#ffd166', **k)
    NSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'top': '#020314', 'mid': '#0b1a3a', 'bottom': '#14364a', 'sun': False,
                                                                                'stars': True, 'horizon': 0.86, 'ground': '#0d1b2a', **k})
    DSKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.8, 'sun_x': 0.62, 'sun_y': 0.14, 'sun_r': 0.04, 'ground': '#52b788', **k})

    def AUR(x0=0.04, x1=0.96, base=0.76, n=11, green=GREEN, red=RED, purple=PURPLE, ln=0.55, top=True, seed=0, **k):
        """An aurora curtain: many thin green light cones rising from a bright bottom edge at y = base (their lamp bodies sit below the
        crest of HILLS / sea drawn after this), red glow falling from above the frame, purple fringe on the bottom edge. Sways (wobble)."""
        out = []
        if top and red:
            m = max(4, n // 2)
            out += [dict(type='beam', x=x0 + (x1 - x0) * (i + 0.5) / m, y=-0.1, angle=90 + ((i + seed) % 3 - 1) * 4, len=0.4, spread=24, color=red, body=red, float=False,
                         wobble=3, wobble_hz=0.5 + 0.13 * ((i + seed) % 3), **k) for i in range(m)]
        if green:
            g = int(n * 2.4)
            out += [dict(type='beam', x=x0 + (x1 - x0) * (i + 0.5) / g, y=base + 0.03 * math.sin(i * 0.9 + seed), angle=-90 + ((i * 7 + seed) % 5 - 2) * 2.0,
                         len=ln * (0.75 + 0.5 * (((i + seed) * 5) % 4) / 3), spread=3.5, color=green, body='#0d1b2a', float=False,
                         wobble=3, wobble_hz=0.5 + 0.09 * ((i + seed) % 5), **k) for i in range(g)]
        if purple:
            out += [dict(type='beam', x=x0 + (x1 - x0) * (i + 0.5) / max(2, n // 2), y=base, angle=-90, len=0.16, spread=20, color=purple, body='#0d1b2a',
                         float=False, wobble=3, wobble_hz=0.9, **k) for i in range(max(2, n // 2))]
        return out
    HILLS = lambda y=0.66, **k: dict(type='hills', y=y, **{'color': '#1b263b', 'color2': '#0d1b2a', **k})
    SNOW = lambda y=0.66, **k: dict(type='hills', y=y, **{'color': '#e9f5f9', 'color2': '#bcd4e6', **k})
    PINES = lambda xs, y=0.7, s=0.1, **k: [dict(type='tree', kind='pine', x=x_, y=y, s=s, **{'color': '#1b4332', **k}) for x_ in xs]
    def NIGHTLAND(base=None, hills_y=0.66, aur=None, snow=False, **k):
        a = aur if aur is not None else {}
        return [NSKY(**k), *AUR(base=hills_y + 0.1 if base is None else base, **a), (SNOW if snow else HILLS)(y=hills_y)]
    sc = []
    def add(at, items, bg=NIGHT, **k):
        # render.py staggers items without 'at' by 0.12 s each; a curtain has ~40 beams, so time them here: beams fade in together,
        # every other item keeps its own 0.12 s stagger counted without the beams (otherwise the hills would land seconds late)
        if at is not None:
            nb = 0
            for it in items:
                if it.get('at') is not None or it.get('instant'): continue
                if it['type'] == 'beam': it['at'] = {'sent': at['sent'], 'plus': round(at.get('plus', 0) + 0.15, 3)}
                else: it['at'] = {'sent': at['sent'], 'plus': round(at.get('plus', 0) + 0.15 + 0.12 * nb, 3)}; nb += 1
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, **k))
    X = 'cut'

    # ---- 0-3 HOOK: your phone sees more; Slovakia in May 2024; open loop (the number)
    add(None, [NSKY(instant=True), *AUR(instant=True), HILLS(instant=True), *PINES([0.08, 0.16, 0.66], instant=True),
               PU('PHONE > EYES', 0.4, 0.16, 0.07, instant=True, box='#e63946', color='#ffffff', rot=-4),
               E('📱', 0.7, 0.62, 0.08, instant=True, wobble=12, wobble_hz=5, sound='whoosh'),
               M(pose='up', expr='wow', instant=True, sound='record_scratch', xs=[(None, 0.92), (F(0, 0.4), 0.88)])], zoom=0.05)
    add(S(1), [*NIGHTLAND(aur={'green': None}), *[dict(type='building', kind='house', x=0.66 + 0.1 * i, y=0.84, s=0.1, color=c) for i, c in enumerate(['#5a189a', '#3c096c', '#7b2cbf'])],
               dict(type='signpost', x=0.14, y=0.86, s=0.14, text=tr('SLOVAKIA'), color='#3a86ff', text_color='#ffffff', at=F(1, 0.1), sound='pop'),
               P('p1', 0.4, pose='show', expr='wow'), P('p2', 0.58, pose='up', expr='grin', flip=True), E('📱', 0.47, 0.68, 0.05, at=F(1, 0.3), sound='pop'),
               PU('MAY 2024', 0.5, 0.14, 0.055, at=F(1, 0.05))], transition='whip', cam={'x': [(S(1), -0.04), (F(1, 1.0), 0.04)]})
    add(S(2), [*NIGHTLAND(aur={'seed': 2}), *PINES([0.1, 0.22]), M(x=0.62, s=0.22, pose=[(S(2), 'wave'), (F(2, 0.3), 'talk')], expr='grin')], transition='zoom',
        cam={'z': [(S(2), 1.0), (F(2, 1.0), 1.08)]})
    add(S(3), [dict(type='room', kind='classroom'), PU('1 NUMBER', 0.4, 0.3, 0.07, at=F(3, 0.2)), M(x=0.72, s=0.22, pose='think', expr='smug'),
               E('🤫', 0.86, 0.26, 0.07, at=F(3, 0.6), sound='pop')], transition='wipe', cam={'z': [(S(3), 1.0), (F(3, 1.0), 1.15)]})

    # ---- 4-10 it starts on the Sun: solar wind, CMEs, travel time
    add(S(4), [*NIGHTLAND(aur={'seed': 1}), M(x=0.5, s=0.22, pose='nono', expr='smug', sound='record_scratch')], transition='whip')
    add(S(5), [SPACE(), SUN(0.42, 0.5, 0.5, sound='whoosh'), HUD('150 000 000 KM', '', 0.74, 0.12, at=F(5, 0.5))], bg=SPACEBG, transition='zoom',
        cam={'z': [(S(5), 0.8), (F(5, 1.0), 1.1)]})
    add(S(6), [SPACE(), WIND(0.12, 0.5, 0, 0.9, spread=12), SUN(0.12, 0.5, 0.34), *[E('✨', 0.45 + 0.18 * i, 0.5 + 0.06 * (-1) ** i, 0.04, xs=[(S(6), 0.3 + 0.18 * i), (F(6, 1.0), 0.55 + 0.18 * i)]) for i in range(2)],
               PU('SOLAR WIND', 0.62, 0.18, 0.06, at=F(6, 0.65))], bg=SPACEBG, transition='whip')
    add(S(7), [SPACE(), SUN(0.4, 0.5, 0.44), dict(type='boom', x=0.58, y=0.38, s=0.16, at=F(7, 0.55), sound='boing'), M(pose='up', expr='wow')], bg=SPACEBG, transition=X,
        cam={'z': [(S(7), 1.0), (F(7, 1.0), 1.15)]})
    add(S(8), [SPACE(), SUN(0.14, 0.5, 0.34), dict(type='boom', x=0.28, y=0.45, s=0.12, sound='thud'),
               dict(type='cloud', kind='puff', x=0.3, y=0.48, s=0.22, color='#ffb703', xs=[(S(8), 0.3), (F(8, 1.0), 0.58)]),
               HUD('BILLIONS', 'TONS', 0.7, 0.14, at=F(8, 0.3))], bg=SPACEBG, transition='whip')
    add(S(9), [SPACE(), SUN(0.08, 0.5, 0.22), GLOBE(0.86, 0.5, 0.14, band=None),
               dict(type='cloud', kind='puff', x=0.2, y=0.5, s=0.12, color='#ffb703', xs=[(S(9), 0.2), (F(9, 0.9), 0.74)], sound='whoosh'),
               TIMER(x=0.5, y=0.2, s=0.12, label='15-18 h', kf={'run': [(S(9), 0), (F(9, 0.9), 1)]}, sound='tick')], bg=SPACEBG, transition=X)
    add(S(10), [SPACE(), SUN(0.08, 0.5, 0.22), GLOBE(0.86, 0.5, 0.14, band=None),
                dict(type='cloud', kind='puff', x=0.2, y=0.5, s=0.12, color='#ffb703', xs=[(S(10), 0.2), (F(10, 1.0), 0.34)]),
                E('🐢', 0.3, 0.68, 0.07, xs=[(S(10), 0.22), (F(10, 1.0), 0.32)]), TIMER(x=0.5, y=0.2, s=0.12, label=tr('DAYS'), turns=3, kf={'run': [(S(10), 0), (F(10, 1.0), 1)]})],
        bg=SPACEBG, transition=X)

    # ---- 11-18 the magnetic shield, field lines, the auroral oval
    add(S(11), [SPACE(), GLOBE(0.45, 0.52, 0.32, band=None), *FIELD(0.45, 0.52, 0.32, at=F(11, 0.4)), PU('SHIELD', 0.45, 0.12, 0.06, at=F(11, 0.6), box='#80ffdb'),
                M(pose='point', look=-1, expr='grin')], bg=SPACEBG, transition='zoom')
    add(S(12), [DSKY(), dict(type='hills', y=0.74, color='#74c69d', color2='#40916c'), E('🧭', 0.42, 0.45, 0.14, wobble=14, wobble_hz=2, sound='pop'),
                dict(type='draw', kind='arrow', pts=[[0.42, 0.3], [0.42, 0.12]], color='#e63946', at=F(12, 0.6), dur=0.4), M(x=0.7, s=0.2, pose='show', expr='happy')],
        bg='#8ecae6', transition='whip')
    add(S(13), [SPACE(), WIND(0.0, 0.5, 0, 0.62, spread=10), GLOBE(0.6, 0.5, 0.26, band=None),
                dict(type='draw', kind='arrow', pts=[[0.2, 0.36], [0.92, 0.2]], bend=-0.18, color='#ffd166', at=F(13, 0.25), dur=0.8),
                dict(type='draw', kind='arrow', pts=[[0.2, 0.64], [0.92, 0.74]], bend=0.18, color='#ffd166', at=F(13, 0.35), dur=0.8, sound='whoosh_soft')],
        bg=SPACEBG, transition=X)
    add(S(14), [SPACE(), WIND(0.0, 0.5, 0, 0.5, spread=10), GLOBE(0.34, 0.5, 0.24, band=None), *FIELD(0.34, 0.5, 0.24, dur=0.01),
                *[dict(type='draw', kind='path', pts=[[0.4, 0.5 + d], [0.62, 0.5 + d * 0.8], [0.95, 0.5 + d * 0.4]], color='#80ffdb', width=0.004, at=F(14, 0.2 + 0.1 * j), dur=1.2)
                  for j, d in enumerate((-0.2, -0.1, 0.1, 0.2))],
                M(pose='blow', expr='happy', sound='boing')], bg=SPACEBG, transition=X, cam={'x': [(S(14), 0.0), (F(14, 1.0), 0.05)]})
    add(S(15), [SPACE(), GLOBE(0.45, 0.52, 0.34, band=None), *FIELD(0.45, 0.52, 0.34, dur=0.01),
                E('⚡', 0.62, 0.3, 0.05, xs=[(S(15), 0.7), (F(15, 0.8), 0.47)], ys=[(S(15), 0.0), (F(15, 0.8), -0.06)], sound='whoosh'),
                E('⚡', 0.62, 0.74, 0.05, xs=[(S(15), 0.7), (F(15, 0.8), 0.47)], ys=[(S(15), 0.0), (F(15, 0.8), 0.06)])], bg=SPACEBG, transition='whip')
    add(S(16), [SPACE(), GLOBE(0.45, 0.52, 0.36, band=[64, 78], band2=[-78, -64]), OVAL(0.45, 0.52, 0.36, at=F(16, 0.55)), OVAL(0.45, 0.52, 0.36, south=True, at=F(16, 0.7)),
                M(pose='point', look=-1, expr='happy')], bg=SPACEBG, transition=X)
    add(S(17), [SPACE(), GLOBE(0.5, 0.7, 0.44), OVAL(0.5, 0.7, 0.44), PU('AURORAL OVAL', 0.5, 0.11, 0.055 if lang == 'en' else 0.045, at=F(17, 0.4), box=GREEN)], bg=SPACEBG, transition='zoom',
        cam={'z': [(S(17), 1.0), (F(17, 1.0), 1.08)]})
    add(S(18), [*NIGHTLAND(snow=True, aur={'seed': 3}), *PINES([0.1, 0.2, 0.74], y=0.72), dict(type='signpost', x=0.3, y=0.82, s=0.14, text=tr('NORWAY'), color='#e63946', text_color='#ffffff', at=F(18, 0.3), sound='pop'),
                M(pose='cheer', expr='grin', x=0.88)], transition='whip', cam={'x': [(S(18), -0.05), (F(18, 1.0), 0.05)]})

    # ---- 19-32 where the light comes from: collisions, colours, heights
    add(S(19), [dict(type='room', kind='lab'), M(x=0.5, s=0.22, pose='think', expr='think'), E('❓', 0.5, 0.2, 0.09, at=F(19, 0.5), wobble=10, wobble_hz=3, sound='boing')], transition='zoom')
    ATOM = lambda x, y, w=0.14, **k: dict(type='shape', shape='circle', x=x, y=y, w=w, color='#4cc9f0', **k)
    ELEC = lambda **k: dict(type='shape', shape='circle', w=0.03, color='#ffd60a', **k)
    add(S(20), [NSKY(horizon=0.95), ATOM(0.5, 0.5), ATOM(0.75, 0.3, 0.1), ELEC(x=0.1, y=0.2, xs=[(S(20), 0.1), (F(20, 0.7), 0.44)], ys=[(S(20), 0.0), (F(20, 0.7), 0.28)], sound='whoosh'),
                dict(type='boom', x=0.47, y=0.45, s=0.1, at=F(20, 0.7), sound='thud')], transition='whip')
    add(S(21), [NSKY(horizon=0.95), ATOM(0.45, 0.48, 0.16, wobble=10, wobble_hz=14), E('⚡', 0.45, 0.48, 0.06, at=F(21, 0.3), sound='ding'), M(pose='point', look=-1, expr='happy')], transition=X,
        cam={'z': [(S(21), 1.0), (F(21, 1.0), 1.3)], 'x': [(S(21), 0.0), (F(21, 1.0), -0.03)]})
    add(S(22), [NSKY(horizon=0.95), ATOM(0.45, 0.48, 0.16), dict(type='shape', shape='circle', x=0.45, y=0.48, w=0.32, color=GREEN, at=F(22, 0.6), out=F(22, 0.9), anim='bounce', sound='ding'),
                ATOM(0.45, 0.48, 0.16, at=F(22, 0.6)), M(pose='present', look=-1, expr='grin')], transition=X)
    add(S(23), [*NIGHTLAND(aur={'seed': 4, 'n': 14}), *PINES([0.12, 0.84])], transition='zoom', sparkles=True, cam={'z': [(S(23), 1.2), (F(23, 1.0), 1.0)]})
    add(S(24), [NSKY(), dict(type='city', y=0.86, rows=2, color='#240046'), dict(type='text', text=tr('OPEN'), x=0.4, y=0.36, size=0.1 if lang == 'en' else 0.075, color=PINK, outline='#ffffff',
                                                                                         wobble=2, wobble_hz=20, at=F(24, 0.1), sound='ding'),
                M(x=0.82, s=0.2, pose='point', look=-1, expr='grin')], transition='whip')
    add(S(25), [*NIGHTLAND(aur={'seed': 5}), M(x=0.88, s=0.17, pose='present', look=-1, expr='happy')], transition='wipe')
    add(S(26), [*NIGHTLAND(aur={'red': None, 'purple': None, 'seed': 6}, hills_y=0.7), HUD('100-200 KM', 'OXYGEN', 0.36, 0.12, at=F(26, 0.3), color=GREEN),
                M(pose='point', look=-1, expr='grin')], transition='whip')
    add(S(27), [*NIGHTLAND(aur={'red': None, 'purple': None, 'seed': 6, 'ln': 0.45}, hills_y=0.6), dict(type='airliner', x=0.42, y=0.76, s=0.12, kf={'trail': [(S(27), 1)]},
                                                                                                                   xs=[(S(27), 0.3), (F(27, 1.0), 0.6)], sound='whoosh_soft'),
                HUD('10 KM', 'PLANE', 0.74, 0.56, at=F(27, 0.4))], transition=X, cam={'z': [(S(27), 1.25), (F(27, 1.0), 0.95)], 'y': [(S(27), 0.08), (F(27, 1.0), 0.0)]})
    add(S(28), [*NIGHTLAND(aur={'purple': None, 'seed': 7}), HUD('200+ KM', 'OXYGEN', 0.5, 0.12, at=F(28, 0.4), color=RED)], transition='whip',
        cam={'y': [(S(28), 0.0), (F(28, 1.0), -0.06)], 'z': [(S(28), 1.0), (F(28, 1.0), 1.12)]})
    add(S(29), [*NIGHTLAND(aur={'seed': 8, 'purple': PURPLE}), dict(type='draw', kind='underline', pts=[[0.15, 0.64], [0.85, 0.64]], color=PURPLE, width=0.01, at=F(29, 0.5), dur=0.6),
                HUD('NITROGEN', '', 0.5, 0.12, at=F(29, 0.2), color=PURPLE)], transition=X)
    add(S(30), [SPACE(), GLOBE(0.5, 1.25, 1.3, band=[55, 80]), dict(type='station', x=0.5, y=0.3, s=0.36, xs=[(S(30), 0.3), (F(30, 1.0), 0.55)], kf={'glow': [(S(30), 1)]}),
                HUD('400 KM', 'ISS', 0.72, 0.1, at=F(30, 0.5))], bg=SPACEBG, transition='zoom')
    add(S(31), [SPACE(), GLOBE(0.5, 1.25, 1.3, band=[55, 80]), dict(type='cloud', kind='veil', x=0.5, y=0.48, s=0.9, color=GREEN, alpha=0.5),
                dict(type='station', x=0.5, y=0.44, s=0.3, xs=[(S(31), 0.1), (F(31, 1.0), 0.8)], kf={'glow': [(S(31), 1)]}, sound='whoosh'),
                M(pose='cheer', expr='wow', x=0.91, s=0.12)], bg=SPACEBG, transition=X)
    add(S(32), [SPACE(), WIND(0.08, 0.5, 0, 0.5, at=F(32, 0.1)), SUN(0.08, 0.5, 0.24), GLOBE(0.6, 0.5, 0.3, band=None, at=F(32, 0.05)),
                *FIELD(0.6, 0.5, 0.3, at=F(32, 0.35)), OVAL(0.6, 0.5, 0.3, at=F(32, 0.7), sound='ding'), M(pose='hips', expr='smug', x=0.9, s=0.13)], bg=SPACEBG, transition='whip')

    # ---- 33-38 Myth or Fact: northern and southern lights at the same time? Fact
    add(S(33), [PU('MYTH OR FACT?', 0.42, 0.3, 0.07 if lang == 'en' else 0.055, rot=-4), M(x=0.84, s=0.18, pose='cheer', expr='grin')], bg='#ff006e', pattern='rays', transition='zoom')
    add(S(34), [SPACE(), GLOBE(0.4, 0.52, 0.34, band=[64, 78]), OVAL(0.4, 0.52, 0.34), E('❓', 0.4, 0.9, 0.06, at=F(34, 0.6), wobble=10, wobble_hz=3, sound='boing'),
                M(pose='think', expr='think')], bg=SPACEBG, transition=X)
    add(S(35), [SPACE(), GLOBE(0.4, 0.52, 0.34, band=[64, 78]), OVAL(0.4, 0.52, 0.34, dur=0.01), M(pose='think', expr='smug'),
                *[E(e, 0.72, 0.5, 0.12, at=F(35, 1.0, 0.25 + 1.1 * i), out=F(35, 1.0, 1.25 + 1.1 * i), anim='bounce', sound='tap') for i, e in enumerate(['3️⃣', '2️⃣', '1️⃣'])]],
        bg=SPACEBG, transition=X)
    add(S(36), [SPACE(), GLOBE(0.4, 0.52, 0.34, band=[64, 78], band2=[-78, -64]), OVAL(0.4, 0.52, 0.34, dur=0.01), OVAL(0.4, 0.52, 0.34, south=True, at=F(36, 0.3), sound='ding'),
                PU('FACT!', 0.72, 0.3, 0.09, box='#2dc653', color='#ffffff', rot=-4)], bg=SPACEBG, transition='zoom')
    add(S(37), [SPACE(), GLOBE(0.4, 0.52, 0.34, band=[64, 78], band2=[-78, -64]), OVAL(0.4, 0.52, 0.34, dur=0.01), OVAL(0.4, 0.52, 0.34, south=True, dur=0.01),
                dict(type='draw', kind='arrow', pts=[[0.6, 0.2], [0.6, 0.84]], bend=-0.25, color='#ffffff', at=F(37, 0.3), dur=0.7), M(pose='point', look=-1, expr='happy')],
        bg=SPACEBG, transition=X)
    add(S(38), [NSKY(horizon=0.68), *AUR(base=0.8, seed=9), dict(type='sea', y=0.68, color='#023e8a'), E('🐧', 0.2, 0.74, 0.08, at=F(38, 0.5), anim='bounce', sound='boing'),
                M(pose='shrug', expr='happy')], transition='whip')

    # ---- 39-40 subscribe ask (~47 % in)
    add(S(39), [dict(type='subbutton', x=0.42, y=0.42, s=0.42, text=tr('SUBSCRIBE'), kf={'press': [(F(39, 0.8), 0), (F(39, 0.9), 1)], 'bell': [(F(39, 0.9), 0), (F(39, 1.0), 1)]}),
                M(x=0.84, s=0.2, pose='point', look=-1, expr='grin')], bg='#e63946', pattern='rays', transition='whip')
    add(S(40), [dict(type='subbutton', x=0.42, y=0.42, s=0.42, text=tr('SUBSCRIBE'), press=1, bell=1), E('🌌', 0.2, 0.22, 0.08, at=F(40, 0.4), anim='bounce', sound='pop'),
                M(x=0.84, s=0.2, pose='hips', expr='happy')], bg='#e63946', transition=X)

    # ---- 41-47 the oval stretches south: the Kp index
    add(S(41), [SPACE(), GLOBE(0.4, 0.52, 0.34, band=[64, 78]), dict(type='draw', kind='circle', pts=[[0.44, 0.34], [0.025, 0.02]], color='#3a86ff', at=F(41, 0.5), dur=0.5),
                E('❓', 0.52, 0.3, 0.06, at=F(41, 0.6), wobble=10, wobble_hz=3, sound='boing'), M(pose='shrug', expr='think')], bg=SPACEBG, transition='wipe')
    add(S(42), [SPACE(), GLOBE(0.45, 0.52, 0.4, band=[64, 78]), M(pose='point', look=-1, expr='happy')], bg=SPACEBG, transition=X)
    add(F(42, 0.5), [SPACE(), GLOBE(0.45, 0.52, 0.4, band=[46, 78]), dict(type='draw', kind='arrow', pts=[[0.72, 0.22], [0.72, 0.42]], color=GREEN, dur=0.4, sound='whoosh'),
                     M(pose='up', expr='wow')], bg=SPACEBG, transition=X)
    add(S(43), [M(x=0.74, s=0.24, pose='present', look=-1, expr='grin'), PU('Kp INDEX', 0.36, 0.34, 0.075, at=F(43, 0.6), box=GREEN)], bg='#3a0ca3', pattern='rays', transition='zoom')
    KPC = ['#2dc653', '#2dc653', '#2dc653', '#80b918', '#ffd60a', '#ffbe0b', '#fb8500', '#f3722c', '#e63946', '#9d0208']
    add(S(44), [dict(type='bars', x=0.42, y=0.66, w=0.62, h=0.42, values=[i + 1 for i in range(10)], labels=[str(i) for i in range(10)], fmt=' ', colors=KPC),
                E('😴', 0.14, 0.28, 0.06, at=F(44, 0.4)), E('🌪️', 0.7, 0.14, 0.07, at=F(44, 0.75), sound='boing'), M(pose='point', look=-1, expr='happy')], bg='#264653', transition='whip')
    add(S(45), [SPACE(), GLOBE(0.45, 0.52, 0.4, band=[64, 78]), M(pose='point', look=-1, expr='grin')], bg=SPACEBG, transition=X)
    add(F(45, 0.45), [SPACE(), GLOBE(0.45, 0.52, 0.4, band=[50, 78]), dict(type='draw', kind='arrow', pts=[[0.72, 0.2], [0.72, 0.38]], color=GREEN, dur=0.4, sound='whoosh'),
                      M(pose='point', look=-1, expr='wow')], bg=SPACEBG, transition=X)
    add(S(46), [dict(type='scope', x=0.4, y=0.45, s=0.42, kf={'amp': [(S(46), 0.2), (F(46, 0.6), 1.0)]}, color='#e63946'), HUD('Kp 5+', 'STORM', 0.4, 0.12, at=F(46, 0.4), color='#e63946'),
                M(x=0.82, s=0.18, pose='up', expr='wow')], bg='#1d3557', transition='zoom')
    add(S(47), [SPACE(), GLOBE(0.4, 0.52, 0.4, band=[40, 78]), HUD('Kp 8-9', '', 0.72, 0.12, color='#e63946'), E('🇺🇸', 0.26, 0.3, 0.06, at=F(47, 0.45), sound='pop'),
                E('🇪🇺', 0.55, 0.3, 0.06, at=F(47, 0.7), sound='pop')], bg=SPACEBG, transition='whip', cam={'z': [(S(47), 1.0), (F(47, 1.0), 1.1)]})

    # ---- 48-54 May 2024 over Slovakia; why red
    add(S(48), [SPACE(), SUN(0.3, 0.55, 0.36), PU('10-11 MAY 2024', 0.62, 0.2, 0.06, at=F(48, 0.5), box='#e63946', color='#ffffff'), M(pose='point', look=-1, expr='grin')],
        bg=SPACEBG, transition='zoom')
    add(S(49), [SPACE(), SUN(0.38, 0.5, 0.56), *[dict(type='shape', shape='circle', x=x_, y=y_, w=w_, color='#6a040f') for x_, y_, w_ in ((0.42, 0.44, 0.05), (0.46, 0.48, 0.03), (0.39, 0.5, 0.025))],
                dict(type='draw', kind='circle', pts=[[0.43, 0.47], [0.07, 0.09]], color='#ffffff', at=F(49, 0.15), dur=0.5),
                dict(type='planet', kind='earth', x=0.78, y=0.3, s=0.03, spin=1, at=F(49, 0.3), sound='pop'),
                dict(type='boom', x=0.58, y=0.36, s=0.14, at=F(49, 0.7), sound='thud'),
                dict(type='cloud', kind='puff', x=0.62, y=0.6, s=0.16, color='#ffb703', at=F(49, 0.75), xs=[(F(49, 0.75), 0.62), (F(49, 1.0), 0.95)])], bg=SPACEBG, transition='whip')
    add(S(50), [dict(type='counter', x=0.42, y=0.36, to=9, prefix='Kp ', dur=1.4, size=0.16, color='#ffffff', box='#e63946', sound='tick'),
                PU('20+ YEARS', 0.42, 0.64, 0.06, at=F(50, 0.6)), M(pose='up', expr='wow')], bg='#9d0208', pattern='rays', transition='zoom')
    add(S(51), [SPACE(), GLOBE(0.4, 0.52, 0.42, band=[40, 78]), E('🇺🇸', 0.22, 0.28, 0.06, at=F(51, 0.1), sound='pop'), E('🇸🇰', 0.6, 0.26, 0.07, at=F(51, 0.7), anim='bounce', sound='boing'),
                M(pose='cheer', expr='grin')], bg=SPACEBG, transition='whip')
    add(S(52), [*NIGHTLAND(aur={'green': None, 'seed': 10}), *[dict(type='building', kind='house', x=0.14 + 0.1 * i, y=0.84, s=0.1, color=c) for i, c in enumerate(['#5a189a', '#3c096c', '#7b2cbf'])], *PINES([0.06, 0.9]),
                P('p1', 0.36, pose='show', expr='wow'), P('p3', 0.56, pose='point', expr='grin', flip=True)], transition='wipe', cam={'z': [(S(52), 1.0), (F(52, 1.0), 1.08)]})
    add(S(53), [*NIGHTLAND(aur={'green': None, 'seed': 11}), M(x=0.5, s=0.22, pose='think', expr='think'), E('❓', 0.62, 0.3, 0.07, at=F(53, 0.3), wobble=10, wobble_hz=3, sound='boing')],
        transition=X)
    add(S(54), [NSKY(horizon=0.9), *AUR(x0=0.02, x1=0.36, base=0.74, n=6, seed=12), dict(type='hills', y=0.62, color='#1b263b', color2='#0d1b2a'),
                P('p1', 0.84, s=0.1, pose='point', expr='wow', flip=True),
                dict(type='draw', kind='arrow', pts=[[0.8, 0.78], [0.2, 0.3]], bend=0.12, color='#ffffff', at=F(54, 0.3), dur=0.8),
                dict(type='draw', kind='circle', pts=[[0.18, 0.28], [0.13, 0.12]], color=RED, at=F(54, 0.7), dur=0.5, sound='ding')], transition='whip')

    # ---- 55-62 Wait, what? why the phone sees more
    add(S(55), [PU('WAIT, WHAT?', 0.42, 0.3, 0.08, box='#ffbe0b'), E('📱', 0.42, 0.62, 0.12, at=F(55, 0.4), anim='bounce', sound='boing'), M(x=0.84, s=0.2, pose='cheer', expr='grin')],
        bg='#7209b7', pattern='rays', transition='zoom')
    add(S(56), [dict(type='room', kind='lab'), E('👁️', 0.36, 0.45, 0.2, wobble=6, wobble_hz=2), HUD('CONES', 'COLOUR', 0.7, 0.3, at=F(56, 0.45), color=PINK),
                M(x=0.88, s=0.15, pose='point', look=-1, expr='happy')], transition='whip')
    add(S(57), [dict(type='room', kind='lab'), E('👁️', 0.36, 0.45, 0.2, wobble=6, wobble_hz=2), HUD('CONES', 'COLOUR', 0.7, 0.3, color=PINK), HUD('RODS', 'DARK', 0.7, 0.45, at=F(57, 0.1), color='#adb5bd'),
                E('🌙', 0.16, 0.2, 0.07, at=F(57, 0.3))], transition=X)
    add(S(58), [*NIGHTLAND(aur={'green': GREY, 'red': None, 'purple': None, 'seed': 13}), M(pose='shrug', expr='sad', x=0.86, s=0.16)], transition='wipe')
    add(S(59), [*NIGHTLAND(aur={'seed': 13}), E('📱', 0.7, 0.62, 0.08, anim='bounce', sound='pop'), M(pose='hips', expr='smug', x=0.88, s=0.15)], transition='whip')
    add(S(60), [dict(type='room', kind='office', wall='#264653'), TIMER(x=0.18, y=0.3, s=0.14, label='3 s', kf={'run': [(S(60), 0), (F(60, 0.6), 1)]}, sound='tick'),
                *[dict(type='shape', shape='rect', x=0.5, y=0.48, w=0.22, h=0.13, r=0.01, color=c, xs=[(S(60), x0), (F(60, 0.5 + 0.12 * i), 0.5)], ys=[(S(60), -0.2 + 0.1 * i), (F(60, 0.5 + 0.12 * i), -0.01 * i)])
                  for i, (c, x0) in enumerate((('#1b4332', 0.2), ('#2d6a4f', 0.5), ('#40916c', 0.8)))],
                PU('NIGHT MODE', 0.5, 0.82, 0.05, at=F(60, 0.85), box='#ffd60a')], transition='zoom')
    add(S(61), [dict(type='bars', x=0.42, y=0.66, w=0.36, h=0.42, values=[1, 8], labels=[tr('EYE'), tr('PHONE')], fmt=' ', colors=['#adb5bd', GREEN]),
                M(pose='point', look=-1, expr='wow')], bg='#264653', transition='whip')
    add(S(62), [NSKY(), *AUR(x0=0.0, x1=0.48, n=6, base=0.76, green=GREY, red=None, purple=None, seed=14), *AUR(x0=0.52, x1=1.0, n=6, base=0.76, green=GREEN, red=PINK, seed=14), HILLS(),
                dict(type='shape', shape='rect', x=0.5, y=0.5, w=0.008, h=0.62, r=0, color='#ffffff'),
                E('👀', 0.24, 0.8, 0.07, at=F(62, 0.2), sound='pop'), E('📱', 0.74, 0.8, 0.07, at=F(62, 0.6), anim='bounce', sound='boing')], transition=X)

    # ---- 63-73 where to see it + the plan for home
    add(S(63), [SPACE(), GLOBE(0.4, 0.52, 0.36, band=[64, 78]), PU('WHERE?', 0.74, 0.3, 0.08, at=F(63, 0.3)), M(pose='present', look=-1, expr='grin')], bg=SPACEBG, transition='zoom')
    add(S(64), [*NIGHTLAND(snow=True, aur={'seed': 15}), *PINES([0.62, 0.7, 0.92], y=0.72),
                dict(type='signpost', x=0.22, y=0.82, s=0.14, text=tr('NORWAY'), color='#e63946', text_color='#ffffff', sound='pop'), M(pose='point', look=-1, expr='happy')], transition='whip')
    add(F(64, 0.5), [SPACE(), GLOBE(0.45, 0.6, 0.5), OVAL(0.45, 0.6, 0.5), E('✈️', 0.7, 0.22, 0.07, xs=[(F(64, 0.5), 0.8), (F(64, 1.0), 0.6)])], bg=SPACEBG, transition='wipe',
        cam={'z': [(F(64, 0.5), 1.0), (F(64, 1.0), 1.2)], 'y': [(F(64, 0.5), 0.0), (F(64, 1.0), 0.06)]})
    add(S(65), [*NIGHTLAND(snow=True, aur={'seed': 16, 'n': 13}), *PINES([0.08, 0.18, 0.86], y=0.72), HUD('Kp 2-3', 'LOW', 0.3, 0.12, at=F(65, 0.7)),
                M(pose='cheer', expr='grin')], transition=X, cam={'z': [(S(65), 1.0), (F(65, 1.0), 1.1)]})
    add(S(66), [DSKY(warm=0.8), dict(type='building', kind='house', x=0.3, y=0.8, s=0.26, color='#ffd6a5'), PU('TRY IT YOURSELF', 0.5, 0.18, 0.055, at=F(66, 0.6)),
                M(x=0.7, s=0.2, pose=[(S(66), 'nono'), (F(66, 0.4), 'wave')], expr='grin')], bg='#f72585', transition='whip')
    BADGE = lambda n, **k: dict(type='burst', x=0.12, y=0.2, s=0.14, text=str(n), size=0.07, color='#ffd60a', **k)
    add(S(67), [dict(type='room', kind='bedroom', wall='#3a0ca3'), BADGE(1, sound='pop'),
                dict(type='bars', x=0.48, y=0.66, w=0.42, h=0.34, values=[2, 3, 5, 7, 4], labels=['18h', '21h', '0h', '3h', '6h'], fmt=' ', colors=['#2dc653', '#80b918', '#ffbe0b', '#e63946', '#ffd60a'], at=F(67, 0.3)),
                M(x=0.86, s=0.17, pose='point', look=-1, expr='happy')], transition='zoom')
    add(S(68), [dict(type='room', kind='bedroom', wall='#3a0ca3'), BADGE(1),
                dict(type='bars', x=0.48, y=0.66, w=0.42, h=0.34, values=[2, 3, 5, 7, 4], labels=['18h', '21h', '0h', '3h', '6h'], fmt=' ', colors=['#2dc653', '#80b918', '#ffbe0b', '#e63946', '#ffd60a']),
                dict(type='draw', kind='circle', pts=[[0.56, 0.42], [0.05, 0.12]], color='#ffffff', at=F(68, 0.2), dur=0.5), HUD('Kp 7+', '', 0.48, 0.12, at=F(68, 0.3), color='#e63946'),
                M(x=0.86, s=0.17, pose='cheer', expr='grin')], transition=X)
    add(S(69), [NSKY(), *AUR(x0=0.5, x1=0.98, n=7, base=0.8, seed=17), dict(type='city', y=0.86, rows=2, color='#3c096c', x=0.2), HILLS(y=0.7),
                dict(type='shape', shape='rect', x=0.2, y=0.5, w=0.42, h=0.7, r=0, color='#ffd166', anim='fade', out=F(69, 0.15)),
                BADGE(2, sound='pop'), M(s=0.15, pose='point', expr='grin', xs=[(S(69), 0.3), (F(69, 0.6), 0.6)], look=1),
                dict(type='draw', kind='arrow', pts=[[0.66, 0.52], [0.86, 0.36]], color='#ffffff', at=F(69, 0.7), dur=0.4)], transition='whip')
    add(S(70), [NSKY(), HILLS(y=0.74), BADGE(3, sound='pop'), TIMER(x=0.44, y=0.4, s=0.18, label='0:00', kf={'run': [(S(70), 0), (F(70, 0.5), 1)]}, sound='tick'),
                E('🌙', 0.7, 0.2, 0.07), M(pose='talk', expr='happy')], transition=X)
    add(S(71), [*NIGHTLAND(aur={'green': GREY, 'red': None, 'purple': None, 'seed': 18}), BADGE(4, sound='pop'), M(pose='shrug', expr='think', x=0.86, s=0.16)], transition='wipe')
    add(F(71, 0.5), [*NIGHTLAND(aur={'seed': 18}), BADGE(4), E('📱', 0.62, 0.62, 0.09, anim='bounce', sound='ding'), M(pose='cheer', expr='wow', x=0.86, s=0.16)], transition='whip')
    add(S(72), [SPACE(), WIND(0.04, 0.5, 0, 0.9), SUN(0.04, 0.5, 0.2), dict(type='probe', x=0.58, y=0.42, s=0.12, angle=-10, at=F(72, 0.2), sound='pop'), GLOBE(0.86, 0.5, 0.14, band=None),
                dict(type='draw', kind='arrow', pts=[[0.66, 0.6], [0.8, 0.6]], bend=0.0, color='#ffffff', at=F(72, 0.4), dur=0.4), HUD('1 500 000 KM', '', 0.6, 0.14, at=F(72, 0.5))],
        bg=SPACEBG, transition='zoom')
    add(S(73), [SPACE(), dict(type='probe', x=0.3, y=0.42, s=0.14, angle=-10), GLOBE(0.62, 0.5, 0.2, band=[56, 78]),
                TIMER(x=0.3, y=0.78, s=0.12, label='15-60 min', kf={'run': [(S(73), 0), (F(73, 0.6), 1)]}, sound='tick'), M(pose='point', look=-1, expr='happy')], bg=SPACEBG, transition=X)

    # ---- 74-77 the solar cycle
    add(S(74), [SPACE(), SUN(0.36, 0.5, 0.36), M(x=0.78, s=0.2, pose='think', expr='think'), E('❓', 0.86, 0.26, 0.06, at=F(74, 0.5), wobble=10, wobble_hz=3, sound='boing')],
        bg=SPACEBG, transition='wipe')
    CYC = [1, 2, 4, 6, 8, 9, 8, 6, 4, 2, 1]
    add(S(75), [dict(type='bars', x=0.44, y=0.66, w=0.62, h=0.4, values=CYC, labels=[''] * 11, fmt=' ', colors=['#ffd60a'] * 11), PU('11 YEARS', 0.44, 0.14, 0.06, at=F(75, 0.3)),
                M(pose='point', look=-1, expr='happy')], bg='#264653', transition='zoom')
    add(S(76), [dict(type='bars', x=0.44, y=0.66, w=0.62, h=0.4, values=CYC, labels=[''] * 5 + ['2024'] + [''] * 5, fmt=' ', colors=['#ffd60a'] * 5 + ['#e63946'] + ['#ffd60a'] * 5),
                dict(type='draw', kind='circle', pts=[[0.44, 0.38], [0.05, 0.1]], color='#ffffff', at=F(76, 0.5), dur=0.5, sound='ding'), PU('SOLAR MAX', 0.44, 0.14, 0.06, at=F(76, 0.7), box='#e63946', color='#ffffff'),
                M(pose='up', expr='wow')], bg='#264653', transition=X)
    add(S(77), [SPACE(), SUN(0.36, 0.5, 0.4), dict(type='boom', x=0.5, y=0.36, s=0.12, at=F(77, 0.6), sound='thud'),
                dict(type='cloud', kind='puff', x=0.55, y=0.4, s=0.14, color='#ffb703', at=F(77, 0.65), xs=[(F(77, 0.65), 0.55), (F(77, 1.0), 0.72)]), M(pose='shrug', expr='smug')],
        bg=SPACEBG, transition='whip')

    # ---- 78-83 the answer, the plan in one line, comment question
    add(S(78), [M(x=0.5, s=0.22, pose='present', expr='grin'), E('❓', 0.5, 0.18, 0.1, at=F(78, 0.4), wobble=10, wobble_hz=3, sound='boing')], bg='#3a0ca3', pattern='rays', transition='zoom')
    add(S(79), [SPACE(), WIND(0.06, 0.5, 0, 0.5), SUN(0.06, 0.5, 0.24), GLOBE(0.6, 0.5, 0.3, band=None), *FIELD(0.6, 0.5, 0.3, at=F(79, 0.45)),
                OVAL(0.6, 0.5, 0.3, at=F(79, 0.8), sound='ding'), OVAL(0.6, 0.5, 0.3, south=True, at=F(79, 0.85))], bg=SPACEBG, transition='whip')
    add(S(80), [*NIGHTLAND(aur={'seed': 19, 'n': 14}), *PINES([0.1, 0.9])], transition=X, sparkles=True, cam={'z': [(S(80), 1.15), (F(80, 1.0), 1.0)]})
    add(S(81), [*NIGHTLAND(aur={'seed': 20}, hills_y=0.72), *[dict(type='building', kind='house', x=0.1 + 0.12 * i, y=0.86, s=0.11, color=c) for i, c in enumerate(['#5a189a', '#3c096c', '#7b2cbf', '#240046', '#5a189a'])], M(pose='cheer', expr='grin', x=0.88, s=0.15)], transition='whip',
        cam={'x': [(S(81), -0.04), (F(81, 1.0), 0.04)]})
    add(S(82), [*NIGHTLAND(aur={'seed': 21}), HUD('Kp 7+', '', 0.3, 0.12, at=F(82, 0.15), color='#e63946'), E('📱', 0.6, 0.62, 0.08, at=F(82, 0.75), anim='bounce', sound='pop'),
                M(pose='point', look=-1, expr='happy', x=0.88, s=0.15)], transition=X)
    add(S(83), [*NIGHTLAND(aur={'seed': 22}), M(x=0.7, s=0.22, pose='talk', expr='grin'), E('💬', 0.86, 0.22, 0.08, at=F(83, 0.6), anim='bounce', sound='pop')],
        transition='zoom', cam={'z': [(S(83), 1.0), (F(83, 1.0), 1.1)]})

    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'},
               'p1': {'shirt': '#ff006e', 'hair': '#6f4518'}, 'p2': {'shirt': '#06d6a0', 'hair': '#1b1712', 'hat': 'cap', 'cap': '#3a86ff'},
               'p3': {'shirt': '#ffbe0b', 'hair': '#adb5bd', 'glasses': True}}
    return dict(format='long', mascots=mascots, music={'level': 0.09}, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/aurora_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
