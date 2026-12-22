"""Nori Short: 'Chewing gum kicks out a song stuck in your head' (EN Get New Infos + SK Naučíme sa). python3 examples/earworm_scenes.py en|sk
Trend: Christmas-song season (Mariah Carey in Wikipedia EN top-read, 2026-12-21); no song title, artist or lyrics in the video.
Sources: University of Reading press release 22 Apr 2015 (98 volunteers, 3 minutes, gum = fewer thoughts of the song and about a third less
'hearing' it; over 90 % get earworms at least weekly in a poll); Beaman et al. 2015, Quarterly Journal of Experimental Psychology
'Want to block earworms from conscious awareness? B(u)y gum!'. Frame 0: Nori with a music note circling his head + a pink gum bubble pops.
Try it yourself segment. Loop: the last line 'So next time a song won't leave, try it yourself:' flows into the first line."""
import json, sys
TR = {'STUCK!': 'ZASEKNUTÁ!', '90 %': '90 %', 'EARWORM': 'UŠNÝ ČERV', '3 MIN': '3 MIN', 'NO GUM': 'BEZ ŽUVAČKY', 'GUM': 'ŽUVAČKA',
      '-1/3': '-1/3', 'INNER VOICE': 'VNÚTORNÝ HLAS', 'TRY IT': 'SKÚS TO', '98 PEOPLE': '98 ĽUDÍ'}


