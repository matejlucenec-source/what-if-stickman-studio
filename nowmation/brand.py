"""Shared look for all channels: eye-catching thumbnails, opening hook, end card with subscribe button,
channel watermark and the subscribe line that is spoken at the end of every video."""
import math
import cairocffi as cairo

W, H = 1080, 1920
FONT = 'Montserrat'
YELLOW = (1.0, 0.78, 0.13)
RED = (0.93, 0.16, 0.18)

BRANDS = {
    'story': {'en': 'nowMation', 'sk': 'Príbehobox', 'accent': (1.0, 0.62, 0.15)},
    'gni': {'en': 'Get New Infos', 'sk': 'Naučíme sa', 'accent': (0.2, 0.78, 0.95)},
}
CTA = {
    'story': {'en': 'Subscribe for a new story every day.', 'sk': 'Daj odber, každý deň tu máš nový príbeh.'},
    'gni': {'en': "Subscribe, so you don't miss the next one.", 'sk': 'Daj odber, nech ti neujde ďalšie video.'},
}
BUTTON = {'en': 'SUBSCRIBE', 'sk': 'ODBER'}
COMMENT = {'en': 'Answer in the comments', 'sk': 'Odpovedz v komentároch'}


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def _font(cr, size): cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)


def _lines(cr, words, size, maxw):
    _font(cr, size); out, cur = [], []
    for w in words:
        t = ' '.join(cur + [w])
        if cr.text_extents(t)[2] > maxw and cur: out.append(cur); cur = [w]
        else: cur.append(w)
    if cur: out.append(cur)
    return out


def punch_text(cr, text, y, size, alpha=1.0, hl_last=True, maxw=W * 0.9, max_lines=4):
    """Big thumbnail-style text: white with heavy black outline, the key (last) word in black on a yellow block."""
    words = text.upper().split()
    while True:
        lines = _lines(cr, words, size, maxw)
        if len(lines) <= max_lines or size < 70: break
        size *= 0.9
    _font(cr, size); sp = cr.text_extents(' ')[4]; lh = size * 1.12
    for li, ln in enumerate(lines):
        wid = sum(cr.text_extents(w)[4] for w in ln) + sp * (len(ln) - 1)
        x = (W - wid) / 2; yy = y + li * lh
        for wi, w in enumerate(ln):
            ext = cr.text_extents(w); key = hl_last and li == len(lines) - 1 and wi == len(ln) - 1
            if key:
                cr.save(); cr.translate(x + ext[4] / 2, yy - size * 0.35); cr.rotate(-0.035)
                rrect(cr, -ext[4] / 2 - 18, -size * 0.62, ext[4] + 36, size * 1.08, 14)
                cr.set_source_rgba(*YELLOW, alpha); cr.fill(); cr.restore()
            cr.move_to(x - ext[0], yy); cr.text_path(w)
            if not key:
                cr.set_source_rgba(0, 0, 0, alpha); cr.set_line_width(size * 0.16); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
                cr.set_source_rgba(1, 1, 1, alpha)
            else:
                cr.set_source_rgba(0.05, 0.05, 0.08, alpha)
            cr.fill(); x += ext[4] + sp
    return y + len(lines) * lh


def arrow(cr, x1, y1, x2, y2, col=RED, width=26):
    """Hand-drawn style curved arrow (thumbnail pointer)."""
    mx, my = (x1 + x2) / 2 + (y2 - y1) * 0.25, (y1 + y2) / 2 - (x2 - x1) * 0.25
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, c in ((width + 14, (1, 1, 1)), (width, col)):
        cr.move_to(x1, y1); cr.curve_to(mx, my, mx, my, x2, y2); cr.set_source_rgb(*c); cr.set_line_width(lw); cr.stroke()
    ang = math.atan2(y2 - my, x2 - mx); L = width * 2.6
    for grow, c in ((10, (1, 1, 1)), (0, col)):
        l = L + grow
        cr.move_to(x2 + math.cos(ang) * grow * 0.6, y2 + math.sin(ang) * grow * 0.6)
        cr.line_to(x2 - math.cos(ang - 0.5) * l, y2 - math.sin(ang - 0.5) * l)
        cr.line_to(x2 - math.cos(ang + 0.5) * l, y2 - math.sin(ang + 0.5) * l); cr.close_path(); cr.set_source_rgb(*c); cr.fill()


def glow(cr, x, y, r, col, a=0.55):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.paint()


def thumb_overlay(cr, text, brand, lang, target=(W * 0.5, H * 0.6)):
    """Everything on top of the picture: dark top fade, punchy text, red arrow to the subject, brand tag."""
    acc = BRANDS[brand]['accent']
    glow(cr, target[0], target[1], 700, acc, 0.5)
    g = cairo.LinearGradient(0, 0, 0, H * 0.5); g.add_color_stop_rgba(0, 0, 0, 0, 0.85); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.paint()
    bottom = punch_text(cr, text, 300, 150)
    sx = W * 0.83; sy = min(bottom + 40, H * 0.5)
    arrow(cr, sx, sy, target[0] + 250, target[1] - 40)
    tag(cr, BRANDS[brand][lang], acc, 1.0)


