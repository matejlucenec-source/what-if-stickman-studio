"""Realistic-proportion flat 2D cartoon people + detailed backgrounds (Príbehobox report-parody style)."""
import math, random, cairo

OUT = (0.13, 0.09, 0.07)

def hx(c, a=1.0):
    c = c.lstrip('#'); return (int(c[0:2], 16) / 255, int(c[2:4], 16) / 255, int(c[4:6], 16) / 255, a)

def mix(c, k):
    r, g, b, _ = hx(c); return (min(1, r * k), min(1, g * k), min(1, b * k), 1)

def ink(cr, w):
    cr.set_source_rgba(*OUT, 1); cr.set_line_width(w); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def fill_ink(cr, col, w):
    cr.set_source_rgba(*(col if isinstance(col, tuple) else hx(col))); cr.fill_preserve(); ink(cr, w)

def limb(cr, pts, width, col, lw):
    """a thick rounded limb through pts, with outline"""
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*OUT, 1); cr.set_line_width(width + 2 * lw); cr.stroke_preserve()
    cr.set_source_rgba(*(col if isinstance(col, tuple) else hx(col))); cr.set_line_width(width); cr.stroke()

def ell(cr, x, y, rx, ry, a=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(a); cr.scale(max(rx, 0.01), max(ry, 0.01)); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()

def seg(p, ang_deg, length):
    a = math.radians(ang_deg); return (p[0] + math.sin(a) * length, p[1] + math.cos(a) * length)

# ------------------------------------------------------------------ poses (angles from straight down; + = to the character's outside)
BASE = dict(ls=8, le=10, rs=8, re=10, lh=4, lk=0, rh=4, rk=0, lean=0, tilt=0, jx=0, jy=0)

def pose(name, t, seed=0):
    p = dict(BASE); s = math.sin
    if name == 'stand': pass
    elif name == 'talk':
        p.update(rs=35 + 18 * s(t * 4.3 + seed), re=-70 + 25 * s(t * 5.1), ls=14 + 6 * s(t * 3.1), le=20, tilt=3 * s(t * 2.2))
    elif name == 'hero':   # fists on hips, chest out
        p.update(ls=40, le=-95, rs=40, re=-95, lean=-3, tilt=-4)
    elif name == 'wave':
        p.update(rs=150, re=20 * s(t * 10), ls=10)
    elif name == 'point':
        p.update(rs=95, re=0, ls=10)
    elif name == 'arms_up':
        p.update(ls=165, le=10, rs=165, re=10)
    elif name == 'sew':   # needle hand pulls up and down in front of the chest
        u = (t * 1.6) % 1.0; p.update(ls=-20, le=-100, rs=-15 + 55 * u, re=-110 + 40 * u, tilt=6)
    elif name == 'hold_up':   # holds something up to look at it
        p.update(ls=-60, le=-60, rs=-60, re=-60, tilt=-6)
    elif name == 'nunchaku':
        p.update(rs=120 + 70 * s(t * 16), re=-30 + 30 * s(t * 16 + 1), ls=25, le=-40)
    elif name == 'watch':   # looks at his wrist
        p.update(ls=-30, le=-115, rs=10, tilt=10)
    elif name == 'shiver':
        p.update(ls=-25, le=-140, rs=-25, re=-140, jx=0.006 * s(t * 70), jy=0.003 * s(t * 53), tilt=2 * s(t * 40))
    elif name == 'climb':
        u = (t * 2.2) % 1.0; k = s(u * 2 * math.pi)
        p.update(ls=170 - 25 * k, le=15, rs=170 + 25 * k, re=15, lh=25 + 25 * k, lk=-60, rh=25 - 25 * k, rk=-60)
    elif name == 'jump':   # heroic dive, arms forward
        p.update(ls=150, le=0, rs=165, re=0, lh=-25, lk=-40, rh=30, rk=-20, lean=-8)
    elif name == 'flail':   # falling, everything everywhere
        p.update(ls=150 + 30 * s(t * 18), le=40 * s(t * 15), rs=130 + 40 * s(t * 17 + 1), re=40 * s(t * 13), lh=40 + 30 * s(t * 14), lk=-50, rh=-30 + 30 * s(t * 16), rk=-70)
    elif name == 'kick':
        u = (t * 2.0) % 1.0
        p.update(ls=60, le=-60, rs=30, re=-80, rh=-95 if u < 0.5 else 4, rk=0, lean=8 if u < 0.5 else 0)
    elif name == 'splits':
        p.update(ls=80, le=0, rs=80, re=0, lh=88, rh=88, lk=0, rk=0, jy=0.18)
    elif name == 'phone':
        p.update(rs=-15, re=-150, ls=12, tilt=8)
    elif name == 'sleep':
        p.update(ls=20, le=-40, rs=20, re=-40, tilt=12)
    elif name == 'march':
        u = s(t * 7); p.update(ls=25 * u, rs=-25 * u + 150, re=10, lh=20 * u, rh=-20 * u, lk=-15 * max(0, u), rk=-15 * max(0, -u), jy=-0.004 * abs(u))
    elif name == 'swing_bag':
        u = min(1.0, max(0.0, (t % 10)))
        p.update(rs=-40, re=-30, ls=10)
    elif name == 'walk':
        u = s(t * 6); p.update(ls=-20 * u, rs=20 * u, lh=18 * u, rh=-18 * u, lk=-20 * max(0, u), rk=-20 * max(0, -u))
    return p

EXPR = {   # brow angle (+ = angry), brow lift, eye open, mouth curve (+ smile)
    'neutral': (0, 0, 1.0, 0.1), 'happy': (0, 0.1, 0.9, 0.7), 'proud': (-0.1, 0.15, 0.75, 0.6), 'wow': (-0.2, 0.45, 1.35, 0.0),
    'scared': (-0.6, 0.35, 1.3, -0.5), 'sad': (-0.7, 0.1, 0.9, -0.6), 'angry': (0.8, -0.1, 0.8, -0.4), 'smug': (0.2, 0, 0.55, 0.5),
    'pain': (-0.5, 0.2, 0.25, -0.7), 'sleep': (0, 0, 0.0, 0.0), 'serious': (0.35, 0, 0.85, -0.1), 'deadpan': (0.05, -0.05, 0.6, -0.05)}

def draw_head(cr, cx, cy, hh, spec, mouth, expr, look, t, seed, lw):
    hw = hh * 0.78; skin = spec.get('skin', '#e8b48f'); b, lift, op, cur = EXPR.get(expr, EXPR['neutral'])
    hood = spec.get('hood')
    hair = spec.get('hair_style', 'short'); hcol = spec.get('hair', '#4a3020')
    if hair == 'long' and not hood:   # hair behind the head
        cr.move_to(cx - hw * 0.62, cy - hh * 0.2); cr.curve_to(cx - hw * 0.95, cy + hh * 0.5, cx - hw * 0.8, cy + hh * 0.95, cx - hw * 0.55, cy + hh * 1.05)
        cr.line_to(cx + hw * 0.55, cy + hh * 1.05); cr.curve_to(cx + hw * 0.8, cy + hh * 0.95, cx + hw * 0.95, cy + hh * 0.5, cx + hw * 0.62, cy - hh * 0.2); cr.close_path()
        fill_ink(cr, mix(hcol, 0.85), lw)
    # ears
    for sg in (-1, 1):
        ell(cr, cx + sg * hw * 0.52, cy + hh * 0.02, hw * 0.1, hh * 0.12); fill_ink(cr, skin, lw * 0.8)
    # face shape: rounded top, narrower jaw
    cr.move_to(cx, cy - hh * 0.52)
    cr.curve_to(cx + hw * 0.55, cy - hh * 0.52, cx + hw * 0.55, cy - hh * 0.05, cx + hw * 0.5, cy + hh * 0.15)
    cr.curve_to(cx + hw * 0.45, cy + hh * 0.38, cx + hw * 0.22, cy + hh * 0.5, cx, cy + hh * 0.5)
    cr.curve_to(cx - hw * 0.22, cy + hh * 0.5, cx - hw * 0.45, cy + hh * 0.38, cx - hw * 0.5, cy + hh * 0.15)
    cr.curve_to(cx - hw * 0.55, cy - hh * 0.05, cx - hw * 0.55, cy - hh * 0.52, cx, cy - hh * 0.52); cr.close_path()
    fill_ink(cr, skin, lw)
    if spec.get('stubble'):
        rs = random.Random(seed + 7)
        for _ in range(70):
            a = rs.uniform(0.15, 0.85) * math.pi; r = rs.uniform(0.25, 0.48)
            px, py = cx + math.cos(a) * hw * r * 1.05, cy + hh * 0.18 + math.sin(a) * hh * r * 0.62
            cr.arc(px, py, hh * 0.008, 0, 2 * math.pi); cr.set_source_rgba(*hx(spec['stubble'], 0.75)); cr.fill()
    if spec.get('wrinkles'):
        for k in range(2):
            cr.move_to(cx - hw * 0.18, cy - hh * (0.3 - 0.05 * k)); cr.curve_to(cx - hw * 0.05, cy - hh * (0.33 - 0.05 * k), cx + hw * 0.05, cy - hh * (0.33 - 0.05 * k), cx + hw * 0.18, cy - hh * (0.3 - 0.05 * k)); ink(cr, lw * 0.45)
    # hood (home-made bat mask): covers head + forehead, opening for eyes/nose/mouth
    if hood:
        hc = hx(hood)
        for sg in (-1, 1):
            cr.move_to(cx + sg * hw * 0.22, cy - hh * 0.45); cr.line_to(cx + sg * hw * 0.42, cy - hh * 0.95); cr.line_to(cx + sg * hw * 0.52, cy - hh * 0.32); cr.close_path(); fill_ink(cr, hc, lw)
        cr.move_to(cx, cy - hh * 0.58)
        cr.curve_to(cx + hw * 0.62, cy - hh * 0.58, cx + hw * 0.62, cy, cx + hw * 0.58, cy + hh * 0.25)
        cr.line_to(cx + hw * 0.6, cy + hh * 0.62); cr.line_to(cx - hw * 0.6, cy + hh * 0.62); cr.line_to(cx - hw * 0.58, cy + hh * 0.25)
        cr.curve_to(cx - hw * 0.62, cy, cx - hw * 0.62, cy - hh * 0.58, cx, cy - hh * 0.58); cr.close_path()
        # cut-out face opening
        cr.new_sub_path(); ell(cr, cx + look * hw * 0.04, cy + hh * 0.1, hw * 0.4, hh * 0.36)
        cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.set_source_rgba(*hc); cr.fill_preserve(); ink(cr, lw); cr.set_fill_rule(cairo.FILL_RULE_WINDING)
        cr.move_to(cx - hw * 0.3, cy - hh * 0.4); cr.curve_to(cx - hw * 0.1, cy - hh * 0.48, cx + hw * 0.1, cy - hh * 0.48, cx + hw * 0.3, cy - hh * 0.4)
        cr.set_source_rgba(1, 1, 1, 0.18); cr.set_line_width(lw * 1.6); cr.stroke()
    else:
        if hair == 'bald':
            ell(cr, cx - hw * 0.18, cy - hh * 0.38, hw * 0.16, hh * 0.06, -0.3); cr.set_source_rgba(1, 1, 1, 0.55); cr.fill()
        elif hair == 'messy':   # curly brown mop
            rs = random.Random(seed)
            for k in range(11):
                a = math.pi * (1.05 + 0.9 * k / 10); r = hh * 0.16
                ell(cr, cx + math.cos(a) * hw * 0.48, cy - hh * 0.12 + math.sin(a) * hh * 0.42, r * 1.1, r * 0.9, rs.uniform(0, 3)); fill_ink(cr, hcol, lw * 0.8)
            ell(cr, cx, cy - hh * 0.38, hw * 0.42, hh * 0.15); cr.set_source_rgba(*hx(hcol)); cr.fill()
        elif hair in ('short', 'long', 'bun', 'side'):
            cr.move_to(cx - hw * 0.53, cy - hh * 0.02)
            cr.curve_to(cx - hw * 0.6, cy - hh * 0.62, cx + hw * 0.6, cy - hh * 0.62, cx + hw * 0.53, cy - hh * 0.02)
            if hair == 'side': cr.curve_to(cx + hw * 0.4, cy - hh * 0.3, cx - hw * 0.1, cy - hh * 0.25, cx - hw * 0.35, cy - hh * 0.38)
            else: cr.curve_to(cx + hw * 0.35, cy - hh * 0.32, cx - hw * 0.35, cy - hh * 0.32, cx - hw * 0.53, cy - hh * 0.02)
            cr.close_path(); fill_ink(cr, hcol, lw)
            if hair == 'bun': ell(cr, cx + hw * 0.05, cy - hh * 0.6, hw * 0.2, hh * 0.13); fill_ink(cr, hcol, lw)
    # brows
    ey = cy - hh * 0.02 - lift * hh * 0.06
    for sg in (-1, 1):
        bx = cx + sg * hw * 0.2 + look * hw * 0.05
        cr.move_to(bx - hw * 0.12, ey - hh * 0.11 + sg * b * hh * 0.04 * (-1)); cr.line_to(bx + hw * 0.12, ey - hh * 0.11 - sg * b * hh * 0.04 * (-1))
        cr.set_source_rgba(*(hx('#1c1c22') if hood else hx(spec.get('brow', hcol if hair != 'bald' else '#5a4636')))); cr.set_line_width(lw * 1.5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    # eyes
    blink = ((t + seed * 0.37) % 3.1) < 0.12
    for sg in (-1, 1):
        ex = cx + sg * hw * 0.2 + look * hw * 0.05; ry = hh * 0.075 * op
        if op <= 0.05 or blink:
            cr.move_to(ex - hw * 0.09, ey + hh * 0.02); cr.curve_to(ex - hw * 0.03, ey + hh * 0.05, ex + hw * 0.03, ey + hh * 0.05, ex + hw * 0.09, ey + hh * 0.02); ink(cr, lw * 0.9); continue
        ell(cr, ex, ey + hh * 0.02, hw * 0.1, ry); fill_ink(cr, '#ffffff', lw * 0.8)
        ell(cr, ex + look * hw * 0.04, ey + hh * 0.025, hw * 0.045, min(ry, hh * 0.05)); cr.set_source_rgba(0.08, 0.06, 0.06, 1); cr.fill()
        cr.arc(ex + look * hw * 0.04 + hw * 0.015, ey + hh * 0.01, hw * 0.012, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
    if spec.get('glasses'):
        for sg in (-1, 1): ell(cr, cx + sg * hw * 0.2, ey + hh * 0.02, hw * 0.14, hh * 0.1); ink(cr, lw * 0.9)
        cr.move_to(cx - hw * 0.06, ey); cr.line_to(cx + hw * 0.06, ey); ink(cr, lw * 0.9)
    # nose
    nx = cx + look * hw * 0.06
    cr.move_to(nx - hw * 0.02, cy + hh * 0.02); cr.curve_to(nx - hw * 0.07, cy + hh * 0.14, nx - hw * 0.08, cy + hh * 0.18, nx + hw * 0.02, cy + hh * 0.19)
    cr.set_source_rgba(*mix(skin, 0.75)); cr.set_line_width(lw * 0.9); cr.stroke()
    if spec.get('red_nose'): ell(cr, nx, cy + hh * 0.17, hw * 0.07, hh * 0.05); cr.set_source_rgba(0.85, 0.35, 0.35, 0.7); cr.fill()
    # mouth
    my = cy + hh * 0.3; mw = hw * 0.18
    if mouth > 0.06:
        ell(cr, nx, my + hh * 0.02, mw * (0.9 + 0.2 * mouth), hh * (0.02 + 0.08 * mouth)); fill_ink(cr, '#5b1a1e', lw * 0.8)
        cr.save(); ell(cr, nx, my + hh * 0.02, mw * (0.9 + 0.2 * mouth), hh * (0.02 + 0.08 * mouth)); cr.clip()
        cr.rectangle(nx - mw * 1.2, my + hh * 0.02 - hh * (0.02 + 0.08 * mouth), mw * 2.4, hh * 0.035); cr.set_source_rgba(1, 1, 1, 1); cr.fill(); cr.restore()
    else:
        cr.move_to(nx - mw, my); cr.curve_to(nx - mw * 0.4, my + cur * hh * 0.06, nx + mw * 0.4, my + cur * hh * 0.06, nx + mw, my)
        ink(cr, lw * 0.9)
    if spec.get('blush'):
        for sg in (-1, 1): ell(cr, cx + sg * hw * 0.3, cy + hh * 0.16, hw * 0.08, hh * 0.04); cr.set_source_rgba(0.95, 0.45, 0.45, 0.35); cr.fill()

def draw_person(cr, x, y, h, spec, t, mouth=0.0, expr='neutral', pname='stand', look=0.0, seed=0, props=()):
    """x, y: point between the feet on the ground; h: full height in px"""
    lw = max(1.2, h * 0.0055); P = pose(pname, t, seed)
    x += P['jx'] * h * 3; y += P['jy'] * h
    hh = h * 0.165; hip = (x, y - h * 0.47); sh_y = y - h * 0.80; sw = h * 0.105; hipw = h * 0.065
    lean = math.radians(P['lean']); shx = x + math.sin(lean) * h * 0.33
    top = spec.get('top', '#5a6b7a'); pants = spec.get('pants', '#3b3f4a'); shoes = spec.get('shoes', '#2a2420'); skin = spec.get('skin', '#e8b48f')
    coat = spec.get('coat')
    # legs
    for side, sg in (('l', -1), ('r', 1)):
        hp = (hip[0] + sg * hipw, hip[1])
        kn = seg(hp, sg * P[side + 'h'], h * 0.235)
        an = seg(kn, sg * (P[side + 'h'] + P[side + 'k']), h * 0.225)
        if spec.get('skirt'): limb(cr, [kn, an], h * 0.04, skin if not spec.get('tights') else spec['tights'], lw)
        else: limb(cr, [hp, kn, an], h * 0.062, pants, lw)
        ell(cr, an[0] + sg * h * 0.018, an[1] + h * 0.005, h * 0.042, h * 0.02); fill_ink(cr, shoes, lw)
    # torso / coat
    if coat:
        cr.move_to(shx - sw, sh_y); cr.line_to(shx + sw, sh_y); cr.line_to(x + sw * 1.25, y - h * 0.2); cr.line_to(x - sw * 1.25, y - h * 0.2); cr.close_path(); fill_ink(cr, coat, lw)
        cr.move_to(x, y - h * 0.2); cr.line_to(shx, sh_y + h * 0.08); cr.set_source_rgba(*mix(coat, 0.7)); cr.set_line_width(lw); cr.stroke()
        for k in range(2): cr.move_to(shx - sw * (0.55 - 0.12 * k), sh_y + h * 0.05); cr.line_to(x - sw * (0.7 - 0.2 * k), y - h * 0.3); cr.set_source_rgba(1, 1, 1, 0.12); cr.set_line_width(lw * 2.2); cr.stroke()
        if spec.get('belt'):
            cr.rectangle(x - sw * 1.02, y - h * 0.5, sw * 2.04, h * 0.03); fill_ink(cr, spec['belt'], lw * 0.8)
            for k in (-0.6, -0.2, 0.25, 0.65): cr.rectangle(x + sw * k - h * 0.012, y - h * 0.49, h * 0.024, h * 0.03); fill_ink(cr, '#8d99ae', lw * 0.6)
    else:
        cr.move_to(shx - sw, sh_y); cr.curve_to(shx - sw * 1.05, sh_y + h * 0.15, x - hipw * 1.4, hip[1] - h * 0.05, x - hipw * 1.25, hip[1] + h * 0.02)
        cr.line_to(x + hipw * 1.25, hip[1] + h * 0.02); cr.curve_to(x + hipw * 1.4, hip[1] - h * 0.05, shx + sw * 1.05, sh_y + h * 0.15, shx + sw, sh_y); cr.close_path()
        fill_ink(cr, top, lw)
        if spec.get('skirt'):
            cr.move_to(x - hipw * 1.3, hip[1] - h * 0.02); cr.line_to(x + hipw * 1.3, hip[1] - h * 0.02); cr.line_to(x + hipw * 2.0, hip[1] + h * 0.17); cr.line_to(x - hipw * 2.0, hip[1] + h * 0.17); cr.close_path(); fill_ink(cr, spec['skirt'], lw)
        if spec.get('tie'):
            cr.move_to(shx - h * 0.012, sh_y + h * 0.01); cr.line_to(shx + h * 0.012, sh_y + h * 0.01); cr.line_to(shx + h * 0.018, sh_y + h * 0.15); cr.line_to(shx, sh_y + h * 0.18); cr.line_to(shx - h * 0.018, sh_y + h * 0.15); cr.close_path(); fill_ink(cr, spec['tie'], lw * 0.7)
        if spec.get('pocket'): cr.rectangle(shx + sw * 0.25, sh_y + h * 0.07, sw * 0.45, h * 0.05); ink(cr, lw * 0.7)
        if spec.get('buttons'):
            for k in range(3): cr.arc(shx + (x - shx) * k / 3, sh_y + h * 0.06 + k * h * 0.08, h * 0.005, 0, 2 * math.pi); cr.set_source_rgba(*OUT, 1); cr.fill()
    # neck + head
    cr.rectangle(shx - h * 0.022, sh_y - h * 0.045, h * 0.044, h * 0.05); fill_ink(cr, skin if not spec.get('hood') else spec['hood'], lw)
    if spec.get('scarf'): ell(cr, shx, sh_y - h * 0.005, h * 0.05, h * 0.022); fill_ink(cr, spec['scarf'], lw)
    cr.save(); hc = (shx, sh_y - h * 0.045 - hh * 0.5); cr.translate(*hc); cr.rotate(math.radians(P['tilt'])); cr.translate(-hc[0], -hc[1])
    draw_head(cr, hc[0], hc[1], hh, spec, mouth, expr, look, t, seed, lw); cr.restore()
    # arms (on top of the torso)
    hands = {}
    sleeve = coat or top
    for side, sg in (('l', -1), ('r', 1)):
        s0 = (shx + sg * sw * 0.92, sh_y + h * 0.015)
        el = seg(s0, sg * P[side + 's'], h * 0.165)
        wr = seg(el, sg * (P[side + 's'] + P[side + 'e']), h * 0.155)
        limb(cr, [s0, el, wr], h * 0.05, sleeve, lw)
        if spec.get('gloves'): ell(cr, wr[0], wr[1], h * 0.024, h * 0.026); fill_ink(cr, spec['gloves'], lw * 0.8)
        else: ell(cr, wr[0], wr[1], h * 0.021, h * 0.024); fill_ink(cr, skin, lw * 0.8)
        hands[side] = wr
    return hands


def train(cr, x, y, L, lw):
    """generic white intercity train (no real logo), side view, x = nose"""
    h = L * 0.075
    cr.move_to(x, y); cr.line_to(x + L, y); cr.line_to(x + L, y - h); cr.line_to(x + h * 1.6, y - h); cr.curve_to(x + h * 0.6, y - h, x, y - h * 0.45, x, y); cr.close_path()
    fill_ink(cr, '#f2f2f0', lw)
    cr.rectangle(x + h * 0.9, y - h * 0.34, L - h * 0.9, h * 0.1); cr.set_source_rgba(*hx('#d62828')); cr.fill()
    for k in range(int((L - h * 2.5) / (h * 0.9))):
        wx = x + h * 2.3 + k * h * 0.9; cr.rectangle(wx, y - h * 0.82, h * 0.62, h * 0.32); fill_ink(cr, '#2c3e50', lw * 0.6)
    cr.move_to(x + h * 0.25, y - h * 0.55); cr.curve_to(x + h * 0.6, y - h * 0.9, x + h * 1.1, y - h * 0.9, x + h * 1.4, y - h * 0.88); cr.line_to(x + h * 1.4, y - h * 0.55); cr.close_path(); fill_ink(cr, '#2c3e50', lw * 0.6)

def minibus(cr, x, y, L, lw, label):
    """a comically small replacement bus (x = front), drives on the platform edge"""
    h = L * 0.42
    cr.move_to(x, y - h * 0.15); cr.line_to(x, y - h * 0.75); cr.curve_to(x, y - h * 0.95, x + L * 0.05, y - h, x + L * 0.12, y - h)
    cr.line_to(x + L, y - h); cr.line_to(x + L, y - h * 0.15); cr.close_path(); fill_ink(cr, '#f4d35e', lw)
    cr.rectangle(x + L * 0.04, y - h * 0.82, L * 0.1, h * 0.3); fill_ink(cr, '#9fc3dd', lw * 0.7)
    for k in range(3): cr.rectangle(x + L * (0.24 + 0.25 * k), y - h * 0.82, L * 0.19, h * 0.3); fill_ink(cr, '#9fc3dd', lw * 0.7)
    cr.rectangle(x + L * 0.25, y - h * 1.22, L * 0.5, h * 0.22); fill_ink(cr, '#1d1d1f', lw * 0.7)
    board_text(cr, label, x + L * 0.3, y - h * 1.05, h * 0.16, '#ffb703')
    for wx in (0.16, 0.82):
        cr.arc(x + L * wx, y - h * 0.12, h * 0.16, 0, 2 * math.pi); fill_ink(cr, '#22252b', lw); cr.arc(x + L * wx, y - h * 0.12, h * 0.07, 0, 2 * math.pi); cr.set_source_rgba(0.75, 0.78, 0.82, 1); cr.fill()

def tape_roll(cr, x, y, r, lw):
    cr.arc(x, y, r, 0, 2 * math.pi); fill_ink(cr, '#a7adb7', lw)
    cr.arc(x, y, r * 0.55, 0, 2 * math.pi); fill_ink(cr, '#e9e2d0', lw * 0.8)
    cr.arc(x - r * 0.25, y - r * 0.3, r * 0.25, 3.6, 4.6); cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(lw * 1.4); cr.stroke()
    cr.move_to(x + r * 0.95, y); cr.line_to(x + r * 1.5, y + r * 0.9); cr.line_to(x + r * 1.15, y + r * 1.05); cr.line_to(x + r * 0.8, y + r * 0.3); cr.close_path(); fill_ink(cr, '#b8bcc4', lw * 0.6)

def board_text(cr, txt, x, y, size, col, bold=True):
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size); cr.move_to(x, y); cr.set_source_rgba(*hx(col)); cr.show_text(txt)

def bahnhof(cr, W, H, t, opts):
    """German station platform at a winter dusk: canopy, departure board, tracks, falling snow.
    opts: board = [[t, 'line', '#colour', blink], ...] (last one with t <= now wins), train = [[t, x], ...] (nose x as part of W)"""
    lw = W * 0.003; gy = opts.get('gy', 0.6)
    sky(cr, W, H, '#16223a', '#6d6f9a', gy)
    rs = random.Random(7)
    for i in range(9):                                   # far city
        bx = W * (i * 0.13 - 0.05); bh = H * rs.uniform(0.08, 0.2); bw = W * rs.uniform(0.1, 0.16)
        cr.rectangle(bx, H * (gy - 0.07) - bh, bw, bh); cr.set_source_rgba(*hx('#2a3150')); cr.fill()
        for _ in range(10):
            cr.rectangle(bx + rs.uniform(0.1, 0.8) * bw, H * (gy - 0.07) - rs.uniform(0.1, 0.9) * bh, W * 0.008, H * 0.006); cr.set_source_rgba(1, 0.85, 0.5, rs.uniform(0.4, 0.9)); cr.fill()
    cr.rectangle(0, H * (gy - 0.07), W, H * 0.04); cr.set_source_rgba(*hx('#8a8d99')); cr.fill()            # far platform
    cr.rectangle(0, H * (gy - 0.03), W, H * 0.03); cr.set_source_rgba(*hx('#3a3530')); cr.fill()            # track bed
    for ry in (gy - 0.022, gy - 0.008):
        cr.move_to(0, H * ry); cr.line_to(W, H * ry); cr.set_source_rgba(0.75, 0.75, 0.78, 1); cr.set_line_width(lw * 1.3); cr.stroke()
    tr = opts.get('train')
    if tr:
        past = [v for tt, v in tr if tt <= t]; nx = past[-1] if past else tr[0][1]
        nxt = [(tt, v) for tt, v in tr if tt > t]
        if past and nxt:
            t0 = max(tt for tt, v in tr if tt <= t); t1, v1 = nxt[0]; u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); nx = nx + (v1 - nx) * u
        train(cr, W * nx, H * (gy - 0.012), W * 2.2, lw)
    g = cairo.LinearGradient(0, H * gy, 0, H)                                           # our platform
    g.add_color_stop_rgba(0, *hx('#9a9ca6')); g.add_color_stop_rgba(1, *hx('#6e707c'))
    cr.rectangle(0, H * gy, W, H * (1 - gy)); cr.set_source(g); cr.fill()
    cr.rectangle(0, H * gy, W, H * 0.012); cr.set_source_rgba(*hx('#f1f1ee')); cr.fill()
    cr.rectangle(0, H * (gy + 0.02), W, H * 0.008); cr.set_source_rgba(*hx('#e9c46a')); cr.fill()
    for k in range(int(W / 40) + 1):
        cr.move_to(k * 40, H * (gy + 0.02)); cr.line_to(k * 40, H * (gy + 0.028)); cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(2); cr.stroke()
    for px in (0.04, 0.96):                                                              # canopy pillars + roof
        cr.rectangle(W * px - W * 0.018, H * 0.12, W * 0.036, H * (gy + 0.25)); fill_ink(cr, '#3b4252', lw)
    cr.move_to(0, H * 0.06); cr.line_to(W, H * 0.06); cr.line_to(W, H * 0.13); cr.line_to(0, H * 0.13); cr.close_path(); fill_ink(cr, '#4a5163', lw)
    for k in range(9): cr.move_to(W * k / 8, H * 0.13); cr.line_to(W * k / 8 + W * 0.05, H * 0.06); ink(cr, lw * 0.8)
    for lx in (0.25, 0.75):
        ell(cr, W * lx, H * 0.14, W * 0.05, H * 0.008); fill_ink(cr, '#fff3c4', lw * 0.6)
        g2 = cairo.RadialGradient(W * lx, H * 0.15, 0, W * lx, H * 0.15, W * 0.35); g2.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.22); g2.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        cr.rectangle(0, 0, W, H); cr.set_source(g2); cr.fill()
    bx, by, bw, bh = W * 0.1, H * opts.get('board_y', 0.18), W * 0.8, H * 0.1                # departure board
    fall = opts.get('board_fall'); fu = 0.0
    if fall is not None and t >= fall: fu = min(1.0, (t - fall) / 0.45); fu = fu * fu
    if fu < 1.0 or fall is None:
        cr.move_to(W * 0.3, H * 0.13); cr.line_to(W * 0.3, by); cr.move_to(W * 0.7 if fu == 0 else W * 0.7, H * 0.13); cr.line_to(W * 0.7, by if fu == 0 else H * 0.15); ink(cr, lw * 1.2)
    cr.save()
    if fu > 0:
        cr.translate(bx, by); cr.rotate(fu * 0.5); cr.translate(-bx, -by + fu * H * (gy - 0.12 - opts.get('board_y', 0.18)))
    cr.rectangle(bx, by, bw, bh); fill_ink(cr, '#0b2c6b', lw * 1.4)
    board_text(cr, opts.get('time', '14:32'), bx + bw * 0.04, by + bh * 0.36, bh * 0.22, '#ffffff')
    board_text(cr, opts.get('train_no', 'ICE 571'), bx + bw * 0.24, by + bh * 0.36, bh * 0.22, '#ffffff')
    board_text(cr, opts.get('dest', 'München Hbf'), bx + bw * 0.04, by + bh * 0.68, bh * 0.26, '#ffffff')
    cur = [b for b in opts.get('board', []) if b[0] <= t]
    if cur:
        _, line, col, blink = (cur[-1] + [False])[:4]
        if not blink or int(t * 3) % 2 == 0:
            cr.rectangle(bx + bw * 0.03, by + bh * 0.76, bw * 0.94, bh * 0.2); cr.set_source_rgba(*hx(col, 0.95)); cr.fill()
            board_text(cr, line, bx + bw * 0.05, by + bh * 0.92, bh * 0.16, '#0b2c6b' if col != '#0b2c6b' else '#ffffff')
    tf = opts.get('tapefix')                     # silver tape over the status, a word written on it with a marker
    if tf and t >= tf[0]:
        cr.save(); cr.translate(bx + bw * 0.5, by + bh * 0.86); cr.rotate(-0.04)
        cr.rectangle(-bw * 0.49, -bh * 0.14, bw * 0.98, bh * 0.28); cr.set_source_rgba(*hx('#b8bcc4')); cr.fill_preserve(); ink(cr, lw * 0.6)
        for k in range(12): cr.move_to(-bw * 0.49 + k * bw * 0.082, -bh * 0.14); cr.line_to(-bw * 0.47 + k * bw * 0.082, bh * 0.14); cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(lw); cr.stroke()
        cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(bh * 0.24)
        ext = cr.text_extents(tf[1]); cr.move_to(-ext.width / 2, bh * 0.09); cr.set_source_rgba(0.05, 0.05, 0.08, 1); cr.show_text(tf[1]); cr.restore()
    cr.restore()
    if fu >= 1.0:                                 # it lies on the tracks now
        pass
    bus = opts.get('bus')
    if bus:
        past = [v for tt, v in bus if tt <= t]; nx = past[-1] if past else bus[0][1]; nxt = [(tt, v) for tt, v in bus if tt > t]
        if past and nxt:
            t0 = max(tt for tt, v in bus if tt <= t); t1, v1 = nxt[0]; u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); nx = nx + (v1 - nx) * u
        minibus(cr, W * nx, H * (gy + 0.005), W * 0.3, lw, opts.get('bus_label', 'SEV'))
    rs2 = random.Random(3)                                                               # falling snow
    for _ in range(70):
        x0, sp, r = rs2.uniform(0, W), rs2.uniform(40, 110), rs2.uniform(2, 6)
        yy = (rs2.uniform(0, H) + t * sp) % H; xx = x0 + 18 * math.sin(t * 0.8 + x0)
        cr.arc(xx, yy, r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.75); cr.fill()

