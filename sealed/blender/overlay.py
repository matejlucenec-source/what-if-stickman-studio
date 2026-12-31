"""HUD + pops + word-by-word captions on top of the Blender frames, upscaled to 1080x1920.
python3 sealed/blender/overlay.py <sealed.json> <rawframes> <outframes>"""
import json, math, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
EP = json.load(open(sys.argv[1])); RAW, OUT = sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build3d', 'fonts', 'Anton-Regular.ttf'); F = lambda s: ImageFont.truetype(FONT, max(8, int(s)))
SIM = EP['sim']; LOG = SIM['log']; W, H = 1080, 1920
cl = lambda x: max(0., min(1., x)); ease = lambda x: (lambda u: u * u * (3 - 2 * u))(cl(x)); lerp = lambda a, b, u: a + (b - a) * u
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def txt(d, xy, s, size, fill, anchor='la', sw=.13):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=max(2, int(size * sw)), stroke_fill=(10, 11, 14))
def frame(k):
    t = k / EP['fps']; src = os.path.join(RAW, f'f_{k:05d}.jpg'); out = os.path.join(OUT, f'f_{k:05d}.jpg')
    if os.path.exists(out): return
    im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    s = next((x for x in EP['shots'] if t < x['t1']), EP['shots'][-1]); lt = t - s['t0']; D = s['t1'] - s['t0']
    m = lerp(s.get('m0', 0), s.get('m1', s.get('m0', 0)), cl(lt / D) ** s.get('pow', 1)); i = max(0, min(len(LOG) - 2, int(m))); T = lerp(LOG[i]['T'], LOG[i + 1]['T'], m - i)
    if s.get('hud', True):
        mm = int(m + 1e-6); clock = f"{mm // 60}:{mm % 60:02d}"; up = sum(1 for x in SIM['down'] if x > m) if not s.get('drop') else sum(1 for x in SIM['down'] if x > m) - (1 if lt > s['dropAt'] + .5 else 0)
        txt(d, (60, 330), clock, 124, (89, 227, 107) if s.get('fresh') else (255, 255, 255), 'ls'); txt(d, (W - 60, 330), str(min(200, up)), 156, (255, 255, 255) if up >= 200 else (255, 194, 26) if up > 185 else (255, 59, 38), 'rs'); txt(d, (W - 60, 390), 'AWAKE', 46, (255, 255, 255), 'rs', .16)
        tf = 114 if s.get('temp_out') else T * 9 / 5 + 32; q = cl((tf - 70) / 45); d.rectangle((54, 360, 446, 402), fill=(8, 9, 12)); d.rectangle((60, 366, 60 + 380 * q, 396), fill=(89, 227, 107) if q < .35 else (255, 194, 26) if q < .6 else (255, 59, 38))
        txt(d, (60, 464), f"{'OUTSIDE' if s.get('temp_out') else 'CABIN'} {tf:.0f}°F", 54, (255, 255, 255), 'ls', .16)
    if s.get('pop') and lt > s['pop'][1]:
        a = cl((lt - s['pop'][1]) / .14); z = 1.6 - .6 * ease(a); lay = Image.new('RGBA', (W, 400)); dd = ImageDraw.Draw(lay); txt(dd, (W / 2, 200), s['pop'][0], 170 * z, hexc(s['pop'][2]) + (int(255 * a),), 'mm', .12)
        im.paste(lay, (0, int(H * .5) - 200), lay)
    g = next((c for c in EP['caps'] if c['t0'] <= t < c['t1']), None)
    if g:
        size = 118; ws = [F(size).getlength(w['s']) for w in g['w']]; sp = size * .24; tot = sum(ws) + sp * (len(ws) - 1); f = min(1, W * .86 / tot) * (.9 + .1 * ease((t - g['t0']) / .1)); size *= f; x = W / 2 - tot * f / 2
        for j, w in enumerate(g['w']):
            on = t >= w['a'] and (j == len(g['w']) - 1 or t < g['w'][j + 1]['a']); txt(d, (x, H * .72), w['s'], size, (255, 194, 26) if on else (255, 255, 255), 'ls', .17); x += (ws[j] + sp) * f
    im.save(out, quality=93)
if __name__ == '__main__':
    n = len([f for f in os.listdir(RAW) if f.endswith('.jpg')])
    with Pool(os.cpu_count()) as p: p.map(frame, range(n))
    print('overlay', n)
