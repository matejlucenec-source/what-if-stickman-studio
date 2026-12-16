"""Modellfall-style scene pieces for the stickman studio (cairo, 1080x1920).
Language-neutral on purpose: the picture is rendered once and dubbed twice (EN + SK).
  backdrop(cr, kind, t, W, H, FY)   -> story locations (sky, ice, space, tracks, museum...)
  place_card(cr, W, H, t, u, beat)  -> dark map card: flag + country tag, big city name, year
  timer_overlay(cr, W, H, value, unit, u, t) -> '30 MIN' style ring
"""
import math, random, cairo
import stick as K

ACC = '#c8f000'
PAL = ['#ff6b6b', '#ffd93d', '#6bcB77', '#4d96ff', '#c77dff', '#ff9f1c', '#2ec4b6', '#f72585']

def C(h, a=1.0): return K.hx(h, a)

def text(cr, s, x, y, size, col=(1, 1, 1, 1), align='l', outline=0):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    e = cr.text_extents(s); x0 = x - e.x_advance / 2 if align == 'c' else (x - e.x_advance if align == 'r' else x)
    cr.new_path(); cr.move_to(x0, y); cr.text_path(s)
    if outline:
        cr.set_source_rgba(0.05, 0.05, 0.05, 1); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col); cr.fill(); return e.x_advance

def measure(cr, s, size):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size); return cr.text_extents(s).x_advance

def vgrad(cr, W, y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *C(c0)); g.add_color_stop_rgba(1, *C(c1))
    cr.rectangle(0, y0, W, y1 - y0); cr.set_source(g); cr.fill()

def fillc(cr, col, a=1.0): cr.set_source_rgba(*C(col, a)); cr.fill()

def ground(cr, W, H, FY, col):
    cr.rectangle(0, FY, W, H - FY); fillc(cr, col)
    cr.move_to(0, FY); cr.line_to(W, FY); K.stroke(cr, 7)

def poly(cr, pts, col, a=1.0, line=0):
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_source_rgba(*C(col, a))
    if line: cr.fill_preserve(); K.stroke(cr, line)
    else: cr.fill()

