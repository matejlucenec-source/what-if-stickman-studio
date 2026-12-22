"""Flat 2D vector drawing library for nowMation (dark, minimal fable style).
Everything is drawn with cairo from simple shapes, so characters stay identical in every scene and cost nothing."""
import math, random
import cairocffi as cairo

W, H = 1080, 1920
OUTLINE = (0.93, 0.88, 0.78)          # thin cream outline used on every figure
SKIN = {'light': (0.87, 0.65, 0.50), 'mid': (0.78, 0.55, 0.40), 'dark': (0.52, 0.35, 0.25)}


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        if len(c) == 3: c = ''.join(ch * 2 for ch in c)
        return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c


def fill(cr, c, a=1.0):
    r, g, b = rgb(c); cr.set_source_rgba(r, g, b, a); cr.fill_preserve()


def stroke(cr, c=OUTLINE, w=3.0, a=0.9):
    r, g, b = rgb(c); cr.set_source_rgba(r, g, b, a); cr.set_line_width(w); cr.stroke()


def shape(cr, c, outline=True, w=3.0, a=1.0):
    fill(cr, c, a)
    if outline: stroke(cr, OUTLINE, w, 0.85 * a)
    else: cr.new_path()


def poly(cr, pts):
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path()


def limb(cr, x1, y1, x2, y2, width, c, a=1.0):
    """Thick rounded limb with outline."""
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    r, g, b = rgb(OUTLINE); cr.set_source_rgba(r, g, b, 0.85 * a); cr.set_line_width(width + 6)
    cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()
    r, g, b = rgb(c); cr.set_source_rgba(r, g, b, a); cr.set_line_width(width)
    cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()


def ellipse(cr, x, y, rx, ry):
    cr.save(); cr.translate(x, y); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()


# ----------------------------------------------------------------------------- backgrounds
def background(cr, kind, t, seed=1, ground_y=1360):
    rnd = random.Random(seed)
    sky = {'night': ('#0b0e14', '#161c27'), 'dusk': ('#16131c', '#33252a'), 'day': ('#1c2530', '#2c3a48'),
           'indoor': ('#18140f', '#2a2118'), 'dark': ('#0b0c0e', '#15171b')}.get(kind, ('#0d1117', '#1b2230'))
    g = cairo.LinearGradient(0, 0, 0, H)
    a, b = rgb(sky[0]), rgb(sky[1]); g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    cr.set_source(g); cr.paint()
    if kind in ('night', 'dark', 'dusk'):
        for _ in range(70):
            x, y = rnd.uniform(-200, W + 200), rnd.uniform(-300, ground_y - 300)
            tw = 0.35 + 0.35 * math.sin(t * rnd.uniform(0.6, 1.6) + rnd.uniform(0, 6))
            cr.arc(x, y, rnd.uniform(1.0, 2.6), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.92, tw); cr.fill()
    if kind == 'indoor':
        cr.rectangle(-400, ground_y, W + 800, H); cr.set_source_rgb(*rgb('#3b2d20')); cr.fill()
        for i in range(-8, 20):   # floor planks
            cr.move_to(i * 110, ground_y); cr.line_to(i * 110 - 160, H + 400); cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(3); cr.stroke()
        return
    # ground
    cr.rectangle(-600, ground_y, W + 1200, H + 600)
    g2 = cairo.LinearGradient(0, ground_y, 0, ground_y + 700)
    top = rgb({'day': '#2b3324', 'dusk': '#26221c'}.get(kind, '#191d18')); g2.add_color_stop_rgb(0, *top); g2.add_color_stop_rgb(1, *(c * 0.55 for c in top))
    cr.set_source(g2); cr.fill()
    cr.move_to(-600, ground_y); cr.line_to(W + 600, ground_y); cr.set_source_rgba(*rgb('#5f7a42'), 0.7); cr.set_line_width(4); cr.stroke()


def hills(cr, ground_y=1360, color='#121714', seed=3):
    rnd = random.Random(seed)
    cr.move_to(-600, ground_y)
    x = -600
    while x < W + 600:
        x2 = x + rnd.uniform(220, 420); cr.curve_to(x + 80, ground_y - rnd.uniform(120, 260), x2 - 80, ground_y - rnd.uniform(120, 260), x2, ground_y); x = x2
    cr.close_path(); cr.set_source_rgb(*rgb(color)); cr.fill()


def moon(cr, x, y, r=60):
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 3.2)
    g.add_color_stop_rgba(0, 1, 1, 0.95, 0.20); g.add_color_stop_rgba(1, 1, 1, 0.95, 0)
    cr.set_source(g); cr.arc(x, y, r * 3.2, 0, 2 * math.pi); cr.fill()
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgb(0.97, 0.96, 0.92); cr.fill()


def sun(cr, x, y, r=70):
    g = cairo.RadialGradient(x, y, r * 0.6, x, y, r * 4)
    g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.35); g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
    cr.set_source(g); cr.arc(x, y, r * 4, 0, 2 * math.pi); cr.fill()
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgb(1, 0.86, 0.55); cr.fill()


def house(cr, x, gy, s=1.0, lit=True):
    w, h = 300 * s, 220 * s
    cr.rectangle(x - w / 2, gy - h, w, h); shape(cr, '#3a3430')
    poly(cr, [(x - w / 2 - 25 * s, gy - h), (x, gy - h - 150 * s), (x + w / 2 + 25 * s, gy - h)]); shape(cr, '#5a3a2c')
    cr.rectangle(x - 40 * s, gy - 130 * s, 80 * s, 130 * s); shape(cr, '#2a221d')
    cr.rectangle(x + 70 * s, gy - 170 * s, 60 * s, 60 * s); shape(cr, '#f3c463' if lit else '#1d1a17')


