#!/usr/bin/env python3
"""Channel art and covers of "Schorsch klebt": headline = strips of silver tape. python3 schorsch/art.py <stills dir> <out dir>"""
import asyncio, base64, io, sys, numpy as np
from PIL import Image, ImageFilter
from playwright.async_api import async_playwright
S, O = sys.argv[1:3]
def key(p):      # green out, edge clean
    a = np.asarray(Image.open(p).convert('RGB')).astype(float); g = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); al = np.clip(1 - (g - 25) / 70, 0, 1); a[..., 1] = np.minimum(a[..., 1], np.maximum(a[..., 0], a[..., 2]) + 12); im = Image.fromarray(np.dstack([a, al * 255]).clip(0, 255).astype(np.uint8)); im.putalpha(im.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))); return im.crop(im.getbbox())
def uri(im, f='PNG'): b = io.BytesIO(); im.save(b, f); return f'data:image/{f.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
def tape(t, w, h, rot, fs, seed=1, col='#15171a', extra=''):
    r = np.random.default_rng(seed); n = 13; L = [(r.uniform(0, 1.6 if i % 2 else 3.4), i * 100 / n) for i in range(n + 1)]; R = [(100 - r.uniform(0, 1.6 if i % 2 else 3.4), i * 100 / n) for i in range(n, -1, -1)]; poly = ','.join(f'{x:.2f}% {y:.1f}%' for x, y in L + R)
    cr = ''.join(f'<path d="M{(x := r.uniform(0, w)):.0f} 0 L{x + r.uniform(-50, 50):.0f} {h * r.uniform(.35, 1):.0f}" stroke="{"#fff" if k % 2 else "#6b7278"}" stroke-opacity="{r.uniform(.18, .5):.2f}" stroke-width="{r.uniform(1, 3.5):.1f}"/>' for k in range(int(w / 34)))
    return f'<div style="position:absolute;transform:rotate({rot}deg);filter:drop-shadow(0 10px 9px rgba(0,0,0,.55));{extra}"><div style="position:relative;width:{w}px;height:{h}px;clip-path:polygon({poly});background:repeating-linear-gradient(90deg,rgba(255,255,255,.10) 0 2px,transparent 2px 7px),repeating-linear-gradient(0deg,rgba(0,0,0,.05) 0 2px,transparent 2px 6px),linear-gradient(180deg,#8f969c 0,#c9ced2 12%,#e9ecee 30%,#c4cace 58%,#a6adb3 85%,#7f868c 100%);display:flex;align-items:center;justify-content:center"><svg style="position:absolute;inset:0" width="{w}" height="{h}">{cr}</svg><span style="position:relative;font:400 {fs}px Anton;color:{col};letter-spacing:.01em;line-height:1;white-space:nowrap">{t}</span></div></div>'
base = '<style>*{margin:0;box-sizing:border-box}body{overflow:hidden;position:relative;background:#111}</style>'
prof, body = key(f'{S}/p.png'), key(f'{S}/b.png'); a, k = Image.open(f'{S}/a.png').convert('RGB'), Image.open(f'{S}/k.png').convert('RGB')
Y = 'background:radial-gradient(circle at 50% 42%,#ff8a3c 0,#f0601c 55%,#b83c0a 100%)'
def cover(im, strips): return f'{base}<body style="width:1080px;height:1920px"><img src="{uri(im, "PNG")}" style="position:absolute;inset:0;width:1080px;height:1920px;filter:saturate(1.25) contrast(1.06) brightness(1.08)"><div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 48%,transparent 48%,rgba(0,0,0,.5) 100%)"></div>{strips}'
P = {'Schorsch-Klebt-Profil': (1000, 1000, f'{base}<body style="width:1000px;height:1000px;{Y}"><img src="{uri(prof)}" style="position:absolute;left:50%;top:95px;width:1010px;transform:translateX(-50%);filter:saturate(1.15) brightness(1.1) drop-shadow(0 0 22px rgba(60,15,0,.6))">'),
 'Schorsch-Klebt-Banner': (2048, 1152, f'{base}<body style="width:2048px;height:1152px;{Y}">' + tape('', 2300, 60, -9, 10, 5, extra='left:-120px;top:150px;opacity:.9') + tape('', 2300, 60, 6, 10, 6, extra='left:-120px;top:905px;opacity:.9') + f'<img src="{uri(body)}" style="position:absolute;left:1270px;top:385px;width:560px;filter:saturate(1.15) brightness(1.1) drop-shadow(0 0 18px rgba(60,15,0,.6))">' + tape('SCHORSCH KLEBT', 850, 205, -2, 118, 7, extra='left:425px;top:425px') + tape('ICH MACH KEENE FEHLER. DIT WAR DER JUNGE.', 770, 74, 1, 42, 8, extra='left:465px;top:652px')),
 'Schorsch-Beim-Waxing-Cover': (1080, 1920, cover(a, tape('WAXING MIT', 700, 160, -4, 118, 2, extra='left:70px;top:262px') + tape('PANZERTAPE', 900, 225, 2, 172, 3, '#b3140c', extra='left:95px;top:405px'))),
 'Schorsch-Vorstellungsgespraech-Cover': (1080, 1920, cover(k, tape('HÄLT DIT', 640, 190, -3, 150, 4, extra='left:80px;top:250px') + tape('NOCH?', 620, 235, 3, 198, 9, '#b3140c', extra='left:380px;top:425px')))}
def down(im, d):      # picture lower, the wall above is mirrored
    o = Image.new('RGB', im.size); o.paste(im, (0, d)); o.paste(im.crop((0, 0, im.width, d)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); return o
P['Schorsch-Wo-Sie-schon-mal-da-sind-Cover'] = (1080, 1920, cover(down(Image.open(f'{S}/d.png').convert('RGB'), 215), tape('FALSCHES', 760, 185, -3, 146, 11, extra='left:70px;top:215px') + tape('BEIN!', 640, 235, 3, 205, 12, '#b3140c', extra='left:370px;top:385px')))
P['Schorsch-Ach-du-Scheisse-Cover'] = (1080, 1920, cover(Image.open(f'{S}/e.png').convert('RGB'), tape('DIT MUSS', 700, 185, -3, 146, 21, extra='left:40px;top:1240px') + tape('AB!', 470, 240, 3, 215, 22, '#b3140c', extra='left:540px;top:1405px')))
P['Schorsch-Welcher-Idiot-Cover'] = (1080, 1920, cover(Image.open(f'{S}/f.png').convert('RGB'), tape('WELCHER', 620, 165, -3, 130, 31, extra='left:60px;top:1235px') + tape('IDIOT?', 720, 250, 2, 218, 32, '#b3140c', extra='left:300px;top:1385px')))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for n, (w, h, html) in P.items():
            g = await b.new_page(viewport=dict(width=w, height=h)); await g.set_content(html); await g.evaluate('document.fonts.ready'); await g.wait_for_timeout(300); await g.screenshot(path=f'{O}/{n}.jpg', type='jpeg', quality=93); await g.close()
        await b.close()
asyncio.run(main())
