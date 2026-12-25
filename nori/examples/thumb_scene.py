#!/usr/bin/env python3
"""Composed Nori Short covers: one drawn scene without captions + two huge lines (week/README.md, Náhľadovky). Writes videos/<slug>_sk/thumb.jpg, nori.yml uses it.
python3 examples/thumb_scene.py xmasban|xmasspace"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MONT = os.path.join(H, '..', 'nowmation', 'fonts', 'Montserrat-Black.ttf'); I = dict(instant=True)
sky = lambda **k: dict(type='sky', anim='fade', float=False, sfx=False, sun=False, stars=True, **{'top': '#7a0012', 'mid': '#c1121f', 'bottom': '#ff7b54', 'horizon': .68, 'ground': '#ffffff', **k}, **I)
T = {'xmasban': dict(lines=[('POKUTA', (255, 255, 255)), ('ZA VIANOCE?', (255, 221, 0))], bg='#c1121f', items=[sky(), dict(type='xmastree', style='modern', x=.6, y=.8, s=1.0, kf={'lights': [(0.0, 1)]}, **I), dict(type='jail', x=.6, y=.56, w=.78, h=.5, **I), dict(type='mascot', x=.22, y=1.04, s=.5, pose='rant', expr='wow', **I)]),
     'xmasspace': dict(lines=[('KTO TO', (255, 255, 255)), ('LETÍ?!', (255, 221, 0))], bg='#070818', items=[dict(type='space', nebula='#5a189a', shooting=False, **I), dict(type='globe', x=.5, y=1.12, s=1.5, spin=.02, **I), dict(type='mascot', who='santa', x=.7, y=.83, s=.4, pose='cheer', expr='grin', **I), dict(type='mascot', x=.24, y=1.06, s=.42, pose='up', expr='wow', **I)])}
def main(slug):
    t = T[slug]; p = os.path.join(H, 'videos', '_thumb'); os.makedirs(p + '/audio', exist_ok=True)
    json.dump(dict(format='short', mascots={'host': {'shirt': '#ffbe0b', 'hair': '#2b1a12'}, 'santa': {'shirt': '#d62828', 'beard': '#ffffff', 'hat': 'santa'}}, music={'level': 0}, scenes=[dict(bg=t['bg'], pattern='none', sparkles=False, items=t['items'], cam={'z': [(0.0, 1.0)]}, zoom=0)]), open(p + '/scenes.json', 'w'))
    json.dump([dict(word='.', w='.', s=2.8, e=2.9, sent=0)], open(p + '/audio/vo.words.json', 'w')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '3', p + '/audio/vo.wav'], check=True)
    subprocess.run([sys.executable, 'render.py', 'videos/_thumb', '--still', '1.0', '--sheet', '/tmp/_nori_thumb.jpg'], cwd=H, check=True); f = [os.path.join(r, x) for r, _, q in os.walk(p) for x in q if x.endswith(('.png', '.jpg'))]
    im = Image.open(max(f, key=os.path.getmtime) if f else '/tmp/_nori_thumb.jpg').convert('RGB'); k = im.height // 100; im = im.crop((k, 2 * k, im.width - k, im.height)).resize((1080, 1920), Image.LANCZOS)      # without the progress bar; d = ImageDraw.Draw(im); y = 150
    for s, col in t['lines']:
        z = 260
        while ImageFont.truetype(MONT, z).getlength(s) > 960: z -= 4
        F = ImageFont.truetype(MONT, z); d.text((540 + z * .03, y + z * .06), s, font=F, fill=(12, 8, 14), anchor='ma', stroke_width=z // 8, stroke_fill=(12, 8, 14)); d.text((540, y), s, font=F, fill=col, anchor='ma', stroke_width=z // 10, stroke_fill=(12, 8, 14)); y += int(z * 1.08)
    im.save(os.path.join(H, 'videos', slug + '_sk', 'thumb.jpg'), quality=93); import shutil; shutil.rmtree(p)
main(sys.argv[1])
