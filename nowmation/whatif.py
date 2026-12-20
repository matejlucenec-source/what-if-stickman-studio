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
    elif kind == 'tons': pic_tons(cr, t, p)
    elif kind == 'plug': pic_plug(cr, t, p, lang)
    elif kind == 'bolt': pic_bolt(cr, t, p)
    elif kind == 'salt': pic_salt(cr, t, p)
    elif kind == 'kidney': pic_kidney(cr, t, p)
    elif kind == 'people': pic_people(cr, t, p)
    elif kind == 'timer': pic_timer(cr, t, p, lang)
    elif kind == 'thermo': pic_thermo(cr, t, p)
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


# ------------------------------------------------------------------ more drawn shots (2026-12-17): planes, cars, ice, elevator, sea
def sky(cr, c0='#3a86d4', c1='#bfe3ff', y1=H):
    cr.set_source(P.grad_v(cr, 0, y1, P.hexc(c0), P.hexc(c1))); cr.rectangle(0, 0, W, y1); cr.fill()


def cloud(cr, x, y, s, a=.9):
    for dx, dy, r in ((-60, 10, 50), (0, -15, 65), (65, 8, 48), (20, 25, 45)):
        cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, a); cr.fill()


def clouds(cr, t, speed=120, y0=250, y1=1700, n=7, a=.85):
    for i in range(n):
        x = (i * 397 - t * speed * (1 + i % 3 * .4)) % (W + 400) - 200; y = y0 + (i * 613) % (y1 - y0)
        cloud(cr, x, y, .7 + (i % 3) * .3, a)


def smoke(cr, x, y, t, dx=-1, dy=0, n=8, col=(.12, .12, .14)):
    for i in range(n):
        k = (t * .9 + i / n) % 1
        cr.arc(x + dx * 420 * k, y + dy * 420 * k - 30 * k, 18 + 60 * k, 0, 2 * math.pi); cr.set_source_rgba(*col, .8 * (1 - k)); cr.fill()


