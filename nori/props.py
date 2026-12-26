"""Drawn, animated props and sets for render.py (owner, 2026-12-03: "much more animation, fewer emoji").
Flat 2D cartoon look matching Nori: solid colours, soft shading, dark ink outlines. Every prop moves a little on its own
(waves roll, smoke rises, flags flap, planets turn), so a scene built from them feels alive even while Nori talks.

Item types (scenes.json, like any other item; x, y = centre, s = size as a fraction of the frame width):
  space     full-frame starfield with nebula glow           top, bottom, nebula (colour), shooting (bool)
  planet    mars / earth / moon / jupiter / sun             kind, spin (speed), glow (atmosphere colour), burn kf 0..1 (fire on the limb)
  globe     Earth with drifting continents + grid           spin, band (lat band: [lat0, lat1] in degrees), band_color
  probe     spacecraft with solar panels and a dish         angle (deg), burn kf 0..1 (flames, sparks, glow)
  rocket    rocket with flickering flame and smoke          angle, thrust kf 0..1
  ship      sailing ship, rocks on the waves                pirate (bool, black sails + skull flag), flag (colour), facing (1 right, -1 left), rock
  sea       full-width rolling waves from y down            color, storm kf 0..1 (taller, darker waves, foam)
  rain      slanted rain over the frame                     density, angle;  lightning: flashes (list of times) handled by 'flash' items
  flash     a lightning bolt + white flash                  at = moment; x = where the bolt hits
  city      skyline with lit windows                        color, rows (1 or 2), seed
  factory   factory with chimneys and rising smoke          color, smoke (bool)
  building  capitol (dome) / museum (columns) / house / school / lab   kind, color
  road      side-view road with moving lane dashes          speed (frames per second scroll, 0 = still), y = road centre
  signpost  road sign on a post with a short text           text, color, text_color
  island    sand island with a swaying palm
  tree      round tree / pine                               kind, color
  hills     rolling hills band from y down                  color, color2
  fire      animated flames                                 (size s)
  smoke     puffs rising from (x, y)                        color, rate
  boom      explosion burst (short)                         color
  room      full-frame interior                             kind: room / classroom (chalkboard) / lab (shelves) / office; wall, floor
  desk      a desk / table                                  color
  chest     treasure chest, lid opens                       open kf 0..1
  crate     wooden crate / box                              label (short text)
  jail      prison bars over the frame part                 w, h (fractions)
  scroll    a paper scroll that unrolls                     open kf 0..1
  scale     balance scale that tips                         tip kf -1..1
  ruler     a ruler with ticks                              length (fraction of W), unit ('in' or 'cm')
  (added for 'Why do I sound so weird on recordings?', 2026-12-03)
  head      front x-ray head: skull, brain, cut-open right ear (canal, eardrum, 3 bones, cochlea), mouth, vocal cords
                                                            kf air / bone / plug / talk 0..1 (air waves round into the ear, bone rings through
                                                            the skull, a finger plugs the ear, mouth + cords vibrate); palate (tiny speaker); expr happy/wow/cringe
  ear       big ear cross-section: outer ear, canal, eardrum, hammer/anvil/stirrup, cochlea, nerve   kf wave 0..1; stage 0-4 highlights a part
  mic       studio condenser mic on a desk stand + pop filter  kf live 0..1 (red light, waves go in); pop (bool), pop_side 1/-1
  phone     smartphone voice recorder                       mode rec (pulsing button, running timer, live waveform) / play (progress)
  speaker   loudspeaker box, pumping woofer, sound rings     kf loud 0..1, facing, color
  chipmunk  cartoon chipmunk that chatters                   kf talk 0..1, facing
  barrel    wooden barrel with hoops                        kf shake 0..1
  subbutton the mid-video subscribe gag: big red button + bell   text (SUBSCRIBE / ODBERAŤ), kf press 0..1 (pressed, turns grey), bell 0..1 (rings)
  room      also kind studio (foam panels + ON AIR light; sign, sign_text) and bedroom (bed, poster, window)
  (added for 'Myth or Fact? ep. 2: space sounds', 2026-12-04)
  blackhole a black hole in a glowing gas cloud: spinning accretion disk, photon ring   kf ripple 0..1 (pressure-wave rings roll out
            through the gas); gas (bool), gas_color, tilt (disk squash)
  voyager   Voyager-style probe: big white dish, 10-sided body, booms, two thin plasma-wave antennas   kf listen 0..1 (wavy signals
            slide into the antennas); angle
  rover     Mars rover (six wheels, mast, camera head, red microphone)   kf drive 0..1 (wheels turn, bumps), listen 0..1 (sound arcs
            reach the mic); facing
  scope     sound-meter screen (oscilloscope)              kf amp 0..1 (0 = dead flat line, 1 = big wiggling wave); color, body
  (added for 'Why does my stomach growl?', 2026-12-05)
  gut       x-ray torso: oesophagus, stomach, coiled small intestine, large intestine   kf squeeze (peristalsis rings), gas (bubbles),
            food (chunks in the stomach), sweep (cleaning wave pushes crumbs), rumble (growl rings + shake), ghrelin (green dots fly up);
            hl stomach / small / large / pipe (yellow glow), skin
  balloon   long clown balloon part filled with water        fill 0..1, color, angle; kf squeeze 0..1 (a hand pinches, pinch travels, bubbles, gurgle rings)
  waterbottle plastic bottle with cap                        fill 0..1, label, cap; kf shake 0..1 (rocks; a mostly-air bottle sloshes, bubbles, gurgle rings)
  broom     big push broom                                   kf sweep 0..1 (sweeps back and forth, dust puffs), color
  sandwich  sandwich in foil                                 kf unwrap 0..1 (foil folds open, crinkle sparks), crinkle (bool)
  toothpaste tube lying sideways                             kf squeeze 0..1 (flat part moves to the nozzle, paste comes out), loop, angle
  stethoscope earpieces + tube + chest piece at (x, y)       kf listen 0..1 (sound arcs go into the chest piece), angle, color
  room      also kind library (bookshelves, a QUIET sign: sign_text)
  (added for Príbehobox 'What if your bones were steel?', 2026-12-05)
  bone      big cartoon bone                                steel (bool), angle; kf crack 0..1, heal 0..1 (crack closes, sparkles), bend 0..1
  skeleton  front cartoon skeleton, height s                steel (bool); kf walk 0..1, strain 0..1 (shakes, sweat drops)
  marrow    bone cross-section, red marrow makes red cells that drift out   steel (bool: solid metal, no cells); kf flow 0..1
  stairs    staircase rising to the right, (x, y) = bottom centre   steps, rise, color
  detector  airport walk-through metal detector             kf alarm 0..1 (red light flashes, beep zigzags)
  (added for Príbehobox 'What if your skin were 100x thicker?', 2026-12-06)
  arm       forearm from the left edge, hand at (x, y), length s   skin; kf thick 0..1 (wrinkled hide layer grows round it), poke 0..1 with tool paper / thorn
            (falls onto the arm; on thick skin the paper folds, the thorn snaps, a spark flashes)
  cactus    saguaro with two arms, spines, flower; (x, y) = bottom centre, height s   color; kf squish 0..1 (wobbles)
  mosquito  side-view mosquito with buzzing wings           facing; kf bend 0..1 (needle bends into a zigzag), land 0..1 (stops bobbing)
  skinlayers skin cross-section: fat, dermis (nerve endings, sweat gland + duct, hair), epidermis   kf thick 0..1 (hide layer on top),
            touch 0..1 (fingertip presses; signals run down the nerves unless the hide is thick), sweat 0..1 (drops rise; trapped under hide)
  rhino     side-view rhino, length s                       facing, color; kf walk 0..1, mud 0..1 (mud coat), bugs (bool: flies circle it)
  bathscale bathroom scale, (x, y) = top surface centre     kf load 0..1 (needle swings to the end, shakes, cracks)
  (added for StoryBox, 2026-12-05: a recurring animal cast for the kids channel)
  duck      duck side view, orange beak + feet            baby (bool: yellow duckling, fluffy tuft), color; kf talk (beak quacks), hop, happy, wave (wing flap)
  kitten    orange kitten, pointy ears, whiskers, curly tail   color, color2 (tummy/muzzle); kf talk, hop, happy (smiling eyes), wave (paw)
  bunny     white bunny, long ears, buck tooth, puff tail   color, color2, floppy (bool: one ear flops); kf talk, hop, happy, wave
  puppy     brown puppy, floppy ears, eye patch, wagging tail   color, color2, ear; kf talk (tongue shows), hop, happy, wave
            all four: facing 1/-1, phase (offset hop/blink so a group does not move in sync); (x, y) = centre, feet at y + s/2
  (added for 'Why can't you lift your ring finger?', 2026-12-10)
  hand      right hand palm down from above + forearm: xray, forearm, hl bridges/extra/shared/muscle; kf lift_t/i/m/r/p, fold_m, strain, pull
  ropes     three hanging ropes with sewn bridges; kf pull (neighbours dragged), labels, which
  puppet    marionette under a control cross; kf pull (arm up), wave
  piano     keyboard; kf play (keys press, notes float)
  violin    violin with bow; kf play, angle
  (added for StoryBox 'Kitty's Rainbow', colour mixing, 2026-12-12)
  paintpot  open paint tin with drips                       color, facing; kf pour 0..1 (tips, paint stream falls; drop = stream length)
  mixbowl   bowl with two paints                            a, b, result, single (one colour), color (bowl); kf fill, mix (swirl -> result + sparkles), stir (spoon)
  easel     easel with paper and a painted rainbow arch     stripes (colours, outer first), stand; kf paint 0..n (stripes appear, brush sweeps), tree 0..2, roll 0..1, ribbon
  brush     paintbrush                                      color (tip), angle; kf paint 0..1 (swish)
  fruit     colour examples                                 kind orange / carrot / grapes / plum / ball (color) / leaf
  mascot spec 'helmet' (render.py): astronaut glass bubble helmet + suit collar ring; helmet colour = collar colour
  (added for 'How do you store electricity inside a mountain?', 2026-12-21)
  pumpmountain cutaway mountain, width s: upper lake in a basin on top, penstock tunnel down to a lit turbine hall (spinning runner +
            generator box), tailrace to the lower lake   kf level 0..1 (upper lake; the lower one is the rest), flow -1..1 (+ water runs
            down, turbine spins, bolt out = generating; - water runs up, blue motor = pumping)
  powerline three lattice pylons across width s, (x, y) = base line; sagging wires with glowing energy dots   kf flow -1..1, color
  battgauge big battery icon, width s   kf charge 0..1 (red / yellow / green fill), charging 0..1 (bolt pulses, shimmer); pct (bool) % text
  teakettle electric kettle on its base, height s   color; kf boil 0..1 (rattles, lid jumps, steam from the spout, blue light)
  windturbine wind turbine, (x, y) = tower foot, height s   phase; kf spin 0..1 (rotor speed, integrated: slows to a stop without spinning back)
  solarpanel tilted solar panel on legs, width s   kf shine 0..1 (glint sweeps over the cells)
  (added for Nori 'Who invented Christmas?', 2026-12-24)
  xmastree  decorated fir, (x, y) = foot, height s          style modern (balls + electric lights) / old (1605: apples, paper roses, sweets) / candles; gifts (bool); kf lights, star
  gift      wrapped present, width s                        color, ribbon; kf open 0..1 (lid flies off, sparkles), shake
  candle    wax candle, height s                            color; kf lit
  wreath    advent wreath                                   kind classic (4 candles) / wheel (Wichern 1839 cart wheel, red + white candles); kf lit 0..4
  xcard     1843-style Christmas card                       text; kf open
  datepage  tear-off calendar page                          text (month), day, color; kf flip
  sleigh    Santa's sleigh + reindeer                       n, rednose (bool), facing; kf fly
  carp      carp, length s                                  facing; kf swim, flop
  bathtub   bathtub with water (carp in front)              kf water
  soupbowl  steaming soup bowl (kapustnica)                 color
  church    village church with tower                       snow (bool)
  (added for Nori 'How can one balloon knock out power?', 2026-12-24)
  foilballoon shiny foil party balloon on a string, width s, (x, y) = balloon centre   shape round / heart / star, color; kf zap 0..1
            (sparks round it, it scorches dark and crumples), bob (default 1: gentle float); a light glint sweeps over the foil
  (added for 'Švajčiarsko a Hitlerovo zlato', 2026-12-26)
  goldbar   stack of gold bars, width s                      n (bars, 1..10), text (stamped on the front bar, e.g. '1937'), swiss (bool: small white cross);
            kf glow 0..1 (shine sweeps), melt 0..1 (bars sag and drip into a pool), stamp 0..1 (the text slams on)
  vault     round bank-vault door in a wall, size s          kf open 0..1 (door swings open on its hinge, gold glow inside), spin 0..1 (wheel turns); gold (bool)
  shredder  office shredder on a bin, width s                kf shred 0..1 (a paper sheet goes in, strips fall), save 0..1 (the sheet is pulled back out)
  flagch    Swiss flag waving on a pole, (x, y) = flag centre, width s
  passport  open passport, width s                           text (country line), kf stamp 0..1 (a big red 'J' slams on, ink splat)
  utilpole  wooden utility pole, (x, y) = foot, height s: crossarm, 3 insulators, transformer can, 3 wires out to both frame edges
            kf arc 0..1 (blue-white arc jumps between two wires, sparks fly, glow), fire 0..1 (flames on the crossarm), dead 0..1 (wires go grey)
  city      also kf dark 0..1 (the lit windows go out: blackout)
Demo of every prop: examples/props_demo_scenes.json (render with --still ... --sheet, format long, silent). Thumbnail item lists: examples/thumb_items/.
Scene-level camera: scene key 'cam': {'x': [(at, dx)], 'y': [(at, dy)], 'z': [(at, zoom)]} pans (fractions of the frame) and zooms.
"""
import math
import cairo
import numpy as np

ITEMS = {'space', 'planet', 'globe', 'probe', 'rocket', 'ship', 'sea', 'rain', 'flash', 'city', 'factory', 'building', 'road', 'signpost',
         'island', 'tree', 'hills', 'fire', 'smoke', 'boom', 'room', 'desk', 'chest', 'crate', 'jail', 'scroll', 'scale', 'ruler',
         'head', 'ear', 'mic', 'phone', 'speaker', 'chipmunk', 'barrel', 'subbutton',
         'blackhole', 'voyager', 'rover', 'scope',
         'gut', 'balloon', 'waterbottle', 'broom', 'sandwich', 'toothpaste', 'stethoscope',
         'duck', 'kitten', 'bunny', 'puppy',
         'bone', 'skeleton', 'marrow', 'stairs', 'detector',
         'arm', 'cactus', 'mosquito', 'skinlayers', 'rhino', 'bathscale',
         'hand', 'ropes', 'puppet', 'piano', 'violin',
         'paintpot', 'mixbowl', 'easel', 'brush', 'fruit',
         'pumpmountain', 'powerline', 'battgauge', 'teakettle', 'windturbine', 'solarpanel',
         'xmastree', 'gift', 'candle', 'wreath', 'xcard', 'datepage', 'sleigh', 'carp', 'bathtub', 'soupbowl', 'church',
         'foilballoon', 'utilpole',
         'goldbar', 'vault', 'shredder', 'passport', 'flagch'}
FULLFRAME = {'space', 'sea', 'rain', 'room', 'hills', 'city'}   # sets: no pop-in sound, fade in

def _R():
    import render
    return render

