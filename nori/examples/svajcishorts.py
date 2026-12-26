"""Three Slovak Nori Shorts after the long 'Švajčiarsko kúpilo zlato od Hitlera. Prečo?' (svajcizlato), 9:16.
svajcistraznik (SHORT 1, the guard and the shredder), svajcivolba (SHORT 2, you run the Swiss National Bank in 1940: buy?), svajcicislo (SHORT 3, one fifth).
python3 examples/svajcistraznik_scenes.py sk (etc.)   Facts and sources: meta.json of each; same independent reviews as the long."""
import json, os
RED, GOLD, SWISS, NIGHT = '#e63946', '#ffd166', '#d62828', '#14213d'
PH = 'assets/photos/swiss/'


def build(slug, lang='sk'):
    W_ = json.load(open(f'videos/{slug}_{lang}/audio/vo.words.json', encoding='utf8')); span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    for n in range(12):
        if n not in span and n - 1 in span: a, b = span[n - 1]; span[n] = (b + .1, b + 2.5)
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': .5, 'y': .99, 's': .34, **k}); P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': .99, 's': .3, 'talk': False, **k})
    PU = lambda t, y=.1, size=.075, **k: dict(type='punch', text=t, x=.5, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k}); HUD = lambda v, y=.1, **k: dict(type='hud', value=v, label='', x=.5, y=y, **{'size': .045, **k})
    DATE = lambda m, d, x=.5, y=.3, s=.34, **k: dict(type='datepage', text=m, day=d, x=x, y=y, s=s, **k)
    ROOM = lambda kind='office', **k: dict(type='room', kind=kind, **k); GOLDS = lambda x, y, s, n=6, **k: dict(type='goldbar', x=x, y=y, s=s, n=n, **k)
    VAULT = lambda x, y, s, **k: dict(type='vault', x=x, y=y, s=s, **k); SHRED = lambda x, y, s, **k: dict(type='shredder', x=x, y=y, s=s, **k)
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'horizon': .46, 'sun_x': .75, 'sun_y': .1, 'sun_r': .05, 'ground': '#a7c957', **k})
    NSKY = lambda **k: SKY(**{'top': '#020314', 'mid': '#03045e', 'bottom': '#0077b6', 'sun': False, 'stars': True, 'ground': '#343a40', **k})
    BANK = lambda x=.5, y=.46, s=.8, **k: dict(type='building', kind='museum', x=x, y=y, s=s, **{'color': '#e9ecef', **k})
    sc = []
    def add(at, items, bg=NIGHT, tr='cut', z=(1.0, 1.1), **k):
        n = at['sent'] if at else 0; t0 = at or S(0); sc.append(dict(**({'at': at} if at else {}), bg=bg, pattern='none', sparkles=k.pop('sparkles', False), items=[i for i in items if i], cam={'z': [(t0, z[0]), (F(n, 1.0), z[1])]}, **({'transition': tr} if at else {}), **k))
    if slug == 'svajcistraznik':
        add(None, [ROOM(wall='#1b263b', instant=True), SHRED(.5, .34, .5, instant=True, kf={'shred': [(None, 1)], 'save': [(None, 0), (F(0, .45), 1)]}), PU('VYŠETROVALI JEHO?!', y=.08, size=.07, instant=True, box=RED, color='#ffffff'),
                   P('guard', .3, s=.3, pose='point', expr='wow', instant=True), M(x=.76, s=.3, pose='shrug', expr='wow', instant=True, sound='record_scratch')], '#1b263b', zoom=.05)
        add(F(0, .55), [ROOM(wall='#495057'), P('guard', .3, s=.3, pose='shrug', expr='sad'), P('cop', .72, s=.3, pose='point', look=-1, expr='angry', sound='boing'), HUD('POLÍCIA', y=.1)], '#495057')
        add(S(1), [NSKY(), dict(type='city', y=.46, color='#343a40', rows=2), DATE('ROK', '1997', x=.28, y=.2, s=.26, sound='thud'), dict(type='signpost', text='ZÜRICH', x=.74, y=.42, s=.3), M(pose='think', expr='wow')], '#03045e', 'whip')
        add(F(1, .45), [ROOM(wall='#1b263b'), SHRED(.56, .32, .44, kf={'shred': [(F(1, .45), 1)]}, sound='whoosh'), dict(type='crate', x=.24, y=.42, s=.24, label='SPISY'), P('guard', .3, s=.3, pose='point', expr='wow', xs=[(F(1, .45), .14), (F(1, 1.0), .3)])], '#1b263b', 'zoom')
        add(S(2), [ROOM('library'), dict(type='scroll', x=.5, y=.26, s=.6, kf={'open': [(S(2), 0), (F(2, .3), 1)]}), HUD('RÍŠSKA BANKA', y=.08, at=F(2, .2), sound='ding'), HUD('ÚČTY OBETÍ', y=.42, at=F(2, .65), sound='ding'), M(pose='nono', expr='wow')], '#e9d8a6', 'whip')
        add(S(3), [ROOM(wall='#1b263b'), SHRED(.25, .36, .34, kf={'shred': [(S(3), 1)], 'save': [(S(3), 0), (F(3, .25), 1)]}), P('guard', .55, s=.28, pose='present', expr='happy', xs=[(F(3, .25), .45), (F(3, .8), .66)], sound='whoosh'),
                    dict(type='newsmic', x=.86, y=.3, s=.4, at=F(3, .7))], '#1b263b', 'zoom')
        add(S(4), [ROOM(wall='#495057'), P('guard', .3, s=.3, pose='shrug', expr='sad'), P('cop', .72, s=.3, pose='point', look=-1, expr='angry'), PU('BANKOVÉ TAJOMSTVO', y=.09, size=.055, at=F(4, .5), box=RED, color='#ffffff', sound='thud')], '#495057', 'whip')
        add(S(5), [SKY(), dict(type='sea', y=.48), dict(type='ship', x=.5, y=.46, s=.6, xs=[(S(5), .3), (F(5, 1.0), .66)], sound='whoosh'), HUD('POLITICKÝ AZYL', y=.1, at=F(5, .5), sound='ding'), M(pose='wave', expr='sad', s=.3)], '#90e0ef', 'zoom')
        add(S(6), [ROOM(wall='#22223b'), DATE('ROK', '1998', x=.24, y=.17, s=.24), BANK(.6, .44, .6), PU('1,25 MILIARDY $', y=.3, size=.07, box=GOLD, at=F(6, .7), sound='ding'), M(s=.3, pose='up', expr='wow')], '#22223b', 'whip')
        add(S(7), [ROOM(wall='#22223b'), VAULT(.5, .26, .6, kf={'open': [(S(7), 0), (F(7, .4), 1)]}), GOLDS(.5, .46, .5, 6, text='1937', swiss=True), M(s=.3, pose='think', expr='smug')], '#22223b', 'zoom', sparkles=True)
    elif slug == 'svajcivolba':
        add(None, [ROOM(wall='#22223b', instant=True), GOLDS(.5, .44, .62, 6, swiss=False, text='1937', instant=True), PU('KÚPIŠ TO?', y=.09, size=.1, instant=True, box=RED, color='#ffffff'), M(s=.32, pose='think', expr='wow', instant=True, sound='record_scratch')], '#22223b', zoom=.05)
        add(F(0, .5), [ROOM(wall='#3d405b'), DATE('ROK', '1940', x=.24, y=.17, s=.24, sound='thud'), P('germ', .3, s=.3, pose='present', expr='smug'), GOLDS(.62, .44, .3, 3, sound='ding'), M(x=.8, s=.26, pose='think', expr='think')], '#3d405b', 'whip')
        add(S(1), [ROOM(wall='#e9c46a'), P('germ', .3, s=.3, pose='present', expr='happy'), dict(type='flagch', x=.7, y=.22, s=.3, sound='pop'), PU('MARKY? NIE.', y=.4, size=.06, at=F(1, .5), box=RED, color='#ffffff', sound='thud')], '#e9c46a', 'zoom')
        add(S(2), [ROOM(wall='#2d6a4f'), PU('ÁNO', y=.08, size=.09, box='#06d6a0'), GOLDS(.3, .44, .3, 6), dict(type='factory', x=.7, y=.46, s=.5, at=F(2, .5), sound='pop'), M(x=.5, s=.3, pose='shrug', expr='flat')], '#2d6a4f', 'whip')
        add(S(3), [ROOM(wall='#6a040f'), PU('NIE', y=.08, size=.09, box=RED, color='#ffffff'), P('germ', .5, s=.34, pose='rant', expr='angry', talk=True, sound='boing'), M(x=.82, s=.24, pose='shrug', expr='wow')], '#6a040f', 'zoom')
        add(S(4), [ROOM(wall='#3d405b'), *[dict(type='signpost', text=t_, x=x, y=.42, s=.32, at=F(4, .5 + .15 * i), sound='pop') for i, (t_, x) in enumerate((('BELGICKO', .28), ('HOLANDSKO', .72)))],
                   GOLDS(.5, .24, .3, 3, text='1937'), PU('UKRADNUTÉ', y=.08, size=.07, at=F(4, .4), box=RED, color='#ffffff', sound='thud'), M(s=.3, pose='nono', expr='wow')], '#3d405b', 'whip')
        add(S(5), [ROOM('studio', wall='#7209b7'), PU('KUPUJEŠ ĎALEJ?', y=.12, size=.08, box=RED, color='#ffffff', sound='ding'), GOLDS(.5, .44, .4, 6), M(s=.32, pose='think', expr='think')], '#7209b7', 'zoom', z=(1.0, 1.16))
        add(S(6), [ROOM('studio', wall='#7209b7'), PU('ÁNO / NIE?', y=.12, size=.08), dict(type='scroll', x=.5, y=.3, s=.5), M(s=.32, pose='point', expr='grin', sound='pop')], '#7209b7', 'whip', sparkles=True)
    else:
        add(None, [ROOM(wall='#22223b', instant=True), dict(type='bars', x=.5, y=.42, w=.7, h=.26, values=[1231, 250], labels=['KÚPILO', 'VRÁTILO'], colors=[GOLD, RED], fmt='{}', instant=True), PU('IBA PÄTINA?', y=.08, size=.09, instant=True, box=RED, color='#ffffff'),
                   M(s=.32, pose='shrug', expr='wow', instant=True, sound='record_scratch')], '#22223b', zoom=.05)
        add(F(0, .5), [ROOM(wall='#22223b'), BANK(.5, .44, .7), PU('1 231 000 000 CHF', y=.12, size=.06, box=GOLD, at=F(0, .6), sound='ding'), M(s=.3, pose='up', expr='wow')], '#22223b', 'whip')
        add(S(1), [ROOM('lab', wall='#370617'), dict(type='fire', x=.3, y=.46, s=.34), GOLDS(.3, .36, .3, 3, kf={'melt': [(S(1), 0), (F(1, .4), 1)]}), GOLDS(.7, .3, .34, 1, text='1936', at=F(1, .7), sound='thud'), GOLDS(.7, .44, .34, 1, text='1937', at=F(1, .85), sound='thud'),
                   M(x=.5, y=1.02, s=.26, pose='nono', expr='wow')], '#370617', 'zoom')
        add(S(2), [ROOM('lab', wall='#343a40'), dict(type='img', path=PH + 'ike_0.jpg', x=.5, y=.24, s=.62, rot=-2, sound='whoosh') if os.path.exists(PH + 'ike_0.jpg') else None, dict(type='flagch', x=.78, y=.44, s=.16), M(x=.5, s=.3, pose='think', expr='think')], '#343a40', 'whip')
        add(S(3), [SKY(top='#ffb703', mid='#ffd166', bottom='#ffe8a3', ground='#d8c99b'), dict(type='building', kind='capitol', x=.5, y=.46, s=.9), DATE('ROK', '1946', x=.24, y=.14, s=.22, sound='thud'), PU('250 000 000 CHF', y=.28, size=.06, box=GOLD, at=F(3, .7), sound='ding')], '#ffd166', 'zoom')
        add(S(4), [ROOM(wall='#22223b'), dict(type='bars', x=.5, y=.42, w=.7, h=.26, values=[1231, 250], labels=['KÚPILO', 'VRÁTILO'], colors=[GOLD, RED], fmt='{}'), PU('1/5', y=.08, size=.12, at=F(4, .4), sound='thud'), M(s=.3, pose='shrug', expr='wow')], '#22223b', 'whip')
        add(S(5), [ROOM(wall='#495057'), P('swissgov', .5, s=.32, pose='present', expr='smug', talk=True), PU('„DOBROVOĽNÝ PRÍSPEVOK“', y=.1, size=.05, at=F(5, .55), sound='record_scratch')], '#495057', 'zoom')
        add(S(6), [ROOM(wall='#22223b'), VAULT(.5, .26, .6, kf={'open': [(S(6), 0), (F(6, .4), 1)]}), GOLDS(.5, .46, .5, 6, text='1937', swiss=True), M(s=.3, pose='think', expr='smug')], '#22223b', 'whip', sparkles=True)
    grey = {'shirt': '#6c757d', 'hair': '#343a40', 'tie': '#212529'}
    mas = {'host': {'shirt': '#ffbe0b', 'hair': '#2b1a12'}, 'guard': {'shirt': '#1d3557', 'hair': '#6f4518', 'hat': 'cap', 'badge': True}, 'cop': {'shirt': '#1d3557', 'hair': '#212529', 'hat': 'police'},
           'germ': {**grey, 'hat': 'tophat'}, 'gi': {'shirt': '#606c38', 'hair': '#6f4518', 'hat': 'hardhat'}, 'swissgov': {'shirt': '#343a40', 'hair': '#e9ecef', 'tie': '#d62828'}}
    return dict(format='short', mascots=mas, music={'level': .08}, tail=.3, scenes=sc)


def main(slug, lang='sk'): json.dump(build(slug, lang), open(f'videos/{slug}_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0); print('ok', slug)
