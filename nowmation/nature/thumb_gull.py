"""Composed thumbnail (not a frame): the gull towers over the worm, the mole below looks up. python3 thumb_gull.py out.jpg"""
import sys, math
from nature import *
W, H = 1920, 1080
def arrow(c, x0, y0, x1, y1, w):
    a = math.atan2(y1 - y0, x1 - x0); L_ = math.hypot(x1 - x0, y1 - y0)
    for col, g in (((1, 1, 1), 14), ('#e3221c', 0)):
        c.save(); c.translate(x0, y0); c.rotate(a); c.set_line_join(cairo.LINE_JOIN_ROUND); c.move_to(0, -w * .5); c.curve_to(L_ * .3, -w * 1.1, L_ * .5, -w * .9, L_ - w * 1.7, -w * .5); c.line_to(L_ - w * 1.9, -w * 1.5); c.line_to(L_, 0); c.line_to(L_ - w * 1.9, w * 1.4); c.line_to(L_ - w * 1.7, w * .5); c.curve_to(L_ * .5, w * .2, L_ * .3, 0, 0, w * .5); c.close_path(); rgb(c, col); c.fill_preserve(); c.set_line_width(max(1, g)); c.stroke(); c.restore()
def main(out):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); grad(c, 0, 640, [(0, '#1b6fc4', 1), (.55, '#7cc8f0', 1), (1, '#9fdcf5', 1)]); c.paint()
    g = cairo.RadialGradient(1330, 330, 30, 1330, 330, 900); g.add_color_stop_rgba(0, 1, 1, .8, .3); g.add_color_stop_rgba(1, 1, 1, .8, 0); c.set_source(g); c.paint()
    r = random.Random(4)
    for col, y, k in (('#6fb07a', 600, 1), ('#3f8a56', 640, .8)):
        rgb(c, col); [(ell(c, i * 95 + r.uniform(-20, 20), y, 90 * k, 110 * k * r.uniform(.7, 1.1)), c.fill()) for i in range(22)]
    c.rectangle(0, 610, W, 200); grad(c, 610, 760, [(0, '#8fce4f', 1), (1, '#4d9a2c', 1)]); c.fill()
    c.rectangle(0, 742, W, 400); grad(c, 742, 1080, [(0, '#9a5c33', 1), (1, '#4c2a18', 1)]); c.fill()
    for i in range(40): x, y = r.uniform(0, W), r.uniform(780, 1080); ell(c, x, y, r.uniform(6, 22), r.uniform(5, 14)); rgb(c, '#b39272', .6); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((330, '#3b1f12'), (290, '#150a07'), (230, '#2a170f')): rgb(c, col); c.set_line_width(w); c.move_to(-100, 965); c.curve_to(400, 930, 900, 1000, 2050, 960); c.stroke()
    g = cairo.RadialGradient(640, 960, 10, 640, 960, 460); g.add_color_stop_rgba(0, 1, .72, .35, .6); g.add_color_stop_rgba(1, 1, .6, .3, 0); c.set_source(g); c.rectangle(0, 800, 1300, 300); c.fill()
    c.save(); c.translate(640, 965); c.scale(21, 21); mole(c, [(-24 + i * 4.8, .4 - .28 * i * (i > 3)) for i in range(6)], .3, .1, mouth=0, sniff=0); c.restore()
    ell(c, 520, 921, 26, 28); rgb(c, (1, 1, 1)); c.fill(); ell(c, 528, 912, 14, 15); rgb(c, '#120d0c'); c.fill(); ell(c, 523, 905, 5, 5); rgb(c, (1, 1, 1)); c.fill()
    c.save(); c.translate(1555, 744); c.scale(33.5, 33.5); gull(c, 0, 0, .02, 1, -1, dance=1, peck=.36, look=-.1); c.restore()
    for i in range(170):
        x = i * 11.6; h = r.uniform(46, 105); 
        if 880 < x < 1190: h *= .5
        rgb(c, r.choice(['#2f7a22', '#55a532', '#8fd04a'])); c.move_to(x - 9, 752); c.curve_to(x - 6, 752 - h * .5, x + 4, 752 - h * .8, x + r.uniform(-16, 22), 752 - h); c.curve_to(x + 10, 752 - h * .6, x + 10, 752 - h * .4, x + 9, 752); c.fill()
    c.save(); c.translate(960, 676); c.scale(-15, 15); worm(c, 0, 0, 14, 1.2, -.25, 1.2, 1.7, 1, '#f08d86'); c.restore()
    for ex in (1022, 1068): ell(c, ex, 640 if ex > 1040 else 652, 25, 28); rgb(c, (1, 1, 1)); c.fill_preserve(); rgb(c, '#2a1414'); c.set_line_width(4); c.stroke(); ell(c, ex + 9, (640 if ex > 1040 else 652) - 9, 10, 11); rgb(c, '#120d0c'); c.fill()
    s.flush(); f = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[..., 2::-1].copy(); from collage import blend
    a = text_img(["IT'S"], 215, {}, 3000); b = text_img(['LYING'], 285, {'lying': (255, 221, 0)}, 3000); blend(f, a, 60 + a.shape[1] / 2, 165, 3); blend(f, b, 40 + b.shape[1] / 2, 400, 3)
    Image.fromarray(f).resize((1280, 720), Image.LANCZOS).save(out, quality=94)
if __name__ == '__main__': main(sys.argv[1])
