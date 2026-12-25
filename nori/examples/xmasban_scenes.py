#!/usr/bin/env python3
"""Two Slovak Nori Shorts that follow the long 'Kto vymyslel Vianoce?' (xmaslong): xmasban (the fine for Christmas) and xmasspace (Jingle Bells on Gemini 6).
python3 examples/xmasban_scenes.py sk | python3 examples/xmasspace_scenes.py sk      sources: meta.json of both"""
import json, sys
RED, YEL, NIGHT = '#e63946', '#ffbe0b', '#03045e'


def build(slug, lang='sk'):
    W_ = json.load(open(f'videos/{slug}_{lang}/audio/vo.words.json', encoding='utf8')); span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    for n in range(12):
        if n not in span and n - 1 in span: a, b = span[n - 1]; span[n] = (b + .1, b + 2.5)
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': .5, 'y': .99, 's': .34, **k}); P = lambda who, x, **k: dict(type='mascot', who=who, x=x, **{'y': .99, 's': .3, 'talk': False, **k}); E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda t, y=.1, size=.075, **k: dict(type='punch', text=t, x=.5, y=y, size=size, **{'box': YEL, 'rot': -3, **k}); HUD = lambda v, y=.1, **k: dict(type='hud', value=v, label='', x=.5, y=y, **{'size': .045, **k}); DATE = lambda m, d, x=.5, y=.3, s=.36, **k: dict(type='datepage', text=m, day=d, x=x, y=y, s=s, **k)
    SKY = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, **{'top': NIGHT, 'mid': '#023e8a', 'bottom': '#0077b6', 'sun': False, 'stars': True, 'horizon': .44, 'ground': '#e9f5f9', **k}); GREY = lambda **k: SKY(**{'top': '#6c757d', 'mid': '#adb5bd', 'bottom': '#dee2e6', 'stars': False, **k})
    HOUSE = lambda x, s=.4, **k: dict(type='building', kind='house', x=x, y=.45, s=s, **{'color': '#ffd6a5', **k}); TREE = lambda x, s=.36, **k: dict(type='xmastree', style='candles', x=x, y=.44, s=s, **k)
    ROOM = lambda kind='room', **k: dict(type='room', kind=kind, **k); SPACE = lambda **k: dict(type='space', nebula='#3a0ca3', shooting=False, **k); SHIP = lambda x=.5, y=.3, s=.34, **k: dict(type='rocket', x=x, y=y, s=s, angle=60, thrust=0, **k); EARTH = lambda **k: dict(type='globe', x=.14, y=.62, s=.7, spin=.06, **k); JAIL = lambda x, **k: dict(type='jail', x=x, y=.76, w=.42, h=.42, **k)
    sc = []
    def add(at, items, bg=NIGHT, tr='cut', z=(1.0, 1.1), **k):
        n = at['sent'] if at else 0; t0 = at or S(0); sc.append(dict(**({'at': at} if at else {}), bg=bg, pattern='none', sparkles=k.pop('sparkles', False), items=items, cam={'z': [(t0, z[0]), (F(n, 1.0), z[1])]}, **({'transition': tr} if at else {}), **k))
    if slug == 'xmasban':
        add(None, [SKY(instant=True), TREE(.3, .5, instant=True), dict(type='jail', x=.3, y=.29, w=.42, h=.34, instant=True), E('🪙', .72, .24, .17, instant=True, wobble=10, wobble_hz=3), PU('POKUTA?!', y=.09, size=.1, instant=True, box=RED, color='#ffffff'), M(pose='shrug', expr='wow', instant=True, sound='record_scratch')], zoom=.05)
        add(F(0, .55), [SKY(), HOUSE(.28), P('kid', .24, s=.22, y=.98, pose='cheer', expr='grin'), P('pur', .72, s=.34, pose='rant', expr='angry', sound='boing'), E('🪙', .47, .33, .12, at=F(0, .75), sound='ding')])
        add(S(1), [GREY(), dict(type='building', kind='capitol', x=.36, y=.45, s=.9), DATE('ROK', '1647', x=.76, y=.2, s=.27, sound='thud'), M(x=.7, s=.28, pose='point', look=-1, expr='wow')], '#6c757d', 'whip')
        add(F(1, .32), [ROOM(wall='#495057'), TREE(.5, .46), PU('ZRUŠENÉ!', y=.1, size=.09, box=RED, color='#ffffff', sound='thud'), P('pur', .5, pose='nono', expr='angry')], '#495057')
        add(F(1, .55), [GREY(), *[HOUSE(x, .34, color=c, at=F(1, .55, .15 * i), sound='pop') for i, (x, c) in enumerate(((.18, '#ffd6a5'), (.5, '#bde0fe'), (.82, '#ffc8dd')))], HUD('OTVORENÉ', y=.1, at=F(1, .7), sound='ding'), M(pose='shrug', expr='flat')], '#6c757d', 'whip')
        add(S(2), [ROOM('library'), dict(type='scroll', x=.5, y=.27, s=.5, kf={'open': [(S(2), 0), (F(2, .4), 1)]}, sound='whoosh'), E('🚫', .5, .28, .22, at=F(2, .6), sound='thud'), P('pur', .28, pose='rant', expr='angry', talk=True), M(x=.76, s=.26, pose='think', expr='think')], '#e9d8a6', 'zoom')
        add(S(3), [GREY(), HOUSE(.36, .62, color='#ffd6a5'), PU('ZATVORENÉ', y=.09, at=F(3, .4), sound='pop'), P('p1', .34, pose='hips', expr='smug'), M(x=.8, s=.24, pose='up', expr='happy')], '#6c757d', 'whip')
        add(F(3, .66), [GREY(), HOUSE(.36, .62), P('p1', .34, pose='shrug', expr='sad'), JAIL(.34, sound='thud'), P('pur', .8, s=.28, pose='point', look=-1, expr='angry')], '#6c757d')
        add(S(4), [GREY(), HOUSE(.2, .4), HOUSE(.8, .4, color='#bde0fe'), *[P(w, x, s=.24, pose='rant', expr='angry', talk=True, at=F(4, .05 * i), **({'sound': 'boing'} if i == 0 else {})) for i, (w, x) in enumerate((('p1', .18), ('p2', .5), ('mom', .82)))], PU('VZBURA!', y=.1, size=.1, box=RED, color='#ffffff', sound='thud')], '#6c757d', 'zoom', (1.0, 1.16))
        add(F(4, .62), [SKY(), HOUSE(.26, .46), HOUSE(.74, .46, color='#bde0fe'), *[E('🌿', x, y, .12, at=F(4, .62, .12 * i), wobble=8, wobble_hz=2, sound='pop') for i, (x, y) in enumerate(((.15, .22), (.36, .3), (.63, .22), (.85, .3)))], P('p1', .3, s=.27, pose='cheer', expr='grin'), P('mom', .7, s=.27, pose='cheer', expr='grin')], sparkles=True)
        add(S(5), [SKY(ground='#ced4da'), HOUSE(.2, .36, color='#adb5bd'), HOUSE(.5, .4, color='#ced4da'), HOUSE(.82, .36, color='#adb5bd'), PU('BOSTON', y=.08), HUD('22 ROKOV', y=.2, at=F(5, .5), sound='ding'), M(pose='shrug', expr='wow')], NIGHT, 'whip')
        add(S(6), [SKY(ground='#ced4da'), TREE(.22, .34), P('kid', .24, s=.23, pose='cheer', expr='grin', out=F(6, .45)), P('kid', .24, s=.23, pose='shrug', expr='sad', at=F(6, .45)), P('pur', .72, s=.33, pose='point', look=-1, expr='angry', sound='boing'), *[E('🪙', .3 + .1 * i, .17, .1, at=F(6, .45, .1 * i), sound='ding') for i in range(5)]])
        add(S(7), [SKY(), dict(type='church', x=.84, y=.44, s=.34), HOUSE(.16, .32), TREE(.5, .46, kf={'lights': [(S(7), 0), (F(7, .2), 1)]}), M(pose='cheer', expr='grin', sound='choir')], NIGHT, 'zoom', sparkles=True)
        add(F(7, .33), [ROOM('studio'), DATE('DEC', '25', x=.5, y=.29, s=.44, sound='thud'), E('❓', .8, .16, .16, at=F(7, .42), wobble=10, wobble_hz=3, sound='boing'), M(pose='think', expr='smug')], '#3a0ca3')
    else:
        add(None, [SPACE(instant=True), EARTH(instant=True), SHIP(.4, .33, .36, instant=True), dict(type='sleigh', x=.7, y=.17, s=.52, n=8, instant=True), PU('VIANOCE VO VESMÍRE?', y=.07, size=.06, instant=True, box=RED, color='#ffffff'), M(pose='up', expr='wow', instant=True, sound='record_scratch')], '#070818', zoom=.05)
        add(F(0, .55), [SPACE(), EARTH(), SHIP(.5, .28, .42), *[E(e, x, y, .11, at=F(0, .6, .12 * i), wobble=10, wobble_hz=3, sound='ding') for i, (e, x, y) in enumerate((('🎵', .24, .14), ('🔔', .78, .16), ('🎵', .82, .38)))], M(pose='shrug', expr='grin')], '#070818')
        add(S(1), [SPACE(), EARTH(), DATE('DEC', '1965', x=.72, y=.17, s=.28, sound='thud'), SHIP(.5, .33, .34, xs=[(S(1), .1), (F(1, 1.0), .56)], sound='whoosh'), HUD('GEMINI 6', y=.07, at=F(1, .4), sound='ding')], '#070818', 'whip')
        add(S(2), [ROOM('studio'), P('a1', .3, pose='rant', expr='wow', talk=True, sound='boing'), P('a2', .72, pose='point', expr='wow'), E('📻', .5, .3, .2, wobble=10, wobble_hz=5)], '#14213d', 'zoom')
        add(F(2, .55), [SPACE(), E('❓', .5, .26, .34, wobble=8, wobble_hz=3, sound='thud'), PU('NEZNÁMY OBJEKT', y=.08, size=.07, box=RED, color='#ffffff'), M(pose='up', expr='wow')], '#070818')
        add(S(3), [SPACE(), EARTH(), *[E('🔴', .14 + .103 * i, .2 + .05 * (i % 2), .085, at=F(3, .4, .09 * i), sound='pop') for i in range(8)], HUD('8 MODULOV', y=.09, at=F(3, .6), sound='ding'), M(pose='think', expr='think')], '#070818', 'whip')
        add(S(4), [SPACE(), E('👨‍🚀', .5, .25, .3, out=F(4, .5)), M(pose='shrug', expr='flat', out=F(4, .5))], '#070818')
        add(F(4, .5), [SPACE(), dict(type='sleigh', x=.5, y=.24, s=.8, n=8, xs=[(F(4, .5), .4), (F(4, 1.0), .58)], sound='whoosh'), P('santa', .5, s=.36, pose='cheer', expr='grin', sound='choir')], '#070818', 'zoom', sparkles=True)
        add(S(5), [ROOM('studio'), E('📻', .5, .28, .36, wobble=8, wobble_hz=6, sound='pop'), *[E('🎵', x, y, .1, at=F(5, .4, .15 * i), wobble=12, wobble_hz=3, sound='ding') for i, (x, y) in enumerate(((.16, .18), (.84, .14), (.2, .38)))], E('🔔', .82, .36, .15, at=F(5, .78), wobble=16, wobble_hz=5, sound='ding'), M(pose='think', expr='wow')], '#3d405b', 'whip')
        add(S(6), [SPACE(), PU('JINGLE BELLS!', y=.09, size=.085, sound='ding'), P('a1', .3, pose='cheer', expr='grin'), P('a2', .72, pose='cheer', expr='grin'), E('🔔', .5, .3, .2, wobble=16, wobble_hz=5)], '#070818', 'zoom', sparkles=True)
        add(F(6, .4), [ROOM(wall='#264653'), dict(type='gift', x=.5, y=.38, s=.3, sound='pop'), E('🔔', .5, .17, .15, at=F(6, .6), wobble=12, wobble_hz=4, sound='ding'), E('🤫', .8, .2, .15, at=F(6, .72), sound='boing'), P('a1', .3, pose='hips', expr='smug'), P('a2', .72, pose='shrug', expr='smug')], '#264653')
        add(S(7), [SKY(top='#ffb703', mid='#ffd166', bottom='#ffe8a3', stars=False, ground='#d8c99b'), dict(type='building', kind='museum', x=.45, y=.45, s=.95), HUD('WASHINGTON', y=.08, at=F(7, .6), sound='ding'), M(x=.72, s=.28, pose='point', look=-1, expr='happy')], '#ffd166', 'whip')
        add(S(8), [ROOM(wall='#9d0208'), P('santa', .5, s=.38, pose='hips', expr='smug', sound='pop'), E('❓', .8, .2, .18, at=F(8, .4), wobble=10, wobble_hz=3, sound='boing')], '#9d0208', 'zoom')
        add(F(8, .62), [ROOM('studio'), DATE('DEC', '25', x=.5, y=.28, s=.4, sound='thud'), M(pose='cheer', expr='grin')], '#3a0ca3')
    mas = {'host': {'shirt': YEL, 'hair': '#2b1a12'}, 'santa': {'shirt': '#d62828', 'beard': '#ffffff', 'hat': 'santa'}, 'pur': {'shirt': '#212529', 'hair': '#495057', 'hat': 'tophat'}, 'p1': {'shirt': '#ff006e', 'hair': '#6f4518'}, 'p2': {'shirt': '#2a9d8f', 'hair': '#6f4518', 'beard': '#6f4518'},
           'mom': {'shirt': '#e76f51', 'hair': '#6f4518'}, 'kid': {'shirt': '#4cc9f0', 'hair': '#e9c46a'}, 'a1': {'shirt': '#dee2e6', 'hair': '#6f4518'}, 'a2': {'shirt': '#ced4da', 'hair': '#212529'}}
    return dict(format='short', mascots=mas, music={'level': .08}, tail=.3, scenes=sc)


def main(slug): json.dump(build(slug), open(f'videos/{slug}_sk/scenes.json', 'w'), ensure_ascii=False, indent=0); print('ok', slug)
if __name__ == '__main__': main('xmasban')