def build(lang='en'):
    tr = (lambda s: s) if lang == 'en' else (lambda s: TR.get(s, s)); shirt = '#1fd5ff' if lang == 'en' else '#ffbe0b'
    W_ = json.load(open(f'videos/earworm_{lang}/audio/vo.words.json', encoding='utf8'))
    span = {}
    for w in W_: a, b = span.get(w['sent'], (w['s'], w['e'])); span[w['sent']] = (min(a, w['s']), max(b, w['e']))
    def F(n, frac=0.0, plus=0.0): a, b = span[n]; return {'sent': n, 'plus': round((b - a) * frac + plus, 3)}
    S = lambda n: {'sent': n}
    M = lambda **k: dict(type='mascot', **{'x': 0.5, 'y': 0.99, 's': 0.34, **k})
    E = lambda e, x, y, s, **k: dict(type='emoji', e=e, x=x, y=y, s=s, **k)
    PU = lambda text, y=0.075, size=0.075, **k: dict(type='punch', text=tr(text), x=0.5, y=y, size=size, **{'box': '#ffbe0b', 'rot': -3, **k})
    NOTE = lambda x, y, s=0.1, **k: E('🎵', x, y, s, **{'wobble': 1, **k})
    BUBBLE = lambda at, x=0.5, y=0.5, s=0.16, **k: dict(type='shape', shape='circle', x=x, y=y, w=s, h=s, color='#ff8fab', at=at, **k)
    room = lambda kind='bedroom', **k: dict(type='room', kind=kind, x=0.5, y=0.25, s=1.0, **k)
    sc = []
    def add(at, items, bg, **k):
        n = at['sent'] if at else 0
        cam = k.pop('cam', None) or {'z': [(S(n), 1.0), (F(n, 1.0), 1.08)]}
        sc.append(dict(**({'at': at} if at is not None else {}), bg=bg, pattern=k.pop('pattern', 'none'), sparkles=k.pop('sparkles', False), items=items, cam=cam, **k))
    C = 'cut'
    # 0: frame 0 = a music note circling Nori's head, STUCK!; on 'gum' a pink bubble grows from his mouth and pops the note away
    f0 = [room(instant=True), NOTE(0.3, 0.42, instant=True, xs=[(None, 0.3), (F(0, 0.3), 0.7), (F(0, 0.6), 0.3)]), NOTE(0.68, 0.36, 0.08, instant=True),
          PU('STUCK!', y=0.08, size=0.09, instant=True, box='#e63946', color='#ffffff'),
          M(pose='think', expr='wow', instant=True, sound='record_scratch'), BUBBLE(F(0, 0.6), x=0.53, y=0.74, s=0.14, sound='pop')]
    add(None, f0, '#c9184a', zoom=0.05)
    # 1: over 90 % get one every week
    add(S(1), [dict(type='bars', x=0.5, y=0.38, w=0.56, h=0.18, values=[90, 10], fmt='{} %', colors=['#e63946', '#adb5bd']),
               PU('90 %', y=0.08, size=0.1, sound='thud'), M(pose='point', look=-1, expr='happy', x=0.7)], '#3a0ca3', transition='whip')
    # 2: an earworm: the x-ray head, a sound loop running round inside
    add(S(2), [dict(type='head', x=0.5, y=0.36, s=0.55, kf={'air': [(S(2), 0), (F(2, 0.5), 1)]}), NOTE(0.42, 0.22, 0.09, xs=[(S(2), 0.4), (F(2, 0.5), 0.6), (F(2, 1.0), 0.4)]),
               PU('EARWORM', y=0.08, size=0.08), M(pose='shrug', expr='sad', x=0.82, s=0.26)], '#7209b7', transition='zoom',
        cam={'z': [(S(2), 1.0), (F(2, 1.0), 1.15)]})
    # 3: University of Reading: 98 people listen to catchy songs
    add(S(3), [room('lab'), dict(type='speaker', x=0.3, y=0.32, s=0.3, kf={'loud': [(S(3), 0.3), (F(3, 1.0), 1)]}),
               dict(type='counter', x=0.5, y=0.1, to=98, dur=1.4, size=0.1, box='#ffbe0b', color='#1b1712'),
               NOTE(0.45, 0.2, 0.08), M(pose='present', look=-1, expr='happy', x=0.68)], '#4361ee', transition='whip')
    # 4: three minutes of trying NOT to think of the song
    add(S(4), [room('lab'), E('⏱️', 0.25, 0.25, 0.14, sound='tick'), PU('3 MIN', y=0.08, size=0.09), M(pose='nono', expr='angry', x=0.62)], '#f77f00', transition=C,
        cam={'z': [(S(4), 1.05), (F(4, 1.0), 1.2)]})
    # 5: the gum chewers thought of it less: a gum bubble grows, the notes shrink away
    add(S(5), [room('lab'), NOTE(0.25, 0.3, 0.1, at=S(5), out=F(5, 0.7)),
               PU('GUM', y=0.08, size=0.085, box='#ff8fab'), M(pose='cheer', expr='happy'), BUBBLE(F(5, 0.2), x=0.53, y=0.74, s=0.18, sound='pop')], '#2a9d8f', transition='zoom')
    # 6: and 'heard' it about a third less: bars 3 -> 2
    add(S(6), [dict(type='bars', x=0.5, y=0.4, w=0.56, h=0.3, values=[3, 2], labels=[tr('NO GUM'), tr('GUM')], colors=['#e63946', '#ff8fab']),
               PU('-1/3', y=0.08, size=0.1, at=F(6, 0.5), sound='ding'), M(pose='point', look=-1, expr='smug', x=0.8, s=0.26)], '#06d6a0', transition='whip')
    # 7: chewing keeps the mouth busy, the inner singing goes quiet (x-ray head, mouth moving, waves fade)
    add(S(7), [dict(type='head', x=0.5, y=0.36, s=0.55, kf={'talk': [(S(7), 1), (F(7, 1.0), 1)], 'air': [(S(7), 1), (F(7, 0.8), 0)]}),
               PU('INNER VOICE', y=0.08, size=0.075), M(pose='think', expr='smug', x=0.82, s=0.26)], '#7209b7', transition='zoom',
        cam={'z': [(S(7), 1.1), (F(7, 1.0), 1.25)]})
    # 8: try it yourself -> loops into frame 0
    add(S(8), [room(), NOTE(0.3, 0.4), PU('TRY IT', y=0.08, size=0.09), M(pose='present', expr='happy')], '#c9184a', transition='whip')
    tail = [{k: v for k, v in it.items() if k != 'sound'} for it in sc[0]['items'] if it['type'] != 'shape']
    add(F(8, 1.0, 0.02), tail, '#c9184a', transition=C, cam={'z': [(F(8, 1.0, 0.02), 1.0)]}, zoom=0.05)
    mascots = {'host': {'shirt': shirt, 'hair': '#2b1a12'}}
    return dict(format='short', mascots=mascots, music={'level': 0.08}, tail=0.3, scenes=sc)


if __name__ == '__main__':
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    json.dump(build(lang), open(f'videos/earworm_{lang}/scenes.json', 'w'), ensure_ascii=False, indent=0)
    print('ok', lang)
