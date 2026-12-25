"""Composed thumbnails for 'Der Aufzug fällt nach oben'. cd build3d; python3 episodes/thumb_lift.py (renders its own frames)"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
H_ = os.path.dirname(os.path.abspath(__file__)); B3 = os.path.dirname(H_); F = os.path.join(os.path.dirname(B3), 'nowmation', 'fonts', 'Montserrat-Black.ttf')
def frame(long, mode, pos, look, fov, t=1.0):
    ep = dict(slug='th', format='long' if long else 'short', video_seconds=9, shots=[dict(set='demo_lift', mode=mode, cam0=dict(pos=pos, look=look, fov=fov), cam1=dict(pos=pos, look=look, fov=fov), t0=0, t1=9)], beats=[]); json.dump(ep, open('/tmp/th.json', 'w'))
    subprocess.run(['node', 'render.js', '/tmp/th.json', '/tmp/thf', '--times', str(t)], cwd=B3, check=True, stdout=subprocess.DEVNULL); return ImageEnhance.Color(Image.open(f'/tmp/thf/t_{t}.png').convert('RGB')).enhance(1.25)
def arrow(im, x, y0, y1, w):
    """red block arrow with a white edge, from y0 (bottom) up to y1"""
    h = w * 1.15; p = [(x - w * .27, y0), (x + w * .27, y0), (x + w * .27, y1 + h * .85), (x + w * .62, y1 + h * .85), (x, y1), (x - w * .62, y1 + h * .85), (x - w * .27, y1 + h * .85)]
    sh = Image.new('L', im.size); ImageDraw.Draw(sh).polygon(p, fill=170); im.paste((0, 0, 0), (14, 18), sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im); d.polygon(p, fill=(255, 40, 24)); d.line(p + p[:2], fill='white', width=int(w * .07), joint='curve')
def text(im, t, x, y, z, col, anchor='mm'): ImageDraw.Draw(im).text((x, y), t, font=ImageFont.truetype(F, z), fill=col, stroke_width=z // 9, stroke_fill=(12, 14, 20), anchor=anchor)
def dark(im, box, a=.55): m = Image.new('L', im.size); ImageDraw.Draw(m).rectangle(box, fill=int(255 * a)); im.paste((6, 10, 18), (0, 0), m.filter(ImageFilter.GaussianBlur(120)))
Y, WH, RD = (255, 221, 0), (255, 255, 255), (255, 70, 45)
im = frame(True, 'x|c|9|9|9|10|m', [-1.9, .55, 3.5], [-1.05, 1.28, 0], 40); dark(im, (-200, -200, 820, 1300)); arrow(im, 1660, 1010, 60, 330); text(im, 'NACH', 440, 330, 250, WH); text(im, 'OBEN?!', 450, 600, 205, Y); im.resize((1280, 720), Image.LANCZOS).save(f'{H_}/lift_long_thumb.jpg', quality=93)
im = frame(False, 'x|c|9|9|9|10|m', [-.35, .5, 4.9], [-.35, 1.5, 0], 42); arrow(im, 900, 1500, 560, 260); text(im, 'ER FÄLLT', 540, 230, 190, WH); text(im, 'NACH OBEN', 540, 440, 160, Y); im.save(f'{H_}/lift_oben_thumb.jpg', quality=93)
im = frame(False, 'x|c|9|9|9|10|jmR', [-.35, .7, 4.2], [-.35, 1.55, 0], 42, 1.05); text(im, 'JETZT', 540, 230, 250, WH); text(im, 'SPRINGEN?', 540, 1700, 168, Y); im.save(f'{H_}/lift_springen_thumb.jpg', quality=93)
im = frame(False, 'x|c|9|9|9|10|r4', [-1.3, 4.3, 2.5], [-.18, 3.0, 0], 42, 2.0); text(im, '1', 300, 400, 420, Y); text(im, 'VON 5', 690, 460, 170, WH); text(im, 'HÄLT DICH?', 540, 1720, 160, WH); im.save(f'{H_}/lift_seil_thumb.jpg', quality=93)