# ------------------------------------------------------------------ backgrounds
def sky(cr, W, H, top, bottom, horizon):
    g = cairo.LinearGradient(0, 0, 0, H * horizon); g.add_color_stop_rgba(0, *hx(top)); g.add_color_stop_rgba(1, *hx(bottom))
    cr.rectangle(0, 0, W, H * horizon + 2); cr.set_source(g); cr.fill()

def cloud(cr, x, y, s, a=1.0):
    for dx, dy, r in ((-0.55, 0.1, 0.38), (-0.15, -0.15, 0.5), (0.3, -0.05, 0.42), (0.65, 0.12, 0.32)):
        cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    ell(cr, x + 0.05 * s, y + 0.28 * s, 0.95 * s, 0.1 * s); cr.set_source_rgba(0.85, 0.9, 0.96, a); cr.fill()

def panel_block(cr, x, y_ground, w, h, floors, col='#d8d2c4', balconies=True, boarded=(), lw=2.0, seed=0):
    rs = random.Random(seed)
    cr.rectangle(x, y_ground - h, w, h); fill_ink(cr, col, lw)
    cr.rectangle(x - w * 0.02, y_ground - h - h * 0.025, w * 1.04, h * 0.03); fill_ink(cr, mix(col, 0.7), lw)
    cols = max(3, int(w / (h / floors * 1.1)))
    for f in range(floors):
        fy = y_ground - h + (f + 0.25) * h / floors; fh = h / floors * 0.48
        for c in range(cols):
            fx = x + (c + 0.22) * w / cols; fw = w / cols * 0.56
            cr.rectangle(fx, fy, fw, fh)
            if (f, c) in boarded:
                fill_ink(cr, '#8d6e4f', lw * 0.7)
                for k in range(3): cr.move_to(fx, fy + fh * (0.2 + 0.3 * k)); cr.line_to(fx + fw, fy + fh * (0.3 + 0.3 * k)); ink(cr, lw * 0.6)
            else:
                lit = rs.random() < 0.18
                fill_ink(cr, '#f6d77a' if lit else '#9fbcd4', lw * 0.7)
                cr.move_to(fx + fw / 2, fy); cr.line_to(fx + fw / 2, fy + fh); ink(cr, lw * 0.45)
            if balconies and c % 2 == 1 and f > 0:
                cr.rectangle(fx - fw * 0.15, fy + fh * 1.05, fw * 1.3, fh * 0.42); fill_ink(cr, mix(col, 0.85), lw * 0.7)
        cr.move_to(x, y_ground - h + f * h / floors); cr.line_to(x + w, y_ground - h + f * h / floors); cr.set_source_rgba(0, 0, 0, 0.08); cr.set_line_width(lw); cr.stroke()

