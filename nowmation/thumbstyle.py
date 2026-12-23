#!/usr/bin/env python3
"""One thumbnail look per channel (owner 2026-12-23: "každý kanál musí mať inú náhľadovku, úderné nadpisy").
    compose(img, text, style) -> PIL image (same size). text: lines split by '|'; *word* = the one highlighted word.
Styles
  story  nowMation / Príbehobox (stories, experiments, fables): dark cinematic grade + vignette, big SERIF words (Crimson Text),
         white, ONE word in signal red, a thin red rule under the text (Kennwerte / Nachtgedanken feel).
  build  3D 'how it's made' channels (EN / DE): bright, clean, technical: heavy grotesque (Archivo Black) in black on white label
         boxes, the key word on an orange box, a thin pointer line toward the picture (cutaway-label look).
(Get New Infos / Naučíme sa keep Nori's yellow-white look; Atlas keeps its map tags; Quietly Legendary keeps archive photos.)
    python3 thumbstyle.py demo <in.jpg> <out.jpg> <style> "Line one|line *two*" """
import os, re, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F_SERIF = os.path.join(HERE, 'fonts', 'CrimsonText-Bold.ttf')
F_BLOCK = os.path.join(HERE, 'fonts', 'ArchivoBlack-Regular.ttf')
RED, ORANGE = (230, 57, 46), (255, 138, 0)


def _words(line):
    return [(w.strip('*'), w.startswith('*') and w.endswith('*') and len(w) > 2) for w in line.split()]


def _fit(lines, path, w_max, size):
    while size > 30:
        f = ImageFont.truetype(path, size)
        if all(sum(f.getlength(w + ' ') for w, _ in _words(l)) <= w_max for l in lines): return f, size
        size -= 4
    return ImageFont.truetype(path, size), size


def _vignette(im, strength=0.75):
    import numpy as np
    W, H = im.size; yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / 1.414
    k = 1 - strength * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6
    a = (np.asarray(im, dtype=np.float32) * k[..., None]).clip(0, 255).astype('uint8')
    return Image.fromarray(a)


def story(img, text):
    W, H = img.size; tall = H > W
    im = ImageEnhance.Color(img.convert('RGB')).enhance(0.75)
    im = ImageEnhance.Brightness(im).enhance(0.85)
    warm = Image.new('RGB', im.size, (40, 22, 10)); im = Image.blend(im, warm, 0.12)
    im = _vignette(im, 0.8)
    # dark band where the words sit
    band = Image.new('L', im.size, 0); bd = ImageDraw.Draw(band)
    if tall: bd.rectangle([0, int(H * 0.08), W, int(H * 0.46)], fill=110)
    else: bd.rectangle([0, 0, int(W * 0.62), H], fill=140)
    band = band.filter(ImageFilter.GaussianBlur(W / 10))
    im = Image.composite(Image.new('RGB', im.size, (6, 6, 8)), im, band)
    lines = [l.strip() for l in text.split('|') if l.strip()]
    box_w = W * (0.86 if tall else 0.56)
    f, sz = _fit(lines, F_SERIF, box_w, int(W * (0.17 if tall else 0.1)))
    d = ImageDraw.Draw(im)
    x0 = (W - box_w) / 2 if tall else W * 0.05
    y = H * 0.13 if tall else H * 0.5 - len(lines) * sz * 0.55
    for l in lines:
        ws = _words(l); lw = sum(f.getlength(w + ' ') for w, _ in ws) - f.getlength(' ')
        x = (W - lw) / 2 if tall else x0
        for w, hl in ws:
            d.text((x + 3, y + 5), w, font=f, fill=(0, 0, 0))
            d.text((x, y), w, font=f, fill=RED if hl else (245, 240, 230), stroke_width=max(2, int(sz * 0.035)), stroke_fill=(10, 8, 8))
            x += f.getlength(w + ' ')
        y += sz * 1.08
    rx = (W - box_w * 0.3) / 2 if tall else x0
    d.rectangle([rx, y + sz * 0.15, rx + box_w * 0.3, y + sz * 0.15 + max(6, sz * 0.06)], fill=RED)
    return im


def build(img, text):
    W, H = img.size; tall = H > W
    im = ImageEnhance.Brightness(img.convert('RGB')).enhance(1.08); im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.15)
    lines = [l.strip().upper() for l in text.split('|') if l.strip()]
    box_w = W * (0.84 if tall else 0.5)
    f, sz = _fit(lines, F_BLOCK, box_w, int(W * (0.11 if tall else 0.07)))
    d = ImageDraw.Draw(im)
    x0 = W * 0.08 if tall else W * 0.045; y = H * (0.1 if tall else 0.12); pad = sz * 0.22
    last = None
    for l in lines:
        ws = _words(l); x = x0
        for w, hl in ws:
            tw = f.getlength(w)
            d.rectangle([x - pad, y - pad * 0.6, x + tw + pad, y + sz * 1.05], fill=ORANGE if hl else (255, 255, 255))
            d.text((x, y - sz * 0.08), w, font=f, fill=(255, 255, 255) if hl else (17, 17, 17))
            x += tw + pad * 2.4
        last = (x, y + sz * 0.5); y += sz * 1.35
    if last:                                             # pointer from the label toward the picture centre
        px, py = (W * 0.62, H * 0.6) if tall else (W * 0.66, H * 0.58)
        d.line([last, (px, py)], fill=(17, 17, 17), width=max(4, int(sz * 0.07)))
        r = sz * 0.16; d.ellipse([px - r, py - r, px + r, py + r], fill=ORANGE, outline=(17, 17, 17), width=max(3, int(sz * 0.05)))
    return im


STYLES = {'story': story, 'build': build}


def auto_lines(text, per_line=14):
    """'|' = line breaks and *word* = highlight; when missing: wrap at ~per_line characters and highlight the longest word of the
    last line (the punch usually sits at the end)"""
    if '|' not in text:
        out, cur = [], ''
        for w in text.split():
            if cur and len(cur) + 1 + len(w) > per_line: out.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        out.append(cur); text = '|'.join(out)
    if '*' not in text:
        ls = text.split('|'); ws = ls[-1].split(); k = max(range(len(ws)), key=lambda i: len(ws[i].strip('?!.,')))
        ws[k] = '*' + ws[k] + '*'; ls[-1] = ' '.join(ws); text = '|'.join(ls)
    return text


def compose(img, text, style):
    tall = img.size[1] > img.size[0]
    return STYLES[style](img, auto_lines(text, 16 if tall else 13))


if __name__ == '__main__' and sys.argv[1] == 'demo':
    compose(Image.open(sys.argv[2]), sys.argv[5], sys.argv[4]).save(sys.argv[3], quality=92)
