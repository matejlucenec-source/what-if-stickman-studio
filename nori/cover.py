#!/usr/bin/env python3
"""Vertical cover (1080x1920) for a Short on Instagram / TikTok, and the Short with that cover as its last 0.6 s frame.

    python3 cover.py --l1 "YOUR CAT" --l2 "HEARS THIS" --tag "...you can't" --emoji "🐭,🎶" --bg "#2b1d6e" --shirt "#1fd5ff" --accent "#ffbe0b" --out cover.png [--short short.mp4] [--items items.json] [--nohost]
Everything important sits inside the centre 3:4 crop (y 240-1680) that the Instagram grid shows.
With --short it also writes <short>_cover.mp4 (pick the last frame as the cover where the app cannot upload an image).
"""
import os, sys, subprocess, cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R
def arg(n, d=None):
    a = sys.argv; return a[a.index(n) + 1] if n in a else d

def main():
    W, H = 1080, 1920; out = arg('--out', 'cover.png'); emo = [e for e in arg('--emoji', '❓').split(',') if e]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    # style v2 (owner, 2026-12-02): dark saturated background + vignette, glow behind ONE huge object, Nori as a big face, red arrow
    bg, glow = arg('--bg', '#2b1d6e'), arg('--glow', '#ffbe0b')
    g = cairo.RadialGradient(W * 0.5, H * 0.5, 40, W * 0.5, H * 0.5, H * 0.75)
    g.add_color_stop_rgba(0, *R.mix(bg, 1.6)); g.add_color_stop_rgba(0.5, *R.mix(bg, 1.0)); g.add_color_stop_rgba(1, *R.mix(bg, 0.3))
    cr.set_source(g); cr.paint()
    gx, gy = W * 0.55, H * 0.5
    gl = cairo.RadialGradient(gx, gy, 10, gx, gy, 520); gl.add_color_stop_rgba(0, *R.hexc(glow, 0.95)); gl.add_color_stop_rgba(0.45, *R.hexc(glow, 0.35)); gl.add_color_stop_rgba(1, *R.hexc(glow, 0.0))
    cr.set_source(gl); cr.paint()
    import thumb as TB0
    if arg('--items'): TB0.draw_items(cr, W, H, arg('--items'), float(arg('--t', '1.5')))
    for k, e in (enumerate(emo[:2]) if not arg('--items') else []):
        sz = 640 if k == 0 else 300; x, y = (gx, gy) if k == 0 else (W * 0.8, H * 0.63)
        R.blit_center(cr, R.emoji_surface(e, sz), x, y, sz, __import__("math").radians(-6 if k == 0 else 12), key=('c2', e, sz), border_frac=0.05)
    import thumb as TB
    if '--nohost' not in sys.argv:   # Príbehobox covers show the situation itself, no host (owner, 2026-12-05)
        R.draw_mascot(cr, W * 0.24, H * 0.79, 200, {'shirt': arg('--shirt', '#1fd5ff'), 'hair': '#2b1a12'}, 0.3, 0.0, arg('--expr', 'wow'), 'up', 1.0)
        TB.arrow(cr, W * 0.44, H * 0.8, W * 0.56, H * 0.68, 34)
    y = 470
    for txt, col in ((arg('--l1', ''), '#ffffff'), (arg('--l2', ''), arg('--accent', '#ffbe0b'))):
        if not txt: continue
        R.set_font(cr, 10); size = 190; cr.set_font_size(size)
        while cr.text_extents(txt).x_advance > W * 0.9: size -= 4; cr.set_font_size(size)
        x = (W - cr.text_extents(txt).x_advance) / 2
        cr.move_to(x + 9, y + 12); cr.text_path(txt); cr.set_source_rgba(0, 0, 0, 0.55); cr.fill()
        cr.move_to(x, y); cr.text_path(txt); cr.set_source_rgba(*R.INK, 1); cr.set_line_width(size * 0.24); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(*R.hexc(col)); cr.fill(); y += size * 1.05
    if arg('--tag'): R.draw_text(cr, arg('--tag'), W * 0.5, H * 0.3, 60, '#1b1712', box='#ffffff')
    s.write_to_png(out); print(out)
    if arg('--short'):
        src = arg('--short'); clip = out + '.clip.mp4'; dst = src[:-4] + '_cover.mp4'
        run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
        run('-loop', '1', '-t', '0.6', '-i', out, '-f', 'lavfi', '-t', '0.6', '-i', 'anullsrc=r=48000:cl=stereo', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-shortest', clip)
        run('-i', src, '-i', clip, '-filter_complex', '[0:v]setsar=1,fps=30[v0];[1:v]setsar=1,fps=30[v1];[0:a]aformat=sample_rates=48000:channel_layouts=stereo[a0];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]',
            '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', dst)
        os.remove(clip); print(dst)

if __name__ == '__main__':
    main()