def tag(cr, name, acc, a):
    """small round channel logo in the top-left corner (falls back to a name pill)"""
    try:
        import logos; img = logos.surface(name)
    except Exception:
        img = None
    if img is not None:
        x, y, d = 40, 44, 112
        cr.arc(x + d / 2, y + d / 2, d / 2 + 4, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.85 * a); cr.fill()
        cr.save(); cr.translate(x, y); cr.scale(d / img.get_width(), d / img.get_height())
        cr.set_source_surface(img, 0, 0); cr.paint_with_alpha(a); cr.restore()
        return
    _font(cr, 34); e = cr.text_extents(name)
    rrect(cr, 36, 48, e[4] + 52, 62, 31); cr.set_source_rgba(0, 0, 0, 0.45 * a); cr.fill()
    cr.arc(66, 79, 9, 0, 2 * math.pi); cr.set_source_rgba(*acc, a); cr.fill()
    cr.move_to(84 - e[0], 92); cr.set_source_rgba(1, 1, 1, 0.92 * a); cr.show_text(name)


def hook(cr, text, t, dur=2.0):
    """opening hook: the thumbnail line pops in at the top for the first seconds"""
    if t > dur + 0.4: return
    a = ease(t / 0.2) * (1 - ease((t - dur) / 0.4))
    k = 0.85 + 0.15 * ease(t / 0.25)
    cr.save(); cr.translate(W / 2, 330); cr.scale(k, k); cr.translate(-W / 2, -330)
    punch_text(cr, text, 330, 104, a, max_lines=3)
    cr.restore()


def end_card(cr, question, brand, lang, t, a, click_at=2.1):
    """end of every video: the question + a comment hint + a pulsing subscribe button with a 'click'"""
    acc = BRANDS[brand]['accent']
    cr.set_source_rgba(0, 0, 0, 0.62 * a); cr.paint()
    _font(cr, 76)
    lines = _lines(cr, question.split(), 76, W * 0.84); y = 560
    for ln in lines:
        s = ' '.join(ln); e = cr.text_extents(s)
        cr.move_to((W - e[4]) / 2 - e[0], y); cr.text_path(s)
        cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(12); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(1, 1, 1, a); cr.fill(); y += 92
    # comment hint
    _font(cr, 44); s = COMMENT[lang]; e = cr.text_extents(s)
    bw = e[4] + 130; bx = (W - bw) / 2; by = y + 30
    rrect(cr, bx, by, bw, 84, 42); cr.set_source_rgba(*acc, 0.95 * a); cr.fill()
    # speech bubble icon
    cx, cy = bx + 52, by + 42
    rrect(cr, cx - 24, cy - 18, 48, 32, 9); cr.move_to(cx - 8, cy + 14); cr.line_to(cx - 14, cy + 26); cr.line_to(cx + 4, cy + 14); cr.close_path()
    cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.move_to(bx + 92 - e[0], by + 57); cr.set_source_rgba(0.05, 0.05, 0.08, a); cr.show_text(s)
    # subscribe button: appears, a hand 'clicks', turns grey with a bell
    u = t - 0.6
    if u > 0:
        c0 = max(1.2, click_at - 0.6); clicked = u > c0
        pulse = 1 + (0.05 * math.sin(u * 7) if not clicked else 0) - (0.08 * math.exp(-(u - c0) * 10) if clicked else 0)
        _font(cr, 58); s = BUTTON[lang]; e = cr.text_extents(s)
        bw = e[4] + 190; bh = 118; bx = (W - bw) / 2; by = 1260
        cr.save(); cr.translate(W / 2, by + bh / 2); cr.scale(pulse * ease(u / 0.3), pulse * ease(u / 0.3)); cr.translate(-W / 2, -(by + bh / 2))
        rrect(cr, bx, by, bw, bh, bh / 2)
        cr.set_source_rgba(*((0.35, 0.35, 0.38) if clicked else RED), a); cr.fill()
        # bell
        bx2, by2 = bx + 70, by + bh / 2
        cr.move_to(bx2 - 22, by2 + 14); cr.curve_to(bx2 - 18, by2 - 30, bx2 + 18, by2 - 30, bx2 + 22, by2 + 14); cr.close_path()
        cr.set_source_rgba(1, 1, 1, a); cr.fill(); cr.arc(bx2, by2 + 20, 7, 0, 2 * math.pi); cr.fill()
        if clicked:
            for k in (-1, 1):
                cr.move_to(bx2 + k * 30, by2 - 22); cr.line_to(bx2 + k * 40, by2 - 30); cr.set_line_width(5); cr.stroke()
        cr.move_to(bx + 120 - e[0], by + bh / 2 + 21); cr.set_source_rgba(1, 1, 1, a); cr.show_text(s)
        cr.restore()
        # hand cursor tapping the button
        if u < c0 + 1.1:
            p = ease((u - (c0 - 1.0)) / 0.9); hx = W * 0.85 - (W * 0.85 - (W / 2 + 60)) * p; hy = 1560 - (1560 - (by + bh * 0.7)) * p
            press = 0.85 if c0 - 0.1 < u < c0 + 0.15 else 1
            cr.save(); cr.translate(hx, hy); cr.scale(press, press)
            cr.arc(0, 0, 30, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.fill()
            cr.arc(0, 0, 30, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, 0.8 * a); cr.set_line_width(5); cr.stroke()
            cr.restore()
    tag(cr, BRANDS[brand][lang], acc, a)
