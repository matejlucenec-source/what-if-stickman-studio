#!/usr/bin/env python3
"""Poster thumbnails for our drawn channels (owner 2026-12-27: "zase si prestal robiť tie dobré náhľadovky").
The look that works for us (Quietly Legendary 'ONE MAN SAID NO', ql/poster.py): a red picture of the event behind, ONE huge subject cut out
with a thick white edge, 2-4 giant words, one of them on a torn gold paper. Here the subject is a drawn layer (cairo, transparent) instead of
an archive photo, so Nori, the magpie or a gold bar get the same punch.
    from poster_kit import red_bg, glow, sticker, words, save
Words never stand where YouTube puts the length badge (16:9, lower right) or the title (9:16, below 72 %): week/thumbguard.py."""
import os, random, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'week')); import thumbguard as G
ABRIL, BLOCK = (os.path.join(HERE, 'fonts', n) for n in ('AbrilFatface-Regular.ttf', 'ArchivoBlack-Regular.ttf'))
GOLD, INK, CREAM = (255, 205, 60), (14, 8, 8), (255, 250, 238)


def _bw(im, clip=2.6):
    g = np.asarray(ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)); g = cv2.createCLAHE(clip, (6, 6)).apply(g); return cv2.addWeighted(g, 1.5, cv2.GaussianBlur(g, (0, 0), 3), -.5, 0)


def _crop(im, W, H, focus=(.5, .5), zoom=1.0):
    r = W / H; w, h = (im.width, im.width / r) if im.width / im.height < r else (im.height * r, im.height); w, h = w / zoom, h / zoom
    x = min(max(0, focus[0] * im.width - w / 2), im.width - w); y = min(max(0, focus[1] * im.height - h / 2), im.height - h); return im.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.LANCZOS)


def red_bg(photo, W, H, focus=(.5, .5), zoom=1.0, dark=(52, 2, 6), light=(246, 62, 36), blur=1.0):
    """a photo (or any picture) turned into the red duotone background"""
    im = photo if isinstance(photo, Image.Image) else Image.open(photo).convert('RGB')
    g = cv2.GaussianBlur(_bw(_crop(im, W, H, focus, zoom), 3.0), (0, 0), W / 700 * blur).astype(np.float32) / 255; g = np.clip((g - .5) * 1.15 + .5, 0, 1)[..., None]
    return Image.fromarray((np.array(dark) * (1 - g) + np.array(light) * g).astype(np.uint8))


def glow(im, x, y, r, col=(255, 210, 90), a=.75):
    W, H = im.size; yy, xx = np.mgrid[0:H, 0:W]; m = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** 1.6 * a
    f = np.asarray(im).astype(np.float32); f = f * (1 - m[..., None]) + np.array(col) * m[..., None]; return Image.fromarray(f.clip(0, 255).astype(np.uint8))


def vignette(im, k=.55):
    W, H = im.size; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * .7), (yy - H / 2) / (H * .7)); v = (1 - k * np.clip(r - .45, 0, 1) ** 1.2)[..., None]
    return Image.fromarray((np.asarray(im) * v).astype(np.uint8))


