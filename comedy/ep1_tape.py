"""A strip of silver duct tape slapped across the camera lens (1080x1920 RGBA overlay)."""
import sys, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(3)
W, H = 1080, 1920
strip = Image.new('RGBA', (1700, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(strip)
d.rectangle([0, 0, 1700, 560], fill=(168, 170, 176, 245))
for i in range(0, 1700, 7):          # woven fabric lines
    d.line([(i, 0), (i, 560)], fill=(150, 152, 158, 255), width=2)
for j in range(0, 560, 9):
    d.line([(0, j), (1700, j)], fill=(182, 184, 190, 255), width=1)
for k in range(40):                  # wrinkles and highlights
    x = random.randint(0, 1700); d.line([(x, 0), (x + random.randint(-120, 120), 560)], fill=(205, 207, 212, 140), width=random.randint(3, 9))
for x in range(0, 1700, 22):          # torn ends
    d.polygon([(x, 0), (x + 11, 18), (x + 22, 0)], fill=(0, 0, 0, 0)); d.polygon([(x, 560), (x + 11, 542), (x + 22, 560)], fill=(0, 0, 0, 0))
strip = strip.filter(ImageFilter.GaussianBlur(1.2)).rotate(-28, expand=True, resample=Image.BICUBIC)
im = Image.new('RGBA', (W, H), (0, 0, 0, 90))
im.alpha_composite(strip, ((W - strip.size[0]) // 2, (H - strip.size[1]) // 2))
im.save(sys.argv[1])
