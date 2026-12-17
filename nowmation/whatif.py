#!/usr/bin/env python3
"""'Čo sa stane, keď... / What happens if...' Shorts: drawn 2D shots that act out every sentence, voice with exact
word timing, synthesized sound effects, own music. Free (cairo + ffmpeg + Google TTS free tier).
    python3 whatif.py episodes/<slug>.json out [--langs en,sk] [--preview] [--still 1,5,9]
Rules for every episode (owner, 2026-12-16): RULES_VIDEO.md."""
import argparse, json, math, os, random, re, subprocess
import numpy as np
import cairocffi as cairo
import whatif2d as P
import brand as B
import engine as E
from music import music, SR

W, H, FPS = 1080, 1920, 30
INK = P.INK
BRAND = 'story'


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def outback(x): x = min(1, max(0, x)) - 1; return 1 + 2.4 * x ** 3 + 1.4 * x ** 2
def lerp(a, b, t): return a + (b - a) * t


def font(cr, size): cr.select_font_face('Montserrat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)


def outlined(cr, text, x, y, size, col=(1, 1, 1, 1), lw=16, anchor='c', a=1.0):
    font(cr, size); e = cr.text_extents(text)
    xx = x - e[4] / 2 - e[0] if anchor == 'c' else x
    cr.move_to(xx, y); cr.text_path(text); cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(lw); cr.set_line_join(1); cr.stroke_preserve()
    cr.set_source_rgba(col[0], col[1], col[2], a * (col[3] if len(col) > 3 else 1)); cr.fill()
    return e


# ------------------------------------------------------------------ sound effects (synthesized, own)
def sfx(name, sr=SR):
    t = lambda d: np.arange(int(d * sr)) / sr
    rng = np.random.default_rng(len(name))
    if name == 'whoosh':
        x = t(0.45); n = rng.standard_normal(len(x)); env = np.sin(np.pi * x / x[-1]) ** 2
        k = np.exp(-((np.fft.rfftfreq(len(n), 1 / sr) - 900) / 700) ** 2); n = np.fft.irfft(np.fft.rfft(n) * k, len(n))
        return (n / (np.abs(n).max() + 1e-9) * env * 0.35).astype(np.float32)
    if name == 'pop':
        x = t(0.12); return (np.sin(2 * np.pi * (500 + 900 * x / x[-1]) * x) * np.exp(-x * 40) * 0.35).astype(np.float32)
    if name == 'ding':
        x = t(1.2); return ((np.sin(2 * np.pi * 1320 * x) + .5 * np.sin(2 * np.pi * 2640 * x)) * np.exp(-x * 4) * 0.22).astype(np.float32)
    if name == 'thud':
        x = t(0.5); return (np.sin(2 * np.pi * (90 - 40 * x) * x) * np.exp(-x * 9) * 0.6).astype(np.float32)
    if name == 'heart':
        x = t(0.9); b = lambda o: np.sin(2 * np.pi * 55 * (x - o)) * np.exp(-np.clip(x - o, 0, None) * 18) * (x >= o)
        return ((b(0) + .7 * b(.28)) * 0.55).astype(np.float32)
    if name == 'tick':
        x = t(0.05); return (rng.standard_normal(len(x)) * np.exp(-x * 120) * 0.25).astype(np.float32)
    if name == 'buzz':
        x = t(0.5); return (np.sign(np.sin(2 * np.pi * 110 * x)) * np.exp(-x * 5) * 0.12).astype(np.float32)
    if name == 'rumble':
        x = t(2.0); n = rng.standard_normal(len(x)); n = np.convolve(n, np.ones(400) / 400, 'same')
        return (n / (np.abs(n).max() + 1e-9) * 0.25 * np.sin(np.pi * x / x[-1])).astype(np.float32)
    return np.zeros(1, np.float32)


# ------------------------------------------------------------------ drawn props
def car_top(cr, x, y, s=1.0, col='#d33a2c'):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    P.rrect(cr, -55, -100, 110, 200, 30); P.fill_stroke(cr, P.hexc(col), 5)
    P.rrect(cr, -42, -60, 84, 42, 10); P.fill_stroke(cr, P.hexc('#9fd4ff'), 4)
    P.rrect(cr, -42, 40, 84, 30, 8); P.fill_stroke(cr, P.hexc('#9fd4ff'), 4)
    for sx in (-1, 1):
        cr.arc(sx * 34, -104, 9, 0, 2 * math.pi); cr.set_source_rgba(1, .95, .6, 1); cr.fill()
    cr.restore()


def headlight_beams(cr, x, y, s, a):
    for sx in (-1, 1):
        g = cairo.LinearGradient(x, y, x, y - 520 * s); g.add_color_stop_rgba(0, 1, .95, .6, .45 * a); g.add_color_stop_rgba(1, 1, .95, .6, 0)
        P.poly(cr, [(x + sx * 34 * s, y), (x + sx * 34 * s - 90 * s, y - 520 * s), (x + sx * 34 * s + 90 * s, y - 520 * s)]); cr.set_source(g); cr.fill()


def speedometer(cr, x, y, r, val, vmax=200, label='km/h'):
    cr.arc(x, y, r, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#1b1f2b'), 8)
    for i in range(11):
        a = math.pi * (0.75 + 1.5 * i / 10); cr.set_line_width(6); cr.set_source_rgba(1, 1, 1, .9)
        cr.move_to(x + math.cos(a) * r * .78, y + math.sin(a) * r * .78); cr.line_to(x + math.cos(a) * r * .92, y + math.sin(a) * r * .92); cr.stroke()
    a = math.pi * (0.75 + 1.5 * min(1, val / vmax)); cr.set_line_width(12); cr.set_source_rgba(*P.hexc('#ff3b30'))
    cr.move_to(x, y); cr.line_to(x + math.cos(a) * r * .8, y + math.sin(a) * r * .8); cr.stroke()
    cr.arc(x, y, r * .1, 0, 2 * math.pi); cr.fill()
    outlined(cr, f'{int(val)}', x, y + r * .55, r * .38, lw=8); outlined(cr, label, x, y + r * .8, r * .15, lw=5)


def football_field(cr, x, y, w, h, fill=1.0):
    P.rrect(cr, x, y, w, h, 12); P.fill_stroke(cr, P.hexc('#3fa34d'), 6)
    cr.set_source_rgba(1, 1, 1, .85); cr.set_line_width(5)
    cr.rectangle(x + 14, y + 14, w - 28, h - 28); cr.stroke(); cr.move_to(x + 14, y + h / 2); cr.line_to(x + w - 14, y + h / 2); cr.stroke()
    cr.arc(x + w / 2, y + h / 2, w * .16, 0, 2 * math.pi); cr.stroke()


def beer(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    P.rrect(cr, -60, -90, 120, 180, 16); P.fill_stroke(cr, P.hexc('#f4b21c'), 6)
    cr.arc(-30, -95, 30, 0, 2 * math.pi); cr.arc(10, -105, 34, 0, 2 * math.pi); cr.arc(45, -92, 26, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, 1); cr.fill()
    cr.set_line_width(14); cr.set_source_rgb(*INK); cr.arc(70, 0, 40, -math.pi / 2, math.pi / 2); cr.stroke()
    cr.restore()


def clock(cr, x, y, r, frac, label='24 h'):
    cr.arc(x, y, r, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#ffffff'), 8)
    cr.move_to(x, y); cr.arc(x, y, r * .86, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); cr.close_path()
    cr.set_source_rgba(*P.hexc('#ff6b4a', .55)); cr.fill()
    cr.set_line_width(10); cr.set_source_rgb(*INK); a = -math.pi / 2 + 2 * math.pi * frac
    cr.move_to(x, y); cr.line_to(x + math.cos(a) * r * .7, y + math.sin(a) * r * .7); cr.stroke()
    outlined(cr, label, x, y + r + 90, 80, lw=12)


def big_x(cr, x, y, s, a=1.0):
    cr.set_source_rgba(*P.hexc('#ff3b30', a)); cr.set_line_width(34 * s); cr.set_line_cap(1)
    cr.move_to(x - 90 * s, y - 90 * s); cr.line_to(x + 90 * s, y + 90 * s); cr.move_to(x + 90 * s, y - 90 * s); cr.line_to(x - 90 * s, y + 90 * s); cr.stroke()


def check(cr, x, y, s, a=1.0):
    cr.arc(x, y, 110 * s, 0, 2 * math.pi); cr.set_source_rgba(*P.hexc('#2ecc71', a)); cr.fill()
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(30 * s); cr.set_line_cap(1); cr.set_line_join(1)
    cr.move_to(x - 50 * s, y); cr.line_to(x - 12 * s, y + 40 * s); cr.line_to(x + 55 * s, y - 40 * s); cr.stroke()


def zzz(cr, x, y, t, a=1.0):
    for i in range(3):
        k = (t * .8 + i / 3) % 1
        outlined(cr, 'Z', x + 70 * k + i * 10, y - 200 * k, 70 + 40 * k, lw=10, a=a * math.sin(math.pi * k))


def car_interior(cr, t, lid=0.0, face='neutral', drift=0.0, night=True, window_open=False, sweat=False, look=0):
    """camera on the dashboard looking at the driver; the road runs away behind the car (rear window)"""
    cr.save(); cr.translate(drift * 60 * math.sin(t * 1.7), 0)
    P.highway_night(cr) if night else None
    if night:   # the road keeps rushing away behind the car + lights of other cars
        for i in range(7):
            u = ((t * 1.6 + i / 7) % 1); y = 880 + (H - 880) * u ** 2; w_ = 4 + 30 * u ** 2; h_ = 20 + 160 * u ** 2
            P.poly(cr, [(W / 2 - w_, y), (W / 2 + w_, y), (W / 2 + w_ * 1.1, y + h_), (W / 2 - w_ * 1.1, y + h_)]); cr.set_source_rgba(1, .85, .3, .95); cr.fill()
        for i in range(2):
            u = ((t * .45 + i * .5) % 1); x = W / 2 + 40 + 420 * u ** 1.5; y = 905 + 250 * u ** 1.5; r = 4 + 18 * u
            for dx in (-r * 1.6, r * 1.6):
                g = cairo.RadialGradient(x + dx, y, 0, x + dx, y, r * 3); g.add_color_stop_rgba(0, 1, 1, .85, .9); g.add_color_stop_rgba(1, 1, 1, .85, 0)
                cr.set_source(g); cr.arc(x + dx, y, r * 3, 0, 2 * math.pi); cr.fill()
    # roof, pillars, rear window frame
    cr.set_source_rgba(*P.hexc('#202228')); cr.rectangle(-200, 0, W + 400, 330); cr.fill()
    P.poly(cr, [(-200, 330), (170, 330), (40, 1300), (-200, 1300)]); cr.set_source_rgba(*P.hexc('#2a2d35')); cr.fill()
    P.poly(cr, [(W + 200, 330), (W - 170, 330), (W - 40, 1300), (W + 200, 1300)]); cr.fill()
    cr.set_line_width(8); cr.set_source_rgb(*INK); P.rrect(cr, 170, 330, W - 340, 600, 40); cr.stroke()
    if window_open:
        for i in range(6):
            y = 520 + i * 90; k = (t * 2.2 + i * .37) % 1
            cr.set_source_rgba(1, 1, 1, .7 * math.sin(math.pi * k)); cr.set_line_width(7); cr.set_line_cap(1)
            cr.move_to(60 + 500 * k, y); cr.curve_to(160 + 500 * k, y - 30, 220 + 500 * k, y + 30, 300 + 500 * k, y); cr.stroke()
    # seat + driver
    P.seat(cr, W / 2, 2050, 2.0, col='#3c3f4a')
    P.person(cr, W / 2, 1640, 1.9, face=face, hair='cap', hair_col='#d33a2c', top='#5c6b3a', sitting=True, legs=False,
             lid=lid, breath=math.sin(t * 2.4), sweat=sweat, look=look)
    # steering wheel in front (dashboard view)
    cx, cy = W / 2, 1880
    cr.set_line_width(46); cr.set_source_rgba(*P.hexc('#55565f')); cr.arc(cx, cy, 300, math.pi * 1.05, math.pi * 1.95); cr.stroke()
    cr.set_line_width(6); cr.set_source_rgb(*INK); cr.arc(cx, cy, 324, math.pi * 1.05, math.pi * 1.95); cr.stroke(); cr.arc(cx, cy, 276, math.pi * 1.05, math.pi * 1.95); cr.stroke()
    # dashboard glow on the face
    g = cairo.RadialGradient(W / 2, 1900, 50, W / 2, 1900, 900); g.add_color_stop_rgba(0, .3, .6, 1, .18); g.add_color_stop_rgba(1, .3, .6, 1, 0)
    cr.set_source(g); cr.paint()
    cr.restore()


def road_top(cr, t, dur, p, lang='sk'):
    """top-down highway: the car drives up, a ruler counts the metres it covers with the eyes closed"""
    meters = p.get('meters_' + lang, p.get('meters', 144)); unit = p.get('unit_' + lang, 'm'); cam = ease(t / max(.1, dur * .85))
    cr.set_source_rgba(*P.hexc('#2f5d3a')); cr.paint()
    for i in range(40):  # trees / grass texture
        x = (i * 263) % W; y = ((i * 517) + cam * 900) % (H + 200) - 100
        if 300 < x < 780: continue
        cr.arc(x, y, 34 + i % 3 * 8, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#3f7f45'), 4)
    cr.rectangle(300, 0, 480, H); cr.set_source_rgba(*P.hexc('#3a3f4c')); cr.fill()
    cr.set_source_rgba(1, 1, 1, .9)
    for i in range(14):
        y = ((i * 170) + cam * 2600) % (H + 170) - 170
        cr.rectangle(536, y, 10, 90); cr.fill()
    cr.rectangle(318, 0, 8, H); cr.rectangle(754, 0, 8, H); cr.fill()
    # start line + car
    y0 = 1500 + cam * 1100; car_y = 1500
    cr.set_source_rgba(1, .85, .2, .9); cr.rectangle(300, y0, 480, 10); cr.fill()
    cr.set_source_rgba(1, .85, .2, .25); cr.rectangle(300, car_y, 480, y0 - car_y); cr.fill()
    headlight_beams(cr, 660, car_y - 100, 1.1, 1)
    car_top(cr, 660, car_y, 1.2)
    # closed-eye badge above the car
    cr.arc(660, car_y - 260, 64, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#ffffff'), 6)
    cr.set_line_width(8); cr.set_source_rgb(*INK); cr.arc(660, car_y - 268, 30, .15 * math.pi, .85 * math.pi); cr.stroke()
    # ruler counter
    m = int(meters * cam)
    P.rrect(cr, 60, 700, 220, 150, 26); P.fill_stroke(cr, P.hexc('#111522', .85), 5)
    outlined(cr, f'{m} {unit}', 170, 800, 70, col=P.hexc('#ffd23f'), lw=8)
    outlined(cr, f'{t:.1f} s' if t < 4 else '4.0 s', 170, 920, 54, lw=8)


def stat_card(cr, t, p, lang):
    """big number that counts up + one drawn picture under it"""
    bg = p.get('bg', '#14213d'); cr.set_source_rgba(*P.hexc(bg)); cr.paint()
    g = cairo.RadialGradient(W / 2, 820, 50, W / 2, 820, 900); g.add_color_stop_rgba(0, 1, 1, 1, .14); g.add_color_stop_rgba(1, 0, 0, 0, .0)
    cr.set_source(g); cr.paint()
    kind = p.get('pic'); k = outback(t / .5)
    cr.save(); cr.translate(W / 2, 900); cr.scale(max(.01, k), max(.01, k)); cr.translate(-W / 2, -980)
    if kind == 'speedo': speedometer(cr, W / 2, 1000, 300, p.get('value_to_' + lang, p.get('value_to', 130)) * ease(t / 1.2), label=p.get('unit_' + lang, 'km/h'), vmax=p.get('vmax_' + lang, 200))
    elif kind == 'field':
        football_field(cr, 140, 760, 800, 470)
        car_top(cr, 140 + 800 * ease(t / 1.4), 1240, .55)
    elif kind == 'beer': beer(cr, W / 2 + 200, 1030, 1.4); clock(cr, W / 2 - 200, 1000, 150, ease(t / 1.2), '')
    if kind == 'beer': outlined(cr, '24 h', W / 2 - 200, 820, 70, lw=10)
    elif kind == 'eye':
        P.person(cr, W / 2, 1560, 2.2, face='neutral', legs=False, sitting=True, lid=0, top='#5c6b3a', hair='cap', hair_col='#d33a2c',
                 breath=math.sin(t * 2.4))
        bulb_on = (t % 0.4) < 0.2 if t < 1.2 else False
        if bulb_on:
            g = cairo.RadialGradient(W / 2, 330, 20, W / 2, 330, 260); g.add_color_stop_rgba(0, 1, .95, .5, .6); g.add_color_stop_rgba(1, 1, .95, .5, 0)
            cr.set_source(g); cr.paint()
        cr.arc(W / 2, 330, 95, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#ffe66b' if bulb_on else '#555a66'), 7)
        P.rrect(cr, W / 2 - 42, 415, 84, 70, 10); P.fill_stroke(cr, P.hexc('#9aa0ad'), 6)
        if not bulb_on:
            outlined(cr, 'OFF', W / 2, 355, 60, col=P.hexc('#ff3b30'), lw=8)
    cr.restore()
    num = p.get(lang, p.get('num', ''))
    if num:
        m = re.match(r'([^\d]*)([\d.,]+)(.*)', num)
        if m and p.get('count', True):
            raw = m.group(2).replace(',', '.'); v = float(raw); dec = len(raw.split('.')[1]) if '.' in raw else 0
            shown = f'{v * ease(t / 1.0):.{dec}f}'
            if ',' in m.group(2): shown = shown.replace('.', ',')
            num = m.group(1) + shown + m.group(3)
        outlined(cr, num, W / 2, 520, 190, col=P.hexc('#ffd23f'), lw=22, a=ease(t / .3))
    sub = p.get('sub_' + lang)
    if sub: outlined(cr, sub, W / 2, 640, 62, lw=12, a=ease((t - .3) / .3))


def parked(cr, t, p):
    """rest stop at night: car parked, driver asleep, 20 min timer, green check"""
    P.highway_night(cr)
    cr.set_source_rgba(*P.hexc('#2b2f3a')); cr.rectangle(0, 1180, W, 740); cr.fill()
    # side-view car
    cr.save(); cr.translate(W / 2, 1300)
    P.rrect(cr, -330, -120, 660, 150, 50); P.fill_stroke(cr, P.hexc('#d33a2c'), 7)
    P.poly(cr, [(-210, -120), (-130, -250), (170, -250), (250, -120)]); P.fill_stroke(cr, P.hexc('#d33a2c'), 7)
    P.poly(cr, [(-185, -125), (-118, -232), (20, -232), (20, -125)]); P.fill_stroke(cr, P.hexc('#9fd4ff'), 5)
    P.poly(cr, [(40, -125), (40, -232), (160, -232), (225, -125)]); P.fill_stroke(cr, P.hexc('#9fd4ff'), 5)
    for sx in (-200, 200): cr.arc(sx, 40, 70, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#1b1b1f'), 7); cr.arc(sx, 40, 30, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#9aa0ad'), 5)
    cr.restore()
    cr.save(); cr.translate(W / 2 - 60, 1180); cr.scale(.55, .55)
    P.person(cr, 0, 0, 1, face='sleep', hair='cap', hair_col='#d33a2c', top='#5c6b3a', sitting=True, legs=False, lid=1, breath=math.sin(t * 2))
    cr.restore()
    zzz(cr, W / 2 + 40, 960, t)
    clock(cr, 230, 560, 110, ease(t / 2.0), p.get('clock', '20 min'))
    if t > .8: check(cr, 840, 560, outback((t - .8) / .4))


def note(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.save(); cr.translate(0, 0); cr.scale(1.3, 1); cr.arc(0, 0, 20, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, .82, .25, a); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(5); cr.stroke()
    cr.rectangle(20, -90, 9, 90); cr.set_source_rgba(0, 0, 0, a); cr.fill()
    cr.move_to(29, -90); cr.curve_to(60, -70, 55, -40, 45, -30); cr.set_line_width(9); cr.stroke()
    cr.restore()


def window_radio(cr, t, p):
    car_interior(cr, t, lid=.65, face='sleep', window_open=True)
    for i in range(4):
        k = (t * .9 + i / 4) % 1
        note(cr, 860 - 70 * i, 900 - 380 * k, 1.0, math.sin(math.pi * k))
    if t > .9: big_x(cr, W / 2, 760, outback((t - .9) / .35) * 1.6)


SHOTS = {}
def shot(cr, sh, lt, dur, lang):
    k = sh.get('kind')
    if k == 'drive':
        lids = sh.get('lid', [0, 0]); span = sh.get('lid_secs', dur * .8); u = min(1, lt / max(.1, span)) * (len(lids) - 1)
        i0 = int(min(len(lids) - 2, u)) if len(lids) > 1 else 0; lid = lerp(lids[i0], lids[min(len(lids) - 1, i0 + 1)], ease(u - i0)) if len(lids) > 1 else lids[0]
        car_interior(cr, lt, lid=lid, face=sh.get('face', 'neutral'), drift=sh.get('drift', 0), sweat=sh.get('sweat', False), look=sh.get('look', 0))
        if sh.get('speedo'): speedometer(cr, 220, 1080, 150, sh['speedo'] * ease(lt / .8))
    elif k == 'road_top': road_top(cr, lt, dur, sh, lang)
    elif k == 'stat': stat_card(cr, lt, sh, lang)
    elif k == 'parked': parked(cr, lt, sh)
    elif k == 'window_radio': window_radio(cr, lt, sh)


# ------------------------------------------------------------------ captions + hook
def caption(cr, word, emph, a, y=1400):
    if a <= 0.01: return
    w = word.strip('*'); font(cr, 104); e = cr.text_extents(w)
    s = min(1, W * .86 / max(1, e[4])); pop = 1 + .12 * (1 - a)
    cr.save(); cr.translate(W / 2, y); cr.scale(s * pop, s * pop)
    if emph:
        cr.save(); cr.rotate(-.03); P.rrect(cr, -e[4] / 2 - 26, -84, e[4] + 52, 116, 18); cr.set_source_rgba(*B.YELLOW, a); cr.fill(); cr.restore()
        cr.move_to(-e[4] / 2 - e[0], 0); cr.set_source_rgba(.05, .05, .08, a); cr.show_text(w)
    else:
        cr.move_to(-e[4] / 2 - e[0], 0); cr.text_path(w); cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(18); cr.set_line_join(1); cr.stroke_preserve()
        cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.restore()


def hook_text(cr, lines, t, dur):
    a = ease(t / .12) * (1 - ease((t - dur) / .3))
    if a <= 0: return
    for i, ln in enumerate(lines):
        k = outback((t - .08 * i) / .3)
        cr.save(); cr.translate(W / 2, 330 + i * 125); cr.scale(max(.01, k), max(.01, k)); cr.translate(-W / 2, -(330 + i * 125))
        outlined(cr, ln, W / 2, 330 + i * 125, 112, col=(B.YELLOW + (1,)) if i else (1, 1, 1, 1), lw=20, a=a)
        cr.restore()


# ------------------------------------------------------------------ build
def render(ep, lang, out_dir, preview=False, stills=None):
    slug = ep['slug']; beats = ep['beats']; seed = sum(map(ord, slug))
    tmp = os.path.join(out_dir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    starts, pcms, words, t = [], [], [], 0.15
    for i, b in enumerate(beats):
        text = b['text'][lang]
        pcm, wb = E.voice(text, lang, os.path.join(tmp, f'v{i}.mp3'), preview)
        starts.append(t); pcms.append(pcm)
        words += [(t + s_, t + e_, w) for s_, e_, w in wb]
        t += (len(pcm) / SR if not preview else (wb[-1][1] if wb else 1)) + 0.12 * E.PAUSE + b.get('hold', 0)
    ends = starts[1:] + [t]
    epcm, ewb = E.voice(ep['ending'][lang], lang, os.path.join(tmp, 'vend.mp3'), preview)
    end_start = t + .2; edur = len(epcm) / SR if not preview else (ewb[-1][1] if ewb else 2)
    cpcm, _ = E.voice(B.CTA[BRAND][lang], lang, os.path.join(tmp, 'vcta.mp3'), preview)
    cta_start = end_start + edur + .3; total = cta_start + (len(cpcm) / SR if not preview else 2.2) + .8
    print(f'{lang}: {len(beats)} beats, {total:.1f}s, {len(words)} words', flush=True)
    emph = set(re.sub(r'\W', '', w).lower() for b in beats for x in b.get('emph', []) for w in x.split())
    # audio: voice + music (ducked) + sound effects
    n = int(total * SR) + SR; vt = np.zeros(n, np.float32)
    for st, pcm in zip(starts + [end_start, cta_start], pcms + [epcm, cpcm]):
        a = int(st * SR); vt[a:a + len(pcm)] += pcm[:max(0, n - a)]
    fx = np.zeros(n, np.float32)
    def add(name, at, g=1.0):
        s_ = sfx(name); a = int(max(0, at) * SR); fx[a:a + len(s_)] += g * s_[:max(0, n - a)]
    add('thud', 0.0, 1.0)
    for i, b in enumerate(beats):
        if i: add('whoosh', starts[i] - .18, .9)
        for name in b.get('sfx', []): add(name, starts[i] + .25)
    add('whoosh', ends[-1] - .1)
    env = np.convolve(np.abs(vt), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total + 1, ep.get('mood', 'tension'), seed)[:n]; mus = np.pad(mus, (0, n - len(mus)))
    mix = (vt + mus * (0.26 - 0.18 * env) + fx * 0.8)[:int(total * SR)]
    wav = os.path.join(tmp, 'mix.f32'); mix.astype(np.float32).tofile(wav)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    hook = ep['hook'][lang]; hook_dur = ends[0] - .1

    def frame(t):
        s = next((i for i, e in enumerate(ends) if t < e), len(beats) - 1); b = beats[s]; lt = t - starts[s]; dur = ends[s] - starts[s]
        cr.save()
        z = 1.0 + .05 * ease(lt / max(.1, dur)) + (.04 * math.exp(-lt * 6) if s else 0)   # slow push-in + punch at the cut
        sh = .0 if not b['shot'].get('shake') else 6 * math.sin(t * 40) * math.exp(-lt * 2)
        cr.translate(W / 2 + sh, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2)
        shot(cr, b['shot'], lt, dur, lang)
        cr.restore()
        if s and lt < .1: cr.set_source_rgba(1, 1, 1, .5 * (1 - lt / .1)); cr.paint()   # flash at every cut
        if s == 0: hook_text(cr, hook, t, hook_dur)
        elif t < ends[-1]:
            if not hasattr(frame, 'phs'): frame.phs = E.phrases(words)   # stable phrases, no jumping words
            cur = [p for p in frame.phs if p[0] <= t]
            if cur:
                cy_ = b['shot'].get('cap_y', 780 if b['shot'].get('kind') in ('drive', 'window_radio') else 1400)
                E.phrase_caption(cr, words, cur[-1], t, emph, y=cy_)
        if t < ends[-1]: B.tag(cr, B.BRANDS[BRAND][lang], B.BRANDS[BRAND]['accent'], .9)
        if t >= ends[-1] - .05:
            B.end_card(cr, ep['ending'][lang], BRAND, lang, t - ends[-1], ease((t - ends[-1] + .1) / .4), cta_start - ends[-1] + .5)
        cr.rectangle(0, H - 10, W * t / total, 10); cr.set_source_rgba(1, 1, 1, .35); cr.fill()
        surf.flush()

    if stills:
        for i, ts in enumerate(stills):
            cr.set_source_rgb(0, 0, 0); cr.paint(); frame(min(ts, total - .05)); surf.write_to_png(os.path.join(out_dir, f'{slug}_{lang}_still{i}.png'))
        return None, total
    mp4 = os.path.join(out_dir, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                           '-ar', '48000', '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        cr.set_source_rgb(0, 0, 0); cr.paint(); frame(fi / FPS); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg failed')
    thumb(ep, lang, os.path.join(out_dir, f'{slug}_{lang}_thumb.jpg'))
    open(os.path.join(out_dir, f'{slug}_{lang}_thumbtext.txt'), 'w', encoding='utf-8').write(ep['thumb_text'][lang])   # hand-written words for the AI thumbnail
    return mp4, total


def thumb(ep, lang, path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    th = ep.get('thumb_shot', ep['beats'][0]['shot'])
    cr.save(); cr.translate(W / 2, H / 2); cr.scale(1.08, 1.08); cr.translate(-W / 2, -H / 2); shot(cr, th, 2.5, 3, lang); cr.restore()
    B.thumb_overlay(cr, ep['thumb_text'][lang], BRAND, lang, (W * .5, H * .62))
    png = path[:-4] + '.png'; s.write_to_png(png)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-vf', 'eq=saturation=1.3:contrast=1.08', '-q:v', '2', path], check=True); os.remove(png)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('out'); ap.add_argument('--langs', default='en,sk')
    ap.add_argument('--preview', action='store_true'); ap.add_argument('--still', default=''); a = ap.parse_args()
    ep = json.load(open(a.episode, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    st = [float(x) for x in a.still.split(',') if x] or None
    for lang in a.langs.split(','):
        render(ep, lang, a.out, a.preview or bool(st), st)
        if not st: E.post_files(ep, lang, a.out, BRAND)


if __name__ == '__main__':
    main()
