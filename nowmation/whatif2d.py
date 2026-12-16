"""'Čo sa stane, keď...' look: round-headed expressive cartoon people in detailed 2.5D sets (cairo, free).
python3 whatif2d.py out_dir   -> sample stills"""
import math, os, sys
import cairocffi as cairo

W, H = 1080, 1920
INK = (0.13, 0.09, 0.07)


def hexc(h, a=1.0):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def fill_stroke(cr, col, lw=6, ink=INK):
    cr.set_source_rgba(*col); cr.fill_preserve()
    cr.set_source_rgb(*ink); cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def poly(cr, pts):
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path()


def grad_v(cr, y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *c0); g.add_color_stop_rgba(1, *c1); return g


# ------------------------------------------------------------------ people
def person(cr, x, y, s=1.0, face='neutral', skin='#f6d9bf', hair='short', hair_col='#2a1d16', top='#3d7be0',
           pants='#3a2a22', look=0, arm='down', sweat=False, glasses=False, sitting=False, blush=True, legs=True, lid=0.0, breath=0.0):
    """x, y = feet point. Big round head, expressive brows, simple body, stick limbs (like the owner's reference)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s * (1 + 0.012 * breath))
    hr = 78; body_h = 150 if not sitting else 120; head_cy = -(body_h + (0 if sitting else 170) + hr - 10)
    hip = -(0 if sitting else 170)
    # legs
    if legs:
        cr.set_source_rgb(*hexc(pants)[:3]); cr.set_line_width(11); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        if sitting:
            for dx in (-22, 22): cr.move_to(dx, hip); cr.line_to(dx + 55, hip); cr.line_to(dx + 55, hip + 120); cr.stroke()
        else:
            for dx in (-24, 24): cr.move_to(dx, hip); cr.line_to(dx * 1.1, -8); cr.stroke()
            cr.set_source_rgb(*INK)
            for dx in (-24, 24): cr.arc(dx * 1.1 + (6 if dx > 0 else -6), -4, 11, math.pi, 2 * math.pi); cr.fill()
    # body
    tw = 104
    rrect(cr, -tw / 2, hip - body_h, tw, body_h, 34); fill_stroke(cr, hexc(top), 6)
    # arms
    cr.set_source_rgb(*INK); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    sh = hip - body_h + 30
    if arm == 'down':
        for sx in (-1, 1): cr.move_to(sx * tw / 2 - sx * 4, sh); cr.curve_to(sx * 70, sh + 40, sx * 72, sh + 80, sx * 64, sh + 110); cr.stroke()
    elif arm == 'point':
        cr.move_to(-tw / 2 + 4, sh); cr.curve_to(-70, sh + 40, -72, sh + 80, -64, sh + 110); cr.stroke()
        cr.move_to(tw / 2 - 4, sh); cr.line_to(tw / 2 + 120, sh - 8); cr.stroke()
        cr.arc(tw / 2 + 126, sh - 8, 9, 0, 2 * math.pi); cr.fill()
    elif arm == 'up':
        for sx in (-1, 1): cr.move_to(sx * tw / 2 - sx * 4, sh); cr.line_to(sx * 96, sh - 110); cr.stroke()
    # head
    cr.arc(0, head_cy, hr, 0, 2 * math.pi); fill_stroke(cr, hexc(skin), 6)
    hc = hexc(hair_col)
    if hair == 'short':
        cr.arc(0, head_cy, hr + 2, math.pi * 1.08, math.pi * 1.92); cr.close_path(); fill_stroke(cr, hc, 6)
    elif hair == 'curly':
        for i in range(9):
            a = math.pi * (1.0 + i / 8); cr.arc(math.cos(a) * hr * .88, head_cy + math.sin(a) * hr * .88, 22, 0, 2 * math.pi)
            fill_stroke(cr, hc, 5)
    elif hair == 'bun':
        cr.arc(0, head_cy - hr - 14, 26, 0, 2 * math.pi); fill_stroke(cr, hc, 6)
        cr.arc(0, head_cy, hr + 2, math.pi * 1.05, math.pi * 1.95); cr.close_path(); fill_stroke(cr, hc, 6)
    elif hair == 'cap':
        cr.arc(0, head_cy - 6, hr + 4, math.pi, 2 * math.pi); cr.close_path(); fill_stroke(cr, hc, 6)
        rrect(cr, 10 * (1 if look >= 0 else -1), head_cy - 18, 90 * (1 if look >= 0 else -1), 18, 8); fill_stroke(cr, hc, 5)
    # face
    ex = look * 10; ey = head_cy + 6
    brow = {'sleep': .3, 'neutral': 0, 'worried': -1, 'angry': 1, 'smug': .4, 'shock': -1.4, 'happy': -.3}.get(face, 0)
    for sx in (-1, 1):
        cx = sx * 28 + ex
        if face == 'sleep':
            cr.set_line_width(6); cr.set_source_rgb(*INK); cr.arc(cx, ey - 4, 13, .15 * math.pi, .85 * math.pi); cr.stroke()
        elif face == 'smug':
            cr.set_line_width(6); cr.set_source_rgb(*INK); cr.move_to(cx - 12, ey); cr.line_to(cx + 12, ey); cr.stroke()
        else:
            r = 15 if face == 'shock' else 12
            cr.arc(cx, ey, r, 0, 2 * math.pi); fill_stroke(cr, (1, 1, 1, 1), 4)
            cr.arc(cx + look * 4, ey + 2, 6, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
            if lid > 0.02:   # eyelid closing from the top
                cr.save(); cr.arc(cx, ey, r + 1, 0, 2 * math.pi); cr.clip()
                cr.rectangle(cx - r - 2, ey - r - 2, 2 * r + 4, (2 * r + 4) * min(1, lid)); cr.set_source_rgba(*hexc(skin)); cr.fill(); cr.restore()
                cr.set_line_width(5); cr.set_source_rgb(*INK); ly = ey - r + 2 * r * min(1, lid)
                w_ = math.sqrt(max(0, r * r - (ly - ey) ** 2)); cr.move_to(cx - w_, ly); cr.line_to(cx + w_, ly); cr.stroke()
        # eyebrows
        cr.set_line_width(7); cr.set_source_rgb(*INK)
        y_in = ey - 26 + brow * 7; y_out = ey - 26 - brow * 7
        cr.move_to(cx - sx * 16, y_in); cr.line_to(cx + sx * 16, y_out); cr.stroke()
    if glasses:
        cr.set_line_width(4); cr.set_source_rgb(*INK)
        for sx in (-1, 1): cr.arc(sx * 28 + ex, ey, 21, 0, 2 * math.pi); cr.stroke()
        cr.move_to(-7 + ex, ey); cr.line_to(7 + ex, ey); cr.stroke()
    if blush:
        for sx in (-1, 1): cr.arc(sx * 46 + ex, ey + 26, 12, 0, 2 * math.pi); cr.set_source_rgba(1, .45, .5, .35); cr.fill()
    # mouth
    my = ey + 40; cr.set_line_width(6); cr.set_source_rgb(*INK)
    if face in ('happy', 'smug'):
        cr.arc(ex, my - 12, 18, .2 * math.pi, .8 * math.pi); cr.stroke()
    elif face == 'shock':
        cr.save(); cr.translate(ex, my); cr.scale(1, 1.3); cr.arc(0, 0, 11, 0, 2 * math.pi); cr.restore(); fill_stroke(cr, hexc('#5a1d1d'), 5)
    elif face == 'sleep':
        cr.arc(ex, my, 9, 0, 2 * math.pi); fill_stroke(cr, hexc('#5a1d1d'), 4)
    elif face in ('worried', 'angry'):
        cr.arc(ex, my + 12, 16, 1.2 * math.pi, 1.8 * math.pi); cr.stroke()
    else:
        cr.move_to(ex - 12, my); cr.line_to(ex + 12, my); cr.stroke()
    if sweat:
        sx_, sy_ = hr * .78, head_cy - hr * .5
        cr.move_to(sx_, sy_ - 26); cr.curve_to(sx_ + 18, sy_, sx_ + 14, sy_ + 18, sx_, sy_ + 18)
        cr.curve_to(sx_ - 14, sy_ + 18, sx_ - 18, sy_, sx_, sy_ - 26); fill_stroke(cr, hexc('#8fd3ff'), 4)
    cr.restore()


# ------------------------------------------------------------------ sets
def seat(cr, x, y, s, col='#2f6fd6', back=True):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    dark = tuple(c * .72 for c in hexc(col)[:3]) + (1,)
    rrect(cr, -95, -330, 190, 300, 46); cr.set_source_rgba(*grad_v(cr, -330, -30, hexc(col), dark) and (0, 0, 0, 0))
    g = grad_v(cr, -330, -30, hexc(col), dark); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    rrect(cr, -60, -318, 120, 70, 16); fill_stroke(cr, hexc('#e8eef7'), 4)  # headrest cover
    rrect(cr, -110, -60, 220, 80, 26); cr.set_source(grad_v(cr, -60, 20, hexc(col), dark)); cr.fill_preserve()
    cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.restore()


def plane_cabin(cr):
    vx, vy = W / 2, 760  # vanishing point
    # ceiling / walls / floor
    poly(cr, [(0, 0), (W, 0), (vx + 150, vy - 170), (vx - 150, vy - 170)]); cr.set_source(grad_v(cr, 0, vy, hexc('#f3f1ea'), hexc('#d9d6cc'))); cr.fill()
    poly(cr, [(0, 0), (vx - 150, vy - 170), (vx - 150, vy + 120), (0, H)]); cr.set_source(grad_v(cr, 0, H, hexc('#e9edf3'), hexc('#c7cfdb'))); cr.fill()
    poly(cr, [(W, 0), (vx + 150, vy - 170), (vx + 150, vy + 120), (W, H)]); cr.set_source(grad_v(cr, 0, H, hexc('#e9edf3'), hexc('#c7cfdb'))); cr.fill()
    poly(cr, [(0, H), (vx - 150, vy + 120), (vx + 150, vy + 120), (W, H)]); cr.set_source(grad_v(cr, vy, H, hexc('#5d6b86'), hexc('#3e4a62'))); cr.fill()
    poly(cr, [(W / 2 - 230, H), (vx - 40, vy + 120), (vx + 40, vy + 120), (W / 2 + 230, H)]); cr.set_source(grad_v(cr, vy, H, hexc('#b8457a'), hexc('#8e2f5c'))); cr.fill()
    # back wall with lavatory door
    rrect(cr, vx - 150, vy - 170, 300, 290, 0); cr.set_source_rgba(*hexc('#f7f8fb')); cr.fill()
    rrect(cr, vx - 60, vy - 140, 120, 250, 10); fill_stroke(cr, hexc('#e3e7ef'), 4)
    cr.select_font_face('Montserrat', 0, 1); cr.set_font_size(40); cr.set_source_rgba(*hexc('#1d3c78')); cr.move_to(vx - 33, vy - 70); cr.show_text('WC')
    # overhead bins (one clean band per side) + windows
    for side in (-1, 1):
        xo, xi = W / 2 + side * W / 2, vx + side * 150
        poly(cr, [(xo, 0), (xi, vy - 170), (xi, vy - 120), (xo, 330)]); fill_stroke(cr, hexc('#f1efe8'), 5)
        cr.set_source_rgba(*INK); cr.set_line_width(3)
        for k in range(1, 5):
            t = 1 - (1 - k / 5) ** 1.7; x = xo + (xi - xo) * t
            cr.move_to(x, (vy - 170) * t); cr.line_to(x, 330 + (vy - 120 - 330) * t); cr.stroke()
        for k in range(5):
            t = 1 - (1 - (k + .25) / 5) ** 1.7; t2 = 1 - (1 - (k + .6) / 5) ** 1.7
            x0, x1 = xo + (xi - xo) * t, xo + (xi - xo) * t2
            y0 = 400 + (vy - 100 - 400) * t; h = 170 * (1 - t) + 26
            xa, xb = min(x0, x1), max(x0, x1)
            rrect(cr, xa, y0, xb - xa, h, min(xb - xa, h) * .45); cr.set_source(grad_v(cr, y0, y0 + h, hexc('#6fb6ff'), hexc('#cfe8ff'))); cr.fill_preserve()
            cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
    # far seat rows
    for k in range(4, 0, -1):
        t = k / 5; sc = .25 + .75 * (1 - t) ** 1.3
        yy = vy + 120 + (H - vy - 120) * (1 - t) ** 1.6 - 40 * sc
        for side in (-1, 1):
            xx = W / 2 + side * (110 + 300 * (1 - t) ** 1.2) * 1.0
            seat(cr, xx, yy, sc * .9)


def highway_night(cr):
    cr.set_source(grad_v(cr, 0, 900, hexc('#0b1430'), hexc('#2b2d5a'))); cr.rectangle(0, 0, W, 900); cr.fill()
    for i in range(60):
        x = (i * 397) % W; y = (i * 211) % 700; cr.arc(x, y, 2 + i % 3, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .5 + (i % 4) * .1); cr.fill()
    cr.arc(840, 260, 70, 0, 2 * math.pi); cr.set_source_rgba(*hexc('#fff4c9')); cr.fill()
    # hills
    cr.move_to(0, 900)
    for x in range(0, W + 60, 60): cr.line_to(x, 820 + 40 * math.sin(x / 140))
    cr.line_to(W, 1000); cr.line_to(0, 1000); cr.close_path(); cr.set_source_rgba(*hexc('#141a33')); cr.fill()
    cr.set_source(grad_v(cr, 880, H, hexc('#1c2333'), hexc('#2c3446'))); cr.rectangle(0, 880, W, H - 880); cr.fill()
    poly(cr, [(W / 2 - 40, 880), (W / 2 + 40, 880), (W + 300, H), (-300, H)]); cr.set_source(grad_v(cr, 880, H, hexc('#3a3f4c'), hexc('#4a505e'))); cr.fill()
    for k in range(8):
        t0 = (k / 8) ** 2; t1 = ((k + .5) / 8) ** 2
        def X(t): return W / 2
        y0, y1 = 880 + (H - 880) * t0, 880 + (H - 880) * t1
        w0, w1 = 4 + 30 * t0, 4 + 30 * t1
        poly(cr, [(W / 2 - w0, y0), (W / 2 + w0, y0), (W / 2 + w1, y1), (W / 2 - w1, y1)]); cr.set_source_rgba(1, .85, .3, .9); cr.fill()
    # dashboard + wheel (inside the car)
    cr.move_to(0, 1320); cr.curve_to(300, 1240, 780, 1240, W, 1320); cr.line_to(W, H); cr.line_to(0, H); cr.close_path()
    cr.set_source(grad_v(cr, 1240, H, hexc('#2a2a30'), hexc('#121216'))); cr.fill()


def caption(cr, words, y=1500, hi=None):
    cr.select_font_face('Montserrat', 0, 1); cr.set_font_size(86)
    txt = ' '.join(words); e = cr.text_extents(txt); x = (W - e[4]) / 2
    for w in words:
        ew = cr.text_extents(w + ' ')
        cr.move_to(x, y); cr.text_path(w); cr.set_source_rgb(0, 0, 0); cr.set_line_width(14); cr.set_line_join(1); cr.stroke_preserve()
        cr.set_source_rgba(*(hexc('#ffd23f') if w == hi else (1, 1, 1, 1))); cr.fill(); x += ew[4]


def title(cr, l1, l2):
    for i, (t, col) in enumerate(((l1, (1, 1, 1, 1)), (l2, hexc('#ffd23f')))):
        cr.select_font_face('Montserrat', 0, 1); cr.set_font_size(104); e = cr.text_extents(t)
        if e[2] > W * .9: cr.set_font_size(104 * W * .9 / e[2]); e = cr.text_extents(t)
        cr.move_to((W - e[2]) / 2 - e[0], 300 + i * 120); cr.text_path(t); cr.set_source_rgb(0, 0, 0); cr.set_line_width(18); cr.set_line_join(1)
        cr.stroke_preserve(); cr.set_source_rgba(*col); cr.fill()


def arrow(cr, x0, y0, x1, y1):
    cr.set_source_rgba(*hexc('#ff3b30')); cr.set_line_width(22); cr.set_line_cap(1)
    cx, cy = (x0 + x1) / 2 + 80, (y0 + y1) / 2 - 40
    cr.move_to(x0, y0); cr.curve_to(cx, cy, cx, cy, x1, y1); cr.stroke()
    a = math.atan2(y1 - cy, x1 - cx)
    poly(cr, [(x1 + 40 * math.cos(a), y1 + 40 * math.sin(a)), (x1 + 40 * math.cos(a + 2.4), y1 + 40 * math.sin(a + 2.4)),
              (x1 + 40 * math.cos(a - 2.4), y1 + 40 * math.sin(a - 2.4))]); cr.fill()


def sample_plane(path, cover=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    plane_cabin(cr)
    seat(cr, 250, 1500, 1.5); seat(cr, 620, 1500, 1.5)
    person(cr, 200, 1330, 1.35, face='neutral', hair='short', hair_col='#3b2a20', top='#7b2d3a', glasses=True, sitting=True, look=1, blush=False, legs=False)
    person(cr, 610, 1330, 1.35, face='shock', hair='curly', top='#29b6e8', sweat=True, sitting=True, look=-1, legs=False)
    person(cr, 930, 1840, 1.45, face='worried', hair='bun', hair_col='#5b3a22', top='#203a7a', arm='point', look=-1)
    seat(cr, 250, 1990, 1.7); seat(cr, 620, 1990, 1.7)
    if cover:
        title(cr, 'ČO SA STANE,', 'KEĎ SUSED ZOMRIE?'); arrow(cr, 760, 470, 300, 880)
    else:
        caption(cr, ['A', 'ČO', 'TERAZ?'], 1640, hi='TERAZ?')
    s.write_to_png(path)


def sample_car(path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    highway_night(cr)
    seat(cr, W / 2 - 160, 2050, 1.8, col='#4a4a55')
    person(cr, W / 2 - 160, 1650, 1.7, face='sleep', hair='cap', hair_col='#d33a2c', top='#5c6b3a', sitting=True, legs=False, look=1)
    cr.set_line_width(40); cr.set_source_rgba(*hexc('#55565f')); cr.arc(W / 2 - 160, 1760, 250, 0, 2 * math.pi); cr.stroke()
    cr.set_line_width(5); cr.set_source_rgb(*INK); cr.arc(W / 2 - 160, 1760, 272, 0, 2 * math.pi); cr.stroke(); cr.arc(W / 2 - 160, 1760, 228, 0, 2 * math.pi); cr.stroke()
    cr.select_font_face('Montserrat', 0, 1)
    for i, z in enumerate('Zzz'):
        cr.set_font_size(110 - i * 18); cr.move_to(560 + i * 70, 820 - i * 90); cr.text_path(z); cr.set_source_rgb(0, 0, 0); cr.set_line_width(10); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.fill()
    caption(cr, ['4', 'SEKUNDY', 'SPÁNKU'], 640, hi='4')
    s.write_to_png(path)





if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True)
    sample_plane(os.path.join(out, 'ukazka_lietadlo.png'))
    sample_plane(os.path.join(out, 'ukazka_nahlad.png'), cover=True)
    sample_car(os.path.join(out, 'ukazka_auto.png'))