def fence(cr, x1, x2, gy, s=1.0):
    n = int((x2 - x1) / (70 * s)) + 1
    for i in range(n):
        x = x1 + i * 70 * s; cr.rectangle(x - 7 * s, gy - 110 * s, 14 * s, 110 * s); shape(cr, '#5b4a3a', w=2)
    for yy in (gy - 85 * s, gy - 45 * s):
        cr.rectangle(x1 - 10, yy, x2 - x1 + 20, 10 * s); shape(cr, '#6a5644', w=2)


def tree(cr, x, gy, s=1.0, sway=0.0):
    cr.rectangle(x - 18 * s, gy - 260 * s, 36 * s, 260 * s); shape(cr, '#4a3628')
    for dx, dy, r in ((0, -330, 120), (-80, -270, 90), (85, -275, 95), (0, -420, 85)):
        cr.arc(x + (dx + sway * 10) * s, gy + dy * s, r * s, 0, 2 * math.pi); shape(cr, '#2f4a30')


def wall(cr, x1, x2, gy, h=150):
    cr.rectangle(x1, gy - h, x2 - x1, h); shape(cr, '#5d6066', outline=False)
    for row in range(int(h / 30)):
        y = gy - h + row * 30
        off = 0 if row % 2 else 35
        for x in range(int(x1) - 70 + off, int(x2), 70):
            cr.rectangle(x, y, 70, 30); stroke(cr, '#3e4046', 2, 0.9)


def well(cr, x, gy, s=1.0):
    ellipse(cr, x, gy - 80 * s, 120 * s, 30 * s); shape(cr, '#5d6066')
    cr.rectangle(x - 120 * s, gy - 80 * s, 240 * s, 80 * s); shape(cr, '#5d6066')
    ellipse(cr, x, gy - 80 * s, 95 * s, 20 * s); shape(cr, '#0b0c0e', outline=False)


def bucket(cr, x, gy, s=1.0, c='#7a8088'):
    poly(cr, [(x - 70 * s, gy - 120 * s), (x + 70 * s, gy - 120 * s), (x + 55 * s, gy), (x - 55 * s, gy)]); shape(cr, c)
    ellipse(cr, x, gy - 120 * s, 70 * s, 16 * s); shape(cr, '#2b2e33')


def campfire(cr, x, gy, t, s=1.0):
    for i in range(3):
        f = 0.85 + 0.15 * math.sin(t * 9 + i * 2)
        poly(cr, [(x - (40 - i * 10) * s, gy - 10 * s), (x + (i - 1) * 6 * s, gy - (120 - i * 25) * f * s), (x + (40 - i * 10) * s, gy - 10 * s)])
        fill(cr, ['#e2522a', '#f08a2c', '#f9d35b'][i]); cr.new_path()
    limb(cr, x - 60 * s, gy - 5 * s, x + 60 * s, gy - 15 * s, 16 * s, '#4a3628')


