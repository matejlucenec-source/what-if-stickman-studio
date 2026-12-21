"""Nori Short: 'Why does your car battery die on the coldest morning?' (EN Get New Infos + SK Naučíme sa). python3 examples/batterycold_scenes.py en|sk
Trend: Christmas-week US snowstorm / Czech cold snap (Google Trends 2026-12-21). Sources: AAA (Oregon/Idaho + Hudson Valley clubs, AAA Automotive
Research Center: at 0 °F / -18 °C a battery loses about 60 % of its strength; the engine may need up to twice the current to start),
AccuWeather citing NAPA (60 % at 0 °F; thicker oil), Batteries Plus (thick oil, cranking demand). Frame 0: a frozen car in the snow, the sad
frosted battery + CLICK... NOTHING + Nori shrugs. Loop: last line '...all you hear is' -> first line 'Click, click, nothing.'"""
import json, sys
TR = {'CLICK... NOTHING': 'CVAK... NIČ', 'NOT A TANK': 'NIE NÁDRŽ', 'CHEMISTRY': 'CHÉMIA', '−60 %': '−60 %', 'ONLY HALF': 'LEN POLOVICA',
      'THICK OIL': 'HUSTÝ OLEJ', 'UP TO 2×': 'AŽ 2×'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/batterycold_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, x=0.5, **k: dict(type='punch', text=tr(text), x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    BAT = lambda x, y, s=0.4, **k: dict(type='carbattery', x=x, y=y, s=s, **k)
    SNOW = lambda **k: [dict(type='hills', x=0.5, y=0.36, color='#f4f8ff', color2='#dce8f5', **k), dict(type='tree', kind='pine', x=0.12, y=0.33, s=0.2, color='#2d6a4f', **k),
                        dict(type='tree', kind='pine', x=0.9, y=0.34, s=0.16, color='#2d6a4f', **k)]
    # US viewers hear Fahrenheit, Slovak viewers Celsius (0 °F = -17.8 °C)
    TH = (dict(lo=-20, hi=60, unit='F') if lang == 'en' else dict(lo=-30, hi=15, unit='C'))
    warm, cold = (50, 0) if lang == 'en' else (10, -18)
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = frozen car in the snow at dawn, the frosted battery blinks red + CLICK... NOTHING + Nori shrugs
    f0 = SNOW(instant=True) + [dict(type='car', x=0.36, y=0.43, s=0.5, color='#e63946', shake=1, instant=True),
          BAT(0.76, 0.27, 0.34, instant=True, kf={'charge': [(None, 0.2)], 'frost': [(None, 0.9)], 'shiver': [(None, 1)]}),
          PU('CLICK... NOTHING', y=0.1, size=0.085, instant=True, box='#e63946', color='#ffffff'), M(pose='shrug', expr='wow', instant=True, sound='record_scratch')]
    add(None, f0, '#1d3557', zoom=0.05)
    # 1a: not a tank: a fuel can crossed out next to the battery
    add(S(1), [BAT(0.62, 0.27, 0.42, kf={'charge': [(None, 1.0)]}), E('⛽', 0.22, 0.25, 0.16), E('🚫', 0.22, 0.25, 0.22, at=F(1, 0.3), sound='boing'),
               PU('NOT A TANK', y=0.08, size=0.075), M(pose='nono', expr='smug')], '#4361ee', transition='whip')
    # 1b: it makes electricity with chemistry: sparks jump at the terminals
    add(F(1, 0.55), [BAT(0.5, 0.28, 0.55, kf={'charge': [(None, 0.2), (F(1, 1.0), 1.0)], 'spark': [(F(1, 0.6), 0), (F(1, 0.7), 1)]}, sound='ding'),
                     PU('CHEMISTRY', y=0.07, size=0.075, box='#06d6a0'), M(pose='point', look=-1, expr='happy')], '#3a0ca3', transition=C,
        cam={'z': [(F(1, 0.55), 1.0), (F(1, 1.0), 1.12)]})
    # 2: cold slows it down like honey in the fridge
    add(S(2), [dict(type='fridge', x=0.27, y=0.27, s=0.42, color='#e9ecef', kf={'open': [(S(2), 0), (F(2, 0.35), 1)]}), E('🍯', 0.27, 0.27, 0.12, at=F(2, 0.45), sound='pop'),
               BAT(0.72, 0.28, 0.38, kf={'charge': [(S(2), 1.0), (F(2, 1.0), 0.6)], 'frost': [(S(2), 0), (F(2, 1.0), 0.7)], 'shiver': [(F(2, 0.3), 0), (F(2, 0.5), 1)]}),
               M(pose='think', expr='think')], '#0077b6', transition='zoom')
    # 3: 0 °F / -18 °C: the thermometer drops, the battery loses 60 %
    add(S(3), [dict(type='thermo', x=0.25, y=0.26, s=0.42, label_side=1, cold_at=(32 if lang == 'en' else 0), kf={'temp': [(S(3), warm), (F(3, 0.45), cold)]}, **TH),
               BAT(0.72, 0.3, 0.36, kf={'charge': [(F(3, 0.4), 1.0), (F(3, 0.75), 0.4)], 'frost': [(None, 0.6)]}),
               PU('−60 %', y=0.08, size=0.11, box='#e63946', color='#ffffff', at=F(3, 0.7), sound='thud'), M(pose='up', expr='wow')], '#023e8a', transition='whip',
        shake_at=[F(3, 0.72)])
    # 4: only half the problem: push in on the frozen car's hood
    add(S(4), SNOW() + [dict(type='car', x=0.5, y=0.43, s=0.62, color='#e63946'), PU('½', y=0.14, size=0.14, at=F(4, 0.3), box='#e63946', color='#ffffff'),
               M(pose='hips', expr='angry')], '#1d3557', transition='flash',
        cam={'z': [(S(4), 1.0), (F(4, 1.0), 1.15)], 'x': [(S(4), 0.0), (F(4, 1.0), -0.04)]})
    # 5: engine oil gets thick like syrup: a tin pours a slow, thick stream
    add(S(5), [dict(type='paintpot', x=0.36, y=0.17, s=0.3, color='#b5651d', facing=1, drop=0.7, kf={'pour': [(S(5), 0), (F(5, 0.5), 0.9)]}),
               E('🥶', 0.78, 0.15, 0.13, at=F(5, 0.15), sound='pop'), PU('THICK OIL', y=0.4, size=0.075, at=F(5, 0.55), box='#ffd166'),
               M(pose='present', expr='sad')], '#7b2cbf', transition='whip')
    # 6: the engine needs up to twice the current: battery -> car, a red arrow draws itself, sparks
    add(S(6), [dict(type='car', x=0.68, y=0.43, s=0.48, color='#e63946', shake=1), BAT(0.22, 0.3, 0.3, kf={'charge': [(S(6), 0.4)], 'spark': [(F(6, 0.3), 0), (F(6, 0.4), 1)]}),
               dict(type='draw', kind='arrow', pts=[[0.34, 0.25], [0.56, 0.31]], color='#ff006e', width=0.014, dur=0.5, at=F(6, 0.3)),
               PU('UP TO 2×', y=0.08, size=0.1, box='#e63946', color='#ffffff', at=F(6, 0.55), sound='thud'), M(pose='up', expr='wow')], '#9d0208', transition='zoom')
    # 7a: less power, double the work: bars (power left vs power needed)
    add(S(7), [dict(type='bars', x=0.5, y=0.38, w=0.56, h=0.18, values=[40, 200], fmt='{} %', colors=['#38b000', '#e63946']),
               E('🔋', 0.36, 0.42, 0.08), E('🚗', 0.64, 0.42, 0.08), M(pose='shrug', expr='wow', sound='boing')], '#f77f00', transition='whip')
    # 7b: a tired battery can't win: charge drains to zero, sad face
    add(F(7, 0.5), [BAT(0.5, 0.27, 0.55, kf={'charge': [(F(7, 0.5), 0.4), (F(7, 0.95), 0.0)], 'frost': [(None, 0.8)], 'shiver': [(None, 1)]}),
                    M(pose='nono', expr='sad', sound='boing')], '#3a0ca3', transition=C, cam={'z': [(F(7, 0.5), 1.05), (F(7, 1.0), 1.2)]})
    # 8: loop line -> back into frame 0
    add(S(8), SNOW() + [dict(type='car', x=0.36, y=0.43, s=0.5, color='#e63946'), BAT(0.76, 0.27, 0.34, kf={'charge': [(None, 0.2)], 'frost': [(None, 0.9)]}),
               M(pose='point', look=-1, expr='smug')], '#1d3557', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items']]
    add(F(8, 1.0, 0.02), tail, '#1d3557', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/batterycold_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