def snow_ground(cr, W, H, gy, lw):
    g = cairo.LinearGradient(0, H * gy, 0, H); g.add_color_stop_rgba(0, *hx('#eef3f8')); g.add_color_stop_rgba(1, *hx('#d9e4ef'))
    cr.rectangle(0, H * gy, W, H * (1 - gy)); cr.set_source(g); cr.fill()
    cr.move_to(0, H * gy); cr.line_to(W, H * gy); ink(cr, lw)
    rs = random.Random(5)
    for _ in range(14):   # snow shading blobs + footprints
        x, y = rs.uniform(0, W), rs.uniform(H * gy + 10, H)
        ell(cr, x, y, rs.uniform(40, 140), rs.uniform(8, 18)); cr.set_source_rgba(0.75, 0.83, 0.92, 0.35); cr.fill()

def bush(cr, x, y, s, lw):
    rs = random.Random(int(x))
    for k in range(9):
        a = math.radians(-160 + k * 18 + rs.uniform(-6, 6)); L = s * rs.uniform(0.6, 1.0)
        cr.move_to(x, y); cr.line_to(x + math.cos(a) * L, y + math.sin(a) * L); cr.set_source_rgba(0.35, 0.25, 0.18, 1); cr.set_line_width(lw * 1.1); cr.stroke()
    ell(cr, x, y - s * 0.55, s * 0.6, s * 0.14); cr.set_source_rgba(1, 1, 1, 0.95); cr.fill()

