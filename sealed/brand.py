"""Channel picture + banner from the 3D door: python3 sealed/brand.py <t_2.9.png> <t_13.1.png> <outdir>. Banner text stays in the 1546x423 safe area."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
A = __file__.rsplit('/', 2)[0] + '/build3d/fonts/Anton-Regular.ttf'; F = lambda s: ImageFont.truetype(A, s)
im = ImageEnhance.Brightness(Image.open(sys.argv[1]).convert('RGB').resize((2560, 1440))).enhance(.82); ov = Image.new('L', im.size, 0); d = ImageDraw.Draw(ov)
L, R, y, g = 'THEY SEALED', 'THE DOOR', 700, 46; fit = lambda t, w: F(int(100 * w / F(100).getlength(t))); f, f2 = fit(L, 690), fit(R, 690)   # both halves equally wide, the glowing seam between them
d.text((1280 - g, y), L, font=f, fill=255, anchor='rm'); d.text((1280 + g, y), R, font=f2, fill=255, anchor='lm')
sh = ov.filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, v * 2)); im = Image.composite(Image.new('RGB', im.size, (8, 6, 6)), im, sh.point(lambda v: int(v * .8)))
im.paste((255, 255, 255), mask=ov); d = ImageDraw.Draw(im); t = '100 PEOPLE.  ONE PLACE.  HOW LONG WOULD YOU LAST?'; d.text((1280, 872), t, font=F(56), fill=(255, 194, 26), anchor='mm', stroke_width=7, stroke_fill=(10, 8, 8))
print('title x', 1280 - g - f.getlength(L), 1280 + g + f2.getlength(R), 'safe 507-2053'); im.save(sys.argv[3] + '/TheySealedTheDoor-banner.jpg', quality=93)
a = Image.open(sys.argv[2]).convert('RGB'); w, h = a.size; k = int(h * .94); a = a.crop((w // 2 - k // 2, h // 2 - k // 2, w // 2 + k // 2, h // 2 + k // 2)).resize((800, 800), Image.LANCZOS); a = ImageEnhance.Contrast(a).enhance(1.12); a.save(sys.argv[3] + '/TheySealedTheDoor-profile.png')