def sticker(im, layer, x, y, h=None, w=None, edge=None, anchor='mb', shadow=True, fill=None):
    """paste an RGBA layer (cropped to its content) with a thick white edge; (x, y) = anchor point; size by height h or width w"""
    a = np.asarray(layer.split()[-1]); ys, xs = np.nonzero(a > 8)
    if not len(xs): return im
    layer = layer.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    if fill:                                         # gaps inside a group (between stacked bars) become one solid shape
        a0 = np.asarray(layer.split()[-1]); kk = max(5, layer.width // 25) | 1; cl = cv2.morphologyEx((a0 > 8).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
        back = Image.new('RGBA', layer.size, (*fill, 0)); back.putalpha(Image.fromarray(cl * 255)); back.alpha_composite(layer); layer = back
    k = (h / layer.height) if h else (w / layer.width); layer = layer.resize((max(1, int(layer.width * k)), max(1, int(layer.height * k))), Image.LANCZOS)
    W = im.width; e = edge or max(8, W // 120); P = e * 3; a = cv2.copyMakeBorder(np.asarray(layer.split()[-1]), P, P, P, P, cv2.BORDER_CONSTANT)
    rgb = Image.new('RGBA', (layer.width + 2 * P, layer.height + 2 * P)); rgb.paste(layer, (P, P))
    ed = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1))), (0, 0), 1.3); ox = int(x - rgb.width / 2) if anchor[0] == 'm' else int(x) if anchor[0] == 'l' else int(x - rgb.width)
    oy = int(y - rgb.height + P) if anchor[1] == 'b' else int(y - rgb.height / 2) if anchor[1] == 'm' else int(y - P); sh = Image.fromarray(ed)
    if shadow: im.paste((20, 0, 3), (ox + e, oy + int(e * 1.4)), sh.filter(ImageFilter.GaussianBlur(e * 2)).point(lambda v: v * 8 // 10))
    im.paste((255, 255, 255), (ox, oy), sh); im.paste(rgb, (ox, oy), rgb); return im


def _torn(d, box, col, s, seed):
    x0, y0, x1, y1 = box; r = random.Random(seed); n = 22; up = [(x0 + (x1 - x0) * i / n, y0 + r.uniform(-.05, .05) * s) for i in range(n + 1)]; lo = [(x0 + (x1 - x0) * i / n, y1 + r.uniform(-.05, .05) * s) for i in range(n, -1, -1)]
    d.polygon([(a + s * .06, b + s * .09) for a, b in up + lo], fill=(10, 0, 2)); d.polygon(up + lo, fill=col)


def words(im, l1, l2, kicker='', side='l', box_w=None, top=None, room=None):
    """l1 cream words, l2 words on torn gold paper ('|' = new line); 16:9 on the left (or right), 9:16 at the top"""
    W, H = im.size; tall = H > W; d = ImageDraw.Draw(im); box_w = box_w or W * (.88 if tall else .5); room = room or H * (.3 if tall else .8)
    L = [(t.strip(), 0) for t in l1.upper().split('|') if t.strip()] + [(t.strip(), 1) for t in l2.upper().split('|') if t.strip()]
    size = lambda t, mx: next(s for s in range(int(mx), 20, -2) if ImageFont.truetype(ABRIL, s).getlength(t) <= box_w * .96)
    Z = [size(t, H * (.125 if tall else .3)) for t, _ in L]; k = min(1, room / sum(z * 1.04 for z in Z)); Z = [int(z * k) for z in Z]; tot = sum(z * 1.04 for z in Z)
    y = top if top is not None else (H * (.1 if tall else 0) + (0 if tall else (H - tot) * .45)); seen = []
    if kicker:
        f = ImageFont.truetype(BLOCK, int(W * (.043 if tall else .026))); w = f.getlength(kicker); kx, ky = ((W - w) / 2 if tall else W * .045 if side == 'l' else W * .955 - w), H * (.068 if tall else .045)
        d.rectangle([kx - 14, ky - 5, kx + w + 14, ky + f.size * 1.25], fill=INK); d.text((kx, ky), kicker, font=f, fill=GOLD); seen.append((kx, ky, kx + w, ky + f.size))
    for i, ((t, hot), z) in enumerate(zip(L, Z)):
        f = ImageFont.truetype(ABRIL, z); w = f.getlength(t); x = (W - w) / 2 if tall else (W * .045 if side == 'l' else W * .955 - w); b = f.getbbox(t); tp, bt = y + b[1], y + b[3]
        if hot: _torn(d, (x - z * .13, tp - z * .1, x + w + z * .13, bt + z * .1), GOLD, z, i + 3); d.text((x, y), t, font=f, fill=INK)
        else: d.text((x + z * .04, y + z * .06), t, font=f, fill=(20, 0, 2), stroke_width=int(z * .06), stroke_fill=(20, 0, 2)); d.text((x, y), t, font=f, fill=CREAM, stroke_width=int(z * .05), stroke_fill=INK)
        seen.append((x, tp, x + w, bt)); y += z * 1.04
    for b in seen: assert G.free(W, H, b), f'words in the zone YouTube covers: {b}'
    return im


def save(im, out, size=None):
    im = vignette(im, .35)
    if size: im = im.resize(size, Image.LANCZOS)
    im.convert('RGB').save(out, quality=94); f = G.faults(out); print(os.path.basename(out), 'OK' if not f else 'WRONG: ' + ', '.join(f)); return f
