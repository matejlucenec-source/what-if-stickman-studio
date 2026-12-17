"""Drawn props, part 2 (video maker v2, 2026-12-06). Same flat ink look as props.py; every prop moves on its own.
Item types (scenes.json; x, y = centre unless noted, s = size as a fraction of the frame width):
  airliner  side-view jet airliner, length s            facing 1/-1, livery (stripe colour); kf trail 0..1 (contrails), bump 0..1
                                                        (turbulence bob), door 0..1 (the front door outline glows), tilt (deg)
  cabin     full-frame airliner cabin looking down the aisle (seat rows, windows, overhead bins, lights)   kf dim 0..1, shake 0..1
  plugdoor  cross-section of a plug door in the fuselage: wider inside than outside; inside air dots crowd, outside thin
            kf push 0..1 (pressure arrows from the cabin press the door into its frame), pull 0..1 (a hand tugs the handle,
            door does not budge), open 0..1 (on the ground: door moves in, turns, swings out), equal 0..1 (air dots even out)
  elephant  side-view elephant, length s                 facing, color; kf walk 0..1, trunk 0..1 (trunk up + trumpet rings), lift 0..1
  altimeter round cockpit gauge, radius s/2              kf alt 0..1 (needle sweeps 0 -> 40,000 ft scale), danger 0..1 (red arc glows)
  pressbox  'air in a box' cross-section: a cabin-shaped box packed with air dots and thin air outside   kf squeeze 0..1, leak 0..1
  fridge    kitchen fridge, (x, y) = centre, height s  kf open 0..1 (door swings, light + cold mist inside), color
  (added for 'What if a whale swallowed you?', 2026-12-06)
  humpback  side-view humpback, length s                 facing; kf gulp 0..1 (jaw drops, throat pleats balloon out, water rushes in), swim 0..1 (fluke beat)
  spermwhale side-view sperm whale (box head, narrow toothed jaw)   facing; kf swim 0..1, gulp 0..1
  diver     scuba diver swimming, length s               facing; kf swim 0..1 (fins kick), panic 0..1 (arms flail, big eyes, fast bubbles)
  fishschool a school of small fish swirling round (x, y), radius s   n, color; kf suck 0..1 (all fish stream into to: [x, y] and vanish)
  underwater full-frame sea: light from above, sun shafts, drifting specks   surface (y of the surface or null), floor (y of the sand or null), deep (colour)
  boat      small fishing boat bobbing on a wave line, length s   color, facing
  hud       technical UI badge like '[ 38 CM ] THROAT' that types itself in   value, label, color
  wetphone  smartphone, height s    angle, color; kf wet (drops), tap (held port-down over a palm, drops fall out), alert (water-drop
            warning on screen), damage (rice grains jammed in the port + red glow), dry (airflow lines)
  ricebowl  bowl of uncooked rice, width s, (x, y) = rim centre   front (bool: only the bowl front, to overlay a sunk phone); kf jump (grains hop to `to`)
  hairdryer hair dryer, length s     facing, color; kf blow (hot air waves)
  timer     stopwatch, radius s/2    color, turns, label; kf run 0..1 (hand sweeps, filled wedge)
  splash    water surface band from y down with a splash crown at x   color; kf splash 0..1
  glove     boxing glove side view, length s   facing, color, angle; kf punch 0..1 (thrusts forward, speed lines), hit 0..1 (impact star)
  ring      boxing ring from y (canvas line) down: dark arena, spotlights, camera flashes, ropes, posts   color
  topskull  head seen from above, radius s/2: scalp, nose (front up), skull, fluid, brain   deg; kf turn 0..1 (head rotates), lag 0..1
            (the brain's rotation; let it trail turn, the gap glows red = strain)
  draw      self-drawing annotation (arrow / circle / underline / path) that draws on over `dur` s, line boils a little
            kind, pts [[x, y], ...] in frame fractions (arrow: from -> to; circle: centre + [rx, ry]), color, width (fraction of W), dur
  (added for 'How hard can a human punch?', 2026-12-13)
  mallet    padded wooden mallet, handle end at (x, y), length s   angle, arc, facing, pad (colour); kf swing 0..1, hit 0..1 (impact star)
  pendulum  padded target hanging from two ropes (ballistic pendulum), (x, y) = target at rest, s = rope length   color, amp; kf swing 0..1, meter 0..1
  dummy     crash-test dummy head + neck side view, height s   facing; kf hit 0..1 (snaps back, breakable face cracks, sensors blink), spin 0..1
  mantis    peacock mantis shrimp side view, length s   facing, shell (bool); kf strike 0..1 (club snaps out), cav 0..1 (bubbles + collapse flash), crack 0..1
"""
import math
import cairo
import numpy as np

ITEMS = {'humpback', 'spermwhale', 'diver', 'fishschool', 'underwater', 'boat', 'hud', 'fridge', 'airliner', 'cabin', 'plugdoor', 'elephant', 'altimeter', 'pressbox', 'draw', 'wetphone', 'ricebowl', 'hairdryer', 'timer', 'splash', 'glove', 'ring', 'topskull', 'mallet', 'pendulum', 'dummy', 'mantis'}
FULLFRAME = {'cabin', 'underwater'}


def _R():
    import render
    return render