def lamp(cr, x, y, h, lw):
    cr.rectangle(x - h * 0.012, y - h, h * 0.024, h); fill_ink(cr, '#5c6470', lw)
    cr.move_to(x, y - h); cr.curve_to(x + h * 0.08, y - h * 1.06, x + h * 0.14, y - h * 1.02, x + h * 0.16, y - h * 0.96); ink(cr, lw * 1.4)
    ell(cr, x + h * 0.16, y - h * 0.94, h * 0.05, h * 0.025); fill_ink(cr, '#f6d77a', lw)

def car(cr, x, y, L, col, lw, siren=False, t=0.0):
    cr.move_to(x - L * 0.5, y - L * 0.08); cr.line_to(x - L * 0.5, y - L * 0.2); cr.curve_to(x - L * 0.46, y - L * 0.25, x - L * 0.36, y - L * 0.26, x - L * 0.26, y - L * 0.27)
    cr.line_to(x - L * 0.14, y - L * 0.4); cr.line_to(x + L * 0.3, y - L * 0.41); cr.curve_to(x + L * 0.42, y - L * 0.4, x + L * 0.47, y - L * 0.34, x + L * 0.48, y - L * 0.26); cr.line_to(x + L * 0.5, y - L * 0.08); cr.close_path()
    fill_ink(cr, col, lw * 1.2)
    for a0, a1 in ((-0.12, 0.08), (0.11, 0.37)):
        cr.move_to(x + L * a0, y - L * 0.28); cr.line_to(x + L * a0 + L * 0.03, y - L * 0.38); cr.line_to(x + L * a1, y - L * 0.385); cr.line_to(x + L * a1 + L * 0.04, y - L * 0.28); cr.close_path(); fill_ink(cr, '#9fc3dd', lw)
    for wx in (-0.3, 0.3):
        cr.arc(x + L * wx, y - L * 0.08, L * 0.09, 0, 2 * math.pi); fill_ink(cr, '#22252b', lw); cr.arc(x + L * wx, y - L * 0.08, L * 0.04, 0, 2 * math.pi); cr.set_source_rgba(0.75, 0.78, 0.82, 1); cr.fill()
    if siren:
        on = int(t * 6) % 2
        cr.rectangle(x - L * 0.02, y - L * 0.47, L * 0.06, L * 0.06); fill_ink(cr, '#3a86ff' if on else '#e63946', lw)
        cr.arc(x + L * 0.01, y - L * 0.44, L * 0.12, 0, 2 * math.pi); cr.set_source_rgba(*((0.23, 0.53, 1, 0.25) if on else (0.9, 0.22, 0.27, 0.25))); cr.fill()
        cr.rectangle(x - L * 0.42, y - L * 0.2, L * 0.84, L * 0.04); cr.set_source_rgba(0.1, 0.2, 0.45, 1); cr.fill()

