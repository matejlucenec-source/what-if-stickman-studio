#!/usr/bin/env python3
"""YouTube thumbnail (1280x720), style v2 (owner, 2026-12-02: the old sunburst + small sticker look was not attractive).

    python3 thumb.py --text "PIRATES DID THIS?" --items items.json --expr wow --bg "#0b1d3a" --glow "#ffbe0b" --shirt "#1fd5ff" --out thumb.png
      --items: drawn props (props.py) as the picture, preferred over --emoji (owner, 2026-12-03: drawn, not emoji)
      [--accent "#ffbe0b"] [--arrow 1] [--pose up] [--look 1]
Look: dark, saturated background with a vignette (no sunburst), ONE huge focal object with a coloured glow behind it,
Nori as a big face close-up (head ~70 % of the frame height, body cropped), a red arrow from Nori's side to the object,
2-4 huge words top-left ('|' forces the line break). Text <= 4 words and different from the title. Readable at phone size.
"""
import os, sys, math
import cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R

def arg(n, d=None):
    a = sys.argv; return a[a.index(n) + 1] if n in a else d

def arrow(cr, x0, y0, x1, y1, w, col='#ff1f3d'):
    ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); hl = w * 2.6
    cr.save(); cr.translate(x0, y0); cr.rotate(ang)
    cr.move_to(0, -w / 2); cr.curve_to(L * 0.4, -w * 0.9, L * 0.7, -w * 0.6, L - hl, -w / 2)
    cr.line_to(L - hl, -w * 1.5); cr.line_to(L, 0); cr.line_to(L - hl, w * 1.5); cr.line_to(L - hl, w / 2)
    cr.curve_to(L * 0.7, w * 0.4, L * 0.4, w * 0.6, 0, w / 2); cr.close_path(); cr.restore()
    cr.set_source_rgba(*R.INK, 1); cr.set_line_width(w * 0.45); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*R.hexc(col)); cr.fill()

def draw_items(cr, W, H, src, t=1.5):
    """draw render.py items (drawn props, mascots, ...) onto a still: src is a JSON file path or a JSON string"""
    import json
    items = json.loads(src) if src.strip().startswith('[') else json.load(open(src, encoding='utf8'))
    ctx = {'W': W, 'H': H, 'mascots': {'host': {'shirt': '#1fd5ff', 'hair': '#2b1a12'}}, 'mouth': lambda t: 0.0, 'cur_sent': lambda t: 0, 'accent': lambda it: '#ffbe0b'}
    for it in items:
        it = {'float': False, **it, '_in': -10.0, '_out': 1e9}
        if it.get('kf'): it['_kf'] = {k: [(-10.0, v) for _, v in lst][-1:] for k, lst in it['kf'].items()}
        R.draw_item(cr, it, t, ctx)

def main():
    W, H = 1280, 720
    text, emo = arg('--text', 'WHY?'), [e for e in arg('--emoji', '🧠').split(',') if e]
    bg, acc, out, glow = arg('--bg', '#0b1d3a'), arg('--accent', '#ffbe0b'), arg('--out', 'thumb.png'), arg('--glow', '#ffbe0b')
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    # background: deep colour, lighter toward the object, dark vignette at the edges
    g = cairo.RadialGradient(W * 0.68, H * 0.55, 40, W * 0.68, H * 0.55, W * 0.85)
    g.add_color_stop_rgba(0, *R.mix(bg, 1.6)); g.add_color_stop_rgba(0.55, *R.mix(bg, 1.0)); g.add_color_stop_rgba(1, *R.mix(bg, 0.35))
    cr.set_source(g); cr.paint()
    # glow behind the focal object
    gx, gy = W * 0.7, H * 0.56
    gl = cairo.RadialGradient(gx, gy, 10, gx, gy, 380); gl.add_color_stop_rgba(0, *R.hexc(glow, 0.95)); gl.add_color_stop_rgba(0.45, *R.hexc(glow, 0.35)); gl.add_color_stop_rgba(1, *R.hexc(glow, 0.0))
    cr.set_source(gl); cr.paint()
    # drawn props (props.py / render items) as the focal picture: --items items.json (list of item dicts, x/y/s in frame fractions)
    if arg('--items'):
        draw_items(cr, W, H, arg('--items'), float(arg('--t', '1.5')))
    # focal emoji (only when no drawn items are given), a second one smaller in front of it
    for k, e in (enumerate(emo[:2]) if not arg('--items') else []):
        sz = 470 if k == 0 else 230; x, y = (gx, gy) if k == 0 else (W * 0.9, H * 0.78)
        R.blit_center(cr, R.emoji_surface(e, sz), x, y, sz, math.radians(-6 if k == 0 else 12), key=('t2', e, sz), border_frac=0.05)
    # Nori: big face close-up bottom-left, body cropped by the frame
    R.draw_mascot(cr, W * 0.17, H * 0.7, 235, {'shirt': arg('--shirt', '#1fd5ff'), 'hair': '#2b1a12'}, 0.3, 0.0, arg('--expr', 'wow'), arg('--pose', 'up'), float(arg('--look', '1')))
    if arg('--arrow', '1') != '0':
        arrow(cr, W * 0.36, H * 0.86, W * 0.53, H * 0.7, 30)
    # the words, top-left, huge, two colours
    words = text.upper().split(); lines = [' '.join(words[:2]), ' '.join(words[2:])] if len(words) > 2 else words
    if '|' in text: lines = [x.strip() for x in text.upper().split('|')]   # manual line break: --text "PIRÁTI|ZA TO MÔŽU?"
    lines = [l for l in lines if l]
    R.set_font(cr, 10); size = 170
    for line in lines:
        cr.set_font_size(size)
        while cr.text_extents(line).x_advance > W * 0.56 and size > 60: size -= 4; cr.set_font_size(size)
    y = size * 0.95
    for i, line in enumerate(lines):
        cr.set_font_size(size); x = 40
        cr.move_to(x + 8, y + 10); cr.text_path(line); cr.set_source_rgba(0, 0, 0, 0.55); cr.fill()
        cr.move_to(x, y); cr.text_path(line); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(size * 0.24); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(*R.hexc('#ffffff' if i == 0 else acc)); cr.fill(); y += size * 1.02
    s.write_to_png(out); print(out)

if __name__ == '__main__':
    main()