def fan(cr, x, y, rx, ry, t, speed):
    cr.save(); cr.translate(x, y); cr.scale(1, ry / rx)
    cr.arc(0, 0, rx, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#2b2f38'), 5)
    for i in range(10):
        a = t * speed + i * math.pi / 5; cr.move_to(0, 0); cr.arc(0, 0, rx * .85, a, a + .22); cr.close_path()
        cr.set_source_rgba(.75, .78, .84, 1); cr.fill()
    cr.arc(0, 0, rx * .2, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#d9dde6'), 4)
    cr.restore()


def plane_side(cr, x, y, s=1.0, t=0, door=False, arrows=0.0, pitch=0.0, dead=False):
    """airliner seen from the side, nose to the right"""
    cr.save(); cr.translate(x, y); cr.rotate(pitch); cr.scale(s, s)
    P.poly(cr, [(-360, -40), (-420, -210), (-330, -210), (-250, -40)]); P.fill_stroke(cr, P.hexc('#2f6fd6'), 6)     # tail fin
    P.rrect(cr, -400, -60, 760, 120, 60); P.fill_stroke(cr, P.hexc('#f4f6fa'), 6)                                   # fuselage
    cr.arc(330, 0, 60, -math.pi / 2, math.pi / 2); P.fill_stroke(cr, P.hexc('#f4f6fa'), 6)
    P.poly(cr, [(300, -20), (345, -20), (370, -2), (300, -2)]); P.fill_stroke(cr, P.hexc('#1d2a44'), 4)              # cockpit glass
    cr.rectangle(-400, 18, 760, 14); cr.set_source_rgba(*P.hexc('#2f6fd6')); cr.fill()
    for i in range(16):
        cr.arc(-300 + i * 36, -14, 8, 0, 2 * math.pi); cr.set_source_rgba(*P.hexc('#1d2a44')); cr.fill()
    P.rrect(cr, 228, -40, 40, 72, 8); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()                 # front door
    if door: P.rrect(cr, 228, -40, 40, 72, 8); cr.set_source_rgba(1, .25, .2, .5 + .4 * math.sin(t * 8)); cr.fill()
    P.poly(cr, [(-60, 20), (90, 20), (-140, 120), (-210, 120)]); P.fill_stroke(cr, P.hexc('#c9d1de'), 5)            # wing
    P.rrect(cr, -110, 50, 120, 52, 26); P.fill_stroke(cr, P.hexc('#9aa3b2'), 5)                                    # engine
    if dead: smoke(cr, -120, 76, t, dx=-1)
    if arrows > 0:   # air inside pushes out on every side
        for i in range(10):
            ax = -320 + i * 66; k = .5 + .5 * math.sin(t * 5 + i)
            for sgn in (-1, 1):
                cr.set_source_rgba(1, .25, .2, arrows); cr.set_line_width(7); cr.set_line_cap(1)
                y0 = sgn * 20; y1 = sgn * (70 + 18 * k)
                cr.move_to(ax, y0); cr.line_to(ax, y1); cr.stroke()
                cr.move_to(ax - 12, y1 - sgn * 12); cr.line_to(ax, y1); cr.line_to(ax + 12, y1 - sgn * 12); cr.stroke()
    cr.restore()


def plane_ext(cr, t, dur, p, lang):
    low = p.get('low', False); desc = p.get('descend', False)
    sky(cr, '#2a6fc0' if not low else '#5aa0e0', '#cfe9ff')
    if low:
        cr.set_source_rgba(*P.hexc('#6aa84f')); cr.rectangle(0, 1250, W, H - 1250); cr.fill()
        P.poly(cr, [(W / 2 - 60, 1250), (W / 2 + 60, 1250), (W + 200, H), (-200, H)]); cr.set_source_rgba(*P.hexc('#4a4f5c')); cr.fill()
        for k in range(7):
            u = ((k / 7) + t * .5) % 1; y = 1250 + (H - 1250) * u ** 2; w_ = 6 + 30 * u ** 2
            cr.rectangle(W / 2 - w_ / 2, y, w_, 20 + 80 * u ** 2); cr.set_source_rgba(1, 1, 1, .9); cr.fill()
    clouds(cr, t, 160 if not low else 60, 260, 1100 if low else 1700)
    y = 900 + (250 * ease(t / max(.1, dur)) if desc else 0) + 12 * math.sin(t * 1.3)
    plane_side(cr, W / 2 - 20, y, 1.15, t, door=p.get('door', False), arrows=ease(t / .6) if p.get('arrows') else 0,
               pitch=.12 if desc else (-.05 if low else 0), dead=p.get('dead', False))
    if desc or p.get('alt'):   # altitude ladder
        a0, a1 = p.get('alt_' + lang, p.get('alt', [11000, 7000])); v = int(lerp(a0, a1, ease(t / max(.1, dur * .8))) / 100) * 100
        P.rrect(cr, 60, 1180, 330, 120, 24); P.fill_stroke(cr, P.hexc('#111522', .85), 5)
        outlined(cr, f'{v:,}'.replace(',', ' ') + (' ft' if lang == 'en' else ' m'), 225, 1265, 58, col=P.hexc('#ffd23f'), lw=8)


def plane_top(cr, t, dur, p, lang):
    """twin jet from above over the ocean: engines spin (or one is dead), optional route to an airport"""
    cr.set_source(P.grad_v(cr, 0, H, P.hexc('#0f4c81'), P.hexc('#1f6fa8'))); cr.paint()
    for i in range(26):
        x = (i * 211) % W; y = ((i * 389) + t * 220) % (H + 100) - 50
        cr.set_source_rgba(1, 1, 1, .25); cr.set_line_width(4); cr.move_to(x, y); cr.curve_to(x + 20, y - 10, x + 40, y + 10, x + 60, y); cr.stroke()
    clouds(cr, -t * 1.2, 120, 200, 1800, 5, .55)
    route = p.get('route'); px, py = (W / 2, 1150) if not route else (720, 1350)
    if route:   # dashed arc to the nearest airport
        ax, ay = 260, 520; k = ease(t / max(.1, dur * .7))
        cr.save(); cr.set_dash([26, 18]); cr.set_line_width(10); cr.set_source_rgba(1, .85, .25, .95)
        cr.move_to(px, py - 200); cr.curve_to(px, py - 600, ax + 300, ay, ax + 60, ay); cr.stroke(); cr.restore()
        cr.arc(ax, ay, 90, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#e9d8a6'), 6)
        cr.save(); cr.translate(ax, ay); cr.rotate(-.6); P.rrect(cr, -70, -16, 140, 32, 6); P.fill_stroke(cr, P.hexc('#4a4f5c'), 4); cr.restore()
        lab = p.get('label_' + lang)
        if lab: outlined(cr, lab, ax + 40, ay + 170, 70, col=P.hexc('#ffd23f'), lw=10, a=k)
    cr.save(); cr.translate(px, py); s = 1.0 if not route else .8; cr.scale(s, s)
    cr.translate(0, 10 * math.sin(t * 1.5))
    P.poly(cr, [(-30, 40), (-470, 230), (-470, 280), (-30, 160)]); P.fill_stroke(cr, P.hexc('#dfe4ec'), 6)          # wings
    P.poly(cr, [(30, 40), (470, 230), (470, 280), (30, 160)]); P.fill_stroke(cr, P.hexc('#dfe4ec'), 6)
    P.poly(cr, [(-20, 470), (-190, 560), (-190, 590), (-20, 560)]); P.fill_stroke(cr, P.hexc('#dfe4ec'), 5)          # tailplane
    P.poly(cr, [(20, 470), (190, 560), (190, 590), (20, 560)]); P.fill_stroke(cr, P.hexc('#dfe4ec'), 5)
    P.rrect(cr, -55, -420, 110, 1020, 55); P.fill_stroke(cr, P.hexc('#f4f6fa'), 6)                                  # fuselage
    P.rrect(cr, -12, 430, 24, 160, 10); P.fill_stroke(cr, P.hexc('#2f6fd6'), 4)
    P.poly(cr, [(-35, -360), (35, -360), (25, -330), (-25, -330)]); P.fill_stroke(cr, P.hexc('#1d2a44'), 3)
    dead = p.get('dead')   # 'left' / 'right'
    for sx in (-1, 1):
        ex = sx * 210; d = (dead == 'left' and sx < 0) or (dead == 'right' and sx > 0)
        P.rrect(cr, ex - 38, 40, 76, 150, 30); P.fill_stroke(cr, P.hexc('#5b6270' if d else '#9aa3b2'), 5)
        fan(cr, ex, 44, 34, 12, t, .4 if d else 30)
        if d: smoke(cr, ex, 200, t, dx=0, dy=1, n=7)
        elif p.get('glow'):
            g = cairo.RadialGradient(ex, 200, 5, ex, 200, 120); g.add_color_stop_rgba(0, 1, .8, .3, .6); g.add_color_stop_rgba(1, 1, .8, .3, 0)
            cr.set_source(g); cr.arc(ex, 200, 120, 0, 2 * math.pi); cr.fill()
    cr.restore()
    if dead and t > .5 and not route:
        x = W / 2 + (-210 if dead == 'left' else 210); cr.arc(x, py + 44, 90 + 6 * math.sin(t * 8), 0, 2 * math.pi)
        cr.set_source_rgba(1, .2, .2, .9); cr.set_line_width(10); cr.stroke()


def cabin_door(cr, x, y, w, h, bolts=0.0):
    P.rrect(cr, x, y, w, h, 40); P.fill_stroke(cr, P.hexc('#dfe3ea'), 7)
    P.rrect(cr, x + w * .3, y + 90, w * .4, 130, 50); P.fill_stroke(cr, P.hexc('#8cc8ff'), 5)
    P.rrect(cr, x + 20, y + h - 115, 110, 30, 12); P.fill_stroke(cr, P.hexc('#9aa0ad'), 5)                           # handle
    cr.set_source_rgba(*P.hexc('#c0392b')); cr.set_line_width(5)
    outlined(cr, 'EXIT', x + w / 2, y + 60, 46, col=P.hexc('#ff4d3d'), lw=6)
    if bolts > 0:
        for i in range(3):
            yy = y + h * (.25 + .25 * i); bx = x + w - 30 + 70 * bolts
            P.rrect(cr, bx - 60, yy - 16, 90, 32, 10); P.fill_stroke(cr, P.hexc('#ff3b30'), 5)
        # padlock
        lx, ly = x + w / 2, y + h * .42
        cr.arc(lx, ly - 40, 36, math.pi, 2 * math.pi); cr.set_line_width(14); cr.set_source_rgb(*INK); cr.stroke()
        P.rrect(cr, lx - 55, ly - 45, 110, 90, 14); P.fill_stroke(cr, P.hexc('#ffd23f'), 6)


def cabin(cr, t, dur, p, lang):
    P.plane_cabin(cr)
    if p.get('window'):   # big oval window with the wing + engine
        cr.save(); cr.translate(W / 2, 860); cr.scale(1, 1.25); cr.arc(0, 0, 380, 0, 2 * math.pi); cr.restore()
        P.fill_stroke(cr, P.hexc('#e8ebf0'), 8)
        cr.save(); cr.translate(W / 2, 860); cr.scale(1, 1.25); cr.arc(0, 0, 320, 0, 2 * math.pi); cr.restore(); cr.save(); cr.clip()
        sky(cr, '#2a6fc0', '#cfe9ff'); clouds(cr, t, 260, 500, 1200, 5)
        P.poly(cr, [(1200, 980), (150, 880), (160, 940), (1200, 1150)]); P.fill_stroke(cr, P.hexc('#dfe4ec'), 6)
        dead = p.get('dead', True)
        P.rrect(cr, 330, 940, 300, 200, 90); P.fill_stroke(cr, P.hexc('#9aa3b2'), 6)
        fan(cr, 420, 1040, 85, 85, t, .3 if dead else 30)
        if dead: smoke(cr, 330, 1040, t, dx=-.6, dy=.3, n=6)
        cr.restore()
        P.person(cr, 230, 1950, 2.0, face=p.get('face', 'shock'), sitting=True, legs=False, look=1, hair='short', top='#7b4fa0', breath=math.sin(t * 3))
        return
    if p.get('cockpit'):
        sky(cr, '#123a6b', '#6fa8dc', 1000); clouds(cr, t, 300, 300, 900, 4, .6)
        cr.set_source_rgba(*P.hexc('#2a2d35')); cr.rectangle(0, 0, W, 230); cr.fill()
        P.poly(cr, [(0, 230), (120, 230), (0, 1000)]); cr.fill(); P.poly(cr, [(W, 230), (W - 120, 230), (W, 1000)]); cr.fill()
        cr.rectangle(W / 2 - 18, 230, 36, 760); cr.fill()
        cr.set_source(P.grad_v(cr, 950, H, P.hexc('#3a3d46'), P.hexc('#1c1e24'))); cr.rectangle(0, 950, W, H - 950); cr.fill()
        for i, x in enumerate((150, 330, 750, 930)):
            P.rrect(cr, x - 70, 1010, 140, 110, 10); P.fill_stroke(cr, P.hexc('#0f2238'), 5)
            cr.set_source_rgba(.3, .9, .6, .9); cr.set_line_width(4); cr.move_to(x - 50, 1080); cr.line_to(x + 50, 1040 + 20 * math.sin(t * 2 + i)); cr.stroke()
        on = (t % .5) < .3
        cr.arc(W / 2, 1060, 40, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#ff3b30' if on else '#5a1a18'), 5)
        for sx in (-1, 1):   # pilots from behind
            P.seat(cr, W / 2 + sx * 250, 1900, 1.8, col='#4a4f5c')
            P.person(cr, W / 2 + sx * 250, 1760, 1.7, face='neutral', sitting=True, legs=False, hair='cap', hair_col='#1d2a44', top='#f4f6fa', breath=math.sin(t * 2 + sx))
            cr.arc(W / 2 + sx * 250, 1760 - 1.7 * 190, 1.7 * 80, 0, 2 * math.pi); cr.set_source_rgba(*P.hexc('#3a2a22')); cr.fill()   # back of the head
            cr.arc(W / 2 + sx * 250, 1760 - 1.7 * 196, 1.7 * 84, math.pi, 2 * math.pi); cr.set_source_rgba(*P.hexc('#1d2a44')); cr.fill()
        return
    dx0, dy0, dw, dh = 720, 520, 300, 860
    cabin_door(cr, dx0, dy0, dw, dh, ease((t - .4) / .5) if p.get('bolts') else 0)
    n = p.get('pull', 0); shake = 8 * math.sin(t * 30) if n else 0
    for i in range(n):   # people pulling the handle (a chain)
        x = 590 - 150 * i + shake * (1 if i % 2 else -1)
        P.person(cr, x, 1720, 1.45, face='angry' if i == 0 else 'worried', arm='point', look=1, hair=['short', 'curly', 'bun'][i % 3],
                 hair_col=['#2a1d16', '#7a4a1c', '#111111'][i % 3], top=['#d33a2c', '#3d7be0', '#2e9d58'][i % 3], sweat=True, breath=math.sin(t * 4 + i))
    if p.get('crew'):
        k = ease(t / max(.1, dur * .6)); x = lerp(-150, 300, k)
        P.person(cr, x, 1760, 1.5, face='angry', arm='point', look=1, hair='bun', hair_col='#3a2416', top='#1d3557', breath=math.sin(t * 3))
    if p.get('x') and t > .8: big_x(cr, 860, 950, outback((t - .8) / .35) * 1.4)


def car_body(cr, cx, cy, s=1.0, ang=0.0, col='#d33a2c', roof=True, glass=.22, people=(), t=0, broken=False, window_open=False):
    """side-view car (nose to the right). people: list of dicts {x, face, kid, belt} drawn inside the windows"""
    cr.save(); cr.translate(cx, cy); cr.rotate(ang); cr.scale(s, s)
    for sx in (-200, 200): cr.arc(sx, 40, 70, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#1b1b1f'), 7); cr.arc(sx, 40, 30, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#9aa0ad'), 5)
    P.rrect(cr, -330, -120, 660, 150, 50); P.fill_stroke(cr, P.hexc(col), 7)
    wins = [[(-185, -125), (-118, -232), (20, -232), (20, -125)], [(40, -125), (40, -232), (160, -232), (225, -125)]]
    if roof:
        P.poly(cr, [(-210, -120), (-130, -250), (170, -250), (250, -120)]); P.fill_stroke(cr, P.hexc(col), 7)
        for w in wins: P.poly(cr, w); cr.set_source_rgba(*P.hexc('#55709a')); cr.fill()
    else:
        cr.set_line_width(10); cr.set_source_rgb(*INK); cr.move_to(225, -120); cr.line_to(150, -230); cr.stroke()
    for pp in people:
        cr.save()
        if roof:
            for w in wins: P.poly(cr, w)
            cr.clip()
        else:
            cr.rectangle(-330, -600, 660, 480); cr.clip()
        k = .44 if pp.get('kid') else .58
        P.person(cr, pp.get('x', 110), -70 if pp.get('kid') else -45, k, face=pp.get('face', 'neutral'), sitting=True, legs=False, look=1,
                 hair=pp.get('hair', 'short'), hair_col=pp.get('hair_col', '#2a1d16'), top=pp.get('top', '#3d7be0'), sweat=pp.get('sweat', False), breath=math.sin(t * 3))
        if pp.get('belt', 0) > 0:
            bx = pp.get('x', 110); cr.set_line_width(16); cr.set_source_rgba(.1, .1, .12, pp['belt'])
            cr.move_to(bx - 40, -170); cr.line_to(bx + 40, -110); cr.stroke()
            P.rrect(cr, bx + 25, -122, 30, 22, 5); cr.set_source_rgba(.9, .2, .2, pp['belt']); cr.fill()
        cr.restore()
    if roof:
        for i, w in enumerate(wins):
            if window_open and i == 1: continue
            P.poly(cr, w); cr.set_source_rgba(.62, .83, 1, glass); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
            if broken and i == 1:
                cr.set_line_width(4); cr.set_source_rgba(1, 1, 1, .9)
                for a in range(6): cr.move_to(130, -180); cr.line_to(130 + 90 * math.cos(a), -180 + 60 * math.sin(a)); cr.stroke()
        if window_open: P.poly(cr, wins[1]); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.arc(318, -70, 14, 0, 2 * math.pi); cr.set_source_rgba(1, .95, .6, 1); cr.fill()
    cr.restore()


def car_side(cr, t, dur, p, lang):
    bg = p.get('bg', 'road'); cx, cy = W / 2, 1120; S = 1.45
    if bg == 'storm':
        sky(cr, '#0d1020', '#3b4358', 1150)
        for i in range(70):   # rain
            x = (i * 157 + t * 300) % W; y = (i * 263 + t * 1400) % 1300
            cr.set_source_rgba(.8, .85, 1, .35); cr.set_line_width(3); cr.move_to(x, y); cr.line_to(x - 12, y + 50); cr.stroke()
        cr.set_source_rgba(*P.hexc('#2a2d35')); cr.rectangle(0, 1210, W, H - 1210); cr.fill()
    elif bg == 'lake':
        sky(cr, '#7fb2e0', '#dfeffa', 900)
        for i in range(9):
            x = i * 130 + 20; cr.move_to(x, 900); cr.line_to(x + 55, 700 - (i % 3) * 40); cr.line_to(x + 110, 900); cr.close_path(); P.fill_stroke(cr, P.hexc('#2f6b3a'), 4)
        cr.set_source_rgba(*P.hexc('#3d6f9e')); cr.rectangle(0, 900, W, H - 900); cr.fill()
    else:
        sky(cr, '#6fa8dc', '#dff1ff', 1210); cr.set_source_rgba(*P.hexc('#4a4f5c')); cr.rectangle(0, 1210, W, H - 1210); cr.fill()
    lvl = p.get('water')   # [from, to] fraction of the car covered
    ang = p.get('tilt', 0) * ease(t / max(.1, dur))
    people = []
    if p.get('driver', True) and not p.get('escape'):
        people.append({'x': 110, 'face': p.get('face', 'neutral'), 'top': '#3d7be0', 'sweat': p.get('sweat', False), 'belt': (1 - ease((t - .3) / .4)) if p.get('belt') else 0})
    if p.get('kid') and not p.get('escape') == 'kid':
        people.append({'x': -90, 'face': p.get('kid_face', 'worried'), 'kid': True, 'top': '#f2a541', 'hair': 'curly', 'hair_col': '#7a4a1c'})
    bolt_t = p.get('bolt_at', .35)
    car_body(cr, cx, cy, S, ang, roof=p.get('roof', True), people=people, t=t, broken=p.get('smash') and t > .35,
             window_open=p.get('window_open', False) or bool(p.get('escape')))
    if p.get('escape'):   # someone climbs out of the open front window
        k = ease(t / max(.1, dur * .7)); who = p['escape']; s = .44 if who == 'kid' else .58
        P.person(cr, cx + 140 * S + 220 * k, cy - 40 * S - 170 * k, s * S, face='worried', arm='up', look=1, hair='curly' if who == 'kid' else 'short',
                 hair_col='#7a4a1c' if who == 'kid' else '#2a1d16', top='#f2a541' if who == 'kid' else '#3d7be0', legs=True)
    if p.get('smash') and .3 < t < 1.3:
        for i in range(9):
            k = (t - .3); a = i * .7
            P.poly(cr, [(cx + 160 + 260 * k * math.cos(a), cy - 220 + 200 * k * math.sin(a) + 300 * k * k), (cx + 180 + 260 * k * math.cos(a), cy - 230 + 200 * k * math.sin(a) + 300 * k * k),
                        (cx + 170 + 260 * k * math.cos(a), cy - 200 + 200 * k * math.sin(a) + 300 * k * k)]); cr.set_source_rgba(.8, .93, 1, .9); cr.fill()
    if lvl:
        f = lerp(lvl[0], lvl[1], ease(t / max(.1, dur * .9))); wy = cy + 130 - f * 500
        cr.set_source_rgba(*P.hexc('#2d6aa3', .78)); cr.move_to(0, wy)
        for x in range(0, W + 40, 40): cr.line_to(x, wy + 10 * math.sin(x / 60 + t * 3))
        cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
        for i in range(8):
            k = (t * 1.2 + i / 8) % 1; cr.arc(cx - 200 + i * 55, wy + 300 - 300 * k, 8 + 6 * (i % 2), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .6 * (1 - k)); cr.set_line_width(3); cr.stroke()
    if p.get('push'):   # water presses on the door
        for i in range(4):
            y = cy - 60 + i * 45; x0 = cx + 520 - 40 * math.sin(t * 6 + i)
            cr.set_source_rgba(1, 1, 1, .95); cr.set_line_width(12); cr.set_line_cap(1); cr.move_to(x0, y); cr.line_to(cx + 340, y); cr.stroke()
            cr.move_to(cx + 370, y - 22); cr.line_to(cx + 340, y); cr.line_to(cx + 370, y + 22); cr.stroke()
    if p.get('bolt') and t > bolt_t:
        k = t - bolt_t
        if k < .12: cr.set_source_rgba(1, 1, 1, .7 * (1 - k / .12)); cr.paint()
        pts = [(cx + 60, -50), (cx - 20, 250), (cx + 70, 420), (cx - 30, 650), (cx + 50, 820), (cx + 10, cy - 300)]
        if k < .9 or (k % .7) < .12:
            for lw, col in ((34, (1, .95, .5, .35)), (12, (1, 1, .85, 1))):
                cr.move_to(*pts[0]); [cr.line_to(*q) for q in pts[1:]]; cr.set_line_width(lw); cr.set_source_rgba(*col); cr.set_line_join(1); cr.stroke()
    if p.get('current') and t > .2:   # current runs over the metal shell into the ground
        cr.save(); cr.translate(cx, cy); cr.scale(S, S)
        cr.set_dash([30, 24], -t * 300); cr.set_line_width(12); cr.set_source_rgba(1, .9, .2, .95); cr.set_line_cap(1)
        cr.move_to(20, -250); cr.line_to(-130, -250); cr.line_to(-210, -120); cr.line_to(-320, -100); cr.line_to(-330, 20); cr.line_to(-200, 110); cr.stroke()
        cr.move_to(20, -250); cr.line_to(170, -250); cr.line_to(250, -120); cr.line_to(320, -100); cr.line_to(330, 20); cr.line_to(200, 110); cr.stroke()
        cr.set_dash([])
        for sx in (-200, 200):
            for i in range(6):
                a = t * 9 + i; cr.move_to(sx, 110); cr.line_to(sx + 60 * math.cos(a), 110 + 30 * abs(math.sin(a))); cr.set_line_width(5); cr.stroke()
        cr.restore()
    if p.get('damage') and t > .3:
        cr.save(); cr.translate(cx, cy); cr.scale(S, S)
        cr.set_line_width(6); cr.set_source_rgb(*INK); cr.move_to(-160, -250); cr.line_to(-185, -340); cr.stroke()
        for i in range(8):
            a = t * 13 + i; cr.move_to(-185, -340); cr.line_to(-185 + 50 * math.cos(a), -340 + 50 * math.sin(a)); cr.set_source_rgba(1, .8, .2, 1); cr.set_line_width(5); cr.stroke()
        k = min(1, (t - .6) * 2)
        if k > 0:
            for i in range(7):
                a = i * .9; cr.arc(200 + 90 * k * math.cos(a), 40 + 70 * k * math.sin(a), 30 * (1.2 - k * .5), 0, 2 * math.pi); cr.set_source_rgba(.4, .4, .42, .7 * (1 - k * .6)); cr.fill()
        cr.restore()
    if p.get('tires_x') and t > .5:
        for sx in (-200, 200): cr.arc(cx + sx * S, cy + 50, 120, 0, 2 * math.pi); cr.set_source_rgba(1, .2, .2, .9); cr.set_line_width(10); cr.stroke()
        big_x(cr, cx, cy + 50, outback((t - .5) / .35) * 1.2)
    if p.get('x') and t > .7: big_x(cr, cx, cy - 200, outback((t - .7) / .35) * 1.4)
    if p.get('check') and t > .7: check(cr, cx + 330, 560, outback((t - .7) / .35))


def ice(cr, t, dur, p, lang):
    sky(cr, '#9cc3e6', '#eaf4fb', 760)
    for i in range(12):
        x = i * 95; cr.move_to(x, 760); cr.line_to(x + 45, 600 - (i % 3) * 35); cr.line_to(x + 90, 760); cr.close_path(); P.fill_stroke(cr, P.hexc('#2f5d4a'), 4)
    cr.set_source(P.grad_v(cr, 760, H, P.hexc('#d8ecf7'), P.hexc('#a9d0ea'))); cr.rectangle(0, 760, W, H - 760); cr.fill()
    cr.set_source_rgba(1, 1, 1, .6); cr.set_line_width(4)
    for i in range(6): cr.move_to(100 + i * 160, 800 + i * 70); cr.line_to(300 + i * 120, 860 + i * 90); cr.stroke()
    hx, hy = W / 2 + 80, 1150
    if p.get('dir'):   # footprints back to where you came from
        for i in range(7):
            fx, fy = hx - 120 - i * 70, hy - 60 - i * 45
            cr.save(); cr.translate(fx + (12 if i % 2 else -12), fy); cr.scale(1, .6); cr.arc(0, 0, 16, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(.45, .6, .75, .8); cr.fill()
        k = ease((t - .3) / .6)
        if k > 0: arrow_line(cr, hx - 130, hy - 70, hx - 130 - 400 * k, hy - 70 - 260 * k, '#2ecc71')
    cr.save(); cr.translate(hx, hy); cr.scale(1, .32); cr.arc(0, 0, 230, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*P.hexc('#123a5c')); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, .9); cr.set_line_width(8); cr.stroke()
    roll = p.get('roll'); face = p.get('face', 'shock')
    if roll:
        k = ease(t / max(.1, dur * .8)); x = hx - 250 - 330 * k; yy = hy + 110 - 8 * abs(math.sin(t * 7))
        cr.save(); cr.translate(x, yy); cr.rotate(math.pi / 2)   # lying flat, head towards the hole, rolling away from it
        P.person(cr, 0, 0, .8, face='worried', hair='cap', hair_col='#2a9d8f', top='#e76f51', breath=math.sin(t * 4))
        cr.restore()
        for i in range(3):   # motion marks
            cr.set_source_rgba(.3, .5, .7, .7); cr.set_line_width(7); cr.set_line_cap(1)
            cr.move_to(x + 330 + i * 30, yy - 90 + i * 60); cr.line_to(x + 420 + i * 30, yy - 90 + i * 60); cr.stroke()
    else:
        rise = 160 * ease(t / max(.1, dur * .8)) if p.get('kick') else 0
        cr.save(); cr.rectangle(0, 0, W, hy + 10); cr.clip()
        P.person(cr, hx, hy + 370 - rise, 1.3, face=face, hair='cap', hair_col='#2a9d8f', top='#e76f51', breath=math.sin(t * (9 if face == 'shock' else 2.5)),
                 arm='up' if p.get('wave') else 'down', sweat=False)
        cr.restore()
        if p.get('arms') or p.get('kick'):
            sy = hy + 370 - rise - 1.3 * 290
            for sx in (-1, 1):
                cr.set_line_width(16); cr.set_line_cap(1); cr.set_source_rgba(*P.hexc('#e76f51')); cr.move_to(hx + sx * 55, sy); cr.line_to(hx + sx * 170, hy + 70); cr.stroke()
                cr.arc(hx + sx * 178, hy + 76, 16, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#f6d9bf'), 4)
        if p.get('kick'):
            for i in range(5):
                k = (t * 2 + i / 5) % 1; cr.arc(hx - 150 + i * 70, hy - 20 - 80 * k, 12, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .8 * (1 - k)); cr.fill()
        # breath
        fast = face == 'shock'; my = hy + 370 - rise - 1.3 * 380
        for i in range(4):
            k = (t * (2.2 if fast else .8) + i / 4) % 1
            cr.arc(hx + 70 + 140 * k, my - 40 * k, (14 + 46 * k) * (1.4 if fast else 1), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .75 * (1 - k)); cr.fill()
    cr.save(); cr.translate(hx, hy); cr.scale(1, .32); cr.arc(0, 0, 232, 0, math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, .95); cr.set_line_width(10); cr.stroke()
    lab = p.get('timer_' + lang)
    if lab: clock(cr, 850, 560, 95, ease(t / 1.2) * p.get('frac', .25), ''); outlined(cr, lab, 850, 730, 70, col=P.hexc('#ffd23f'), lw=10)


def arrow_line(cr, x0, y0, x1, y1, col='#ffd23f', lw=18):
    cr.set_source_rgba(*P.hexc(col)); cr.set_line_width(lw); cr.set_line_cap(1); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
    a = math.atan2(y1 - y0, x1 - x0)
    P.poly(cr, [(x1 + 40 * math.cos(a), y1 + 40 * math.sin(a)), (x1 + 34 * math.cos(a + 2.2), y1 + 34 * math.sin(a + 2.2)), (x1 + 34 * math.cos(a - 2.2), y1 + 34 * math.sin(a - 2.2))])
    cr.fill()


def elevator(cr, t, dur, p, lang):
    cr.set_source(P.grad_v(cr, 0, H, P.hexc('#3b3f4a'), P.hexc('#23262e'))); cr.paint()
    for y in range(0, H, 240):   # floors seen through the shaft wall
        cr.set_source_rgba(1, 1, 1, .06); cr.rectangle(0, y, W, 16); cr.fill()
    for x in (300, 780):
        cr.rectangle(x - 12, 0, 24, H); cr.set_source_rgba(*P.hexc('#8d93a0')); cr.fill()
    fall_t, brake_t = p.get('fall_at'), p.get('brake_at')
    drop = 0
    if fall_t is not None and t > fall_t:
        te = min(t, brake_t) - fall_t if brake_t else t - fall_t; drop = 520 * te * te
    PY = 560 - min(drop, 4000) if drop else 560   # the pulley flies away upwards: the camera follows the car
    if PY > -200:
        cr.arc(W / 2, PY, 90, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#6b7280'), 7); cr.arc(W / 2, PY, 25, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#c9ced8'), 4)
    top = 860 + min(drop, 60)
    n = p.get('cables', 6); snap = p.get('snap', 0); snap_at = p.get('snap_at', .3)
    keep = p.get('keep', None)
    for i in range(n):
        x = W / 2 - 110 + 220 * i / max(1, n - 1)
        broken = (i < snap and t > snap_at + .12 * i) or (keep is not None and i != keep and t > snap_at)
        cr.set_line_width(7); cr.set_source_rgba(*P.hexc('#d0d5de'))
        if not broken:
            cr.move_to(W / 2 + (x - W / 2) * .4, PY + 60); cr.line_to(x, top); cr.stroke()
            if keep is not None and i == keep and t > snap_at + .3:
                cr.set_source_rgba(.2, .85, .4, 1); cr.set_line_width(12); cr.move_to(W / 2 + (x - W / 2) * .4, PY + 60); cr.line_to(x, top); cr.stroke()
        else:
            k = min(1, (t - snap_at) * 3); mid = PY + 60 + (top - PY - 60) * .45
            cr.set_source_rgba(1, .35, .3, 1)
            cr.move_to(W / 2 + (x - W / 2) * .4, PY + 60); cr.curve_to(x, mid - 60, x + 40 * k, mid - 120 * k, x + 30, mid - 160 * k); cr.stroke()
            cr.move_to(x, top); cr.curve_to(x - 20, top - 60, x - 50 * k, top - 110, x - 30, top - 150 + 40 * k); cr.stroke()
            if t - snap_at < .4:
                for j in range(6):
                    a = j + t * 9; cr.move_to(x, mid - 40); cr.line_to(x + 50 * math.cos(a), mid - 40 + 50 * math.sin(a)); cr.set_source_rgba(1, .85, .2, 1); cr.set_line_width(5); cr.stroke()
    if drop > 0 and (not brake_t or t < brake_t):
        for i in range(14):   # the shaft rushes upwards
            y = (i * 157 - drop * 1.5) % H
            cr.set_source_rgba(1, 1, 1, .35); cr.set_line_width(5); x = 120 + (i * 97) % 840; cr.move_to(x, y); cr.line_to(x, y + 160); cr.stroke()
    # car
    P.rrect(cr, 340, top, 400, 450, 16); P.fill_stroke(cr, P.hexc('#c9a46a'), 8)
    P.rrect(cr, 368, top + 36, 344, 386, 10); cr.set_source_rgba(*P.hexc('#f3e6cc')); cr.fill()
    P.person(cr, W / 2, top + 410, .92, face=p.get('face', 'shock'), arm='up' if p.get('arms_up') else 'down', hair='short', top='#2e9d58', breath=math.sin(t * 4))
    if brake_t is not None and t > brake_t:
        k = outback((t - brake_t) / .25)
        for x in (300, 780):
            for yy in (top + 40, top + 410):
                P.rrect(cr, x - 40 * k, yy - 30, 80 * k, 60, 10); P.fill_stroke(cr, P.hexc('#ff3b30'), 5)
                for j in range(5):
                    a = t * 17 + j; cr.move_to(x, yy); cr.line_to(x + 60 * math.cos(a), yy + 60 * math.sin(a)); cr.set_source_rgba(1, .85, .2, max(0, 1 - (t - brake_t) * 1.2)); cr.set_line_width(5); cr.stroke()
    lab = p.get('label_' + lang)
    if lab: outlined(cr, lab, W / 2, 700, 110, col=P.hexc('#ffd23f'), lw=14, a=ease((t - .3) / .3))
    fl = p.get('floor')
    if fl: P.rrect(cr, 830, 560, 200, 120, 16); P.fill_stroke(cr, P.hexc('#111522'), 5); outlined(cr, str(fl), 930, 650, 80, col=P.hexc('#ff6b4a'), lw=8)


def otis(cr, t, dur, p, lang):
    """1854, New York: Otis on an open platform, the rope is cut, the safety catch holds"""
    cr.set_source(P.grad_v(cr, 0, H, P.hexc('#e9dcc0'), P.hexc('#c8b48e'))); cr.paint()
    for x in range(0, W, 180):
        P.rrect(cr, x + 20, 160, 120, 380, 60); cr.set_source_rgba(1, 1, 1, .35); cr.fill()
    for x in (300, 780):   # wooden tower with teeth (the ratchet)
        cr.rectangle(x - 18, 120, 36, 1500); P.fill_stroke(cr, P.hexc('#8a5a2b'), 5)
        for y in range(160, 1600, 50):
            sx = 1 if x < W / 2 else -1; P.poly(cr, [(x + sx * 18, y), (x + sx * 40, y + 40), (x + sx * 18, y + 40)]); cr.set_source_rgba(*P.hexc('#5c3b1c')); cr.fill()
    cut = p.get('cut_at', .6); drop = min(40, 400 * max(0, t - cut) ** 2) if t > cut else 0
    py = 1000 + drop
    cr.set_line_width(10); cr.set_source_rgba(*P.hexc('#b08a52'))
    if t < cut: cr.move_to(W / 2, 120); cr.line_to(W / 2, py - 360); cr.stroke()
    else:
        cr.move_to(W / 2, 120); cr.curve_to(W / 2 + 30, 300, W / 2 + 80, 360, W / 2 + 60, 420); cr.stroke()
        if t - cut < .2: cr.set_source_rgba(1, 1, 1, .6 * (1 - (t - cut) / .2)); cr.paint()
    cr.move_to(330, py - 360); cr.line_to(W / 2, py - 360); cr.line_to(750, py - 360); cr.set_line_width(12); cr.set_source_rgba(*P.hexc('#5c3b1c')); cr.stroke()
    P.rrect(cr, 320, py, 440, 40, 6); P.fill_stroke(cr, P.hexc('#a0703a'), 6)
    P.person(cr, W / 2, py, 1.1, face='smug' if t > cut + .3 else 'neutral', arm='up' if t > cut + .3 else 'down', hair='short', top='#1b1b1f', pants='#1b1b1f', breath=math.sin(t * 2))
    hy = py - 1.1 * (150 + 170 + 78 - 10) - 1.1 * 70 - (30 if t > cut + .3 else 0)   # top hat (raised at the end)
    P.rrect(cr, W / 2 - 50, hy - 90, 100, 100, 8); P.fill_stroke(cr, P.hexc('#1b1b1f'), 5); P.rrect(cr, W / 2 - 80, hy, 160, 20, 8); P.fill_stroke(cr, P.hexc('#1b1b1f'), 5)
    for i in range(7):   # crowd
        x = 80 + i * 150; P.person(cr, x, 2050, 1.0, face='shock' if t > cut else 'neutral', hair=['short', 'bun', 'curly'][i % 3], top=['#7b4fa0', '#2e9d58', '#3d7be0'][i % 3], legs=False)
    outlined(cr, p.get('year', '1854'), W / 2, 330, 130, col=P.hexc('#ffd23f'), lw=16)


def sea(cr, t, dur, p, lang):
    hot = p.get('hot', 0)
    sky(cr, '#4aa3df' if not hot else '#e9a14a', '#d8f0ff' if not hot else '#ffe2a8', 1000)
    sx, sy, r = 820, 640, 110 + 40 * hot
    for i in range(12):
        a = i * math.pi / 6 + t * .3; cr.move_to(sx + math.cos(a) * (r + 20), sy + math.sin(a) * (r + 20)); cr.line_to(sx + math.cos(a) * (r + 70), sy + math.sin(a) * (r + 70))
        cr.set_source_rgba(1, .85, .3, .9); cr.set_line_width(10); cr.set_line_cap(1); cr.stroke()
    cr.arc(sx, sy, r, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#ffd23f'), 6)
    cr.set_source(P.grad_v(cr, 1000, H, P.hexc('#1f78b4'), P.hexc('#0b3d63'))); cr.rectangle(0, 1000, W, H - 1000); cr.fill()
    for i in range(30):
        x = (i * 173 + t * 60 * (1 + i % 2)) % (W + 100) - 50; y = 1030 + (i * 97) % 880
        cr.set_source_rgba(1, 1, 1, .35); cr.set_line_width(5); cr.move_to(x, y); cr.curve_to(x + 25, y - 14, x + 50, y + 14, x + 75, y); cr.stroke()
    bob = 12 * math.sin(t * 2)
    cr.save(); cr.translate(W / 2 - 60, 1190 + bob); cr.rotate(.03 * math.sin(t * 1.7))
    for i in range(5): P.rrect(cr, -230 + i * 92, -30, 90, 60, 10); P.fill_stroke(cr, P.hexc('#b07a3c'), 5)
    P.person(cr, 0, -20, 1.25, face=p.get('face', 'worried'), sitting=True, legs=True, look=1, hair='curly', hair_col='#5a3825', top='#e9c46a',
             sweat=p.get('sweat', True), breath=math.sin(t * 2.5))
    if p.get('drink'):   # cup to the mouth, seawater drops
        k = ease(t / .5); hx, hy = 70, -330 + 60 * (1 - k)
        P.rrect(cr, hx - 30, hy - 40, 60, 80, 10); P.fill_stroke(cr, P.hexc('#e8eef7'), 5)
        cr.rectangle(hx - 26, hy - 10, 52, 46); cr.set_source_rgba(*P.hexc('#2d6aa3', .8)); cr.fill()
        cr.set_line_width(9); cr.set_source_rgb(*INK); cr.move_to(52, -160); cr.line_to(hx - 10, hy + 20); cr.stroke()
    cr.restore()
    if p.get('drops'):
        for i in range(6):
            k = (t * 1.3 + i / 6) % 1; x = W / 2 - 60 + 90 * math.cos(i); y = 820 - 120 * k
            cr.move_to(x, y - 20); cr.curve_to(x + 14, y, x + 14, y + 14, x, y + 16); cr.curve_to(x - 14, y + 14, x - 14, y, x, y - 20)
            cr.set_source_rgba(.6, .85, 1, 1 - k); cr.fill()
    if p.get('x') and t > .8: big_x(cr, W / 2 + 200, 860, outback((t - .8) / .35))


# stat-card pictures (drawn around (W/2, 1000))
def pic_tons(cr, t, p):
    P.rrect(cr, 190, 1180, 700, 60, 14); P.fill_stroke(cr, P.hexc('#dfe3ea'), 6)       # the door, lying flat
    for i in range(6):
        k = ease((t - .15 * i) / .35)
        if k <= 0: continue
        col, row = i % 2, i // 2; x = 380 + col * 320; y = 1110 - row * 130 - 500 * (1 - k)
        car_body(cr, x, y, .42, 0, col=['#d33a2c', '#3d7be0', '#2e9d58', '#f2a541', '#7b4fa0', '#e76f51'][i])


def pic_plug(cr, t, p, lang):
    """cross-section of a plug door: wider inside than the hole, the cabin air presses it into the frame"""
    cr.set_source_rgba(*P.hexc('#9aa3b2')); cr.rectangle(560, 640, 70, 200); cr.fill(); cr.rectangle(560, 1160, 70, 200); cr.fill()
    try_in = p.get('try') and t > .3; dx = -70 * math.sin(min(1, (t - .3) * 2) * math.pi) if try_in else 0
    P.poly(cr, [(470 + dx, 800), (560 + dx, 840), (560 + dx, 1160), (470 + dx, 1200)]); P.fill_stroke(cr, P.hexc('#ff9f1c'), 6)
    for i in range(5):
        y = 860 + i * 70; x0 = 200 + 30 * math.sin(t * 6 + i)
        arrow_line(cr, x0, y, 420 + dx, y, '#ff3b30', 14)
    outlined(cr, p.get('in_' + lang, ''), 280, 1320, 54, lw=8); outlined(cr, p.get('out_' + lang, ''), 820, 1320, 54, lw=8)
    if try_in and t > .8: big_x(cr, 760, 1000, outback((t - .8) / .35) * .9)


def pic_bolt(cr, t, p):
    k = outback(t / .4)
    cr.save(); cr.translate(360, 1000); cr.scale(k, k)
    P.poly(cr, [(20, -260), (-110, 20), (-10, 20), (-60, 260), (110, -40), (10, -40), (80, -260)]); P.fill_stroke(cr, P.hexc('#ffe14d'), 8)
    cr.restore()
    outlined(cr, '= 5 ×', 600, 1030, 90, lw=12)
    cr.arc(840, 1000, 110, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#ffb703'), 6)
    for i in range(12):
        a = i * math.pi / 6 + t; cr.move_to(840 + 130 * math.cos(a), 1000 + 130 * math.sin(a)); cr.line_to(840 + 170 * math.cos(a), 1000 + 170 * math.sin(a))
        cr.set_source_rgba(1, .72, .0, 1); cr.set_line_width(10); cr.set_line_cap(1); cr.stroke()


def glass(cr, x, y, s, fill_col='#5fa8e6', salt=0.0, t=0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    P.poly(cr, [(-110, -200), (110, -200), (85, 200), (-85, 200)]); cr.set_source_rgba(.9, .95, 1, .5); cr.fill()
    P.poly(cr, [(-102, -120), (102, -120), (85, 200), (-85, 200)]); cr.set_source_rgba(*P.hexc(fill_col, .85)); cr.fill()
    if salt > 0:
        for i in range(int(40 * salt)):
            cr.rectangle(-70 + (i * 37) % 140, 185 - (i // 7) * 10 - 6, 10, 10); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
        for i in range(6):
            k = (t * 1.5 + i / 6) % 1; cr.rectangle(-60 + i * 22, -260 + 430 * k, 9, 9); cr.set_source_rgba(1, 1, 1, 1 - k * .5); cr.fill()
    P.poly(cr, [(-110, -200), (110, -200), (85, 200), (-85, 200)]); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
    cr.restore()


def pic_salt(cr, t, p):
    if p.get('blood'):
        glass(cr, 360, 1010, 1.05, salt=1, t=t)
        x, y = 760, 1020; cr.move_to(x, y - 150); cr.curve_to(x + 110, y, x + 100, y + 120, x, y + 125); cr.curve_to(x - 100, y + 120, x - 110, y, x, y - 150)
        P.fill_stroke(cr, P.hexc('#c1121f'), 7); outlined(cr, '3 ×', 560, 1030, 100, lw=12)
    else: glass(cr, W / 2, 1010, 1.3, salt=1, t=t)


def kidney(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(0, -150); cr.curve_to(120, -160, 140, 140, 10, 150); cr.curve_to(-60, 155, -40, 60, -20, 40); cr.curve_to(-60, 20, -60, -20, -20, -40)
    cr.curve_to(-40, -60, -70, -140, 0, -150); P.fill_stroke(cr, P.hexc('#b5485d'), 7); cr.restore()


def pic_kidney(cr, t, p):
    kidney(cr, 380, 1000, 1.2); cr.save(); cr.translate(700, 1000); cr.scale(-1, 1); cr.translate(-700, -1000); kidney(cr, 700, 1000, 1.2); cr.restore()
    glass(cr, W / 2, 640, .45, salt=1, t=t); arrow_line(cr, W / 2, 760, W / 2, 860, '#5fa8e6', 14)   # seawater in
    n_out = p.get('out', 3)
    if n_out >= 6:   # more comes out than went in
        lv = ease(t / 1.5); P.rrect(cr, 760, 1330 - 120 * lv, 200, 120 * lv + 10, 12); cr.set_source_rgba(1, .86, .3, .85); cr.fill()
        P.rrect(cr, 760, 1200, 200, 140, 16); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
    for i in range(n_out):   # drops leaving the body
        k = (t * .9 + i / n_out) % 1; x = 540 + (320 * k if n_out >= 6 else 40 * math.sin(i * 2)); y = 1120 + 200 * k
        cr.move_to(x, y - 26); cr.curve_to(x + 18, y, x + 18, y + 18, x, y + 20); cr.curve_to(x - 18, y + 18, x - 18, y, x, y - 26)
        cr.set_source_rgba(1, .86, .3, 1 - k * .5); cr.fill()


def pic_people(cr, t, p):
    n = p.get('n', 20); big = n <= 5
    for i in range(n):
        k = outback((t - i * .03) / .3)
        if k <= 0: continue
        if big:   # a few big people, the first one hurt (red) - e.g. '1 in 4'
            x = W / 2 + (i - (n - 1) / 2) * 210; cr.save(); cr.translate(x, 1180); cr.scale(k, k)
            P.person(cr, 0, 0, .75, face='sad' if i == 0 else 'neutral', top='#e63946' if i == 0 else '#5c677d', hair='cap', hair_col='#e9edf2'); cr.restore()
            continue
        x = 220 + (i % 5) * 160; y = 850 + (i // 5) * 140
        cr.save(); cr.translate(x, y); cr.scale(k * .55, k * .55); P.person(cr, 0, 160, .6, face='sad', legs=False, top='#5c677d', hair='short'); cr.restore()


def pic_timer(cr, t, p, lang):
    clock(cr, W / 2, 1000, 230, ease(t / 1.2) * p.get('frac', .8), '')


def pic_thermo(cr, t, p):
    x, y = W / 2, 1000
    P.rrect(cr, x - 45, y - 300, 90, 520, 45); P.fill_stroke(cr, P.hexc('#ffffff'), 7)
    cr.arc(x, y + 260, 85, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#3a86ff'), 7)
    lvl = 300 * (1 - ease(t / 1.0)) + 60; P.rrect(cr, x - 22, y + 180 - lvl, 44, lvl + 40, 20); cr.set_source_rgba(*P.hexc('#3a86ff')); cr.fill()
    for i in range(6):
        a = i * math.pi / 3 + t * .5
        for r0, r1 in ((150, 260),):
            cr.move_to(x + 230 + r0 * .3 * math.cos(a), y - 150 + r0 * .3 * math.sin(a)); cr.line_to(x + 230 + r1 * .3 * math.cos(a), y - 150 + r1 * .3 * math.sin(a))
            cr.set_source_rgba(.6, .85, 1, 1); cr.set_line_width(8); cr.set_line_cap(1); cr.stroke()


# ------------------------------------------------------------------ 2026-12-20: jet ejection, car in a snowstorm, desert
def jet_body(cr, x, y, s=1.0, ang=0.0, canopy=True, pilot=True, t=0, face='worried', smoke_on=False):
    """two-seat jet trainer from the side, nose to the right"""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    if smoke_on: smoke(cr, -330, 0, t, dx=-1, dy=-.2, n=9)
    P.poly(cr, [(-300, -20), (-360, -190), (-290, -190), (-200, -30)]); P.fill_stroke(cr, P.hexc('#5f7a4e'), 6)      # tail fin
    cr.move_to(-340, -40); cr.line_to(200, -55); cr.curve_to(330, -50, 400, -10, 420, 5); cr.curve_to(390, 30, 300, 45, 200, 45)
    cr.line_to(-340, 30); cr.close_path(); P.fill_stroke(cr, P.hexc('#7d9a68'), 6)                                    # fuselage
    P.poly(cr, [(-60, 20), (110, 20), (-10, 110), (-130, 110)]); P.fill_stroke(cr, P.hexc('#5f7a4e'), 5)               # wing
    cr.arc(-345, 0, 22, 0, 2 * math.pi); cr.set_source_rgba(.2, .2, .22, 1); cr.fill()                                 # exhaust
    if pilot:
        cr.save(); cr.translate(140, -40); cr.scale(.42, .42)
        P.person(cr, 0, 0, 1, face=face, sitting=True, legs=False, look=1, hair='cap', hair_col='#e9edf2', top='#55613f', breath=math.sin(t * 3))
        cr.restore()
    if canopy:
        cr.move_to(40, -52); cr.curve_to(70, -150, 230, -150, 270, -55); cr.close_path()
        cr.set_source_rgba(.62, .83, 1, .45); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.restore()


def eject_seat(cr, x, y, s, t, face='shock', flame=True, squeeze=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if flame:
        for i in range(5):
            k = (t * 6 + i / 5) % 1; cr.move_to(-40 + 20 * math.sin(i), 60); cr.line_to(0, 60 + 160 + 80 * k); cr.line_to(40 + 20 * math.sin(i), 60); cr.close_path()
            cr.set_source_rgba(1, .55 + .4 * k, .1, .75); cr.fill()
    P.rrect(cr, -70, -230, 40, 290, 14); P.fill_stroke(cr, P.hexc('#3a3f47'), 6)       # seat back
    P.rrect(cr, -70, 20, 170, 40, 12); P.fill_stroke(cr, P.hexc('#3a3f47'), 6)          # seat pan
    P.rrect(cr, -78, -265, 56, 40, 10); P.fill_stroke(cr, P.hexc('#ffd23f'), 5)          # head box with the yellow handle
    cr.save(); cr.translate(20, 20); cr.scale(1, 1 - .25 * squeeze)
    P.person(cr, 0, 0, .78, face=face, sitting=True, legs=True, look=1, hair='cap', hair_col='#e9edf2', top='#55613f', breath=math.sin(t * 4))
    cr.restore()
    cr.restore()


def jet(cr, t, dur, p, lang):
    """kinds of moment: smoke (going down), handle, eject, g, chute, ground"""
    mode = p.get('mode', 'smoke')
    if mode == 'ground':
        sky(cr, '#5aa0e0', '#dff1ff', 1250); cr.set_source_rgba(*P.hexc('#6aa84f')); cr.rectangle(0, 1250, W, H - 1250); cr.fill()
        cr.set_source_rgba(*P.hexc('#4a4f5c')); cr.rectangle(0, 1300, W, 180); cr.fill()
        for i in range(8): cr.rectangle(i * 150 + 20, 1385, 80, 12); cr.set_source_rgba(1, 1, 1, .9); cr.fill()
        jet_body(cr, W / 2 - 60, 1290, 1.3, 0, canopy=t < .3, pilot=False, t=t)
        k = ease((t - .3) / 1.2) if t > .3 else 0
        if t > .3 and t < .45: cr.set_source_rgba(1, 1, 1, .5); cr.paint()
        eject_seat(cr, W / 2 + 120, 1230 - 900 * k, .9, t, face='shock' if k < .8 else 'neutral', flame=.05 < k < .9)
        outlined(cr, '0 m · 0 km/h', W / 2, 420, 92, col=P.hexc('#ffd23f'), lw=12, a=ease((t - .4) / .4))
        return
    sky(cr, '#1f5fae', '#bfe3ff')
    clouds(cr, t, 900 if mode in ('smoke', 'eject', 'g') else 80, 150, 1800, n=9)
    if mode == 'smoke':
        jet_body(cr, W / 2 + 40, 900 + 60 * math.sin(t * 1.5), 1.1, .18 + .03 * math.sin(t * 3), t=t, face='shock', smoke_on=True)
        for i in range(6):
            a = t * 11 + i; cr.move_to(W / 2 - 470, 880); cr.line_to(W / 2 - 470 + 70 * math.cos(a), 880 + 70 * math.sin(a))
            cr.set_source_rgba(1, .6, .1, 1); cr.set_line_width(8); cr.stroke()
    elif mode == 'handle':   # close-up: both hands pull the yellow-black handle between the knees
        cr.set_source_rgba(*P.hexc('#2b2f38')); cr.paint()
        P.person(cr, W / 2, 1180, 1.6, face='angry', sitting=True, legs=True, look=0, hair='cap', hair_col='#e9edf2', top='#55613f', breath=math.sin(t * 5))
        k = ease(t / .5); hy = 1330 - 200 * k
        P.rrect(cr, W / 2 - 120, hy, 240, 70, 30)
        cr.save(); cr.clip()
        for i in range(-4, 9): P.poly(cr, [(W / 2 - 160 + i * 40, hy - 10), (W / 2 - 140 + i * 40, hy - 10), (W / 2 - 180 + i * 40, hy + 90), (W / 2 - 200 + i * 40, hy + 90)]); cr.set_source_rgba(*P.hexc('#ffd23f' if i % 2 else '#111111')); cr.fill()
        cr.restore(); P.rrect(cr, W / 2 - 120, hy, 240, 70, 30); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
        cr.set_line_width(12); cr.move_to(W / 2, hy + 70); cr.line_to(W / 2, 1600); cr.stroke()
    elif mode in ('eject', 'g'):
        jy = 980 + (500 * ease(t / max(.1, dur)) if mode == 'eject' else 1200)
        jet_body(cr, W / 2 - 20, jy, 1.15, .12, canopy=False, pilot=False, t=t, smoke_on=True)
        if mode == 'eject':   # canopy tumbles away, seat rockets up
            k = ease(t / .5); cr.save(); cr.translate(W / 2 + 200 - 380 * k, 840 - 500 * k); cr.rotate(-2.5 * k); cr.scale(1.45, 1.45)
            cr.move_to(-115, 0); cr.curve_to(-85, -98, 75, -98, 115, 0); cr.close_path(); cr.set_source_rgba(.62, .83, 1, .6); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke(); cr.restore()
            ks = ease((t - .25) / .9) if t > .25 else 0
            eject_seat(cr, W / 2 + 160, 900 - 600 * ks, 1.0, t, flame=t > .25)
        else:   # body squeezed + G meter
            eject_seat(cr, W / 2 + 40, 1060 + 15 * math.sin(t * 30), 1.25, t, face='shock', squeeze=.5 + .5 * math.sin(t * 20))
            g = int(14 * ease(t / .7)); P.rrect(cr, 60, 300, 330, 170, 30); P.fill_stroke(cr, P.hexc('#111522', .88), 5)
            outlined(cr, f'{g} G', 225, 425, 110, col=P.hexc('#ff3b30'), lw=12)
            for i in range(5):
                y = 560 + i * 110; cr.set_source_rgba(1, 1, 1, .95); cr.set_line_width(12); cr.set_line_cap(1)
                cr.move_to(W - 140, y); cr.line_to(W - 140, y + 70); cr.stroke(); cr.move_to(W - 165, y + 45); cr.line_to(W - 140, y + 70); cr.line_to(W - 115, y + 45); cr.stroke()
    elif mode == 'chute':
        x, y = W / 2, 980 + (300 if p.get('count') else 0) + 60 * ease(t / max(.1, dur)) + 10 * math.sin(t * 2)
        k = outback(t / .6) if p.get('open', True) else .2
        cr.save(); cr.translate(x, y - 560); cr.scale(max(.05, k), max(.05, k))
        for i in range(8):
            a0 = math.pi + i * math.pi / 8; cr.move_to(0, 0); cr.arc(0, 0, 360, a0, a0 + math.pi / 8); cr.close_path()
            cr.set_source_rgba(*P.hexc('#ff7b00' if i % 2 else '#ffffff')); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
        cr.restore()
        cr.set_source_rgb(*INK); cr.set_line_width(3)
        for dx in (-350, -170, 0, 170, 350): cr.move_to(x + dx * k, y - 560); cr.line_to(x, y - 230); cr.stroke()
        P.person(cr, x, y, 1.0, face='happy' if t > .8 else 'worried', arm='up', hair='cap', hair_col='#e9edf2', top='#55613f', breath=math.sin(t * 3))
    if p.get('count'):   # Martin-Baker style counter
        n = int(p['count'] * ease(t / 1.2)); P.rrect(cr, 90, 290, W - 180, 190, 30); P.fill_stroke(cr, P.hexc('#111522', .88), 5)
        outlined(cr, f'{n:,}'.replace(',', ' '), W / 2, 420, 120, col=P.hexc('#ffd23f'), lw=12)


def snowfall(cr, t, n=90, a=.85):
    for i in range(n):
        x = (i * 137 + 40 * math.sin(t + i) - t * 60) % W; y = (i * 251 + t * 220 * (1 + i % 3 * .3)) % H
        cr.arc(x, y, 4 + i % 4 * 2, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()


def snowcar(cr, t, dur, p, lang):
    """car stuck in a snowstorm at night: drift over the exhaust, fumes inside, shovel, timer, window, hazard lights"""
    sky(cr, '#0b1426', '#33415c', 1150)
    cr.set_source_rgba(*P.hexc('#dfe8f2')); cr.rectangle(0, 1150, W, H - 1150); cr.fill()
    cx, cy, S = W / 2 + 60, 1120, 1.35
    face = p.get('face', 'worried'); fumes = p.get('fumes', 0)
    car_body(cr, cx, cy, S, 0, col='#3d7be0', people=[{'x': 110, 'face': face, 'top': '#d33a2c', 'hair': 'short'}], t=t,
             window_open=p.get('window_open', False))
    ex, ey = cx - 335 * S, cy + 25 * S
    cr.rectangle(ex - 40, ey - 12, 50, 24); P.fill_stroke(cr, P.hexc('#8d939e'), 5)                               # exhaust pipe
    if p.get('engine', True) and not p.get('drift'):
        for i in range(6):
            k = (t * .8 + i / 6) % 1; cr.arc(ex - 60 - 260 * k, ey - 40 * k, 16 + 50 * k, 0, 2 * math.pi); cr.set_source_rgba(.75, .78, .82, .55 * (1 - k)); cr.fill()
    if p.get('drift'):   # snow piles up behind the car
        d0, d1 = p['drift']; h = lerp(d0, d1, ease(t / max(.1, dur * .8)))
        cr.move_to(0, cy + 150); cr.curve_to(80, cy + 150 - 420 * h, 260, cy + 150 - 380 * h, ex + 120, cy + 150); cr.close_path()
        P.fill_stroke(cr, P.hexc('#f4f8fc'), 5)
        if h > .3 and p.get('engine', True):
            for i in range(5):
                k = (t * .7 + i / 5) % 1; cr.arc(ex + 80 + 320 * k, ey - 30 - 120 * k, 14 + 10 * k, 0, 2 * math.pi); cr.set_source_rgba(.5, .52, .56, .6 * (1 - k)); cr.fill()
            arrow_line(cr, ex + 40, ey - 70, ex + 260, ey - 150, '#ff3b30', 14)
    if fumes:   # grey gas fills the cabin
        cr.save(); cr.translate(cx, cy); cr.scale(S, S)
        P.poly(cr, [(-210, -120), (-130, -250), (170, -250), (250, -120)]); cr.clip()
        for i in range(10):
            k = (t * .5 + i / 10) % 1; cr.arc(-200 + 45 * i, -130 - 110 * k, 30 + 20 * k, 0, 2 * math.pi); cr.set_source_rgba(.45, .47, .5, fumes * .45 * (1 - .5 * k)); cr.fill()
        cr.restore()
        if p.get('label'): outlined(cr, p['label'], W / 2, 520, 120, col=P.hexc('#ff3b30'), lw=14, a=ease(t / .4))
    if p.get('nose'):   # can't see it, can't smell it
        for j, (x0, tx) in enumerate(((300, 'eye'), (780, 'nose'))):
            cr.arc(x0, 560, 120, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#ffffff'), 6)
            if tx == 'eye':
                cr.save(); cr.translate(x0, 560); cr.scale(1, .55); cr.arc(0, 0, 70, 0, 2 * math.pi); cr.restore(); P.fill_stroke(cr, P.hexc('#ffffff'), 6)
                cr.arc(x0, 560, 26, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
            else:
                cr.move_to(x0 - 10, 480); cr.curve_to(x0 + 50, 560, x0 + 60, 610, x0 + 10, 620); cr.curve_to(x0 - 30, 622, x0 - 50, 600, x0 - 40, 590)
                cr.set_source_rgb(*INK); cr.set_line_width(9); cr.stroke()
            if t > .4 + .25 * j: big_x(cr, x0, 560, outback((t - .4 - .25 * j) / .35) * .8)
    if p.get('shovel'):   # someone clears the pipe
        k = ease(t / max(.1, dur * .6)); hx = ex - 120
        P.person(cr, hx, 1290, .9, face='neutral', arm='up', hair='short', top='#2e9d58', breath=math.sin(t * 3))
        a = -.6 + .5 * math.sin(t * 6); cr.save(); cr.translate(hx + 60, 1050); cr.rotate(a)
        cr.set_source_rgb(*INK); cr.set_line_width(10); cr.move_to(0, 0); cr.line_to(150, 120); cr.stroke()
        P.poly(cr, [(140, 100), (210, 110), (195, 175), (130, 160)]); P.fill_stroke(cr, P.hexc('#e63946'), 5); cr.restore()
        for i in range(6):
            q = (t * 1.5 + i / 6) % 1; cr.arc(ex + 30 - 300 * q, ey - 200 * math.sin(math.pi * q), 14, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1 - q); cr.fill()
    if p.get('clock'):
        clock(cr, 220, 560, 130, ease(t / 1.4) * p.get('frac', 1 / 6), p['clock'])
    if p.get('hazard'):
        on = (t % .8) < .4
        for hx_ in (cx - 325 * S, cx + 320 * S):
            cr.arc(hx_, cy - 60 * S, 20, 0, 2 * math.pi); cr.set_source_rgba(1, .6, .05, 1 if on else .25); cr.fill()
            if on:
                g = cairo.RadialGradient(hx_, cy - 60 * S, 5, hx_, cy - 60 * S, 160); g.add_color_stop_rgba(0, 1, .6, .05, .55); g.add_color_stop_rgba(1, 1, .6, .05, 0); cr.set_source(g); cr.paint()
    snowfall(cr, t, a=.8)
    if p.get('x') and t > .7: big_x(cr, W / 2, 560, outback((t - .7) / .35) * 1.3)
    if p.get('check') and t > .7: check(cr, 860, 560, outback((t - .7) / .35))


def dune_bg(cr, t, night=False):
    if night:
        sky(cr, '#070b1f', '#24305e', 1150)
        for i in range(60): cr.arc((i * 211) % W, (i * 97) % 1100, 2 + i % 3, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .5 + .5 * math.sin(t * 2 + i)); cr.fill()
        cr.arc(820, 420, 80, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#f1f3d9'), 5)
        cols = ('#4a4060', '#3a3250', '#2c2640')
    else:
        sky(cr, '#f2a541', '#ffe8b0', 1150)
        sx, sy, r = 800, 420, 130
        for i in range(12):
            a = i * math.pi / 6 + t * .3; cr.move_to(sx + math.cos(a) * (r + 25), sy + math.sin(a) * (r + 25)); cr.line_to(sx + math.cos(a) * (r + 85), sy + math.sin(a) * (r + 85))
            cr.set_source_rgba(1, .95, .5, .95); cr.set_line_width(12); cr.set_line_cap(1); cr.stroke()
        cr.arc(sx, sy, r, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#fff3a0'), 6)
        cols = ('#e9b872', '#d9a05b', '#c98a45')
    for j, c in enumerate(cols):
        y0 = 1050 + j * 170; cr.move_to(0, y0)
        for x in range(0, W + 60, 60): cr.line_to(x, y0 - 70 * math.sin(x / 260 + j * 1.7))
        cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.set_source_rgba(*P.hexc(c)); cr.fill()
    if not night:   # heat shimmer
        for i in range(7):
            y = 1080 + i * 40; cr.move_to(0, y)
            for x in range(0, W + 40, 40): cr.line_to(x, y + 8 * math.sin(x / 50 + t * 6 + i))
            cr.set_source_rgba(1, 1, 1, .12); cr.set_line_width(4); cr.stroke()


def desert(cr, t, dur, p, lang):
    """modes: walk, shade, ground, night, car"""
    mode = p.get('mode', 'walk'); night = mode == 'night'
    dune_bg(cr, t, night)
    face = p.get('face', 'worried'); sweat = not night
    if mode == 'walk':
        x = 240 + 500 * ease(t / max(.1, dur)); P.person(cr, x, 1330 + 8 * abs(math.sin(t * 5)), 1.25, face=face, hair='short', top='#f4f1e8', sweat=sweat, breath=math.sin(t * 4))
        if p.get('empty'):   # empty bottle upside down
            cr.save(); cr.translate(x + 120, 980); cr.rotate(math.pi + .3 * math.sin(t * 3)); P.rrect(cr, -30, -80, 60, 160, 18); P.fill_stroke(cr, P.hexc('#cfe8ff', .8), 6)
            P.rrect(cr, -14, -110, 28, 34, 6); P.fill_stroke(cr, P.hexc('#2f6fd6'), 5); cr.restore()
    elif mode == 'shade':   # sits on a pack under a cloth tied to a rock
        P.poly(cr, [(560, 1350), (660, 980), (900, 960), (1000, 1350)]); P.fill_stroke(cr, P.hexc('#9c6b43'), 6)
        cr.move_to(120, 1040); cr.curve_to(300, 1000 + 20 * math.sin(t * 2), 480, 1020, 680, 990); cr.line_to(680, 1010); cr.curve_to(480, 1050, 300, 1030, 140, 1070); cr.close_path()
        P.fill_stroke(cr, P.hexc('#e63946'), 5); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.move_to(140, 1060); cr.line_to(140, 1330); cr.stroke()
        cr.set_source_rgba(0, 0, 0, .22); cr.save(); cr.translate(410, 1330); cr.scale(1, .2); cr.arc(0, 0, 280, 0, 2 * math.pi); cr.restore(); cr.fill()
        P.rrect(cr, 330, 1240, 170, 80, 16); P.fill_stroke(cr, P.hexc('#5c6b3a'), 5)
        P.person(cr, 400, 1250, 1.1, face=face, sitting=True, legs=True, look=1, hair='short', top='#f4f1e8', breath=math.sin(t * 2))
        if p.get('mouth'): outlined(cr, p.get('mouth_' + lang, ''), W / 2, 600, 96, col=P.hexc('#ffd23f'), lw=12, a=ease(t / .4))
    elif mode == 'ground':   # air vs. sand thermometers
        P.person(cr, 300, 1330, 1.1, face='shock', hair='short', top='#f4f1e8', sweat=True, breath=math.sin(t * 4))
        for j, (x0, lvl, lab) in enumerate(((640, .55, p.get('air_' + lang, 'AIR')), (880, .95, p.get('sand_' + lang, 'SAND')))):
            y0 = 620; P.rrect(cr, x0 - 34, y0, 68, 420, 34); P.fill_stroke(cr, P.hexc('#ffffff'), 6)
            cr.arc(x0, y0 + 450, 60, 0, 2 * math.pi); P.fill_stroke(cr, P.hexc('#e63946'), 6)
            h = 380 * lvl * ease(t / 1.0); P.rrect(cr, x0 - 16, y0 + 410 - h, 32, h + 30, 16); cr.set_source_rgba(*P.hexc('#e63946')); cr.fill()
            outlined(cr, lab, x0, y0 - 40, 50, lw=8)
        for i in range(6):
            k = (t * 1.2 + i / 6) % 1; x = 150 + i * 170; cr.move_to(x, 1500 - 200 * k)
            cr.curve_to(x + 20, 1460 - 200 * k, x - 20, 1420 - 200 * k, x, 1380 - 200 * k); cr.set_source_rgba(1, .3, .1, .8 * (1 - k)); cr.set_line_width(8); cr.stroke()
    elif mode == 'night':
        x = 200 + 420 * ease(t / max(.1, dur)); P.person(cr, x, 1330 + 6 * abs(math.sin(t * 4)), 1.2, face=face, hair='short', top='#f4f1e8', breath=math.sin(t * 3))
        if t > .7: check(cr, 860, 700, outback((t - .7) / .35))
    elif mode == 'car':
        car_body(cr, 600, 1240, 1.05, 0, col='#f2f2f2', t=t)
        P.rrect(cr, 360, 980, 300, 30, 8); cr.set_source_rgba(*P.hexc('#e63946')); cr.fill()   # shade cloth on the roof
        P.person(cr, 180, 1330, 1.1, face='neutral', arm='up', hair='short', top='#f4f1e8', breath=math.sin(t * 3))
        if p.get('heli'):
            hx = W + 200 - 700 * ease(t / max(.1, dur)); hy = 470
            P.rrect(cr, hx - 120, hy - 50, 240, 100, 50); P.fill_stroke(cr, P.hexc('#e63946'), 6)
            cr.set_source_rgb(*INK); cr.set_line_width(8); cr.move_to(hx + 120, hy); cr.line_to(hx + 280, hy - 10); cr.stroke()
            w = 220 * abs(math.cos(t * 25)); cr.move_to(hx - w, hy - 70); cr.line_to(hx + w, hy - 70); cr.set_line_width(10); cr.stroke()
    if p.get('dizzy'):   # stars circling the head
        hx = 240 + 500 * ease(t / max(.1, dur)) if mode == 'walk' else W / 2
        for i in range(4):
            a = t * 4 + i * math.pi / 2; x, y = hx + 110 * math.cos(a), 800 + 30 * math.sin(a)
            P.poly(cr, [(x + 26 * math.cos(j * math.pi / 5 - math.pi / 2) * (1 if j % 2 == 0 else .45), y + 26 * math.sin(j * math.pi / 5 - math.pi / 2) * (1 if j % 2 == 0 else .45)) for j in range(10)])
            P.fill_stroke(cr, P.hexc('#ffd23f'), 4)
    if p.get('big_' + lang): outlined(cr, p['big_' + lang], 330, 560, 170, col=P.hexc('#ffd23f'), lw=20, a=ease(t / .3))
    if p.get('x') and t > .7: big_x(cr, W / 2 + 200, 760, outback((t - .7) / .35))


SHOTS = {}
CAP_Y = {'drive': 780, 'window_radio': 780, 'cabin': 430, 'plane_top': 340}   # caption height per shot kind (default 1400)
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
    elif k == 'plane_ext': plane_ext(cr, lt, dur, sh, lang)
    elif k == 'plane_top': plane_top(cr, lt, dur, sh, lang)
    elif k == 'cabin': cabin(cr, lt, dur, sh, lang)
    elif k == 'car_side': car_side(cr, lt, dur, sh, lang)
    elif k == 'ice': ice(cr, lt, dur, sh, lang)
    elif k == 'elevator': elevator(cr, lt, dur, sh, lang)
    elif k == 'otis': otis(cr, lt, dur, sh, lang)
    elif k == 'sea': sea(cr, lt, dur, sh, lang)
    elif k == 'jet': jet(cr, lt, dur, sh, lang)
    elif k == 'snowcar': snowcar(cr, lt, dur, sh, lang)
    elif k == 'desert': desert(cr, lt, dur, sh, lang)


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
                cy_ = b['shot'].get('cap_y', CAP_Y.get(b['shot'].get('kind'), 1400))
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
