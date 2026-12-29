"""Thumbnail of They Sealed the Door: one terrified face + full shelves + people on the floor, two short lines. python3 sealed/thumb.py <still.png> <out.jpg> "DAY 7" "20 LEFT"
Style only for this channel: bright 3D shop, orange hoodie, white Anton with a thick black edge, number in red on yellow. Nothing under the length badge (bottom right)."""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
F = lambda s: ImageFont.truetype(__file__.rsplit('/', 2)[0] + '/build3d/fonts/Anton-Regular.ttf', s)
VERT = Image.open(sys.argv[1]).height > Image.open(sys.argv[1]).width
if VERT:      # cover of a Short, 1080x1920: words between 6 % and 72 % of the height, away from the buttons on the right edge
    im = Image.open(sys.argv[1]).convert('RGB').resize((1080, 1920), Image.LANCZOS); im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.1)).enhance(1.22)
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rectangle((0, 0, 1080, 620), fill=165); im = Image.composite(Image.new('RGB', im.size, (14, 6, 8)), im, sh.filter(ImageFilter.GaussianBlur(110))); d = ImageDraw.Draw(im)
    a, b = sys.argv[3], sys.argv[4]; f = F(int(100 * 850 / F(100).getlength(a))); d.text((540, 325), a, font=f, fill='white', anchor='mm', stroke_width=18, stroke_fill=(8, 8, 10))
    g = F(150); w = int(g.getlength(b)) + 90; lay = Image.new('RGBA', (w, 200), (8, 8, 10, 255)); e = ImageDraw.Draw(lay); e.rectangle((10, 10, w - 11, 189), fill=(255, 200, 20)); e.text((w / 2, 99), b, font=g, fill=(215, 22, 18), anchor='mm'); lay = lay.rotate(3, expand=True, resample=Image.BICUBIC); im.paste(lay, (540 - lay.width // 2, 525), lay); im.save(sys.argv[2], quality=93); sys.exit()
im = Image.open(sys.argv[1]).convert('RGB').resize((1280, 720), Image.LANCZOS); im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.1)).enhance(1.22)
sh = Image.new('L', im.size, 0); d = ImageDraw.Draw(sh); d.rectangle((560, 0, 1280, 300), fill=150); im = Image.composite(Image.new('RGB', im.size, (14, 6, 8)), im, sh.filter(ImageFilter.GaussianBlur(90)))
d = ImageDraw.Draw(im); a, b = sys.argv[3], sys.argv[4]; f = F(int(100 * 640 / F(100).getlength(a))); f = F(min(f.size, 232)); d.text((900, 128), a, font=f, fill='white', anchor='mm', stroke_width=14, stroke_fill=(8, 8, 10))
g = F(112); w = g.getlength(b); lay = Image.new('RGBA', (int(w) + 70, 150), (0, 0, 0, 0)); e = ImageDraw.Draw(lay); e.rectangle((0, 0, lay.width, 150), fill=(8, 8, 10)); e.rectangle((8, 8, lay.width - 9, 141), fill=(255, 200, 20)); e.text((lay.width / 2, 74), b, font=g, fill=(215, 22, 18), anchor='mm'); lay = lay.rotate(3, expand=True, resample=Image.BICUBIC); im.paste(lay, (900 - lay.width // 2, 262), lay); im.save(sys.argv[2], quality=93)