def bg(cr, kind, W, H, t, opts):
    lw = W * 0.003
    if kind == 'bahnhof': return bahnhof(cr, W, H, t, opts)
    if kind == 'props':     # overlay drawn in front of the people: opts tape = [x, y, r] (fractions of W/H/W)
        if opts.get('tape'): tape_roll(cr, W * opts['tape'][0], H * opts['tape'][1], W * opts['tape'][2], lw)
        return
    if kind == 'night':
        sky(cr, W, H, '#0d1b2a', '#2b3a55', 0.75)
        rs = random.Random(2)
        for _ in range(60): cr.arc(rs.uniform(0, W), rs.uniform(0, H * 0.5), rs.uniform(1, 3), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, rs.uniform(0.3, 0.9)); cr.fill()
        cr.arc(W * 0.8, H * 0.12, W * 0.07, 0, 2 * math.pi); cr.set_source_rgba(0.98, 0.95, 0.82, 1); cr.fill()
        for i, (bx, bw, bh) in enumerate(((-0.05, 0.4, 0.38), (0.32, 0.38, 0.46), (0.68, 0.42, 0.34))):
            panel_block(cr, W * bx, H * 0.75, W * bw, H * bh, 9, '#3a4256', False, (), lw, i)
        cr.rectangle(0, H * 0.75, W, H * 0.25); cr.set_source_rgba(0.85, 0.89, 0.95, 1); cr.fill()
        for ft, dur in opts.get('flashes', []):   # lightning
            if 0 <= t - ft < dur:
                cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, 0.75 * (1 - (t - ft) / dur)); cr.fill()
                cr.move_to(W * 0.35, 0); cr.line_to(W * 0.42, H * 0.12); cr.line_to(W * 0.37, H * 0.14); cr.line_to(W * 0.46, H * 0.3)
                cr.set_source_rgba(1, 1, 0.8, 1); cr.set_line_width(W * 0.012); cr.stroke()
        return
    if kind == 'room':
        cr.rectangle(0, 0, W, H); cr.set_source_rgba(*hx('#e9dcc3')); cr.fill()
        for i in range(0, int(W), int(W * 0.06)): cr.rectangle(i, 0, W * 0.03, H * 0.7); cr.set_source_rgba(0.8, 0.7, 0.55, 0.25); cr.fill()
        cr.rectangle(W * 0.58, H * 0.12, W * 0.3, H * 0.22); fill_ink(cr, '#cfe2f3', lw)
        cr.move_to(W * 0.73, H * 0.12); cr.line_to(W * 0.73, H * 0.34); ink(cr, lw)
        for k in range(8): cr.arc(W * (0.6 + 0.035 * k), H * (0.15 + 0.02 * (k % 3)), 3, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
        cr.rectangle(0, H * 0.7, W, H * 0.3); cr.set_source_rgba(*hx('#a1887f')); cr.fill(); cr.move_to(0, H * 0.7); cr.line_to(W, H * 0.7); ink(cr, lw)
        return
    # 'sidlisko' (default): snowy housing estate in daylight
    sky(cr, W, H, '#7fb0e0', '#cfe3f5', opts.get('gy', 0.6))
    for cx_, cy_, cs in ((0.18, 0.08, 0.12), (0.62, 0.05, 0.09), (0.85, 0.16, 0.1)): cloud(cr, W * cx_ + math.sin(t * 0.05) * 20, H * cy_, W * cs)
    gy = opts.get('gy', 0.6)
    blocks = opts.get('blocks', [(-0.08, 0.42, 0.3, 10), (0.36, 0.36, 0.36, 12), (0.74, 0.4, 0.26, 9)])
    for i, (bx, bw, bh, fl) in enumerate(blocks):
        panel_block(cr, W * bx, H * gy, W * bw, H * bh, fl, ['#d8d2c4', '#e4dccb', '#cfc6b5'][i % 3], True, opts.get('boarded', {}).get(i, ()), lw, i)
    snow_ground(cr, W, H, gy, lw)
    for bxx in opts.get('bushes', (0.08, 0.5, 0.93)): bush(cr, W * bxx, H * (gy + 0.03), W * 0.08, lw)
    if opts.get('lamp', True): lamp(cr, W * 0.88, H * (gy + 0.02), H * 0.22, lw)
