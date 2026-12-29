"""Cover of a Short (1080x1920): an ORIGINAL child actor has outgrown the film set. Paper-collage look. No known character, name or prop. python3 thumb_grew.py out.jpg"""
import math, random, sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
W, H, K = 1080, 1920, 2; R = random.Random(4); FT = lambda s: ImageFont.truetype(os.path.dirname(os.path.abspath(__file__)) + '/../../build3d/fonts/Anton-Regular.ttf', int(s * K))
base = Image.new('RGB', (W * K, H * K), '#ffd21f'); d = ImageDraw.Draw(base); cx, cy = 540 * K, 900 * K
for i in range(0, 36, 2): a, b = math.radians(i * 10), math.radians(i * 10 + 10); d.polygon([(cx, cy), (cx + 3000 * K * math.cos(a), cy + 3000 * K * math.sin(a)), (cx + 3000 * K * math.cos(b), cy + 3000 * K * math.sin(b))], fill='#ff9d0a')
def layer(fn, edge=11, sh=16):
    """draw on a clear sheet, add the white scissor edge and a shadow, paste"""
    global base; L = Image.new('RGBA', base.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(L)); s = L.getchannel('A').resize((W, H), Image.LANCZOS); m = s.filter(ImageFilter.MaxFilter(edge * 2 + 1)).filter(ImageFilter.GaussianBlur(1.5)).resize(base.size, Image.LANCZOS)
    dark = ImageChops.offset(m, 8 * K, 14 * K).filter(ImageFilter.GaussianBlur(sh * K / 2)).point(lambda v: int(v * .5)); base.paste((20, 10, 0), mask=dark); base.paste((255, 253, 246), mask=m); base.paste(L, mask=L.getchannel('A'))
P = lambda pts: [(x * K, y * K) for x, y in pts]; INK = '#17151c'
def el(d, x, y, rx, ry, c, o=6): d.ellipse(P([(x - rx, y - ry), (x + rx, y + ry)]), fill=c, outline=INK if o else None, width=o * K)
def poly(d, pts, c, o=6): d.polygon(P(pts), fill=c); d.line(P(pts + pts[:2]), fill=INK, width=o * K, joint='curve') if o else None
def limb(d, pts, w, c, o=6): 
    for ww, cc in ((w + 2 * o, INK), (w, c)):
        d.line(P(pts), fill=cc, width=int(ww * K), joint='curve')
        for x, y in (pts[0], pts[-1]): d.ellipse(P([(x - ww / 2, y - ww / 2), (x + ww / 2, y + ww / 2)]), fill=cc)
def wall(d): d.rectangle(P([(0, 1010), (W, 1625)]), fill='#2fb3a8'); [d.rectangle(P([(x, 1010), (x + 54, 1625)]), fill='#279d94') for x in range(0, W, 108)]; d.rectangle(P([(0, 1625), (W, H)]), fill='#7a3f22'); [d.line(P([(0, y), (W, y)]), fill='#643219', width=5 * K) for y in (1690, 1765, 1850)]
layer(wall, 9)
def ruler(d):
    d.rectangle(P([(900, 720), (1010, 1660)]), fill='#fff', outline=INK, width=6 * K)
    for i in range(32): y = 1645 - i * 29; d.line(P([(900, y), (900 + (62 if i % 5 == 0 else 34), y)]), fill=INK, width=6 * K)
layer(ruler)
SK, SW, TR = '#f3bd94', '#1f9d55', '#3557c9'
def boy(d):
    for s in (-1, 1):                                       # legs, trousers far too short, odd socks
        x = 500 + s * 92; limb(d, [(x, 1290), (x, 1640)], 84, SK); poly(d, [(x - 60, 1600), (x + 60, 1600), (x + 58, 1690), (x - 58, 1690)], '#ff4d6d' if s < 0 else '#ffd21f'); el(d, x + s * 26, 1722, 104, 46, '#fff'); d.rectangle(P([(x - 72 + s * 26, 1738), (x + 72 + s * 26, 1752)]), fill='#d7263d'); limb(d, [(500 + s * 78, 1240), (x, 1440)], 124, TR)
    poly(d, [(330, 860), (670, 860), (690, 1190), (640, 1215), (500, 1225), (360, 1215), (310, 1190)], SW)
    for i in range(5): d.rectangle(P([(334 - i * 3, 905 + i * 62), (666 + i * 3, 928 + i * 62)]), fill='#f7f3e3')
    d.line(P([(330, 860), (310, 1190), (360, 1215), (500, 1225), (640, 1215), (690, 1190), (670, 860)]), fill=INK, width=6 * K, joint='curve'); poly(d, [(375, 1205), (625, 1205), (622, 1255), (378, 1255)], SK)
    for s in (-1, 1): X = lambda v: 500 + s * v; limb(d, [(X(165), 895), (X(300), 830), (X(262), 640)], 66, SK); limb(d, [(X(165), 895), (X(262), 850)], 100, SW); el(d, X(255), 610, 50, 54, SK)
layer(boy)
def ceiling(d):
    r = random.Random(9); top, bot = 872, 1010
    for a, b in ((-20, 318), (694, W + 20)):
        e = b if a < 0 else a; j = [(e + r.randint(-26, 26), y) for y in range(top, bot + 1, 23)]; poly(d, ([(a, top)] + j + [(a, bot)]) if a < 0 else (j + [(b, bot), (b, top)]), '#c96f43')
        for y in (918, 964): d.line(P([(a if a < 0 else e + 28, y), (e - 28 if a < 0 else b, y)]), fill='#8d4524', width=5 * K)
