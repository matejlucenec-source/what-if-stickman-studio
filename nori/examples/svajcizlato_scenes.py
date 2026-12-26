"""Nori LONG (16:9), Naučíme sa only: 'Švajčiarsko kúpilo zlato od Hitlera. Prečo?'   python3 examples/svajcizlato_scenes.py sk
Owner 2026-12-26 picked the topic and the look 'Nori + archívne fotky'. Sentences 0-75 (script.json), sentence 15 = Myth-or-Fact pause.
Facts (independent fact review round 2: hook 8, twist 8, tension 7, truth 9; native Slovak editor 2 rounds): sources in meta.json.
New props in props.py: goldbar, vault, shredder, passport. Archive photos: assets/photos/swiss (Wikimedia Commons, public domain / CC0, credits.json next to them):
Merkers mine 1945 (NARA), Eisenhower/Bradley/Patton in Merkers (US Army), French troops interned in Switzerland 1940, SNB Bern (CC0), gold bars (CC0). No swastikas or Nazi insignia anywhere: German officials are drawn as grey-suited bankers.
Frame 0: a glowing stack of gold bars stamped 1937 with a Swiss cross, the vault open behind, ZLATO OD HITLERA?, Nori recoils."""
import json, os, sys

NIGHT, RED, GOLD, SWISS = '#14213d', '#e63946', '#ffd166', '#d62828'
PH = 'assets/photos/swiss/'


def ph(name):
    return os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), PH + name))


