"""Nori Short: 'How can one party balloon knock out power for 1,500 homes?' (EN Get New Infos + SK Naučíme sa). python3 examples/balloonpower_scenes.py en|sk
Trend: Google Trends USA 'power outage near me' (2026-12-24) + the Las Vegas story: a Mylar balloon hit a line on 21 Dec 2026, ~1,500 NV Energy
customers incl. the Fashion Show mall lost power (KTNV, Fox5 Vegas). Sources: KTNV 22 Dec 2026; CBS News 'Mylar balloons and power lines'
(metallic coating conducts, balloons float for miles); T&D World 2018 (SCE: record 1,094 metallic-balloon outages in one year).
New props (props.py): foilballoon (zap), utilpole (arc, fire, dead), city kf dark (blackout).
Frame 0: a lit city at night, a silver heart balloon already touching the wires of a pole, blue arc + 1 BALLOON = BLACKOUT.
Loop: 'So keep yours tied down. Because:' flows into the first line."""
import json, sys
TR = {'1 BALLOON = BLACKOUT': '1 BALÓN = TMA', 'BALLOON VS POWER LINE': 'BALÓN PROTI VEDENIU', 'PLASTIC + METAL': 'PLAST + KOV',
      'METAL CARRIES POWER': 'KOV VEDIE PRÚD', 'SHORTCUT!': 'SKRATKA!', 'SHORT CIRCUIT': 'SKRAT', '1,000+ IN ONE YEAR': '1 000+ ZA ROK',
      'MILES AWAY': 'KILOMETRE ĎALEKO', 'TIE IT DOWN': 'PRIVIAŽ HO'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/balloonpower_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, **k: dict(type='punch', text=tr(text), x=0.5, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.8, 'sun_x': 0.75, 'sun_y': 0.55, 'sun_r': 0.05, 'ground': '#adb5bd', **k})
    NSKY = lambda **k: SKY(**{'top': '#03045e', 'mid': '#14213d', 'bottom': '#3a0ca3', 'sun': False, 'stars': True, 'ground': '#22223b', **k})
    POLE = lambda x=0.5, y=0.72, s=0.55, **k: dict(type='utilpole', x=x, y=y, s=s, **k)
    BAL = lambda x, y, s, **k: dict(type='foilballoon', x=x, y=y, s=s, **{'shape': 'heart', 'color': '#c0c7d0', **k})
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = the payoff: the balloon is on the wires, blue arc, then the city goes dark
    f0 = [NSKY(instant=True), dict(type='city', y=0.8, rows=2, color='#3c096c', instant=True, kf={'dark': [(None, 0), (F(0, 0.55), 0), (F(0, 0.6), 1)]}),
          POLE(instant=True, kf={'arc': [(None, 1)], 'fire': [(None, 0), (F(0, 0.5), 0), (F(0, 0.7), 1)]}),
          BAL(0.4, 0.39, 0.16, instant=True, bob=0.3, kf={'zap': [(None, 0.6)]}),
          PU('1 BALLOON = BLACKOUT', y=0.08, size=0.07, instant=True, box='#e63946', color='#ffffff'),
          M(x=0.75, s=0.3, pose='nono', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#03045e', zoom=0.05)
    # 1: how does a balloon beat a power line? balloon on the left, big pylons on the right
    add(S(1), [SKY(), dict(type='powerline', x=0.6, y=0.72, s=0.9, kf={'flow': [(S(1), 1)]}), BAL(0.2, 0.3, 0.2, color='#ff4d6d', shape='round', sound='boing'),
               PU('BALLOON VS POWER LINE', y=0.08, size=0.065), M(pose='shrug', expr='wow')], '#8ecae6', transition='whip')
    # 2: it is not foil: plastic + a coat of metal (big balloon, the glint sweeps)
    add(S(2), [dict(type='space', nebula='#4361ee', shooting=False), BAL(0.5, 0.33, 0.42, bob=0.5, sound='ding'),
               PU('PLASTIC + METAL', y=0.08, size=0.075, at=F(2, 0.45), sound='thud'), M(x=0.78, s=0.28, pose='pointL', look=-1, expr='smug')], '#1b1446', transition='zoom',
        cam={'z': [(S(2), 1.0), (F(2, 1.0), 1.15)]})
    # 3: metal carries electricity: energy runs along the wires, the balloon is metal too
    add(S(3), [NSKY(), dict(type='powerline', x=0.5, y=0.72, s=1.0, kf={'flow': [(S(3), 0.4), (F(3, 0.8), 1)]}), BAL(0.75, 0.22, 0.14, color='#ffd166', shape='star'),
               PU('METAL CARRIES POWER', y=0.08, size=0.065), M(x=0.3, s=0.3, pose='present', expr='happy')], '#14213d', transition=C)
    # 4: it drifts into the wires: the current takes a shortcut through the metal skin
    add(S(4), [NSKY(), POLE(x=0.55, y=0.78, s=0.65, kf={'arc': [(S(4), 0), (F(4, 0.6), 0), (F(4, 0.7), 1)]}),
               BAL(0.4, 0.3, 0.16, xs=[(S(4), 0.05), (F(4, 0.6), 0.43)], ys=[(S(4), 0.6), (F(4, 0.6), 0.39)], kf={'zap': [(S(4), 0), (F(4, 0.62), 0), (F(4, 0.72), 0.7)]}, sound='whoosh'),
               PU('SHORTCUT!', y=0.08, size=0.08, at=F(4, 0.65), sound='thud', box='#4cc9f0'), M(x=0.82, s=0.26, pose='point', look=-1, expr='wow')], '#14213d', transition='whip',
        cam={'z': [(S(4), 1.0), (F(4, 1.0), 1.2)], 'x': [(S(4), 0.0), (F(4, 1.0), -0.04)]})
    # 5: short circuit: flash, the pole burns, the city goes dark
    add(S(5), [NSKY(), dict(type='city', y=0.85, rows=2, color='#3c096c', kf={'dark': [(S(5), 0), (F(5, 0.75), 0), (F(5, 0.8), 1)]}),
               POLE(x=0.5, y=0.75, s=0.6, kf={'arc': [(S(5), 1), (F(5, 0.5), 1), (F(5, 0.75), 0)], 'fire': [(S(5), 0), (F(5, 0.3), 1)], 'dead': [(S(5), 0), (F(5, 0.75), 1)]}),
               dict(type='boom', x=0.4, y=0.33, s=0.3, at=F(5, 0.1), sound='thud'), dict(type='smoke', x=0.45, y=0.3, s=0.2, color='#6c757d', at=F(5, 0.4)),
               PU('SHORT CIRCUIT', y=0.08, size=0.08, box='#e63946', color='#ffffff'), M(x=0.8, s=0.26, pose='nono', expr='wow')], '#03045e', transition=C,
        cam={'z': [(S(5), 1.05), (F(5, 0.15), 1.0), (F(5, 1.0), 1.1)]})
    # 6: one California company: more than a thousand balloon outages in a single year
    add(S(6), [SKY(top='#ffb703', mid='#fb8500', bottom='#ffd6a5', ground='#e9c46a'), dict(type='hills', y=0.78, color='#bc6c25', color2='#dda15e'),
               dict(type='powerline', x=0.5, y=0.75, s=1.0), BAL(0.2, 0.3, 0.1, shape='round', color='#ff4d6d'), BAL(0.45, 0.2, 0.09, shape='star', color='#ffd166', at=F(6, 0.2), sound='pop'),
               BAL(0.72, 0.32, 0.1, at=F(6, 0.35), sound='pop'), BAL(0.88, 0.18, 0.08, shape='round', color='#4cc9f0', at=F(6, 0.5), sound='pop'),
               PU('1,000+ IN ONE YEAR', y=0.08, size=0.07, at=F(6, 0.55), sound='ding'), M(x=0.5, s=0.3, pose='cheer', expr='wow')], '#fb8500', transition='whip')
    # 7: a helium balloon drifts for miles before it finds a wire
    add(S(7), [SKY(), dict(type='road', y=0.86, speed=6), dict(type='tree', kind='round', x=0.15, y=0.66, s=0.2), dict(type='building', kind='house', x=0.78, y=0.7, s=0.25),
               BAL(0.5, 0.3, 0.13, xs=[(S(7), 0.1), (F(7, 1.0), 0.85)], ys=[(S(7), 0.45), (F(7, 1.0), 0.2)], color='#ff4d6d', shape='round', sound='whoosh'),
               PU('MILES AWAY', y=0.08, size=0.08), M(x=0.3, s=0.28, pose='point', expr='happy')], '#8ecae6', transition='zoom',
        cam={'x': [(S(7), 0.0), (F(7, 1.0), 0.05)]})
    # 8: loop line: Nori holds a balloon on a short string -> back into frame 0
    add(S(8), [SKY(), BAL(0.66, 0.42, 0.14, bob=0.4), PU('TIE IT DOWN', y=0.08, size=0.08, at=F(8, 0.2), sound='ding'), M(pose='think', expr='smug', x=0.45)], '#8ecae6', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#03045e', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/balloonpower_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