def cloud(cr, x, y, s, a=0.95):
    for dx, r in ((0, 0.8), (0.9, 1.1), (1.9, 0.85), (1.0, 0.7)):
        cr.arc(x + dx * s * 0.6, y - (0.25 if dx == 0.9 else 0) * s * 0.4, r * s * 0.5, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()

def stars(cr, W, H, t, n=110, seed=7, maxy=0.7):
    rs = random.Random(seed)
    for i in range(n):
        cr.arc(rs.uniform(0, W), rs.uniform(0, H * maxy), rs.uniform(1.2, 3.2), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.45 + 0.5 * math.sin(t * 2 + i)); cr.fill()

# ------------------------------------------------------------------ backdrops
def b_night_city(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#0a0f2e', '#ff9a5a'); rs = random.Random(4); x = -20
    while x < W:
        w, h = rs.randint(90, 170), rs.randint(300, 760); cr.rectangle(x, FY - h, w, h); fillc(cr, '#12142a')
        for yy in range(int(FY - h + 30), int(FY - 30), 56):
            for xx in range(int(x + 14), int(x + w - 30), 44):
                if rs.random() < 0.35: cr.rectangle(xx, yy, 22, 30); fillc(cr, '#ffd36b')
        x += w + rs.randint(0, 16)
    ground(cr, W, H, FY, '#1b1d2a')

def b_ice(cr, t, W, H, FY, red=False):
    vgrad(cr, W, 0, FY, '#bfe3ff', '#f2faff')
    poly(cr, [(0, FY), (150, FY - 330), (330, FY - 140), (520, FY - 420), (760, FY - 150), (W, FY)], '#e3f1fb', 1)
    poly(cr, [(W * 0.55, FY), (W * 0.62, FY - 560), (W, FY - 620), (W, FY)], '#cfe8f8', 1, 6)   # glacier wall
    for k in range(5): cr.move_to(W * (0.7 + 0.05 * k), FY - 500 + k * 70); cr.line_to(W * (0.68 + 0.05 * k), FY - 60); K.stroke(cr, 3, (0.5, 0.7, 0.85, 0.5))
    ground(cr, W, H, FY, '#eaf6ff')
    if red:
        sw = 14 * math.sin(t * 2)
        cr.move_to(W * 0.72, FY - 380); cr.curve_to(W * 0.70 + sw, FY - 260, W * 0.74 - sw, FY - 140, W * 0.72, FY); K.stroke(cr, 46, C('#b3101c'))
        K.ell(cr, W * 0.72, FY + 20, 190 + 12 * math.sin(t * 3), 34); fillc(cr, '#b3101c', 0.9)

def b_space(cr, t, W, H, FY):
    cr.rectangle(0, 0, W, H); fillc(cr, '#02030a'); stars(cr, W, H, t)
    cr.arc(W * 0.8, H * 0.28, 230, 0, 2 * math.pi); fillc(cr, '#d9d9e2')
    for dx, dy, r in ((-80, -60, 46), (70, 40, 66), (-20, 110, 34), (90, -110, 28)): cr.arc(W * 0.8 + dx, H * 0.28 + dy, r, 0, 2 * math.pi); fillc(cr, '#b9b9c6')
    cr.arc(W * 0.17, H * 0.2, 95, 0, 2 * math.pi); fillc(cr, '#3a7bd5')
    K.ell(cr, W * 0.17 - 25, H * 0.2 - 15, 38, 24); fillc(cr, '#4caf6a'); K.ell(cr, W * 0.17 + 35, H * 0.2 + 35, 26, 18); fillc(cr, '#4caf6a')
    ground(cr, W, H, FY, '#8c8c99')
    for x, y, rx in ((200, FY + 120, 120), (760, FY + 230, 170), (480, FY + 400, 110)): K.ell(cr, x, y, rx, rx * 0.25); fillc(cr, '#6f6f7c')

def b_ocean(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#7fd1e8', '#e6f7ff'); vgrad(cr, W, FY - 300, FY, '#1c6fa3', '#0f4c7a')
    for k in range(7):
        cr.move_to(0, FY - 270 + k * 40)
        for x in range(0, W + 20, 20): cr.line_to(x, FY - 270 + k * 40 + 10 * math.sin(x * 0.02 + t * 2 + k))
        K.stroke(cr, 3, (1, 1, 1, 0.25))
    ground(cr, W, H, FY, '#7a5230')
    for k in range(1, 9): cr.move_to(0, FY + k * (H - FY) / 9); cr.line_to(W, FY + k * (H - FY) / 9); K.stroke(cr, 3, (0, 0, 0, 0.2))

def b_forest(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#bfe7a8', '#f1fbd0')
    for layer, (col, hh) in enumerate((('#2f6b3a', 520), ('#1f4d2b', 400))):
        rs = random.Random(layer + 1); x = -40
        while x < W + 40:
            w = rs.randint(120, 200); h = hh * rs.uniform(0.7, 1.1); poly(cr, [(x, FY), (x + w / 2, FY - h), (x + w, FY)], col); x += w * 0.6
    ground(cr, W, H, FY, '#355e3b')

def b_sky(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#6ec0ff', '#d6f0ff')
    for k, (x, y, s) in enumerate(((0, 0.12, 150), (500, 0.2, 120), (-200, 0.3, 170), (800, 0.08, 100))): cloud(cr, ((x + t * (20 + 8 * k)) % (W + 500)) - 250, H * y, s)
    ground(cr, W, H, FY, '#7bc47f')

def b_balloons(cr, t, W, H, FY):
    b_sky(cr, t, W, H, FY)
    for i in range(46):
        rs = random.Random(i); x = rs.uniform(0, W) + 30 * math.sin(t + i); y = H - ((t * 150 * rs.uniform(0.5, 1.3) + rs.uniform(0, H * 1.4)) % (H * 1.3)) + 80; r = rs.uniform(32, 58)
        cr.move_to(x, y + r); cr.line_to(x + 10 * math.sin(t * 2 + i), y + r + 90); K.stroke(cr, 2, (0.2, 0.2, 0.2, 0.5))
        K.ell(cr, x, y, r * 0.85, r); fillc(cr, PAL[i % 8], 0.95)

def b_lab(cr, t, W, H, FY):
    cr.rectangle(0, 0, W, FY); fillc(cr, '#e8eef2')
    for yy in (H * 0.25, H * 0.38):
        cr.rectangle(60, yy, W - 120, 22); fillc(cr, '#9a7b5a');
        for k in range(6):
            x = 140 + k * 150; col = PAL[(k + int(yy)) % 8]
            poly(cr, [(x - 14, yy - 60), (x + 14, yy - 60), (x + 44, yy), (x - 44, yy)], col, 0.85, 4); cr.rectangle(x - 14, yy - 100, 28, 40); fillc(cr, '#cfe3ee')
    cr.rectangle(0, FY - 60, W, 60); fillc(cr, '#8a6a4a'); cr.move_to(0, FY - 60); cr.line_to(W, FY - 60); K.stroke(cr, 6)
    ground(cr, W, H, FY, '#b9c4c9')

def b_museum(cr, t, W, H, FY):
    cr.rectangle(0, 0, W, FY); fillc(cr, '#5a1f2a')
    for x in range(0, W, 90): cr.rectangle(x, 0, 40, FY); fillc(cr, '#4d1822')
    fx, fy = W * 0.5 - 170, H * 0.1
    g = cairo.LinearGradient(0, 0, 0, FY); g.add_color_stop_rgba(0, 1, 1, 0.8, 0.28); g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
    poly(cr, [(W * 0.45, 0), (W * 0.55, 0), (W * 0.8, FY), (W * 0.2, FY)], '#fff6d0', 0.10)
    cr.rectangle(fx, fy, 340, 440); fillc(cr, '#d9a441'); cr.rectangle(fx, fy, 340, 440); K.stroke(cr, 6)
    cr.rectangle(fx + 28, fy + 28, 284, 384); fillc(cr, '#2a1810')
    ground(cr, W, H, FY, '#8a5a3a')
    for k in range(1, 8): cr.move_to(0, FY + k * (H - FY) / 8); cr.line_to(W, FY + k * (H - FY) / 8); K.stroke(cr, 3, (0, 0, 0, 0.25))

def b_tracks(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#ffb870', '#ffe8c4'); poly(cr, [(0, FY), (200, FY - 160), (520, FY - 70), (800, FY - 190), (W, FY - 60), (W, FY)], '#c58b5a')
    ground(cr, W, H, FY, '#7a6f66')
    for k in range(1, 13):
        f = (k / 12) ** 1.7; y = FY + (H - FY) * f; hw = 40 + 420 * f; cr.move_to(W / 2 - hw - 40, y); cr.line_to(W / 2 + hw + 40, y); K.stroke(cr, 6 + 10 * f, C('#4a3524'))
    for s in (-1, 1): cr.move_to(W / 2 + s * 40, FY); cr.line_to(W / 2 + s * 470, H); K.stroke(cr, 14, C('#c9c9d2'))

def b_storm(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#14122a', '#3d3560')
    for k in range(6): cloud(cr, ((k * 260 + t * 30) % (W + 400)) - 200, H * (0.05 + 0.05 * (k % 3)), 190, 0.28)
    ground(cr, W, H, FY, '#232136'); ph = (t * 1.3) % 1.0
    if ph < 0.12:
        rs = random.Random(int(t * 1.3)); x = rs.uniform(W * 0.2, W * 0.8); pts = [(x, 0)]
        for k in range(1, 7): x += rs.uniform(-70, 70); pts.append((x, FY * k / 6))
        cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; K.stroke(cr, 12, (1, 1, 0.7, 1))
        cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, 0.35 * (1 - ph / 0.12)); cr.fill()

def b_aurora(cr, t, W, H, FY):
    cr.rectangle(0, 0, W, FY); fillc(cr, '#050a1c'); stars(cr, W, H, t, 90, 5, 0.5)
    for k, col in enumerate(('#3cff9a', '#ff6bd6', '#4ac8ff')):
        for wd, a in ((110, 0.16), (45, 0.30)):
            cr.move_to(0, H * 0.2 + k * 90)
            for x in range(0, W + 20, 20): cr.line_to(x, H * 0.2 + k * 90 + 60 * math.sin(x * 0.005 + t * 0.8 + k) + 25 * math.sin(x * 0.013 - t))
            K.stroke(cr, wd, C(col, a))
    ground(cr, W, H, FY, '#101826'); xs = (W * 0.1, W * 0.52, W * 0.94)
    for x in xs: cr.move_to(x, FY); cr.line_to(x, FY - 560); K.stroke(cr, 14, C('#05060c')); cr.move_to(x - 70, FY - 520); cr.line_to(x + 70, FY - 520); K.stroke(cr, 12, C('#05060c'))
    for dy in (-520, -490):
        for a, b in zip(xs, xs[1:]): cr.move_to(a + 60, FY + dy); cr.curve_to(a + (b - a) * 0.3, FY + dy + 60, a + (b - a) * 0.7, FY + dy + 60, b - 60, FY + dy); K.stroke(cr, 3, (0.8, 0.8, 0.9, 0.7))

def b_lake(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#0c1a2e', '#41566b'); poly(cr, [(0, FY - 140), (200, FY - 420), (460, FY - 200), (720, FY - 480), (W, FY - 160), (W, FY), (0, FY)], '#0a1420')
    vgrad(cr, W, FY - 160, FY, '#1e3550', '#0f2236'); cr.arc(W * 0.7, H * 0.16, 70, 0, 2 * math.pi); fillc(cr, '#f2f0d8')
    for k in range(5): cr.move_to(W * 0.7 - 50 + k * 8, FY - 140 + k * 26); cr.line_to(W * 0.7 + 50 - k * 8, FY - 140 + k * 26); K.stroke(cr, 5, (0.95, 0.94, 0.8, 0.45))
    ground(cr, W, H, FY, '#243326')
    for k in range(5): K.ell(cr, ((k * 300 + t * 40) % (W + 500)) - 250, FY - 70 + 30 * math.sin(t + k), 280, 70); fillc(cr, '#ffffff', 0.13)

def b_river_fire(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY - 200, '#240c10', '#ff7a30');
    for x, h in ((80, 520), (330, 380), (620, 600), (900, 430)): cr.rectangle(x, FY - 200 - h, 70, h); fillc(cr, '#1a0b0b'); K.ell(cr, x + 35, FY - 200 - h - 40 - 20 * math.sin(t + x), 70, 40); fillc(cr, '#3a2420', 0.8)
    cr.rectangle(0, FY - 200, W, 200); fillc(cr, '#2a1410')
    for i in range(24):
        x = i * W / 23; h = 90 + 60 * math.sin(t * 9 + i * 1.7); poly(cr, [(x - 40, FY - 10), (x, FY - 10 - h), (x + 40, FY - 10)], '#ff8a1f'); poly(cr, [(x - 20, FY - 10), (x, FY - 10 - h * 0.55), (x + 20, FY - 10)], '#ffd23f')
    ground(cr, W, H, FY, '#1a0f0c')

def b_tunnel(cr, t, W, H, FY):
    cr.rectangle(0, 0, W, H); fillc(cr, '#2b1d16')
    for r, yy in enumerate(range(0, int(FY), 56)):
        for x in range(-60 + (60 if r % 2 else 0), W, 120): cr.rectangle(x, yy, 112, 50); K.stroke(cr, 3, (0.1, 0.05, 0.03, 0.9))
    for x in (W * 0.2, W * 0.8):
        g = cairo.RadialGradient(x, H * 0.3, 10, x, H * 0.3, 330); g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.8); g.add_color_stop_rgba(1, 1, 0.85, 0.4, 0); cr.rectangle(0, 0, W, FY); cr.set_source(g); cr.fill()
        cr.arc(x, H * 0.3, 26, 0, 2 * math.pi); fillc(cr, '#ffe9a8')
    ground(cr, W, H, FY, '#2a2018')
    for s in (-1, 1): cr.move_to(W / 2 + s * 40, FY); cr.line_to(W / 2 + s * 420, H); K.stroke(cr, 10, C('#9b8f80'))

def b_carnival(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#1a0b33', '#4d2a73'); cr.save(); poly(cr, [(W * 0.1, FY), (W * 0.5, H * 0.16), (W * 0.9, FY)], '#ffffff', 1); cr.restore()
    for k in range(10):
        if k % 2: poly(cr, [(W * 0.5, H * 0.16), (W * (0.1 + 0.08 * k), FY), (W * (0.1 + 0.08 * (k + 1)), FY)], '#e63946')
    for row in range(3):
        cr.move_to(0, 120 + row * 110)
        for x in range(0, W + 30, 30): cr.line_to(x, 120 + row * 110 + 40 * math.sin(math.pi * x / W))
        K.stroke(cr, 3, (0.1, 0.1, 0.1, 0.9))
        for i in range(14): x = i * W / 13; cr.arc(x, 120 + row * 110 + 40 * math.sin(math.pi * x / W) + 12, 12, 0, 2 * math.pi); fillc(cr, PAL[(i + row) % 8], 0.5 + 0.5 * (math.sin(t * 6 + i) > 0))
    ground(cr, W, H, FY, '#3b2a4d')

def b_field(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#7ec8f2', '#e6f6ff'); cr.rectangle(0, FY - 190, W, 70); fillc(cr, '#2f7fb8'); cloud(cr, (t * 25) % (W + 400) - 200, H * 0.1, 140)
    poly(cr, [(0, FY), (0, FY - 170), (300, FY - 260), (620, FY - 130), (W, FY - 230), (W, FY)], '#6aa84f'); poly(cr, [(0, FY), (0, FY - 80), (400, FY - 120), (W, FY - 60), (W, FY)], '#4f8a3a')
    ground(cr, W, H, FY, '#6a9a45')
    for k in range(1, 6): cr.move_to(0, FY + k * (H - FY) / 6); cr.line_to(W, FY + k * (H - FY) / 6); K.stroke(cr, 5, (0.3, 0.2, 0.1, 0.35))

def b_outback(cr, t, W, H, FY):
    vgrad(cr, W, 0, FY, '#ff9a4d', '#ffe0a8'); cr.arc(W * 0.7, H * 0.25, 150, 0, 2 * math.pi); fillc(cr, '#fff2c4')
    poly(cr, [(0, FY), (0, FY - 120), (350, FY - 220), (700, FY - 100), (W, FY - 180), (W, FY)], '#d9884a'); ground(cr, W, H, FY, '#b8663a')
    for x, y, rx in ((180, FY + 140, 80), (800, FY + 260, 110)): K.ell(cr, x, y, rx, rx * 0.45); fillc(cr, '#8a8a8a')

BACKDROPS = {'night_city': b_night_city, 'ice': b_ice, 'ice_red': lambda *a: b_ice(*a, red=True), 'space': b_space, 'ocean': b_ocean, 'forest': b_forest,
             'sky': b_sky, 'balloons': b_balloons, 'lab': b_lab, 'museum': b_museum, 'tracks': b_tracks, 'storm': b_storm, 'aurora': b_aurora,
             'lake': b_lake, 'river_fire': b_river_fire, 'tunnel': b_tunnel, 'carnival': b_carnival, 'field': b_field, 'outback': b_outback}

def backdrop(cr, kind, t, W, H, FY):
    f = BACKDROPS.get(kind)
    if not f: return False
    f(cr, t, W, H, FY); return True

# ------------------------------------------------------------------ cards
def _blob(cr, cx, cy, R, rs, k=1.0):
    N = 18; pts = []
    for i in range(N):
        a = 2 * math.pi * i / N; r = R * (0.72 + 0.28 * rs.random()); pts.append((cx + math.cos(a) * r * 1.15 * k, cy + math.sin(a) * r * 0.95 * k))
    return pts

def place_card(cr, W, H, t, u, b):
    city = b.get('city', ''); country = (b.get('country') or '').upper(); flag = b.get('flag'); year = str(b.get('year') or '')
    cr.rectangle(0, 0, W, H); fillc(cr, '#070d0b')
    for k in range(0, W, 90): cr.move_to(k, 0); cr.line_to(k, H); K.stroke(cr, 2, C(ACC, 0.05))
    for k in range(0, H, 90): cr.move_to(0, k); cr.line_to(W, k); K.stroke(cr, 2, C(ACC, 0.05))
    rs = random.Random(sum(map(ord, country + city))); cx, cy = W * 0.5, H * 0.52
    pts = _blob(cr, cx, cy, W * 0.34, rs)
    for k, (s, a) in enumerate(((1.0, 0.9), (0.8, 0.3), (0.6, 0.18))):
        q = [(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in pts]; cr.move_to(*q[0]); [cr.line_to(*p) for p in q[1:]]; cr.close_path()
        if k == 0: cr.set_source_rgba(*C('#10211a')); cr.fill_preserve()
        K.stroke(cr, 5 if k == 0 else 3, C(ACC, a))
    px, py = cx + (rs.random() - 0.5) * 120, cy + (rs.random() - 0.5) * 100
    for k in range(3):
        v = (t * 0.9 + k / 3) % 1.0; cr.arc(px, py, 14 + v * 130, 0, 2 * math.pi); K.stroke(cr, 4, C(ACC, 0.8 * (1 - v)))
    cr.arc(px, py, 16, 0, 2 * math.pi); fillc(cr, ACC); cr.arc(px, py, 16, 0, 2 * math.pi); K.stroke(cr, 4, (0.03, 0.05, 0.04, 1))
    off = -(1 - K.ease(u * 6)) * 600
    if country:
        tw = measure(cr, country, 40) + (84 if flag else 0) + 44; cr.rectangle(60 + off, 190, tw, 70); fillc(cr, ACC)
        if flag: K.emoji(cr, flag, 60 + off + 48, 225, 46)
        text(cr, country, 60 + off + (84 if flag else 22), 241, 40, C('#0a100e'))
    size = 130
    while size > 60 and measure(cr, city.upper(), size) > W - 120: size -= 6
    adv = text(cr, city.upper(), 60 + off, 380, size, (1, 1, 1, 1))
    cr.rectangle(60, 400, adv * K.ease(u * 3), 10); fillc(cr, ACC)
    if year:
        a = K.ease((u - 0.1) * 3); text(cr, year, W / 2, H * 0.74, 170, (1, 1, 1, a), 'c'); cr.rectangle(W / 2 - 90, H * 0.74 - 230, 180 * a, 8); fillc(cr, ACC)

def timer_overlay(cr, W, H, value, unit, u, t):
    cx, cy, r = 170, 340, 108
    cr.arc(cx, cy, r + 14, 0, 2 * math.pi); fillc(cr, '#0a100e', 0.82)
    cr.arc(cx, cy, r, 0, 2 * math.pi); K.stroke(cr, 10, C(ACC, 0.25))
    cr.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * K.ease(u * 1.1 + 0.05)); K.stroke(cr, 10, C(ACC))
    text(cr, str(value), cx, cy + 28, 84 if len(str(value)) < 4 else 60, (1, 1, 1, 1), 'c'); text(cr, str(unit).upper(), cx, cy + 74, 26, C(ACC), 'c')

# ------------------------------------------------------------------ thumbnail
import re as _re
TAGS = {'en': 'TRUE STORY', 'sk': 'SKUTOČNÝ PRÍBEH'}

def _wrap(cr, s, size, maxw):
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size); out, cur = [], ''
    for w in s.split():
        if cur and cr.text_extents(cur + ' ' + w).x_advance > maxw: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + ([cur] if cur else [])

def thumbnail(base_png, out_png, line, lang, title=''):
    """Cover: the most dramatic frame, a huge 2-3 line punch on top (last line yellow), TRUE STORY pill + the question underneath."""
    src = cairo.ImageSurface.create_from_png(base_png); W, H = src.get_width(), src.get_height()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.rectangle(0, 0, W, H); c.set_source_rgba(*C('#05070a')); c.fill()
    c.save(); c.translate(0, 210); c.translate(W / 2, H * 0.5); c.scale(1.04, 1.04); c.translate(-W / 2, -H * 0.5); c.set_source_surface(src, 0, 0); c.paint(); c.restore()
    for (y0, y1, a0, a1) in ((0, H * 0.46, 0.92, 0.0), (H * 0.60, H, 0.0, 0.94)):
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, 0, 0, 0, a0); g.add_color_stop_rgba(1, 0, 0, 0, a1); c.rectangle(0, y0, W, y1 - y0); c.set_source(g); c.fill()
    words = line.upper().split() or ['!']; per = 1 if len(words) <= 2 else 2
    rows = [' '.join(words[i:i + per]) for i in range(0, len(words), per)][:3]
    y = 235
    for k, ln in enumerate(rows):
        size = 168
        while size > 70 and measure(c, ln, size) > W - 110: size -= 6
        text(c, ln, W / 2, y + size * 0.82, size, C('#ffd60a') if k == len(rows) - 1 else (1, 1, 1, 1), 'c', outline=size * 0.24); y += size * 1.04
    tag = TAGS.get(lang, TAGS['en']); tw = measure(c, tag, 44) + 70
    c.rectangle(W / 2 - tw / 2, H * 0.745, tw, 78); fillc(c, ACC); text(c, tag, W / 2, H * 0.745 + 56, 44, C('#0a100e'), 'c')
    q = _re.sub(r'[\U00010000-\U0010ffff☀-➿️‍]', '', title).strip()
    for k, ln in enumerate(_wrap(c, q, 64, W - 150)[:3]): text(c, ln, W / 2, H * 0.745 + 190 + k * 80, 64, (1, 1, 1, 1), 'c', outline=14)
    c.rectangle(14, 14, W - 28, H - 28); K.stroke(c, 12, C(ACC)); s.write_to_png(out_png)