def build(lang='sk'):
    slug = 'svajcizlato'; W_ = json.load(open(f'videos/{slug}_{lang}/audio/vo.words.json', encoding='utf8')); span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    for n in range(80):
        if n not in span and n - 1 in span: a, b = span[n - 1]; span[n] = (b + 0.1, b + 3.6)
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.88, 'y': 0.98, 's': 0.16, **k})
    P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': 0.96, 's': 0.15, 'talk': False, **k})
    PU = lambda text, x=0.42, y=0.12, size=0.06, **k: dict(type='punch', text=text, x=x, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    HUD = lambda v, x=0.42, y=0.1, **k: dict(type='hud', value=v, label='', x=min(x, 0.74), y=y, **{'size': 0.04, **k})
    DATE = lambda m, d, x=0.42, y=0.4, s=0.15, **k: dict(type='datepage', text=m, day=str(d), x=x, y=y, s=s, **k)
    GOLDS = lambda x, y, s, n=6, **k: dict(type='goldbar', x=x, y=y, s=s, n=n, **k)
    VAULT = lambda x, y, s, **k: dict(type='vault', x=x, y=y, s=s, **k)
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': 0.78, 'sun_x': 0.72, 'sun_y': 0.15, 'sun_r': 0.04, 'ground': '#a7c957', **k})
    ALPS = lambda **k: dict(type='hills', y=0.62, color='#adb5bd', color2='#ced4da', **k)
    ROOM = lambda kind='office', **k: dict(type='room', kind=kind, **k)
    SIGN = lambda text, x, **k: dict(type='signpost', text=text, x=x, y=k.pop('y', 0.8), s=k.pop('s', 0.16), **k)
    BANK = lambda x=0.42, y=0.8, s=0.46, **k: dict(type='building', kind='museum', x=x, y=y, s=s, **{'color': '#e9ecef', **k})
    IMG = lambda name, x, y, s, **k: dict(type='img', path=PH + name, x=x, y=y, s=s, **{'rot': k.pop('rot', -2), **k})
    sc = []
    def add(at, items, bg=NIGHT, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.06)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C, X, Z = 'cut', 'whip', 'zoom'
    photo = lambda name, x, y, s, **k: [IMG(name, x, y, s, **k)] if ph(name) else []

    # ---- 0-5 hook: the gold, stolen, a neutral country; I'm Nori; the guard teaser
    add(None, [ROOM('office', wall='#22223b', instant=True), VAULT(0.36, 0.42, 0.42, instant=True, kf={'open': [(None, 0.75)]}),
               GOLDS(0.36, 0.86, 0.34, 6, text='1937', swiss=True, instant=True), PU('ZLATO OD HITLERA?', 0.42, 0.1, 0.065, instant=True, box=RED, color='#ffffff'),
               M(pose='shrug', expr='wow', instant=True, sound='record_scratch')], '#22223b', zoom=0.04)
    add(F(0, 0.6), [ROOM('office', wall='#22223b'), BANK(0.3, 0.86, 0.5), PU('VYŠE 1 MILIARDY CHF', 0.6, 0.3, 0.055, box=GOLD, at=F(0, 0.7), sound='ding'),
                    M(pose='present', expr='wow')], '#22223b', transition=Z)
    add(S(1), [ROOM('office', wall='#3d405b'), VAULT(0.3, 0.45, 0.4, kf={'open': [(S(1), 0), (F(1, 0.5), 1)]}, gold=False, sound='whoosh'),
               P('thief', 0.62, s=0.15, pose='present', expr='smug', xs=[(S(1), 0.48), (F(1, 1.0), 0.66)]), GOLDS(0.7, 0.86, 0.14, 3), M(pose='nono', expr='angry')], '#3d405b', transition=X)
    add(S(2), [SKY(), ALPS(), dict(type='flagch', x=0.42, y=0.4, s=0.2),
               PU('NEUTRÁLNE', 0.42, 0.12, 0.06, at=F(2, 0.2), sound='thud'), M(pose='shrug', expr='flat')], '#90e0ef', transition=Z)
    add(S(3), [ROOM('studio', wall='#3a0ca3'), GOLDS(0.3, 0.8, 0.28, 6, swiss=True), M(x=0.7, s=0.26, pose='present', expr='grin', sound='pop')], '#3a0ca3', transition=X, sparkles=True)
    add(S(4), [ROOM('office', wall='#1b263b'), dict(type='shredder', x=0.38, y=0.62, s=0.24, kf={'shred': [(S(4), 1)], 'save': [(F(4, 0.55), 0), (F(4, 0.8), 1)]}, sound='whoosh'),
               P('guard', 0.62, s=0.15, pose='point', expr='wow'), M(pose='think', expr='smug')], '#1b263b', transition=Z)
    add(S(5), [ROOM('studio', wall='#3a0ca3'), DATE('ROK', '1934', x=0.4, y=0.36, s=0.16, sound='pop'), M(x=0.72, s=0.24, pose='wave', expr='happy')], '#3a0ca3', transition=X)

    # ---- 6-10 a small mountain country, among the richest; 1040 t; 36 bn in 2025
    add(S(6), [SKY(), ALPS(), dict(type='hills', y=0.72, color='#80b918', color2='#55a630'), SIGN('ŠVAJČIARSKO', 0.2), SIGN('SLOVENSKO', 0.62, s=0.2, at=F(6, 0.2), sound='pop'),
               HUD('BEZ MORA', y=0.1, at=F(6, 0.45), sound='ding'), M(pose='point', look=-1, expr='happy')], '#90e0ef', transition=X)
    add(S(7), [SKY(sun_r=0.06), dict(type='city', y=0.8, color='#6c757d', rows=2), PU('NAJBOHATŠIE', 0.42, 0.12, at=F(7, 0.4), sound='ding'), M(pose='cheer', expr='wow')], '#90e0ef', transition=Z)
    add(S(8), [ROOM('office', wall='#22223b'), VAULT(0.3, 0.45, 0.46, kf={'open': [(S(8), 0), (F(8, 0.4), 1)], 'spin': [(S(8), 0), (F(8, 0.4), 1)]}, sound='whoosh'),
               dict(type='counter', x=0.66, y=0.3, size=0.1, **{'from': 0, 'to': 1040, 'dur': 1.3}, suffix=' t', color=GOLD, at=F(8, 0.5)), M(pose='present', expr='wow')], '#22223b', transition=X)
    add(S(9), [ROOM('office', wall='#22223b'), GOLDS(0.3, 0.84, 0.3, 10), DATE('ROK', '2025', x=0.66, y=0.3, s=0.13), HUD('+36 MILIÁRD CHF', x=0.42, y=0.1, at=F(9, 0.35), sound='ding'),
               M(pose='up', expr='wow')], '#22223b', transition=Z)
    add(S(10), [SKY(), ALPS(), M(x=0.5, s=0.22, pose='think', expr='think', sound='boing')], '#90e0ef', transition=X)

    # ---- 11-21 bank secrecy; Myth or Fact; Guex; 1932 Paris; the savings of Jewish families
    add(S(11), [SKY(), dict(type='city', y=0.8, color='#adb5bd'), BANK(0.42, 0.82, 0.5), HUD('BANKA', y=0.1, at=F(11, 0.4), sound='ding'), M(pose='point', look=-1, expr='smug')], '#90e0ef', transition=Z)
    add(S(12), [ROOM('office', wall='#495057'), dict(type='desk', x=0.4, y=0.82, s=0.36), P('banker', 0.3, pose='nono', expr='smug', talk=True), P('client', 0.56, pose='present', expr='happy'),
                GOLDS(0.44, 0.7, 0.1, 3), M(pose='think', expr='smug')], '#495057', transition=X)
    add(S(13), [ROOM('library'), DATE('ROK', '1934', x=0.26, y=0.34, s=0.15, sound='thud'), dict(type='scroll', x=0.52, y=0.34, s=0.3, kf={'open': [(S(13), 0), (F(13, 0.3), 1)]}),
                dict(type='jail', x=0.52, y=0.72, w=0.24, h=0.36, at=F(13, 0.7), sound='thud'), P('banker', 0.52, y=0.96, pose='shrug', expr='wow', at=F(13, 0.7)), M(pose='nono', expr='wow')], '#e9d8a6', transition=Z)
    add(S(14), [ROOM('studio', wall='#7209b7'), PU('MÝTUS ALEBO FAKT?', 0.42, 0.13, 0.07, box=RED, color='#ffffff', sound='ding'), dict(type='scroll', x=0.42, y=0.48, s=0.3),
                M(x=0.78, s=0.22, pose='think', expr='think')], '#7209b7', transition=X)
    add(S(15), [ROOM('studio', wall='#7209b7'), PU('MÝTUS ALEBO FAKT?', 0.42, 0.13, 0.07, box=RED, color='#ffffff'),
                dict(type='counter', x=0.42, y=0.5, size=0.2, **{'from': 3, 'to': 1, 'dur': 2.6}, color='#ffffff', sound='tick'), M(x=0.78, s=0.22, pose='think', expr='think')], '#7209b7')
    add(S(16), [ROOM('studio', wall='#7209b7'), PU('MÝTUS!', 0.42, 0.14, 0.11, box=RED, color='#ffffff', sound='thud'), P('banker', 0.42, s=0.2, pose='rant', expr='smug', talk=True, at=F(16, 0.4)),
                M(x=0.8, s=0.22, pose='nono', expr='grin')], '#7209b7', transition=Z)
    add(S(17), [ROOM('library'), P('prof', 0.36, s=0.17, pose='show', expr='smug', talk=True), dict(type='scroll', x=0.62, y=0.36, s=0.24, kf={'open': [(S(17), 0), (F(17, 0.4), 1)]}),
                HUD('DANE', x=0.62, y=0.12, at=F(17, 0.75), sound='ding'), M(pose='think', expr='wow')], '#e9d8a6', transition=X)
    add(S(18), [SKY(top='#495057', mid='#6c757d', bottom='#adb5bd', ground='#ced4da', sun=False), dict(type='city', y=0.8, color='#6c757d'), DATE('ROK', '1932', x=0.18, y=0.28, s=0.13, sound='pop'),
                SIGN('PARÍŽ', 0.12, y=0.82), P('cop', 0.42, s=0.17, pose='present', expr='angry', sound='boing'), dict(type='crate', x=0.6, y=0.8, s=0.12, label='SPISY'), M(pose='point', look=-1, expr='wow')], '#6c757d', transition=Z)
    add(S(19), [ROOM('office', wall='#ffe8d6'), P('rich', 0.3, s=0.17, pose='show', expr='smug'), dict(type='arrow', **{'from': (0.38, 0.5), 'to': (0.62, 0.5)}, color=GOLD, at=F(19, 0.3)),
                GOLDS(0.72, 0.82, 0.2, 6, swiss=True, at=F(19, 0.4), sound='pop'), PU('BEZ DANÍ', 0.5, 0.12, at=F(19, 0.75), sound='ding'), M(x=0.92, s=0.12, pose='nono', expr='angry')], '#ffe8d6', transition=X)
    add(S(20), [ROOM('office', wall='#495057'), P('banker', 0.4, s=0.2, pose='nono', expr='flat'), PU('MLČ!', 0.42, 0.12, 0.08, at=F(20, 0.5), box=RED, color='#ffffff', sound='thud'),
                M(pose='shrug', expr='flat')], '#495057', transition=Z)
    add(S(21), [SKY(top='#023e8a', mid='#0077b6', bottom='#90e0ef'), dict(type='city', y=0.8, color='#adb5bd', rows=2), *[P(w, x, s=0.13, pose='present', expr='happy', at=F(21, 0.06 * i), sound='pop' if i == 0 else None)
                for i, (w, x) in enumerate((('fam1', 0.22), ('fam2', 0.34), ('kid', 0.44)))], BANK(0.66, 0.82, 0.32), HUD('ZAPAMÄTAJ SI TO', y=0.1, at=F(21, 0.62), sound='ding'), M(pose='point', expr='think')], '#0077b6', transition=X)

    # ---- 22-31 war; surrounded; tungsten; marks vs francs; the money changer
    add(S(22), [SKY(top='#370617', mid='#6a040f', bottom='#d00000', ground='#6c584c', sun=False), dict(type='smoke', x=0.2, y=0.7, rate=2), dict(type='smoke', x=0.7, y=0.72, rate=2), DATE('ROK', '1939', x=0.42, y=0.32, s=0.15, sound='thud'),
                *photo('swissborder_0.jpg', 0.66, 0.5, 0.3, rot=3, at=F(22, 0.55), sound='whoosh'), dict(type='flagch', x=0.24, y=0.62, s=0.12, at=F(22, 0.6)), M(pose='shrug', expr='sad')], '#6a040f', transition=Z)
    add(S(23), [dict(type='globe', x=0.42, y=0.5, s=0.5, spin=0.05), *[dict(type='shape', shape='circle', x=0.42 + dx, y=0.5 + dy, w=0.06, h=0.06, color='#6c757d', at=F(23, 0.1 * i), sound='pop') for i, (dx, dy) in enumerate(((-0.12, -0.05), (0.12, -0.04), (0.0, 0.12), (0.0, -0.13)))],
                dict(type='flagch', x=0.43, y=0.5, s=0.06), M(pose='shrug', expr='wow')], '#070818', transition=X)
    add(S(24), [ROOM('office', wall='#22223b'), GOLDS(0.42, 0.78, 0.36, 6, sound='ding'), M(pose='present', expr='grin')], '#22223b', transition=Z, sparkles=True)
    add(S(25), [SKY(top='#ffb703', mid='#ffd166', bottom='#ffe8a3', ground='#d8c99b'), dict(type='factory', x=0.3, y=0.8, s=0.36), SIGN('PORTUGALSKO', 0.66), HUD('VOLFRÁM', y=0.1, at=F(25, 0.55), sound='ding'),
                M(pose='point', look=-1, expr='think')], '#ffd166', transition=X)
    add(S(26), [ROOM('office', wall='#e9c46a'), P('germ', 0.3, s=0.16, pose='present', expr='happy'), P('port', 0.62, s=0.16, pose='nono', expr='flat', talk=True, sound='boing'),
                PU('MARKY? NIE!', 0.46, 0.12, at=F(26, 0.2), box=RED, color='#ffffff'), GOLDS(0.62, 0.7, 0.08, 1, at=F(26, 0.7), sound='ding')], '#e9c46a', transition=Z)
    add(S(27), [ROOM('studio', wall='#9d0208'), dict(type='flagch', x=0.44, y=0.46, s=0.26, sound='pop'), PU('FRANK', 0.42, 0.15, 0.08), M(pose='cheer', expr='grin')], '#9d0208', transition=X, sparkles=True)
    add(S(28), [ROOM('office', wall='#3d405b'), P('germ', 0.24, s=0.16, pose='present', expr='smug'), GOLDS(0.42, 0.7, 0.12, 3, xs=[(S(28), 0.3), (F(28, 0.6), 0.55)], sound='whoosh'),
                P('banker', 0.66, s=0.16, pose='present', expr='happy'), HUD('ZLATO ZA FRANKY', y=0.1, at=F(28, 0.6), sound='ding')], '#3d405b', transition=Z)
    add(S(29), [ROOM('office', wall='#22223b'), BANK(0.3, 0.86, 0.46), PU('1 231 000 000 CHF', 0.6, 0.3, 0.055, box=GOLD, at=F(29, 0.3), sound='ding'),
                M(pose='up', expr='wow')], '#22223b', transition=X)
    add(S(30), [SKY(top='#ffb703', mid='#ffd166', bottom='#ffe8a3', ground='#d8c99b'), *[SIGN(t_, x, at=F(30, 0.2 + 0.2 * i), sound='pop') for i, (t_, x) in enumerate((('PORTUGALSKO', 0.15), ('ŠPANIELSKO', 0.42), ('ŠVÉDSKO', 0.69)))],
                M(pose='point', expr='think')], '#ffd166', transition=Z)
    add(S(31), [ROOM('office', wall='#3d405b'), dict(type='building', kind='house', x=0.42, y=0.74, s=0.3, color='#ffd6a5'), PU('ZMENÁREŇ', 0.42, 0.13, 0.08, sound='thud'), GOLDS(0.24, 0.8, 0.12, 3),
                dict(type='arrow', **{'from': (0.3, 0.62), 'to': (0.55, 0.62)}, color=GOLD), M(pose='shrug', expr='flat')], '#3d405b', transition=X)

    # ---- 32-42 where did the gold come from: Prague, London; Belgium, Dakar, Vichy; resmelted 1936/37; NL, LU; the SNB knew
    add(S(32), [ROOM('studio', wall='#3a0ca3'), GOLDS(0.3, 0.8, 0.16, 1), PU('ODKIAĽ?', 0.42, 0.13, 0.08, sound='boing'), HUD('TÝKA SA TO AJ NÁS', y=0.26, at=F(32, 0.7), sound='ding'), M(x=0.72, s=0.24, pose='think', expr='wow')], '#3a0ca3', transition=Z)
    add(S(33), [SKY(top='#495057', mid='#6c757d', bottom='#adb5bd', ground='#ced4da', sun=False), dict(type='church', x=0.24, y=0.8, s=0.26, snow=True), dict(type='city', y=0.82, color='#868e96'),
                DATE('MAREC', '1939', x=0.62, y=0.3, s=0.14, sound='thud'), SIGN('PRAHA', 0.72), M(pose='shrug', expr='sad')], '#6c757d', transition=X)
    add(S(34), [ROOM('office', wall='#264653'), SIGN('LONDÝN', 0.14, y=0.84), VAULT(0.3, 0.45, 0.3, kf={'open': [(S(34), 1)]}), dict(type='arrow', **{'from': (0.42, 0.42), 'to': (0.66, 0.42)}, color=GOLD, at=F(34, 0.5), sound='whoosh'),
                dict(type='scroll', x=0.75, y=0.45, s=0.18), HUD('ČESKOSLOVENSKÉ ZLATO', y=0.1, at=F(34, 0.25), sound='ding'), M(pose='nono', expr='angry')], '#264653', transition=Z)
    add(S(35), [ROOM('office', wall='#495057'), dict(type='desk', x=0.42, y=0.84, s=0.36), P('czech', 0.36, s=0.16, pose='shrug', expr='sad'), P('germ', 0.6, s=0.16, pose='point', look=-1, expr='angry', sound='boing'),
                dict(type='scroll', x=0.46, y=0.62, s=0.12), HUD('POD NÁTLAKOM', y=0.1, at=F(35, 0.6), sound='thud')], '#495057', transition=X)
    add(S(36), [SKY(), dict(type='road', y=0.86, speed=6), dict(type='car', x=0.42, y=0.8, s=0.2, xs=[(S(36), 0.2), (F(36, 1.0), 0.7)], sound='whoosh'), SIGN('BELGICKO', 0.12), SIGN('FRANCÚZSKO', 0.74),
                HUD('~200 TON', y=0.1, at=F(36, 0.6), sound='ding'), M(x=0.92, s=0.12, pose='point', look=-1, expr='think')], '#90e0ef', transition=Z)
    add(S(37), [SKY(), dict(type='sea', y=0.7), dict(type='ship', x=0.42, y=0.68, s=0.3, xs=[(S(37), 0.2), (F(37, 1.0), 0.62)], sound='whoosh'), SIGN('DAKAR', 0.7, y=0.68), M(pose='up', expr='wow')], '#90e0ef', transition=X)
    add(S(38), [ROOM('office', wall='#6c757d'), P('vichy', 0.32, s=0.17, pose='present', expr='flat'), P('germ', 0.6, s=0.17, pose='present', expr='smug', sound='boing'), GOLDS(0.46, 0.84, 0.16, 6, xs=[(F(38, 0.5), 0.4), (F(38, 1.0), 0.58)]),
                M(pose='nono', expr='angry')], '#6c757d', transition=Z)
    add(S(39), [ROOM('lab', wall='#370617'), dict(type='fire', x=0.3, y=0.86, s=0.2), GOLDS(0.3, 0.72, 0.18, 3, kf={'melt': [(S(39), 0), (F(39, 0.45), 1)]}),
                GOLDS(0.62, 0.8, 0.22, 1, text='1936', at=F(39, 0.6), kf={'stamp': [(F(39, 0.6), 0), (F(39, 0.7), 1)]}, sound='thud'), GOLDS(0.62, 0.62, 0.22, 1, text='1937', at=F(39, 0.85), kf={'stamp': [(F(39, 0.85), 0), (F(39, 0.95), 1)]}, sound='thud'),
                M(pose='nono', expr='wow')], '#370617', transition=X)
    add(S(40), [ROOM('office', wall='#3d405b'), GOLDS(0.42, 0.8, 0.3, 3, text='1937'), PU('FALOŠNÝ ROK', 0.42, 0.13, at=F(40, 0.3), box=RED, color='#ffffff', sound='thud'), M(pose='shrug', expr='smug')], '#3d405b', transition=Z)
    add(S(41), [SKY(), *[SIGN(t_, x, at=F(41, 0.15 + 0.25 * i), sound='pop') for i, (t_, x) in enumerate((('HOLANDSKO', 0.22), ('LUXEMBURSKO', 0.56)))], GOLDS(0.4, 0.62, 0.12, 3), M(pose='point', expr='angry')], '#90e0ef', transition=X)
    add(S(42), [ROOM('office', wall='#22223b'), BANK(0.3, 0.86, 0.44), P('banker', 0.56, s=0.17, pose='think', expr='smug', at=F(42, 0.3)), GOLDS(0.56, 0.7, 0.1, 3, at=F(42, 0.8), sound='ding'),
                PU('VEDELI', 0.42, 0.12, 0.08, at=F(42, 0.55), box=RED, color='#ffffff', sound='thud'), M(pose='nono', expr='angry')], '#22223b', transition=Z)

    # ---- 43-47 refugees (balanced), then the subscribe ask
    add(S(43), [SKY(top='#495057', mid='#6c757d', bottom='#adb5bd', ground='#ced4da', sun=False), dict(type='signpost', text='HRANICA', x=0.42, y=0.8, s=0.18), GOLDS(0.24, 0.8, 0.1, 3, xs=[(S(43), 0.2), (F(43, 0.4), 0.6)]),
                P('ref', 0.3, s=0.14, pose='shrug', expr='sad', at=F(43, 0.6)), M(pose='shrug', expr='sad')], '#6c757d', transition=X)
    add(S(44), [ROOM('office', wall='#495057'), DATE('ROK', '1938', x=0.18, y=0.3, s=0.13, sound='pop'), dict(type='passport', x=0.46, y=0.46, s=0.36, kf={'stamp': [(F(44, 0.7), 0), (F(44, 0.85), 1)]}, sound='thud'), M(pose='nono', expr='sad')], '#495057', transition=Z)
    add(S(45), [SKY(), ALPS(), *[P(w, x, s=0.12, pose='cheer', expr='happy', at=F(45, 0.08 * i)) for i, (w, x) in enumerate((('ref', 0.16), ('fam1', 0.28), ('kid', 0.38), ('fam2', 0.5)))],
                HUD('51 000', y=0.1, at=F(45, 0.4), sound='ding'), M(pose='present', expr='happy')], '#90e0ef', transition=X)
    add(S(46), [SKY(top='#495057', mid='#6c757d', bottom='#adb5bd', ground='#ced4da', sun=False), dict(type='signpost', text='HRANICA', x=0.5, y=0.8, s=0.18), P('ref', 0.3, s=0.13, pose='shrug', expr='sad', xs=[(S(46), 0.4), (F(46, 0.7), 0.18)]),
                HUD('20 000+', y=0.1, at=F(46, 0.3), sound='thud'), M(pose='shrug', expr='sad')], '#6c757d', transition=Z)
    add(S(47), [ROOM('studio', wall='#3a0ca3'), dict(type='img', path='assets/brand/logos/sk.png', x=0.3, y=0.3, s=0.18, at=F(47, 0.1)) if os.path.exists('assets/brand/logos/sk.png') else dict(type='shape', shape='circle', x=0.3, y=0.3, w=0.1, h=0.1, color='#ffbe0b'),
                dict(type='subbutton', x=0.42, y=0.6, s=0.3, text='ODBERAŤ', kf={'press': [(F(47, 0.5), 0), (F(47, 0.6), 1)], 'bell': [(F(47, 0.6), 0), (F(47, 0.9), 1)]}, sound='ding'),
                M(x=0.78, s=0.22, pose='point', look=-1, expr='grin')], '#3a0ca3', transition=X, sparkles=True)

    # ---- 48-54 Merkers (archive photo), Washington 1946, 250 million, 'voluntary contribution'
    add(S(48), [SKY(top='#283618', mid='#606c38', bottom='#a3b18a', ground='#6c584c', sun=False), *photo('ike_0.jpg', 0.32, 0.45, 0.36, rot=-3, sound='whoosh'), P('gi', 0.62, s=0.15, pose='point', expr='think'), M(pose='think', expr='wow')], '#606c38', transition=Z)
    add(S(49), [ROOM('lab', wall='#343a40'), *photo('merkers_0.jpg', 0.4, 0.46, 0.46, at=F(49, 0.2), sound='whoosh'), DATE('APRÍL', '1945', x=0.12, y=0.26, s=0.12), SIGN('MERKERS', 0.8, y=0.84), M(x=0.9, s=0.12, pose='up', expr='wow')], '#343a40', transition=X,
        cam={'z': [(S(49), 1.0), (F(49, 1.0), 1.12)]})
    add(S(50), [ROOM('lab', wall='#343a40'), *(photo('merkers2_0.jpg', 0.3, 0.42, 0.34, rot=-4) or photo('merkers_0.jpg', 0.3, 0.42, 0.34, rot=-4)), GOLDS(0.66, 0.84, 0.3, 10), dict(type='counter', x=0.66, y=0.24, size=0.07, **{'from': 0, 'to': 8307, 'dur': 1.2}, suffix=' TEHÁL', color=GOLD),
                M(x=0.92, s=0.12, pose='present', expr='wow')], '#343a40', transition=Z)
    add(S(51), [SKY(), ALPS(), BANK(0.36, 0.82, 0.38), P('gi', 0.66, s=0.16, pose='point', look=-1, expr='angry', sound='boing'), M(pose='think', expr='think')], '#90e0ef', transition=X)
    add(S(52), [SKY(top='#ffb703', mid='#ffd166', bottom='#ffe8a3', ground='#d8c99b'), dict(type='building', kind='capitol', x=0.36, y=0.8, s=0.5), DATE('ROK', '1946', x=0.72, y=0.26, s=0.13, sound='thud'),
                HUD('250 MIL. CHF', y=0.1, at=F(52, 0.7), sound='ding'), M(pose='point', look=-1, expr='wow')], '#ffd166', transition=Z)
    add(S(53), [ROOM('office', wall='#22223b'), dict(type='bars', x=0.42, y=0.66, w=0.4, h=0.36, values=[1231, 250], labels=['KÚPILO', 'VRÁTILO'], colors=[GOLD, RED], fmt='{}'),
                PU('1/5', 0.72, 0.2, 0.1, at=F(53, 0.5), sound='thud'), M(pose='shrug', expr='wow')], '#22223b', transition=X)
    add(S(54), [ROOM('office', wall='#495057'), P('swissgov', 0.4, s=0.2, pose='present', expr='smug', talk=True), PU('„DOBROVOĽNÝ PRÍSPEVOK“', 0.42, 0.12, 0.055, at=F(54, 0.5), sound='record_scratch'),
                M(pose='nono', expr='flat')], '#495057', transition=Z)

    # ---- 55-61 objection: is the wealth Nazi gold? No: exports, the franc, the gold hub today
    add(S(55), [ROOM('studio', wall='#3a0ca3'), GOLDS(0.3, 0.8, 0.22, 6), PU('NIE!', 0.6, 0.2, 0.1, at=F(55, 0.82), box=RED, color='#ffffff', sound='thud'), M(x=0.74, s=0.24, pose='nono', expr='grin')], '#3a0ca3', transition=X)
    add(S(56), [SKY(), dict(type='factory', x=0.3, y=0.8, s=0.4, smoke=True), dict(type='factory', x=0.62, y=0.8, s=0.3), M(pose='present', expr='happy')], '#90e0ef', transition=Z)
    add(S(57), [ROOM('lab'), dict(type='bars', x=0.4, y=0.66, w=0.42, h=0.36, values=[53, 47], labels=['LIEKY, CHÉMIA', 'OSTATNÉ'], colors=['#06d6a0', '#adb5bd'], fmt='{} %'),
                M(x=0.9, s=0.12, pose='point', look=-1, expr='happy')], '#e9ecef', transition=X)
    add(S(58), [SKY(top='#370617', mid='#6a040f', bottom='#d00000', ground='#6c584c', sun=False), dict(type='rain', density=0.3, angle=8, color='#ced4da'), dict(type='flagch', x=0.44, y=0.44, s=0.2, sound='pop'),
                dict(type='arrow', **{'from': (0.56, 0.6), 'to': (0.66, 0.3)}, color='#06d6a0', at=F(58, 0.7)), M(pose='cheer', expr='happy')], '#6a040f', transition=Z)
    add(S(59), [ROOM('office', wall='#22223b'), *photo('snb_0.jpg', 0.3, 0.44, 0.36, rot=-3), dict(type='counter', x=0.68, y=0.32, size=0.08, **{'from': 0, 'to': 2300, 'dur': 1.3}, prefix='+', suffix=' t', color=GOLD, at=F(59, 0.6)),
                DATE('ROK', '2023', x=0.68, y=0.62, s=0.12), M(x=0.92, s=0.12, pose='up', expr='wow')], '#22223b', transition=X)
    add(S(60), [ROOM('lab', wall='#370617'), *photo('goldbar_0.jpg', 0.3, 0.45, 0.34, rot=-3), GOLDS(0.66, 0.84, 0.28, 6, swiss=True, at=F(60, 0.6), sound='ding'),
                HUD('~1/3 SVETA', y=0.1, at=F(60, 0.3), sound='ding'), M(pose='present', expr='wow')], '#370617', transition=Z)
    add(S(61), [ROOM('studio', wall='#3a0ca3'), GOLDS(0.42, 0.7, 0.26, 1, swiss=True, sound='pop'), M(x=0.74, s=0.24, pose='point', look=-1, expr='smug')], '#3a0ca3', transition=X, sparkles=True)

    # ---- 62-75 the night guard; the papers; the investigation; asylum; the 1998 settlement; the question
    add(S(62), [ROOM('library'), dict(type='scroll', x=0.42, y=0.45, s=0.3), PU('TICHO', 0.42, 0.13, 0.07, at=F(62, 0.5), sound='thud'), M(pose='shrug', expr='flat')], '#e9d8a6', transition=Z)
    add(S(63), [SKY(top='#020314', mid='#03045e', bottom='#0077b6', ground='#343a40', sun=False, stars=True), dict(type='city', y=0.82, color='#343a40', rows=2), DATE('JANUÁR', '1997', x=0.2, y=0.26, s=0.13, sound='pop'),
                SIGN('ZÜRICH', 0.8, y=0.84), M(pose='think', expr='wow')], '#03045e', transition=X, cam={'z': [(S(63), 1.0), (F(63, 1.0), 1.1)]})
    add(S(64), [ROOM('office', wall='#1b263b'), P('guard', 0.24, s=0.16, pose='point', expr='wow', xs=[(S(64), 0.1), (F(64, 0.5), 0.26)]), dict(type='shredder', x=0.56, y=0.64, s=0.24, kf={'shred': [(S(64), 1)]}, sound='whoosh'),
                dict(type='crate', x=0.78, y=0.82, s=0.14, label='SPISY'), M(x=0.92, s=0.12, pose='shrug', expr='wow')], '#1b263b', transition=Z)
    add(S(65), [ROOM('office', wall='#1b263b'), dict(type='scroll', x=0.4, y=0.42, s=0.3, kf={'open': [(S(65), 0), (F(65, 0.4), 1)]}), HUD('RÍŠSKA BANKA', y=0.1, at=F(65, 0.5), sound='ding'), M(pose='nono', expr='wow')], '#1b263b', transition=X)
    add(S(66), [ROOM('office', wall='#1b263b'), dict(type='scroll', x=0.36, y=0.42, s=0.26), P('fam1', 0.66, s=0.13, pose='present', expr='happy', at=F(66, 0.3), out=F(66, 0.6)), HUD('ÚSPORY Z 30. ROKOV', y=0.1, at=F(66, 0.7), sound='ding'),
                M(pose='think', expr='sad')], '#1b263b', transition=Z)
    add(S(67), [ROOM('library'), dict(type='shredder', x=0.42, y=0.62, s=0.26, kf={'shred': [(S(67), 1)]}), PU('ZAKÁZANÉ', 0.42, 0.13, 0.07, at=F(67, 0.6), box=RED, color='#ffffff', sound='thud'), M(pose='nono', expr='angry')], '#e9d8a6', transition=X)
    add(S(68), [ROOM('office', wall='#1b263b'), dict(type='shredder', x=0.3, y=0.62, s=0.22, kf={'shred': [(S(68), 1)], 'save': [(S(68), 0), (F(68, 0.3), 1)]}),
                P('guard', 0.5, s=0.16, pose='present', expr='happy', xs=[(F(68, 0.3), 0.42), (F(68, 0.9), 0.7)], sound='whoosh'), dict(type='newsmic', x=0.86, y=0.5, s=0.2, at=F(68, 0.7)), M(x=0.92, s=0.1, pose='cheer', expr='grin', at=F(68, 0.4))], '#1b263b', transition=Z)
    add(S(69), [ROOM('office', wall='#495057'), P('guard', 0.36, s=0.17, pose='shrug', expr='sad'), P('cop', 0.62, s=0.17, pose='point', look=-1, expr='angry', at=F(69, 0.35), sound='boing'),
                PU('VYŠETRUJÚ JEHO', 0.46, 0.12, at=F(69, 0.45), box=RED, color='#ffffff', sound='thud')], '#495057', transition=X)
    add(S(70), [SKY(), dict(type='sea', y=0.72), dict(type='ship', x=0.42, y=0.7, s=0.26, xs=[(S(70), 0.2), (F(70, 1.0), 0.66)], sound='whoosh'), SIGN('USA', 0.86, y=0.7), HUD('POLITICKÝ AZYL', y=0.1, at=F(70, 0.6), sound='ding'),
                M(pose='wave', expr='sad')], '#90e0ef', transition=Z)
    add(S(71), [SKY(), ALPS(), *[dict(type='shape', shape='circle', x=0.2 + 0.1 * i, y=0.52 + 0.03 * (i % 2), w=0.04 + 0.01 * i, h=0.04 + 0.01 * i, color='#868e96', at=F(71, 0.1 * i), xs=[(F(71, 0.1 * i), 0.2 + 0.1 * i), (F(71, 1.0), 0.3 + 0.12 * i)]) for i in range(5)],
                M(pose='up', expr='wow')], '#90e0ef', transition=X)
    add(S(72), [ROOM('office', wall='#22223b'), DATE('AUGUST', '1998', x=0.16, y=0.28, s=0.12, sound='pop'), BANK(0.36, 0.86, 0.32), BANK(0.56, 0.86, 0.26),
                PU('1,25 MILIARDY $', 0.6, 0.26, 0.06, box=GOLD, at=F(72, 0.6), sound='ding'), M(x=0.9, s=0.12, pose='up', expr='wow')], '#22223b', transition=Z)
    add(S(73), [ROOM('office', wall='#495057'), P('lawyer', 0.32, s=0.17, pose='rant', expr='angry', talk=True), P('banker', 0.62, s=0.17, pose='shrug', expr='wow'), PU('ŽALOBY + BOJKOT', 0.46, 0.12, at=F(73, 0.5), sound='thud')], '#495057', transition=X)
    add(S(74), [ROOM('office', wall='#22223b'), VAULT(0.36, 0.44, 0.44, kf={'open': [(S(74), 1), (F(74, 1.0), 0)]}), M(pose='think', expr='flat')], '#22223b', transition=Z, cam={'z': [(S(74), 1.0), (F(74, 1.0), 1.12)]})
    add(S(75), [ROOM('office', wall='#1b263b'), dict(type='shredder', x=0.3, y=0.62, s=0.22, kf={'shred': [(S(75), 1)]}), P('guard', 0.5, s=0.16, pose='think', expr='think'),
                PU('MLČAŤ?', 0.42, 0.12, 0.08, at=F(75, 0.3), sound='boing'), M(x=0.78, s=0.22, pose='point', look=-1, expr='think')], '#1b263b', transition=X)

    for s_ in sc:
        s_['items'] = [i for i in s_['items'] if i]
        for i in s_['items']:
            if i.get('sound') is None: i.pop('sound', None)
    grey = {'shirt': '#6c757d', 'hair': '#343a40', 'tie': '#212529'}
    mas = {'host': {'shirt': '#ffbe0b', 'hair': '#2b1a12'}, 'thief': {'shirt': '#343a40', 'hair': '#212529', 'hat': 'bandana'},
           'banker': {'shirt': '#212529', 'hair': '#adb5bd', 'tie': '#d62828', 'glasses': True}, 'client': {'shirt': '#4361ee', 'hair': '#6f4518'},
           'prof': {'shirt': '#8d99ae', 'hair': '#495057', 'glasses': True, 'beard': '#495057'}, 'cop': {'shirt': '#1d3557', 'hair': '#212529', 'hat': 'police'},
           'rich': {'shirt': '#7b2cbf', 'hair': '#e9c46a', 'hat': 'tophat'}, 'fam1': {'shirt': '#e76f51', 'hair': '#3d2b1f'}, 'fam2': {'shirt': '#2a9d8f', 'hair': '#3d2b1f', 'beard': '#3d2b1f'},
           'kid': {'shirt': '#4cc9f0', 'hair': '#3d2b1f'}, 'germ': {**grey, 'hat': 'tophat'}, 'port': {'shirt': '#2d6a4f', 'hair': '#212529', 'hat': 'cap'},
           'czech': {'shirt': '#264653', 'hair': '#6c757d', 'glasses': True, 'tie': '#1d3557'}, 'vichy': {'shirt': '#1d3557', 'hair': '#adb5bd', 'tie': '#e63946'},
           'ref': {'shirt': '#8d6e63', 'hair': '#3d2b1f', 'hat': 'cap'}, 'gi': {'shirt': '#606c38', 'hair': '#6f4518', 'hat': 'hardhat'}, 'gi2': {'shirt': '#606c38', 'hair': '#212529', 'hat': 'hardhat'},
           'swissgov': {'shirt': '#343a40', 'hair': '#e9ecef', 'tie': '#d62828'}, 'guard': {'shirt': '#1d3557', 'hair': '#6f4518', 'hat': 'cap', 'badge': True},
           'lawyer': {'shirt': '#2b2d42', 'hair': '#6f4518', 'tie': '#4361ee'}}
    return dict(format='long', mascots=mas, music={'level': 0.07}, scenes=sc)


def main(lang='sk'):
    json.dump(build(lang), open(f'videos/svajcizlato_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0); print('ok svajcizlato', lang)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'sk')
