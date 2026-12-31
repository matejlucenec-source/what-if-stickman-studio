import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
F = lambda s: ImageFont.truetype('/home/claude/what-if-stickman-studio/build3d/fonts/Anton-Regular.ttf', s)
src = Image.open('/tmp/claude-0/b3d/th_full.png').convert('RGB')
src = ImageEnhance.Contrast(src).enhance(1.12); src = ImageEnhance.Color(src).enhance(1.15)
warm = Image.new('RGB', src.size, (255, 120, 30)); src = Image.blend(src, warm, .1)
def make(top, plate, out, topcol='white'):
    im = src.copy(); sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rectangle((0, 0, 1080, 480), fill=170); im = Image.composite(Image.new('RGB', im.size, (12, 5, 4)), im, sh.filter(ImageFilter.GaussianBlur(90))); d = ImageDraw.Draw(im)
    f = F(10); z = 10
    while F(z + 4).getlength(top) < 900 and z < 330: z += 4
    d.text((540, 250), top, font=F(z), fill=topcol, anchor='mm', stroke_width=max(10, z // 14), stroke_fill=(8, 8, 10))
    g = F(150); w = int(g.getlength(plate)) + 90; lay = Image.new('RGBA', (w, 210), (8, 8, 10, 255)); e = ImageDraw.Draw(lay); e.rectangle((10, 10, w - 11, 199), fill=(255, 200, 20)); e.text((w / 2, 104), plate, font=g, fill=(215, 22, 18), anchor='mm')
    lay = lay.rotate(-3, expand=True, resample=Image.BICUBIC); im.paste(lay, (540 - lay.width // 2, 1130), lay); im.save(out, quality=93)
make('108°F', '3 HOURS', 'cover_A.jpg')
make('AC DEAD', '200 STUCK', 'cover_B.jpg')
make('142°F?', 'NO EXIT', 'cover_C.jpg', (255, 214, 40))
