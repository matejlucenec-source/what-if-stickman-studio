"""Hand-composed thumbnails for the mafia videos (owner 2026-12-20: 'náhľady musia byť úderné').
One huge face, dark red background with a glow, 2-3 huge words, a red arrow. python3 mbank/thumbs.py -> /tmp/th_*.jpg"""
import math, os, sys
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kern as K
from PIL import Image


def bg(cr, w, h, c1='#5a0d12', c2='#0d0607', gx=0.7, gy=0.45):
    g = cairo.RadialGradient(w * gx, h * gy, 0, w * gx, h * gy, max(w, h) * 0.75)
    g.add_color_stop_rgba(0, *K.hx(c1)); g.add_color_stop_rgba(1, *K.hx(c2))
    cr.rectangle(0, 0, w, h); cr.set_source(g); cr.fill()


def word(cr, txt, x, y, size, col=(1, 1, 1), stroke=0.18, center=False, w=None):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    e = cr.text_extents(txt)
    if w and e[2] > w: size *= w / e[2]; cr.set_font_size(size); e = cr.text_extents(txt)
    if center: x = x - e[2] / 2 - e[0]
    cr.move_to(x, y); cr.text_path(txt); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgb(0, 0, 0); cr.set_line_width(size * stroke); cr.stroke_preserve(); cr.set_source_rgb(*col); cr.fill()
    return e


def arrow(cr, x0, y0, x1, y1, lw=34):
    a = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0)
    cr.save(); cr.translate(x0, y0); cr.rotate(a)
    cr.move_to(0, -lw / 2); cr.line_to(L - lw * 2.2, -lw / 2); cr.line_to(L - lw * 2.2, -lw * 1.6); cr.line_to(L, 0)
    cr.line_to(L - lw * 2.2, lw * 1.6); cr.line_to(L - lw * 2.2, lw / 2); cr.line_to(0, lw / 2); cr.close_path()
    cr.set_source_rgb(0.9, 0.08, 0.08); cr.fill_preserve(); cr.set_source_rgb(1, 1, 1); cr.set_line_width(8); cr.stroke(); cr.restore()


def glow(cr, x, y, r, col=(1, 0.2, 0.1), a=0.55):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source(g); cr.fill()


def money(cr, x, y, s=1.0, rot=-0.2):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    for k in range(4):
        cr.save(); cr.rotate(-0.25 + k * 0.17); cr.rectangle(-30, -210, 120, 230); K.fill_ol(cr, '#7fb36a', 6)
        cr.arc(30, -110, 28, 0, 2 * math.pi); K.fill_ol(cr, '#a9d394', 4); cr.restore()
    cr.rectangle(-140, -90, 280, 180); K.fill_ol(cr, '#f3e3b5', 7)
    cr.move_to(-140, -90); cr.line_to(0, 10); cr.line_to(140, -90); cr.set_source_rgb(*K.OUT); cr.set_line_width(6); cr.stroke()
    cr.restore()


