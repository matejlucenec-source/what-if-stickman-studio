#!/usr/bin/env python3
"""Composed thumbnails for the Swiss gold set (week/README.md Náhľadovky: one big subject, 2-4 words, no words under YouTube's length badge or title).
python3 examples/thumb_svajci.py   -> videos/svajcizlato_sk/thumb.jpg (+ thumb_b.jpg, thumb_c.jpg variants for Test & compare) and thumb.jpg of the 3 Shorts"""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MONT = os.path.join(H, '..', 'nowmation', 'fonts', 'Montserrat-Black.ttf'); I = dict(instant=True)
ROOM = lambda wall: dict(type='room', kind='office', wall=wall, **I)
M = lambda **k: dict(type='mascot', **{**k, **I})
G = lambda **k: dict(type='goldbar', **{**k, **I})
LONG = {
 'thumb': dict(lines=[('ZLATO', (255, 255, 255)), ('Z BERLÍNA?', (255, 214, 0))], bg='#1b1033', items=[ROOM('#2b1b4d'), dict(type='vault', x=.62, y=.42, s=.62, kf={'open': [(0.0, .8)]}, **I), G(x=.62, y=.98, s=.44, n=6, text='1937', swiss=True),
          M(x=.86, y=1.22, s=.3, pose='shrug', expr='wow')]),
 'thumb_b': dict(lines=[('FALOŠNÝ', (255, 255, 255)), ('ROK', (255, 214, 0))], bg='#370617', items=[dict(type='room', kind='lab', wall='#370617', **I), dict(type='fire', x=.42, y=1.0, s=.5, **I), G(x=.42, y=.86, s=.56, n=1, text='1937'),
          M(x=.88, y=1.22, s=.3, pose='nono', expr='wow')]),
 'thumb_c': dict(lines=[('VRÁTILI', (255, 255, 255)), ('PÄTINU', (255, 214, 0))], bg='#14213d', items=[ROOM('#14213d'), G(x=.6, y=.96, s=.58, n=10, swiss=True), M(x=.88, y=1.22, s=.3, pose='shrug', expr='wow')]),
}
SHORT = {
 'svajcistraznik': dict(lines=[('VYŠETROVALI', (255, 255, 255)), ('JEHO?', (255, 214, 0))], bg='#1b263b', items=[ROOM('#1b263b'), dict(type='shredder', x=.6, y=.5, s=.62, kf={'shred': [(0.0, 1)]}, **I),
          dict(type='mascot', who='guard', x=.3, y=1.02, s=.5, pose='point', expr='wow', **I)]),
 'svajcivolba': dict(lines=[('KÚPIŠ', (255, 255, 255)), ('TO ZLATO?', (255, 214, 0))], bg='#22223b', items=[ROOM('#22223b'), G(x=.5, y=.56, s=.8, n=6, text='1937'), M(x=.5, y=1.3, s=.5, pose='think', expr='wow')]),
 'svajcicislo': dict(lines=[('IBA', (255, 255, 255)), ('PÄTINA?', (255, 214, 0))], bg='#22223b', items=[ROOM('#22223b'), dict(type='bars', x=.5, y=.58, w=.78, h=.28, values=[1231, 250], labels=['KÚPILO', 'VRÁTILO'], colors=['#ffd166', '#e63946'], fmt='{}', **I),
          M(x=.5, y=1.32, s=.5, pose='shrug', expr='wow')]),
}
MAS = {'host': {'shirt': '#ffbe0b', 'hair': '#2b1a12'}, 'guard': {'shirt': '#1d3557', 'hair': '#6f4518', 'hat': 'cap', 'badge': True}}


def shot(t, fmt, out_size, words_box, out):
    p = os.path.join(H, 'videos', '_thumb'); os.makedirs(p + '/audio', exist_ok=True)
    json.dump(dict(format=fmt, mascots=MAS, music={'level': 0}, scenes=[dict(bg=t['bg'], pattern='none', sparkles=False, items=t['items'], cam={'z': [(0.0, 1.0)]}, zoom=0)]), open(p + '/scenes.json', 'w'))
    json.dump([dict(word='.', w='.', s=2.8, e=2.9, sent=0)], open(p + '/audio/vo.words.json', 'w')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '3', p + '/audio/vo.wav'], check=True)
    subprocess.run([sys.executable, 'render.py', 'videos/_thumb', '--still', '1.0', '--sheet', '/tmp/_nori_thumb.jpg'], cwd=H, check=True, capture_output=True)
    f = [os.path.join(r, x) for r, _, q in os.walk(p) for x in q if x.endswith(('.png', '.jpg'))]; im = Image.open(max(f, key=os.path.getmtime)).convert('RGB').resize(out_size, Image.LANCZOS); shutil.rmtree(p)
    d = ImageDraw.Draw(im); x0, y, maxw, z0, center = words_box
    for s, col in t['lines']:
        z = z0
        while ImageFont.truetype(MONT, z).getlength(s) > maxw: z -= 4
        F = ImageFont.truetype(MONT, z); x = x0 if not center else x0
        anchor = 'ma' if center else 'la'
        d.text((x + z * .03, y + z * .06), s, font=F, fill=(12, 8, 14), anchor=anchor, stroke_width=z // 8, stroke_fill=(12, 8, 14)); d.text((x, y), s, font=F, fill=col, anchor=anchor, stroke_width=z // 10, stroke_fill=(12, 8, 14)); y += int(z * 1.05)
    im.save(out, quality=93)


if __name__ == '__main__':
    for k, t in LONG.items(): shot(t, 'long', (1280, 720), (40, 40, 560, 170, False), os.path.join(H, 'videos', 'svajcizlato_sk', k + '.jpg'))
    for k, t in SHORT.items(): shot(t, 'short', (1080, 1920), (540, 170, 960, 230, True), os.path.join(H, 'videos', k + '_sk', 'thumb.jpg'))
    print('ok')