def coins(cr, x, gy, n=5, s=1.0):
    for i in range(n):
        ellipse(cr, x + (i % 3 - 1) * 40 * s, gy - 12 * s - (i // 3) * 16 * s, 26 * s, 10 * s); shape(cr, '#e3b34a', w=2)


def cage(cr, x, gy, s=1.0):
    w, h = 300 * s, 420 * s
    for i in range(9):
        xx = x - w / 2 + i * w / 8
        cr.move_to(xx, gy); cr.line_to(xx, gy - h + 60 * s); stroke(cr, '#9aa3ad', 6 * s, 1)
    cr.arc(x, gy - h + 60 * s, w / 2, math.pi, 2 * math.pi); stroke(cr, '#9aa3ad', 6 * s, 1)
    cr.arc(x, gy - h - 110 * s, 22 * s, 0, 2 * math.pi); stroke(cr, '#9aa3ad', 6 * s, 1)
    cr.rectangle(x - w / 2 - 10, gy - 14 * s, w + 20, 14 * s); shape(cr, '#7c858f')


def stake_rope(cr, x, gy, tx, ty, s=1.0):
    cr.rectangle(x - 8 * s, gy - 70 * s, 16 * s, 70 * s); shape(cr, '#5b4a3a', w=2)
    cr.move_to(x, gy - 50 * s); cr.curve_to(x + (tx - x) * 0.4, gy - 10 * s, x + (tx - x) * 0.7, ty + 30, tx, ty); stroke(cr, '#c9b48a', 4 * s, 1)


# ----------------------------------------------------------------------------- people
PEOPLE = {
    'old_man':  dict(coat='#6b4f3a', hat='#5a5b3e', beard='#b9b7b0', skin='mid', h=430),
    'farmer':   dict(coat='#6b4f3a', hat='#5a5b3e', beard='#b9b7b0', skin='mid', h=430),
    'man':      dict(coat='#3f5468', hat=None, hair='#2a221d', skin='light', h=440),
    'young_man':dict(coat='#4a6a86', hat=None, hair='#2a221d', skin='mid', h=410, short=True),
    'son':      dict(coat='#4a6a86', hat=None, hair='#2a221d', skin='mid', h=400, short=True),
    'boy':      dict(coat='#4a6a86', hat=None, hair='#2a221d', skin='mid', h=300, short=True),
    'girl':     dict(coat='#a3474a', hat=None, hair='#3b2618', skin='light', h=290, dress=True),
    'woman':    dict(coat='#8a3b3f', hat=None, hair='#3b2618', skin='light', h=410, dress=True),
    'old_woman':dict(coat='#5a4a6a', hat=None, hair='#c9c7c2', skin='light', h=380, dress=True),
    'neighbor': dict(coat='#5a6b4a', hat='#3d3a30', skin='light', h=420),
    'monk':     dict(coat='#b0662c', hat=None, hair=None, skin='mid', h=410, robe=True),
    'king':     dict(coat='#6e2a3a', crown=True, beard='#6b4a2a', skin='light', h=450, robe=True),
    'soldier':  dict(coat='#4a4f3a', helmet=True, skin='light', h=440, spear=True),
    'thief':    dict(coat='#2b2f36', hat='#1d2026', skin='mid', h=420, mask=True),
    'merchant': dict(coat='#3a5a5a', hat='#7a2e2e', skin='light', h=430, belly=True),
    'hunter':   dict(coat='#4b3a2a', hat='#3a2e22', skin='light', h=440, scarf='#b02a2a'),
    'teacher':  dict(coat='#2e3d55', hat=None, hair='#9a9a9a', beard='#9a9a9a', skin='light', h=430),
}


def person(cr, kind, x, gy, t, face=1, pose='stand', scale=1.0, alpha=1.0, phase=0.0, colors=None):
    """Draw a person standing on ground y=gy. pose: stand, walk, run, sad, joy, point, fall, lie, sit, give, think, carry."""
    P = dict(PEOPLE.get(kind, PEOPLE['man'])); P.update(colors or {})
    h = P['h'] * scale; skin = SKIN[P.get('skin', 'mid')]
    if pose not in ('fall', 'lie'):
        ellipse(cr, x, gy + 4, 0.13 * h, 0.022 * h); cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.fill()
    cr.save(); cr.translate(x, gy)
    if pose in ('fall', 'lie'):
        k = (min(1.0, max(0.0, t)) if pose == 'fall' else 1.0)
        cr.translate(0.45 * h * face * k, -0.03 * h * k)
        cr.rotate(-(math.pi / 2) * k * k * face)
    cr.scale(face, 1)
    bob = math.sin(t * 2.2 + phase) * 3 * scale
    walk = pose in ('walk', 'run')
    sp = 7.0 if pose == 'run' else 4.2
    sw = math.sin(t * sp + phase) * (0.55 if pose == 'run' else 0.35) if walk else 0
    hip_y = -0.42 * h
    sh_y = -0.76 * h + bob
    if pose == 'sit': hip_y = -0.25 * h; sh_y = -0.58 * h + bob
    # legs
    leg_w = max(6, 0.035 * h)
    for side, k in ((-1, 1), (1, -1)):
        a = sw * k
        fx, fy = math.sin(a) * 0.42 * h, hip_y + math.cos(a) * 0.42 * h
        if pose == 'sit': fx, fy = 0.22 * h + side * 10, 0
        limb(cr, side * 0.04 * h, hip_y, fx + side * 0.03 * h, fy, leg_w, '#2a2a2e', alpha)
        ellipse(cr, fx + side * 0.03 * h + 0.03 * h, fy - 4, 0.05 * h, 0.022 * h); shape(cr, '#1c1c20', a=alpha, w=2)
    # back arm
    arms = {'stand': (0.15, 0.10), 'walk': (sw * 0.9, -sw * 0.9), 'run': (sw * 1.3, -sw * 1.3), 'sad': (0.05, 0.05),
            'joy': (2.6, 2.4), 'point': (0.1, 1.45), 'fall': (2.2, 2.0), 'lie': (0.2, 0.2), 'sit': (0.6, 0.7),
            'give': (0.3, 1.25), 'think': (0.2, 2.5), 'carry': (1.1, 1.1)}.get(pose, (0.15, 0.1))
    arm_l = 0.34 * h; arm_w = max(6, 0.045 * h)
    coat = P['coat']
    def arm(angle, front):
        sx, sy = 0.02 * h, sh_y + 0.04 * h
        ex, ey = sx + math.sin(angle) * arm_l, sy + math.cos(angle) * arm_l
        if pose == 'think' and front: ex, ey = sx + 0.12 * h, sh_y - 0.08 * h
        limb(cr, sx, sy, ex, ey, arm_w, coat if front else shade(coat, 0.8), alpha)
        cr.arc(ex, ey, arm_w * 0.6, 0, 2 * math.pi); shape(cr, skin, a=alpha, w=2)
        return ex, ey
    arm(arms[0], False)
    # body (coat / dress / robe)
    top, hem = sh_y, (-0.30 * h if not P.get('short') else -0.40 * h)
    if pose == 'sit': hem = -0.22 * h
    wid_t, wid_b = 0.10 * h, (0.17 * h if (P.get('dress') or P.get('robe')) else 0.12 * h)
    if P.get('robe') or P.get('dress'): hem = -0.06 * h if pose != 'sit' else -0.1 * h
    if P.get('belly'): wid_b *= 1.25
    poly(cr, [(-wid_t, top), (wid_t, top), (wid_b, hem), (-wid_b, hem)]); shape(cr, coat, a=alpha)
    if P.get('scarf'):
        cr.rectangle(-wid_t, top, 2 * wid_t, 0.05 * h); shape(cr, P['scarf'], a=alpha, w=2)
    # head
    hr = 0.105 * h; hy = sh_y - hr * 0.95
    if pose == 'sad': hy += hr * 0.25; cr.save(); cr.translate(0, hy); cr.rotate(0.35); cr.translate(0, -hy)
    else: cr.save()
    cr.arc(0.01 * h, hy, hr, 0, 2 * math.pi); shape(cr, skin, a=alpha)
    if P.get('hair'):
        cr.arc(0.0, hy - hr * 0.15, hr * 1.02, math.pi * 1.05, math.pi * 1.95); cr.close_path(); shape(cr, P['hair'], a=alpha, w=2)
    if P.get('beard'):
        poly(cr, [(-hr * 0.6, hy + hr * 0.25), (hr * 0.95, hy + hr * 0.15), (hr * 0.55, hy + hr * 1.25), (-hr * 0.15, hy + hr * 1.1)]); shape(cr, P['beard'], a=alpha, w=2)
    # eye (big friendly eye like the reference)
    ex, ey = hr * 0.42, hy - hr * 0.12
    cr.arc(ex, ey, hr * 0.24, 0, 2 * math.pi); fill(cr, '#f4efe4', alpha); cr.new_path()
    blink = (math.sin(t * 0.9 + phase * 3) > 0.985)
    if blink: cr.rectangle(ex - hr * 0.24, ey - 2, hr * 0.48, 4); fill(cr, '#1b1b1b', alpha); cr.new_path()
    else: cr.arc(ex + hr * 0.07, ey, hr * 0.11, 0, 2 * math.pi); fill(cr, '#141414', alpha); cr.new_path()
    if P.get('mask'):
        cr.rectangle(-hr, ey - hr * 0.35, hr * 2.0, hr * 0.5); fill(cr, '#111', 0.9 * alpha); cr.new_path()
        cr.arc(ex, ey, hr * 0.12, 0, 2 * math.pi); fill(cr, '#eee', alpha); cr.new_path()
    if P.get('hat'):
        ellipse(cr, 0.01 * h, hy - hr * 0.75, hr * 1.55, hr * 0.28); shape(cr, P['hat'], a=alpha, w=2)
        cr.rectangle(-hr * 0.75, hy - hr * 1.55, hr * 1.5, hr * 0.85); shape(cr, P['hat'], a=alpha, w=2)
    if P.get('helmet'):
        cr.arc(0.01 * h, hy - hr * 0.1, hr * 1.1, math.pi, 2 * math.pi); cr.close_path(); shape(cr, '#7a7f6a', a=alpha, w=2)
    if P.get('crown'):
        poly(cr, [(-hr * 0.8, hy - hr * 0.8), (-hr * 0.8, hy - hr * 1.6), (-hr * 0.4, hy - hr * 1.2), (0, hy - hr * 1.7), (hr * 0.4, hy - hr * 1.2), (hr * 0.8, hy - hr * 1.6), (hr * 0.8, hy - hr * 0.8)])
        shape(cr, '#e3b34a', a=alpha, w=2)
    cr.restore()
    # front arm on top
    hx, hy2 = arm(arms[1], True)
    if P.get('spear'):
        limb(cr, hx, hy2 + 0.25 * h, hx, hy2 - 0.55 * h, 7, '#6b5440', alpha)
        poly(cr, [(hx - 12, hy2 - 0.55 * h), (hx, hy2 - 0.66 * h), (hx + 12, hy2 - 0.55 * h)]); shape(cr, '#c8ccd0', a=alpha, w=2)
    cr.restore()


def shade(c, f):
    r, g, b = rgb(c); return (r * f, g * f, b * f)


# ----------------------------------------------------------------------------- animals
ANIMAL_COL = {'horse': '#7a5236', 'donkey': '#8b8a8f', 'eagle': '#5b3e2a', 'bird': '#3d5a78', 'frog': '#4f8a3a',
              'scorpion': '#8a5a2a', 'elephant': '#7d8089', 'crab': '#c4523a', 'dog': '#a07a4e', 'wolf': '#6a6d74',
              'fox': '#c66a2c', 'lion': '#c99a4a', 'sheep': '#e6e1d6', 'cow': '#e8e2d6', 'chicken': '#e9e2cf', 'cat': '#5a5a60',
              'mouse': '#9a9aa0', 'turtle': '#5a7a3a', 'rabbit': '#cfc6b8', 'snake': '#4f7a3a', 'crow': '#1f1f24'}


SPEC = {   # distinct silhouettes: neck height, head size, snout length, ears, tail, markings
    'lion':   dict(ll=0.6, neck=0.32, head=0.2, snout=0.16, ear='round', tail='tuft', mane='#8a4f1e', muzzle='#e8c98a', mh=0.55, leg=0.09, belly='#e0c07a'),
    'wolf':   dict(ll=0.62, neck=0.3, head=0.15, snout=0.3, ear='tall', tail='bushy', tip='#3c3e44', belly='#b9bcc2', muzzle='#b9bcc2', mh=0.38, eye='#c9a227'),
    'fox':    dict(ll=0.5, neck=0.25, head=0.14, snout=0.3, ear='tall', tail='bushy', tip='#ffffff', belly='#ffffff', muzzle='#ffffff', mh=0.35, sock='#2a1d14', leg=0.055),
    'dog':    dict(ll=0.55, neck=0.32, head=0.17, snout=0.2, ear='floppy', tail='curl', belly='#d9bf95', muzzle='#d9bf95'),
    'horse':  dict(neck=0.7, head=0.14, snout=0.36, ear='point', tail='bushy', tip='#2a1d14', mh=0.55, sock='#2a1d14'),
    'donkey': dict(neck=0.55, head=0.15, snout=0.3, ear='long', tail='tuft', mane='#3a3a3e', muzzle='#e9e6e0', mh=0.6, belly='#d8d5cf'),
    'cow':    dict(neck=0.35, head=0.17, snout=0.2, ear='round', tail='tuft', mane='#2b2522', horns=True, muzzle='#e6a9a3', mh=0.65, leg=0.08),
    'sheep':  dict(ll=0.5, neck=0.3, head=0.14, snout=0.18, ear='floppy', tail='puff', muzzle='#2b2522', mh=0.55, sock='#2b2522'),
    'cat':    dict(ll=0.5, neck=0.35, head=0.2, snout=0.08, ear='point', tail='curl', belly='#cfcfd4', muzzle='#cfcfd4', mh=0.45, eye='#5fae3b', leg=0.06),
    'rabbit': dict(ll=0.3, neck=0.3, head=0.22, snout=0.08, ear='long', tail='puff', muzzle='#f4efe4', mh=0.45),
}


def _curve(cr, pts):
    """closed smooth outline through pts (Catmull-Rom -> Bezier)"""
    n = len(pts); cr.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        cr.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    cr.close_path()


def horse(cr, x, gy, t, face=1, pose='stand', scale=1.0, alpha=1.0, phase=0.0, c='#7a5236'):
    """A real horse silhouette (owner 2026-12-22: the old one looked like a dog): long thin legs with hooves,
    deep barrel body, long arched neck, long wedge head, mane and a long hanging tail."""
    U = 1.0 * scale                      # 1 unit ~ 1 px at scale 1/1.55; horse is ~300 px tall at scale 1
    dark, mane = shade(c, 0.78), '#2a1d14'
    ellipse(cr, x, gy + 4, 105 * U, 8 * U); cr.set_source_rgba(0, 0, 0, 0.3 * alpha); cr.fill()
    cr.save(); cr.translate(x, gy); cr.scale(face * U, U)
    run = pose in ('walk', 'run'); spd = 9 if pose == 'run' else 5
    bob = abs(math.sin(t * spd + phase)) * 6 if pose == 'run' else math.sin(t * 2 + phase) * 1.2
    cr.translate(0, -bob)
    stomp = pose == 'stomp'
    # legs: (hip x, hip y), back legs bend backwards at the hock, front legs straight
    legs = [(-60, -125, 'back', 0.8), (-44, -125, 'back', 1.0), (48, -125, 'front', 0.8), (62, -125, 'front', 1.0)]
    for i, (hx, hy, kind_, sh) in enumerate(legs):
        a = math.sin(t * spd + phase + i * 1.7) * (0.5 if pose == 'run' else 0.28) if run else 0.0
        if stomp and i == 3:
            a = -0.5 * max(0.0, math.sin(t * 7))
        col = c if sh == 1.0 else dark
        if kind_ == 'back':
            kx, ky = hx - 12 + math.sin(a) * 30, hy + 52
            fx, fy = kx + 8 + math.sin(a) * 40, -4
        else:
            kx, ky = hx + math.sin(a) * 40, hy + 60
            fx, fy = kx - 2 + math.sin(a * 1.4) * 40, -4 - (max(0, -a) * 30 if stomp and i == 3 else 0)
        limb(cr, hx, hy, kx, ky, 16 if kind_ == 'back' else 13, col, alpha)
        limb(cr, kx, ky, fx, fy, 9, col, alpha)
        poly(cr, [(fx - 7, fy - 10), (fx + 8, fy - 10), (fx + 10, fy + 4), (fx - 8, fy + 4)]); shape(cr, '#1d1712', a=alpha, w=2)
    # tail: long hair falling from the rump
    sw = math.sin(t * 2.5 + phase) * 6
    _curve(cr, [(-84, -186), (-104, -168), (-112 + sw, -120), (-104 + sw, -78), (-94 + sw, -84), (-94, -140), (-80, -176)])
    shape(cr, mane, a=alpha, w=2)
    # body: deep chest, round rump, straight back
    _curve(cr, [(-86, -178), (-58, -198), (-10, -190), (45, -196), (80, -186), (90, -150), (70, -118), (0, -112), (-60, -116), (-90, -140)])
    shape(cr, c, a=alpha)
    # neck + head (head lowered when sad/graze)
    low = pose in ('graze', 'sad')
    nod = math.sin(t * 3 + phase) * 3
    hx, hy = (140, -105) if low else (118, -272 + nod)
    _curve(cr, [(48, -192), (80, -240), (104, -282 + nod), (132, -270 + nod), (122, -230), (96, -165), (84, -138)] if not low else
           [(62, -190), (100, -175), (132, -140), (150, -118), (138, -100), (100, -135), (75, -140)])
    shape(cr, c, a=alpha)
    # head: long wedge pointing down-forward
    ang = 1.05 if low else 0.55
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (hx + u * ca - v * sa, hy + u * sa + v * ca)
    _curve(cr, [P(-18, -20), P(20, -17), P(58, -12), P(72, 0), P(66, 14), P(22, 19), P(-16, 20)])
    shape(cr, c, a=alpha)
    cr.arc(*P(64, 4), 3, 0, 2 * math.pi); fill(cr, '#141414', alpha); cr.new_path()       # nostril
    ex, ey = P(4, -4); cr.arc(ex, ey, 5, 0, 2 * math.pi); fill(cr, '#f4efe4', alpha); cr.new_path()
    cr.arc(ex + 1.5, ey, 3, 0, 2 * math.pi); fill(cr, '#111', alpha); cr.new_path()
    if not low:   # ears + forelock
        for dx in (-8, 2):
            poly(cr, [P(-12 + dx, -14), P(-26 + dx, -30), P(-4 + dx, -16)]); shape(cr, c, a=alpha, w=2)
    # mane along the top of the neck
    if not low:
        pts = [(46, -194), (76, -244), (98, -286 + nod), (110, -278 + nod), (90, -236), (64, -190)]
    else:
        pts = [(64, -192), (102, -180), (134, -146), (128, -138), (98, -168), (72, -182)]
    _curve(cr, pts); shape(cr, mane, a=alpha, w=2)
    cr.restore()


def quadruped(cr, kind, x, gy, t, face=1, pose='stand', scale=1.0, alpha=1.0, phase=0.0):
    c = ANIMAL_COL.get(kind, '#7a5236')
    if kind == 'horse':
        return horse(cr, x, gy, t, face, pose, scale, alpha, phase, c)
    sz = {'horse': 1.0, 'donkey': 0.8, 'dog': 0.55, 'wolf': 0.62, 'fox': 0.5, 'lion': 0.85, 'sheep': 0.6, 'cow': 1.0,
          'cat': 0.38, 'elephant': 1.5, 'rabbit': 0.3, 'mouse': 0.18}.get(kind, 0.8) * scale
    L = 170 * sz
    ellipse(cr, x, gy + 4, 0.8 * L, 0.06 * L); cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.fill()
    cr.save(); cr.translate(x, gy); cr.scale(face, 1)
    if pose == 'lie': cr.translate(0, 0.55 * L)
    run = pose in ('walk', 'run'); spd = 9 if pose == 'run' else 5
    bob = (abs(math.sin(t * spd + phase)) * 10 * sz) if pose == 'run' else math.sin(t * 2 + phase) * 2
    ll = SPEC.get(kind, {}).get('ll', 0.75); by = -(ll + 0.3) * L - bob
    body_l, body_h = 1.25 * L, 0.42 * L
    if kind == 'elephant': body_h *= 1.5
    if kind in ('sheep',): body_h *= 1.2
    # legs
    for i, lx in enumerate((-0.48, -0.32, 0.38, 0.52)):
        a = math.sin(t * spd + phase + i * 1.6) * (0.55 if pose == 'run' else 0.3) if run else 0
        x1, y1 = lx * body_l, by + body_h * 0.3
        x2, y2 = x1 + math.sin(a) * ll * L, y1 + math.cos(a) * ll * L
        if pose == 'lie': x2, y2 = x1 + 0.35 * L, y1 + 0.2 * L
        lw_ = max(6, 0.11 * L if kind == 'elephant' else SPEC.get(kind, {}).get('leg', 0.07) * L)
        limb(cr, x1, y1, x2, y2, lw_, shade(c, 0.85 if i % 2 else 1), alpha)
        if SPEC.get(kind, {}).get('sock'): limb(cr, x1 + (x2 - x1) * .55, y1 + (y2 - y1) * .55, x2, y2, lw_ * 1.02, SPEC[kind]['sock'], alpha)
    sp = SPEC.get(kind, {})
    # tail (owner 2026-12-17: every animal must look different)
    tw = math.sin(t * (6 if kind == 'dog' else 3) + phase) * 0.15
    tt = sp.get('tail', 'thin'); tx0, ty0 = -0.6 * body_l, by - 0.05 * L
    if tt == 'bushy':
        tx1, ty1 = -0.95 * body_l, by + (0.15 + tw) * L
        ellipse(cr, (tx0 + tx1) / 2, (ty0 + ty1) / 2, 0.32 * L, 0.13 * L); shape(cr, c, a=alpha)
        cr.arc(tx1 + 0.04 * L, ty1, 0.11 * L, 0, 2 * math.pi); shape(cr, sp.get('tip', c), a=alpha)
    elif tt == 'puff':
        cr.arc(tx0, ty0, 0.1 * L, 0, 2 * math.pi); shape(cr, '#f4efe4', a=alpha)
    elif tt == 'curl':
        limb(cr, tx0, ty0, -0.72 * body_l, by - (0.45 + tw) * L, 0.05 * L, shade(c, 0.8), alpha)
    else:
        limb(cr, tx0, ty0, -0.75 * body_l, by + (0.35 + tw) * L, 0.045 * L, shade(c, 0.7), alpha)
        if tt == 'tuft': cr.arc(-0.75 * body_l, by + (0.38 + tw) * L, 0.07 * L, 0, 2 * math.pi); shape(cr, sp.get('mane', '#6a3f1c'), a=alpha)
    ellipse(cr, 0, by, body_l * 0.62, body_h); shape(cr, c, a=alpha)
    if sp.get('belly'):
        ellipse(cr, 0.12 * body_l, by + body_h * 0.45, body_l * 0.38, body_h * 0.42); fill(cr, sp['belly'], alpha); cr.new_path()
    if kind == 'cow':
        for dx, dy, r in ((-0.3, -0.1, 0.17), (0.05, 0.25, 0.13), (0.25, -0.25, 0.11)):
            ellipse(cr, dx * body_l, by + dy * body_h, r * L, r * 0.8 * L); fill(cr, '#2b2522', alpha); cr.new_path()
    if kind == 'sheep':
        for dx in (-0.45, -0.22, 0.0, 0.22, 0.42):
            for dy in (-0.75, -0.2):
                cr.arc(dx * body_l, by + body_h * dy, body_h * 0.42, 0, 2 * math.pi); shape(cr, c, a=alpha, w=2)
    if kind == 'dog':
        limb(cr, 0.36 * body_l, by - body_h * 0.75, 0.48 * body_l, by - body_h * 0.1, 0.06 * L, '#d6322e', alpha)
    # neck + head
    if kind == 'elephant':
        hx, hy = 0.62 * body_l, by - 0.15 * L
        cr.arc(hx, hy, 0.38 * L, 0, 2 * math.pi); shape(cr, c, a=alpha)
        ellipse(cr, hx - 0.18 * L, hy, 0.3 * L, 0.38 * L); shape(cr, shade(c, 0.85), a=alpha)
        tr = math.sin(t * 1.5 + phase) * 0.1
        limb(cr, hx + 0.3 * L, hy + 0.1 * L, hx + 0.42 * L, hy + (0.75 + tr) * L, 0.12 * L, c, alpha)
        poly(cr, [(hx + 0.2 * L, hy + 0.22 * L), (hx + 0.42 * L, hy + 0.3 * L), (hx + 0.22 * L, hy + 0.3 * L)]); shape(cr, '#f4efe4', a=alpha, w=2)
        cr.arc(hx + 0.18 * L, hy - 0.08 * L, 0.05 * L, 0, 2 * math.pi); fill(cr, '#111', alpha); cr.new_path()
    else:
        neck = sp.get('neck', 0.3); hr = sp.get('head', 0.17) * L * 1.35; sl = sp.get('snout', 0.2) * L * 1.2
        nx, ny = 0.45 * body_l, by - neck * L
        if pose in ('graze', 'sad'): ny = by + 0.35 * L
        poly(cr, [(0.25 * body_l, by - body_h * 0.6), (nx - 0.02 * L, ny - hr * 0.5), (nx + 0.05 * L, ny + hr * 0.8), (0.45 * body_l, by + body_h * 0.3)]); shape(cr, c, a=alpha)
        if kind == 'horse':
            poly(cr, [(0.18 * body_l, by - body_h * 0.75), (nx - 0.04 * L, ny - hr * 1.1), (nx + 0.04 * L, ny - hr * 0.6), (0.32 * body_l, by - body_h * 0.4)]); shape(cr, '#2a1d14', a=alpha, w=2)
        if sp.get('mane'):        # lion: big spiky mane around the head
            n = 14; R1, R2 = hr * 2.0, hr * 1.45
            pts = [(nx + (R1 if i % 2 == 0 else R2) * math.cos(i * math.pi / n), ny + (R1 if i % 2 == 0 else R2) * math.sin(i * math.pi / n)) for i in range(2 * n)]
            if kind == 'lion': poly(cr, pts); shape(cr, sp['mane'], a=alpha)
        ear = sp.get('ear', 'point')
        if ear in ('point', 'tall'):
            eh = (0.5 if ear == 'tall' else 0.3) * L
            for dx in (-0.35, 0.25):
                poly(cr, [(nx + dx * hr - 0.06 * L, ny - hr * 0.6), (nx + dx * hr, ny - hr * 0.6 - eh * 0.55), (nx + dx * hr + 0.07 * L, ny - hr * 0.5)]); shape(cr, c, a=alpha, w=2)
        elif ear == 'long':
            for k_ in (-0.1, 0.12):
                ellipse(cr, nx + k_ * L * 0.5, ny - hr - 0.22 * L, 0.05 * L, 0.24 * L); shape(cr, c, a=alpha, w=2)
        elif ear == 'round':
            cr.arc(nx - hr * 0.4, ny - hr * 0.85, hr * 0.32, 0, 2 * math.pi); shape(cr, c, a=alpha, w=2)
        cr.arc(nx, ny, hr, 0, 2 * math.pi); shape(cr, c, a=alpha)
        if ear == 'floppy':
            ellipse(cr, nx - hr * 0.55, ny + hr * 0.1, hr * 0.32, hr * 0.7); shape(cr, shade(c, 0.6), a=alpha, w=2)
        if sp.get('horns'):
            limb(cr, nx - hr * 0.2, ny - hr * 0.8, nx - hr * 0.5, ny - hr * 1.5, 0.03 * L, '#efe6cf', alpha)
            limb(cr, nx + hr * 0.3, ny - hr * 0.8, nx + hr * 0.5, ny - hr * 1.5, 0.03 * L, '#efe6cf', alpha)
        mc = sp.get('muzzle', shade(c, 1.15) if isinstance(c, tuple) else c)
        ellipse(cr, nx + hr * 0.75 + sl * 0.4, ny + hr * 0.25, sl * 0.75, hr * sp.get('mh', 0.5)); shape(cr, mc, a=alpha)
        cr.arc(nx + hr * 0.75 + sl * 1.1, ny + hr * 0.12, 0.035 * L, 0, 2 * math.pi); fill(cr, '#141414', alpha); cr.new_path()
        if kind in ('cat', 'lion', 'fox', 'rabbit', 'mouse'):
            cr.set_line_width(2); cr.set_source_rgba(0.1, 0.1, 0.1, 0.7 * alpha)
            for dy in (-0.05, 0.05):
                cr.move_to(nx + hr * 0.75 + sl * 0.9, ny + hr * 0.3); cr.line_to(nx + hr * 0.75 + sl * 1.7, ny + hr * 0.3 + dy * L); cr.stroke()
        ex, ey = nx + hr * 0.35, ny - hr * 0.2
        cr.arc(ex, ey, 0.05 * L, 0, 2 * math.pi); fill(cr, '#f4efe4', alpha); cr.new_path()
        cr.arc(ex + 0.018 * L, ey, 0.028 * L, 0, 2 * math.pi); fill(cr, sp.get('eye', '#111'), alpha); cr.new_path()
    cr.restore()


def bird(cr, kind, x, y, t, face=1, pose='fly', scale=1.0, alpha=1.0, phase=0.0):
    c = ANIMAL_COL.get(kind, '#5b3e2a'); s = (1.3 if kind == 'eagle' else 0.8) * scale
    cr.save(); cr.translate(x, y); cr.scale(face * s, s)
    flap = math.sin(t * (7 if pose == 'fly' else 1.5) + phase)
    ellipse(cr, 0, 0, 80, 48); shape(cr, c, a=alpha)
    if pose == 'fly':
        poly(cr, [(-30, -10), (10, -10), (-60, -10 - 130 * flap)]); shape(cr, shade(c, 0.85), a=alpha)
    else:
        ellipse(cr, -15, 5, 60, 32); shape(cr, shade(c, 0.85), a=alpha)
        limb(cr, -10, 40, -12, 85, 6, '#e0a83a', alpha); limb(cr, 15, 40, 13, 85, 6, '#e0a83a', alpha)
    poly(cr, [(-70, -5), (-130, -30), (-125, 25)]); shape(cr, shade(c, 0.7), a=alpha)
    cr.arc(70, -40, 38, 0, 2 * math.pi); shape(cr, c if kind != 'eagle' else '#f1ece0', a=alpha)
    poly(cr, [(98, -48), (145, -30), (100, -22)]); shape(cr, '#e3a12a', a=alpha, w=2)
    cr.arc(80, -48, 8, 0, 2 * math.pi); fill(cr, '#111', alpha); cr.new_path()
    cr.restore()


def small(cr, kind, x, gy, t, face=1, pose='stand', scale=1.0, alpha=1.0, phase=0.0):
    """frog, scorpion, crab, turtle, snake, chicken, mouse."""
    c = ANIMAL_COL.get(kind, '#4f8a3a'); s = scale
    cr.save(); cr.translate(x, gy); cr.scale(face * s, s)
    hop = abs(math.sin(t * 4 + phase)) * 40 if pose in ('walk', 'run') and kind == 'frog' else 0
    cr.translate(0, -hop)
    if kind == 'frog':
        ellipse(cr, 0, -55, 85, 55); shape(cr, c, a=alpha)
        for ex in (-25, 35):
            cr.arc(ex, -110, 22, 0, 2 * math.pi); shape(cr, c, a=alpha, w=2)
            cr.arc(ex + 4, -112, 10, 0, 2 * math.pi); fill(cr, '#111', alpha); cr.new_path()
        ellipse(cr, -55, -15, 45, 18); shape(cr, shade(c, 0.8), a=alpha, w=2)
    elif kind in ('scorpion', 'crab'):
        for i in range(4):
            a = math.sin(t * 8 + i) * 0.2 if pose == 'walk' else 0
            for sd in (-1, 1):
                limb(cr, sd * 30, -35, sd * (80 + i * 8), -5 + math.sin(a) * 10, 6, shade(c, 0.8), alpha)
        ellipse(cr, 0, -45, 70, 35); shape(cr, c, a=alpha)
        for sd in (-1, 1):
            limb(cr, sd * 50 + 40, -60, sd * 40 + 95, -95, 9, c, alpha)
            cr.arc(sd * 40 + 105, -105, 18, 0, 2 * math.pi); shape(cr, c, a=alpha, w=2)
        if kind == 'scorpion':
            pts = [(-60, -50), (-110, -90), (-120, -150), (-90, -190)]
            for p1, p2 in zip(pts, pts[1:]): limb(cr, *p1, *p2, 14, c, alpha)
            poly(cr, [(-90, -190), (-60, -200), (-80, -170)]); shape(cr, '#2a1a0a', a=alpha, w=2)
        for ex in (20, 45):
            cr.arc(ex, -78, 8, 0, 2 * math.pi); fill(cr, '#111', alpha); cr.new_path()
    elif kind == 'turtle':
        ellipse(cr, 0, -50, 110, 55); shape(cr, c, a=alpha)
        cr.arc(120, -40, 28, 0, 2 * math.pi); shape(cr, '#7a9a5a', a=alpha)
    elif kind == 'snake':
        cr.move_to(-180, -15)
        for i in range(8): cr.line_to(-180 + i * 45, -15 - 22 * math.sin(i + t * 3 + phase))
        stroke(cr, c, 26, alpha); cr.arc(140, -20 - 22 * math.sin(8 + t * 3 + phase), 24, 0, 2 * math.pi); shape(cr, c, a=alpha)
    elif kind == 'chicken':
        ellipse(cr, 0, -70, 60, 45); shape(cr, c, a=alpha); cr.arc(50, -120, 26, 0, 2 * math.pi); shape(cr, c, a=alpha)
        poly(cr, [(70, -125), (95, -115), (70, -108)]); shape(cr, '#e3a12a', a=alpha, w=2)
        poly(cr, [(40, -145), (50, -165), (60, -145)]); shape(cr, '#c4383a', a=alpha, w=2)
        limb(cr, -5, -30, -8, 0, 5, '#e0a83a', alpha); limb(cr, 15, -30, 15, 0, 5, '#e0a83a', alpha)
    else:  # mouse / fallback
        ellipse(cr, 0, -30, 50, 30); shape(cr, c, a=alpha); cr.arc(45, -35, 18, 0, 2 * math.pi); shape(cr, c, a=alpha)
    cr.restore()


SMALL = {'frog', 'scorpion', 'crab', 'turtle', 'snake', 'chicken', 'mouse'}
BIRDS = {'eagle', 'bird', 'crow'}
QUAD = {'horse', 'donkey', 'elephant', 'dog', 'wolf', 'fox', 'lion', 'sheep', 'cow', 'cat', 'rabbit'}
PROPS = {'house', 'fence', 'tree', 'wall', 'well', 'bucket', 'campfire', 'coins', 'cage', 'stake_rope', 'moon', 'sun', 'hills'}
ACTORS = set(PEOPLE) | SMALL | BIRDS | QUAD


def actor(cr, kind, x, gy, t, **kw):
    if kind in PEOPLE: person(cr, kind, x, gy, t, **kw)
    elif kind in QUAD: quadruped(cr, kind, x, gy, t, **kw)
    elif kind in BIRDS:
        pose = kw.pop('pose', 'fly'); y = gy - (520 + 40 * math.sin(t * 1.3)) if pose == 'fly' else gy - 90
        bird(cr, kind, x, y, t, pose=pose, **kw)
    else: small(cr, kind, x, gy, t, **kw)