def draw(cr, it, t, x, y, s, W, H, kfv, t_in):
    R = _R(); k = it['type']; tt = t
    ink = lambda w, a=1.0: R.ink_stroke(cr, w, a)
    col = lambda c, a=1.0: cr.set_source_rgba(*R.hexc(c, a))
    lw = max(1.5, s * 0.012)
    L = s

    def ellipse(cx, cy, rx, ry):
        cr.save(); cr.translate(cx, cy); cr.scale(max(0.01, rx), max(0.01, ry)); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()

    def arrow(x0, y0, x1, y1, w, c='#ff4d6d', a=1.0, head=2.6):
        ang = math.atan2(y1 - y0, x1 - x0); hl = w * head
        bx, by = x1 - math.cos(ang) * hl, y1 - math.sin(ang) * hl
        cr.new_path(); cr.move_to(x0, y0); cr.line_to(bx, by); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_source_rgba(*R.INK, a); cr.set_line_width(w * 1.6); cr.stroke_preserve(); col(c, a); cr.set_line_width(w); cr.stroke()
        cr.new_path(); cr.move_to(x1, y1)
        for sgn in (1, -1): cr.line_to(bx + math.cos(ang + sgn * math.pi / 2) * hl * 0.6, by + math.sin(ang + sgn * math.pi / 2) * hl * 0.6)
        cr.close_path(); col(c, a); cr.fill_preserve(); cr.set_source_rgba(*R.INK, a); cr.set_line_width(w * 0.35); cr.stroke()

    cr.save()
    if k == 'airliner':
        face = it.get('facing', 1); bump = R.clamp(kfv('bump', 0.0)); trail = R.clamp(kfv('trail', 0.0)); door = R.clamp(kfv('door', 0.0))
        bob = math.sin(tt * 1.6) * L * 0.006 + bump * (math.sin(tt * 13) * L * 0.012 + math.sin(tt * 7.3) * L * 0.008)
        cr.translate(x, y + bob); cr.scale(face, 1); cr.rotate(math.radians(it.get('tilt', -3)) + bump * math.sin(tt * 9) * 0.02)
        if trail > 0.01:   # contrails behind the engines
            for (ty_, w_) in ((L * 0.05, L * 0.018), (L * 0.11, L * 0.014)):
                g = cairo.LinearGradient(-L * 0.2, 0, -L * 0.2 - L * 1.4 * trail, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.85); g.add_color_stop_rgba(1, 1, 1, 1, 0)
                cr.new_path(); cr.move_to(-L * 0.18, ty_)
                for j in range(1, 25):
                    xx = -L * 0.18 - L * 1.4 * trail * j / 24; cr.line_to(xx, ty_ + math.sin(j * 0.8 + tt * 2) * w_ * 0.4 * j / 24)
                cr.set_source(g); cr.set_line_width(w_ * 2); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        # far wing
        cr.new_path(); cr.move_to(-L * 0.02, -L * 0.02); cr.line_to(-L * 0.18, -L * 0.13); cr.line_to(-L * 0.24, -L * 0.13); cr.line_to(-L * 0.12, -L * 0.02); cr.close_path(); col('#adb5bd'); cr.fill_preserve(); ink(lw)
        # tail fin + stabiliser
        cr.new_path(); cr.move_to(-L * 0.36, -L * 0.03); cr.line_to(-L * 0.47, -L * 0.2); cr.line_to(-L * 0.42, -L * 0.2); cr.line_to(-L * 0.28, -L * 0.04); cr.close_path(); col(it.get('livery', '#3a86ff')); cr.fill_preserve(); ink(lw * 1.2)
        cr.new_path(); cr.move_to(-L * 0.38, L * 0.0); cr.line_to(-L * 0.48, -L * 0.02); cr.line_to(-L * 0.46, L * 0.015); cr.line_to(-L * 0.36, L * 0.02); cr.close_path(); col('#dee2e6'); cr.fill_preserve(); ink(lw)
        # fuselage
        cr.new_path(); cr.move_to(-L * 0.46, -L * 0.035)
        cr.curve_to(-L * 0.2, -L * 0.06, L * 0.25, -L * 0.065, L * 0.4, -L * 0.055)
        cr.curve_to(L * 0.5, -L * 0.05, L * 0.52, L * 0.0, L * 0.5, L * 0.025)
        cr.curve_to(L * 0.47, L * 0.06, L * 0.3, L * 0.065, -L * 0.2, L * 0.06)
        cr.curve_to(-L * 0.35, L * 0.058, -L * 0.45, L * 0.02, -L * 0.46, -L * 0.035); cr.close_path()
        g = cairo.LinearGradient(0, -L * 0.065, 0, L * 0.065); g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(1, 0.82, 0.85, 0.9, 1)
        cr.set_source(g); cr.fill_preserve(); ink(lw * 1.5)
        cr.new_path(); cr.move_to(-L * 0.44, L * 0.012); cr.curve_to(-L * 0.1, L * 0.02, L * 0.3, L * 0.022, L * 0.49, L * 0.01); cr.set_source_rgba(*R.hexc(it.get('livery', '#3a86ff'))); cr.set_line_width(L * 0.012); cr.stroke()
        for j in range(22):   # windows
            wx = -L * 0.3 + j * L * 0.031; cr.new_path(); ellipse(wx, -L * 0.022, L * 0.008, L * 0.011); col('#1d3557'); cr.fill()
        cr.new_path(); cr.move_to(L * 0.43, -L * 0.035); cr.line_to(L * 0.48, -L * 0.03); cr.line_to(L * 0.485, -L * 0.012); cr.line_to(L * 0.435, -L * 0.015); cr.close_path(); col('#1d3557'); cr.fill()
        dx_ = L * 0.36   # front door
        R.round_rect(cr, dx_ - L * 0.017, -L * 0.045, L * 0.034, L * 0.07, L * 0.008); cr.set_source_rgba(*R.INK, 0.7); cr.set_line_width(lw * 0.8); cr.stroke()
        if door > 0.01:
            gl = 0.5 + 0.5 * math.sin(tt * 8)
            R.round_rect(cr, dx_ - L * 0.017, -L * 0.045, L * 0.034, L * 0.07, L * 0.008); col('#ffbe0b', door * (0.5 + 0.4 * gl)); cr.fill_preserve(); cr.set_source_rgba(1, 0.75, 0, door); cr.set_line_width(lw * 2); cr.stroke()
        # near wing + engine
        cr.new_path(); cr.move_to(L * 0.05, L * 0.03); cr.line_to(-L * 0.16, L * 0.2); cr.line_to(-L * 0.22, L * 0.2); cr.line_to(-L * 0.08, L * 0.035); cr.close_path(); col('#ced4da'); cr.fill_preserve(); ink(lw * 1.2)
        R.round_rect(cr, -L * 0.1, L * 0.065, L * 0.12, L * 0.05, L * 0.022); col('#e9ecef'); cr.fill_preserve(); ink(lw * 1.2)
        cr.new_path(); ellipse(L * 0.02, L * 0.09, L * 0.008, L * 0.022); col('#495057'); cr.fill()

    elif k == 'underwater':
        top = it.get('top', '#48cae4'); deep = it.get('deep', '#03045e')
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, *R.hexc(top)); g.add_color_stop_rgba(1, *R.hexc(deep))
        cr.rectangle(-W, -H, W * 3, H * 3); cr.set_source(g); cr.fill()
        sy = it.get('surface'); fy = it.get('floor')
        for j in range(6):   # sun shafts swaying from the surface
            x0 = W * (0.1 + j * 0.17) + math.sin(tt * 0.5 + j) * W * 0.04; w0 = W * (0.04 + 0.02 * (j % 3))
            cr.new_path(); cr.move_to(x0 - w0, (sy or 0) * H); cr.line_to(x0 + w0, (sy or 0) * H); cr.line_to(x0 + w0 * 3 + W * 0.15, H); cr.line_to(x0 - w0 + W * 0.15, H); cr.close_path()
            gg = cairo.LinearGradient(0, (sy or 0) * H, 0, H); gg.add_color_stop_rgba(0, 1, 1, 1, 0.22 + 0.06 * math.sin(tt * 1.3 + j)); gg.add_color_stop_rgba(1, 1, 1, 1, 0)
            cr.set_source(gg); cr.fill()
        if sy is not None:
            cr.new_path(); cr.move_to(-W * 0.2, sy * H)
            for j in range(41): cr.line_to(-W * 0.2 + j * W * 1.4 / 40, sy * H + math.sin(j * 0.9 + tt * 2.2) * H * 0.006)
            cr.line_to(W * 1.2, -H); cr.line_to(-W * 0.2, -H); cr.close_path(); col(it.get('sky', '#bde0fe')); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(W * 0.006); cr.stroke()
        if fy is not None:
            cr.new_path(); cr.move_to(-W * 0.2, fy * H)
            for j in range(21): cr.line_to(-W * 0.2 + j * W * 1.4 / 20, fy * H + math.sin(j * 1.7) * H * 0.012)
            cr.line_to(W * 1.2, H * 2); cr.line_to(-W * 0.2, H * 2); cr.close_path(); col('#e9c46a'); cr.fill_preserve(); ink(lw)
            for j in range(5):   # seaweed
                bx = W * (0.08 + j * 0.21); cr.new_path(); cr.move_to(bx, fy * H)
                for q in range(1, 9): cr.line_to(bx + math.sin(tt * 1.5 + q * 0.6 + j) * W * 0.015 * q / 4, fy * H - q * H * 0.02)
                cr.set_source_rgba(*R.hexc('#2d6a4f')); cr.set_line_width(W * 0.012); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        rs = np.random.RandomState(4)
        for j in range(40):   # drifting specks
            px = (rs.rand() * W + tt * W * 0.01 * (0.5 + rs.rand())) % W; py = (rs.rand() * H - tt * H * 0.006 * (0.5 + rs.rand())) % H
            cr.new_path(); cr.arc(px, py, W * 0.002 * (1 + rs.rand() * 2), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()

    elif k == 'humpback':
        face = it.get('facing', 1); gp = R.clamp(kfv('gulp', 0.0)); sw_ = R.clamp(kfv('swim', 1.0))
        cr.translate(x, y + math.sin(tt * 1.1) * L * 0.01); cr.scale(face, 1); cr.rotate(math.radians(it.get('tilt', 0)) + math.sin(tt * 0.9) * 0.02)
        dark, light = it.get('color', '#34495e'), '#e9ecef'
        jaw = 0.55 * R.smooth(min(1, gp * 1.6)) * (1 - R.smooth(max(0, (gp - 0.75) / 0.25)))   # opens, then snaps shut at the end
        bulge = L * 0.16 * R.smooth(max(0, (gp - 0.2) / 0.5))
        fl = math.sin(tt * 2.4) * 0.35 * sw_
        cr.save(); cr.translate(-L * 0.46, -L * 0.01); cr.rotate(fl)   # flukes
        cr.new_path(); cr.move_to(0, 0); cr.curve_to(-L * 0.05, -L * 0.02, -L * 0.1, -L * 0.1, -L * 0.13, -L * 0.13); cr.curve_to(-L * 0.08, -L * 0.07, -L * 0.07, -L * 0.03, -L * 0.04, 0)
        cr.curve_to(-L * 0.07, L * 0.03, -L * 0.08, L * 0.07, -L * 0.13, L * 0.13); cr.curve_to(-L * 0.1, L * 0.1, -L * 0.05, L * 0.02, 0, 0); cr.close_path()
        col(dark); cr.fill_preserve(); ink(lw * 1.3); cr.restore()
        hx, hy = L * 0.18, L * 0.035   # jaw hinge
        if jaw > 0.02:   # mouth inside + water rushing in
            cr.new_path(); cr.move_to(hx, hy); cr.line_to(L * 0.52, -L * 0.01); cr.line_to(hx + math.cos(jaw) * L * 0.34, hy + math.sin(jaw) * L * 0.34); cr.close_path()
            col('#9d0208'); cr.fill_preserve(); ink(lw * 1.2)
            for j in range(7):   # baleen comb
                bx = L * (0.22 + j * 0.04); cr.new_path(); cr.move_to(bx, -L * 0.0 + (bx - hx) * -0.1); cr.line_to(bx, L * 0.04); cr.set_source_rgba(0.95, 0.85, 0.6, 1); cr.set_line_width(lw); cr.stroke()
            for j in range(10):
                ph = (tt * 1.8 + j / 10) % 1; wx = L * (0.62 - ph * 0.4); wy = hy + math.sin(jaw * 0.5) * L * 0.15 * (0.2 + 0.8 * (j % 3) / 2)
                cr.new_path(); cr.arc(wx, wy, L * 0.012, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.7 * (1 - ph)); cr.fill()
        # lower jaw + throat pleats (rotates open, balloons out)
        cr.save(); cr.translate(hx, hy); cr.rotate(jaw)
        cr.new_path(); cr.move_to(0, 0); cr.line_to(L * 0.33, -L * 0.035); cr.curve_to(L * 0.3, L * 0.03, L * 0.15, L * 0.08 + bulge * 0.6, -L * 0.05, L * 0.08 + bulge)
        cr.curve_to(-L * 0.2, L * 0.08 + bulge * 0.7, -L * 0.3, L * 0.05, -L * 0.32, L * 0.0); cr.close_path()
        col(light); cr.fill_preserve(); ink(lw * 1.4)
        for j in range(6):   # pleats
            yy = L * 0.02 + j * (L * 0.013 + bulge * 0.12)
            cr.new_path(); cr.move_to(-L * 0.26, yy * 0.6); cr.curve_to(-L * 0.05, yy + bulge * 0.3, L * 0.15, yy * 0.8, L * 0.28, -L * 0.01 + j * L * 0.006)
            cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(lw * 0.8); cr.stroke()
        cr.restore()
        # upper body
        cr.new_path(); cr.move_to(-L * 0.46, -L * 0.01); cr.curve_to(-L * 0.3, -L * 0.06, -L * 0.1, -L * 0.13, L * 0.12, -L * 0.11)
        cr.curve_to(L * 0.32, -L * 0.09, L * 0.48, -L * 0.06, L * 0.53, -L * 0.012); cr.line_to(hx, hy)
        cr.curve_to(-L * 0.05, L * 0.06, -L * 0.3, L * 0.04, -L * 0.46, L * 0.015); cr.close_path()
        col(dark); cr.fill_preserve(); ink(lw * 1.5)
        for j in range(5):   # knobs (tubercles) on the head
            cr.new_path(); cr.arc(L * (0.28 + j * 0.045), -L * (0.085 - j * 0.012), L * 0.008, 0, 2 * math.pi); col(R.hexc(dark) and '#2c3e50'); cr.fill()
        cr.new_path(); cr.move_to(-L * 0.18, -L * 0.1); cr.line_to(-L * 0.22, -L * 0.14); cr.line_to(-L * 0.25, -L * 0.095); cr.close_path(); col(dark); cr.fill_preserve(); ink(lw)   # dorsal fin
        blink = 1 if (tt % 4.1) > 0.15 else 0.2
        cr.new_path(); ellipse(L * 0.17, -L * 0.005, L * 0.012, L * 0.012 * blink); col('#1b1712'); cr.fill()
        cr.save(); cr.translate(L * 0.08, L * 0.05); cr.rotate(0.5 + math.sin(tt * 1.3) * 0.12)   # long white pectoral fin
        cr.new_path(); cr.move_to(0, 0); cr.curve_to(L * 0.03, L * 0.08, L * 0.02, L * 0.2, -L * 0.02, L * 0.26); cr.curve_to(-L * 0.05, L * 0.18, -L * 0.05, L * 0.06, 0, 0); cr.close_path()
        col(light); cr.fill_preserve(); ink(lw * 1.2); cr.restore()

    elif k == 'spermwhale':
        face = it.get('facing', 1); sw_ = R.clamp(kfv('swim', 1.0)); gp = R.clamp(kfv('gulp', 0.0)); c = it.get('color', '#5c677d')
        cr.translate(x, y + math.sin(tt * 1.0) * L * 0.01); cr.scale(face, 1)
        cr.save(); cr.translate(-L * 0.47, 0); cr.rotate(math.sin(tt * 2.2) * 0.3 * sw_)
        cr.new_path(); cr.move_to(0, 0); cr.line_to(-L * 0.12, -L * 0.1); cr.line_to(-L * 0.06, 0); cr.line_to(-L * 0.12, L * 0.1); cr.close_path(); col(c); cr.fill_preserve(); ink(lw * 1.3); cr.restore()
        jaw = 0.4 * gp
        cr.save(); cr.translate(L * 0.05, L * 0.07); cr.rotate(jaw)   # long narrow lower jaw with teeth
        cr.new_path(); cr.move_to(0, 0); cr.line_to(L * 0.38, -L * 0.01); cr.line_to(L * 0.38, L * 0.025); cr.line_to(0, L * 0.04); cr.close_path(); col('#e9ecef'); cr.fill_preserve(); ink(lw * 1.2)
        for j in range(9):
            tx_ = L * (0.08 + j * 0.034); cr.new_path(); cr.move_to(tx_, -L * 0.005); cr.line_to(tx_ + L * 0.008, -L * 0.03); cr.line_to(tx_ + L * 0.016, -L * 0.005); cr.close_path(); col('#fffcf2'); cr.fill_preserve(); ink(lw * 0.6)
        cr.restore()
        cr.new_path(); cr.move_to(-L * 0.47, 0); cr.curve_to(-L * 0.3, -L * 0.06, -L * 0.15, -L * 0.1, L * 0.0, -L * 0.11)
        cr.line_to(L * 0.38, -L * 0.11); cr.curve_to(L * 0.46, -L * 0.11, L * 0.46, L * 0.06, L * 0.4, L * 0.07); cr.line_to(L * 0.05, L * 0.07)
        cr.curve_to(-L * 0.15, L * 0.08, -L * 0.3, L * 0.05, -L * 0.47, L * 0.01); cr.close_path(); col(c); cr.fill_preserve(); ink(lw * 1.5)
        for j in range(4):   # wrinkles
            cr.new_path(); cr.move_to(-L * (0.05 + j * 0.08), -L * 0.08); cr.curve_to(-L * (0.03 + j * 0.08), -L * 0.02, -L * (0.06 + j * 0.08), L * 0.02, -L * (0.04 + j * 0.08), L * 0.05)
            cr.set_source_rgba(*R.INK, 0.3); cr.set_line_width(lw); cr.stroke()
        blink = 1 if (tt % 3.9) > 0.15 else 0.2
        cr.new_path(); ellipse(L * 0.05, L * 0.03, L * 0.01, L * 0.01 * blink); col('#1b1712'); cr.fill()

    elif k == 'diver':
        face = it.get('facing', 1); sw_ = R.clamp(kfv('swim', 1.0)); pn = R.clamp(kfv('panic', 0.0))
        cr.translate(x, y + math.sin(tt * 2) * L * 0.02); cr.scale(face, 1); cr.rotate(math.radians(it.get('angle', 0)) + pn * math.sin(tt * 14) * 0.08)
        kick = math.sin(tt * (5 + 8 * pn)) * 0.35 * max(sw_, pn)
        for q, ph in ((-1, 0), (1, math.pi)):   # legs + fins
            cr.save(); cr.translate(-L * 0.2, L * 0.02 * q); cr.rotate(math.pi + kick * math.cos(ph))
            R.round_rect(cr, 0, -L * 0.035, L * 0.28, L * 0.07, L * 0.03); col('#1b1712'); cr.fill_preserve(); ink(lw)
            cr.new_path(); cr.move_to(L * 0.26, -L * 0.04); cr.line_to(L * 0.42, -L * 0.08); cr.line_to(L * 0.42, L * 0.06); cr.line_to(L * 0.26, L * 0.04); cr.close_path(); col('#ffbe0b'); cr.fill_preserve(); ink(lw)
            cr.restore()
        R.round_rect(cr, -L * 0.18, -L * 0.17, L * 0.3, L * 0.09, L * 0.04); col('#adb5bd'); cr.fill_preserve(); ink(lw * 1.2)   # tank
        R.round_rect(cr, -L * 0.22, -L * 0.08, L * 0.42, L * 0.16, L * 0.07); col('#1b1712'); cr.fill_preserve(); ink(lw * 1.2)   # body
        cr.new_path(); cr.move_to(-L * 0.18, -L * 0.03); cr.line_to(L * 0.16, -L * 0.03); cr.set_source_rgba(*R.hexc('#3a86ff')); cr.set_line_width(L * 0.02); cr.stroke()
        for q in (-1, 1):   # arms (flail when panicking)
            a = 0.3 + q * 0.2 + pn * math.sin(tt * 16 + q) * 0.9
            cr.save(); cr.translate(L * 0.12, 0); cr.rotate(a); R.round_rect(cr, 0, -L * 0.025, L * 0.2, L * 0.05, L * 0.025); col('#1b1712'); cr.fill_preserve(); ink(lw); cr.restore()
        cr.new_path(); cr.arc(L * 0.28, -L * 0.01, L * 0.085, 0, 2 * math.pi); col('#f4a261'); cr.fill_preserve(); ink(lw * 1.2)   # head
        R.round_rect(cr, L * 0.27, -L * 0.07, L * 0.12, L * 0.075, L * 0.025); col('#8ecae6', 0.9); cr.fill_preserve(); col('#ffbe0b'); cr.set_line_width(lw * 1.6); cr.stroke()   # mask
        er = L * (0.012 + 0.01 * pn); cr.new_path(); cr.arc(L * 0.34, -L * 0.035, er, 0, 2 * math.pi); col('#1b1712'); cr.fill()
        for j in range(4):   # bubbles from the regulator
            ph = (tt * (0.8 + 1.5 * pn) + j / 4) % 1; cr.new_path(); cr.arc(L * (0.38 + math.sin(j * 2 + tt * 3) * 0.02), -L * (0.05 + ph * 0.5), L * (0.015 + 0.01 * j % 2), 0, 2 * math.pi)
            cr.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); cr.set_line_width(lw * 0.8); cr.stroke()

    elif k == 'fishschool':
        n = it.get('n', 26); sk = R.clamp(kfv('suck', 0.0)); to = it.get('to', [0.8, 0.5]); c = it.get('color', '#ffd166')
        rs = np.random.RandomState(7)
        for j in range(n):
            a = rs.rand() * 2 * math.pi + tt * (0.6 + rs.rand() * 0.3); r = L * (0.3 + 0.7 * rs.rand())
            fx, fy = x + math.cos(a) * r, y + math.sin(a) * r * 0.55
            d = R.clamp(sk * 1.4 - rs.rand() * 0.4)   # each fish gets pulled in a bit after the one before
            fx, fy = fx + (to[0] * W - fx) * d * d, fy + (to[1] * H - fy) * d * d
            if d >= 0.98: continue
            ang = (a + math.pi / 2) if d < 0.2 else math.atan2(to[1] * H - fy, to[0] * W - fx)
            sz = L * 0.07 * (1 - d * 0.6)
            cr.save(); cr.translate(fx, fy); cr.rotate(ang)
            cr.new_path(); ellipse(0, 0, sz, sz * 0.45); col(c); cr.fill_preserve(); ink(lw * 0.7)
            cr.new_path(); cr.move_to(-sz * 0.9, 0); cr.line_to(-sz * 1.5, -sz * 0.45); cr.line_to(-sz * 1.5, sz * 0.45); cr.close_path(); col(c); cr.fill_preserve(); ink(lw * 0.7)
            cr.new_path(); cr.arc(sz * 0.5, -sz * 0.1, sz * 0.12, 0, 2 * math.pi); col('#1b1712'); cr.fill(); cr.restore()

    elif k == 'boat':
        face = it.get('facing', 1); bob = math.sin(tt * 1.6) * L * 0.03; rock = math.sin(tt * 1.2) * 0.04
        cr.translate(x, y + bob); cr.rotate(rock); cr.scale(face, 1)
        R.round_rect(cr, -L * 0.1, -L * 0.3, L * 0.26, L * 0.22, L * 0.03); col('#f8f9fa'); cr.fill_preserve(); ink(lw * 1.3)   # cabin
        cr.new_path(); cr.rectangle(-L * 0.04, -L * 0.25, L * 0.14, L * 0.08); col('#8ecae6'); cr.fill_preserve(); ink(lw)
        cr.new_path(); cr.move_to(-L * 0.5, -L * 0.1); cr.line_to(L * 0.5, -L * 0.14); cr.line_to(L * 0.38, L * 0.08); cr.line_to(-L * 0.42, L * 0.08); cr.close_path()
        col(it.get('color', '#e63946')); cr.fill_preserve(); ink(lw * 1.5)
        cr.new_path(); cr.move_to(-L * 0.47, -L * 0.04); cr.line_to(L * 0.46, -L * 0.07); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(lw * 1.5); cr.stroke()
        cr.new_path(); cr.move_to(-L * 0.3, -L * 0.1); cr.line_to(-L * 0.3, -L * 0.45); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.4); cr.stroke()

    elif k == 'hud':
        u = R.clamp((t - t_in) / 0.45); val = it.get('value', ''); lab = it.get('label', ''); c = it.get('color', '#ffbe0b')
        txt = '[ ' + val + ' ]'; size = it.get('size', 0.06) * W
        R.set_font(cr, size); w1 = cr.text_extents(txt).x_advance; R.set_font(cr, size * 0.62); w2 = cr.text_extents(lab).x_advance if lab else 0
        bw = (w1 + w2 + size * (1.4 if lab else 0.9)) * (0.3 + 0.7 * min(1, u * 2)); bh = size * 1.5
        cr.translate(x, y)
        R.round_rect(cr, -bw / 2, -bh / 2, bw, bh, size * 0.25); cr.set_source_rgba(0.04, 0.07, 0.15, 0.82); cr.fill_preserve()
        col(c); cr.set_line_width(size * 0.07); cr.stroke()
        n1 = int(len(txt) * R.clamp(u * 1.6)); x0 = -bw / 2 + size * 0.45
        R.set_font(cr, size); cr.move_to(x0, size * 0.35); cr.text_path(txt[:n1]); col(c); cr.fill()
        if lab and u > 0.5:
            n2 = int(len(lab) * R.clamp((u - 0.5) * 2.2)); R.set_font(cr, size * 0.62); cr.move_to(x0 + w1 + size * 0.45, size * 0.3); cr.text_path(lab[:n2]); cr.set_source_rgba(1, 1, 1, 0.95); cr.fill()
        if (tt * 2) % 1 < 0.5 and u < 1: cr.new_path(); cr.rectangle(x0 + w1 * u, -size * 0.45, size * 0.08, size * 0.85); col(c); cr.fill()

    elif k == 'fridge':
        op = R.clamp(kfv('open', 0.0)); c = it.get('color', '#e9ecef'); fw, fh = L * 0.5, L
        cr.translate(x, y)
        R.round_rect(cr, -fw / 2, -fh / 2, fw, fh, L * 0.04); col('#dee2e6'); cr.fill_preserve(); ink(lw * 1.5)
        if op > 0.01:   # inside: light, shelves, a few foods, cold mist
            R.round_rect(cr, -fw / 2 + L * 0.02, -fh / 2 + L * 0.02, fw - L * 0.04, fh - L * 0.04, L * 0.03); col('#fff8d6'); cr.fill()
            for j in range(3):
                yy = -fh / 2 + fh * (0.3 + j * 0.22); cr.new_path(); cr.move_to(-fw / 2 + L * 0.03, yy); cr.line_to(fw / 2 - L * 0.03, yy); cr.set_source_rgba(*R.INK, 0.5); cr.set_line_width(lw); cr.stroke()
            for (fx, fy, fc) in ((-0.12, 0.25, '#ff4d6d'), (0.08, 0.27, '#06d6a0'), (-0.05, 0.48, '#ffbe0b'), (0.12, 0.69, '#3a86ff')):
                cr.new_path(); ellipse(fx * L, -fh / 2 + fy * fh, L * 0.05, L * 0.04); col(fc); cr.fill_preserve(); ink(lw * 0.8)
            for j in range(4):
                ph = (tt * 0.6 + j / 4) % 1; cr.new_path(); ellipse(-fw * 0.1 + j * fw * 0.1, fh * 0.3 + ph * fh * 0.25, L * (0.05 + ph * 0.06), L * 0.025); cr.set_source_rgba(1, 1, 1, 0.5 * (1 - ph) * op); cr.fill()
        ang = op * 1.35   # door hinged on the left edge, swings toward the viewer (drawn as a narrowing panel)
        dw = fw * math.cos(ang); cr.new_path(); cr.move_to(-fw / 2, -fh / 2); cr.line_to(-fw / 2 - dw * 0 + (fw if op < 0.01 else dw * (1 if ang < 1.57 else -1)) * (1 if op < 0.01 else -0.55), -fh / 2 - L * 0.03 * op)
        cr.new_path()
        px = -fw / 2 - fw * 0.55 * math.sin(ang) * 1.0; pw = fw * math.cos(ang) if op > 0.01 else fw
        if op < 0.01: R.round_rect(cr, -fw / 2, -fh / 2, fw, fh, L * 0.04)
        else:
            cr.move_to(-fw / 2, -fh / 2); cr.line_to(-fw / 2 - fw * 0.6 * math.sin(ang), -fh / 2 - L * 0.04 * math.sin(ang)); cr.line_to(-fw / 2 - fw * 0.6 * math.sin(ang), fh / 2 + L * 0.04 * math.sin(ang)); cr.line_to(-fw / 2, fh / 2); cr.close_path()
        col(c); cr.fill_preserve(); ink(lw * 1.5)
        if op < 0.01:
            cr.new_path(); cr.move_to(-fw / 2, -fh * 0.15); cr.line_to(fw / 2, -fh * 0.15); cr.set_source_rgba(*R.INK, 0.7); cr.set_line_width(lw); cr.stroke()
            R.round_rect(cr, fw / 2 - L * 0.07, -fh * 0.1, L * 0.025, fh * 0.25, L * 0.01); col('#adb5bd'); cr.fill_preserve(); ink(lw)

    elif k == 'cabin':
        dim = R.clamp(kfv('dim', 0.0)); sh = R.clamp(kfv('shake', 0.0))
        cr.translate(math.sin(tt * 23) * W * 0.004 * sh, math.cos(tt * 19) * H * 0.003 * sh)
        vx, vy = W * 0.5, H * 0.42
        wall = it.get('wall', '#e9e3d6')
        cr.rectangle(-W * 0.2, -H * 0.2, W * 1.4, H * 1.4); col(wall); cr.fill()
        # ceiling and floor planes
        cr.new_path(); cr.move_to(-W * 0.2, -H * 0.2); cr.line_to(W * 1.2, -H * 0.2); cr.line_to(vx + W * 0.08, vy - H * 0.06); cr.line_to(vx - W * 0.08, vy - H * 0.06); cr.close_path(); col('#f8f9fa'); cr.fill()
        cr.new_path(); cr.move_to(-W * 0.2, H * 1.2); cr.line_to(W * 1.2, H * 1.2); cr.line_to(vx + W * 0.08, vy + H * 0.08); cr.line_to(vx - W * 0.08, vy + H * 0.08); cr.close_path(); col('#5c677d'); cr.fill()
        cr.new_path(); cr.move_to(vx - W * 0.16, H * 1.2); cr.line_to(vx + W * 0.16, H * 1.2); cr.line_to(vx + W * 0.012, vy + H * 0.08); cr.line_to(vx - W * 0.012, vy + H * 0.08); cr.close_path(); col(it.get('carpet', '#3a5a9b')); cr.fill()
        for j in range(8):   # light strip running down the ceiling
            u = ((j + (tt * 0.0)) / 8.0); z = 1 / (0.35 + u * 2.2)
            cr.new_path(); ellipse(vx, vy - H * 0.06 - (H * 0.62) * (z - 0.31) * 0.5, W * 0.04 * z, H * 0.006 * z); col('#fff8d6', 0.9 * (1 - dim * 0.7)); cr.fill()
        rows = it.get('rows', 7)
        for side in (-1, 1):
            for r_ in range(rows, -1, -1):   # far rows first
                u = r_ / rows; z = 1 / (0.45 + u * 2.6)
                cx = vx + side * W * 0.27 * z * 1.25; cy = vy + H * 0.2 * z * 1.25
                sw, sh_ = W * 0.24 * z, H * 0.2 * z
                # window
                wx = vx + side * W * 0.56 * z * 1.25; wy = vy - H * 0.05 * z * 1.25
                cr.new_path(); ellipse(wx, wy, W * 0.022 * z, H * 0.028 * z); col('#8ecae6'); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.6); cr.set_line_width(max(1, lw * z)); cr.stroke()
                cr.new_path(); ellipse(wx - W * 0.006 * z, wy - H * 0.01 * z, W * 0.006 * z, H * 0.008 * z); cr.set_source_rgba(1, 1, 1, 0.8); cr.fill()
                # overhead bin
                R.round_rect(cr, cx - sw * 0.75 + side * sw * 0.15, vy - H * 0.27 * z * 1.25, sw * 1.5, H * 0.09 * z, sw * 0.08); col('#f1f3f5'); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.55); cr.set_line_width(max(1, lw * z)); cr.stroke()
                # seat back with headrest cover
                R.round_rect(cr, cx - sw / 2, cy - sh_, sw, sh_ * 1.3, sw * 0.18); col(it.get('seat', '#2b4c7e')); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.9); cr.set_line_width(max(1, lw * 1.2 * z)); cr.stroke()
                R.round_rect(cr, cx - sw * 0.38, cy - sh_ * 0.96, sw * 0.76, sh_ * 0.28, sw * 0.08); col('#f8f9fa'); cr.fill()
        if dim > 0.01: cr.rectangle(-W, -H, W * 3, H * 3); cr.set_source_rgba(0.02, 0.03, 0.1, dim * 0.5); cr.fill()

    elif k == 'plugdoor':
        push = R.clamp(kfv('push', 0.0)); pull = R.clamp(kfv('pull', 0.0)); op = R.clamp(kfv('open', 0.0)); eq = R.clamp(kfv('equal', 0.0))
        cr.translate(x, y); hh = L * 0.9; wall = L * 0.16
        # inside (left) warm, outside (right) deep blue
        cr.rectangle(-W * 1.5, -H * 1.5, W * 1.5, H * 3); col('#ffe8cc'); cr.fill()
        cr.rectangle(0, -H * 1.5, W * 1.5, H * 3); col('#0b2545'); cr.fill()
        rs = np.random.RandomState(5)
        for j in range(260):   # air molecules: crowded inside, few outside (until 'equal')
            px = (-rs.rand() * W * 0.75) if j < 180 else (rs.rand() * W * 0.75)
            if j >= 180 and rs.rand() > 0.3 + 0.7 * eq: continue
            py = (rs.rand() * 2 - 1) * H * 0.55
            jx = math.sin(tt * (3 + rs.rand() * 4) + j) * L * 0.02; jy = math.cos(tt * (3 + rs.rand() * 4) + j * 1.3) * L * 0.02
            if j < 180: jx += push * L * 0.05 * (0.5 + 0.5 * math.sin(tt * 6 + j))
            cr.new_path(); cr.arc(px + jx, py + jy, L * 0.012, 0, 2 * math.pi); col('#e85d04' if j < 180 else '#8ecae6', 0.85); cr.fill()
        # fuselage wall with door frame stops (narrow outside)
        for sgn in (-1, 1):
            cr.new_path(); cr.move_to(-wall / 2, sgn * H); cr.line_to(wall / 2, sgn * H); cr.line_to(wall / 2, sgn * L * 0.36); cr.line_to(-wall / 2, sgn * L * 0.45); cr.close_path()
            col('#adb5bd'); cr.fill_preserve(); ink(lw * 1.4)
        # the door: wider on the inside (left) than the outside (right) -> a wedge that pushes INTO the frame
        ang = 0.0; dx = 0.0
        if op > 0:   # ground: pull in, rotate, swing out
            dx = -L * 0.25 * R.smooth(min(1, op / 0.35)); ang = math.radians(-70) * R.smooth(max(0, (op - 0.35) / 0.4))
            dx += L * 0.55 * R.smooth(max(0, (op - 0.7) / 0.3))
        jit = pull * math.sin(tt * 40) * L * 0.003
        cr.save(); cr.translate(dx + jit, 0); cr.rotate(ang)
        cr.new_path(); cr.move_to(-wall / 2, -L * 0.45); cr.line_to(wall / 2, -L * 0.36); cr.line_to(wall / 2, L * 0.36); cr.line_to(-wall / 2, L * 0.45); cr.close_path()
        col('#e9ecef'); cr.fill_preserve(); ink(lw * 1.8)
        R.round_rect(cr, -wall / 2 - L * 0.05, -L * 0.04, L * 0.05, L * 0.08, L * 0.015); col('#ffbe0b'); cr.fill_preserve(); ink(lw)   # handle
        cr.restore()
        if push > 0.01:   # pressure arrows from the cabin, pulsing, pressing the door outward into the frame
            for j in range(5):
                yy = (-0.32 + j * 0.16) * L; ph = 0.5 + 0.5 * math.sin(tt * 5 + j)
                arrow(-L * 0.75, yy, -wall / 2 - L * 0.04 + ph * L * 0.02, yy, L * 0.03, '#ff4d6d', push)
        if pull > 0.01:   # a cartoon hand on the handle, tugging (inward = left)
            hx = -wall / 2 - L * 0.08 - pull * L * 0.04 + math.sin(tt * 30) * L * 0.01 * pull
            cr.new_path(); ellipse(hx, 0, L * 0.07, L * 0.055); col('#f4a261', pull); cr.fill_preserve(); ink(lw * 1.2, pull)
            R.round_rect(cr, hx - L * 0.5, -L * 0.04, L * 0.45, L * 0.08, L * 0.03); col('#3a86ff', pull); cr.fill_preserve(); ink(lw * 1.2, pull)
            for q in range(3):   # strain lines
                cr.new_path(); cr.move_to(hx - L * 0.1 - q * L * 0.05, -L * 0.12); cr.line_to(hx - L * 0.13 - q * L * 0.05, -L * 0.18); cr.set_source_rgba(*R.INK, pull); cr.set_line_width(lw); cr.stroke()

    elif k == 'elephant':
        wk = R.clamp(kfv('walk', 0.0)); tr = R.clamp(kfv('trunk', 0.0)); lift = R.clamp(kfv('lift', 0.0)); face = it.get('facing', 1); c = it.get('color', '#9aa5b1'); c2 = '#7b8794'
        cr.translate(x, y - lift * L * 0.25 + math.sin(tt * 6) * L * 0.005 * wk); cr.scale(face, 1)
        sw = math.sin(tt * 6) * 0.22 * wk; br = 1 + 0.012 * math.sin(tt * 1.8 + x)
        for j, lx in enumerate((-0.24, 0.14, -0.15, 0.22)):
            cr.save(); cr.translate(L * lx, L * 0.1); cr.rotate(sw * (1 if j % 2 else -1))
            R.round_rect(cr, -L * 0.07, 0, L * 0.14, L * 0.27, L * 0.05); col(c2 if j < 2 else c); cr.fill_preserve(); ink(lw * 1.2)
            cr.new_path(); ellipse(0, L * 0.26, L * 0.06, L * 0.015); col('#e9ecef'); cr.fill(); cr.restore()
        cr.save(); cr.scale(1, br); ellipse(0, 0, L * 0.36, L * 0.24); cr.restore(); col(c); cr.fill_preserve(); ink(lw * 1.5)
        cr.new_path(); cr.move_to(-L * 0.35, -L * 0.03); cr.curve_to(-L * 0.42, 0, -L * 0.42, L * 0.08, -L * 0.4, L * 0.12); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.2); cr.stroke()
        cr.save(); cr.translate(L * 0.3, -L * 0.1)
        cr.new_path(); ellipse(0, 0, L * 0.17, L * 0.16); col(c); cr.fill_preserve(); ink(lw * 1.4)
        ta = -1.9 * tr   # trunk curls up when trumpeting
        cr.new_path(); cr.move_to(L * 0.12, L * 0.02)
        ex, ey = L * 0.2 + math.cos(ta + 1.5) * L * 0.0, L * 0.28 + ta * L * 0.17
        cr.curve_to(L * 0.22, L * 0.1, L * 0.2 + math.sin(tt * 2) * L * 0.02, L * 0.2 + ta * L * 0.05, ex + L * 0.04 * tr, ey)
        cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.075); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke_preserve(); col(c); cr.set_line_width(L * 0.055); cr.stroke()
        flap = math.sin(tt * 3 + x) * 0.15
        cr.save(); cr.translate(-L * 0.06, -L * 0.02); cr.rotate(flap); cr.new_path(); ellipse(-L * 0.06, L * 0.02, L * 0.11, L * 0.14); col(c2); cr.fill_preserve(); ink(lw * 1.2); cr.restore()
        blink = 1 if (tt % 3.7) > 0.12 else 0.15
        cr.new_path(); ellipse(L * 0.07, -L * 0.04, L * 0.017, L * 0.02 * blink); col('#1b1712'); cr.fill()
        cr.new_path(); cr.move_to(L * 0.13, L * 0.05); cr.curve_to(L * 0.15, L * 0.1, L * 0.2, L * 0.1, L * 0.22, L * 0.08); cr.set_source_rgba(1, 1, 0.95, 1); cr.set_line_width(L * 0.022); cr.stroke()   # tusk
        if tr > 0.3:
            for q in range(3):
                ph = (tt * 1.6 + q / 3) % 1; cr.new_path(); cr.arc(ex + L * 0.04, ey, L * (0.05 + ph * 0.2), -0.9, 0.9); cr.set_source_rgba(*R.INK, (1 - ph) * tr); cr.set_line_width(lw); cr.stroke()
        cr.restore()

    elif k == 'altimeter':
        alt = R.clamp(kfv('alt', 0.0)); dg = R.clamp(kfv('danger', 0.0)); Rr = L * 0.5
        cr.translate(x, y)
        cr.new_path(); cr.arc(0, 0, Rr * 1.08, 0, 2 * math.pi); col('#343a40'); cr.fill_preserve(); ink(lw * 1.8)
        cr.new_path(); cr.arc(0, 0, Rr, 0, 2 * math.pi); col('#111827'); cr.fill()
        a0, a1 = math.radians(135), math.radians(405)
        if dg > 0.01:
            cr.new_path(); cr.arc(0, 0, Rr * 0.86, a0 + (a1 - a0) * 0.8, a1); cr.set_source_rgba(1, 0.2, 0.25, dg * (0.6 + 0.4 * math.sin(tt * 7))); cr.set_line_width(Rr * 0.1); cr.stroke()
        for j in range(41):
            a = a0 + (a1 - a0) * j / 40; r1 = Rr * (0.74 if j % 5 == 0 else 0.82)
            cr.new_path(); cr.move_to(math.cos(a) * r1, math.sin(a) * r1); cr.line_to(math.cos(a) * Rr * 0.9, math.sin(a) * Rr * 0.9); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(lw * (1.4 if j % 5 == 0 else 0.7)); cr.stroke()
        a = a0 + (a1 - a0) * alt + math.sin(tt * 3) * 0.01
        cr.new_path(); cr.move_to(-math.cos(a) * Rr * 0.12, -math.sin(a) * Rr * 0.12); cr.line_to(math.cos(a) * Rr * 0.8, math.sin(a) * Rr * 0.8); cr.set_source_rgba(1, 0.75, 0.04, 1); cr.set_line_width(Rr * 0.06); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        cr.new_path(); cr.arc(0, 0, Rr * 0.08, 0, 2 * math.pi); col('#e9ecef'); cr.fill()
        cr.new_path(); ellipse(-Rr * 0.35, -Rr * 0.45, Rr * 0.35, Rr * 0.16); cr.set_source_rgba(1, 1, 1, 0.08); cr.fill()

    elif k == 'pressbox':
        sq = R.clamp(kfv('squeeze', 0.0)); lk = R.clamp(kfv('leak', 0.0))
        cr.translate(x, y); w_, h_ = L, L * 0.42
        cr.rectangle(-W, -H, W * 3, H * 3); col('#0b2545'); cr.fill()
        rs = np.random.RandomState(9)
        for j in range(26):
            px, py = (rs.rand() * 2 - 1) * W * 0.6, (rs.rand() * 2 - 1) * H * 0.4
            cr.new_path(); cr.arc(px + math.sin(tt + j) * L * 0.02, py, L * 0.01, 0, 2 * math.pi); col('#8ecae6', 0.7); cr.fill()
        R.round_rect(cr, -w_ / 2, -h_ / 2, w_, h_, h_ * 0.5); col('#fff3e0'); cr.fill_preserve(); ink(lw * 2)
        for j in range(140):
            px, py = (rs.rand() * 2 - 1) * (w_ / 2 - L * 0.05), (rs.rand() * 2 - 1) * (h_ / 2 - L * 0.04)
            px += math.sin(tt * 5 + j) * L * 0.01; py += math.cos(tt * 4.4 + j * 1.7) * L * 0.01
            cr.new_path(); cr.arc(px, py, L * 0.008, 0, 2 * math.pi); col('#e85d04', 0.85); cr.fill()
        for j in range(10):   # outward pressure arrows all round the box
            a = j * 2 * math.pi / 10; ph = 0.5 + 0.5 * math.sin(tt * 4 + j)
            ex, ey = math.cos(a) * (w_ / 2 + L * 0.03), math.sin(a) * (h_ / 2 + L * 0.03)
            arrow(ex * 0.98, ey * 0.98, ex + math.cos(a) * L * (0.07 + 0.03 * ph) * (0.4 + sq), ey + math.sin(a) * L * (0.07 + 0.03 * ph) * (0.4 + sq), L * 0.014, '#ff4d6d', 0.5 + 0.5 * sq)

    elif k == 'draw':
        dur = it.get('dur', 0.45); u = R.clamp((t - t_in) / dur); g = 1 - (1 - u) ** 3
        c = it.get('color', '#ff4d6d'); w = it.get('width', 0.008) * W; kind = it.get('kind', 'arrow'); pts = it.get('pts', [[0.3, 0.5], [0.6, 0.5]])
        boil = lambda j: (math.sin(int(t * 12) * 1.7 + j * 2.3) * w * 0.25, math.cos(int(t * 12) * 1.3 + j * 1.9) * w * 0.25)   # line boil on twos
        cr.restore(); cr.save()   # annotations ignore the item's pop transform
        def stroke_path(path_pts):
            n = len(path_pts); m = max(2, int(n * g))
            cr.new_path(); cr.move_to(*path_pts[0])
            for j in range(1, m):
                bx, by = boil(j); cr.line_to(path_pts[j][0] + bx, path_pts[j][1] + by)
            cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
            cr.set_source_rgba(*R.INK, 1); cr.set_line_width(w * 1.7); cr.stroke_preserve(); col(c); cr.set_line_width(w); cr.stroke()
            return path_pts[m - 1], path_pts[max(0, m - 3)]
        if kind == 'circle':
            cx, cy = pts[0][0] * W, pts[0][1] * H; rx, ry = pts[1][0] * W, pts[1][1] * H
            P = [(cx + math.cos(-2.2 + a * 2 * math.pi * 1.08 / 60) * rx * (1 + 0.04 * math.sin(a * 0.3)), cy + math.sin(-2.2 + a * 2 * math.pi * 1.08 / 60) * ry) for a in range(61)]
            stroke_path(P)
        elif kind == 'underline':
            x0, y0 = pts[0][0] * W, pts[0][1] * H; x1 = pts[1][0] * W
            stroke_path([(x0 + (x1 - x0) * j / 30, y0 + math.sin(j * 0.5) * w * 0.4) for j in range(31)])
        else:   # arrow / path: curved line from first to last point, head drawn at the end
            P0 = [(p[0] * W, p[1] * H) for p in pts]
            if len(P0) == 2:
                (x0, y0), (x1, y1) = P0; mx, my = (x0 + x1) / 2 - (y1 - y0) * it.get('bend', 0.2), (y0 + y1) / 2 + (x1 - x0) * it.get('bend', 0.2)
                P = [((1 - q) ** 2 * x0 + 2 * (1 - q) * q * mx + q * q * x1, (1 - q) ** 2 * y0 + 2 * (1 - q) * q * my + q * q * y1) for q in [j / 40 for j in range(41)]]
            else: P = P0
            end, prev = stroke_path(P)
            if kind == 'arrow' and g > 0.15:
                ang = math.atan2(end[1] - prev[1], end[0] - prev[0]); hl = w * 3.2 * min(1, (g - 0.15) / 0.3)
                cr.new_path(); cr.move_to(end[0] - math.cos(ang - 0.5) * hl, end[1] - math.sin(ang - 0.5) * hl); cr.line_to(*end); cr.line_to(end[0] - math.cos(ang + 0.5) * hl, end[1] - math.sin(ang + 0.5) * hl)
                cr.set_source_rgba(*R.INK, 1); cr.set_line_width(w * 1.7); cr.stroke_preserve(); col(c); cr.set_line_width(w); cr.stroke()
    elif k == 'wetphone':   # smartphone (x, y) = centre, height s; rice phone Short 2026-12-12
        wet = R.clamp(kfv('wet', 0.0)); tap = R.clamp(kfv('tap', 0.0)); alert = R.clamp(kfv('alert', 0.0)); dmg = R.clamp(kfv('damage', 0.0)); dry = R.clamp(kfv('dry', 0.0))
        pw, ph = L * 0.5, L
        hop = abs(math.sin(tt * 9)) * L * 0.05 * tap
        cr.translate(x, y - hop); cr.rotate(math.radians(it.get('angle', 0)) + math.radians(180) * tap * 0 )
        if tap > 0.01:   # held connector-down above an open palm
            cr.save(); cr.rotate(0)
            hy = ph / 2 + L * 0.06 + hop
            cr.new_path(); ellipse(0, hy + L * 0.06, L * 0.36, L * 0.09); col(it.get('skin', '#f1c27d')); cr.fill_preserve(); ink(lw * 1.4)
            for j in range(4):
                fx = -L * 0.27 + j * L * 0.1; R.round_rect(cr, fx, hy - L * 0.02, L * 0.07, L * 0.12, L * 0.035); col(it.get('skin', '#f1c27d')); cr.fill_preserve(); ink(lw)
            for j in range(5):   # drops falling out of the port
                ph_ = (tt * 1.6 + j * 0.21) % 1; dy = ph / 2 + ph_ * L * 0.12
                cr.new_path(); cr.move_to(L * (-0.04 + 0.02 * j), dy - L * 0.025); cr.curve_to(L * (-0.02 + 0.02 * j), dy, L * (-0.02 + 0.02 * j), dy + L * 0.02, L * (-0.04 + 0.02 * j), dy + L * 0.02)
                cr.curve_to(L * (-0.06 + 0.02 * j), dy + L * 0.02, L * (-0.06 + 0.02 * j), dy, L * (-0.04 + 0.02 * j), dy - L * 0.025); col('#4cc9f0', tap * (1 - ph_)); cr.fill()
            cr.restore()
        R.round_rect(cr, -pw / 2, -ph / 2, pw, ph, L * 0.07); col(it.get('color', '#22223b')); cr.fill_preserve(); ink(lw * 1.6)
        R.round_rect(cr, -pw / 2 + L * 0.03, -ph / 2 + L * 0.05, pw - L * 0.06, ph - L * 0.1, L * 0.04)
        g = cairo.LinearGradient(0, -ph / 2, 0, ph / 2); g.add_color_stop_rgba(0, *R.hexc('#4361ee')); g.add_color_stop_rgba(1, *R.hexc('#7209b7')); cr.set_source(g); cr.fill()
        R.round_rect(cr, -L * 0.07, -ph / 2 + L * 0.018, L * 0.14, L * 0.022, L * 0.011); cr.set_source_rgba(0, 0, 0, 0.9); cr.fill()
        R.round_rect(cr, -L * 0.05, ph / 2 - L * 0.012, L * 0.1, L * 0.012, L * 0.005); cr.set_source_rgba(0, 0, 0, 1); cr.fill()   # port
        cr.new_path(); cr.move_to(-pw * 0.35, -ph * 0.4); cr.line_to(-pw * 0.05, -ph * 0.4); cr.line_to(-pw * 0.35, -ph * 0.1); cr.close_path(); cr.set_source_rgba(1, 1, 1, 0.12); cr.fill()
        if alert > 0.01:   # a big water-drop warning on the screen (generic, not a copy of any phone UI)
            a = alert * (0.75 + 0.25 * math.sin(tt * 8))
            R.round_rect(cr, -pw * 0.38, -ph * 0.16, pw * 0.76, ph * 0.32, L * 0.03); cr.set_source_rgba(1, 1, 1, 0.92 * alert); cr.fill()
            cr.new_path(); cr.move_to(0, -ph * 0.12); cr.curve_to(pw * 0.14, ph * 0.0, pw * 0.14, ph * 0.1, 0, ph * 0.1); cr.curve_to(-pw * 0.14, ph * 0.1, -pw * 0.14, ph * 0.0, 0, -ph * 0.12); col('#3a86ff', a); cr.fill_preserve(); ink(lw, alert)
            cr.new_path(); cr.move_to(-pw * 0.03, -ph * 0.02); cr.line_to(pw * 0.03, -ph * 0.02); cr.line_to(0, ph * 0.04); cr.close_path(); col('#ffffff', alert); cr.fill()
        if dmg > 0.01:   # grains jammed in the port, red danger glow
            gg = cairo.RadialGradient(0, ph / 2, 0, 0, ph / 2, L * 0.22); gg.add_color_stop_rgba(0, 1, 0.15, 0.2, 0.75 * dmg); gg.add_color_stop_rgba(1, 1, 0.15, 0.2, 0); cr.set_source(gg); cr.arc(0, ph / 2, L * 0.22, 0, 2 * math.pi); cr.fill()
            for j in range(5):
                cr.save(); cr.translate(L * (-0.04 + j * 0.02), ph / 2 - L * 0.004 + (j % 2) * L * 0.008); cr.rotate(0.4 * (j - 2)); cr.new_path(); ellipse(0, 0, L * 0.014, L * 0.006); col('#fffaf0', dmg); cr.fill_preserve(); ink(lw * 0.5, dmg); cr.restore()
        w_ = wet * (1 - dry)
        if w_ > 0.01:   # drops on the body, some running down
            rs = np.random.RandomState(7)
            for j in range(14):
                dx, dy0 = (rs.rand() - 0.5) * pw * 0.9, (rs.rand() - 0.5) * ph * 0.9; r = L * (0.012 + rs.rand() * 0.02)
                dy = dy0 + ((tt * 0.12 + rs.rand()) % 1) * L * 0.08 * (j % 3 == 0)
                cr.new_path(); ellipse(dx, dy, r * 0.8, r); col('#bde0fe', 0.85 * w_); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.5 * w_); cr.set_line_width(lw * 0.5); cr.stroke()
                cr.new_path(); ellipse(dx - r * 0.25, dy - r * 0.35, r * 0.22, r * 0.28); cr.set_source_rgba(1, 1, 1, 0.9 * w_); cr.fill()
        if dry > 0.01:   # little airflow lines + sparkle when dry
            for j in range(3):
                ph_ = (tt * 0.7 + j / 3) % 1; yy = -ph * 0.3 + j * ph * 0.3
                cr.new_path(); cr.move_to(-pw * 1.3 + ph_ * pw * 0.6, yy)
                for q in range(1, 11): cr.line_to(-pw * 1.3 + ph_ * pw * 0.6 + q * pw * 0.06, yy + math.sin(q * 0.9 + tt * 3) * L * 0.012)
                cr.set_source_rgba(0.55, 0.85, 1, dry * (1 - ph_) * 0.9); cr.set_line_width(lw * 1.2); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

    elif k == 'ricebowl':   # bowl of uncooked rice, (x, y) = rim centre, width s; kf jump 0..1 (grains hop toward to=[x, y])
        jump = R.clamp(kfv('jump', 0.0)); bw = L; front = it.get('front', False)
        cr.translate(x, y)
        if not front:
            cr.new_path(); ellipse(0, 0, bw / 2, bw * 0.1); col('#e76f51'); cr.fill_preserve(); ink(lw * 1.4)
            cr.new_path(); ellipse(0, -bw * 0.02, bw * 0.46, bw * 0.08)
            col('#fffaf0'); cr.fill()
            cr.new_path(); cr.move_to(-bw * 0.42, -bw * 0.03); cr.curve_to(-bw * 0.25, -bw * 0.2, bw * 0.25, -bw * 0.2, bw * 0.42, -bw * 0.03); cr.close_path(); col('#fffaf0'); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.4); cr.set_line_width(lw * 0.8); cr.stroke()
            rs = np.random.RandomState(3)
            for j in range(70):
                gx = (rs.rand() - 0.5) * bw * 0.8; gy = -bw * 0.02 - rs.rand() * bw * 0.13 * (1 - (2 * gx / bw) ** 2)
                cr.save(); cr.translate(gx, gy); cr.rotate(rs.rand() * 3); cr.new_path(); ellipse(0, 0, bw * 0.014, bw * 0.006); cr.set_source_rgba(0.85, 0.82, 0.74, 0.9); cr.fill(); cr.restore()
        # bowl front
        cr.new_path(); cr.move_to(-bw / 2, 0); cr.curve_to(-bw * 0.48, bw * 0.38, bw * 0.48, bw * 0.38, bw / 2, 0); cr.curve_to(bw * 0.3, bw * 0.1, -bw * 0.3, bw * 0.1, -bw / 2, 0); cr.close_path()
        g = cairo.LinearGradient(0, 0, 0, bw * 0.3); g.add_color_stop_rgba(0, *R.hexc(it.get('color', '#f4a261'))); g.add_color_stop_rgba(1, *R.hexc('#e76f51')); cr.set_source(g); cr.fill_preserve(); ink(lw * 1.6)
        for j in range(3):
            cr.new_path(); ellipse(-bw * 0.25 + j * bw * 0.25, bw * 0.17, bw * 0.03, bw * 0.03); col('#ffffff', 0.7); cr.fill()
        if jump > 0.01:
            tx, ty = it.get('to', [0.5, 0.3]); tx = tx * W - x; ty = ty * H - y
            rs = np.random.RandomState(5)
            for j in range(9):
                q = R.clamp(jump * 1.4 - j * 0.05); sx, sy = (rs.rand() - 0.5) * bw * 0.5, -bw * 0.08
                px = sx + (tx - sx) * q; py = sy + (ty - sy) * q - math.sin(q * math.pi) * bw * 0.35
                cr.save(); cr.translate(px, py); cr.rotate(tt * 6 + j); cr.new_path(); ellipse(0, 0, bw * 0.02, bw * 0.009); col('#fffaf0'); cr.fill_preserve(); ink(lw * 0.6); cr.restore()

    elif k == 'hairdryer':   # side view, nozzle to the right (facing), length s; kf blow 0..1 (hot wavy air)
        blow = R.clamp(kfv('blow', 0.0)); face = it.get('facing', 1)
        cr.translate(x + math.sin(tt * 40) * L * 0.004 * blow, y); cr.scale(face, 1)
        R.round_rect(cr, -L * 0.12, L * 0.02, L * 0.14, L * 0.42, L * 0.05); col(it.get('color', '#ff4d6d')); cr.fill_preserve(); ink(lw * 1.4)
        cr.new_path(); ellipse(-L * 0.2, -L * 0.05, L * 0.2, L * 0.17); col(it.get('color', '#ff4d6d')); cr.fill_preserve(); ink(lw * 1.6)
        R.round_rect(cr, -L * 0.05, -L * 0.15, L * 0.45, L * 0.2, L * 0.06); col(it.get('color', '#ff4d6d')); cr.fill_preserve(); ink(lw * 1.6)
        R.round_rect(cr, L * 0.36, -L * 0.17, L * 0.08, L * 0.24, L * 0.03); col('#495057'); cr.fill_preserve(); ink(lw * 1.2)
        cr.new_path(); ellipse(-L * 0.2, -L * 0.05, L * 0.1, L * 0.085); col('#495057'); cr.fill_preserve(); ink(lw)
        for j in range(6): a = tt * 30 * blow + j; cr.new_path(); cr.move_to(-L * 0.2, -L * 0.05); cr.line_to(-L * 0.2 + math.cos(a) * L * 0.08, -L * 0.05 + math.sin(a) * L * 0.07); cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(lw); cr.stroke()
        R.round_rect(cr, -L * 0.1, L * 0.14, L * 0.04, L * 0.08, L * 0.015); col('#ffbe0b'); cr.fill_preserve(); ink(lw * 0.8)
        if blow > 0.01:
            for j in range(4):
                ph_ = (tt * 1.5 + j / 4) % 1; yy = -L * 0.12 + j * L * 0.05
                cr.new_path(); cr.move_to(L * 0.46 + ph_ * L * 0.2, yy)
                for q in range(1, 9): cr.line_to(L * 0.46 + ph_ * L * 0.2 + q * L * 0.05, yy + math.sin(q * 1.2 + tt * 9) * L * 0.02)
                cr.set_source_rgba(1, 0.45, 0.1, blow * (1 - ph_)); cr.set_line_width(lw * 1.6); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

    elif k == 'timer':   # stopwatch, radius s/2; kf run 0..1 (hand sweeps 0 -> turns), label text under it
        run = R.clamp(kfv('run', 0.0)); turns = it.get('turns', 1.0); r = L / 2
        cr.translate(x, y + math.sin(tt * 2) * L * 0.01)
        R.round_rect(cr, -L * 0.07, -r - L * 0.12, L * 0.14, L * 0.08, L * 0.02); col('#adb5bd'); cr.fill_preserve(); ink(lw * 1.2)
        cr.new_path(); cr.arc(0, 0, r, 0, 2 * math.pi); col(it.get('color', '#06d6a0')); cr.fill_preserve(); ink(lw * 2)
        cr.new_path(); cr.arc(0, 0, r * 0.84, 0, 2 * math.pi); col('#ffffff'); cr.fill_preserve(); ink(lw)
        if run > 0.001:
            cr.new_path(); cr.move_to(0, 0); cr.arc(0, 0, r * 0.8, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(1, run * turns)); cr.close_path(); col(it.get('color', '#06d6a0'), 0.35); cr.fill()
        for j in range(12):
            a = j * math.pi / 6; cr.new_path(); cr.move_to(math.cos(a) * r * 0.7, math.sin(a) * r * 0.7); cr.line_to(math.cos(a) * r * 0.8, math.sin(a) * r * 0.8); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * (1.6 if j % 3 == 0 else 0.8)); cr.stroke()
        a = -math.pi / 2 + 2 * math.pi * run * turns
        cr.new_path(); cr.move_to(0, 0); cr.line_to(math.cos(a) * r * 0.72, math.sin(a) * r * 0.72); cr.set_source_rgba(0.9, 0.2, 0.25, 1); cr.set_line_width(lw * 2); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        cr.new_path(); cr.arc(0, 0, r * 0.06, 0, 2 * math.pi); cr.set_source_rgba(*R.INK, 1); cr.fill()
        if it.get('label'):
            cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(L * 0.2)
            e = cr.text_extents(it['label']); cr.move_to(-e.x_advance / 2, r + L * 0.25); cr.text_path(it['label'])
            cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.04); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve(); col('#ffffff'); cr.fill()

    elif k == 'splash':   # water surface band from y down, phone-sized splash crown; kf splash 0..1
        sp = R.clamp(kfv('splash', 0.0)); c = it.get('color', '#4cc9f0')
        cr.new_path(); cr.move_to(-W * 0.1, y)
        for q in range(41): cr.line_to(-W * 0.1 + q * W * 1.2 / 40, y + math.sin(q * 0.7 + tt * 3) * H * 0.006)
        cr.line_to(W * 1.1, H * 1.1); cr.line_to(-W * 0.1, H * 1.1); cr.close_path()
        g = cairo.LinearGradient(0, y, 0, H); g.add_color_stop_rgba(0, *R.hexc(c)); g.add_color_stop_rgba(1, *R.hexc('#03045e')); cr.set_source(g); cr.fill_preserve(); ink(lw)
        if sp > 0.01:
            amp = math.sin(min(1, sp) * math.pi) * L * 0.5
            for j in range(9):   # crown spikes
                a = math.pi + j * math.pi / 8; bx = x + math.cos(a) * L * 0.35
                cr.new_path(); cr.move_to(bx - L * 0.04, y); cr.curve_to(bx - L * 0.02, y - amp * 0.6, bx + math.cos(a) * L * 0.08, y - amp * (0.8 + 0.2 * (j % 2)), bx + math.cos(a) * L * 0.1, y - amp * (0.9 + 0.2 * (j % 2)))
                cr.curve_to(bx + L * 0.03, y - amp * 0.5, bx + L * 0.04, y - amp * 0.2, bx + L * 0.04, y); cr.close_path(); col('#bde0fe', 0.95); cr.fill_preserve(); ink(lw * 0.8)
            rs = np.random.RandomState(11)
            for j in range(14):
                ang = math.pi + rs.rand() * math.pi; dist = sp * L * (0.4 + rs.rand() * 0.7)
                dx, dy = x + math.cos(ang) * dist, y + math.sin(ang) * dist * 1.3 + sp * sp * L * 0.4
                cr.new_path(); ellipse(dx, dy, L * 0.02, L * 0.026); col('#bde0fe', max(0, 1 - sp * 0.8)); cr.fill_preserve(); ink(lw * 0.5, max(0, 1 - sp * 0.8))

    elif k == 'glove':   # boxing glove side view, cuff to the left (facing 1), length s; kf punch 0..1 (thrusts forward s*0.6), hit 0..1 (impact star)
        pn = R.clamp(kfv('punch', 0.0)); hit = R.clamp(kfv('hit', 0.0)); face = it.get('facing', 1); c = it.get('color', '#e63946')
        cr.translate(x + face * L * 0.6 * (pn * pn * (3 - 2 * pn)), y + math.sin(tt * 3) * L * 0.01); cr.scale(face, 1); cr.rotate(math.radians(it.get('angle', 0)))
        if pn > 0.05 and pn < 0.98:   # speed lines behind the glove
            for j in range(4):
                yy = -L * 0.18 + j * L * 0.12; cr.new_path(); cr.move_to(-L * 0.45, yy); cr.line_to(-L * (0.45 + 0.4 * pn), yy); cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(lw * 1.6); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        R.round_rect(cr, -L * 0.42, -L * 0.13, L * 0.2, L * 0.26, L * 0.04); col('#ffffff'); cr.fill_preserve(); ink(lw * 1.4)   # cuff
        cr.new_path(); cr.move_to(-L * 0.24, -L * 0.2); cr.curve_to(-L * 0.05, -L * 0.34, L * 0.38, -L * 0.32, L * 0.4, -L * 0.02)
        cr.curve_to(L * 0.42, L * 0.24, L * 0.1, L * 0.3, -L * 0.24, L * 0.2); cr.close_path()
        g = cairo.LinearGradient(0, -L * 0.3, 0, L * 0.3); g.add_color_stop_rgba(0, *R.mix(c, 1.25)); g.add_color_stop_rgba(1, *R.mix(c, 0.75)); cr.set_source(g); cr.fill_preserve(); ink(lw * 1.8)
        cr.new_path(); cr.move_to(L * 0.02, L * 0.05); cr.curve_to(L * 0.1, L * 0.16, L * 0.25, L * 0.14, L * 0.28, L * 0.06); cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(lw * 1.2); cr.stroke()   # thumb line
        cr.new_path(); ellipse(L * 0.1, -L * 0.17, L * 0.12, L * 0.04); cr.set_source_rgba(1, 1, 1, 0.45); cr.fill()
        if hit > 0.01:   # impact star at the knuckles
            r0 = L * 0.35 * (0.6 + 0.4 * hit); cr.save(); cr.translate(L * 0.48, 0); cr.rotate(tt * 2)
            cr.new_path()
            for j in range(16): a = j * math.pi / 8; rr = r0 if j % 2 == 0 else r0 * 0.45; (cr.move_to if j == 0 else cr.line_to)(math.cos(a) * rr, math.sin(a) * rr)
            cr.close_path(); col('#ffbe0b', hit); cr.fill_preserve(); ink(lw * 1.2, hit); cr.restore()

    elif k == 'ring':   # full-width boxing ring from y (canvas line) down: canvas, apron, three ropes, corner posts, crowd glow
        c = it.get('color', '#e63946'); fy = y
        g = cairo.LinearGradient(0, 0, 0, fy); g.add_color_stop_rgba(0, 0.04, 0.04, 0.1, 1); g.add_color_stop_rgba(1, 0.16, 0.1, 0.28, 1); cr.set_source(g); cr.rectangle(-W * 0.1, -H * 0.1, W * 1.2, fy + H * 0.1); cr.fill()
        for j in range(5):   # spotlights
            bx = W * (0.1 + j * 0.2); cr.new_path(); cr.move_to(bx - W * 0.02, -H * 0.05); cr.line_to(bx + W * 0.02, -H * 0.05); cr.line_to(W * 0.5 + (bx - W * 0.5) * 0.4 + W * 0.1, fy); cr.line_to(W * 0.5 + (bx - W * 0.5) * 0.4 - W * 0.1, fy); cr.close_path()
            cr.set_source_rgba(1, 0.97, 0.85, 0.06 + 0.02 * math.sin(tt * 2 + j)); cr.fill()
        rs = np.random.RandomState(4)
        for j in range(60):   # crowd camera flashes
            if (int(tt * 8) + j * 7) % 23 == 0:
                cr.new_path(); cr.arc(rs.rand() * W, fy * (0.55 + rs.rand() * 0.35), W * 0.006, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
            else: rs.rand(); rs.rand()
        cr.rectangle(-W * 0.1, fy, W * 1.2, H); col('#dee2e6'); cr.fill()
        cr.rectangle(-W * 0.1, fy + H * 0.12, W * 1.2, H); col(c); cr.fill_preserve(); ink(lw)
        for px in (0.04, 0.96):
            R.round_rect(cr, W * px - W * 0.02, fy - H * 0.2, W * 0.04, H * 0.22, W * 0.01); col('#adb5bd'); cr.fill_preserve(); ink(lw * 1.2)
        for j, rc in enumerate(('#ffffff', c, '#ffffff')):
            ry = fy - H * (0.05 + j * 0.05); cr.new_path(); cr.move_to(W * 0.04, ry); cr.curve_to(W * 0.3, ry + H * 0.008, W * 0.7, ry + H * 0.008, W * 0.96, ry)
            cr.set_source_rgba(*R.INK, 1); cr.set_line_width(W * 0.011); cr.stroke_preserve(); col(rc); cr.set_line_width(W * 0.007); cr.stroke()

    elif k == 'topskull':   # head seen from above, radius s/2: skull + fluid + brain; kf turn 0..1 (head rotates by `deg`), the brain lags then catches up; strain glow
        trn = kfv('turn', 0.0); deg = it.get('deg', 70); r = L / 2
        lagq = R.clamp(kfv('lag', trn))
        a_sk = math.radians(deg) * trn; a_br = math.radians(deg) * lagq
        cr.translate(x, y)
        cr.save(); cr.rotate(a_sk)
        cr.new_path(); ellipse(0, 0, r * 0.82, r); col(it.get('skin', '#f1c27d')); cr.fill_preserve(); ink(lw * 1.6)   # scalp
        cr.new_path(); ellipse(0, -r * 1.02, r * 0.16, r * 0.1); col(it.get('skin', '#f1c27d')); cr.fill_preserve(); ink(lw * 1.2)   # nose (front = up)
        for sx in (-1, 1): cr.new_path(); ellipse(sx * r * 0.84, -r * 0.05, r * 0.08, r * 0.16); col(it.get('skin', '#f1c27d')); cr.fill_preserve(); ink(lw)
        cr.new_path(); ellipse(0, 0, r * 0.7, r * 0.88); col('#f8f9fa'); cr.fill_preserve(); ink(lw * 1.2)   # skull
        cr.new_path(); ellipse(0, 0, r * 0.62, r * 0.8); col('#a2d2ff', 0.8); cr.fill()   # fluid
        cr.restore()
        cr.save(); cr.rotate(a_br)
        strain = R.clamp(abs(a_sk - a_br) / max(0.01, math.radians(deg) * 0.35))
        cr.new_path(); ellipse(0, 0, r * 0.55, r * 0.72); col('#ffafcc'); cr.fill_preserve(); ink(lw * 1.2)
        cr.new_path(); cr.move_to(0, -r * 0.72); cr.line_to(0, r * 0.72); cr.set_source_rgba(*R.INK, 0.7); cr.set_line_width(lw); cr.stroke()
        for sx in (-1, 1):
            for j in range(4):
                yy = -r * 0.5 + j * r * 0.33; cr.new_path(); cr.move_to(sx * r * 0.08, yy); cr.curve_to(sx * r * 0.25, yy - r * 0.12, sx * r * 0.35, yy + r * 0.1, sx * r * 0.48, yy - r * 0.02)
                cr.set_source_rgba(0.7, 0.3, 0.45, 0.8); cr.set_line_width(lw * 0.9); cr.stroke()
        if strain > 0.05:
            gg = cairo.RadialGradient(0, 0, 0, 0, 0, r * 0.7); gg.add_color_stop_rgba(0, 1, 0.2, 0.2, 0); gg.add_color_stop_rgba(1, 1, 0.1, 0.1, 0.7 * strain); cr.set_source(gg); cr.new_path(); ellipse(0, 0, r * 0.55, r * 0.72); cr.fill()
        cr.restore()

    elif k == 'mallet':   # padded wooden mallet, handle end at (x, y), length s; angle (deg, 0 = head to the right); kf swing 0..1 (swings down by `arc` deg, speed blur), hit 0..1 (thud star)
        sw = R.clamp(kfv('swing', 0.0)); hit = R.clamp(kfv('hit', 0.0)); face = it.get('facing', 1)
        cr.translate(x, y); cr.scale(face, 1)
        a0 = math.radians(it.get('angle', -60)); arc = math.radians(it.get('arc', 80)); ease = sw * sw * (3 - 2 * sw)
        cr.rotate(a0 + arc * ease + math.sin(tt * 2.5) * 0.02)
        if 0.05 < sw < 0.97:   # motion arcs
            for j in range(3):
                rr = L * (0.7 + j * 0.12); cr.new_path(); cr.arc_negative(0, 0, rr, -0.05, -0.05 - arc * 0.35); cr.set_source_rgba(1, 1, 1, 0.7 - j * 0.2); cr.set_line_width(lw * 2); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        R.round_rect(cr, -L * 0.02, -L * 0.035, L * 0.66, L * 0.07, L * 0.03); g = cairo.LinearGradient(0, -L * 0.035, 0, L * 0.035)
        g.add_color_stop_rgba(0, 0.85, 0.6, 0.35, 1); g.add_color_stop_rgba(1, 0.6, 0.38, 0.2, 1); cr.set_source(g); cr.fill_preserve(); ink(lw * 1.4)   # handle
        for j in range(3): cr.new_path(); cr.move_to(L * (0.05 + j * 0.05), -L * 0.03); cr.line_to(L * (0.07 + j * 0.05), L * 0.03); cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(lw * 0.8); cr.stroke()   # grip tape
        R.round_rect(cr, L * 0.6, -L * 0.17, L * 0.3, L * 0.34, L * 0.05); g = cairo.LinearGradient(0, -L * 0.17, 0, L * 0.17)
        g.add_color_stop_rgba(0, 0.78, 0.52, 0.3, 1); g.add_color_stop_rgba(1, 0.55, 0.33, 0.17, 1); cr.set_source(g); cr.fill_preserve(); ink(lw * 1.8)   # wooden head
        for j in range(3): cr.new_path(); cr.move_to(L * 0.62, -L * 0.1 + j * L * 0.09); cr.curve_to(L * 0.7, -L * 0.12 + j * L * 0.09, L * 0.8, -L * 0.08 + j * L * 0.09, L * 0.88, -L * 0.1 + j * L * 0.09); cr.set_source_rgba(*R.INK, 0.25); cr.set_line_width(lw * 0.7); cr.stroke()
        R.round_rect(cr, L * 0.88, -L * 0.2, L * 0.12, L * 0.4, L * 0.06); col(it.get('pad', '#e63946')); cr.fill_preserve(); ink(lw * 1.6)   # padding
        cr.new_path(); ellipse(L * 0.93, -L * 0.1, L * 0.02, L * 0.06); cr.set_source_rgba(1, 1, 1, 0.45); cr.fill()
        if hit > 0.01:
            r0 = L * 0.3 * (0.6 + 0.4 * hit); cr.save(); cr.translate(L * 1.05, 0); cr.rotate(tt * 2); cr.new_path()
            for j in range(16): a = j * math.pi / 8; rr = r0 if j % 2 == 0 else r0 * 0.45; (cr.move_to if j == 0 else cr.line_to)(math.cos(a) * rr, math.sin(a) * rr)
            cr.close_path(); col('#ffbe0b', hit); cr.fill_preserve(); ink(lw * 1.2, hit); cr.restore()

    elif k == 'pendulum':   # padded target hanging from two ropes (ballistic pendulum), (x, y) = target centre at rest, s = rope length; kf swing 0..1 (kicked away then swings back), meter 0..1 (force needle on the target)
        sw = kfv('swing', 0.0); mt = R.clamp(kfv('meter', 0.0)); face = it.get('facing', 1)
        top = y - L * 0.75; amp = math.radians(it.get('amp', 32))
        a = face * amp * sw * math.cos(min(1.0, abs(sw)) * 0.0) + math.sin(tt * 1.3) * 0.015
        cr.translate(x, top)
        cr.rectangle(-L * 0.45, -L * 0.04, L * 0.9, L * 0.06); col('#6c757d'); cr.fill_preserve(); ink(lw * 1.4)   # beam
        cr.rotate(a)
        for sx in (-1, 1):
            cr.new_path(); cr.move_to(sx * L * 0.12, 0); cr.line_to(sx * L * 0.12, L * 0.62); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.6); cr.stroke()
        R.round_rect(cr, -L * 0.2, L * 0.6, L * 0.4, L * 0.32, L * 0.06); g = cairo.LinearGradient(0, L * 0.6, 0, L * 0.92)
        g.add_color_stop_rgba(0, *R.mix(it.get('color', '#3a86ff'), 1.2)); g.add_color_stop_rgba(1, *R.mix(it.get('color', '#3a86ff'), 0.75)); cr.set_source(g); cr.fill_preserve(); ink(lw * 1.8)
        cr.new_path(); cr.arc(0, L * 0.76, L * 0.09, 0, 2 * math.pi); col('#ffffff'); cr.fill_preserve(); ink(lw)   # target rings
        cr.new_path(); cr.arc(0, L * 0.76, L * 0.045, 0, 2 * math.pi); col('#e63946'); cr.fill_preserve(); ink(lw * 0.8)
        if mt > 0.01:   # little gauge on top of the target
            cx, cy = 0, L * 0.6; cr.new_path(); cr.arc(cx, cy, L * 0.08, math.pi, 2 * math.pi); col('#fff3b0'); cr.fill_preserve(); ink(lw)
            na = math.pi + math.pi * mt; cr.new_path(); cr.move_to(cx, cy); cr.line_to(cx + math.cos(na) * L * 0.07, cy + math.sin(na) * L * 0.07); cr.set_source_rgba(0.9, 0.1, 0.2, 1); cr.set_line_width(lw * 1.4); cr.stroke()

    elif k == 'dummy':   # crash-test dummy head + neck, side view facing left (facing 1), height s; kf hit 0..1 (head snaps back + tilts, sensor lights blink, cracks on the face), spin 0..1 (head twists: face squashes)
        hit = R.clamp(kfv('hit', 0.0)); spn = R.clamp(kfv('spin', 0.0)); face = it.get('facing', 1)
        cr.translate(x, y); cr.scale(face, 1)
        cr.rectangle(-L * 0.1, L * 0.18, L * 0.2, L * 0.32); col('#495057'); cr.fill_preserve(); ink(lw * 1.4)   # neck post
        for j in range(4): cr.new_path(); cr.move_to(-L * 0.1, L * (0.24 + j * 0.07)); cr.line_to(L * 0.1, L * (0.24 + j * 0.07)); cr.set_source_rgba(*R.INK, 0.6); cr.set_line_width(lw); cr.stroke()
        cr.rectangle(-L * 0.3, L * 0.48, L * 0.6, L * 0.1); col('#343a40'); cr.fill_preserve(); ink(lw * 1.4)   # shoulder block
        cr.translate(0, L * 0.18); cr.rotate(math.radians(18) * hit + math.sin(tt * 2) * 0.01); cr.translate(L * 0.06 * hit, -L * 0.18)
        cr.save(); cr.scale(1 - 0.35 * spn, 1)
        cr.new_path(); ellipse(0, -L * 0.05, L * 0.24, L * 0.28); col('#ffd166'); cr.fill_preserve(); ink(lw * 1.8)   # head
        cr.new_path(); cr.move_to(-L * 0.22, L * 0.02); cr.curve_to(-L * 0.3, L * 0.05, -L * 0.26, L * 0.18, -L * 0.1, L * 0.2); cr.line_to(L * 0.05, L * 0.18); col('#ffd166'); cr.fill_preserve(); ink(lw * 1.6)   # jaw
        for (cx, cy) in ((L * 0.1, -L * 0.17), (L * 0.11, L * 0.04)):   # crash-test target markers
            cr.new_path(); cr.arc(cx, cy, L * 0.045, 0, 2 * math.pi); col('#ffffff'); cr.fill_preserve(); ink(lw)
            for q in range(4): cr.new_path(); cr.move_to(cx, cy); cr.arc(cx, cy, L * 0.045, q * math.pi / 2, q * math.pi / 2 + math.pi / 4 + math.pi / 4); cr.close_path(); cr.set_source_rgba(*R.INK, 1) if q % 2 == 0 else col('#ffffff'); cr.fill()
            cr.new_path(); cr.arc(cx, cy, L * 0.045, 0, 2 * math.pi); ink(lw)
        cr.new_path(); ellipse(-L * 0.16, -L * 0.08, L * 0.03, L * 0.035); col('#1b1712'); cr.fill()   # eye
        cr.new_path(); cr.move_to(-L * 0.24, -L * 0.02); cr.line_to(-L * 0.3, L * 0.0); cr.line_to(-L * 0.23, L * 0.04); col('#ffd166'); cr.fill_preserve(); ink(lw * 1.2)   # nose
        if hit > 0.05:   # cracks on the breakable face
            cr.new_path(); cr.move_to(-L * 0.24, L * 0.06); cr.line_to(-L * 0.17, L * 0.09); cr.line_to(-L * 0.2, L * 0.13); cr.line_to(-L * 0.13, L * 0.15)
            cr.move_to(-L * 0.17, L * 0.09); cr.line_to(-L * 0.1, L * 0.06); cr.set_source_rgba(*R.INK, hit); cr.set_line_width(lw * 1.1); cr.stroke()
        cr.restore()
        for j in range(3):   # sensor lights in the head
            on = hit > 0.05 and int(tt * 10 + j) % 2 == 0
            cr.new_path(); cr.arc(L * (0.12 + j * 0.03), -L * 0.24 + j * L * 0.03, L * 0.018, 0, 2 * math.pi); col('#06d6a0' if not on else '#ff006e'); cr.fill_preserve(); ink(lw * 0.6)

    elif k == 'mantis':   # peacock mantis shrimp side view facing right (facing 1), length s; kf strike 0..1 (club snaps out), cav 0..1 (bubble cloud at the club that pops with a flash), shell (bool: snail shell in front)
        stk = R.clamp(kfv('strike', 0.0)); cav = R.clamp(kfv('cav', 0.0)); face = it.get('facing', 1)
        cr.translate(x, y + math.sin(tt * 2) * L * 0.01); cr.scale(face, 1)
        if it.get('shell', True):
            sx0 = L * 0.62; crack = R.clamp(kfv('crack', 0.0))
            cr.new_path(); cr.move_to(sx0 - L * 0.08, L * 0.12); cr.curve_to(sx0 - L * 0.1, -L * 0.08, sx0 + L * 0.18, -L * 0.1, sx0 + L * 0.16, L * 0.12); cr.close_path(); col('#e9c46a'); cr.fill_preserve(); ink(lw * 1.5)
            for j in range(3): cr.new_path(); cr.arc(sx0 + L * 0.04, L * 0.04, L * (0.03 + j * 0.035), math.pi, 2 * math.pi); cr.set_source_rgba(0.55, 0.35, 0.15, 0.8); cr.set_line_width(lw); cr.stroke()
            if crack > 0.02:
                cr.new_path(); cr.move_to(sx0 - L * 0.07, -L * 0.0); cr.line_to(sx0 - L * 0.02, L * 0.03); cr.line_to(sx0 - L * 0.04, L * 0.07); cr.line_to(sx0 + L * 0.02, L * 0.1); cr.set_source_rgba(*R.INK, crack); cr.set_line_width(lw * 1.2); cr.stroke()
        # tail fan
        for j, c in enumerate(('#2a9d8f', '#e9c46a', '#e63946')):
            cr.new_path(); cr.move_to(-L * 0.42, 0); cr.line_to(-L * 0.56, -L * 0.08 + j * L * 0.08); cr.line_to(-L * 0.5, -L * 0.04 + j * L * 0.08); cr.close_path(); col(c); cr.fill_preserve(); ink(lw)
        # body segments
        segs = [('#2a9d8f', 0.11), ('#38b000', 0.12), ('#2a9d8f', 0.125), ('#38b000', 0.13), ('#2a9d8f', 0.13), ('#43aa8b', 0.125)]
        for j, (c, h) in enumerate(segs):
            sx_ = -L * 0.4 + j * L * 0.085
            cr.new_path(); ellipse(sx_, math.sin(tt * 3 + j) * L * 0.004, L * 0.068, L * h * 0.72); col(c); cr.fill_preserve(); ink(lw * 1.2)
            cr.new_path(); ellipse(sx_, -L * h * 0.42, L * 0.035, L * 0.012); col('#ff006e'); cr.fill()
        # legs
        for j in range(5):
            lx = -L * 0.3 + j * L * 0.07; cr.new_path(); cr.move_to(lx, L * 0.1); cr.line_to(lx + L * 0.02, L * 0.17 + math.sin(tt * 6 + j) * L * 0.01); cr.set_source_rgba(0.9, 0.3, 0.3, 1); cr.set_line_width(lw * 1.4); cr.stroke()
        # head + stalked eyes
        cr.new_path(); ellipse(L * 0.13, -L * 0.02, L * 0.09, L * 0.1); col('#e63946'); cr.fill_preserve(); ink(lw * 1.4)
        for j, dx in enumerate((0.15, 0.2)):
            ex, ey = L * dx, -L * 0.2 + math.sin(tt * 2 + j) * L * 0.01
            cr.new_path(); cr.move_to(L * 0.14, -L * 0.08); cr.line_to(ex, ey); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.6); cr.stroke()
            cr.new_path(); ellipse(ex, ey, L * 0.032, L * 0.025); col('#ffbe0b'); cr.fill_preserve(); ink(lw)
            cr.new_path(); cr.move_to(ex - L * 0.025, ey); cr.line_to(ex + L * 0.025, ey); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 0.8); cr.stroke()
        # antennae
        for j in range(2):
            cr.new_path(); cr.move_to(L * 0.2, -L * 0.05); cr.curve_to(L * 0.32, -L * 0.2 - j * L * 0.05, L * 0.42, -L * 0.25, L * 0.5 + math.sin(tt * 3 + j) * L * 0.02, -L * 0.3 + j * L * 0.04); cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(lw * 0.8); cr.stroke()
        # raptorial club: folded under the head, snaps forward on strike
        e = stk * stk * (3 - 2 * stk)
        cr.save(); cr.translate(L * 0.16, L * 0.06); cr.rotate(math.radians(130 - 130 * e))
        R.round_rect(cr, 0, -L * 0.025, L * 0.16, L * 0.05, L * 0.02); col('#ff006e'); cr.fill_preserve(); ink(lw * 1.3)
        cr.translate(L * 0.16, 0); cr.rotate(math.radians(-150 + 150 * e))
        R.round_rect(cr, 0, -L * 0.03, L * 0.14, L * 0.06, L * 0.025); col('#ff70a6'); cr.fill_preserve(); ink(lw * 1.3)
        cr.new_path(); ellipse(L * 0.15, 0, L * 0.04, L * 0.045); col('#f8f9fa'); cr.fill_preserve(); ink(lw * 1.4)   # the hammer heel
        cr.restore()
        if 0.05 < stk < 0.95:
            for j in range(3): cr.new_path(); cr.move_to(L * 0.25, L * (0.0 + j * 0.04)); cr.line_to(L * (0.38 + 0.05 * j), L * (0.0 + j * 0.04)); cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(lw * 1.4); cr.stroke()
        if cav > 0.01:   # cavitation bubble cloud between club and shell; collapses with a flash at the end
            bx, by = L * 0.5, L * 0.04; rs = np.random.RandomState(7); grow = R.clamp(cav * 1.6); pop = R.clamp((cav - 0.6) / 0.4)
            for j in range(14):
                ang = rs.rand() * 2 * math.pi; dd = rs.rand() * L * 0.08; rr = L * (0.01 + rs.rand() * 0.025) * grow * (1 - pop)
                if rr > 0.5: cr.new_path(); cr.arc(bx + math.cos(ang) * dd, by + math.sin(ang) * dd, rr, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.85); cr.fill_preserve(); ink(lw * 0.6, 0.8)
            if pop > 0.01:
                g = cairo.RadialGradient(bx, by, 0, bx, by, L * 0.2 * pop); g.add_color_stop_rgba(0, 1, 1, 0.85, 1 - pop * 0.6); g.add_color_stop_rgba(1, 1, 1, 0.6, 0)
                cr.set_source(g); cr.new_path(); cr.arc(bx, by, L * 0.2 * pop, 0, 2 * math.pi); cr.fill()

    cr.restore()