layer(ceiling)
def bricks(d):
    for x, y, a in ((262, 795, 20), (745, 800, -25), (205, 1075, 35), (780, 1080, 12), (840, 790, 50), (145, 800, -40)): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); poly(d, [(x + c * u - s * v, y + s * u + c * v) for u, v in ((-38, -20), (38, -20), (38, 20), (-38, 20))], '#e0814f', 5)
layer(bricks, 7)
def head(d):
    r = random.Random(2)
    C1 = [(500 + 172 * math.cos(math.radians(180 + i * 180 / 14)), 575 + 168 * math.sin(math.radians(180 + i * 180 / 14))) for i in range(15)]; [el(d, x, y, 62, 60, INK, 0) for x, y in C1]; [el(d, x, y, 55, 53, '#ffd86b', 0) for x, y in C1]
    for s in (-1, 1): el(d, 500 + s * 176, 655, 36, 46, SK)
    el(d, 500, 640, 176, 192, SK)
    C2 = [(500 + 138 * math.cos(math.radians(202 + i * 17)), 598 + 122 * math.sin(math.radians(202 + i * 17))) for i in range(9)]; [el(d, x, y, 49, 45, INK, 0) for x, y in C2]; [el(d, x, y, 42, 38, '#ffd86b', 0) for x, y in C2]; d.pieslice(P([(345, 425), (655, 735)]), 200, 340, fill='#ffd86b')
    for x, y, a in ((400, 470, 200), (470, 440, 150), (545, 445, 210), (610, 480, 160), (440, 515, 170), (560, 510, 190), (500, 490, 180)): d.arc(P([(x - 26, y - 24), (x + 26, y + 24)]), a, a + 170, fill='#dba52f', width=7 * K)
    el(d, 500, 690, 170, 142, SK, 0)
    for s in (-1, 1): el(d, 500 + s * 72, 632, 56, 66, '#fff'); el(d, 500 + s * 66, 642, 21, 25, INK, 0); el(d, 500 + s * 60, 633, 7, 8, '#fff', 0); d.line(P([(500 + s * 36, 548), (500 + s * 112, 562)]), fill='#a86c1c', width=15 * K)
    for x, y in ((372, 716), (396, 736), (418, 712), (582, 712), (604, 736), (628, 716)): el(d, x, y, 7, 7, '#c97f52', 0)
    el(d, 500, 702, 22, 18, '#e79a70', 5); el(d, 500, 772, 42, 48, '#5b1420'); el(d, 500, 797, 25, 17, '#ff6b81', 0)
layer(head)
def crew(d):
    x, y = 170, 1500; limb(d, [(x - 24, y + 90), (x - 28, y + 205)], 34, '#2b2b36', 5); limb(d, [(x + 24, y + 90), (x + 28, y + 205)], 34, '#2b2b36', 5); poly(d, [(x - 58, y - 30), (x + 58, y - 30), (x + 50, y + 100), (x - 50, y + 100)], '#d7263d', 5); el(d, x, y - 82, 52, 56, '#a9683f', 5); d.pieslice(P([(x - 56, y - 146), (x + 56, y - 38)]), 180, 360, fill='#2b2b36'); d.rectangle(P([(x + 6, y - 98), (x + 84, y - 86)]), fill='#2b2b36'); el(d, x + 18, y - 72, 9, 11, INK, 0); el(d, x + 24, y - 46, 11, 14, '#5b1420', 0); limb(d, [(x + 48, y - 10), (x + 100, y - 60)], 28, '#d7263d', 5); limb(d, [(x - 48, y - 10), (x - 84, y + 60)], 28, '#d7263d', 5)
    x, y = 770, 1520; limb(d, [(x, y), (x - 66, y + 205)], 12, '#2b2b36', 3); limb(d, [(x, y), (x + 66, y + 205)], 12, '#2b2b36', 3); limb(d, [(x, y), (x, y + 212)], 12, '#2b2b36', 3); poly(d, [(x - 62, y - 92), (x + 74, y - 62), (x + 56, y + 20), (x - 80, y - 10)], '#474757', 5); poly(d, [(x - 66, y - 84), (x - 124, y - 122), (x - 142, y - 40), (x - 80, y - 14)], '#2b2b36', 5); el(d, x - 22, y - 122, 40, 40, '#6d6d80', 5); el(d, x + 56, y - 104, 40, 40, '#6d6d80', 5)
layer(crew, 8)
def label(t, size, x, y, bg, fg, rot, pad=34):
    f = FT(size); w = int(f.getlength(t)) + 2 * pad * K; h = int(size * 1.34 * K); L = Image.new('RGBA', (w, h), bg); ImageDraw.Draw(L).text((w / 2, h / 2 + 2), t, font=f, fill=fg, anchor='mm'); L = L.rotate(rot, expand=True, resample=Image.BICUBIC); S = Image.new('L', base.size, 0); S.paste(L.getchannel('A'), (int(x * K - L.width / 2 + 8 * K), int(y * K - L.height / 2 + 14 * K))); base.paste((20, 10, 0), mask=S.filter(ImageFilter.GaussianBlur(12 * K)).point(lambda v: int(v * .6))); base.paste(L, (int(x * K - L.width / 2), int(y * K - L.height / 2)), L)
label('HE GREW!', 232, 540, 222, '#e01b24', '#fff', 3); label('FILMED TWICE', 104, 500, 1095, '#17151c', '#ffd21f', -3, 26)
im = base.resize((W, H), Image.LANCZOS); n = np.random.default_rng(1).normal(0, 5, (H, W, 1)); im = Image.fromarray(np.clip(np.asarray(im, float) + n, 0, 255).astype('uint8')); im.save(sys.argv[1], quality=93)