def draw(cr, it, t, x, y, s, W, H, kfv, t_in):
    R = _R(); k = it['type']
    ink = lambda w, a=1.0: R.ink_stroke(cr, w, a)
    col = lambda c, a=1.0: cr.set_source_rgba(*R.hexc(c, a))
    lw = max(1.5, s * 0.012)

    def ellipse(cx, cy, rx, ry):
        cr.save(); cr.translate(cx, cy); cr.scale(max(0.01, rx), max(0.01, ry)); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()

    def puff(cx, cy, r, c='#f1f3f5', a=1.0, outline=True):
        cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); col(c, a); cr.fill_preserve()
        if outline: cr.set_source_rgba(*R.INK, 0.6 * a); cr.set_line_width(r * 0.12); cr.stroke()
        else: cr.new_path()

    def flames(cx, cy, size, ang=-math.pi / 2, seed=0, alpha=1.0):
        """a cluster of flickering tongues pointing along ang"""
        cr.save(); cr.translate(cx, cy); cr.rotate(ang + math.pi / 2)
        for layer, (c, sc) in enumerate((('#e85d04', 1.0), ('#ffba08', 0.68), ('#fff3b0', 0.38))):
            for j in range(5):
                ph = t * 9 + j * 1.7 + seed; hh = size * sc * (0.75 + 0.25 * math.sin(ph)) * (1.0 if j == 2 else 0.7)
                ww = size * sc * 0.28; ox = (j - 2) * size * sc * 0.16
                cr.move_to(ox - ww, 0); cr.curve_to(ox - ww, -hh * 0.45, ox + math.sin(ph * 1.3) * ww * 0.6, -hh * 0.7, ox + math.sin(ph) * ww * 0.3, -hh)
                cr.curve_to(ox + ww * 0.5, -hh * 0.6, ox + ww, -hh * 0.35, ox + ww, 0); cr.close_path()
                col(c, alpha); cr.fill()
        cr.restore()

    def window_grid(x0, y0, w, h, nx, ny, lit_c='#ffe066', dark='#2b2d42', seed=1):
        rs = np.random.RandomState(seed)
        for i in range(nx):
            for j in range(ny):
                on = rs.rand() < 0.55
                if on and rs.rand() < 0.15: on = (math.sin(t * 0.7 + i * 3 + j) > -0.6)
                cr.rectangle(x0 + (i + 0.2) * w / nx, y0 + (j + 0.2) * h / ny, w / nx * 0.6, h / ny * 0.55); col(lit_c if on else dark, 0.95); cr.fill()

    if k == 'space':
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, *R.hexc(it.get('top', '#070818'))); g.add_color_stop_rgba(1, *R.hexc(it.get('bottom', '#1b1446')))
        cr.rectangle(-W * 0.3, -H * 0.3, W * 1.6, H * 1.6); cr.set_source(g); cr.fill()
        neb = R.hexc(it.get('nebula', '#7b2cbf'))
        for (nx_, ny_, nr) in ((0.25, 0.3, 0.5), (0.8, 0.7, 0.45), (0.6, 0.15, 0.3)):
            rg = cairo.RadialGradient(nx_ * W, ny_ * H, 0, nx_ * W, ny_ * H, nr * W); rg.add_color_stop_rgba(0, neb[0], neb[1], neb[2], 0.28); rg.add_color_stop_rgba(1, neb[0], neb[1], neb[2], 0)
            cr.rectangle(0, 0, W, H); cr.set_source(rg); cr.fill()
        rs = np.random.RandomState(it.get('seed', 3))
        for i in range(140):
            sx, sy, sz = rs.rand() * W, rs.rand() * H, rs.rand(); tw = 0.5 + 0.5 * math.sin(t * (1.5 + sz * 2) + i)
            cr.arc(sx, sy, W * (0.0009 + 0.0022 * sz) * (0.7 + 0.5 * tw), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.35 + 0.6 * tw * sz + 0.1); cr.fill()
        if it.get('shooting', True):
            u = ((t - t_in) * 0.35) % 1.0
            if u < 0.18:
                v = u / 0.18; sx0, sy0 = W * (0.1 + 0.6 * v), H * (0.08 + 0.18 * v)
                g2 = cairo.LinearGradient(sx0, sy0, sx0 - W * 0.12, sy0 - H * 0.04); g2.add_color_stop_rgba(0, 1, 1, 1, 0.9); g2.add_color_stop_rgba(1, 1, 1, 1, 0)
                cr.move_to(sx0, sy0); cr.line_to(sx0 - W * 0.12, sy0 - H * 0.04); cr.set_source(g2); cr.set_line_width(W * 0.003); cr.stroke()

    elif k in ('planet', 'globe'):
        r = s / 2; kind = it.get('kind', 'earth' if k == 'globe' else 'mars'); spin = it.get('spin', 0.04)
        pal = {'mars': ('#c1440e', '#9c2f0a', '#e07a3f', '#ff9e6d'), 'earth': ('#219ebc', '#2d6a4f', '#52b788', '#8ecae6'),
               'moon': ('#ced4da', '#adb5bd', '#e9ecef', '#ffffff'), 'jupiter': ('#e9c46a', '#bc6c25', '#f4a261', '#ffe8d6'),
               'sun': ('#ffbe0b', '#fb8500', '#ffd60a', '#fff3b0')}[kind]
        gc = R.hexc(it.get('glow', {'mars': '#ff9e6d', 'earth': '#8ecae6', 'moon': '#ffffff', 'jupiter': '#ffe8d6', 'sun': '#ffd60a'}[kind]))
        rg = cairo.RadialGradient(x, y, r * 0.9, x, y, r * (1.45 if kind == 'sun' else 1.25)); rg.add_color_stop_rgba(0, gc[0], gc[1], gc[2], 0.55); rg.add_color_stop_rgba(1, gc[0], gc[1], gc[2], 0)
        cr.arc(x, y, r * 1.5, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
        cr.save(); cr.arc(x, y, r, 0, 2 * math.pi); cr.clip()
        col(pal[0]); cr.paint()
        off = ((t - t_in) * spin * 2 * r) % (2 * r * 2)
        rs = np.random.RandomState({'mars': 4, 'earth': 7, 'moon': 2, 'jupiter': 5, 'sun': 8}[kind])
        if kind == 'jupiter':
            for i in range(9):
                yy = y - r + (i + 0.5) * 2 * r / 9; cr.rectangle(x - r, yy - r * 0.07, 2 * r, r * (0.08 + 0.06 * (i % 3))); col(pal[1] if i % 2 else pal[2], 0.8); cr.fill()
            ellipse(x + ((off * 0.6) % (2.6 * r)) - 1.3 * r, y + r * 0.35, r * 0.22, r * 0.12); col('#d62828', 0.85); cr.fill()
        elif kind == 'sun':
            for i in range(14):
                px = x - r + (rs.rand() * 4 * r + off * 0.3) % (2 * r); py = y - r + rs.rand() * 2 * r
                cr.arc(px, py, r * (0.08 + 0.1 * rs.rand()) * (0.8 + 0.2 * math.sin(t * 3 + i)), 0, 2 * math.pi); col(pal[2], 0.7); cr.fill()
        else:
            n = 14 if kind == 'earth' else 14
            for i in range(n):
                bx, by, br = rs.rand() * 4 * r, y - r * 0.85 + rs.rand() * 1.7 * r, r * (0.22 + 0.3 * rs.rand() if kind == 'earth' else 0.05 + 0.14 * rs.rand())
                px = x - r + ((bx + off) % (4 * r)) - r
                if kind == 'earth':   # a continent: a lumpy blob of overlapping circles
                    cr.new_path()
                    for q in range(6):
                        qa = rs.rand() * 6.28; qd = br * 0.55 * rs.rand(); qr = br * (0.35 + 0.35 * rs.rand())
                        cr.new_sub_path(); cr.arc(px + math.cos(qa) * qd, by + math.sin(qa) * qd * 0.7, qr, 0, 2 * math.pi)
                    col(pal[1] if i % 2 else pal[2]); cr.fill()
                else:
                    cr.arc(px, by, br, 0, 2 * math.pi); col(pal[1], 0.9); cr.fill()
                    cr.arc(px - br * 0.15, by - br * 0.15, br * 0.75, 0, 2 * math.pi); col(pal[2], 0.5); cr.fill()
            if kind == 'earth':
                for i in range(5):   # clouds
                    px = x - r + ((rs.rand() * 4 * r + off * 1.6) % (4 * r)) - r; py = y - r + rs.rand() * 2 * r
                    ellipse(px, py, r * 0.25, r * 0.05); cr.set_source_rgba(1, 1, 1, 0.75); cr.fill()
                if kind == 'earth' and k == 'globe' and it.get('grid', True):
                    for la in (-60, -30, 0, 30, 60):
                        yy = y - math.sin(math.radians(la)) * r; hw = math.cos(math.radians(la)) * r
                        cr.move_to(x - hw, yy); cr.line_to(x + hw, yy); cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(r * 0.01); cr.stroke()
                if it.get('band'):
                    l0, l1 = it['band']
                    y0_, y1_ = y - math.sin(math.radians(l1)) * r, y - math.sin(math.radians(l0)) * r
                    cr.rectangle(x - r, y0_, 2 * r, y1_ - y0_); col(it.get('band_color', '#ffbe0b'), 0.5 + 0.15 * math.sin(t * 3)); cr.fill()
                    if it.get('band2'):
                        l0, l1 = it['band2']; y0_, y1_ = y - math.sin(math.radians(l1)) * r, y - math.sin(math.radians(l0)) * r
                        cr.rectangle(x - r, y0_, 2 * r, y1_ - y0_); col(it.get('band_color', '#ffbe0b'), 0.5 + 0.15 * math.sin(t * 3)); cr.fill()
        sh = cairo.RadialGradient(x - r * 0.35, y - r * 0.35, r * 0.2, x, y, r * 1.05)   # light from the upper left
        sh.add_color_stop_rgba(0, 1, 1, 1, 0.18 if kind != 'sun' else 0.3); sh.add_color_stop_rgba(0.6, 0, 0, 0, 0); sh.add_color_stop_rgba(1, 0, 0, 0, 0.0 if kind == 'sun' else 0.38)
        cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source(sh); cr.fill()
        cr.restore()
        cr.arc(x, y, r, 0, 2 * math.pi); ink(max(2, r * 0.025))
        burn = R.clamp(kfv('burn', 0.0))
        if burn > 0.01:   # something burning up on the limb (upper left by default)
            ba = math.radians(it.get('burn_at', 215)); bx, by = x + math.cos(ba) * r * 1.02, y + math.sin(ba) * r * 1.02
            flames(bx, by, r * 0.35 * burn, ang=ba + math.pi, seed=3)

    elif k == 'probe':
        burn = R.clamp(kfv('burn', 0.0)); L = s
        cr.translate(x, y); cr.rotate(math.radians(kfv('angle', it.get('angle', 0))) + math.sin(t * 1.3) * 0.04 * (1 - burn) + math.sin(t * 25) * 0.04 * burn)
        if burn > 0.01:
            gl = cairo.RadialGradient(0, 0, L * 0.1, 0, 0, L * 0.9); gl.add_color_stop_rgba(0, 1, 0.6, 0.1, 0.6 * burn); gl.add_color_stop_rgba(1, 1, 0.3, 0, 0)
            cr.arc(0, 0, L * 0.9, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
            flames(L * 0.28, 0, L * 0.85 * burn, ang=0, seed=1)   # the trail streams out behind (to the right)
        for sgn in (-1, 1):   # solar panels
            cr.move_to(0, sgn * L * 0.12); cr.line_to(0, sgn * L * 0.22); ink(L * 0.02)
            cr.save(); cr.translate(0, sgn * L * 0.36); cr.rotate(sgn * 0.08 * math.sin(t))
            R.round_rect(cr, -L * 0.13, -L * 0.14, L * 0.26, L * 0.28, L * 0.015); col('#3a86ff'); cr.fill_preserve(); ink(L * 0.012)
            for i in (1, 2): cr.move_to(-L * 0.13 + i * L * 0.26 / 3, -L * 0.14); cr.line_to(-L * 0.13 + i * L * 0.26 / 3, L * 0.14)
            for j in (1, 2, 3): cr.move_to(-L * 0.13, -L * 0.14 + j * L * 0.28 / 4); cr.line_to(L * 0.13, -L * 0.14 + j * L * 0.28 / 4)
            cr.set_source_rgba(1, 1, 1, 0.45); cr.set_line_width(L * 0.006); cr.stroke(); cr.restore()
        R.round_rect(cr, -L * 0.13, -L * 0.13, L * 0.26, L * 0.26, L * 0.03)
        gf = cairo.LinearGradient(-L * 0.13, -L * 0.13, L * 0.13, L * 0.13); gf.add_color_stop_rgba(0, *R.hexc('#ffd166')); gf.add_color_stop_rgba(1, *R.hexc('#e09f3e'))
        cr.set_source(gf); cr.fill_preserve(); ink(L * 0.014)
        for i in range(3): cr.move_to(-L * 0.1 + i * L * 0.08, -L * 0.12); cr.line_to(-L * 0.06 + i * L * 0.08, L * 0.12)
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(L * 0.006); cr.stroke()
        cr.move_to(-L * 0.13, 0); cr.line_to(-L * 0.22, 0); ink(L * 0.015)   # dish on the front (left)
        cr.save(); cr.translate(-L * 0.25, 0); cr.scale(0.45, 1); cr.arc(0, 0, L * 0.12, math.pi * 0.5, math.pi * 1.5); cr.restore()
        col('#f1f3f5'); cr.fill_preserve(); ink(L * 0.012)
        if burn > 0.3:   # sparks
            rs = np.random.RandomState(int(t * 20) % 997)
            for i in range(10):
                sx_, sy_ = L * (0.2 + rs.rand() * 0.9), (rs.rand() - 0.5) * L * 0.5
                cr.arc(sx_, sy_, L * 0.012, 0, 2 * math.pi); col('#ffd60a', burn); cr.fill()

    elif k == 'rocket':
        L = s; th = R.clamp(kfv('thrust', it.get('thrust', 1.0)))
        cr.translate(x, y); cr.rotate(math.radians(kfv('angle', it.get('angle', 0))) + math.sin(t * 30) * 0.01 * th)
        if th > 0.01:
            flames(0, L * 0.42, L * 0.6 * th, ang=math.pi / 2, seed=2)
            rs = np.random.RandomState(1)
            for i in range(6):
                u = ((t - t_in) * 1.2 + i / 6) % 1.0
                puff((rs.rand() - 0.5) * L * 0.5 * u, L * (0.6 + u * 0.9), L * (0.07 + 0.2 * u), '#dee2e6', th * (1 - u))
        for sgn in (-1, 1):   # fins
            cr.move_to(sgn * L * 0.1, L * 0.15); cr.line_to(sgn * L * 0.24, L * 0.42); cr.line_to(sgn * L * 0.1, L * 0.36); cr.close_path(); col('#e63946'); cr.fill_preserve(); ink(L * 0.014)
        cr.move_to(0, -L * 0.5); cr.curve_to(L * 0.17, -L * 0.3, L * 0.14, L * 0.2, L * 0.1, L * 0.4); cr.line_to(-L * 0.1, L * 0.4); cr.curve_to(-L * 0.14, L * 0.2, -L * 0.17, -L * 0.3, 0, -L * 0.5)
        cr.close_path(); col('#f1f3f5'); cr.fill_preserve(); ink(L * 0.016)
        cr.move_to(0, -L * 0.5); cr.curve_to(L * 0.09, -L * 0.42, L * 0.12, -L * 0.34, L * 0.13, -L * 0.28); cr.line_to(-L * 0.13, -L * 0.28); cr.curve_to(-L * 0.12, -L * 0.34, -L * 0.09, -L * 0.42, 0, -L * 0.5)
        col('#e63946'); cr.fill_preserve(); ink(L * 0.014)
        cr.arc(0, -L * 0.08, L * 0.065, 0, 2 * math.pi); col('#8ecae6'); cr.fill_preserve(); ink(L * 0.012)
        cr.arc(-L * 0.02, -L * 0.1, L * 0.02, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.8); cr.fill()

    elif k == 'ship':
        L = s; pirate = it.get('pirate', False); face = it.get('facing', 1); rock = it.get('rock', 1.0) * (1 + 2 * R.clamp(kfv('storm', 0.0)))
        cr.translate(x, y + math.sin(t * 1.6 + x) * L * 0.02 * rock); cr.rotate(math.sin(t * 1.3 + x) * 0.05 * rock); cr.scale(face, 1)
        hull = '#4a2c17' if pirate else '#8d5524'; sail = '#2b2d42' if pirate else '#fff8e7'
        for mx, mh in ((-L * 0.18, L * 0.62), (L * 0.1, L * 0.75)):   # masts
            cr.rectangle(mx - L * 0.012, -mh, L * 0.024, mh); col('#5c3a1e'); cr.fill_preserve(); ink(L * 0.008)
            for j, (sw, sh_) in enumerate(((L * 0.17, L * 0.2), (L * 0.14, L * 0.16))):   # square sails that billow
                sy0 = -mh + L * 0.08 + j * L * 0.24; bil = L * 0.03 * (1 + 0.3 * math.sin(t * 2 + j))
                cr.move_to(mx - sw, sy0); cr.line_to(mx + sw, sy0); cr.curve_to(mx + sw + bil, sy0 + sh_ * 0.5, mx + sw + bil, sy0 + sh_ * 0.6, mx + sw, sy0 + sh_)
                cr.line_to(mx - sw, sy0 + sh_); cr.curve_to(mx - sw + bil, sy0 + sh_ * 0.6, mx - sw + bil, sy0 + sh_ * 0.5, mx - sw, sy0); cr.close_path()
                col(sail); cr.fill_preserve(); ink(L * 0.009)
                if pirate and j == 0:   # skull on the main sail
                    cx_, cy_ = mx, sy0 + sh_ * 0.45
                    cr.arc(cx_, cy_ - sh_ * 0.06, sh_ * 0.18, 0, 2 * math.pi); col('#f1f3f5'); cr.fill()
                    for sg in (-1, 1): cr.arc(cx_ + sg * sh_ * 0.07, cy_ - sh_ * 0.07, sh_ * 0.05, 0, 2 * math.pi); col('#2b2d42'); cr.fill()
                    for sg in (-1, 1): cr.move_to(cx_ - sh_ * 0.25, cy_ + sg * sh_ * 0.1 + sh_ * 0.12); cr.line_to(cx_ + sh_ * 0.25, cy_ - sg * sh_ * 0.1 + sh_ * 0.12); cr.set_source_rgba(0.95, 0.95, 0.96, 1); cr.set_line_width(sh_ * 0.06); cr.stroke()
        fx, fy = L * 0.1, -L * 0.75; wv = math.sin(t * 6)   # flag on the main mast, flapping
        cr.move_to(fx, fy); cr.curve_to(fx + L * 0.06, fy - L * 0.02 * wv, fx + L * 0.1, fy + L * 0.02 * wv, fx + L * 0.15, fy + L * 0.005 * wv)
        cr.line_to(fx + L * 0.15, fy + L * 0.08); cr.curve_to(fx + L * 0.1, fy + L * 0.09 + L * 0.02 * wv, fx + L * 0.06, fy + L * 0.06 - L * 0.02 * wv, fx, fy + L * 0.08); cr.close_path()
        col('#1b1712' if pirate else it.get('flag', '#e63946')); cr.fill_preserve(); ink(L * 0.006)
        if pirate: cr.arc(fx + L * 0.075, fy + L * 0.04, L * 0.018, 0, 2 * math.pi); col('#ffffff'); cr.fill()
        cr.move_to(-L * 0.48, -L * 0.08); cr.line_to(L * 0.42, -L * 0.1); cr.curve_to(L * 0.38, L * 0.05, L * 0.3, L * 0.12, L * 0.2, L * 0.13)   # hull, bow to the right
        cr.line_to(-L * 0.35, L * 0.13); cr.curve_to(-L * 0.42, L * 0.08, -L * 0.46, L * 0.0, -L * 0.48, -L * 0.08); cr.close_path()
        col(hull); cr.fill_preserve(); ink(L * 0.012)
        cr.move_to(-L * 0.46, -L * 0.02); cr.line_to(L * 0.39, -L * 0.04); col('#ffbe0b' if not pirate else '#9d0208'); cr.set_line_width(L * 0.02); cr.stroke()
        for i in range(5): cr.arc(-L * 0.3 + i * L * 0.14, L * 0.05, L * 0.022, 0, 2 * math.pi); col('#1b1712'); cr.fill()

    elif k == 'sea':
        storm = R.clamp(kfv('storm', 0.0)); y0 = y; base = R.hexc(it.get('color', '#0077b6'))
        dark = lambda c, f: tuple(max(0, v * f) for v in c[:3])
        for layer in range(4):
            amp = H * (0.008 + 0.006 * layer) * (1 + 3 * storm); wl = W * (0.18 + 0.05 * layer); sp = (0.25 + 0.12 * layer) * (1 + 1.5 * storm)
            yy = y0 + layer * H * 0.045 * (1 + storm * 0.5); f = (1.0 - 0.12 * layer) * (1 - 0.45 * storm) + 0.1 * layer * storm
            c = dark(base, 1.15 - 0.15 * layer if storm < 0.5 else f)
            cr.move_to(-W * 0.3, H * 1.3)
            for i in range(0, 81):
                xx = -W * 0.3 + i * W * 1.6 / 80; cr.line_to(xx, yy + math.sin((xx / wl) * 2 * math.pi + t * sp * 6 + layer) * amp)
            cr.line_to(W * 1.3, H * 1.3); cr.close_path(); cr.set_source_rgba(c[0], c[1], c[2], 1); cr.fill()
            if storm > 0.3 or layer == 0:   # foam crests
                for i in range(0, 81, 4):
                    xx = -W * 0.3 + i * W * 1.6 / 80; ph = (xx / wl) * 2 * math.pi + t * sp * 6 + layer
                    if math.sin(ph) > 0.8: cr.arc(xx, yy + math.sin(ph) * amp - amp * 0.2, W * 0.004 * (1 + storm), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.6 + 0.3 * storm); cr.fill()

    elif k == 'rain':
        n = int(it.get('density', 120)); ang = math.radians(it.get('angle', 15)); rs = np.random.RandomState(2)
        for i in range(n):
            sp = 1.6 + rs.rand(); u = ((t - t_in) * sp + rs.rand()) % 1.0
            rx_, ry_ = rs.rand() * W * 1.3 - W * 0.15 + u * H * math.tan(ang), -H * 0.1 + u * H * 1.2
            cr.move_to(rx_, ry_); cr.line_to(rx_ - math.sin(ang) * H * 0.04, ry_ - math.cos(ang) * H * 0.04)
            cr.set_source_rgba(0.85, 0.92, 1, 0.55); cr.set_line_width(W * 0.0018); cr.stroke()

    elif k == 'flash':
        d = t - t_in
        if d < 0.6:
            cr.set_source_rgba(1, 1, 1, 0.55 * max(0, 1 - d / 0.25)); cr.paint()
            rs = np.random.RandomState(int(t_in * 10) % 97); px, py = x, 0
            cr.move_to(px, py)
            for i in range(7): px += (rs.rand() - 0.5) * W * 0.06; py += y / 7; cr.line_to(px, py)
            cr.set_source_rgba(1, 1, 0.75, max(0, 1 - d / 0.6)); cr.set_line_width(W * 0.008); cr.stroke_preserve()
            cr.set_source_rgba(1, 1, 1, max(0, 1 - d / 0.6)); cr.set_line_width(W * 0.003); cr.stroke()

    elif k == 'city':
        rs = np.random.RandomState(it.get('seed', 4)); base = it.get('color', '#3d405b')
        for row in range(it.get('rows', 2)):
            xx = -W * 0.05; c = R.mix(base, 1.25 - 0.25 * row)
            while xx < W * 1.05:
                bw = W * (0.05 + 0.07 * rs.rand()); bh = H * (0.15 + 0.3 * rs.rand()) * (1.2 - 0.3 * row); top = y - bh + row * H * 0.05
                cr.rectangle(xx, top, bw, H * 1.2); cr.set_source_rgba(*c); cr.fill_preserve(); R.ink_stroke(cr, W * 0.002, 0.6)
                if row == it.get('rows', 2) - 1: window_grid(xx + bw * 0.08, top + bh * 0.06, bw * 0.84, bh * 0.85, max(2, int(bw / (W * 0.018))), max(3, int(bh / (H * 0.04))), seed=abs(int(xx)) % 99991, lit_c='#2b2d42' if R.clamp(kfv('dark', 0.0)) > 0.5 else '#ffe066')
                xx += bw + W * 0.004

    elif k == 'factory':
        L = s; c = it.get('color', '#9c6644')
        for i, cx_ in enumerate((-L * 0.3, -L * 0.08)):   # chimneys + smoke
            cr.rectangle(cx_, -L * 0.75 + y - y, L * 0.09, L * 0.5);
        cr.translate(x, y)
        for i, cx_ in enumerate((-L * 0.32, -L * 0.1)):
            cr.rectangle(cx_, -L * 0.72, L * 0.09, L * 0.5); col('#6c584c'); cr.fill_preserve(); ink(L * 0.01)
            cr.rectangle(cx_, -L * 0.62, L * 0.09, L * 0.04); col('#e63946'); cr.fill()
            if it.get('smoke', True):
                for j in range(5):
                    u = ((t - t_in) * 0.5 + j / 5 + i * 0.3) % 1.0
                    puff(cx_ + L * 0.045 + math.sin(u * 4 + i) * L * 0.04 + u * L * 0.12, -L * 0.72 - u * L * 0.55, L * (0.04 + 0.09 * u), '#ced4da', 1 - u)
        cr.move_to(-L * 0.5, L * 0.2); cr.line_to(-L * 0.5, -L * 0.22)
        for i in range(4): cr.line_to(-L * 0.5 + (i + 1) * L * 0.25, -L * 0.36); cr.line_to(-L * 0.5 + (i + 1) * L * 0.25, -L * 0.22)
        cr.line_to(L * 0.5, L * 0.2); cr.close_path(); col(c); cr.fill_preserve(); ink(L * 0.012)
        for i in range(4):
            R.round_rect(cr, -L * 0.44 + i * L * 0.24, -L * 0.12, L * 0.14, L * 0.12, L * 0.01); col('#ffe066' if (i + int(t * 0.5)) % 3 else '#fff3b0'); cr.fill_preserve(); ink(L * 0.008)
        cr.rectangle(-L * 0.06, L * 0.04, L * 0.12, L * 0.16); col('#495057'); cr.fill_preserve(); ink(L * 0.008)

    elif k == 'building':
        L = s; kind = it.get('kind', 'capitol'); c = it.get('color', '#f1f3f5')
        cr.translate(x, y)
        if kind in ('capitol', 'museum', 'school', 'lab'):
            if kind == 'capitol':   # dome on a drum
                cr.rectangle(-L * 0.14, -L * 0.42, L * 0.28, L * 0.14); col(c); cr.fill_preserve(); ink(L * 0.01)
                for i in range(6): cr.rectangle(-L * 0.12 + i * L * 0.045, -L * 0.4, L * 0.015, L * 0.1); col('#ced4da'); cr.fill()
                cr.arc(0, -L * 0.42, L * 0.15, math.pi, 2 * math.pi); col(c); cr.fill_preserve(); ink(L * 0.01)
                cr.rectangle(-L * 0.012, -L * 0.64, L * 0.024, L * 0.08); col(c); cr.fill_preserve(); ink(L * 0.006)
                fx = -L * 0.0; fy = -L * 0.72; wv = math.sin(t * 6)
                cr.move_to(fx, fy - L * 0.04); cr.line_to(fx, fy + L * 0.06); ink(L * 0.006)
                cr.move_to(fx, fy - L * 0.04); cr.curve_to(fx + L * 0.03, fy - L * 0.04 - L * 0.01 * wv, fx + L * 0.05, fy - L * 0.03 + L * 0.01 * wv, fx + L * 0.08, fy - L * 0.04)
                cr.line_to(fx + L * 0.08, fy); cr.curve_to(fx + L * 0.05, fy + L * 0.01 * wv, fx + L * 0.03, fy - L * 0.01 * wv, fx, fy); cr.close_path(); col(it.get('flag', '#e63946')); cr.fill_preserve(); ink(L * 0.004)
            cr.move_to(-L * 0.42, -L * 0.2); cr.line_to(0, -L * 0.33 if kind != 'capitol' else -L * 0.29); cr.line_to(L * 0.42, -L * 0.2); cr.close_path(); col(c); cr.fill_preserve(); ink(L * 0.01)
            cr.rectangle(-L * 0.4, -L * 0.2, L * 0.8, L * 0.05); col(R.mix(c, 0.92) and c); cr.fill_preserve(); ink(L * 0.01)
            for i in range(7):
                cr.rectangle(-L * 0.37 + i * L * 0.12, -L * 0.15, L * 0.05, L * 0.3); col(c); cr.fill_preserve(); ink(L * 0.007)
            cr.rectangle(-L * 0.45, L * 0.15, L * 0.9, L * 0.06); col(c); cr.fill_preserve(); ink(L * 0.01)
            if kind in ('school', 'lab'):
                cr.arc(0, -L * 0.25, L * 0.035, 0, 2 * math.pi); col('#ffffff'); cr.fill_preserve(); ink(L * 0.006)
        else:   # house
            cr.rectangle(-L * 0.3, -L * 0.2, L * 0.6, L * 0.4); col(c if kind == 'house' and it.get('color') else '#ffd6a5'); cr.fill_preserve(); ink(L * 0.012)
            cr.move_to(-L * 0.38, -L * 0.18); cr.line_to(0, -L * 0.5); cr.line_to(L * 0.38, -L * 0.18); cr.close_path(); col(it.get('roof', '#e63946')); cr.fill_preserve(); ink(L * 0.012)
            cr.rectangle(-L * 0.06, -L * 0.02, L * 0.12, L * 0.22); col('#8d5524'); cr.fill_preserve(); ink(L * 0.008)
            for sx in (-L * 0.2, L * 0.13):
                cr.rectangle(sx, -L * 0.1, L * 0.08, L * 0.08); col('#ffe066'); cr.fill_preserve(); ink(L * 0.006)

    elif k == 'road':
        hh = H * it.get('h', 0.12); cr.rectangle(-W * 0.3, y - hh / 2, W * 1.6, hh); col(it.get('color', '#495057')); cr.fill()
        cr.rectangle(-W * 0.3, y - hh / 2, W * 1.6, H * 0.008); col('#adb5bd'); cr.fill(); cr.rectangle(-W * 0.3, y + hh / 2 - H * 0.008, W * 1.6, H * 0.008); col('#adb5bd'); cr.fill()
        off = ((t - t_in) * it.get('speed', 0.6) * W) % (W * 0.12)
        for i in range(-3, 16):
            cr.rectangle(-W * 0.1 + i * W * 0.12 - off, y - H * 0.005, W * 0.06, H * 0.01); col('#ffd60a'); cr.fill()

    elif k == 'signpost':
        L = s; txt = it.get('text', '')
        cr.rectangle(x - L * 0.03, y - L * 0.2, L * 0.06, L * 0.8); col('#adb5bd'); cr.fill_preserve(); ink(L * 0.012)
        R.round_rect(cr, x - L * 0.45, y - L * 0.55, L * 0.9, L * 0.45, L * 0.05); col(it.get('color', '#2d6a4f')); cr.fill_preserve(); ink(L * 0.02)
        R.round_rect(cr, x - L * 0.4, y - L * 0.5, L * 0.8, L * 0.35, L * 0.035); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(L * 0.015); cr.stroke()
        fs = L * 0.22; R.set_font(cr, fs)
        while txt and cr.text_extents(txt).x_advance > L * 0.72 and fs > L * 0.08: fs *= 0.92; R.set_font(cr, fs)   # long words shrink to fit the board
        R.draw_text(cr, txt, x, y - L * 0.325, fs, it.get('text_color', '#ffffff'), maxw=L * 0.75, shadow=False)

    elif k == 'island':
        L = s; cr.translate(x, y)
        ellipse(0, 0, L * 0.5, L * 0.12); col('#f4d58d'); cr.fill_preserve(); ink(L * 0.01)
        sway = math.sin(t * 1.5) * 0.08
        cr.move_to(-L * 0.05, -L * 0.02); cr.curve_to(-L * 0.04, -L * 0.25, L * 0.05, -L * 0.45, L * 0.08 + sway * L * 0.3, -L * 0.6); col('#8d5524'); cr.set_line_width(L * 0.05); cr.stroke_preserve()
        cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.006); cr.stroke()
        tx, ty = L * 0.08 + sway * L * 0.3, -L * 0.6
        for i in range(6):
            a = -math.pi / 2 + (i - 2.5) * 0.55 + sway
            ex, ey = tx + math.cos(a) * L * 0.3, ty + math.sin(a) * L * 0.18 + L * 0.08
            cr.move_to(tx, ty); cr.curve_to(tx + math.cos(a) * L * 0.1, ty - L * 0.08, ex - math.cos(a) * L * 0.05, ey - L * 0.08, ex, ey)
            cr.curve_to(ex - math.cos(a) * L * 0.1, ey - L * 0.02, tx + math.cos(a) * L * 0.08, ty - L * 0.01, tx, ty); col('#2d6a4f'); cr.fill_preserve(); ink(L * 0.006)
        for i in range(3): cr.arc(tx + (i - 1) * L * 0.03, ty + L * 0.03, L * 0.025, 0, 2 * math.pi); col('#6f4518'); cr.fill()

    elif k == 'tree':
        L = s; cr.translate(x, y); sway = math.sin(t * 1.2 + x) * 0.03
        cr.rectangle(-L * 0.05, -L * 0.3, L * 0.1, L * 0.3); col('#8d5524'); cr.fill_preserve(); ink(L * 0.01)
        cr.rotate(sway)
        if it.get('kind', 'round') == 'pine':
            for i in range(3): cr.move_to(-L * (0.3 - i * 0.06), -L * (0.25 + i * 0.2)); cr.line_to(0, -L * (0.6 + i * 0.2)); cr.line_to(L * (0.3 - i * 0.06), -L * (0.25 + i * 0.2)); cr.close_path(); col(it.get('color', '#2d6a4f')); cr.fill_preserve(); ink(L * 0.01)
        else:
            for (ox, oy, rr) in ((-0.15, -0.45, 0.2), (0.15, -0.45, 0.2), (0, -0.62, 0.24)):
                cr.arc(ox * L, oy * L, rr * L, 0, 2 * math.pi); col(it.get('color', '#52b788')); cr.fill_preserve(); ink(L * 0.01)
            for (ox, oy, rr) in ((-0.15, -0.45, 0.2), (0.15, -0.45, 0.2), (0, -0.62, 0.24)):
                cr.arc(ox * L, oy * L, rr * L * 0.97, 0, 2 * math.pi); col(it.get('color', '#52b788')); cr.fill()

    elif k == 'hills':
        for i, (c, hh, ph) in enumerate(((it.get('color2', '#95d5b2'), 0.0, 0.5), (it.get('color', '#52b788'), H * 0.06, 2.1))):
            cr.move_to(-W * 0.3, H * 1.3)
            for j in range(41):
                xx = -W * 0.3 + j * W * 1.6 / 40; cr.line_to(xx, y + hh + math.sin(xx / W * 5 + ph) * H * 0.04)
            cr.line_to(W * 1.3, H * 1.3); cr.close_path(); col(c); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003, 0.6)

    elif k == 'fire':
        flames(x, y, s, seed=x)
    elif k == 'smoke':
        for j in range(7):
            u = ((t - t_in) * it.get('rate', 0.45) + j / 7) % 1.0
            puff(x + math.sin(u * 5 + j) * s * 0.2 + u * s * 0.3, y - u * s * 1.6, s * (0.12 + 0.3 * u), it.get('color', '#adb5bd'), 1 - u)
    elif k == 'boom':
        d = t - t_in; u = R.clamp(d / 0.5)
        if d < 1.2:
            cr.translate(x, y); r0 = s * (0.2 + 0.8 * R.ease_out(u))
            for layer, (c, f) in enumerate((('#e85d04', 1.0), ('#ffba08', 0.75), ('#fff3b0', 0.45))):
                for i in range(28):
                    a = i * math.pi / 14; rr = r0 * f * (1 if i % 2 == 0 else 0.62)
                    (cr.move_to if i == 0 else cr.line_to)(math.cos(a) * rr, math.sin(a) * rr)
                cr.close_path(); col(c, max(0, 1 - max(0, d - 0.6) / 0.6)); cr.fill()

    elif k == 'room':
        kind = it.get('kind', 'room'); wall = it.get('wall', {'room': '#ffe8d6', 'classroom': '#e9edc9', 'lab': '#e0fbfc', 'office': '#dee2e6', 'studio': '#3d405b', 'bedroom': '#cdb4db', 'library': '#e9d8a6'}[kind])
        fy = y if it.get('y') is not None else H * 0.72
        col(wall); cr.rectangle(-W * 0.3, -H * 0.3, W * 1.6, fy + H * 0.3); cr.fill()
        col(it.get('floor', '#bc8a5f')); cr.rectangle(-W * 0.3, fy, W * 1.6, H); cr.fill()
        for i in range(0, 30): cr.move_to(-W * 0.3 + i * W * 0.08, fy); cr.line_to(-W * 0.3 + i * W * 0.08 - W * 0.04, H * 1.2); cr.set_source_rgba(0, 0, 0, 0.08); cr.set_line_width(W * 0.002); cr.stroke()
        cr.rectangle(-W * 0.3, fy - H * 0.015, W * 1.6, H * 0.015); col('#ffffff'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.002, 0.5)
        if kind == 'classroom':
            R.round_rect(cr, W * 0.12, fy - H * 0.58, W * 0.5, H * 0.38, W * 0.01); col('#8d5524'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.004)
            cr.rectangle(W * 0.135, fy - H * 0.565, W * 0.47, H * 0.35); col('#1b4332'); cr.fill()
            if it.get('board'): R.draw_text(cr, it['board'], W * 0.37, fy - H * 0.39, W * 0.04, '#ffffff', maxw=W * 0.42, shadow=False)
        elif kind == 'lab':
            for row in range(2):
                sy = fy - H * (0.3 + 0.2 * row); cr.rectangle(W * 0.08, sy, W * 0.4, H * 0.015); col('#8d5524'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.002)
                for i in range(5):
                    bx = W * (0.11 + i * 0.08); c_ = ('#06d6a0', '#ff6b6b', '#4cc9f0', '#ffbe0b', '#c77dff')[(i + row) % 5]
                    cr.move_to(bx - W * 0.012, sy); cr.line_to(bx - W * 0.006, sy - H * 0.07); cr.line_to(bx + W * 0.006, sy - H * 0.07); cr.line_to(bx + W * 0.012, sy); cr.close_path()
                    col('#ffffff', 0.7); cr.fill_preserve(); R.ink_stroke(cr, W * 0.002)
                    lvl = 0.5 + 0.1 * math.sin(t * 2 + i); cr.rectangle(bx - W * 0.011, sy - H * 0.035 * lvl, W * 0.022, H * 0.035 * lvl); col(c_, 0.85); cr.fill()
        elif kind == 'studio':   # recording studio: acoustic foam panels and an ON AIR light
            for px0 in (W * 0.04, W * 0.62):
                R.round_rect(cr, px0, fy - H * 0.6, W * 0.3, H * 0.42, W * 0.006); col('#22223b'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003)
                for i in range(6):
                    for j in range(4):
                        cx_, cy_ = px0 + W * 0.025 + i * W * 0.05, fy - H * 0.58 + j * H * 0.1
                        for q in range(3):
                            cr.move_to(cx_ + q * W * 0.015, cy_); cr.line_to(cx_ + q * W * 0.015 + W * 0.0075, cy_ + H * 0.09); cr.line_to(cx_ + q * W * 0.015 + W * 0.015, cy_)
                            cr.close_path(); col('#4a4e69' if (i + j + q) % 2 else '#5c5f7e'); cr.fill()
            if it.get('sign', True):
                on = 0.75 + 0.25 * math.sin(t * 3)
                gl = cairo.RadialGradient(W * 0.48, fy - H * 0.62, 0, W * 0.48, fy - H * 0.62, W * 0.12); gl.add_color_stop_rgba(0, 1, 0.2, 0.25, 0.45 * on); gl.add_color_stop_rgba(1, 1, 0.2, 0.25, 0)
                cr.arc(W * 0.48, fy - H * 0.62, W * 0.12, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
                R.round_rect(cr, W * 0.405, fy - H * 0.66, W * 0.15, H * 0.08, W * 0.01); cr.set_source_rgba(0.9 * on + 0.1, 0.12, 0.2, 1); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003)
                R.draw_text(cr, it.get('sign_text', 'ON AIR'), W * 0.48, fy - H * 0.62, H * 0.04, '#ffffff', shadow=False)
        elif kind == 'bedroom':   # a bed, a poster and a window
            R.round_rect(cr, W * 0.62, fy - H * 0.55, W * 0.22, H * 0.28, W * 0.008); col('#bde0fe'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.004)
            cr.move_to(W * 0.73, fy - H * 0.55); cr.line_to(W * 0.73, fy - H * 0.27); R.ink_stroke(cr, W * 0.004)
            R.round_rect(cr, W * 0.08, fy - H * 0.58, W * 0.13, H * 0.2, W * 0.004); col('#ffbe0b'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003)
            for q in range(3): cr.move_to(W * 0.1, fy - H * (0.53 - q * 0.05)); cr.line_to(W * 0.19, fy - H * (0.53 - q * 0.05)); cr.set_source_rgba(*R.INK, 0.4); cr.set_line_width(W * 0.004); cr.stroke()
            R.round_rect(cr, W * 0.02, fy - H * 0.16, W * 0.32, H * 0.13, W * 0.01); col('#ff8fab'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.004)
            R.round_rect(cr, W * 0.03, fy - H * 0.2, W * 0.08, H * 0.06, W * 0.015); col('#ffffff'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003)
        elif kind == 'library':   # tall bookshelves full of books and a QUIET sign
            rs = np.random.RandomState(11)
            for sx0 in (W * 0.02, W * 0.56):
                R.round_rect(cr, sx0, fy - H * 0.66, W * 0.42, H * 0.66, W * 0.004); col('#7f5539'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003)
                for row in range(4):
                    sy = fy - H * 0.64 + row * H * 0.16; cr.rectangle(sx0 + W * 0.01, sy, W * 0.4, H * 0.14); col('#582f0e'); cr.fill()
                    bx = sx0 + W * 0.012
                    while bx < sx0 + W * 0.4:
                        bw_ = W * (0.012 + 0.012 * rs.rand()); bh_ = H * (0.1 + 0.035 * rs.rand())
                        if bx + bw_ > sx0 + W * 0.405: break
                        cr.rectangle(bx, sy + H * 0.14 - bh_, bw_, bh_); col(['#e63946', '#457b9d', '#2a9d8f', '#e9c46a', '#f4a261', '#6d597a', '#06d6a0', '#ffffff'][rs.randint(8)]); cr.fill_preserve(); R.ink_stroke(cr, W * 0.0012, 0.7)
                        bx += bw_ + W * 0.002
                    cr.rectangle(sx0 + W * 0.005, sy + H * 0.14, W * 0.41, H * 0.02); col('#9c6644'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.0015)
            if it.get('sign', True):
                R.round_rect(cr, W * 0.445, fy - H * 0.62, W * 0.11, H * 0.08, W * 0.008); col('#ffffff'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003)
                R.draw_text(cr, it.get('sign_text', 'QUIET'), W * 0.5, fy - H * 0.58, H * 0.035, '#d62828', shadow=False, maxw=W * 0.1)
        else:   # room / office: a window with sky and a picture frame
            R.round_rect(cr, W * 0.1, fy - H * 0.55, W * 0.24, H * 0.3, W * 0.008); col('#8ecae6'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.004)
            cr.move_to(W * 0.22, fy - H * 0.55); cr.line_to(W * 0.22, fy - H * 0.25); cr.move_to(W * 0.1, fy - H * 0.4); cr.line_to(W * 0.34, fy - H * 0.4); R.ink_stroke(cr, W * 0.004)
            ellipse(W * 0.16 + ((t * 0.01) % 0.2) * W, fy - H * 0.48, W * 0.03, H * 0.015); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
            R.round_rect(cr, W * 0.45, fy - H * 0.52, W * 0.12, H * 0.16, W * 0.005); col('#ffd166'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.004)
            cr.rectangle(W * 0.46, fy - H * 0.505, W * 0.1, H * 0.13); col('#90be6d'); cr.fill()

    elif k == 'desk':
        L = s; cr.translate(x, y)
        cr.rectangle(-L * 0.5, -L * 0.08, L, L * 0.06); col(it.get('color', '#bc8a5f')); cr.fill_preserve(); ink(L * 0.01)
        for sx in (-L * 0.45, L * 0.41): cr.rectangle(sx, -L * 0.02, L * 0.04, L * 0.32); col(R.mix(it.get('color', '#bc8a5f'), 0.8) and it.get('color', '#bc8a5f')); cr.fill_preserve(); ink(L * 0.008)

    elif k == 'chest':
        L = s; op = R.clamp(kfv('open', 0.0)); cr.translate(x, y)
        if op > 0.05:
            gl = cairo.RadialGradient(0, -L * 0.15, 0, 0, -L * 0.15, L * 0.6); gl.add_color_stop_rgba(0, 1, 0.85, 0.2, 0.7 * op); gl.add_color_stop_rgba(1, 1, 0.85, 0.2, 0)
            cr.arc(0, -L * 0.15, L * 0.6, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
        R.round_rect(cr, -L * 0.4, -L * 0.15, L * 0.8, L * 0.4, L * 0.03); col('#8d5524'); cr.fill_preserve(); ink(L * 0.015)
        for sx in (-L * 0.28, L * 0.24): cr.rectangle(sx, -L * 0.15, L * 0.04, L * 0.4); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.006)
        cr.save(); cr.translate(0, -L * 0.15); cr.rotate(-op * 1.9 * 0.5); cr.translate(0, 0)
        cr.move_to(-L * 0.4, 0); cr.curve_to(-L * 0.4, -L * 0.25, L * 0.4, -L * 0.25, L * 0.4, 0); cr.close_path(); col('#9c6644'); cr.fill_preserve(); ink(L * 0.015)
        cr.restore()
        cr.rectangle(-L * 0.05, -L * 0.12, L * 0.1, L * 0.1); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.008)

    elif k == 'crate':
        L = s; cr.translate(x, y)
        cr.rectangle(-L * 0.35, -L * 0.3, L * 0.7, L * 0.6); col('#d4a373'); cr.fill_preserve(); ink(L * 0.015)
        for i in range(1, 4): cr.move_to(-L * 0.35, -L * 0.3 + i * L * 0.15); cr.line_to(L * 0.35, -L * 0.3 + i * L * 0.15)
        cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(L * 0.006); cr.stroke()
        cr.move_to(-L * 0.35, -L * 0.3); cr.line_to(L * 0.35, L * 0.3); cr.set_source_rgba(0.55, 0.36, 0.2, 1); cr.set_line_width(L * 0.05); cr.stroke()
        if it.get('label'): R.draw_text(cr, it['label'], 0, 0, L * 0.12, '#1b1712', box='#ffffff', shadow=False)

    elif k == 'jail':
        ww, hh = it.get('w', 0.3) * W, it.get('h', 0.4) * H
        cr.rectangle(x - ww / 2, y - hh / 2, ww, hh * 0.06); col('#6c757d'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.003)
        for i in range(7):
            bx = x - ww / 2 + (i + 0.5) * ww / 7; cr.rectangle(bx - W * 0.006, y - hh / 2, W * 0.012, hh); col('#868e96'); cr.fill_preserve(); R.ink_stroke(cr, W * 0.002)

    elif k == 'scroll':
        L = s; op = R.clamp(kfv('open', 1.0)); cr.translate(x, y); hh = L * 0.7 * max(0.05, op)
        cr.rectangle(-L * 0.35, -hh / 2, L * 0.7, hh); col('#fefae0'); cr.fill_preserve(); ink(L * 0.012)
        for j in range(int(6 * op)): cr.move_to(-L * 0.25, -hh / 2 + L * 0.08 + j * L * 0.1); cr.line_to(L * 0.2 - (j % 2) * L * 0.1, -hh / 2 + L * 0.08 + j * L * 0.1)
        cr.set_source_rgba(*R.INK, 0.4); cr.set_line_width(L * 0.015); cr.stroke()
        for sy in (-hh / 2, hh / 2): R.round_rect(cr, -L * 0.42, sy - L * 0.05, L * 0.84, L * 0.1, L * 0.05); col('#e9c46a'); cr.fill_preserve(); ink(L * 0.012)

    elif k == 'scale':
        L = s; tip = max(-1, min(1, kfv('tip', 0.0))) + math.sin(t * 2) * 0.03; cr.translate(x, y)
        cr.move_to(-L * 0.2, L * 0.4); cr.line_to(L * 0.2, L * 0.4); cr.line_to(0, L * 0.32); cr.close_path(); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.012)
        cr.rectangle(-L * 0.02, -L * 0.3, L * 0.04, L * 0.65); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.01)
        cr.save(); cr.translate(0, -L * 0.3); cr.rotate(tip * 0.3)
        cr.rectangle(-L * 0.42, -L * 0.015, L * 0.84, L * 0.03); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.01)
        for sx in (-1, 1):
            px = sx * L * 0.4; py = 0
            cr.save(); cr.translate(px, py); cr.rotate(-tip * 0.3)
            cr.move_to(0, 0); cr.line_to(-L * 0.1, L * 0.25); cr.move_to(0, 0); cr.line_to(L * 0.1, L * 0.25); ink(L * 0.006)
            cr.move_to(-L * 0.14, L * 0.25); cr.curve_to(-L * 0.1, L * 0.34, L * 0.1, L * 0.34, L * 0.14, L * 0.25); cr.close_path(); col('#ffd166'); cr.fill_preserve(); ink(L * 0.01)
            cr.restore()
        cr.restore()
        cr.arc(0, -L * 0.3, L * 0.035, 0, 2 * math.pi); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.008)

    elif k == 'head':   # a front x-ray head: skull, brain, one ear cut open (canal, eardrum, 3 bones, cochlea), mouth, vocal cords
        # kf: air 0..1 (blue waves from the mouth around into the ear), bone 0..1 (orange rings through the skull), plug 0..1 (a finger in the ear),
        #     talk 0..1 (mouth + vocal cords vibrate), palate (bool: tiny loudspeaker in the mouth), expr happy/wow/cringe
        L = s; air = R.clamp(kfv('air', 0.0)); bone = R.clamp(kfv('bone', 0.0)); plug = R.clamp(kfv('plug', 0.0)); talk = R.clamp(kfv('talk', 0.0))
        skin = it.get('skin', '#fff6e8'); expr = it.get('expr', 'happy')
        cr.translate(x, y)
        def head_path():
            cr.new_path(); ellipse(0, 0, L * 0.36, L * 0.42); cr.new_sub_path(); cr.rectangle(-L * 0.16, L * 0.25, L * 0.32, L * 0.4)
        cr.rectangle(-L * 0.16, L * 0.25, L * 0.32, L * 0.4); col(skin); cr.fill_preserve(); ink(L * 0.012)   # neck
        for sg in (-1, 1): ellipse(sg * L * 0.37, L * 0.06, L * 0.06, L * 0.1); col(skin); cr.fill_preserve(); ink(L * 0.012)   # ears
        ellipse(0, 0, L * 0.36, L * 0.42); col(skin); cr.fill_preserve(); ink(L * 0.014)
        ellipse(0, -L * 0.03, L * 0.315, L * 0.36); col('#ffe1d6'); cr.fill_preserve(); col('#f3e3c3'); cr.set_line_width(L * 0.035); cr.stroke()   # skull (bone ring)
        ellipse(0, -L * 0.03, L * 0.315, L * 0.36); cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(L * 0.004); cr.stroke()
        ellipse(0, -L * 0.18, L * 0.22, L * 0.15); col('#ffafcc'); cr.fill_preserve(); ink(L * 0.008)   # brain
        for q in range(5):
            bx = -L * 0.16 + q * L * 0.08; cr.move_to(bx, -L * 0.26); cr.curve_to(bx + L * 0.04, -L * 0.22, bx - L * 0.03, -L * 0.16, bx + L * 0.02, -L * 0.1)
        cr.move_to(0, -L * 0.32); cr.line_to(0, -L * 0.05); cr.set_source_rgba(0.75, 0.3, 0.45, 0.6); cr.set_line_width(L * 0.006); cr.stroke()
        # eyes + brows
        for sg in (-1, 1):
            ex = sg * L * 0.11
            if expr == 'wow': ellipse(ex, L * 0.03, L * 0.035, L * 0.045); col('#ffffff'); cr.fill_preserve(); ink(L * 0.006); cr.arc(ex, L * 0.035, L * 0.018, 0, 2 * math.pi); col('#1b1712'); cr.fill()
            elif expr == 'cringe': cr.move_to(ex - L * 0.03, L * 0.02); cr.line_to(ex + L * 0.03 * sg, L * 0.035); cr.line_to(ex - L * 0.03, L * 0.05); ink(L * 0.01)
            else: cr.arc(ex, L * 0.035, L * 0.022, 0, 2 * math.pi); col('#1b1712'); cr.fill()
            cr.move_to(ex - L * 0.04, -L * 0.03 - (L * 0.02 if expr == 'wow' else 0)); cr.line_to(ex + L * 0.04, -L * 0.035 - (L * 0.02 if expr == 'wow' else 0) + (sg * L * 0.015 if expr == 'cringe' else 0)); ink(L * 0.009)
        # mouth: opens with talk (fast flutter = humming / speaking)
        mo = talk * (0.55 + 0.45 * abs(math.sin(t * 11)))
        if mo > 0.05 or expr == 'wow': ellipse(0, L * 0.2, L * 0.07, L * (0.02 + 0.045 * max(mo, 0.6 if expr == 'wow' else 0))); col('#7a1f2b'); cr.fill_preserve(); ink(L * 0.009)
        elif expr == 'cringe':
            cr.move_to(-L * 0.07, L * 0.2)
            for q in range(1, 7): cr.line_to(-L * 0.07 + q * L * 0.0233, L * 0.2 + (L * 0.012 if q % 2 else -L * 0.012))
            ink(L * 0.009)
        else: cr.arc(0, L * 0.17, L * 0.07, 0.25 * math.pi, 0.75 * math.pi); ink(L * 0.01)
        if it.get('palate'):   # a tiny loudspeaker on the roof of the mouth (the JAIST study)
            R.round_rect(cr, -L * 0.035, L * 0.135, L * 0.07, L * 0.035, L * 0.006); col('#343a40'); cr.fill_preserve(); ink(L * 0.005)
            cr.arc(0, L * 0.152, L * 0.012 * (1 + 0.15 * math.sin(t * 25)), 0, 2 * math.pi); col('#adb5bd'); cr.fill()
        # vocal cords in the throat: a little V that buzzes
        vb = talk * math.sin(t * 60) * L * 0.006
        for sg in (-1, 1): cr.move_to(sg * L * 0.05, L * 0.42); cr.line_to(sg * (L * 0.012 + vb), L * 0.5); col('#e63946'); cr.set_line_width(L * 0.012); cr.stroke()
        # the cut-open right ear: canal -> eardrum -> 3 tiny bones -> cochlea
        R.round_rect(cr, L * 0.27, L * 0.035, L * 0.15, L * 0.05, L * 0.02); col('#ff9b85'); cr.fill_preserve(); ink(L * 0.006)
        sig = max(air, bone)
        dr = math.sin(t * 30) * L * 0.006 * sig
        cr.move_to(L * 0.275 + dr, L * 0.03); cr.curve_to(L * 0.265 + dr, L * 0.05, L * 0.265 + dr, L * 0.07, L * 0.275 + dr, L * 0.09); col('#c9184a'); cr.set_line_width(L * 0.01); cr.stroke()
        for q, (bx, by_) in enumerate(((0.258, 0.06), (0.243, 0.055), (0.228, 0.062))):
            cr.arc(L * bx, L * by_ + math.sin(t * 30 + q) * L * 0.002 * sig, L * 0.008, 0, 2 * math.pi); col('#f3e3c3'); cr.fill_preserve(); ink(L * 0.003)
        cx_, cy_ = L * 0.19, L * 0.06
        if sig > 0.02:
            gl = cairo.RadialGradient(cx_, cy_, 0, cx_, cy_, L * 0.08); gl.add_color_stop_rgba(0, 1, 0.85, 0.2, 0.8 * sig * (0.7 + 0.3 * math.sin(t * 8))); gl.add_color_stop_rgba(1, 1, 0.85, 0.2, 0)
            cr.arc(cx_, cy_, L * 0.08, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
        cr.arc(cx_, cy_, L * 0.032, 0, 2 * math.pi); col('#ff8fab'); cr.fill_preserve(); ink(L * 0.005)
        cr.move_to(cx_, cy_)
        for q in range(40):
            a = q * 0.38; rr = L * 0.003 + q * L * 0.0007; cr.line_to(cx_ + math.cos(a) * rr, cy_ + math.sin(a) * rr)
        ink(L * 0.004)
        # bone road: orange rings spreading from the vocal cords, inside the head only
        if bone > 0.01:
            cr.save(); head_path(); cr.clip()
            for q in range(5):
                u = ((t - t_in) * 0.7 + q / 5) % 1.0; rr = L * (0.04 + 0.62 * u)
                cr.new_path(); cr.arc(0, L * 0.46, rr, 0, 2 * math.pi); cr.set_source_rgba(1, 0.45, 0.05, bone * 0.85 * (1 - u)); cr.set_line_width(L * 0.018); cr.stroke()
            cr.restore()
        # air road: blue wave packets from the mouth, out around the cheek, into the ear canal
        if air > 0.01:
            path = [(L * 0.05, L * 0.2), (L * 0.3, L * 0.26), (L * 0.52, L * 0.2), (L * 0.55, L * 0.06), (L * 0.42, L * 0.06), (L * 0.29, L * 0.06)]
            segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:])]; tot = sum(segs)
            for q in range(4):
                u = ((t - t_in) * 0.45 + q / 4) % 1.0; d = u * tot; j = 0
                while j < len(segs) - 1 and d > segs[j]: d -= segs[j]; j += 1
                (ax, ay), (bx, by_) = path[j], path[j + 1]; f = d / segs[j]; px, py = ax + (bx - ax) * f, ay + (by_ - ay) * f
                ang = math.atan2(by_ - ay, bx - ax)
                for w_ in range(3):
                    cr.new_path(); cr.arc(px - math.cos(ang) * w_ * L * 0.018, py - math.sin(ang) * w_ * L * 0.018, L * 0.03, ang - 0.8, ang + 0.8)
                    cr.set_source_rgba(0.23, 0.53, 1, air * (1 - 0.25 * w_)); cr.set_line_width(L * 0.009); cr.stroke()
        # a finger plugging the ear; trapped low sound bouncing in the closed canal
        if plug > 0.01:
            fx = L * (0.75 - 0.33 * plug)
            R.round_rect(cr, fx, L * 0.025, L * 0.4, L * 0.07, L * 0.035); col(skin); cr.fill_preserve(); ink(L * 0.01)
            R.round_rect(cr, fx + L * 0.01, L * 0.035, L * 0.05, L * 0.05, L * 0.015); col('#ffd6cc'); cr.fill_preserve(); ink(L * 0.005)
            if plug > 0.8 and bone > 0.1:
                for q in range(3):
                    bx = L * 0.28 + abs(math.sin(t * 6 + q)) * L * 0.1; cr.new_path(); cr.arc(bx, L * 0.06, L * 0.018, -1.0, 1.0)
                    cr.set_source_rgba(1, 0.45, 0.05, bone); cr.set_line_width(L * 0.007); cr.stroke()

    elif k == 'ear':   # big cross-section of the ear: outer ear, canal, eardrum, hammer/anvil/stirrup, cochlea, nerve to the brain
        # kf wave 0..1 (sound arriving through the canal), stage 0..4 highlights the part being explained (0 none, 1 canal, 2 eardrum, 3 bones, 4 cochlea)
        L = s; wv = R.clamp(kfv('wave', 0.0)); stage = int(round(kfv('stage', 0)))
        cr.translate(x, y)
        R.round_rect(cr, -L * 0.2, -L * 0.3, L * 0.7, L * 0.6, L * 0.06); col('#f3e3c3'); cr.fill_preserve(); ink(L * 0.008)   # bone around the middle/inner ear
        for q in range(14):
            rs_ = (q * 37) % 11; cr.arc(-L * 0.15 + (q * 0.047 % 0.62) * L, -L * 0.25 + (rs_ / 11) * L * 0.5, L * 0.006, 0, 2 * math.pi); cr.set_source_rgba(*R.INK, 0.15); cr.fill()
        cr.move_to(-L * 0.5, -L * 0.32); cr.curve_to(-L * 0.62, -L * 0.1, -L * 0.6, L * 0.2, -L * 0.45, L * 0.32)   # outer ear
        cr.curve_to(-L * 0.4, L * 0.15, -L * 0.42, L * 0.08, -L * 0.38, L * 0.05); cr.line_to(-L * 0.38, -L * 0.05); cr.curve_to(-L * 0.42, -L * 0.15, -L * 0.4, -L * 0.25, -L * 0.5, -L * 0.32)
        cr.close_path(); col('#ffd6c2'); cr.fill_preserve(); ink(L * 0.01)
        cr.rectangle(-L * 0.38, -L * 0.065, L * 0.33, L * 0.13); col('#ff9b85' if stage != 1 else '#ffd60a'); cr.fill()   # canal
        cr.move_to(-L * 0.38, -L * 0.065); cr.line_to(-L * 0.05, -L * 0.065); cr.move_to(-L * 0.38, L * 0.065); cr.line_to(-L * 0.05, L * 0.065); ink(L * 0.008)
        bul = math.sin(t * 14) * L * 0.012 * wv   # eardrum wiggles
        cr.move_to(-L * 0.05, -L * 0.09); cr.curve_to(-L * 0.05 + bul, -L * 0.03, -L * 0.05 + bul, L * 0.03, -L * 0.05, L * 0.09)
        col('#c9184a' if stage != 2 else '#ffd60a'); cr.set_line_width(L * 0.02); cr.stroke()
        rk = math.sin(t * 14) * 0.15 * wv   # the three tiny bones rock
        bc = '#fff8e7' if stage != 3 else '#ffd60a'
        cr.save(); cr.translate(-L * 0.03, -L * 0.02); cr.rotate(rk)   # hammer
        R.round_rect(cr, -L * 0.01, -L * 0.07, L * 0.03, L * 0.1, L * 0.012); col(bc); cr.fill_preserve(); ink(L * 0.005)
        cr.arc(L * 0.015, -L * 0.075, L * 0.025, 0, 2 * math.pi); col(bc); cr.fill_preserve(); ink(L * 0.005); cr.restore()
        cr.save(); cr.translate(L * 0.04, -L * 0.06); cr.rotate(-rk)   # anvil
        cr.arc(0, 0, L * 0.03, 0, 2 * math.pi); col(bc); cr.fill_preserve(); ink(L * 0.005)
        R.round_rect(cr, -L * 0.005, 0, L * 0.02, L * 0.08, L * 0.008); col(bc); cr.fill_preserve(); ink(L * 0.005); cr.restore()
        cr.save(); cr.translate(L * 0.09, L * 0.03 + math.sin(t * 14) * L * 0.004 * wv)   # stirrup
        cr.move_to(-L * 0.04, -L * 0.01); cr.line_to(0, -L * 0.04); cr.line_to(L * 0.0, L * 0.04); cr.close_path(); col(bc); cr.fill_preserve(); ink(L * 0.005)
        R.round_rect(cr, -L * 0.005, -L * 0.045, L * 0.02, L * 0.09, L * 0.006); col(bc); cr.fill_preserve(); ink(L * 0.005); cr.restore()
        cx_, cy_, cr_ = L * 0.27, L * 0.02, L * 0.13   # cochlea: the snail
        if wv > 0.02 or stage == 4:
            gl = cairo.RadialGradient(cx_, cy_, 0, cx_, cy_, cr_ * 1.6); g_ = max(wv, 0.6 if stage == 4 else 0); gl.add_color_stop_rgba(0, 1, 0.85, 0.2, 0.7 * g_); gl.add_color_stop_rgba(1, 1, 0.85, 0.2, 0)
            cr.arc(cx_, cy_, cr_ * 1.6, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
        cr.arc(cx_, cy_, cr_, 0, 2 * math.pi); col('#ff8fab'); cr.fill_preserve(); ink(L * 0.01)
        cr.move_to(cx_, cy_)
        for q in range(60):
            a = q * 0.3 + t * 0.6 * wv; rr = cr_ * (0.05 + q * 0.0155); cr.line_to(cx_ + math.cos(a) * rr, cy_ + math.sin(a) * rr)
        ink(L * 0.009)
        cr.move_to(cx_ + cr_, cy_ - L * 0.02); cr.curve_to(L * 0.48, -L * 0.05, L * 0.5, -L * 0.2, L * 0.6, -L * 0.28); col('#ffd166'); cr.set_line_width(L * 0.025); cr.stroke_preserve(); cr.set_source_rgba(*R.INK, 0.5); cr.set_line_width(L * 0.004); cr.stroke()
        if wv > 0.3:   # signals racing to the brain
            for q in range(3):
                u = ((t - t_in) * 1.4 + q / 3) % 1.0; px = cx_ + cr_ + (L * 0.6 - cx_ - cr_) * u; py = cy_ - L * 0.02 - (L * 0.26) * u ** 1.3
                cr.arc(px, py, L * 0.014, 0, 2 * math.pi); col('#ffffff', wv); cr.fill_preserve(); ink(L * 0.003)
        if wv > 0.01:   # sound waves travelling down the canal
            for q in range(4):
                u = ((t - t_in) * 0.8 + q / 4) % 1.0; px = -L * 0.65 + u * L * 0.58
                cr.new_path(); cr.arc(px - L * 0.04, 0, L * 0.07, -0.7, 0.7); cr.set_source_rgba(0.23, 0.53, 1, wv * (0.4 + 0.6 * (1 - abs(u - 0.5) * 2))); cr.set_line_width(L * 0.012); cr.stroke()

    elif k == 'mic':   # studio condenser microphone on a desk stand, pop filter; live kf 0..1: red light on, waves going in
        L = s; live = R.clamp(kfv('live', 0.0)); cr.translate(x, y)
        ellipse(0, L * 0.5, L * 0.18, L * 0.04); col('#343a40'); cr.fill_preserve(); ink(L * 0.01)
        cr.rectangle(-L * 0.015, L * 0.1, L * 0.03, L * 0.4); col('#6c757d'); cr.fill_preserve(); ink(L * 0.008)
        cr.arc(0, -L * 0.05, L * 0.13, 0.15 * math.pi, 0.85 * math.pi); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.02); cr.stroke()   # shock mount
        R.round_rect(cr, -L * 0.09, -L * 0.42, L * 0.18, L * 0.5, L * 0.09); col('#2b2d42'); cr.fill_preserve(); ink(L * 0.012)
        cr.save(); R.round_rect(cr, -L * 0.09, -L * 0.42, L * 0.18, L * 0.26, L * 0.09); cr.clip()
        col('#adb5bd'); cr.paint()
        for q in range(12): cr.move_to(-L * 0.1 + q * L * 0.02, -L * 0.44); cr.line_to(-L * 0.1 + q * L * 0.02, -L * 0.15)
        for q in range(14): cr.move_to(-L * 0.1, -L * 0.42 + q * L * 0.02); cr.line_to(L * 0.1, -L * 0.42 + q * L * 0.02)
        cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(L * 0.004); cr.stroke()
        gx = -L * 0.06 + ((t * 0.4) % 1.0) * L * 0.12; cr.rectangle(gx, -L * 0.42, L * 0.02, L * 0.26); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()
        cr.restore()
        R.round_rect(cr, -L * 0.09, -L * 0.42, L * 0.18, L * 0.5, L * 0.09); ink(L * 0.012)
        cr.rectangle(-L * 0.09, -L * 0.17, L * 0.18, L * 0.025); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.005)
        cr.arc(0, -L * 0.05, L * 0.018, 0, 2 * math.pi); cr.set_source_rgba(1, 0.15 + 0.0 * live, 0.2, 0.25 + 0.75 * live * (0.7 + 0.3 * math.sin(t * 6))); cr.fill_preserve(); ink(L * 0.004)
        if it.get('pop', True):   # pop filter on a gooseneck to the left
            fx = -L * 0.32 * it.get('pop_side', 1)
            cr.move_to(0, L * 0.25); cr.curve_to(fx * 0.3, L * 0.3, fx, L * 0.15, fx, -L * 0.15); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.012); cr.stroke()
            ellipse(fx, -L * 0.28, L * 0.05, L * 0.14); cr.set_source_rgba(0.1, 0.1, 0.12, 0.55); cr.fill_preserve(); ink(L * 0.012)
        if live > 0.01:
            for q in range(3):
                u = ((t - t_in) * 0.9 + q / 3) % 1.0; px = -L * 0.6 * it.get('pop_side', 1) * (1 - u)
                cr.new_path(); cr.arc(px, -L * 0.3, L * 0.07, -0.7, 0.7) if it.get('pop_side', 1) > 0 else cr.arc(px, -L * 0.3, L * 0.07, math.pi - 0.7, math.pi + 0.7)
                cr.set_source_rgba(0.23, 0.53, 1, live * (1 - u)); cr.set_line_width(L * 0.015); cr.stroke()

    elif k == 'phone':   # smartphone with a voice recorder app; mode rec (red button pulses, timer runs, live waveform) or play (progress)
        L = s; mode = it.get('mode', 'rec'); cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)) + math.sin(t * 1.4) * 0.02)
        pw, ph = L * 0.5, L
        R.round_rect(cr, -pw / 2, -ph / 2, pw, ph, L * 0.07); col('#1b1712'); cr.fill_preserve(); ink(L * 0.012)
        R.round_rect(cr, -pw / 2 + L * 0.025, -ph / 2 + L * 0.03, pw - L * 0.05, ph - L * 0.06, L * 0.05); col('#14213d'); cr.fill()
        R.round_rect(cr, -L * 0.06, -ph / 2 + L * 0.04, L * 0.12, L * 0.025, L * 0.012); col('#000000'); cr.fill()
        el = max(0.0, t - t_in); sec = int(el) % 60
        R.draw_text(cr, f'0:{sec:02d}' if mode == 'rec' else '0:07', 0, -ph * 0.3, L * 0.07, '#ffffff', shadow=False)
        nb = 13
        for q in range(nb):
            bx = -pw * 0.38 + q * pw * 0.76 / (nb - 1)
            if mode == 'rec': hh = L * (0.03 + 0.12 * abs(math.sin(t * 7 + q * 1.3)) * abs(math.sin(t * 2.3 + q)))
            else: hh = L * (0.03 + 0.1 * abs(math.sin(q * 1.7)))
            played = mode == 'play' and q / nb < ((t - t_in) * 0.15) % 1.0
            R.round_rect(cr, bx - L * 0.01, -hh / 2 - ph * 0.02, L * 0.02, hh, L * 0.01); col('#ff4d6d' if mode == 'rec' else ('#06d6a0' if played else '#8d99ae')); cr.fill()
        if mode == 'rec':
            pu = 1 + 0.12 * math.sin(t * 5)
            cr.arc(0, ph * 0.3, L * 0.09 * pu, 0, 2 * math.pi); col('#ffffff', 0.25); cr.fill()
            cr.arc(0, ph * 0.3, L * 0.07, 0, 2 * math.pi); col('#e63946'); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(L * 0.012); cr.stroke()
        else:
            cr.arc(0, ph * 0.3, L * 0.08, 0, 2 * math.pi); col('#06d6a0'); cr.fill()
            cr.move_to(-L * 0.025, ph * 0.3 - L * 0.04); cr.line_to(L * 0.045, ph * 0.3); cr.line_to(-L * 0.025, ph * 0.3 + L * 0.04); cr.close_path(); col('#ffffff'); cr.fill()
            cr.rectangle(-pw * 0.38, ph * 0.12, pw * 0.76, L * 0.012); col('#8d99ae'); cr.fill()
            cr.rectangle(-pw * 0.38, ph * 0.12, pw * 0.76 * (((t - t_in) * 0.15) % 1.0), L * 0.012); col('#06d6a0'); cr.fill()

    elif k == 'speaker':   # a loudspeaker box; loud kf 0..1: the woofer pumps and sound rings come out of the front
        L = s; loud = R.clamp(kfv('loud', 0.6)); face = it.get('facing', 1); cr.translate(x, y)
        R.round_rect(cr, -L * 0.25, -L * 0.42, L * 0.5, L * 0.84, L * 0.04); col(it.get('color', '#6f4518')); cr.fill_preserve(); ink(L * 0.014)
        R.round_rect(cr, -L * 0.21, -L * 0.38, L * 0.42, L * 0.76, L * 0.03); col('#2b2d42'); cr.fill()
        cr.arc(0, -L * 0.22, L * 0.07, 0, 2 * math.pi); col('#495057'); cr.fill_preserve(); ink(L * 0.008)
        cr.arc(0, -L * 0.22, L * 0.03, 0, 2 * math.pi); col('#adb5bd'); cr.fill()
        pump = 1 + 0.07 * loud * math.sin(t * 22)
        cr.arc(0, L * 0.12, L * 0.17 * pump, 0, 2 * math.pi); col('#343a40'); cr.fill_preserve(); ink(L * 0.01)
        cr.arc(0, L * 0.12, L * 0.12 * pump, 0, 2 * math.pi); col('#495057'); cr.fill()
        cr.arc(0, L * 0.12, L * 0.05 * pump, 0, 2 * math.pi); col('#6c757d'); cr.fill_preserve(); ink(L * 0.006)
        if loud > 0.05:
            for q in range(3):
                u = ((t - t_in) * 1.1 + q / 3) % 1.0; rr = L * (0.25 + 0.45 * u)
                cr.new_path(); cr.arc(0, 0, rr, -0.6, 0.6) if face > 0 else cr.arc(0, 0, rr, math.pi - 0.6, math.pi + 0.6)
                cr.set_source_rgba(1, 0.75, 0.04, loud * (1 - u)); cr.set_line_width(L * 0.025); cr.stroke()

    elif k == 'chipmunk':   # a cartoon chipmunk; talk kf 0..1 makes it chatter (fast mouth + bounce); facing 1 right / -1 left
        L = s; talk = R.clamp(kfv('talk', 0.0)); face = it.get('facing', 1)
        hop = abs(math.sin(t * 14)) * L * 0.03 * talk
        cr.translate(x, y - hop); cr.scale(face, 1)
        cr.move_to(-L * 0.15, L * 0.2); cr.curve_to(-L * 0.55, L * 0.15, -L * 0.6, -L * 0.45, -L * 0.25, -L * 0.4 + math.sin(t * 3) * L * 0.03)   # bushy tail
        cr.curve_to(-L * 0.4, -L * 0.25, -L * 0.35, L * 0.0, -L * 0.1, L * 0.1); cr.close_path(); col('#9c6644'); cr.fill_preserve(); ink(L * 0.015)
        ellipse(0, L * 0.12, L * 0.2, L * 0.24); col('#b5703a'); cr.fill_preserve(); ink(L * 0.015)
        ellipse(L * 0.03, L * 0.16, L * 0.11, L * 0.16); col('#ffe8d6'); cr.fill()
        for q in (-1, 1): cr.move_to(-L * 0.12 + q * L * 0.03, -L * 0.04); cr.curve_to(-L * 0.17 + q * L * 0.03, L * 0.08, -L * 0.16 + q * L * 0.03, L * 0.2, -L * 0.12 + q * L * 0.03, L * 0.3)
        cr.set_source_rgba(*R.hexc('#3d2b1f')); cr.set_line_width(L * 0.025); cr.stroke()
        hx, hy = L * 0.06, -L * 0.2
        for q in (-1, 1): cr.arc(hx + q * L * 0.12, hy - L * 0.15, L * 0.06, 0, 2 * math.pi); col('#b5703a'); cr.fill_preserve(); ink(L * 0.012)
        ellipse(hx, hy, L * 0.2, L * 0.17); col('#b5703a'); cr.fill_preserve(); ink(L * 0.015)
        for q in (-1, 1): ellipse(hx + q * L * 0.11, hy + L * 0.07, L * 0.08, L * 0.06); col('#ffe8d6'); cr.fill()   # puffy cheeks
        cr.move_to(hx - L * 0.03, hy - L * 0.16); cr.line_to(hx - L * 0.03, hy - L * 0.02); cr.move_to(hx + L * 0.03, hy - L * 0.16); cr.line_to(hx + L * 0.03, hy - L * 0.02)
        cr.set_source_rgba(*R.hexc('#3d2b1f')); cr.set_line_width(L * 0.018); cr.stroke()
        for q in (-1, 1):
            cr.arc(hx + q * L * 0.08, hy - L * 0.02, L * 0.04, 0, 2 * math.pi); col('#ffffff'); cr.fill_preserve(); ink(L * 0.006)
            cr.arc(hx + q * L * 0.08 + L * 0.01, hy - L * 0.015, L * 0.022, 0, 2 * math.pi); col('#1b1712'); cr.fill()
        cr.arc(hx, hy + L * 0.04, L * 0.02, 0, 2 * math.pi); col('#3d2b1f'); cr.fill()
        mo = talk * abs(math.sin(t * 18))
        ellipse(hx, hy + L * 0.09, L * 0.035, L * (0.008 + 0.035 * mo)); col('#7a1f2b'); cr.fill_preserve(); ink(L * 0.006)
        cr.rectangle(hx - L * 0.015, hy + L * 0.075, L * 0.03, L * 0.02); col('#ffffff'); cr.fill()   # buck teeth

    elif k == 'barrel':   # a wooden barrel (e.g. over someone's head: "talking with your head in a barrel"); shake kf 0..1 makes it rattle
        L = s; sh = R.clamp(kfv('shake', 0.0)); cr.translate(x + math.sin(t * 40) * L * 0.015 * sh, y); cr.rotate(math.sin(t * 23) * 0.03 * sh)
        cr.move_to(-L * 0.32, -L * 0.45); cr.curve_to(-L * 0.42, -L * 0.15, -L * 0.42, L * 0.15, -L * 0.32, L * 0.45); cr.line_to(L * 0.32, L * 0.45)
        cr.curve_to(L * 0.42, L * 0.15, L * 0.42, -L * 0.15, L * 0.32, -L * 0.45); cr.close_path(); col('#b5703a'); cr.fill_preserve(); ink(L * 0.02)
        for q in range(1, 6):
            xx = -L * 0.32 + q * L * 0.107; cr.move_to(xx, -L * 0.45); cr.curve_to(xx * 1.25, -L * 0.15, xx * 1.25, L * 0.15, xx, L * 0.45)
        cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(L * 0.008); cr.stroke()
        for yy, ww in ((-L * 0.3, 0.36), (L * 0.3, 0.36), (0, 0.4)):
            cr.move_to(-L * ww, yy); cr.curve_to(-L * ww * 0.5, yy + L * 0.03, L * ww * 0.5, yy + L * 0.03, L * ww, yy); cr.set_source_rgba(*R.hexc('#495057')); cr.set_line_width(L * 0.05); cr.stroke()

    elif k == 'subbutton':   # the mid-video subscribe gag: a big red button (text: SUBSCRIBE / ODBERAŤ) that gets pressed, turns grey, and a bell rings
        L = s; pr = R.clamp(kfv('press', 0.0)); cr.translate(x, y)
        sq = 1 - 0.12 * math.sin(math.pi * min(1, pr * 2)) if pr < 0.5 else 1.0
        cr.save(); cr.scale(1, sq)
        R.round_rect(cr, -L * 0.5 + L * 0.02, -L * 0.13 + L * 0.03, L, L * 0.26, L * 0.06); cr.set_source_rgba(0, 0, 0, 0.25); cr.fill()
        R.round_rect(cr, -L * 0.5, -L * 0.13, L, L * 0.26, L * 0.06); col('#e63946' if pr < 0.5 else '#adb5bd'); cr.fill_preserve(); ink(L * 0.015)
        fs = L * 0.11; R.set_font(cr, fs); txt = it.get('text', 'SUBSCRIBE')
        while cr.text_extents(txt).x_advance > L * 0.82 and fs > L * 0.05: fs *= 0.93; R.set_font(cr, fs)
        R.draw_text(cr, txt, 0, 0, fs, '#ffffff', shadow=False); cr.restore()
        ring = R.clamp(kfv('bell', 0.0)); bx, by = -L * 0.64, -L * 0.12   # the bell, left of the button (Nori usually stands on the right)
        cr.save(); cr.translate(bx, by); cr.rotate(math.sin(t * 18) * 0.45 * ring)
        cr.move_to(-L * 0.08, L * 0.07); cr.curve_to(-L * 0.08, -L * 0.1, L * 0.08, -L * 0.1, L * 0.08, L * 0.07); cr.close_path(); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.012)
        cr.arc(0, L * 0.09, L * 0.025, 0, 2 * math.pi); col('#ffbe0b'); cr.fill_preserve(); ink(L * 0.008); cr.restore()
        if ring > 0.05:
            for sg in (-1, 1):
                for q in range(2): cr.new_path(); cr.arc(bx, by, L * (0.13 + 0.05 * q), (-0.5 if sg > 0 else math.pi - 0.5) , (0.5 if sg > 0 else math.pi + 0.5)); cr.set_source_rgba(*R.INK, ring * (0.8 - 0.3 * q)); cr.set_line_width(L * 0.01); cr.stroke()

    elif k == 'blackhole':   # black hole in a glowing gas cloud: spinning accretion disk, photon ring, pressure ripples through the gas
        L = s; rip = R.clamp(kfv('ripple', it.get('ripple', 1.0))); tilt = it.get('tilt', 0.32); cr.translate(x, y)
        if it.get('gas', True):   # the hot gas of the cluster
            gcol = R.hexc(it.get('gas_color', '#9d4edd'))
            for (gx, gy, gr) in ((0, 0, 0.62), (-0.22, -0.12, 0.38), (0.25, 0.14, 0.4), (0.05, 0.25, 0.3)):
                rg = cairo.RadialGradient(gx * L, gy * L, 0, gx * L, gy * L, gr * L); rg.add_color_stop_rgba(0, gcol[0], gcol[1], gcol[2], 0.55); rg.add_color_stop_rgba(1, gcol[0], gcol[1], gcol[2], 0)
                cr.arc(gx * L, gy * L, gr * L, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
            if rip > 0.01:   # pressure waves: bright and dark rings rolling outward through the gas
                for q in range(5):
                    u = ((t - t_in) * 0.45 + q / 5) % 1.0; rr = L * (0.12 + 0.5 * u)
                    cr.new_path(); cr.arc(0, 0, rr, 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.95, 0.55 * rip * (1 - u)); cr.set_line_width(L * 0.03 * (1 - 0.5 * u)); cr.stroke()
                    cr.new_path(); cr.arc(0, 0, rr + L * 0.035, 0, 2 * math.pi); cr.set_source_rgba(0.1, 0.0, 0.2, 0.3 * rip * (1 - u)); cr.set_line_width(L * 0.02); cr.stroke()
        rh = L * 0.13; rd = L * 0.4

        def disk(front):
            cr.save(); cr.scale(1, tilt)
            for q in range(26):
                a0 = q / 26 * 2 * math.pi + t * 1.4; a1 = a0 + 2 * math.pi / 26 + 0.02
                mid = (a0 + a1) / 2; is_front = math.sin(mid) > 0
                if is_front != front: continue
                cr.new_path(); cr.arc(0, 0, rd, a0, a1); cr.arc_negative(0, 0, rh * 1.25, a1, a0); cr.close_path()
                hot = 0.5 + 0.5 * math.sin(q * 2.3)
                cr.set_source_rgba(1, 0.55 + 0.35 * hot, 0.1 + 0.4 * hot, 0.95); cr.fill()
            for q in range(3):   # bright inner streaks
                cr.new_path(); cr.arc(0, 0, rh * (1.5 + q * 0.45), (0 if front else math.pi), (math.pi if front else 2 * math.pi)); cr.set_source_rgba(1, 0.97, 0.8, 0.7); cr.set_line_width(L * 0.008); cr.stroke()
            cr.restore()
        gl = cairo.RadialGradient(0, 0, rh, 0, 0, rd * 1.3); gl.add_color_stop_rgba(0, 1, 0.7, 0.3, 0.7); gl.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
        cr.arc(0, 0, rd * 1.3, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
        disk(False)
        cr.save(); cr.scale(1, 0.85); cr.new_path(); cr.arc(0, 0, rh * 1.55, math.pi * 1.02, math.pi * 1.98); cr.restore()   # the far side of the disk, bent over the top
        cr.set_source_rgba(1, 0.72, 0.25, 0.95); cr.set_line_width(rh * 0.42); cr.stroke()
        cr.save(); cr.scale(1, 0.85); cr.new_path(); cr.arc(0, 0, rh * 1.55, math.pi * 1.1, math.pi * 1.9); cr.restore(); cr.set_source_rgba(1, 0.95, 0.75, 0.8); cr.set_line_width(rh * 0.1); cr.stroke()
        cr.arc(0, 0, rh * 1.12, 0, 2 * math.pi); cr.set_source_rgba(1, 0.92, 0.7, 1); cr.fill()   # photon ring
        cr.arc(0, 0, rh, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, 1); cr.fill_preserve(); ink(L * 0.01)
        disk(True)
        cr.save(); cr.scale(1, tilt); cr.arc(0, 0, rd, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(L * 0.008); cr.stroke()

    elif k == 'voyager':   # Voyager-style probe: big white dish, 10-sided body, long booms, two thin plasma-wave antennas; listen kf 0..1: wavy signals arrive
        L = s; ls = R.clamp(kfv('listen', 0.0)); cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)) + math.sin(t * 0.9) * 0.05)
        cr.move_to(0, L * 0.05); cr.line_to(-L * 0.52, L * 0.22); ink(L * 0.012)   # magnetometer boom
        for q in range(1, 6): cr.move_to(-L * 0.1 * q, L * 0.05 + L * 0.034 * q - L * 0.02); cr.line_to(-L * 0.1 * q, L * 0.05 + L * 0.034 * q + L * 0.02)
        cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(L * 0.006); cr.stroke()
        cr.move_to(0, L * 0.05); cr.line_to(L * 0.36, L * 0.22); ink(L * 0.014)   # power boom with the generator
        for q in range(3):
            cr.save(); cr.translate(L * (0.2 + q * 0.06), L * (0.145 + q * 0.028)); cr.rotate(0.44)
            R.round_rect(cr, -L * 0.03, -L * 0.022, L * 0.06, L * 0.044, L * 0.008); col('#6c757d'); cr.fill_preserve(); ink(L * 0.006); cr.restore()
        for sg in (-1, 1):   # the two long thin plasma-wave antennas
            cr.move_to(sg * L * 0.03, L * 0.1); cr.line_to(sg * L * 0.3, L * 0.5); ink(L * 0.016)
            cr.move_to(sg * L * 0.03, L * 0.1); cr.line_to(sg * L * 0.3, L * 0.5); col('#ffd166'); cr.set_line_width(L * 0.007); cr.stroke()
            cr.arc(sg * L * 0.3, L * 0.5, L * 0.012, 0, 2 * math.pi); col('#ffd166'); cr.fill()
        pts = [(math.cos(a) * L * 0.1, L * 0.07 + math.sin(a) * L * 0.06) for a in [i * 2 * math.pi / 10 for i in range(10)]]   # 10-sided bus
        cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.close_path(); col('#adb5bd'); cr.fill_preserve(); ink(L * 0.012)
        cr.rectangle(-L * 0.1, L * 0.07, L * 0.2, L * 0.07); col('#ffd166'); cr.fill_preserve(); ink(L * 0.01)   # gold foil
        cr.move_to(-L * 0.3, -L * 0.02); cr.curve_to(-L * 0.2, -L * 0.17, L * 0.2, -L * 0.17, L * 0.3, -L * 0.02); cr.close_path()   # the big dish
        gd = cairo.LinearGradient(0, -L * 0.17, 0, 0); gd.add_color_stop_rgba(0, *R.hexc('#ffffff')); gd.add_color_stop_rgba(1, *R.hexc('#ced4da'))
        cr.set_source(gd); cr.fill_preserve(); ink(L * 0.014)
        cr.move_to(-L * 0.3, -L * 0.02); cr.curve_to(-L * 0.1, L * 0.03, L * 0.1, L * 0.03, L * 0.3, -L * 0.02); col('#dee2e6'); cr.fill_preserve(); ink(L * 0.01)
        cr.move_to(0, -L * 0.13); cr.line_to(0, -L * 0.24); ink(L * 0.01); cr.arc(0, -L * 0.25, L * 0.02, 0, 2 * math.pi); col('#ffffff'); cr.fill_preserve(); ink(L * 0.006)
        if ls > 0.01:   # wavy plasma signals sliding in toward the antennas
            for sg in (-1, 1):
                for q in range(3):
                    u = ((t - t_in) * 0.8 + q / 3) % 1.0; bx_, by_ = sg * L * (0.34 + 0.3 * (1 - u)), L * (0.5 + 0.06 * (1 - u))
                    cr.new_path()
                    for j in range(13):
                        v = j / 12; cr.line_to(bx_ + sg * v * L * 0.12, by_ - L * 0.06 + v * L * 0.12 + math.sin(v * 12 + t * 10) * L * 0.015)
                    cr.set_source_rgba(0.3, 0.95, 1, ls * (1 - u)); cr.set_line_width(L * 0.012); cr.stroke()

    elif k == 'rover':   # Mars rover: six wheels on rocker arms, deck, tall mast with a camera head and a microphone; drive kf turns the wheels, listen kf: sound arcs reach the mic
        L = s; dv = R.clamp(kfv('drive', 0.0)); ls = R.clamp(kfv('listen', 0.0)); face = it.get('facing', 1)
        bump = math.sin(t * 9) * L * 0.006 * dv
        cr.translate(x, y + bump); cr.scale(face, 1)
        wy = L * 0.2
        for wx in (-0.3, 0.0, 0.3):   # wheels
            cr.arc(wx * L, wy, L * 0.085, 0, 2 * math.pi); col('#495057'); cr.fill_preserve(); ink(L * 0.012)
            cr.arc(wx * L, wy, L * 0.04, 0, 2 * math.pi); col('#adb5bd'); cr.fill_preserve(); ink(L * 0.006)
            ang = -(t - t_in) * 5 * dv
            for q in range(4):
                a = ang + q * math.pi / 2; cr.move_to(wx * L + math.cos(a) * L * 0.045, wy + math.sin(a) * L * 0.045); cr.line_to(wx * L + math.cos(a) * L * 0.08, wy + math.sin(a) * L * 0.08)
            cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(L * 0.01); cr.stroke()
        cr.move_to(-L * 0.3, wy); cr.line_to(-L * 0.15, L * 0.07); cr.line_to(0, wy); cr.move_to(L * 0.3, wy); cr.line_to(L * 0.15, L * 0.07); cr.line_to(L * 0.05, L * 0.08); ink(L * 0.018)
        R.round_rect(cr, -L * 0.36, -L * 0.04, L * 0.72, L * 0.13, L * 0.02); col('#f1f3f5'); cr.fill_preserve(); ink(L * 0.014)   # deck
        cr.rectangle(-L * 0.36, L * 0.045, L * 0.72, L * 0.045); col('#ced4da'); cr.fill()
        cr.move_to(-L * 0.36, -L * 0.04); cr.line_to(-L * 0.42, -L * 0.14); cr.line_to(-L * 0.26, -L * 0.14); cr.line_to(-L * 0.22, -L * 0.04); cr.close_path(); col('#adb5bd'); cr.fill_preserve(); ink(L * 0.01)   # generator at the back
        cr.move_to(L * 0.24, -L * 0.04); cr.line_to(L * 0.24, -L * 0.36); ink(L * 0.02)   # mast
        R.round_rect(cr, L * 0.14, -L * 0.46, L * 0.2, L * 0.1, L * 0.015); col('#f1f3f5'); cr.fill_preserve(); ink(L * 0.012)   # camera head
        for q in (0, 1): cr.arc(L * (0.2 + q * 0.08), -L * 0.41, L * 0.022, 0, 2 * math.pi); col('#1d3557'); cr.fill_preserve(); ink(L * 0.005)
        mx, my = L * 0.17, -L * 0.48   # the little microphone on top of the head
        R.round_rect(cr, mx - L * 0.018, my - L * 0.05, L * 0.036, L * 0.06, L * 0.016); col('#e63946'); cr.fill_preserve(); ink(L * 0.006)
        for q in range(3): cr.move_to(mx - L * 0.014, my - L * 0.04 + q * L * 0.014); cr.line_to(mx + L * 0.014, my - L * 0.04 + q * L * 0.014)
        cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(L * 0.004); cr.stroke()
        cr.move_to(-L * 0.1, -L * 0.04); cr.line_to(-L * 0.12, -L * 0.2); ink(L * 0.008); cr.arc(-L * 0.12, -L * 0.21, L * 0.018, 0, 2 * math.pi); col('#ffd166'); cr.fill_preserve(); ink(L * 0.005)
        if ls > 0.01:   # sound arcs arriving at the mic from the front
            for q in range(3):
                u = ((t - t_in) * 1.0 + q / 3) % 1.0; rr = L * (0.3 - 0.24 * u)
                cr.new_path(); cr.arc(mx, my - L * 0.02, rr, -0.7, 0.7); cr.set_source_rgba(1, 0.75, 0.04, ls * u); cr.set_line_width(L * 0.014); cr.stroke()

    elif k == 'scope':   # a sound-meter screen (oscilloscope): amp kf 0..1, 0 = a dead flat line, 1 = a big wiggling wave; color of the trace
        L = s; amp = R.clamp(kfv('amp', 0.0)); cr.translate(x, y)
        R.round_rect(cr, -L * 0.5, -L * 0.32, L, L * 0.64, L * 0.06); col(it.get('body', '#495057')); cr.fill_preserve(); ink(L * 0.02)
        R.round_rect(cr, -L * 0.43, -L * 0.25, L * 0.86, L * 0.42, L * 0.03); col('#0b2b1f'); cr.fill_preserve(); ink(L * 0.01)
        cr.save(); R.round_rect(cr, -L * 0.43, -L * 0.25, L * 0.86, L * 0.42, L * 0.03); cr.clip()
        for q in range(1, 6): cr.move_to(-L * 0.43 + q * L * 0.143, -L * 0.25); cr.line_to(-L * 0.43 + q * L * 0.143, L * 0.17)
        for q in range(1, 3): cr.move_to(-L * 0.43, -L * 0.25 + q * L * 0.14); cr.line_to(L * 0.43, -L * 0.25 + q * L * 0.14)
        cr.set_source_rgba(0.4, 1, 0.6, 0.15); cr.set_line_width(L * 0.006); cr.stroke()
        tc = R.hexc(it.get('color', '#52ff8f')); cr.new_path()
        for j in range(81):
            v = j / 80; xx = -L * 0.43 + v * L * 0.86
            yy = -L * 0.04 - amp * L * 0.16 * math.sin(v * 22 + t * 12) * (0.6 + 0.4 * math.sin(v * 5 + t * 3)) + (1 - amp) * L * 0.004 * math.sin(v * 90 + t * 40)
            cr.line_to(xx, yy)
        cr.set_source_rgba(tc[0], tc[1], tc[2], 1); cr.set_line_width(L * 0.018); cr.stroke(); cr.restore()
        for q, c in enumerate(('#e63946', '#ffbe0b', '#adb5bd')): cr.arc(-L * 0.3 + q * L * 0.16, L * 0.245, L * 0.035, 0, 2 * math.pi); col(c); cr.fill_preserve(); ink(L * 0.006)

    elif k == 'ruler':
        L = it.get('length', 0.5) * W; hh = L * 0.12; unit = it.get('unit', 'cm'); cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)))
        R.round_rect(cr, -L / 2, -hh / 2, L, hh, hh * 0.15); col('#ffd166' if unit == 'cm' else '#90e0ef'); cr.fill_preserve(); ink(max(2, L * 0.006))
        n = 10 if unit == 'cm' else 8; sub = 10 if unit == 'cm' else 8
        for i in range(n * sub + 1):
            xx = -L / 2 + L * 0.04 + i * (L * 0.92) / (n * sub); big = i % sub == 0; mid = (i % (sub // 2) == 0)
            cr.move_to(xx, -hh / 2); cr.line_to(xx, -hh / 2 + hh * (0.5 if big else 0.32 if mid else 0.2)); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * (0.003 if big else 0.0015)); cr.stroke()
            if big: R.draw_text(cr, str(i // sub), xx, hh * 0.18, hh * 0.28, '#1b1712', shadow=False)

    # ---------- added for 'Why does my stomach growl?' (2026-12-05) ----------
    elif k == 'gut':   # x-ray torso: oesophagus, stomach, coiled small intestine, large intestine frame
        # kf squeeze 0..1 (peristalsis rings travel along the pipe), gas 0..1 (bubbles ride along), food 0..1 (food in the stomach muffles),
        #    sweep 0..1 (the cleaning wave: a bright band sweeps stomach -> small intestine, pushing crumbs), rumble 0..1 (sound rings
        #    burst out of the belly, torso shakes), ghrelin 0..1 (green messenger dots fly up from the stomach); hl stomach/small/pipe
        L = s; sq = R.clamp(kfv('squeeze', 0.0)); gas = R.clamp(kfv('gas', 0.0)); food = R.clamp(kfv('food', 0.0)); sw = R.clamp(kfv('sweep', 0.0))
        rum = R.clamp(kfv('rumble', 0.0)); ghr = R.clamp(kfv('ghrelin', 0.0)); hl = it.get('hl', ''); skin = it.get('skin', '#f4c7a1'); tt = t - t_in
        cr.translate(x + math.sin(t * 40) * L * 0.006 * rum, y + math.cos(t * 33) * L * 0.004 * rum)
        def smooth_pts(pts, n=10):
            out = []
            P = [pts[0]] + pts + [pts[-1]]
            for i in range(1, len(P) - 2):
                p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
                for j in range(n):
                    u = j / n; u2, u3 = u * u, u * u * u
                    out.append(tuple(0.5 * ((2 * p1[q]) + (-p0[q] + p2[q]) * u + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * u2 + (-p0[q] + 3 * p1[q] - 3 * p2[q] + p3[q]) * u3) * L for q in (0, 1)))
            out.append((pts[-1][0] * L, pts[-1][1] * L)); return out
        def at_frac(pp, cum, f):
            d = f * cum[-1]; j = 0
            while j < len(cum) - 2 and cum[j + 1] < d: j += 1
            seg = max(1e-6, cum[j + 1] - cum[j]); u = (d - cum[j]) / seg
            (ax, ay), (bx, by_) = pp[j], pp[j + 1]; return ax + (bx - ax) * u, ay + (by_ - ay) * u, math.atan2(by_ - ay, bx - ax)
        def cumlen(pp):
            c = [0.0]
            for a, b in zip(pp, pp[1:]): c.append(c[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
            return c
        def tube(pp, w, c, glow=False):
            if glow:
                cr.new_path(); cr.move_to(*pp[0]); [cr.line_to(*p) for p in pp[1:]]
                cr.set_source_rgba(1, 0.85, 0.2, 0.45 + 0.2 * math.sin(t * 5)); cr.set_line_width(w * 2.0); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
            cr.new_path(); cr.move_to(*pp[0]); [cr.line_to(*p) for p in pp[1:]]
            cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
            cr.set_source_rgba(*R.INK, 1); cr.set_line_width(w + L * 0.014); cr.stroke_preserve(); col(c); cr.set_line_width(w); cr.stroke()
            cr.move_to(pp[0][0] - w * 0.18, pp[0][1] - w * 0.18); [cr.line_to(p[0] - w * 0.18, p[1] - w * 0.18) for p in pp[1:]]
            cr.set_source_rgba(1, 1, 1, 0.28); cr.set_line_width(w * 0.22); cr.stroke()
        # torso
        cr.new_path(); cr.move_to(-L * 0.42, -L * 0.66); cr.curve_to(-L * 0.36, -L * 0.2, -L * 0.42, L * 0.3, -L * 0.34, L * 0.62)
        cr.line_to(L * 0.34, L * 0.62); cr.curve_to(L * 0.42, L * 0.3, L * 0.36, -L * 0.2, L * 0.42, -L * 0.66); cr.close_path()
        col(skin); cr.fill_preserve(); ink(L * 0.014)
        cr.new_path(); ellipse(0, -L * 0.02, L * 0.33, L * 0.56); col('#ffe8de', 0.92); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.25); cr.set_line_width(L * 0.006); cr.stroke()
        for q in range(4):   # ribs, faint
            cr.new_path(); cr.arc(0, -L * (0.42 - q * 0.07), L * (0.3 - q * 0.01), math.pi * 1.15, math.pi * 1.85); cr.set_source_rgba(0.85, 0.78, 0.7, 0.55); cr.set_line_width(L * 0.012); cr.stroke()
        oes = smooth_pts([(0.0, -0.66), (0.01, -0.55), (0.05, -0.44)], 8)
        stom = smooth_pts([(0.05, -0.44), (0.14, -0.43), (0.21, -0.36), (0.22, -0.25), (0.16, -0.16), (0.06, -0.14), (-0.04, -0.17), (-0.1, -0.2)], 10)
        rows = 5; si_pts = [(-0.1, -0.2), (-0.18, -0.12), (-0.17, -0.02)]
        for r_ in range(rows):
            yy = -0.02 + r_ * 0.085; side = 1 if r_ % 2 == 0 else -1
            si_pts += [(0.0, yy + 0.01 * side), (0.17 * side, yy), (0.18 * side, yy + 0.04)]
        si_pts += [(-0.05, 0.43), (-0.2, 0.42)]
        small = smooth_pts(si_pts, 8)
        large = smooth_pts([(-0.2, 0.42), (-0.27, 0.38), (-0.28, 0.1), (-0.26, -0.08), (-0.1, -0.08), (0.1, -0.08), (0.26, -0.08), (0.28, 0.1), (0.27, 0.38), (0.12, 0.5), (0.02, 0.56)], 8)
        tube(large, L * 0.065, '#d88c9a', glow=(hl == 'large'))
        tube(oes, L * 0.04, '#ff8fa3', glow=(hl in ('pipe',)))
        tube(stom, L * 0.15, '#ff758f', glow=(hl in ('stomach', 'pipe')))
        tube(small, L * 0.045, '#ffb3c6', glow=(hl in ('small', 'pipe')))
        paths = [(stom, cumlen(stom), L * 0.15), (small, cumlen(small), L * 0.045)]
        if food > 0.01:   # food chunks at the bottom of the stomach
            rs = np.random.RandomState(5)
            for q in range(int(4 + 14 * food)):
                f = 0.25 + rs.rand() * 0.6; px, py, _ = at_frac(stom, paths[0][1], f)
                cr.new_path(); cr.arc(px + (rs.rand() - 0.5) * L * 0.07, py + (rs.rand() - 0.3) * L * 0.05 + math.sin(t * 2 + q) * L * 0.004, L * (0.018 + 0.012 * rs.rand()), 0, 2 * math.pi)
                col(['#bc6c25', '#dda15e', '#606c38', '#ffd166'][q % 4]); cr.fill_preserve(); ink(L * 0.004)
        if sq > 0.01:   # peristalsis: squeeze rings travelling along each tube
            for pi_, (pp, cum, w) in enumerate(paths):
                n = 2 if pi_ == 0 else 6; spd = 0.18 if pi_ == 0 else 0.3
                for q in range(n):
                    f = (tt * spd + q / n) % 1.0; px, py, ang = at_frac(pp, cum, f); nx_, ny_ = -math.sin(ang), math.cos(ang)
                    cr.new_path(); cr.arc(px + math.cos(ang) * w * 0.5, py + math.sin(ang) * w * 0.5, w * 0.62, 0, 2 * math.pi); col('#ffc2d1', 0.8 * sq); cr.fill()
                    cr.new_path(); cr.move_to(px - nx_ * w * 0.62, py - ny_ * w * 0.62); cr.line_to(px + nx_ * w * 0.62, py + ny_ * w * 0.62)
                    cr.set_source_rgba(0.55, 0.05, 0.2, 0.85 * sq); cr.set_line_width(L * 0.012); cr.stroke()
        if gas > 0.01:   # gas bubbles riding the waves
            for pi_, (pp, cum, w) in enumerate(paths):
                n = 5 if pi_ == 0 else 9
                for q in range(n):
                    f = (tt * (0.12 if pi_ == 0 else 0.22) + q / n + 0.03 * math.sin(t * 6 + q)) % 1.0; px, py, _ = at_frac(pp, cum, f)
                    rr = w * (0.28 if pi_ == 0 else 0.42) * (0.8 + 0.3 * math.sin(t * 9 + q))
                    cr.new_path(); cr.arc(px, py - w * 0.12, rr, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.85 * gas); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.6 * gas); cr.set_line_width(L * 0.004); cr.stroke()
        if sw > 0.01:   # the cleaning wave: one bright band sweeps the whole pipe, crumbs pushed ahead of it
            tot = paths[0][1][-1] + paths[1][1][-1]; u = (tt * 0.22) % 1.0; d = u * tot
            def where(dd):
                if dd <= paths[0][1][-1]: return at_frac(paths[0][0], paths[0][1], dd / paths[0][1][-1]) + (paths[0][2],)
                return at_frac(paths[1][0], paths[1][1], min(1, (dd - paths[0][1][-1]) / paths[1][1][-1])) + (paths[1][2],)
            for q in range(7):
                cd = (q + 0.5) / 7 * tot
                if cd < d + tot * 0.02: cd = min(tot, d + tot * (0.02 + 0.006 * q))
                px, py, _, w = where(cd); cr.new_path(); cr.arc(px, py, L * 0.011, 0, 2 * math.pi); col('#7f5539', sw); cr.fill()
            px, py, ang, w = where(d); nx_, ny_ = -math.sin(ang), math.cos(ang)
            gl = cairo.RadialGradient(px, py, 0, px, py, w * 1.6 + L * 0.04); gl.add_color_stop_rgba(0, 0.3, 0.95, 1, 0.9 * sw); gl.add_color_stop_rgba(1, 0.3, 0.95, 1, 0)
            cr.new_path(); cr.arc(px, py, w * 1.6 + L * 0.04, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
            cr.new_path(); cr.move_to(px - nx_ * (w * 0.7 + L * 0.01), py - ny_ * (w * 0.7 + L * 0.01)); cr.line_to(px + nx_ * (w * 0.7 + L * 0.01), py + ny_ * (w * 0.7 + L * 0.01))
            cr.set_source_rgba(0.1, 0.75, 0.95, sw); cr.set_line_width(L * 0.02); cr.stroke()
        if ghr > 0.01:   # ghrelin messengers fly from the stomach up to the brain
            for q in range(6):
                u = (tt * 0.5 + q / 6) % 1.0; px = L * (0.15 - 0.15 * u + 0.03 * math.sin(u * 9 + q)); py = L * (-0.3 - 0.55 * u)
                cr.new_path(); cr.arc(px, py, L * 0.018, 0, 2 * math.pi); col('#06d6a0', ghr * (1 - 0.6 * u)); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.6 * ghr * (1 - 0.6 * u)); cr.set_line_width(L * 0.004); cr.stroke()
        cr.new_path(); cr.arc(0, L * 0.3, L * 0.012, 0, 2 * math.pi); cr.set_source_rgba(*R.INK, 0.5); cr.fill()   # belly button
        if rum > 0.01:   # growl rings bursting out of the belly
            for q in range(4):
                u = (tt * 1.4 + q / 4) % 1.0; rr = L * (0.36 + 0.3 * u)
                for a0 in (-0.5, math.pi - 0.5):
                    cr.new_path(); cr.arc(0, L * 0.1, rr, a0, a0 + 1.0)
                    cr.set_source_rgba(1, 0.75, 0.1, rum * (1 - u)); cr.set_line_width(L * 0.016); cr.stroke()

    elif k == 'balloon':   # a long thin clown balloon, part filled with water; kf squeeze 0..1: a hand pinches it, the pinch travels, water gurgles
        L = s; fill = it.get('fill', 0.5); sq = R.clamp(kfv('squeeze', 0.0)); c = it.get('color', '#ff5d8f'); hh = L * 0.13; tt = t - t_in
        cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)) + math.sin(t * 1.3) * 0.02)
        px = -L * 0.38 + L * 0.76 * ((tt * 0.35) % 1.0) if sq > 0.01 else L * 0.0
        pinch = sq * hh * 0.32
        def shape():
            cr.new_path(); cr.move_to(-L * 0.45, -hh / 2)
            cr.line_to(px - L * 0.05, -hh / 2); cr.curve_to(px - L * 0.02, -hh / 2, px - L * 0.015, -hh / 2 + pinch, px, -hh / 2 + pinch)
            cr.curve_to(px + L * 0.015, -hh / 2 + pinch, px + L * 0.02, -hh / 2, px + L * 0.05, -hh / 2); cr.line_to(L * 0.45, -hh / 2)
            cr.arc(L * 0.45, 0, hh / 2, -math.pi / 2, math.pi / 2)
            cr.line_to(px + L * 0.05, hh / 2); cr.curve_to(px + L * 0.02, hh / 2, px + L * 0.015, hh / 2 - pinch, px, hh / 2 - pinch)
            cr.curve_to(px - L * 0.015, hh / 2 - pinch, px - L * 0.02, hh / 2, px - L * 0.05, hh / 2); cr.line_to(-L * 0.45, hh / 2)
            cr.arc(-L * 0.45, 0, hh / 2, math.pi / 2, 3 * math.pi / 2); cr.close_path()
        shape(); col(c, 0.55); cr.fill()
        cr.save(); shape(); cr.clip()
        wl = hh / 2 - hh * fill
        cr.new_path(); cr.move_to(-L * 0.6, hh)
        for q in range(61):
            xx = -L * 0.6 + q * L * 0.02; bump = sq * hh * 0.25 * math.exp(-((xx - px - L * 0.06) / (L * 0.05)) ** 2)
            cr.line_to(xx, wl + math.sin(t * 6 + q * 0.6) * hh * 0.05 * (0.4 + sq) - bump)
        cr.line_to(L * 0.6, hh); cr.close_path(); col('#4cc9f0', 0.9); cr.fill()
        if sq > 0.01:
            for q in range(6):
                bx = px + L * (0.03 + 0.05 * q) + math.sin(t * 7 + q) * L * 0.01; by_ = wl + hh * 0.1 * math.sin(t * 9 + q * 2)
                cr.new_path(); cr.arc(bx, by_, hh * (0.08 + 0.04 * (q % 2)), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.85 * sq); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.5 * sq); cr.set_line_width(L * 0.003); cr.stroke()
        cr.restore()
        shape(); ink(L * 0.009)
        cr.move_to(-L * 0.4, -hh * 0.3); cr.line_to(L * 0.4, -hh * 0.3); cr.set_source_rgba(1, 1, 1, 0.45); cr.set_line_width(hh * 0.1); cr.stroke()
        cr.move_to(-L * 0.45 - hh / 2, 0); cr.line_to(-L * 0.45 - hh * 0.8, -hh * 0.18); cr.line_to(-L * 0.45 - hh * 0.8, hh * 0.18); cr.close_path(); col(c); cr.fill_preserve(); ink(L * 0.006)   # knot
        if sq > 0.01:   # the hand that pinches (from above), and gurgle rings
            cr.save(); cr.translate(px, -hh / 2 + pinch)
            for fq in range(3):
                R.round_rect(cr, -L * 0.03 + fq * L * 0.02 - L * 0.012, -L * 0.1, L * 0.022, L * 0.1, L * 0.011); col(it.get('hand', '#f4c7a1')); cr.fill_preserve(); ink(L * 0.004)
            R.round_rect(cr, -L * 0.045, -L * 0.2, L * 0.08, L * 0.11, L * 0.02); col(it.get('hand', '#f4c7a1')); cr.fill_preserve(); ink(L * 0.005)
            R.round_rect(cr, -L * 0.04, -L * 0.3, L * 0.07, L * 0.1, L * 0.01); col(it.get('sleeve', '#1fd5ff')); cr.fill_preserve(); ink(L * 0.005)
            cr.restore()
            for q in range(3):
                u = (tt * 1.6 + q / 3) % 1.0; cr.new_path(); cr.arc(px + L * 0.08, 0, hh * (0.8 + 1.4 * u), -2.4, -0.7)
                cr.set_source_rgba(1, 0.75, 0.1, sq * (1 - u)); cr.set_line_width(L * 0.007); cr.stroke()

    elif k == 'waterbottle':   # plastic bottle with a cap, fill 0..1; kf shake 0..1: it rocks fast, the water sloshes; mostly-air bottle gurgles (rings)
        L = s; fill = it.get('fill', 1.0); sh = R.clamp(kfv('shake', 0.0)); tt = t - t_in; c = it.get('label', '#3a86ff')
        ang = math.sin(t * 14) * 0.35 * sh; cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)) + ang)
        bw, bh = L * 0.36, L * 0.8
        def body():
            cr.new_path(); cr.move_to(-L * 0.07, -bh / 2); cr.line_to(L * 0.07, -bh / 2); cr.line_to(L * 0.07, -bh * 0.38)
            cr.curve_to(bw / 2, -bh * 0.33, bw / 2, -bh * 0.25, bw / 2, -bh * 0.18); cr.line_to(bw / 2, bh / 2 - L * 0.04); cr.curve_to(bw / 2, bh / 2, bw / 2 - L * 0.04, bh / 2, bw / 2 - L * 0.06, bh / 2)
            cr.line_to(-bw / 2 + L * 0.06, bh / 2); cr.curve_to(-bw / 2 + L * 0.04, bh / 2, -bw / 2, bh / 2, -bw / 2, bh / 2 - L * 0.04); cr.line_to(-bw / 2, -bh * 0.18)
            cr.curve_to(-bw / 2, -bh * 0.25, -bw / 2, -bh * 0.33, -L * 0.07, -bh * 0.38); cr.close_path()
        body(); cr.set_source_rgba(0.88, 0.95, 1, 0.75); cr.fill()
        cr.save(); body(); cr.clip()
        top = bh / 2 - (bh * 0.96) * fill
        cr.save(); cr.rotate(-ang * 0.9)
        cr.new_path(); cr.move_to(-L, L)
        for q in range(41):
            xx = -L * 0.4 + q * L * 0.02; cr.line_to(xx, top + math.sin(t * 10 + q * 0.5) * L * 0.03 * sh * (1 - fill * 0.95) + xx * math.sin(t * 14) * 0.5 * sh * (1 - fill))
        cr.line_to(L, L); cr.close_path(); col('#4cc9f0', 0.85); cr.fill()
        cr.restore()
        if sh > 0.05 and fill < 0.9:
            rs = np.random.RandomState(2)
            for q in range(10):
                bx = (rs.rand() - 0.5) * bw * 0.8; by_ = top + ((tt * 1.5 + rs.rand()) % 1.0) * (bh / 2 - top)
                cr.new_path(); cr.arc(bx, by_, L * (0.012 + 0.012 * rs.rand()), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9 * sh); cr.fill()
        cr.restore()
        body(); ink(L * 0.012)
        cr.rectangle(-bw / 2, -bh * 0.02, bw, bh * 0.2); col(c); cr.fill_preserve(); ink(L * 0.008)
        R.round_rect(cr, -L * 0.085, -bh / 2 - L * 0.08, L * 0.17, L * 0.09, L * 0.015); col(it.get('cap', '#06d6a0')); cr.fill_preserve(); ink(L * 0.01)
        cr.move_to(-bw * 0.32, -bh * 0.15); cr.line_to(-bw * 0.32, bh * 0.4); cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(L * 0.025); cr.stroke()
        if sh > 0.05 and fill < 0.9:
            cr.rotate(-ang)
            for q in range(3):
                u = (tt * 1.8 + q / 3) % 1.0
                for sg in (-1, 1):
                    cr.new_path(); cr.arc(0, 0, L * (0.3 + 0.35 * u), (0 if sg > 0 else math.pi) - 0.6, (0 if sg > 0 else math.pi) + 0.6)
                    cr.set_source_rgba(1, 0.75, 0.1, sh * (1 - u)); cr.set_line_width(L * 0.02); cr.stroke()

    elif k == 'broom':   # a big push broom with dust; kf sweep 0..1 makes it sweep back and forth with dust puffs
        L = s; swv = R.clamp(kfv('sweep', 0.0)); tt = t - t_in; dx = math.sin(t * 5) * L * 0.18 * swv
        cr.translate(x + dx, y)
        cr.move_to(L * 0.0, 0); cr.line_to(L * 0.42, -L * 0.62); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.05); cr.stroke()
        cr.move_to(L * 0.0, 0); cr.line_to(L * 0.42, -L * 0.62); col('#bc8a5f'); cr.set_line_width(L * 0.034); cr.stroke()
        R.round_rect(cr, -L * 0.3, -L * 0.05, L * 0.6, L * 0.09, L * 0.02); col(it.get('color', '#e63946')); cr.fill_preserve(); ink(L * 0.012)
        for q in range(16):
            bx = -L * 0.28 + q * L * 0.0373; cr.move_to(bx, L * 0.04); cr.line_to(bx + math.sin(t * 5 + 1.5) * L * 0.02 * swv, L * 0.14)
        cr.set_source_rgba(0.35, 0.25, 0.15, 1); cr.set_line_width(L * 0.012); cr.stroke()
        if swv > 0.05:
            for q in range(5):
                u = (tt * 1.3 + q / 5) % 1.0; side = 1 if math.cos(t * 5) > 0 else -1
                puff(side * L * (0.32 + 0.2 * u), L * (0.1 - 0.12 * u), L * (0.03 + 0.05 * u), '#d6ccc2', swv * (1 - u), outline=False)

    elif k == 'sandwich':   # a sandwich wrapped in foil; kf unwrap 0..1 opens the foil (crinkle sparks), reveals bread, lettuce, cheese
        L = s; un = R.clamp(kfv('unwrap', 0.0)); cr.translate(x, y)
        def bread(yy, top=False):
            R.round_rect(cr, -L * 0.38, yy, L * 0.76, L * 0.12, L * 0.05); col('#f2cc8f'); cr.fill_preserve(); ink(L * 0.01)
            if top: R.round_rect(cr, -L * 0.36, yy + L * 0.01, L * 0.72, L * 0.03, L * 0.015); col('#e09f3e'); cr.fill()
        if un > 0.02:
            bread(L * 0.08)
            cr.move_to(-L * 0.4, L * 0.07)
            for q in range(9): cr.line_to(-L * 0.4 + q * L * 0.1, L * (0.03 if q % 2 else 0.08))
            cr.line_to(L * 0.4, L * 0.09); cr.line_to(-L * 0.4, L * 0.09); cr.close_path(); col('#80b918'); cr.fill_preserve(); ink(L * 0.006)
            cr.move_to(-L * 0.3, L * 0.02); cr.line_to(L * 0.34, L * 0.02); cr.line_to(L * 0.22, L * 0.08); cr.line_to(-L * 0.36, L * 0.08); cr.close_path(); col('#ffd166'); cr.fill_preserve(); ink(L * 0.006)
            bread(-L * 0.1, top=True)
        for sg in (-1, 1):   # two foil halves fold away
            cr.save(); cr.translate(sg * L * 0.42, L * 0.2); cr.rotate(sg * un * 1.3)
            cr.move_to(0, 0)
            for q in range(7):
                xx = -sg * L * 0.42 * q / 6; cr.line_to(xx, -L * 0.36 + (L * 0.02 if q % 2 else -L * 0.01))
            cr.line_to(-sg * L * 0.42, 0); cr.close_path()
            g = cairo.LinearGradient(0, -L * 0.36, 0, 0); g.add_color_stop_rgba(0, 0.93, 0.94, 0.96, 1); g.add_color_stop_rgba(0.5, 0.75, 0.78, 0.82, 1); g.add_color_stop_rgba(1, 0.9, 0.91, 0.93, 1)
            cr.set_source(g); cr.fill_preserve(); ink(L * 0.01)
            for q in range(4):
                xx = -sg * L * (0.06 + 0.1 * q); cr.move_to(xx, -L * 0.3); cr.line_to(xx + L * 0.03, -L * 0.18); cr.line_to(xx - L * 0.01, -L * 0.06)
            cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(L * 0.008); cr.stroke()
            cr.restore()
        if 0.02 < un < 0.98 or it.get('crinkle'):
            for q in range(6):
                a = q * 1.05 + t * 3; rr = L * (0.5 + 0.06 * math.sin(t * 20 + q))
                cr.move_to(math.cos(a) * rr * 0.8, math.sin(a) * rr * 0.5 - L * 0.05); cr.line_to(math.cos(a) * rr, math.sin(a) * rr * 0.62 - L * 0.05)
            cr.set_source_rgba(1, 0.85, 0.2, 0.9); cr.set_line_width(L * 0.018); cr.stroke()

    elif k == 'toothpaste':   # a toothpaste tube lying sideways; kf squeeze 0..1: the flat part moves toward the nozzle and paste comes out
        L = s; sq = R.clamp(kfv('squeeze', 0.0)); tt = t - t_in; cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)))
        ph = (tt * 0.6) % 1.0 if it.get('loop', True) else 1.0
        flat = sq * (0.2 + 0.6 * ph)   # how much of the tube (from the back) is already flat
        hh = L * 0.2
        def tubepath():
            cr.new_path(); cr.move_to(-L * 0.45, -hh * 0.5)
            for q in range(21):
                xx = -L * 0.45 + q * L * 0.0425; f = (q / 20); th = hh * (0.12 if f < flat else 0.5 + 0.06 * math.sin(f * 3)); cr.line_to(xx, -th)
            cr.line_to(L * 0.45, -hh * 0.35); cr.line_to(L * 0.45, hh * 0.35)
            for q in range(20, -1, -1):
                xx = -L * 0.45 + q * L * 0.0425; f = q / 20; th = hh * (0.12 if f < flat else 0.5 + 0.06 * math.sin(f * 3)); cr.line_to(xx, th)
            cr.close_path()
        tubepath(); col(it.get('color', '#ffffff')); cr.fill_preserve(); ink(L * 0.01)
        cr.rectangle(-L * 0.05, -hh * 0.2, L * 0.3, hh * 0.4); col('#e63946'); cr.fill()
        cr.rectangle(-L * 0.5, -hh * 0.55, L * 0.06, hh * 1.1); col('#dee2e6'); cr.fill_preserve(); ink(L * 0.008)
        R.round_rect(cr, L * 0.45, -hh * 0.3, L * 0.07, hh * 0.6, L * 0.01); col('#3a86ff'); cr.fill_preserve(); ink(L * 0.008)
        out_ = sq * ph * L * 0.3
        if out_ > 1:
            cr.new_path(); cr.move_to(L * 0.52, 0)
            for q in range(13):
                u = q / 12; cr.line_to(L * 0.52 + u * out_, math.sin(u * 8) * hh * 0.12)
            cr.set_source_rgba(*R.INK, 1); cr.set_line_width(hh * 0.4); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke_preserve()
            col('#4cc9f0'); cr.set_line_width(hh * 0.3); cr.stroke_preserve(); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(hh * 0.1); cr.stroke()

    elif k == 'stethoscope':   # a stethoscope: earpieces, Y tube, round chest piece at (x, y); kf listen 0..1: sound arcs go into the chest piece
        L = s; li = R.clamp(kfv('listen', 0.0)); tt = t - t_in; cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)))
        cr.new_path(); cr.move_to(0, 0); cr.curve_to(L * 0.05, -L * 0.3, -L * 0.25, -L * 0.35, -L * 0.1, -L * 0.6)
        cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.05); cr.stroke_preserve(); col(it.get('color', '#3a86ff')); cr.set_line_width(L * 0.032); cr.stroke()
        for sg in (-1, 1):
            cr.new_path(); cr.move_to(-L * 0.1, -L * 0.6); cr.curve_to(-L * 0.1 + sg * L * 0.12, -L * 0.7, -L * 0.1 + sg * L * 0.14, -L * 0.85, -L * 0.1 + sg * L * 0.1, -L * 0.95)
            cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.035); cr.stroke_preserve(); col('#adb5bd'); cr.set_line_width(L * 0.02); cr.stroke()
            cr.new_path(); cr.arc(-L * 0.1 + sg * L * 0.1, -L * 0.96, L * 0.025, 0, 2 * math.pi); col('#1b1712'); cr.fill()
        cr.new_path(); cr.arc(0, 0, L * 0.1, 0, 2 * math.pi); col('#ced4da'); cr.fill_preserve(); ink(L * 0.012)
        cr.new_path(); cr.arc(0, 0, L * 0.065, 0, 2 * math.pi); col('#f8f9fa'); cr.fill_preserve(); ink(L * 0.006)
        if li > 0.01:
            for q in range(3):
                u = (tt * 1.2 + q / 3) % 1.0; rr = L * (0.35 - 0.22 * u)
                cr.new_path(); cr.arc(0, 0, rr, 0.4, 2.7); cr.set_source_rgba(1, 0.75, 0.1, li * u); cr.set_line_width(L * 0.02); cr.stroke()

    elif k in ('duck', 'kitten', 'bunny', 'puppy'):   # StoryBox animal cast (2026-12-05): flat cartoon, ink outlines, big friendly eyes
        # common: facing 1/-1, color, kf talk 0..1 (mouth/beak chatter), hop 0..1 (bouncy hops), happy 0..1 (eyes close into smiles), wave 0..1 (wing/paw waves)
        L = s; face = it.get('facing', 1); talk = R.clamp(kfv('talk', 0.0)); hopk = R.clamp(kfv('hop', 0.0))
        happy = R.clamp(kfv('happy', 0.0)); wav = R.clamp(kfv('wave', 0.0)); tt = t - t_in; ph = it.get('phase', 0.0)
        jump = abs(math.sin((tt + ph) * 6.0)) * L * 0.16 * hopk
        breathe = 1 + 0.015 * math.sin((tt + ph) * 2.4)
        blink = 1.0 if ((tt + ph) % 3.7) > 0.12 else 0.1
        cr.save(); cr.translate(x, y + L * 0.5)   # (x, y) = centre; feet near y + 0.5 s
        sq = 1 - 0.08 * hopk * max(0, math.cos((tt + ph) * 12))   # squash on landing
        ellipse(0, 0, L * 0.3 * (1 - jump / L), L * 0.05); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()   # ground shadow
        cr.translate(0, -jump); cr.scale(face, sq * breathe)

        def eyes(ex, ey, r, gap):
            for q in (-1, 1):
                cx_ = ex + q * gap
                if happy > 0.5:
                    cr.new_path(); cr.arc(cx_, ey + r * 0.2, r * 0.8, math.pi * 1.15, math.pi * 1.85); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(r * 0.35)
                    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
                else:
                    ellipse(cx_, ey, r, r * blink); col('#ffffff'); cr.fill_preserve(); ink(r * 0.15)
                    if blink > 0.5:
                        cr.new_path(); cr.arc(cx_ + r * 0.25, ey + r * 0.1, r * 0.55, 0, 2 * math.pi); col('#1b1712'); cr.fill()
                        cr.new_path(); cr.arc(cx_ + r * 0.4, ey - r * 0.15, r * 0.18, 0, 2 * math.pi); col('#ffffff'); cr.fill()

        def cheeks(cx_, cy_, r):
            for q in (-1, 1): ellipse(cx_ + q * r * 2.6, cy_, r, r * 0.6); col('#ff8fab', 0.55); cr.fill()

        mo = talk * abs(math.sin(tt * 16))
        if k == 'duck':
            baby = it.get('baby', False); c = it.get('color', '#ffd60a' if baby else '#f8f9fa'); bk = '#fb8500'
            hr = L * (0.2 if baby else 0.15); bw, bh = L * (0.27 if baby else 0.34), L * (0.22 if baby else 0.24)
            for q in (-1, 1):   # orange feet
                cr.new_path(); cr.move_to(q * L * 0.08, -L * 0.04); cr.line_to(q * L * 0.08 + L * 0.09, 0); cr.line_to(q * L * 0.08 - L * 0.02, 0); cr.close_path()
                col(bk); cr.fill_preserve(); ink(L * 0.01)
            cr.new_path(); cr.move_to(-bw * 0.9, -bh * 1.3); cr.curve_to(-bw * 1.35, -bh * 1.9, -bw * 1.1, -bh * 1.05, -bw * 0.8, -bh * 0.95); cr.close_path()   # tail tuft
            col(c); cr.fill_preserve(); ink(L * 0.012)
            ellipse(0, -bh, bw, bh); col(c); cr.fill_preserve(); ink(L * 0.014)
            fl = math.sin(tt * 14) * 0.6 * wav   # wing flap
            cr.save(); cr.translate(-bw * 0.15, -bh * 1.05); cr.rotate(-0.2 - fl)
            ellipse(-bw * 0.2, 0, bw * 0.5, bh * 0.45); col(c); cr.fill_preserve(); ink(L * 0.012)
            cr.new_path(); cr.move_to(-bw * 0.45, -bh * 0.05); cr.curve_to(-bw * 0.3, bh * 0.15, -bw * 0.05, bh * 0.15, bw * 0.15, 0); cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(L * 0.008); cr.stroke()
            cr.restore()
            hx, hy = bw * 0.55, -bh * 2.0 - hr * 0.4
            cr.new_path(); cr.arc(hx, hy, hr, 0, 2 * math.pi); col(c); cr.fill_preserve(); ink(L * 0.014)
            if baby:   # fluffy tuft: three little feathers
                for q in (-1, 0, 1):
                    cr.save(); cr.translate(hx + q * hr * 0.22, hy - hr * 0.92); cr.rotate(q * 0.5 + math.sin(tt * 3 + q) * 0.08)
                    ellipse(0, -hr * 0.16, hr * 0.09, hr * 0.2); col(c); cr.fill_preserve(); ink(L * 0.008); cr.restore()
                cr.new_path(); cr.arc(hx, hy, hr * 0.96, math.pi * 1.25, math.pi * 1.75); col(c); cr.set_line_width(hr * 0.12); cr.stroke()
            eyes(hx + hr * 0.15, hy - hr * 0.15, hr * 0.26, hr * 0.32)
            cheeks(hx + hr * 0.15, hy + hr * 0.35, hr * 0.13)
            op = hr * 0.25 * mo   # beak opens when talking
            cr.new_path(); cr.move_to(hx + hr * 0.7, hy + hr * 0.05 - op * 0.3); cr.curve_to(hx + hr * 1.3, hy - hr * 0.05 - op * 0.3, hx + hr * 1.5, hy + hr * 0.15 - op * 0.3, hx + hr * 1.35, hy + hr * 0.25 - op * 0.3)
            cr.line_to(hx + hr * 0.75, hy + hr * 0.25); cr.close_path(); col(bk); cr.fill_preserve(); ink(L * 0.01)
            cr.new_path(); cr.move_to(hx + hr * 0.75, hy + hr * 0.28); cr.line_to(hx + hr * 1.3, hy + hr * 0.3 + op * 0.4); cr.curve_to(hx + hr * 1.15, hy + hr * 0.5 + op * 0.4, hx + hr * 0.9, hy + hr * 0.5, hx + hr * 0.75, hy + hr * 0.42)
            cr.close_path(); col('#e85d04'); cr.fill_preserve(); ink(L * 0.01)
        else:
            c = it.get('color', {'kitten': '#f4a261', 'bunny': '#e9ecef', 'puppy': '#c08552'}[k]); c2 = it.get('color2', {'kitten': '#fff3e0', 'bunny': '#ffffff', 'puppy': '#f3e9dc'}[k])
            bw, bh = L * 0.22, L * 0.2; hr = L * 0.19; hx, hy = L * 0.04, -bh * 2 - hr * 0.55
            tail_sw = math.sin(tt * (9 if k == 'puppy' else 2.5)) * (0.5 if k == 'puppy' else 0.25)
            cr.save(); cr.translate(-bw * 0.85, -bh * 0.9); cr.rotate(tail_sw)   # tail
            if k == 'bunny': cr.new_path(); cr.arc(0, 0, L * 0.07, 0, 2 * math.pi); col(c2); cr.fill_preserve(); ink(L * 0.01)
            else:
                cr.new_path(); cr.move_to(0, 0); cr.curve_to(-L * 0.12, -L * 0.05, -L * 0.15, -L * 0.2, -L * 0.08, -L * (0.3 if k == 'kitten' else 0.2))
                cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.065); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke_preserve(); col(c); cr.set_line_width(L * 0.045); cr.stroke()
            cr.restore()
            for q in (-1, 1):   # back feet / legs
                ellipse(q * bw * 0.55, -L * 0.03, L * 0.07, L * 0.04); col(c); cr.fill_preserve(); ink(L * 0.01)
            ellipse(0, -bh, bw, bh); col(c); cr.fill_preserve(); ink(L * 0.014)
            ellipse(bw * 0.15, -bh * 0.9, bw * 0.55, bh * 0.65); col(c2); cr.fill()   # tummy
            for q, wv in ((-1, 0.0), (1, wav)):   # front paws; the right one can wave
                cr.save(); cr.translate(q * bw * 0.45 + bw * 0.1, -bh * 1.3); cr.rotate(-wv * (1.8 + 0.4 * math.sin(tt * 10)))
                ellipse(0, bh * 0.45, L * 0.045, bh * 0.45); col(c); cr.fill_preserve(); ink(L * 0.01); cr.restore()
            # ears
            if k == 'kitten':
                for q in (-1, 1):
                    cr.new_path(); cr.move_to(hx + q * hr * 0.85, hy - hr * 0.35); cr.line_to(hx + q * hr * 0.7, hy - hr * 1.25); cr.line_to(hx + q * hr * 0.15, hy - hr * 0.8); cr.close_path()
                    col(c); cr.fill_preserve(); ink(L * 0.012)
                    cr.new_path(); cr.move_to(hx + q * hr * 0.7, hy - hr * 0.5); cr.line_to(hx + q * hr * 0.65, hy - hr * 1.0); cr.line_to(hx + q * hr * 0.35, hy - hr * 0.75); cr.close_path(); col('#ffafcc'); cr.fill()
            elif k == 'bunny':
                for q in (-1, 1):
                    cr.save(); cr.translate(hx + q * hr * 0.4, hy - hr * 0.7); cr.rotate(q * 0.15 + math.sin(tt * 2 + q) * 0.06 + (0.5 * q if it.get('floppy', False) and q > 0 else 0))
                    ellipse(0, -hr * 0.8, hr * 0.28, hr * 0.85); col(c); cr.fill_preserve(); ink(L * 0.012)
                    ellipse(0, -hr * 0.75, hr * 0.14, hr * 0.6); col('#ffafcc'); cr.fill(); cr.restore()
            cr.new_path(); cr.arc(hx, hy, hr, 0, 2 * math.pi); col(c); cr.fill_preserve(); ink(L * 0.014)
            if k == 'puppy':
                ellipse(hx + hr * 0.38, hy - hr * 0.18, hr * 0.2, hr * 0.17); col(it.get('ear', '#7f5539'), 0.75); cr.fill()   # patch round one eye
                for q in (-1, 1):   # floppy ears hanging at the sides of the head
                    cr.save(); cr.translate(hx + q * hr * 0.92, hy - hr * 0.45); cr.rotate(q * (0.35 + 0.12 * math.sin(tt * 5)))
                    ellipse(q * hr * 0.06, hr * 0.42, hr * 0.2, hr * 0.48); col(it.get('ear', '#7f5539')); cr.fill_preserve(); ink(L * 0.012); cr.restore()
            ellipse(hx, hy + hr * 0.35, hr * 0.5, hr * 0.35); col(c2); cr.fill()   # muzzle
            eyes(hx, hy - hr * 0.15, hr * 0.22, hr * 0.38)
            cheeks(hx, hy + hr * 0.25, hr * 0.12)
            ellipse(hx, hy + hr * 0.18, hr * (0.12 if k == 'puppy' else 0.08), hr * (0.08 if k == 'puppy' else 0.06)); col('#1b1712' if k == 'puppy' else '#ff4d6d'); cr.fill()   # nose
            if k == 'kitten':
                for q in (-1, 1):
                    for w_ in (-1, 1): cr.new_path(); cr.move_to(hx + q * hr * 0.35, hy + hr * 0.3 + w_ * hr * 0.05); cr.line_to(hx + q * hr * 0.95, hy + hr * 0.25 + w_ * hr * 0.15); cr.set_source_rgba(*R.INK, 0.7); cr.set_line_width(L * 0.006); cr.stroke()
            if mo < 0.15 and happy < 0.5 and k != 'puppy':   # closed mouth: a little w-shaped smile
                cr.new_path(); cr.arc(hx - hr * 0.1, hy + hr * 0.36, hr * 0.1, 0.2, math.pi - 0.2); cr.arc(hx + hr * 0.1, hy + hr * 0.36, hr * 0.1, 0.2, math.pi - 0.2)
                cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.007); cr.stroke()
            else:
                ellipse(hx, hy + hr * 0.48, hr * 0.15, hr * (0.04 + 0.15 * mo)); col('#7a1f2b'); cr.fill_preserve(); ink(L * 0.008)   # mouth
            if k == 'bunny': R.round_rect(cr, hx - hr * 0.07, hy + hr * 0.42, hr * 0.14, hr * 0.13, hr * 0.03); col('#ffffff'); cr.fill_preserve(); ink(L * 0.005)   # buck tooth
            if k == 'puppy' and (talk > 0.1 or happy > 0.5): ellipse(hx, hy + hr * 0.68, hr * 0.1, hr * 0.12); col('#ff8fab'); cr.fill_preserve(); ink(L * 0.006)   # tongue
        cr.restore()

    elif k in ('bone', 'skeleton', 'marrow', 'stairs', 'detector'):   # "What if your bones were steel?" (2026-12-05)
        L = s; steel = it.get('steel', False); tt = t - t_in
        BONE, STEEL, STEEL2 = '#f6ecd2', '#aeb6bf', '#6c757d'

        def metal(x0, y0, x1, y1):   # brushed-steel gradient with a bright band
            g = cairo.LinearGradient(x0, y0, x1, y1)
            for o, c in ((0, '#7d8791'), (0.35, '#d9dee3'), (0.5, '#ffffff'), (0.65, '#c3cad1'), (1, '#6c757d')): g.add_color_stop_rgb(o, *R.hexc(c)[:3])
            return g

        def bone_path(l, th):   # dog-bone outline centred at 0,0, length l, shaft thickness th
            kr = th * 0.85; ex = l / 2 - kr * 0.9
            cr.new_path()
            for sx in (-1, 1):
                for sy in (-1, 1): cr.new_sub_path(); cr.arc(sx * ex, sy * kr * 0.72, kr, 0, 2 * math.pi)
            cr.new_sub_path(); cr.rectangle(-ex, -th / 2, 2 * ex, th)

        def paint_bone(l, th, fill_steel):
            cr.set_fill_rule(cairo.FILL_RULE_WINDING); bone_path(l, th)
            ink(max(4, th * 0.18))   # thick outline first, the fill then hides the inner overlaps: only the outer contour stays
            bone_path(l, th)
            if fill_steel: cr.set_source(metal(0, -th * 1.6, 0, th * 1.6))
            else: col(BONE)
            cr.fill()
            if not fill_steel:   # little shading line along the shaft
                cr.new_path(); cr.move_to(-l * 0.3, th * 0.18); cr.line_to(l * 0.3, th * 0.18); cr.set_source_rgba(0.75, 0.62, 0.4, 0.5); cr.set_line_width(th * 0.12); cr.stroke()

        if k == 'bone':   # big cartoon bone: steel (bool); kf crack 0..1, heal 0..1 (crack closes, sparkles), bend 0..1 (steel bends and stays)
            th = L * 0.16; crack = R.clamp(kfv('crack', 0.0)); heal = R.clamp(kfv('heal', 0.0)); bend = R.clamp(kfv('bend', 0.0))
            cr.save(); cr.translate(x, y); cr.rotate(math.radians(it.get('angle', 0)))
            if bend > 0.001:
                for side in (-1, 1):
                    cr.save(); cr.rotate(side * -bend * 0.32)
                    cr.rectangle(0 if side > 0 else -L, -L, L, 2 * L); cr.clip(); paint_bone(L, th, steel); cr.restore()
                cr.new_path(); cr.arc(0, 0, th * 0.55, 0, 2 * math.pi); cr.set_source(metal(0, -th, 0, th)) if steel else col(BONE); cr.fill_preserve(); ink(max(2, th * 0.09))
            else:
                paint_bone(L, th, steel)
            vis = crack * (1 - heal)
            if vis > 0.01:   # zigzag crack across the shaft
                cr.new_path(); pts = [(-th * 0.08, -th / 2), (th * 0.1, -th * 0.2), (-th * 0.12, th * 0.05), (th * 0.08, th * 0.25), (-th * 0.05, th / 2)]
                cr.move_to(*pts[0])
                for p in pts[1:]: cr.line_to(*p)
                cr.set_source_rgba(*R.INK, vis); cr.set_line_width(th * (0.08 + 0.1 * vis)); cr.set_line_join(cairo.LINE_JOIN_MITER); cr.stroke()
            if 0.02 < heal < 0.98:   # healing sparkles
                for j in range(5):
                    a = j * 1.26 + tt * 2; rr = th * (0.7 + 0.25 * math.sin(tt * 6 + j))
                    sx_, sy_ = math.cos(a) * rr, math.sin(a) * rr * 0.8; sz = th * 0.14 * (0.6 + 0.4 * math.sin(tt * 9 + j))
                    cr.new_path(); cr.move_to(sx_, sy_ - sz); cr.line_to(sx_ + sz * 0.3, sy_ - sz * 0.3); cr.line_to(sx_ + sz, sy_); cr.line_to(sx_ + sz * 0.3, sy_ + sz * 0.3)
                    cr.line_to(sx_, sy_ + sz); cr.line_to(sx_ - sz * 0.3, sy_ + sz * 0.3); cr.line_to(sx_ - sz, sy_); cr.line_to(sx_ - sz * 0.3, sy_ - sz * 0.3); cr.close_path()
                    col('#ffd60a'); cr.fill()
            cr.restore()

        elif k == 'skeleton':   # front cartoon skeleton, height s; steel (bool); kf walk 0..1 (legs/arms swing), strain 0..1 (shaking + sweat drops)
            wk = R.clamp(kfv('walk', 0.0)); stn = R.clamp(kfv('strain', 0.0)); H_ = L
            sw = math.sin(tt * 7) * 0.35 * wk; shake = math.sin(tt * 40) * H_ * 0.006 * stn
            cr.save(); cr.translate(x + shake, y - H_ / 2)   # (x, y) = centre; feet at y + s/2
            fillc = lambda: cr.set_source(metal(-H_ * 0.2, 0, H_ * 0.2, H_)) if steel else col(BONE)
            lwb = H_ * 0.045
            def limb(x0, y0, ang, length, knob=True):
                cr.save(); cr.translate(x0, y0); cr.rotate(ang)
                for (a0, a1, w_) in ((0, length, lwb),):
                    cr.new_path(); cr.move_to(0, a0); cr.line_to(0, a1); cr.set_line_cap(cairo.LINE_CAP_ROUND)
                    cr.set_source_rgba(*R.INK, 1); cr.set_line_width(w_ + lwb * 0.45); cr.stroke_preserve(); fillc(); cr.set_line_width(w_); cr.stroke()
                if knob:
                    cr.new_path(); cr.arc(0, length, lwb * 0.75, 0, 2 * math.pi); fillc(); cr.fill_preserve(); ink(lwb * 0.25)
                cr.restore()
            # legs (behind pelvis)
            limb(-H_ * 0.07, H_ * 0.58, sw, H_ * 0.4); limb(H_ * 0.07, H_ * 0.58, -sw, H_ * 0.4)
            # spine
            cr.new_path()
            for j in range(7):
                cr.new_sub_path(); R.round_rect(cr, -H_ * 0.035, H_ * (0.22 + j * 0.052), H_ * 0.07, H_ * 0.04, H_ * 0.012)
            fillc(); cr.fill_preserve(); ink(lwb * 0.25)
            # ribs
            for j in range(4):
                yy = H_ * (0.26 + j * 0.055); ww = H_ * (0.17 - j * 0.012)
                cr.new_path(); cr.move_to(-ww, yy + H_ * 0.03); cr.curve_to(-ww * 0.9, yy - H_ * 0.03, -H_ * 0.03, yy - H_ * 0.02, 0, yy)
                cr.curve_to(H_ * 0.03, yy - H_ * 0.02, ww * 0.9, yy - H_ * 0.03, ww, yy + H_ * 0.03)
                cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lwb * 0.9); cr.stroke_preserve(); fillc(); cr.set_line_width(lwb * 0.55); cr.stroke()
            # pelvis
            cr.new_path(); cr.move_to(-H_ * 0.13, H_ * 0.56); cr.curve_to(-H_ * 0.14, H_ * 0.5, -H_ * 0.06, H_ * 0.53, 0, H_ * 0.56)
            cr.curve_to(H_ * 0.06, H_ * 0.53, H_ * 0.14, H_ * 0.5, H_ * 0.13, H_ * 0.56); cr.curve_to(H_ * 0.1, H_ * 0.63, -H_ * 0.1, H_ * 0.63, -H_ * 0.13, H_ * 0.56)
            cr.close_path(); fillc(); cr.fill_preserve(); ink(lwb * 0.3)
            # arms
            limb(-H_ * 0.18, H_ * 0.25, 0.25 - sw, H_ * 0.32); limb(H_ * 0.18, H_ * 0.25, -0.25 + sw, H_ * 0.32)
            # skull
            cr.new_path(); cr.arc(0, H_ * 0.1, H_ * 0.1, 0, 2 * math.pi); fillc(); cr.fill_preserve(); ink(lwb * 0.3)
            R.round_rect(cr, -H_ * 0.055, H_ * 0.16, H_ * 0.11, H_ * 0.06, H_ * 0.02); fillc(); cr.fill_preserve(); ink(lwb * 0.25)
            for q in (-1, 1): ellipse(q * H_ * 0.04, H_ * 0.09, H_ * 0.028, H_ * 0.032); col('#1b1712'); cr.fill()
            for q in (-1, 0, 1): cr.new_path(); cr.move_to(q * H_ * 0.025, H_ * 0.17); cr.line_to(q * H_ * 0.025, H_ * 0.215); cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(lwb * 0.18); cr.stroke()
            if stn > 0.05:   # sweat drops fly off the skull
                for j in range(3):
                    ph = (tt * 1.4 + j / 3) % 1; dx = (1 if j % 2 else -1) * H_ * (0.1 + 0.12 * ph); dy = H_ * (0.02 - 0.06 * ph + 0.15 * ph * ph)
                    cr.new_path(); cr.move_to(dx, dy - H_ * 0.02); cr.curve_to(dx + H_ * 0.014, dy, dx + H_ * 0.012, dy + H_ * 0.016, dx, dy + H_ * 0.016)
                    cr.curve_to(dx - H_ * 0.012, dy + H_ * 0.016, dx - H_ * 0.014, dy, dx, dy - H_ * 0.02); col('#4cc9f0', stn * (1 - ph)); cr.fill()
            cr.restore()

        elif k == 'marrow':   # cross-section of a long bone: cream ring, red marrow inside making red blood cells that drift out; steel (bool): solid metal, nothing comes out
            fl = R.clamp(kfv('flow', 1.0)); rr = L * 0.5
            cr.save(); cr.translate(x, y)
            cr.new_path(); cr.arc(0, 0, rr, 0, 2 * math.pi)
            if steel: cr.set_source(metal(-rr, -rr, rr, rr)); cr.fill_preserve(); ink(rr * 0.04)
            else:
                col(BONE); cr.fill_preserve(); ink(rr * 0.04)
                cr.new_path(); cr.arc(0, 0, rr * 0.66, 0, 2 * math.pi); col('#c1121f'); cr.fill_preserve(); ink(rr * 0.025)
                for j in range(26):   # spongy texture + cells inside
                    a = j * 2.4; d = rr * 0.55 * ((j * 37) % 100) / 100
                    cr.new_path(); cr.arc(math.cos(a) * d, math.sin(a) * d, rr * 0.06, 0, 2 * math.pi); col('#e63946'); cr.fill_preserve(); cr.set_source_rgba(0.5, 0, 0, 0.5); cr.set_line_width(rr * 0.012); cr.stroke()
                for j in range(14):   # red blood cells drifting up and out
                    ph = (tt * 0.45 + j / 14) % 1; a = j * 2.1
                    cx_, cy_ = math.cos(a) * rr * 0.3 + math.sin(tt + j) * rr * 0.1, -rr * 0.1 - ph * rr * 1.7
                    al = fl * min(1, ph * 5) * (1 - ph)
                    if al <= 0.02: continue
                    ellipse(cx_, cy_, rr * 0.1, rr * 0.075); col('#e63946', al); cr.fill_preserve(); cr.set_source_rgba(*R.INK, al * 0.8); cr.set_line_width(rr * 0.015); cr.stroke()
                    ellipse(cx_, cy_, rr * 0.045, rr * 0.03); col('#9d0208', al * 0.7); cr.fill()
            cr.restore()

        elif k == 'stairs':   # staircase rising to the right; steps (int), color
            n = it.get('steps', 6); w_ = L; hgt = L * it.get('rise', 0.8); sw_, sh_ = w_ / n, hgt / n; c = it.get('color', '#bc8a5f')
            cr.save(); cr.translate(x - w_ / 2, y)   # (x, y) = bottom centre
            cr.new_path(); cr.move_to(0, 0)
            for j in range(n): cr.line_to(j * sw_, -(j + 1) * sh_); cr.line_to((j + 1) * sw_, -(j + 1) * sh_)
            cr.line_to(w_, 0); cr.close_path(); col(c); cr.fill_preserve(); ink(lw * 1.4)
            for j in range(n): cr.new_path(); cr.move_to(j * sw_, -(j + 1) * sh_ + sh_ * 0.15); cr.line_to((j + 1) * sw_, -(j + 1) * sh_ + sh_ * 0.15); cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(sh_ * 0.12); cr.stroke()
            cr.restore()

        elif k == 'detector':   # airport walk-through metal detector; kf alarm 0..1 (red light flashes, beep zigzags)
            al = R.clamp(kfv('alarm', 0.0)); w_, h_ = L * 0.62, L
            cr.save(); cr.translate(x, y)   # (x, y) = centre
            for q in (-1, 1):
                R.round_rect(cr, q * w_ / 2 - L * 0.06, -h_ / 2, L * 0.12, h_, L * 0.02); col('#dee2e6'); cr.fill_preserve(); ink(lw * 1.3)
                for j in range(5):
                    on = al > 0.5 and (int(tt * 8) + j) % 2 == 0
                    cr.new_path(); cr.arc(q * w_ / 2, -h_ * 0.3 + j * h_ * 0.12, L * 0.018, 0, 2 * math.pi); col('#ff006e' if on else '#adb5bd'); cr.fill()
            R.round_rect(cr, -w_ / 2 - L * 0.06, -h_ / 2 - L * 0.12, w_ + L * 0.12, L * 0.14, L * 0.03); col('#495057'); cr.fill_preserve(); ink(lw * 1.3)
            flash = al > 0.5 and int(tt * 6) % 2 == 0
            cr.new_path(); cr.arc(0, -h_ / 2 - L * 0.05, L * 0.04, 0, 2 * math.pi); col('#ff0a54' if flash else '#6c757d'); cr.fill_preserve(); ink(lw)
            if flash:
                g = cairo.RadialGradient(0, -h_ / 2 - L * 0.05, 0, 0, -h_ / 2 - L * 0.05, L * 0.3); g.add_color_stop_rgba(0, 1, 0.1, 0.3, 0.6); g.add_color_stop_rgba(1, 1, 0.1, 0.3, 0)
                cr.set_source(g); cr.paint()
            if al > 0.3:   # BEEP zigzags out of the top corners
                for q in (-1, 1):
                    for j in range(3):
                        ph = (tt * 2 + j / 3) % 1; ox, oy = q * (w_ / 2 + L * 0.1 + ph * L * 0.25), -h_ / 2 - L * 0.1 - ph * L * 0.1
                        cr.new_path(); cr.move_to(ox, oy - L * 0.05)
                        for m in range(4): cr.line_to(ox + q * L * 0.03 * (m % 2), oy - L * 0.05 + m * L * 0.03)
                        cr.set_source_rgba(1, 0.04, 0.33, al * (1 - ph)); cr.set_line_width(lw * 1.4); cr.stroke()
            cr.restore()

    elif k in ('arm', 'cactus', 'mosquito', 'skinlayers', 'rhino', 'bathscale'):   # Príbehobox 'What if your skin were 100x thicker?' (2026-12-06)
        L = s; tt = t - t_in; HIDE, HIDE2 = '#9c8f80', '#7d7166'
        cr.save()
        if k == 'arm':   # forearm from the left edge, hand at (x, y); kf thick 0..1 (a wrinkled hide layer grows round it), poke 0..1 + tool paper/thorn
            thick = R.clamp(kfv('thick', 0.0)); poke = R.clamp(kfv('poke', 0.0)); tool = it.get('tool'); skin = it.get('skin', '#f4c7a1')
            ah = L * 0.17; th = ah * 0.85 * thick; bob = math.sin(tt * 2.2) * L * 0.006
            cr.translate(x, y + bob)
            def armpath():
                cr.new_path(); R.round_rect(cr, -L * 1.6, -ah / 2, L * 1.6 + ah * 0.2, ah, ah * 0.3)
                cr.new_sub_path(); ellipse(ah * 0.45, -ah * 0.02, ah * 0.72, ah * 0.62)
                cr.new_sub_path(); ellipse(ah * 0.05, -ah * 0.55, ah * 0.32, ah * 0.2)   # thumb
                for j in range(4):   # finger tips
                    cr.new_sub_path(); ellipse(ah * 1.05, -ah * 0.42 + j * ah * 0.28, ah * 0.24, ah * 0.15)
            armpath()
            if th > 0.5:
                cr.set_source_rgba(*R.INK, 1); cr.set_line_width(2 * th + lw * 2.2); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
                col(HIDE); cr.set_line_width(2 * th); cr.stroke_preserve()
                col(skin); cr.fill()
                for j in range(14):   # wrinkles and plates in the hide
                    px = -L * 1.0 + j * L * 0.075
                    for q in (-1, 1):
                        cr.new_path(); cr.arc(px, q * (ah / 2 + th * 0.5), th * 0.35, 0.3 if q < 0 else math.pi + 0.3, (math.pi - 0.3) if q < 0 else 2 * math.pi - 0.3)
                        col(HIDE2, min(1, thick * 1.5)); cr.set_line_width(max(1.5, th * 0.08)); cr.stroke()
            else:
                col(skin); cr.fill_preserve(); ink(lw * 1.6)
            top = -ah / 2 - th; cx_ = -L * 0.4
            if tool and poke > 0.01:
                hit = R.clamp((poke - 0.55) / 0.45); fall = R.clamp(poke / 0.55)
                cr.save(); cr.translate(cx_, top - (1 - fall) * L * 0.45)
                if tool == 'paper':
                    hh, w2 = L * 0.34, L * 0.14; b = hit * hh * 0.55
                    cr.new_path(); cr.move_to(-w2, 0); cr.curve_to(-w2 + b * 0.3, -hh * 0.4, -w2 + b * 1.4, -hh * 0.7, -w2 + b * 1.1, -hh)
                    cr.line_to(w2 + b * 1.1, -hh); cr.curve_to(w2 + b * 1.4, -hh * 0.7, w2 + b * 0.3, -hh * 0.4, w2, 0); cr.close_path()
                    col('#ffffff'); cr.fill_preserve(); ink(lw * 1.4)
                    for j in range(4):
                        yy = -hh * (0.3 + j * 0.15); cr.new_path(); cr.move_to(-w2 * 0.7 + b * (0.3 + j * 0.25), yy); cr.line_to(w2 * 0.7 + b * (0.3 + j * 0.25), yy)
                        cr.set_source_rgba(0.6, 0.7, 0.9, 0.8); cr.set_line_width(lw * 0.7); cr.stroke()
                else:   # thorn: a brown spike that snaps in two
                    hh = L * 0.2; cr.save()
                    if hit > 0.3:
                        cr.translate(L * 0.08 * hit, -L * 0.1 * hit); cr.rotate(2.5 * hit)
                    cr.new_path(); cr.move_to(-hh * 0.12, -hh * 0.45); cr.line_to(hh * 0.12, -hh * 0.45); cr.line_to(0, 0); cr.close_path(); col('#8d5524'); cr.fill_preserve(); ink(lw); cr.restore()
                    off = -hh * 0.45 if hit <= 0.3 else -hh * 0.45 - L * 0.02
                    cr.new_path(); cr.move_to(-hh * 0.2, off - hh * 0.6); cr.line_to(hh * 0.2, off - hh * 0.6); cr.line_to(hh * 0.12, off); cr.line_to(-hh * 0.12, off); cr.close_path(); col('#a0522d'); cr.fill_preserve(); ink(lw)
                cr.restore()
                if hit > 0.05 and thick > 0.4:   # 'tink' spark at the contact point
                    a_ = 1 - R.clamp((hit - 0.05) / 0.9)
                    for j in range(8):
                        ang = j * math.pi / 4; r0, r1 = L * 0.03, L * (0.06 + 0.06 * hit)
                        cr.new_path(); cr.move_to(cx_ + math.cos(ang) * r0, top + math.sin(ang) * r0); cr.line_to(cx_ + math.cos(ang) * r1, top + math.sin(ang) * r1)
                        cr.set_source_rgba(1, 0.85, 0.1, a_); cr.set_line_width(lw * 1.4); cr.stroke()

        elif k == 'cactus':   # saguaro with two arms, spines and a pink flower; (x, y) = bottom centre, height s; kf squish 0..1 (wobbles)
            sq = R.clamp(kfv('squish', 0.0)); c = it.get('color', '#2d6a4f')
            cr.translate(x, y); cr.scale(1 + 0.06 * sq * math.sin(tt * 14), 1 - 0.04 * sq * math.sin(tt * 14))
            bw = L * 0.2
            def column(x0, y0, w_, h_):
                R.round_rect(cr, x0 - w_ / 2, y0 - h_, w_, h_, w_ / 2)
            cr.new_path(); column(0, 0, bw, L)
            cr.move_to(0, 0)
            cr.new_sub_path(); R.round_rect(cr, -bw * 1.6, -L * 0.42, bw * 1.2, bw * 0.55, bw * 0.27); cr.new_sub_path(); column(-bw * 1.3, -L * 0.42 + bw * 0.5, bw * 0.55, L * 0.32)
            cr.new_sub_path(); R.round_rect(cr, bw * 0.4, -L * 0.55, bw * 1.2, bw * 0.55, bw * 0.27); cr.new_sub_path(); column(bw * 1.3, -L * 0.55 + bw * 0.5, bw * 0.55, L * 0.28)
            col(c); cr.fill_preserve(); ink(lw * 1.4)
            for j in range(3):   # ribs
                cr.new_path(); cr.move_to(-bw * 0.25 + j * bw * 0.25, -L * 0.05); cr.line_to(-bw * 0.25 + j * bw * 0.25, -L * 0.92); cr.set_source_rgba(0, 0.2, 0.1, 0.35); cr.set_line_width(lw); cr.stroke()
            for j in range(26):   # spines
                px = ((j * 37) % 100) / 100 * bw * 0.9 - bw * 0.45; py = -L * (0.08 + 0.85 * ((j * 53) % 100) / 100)
                cr.new_path(); cr.move_to(px, py); cr.line_to(px + (lw * 3 if j % 2 else -lw * 3), py - lw * 2.5); cr.set_source_rgba(1, 0.97, 0.85, 1); cr.set_line_width(lw * 0.6); cr.stroke()
            for j in range(5):
                a = j * 2 * math.pi / 5 + tt * 0.5; cr.new_path(); ellipse(math.cos(a) * bw * 0.16, -L - bw * 0.05 + math.sin(a) * bw * 0.12, bw * 0.13, bw * 0.09); col('#ff70a6'); cr.fill_preserve(); ink(lw * 0.6)
            cr.new_path(); cr.arc(0, -L - bw * 0.05, bw * 0.08, 0, 2 * math.pi); col('#ffd60a'); cr.fill()

        elif k == 'mosquito':   # cartoon mosquito, side view, centre (x, y), size s; buzzing wings; kf bend 0..1 (the needle bends into a zigzag), land 0..1 (stops bobbing)
            bend = R.clamp(kfv('bend', 0.0)); land = R.clamp(kfv('land', 0.0)); face = it.get('facing', 1)
            cr.translate(x, y + math.sin(tt * 5) * L * 0.06 * (1 - land)); cr.scale(face, 1)
            for q in (-1, 1):   # legs
                for j in range(3):
                    cr.new_path(); cr.move_to(-L * 0.05 + j * L * 0.08, L * 0.05); cr.line_to(-L * 0.15 + j * L * 0.1 + q * L * 0.04, L * 0.22); cr.line_to(-L * 0.2 + j * L * 0.12 + q * L * 0.06, L * 0.32)
                    cr.set_source_rgba(*R.INK, 0.9); cr.set_line_width(lw * 0.8); cr.stroke()
            fl = 0.35 + 0.65 * abs(math.sin(tt * 55))
            for q in (0, 1):   # wings
                cr.save(); cr.translate(-L * 0.02, -L * 0.06); cr.rotate(-0.5 - q * 0.35); ellipse(-L * 0.12, 0, L * 0.2, L * 0.07 * fl)
                cr.set_source_rgba(0.85, 0.95, 1, 0.55); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.5); cr.set_line_width(lw * 0.6); cr.stroke(); cr.restore()
            ellipse(-L * 0.18, L * 0.02, L * 0.2, L * 0.07); col('#6c584c'); cr.fill_preserve(); ink(lw)   # abdomen
            for j in range(3):
                cr.new_path(); cr.move_to(-L * 0.28 + j * L * 0.08, -L * 0.04); cr.line_to(-L * 0.28 + j * L * 0.08, L * 0.08); cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(lw * 0.9); cr.stroke()
            ellipse(L * 0.04, 0, L * 0.08, L * 0.07); col('#7f5539'); cr.fill_preserve(); ink(lw)   # thorax
            cr.new_path(); cr.arc(L * 0.14, L * 0.02, L * 0.055, 0, 2 * math.pi); col('#7f5539'); cr.fill_preserve(); ink(lw)   # head
            cr.new_path(); cr.arc(L * 0.16, L * 0.0, L * 0.03, 0, 2 * math.pi); col('#d00000'); cr.fill()
            cr.new_path(); cr.arc(L * 0.17, -L * 0.008, L * 0.01, 0, 2 * math.pi); col('#ffffff'); cr.fill()
            # the needle (proboscis): straight down-forward, or bent in a zigzag
            x0, y0 = L * 0.18, L * 0.05; ln = L * 0.3
            cr.new_path(); cr.move_to(x0, y0)
            if bend < 0.05: cr.line_to(x0 + ln * 0.35, y0 + ln * 0.94)
            else:
                for m in range(1, 7):
                    u = m / 6; zz = (L * 0.04 * bend) * (1 if m % 2 else -1)
                    cr.line_to(x0 + ln * 0.35 * u * (1 - 0.5 * bend) + zz, y0 + ln * 0.94 * u * (1 - 0.45 * bend))
            cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.1); cr.stroke()

        elif k == 'skinlayers':   # skin cross-section block: fat, dermis (nerve endings, sweat gland + duct, hair), epidermis; kf thick 0..1 (hide layer on top), touch 0..1, sweat 0..1
            thick = R.clamp(kfv('thick', 0.0)); touch = R.clamp(kfv('touch', 0.0)); sweat = R.clamp(kfv('sweat', 0.0))
            w_ = L; hb = L * 0.6; hid = L * 0.4 * thick; bot = hb / 2
            cr.translate(x, y)
            x0 = -w_ / 2; yf, yd, ye = bot - hb * 0.22, bot - hb * 0.8, bot - hb   # tops of fat, dermis, epidermis
            topy = ye - hid
            cr.new_path(); cr.rectangle(x0, topy, w_, bot - topy); cr.save(); cr.clip()
            col('#ffe8a3'); cr.rectangle(x0, yf, w_, bot - yf); cr.fill()
            for j in range(9): cr.new_path(); ellipse(x0 + w_ * (0.06 + j * 0.11), yf + hb * 0.11 + (j % 2) * hb * 0.04, w_ * 0.05, hb * 0.07); cr.set_source_rgba(0.85, 0.7, 0.3, 0.6); cr.set_line_width(lw * 0.7); cr.stroke()
            col('#f7a9a8'); cr.rectangle(x0, yd, w_, yf - yd); cr.fill()
            cr.new_path(); cr.move_to(x0, ye)   # epidermis with a wavy bottom edge
            cr.line_to(x0 + w_, ye); cr.line_to(x0 + w_, yd)
            for j in range(13): cr.line_to(x0 + w_ * (1 - j / 12), yd + math.sin(j * 1.6) * hb * 0.03)
            cr.close_path(); col('#f4c7a1'); cr.fill()
            if hid > 1:   # the hide: plates and wrinkles
                col(HIDE); cr.rectangle(x0, topy, w_, hid + 1); cr.fill()
                for j in range(int(3 + 5 * thick)):
                    yy = topy + hid * (j + 0.5) / (3 + 5 * thick); cr.new_path(); cr.move_to(x0, yy)
                    for m in range(9): cr.line_to(x0 + w_ * m / 8, yy + math.sin(m * 1.9 + j) * L * 0.008)
                    col(HIDE2, 0.9); cr.set_line_width(lw * 0.9); cr.stroke()
            # hair from a follicle
            cr.new_path(); ellipse(x0 + w_ * 0.82, yf - hb * 0.08, w_ * 0.025, hb * 0.07); col('#c9184a', 0.7); cr.fill()
            cr.new_path(); cr.move_to(x0 + w_ * 0.82, yf - hb * 0.1); cr.curve_to(x0 + w_ * 0.81, ye, x0 + w_ * 0.84, topy - L * 0.05, x0 + w_ * 0.88, topy - L * 0.1)
            cr.set_source_rgba(0.17, 0.1, 0.07, 1); cr.set_line_width(lw * 1.2); cr.stroke()
            # sweat gland coil + duct
            gx = x0 + w_ * 0.62
            cr.new_path()
            for m in range(30): a = m * 0.7; cr.line_to(gx + math.cos(a) * w_ * 0.035 + m * 0.0, yf - hb * 0.05 + math.sin(a) * hb * 0.035)
            cr.set_source_rgba(0.2, 0.45, 0.8, 0.9); cr.set_line_width(lw * 1.2); cr.stroke()
            cr.new_path(); cr.move_to(gx, yf - hb * 0.08); cr.curve_to(gx - w_ * 0.03, yd, gx + w_ * 0.02, ye + hb * 0.05, gx, ye); cr.line_to(gx, topy)
            cr.set_source_rgba(0.2, 0.45, 0.8, 0.7); cr.set_line_width(lw * 1.3); cr.stroke()
            if sweat > 0.02:
                for j in range(4):
                    ph = (tt * 0.8 + j / 4) % 1; yy = yf - hb * 0.08 + (topy - (yf - hb * 0.08)) * ph
                    if hid > L * 0.05 and yy < ye - hid * 0.15: continue   # trapped under the hide
                    cr.new_path(); cr.arc(gx, yy, L * 0.012, 0, 2 * math.pi); col('#4cc9f0', sweat); cr.fill()
            # nerve endings: yellow fibres from the bottom with bulbs just under the epidermis
            nx = [x0 + w_ * f for f in (0.15, 0.32, 0.46)]
            lit = touch * (1 - R.clamp((thick - 0.3) / 0.4))
            for j, xx in enumerate(nx):
                cr.new_path(); cr.move_to(xx - w_ * 0.03, bot); cr.curve_to(xx + w_ * 0.03, yf, xx - w_ * 0.02, yd + hb * 0.15, xx, yd + hb * 0.02)
                cr.set_source_rgba(0.95, 0.75, 0.1, 1); cr.set_line_width(lw * 1.4); cr.stroke()
                cr.new_path(); ellipse(xx, yd + hb * 0.0, w_ * 0.022, hb * 0.04); col('#ffd60a' if lit < 0.3 else '#fff3b0'); cr.fill_preserve(); ink(lw * 0.6)
                if lit > 0.05:   # signals run down to the brain
                    for m in range(3):
                        ph = (tt * 1.5 + m / 3 + j * 0.2) % 1; yy = yd + (bot - yd) * ph
                        cr.new_path(); cr.arc(xx + math.sin(ph * 6) * w_ * 0.01, yy, L * 0.014, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.6, lit * (1 - ph)); cr.fill()
            cr.restore()
            cr.new_path(); cr.rectangle(x0, topy, w_, bot - topy); ink(lw * 1.6)
            if touch > 0.02:   # a fingertip presses the surface; dent rings
                fx = x0 + w_ * 0.32; dent = touch * L * 0.02
                cr.new_path(); ellipse(fx, topy - L * 0.08 + dent, L * 0.09, L * 0.1); col('#f4c7a1'); cr.fill_preserve(); ink(lw * 1.3)
                for m in range(2):
                    ph = (tt * 1.2 + m / 2) % 1; depth = (hid + hb * 0.25) * ph if thick < 0.4 else hid * 0.6 * ph
                    cr.new_path(); ellipse(fx, topy + depth, L * 0.06 * (0.5 + ph), L * 0.015); cr.set_source_rgba(1, 1, 1, touch * (1 - ph) * 0.8); cr.set_line_width(lw); cr.stroke()

        elif k == 'rhino':   # side view rhino, centre (x, y), length s; facing 1/-1; kf walk 0..1, mud 0..1 (brown mud coat), bugs (bool: flies circle it)
            wk = R.clamp(kfv('walk', 0.0)); mud = R.clamp(kfv('mud', 0.0)); face = it.get('facing', 1); c = it.get('color', '#a5a5a5'); c2 = '#7a7a7a'
            cr.translate(x, y + math.sin(tt * 7) * L * 0.006 * wk); cr.scale(face, 1)
            breathe = 1 + 0.012 * math.sin(tt * 2)
            sw = math.sin(tt * 7) * 0.25 * wk
            for j, lx in enumerate((-0.28, 0.18, -0.2, 0.26)):   # legs (back pair darker)
                cr.save(); cr.translate(L * lx, L * 0.08); cr.rotate(sw * (1 if j % 2 else -1))
                R.round_rect(cr, -L * 0.065, 0, L * 0.13, L * 0.24, L * 0.04); col(c2 if j < 2 else c); cr.fill_preserve(); ink(lw * 1.2); cr.restore()
            cr.save(); cr.scale(1, breathe); ellipse(0, 0, L * 0.4, L * 0.2); cr.restore(); col(c); cr.fill_preserve(); ink(lw * 1.5)   # body
            cr.new_path(); cr.move_to(-L * 0.4, -L * 0.02); cr.curve_to(-L * 0.5, L * 0.02 + math.sin(tt * 4) * L * 0.02, -L * 0.48, L * 0.1, -L * 0.47, L * 0.12); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.4); cr.stroke()
            # head
            cr.save(); cr.translate(L * 0.36, -L * 0.02); cr.rotate(0.25 + math.sin(tt * 1.5) * 0.04)
            cr.new_path(); cr.move_to(-L * 0.04, -L * 0.13); cr.curve_to(L * 0.12, -L * 0.14, L * 0.26, -L * 0.04, L * 0.27, L * 0.06); cr.curve_to(L * 0.26, L * 0.13, L * 0.1, L * 0.14, -L * 0.04, L * 0.1); cr.close_path()
            col(c); cr.fill_preserve(); ink(lw * 1.4)
            for (hx, hy, hl, hw) in ((L * 0.23, -L * 0.02, L * 0.16, L * 0.045), (L * 0.13, -L * 0.07, L * 0.08, L * 0.03)):   # horns
                cr.new_path(); cr.move_to(hx - hw, hy); cr.curve_to(hx - hw * 0.5, hy - hl * 0.6, hx + hw * 0.3, hy - hl * 0.9, hx + hw * 0.6, hy - hl); cr.line_to(hx + hw, hy); cr.close_path(); col('#e9dcc9'); cr.fill_preserve(); ink(lw)
            ellipse(-L * 0.02, -L * 0.15, L * 0.03, L * 0.06); col(c); cr.fill_preserve(); ink(lw)   # ear
            blink = 1 if (tt % 3.3) > 0.12 else 0.15
            cr.new_path(); ellipse(L * 0.08, -L * 0.04, L * 0.018, L * 0.018 * blink); col('#1b1712'); cr.fill()
            cr.new_path(); cr.arc(L * 0.24, L * 0.07, L * 0.008, 0, 2 * math.pi); col('#1b1712'); cr.fill()
            cr.restore()
            for (fx, fy) in ((-0.15, -0.18), (0.15, -0.17), (-0.32, -0.1)):   # skin folds
                cr.new_path(); cr.move_to(L * fx, L * fy); cr.curve_to(L * (fx + 0.03), L * (fy + 0.12), L * (fx - 0.02), L * (fy + 0.25), L * (fx + 0.01), L * (fy + 0.36))
                cr.set_source_rgba(*R.INK, 0.45); cr.set_line_width(lw * 1.1); cr.stroke()
            if mud > 0.02:   # brown mud coat on the lower body and legs
                for j in range(16):
                    bx = -L * 0.42 + j * L * 0.055; by = L * (0.05 + 0.06 * math.sin(j * 1.7)) - mud * L * 0.08
                    cr.new_path(); ellipse(bx, by + L * 0.08, L * 0.05, L * 0.08 * mud); col('#6f4518', 0.85 * mud); cr.fill()
                for j in range(5):
                    ph = (tt * 0.5 + j / 5) % 1; cr.new_path(); cr.arc(-L * 0.3 + j * L * 0.14, L * 0.15 + ph * L * 0.15, L * 0.012, 0, 2 * math.pi); col('#6f4518', mud * (1 - ph)); cr.fill()
            if it.get('bugs'):
                for j in range(4):
                    a = tt * (3 + j) + j * 1.6; bx = math.cos(a) * L * (0.3 + 0.08 * j); by = -L * 0.25 + math.sin(a * 1.3) * L * 0.08
                    cr.new_path(); cr.arc(bx, by, L * 0.012, 0, 2 * math.pi); col('#1b1712'); cr.fill()
                    for q in (-1, 1): cr.new_path(); ellipse(bx + q * L * 0.01, by - L * 0.012, L * 0.012, L * 0.006 * abs(math.sin(tt * 40))); cr.set_source_rgba(1, 1, 1, 0.8); cr.fill()

        elif k == 'bathscale':   # bathroom scale, front view; (x, y) = top surface centre, width s; kf load 0..1 (needle swings to the end, shakes, cracks)
            ld = R.clamp(kfv('load', 0.0)); w_ = L; h_ = L * 0.16
            cr.translate(x, y)
            R.round_rect(cr, -w_ / 2, 0, w_, h_, h_ * 0.35); col('#e9ecef'); cr.fill_preserve(); ink(lw * 1.5)
            cr.new_path(); cr.rectangle(-w_ / 2 + h_ * 0.2, -h_ * 0.08, w_ - h_ * 0.4, h_ * 0.1); col('#ced4da'); cr.fill_preserve(); ink(lw)
            dr = h_ * 0.33; cr.new_path(); cr.arc(0, h_ * 0.52, dr * 1.5, math.pi, 2 * math.pi); cr.close_path(); col('#fff3b0'); cr.fill_preserve(); ink(lw)
            for j in range(9):
                a = math.pi + j * math.pi / 8; cr.new_path(); cr.move_to(math.cos(a) * dr * 1.2, h_ * 0.52 + math.sin(a) * dr * 1.2); cr.line_to(math.cos(a) * dr * 1.45, h_ * 0.52 + math.sin(a) * dr * 1.45)
                cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(lw * 0.7); cr.stroke()
            a = math.pi + math.pi * min(1, ld * 1.05) + (math.sin(tt * 30) * 0.06 if ld > 0.9 else 0)
            cr.new_path(); cr.move_to(0, h_ * 0.52); cr.line_to(math.cos(a) * dr * 1.35, h_ * 0.52 + math.sin(a) * dr * 1.35); cr.set_source_rgba(0.85, 0.1, 0.2, 1); cr.set_line_width(lw * 1.3); cr.stroke()
            if ld > 0.95:   # cracks
                for q in (-1, 1):
                    cr.new_path(); cr.move_to(q * w_ * 0.2, 0); cr.line_to(q * w_ * 0.25, h_ * 0.35); cr.line_to(q * w_ * 0.22, h_ * 0.55); cr.line_to(q * w_ * 0.3, h_ * 0.9)
                    cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.2); cr.stroke()
        cr.restore()

    elif k in ('hand', 'ropes', 'puppet', 'piano', 'violin'):   # Nori 'Why can't you lift your ring finger?' (2026-12-10)
        L = s; tt = t - t_in; lw = max(2.0, L * 0.008)
        cr.save()
        if k == 'hand':   # right hand palm down seen from above, fingers up, forearm below. (x, y) = middle of the palm, size s.
            # xray 0..1 (skin fades, tendons show), forearm (bool), hl 'bridges'/'extra'/'shared'/'muscle'; kf: lift_t/lift_i/lift_m/lift_r/lift_p 0..1,
            # fold_m 0..1 (middle finger folded under), strain 0..1 (ring finger fights, shakes, bands glow red), pull 0..1 (muscle bulges, dashes run up the tendons)
            xr = R.clamp(kfv('xray', it.get('xray', 0.0))); hl = it.get('hl', ''); skin = it.get('skin', '#f4c7a1'); st = R.clamp(kfv('strain', 0.0))
            pull = R.clamp(kfv('pull', 0.0)); fold = R.clamp(kfv('fold_m', 0.0))
            lift = {n: R.clamp(kfv('lift_' + n, 0.0)) for n in ('t', 'i', 'm', 'r', 'p')}
            cr.translate(x, y + math.sin(tt * 1.7) * L * 0.004)
            F = [('i', -0.15, 0.36), ('m', -0.05, 0.40), ('r', 0.05, 0.37), ('p', 0.15, 0.29)]
            top = -L * 0.17; fw = L * 0.085
            def skincol(a=1.0): col(skin, a)
            if it.get('forearm', True):   # forearm + muscle belly
                R.round_rect(cr, -L * 0.15, L * 0.2, L * 0.3, L * 0.75, L * 0.1); skincol(1 - 0.55 * xr); cr.fill_preserve(); ink(lw)
                if xr > 0.05:
                    bul = 1 + 0.18 * pull + 0.05 * pull * math.sin(tt * 8)
                    cr.save(); cr.translate(0, L * 0.55); cr.scale(bul, 1)
                    ellipse(0, 0, L * 0.1, L * 0.24); col('#e5383b', xr); cr.fill_preserve(); cr.set_source_rgba(*R.INK, xr); cr.set_line_width(lw); cr.stroke()
                    for j in range(5):
                        cr.move_to(-L * 0.06 + j * L * 0.03, -L * 0.18); cr.curve_to(-L * 0.07 + j * L * 0.03, -L * 0.05, -L * 0.05 + j * L * 0.03, L * 0.05, -L * 0.06 + j * L * 0.03, L * 0.18)
                    cr.set_source_rgba(1, 0.75, 0.75, 0.6 * xr); cr.set_line_width(lw * 0.6); cr.stroke()
                    cr.restore()
                    if hl == 'muscle':
                        cr.new_path(); ellipse(0, L * 0.55, L * 0.14, L * 0.28); cr.set_source_rgba(1, 0.85, 0.2, 0.35 + 0.2 * math.sin(tt * 5)); cr.set_line_width(lw * 3); cr.stroke()
            # palm
            R.round_rect(cr, -L * 0.21, top, L * 0.42, L * 0.42, L * 0.08); skincol(1 - 0.55 * xr); cr.fill_preserve(); ink(lw)
            # thumb (from the lower left of the palm)
            cr.save(); cr.translate(-L * 0.2, L * 0.1); cr.rotate(-0.9 - 0.35 * lift['t'])
            if lift['t'] > 0.02: R.round_rect(cr, -fw / 2 + L * 0.02 * lift['t'], -L * 0.27 + L * 0.02 * lift['t'], fw * 1.05, L * 0.27, fw / 2); cr.set_source_rgba(0, 0, 0, 0.18 * lift['t']); cr.fill()
            R.round_rect(cr, -fw / 2, -L * 0.27, fw * 1.05, L * 0.27, fw / 2); skincol(1 - 0.5 * xr); cr.fill_preserve(); ink(lw); cr.restore()
            tips = {}
            for n, fx, fl in F:   # fingers
                fx *= L; ln = fl * L * (1 - 0.78 * (fold if n == 'm' else 0)); lf = lift[n]
                sh = (math.sin(tt * 38) * L * 0.006 * st) if n == 'r' else 0
                if lf > 0.02:
                    R.round_rect(cr, fx - fw / 2 + L * 0.025 * lf, top - ln + L * 0.03 * lf, fw, ln + fw / 2, fw / 2); cr.set_source_rgba(0, 0, 0, 0.2 * lf); cr.fill()
                w2 = fw * (1 + 0.15 * lf)
                R.round_rect(cr, fx - w2 / 2 + sh - L * 0.01 * lf, top - ln - L * 0.02 * lf, w2, ln + fw / 2, w2 / 2)
                skincol(1 - 0.5 * xr); cr.fill_preserve(); ink(lw)
                if xr < 0.6 and ln > fw * 1.5:   # nail + knuckle lines
                    R.round_rect(cr, fx - w2 * 0.3 + sh - L * 0.01 * lf, top - ln - L * 0.02 * lf + fw * 0.15, w2 * 0.6, fw * 0.55, fw * 0.25); col('#ffe5d9', 1 - xr); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.4 * (1 - xr)); cr.set_line_width(lw * 0.5); cr.stroke()
                    for q in (0.35, 0.65):
                        cr.move_to(fx - w2 * 0.25 + sh, top - ln * q); cr.line_to(fx + w2 * 0.25 + sh, top - ln * q)
                    cr.set_source_rgba(*R.INK, 0.25 * (1 - xr)); cr.set_line_width(lw * 0.5); cr.stroke()
                if n == 'm' and fold > 0.3:   # folded knuckle bump
                    ellipse(fx, top - ln * 0.6, fw * 0.62, fw * 0.5); skincol(); cr.fill_preserve(); ink(lw)
                tips[n] = (fx + sh, top - ln - L * 0.02 * lf)
                if lf > 0.3:   # motion lines: the finger comes up toward you
                    for q in (-1, 1):
                        cr.new_path(); cr.move_to(fx + q * (w2 * 0.8), top - ln * 0.9); cr.line_to(fx + q * (w2 * 1.1), top - ln * 1.05)
                        cr.set_source_rgba(1, 1, 1, 0.9 * lf); cr.set_line_width(lw * 1.4); cr.stroke()
                    cr.new_path(); cr.move_to(fx, top - ln - fw * 1.2); cr.line_to(fx - fw * 0.25, top - ln - fw * 0.85); cr.move_to(fx, top - ln - fw * 1.2); cr.line_to(fx + fw * 0.25, top - ln - fw * 0.85)
                    cr.set_source_rgba(0.02, 0.84, 0.63, lf); cr.set_line_width(lw * 1.5); cr.stroke()
            if xr > 0.05:   # tendons (extensor digitorum) + extra tendons + juncturae bridges
                base = (0, L * 0.38)
                for n, fx, fl in F:
                    tx, ty = tips[n]; cr.new_path(); cr.move_to(base[0] + fx * L * 0.25, base[1]); cr.curve_to(fx * L * 0.7, L * 0.1, tx, top, tx, ty + fw * 0.6)
                    gl = hl == 'shared'
                    cr.set_source_rgba(1, 0.97, 0.8, xr); cr.set_line_width(lw * (2.2 if gl else 1.6)); cr.stroke_preserve()
                    if gl: cr.set_source_rgba(1, 0.85, 0.2, 0.4 * xr); cr.set_line_width(lw * 5); cr.stroke()
                    cr.new_path()
                    if pull > 0.05:   # dashes travelling up the tendons
                        for j in range(3):
                            u = (tt * 0.8 + j / 3) % 1.0; py = base[1] + (ty - base[1]) * u; px = base[0] + fx * L * 0.25 + (tx - base[0] - fx * L * 0.25) * u
                            cr.new_path(); cr.arc(px, py, lw * 1.2, 0, 2 * math.pi); cr.set_source_rgba(1, 0.8, 0.1, pull * xr); cr.fill()
                for n in ('i', 'p'):   # extra own extensor (indicis, digiti minimi)
                    tx, ty = tips[n]; off = -L * 0.02 if n == 'i' else L * 0.02
                    cr.new_path(); cr.move_to(off * 3, L * 0.4); cr.curve_to(tx + off, L * 0.1, tx + off, top, tx + off * 0.5, ty + fw)
                    a = xr * (1 if hl == 'extra' else 0.6); cr.set_source_rgba(0.3, 0.9, 1, a); cr.set_line_width(lw * (2.4 if hl == 'extra' else 1.4)); cr.stroke()
                    if hl == 'extra':
                        cr.new_path(); cr.move_to(off * 3, L * 0.4); cr.curve_to(tx + off, L * 0.1, tx + off, top, tx + off * 0.5, ty + fw); cr.set_source_rgba(0.3, 0.9, 1, 0.3 + 0.2 * math.sin(tt * 5)); cr.set_line_width(lw * 6); cr.stroke()
                by = top + L * 0.12   # bridges near the knuckles
                pts = {n: (fx * L * 0.85, by) for n, fx, fl in F}
                for a_, b_ in (('m', 'r'), ('r', 'p')):
                    (ax, ay), (bx, by_) = pts[a_], pts[b_]
                    cr.new_path(); cr.move_to(ax, ay - L * 0.015); cr.line_to(bx, by_ + L * 0.025); cr.line_to(bx, by_ + L * 0.005); cr.line_to(ax, ay - L * 0.035); cr.close_path()
                    red = st
                    cr.set_source_rgba(1 * (0.95) , 0.85 - 0.7 * red, 0.5 - 0.4 * red, xr); cr.fill_preserve(); cr.set_source_rgba(*R.INK, 0.7 * xr); cr.set_line_width(lw * 0.6); cr.stroke()
                    if hl == 'bridges' or st > 0.05:
                        cr.new_path(); ellipse((ax + bx) / 2, (ay + by_) / 2 - L * 0.005, L * 0.07, L * 0.04)
                        cr.set_source_rgba(1, 0.75 - 0.6 * st, 0.1, (0.35 + 0.25 * math.sin(tt * 6)) * xr); cr.set_line_width(lw * 2.5); cr.stroke()
            if st > 0.05:   # effort lines over the ring finger
                tx, ty = tips['r']
                for j in range(3):
                    a = -math.pi / 2 + (j - 1) * 0.5; r0 = fw * (1.0 + 0.2 * math.sin(tt * 12 + j))
                    cr.new_path(); cr.move_to(tx + math.cos(a) * r0, ty + math.sin(a) * r0); cr.line_to(tx + math.cos(a) * r0 * 1.8, ty + math.sin(a) * r0 * 1.8)
                    cr.set_source_rgba(0.9, 0.1, 0.2, st); cr.set_line_width(lw * 1.2); cr.stroke()

        elif k == 'ropes':   # three ropes hanging side by side with small sewn bridges; kf pull 0..1 pulls the middle rope down -> neighbours dragged
            pl = R.clamp(kfv('pull', 0.0)); labels = it.get('labels', ['', '', '']); cr.translate(x, y)
            dx = L * 0.18; hgt = L * 0.8; drag = [0.55 * pl, pl, 0.55 * pl] if it.get('which', 'mid') == 'mid' else [pl, 0.55 * pl, 0.3 * pl]
            R.round_rect(cr, -L * 0.42, -hgt / 2 - L * 0.06, L * 0.84, L * 0.06, L * 0.02); col('#7f5539'); cr.fill_preserve(); ink(lw)
            for j in range(3):
                rx = (j - 1) * dx; yb = hgt / 2 + drag[j] * L * 0.18
                cr.new_path(); cr.move_to(rx, -hgt / 2); cr.line_to(rx + math.sin(tt * 1.5 + j) * L * 0.005, yb)
                cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.045); cr.stroke_preserve(); col(['#e9c46a', '#f4a261', '#e9c46a'][j]); cr.set_line_width(L * 0.03); cr.stroke()
                for q in range(9):
                    yy = -hgt / 2 + q * hgt / 9 + drag[j] * L * 0.02; cr.move_to(rx - L * 0.013, yy); cr.line_to(rx + L * 0.013, yy + L * 0.025)
                cr.set_source_rgba(0.5, 0.3, 0.1, 0.6); cr.set_line_width(lw * 0.6); cr.stroke()
                cr.new_path(); cr.arc(rx, yb + L * 0.02, L * 0.035, 0, 2 * math.pi); col('#d62828'); cr.fill_preserve(); ink(lw)
                if labels[j]: R.draw_text(cr, labels[j], rx, yb + L * 0.1, L * 0.05, '#ffffff', maxw=dx * 0.95)
            for j in range(2):   # bridges
                ax, bx = (j - 1) * dx, j * dx; yy = hgt * 0.1 + (drag[j] + drag[j + 1]) / 2 * L * 0.18 * 0.6
                cr.new_path(); cr.move_to(ax, yy - L * 0.03); cr.line_to(bx, yy); cr.line_to(bx, yy + L * 0.04); cr.line_to(ax, yy + L * 0.01); cr.close_path()
                col('#fefae0'); cr.fill_preserve(); ink(lw)
                for q in range(4):
                    sx_ = ax + (bx - ax) * (q + 0.5) / 4; cr.move_to(sx_, yy - L * 0.02 + q * L * 0.006); cr.line_to(sx_, yy + L * 0.025 + q * L * 0.006)
                cr.set_source_rgba(0.8, 0.1, 0.2, 0.9); cr.set_line_width(lw * 0.7); cr.set_dash([lw * 1.5, lw]); cr.stroke(); cr.set_dash([])
            if pl > 0.05:   # hand pulling the middle rope
                yb = hgt / 2 + drag[1] * L * 0.18
                ellipse(0, yb + L * 0.06, L * 0.06, L * 0.045); col(it.get('hand', '#f4c7a1')); cr.fill_preserve(); ink(lw)

        elif k == 'puppet':   # wooden marionette under a control cross; kf pull 0..1 raises the right arm, wave 0..1 swings both arms
            pl = R.clamp(kfv('pull', 0.0)); wv = R.clamp(kfv('wave', 0.0)); cr.translate(x, y)
            sw = math.sin(tt * 1.4) * L * 0.01
            cr.save(); cr.translate(sw, -L * 0.5); cr.rotate(math.sin(tt * 1.4) * 0.05)
            cr.rectangle(-L * 0.22, -L * 0.02, L * 0.44, L * 0.04); cr.rectangle(-L * 0.02, -L * 0.12, L * 0.04, L * 0.24); col('#9c6644'); cr.fill_preserve(); ink(lw); cr.restore()
            body_y = L * 0.05
            ra = -0.4 - 1.4 * pl - 0.5 * wv * (0.5 + 0.5 * math.sin(tt * 6)); la = 0.4 + 0.5 * wv * (0.5 + 0.5 * math.sin(tt * 6 + 2))
            sh = (L * 0.12, body_y - L * 0.12); hand_r = (sh[0] + math.sin(-ra) * -L * 0.2 * -1, sh[1] + math.cos(ra) * L * 0.2)
            hand_r = (sh[0] + L * 0.2 * math.sin(-ra) * -1, sh[1] + L * 0.2 * math.cos(ra)); hand_l = (-sh[0] - L * 0.2 * math.sin(la), sh[1] + L * 0.2 * math.cos(la))
            for (ax, ay), tgt in (((sw - L * 0.2, -L * 0.5), hand_l), ((sw + L * 0.2, -L * 0.5), hand_r), ((sw, -L * 0.6), (0, body_y - L * 0.3))):
                cr.move_to(ax, ay); cr.line_to(*tgt)
            cr.set_source_rgba(0.2, 0.2, 0.2, 0.8); cr.set_line_width(max(1, lw * 0.4)); cr.stroke()
            for (sx_, sy_), (hx, hy) in (((-sh[0], sh[1]), hand_l), (sh, hand_r)):
                cr.move_to(sx_, sy_); cr.line_to(hx, hy); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.05); cr.stroke_preserve(); col('#dda15e'); cr.set_line_width(L * 0.035); cr.stroke()
                cr.new_path(); cr.arc(hx, hy, L * 0.03, 0, 2 * math.pi); col('#dda15e'); cr.fill_preserve(); ink(lw)
            for q in (-1, 1):
                cr.move_to(q * L * 0.05, body_y + L * 0.1); cr.line_to(q * L * 0.07, body_y + L * 0.35); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.055); cr.stroke_preserve(); col('#bc6c25'); cr.set_line_width(L * 0.04); cr.stroke()
            R.round_rect(cr, -L * 0.12, body_y - L * 0.15, L * 0.24, L * 0.27, L * 0.05); col(it.get('color', '#e63946')); cr.fill_preserve(); ink(lw)
            cr.new_path(); cr.arc(0, body_y - L * 0.25, L * 0.09, 0, 2 * math.pi); col('#dda15e'); cr.fill_preserve(); ink(lw)
            for q in (-1, 1):
                cr.new_path(); cr.arc(q * L * 0.03, body_y - L * 0.26, L * 0.012, 0, 2 * math.pi); cr.set_source_rgba(*R.INK, 1); cr.fill()
            cr.new_path(); cr.arc(0, body_y - L * 0.23, L * 0.035, 0.3, math.pi - 0.3); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 0.7); cr.stroke()

        elif k == 'piano':   # piano keyboard seen from the front-top, 15 white keys; kf play 0..1 presses keys in a running pattern, notes float up
            pk = R.clamp(kfv('play', 0.0)); cr.translate(x, y); nw = 15; kw = L / nw; kh = L * 0.32
            R.round_rect(cr, -L * 0.54, -kh * 0.55, L * 1.08, kh * 1.25, L * 0.02); col('#1b1712'); cr.fill()
            down = set()
            if pk > 0.01:
                for j in range(3): down.add(int((tt * 6 + j * 5) % nw))
            for j in range(nw):
                kx = -L / 2 + j * kw; d = (kh * 0.04 if j in down else 0)
                cr.rectangle(kx, -kh / 2 + d, kw, kh); col('#e9ecef' if j in down else '#ffffff'); cr.fill_preserve(); ink(lw * 0.6)
            for j in range(nw - 1):
                if j % 7 in (2, 6): continue
                kx = -L / 2 + (j + 1) * kw - kw * 0.3; cr.rectangle(kx, -kh / 2, kw * 0.6, kh * 0.6); col('#22223b'); cr.fill()
            if pk > 0.01:
                for j in range(4):
                    u = (tt * 0.7 + j / 4) % 1.0; nx = -L * 0.3 + j * L * 0.2 + math.sin(u * 6 + j) * L * 0.03; ny = -kh * 0.6 - u * L * 0.35
                    cr.new_path(); ellipse(nx, ny, L * 0.018, L * 0.013); cr.set_source_rgba(*R.INK, pk * (1 - u)); cr.fill()
                    cr.move_to(nx + L * 0.016, ny); cr.line_to(nx + L * 0.016, ny - L * 0.06); cr.set_line_width(lw * 0.8); cr.stroke()

        elif k == 'violin':   # violin lying at an angle with a bow; kf play 0..1 moves the bow back and forth, notes float
            pk = R.clamp(kfv('play', 0.0)); cr.translate(x, y); cr.rotate(math.radians(it.get('angle', -25)))
            def body():
                cr.new_path(); cr.move_to(0, -L * 0.32)
                cr.curve_to(L * 0.17, -L * 0.32, L * 0.17, -L * 0.12, L * 0.1, -L * 0.06); cr.curve_to(L * 0.08, 0, L * 0.08, 0.02 * L, L * 0.11, L * 0.06)
                cr.curve_to(L * 0.2, L * 0.14, L * 0.18, L * 0.34, 0, L * 0.34)
                cr.curve_to(-L * 0.18, L * 0.34, -L * 0.2, L * 0.14, -L * 0.11, L * 0.06); cr.curve_to(-L * 0.08, 0.02 * L, -L * 0.08, 0, -L * 0.1, -L * 0.06)
                cr.curve_to(-L * 0.17, -L * 0.12, -L * 0.17, -L * 0.32, 0, -L * 0.32); cr.close_path()
            body(); col('#bc6c25'); cr.fill_preserve(); ink(lw)
            R.round_rect(cr, -L * 0.025, -L * 0.62, L * 0.05, L * 0.6, L * 0.02); col('#1b1712'); cr.fill()
            cr.new_path(); cr.arc(0, -L * 0.65, L * 0.04, 0, 2 * math.pi); col('#7f5539'); cr.fill_preserve(); ink(lw)
            for q in (-1, 1):
                cr.move_to(q * L * 0.06, -L * 0.02); cr.curve_to(q * L * 0.03, L * 0.02, q * L * 0.07, L * 0.06, q * L * 0.04, L * 0.1); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 0.8); cr.stroke()
            for j in range(4):
                sx_ = -L * 0.015 + j * L * 0.01; cr.move_to(sx_, -L * 0.62); cr.line_to(sx_, L * 0.24)
            cr.set_source_rgba(0.95, 0.95, 0.9, 0.9); cr.set_line_width(max(1, lw * 0.3)); cr.stroke()
            bo = math.sin(tt * 4) * L * 0.15 * pk
            cr.save(); cr.translate(bo, L * 0.12); cr.rotate(1.3)
            cr.move_to(-L * 0.45, 0); cr.line_to(L * 0.45, 0); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.6); cr.stroke()
            cr.move_to(-L * 0.43, L * 0.02); cr.line_to(L * 0.43, L * 0.02); cr.set_source_rgba(1, 1, 0.95, 1); cr.set_line_width(lw * 0.8); cr.stroke()
            cr.restore()
        cr.restore()

    elif k in ('paintpot', 'mixbowl', 'easel', 'brush', 'fruit'):   # StoryBox 'Kitty's Rainbow' (colour mixing, 2026-12-12)
        L = s; tt = t - t_in; cr.save()
        if k == 'paintpot':   # open paint tin; color; facing; kf pour 0..1 tips it and a paint stream falls (drop = stream length, fraction of s)
            c = it.get('color', '#e63946'); pour = R.clamp(kfv('pour', 0.0)); face = it.get('facing', 1)
            cr.translate(x, y); cr.rotate(face * pour * 1.15 + math.sin(tt * 2.1 + x) * 0.02)
            w, h = L * 0.5, L * 0.55
            R.round_rect(cr, -w, -h * 0.5, 2 * w, h, L * 0.06); col('#dee2e6'); cr.fill_preserve(); ink(lw * 1.2)
            R.round_rect(cr, -w, -h * 0.05, 2 * w, h * 0.42, L * 0.03); col(c); cr.fill_preserve(); ink(lw)   # label band
            cr.new_path(); cr.arc(-w * 0.45, h * 0.16, L * 0.06, 0, 2 * math.pi); col('#ffffff', 0.55); cr.fill()
            ellipse(0, -h * 0.5, w, L * 0.11); col('#adb5bd'); cr.fill_preserve(); ink(lw)
            ellipse(0, -h * 0.5, w * 0.86, L * 0.08); col(c); cr.fill()
            ellipse(-w * 0.3, -h * 0.52, w * 0.2, L * 0.025); col('#ffffff', 0.45); cr.fill()
            for j, dx in enumerate((-0.6, 0.15, 0.7)):   # drips down the side
                dl = h * (0.18 + 0.08 * j + 0.04 * math.sin(tt * 1.5 + j))
                R.round_rect(cr, w * dx - L * 0.035, -h * 0.5, L * 0.07, dl, L * 0.035); col(c); cr.fill()
            cr.new_path(); cr.arc(0, -h * 0.5 - L * 0.13, w * 0.75, math.pi * 1.1, math.pi * 1.9); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.3); cr.stroke()   # handle
            cr.restore(); cr.save()
            if pour > 0.6:   # stream from the lip, straight down
                a = face * pour * 1.15; lx = x + math.cos(a) * w * face * 1.0 - math.sin(a) * (-h * 0.5); ly = y + math.sin(a) * w * face + math.cos(a) * (-h * 0.5)
                ln = L * it.get('drop', 1.3) * min(1, (pour - 0.6) / 0.25); wob = math.sin(tt * 18) * L * 0.01
                cr.move_to(lx - L * 0.05, ly); cr.curve_to(lx - L * 0.03 + wob, ly + ln * 0.4, lx - L * 0.035 - wob, ly + ln * 0.7, lx - L * 0.03, ly + ln)
                cr.line_to(lx + L * 0.03, ly + ln); cr.curve_to(lx + L * 0.035 + wob, ly + ln * 0.7, lx + L * 0.03, ly + ln * 0.4, lx + L * 0.05, ly); cr.close_path()
                col(c); cr.fill_preserve(); ink(lw * 0.7)
        elif k == 'mixbowl':   # bowl, front view; a, b = the two paints, result = mixed colour; kf fill 0..1, mix 0..1 (swirl -> one colour), stir 0..1 (spoon circles)
            a = it.get('a', '#e63946'); b = it.get('b', '#ffd60a'); res = it.get('result', '#fb8500')
            fill = R.clamp(kfv('fill', 1.0)); mx = R.clamp(kfv('mix', 0.0)); st = R.clamp(kfv('stir', 0.0)); one = it.get('single')
            cr.translate(x, y); bw, bh = L * 0.5, L * 0.32
            ellipse(0, bh * 0.95, bw * 0.75, L * 0.04); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
            ellipse(0, 0, bw, L * 0.1); col('#f1f3f5'); cr.fill_preserve(); ink(lw)   # rim / inside
            if fill > 0.02:
                pr = bw * 0.9 * (0.55 + 0.45 * fill); py = (1 - fill) * L * 0.05
                cr.save(); ellipse(0, py, pr, L * 0.085 * (0.55 + 0.45 * fill)); cr.clip()
                if one: col(one); cr.paint()
                else:
                    ra, ga, ba_ = R.hexc(res)[:3]
                    cr.set_source_rgba(*R.hexc(a)); cr.rectangle(-pr, -L, pr, 2 * L); cr.fill()
                    cr.set_source_rgba(*R.hexc(b)); cr.rectangle(0, -L, pr, 2 * L); cr.fill()
                    for j in range(3):   # swirl ribbons while stirring
                        ang = tt * 5 * st + j * 2.1
                        cr.new_path(); ellipse(math.cos(ang) * pr * 0.4, py + math.sin(ang) * L * 0.03, pr * 0.45, L * 0.03); col(a if j % 2 else b, 0.9 * (1 - mx)); cr.fill()
                    cr.set_source_rgba(ra, ga, ba_, mx); cr.paint()
                cr.restore()
            cr.new_path(); cr.move_to(-bw, 0); cr.curve_to(-bw, bh * 1.2, bw, bh * 1.2, bw, 0); cr.curve_to(bw * 0.6, L * 0.07, -bw * 0.6, L * 0.07, -bw, 0); cr.close_path()
            col(it.get('color', '#4cc9f0')); cr.fill_preserve(); ink(lw * 1.2)
            cr.new_path(); cr.arc(-bw * 0.45, bh * 0.35, L * 0.05, 0, 2 * math.pi); col('#ffffff', 0.5); cr.fill()
            if st > 0.01:   # wooden spoon circling
                ang = tt * 5 * st; sx = math.cos(ang) * bw * 0.35; sy = math.sin(ang) * L * 0.025
                cr.save(); cr.translate(sx, sy); cr.rotate(0.35 + math.cos(ang) * 0.12)
                R.round_rect(cr, -L * 0.025, -L * 0.62, L * 0.05, L * 0.6, L * 0.02); col('#c68b59'); cr.fill_preserve(); ink(lw)
                cr.restore()
            if mx > 0.9:   # sparkles: a new colour!
                for j in range(5):
                    u = (tt * 0.8 + j / 5) % 1.0; ang = j * 1.256 + 0.3
                    px_, py_ = math.cos(ang) * bw * (0.7 + 0.5 * u), -L * 0.15 - u * L * 0.35 + math.sin(ang) * L * 0.05
                    cr.save(); cr.translate(px_, py_); cr.rotate(u * 2); sz = L * 0.05 * (1 - u)
                    cr.move_to(0, -sz); cr.line_to(sz * 0.3, -sz * 0.3); cr.line_to(sz, 0); cr.line_to(sz * 0.3, sz * 0.3); cr.line_to(0, sz); cr.line_to(-sz * 0.3, sz * 0.3); cr.line_to(-sz, 0); cr.line_to(-sz * 0.3, -sz * 0.3); cr.close_path()
                    col(res if j % 2 else '#ffd60a'); cr.fill(); cr.restore()
        elif k == 'easel':   # wooden easel with paper; stripes = rainbow colours (outer first); kf paint 0..n (stripes appear, the current one sweeps along the arch);
            # kf tree 0..2 (0-1 brown trunk grows, 1-2 green leaves appear); kf roll 0..1 (paper unrolls from the top, for the surprise)
            stripes = it.get('stripes', ['#e63946', '#fb8500', '#ffd60a', '#52b788', '#3a86ff', '#8338ec']); pn = kfv('paint', 0.0); tr = kfv('tree', 0.0)
            roll = R.clamp(kfv('roll', 1.0)); cr.translate(x, y); pw, ph = L * 0.8, L * 0.6
            if it.get('stand', True):
                for q in (-1, 1):
                    cr.move_to(q * pw * 0.35, -ph * 0.6); cr.line_to(q * pw * 0.55, ph * 1.15); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.045); cr.stroke()
                    cr.move_to(q * pw * 0.35, -ph * 0.6); cr.line_to(q * pw * 0.55, ph * 1.15); col('#c68b59'); cr.set_line_width(L * 0.03); cr.stroke()
                cr.rectangle(-pw * 0.6, ph * 0.52, pw * 1.2, L * 0.04); col('#a0693d'); cr.fill_preserve(); ink(lw)
            cr.save(); cr.rectangle(-pw / 2 - lw, -ph / 2 - lw, pw + 2 * lw, (ph + 2 * lw) * roll); cr.clip()
            cr.rectangle(-pw / 2, -ph / 2, pw, ph); col('#fffdf5'); cr.fill_preserve(); ink(lw * 1.2)
            cx_, cy_ = 0, ph * 0.38; r0 = pw * 0.42; bwid = pw * 0.045
            for j, c in enumerate(stripes):
                u = R.clamp(pn - j)
                if u <= 0: break
                rr = r0 - j * bwid
                cr.new_path(); cr.arc(cx_, cy_, rr - bwid / 2, math.pi, math.pi + math.pi * u); col(c); cr.set_line_width(bwid * 1.02); cr.stroke()
            if 0 < pn < len(stripes) and (pn % 1) > 0.02:   # brush tip at the painting point
                j = int(pn); u = pn - j; rr = r0 - j * bwid; ang = math.pi + math.pi * u
                bx, by = cx_ + math.cos(ang) * (rr - bwid / 2), cy_ + math.sin(ang) * (rr - bwid / 2)
                cr.save(); cr.translate(bx, by); cr.rotate(-0.6)
                R.round_rect(cr, -L * 0.015, -L * 0.3, L * 0.03, L * 0.26, L * 0.01); col('#c68b59'); cr.fill_preserve(); ink(lw * 0.6)
                cr.new_path(); cr.move_to(-L * 0.02, -L * 0.05); cr.curve_to(-L * 0.025, 0, 0, L * 0.03, 0, L * 0.03); cr.curve_to(0, L * 0.03, L * 0.025, 0, L * 0.02, -L * 0.05); cr.close_path(); col(stripes[j]); cr.fill_preserve(); ink(lw * 0.6)
                cr.restore()
            if tr > 0:
                g = R.clamp(tr); th = ph * 0.3 * g
                R.round_rect(cr, pw * 0.37, ph * 0.42 - th, pw * 0.05, th, pw * 0.02); col('#7f5539'); cr.fill()
                lv = R.clamp(tr - 1)
                if lv > 0:
                    for (dx, dy, rr) in ((0, -0.36, 0.11), (-0.06, -0.3, 0.08), (0.06, -0.3, 0.08)):
                        cr.new_path(); cr.arc(pw * 0.395 + dx * pw * 0.8, ph * 0.42 + dy * ph - ph * 0.0, rr * pw * lv, 0, 2 * math.pi); col('#52b788'); cr.fill()
            cr.new_path(); cr.move_to(-pw * 0.42, ph * 0.42); cr.line_to(pw * 0.42, ph * 0.42); cr.set_source_rgba(0.5, 0.75, 0.3, 0.0); cr.stroke()
            cr.restore()
            if roll < 1:   # the rolled-up part
                ry = -ph / 2 + ph * roll
                R.round_rect(cr, -pw / 2 - L * 0.02, ry - L * 0.04, pw + L * 0.04, L * 0.08, L * 0.04); col('#f8edd8'); cr.fill_preserve(); ink(lw)
                if it.get('ribbon'):
                    cr.rectangle(-L * 0.03, ry - L * 0.045, L * 0.06, L * 0.09); col(it['ribbon']); cr.fill_preserve(); ink(lw * 0.6)
        elif k == 'brush':   # paintbrush; angle (deg), color (tip); kf paint 0..1 swishes it back and forth
            c = it.get('color', '#e63946'); pk = R.clamp(kfv('paint', 0.0))
            cr.translate(x, y); cr.rotate(math.radians(it.get('angle', -30)) + math.sin(tt * 9) * 0.35 * pk)
            R.round_rect(cr, -L * 0.04, -L * 0.5, L * 0.08, L * 0.62, L * 0.04); col('#e76f51'); cr.fill_preserve(); ink(lw)
            cr.rectangle(-L * 0.05, L * 0.08, L * 0.1, L * 0.12); col('#ced4da'); cr.fill_preserve(); ink(lw)
            cr.new_path(); cr.move_to(-L * 0.055, L * 0.2); cr.curve_to(-L * 0.07, L * 0.36, 0, L * 0.48, 0, L * 0.5); cr.curve_to(0, L * 0.48, L * 0.07, L * 0.36, L * 0.055, L * 0.2); cr.close_path()
            col(c); cr.fill_preserve(); ink(lw)
        elif k == 'fruit':   # kind orange / carrot / grapes / plum / ball / leaf (examples of a colour)
            kind = it.get('kind', 'orange'); cr.translate(x, y + math.sin(tt * 2.5 + x * 7) * L * 0.03); cr.rotate(math.sin(tt * 1.7 + y) * 0.06)
            if kind in ('orange', 'plum', 'ball'):
                c = {'orange': '#fb8500', 'plum': '#7b2cbf', 'ball': it.get('color', '#fb8500')}[kind]
                cr.new_path(); cr.arc(0, 0, L * 0.4, 0, 2 * math.pi); col(c); cr.fill_preserve(); ink(lw * 1.4)
                cr.new_path(); cr.arc(-L * 0.14, -L * 0.14, L * 0.09, 0, 2 * math.pi); col('#ffffff', 0.45); cr.fill()
                if kind == 'ball':
                    cr.new_path(); cr.arc(0, 0, L * 0.4, 0.3, 2.6); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(L * 0.05); cr.stroke()
                    cr.new_path(); cr.arc(0, 0, L * 0.4, 3.5, 5.8); cr.set_source_rgba(1, 1, 1, 0.9); cr.stroke()
                else:
                    cr.new_path(); cr.move_to(0, -L * 0.38); cr.curve_to(L * 0.05, -L * 0.5, L * 0.25, -L * 0.55, L * 0.3, -L * 0.45); cr.curve_to(L * 0.2, -L * 0.38, L * 0.05, -L * 0.38, 0, -L * 0.38)
                    col('#52b788'); cr.fill_preserve(); ink(lw)
            elif kind == 'carrot':
                cr.rotate(0.5); cr.new_path(); cr.move_to(-L * 0.14, -L * 0.3); cr.curve_to(-L * 0.12, L * 0.1, -L * 0.03, L * 0.4, 0, L * 0.5); cr.curve_to(L * 0.03, L * 0.4, L * 0.12, L * 0.1, L * 0.14, -L * 0.3); cr.close_path()
                col('#fb8500'); cr.fill_preserve(); ink(lw * 1.2)
                for j in (-0.1, 0.05, 0.2): cr.move_to(-L * 0.1, L * j); cr.line_to(-L * 0.03, L * (j + 0.02)); cr.set_source_rgba(*R.INK, 0.6); cr.set_line_width(lw * 0.7); cr.stroke()
                for q in (-1, 0, 1):
                    cr.save(); cr.translate(q * L * 0.05, -L * 0.3); cr.rotate(q * 0.4 + math.sin(tt * 3 + q) * 0.1); ellipse(0, -L * 0.12, L * 0.04, L * 0.13); col('#52b788'); cr.fill_preserve(); ink(lw * 0.7); cr.restore()
            elif kind == 'grapes':
                for (gx, gy) in ((-0.15, -0.15), (0, -0.15), (0.15, -0.15), (-0.08, 0.0), (0.08, 0.0), (0, 0.15), (-0.2, 0.0), (0.2, 0.0), (-0.08, 0.28), (0.08, 0.28)):
                    cr.new_path(); cr.arc(gx * L * 1.2, gy * L * 1.2, L * 0.1, 0, 2 * math.pi); col('#7b2cbf'); cr.fill_preserve(); ink(lw)
                    cr.new_path(); cr.arc(gx * L * 1.2 - L * 0.03, gy * L * 1.2 - L * 0.03, L * 0.025, 0, 2 * math.pi); col('#ffffff', 0.5); cr.fill()
                cr.move_to(0, -L * 0.3); cr.line_to(L * 0.02, -L * 0.45); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.5); cr.stroke()
            elif kind == 'leaf':
                cr.new_path(); cr.move_to(0, -L * 0.45); cr.curve_to(L * 0.35, -L * 0.2, L * 0.3, L * 0.3, 0, L * 0.45); cr.curve_to(-L * 0.3, L * 0.3, -L * 0.35, -L * 0.2, 0, -L * 0.45)
                col('#52b788'); cr.fill_preserve(); ink(lw * 1.2); cr.move_to(0, -L * 0.4); cr.line_to(0, L * 0.45); cr.set_source_rgba(*R.INK, 0.6); cr.set_line_width(lw); cr.stroke()
        cr.restore()

    elif k in ('pumpmountain', 'powerline', 'battgauge', 'teakettle', 'windturbine', 'solarpanel'):   # 'How do you store electricity inside a mountain?' (2026-12-21)
        L = s; tt = t - t_in; cr.save()
        WATER, WATER2, ROCK, ROCK2 = '#3a86ff', '#90e0ef', '#9c6644', '#7f5539'
        if k == 'pumpmountain':   # cutaway mountain: upper lake on top, tunnel down to a turbine hall, lower lake; level 0..1, flow -1 (pump up) .. 1 (generate)
            lev = R.clamp(kfv('level', 0.8)); flow = max(-1.0, min(1.0, kfv('flow', 0.0))); cr.translate(x, y)
            P = lambda a, b: (a * L, b * L)
            def body():
                cr.new_path(); cr.move_to(*P(-0.5, 0.3)); cr.line_to(*P(-0.5, -0.08)); cr.line_to(*P(-0.4, -0.2))
                cr.curve_to(*P(-0.36, -0.08), *P(-0.12, -0.08), *P(-0.08, -0.2)); cr.line_to(*P(0.0, -0.31)); cr.line_to(*P(0.05, -0.27))
                cr.line_to(*P(0.22, 0.08)); cr.curve_to(*P(0.26, 0.26), *P(0.46, 0.26), *P(0.5, 0.08)); cr.line_to(*P(0.5, 0.3)); cr.close_path()
            body(); g = cairo.LinearGradient(0, -0.3 * L, 0, 0.3 * L); g.add_color_stop_rgb(0, *R.hexc(ROCK)[:3]); g.add_color_stop_rgb(1, *R.hexc(ROCK2)[:3])
            cr.set_source(g); cr.fill_preserve(); cr.save(); cr.clip()
            for j, yy in enumerate((-0.02, 0.07, 0.16, 0.25)):   # rock layers
                cr.move_to(-0.5 * L, yy * L); cr.curve_to(-0.2 * L, (yy - 0.04) * L, 0.1 * L, (yy + 0.04) * L, 0.5 * L, (yy - 0.02) * L)
                cr.set_source_rgba(*R.INK, 0.18); cr.set_line_width(lw * 0.8); cr.stroke()
            cr.restore(); body(); ink(lw * 1.6)
            cr.move_to(*P(-0.08, -0.2)); cr.line_to(*P(0.0, -0.31)); cr.line_to(*P(0.05, -0.27)); cr.line_to(*P(0.1, -0.17))   # grass cap
            col('#52b788'); cr.set_line_width(L * 0.018); cr.stroke()
            for (bx, top, bot, lv) in ((-0.24, -0.2, -0.11, lev), (0.36, 0.08, 0.215, 1 - lev)):   # two lakes: fill the basin up to the level
                yl = bot - (bot - top) * (0.08 + 0.92 * lv)
                cr.save()
                if bx < 0: cr.move_to(*P(-0.4, -0.2)); cr.curve_to(*P(-0.36, -0.08), *P(-0.12, -0.08), *P(-0.08, -0.2)); cr.close_path()
                else: cr.move_to(*P(0.22, 0.08)); cr.curve_to(*P(0.26, 0.26), *P(0.46, 0.26), *P(0.5, 0.08)); cr.close_path()
                cr.clip(); cr.rectangle(-L, yl * L + math.sin(tt * 2 + bx * 9) * L * 0.003, 2 * L, L); col(WATER); cr.fill()
                cr.rectangle(-L, yl * L, 2 * L, L * 0.008); col(WATER2); cr.fill(); cr.restore()
            path = [P(-0.24, -0.115), P(-0.1, 0.02), P(0.06, 0.15), P(0.2, 0.17), P(0.3, 0.19)]   # penstock + tailrace
            for wdt, c_ in ((L * 0.04, R.INK), (L * 0.026, '#3d2b1f')):
                cr.move_to(*path[0]); [cr.line_to(*p) for p in path[1:]]; cr.set_source_rgba(*(R.hexc(c_) if isinstance(c_, str) else (*c_, 1))); cr.set_line_width(wdt)
                cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
            segs = list(zip(path, path[1:])); lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]; tot = sum(lens)
            if abs(flow) > 0.02:   # water dots run down (generate) or up (pump)
                for j in range(14):
                    u = (tt * 0.45 * flow + j / 14) % 1.0; d = u * tot
                    for (a, b), ln in zip(segs, lens):
                        if d <= ln: px, py = a[0] + (b[0] - a[0]) * d / ln, a[1] + (b[1] - a[1]) * d / ln; break
                        d -= ln
                    cr.new_path(); cr.arc(px, py, L * 0.008, 0, 2 * math.pi); col(WATER2, min(1, abs(flow) * 1.5)); cr.fill()
            hx, hy = 0.08 * L, 0.2 * L   # turbine hall
            R.round_rect(cr, hx - 0.075 * L, hy - 0.045 * L, 0.15 * L, 0.075 * L, L * 0.015); col('#ffe8a3'); cr.fill_preserve(); ink(lw * 1.2)
            ang = tt * 9 * flow if abs(flow) > 0.02 else 0.0; cr.save(); cr.translate(hx - 0.03 * L, hy - 0.008 * L); cr.rotate(ang)
            cr.new_path(); cr.arc(0, 0, L * 0.026, 0, 2 * math.pi); col('#adb5bd'); cr.fill_preserve(); ink(lw)
            for j in range(6): cr.save(); cr.rotate(j * math.pi / 3); cr.move_to(L * 0.006, 0); cr.curve_to(L * 0.015, -L * 0.012, L * 0.024, -L * 0.006, L * 0.024, 0); ink(lw * 0.8); cr.restore()
            cr.new_path(); cr.arc(0, 0, L * 0.006, 0, 2 * math.pi); cr.set_source_rgba(*R.INK, 1); cr.fill(); cr.restore()
            R.round_rect(cr, hx + 0.005 * L, hy - 0.03 * L, 0.05 * L, 0.045 * L, L * 0.008); col('#e63946' if flow >= 0 else '#4361ee'); cr.fill_preserve(); ink(lw)   # generator / motor box
            if abs(flow) > 0.02:   # lightning bolt: out of the hall when generating, into it when pumping
                bx_, by_ = hx + 0.03 * L, hy - 0.085 * L - (math.sin(tt * 6) * 0.01 * L); a_ = 0.85 + 0.15 * math.sin(tt * 10)
                cr.new_path(); cr.arc(bx_, by_, L * 0.032, 0, 2 * math.pi); col('#fff3b0', 0.5 * a_); cr.fill()
                cr.move_to(bx_ + 0.008 * L, by_ - 0.03 * L); cr.line_to(bx_ - 0.01 * L, by_ + 0.002 * L); cr.line_to(bx_ + 0.002 * L, by_ + 0.002 * L)
                cr.line_to(bx_ - 0.008 * L, by_ + 0.03 * L); cr.line_to(bx_ + 0.012 * L, by_ - 0.006 * L); cr.line_to(bx_, by_ - 0.006 * L); cr.close_path()
                col('#ffd60a', a_); cr.fill_preserve(); ink(lw * 0.8, a_)
            for (tx, ty) in ((-0.46, -0.1), (0.14, -0.08), (0.18, 0.0)):   # little pines on the slopes
                cr.move_to(tx * L, (ty - 0.05) * L); cr.line_to((tx - 0.018) * L, ty * L); cr.line_to((tx + 0.018) * L, ty * L); cr.close_path(); col('#2d6a4f'); cr.fill_preserve(); ink(lw * 0.6)
        elif k == 'powerline':   # three lattice pylons across width s, sagging wires, glowing energy dots; flow -1..1 (direction + speed), color
            flow = max(-1.0, min(1.0, kfv('flow', 1.0))); c = it.get('color', '#ffd60a'); cr.translate(x, y); hh = L * 0.36
            xs_ = (-0.42 * L, 0.0, 0.42 * L)
            for px in xs_:   # tower: two legs, cross braces, two arms; (x, y) = middle of the tower bases line
                cr.move_to(px - L * 0.05, 0); cr.line_to(px - L * 0.012, -hh); cr.move_to(px + L * 0.05, 0); cr.line_to(px + L * 0.012, -hh)
                for j in range(5):
                    y0, y1 = -hh * j / 5, -hh * (j + 1) / 5; w0, w1 = L * (0.05 - 0.038 * j / 5), L * (0.05 - 0.038 * (j + 1) / 5)
                    cr.move_to(px - w0, y0); cr.line_to(px + w1, y1); cr.move_to(px + w0, y0); cr.line_to(px - w1, y1)
                for ay, aw in ((-hh * 0.82, 0.08), (-hh * 0.62, 0.1)): cr.move_to(px - L * aw, ay); cr.line_to(px + L * aw, ay)
                cr.set_source_rgba(*R.hexc('#6c757d')); cr.set_line_width(L * 0.007); cr.stroke()
                cr.move_to(px - L * 0.05, 0); cr.line_to(px - L * 0.012, -hh); cr.line_to(px + L * 0.012, -hh); cr.line_to(px + L * 0.05, 0); ink(lw * 0.9)
            for ay, aw in ((-hh * 0.82, 0.08), (-hh * 0.62, 0.1)):
                for sd in (-1, 1):
                    pts = [(px + sd * L * aw, ay) for px in xs_]
                    for (ax, ay_), (bx_, by_) in zip(pts, pts[1:]):
                        cr.move_to(ax, ay_); cr.curve_to(ax + (bx_ - ax) * 0.33, ay_ + L * 0.05, ax + (bx_ - ax) * 0.66, by_ + L * 0.05, bx_, by_)
                        cr.set_source_rgba(*R.INK, 0.85); cr.set_line_width(L * 0.004); cr.stroke()
                        if abs(flow) > 0.02:
                            for j in range(3):
                                u = (tt * 0.6 * flow + j / 3 + sd * 0.17 + ay / L) % 1.0; mt = 1 - u
                                qx = mt ** 3 * ax + 3 * mt * mt * u * (ax + (bx_ - ax) * 0.33) + 3 * mt * u * u * (ax + (bx_ - ax) * 0.66) + u ** 3 * bx_
                                qy = mt ** 3 * ay_ + 3 * mt * mt * u * (ay_ + L * 0.05) + 3 * mt * u * u * (by_ + L * 0.05) + u ** 3 * by_
                                rg = cairo.RadialGradient(qx, qy, 0, qx, qy, L * 0.022); cc = R.hexc(c)
                                rg.add_color_stop_rgba(0, cc[0], cc[1], cc[2], 0.9); rg.add_color_stop_rgba(1, cc[0], cc[1], cc[2], 0)
                                cr.new_path(); cr.arc(qx, qy, L * 0.022, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
                                cr.new_path(); cr.arc(qx, qy, L * 0.006, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.95); cr.fill()
        elif k == 'battgauge':   # big battery icon, width s; kf charge 0..1 (red -> yellow -> green fill), charging 0..1 (bolt pulses, shimmer); pct (bool) shows %
            ch = R.clamp(kfv('charge', 0.5)); cg = R.clamp(kfv('charging', 0.0)); cr.translate(x, y); w, h = L, L * 0.45
            R.round_rect(cr, -w / 2, -h / 2, w * 0.92, h, h * 0.18); col('#f8f9fa'); cr.fill_preserve(); ink(lw * 2)
            R.round_rect(cr, w * 0.42, -h * 0.2, w * 0.08, h * 0.4, h * 0.06); col('#adb5bd'); cr.fill_preserve(); ink(lw * 1.5)
            fc = '#e63946' if ch < 0.25 else '#ffbe0b' if ch < 0.55 else '#2dc653'; m = h * 0.1; iw = w * 0.92 - 2 * m
            if ch > 0.005:
                R.round_rect(cr, -w / 2 + m, -h / 2 + m, iw * ch, h - 2 * m, h * 0.1); col(fc); cr.fill()
                if cg > 0.01:   # shimmer band
                    sx = -w / 2 + m + ((tt * 0.8) % 1.0) * iw * ch; cr.save(); R.round_rect(cr, -w / 2 + m, -h / 2 + m, iw * ch, h - 2 * m, h * 0.1); cr.clip()
                    cr.rectangle(sx - w * 0.03, -h, w * 0.06, 2 * h); cr.set_source_rgba(1, 1, 1, 0.45 * cg); cr.fill(); cr.restore()
            for j in range(1, 4): cr.move_to(-w / 2 + m + iw * j / 4, -h / 2 + m); cr.line_to(-w / 2 + m + iw * j / 4, h / 2 - m); cr.set_source_rgba(*R.INK, 0.25); cr.set_line_width(lw); cr.stroke()
            b = h * 0.32 * (1 + 0.15 * cg * math.sin(tt * 9)); bx_ = -w * 0.04
            cr.move_to(bx_ + b * 0.25, -b); cr.line_to(bx_ - b * 0.35, b * 0.08); cr.line_to(bx_ + b * 0.05, b * 0.08); cr.line_to(bx_ - b * 0.25, b)
            cr.line_to(bx_ + b * 0.4, -b * 0.18); cr.line_to(bx_ + b * 0.0, -b * 0.18); cr.close_path(); col('#ffffff', 0.95); cr.fill_preserve(); ink(lw * 1.2)
            if it.get('pct'): R.draw_text(cr, f'{int(round(ch * 100))} %', 0, -h * 0.8, h * 0.32, color='#ffffff', outline='#1b1712')
        elif k == 'teakettle':   # electric kettle on its base, height s; kf boil 0..1 (rattles, lid jumps, steam puffs, blue light on)
            bo = R.clamp(kfv('boil', 0.0)); c = it.get('color', '#e63946'); cr.translate(x + math.sin(tt * 47) * L * 0.012 * bo, y)
            ellipse(0, L * 0.42, L * 0.34, L * 0.06); col('#343a40'); cr.fill_preserve(); ink(lw)
            cr.new_path(); cr.arc(L * 0.16, L * 0.4, L * 0.02, 0, 2 * math.pi); col('#4cc9f0' if bo > 0.05 else '#6c757d', 1); cr.fill()
            cr.new_path(); cr.move_to(-L * 0.26, L * 0.38); cr.line_to(-L * 0.2, -L * 0.2); cr.curve_to(-L * 0.18, -L * 0.3, L * 0.18, -L * 0.3, L * 0.2, -L * 0.2); cr.line_to(L * 0.26, L * 0.38); cr.close_path()
            col(c); cr.fill_preserve(); ink(lw * 1.6)
            cr.new_path(); cr.move_to(-L * 0.21, -L * 0.12); cr.line_to(-L * 0.44, -L * 0.3); cr.line_to(-L * 0.42, -L * 0.22); cr.line_to(-L * 0.23, 0.0); col(c); cr.fill_preserve(); ink(lw * 1.2)   # spout
            cr.new_path(); cr.move_to(L * 0.2, -L * 0.15); cr.curve_to(L * 0.45, -L * 0.15, L * 0.45, L * 0.25, L * 0.24, L * 0.25); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.06); cr.stroke()
            cr.move_to(L * 0.2, -L * 0.15); cr.curve_to(L * 0.45, -L * 0.15, L * 0.45, L * 0.25, L * 0.24, L * 0.25); col('#343a40'); cr.set_line_width(L * 0.035); cr.stroke()
            R.round_rect(cr, -L * 0.08, -L * 0.04, L * 0.16, L * 0.3, L * 0.05); col('#caf0f8', 0.8); cr.fill_preserve(); ink(lw)   # water window
            R.round_rect(cr, -L * 0.065, L * (0.26 - 0.22), L * 0.13, L * 0.2, L * 0.04); col(WATER, 0.8); cr.fill()
            lid = abs(math.sin(tt * 23)) * L * 0.03 * bo
            ellipse(0, -L * 0.27 - lid, L * 0.16, L * 0.04); col('#343a40'); cr.fill_preserve(); ink(lw)
            cr.new_path(); cr.arc(-L * 0.18, -L * 0.04, L * 0.04, 0, 2 * math.pi); col('#ffffff', 0.4); cr.fill()
            if bo > 0.05:
                for j in range(5):
                    u = (tt * 0.7 + j / 5) % 1.0; px = -L * 0.44 - u * L * 0.2 + math.sin(u * 6 + j) * L * 0.04; py = -L * 0.32 - u * L * 0.5
                    puff(px, py, L * (0.05 + 0.08 * u), '#ffffff', (1 - u) * 0.85 * bo)
        elif k == 'windturbine':   # wind turbine, (x, y) = tower foot, height s; kf spin 0..1 (rotor speed; 0 = stopped), phase
            sp = R.clamp(kfv('spin', 1.0)); cr.translate(x, y); hh = L * 0.62; ph = it.get('phase', 0.0)
            cr.move_to(-L * 0.025, 0); cr.line_to(-L * 0.012, -hh); cr.line_to(L * 0.012, -hh); cr.line_to(L * 0.025, 0); cr.close_path(); col('#f8f9fa'); cr.fill_preserve(); ink(lw)
            R.round_rect(cr, -L * 0.03, -hh - L * 0.025, L * 0.08, L * 0.045, L * 0.015); col('#e9ecef'); cr.fill_preserve(); ink(lw)
            kf = it.get('_kf', {}).get('spin')   # rotor angle = integral of the speed, so slowing down never spins backwards
            if kf:
                def v_at(tq):
                    v = kf[0][1]
                    for (ta, va), (tb, vb) in zip(kf, kf[1:]):
                        if ta <= tq < tb: v = va + (vb - va) * (tq - ta) / max(0.01, tb - ta)
                        elif tq >= tb: v = vb
                    return v
                n_ = max(1, int((t - t_in) * 20)); dt_ = (t - t_in) / n_; ang = ph + sum(v_at(t_in + (i + 0.5) * dt_) for i in range(n_)) * dt_ * 3.2
            else: ang = ph + tt * 3.2 * sp
            cr.save(); cr.translate(-L * 0.035, -hh)
            for j in range(3):
                cr.save(); cr.rotate(ang + j * 2 * math.pi / 3); cr.new_path(); cr.move_to(0, -L * 0.012); cr.curve_to(L * 0.08, -L * 0.03, L * 0.22, -L * 0.012, L * 0.3, 0)
                cr.curve_to(L * 0.2, L * 0.012, L * 0.08, L * 0.016, 0, L * 0.012); cr.close_path(); col('#ffffff'); cr.fill_preserve(); ink(lw * 0.9); cr.restore()
            cr.new_path(); cr.arc(0, 0, L * 0.022, 0, 2 * math.pi); col('#dee2e6'); cr.fill_preserve(); ink(lw); cr.restore()
        elif k == 'solarpanel':   # tilted solar panel on legs, width s; kf shine 0..1 (glints run over the cells, little bolt pops above)
            sh = R.clamp(kfv('shine', 1.0)); cr.translate(x, y); w, h = L, L * 0.42
            for lx in (-0.3, 0.3): cr.move_to(lx * w, h * 0.1); cr.line_to(lx * w, h * 0.75); ink(lw * 2.2)
            cr.move_to(-w / 2, -h * 0.2); cr.line_to(w / 2, -h * 0.45); cr.line_to(w * 0.45, h * 0.35); cr.line_to(-w * 0.45, h * 0.5); cr.close_path(); col('#1d3557'); cr.fill_preserve(); ink(lw * 1.6)
            for i in range(1, 5):
                u = i / 5; cr.move_to(-w / 2 + (w * 0.05) * u + w * u * 0.95 - w * 0.05 * u, -h * 0.2 - h * 0.25 * u); cr.line_to(-w * 0.45 + w * 0.9 * u, h * 0.5 - h * 0.15 * u)
            for j in (1, 2):
                v = j / 3; cr.move_to(-w / 2 + w * 0.05 * v, -h * 0.2 + h * 0.7 * v); cr.line_to(w / 2 - w * 0.05 * v, -h * 0.45 + h * 0.8 * v)
            cr.set_source_rgba(*R.hexc('#4cc9f0', 0.7)); cr.set_line_width(lw * 0.8); cr.stroke()
            if sh > 0.02:
                u = (tt * 0.5) % 1.0; gx = -w / 2 + w * u
                cr.save(); cr.move_to(-w / 2, -h * 0.2); cr.line_to(w / 2, -h * 0.45); cr.line_to(w * 0.45, h * 0.35); cr.line_to(-w * 0.45, h * 0.5); cr.close_path(); cr.clip()
                cr.move_to(gx - w * 0.06, -h); cr.line_to(gx + w * 0.02, -h); cr.line_to(gx - w * 0.06, h); cr.line_to(gx - w * 0.14, h); cr.close_path(); cr.set_source_rgba(1, 1, 1, 0.45 * sh); cr.fill(); cr.restore()
        cr.restore()

    elif k in ('xmastree', 'gift', 'candle', 'wreath', 'xcard', 'datepage', 'sleigh', 'carp', 'bathtub', 'soupbowl', 'church'):   # Nori 'Who invented Christmas?' (2026-12-24)
        L = s; tt = t - t_in; cr.save()
        RED, GREEN, GOLD = '#e63946', '#2d6a4f', '#ffd166'
        def candle_at(cx, cy, h, w, c='#f8f9fa', lit=1.0, seed=0):
            R.round_rect(cr, cx - w / 2, cy - h, w, h, w * 0.2); col(c); cr.fill_preserve(); ink(lw * 0.8)
            if lit > 0.05:
                fl = 1 + 0.12 * math.sin(tt * 13 + seed)
                gl = cairo.RadialGradient(cx, cy - h - w * 0.9, 0, cx, cy - h - w * 0.9, w * 2.6); gl.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.55 * lit); gl.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
                cr.arc(cx, cy - h - w * 0.9, w * 2.6, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
                cr.move_to(cx, cy - h - w * 1.6 * fl * lit); cr.curve_to(cx + w * 0.45, cy - h - w * 0.8, cx + w * 0.3, cy - h - w * 0.1, cx, cy - h - w * 0.1)
                cr.curve_to(cx - w * 0.3, cy - h - w * 0.1, cx - w * 0.45, cy - h - w * 0.8, cx, cy - h - w * 1.6 * fl * lit); col('#ffba08', lit); cr.fill()
                cr.save(); cr.translate(cx, cy - h - w * 0.45); cr.scale(w * 0.14, w * 0.3); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col('#fff3b0', lit); cr.fill()
        if k == 'xmastree':   # decorated fir, (x, y) = foot, height s; kf lights 0..1 (bulbs twinkle), star 0..1 (glowing star on top);
            # style 'modern' (balls + electric lights) / 'old' (1605 Strasbourg: apples, paper roses, sweets) / 'candles' (wax candles)
            st = it.get('style', 'modern'); lights = R.clamp(kfv('lights', 1.0)); star = R.clamp(kfv('star', 1.0 if st == 'modern' else 0.0)); cr.translate(x, y)
            h = L; w = L * 0.62
            cr.rectangle(-w * 0.07, -h * 0.12, w * 0.14, h * 0.12); col('#7f5539'); cr.fill_preserve(); ink(lw)
            tiers = [(0.12, 1.0), (0.38, 0.78), (0.6, 0.56), (0.8, 0.34)]
            for j, (b, ww) in enumerate(tiers):
                yb, yt = -h * b, -h * (b + 0.32 if j < 3 else 1.0 - 0.02)
                sw_ = math.sin(tt * 1.2 + j) * w * 0.006
                cr.move_to(-w * ww / 2, yb); cr.line_to(sw_, yt); cr.line_to(w * ww / 2, yb); cr.curve_to(w * ww / 4, yb + h * 0.03, -w * ww / 4, yb + h * 0.03, -w * ww / 2, yb); cr.close_path()
                col(it.get('color', '#2d6a4f')); cr.fill_preserve(); ink(lw * 1.2)
                cr.move_to(-w * ww / 2 * 0.95, yb); cr.line_to(sw_, yt); cr.line_to(-w * ww / 8, yb); cr.close_path(); col('#1b4332', 0.35); cr.fill()
            rs = np.random.RandomState(it.get('seed', 5)); pts = []
            for j, (b, ww) in enumerate(tiers):
                for i in range(5 - j):
                    u = (i + 0.5) / (5 - j); pts.append(((u - 0.5) * w * ww * 0.78, -h * (b + 0.06 + 0.12 * rs.rand())))
            if st in ('modern', 'old'):
                for i, (px, py) in enumerate(pts):
                    if st == 'modern':
                        c = (RED, GOLD, '#4cc9f0', '#f72585', '#ffffff')[i % 5]; r = L * 0.028
                        cr.arc(px, py, r, 0, 2 * math.pi); col(c); cr.fill_preserve(); ink(lw * 0.7)
                        cr.arc(px - r * 0.35, py - r * 0.35, r * 0.3, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.6); cr.fill()
                    else:
                        if i % 3 == 0: cr.arc(px, py, L * 0.03, 0, 2 * math.pi); col(RED); cr.fill_preserve(); ink(lw * 0.7)   # apple
                        elif i % 3 == 1:   # paper rose
                            for q in range(5): cr.arc(px + math.cos(q * 1.26) * L * 0.012, py + math.sin(q * 1.26) * L * 0.012, L * 0.014, 0, 2 * math.pi); col('#ffccd5'); cr.fill()
                        else: R.round_rect(cr, px - L * 0.02, py - L * 0.01, L * 0.04, L * 0.02, L * 0.006); col('#f4a261'); cr.fill_preserve(); ink(lw * 0.5)   # wafer / sweet
            if st == 'candles':
                for i, (px, py) in enumerate(pts[::2]): candle_at(px, py, L * 0.05, L * 0.014, '#fefae0', lights, i)
            if st == 'modern' and lights > 0.02:   # garland of twinkling bulbs
                for j, (b, ww) in enumerate(tiers):
                    for i in range(7 - j):
                        u = (i + 0.5) / (7 - j); px = (u - 0.5) * w * ww * 0.85; py = -h * (b + 0.02) - h * 0.05 * math.sin(u * math.pi)
                        on = 0.5 + 0.5 * math.sin(tt * 4 + i * 1.7 + j)
                        c = R.hexc(('#ffd60a', '#ff4d6d', '#4cc9f0', '#80ffdb')[(i + j) % 4])
                        cr.arc(px, py, L * 0.012, 0, 2 * math.pi); cr.set_source_rgba(c[0], c[1], c[2], (0.35 + 0.65 * on) * lights); cr.fill()
            if star > 0.02:
                sy = -h * 1.0; r = L * 0.06 * (0.8 + 0.2 * star)
                gl = cairo.RadialGradient(0, sy, 0, 0, sy, r * 3); gl.add_color_stop_rgba(0, 1, 0.9, 0.4, 0.6 * star); gl.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
                cr.arc(0, sy, r * 3, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
                for i in range(10):
                    a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
                    (cr.move_to if i == 0 else cr.line_to)(math.cos(a) * rr, sy + math.sin(a) * rr)
                cr.close_path(); col(GOLD, star); cr.fill_preserve(); ink(lw)
            if it.get('gifts'):
                for gx, gc, gw in ((-0.38, RED, 0.2), (0.32, '#4361ee', 0.17), (-0.08, GOLD, 0.15)):
                    bw = L * gw; cr.rectangle(gx * L - bw / 2, -bw * 0.8, bw, bw * 0.8); col(gc); cr.fill_preserve(); ink(lw)
                    cr.rectangle(gx * L - bw * 0.07, -bw * 0.8, bw * 0.14, bw * 0.8); col('#ffffff', 0.85); cr.fill()
        elif k == 'gift':   # wrapped present, width s; color, ribbon; kf open 0..1 (lid lifts off, sparkles burst), shake 0..1
            op = R.clamp(kfv('open', 0.0)); sh = R.clamp(kfv('shake', 0.0)); cr.translate(x + math.sin(tt * 30) * L * 0.02 * sh, y)
            c, rb = it.get('color', RED), it.get('ribbon', GOLD); w = L; hh = L * 0.75
            cr.rectangle(-w / 2, -hh, w, hh); col(c); cr.fill_preserve(); ink(lw * 1.2)
            cr.rectangle(-w * 0.07, -hh, w * 0.14, hh); col(rb); cr.fill()
            if op > 0.02:
                for i in range(8):
                    a = -math.pi / 2 + (i - 3.5) * 0.3; d = L * (0.2 + 0.8 * op)
                    cr.arc(math.cos(a) * d * 0.6, -hh + math.sin(a) * d, L * 0.025 * (1 - op * 0.5), 0, 2 * math.pi); col(('#ffd60a', '#ffffff', '#ff4d6d')[i % 3], 1 - op * 0.6); cr.fill()
            cr.save(); cr.translate(op * L * 0.35, -hh - op * L * 0.5); cr.rotate(op * 0.6)
            cr.rectangle(-w * 0.55, -L * 0.16, w * 1.1, L * 0.16); col(c); cr.fill_preserve(); ink(lw * 1.2)
            cr.rectangle(-w * 0.07, -L * 0.16, w * 0.14, L * 0.16); col(rb); cr.fill()
            for sgn in (-1, 1):
                cr.save(); cr.translate(sgn * w * 0.1, -L * 0.2); cr.rotate(sgn * 0.5); cr.scale(L * 0.13, L * 0.07); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col(rb); cr.fill_preserve(); ink(lw * 0.8)
            cr.restore()
        elif k == 'candle':   # wax candle, height s; color; kf lit 0..1
            candle_at(x, y, L, L * 0.22, it.get('color', '#fefae0'), R.clamp(kfv('lit', 1.0)), it.get('seed', 0))
        elif k == 'wreath':   # kind 'classic' (fir wreath, 4 candles) / 'wheel' (Wichern 1839: a cart wheel, small red candles + 4 big white); kf lit 0..n
            lit = kfv('lit', 4); kind = it.get('kind', 'classic'); cr.translate(x, y)
            if kind == 'wheel':
                cr.save(); cr.scale(1, 0.32); cr.arc(0, 0, L * 0.5, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(L * 0.05); cr.stroke_preserve() if False else None
                cr.save(); cr.scale(1, 0.32); cr.arc(0, 0, L * 0.5, 0, 2 * math.pi); cr.restore(); col('#9c6644'); cr.set_line_width(L * 0.035); cr.stroke()
                for i in range(6):
                    a = i * math.pi / 3; cr.move_to(0, 0); cr.line_to(math.cos(a) * L * 0.5, math.sin(a) * L * 0.16); col('#7f5539'); cr.set_line_width(L * 0.012); cr.stroke()
                n = 24
                for i in range(n):
                    a = 2 * math.pi * i / n + math.pi / 2; px, py = math.cos(a) * L * 0.5, math.sin(a) * L * 0.16
                    big = i % 6 == 0; candle_at(px, py, L * (0.12 if big else 0.07), L * (0.035 if big else 0.02), '#ffffff' if big else RED, 1.0 if i < lit * 6 else 0.0, i)
            else:
                for i in range(40):
                    a = 2 * math.pi * i / 40; cr.save(); cr.translate(math.cos(a) * L * 0.42, math.sin(a) * L * 0.14); cr.rotate(a)
                    cr.scale(L * 0.07, L * 0.03); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col(('#2d6a4f', '#40916c')[i % 2]); cr.fill()
                for i in range(4):
                    a = math.pi * (0.25 + 0.5 * i); candle_at(math.cos(a) * L * 0.42, math.sin(a) * L * 0.14, L * 0.22, L * 0.06, '#9d4edd' if i != 2 else '#ffafcc', 1.0 if i < lit else 0.0, i)
        elif k == 'xcard':   # Christmas card (Cole / Horsley 1843 look): a family toasting in a vine frame + 'A Merry Christmas'; kf open 0..1
            op = R.clamp(kfv('open', 1.0)); cr.translate(x, y); w, hh = L, L * 0.7
            R.round_rect(cr, -w / 2, -hh / 2, w, hh, L * 0.02); col('#fdf0d5'); cr.fill_preserve(); ink(lw * 1.2)
            R.round_rect(cr, -w * 0.44, -hh * 0.42, w * 0.88, hh * 0.62, L * 0.02); col('#f4d9a6'); cr.fill_preserve(); ink(lw * 0.7)
            for i in range(5):
                px = -w * 0.3 + i * w * 0.15; py = -hh * 0.05
                cr.arc(px, py - L * 0.06, L * 0.035, 0, 2 * math.pi); col('#f1c7a5'); cr.fill_preserve(); ink(lw * 0.6)
                R.round_rect(cr, px - L * 0.04, py - L * 0.025, L * 0.08, L * 0.1, L * 0.02); col(('#9d0208', '#264653', '#6a4c93', '#2a9d8f', '#bc6c25')[i]); cr.fill_preserve(); ink(lw * 0.6)
            for sgn in (-1, 1):
                for j in range(6): cr.arc(sgn * w * (0.4 - 0.02 * (j % 2)), -hh * 0.35 + j * hh * 0.11, L * 0.018, 0, 2 * math.pi); col('#2d6a4f'); cr.fill()
            cr.select_font_face('Georgia', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(L * 0.075)
            txt = it.get('text', 'A Merry Christmas'); e = cr.text_extents(txt); cr.move_to(-e.width / 2 - e.x_bearing, hh * 0.38); col('#9d0208'); cr.show_text(txt)
            if op < 0.98:
                cr.rectangle(-w / 2, -hh / 2, w * (1 - op), hh); col('#e9c46a'); cr.fill_preserve(); ink(lw)
        elif k == 'datepage':   # tear-off calendar page: month band + big day; text (month), day; kf flip 0..1 (page flips away)
            fl = R.clamp(kfv('flip', 0.0)); cr.translate(x, y); w, hh = L, L * 1.1
            R.round_rect(cr, -w / 2, -hh / 2, w, hh, L * 0.05); col('#ffffff'); cr.fill_preserve(); ink(lw * 1.3)
            cr.save(); R.round_rect(cr, -w / 2, -hh / 2, w, hh * 0.28, L * 0.05); cr.clip(); cr.rectangle(-w / 2, -hh / 2, w, hh * 0.28); col(it.get('color', RED)); cr.fill(); cr.restore()
            for sgn in (-1, 1): cr.arc(sgn * w * 0.25, -hh / 2, L * 0.035, 0, 2 * math.pi); col('#adb5bd'); cr.fill_preserve(); ink(lw * 0.6)
            cr.select_font_face('Montserrat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(L * 0.16); m = str(it.get('text', 'DEC')); e = cr.text_extents(m); cr.move_to(-e.width / 2 - e.x_bearing, -hh / 2 + hh * 0.2); col('#ffffff'); cr.show_text(m)
            d = str(it.get('day', '25')); cr.set_font_size(L * 0.55 * min(1.0, 2.2 / max(1, len(d)))); e = cr.text_extents(d); cr.move_to(-e.width / 2 - e.x_bearing, hh * 0.32); col('#212529'); cr.show_text(d)
            if fl > 0.01:
                cr.save(); cr.translate(0, -hh / 2); cr.scale(1, max(0.02, 1 - fl)); cr.rotate(-0.3 * fl)
                R.round_rect(cr, -w / 2, 0, w, hh, L * 0.05); col('#f8f9fa', 1 - fl * 0.5); cr.fill_preserve(); ink(lw); cr.restore()
        elif k == 'sleigh':   # Santa's sleigh pulled by reindeer, width s; n (reindeer), rednose (bool: first one glows), facing; kf fly 0..1 (bobs + sparkle trail)
            fly = R.clamp(kfv('fly', 1.0)); fc = it.get('facing', 1); cr.translate(x, y + math.sin(tt * 3) * L * 0.02 * fly); cr.scale(fc, 1)
            n = int(it.get('n', 4))
            for i in range(n):   # reindeer in a line in front of the sleigh
                rx = L * (0.25 + 0.2 * i); ry = -L * 0.02 + math.sin(tt * 6 + i) * L * 0.015 * fly
                cr.save(); cr.translate(rx, ry)
                cr.save(); cr.scale(L * 0.09, L * 0.05); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col('#9c6644'); cr.fill_preserve(); ink(lw * 0.8)
                for lx in (-0.06, 0.05):
                    cr.move_to(lx * L, L * 0.03); cr.line_to(lx * L + math.sin(tt * 10 + i + lx * 20) * L * 0.025, L * 0.1); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.6); cr.stroke()
                cr.arc(L * 0.11, -L * 0.07, L * 0.04, 0, 2 * math.pi); col('#9c6644'); cr.fill_preserve(); ink(lw * 0.8)
                for ax in (0.09, 0.12): cr.move_to(ax * L, -L * 0.1); cr.line_to((ax - 0.02) * L, -L * 0.17); cr.line_to((ax + 0.02) * L, -L * 0.2); cr.set_source_rgba(*R.hexc('#6f4518')); cr.set_line_width(lw); cr.stroke()
                nose = RED if (it.get('rednose') and i == n - 1) else '#3d2b1f'
                if nose == RED:
                    gl = cairo.RadialGradient(L * 0.15, -L * 0.06, 0, L * 0.15, -L * 0.06, L * 0.06); gl.add_color_stop_rgba(0, 1, 0.2, 0.2, 0.7); gl.add_color_stop_rgba(1, 1, 0.2, 0.2, 0)
                    cr.arc(L * 0.15, -L * 0.06, L * 0.06, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
                cr.arc(L * 0.15, -L * 0.065, L * 0.014, 0, 2 * math.pi); col(nose); cr.fill()
                cr.restore()
            cr.move_to(-L * 0.05, -L * 0.04); cr.line_to(L * (0.25 + 0.2 * (n - 1)), -L * 0.04); cr.set_source_rgba(*R.hexc('#6f4518')); cr.set_line_width(lw); cr.stroke()
            cr.move_to(-L * 0.42, -L * 0.15); cr.line_to(-L * 0.1, -L * 0.15); cr.curve_to(-L * 0.02, -L * 0.15, 0, -L * 0.02, -L * 0.1, 0); cr.line_to(-L * 0.38, 0)
            cr.curve_to(-L * 0.45, 0, -L * 0.48, -L * 0.08, -L * 0.42, -L * 0.15); cr.close_path(); col(RED); cr.fill_preserve(); ink(lw * 1.2)
            cr.move_to(-L * 0.45, L * 0.04); cr.line_to(-L * 0.02, L * 0.04); cr.curve_to(L * 0.04, L * 0.04, L * 0.05, -L * 0.02, L * 0.02, -L * 0.03); col(GOLD); cr.set_line_width(lw * 1.5); cr.stroke()
            cr.rectangle(-L * 0.38, -L * 0.24, L * 0.16, L * 0.1); col('#4361ee'); cr.fill_preserve(); ink(lw * 0.8)   # sack of gifts
            if fly > 0.05:
                for i in range(10):
                    u = ((tt * 0.8 + i * 0.1) % 1.0); cr.arc(-L * (0.45 + u * 0.6), L * 0.02 + math.sin(u * 9 + i) * L * 0.03, L * 0.01 * (1 - u), 0, 2 * math.pi); col('#ffd60a', (1 - u) * fly); cr.fill()
        elif k == 'carp':   # a carp, length s; facing; kf swim 0..1 (tail wags, fins), flop 0..1 (jumps)
            sw = R.clamp(kfv('swim', 1.0)); fp = R.clamp(kfv('flop', 0.0)); fc = it.get('facing', 1)
            cr.translate(x, y - abs(math.sin(tt * 6)) * L * 0.2 * fp); cr.scale(fc, 1); cr.rotate(math.sin(tt * 6) * 0.3 * fp)
            wag = math.sin(tt * 7) * 0.25 * sw
            cr.save(); cr.translate(-L * 0.4, 0); cr.rotate(wag); cr.move_to(0, 0); cr.line_to(-L * 0.2, -L * 0.15); cr.curve_to(-L * 0.14, 0, -L * 0.14, 0, -L * 0.2, L * 0.15); cr.close_path(); col('#b08968'); cr.fill_preserve(); ink(lw); cr.restore()
            cr.save(); cr.scale(L * 0.45, L * 0.2); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col('#c8a26b'); cr.fill_preserve(); ink(lw * 1.2)
            for i in range(4):
                for j in range(2): cr.arc(-L * 0.2 + i * L * 0.12, -L * 0.04 + j * L * 0.08, L * 0.035, math.pi * 0.1, math.pi * 0.9); col('#9c6644', 0.6); cr.set_line_width(lw * 0.6); cr.stroke()
            cr.move_to(-L * 0.05, -L * 0.18); cr.line_to(L * 0.12, -L * 0.3); cr.line_to(L * 0.2, -L * 0.17); col('#b08968'); cr.fill_preserve(); ink(lw * 0.8)
            cr.arc(L * 0.3, -L * 0.04, L * 0.035, 0, 2 * math.pi); col('#ffffff'); cr.fill_preserve(); ink(lw * 0.6); cr.arc(L * 0.31, -L * 0.04, L * 0.017, 0, 2 * math.pi); col('#212529'); cr.fill()
            cr.move_to(L * 0.43, L * 0.02); cr.line_to(L * 0.5, L * 0.08); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw); cr.stroke()   # barbel
        elif k == 'bathtub':   # white bathtub with water (put a carp in front of it), width s; kf water 0..1, ripple
            wl = R.clamp(kfv('water', 0.8)); cr.translate(x, y); w, hh = L, L * 0.38
            for lx in (-0.38, 0.38): cr.arc(lx * w, hh * 0.05, L * 0.03, 0, 2 * math.pi); col('#adb5bd'); cr.fill()
            cr.move_to(-w / 2, -hh); cr.line_to(w / 2, -hh); cr.curve_to(w / 2, 0, w * 0.4, 0, w * 0.3, 0); cr.line_to(-w * 0.3, 0); cr.curve_to(-w * 0.4, 0, -w / 2, 0, -w / 2, -hh); cr.close_path()
            col('#f8f9fa'); cr.fill_preserve(); ink(lw * 1.3)
            cr.save(); cr.translate(0, -hh); cr.scale(w * 0.48, hh * 0.18); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col('#48cae4', 0.85 * wl); cr.fill_preserve(); ink(lw * 0.8)
            for i in range(3):
                rr = ((tt * 0.6 + i / 3) % 1.0); cr.save(); cr.translate(w * 0.1, -hh); cr.scale(w * 0.3 * rr, hh * 0.06 * rr); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 1, 1, 0.6 * (1 - rr)); cr.set_line_width(lw * 0.6); cr.stroke()
            cr.move_to(w * 0.42, -hh); cr.line_to(w * 0.42, -hh * 1.45); cr.line_to(w * 0.3, -hh * 1.45); cr.set_source_rgba(*R.hexc('#adb5bd')); cr.set_line_width(lw * 2); cr.stroke()
        elif k == 'soupbowl':   # bowl of soup (kapustnica) with steam, width s; color
            cr.translate(x, y); w = L
            for i in range(3):
                ph = tt * 1.5 + i * 2.1; sx = (i - 1) * w * 0.18
                cr.move_to(sx, -w * 0.25); cr.curve_to(sx + math.sin(ph) * w * 0.08, -w * 0.4, sx - math.sin(ph) * w * 0.08, -w * 0.5, sx + math.sin(ph + 1) * w * 0.06, -w * 0.62)
                cr.set_source_rgba(1, 1, 1, 0.55); cr.set_line_width(lw * 1.4); cr.stroke()
            cr.move_to(-w / 2, -w * 0.2); cr.curve_to(-w * 0.45, w * 0.12, w * 0.45, w * 0.12, w / 2, -w * 0.2); cr.close_path(); col('#f8f9fa'); cr.fill_preserve(); ink(lw * 1.2)
            cr.save(); cr.translate(0, -w * 0.2); cr.scale(w * 0.5, w * 0.08); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col(it.get('color', '#e76f51')); cr.fill_preserve(); ink(lw * 0.8)
            for i in range(6): cr.arc(-w * 0.3 + i * w * 0.12, -w * 0.2 + (i % 2) * w * 0.02, w * 0.025, 0, 2 * math.pi); col(('#fefae0', '#9c6644')[i % 2]); cr.fill()
        elif k == 'church':   # small village church with a tower and a glowing window, width s; (x, y) = foot; snow (bool)
            cr.translate(x, y); w = L
            cr.rectangle(-w * 0.45, -w * 0.45, w * 0.6, w * 0.45); col('#f1e3d3'); cr.fill_preserve(); ink(lw * 1.2)
            cr.move_to(-w * 0.5, -w * 0.45); cr.line_to(-w * 0.15, -w * 0.72); cr.line_to(w * 0.2, -w * 0.45); cr.close_path(); col('#9d0208'); cr.fill_preserve(); ink(lw * 1.2)
            cr.rectangle(w * 0.15, -w * 0.8, w * 0.3, w * 0.8); col('#e9d8c4'); cr.fill_preserve(); ink(lw * 1.2)
            cr.move_to(w * 0.12, -w * 0.8); cr.line_to(w * 0.3, -w * 1.15); cr.line_to(w * 0.48, -w * 0.8); cr.close_path(); col('#6a040f'); cr.fill_preserve(); ink(lw * 1.2)
            cr.move_to(w * 0.3, -w * 1.15); cr.line_to(w * 0.3, -w * 1.3); cr.move_to(w * 0.25, -w * 1.24); cr.line_to(w * 0.35, -w * 1.24); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(lw * 1.4); cr.stroke()
            gl = 0.7 + 0.3 * math.sin(tt * 2)
            for wx in (-w * 0.33, -w * 0.08):
                R.round_rect(cr, wx - w * 0.05, -w * 0.33, w * 0.1, w * 0.18, w * 0.05); col('#ffd166', gl); cr.fill_preserve(); ink(lw * 0.7)
            cr.arc(w * 0.3, -w * 0.58, w * 0.06, 0, 2 * math.pi); col('#ffd166', gl); cr.fill_preserve(); ink(lw * 0.7)
            R.round_rect(cr, w * 0.24, -w * 0.2, w * 0.12, w * 0.2, w * 0.05); col('#6f4518'); cr.fill_preserve(); ink(lw * 0.8)
            if it.get('snow', True):
                cr.move_to(-w * 0.5, -w * 0.45); cr.line_to(-w * 0.15, -w * 0.72); cr.line_to(-w * 0.1, -w * 0.67); cr.line_to(-w * 0.45, -w * 0.42); cr.close_path(); col('#ffffff'); cr.fill()
        cr.restore()

    if k in ('foilballoon', 'utilpole'):   # Nori 'How can one balloon knock out power?' (2026-12-24)
        L = s; tt = t - t_in; cr.save()
        if k == 'foilballoon':
            zap = R.clamp(kfv('zap', 0.0)); bob = it.get('bob', 1.0)
            cx = x + math.sin(tt * 1.1) * L * 0.04 * bob; cy = y + math.sin(tt * 1.7) * L * 0.05 * bob
            if zap > 0: cx += math.sin(tt * 47) * L * 0.03 * zap
            cr.move_to(cx, cy + L * 0.5)
            cr.curve_to(cx + L * 0.12, cy + L * 0.8, cx - L * 0.12, cy + L * 1.0, cx + math.sin(tt) * L * 0.05, cy + L * 1.35)
            cr.set_source_rgba(*R.INK, 0.8); cr.set_line_width(lw * 0.8); cr.stroke()
            c = R.hexc(it.get('color', '#c0c7d0')); dk = 1 - 0.75 * zap
            shape = it.get('shape', 'round'); r = L * 0.5; sq = 1 - 0.35 * zap
            cr.save(); cr.translate(cx, cy); cr.scale(1, sq); cr.rotate(math.sin(tt * 0.9) * 0.08)
            def path():
                cr.new_path()
                if shape == 'heart':
                    cr.move_to(0, r * 0.95); cr.curve_to(-r * 1.25, r * 0.1, -r * 0.9, -r * 1.05, 0, -r * 0.45); cr.curve_to(r * 0.9, -r * 1.05, r * 1.25, r * 0.1, 0, r * 0.95); cr.close_path()
                elif shape == 'star':
                    for i in range(10):
                        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.48
                        (cr.move_to if i == 0 else cr.line_to)(math.cos(a) * rr, math.sin(a) * rr)
                    cr.close_path()
                else:
                    cr.arc(0, 0, r, 0, 2 * math.pi)
            path(); g = cairo.LinearGradient(-r, -r, r, r)
            g.add_color_stop_rgba(0, min(1, c[0] * dk + 0.25 * dk), min(1, c[1] * dk + 0.25 * dk), min(1, c[2] * dk + 0.25 * dk), 1)
            g.add_color_stop_rgba(0.5, c[0] * dk, c[1] * dk, c[2] * dk, 1); g.add_color_stop_rgba(1, c[0] * dk * 0.6, c[1] * dk * 0.6, c[2] * dk * 0.6, 1)
            cr.set_source(g); cr.fill_preserve(); ink(lw * 1.3)
            if zap < 0.6:   # glint sweeps over the foil
                path(); cr.save(); cr.clip(); u = ((tt * 0.5) % 1.6) - 0.3
                cr.move_to(-r + u * 2 * r, -r); cr.line_to(-r + u * 2 * r + r * 0.35, -r); cr.line_to(-r + u * 2 * r - r * 0.25, r); cr.line_to(-r + u * 2 * r - r * 0.6, r); cr.close_path()
                cr.set_source_rgba(1, 1, 1, 0.55 * (1 - zap)); cr.fill(); cr.restore()
                ellipse(-r * 0.35, -r * 0.4, r * 0.16, r * 0.09); cr.set_source_rgba(1, 1, 1, 0.8 * (1 - zap)); cr.fill()
            cr.move_to(-r * 0.1, r * (0.95 if shape == 'heart' else 1.0)); cr.line_to(r * 0.1, r * (0.95 if shape == 'heart' else 1.0)); cr.line_to(0, r * 1.12); cr.close_path(); col('#adb5bd'); cr.fill_preserve(); ink(lw * 0.6)
            cr.restore()
            if zap > 0.02:   # sparks
                for i in range(12):
                    a = i * 2 * math.pi / 12 + tt * 3; d = L * (0.45 + 0.35 * ((tt * 4 + i * 0.37) % 1.0))
                    cr.move_to(cx + math.cos(a) * d * 0.8, cy + math.sin(a) * d * 0.8); cr.line_to(cx + math.cos(a) * d, cy + math.sin(a) * d)
                    cr.set_source_rgba(*R.hexc(('#fff3b0', '#8ecae6', '#ffffff')[i % 3], min(1, zap * 1.5))); cr.set_line_width(lw * 1.2); cr.stroke()
        else:   # utilpole
            arc = R.clamp(kfv('arc', 0.0)); fire = R.clamp(kfv('fire', 0.0)); dead = R.clamp(kfv('dead', 0.0))
            top = y - L; arm_y = top + L * 0.1; aw = L * 0.42
            wire_c = R.mix('#212529', 1.0) if dead < 0.5 else None
            ys = (arm_y - L * 0.02, arm_y - L * 0.02, top - L * 0.02)
            xs_ = (x - aw * 0.85, x + aw * 0.85, x)
            for wx, wy in zip(xs_, ys):   # wires out to both edges, sagging
                for side in (-1, 1):
                    ex = -W * 0.1 if side < 0 else W * 1.1
                    cr.move_to(wx, wy); cr.curve_to(wx + (ex - wx) * 0.3, wy + L * 0.08, wx + (ex - wx) * 0.7, wy + L * 0.08, ex, wy)
                    cr.set_source_rgba(*R.hexc('#212529' if dead < 0.5 else '#6c757d')); cr.set_line_width(lw * 1.1); cr.stroke()
            cr.rectangle(x - L * 0.03, top, L * 0.06, L); col('#8d5a35'); cr.fill_preserve(); ink(lw * 1.2)
            for i in range(5): cr.move_to(x - L * 0.02, top + L * (0.25 + i * 0.15)); cr.line_to(x + L * 0.015, top + L * (0.27 + i * 0.15)); cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(lw * 0.6); cr.stroke()
            cr.rectangle(x - aw, arm_y, aw * 2, L * 0.035); col('#7f5539'); cr.fill_preserve(); ink(lw * 1.1)
            for wx, wy in zip(xs_, ys):
                R.round_rect(cr, wx - L * 0.018, wy, L * 0.036, L * 0.05, L * 0.01); col('#90e0ef' if wy != ys[2] else '#adb5bd'); cr.fill_preserve(); ink(lw * 0.7)
            R.round_rect(cr, x + L * 0.035, top + L * 0.2, L * 0.11, L * 0.16, L * 0.02); col('#adb5bd'); cr.fill_preserve(); ink(lw * 1.0)
            cr.rectangle(x + L * 0.035, top + L * 0.2, L * 0.11, L * 0.025); col('#6c757d'); cr.fill()
            if arc > 0.02:
                ax0, ax1, ay = xs_[0] + aw * 0.1, x - L * 0.04, ys[0] - L * 0.01
                rs = np.random.RandomState(int(tt * 30))
                for lay, (cc, ww) in enumerate((('#4cc9f0', 6), ('#ffffff', 2.5))):
                    cr.move_to(ax0, ay)
                    for j in range(1, 9): cr.line_to(ax0 + (ax1 - ax0) * j / 8, ay + (rs.rand() - 0.5) * L * 0.08 * arc - L * 0.03 * math.sin(math.pi * j / 8))
                    cr.set_source_rgba(*R.hexc(cc, arc)); cr.set_line_width(lw * ww); cr.stroke()
                rg = cairo.RadialGradient((ax0 + ax1) / 2, ay, 0, (ax0 + ax1) / 2, ay, L * 0.35); rg.add_color_stop_rgba(0, 0.8, 0.95, 1, 0.75 * arc); rg.add_color_stop_rgba(1, 0.8, 0.95, 1, 0)
                cr.arc((ax0 + ax1) / 2, ay, L * 0.35, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
                for i in range(14):
                    u = (tt * 1.8 + i * 0.13) % 1.0; a = i * 0.9
                    px = (ax0 + ax1) / 2 + math.cos(a) * L * 0.3 * u; py = ay + math.sin(a) * L * 0.12 * u + u * u * L * 0.4
                    cr.arc(px, py, L * 0.008 * (1 - u) + 1, 0, 2 * math.pi); cr.set_source_rgba(*R.hexc('#ffd166', arc * (1 - u))); cr.fill()
            if fire > 0.02:
                flames(x - aw * 0.4, arm_y, L * 0.16 * fire, seed=1); flames(x + aw * 0.2, arm_y, L * 0.12 * fire, seed=4)
        cr.restore()

    elif k == 'flagch':   # Swiss flag on a pole (2026-12-26)
        L = s; tt = t - t_in; cr.save(); cr.translate(x, y)
        cr.rectangle(-L * 0.56, -L * 0.55, L * 0.05, L * 1.9); col('#adb5bd'); cr.fill_preserve(); ink(lw)
        n = 16; pts = []
        for i in range(n + 1):
            u = i / n; pts.append((-L * 0.5 + L * u, math.sin(tt * 4 - u * 5) * L * 0.05 * u))
        cr.move_to(pts[0][0], -L * 0.5 + pts[0][1])
        for px, py in pts: cr.line_to(px, -L * 0.5 + py)
        for px, py in reversed(pts): cr.line_to(px, L * 0.5 + py)
        cr.close_path(); col('#d62828'); cr.fill_preserve(); ink(lw * 1.2)
        wob = math.sin(tt * 4 - 2.5) * L * 0.05 * 0.5; q = L * 0.12
        cr.rectangle(-q * 0.5, -q * 1.6 + wob, q, q * 3.2); cr.rectangle(-q * 1.6, -q * 0.5 + wob, q * 3.2, q); col('#ffffff'); cr.fill()
        cr.restore()
    elif k in ('goldbar', 'vault', 'shredder', 'passport'):   # Nori 'Švajčiarsko a Hitlerovo zlato' (2026-12-26)
        L = s; tt = t - t_in; cr.save()
        GOLD, GOLD2, GOLD3 = '#ffd166', '#f4a300', '#fff3b0'
        def bar(cx, cy, w, h, melt=0.0, txt=None, glow=0.0, swiss=False):
            d = h * 0.45; sag = melt * h * 0.6
            cr.move_to(cx - w / 2, cy); cr.line_to(cx + w / 2, cy); cr.line_to(cx + w / 2 - d, cy - h + sag); cr.line_to(cx - w / 2 + d, cy - h + sag); cr.close_path()
            g = cairo.LinearGradient(cx - w / 2, cy - h, cx + w / 2, cy); g.add_color_stop_rgba(0, *R.hexc(GOLD3)); g.add_color_stop_rgba(0.45, *R.hexc(GOLD)); g.add_color_stop_rgba(1, *R.hexc(GOLD2))
            cr.set_source(g); cr.fill_preserve(); ink(lw)
            cr.move_to(cx - w / 2 + d, cy - h + sag); cr.line_to(cx + w / 2 - d, cy - h + sag); cr.line_to(cx + w / 2 - d * 1.25, cy - h * 1.22 + sag); cr.line_to(cx - w / 2 + d * 1.25, cy - h * 1.22 + sag); cr.close_path(); col(GOLD3); cr.fill_preserve(); ink(lw * 0.8)
            if glow > 0.01:
                u = (tt * 0.8) % 1.0; gx = cx - w / 2 + w * u
                cr.save(); cr.move_to(cx - w / 2, cy); cr.line_to(cx + w / 2, cy); cr.line_to(cx + w / 2 - d, cy - h + sag); cr.line_to(cx - w / 2 + d, cy - h + sag); cr.close_path(); cr.clip()
                cr.move_to(gx - w * 0.05, cy - h); cr.line_to(gx + w * 0.05, cy - h); cr.line_to(gx - w * 0.05, cy); cr.line_to(gx - w * 0.15, cy); cr.close_path(); cr.set_source_rgba(1, 1, 1, 0.6 * glow); cr.fill(); cr.restore()
            if txt:
                cr.select_font_face('Montserrat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(h * 0.42); e = cr.text_extents(txt)
                cr.move_to(cx + (w * 0.08 if swiss else 0) - e.width / 2 - e.x_bearing, cy - h * 0.28 + sag * 0.5); cr.set_source_rgba(0.55, 0.36, 0.0, 0.85); cr.show_text(txt); cr.new_path()
            if swiss:
                sx, sy, q = cx - w * 0.24, cy - h * 0.45 + sag * 0.5, h * 0.17
                cr.rectangle(sx - q, sy - q, 2 * q, 2 * q); col('#d62828'); cr.fill(); cr.rectangle(sx - q * 0.2, sy - q * 0.65, q * 0.4, q * 1.3); cr.rectangle(sx - q * 0.65, sy - q * 0.2, q * 1.3, q * 0.4); col('#ffffff'); cr.fill()
        if k == 'goldbar':
            n = max(1, min(10, int(it.get('n', 1)))); melt = R.clamp(kfv('melt', 0.0)); glow = R.clamp(kfv('glow', 1.0)); st = R.clamp(kfv('stamp', 1.0))
            per = [1, 2, 2, 3, 3, 3, 4, 4, 4, 4][n - 1]; rows = []; left = n; row = 0
            while left > 0:
                m = min(left, max(1, per - row)); rows.append(m); left -= m; row += 1
            bw = L / per; h = bw * 0.34
            gl = cairo.RadialGradient(x, y - h, 0, x, y - h, L * 0.9); gl.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.35 * glow); gl.add_color_stop_rgba(1, 1, 0.85, 0.3, 0)
            cr.arc(x, y - h, L * 0.9, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
            if melt > 0.01:
                cr.save(); cr.translate(x, y + h * 0.05); cr.scale(L * 0.6 * melt + 1, h * 0.35 * melt + 1); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); col(GOLD2); cr.fill_preserve(); ink(lw * 0.7)
            for r, m in enumerate(rows):
                for j in range(m):
                    cx = x + (j - (m - 1) / 2) * bw * 0.98; cy = y - r * h * 1.18 + melt * h * 0.5 * r
                    front = (r == 0 and j == m // 2)
                    bar(cx, cy, bw * 0.94, h, melt, it.get('text') if front and st > 0.5 else None, glow, it.get('swiss', False) and front)
            if st > 0.01 and st < 0.99 and it.get('text'):
                cr.arc(x, y - h * 0.5, L * 0.3 * (1 - st) + 1, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.6 * (1 - st)); cr.fill()
        elif k == 'vault':
            op = R.clamp(kfv('open', 0.0)); sp = kfv('spin', 0.0); r0 = L / 2; cr.translate(x, y)
            cr.arc(0, 0, r0 * 1.12, 0, 2 * math.pi); col('#495057'); cr.fill_preserve(); ink(lw * 1.4)
            cr.arc(0, 0, r0 * 0.98, 0, 2 * math.pi); col('#1b1712'); cr.fill()
            if op > 0.02 or it.get('gold', True):
                gl = cairo.RadialGradient(0, r0 * 0.3, 0, 0, r0 * 0.3, r0); gl.add_color_stop_rgba(0, 1, 0.82, 0.3, 0.9 * max(op, 0.05)); gl.add_color_stop_rgba(1, 1, 0.82, 0.3, 0)
                cr.arc(0, 0, r0 * 0.98, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
                if it.get('gold', True):
                    for rr in range(3):
                        for j in range(4 - rr): bar((j - (3 - rr) / 2) * r0 * 0.36, r0 * 0.6 - rr * r0 * 0.2, r0 * 0.34, r0 * 0.12, glow=op)
            sq = max(0.04, math.cos(op * math.pi * 0.47)); cr.save(); cr.translate(-r0 * (1 - sq) * 0.98, 0); cr.scale(sq, 1)
            cr.arc(0, 0, r0, 0, 2 * math.pi); g = cairo.RadialGradient(-r0 * 0.3, -r0 * 0.3, 0, 0, 0, r0); g.add_color_stop_rgba(0, *R.hexc('#dee2e6')); g.add_color_stop_rgba(1, *R.hexc('#868e96')); cr.set_source(g); cr.fill_preserve(); ink(lw * 1.6)
            cr.arc(0, 0, r0 * 0.8, 0, 2 * math.pi); cr.set_source_rgba(*R.INK, 0.35); cr.set_line_width(lw); cr.stroke()
            for i in range(12): a = i * math.pi / 6; cr.arc(math.cos(a) * r0 * 0.9, math.sin(a) * r0 * 0.9, r0 * 0.035, 0, 2 * math.pi); col('#adb5bd'); cr.fill_preserve(); ink(lw * 0.5)
            cr.save(); cr.rotate(sp * 2 * math.pi + tt * 0.0)
            for i in range(3): a = i * 2 * math.pi / 3; cr.move_to(0, 0); cr.line_to(math.cos(a) * r0 * 0.42, math.sin(a) * r0 * 0.42); cr.set_source_rgba(*R.hexc('#343a40')); cr.set_line_width(r0 * 0.07); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke(); cr.arc(math.cos(a) * r0 * 0.42, math.sin(a) * r0 * 0.42, r0 * 0.06, 0, 2 * math.pi); col('#ced4da'); cr.fill_preserve(); ink(lw * 0.6)
            cr.arc(0, 0, r0 * 0.12, 0, 2 * math.pi); col('#ced4da'); cr.fill_preserve(); ink(lw * 0.8); cr.restore(); cr.restore()
        elif k == 'shredder':
            sh = R.clamp(kfv('shred', 0.0)); sv = R.clamp(kfv('save', 0.0)); w = L; cr.translate(x, y)
            R.round_rect(cr, -w * 0.42, -w * 0.05, w * 0.84, w * 0.75, w * 0.04); col('#adb5bd'); cr.fill_preserve(); ink(lw * 1.2)
            for i in range(7): cr.rectangle(-w * 0.35 + i * w * 0.1, w * 0.1, w * 0.05, w * 0.5); col('#6c757d', 0.5); cr.fill()
            rs = np.random.RandomState(4)
            for i in range(int(14 * sh)):
                u = (tt * 0.9 + i * 0.07) % 1.0; px = -w * 0.3 + rs.rand() * w * 0.6; cr.rectangle(px, w * 0.02 + u * w * 0.5, w * 0.025, w * 0.14); col('#f8f9fa'); cr.fill_preserve(); ink(lw * 0.4)
            R.round_rect(cr, -w / 2, -w * 0.22, w, w * 0.2, w * 0.04); col('#343a40'); cr.fill_preserve(); ink(lw * 1.2)
            cr.rectangle(-w * 0.32, -w * 0.13, w * 0.64, w * 0.025); col('#000000'); cr.fill()
            cr.arc(w * 0.38, -w * 0.12, w * 0.025, 0, 2 * math.pi); col('#e63946' if sh > 0.05 and sv < 0.5 else '#2b2d42'); cr.fill()
            depth = w * 0.55 * (sh * (1 - sv)) ; ph = w * 0.6
            cr.save(); cr.rectangle(-w, -w * 2, w * 2, w * 2 - w * 0.12); cr.clip()
            R.round_rect(cr, -w * 0.28, -w * 0.12 - ph + depth - sv * w * 0.35, w * 0.56, ph, w * 0.01); col('#fffdf5'); cr.fill_preserve(); ink(lw * 0.8)
            for i in range(6): cr.rectangle(-w * 0.2, -w * 0.12 - ph + depth - sv * w * 0.35 + w * (0.08 + i * 0.07), w * (0.4 - 0.08 * (i % 3)), w * 0.018); col('#adb5bd'); cr.fill()
            cr.restore()
        elif k == 'passport':
            stp = R.clamp(kfv('stamp', 0.0)); w = L; hh = w * 0.68; cr.translate(x, y)
            R.round_rect(cr, -w / 2 - w * 0.02, -hh / 2 - w * 0.02, w + w * 0.04, hh + w * 0.04, w * 0.04); col('#7b2d26'); cr.fill_preserve(); ink(lw * 1.2)
            for sgn in (-1, 1): R.round_rect(cr, (0 if sgn > 0 else -w / 2), -hh / 2, w / 2, hh, w * 0.02); col('#f1e3c6' if sgn < 0 else '#efe0bf'); cr.fill_preserve(); ink(lw * 0.8)
            cr.rectangle(-w * 0.44, -hh * 0.35, w * 0.17, hh * 0.38); col('#ced4da'); cr.fill_preserve(); ink(lw * 0.6)
            cr.arc(-w * 0.355, -hh * 0.22, w * 0.045, 0, 2 * math.pi); col('#6c757d'); cr.fill(); cr.arc(-w * 0.355, -hh * 0.02, w * 0.075, math.pi, 2 * math.pi); cr.fill()
            for i in range(5): cr.rectangle(-w * 0.22, -hh * 0.32 + i * hh * 0.1, w * (0.17 - 0.03 * (i % 2)), hh * 0.03); col('#868e96'); cr.fill()
            for i in range(6): cr.rectangle(w * 0.06, -hh * 0.35 + i * hh * 0.11, w * (0.36 - 0.06 * (i % 3)), hh * 0.03); col('#adb5bd'); cr.fill()
            cr.select_font_face('Georgia', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(w * 0.055); tx = it.get('text', 'REISEPASS'); e = cr.text_extents(tx); cr.move_to(-w / 4 - e.width / 2 - e.x_bearing, hh * 0.36); col('#495057'); cr.show_text(tx)
            if stp > 0.01:
                sc_ = 1 + 2.0 * (1 - min(1, stp * 1.4)); a = min(1, stp * 1.6)
                cr.save(); cr.translate(w * 0.25, hh * 0.05); cr.rotate(-0.18); cr.scale(sc_, sc_)
                cr.select_font_face('Georgia', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(w * 0.42); e = cr.text_extents('J'); cr.move_to(-e.width / 2 - e.x_bearing, e.height / 2); cr.set_source_rgba(0.78, 0.07, 0.1, 0.9 * a); cr.show_text('J')
                cr.arc(0, 0, w * 0.2, 0, 2 * math.pi); cr.set_source_rgba(0.78, 0.07, 0.1, 0.8 * a); cr.set_line_width(w * 0.018); cr.stroke(); cr.restore()
        cr.restore()