def save(surf, w, h, path):
    surf.flush(); Image.frombuffer('RGBA', (w, h), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').save(path, quality=92)


def long_a(path, lang='sk'):
    """bus driver -> boss: the same man twice, red arrow, '14 VRÁŽD'"""
    w, h = 1920, 1080; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cr = cairo.Context(s)
    bg(cr, w, h, '#6b0f14', '#0b0506', 0.72, 0.5)
    glow(cr, 1480, 560, 620)
    K.person(cr, 560, 1750, 0, face=1, s=1.55, hair='short', hair_col='#2b211b', top='#3a5a7a', cap='#3a5a7a', mood='normal', look=(0.4, 0))
    K.person(cr, 1480, 1880, 0, face=-1, s=1.95, hair='short', hair_col='#2b211b', big=1.15, top='#1f2024', tie='#8c1c22', mood='evil', sunglasses=True, chain=True)
    arrow(cr, 760, 560, 1110, 560)
    word(cr, {'sk': 'ŠOFÉR', 'en': 'BUS DRIVER'}[lang], 560, 150, 130, center=True, w=720)
    word(cr, {'sk': 'BOSS', 'en': 'MOB BOSS'}[lang], 1480, 150, 150, (1, 0.83, 0.18), center=True, w=760)
    cr.save(); cr.translate(960, 985); cr.rotate(-0.04)
    cr.rectangle(-330, -110, 660, 150); cr.set_source_rgb(0.85, 0.08, 0.08); cr.fill_preserve(); cr.set_source_rgb(0, 0, 0); cr.set_line_width(10); cr.stroke()
    word(cr, {'sk': '14 VRÁŽD', 'en': '14 MURDERS'}[lang], 0, 15, 120, center=True, w=600); cr.restore()
    save(s, w, h, path)


def long_b(path, lang='sk'):
    """mugshot: height chart, huge face, plate '14 VRÁŽD'"""
    w, h = 1920, 1080; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cr = cairo.Context(s)
    cr.rectangle(0, 0, w, h); cr.set_source_rgb(0.62, 0.64, 0.66); cr.fill()
    for k in range(0, 1080, 60):
        cr.move_to(900, k); cr.line_to(1920, k); cr.set_source_rgba(0, 0, 0, 0.35 if k % 180 == 0 else 0.15); cr.set_line_width(5 if k % 180 == 0 else 3); cr.stroke()
    g = cairo.LinearGradient(0, 0, 1100, 0); g.add_color_stop_rgba(0, 0.05, 0.02, 0.02, 1); g.add_color_stop_rgba(1, 0.05, 0.02, 0.02, 0)
    cr.rectangle(0, 0, 1100, h); cr.set_source(g); cr.fill()
    K.person(cr, 1400, 2450, 0, face=1, s=2.9, hair='short', hair_col='#2b211b', big=1.15, top='#1f2024', tie='#8c1c22', mood='evil', look=(-0.2, 0))
    cr.save(); cr.translate(1400, 960); cr.rectangle(-330, -130, 660, 230); K.fill_ol(cr, '#111111', 8)
    word(cr, {'sk': '14 VRÁŽD', 'en': '14 MURDERS'}[lang], 0, 30, 120, (1, 1, 1), center=True, w=600); cr.restore()
    word(cr, {'sk': 'CHCE', 'en': 'HE WANTS'}[lang], 70, 420, 210, (1, 1, 1), w=820)
    word(cr, {'sk': 'VON?', 'en': 'OUT?'}[lang], 70, 680, 270, (1, 0.83, 0.18), w=820)
    save(s, w, h, path)


def short_a(path, lang='sk'):
    """huge thug face from above, envelope with cash, 'ZAPLATÍŠ?'"""
    w, h = 1080, 1920; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cr = cairo.Context(s)
    bg(cr, w, h, '#6b0f14', '#0b0506', 0.5, 0.55); glow(cr, 540, 1150, 700)
    K.person(cr, 520, 3050, 0, face=1, s=3.1, hair='bald', big=1.35, top='#2a2a2e', skin='#e9b893', sunglasses=True, chain=True, mood='evil')
    money(cr, 640, 1640, 1.25, -0.15)
    arrow(cr, 170, 1330, 430, 1560, 30)
    word(cr, {'sk': 'ZAPLATÍŠ?', 'en': 'WILL YOU PAY?'}[lang], 540, 330, 190, (1, 0.83, 0.18), center=True, w=980)
    word(cr, {'sk': 'BYSTRICA 1995', 'en': 'SLOVAKIA 1995'}[lang], 540, 470, 90, center=True, w=900)
    save(s, w, h, path)


MAKE = {'long_a': long_a, 'long_b': long_b, 'short_a': short_a}

if __name__ == '__main__':
    for k, f in MAKE.items(): f(f'/tmp/th_{k}.jpg')
