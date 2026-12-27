"""Thumbnails for 'Der Aufzug fällt nach oben' in the 3D channel's OWN style (owner 2026-12-27: every channel different):
nowmation/thumbstyles.py blueprint(): teal/orange grade, blueprint grid panel, white word + orange label plate, orange dimension arrow.
cd build3d; python3 episodes/thumb_lift.py (renders its own frames)"""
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
sys.path.insert(0, os.path.join(os.path.dirname(B3), 'nowmation')); import thumbstyles as T
T.blueprint(frame(True, 'x|c|9|9|9|10|m', [-1.9, .55, 3.5], [-1.05, 1.28, 0], 40), 'ER FÄLLT', 'NACH OBEN', f'{H_}/lift_long_thumb.jpg', dim=(.88, .92, .1, None))
T.blueprint(frame(False, 'x|c|9|9|9|10|m', [-.35, .5, 4.9], [-.35, 1.5, 0], 42), 'FALLEN?', 'NACH OBEN', f'{H_}/lift_oben_thumb.jpg', tall=True, dim=(.85, .7, .36, None))
T.blueprint(frame(False, 'x|c|9|9|9|10|jmR', [-.35, .7, 4.2], [-.35, 1.55, 0], 42, 1.05), 'JETZT', 'SPRINGEN?', f'{H_}/lift_springen_thumb.jpg', tall=True)
T.blueprint(frame(False, 'x|c|9|9|9|10|r4', [-1.3, 4.3, 2.5], [-.18, 3.0, 0], 42, 2.0), '1 VON 5', 'HÄLT DICH', f'{H_}/lift_seil_thumb.jpg', tall=True)
