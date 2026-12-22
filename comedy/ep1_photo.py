"""Shot 2 as a 2D insert: the wedding photo on the wall, Klaus' half taped back upside down, slow push-in. Writes rv/f_XXXX.jpg."""
import json, sys
from PIL import Image, ImageDraw, ImageFilter
from ep1_shots import shots
P, RV = sys.argv[1], sys.argv[2]
a, b = shots(json.load(open(P + '/timeline.json')))[2]
ph = Image.open(f'{RV}/wedding.jpg').convert('RGB'); w, h = ph.size
ph.paste(ph.crop((0, 0, w // 2, h)).rotate(180), (0, 0))  # Klaus' half (left) taped back upside down
ph = ph.convert('L').convert('RGB'); ph = Image.blend(ph, Image.new('RGB', ph.size, (200, 170, 120)), 0.25)  # old photo tone
fr = Image.new('RGB', (w + 80, h + 80), (110, 70, 35)); fr.paste(ph, (40, 40))
d = ImageDraw.Draw(fr)
for dy in (0, 0.35, 0.7):  # three silver tape strips over the seam
    y = int(40 + dy * h); d.polygon([(w // 2 + 40 - 26, y + 10), (w // 2 + 40 + 26, y), (w // 2 + 40 + 30, y + h * 0.28), (w // 2 + 40 - 22, y + h * 0.29)], fill=(185, 188, 195))
W, H = 1080, 1920
wall = Image.new('RGB', (W, H), (205, 180, 145))
g = ImageDraw.Draw(wall)
for x in range(0, W, 60):
    g.line([(x, 0), (x, H)], fill=(196, 170, 135), width=3)
fw = int(W * 0.86); fh = int(fr.size[1] * fw / fr.size[0]); fr = fr.resize((fw, fh))
sh = Image.new('RGBA', (fw + 60, fh + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([30, 30, fw + 30, fh + 30], fill=(0, 0, 0, 110))
sh = sh.filter(ImageFilter.GaussianBlur(14))
x0, y0 = (W - fw) // 2, H // 2 - fh // 2
wall.paste(sh, (x0 - 10, y0 - 5), sh); wall.paste(fr, (x0, y0))
n = b - a + 1
for i in range(n):
    z = 1.25 + 0.2 * i / max(1, n - 1); cw, chh = int(W / z), int(H / z)
    cx, cy = W // 2 - int(80 * i / n), H // 2
    im = wall.crop((cx - cw // 2, cy - chh // 2, cx + cw // 2, cy + chh // 2)).resize((W // 2, H // 2))
    im.save(f'{RV}/f_{a + i:04d}.jpg', quality=92)
print('PHOTO', a, b)
