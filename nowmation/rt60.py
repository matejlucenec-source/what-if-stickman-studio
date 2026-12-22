#!/usr/bin/env python3
"""'60 SEKÚND / 60 SECONDS' (owner 2026-12-17: replaces Stickman): the video runs in REAL TIME with a huge clock.
Every sentence lands on the second it describes; gauges (heart rate, CO2, O2...) move live; the last second loops to the first.
    python3 rt60.py rbank/<slug>.json out [--langs en,sk] [--preview] [--still 1,20,45]
Episode JSON: slug, seconds, scene (underwater, drowning, icewater, decompression, skydive, rocket, avalanche, treefire, earthquake, bearwalk,
  blackice, whiteout), mood, title/hook/thumb_text/ending {en,sk},
  gauges: [{"key","label":{en,sk},"unit" (str or {en,sk}),"mul":{en: factor},"add":{en: offset} (optional unit change, e.g. °C->°F mul 1.8 add 32),
  "kf":[[t,v],...],"max","color"}],
  optional clock/pos/flail/dark keyframes (clock = the time shown, for compressed timelines; pos/flail/dark meaning per scene), face: [[t,face],...],
  optional "extra": {"name": [[t,v],...]} = more named keyframe tracks, given to the scene as p['x'][name] (meaning per scene),
  beats: [{"at": s, "text": {en,sk}, "tag": {en,sk}, "sfx": [...], "emph": [...]}]"""
import argparse, json, math, os, random, re, subprocess, sys
import numpy as np
import cairocffi as cairo
import whatif2d as P
import brand as B
import engine as E
import whatif as WF
from music import music, SR

W, H, FPS = 1080, 1920, 30
BRAND = os.environ.get('BRAND', 'story')
SERIES = {'en': '60 SECONDS', 'sk': '60 SEKÚND'}
ease, outback, outlined, font = WF.ease, WF.outback, WF.outlined, WF.font


def kf(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / max(1e-6, t1 - t0))
            return v0 + (v1 - v0) * u if isinstance(v0, (int, float)) else (v0 if u < 1 else v1)
    return keys[-1][1]


def kfs(keys, t):   # step keys (faces)
    v = keys[0][1]
    for k, val in keys:
        if t >= k: v = val
    return v


# ------------------------------------------------------------------ scenes
def underwater(cr, t, p):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .10, .45, .62); g.add_color_stop_rgb(.55, .04, .22, .38); g.add_color_stop_rgb(1, .01, .07, .14)
    cr.set_source(g); cr.paint()
    for i in range(6):                                   # light rays from the surface
        x = 140 + i * 170 + 40 * math.sin(t * .4 + i)
        cr.move_to(x - 30, 0); cr.line_to(x + 30, 0); cr.line_to(x + 160, H * .7); cr.line_to(x + 60, H * .7); cr.close_path()
        cr.set_source_rgba(.8, .95, 1, .05 + .03 * math.sin(t * .7 + i)); cr.fill()
    cr.set_source_rgba(.85, .97, 1, .35); cr.rectangle(0, 0, W, 10); cr.fill()
    # floor
    cr.move_to(0, H * .86)
    for x in range(0, W + 60, 60): cr.line_to(x, H * .86 + 18 * math.sin(x * .013))
    cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.set_source_rgb(.05, .12, .16); cr.fill()
    rnd = random.Random(3)
    for i in range(14):                                  # bubbles rising
        bx = rnd.uniform(60, W - 60); sp = rnd.uniform(60, 130); r = rnd.uniform(5, 14)
        by = H * .85 - ((t * sp + rnd.uniform(0, 1500)) % (H * .8))
        cr.arc(bx + 10 * math.sin(t * 2 + i), by, r, 0, 2 * math.pi); cr.set_source_rgba(.9, .98, 1, .35); cr.set_line_width(3); cr.stroke()
    # the diver: floats, cheeks hold air; a few bubbles leave the nose when it gets hard
    strain = p.get('strain', 0)
    y0 = p.get('y', 1330); x, y = W / 2 + 18 * math.sin(t * .5), y0 + 14 * math.sin(t * .8)
    cr.save(); cr.translate(x, y); cr.rotate(.06 * math.sin(t * .5)); cr.translate(-x, -y)
    P.person(cr, x, y, 1.0, face=p['face'], top='#e0453a', pants='#1f2b3a', hair='short', arm=('up' if int(t * 4) % 2 else 'down') if p.get('flail', 0) > .5 else ('up' if int(t * .8) % 2 and p['face'] != 'sleep' else 'down'), breath=strain * math.sin(t * 9) * 3,
             sweat=False, lid=.0 if p['face'] != 'sleep' else 1)
    cr.restore()
    if strain > .4:
        for k in range(3):
            u = (t * 1.3 + k * .33) % 1
            cr.arc(x + 20 + 8 * math.sin(u * 9), y - 470 - u * 260, 6 + 6 * u, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .6 * (1 - u)); cr.set_line_width(3); cr.stroke()


def icewater(cr, t, p):
    """side view: winter sky, an ice sheet with a hole; frame 0 = you are already breaking through (mid-action), then cold dark water"""
    ice_y = 960
    g = cairo.LinearGradient(0, 0, 0, ice_y); g.add_color_stop_rgb(0, .30, .36, .45); g.add_color_stop_rgb(1, .62, .70, .78)
    cr.set_source(g); cr.rectangle(0, 0, W, ice_y); cr.fill()
    rnd = random.Random(9)
    for i in range(40):                                        # snow
        sx = (rnd.uniform(0, W) + 30 * math.sin(t + i)) % W; sy = (rnd.uniform(0, ice_y) + t * rnd.uniform(40, 90)) % ice_y
        cr.arc(sx, sy, rnd.uniform(2, 5), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
    g = cairo.LinearGradient(0, ice_y, 0, H); g.add_color_stop_rgb(0, .10, .30, .42); g.add_color_stop_rgb(1, .01, .05, .10)
    cr.set_source(g); cr.rectangle(0, ice_y, W, H - ice_y); cr.fill()
    hx, hw = W / 2, 150
    for x0, x1 in ((0, hx - hw), (hx + hw, W)):               # ice slab with the hole in the middle
        cr.rectangle(x0, ice_y - 26, x1 - x0, 60); cr.set_source_rgb(.88, .95, .99); cr.fill()
        cr.rectangle(x0, ice_y + 34, x1 - x0, 6); cr.set_source_rgba(.5, .7, .8, .8); cr.fill()
    for k in range(6):                                         # cracks spreading from the hole
        sgn = -1 if k % 2 else 1; x0 = hx + sgn * hw; L = 80 + 60 * (k // 2)
        cr.move_to(x0, ice_y - 10 + k * 6); cr.line_to(x0 + sgn * L * .6, ice_y - 20 + k * 4); cr.line_to(x0 + sgn * L, ice_y + k * 5)
        cr.set_source_rgba(.45, .6, .7, .9); cr.set_line_width(3); cr.stroke()
    for i in range(14):
        bx = rnd.uniform(60, W - 60); sp = rnd.uniform(80, 160); r = rnd.uniform(4, 12)
        by = H - ((t * sp + rnd.uniform(0, 1500)) % (H - ice_y - 60))
        cr.arc(bx, by, r, 0, 2 * math.pi); cr.set_source_rgba(.9, .98, 1, .3); cr.set_line_width(3); cr.stroke()
    floatback = ease((t - 51) / 2.5) if t > 51 else 0
    if t < .8: y = ice_y + 150 + (t / .8) ** 2 * 270           # frame 0: already waist-deep through the ice
    else: y = ice_y + 420 + 20 * math.sin(t * 1.7) - floatback * 220
    x = hx + 20 * math.sin(t * .9) * (1 - floatback) * (t > .8)
    if t < 2.2:                                                # splash above the hole
        u = t / 2.2
        for k in range(18):
            a_ = math.pi + k / 17 * math.pi; rr = 40 + u * 330
            cr.arc(hx + math.cos(a_) * rr * 1.2, ice_y - 30 + math.sin(a_) * rr * (1 - u * .5), 16 * (1 - u) + 4, 0, 2 * math.pi)
            cr.set_source_rgba(.95, .99, 1, .9 * (1 - u)); cr.fill()
    cr.save(); cr.rectangle(0, ice_y + 34 if t > .3 else 0, W, H); cr.clip()
    cr.translate(x, y); rot = (.35 * math.sin(t * 6) * max(0, 1 - t / 12)) + floatback * (-math.pi / 2); cr.rotate(rot); cr.translate(-x, -y)
    flail = (int(t * 3) % 2) if 1 < t < 30 else (int(t) % 2 if t < 51 else 0)
    P.person(cr, x, y, .75, face=p['face'], top='#e0453a', pants='#1f2b3a', hair='short', arm='up' if (flail or t < 1) else 'down',
             breath=p.get('strain', 0) * math.sin(t * 12) * 4, sweat=False)
    cr.restore()
    if 3.5 < t < 7:                                            # the gasp under water: a burst of bubbles
        u = (t - 3.5) / 3.5
        for k in range(8):
            cr.arc(x + 30 * math.sin(k * 2.1), y - 330 - u * 200 - k * 25, 10 + k % 3 * 5, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .7 * (1 - u)); cr.set_line_width(4); cr.stroke()


def drowning(cr, t, p):
    """side view of a lake: grey sky, the surface at y=ws; the person struggles with the head above water, then sinks;
    the picture goes dark as the brain loses oxygen"""
    ws = 960
    g = cairo.LinearGradient(0, 0, 0, ws); g.add_color_stop_rgb(0, .32, .38, .46); g.add_color_stop_rgb(1, .55, .62, .68)
    cr.set_source(g); cr.rectangle(0, 0, W, ws); cr.fill()
    g = cairo.LinearGradient(0, ws, 0, H); g.add_color_stop_rgb(0, .12, .38, .48); g.add_color_stop_rgb(.5, .04, .18, .28); g.add_color_stop_rgb(1, .01, .04, .08)
    cr.set_source(g); cr.rectangle(0, ws, W, H - ws); cr.fill()
    for i in range(5):
        x = 120 + i * 220 + 30 * math.sin(t * .4 + i); cr.move_to(x - 30, ws); cr.line_to(x + 30, ws); cr.line_to(x + 140, H * .8); cr.line_to(x + 50, H * .8); cr.close_path()
        cr.set_source_rgba(.8, .95, 1, .05); cr.fill()
    rnd = random.Random(4)
    for i in range(14):
        bx = rnd.uniform(60, W - 60); sp = rnd.uniform(60, 130); r = rnd.uniform(4, 11)
        by = H - ((t * sp + rnd.uniform(0, 1500)) % (H - ws - 40))
        cr.arc(bx, by, r, 0, 2 * math.pi); cr.set_source_rgba(.9, .98, 1, .3); cr.set_line_width(3); cr.stroke()
    y = p.get('y', 1330); fl = p.get('flail', 0)
    x = W / 2 + 18 * math.sin(t * .5) + fl * 25 * math.sin(t * 7)
    y += 14 * math.sin(t * .8) + fl * 30 * math.sin(t * 5)
    cr.save(); cr.translate(x, y); cr.rotate(.05 * math.sin(t * .6) + (.5 if p['face'] == 'sleep' else 0) * min(1, p.get('dark', 0) * 2)); cr.translate(-x, -y)
    P.person(cr, x, y, .95, face=p['face'], top='#e0453a', pants='#1f2b3a', hair='short',
             arm=('up' if int(t * 4) % 2 else 'down') if fl > .5 else 'down', breath=p.get('strain', 0) * math.sin(t * 9) * 3, sweat=False)
    cr.restore()
    # the water surface drawn over the body: what is above it stays visible
    cr.move_to(0, ws)
    for xx in range(0, W + 40, 40): cr.line_to(xx, ws + 10 * math.sin(xx * .02 + t * 3))
    cr.line_to(W, ws + 30); cr.line_to(0, ws + 30); cr.close_path(); cr.set_source_rgba(.75, .9, .95, .55); cr.fill()
    if fl > .5:                                                # splashes while the head is at the surface
        for k in range(8):
            a_ = t * 6 + k; cr.arc(x + 160 * math.cos(a_), ws - 20 - 40 * abs(math.sin(a_ * 1.7)), 10, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
    if p.get('strain', 0) > .4 and p['face'] != 'sleep':
        for k in range(3):
            u = (t * 1.3 + k * .33) % 1
            cr.arc(x + 15, y - 430 - u * 200, 6 + 6 * u, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .6 * (1 - u)); cr.set_line_width(3); cr.stroke()
    d = p.get('dark', 0)
    if d > 0:
        g = cairo.RadialGradient(W / 2, H * .6, H * max(.05, .5 - .42 * d), W / 2, H * .6, H * .95)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, min(.97, .35 + d))
        cr.set_source(g); cr.paint()


SCENES = {'underwater': underwater, 'drowning': drowning, 'icewater': icewater}


def _cloud(cr, x, y, s, a=.9):
    for dx, dy, r in ((-60, 10, 50), (0, -20, 70), (70, 5, 55), (20, 25, 55)):
        cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()


def _vignette(cr, d):
    if d <= 0: return
    g = cairo.RadialGradient(W / 2, H * .6, H * max(.05, .5 - .42 * d), W / 2, H * .6, H * .95)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, min(.97, .35 + d))
    cr.set_source(g); cr.paint()


def decompression(cr, t, p):
    """airliner cabin at 35,000 ft: frame 0 = the bang and the white fog; masks drop and swing; you sit in the front row;
    the picture narrows (tunnel vision) until the mask is on (p['flail'] > .5 = mask on the face)"""
    P.plane_cabin(cr)
    sh = 10 * max(0, 1 - t / 2.5) * math.sin(t * 60)
    cr.save(); cr.translate(sh, 0)
    for k, (mx, my) in enumerate(((240, 380), (840, 380), (420, 560), (660, 560))):   # oxygen masks on cords
        drop = ease((t - 1.2 - k * .15) / .5); L = 60 + 260 * drop; sw = 18 * math.sin(t * 3 + k) * drop
        cr.move_to(mx, my - 40); cr.line_to(mx + sw, my - 40 + L); cr.set_source_rgb(.3, .3, .3); cr.set_line_width(3); cr.stroke()
        cr.arc(mx + sw, my - 40 + L + 22, 26 * (1 if k < 2 else .7), 0, 2 * math.pi); cr.set_source_rgb(1, .82, .1); cr.fill_preserve()
        cr.set_source_rgb(*P.INK); cr.set_line_width(4); cr.stroke()
    on = p.get('flail', 0) > .5
    x, y = W / 2, 1560
    P.seat(cr, x, y + 30, 1.25, col='#2f6fd6')
    P.person(cr, x, y, 1.25, face=p['face'], top='#e0453a', pants='#1f2b3a', hair='short', sitting=True, legs=False,
             arm='up' if (not on and 1.5 < t < 4) else 'down', breath=p.get('strain', 0) * math.sin(t * 10) * 4)
    hy = y - 1.25 * (120 + 78 - 10 + 78)                           # head centre
    if on:                                                          # the yellow mask on the face + its cord
        cr.move_to(x, hy + 40); cr.line_to(x + 40, hy - 520); cr.set_source_rgb(.3, .3, .3); cr.set_line_width(4); cr.stroke()
        cr.save(); cr.translate(x, hy + 52); cr.scale(1.2, 1); cr.arc(0, 0, 40, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(1, .82, .1); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
    cr.restore()
    fog = max(0, 1 - t / 4)                                         # the condensation fog after the bang
    if fog: cr.set_source_rgba(.95, .97, 1, .85 * fog); cr.paint()
    _vignette(cr, p.get('dark', 0))


def skydive(cr, t, p):
    """free fall from 4,000 m: sky, clouds rushing up past you (speed from p['y'] = altitude), the ground grows; canopy after 50 s"""
    alt = p.get('y', 4000)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .20, .45, .85); g.add_color_stop_rgb(1, .62, .82, .98)
    cr.set_source(g); cr.paint()
    gy = H - 260 + 900 * (alt - 1300) / 2700                          # horizon/ground comes up as you fall
    cr.rectangle(0, gy, W, H); cr.set_source_rgb(.36, .62, .32); cr.fill()
    rnd = random.Random(11)
    for i in range(int(max(0, H - gy) / 60)):                       # fields
        cr.rectangle(rnd.uniform(0, W), gy + rnd.uniform(0, H - gy), rnd.uniform(60, 220), rnd.uniform(20, 60))
        cr.set_source_rgba(*rnd.choice(((.55, .7, .3), (.8, .72, .4), (.3, .5, .25))), .9); cr.fill()
    speed = (4000 - alt) / max(1, t) if t > 1 else 0
    canopy = t > 50
    rise = (4000 - alt) * 1.6
    for i in range(9):                                              # clouds stream upward = you fall
        cx = rnd.uniform(-50, W + 50); cy = (rnd.uniform(0, 3000) - rise) % 3200 - 300
        _cloud(cr, cx, cy, rnd.uniform(.8, 1.8), .85)
    if not canopy:
        for k in range(14):                                         # wind streaks
            u = (t * 2.2 + k * .37) % 1; sx = 80 + (k * 137) % (W - 160)
            cr.move_to(sx, 1500 - u * 1300); cr.line_to(sx, 1500 - u * 1300 - 90); cr.set_source_rgba(1, 1, 1, .35 * min(1, t / 6)); cr.set_line_width(4); cr.stroke()
    x, y = W / 2 + 15 * math.sin(t * 1.3), 1150
    cr.save()
    if not canopy:                                                  # belly to earth: body horizontal, arms and legs spread
        cr.translate(x, y); cr.rotate(-math.pi / 2 + .08 * math.sin(t * 5)); cr.translate(-x, -y)
        P.person(cr, x + 180, y, 1.0, face=p['face'], top='#ff7a1a', pants='#1f2b3a', hair='short', arm='up', breath=p.get('strain', 0) * math.sin(t * 14) * 4)
    else:
        u = ease((t - 50) / 1.2); cy = 420
        cr.move_to(x - 330, cy + 60); cr.curve_to(x - 250, cy - 120 * u, x + 250, cy - 120 * u, x + 330, cy + 60); cr.close_path()
        cr.set_source_rgb(.95, .2, .25); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6); cr.stroke()
        for sx in (-330, -110, 110, 330): cr.move_to(x + sx, cy + 60); cr.line_to(x, y - 560); cr.set_line_width(2); cr.stroke()
        P.person(cr, x, y + 100, 1.0, face=p['face'], top='#ff7a1a', pants='#1f2b3a', hair='short', arm='up')
    cr.restore()


def rocket(cr, t, p):
    """inside a suborbital capsule: a big window (blue sky -> black space -> Earth), you strapped in; shaking under g,
    floating while weightless (p['flail'] > .5), parachutes seen through the window at the end"""
    alt = p.get('y', 0)                                             # km
    cr.set_source_rgb(.86, .88, .92); cr.paint()
    for k in range(6):
        cr.rectangle(0, k * 330, W, 4); cr.set_source_rgba(0, 0, 0, .06); cr.fill()
    wx, wy, wr = W / 2, 640, 330                                    # window
    cr.save(); cr.arc(wx, wy, wr, 0, 2 * math.pi); cr.clip()
    sky = min(1, alt / 60)
    cr.set_source_rgb(.35 * (1 - sky) + .01, .6 * (1 - sky) + .01, .95 * (1 - sky) + .05); cr.paint()
    if alt > 40:
        rnd = random.Random(2)
        for i in range(50): cr.arc(rnd.uniform(wx - wr, wx + wr), rnd.uniform(wy - wr, wy + wr), 2.5, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, min(1, (alt - 40) / 30)); cr.fill()
        er = 1500; cr.arc(wx, wy + wr + er - 140 * min(1, (alt - 40) / 40), er, 0, 2 * math.pi)
        g = cairo.LinearGradient(0, wy, 0, wy + wr); g.add_color_stop_rgb(0, .25, .55, .95); g.add_color_stop_rgb(1, .1, .3, .6); cr.set_source(g); cr.fill()
    elif alt < 3 and p.get('dark', 0) < .5:
        cr.rectangle(wx - wr, wy + wr - 160 + alt * 120, 2 * wr, 400); cr.set_source_rgb(.85, .72, .5); cr.fill()      # desert ground
    if p.get('dark', 0) > .5:                                       # parachutes through the window
        for dx in (-170, 0, 170):
            cr.arc(wx + dx, wy - 60, 110, math.pi, 2 * math.pi); cr.close_path(); cr.set_source_rgb(.95, .45, .2); cr.fill()
    cr.restore()
    cr.arc(wx, wy, wr, 0, 2 * math.pi); cr.set_source_rgb(*P.INK); cr.set_line_width(26); cr.stroke()
    g_ = p.get('strain', 0); fl = p.get('flail', 0) > .5
    shake = g_ * 6 * math.sin(t * 50)
    x, y = W / 2 + shake, 1370 - (90 + 30 * math.sin(t * 1.5) if fl else 0)
    P.seat(cr, W / 2, 1400, 1.1, col='#e8e8ee')
    P.person(cr, x, y, 1.1, face=p['face'], top='#1d3557', pants='#1d3557', hair='short', sitting=True, legs=False,
             arm='up' if fl else 'down', breath=g_ * 2)
    if not fl:                                                      # straps
        for sx in (-1, 1): cr.move_to(x + sx * 55, y - 150); cr.line_to(x - sx * 35, y - 15); cr.set_source_rgb(.2, .2, .2); cr.set_line_width(10); cr.stroke()
    else:                                                           # floating things
        for k, col in enumerate(((1, .3, .3), (.2, .7, 1), (1, .8, .1))):
            cr.arc(W / 2 + 330 * math.cos(t * .7 + k * 2), 1050 + 90 * math.sin(t * .9 + k), 26, 0, 2 * math.pi); cr.set_source_rgb(*col); cr.fill()
    if g_ > .6:                                                     # pressed into the seat: motion lines
        for k in range(5):
            cr.move_to(x - 200 + k * 100, y - 480); cr.line_to(x - 200 + k * 100, y - 410); cr.set_source_rgba(0, 0, 0, .25); cr.set_line_width(5); cr.stroke()


def avalanche(cr, t, p):
    """frame 0 = the snow slab breaks and takes you (tumbling white chaos); from ~5 s a cross-section: you lie under 1 m of
    packed snow, a tiny air pocket in front of the mouth; the picture darkens with the CO2 (p['dark'])"""
    if t < 5.5:
        cr.set_source_rgb(.80, .86, .93); cr.paint()
        rnd = random.Random(int(t * 12))
        for i in range(60):
            cr.arc(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(20, 90), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .7); cr.fill()
        x, y = W / 2 + 120 * math.sin(t * 2.3), 1300 + 80 * math.cos(t * 1.7)
        cr.save(); cr.translate(x, y - 250); cr.rotate(t * 3.2); cr.translate(-x, -(y - 250))
        P.person(cr, x, y, 1.0, face=p['face'], top='#2a9d8f', pants='#1f2b3a', hair='short', arm='up' if int(t * 4) % 2 else 'point')
        cr.restore()
        for i in range(40):
            cr.arc(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(15, 60), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
        return
    g = cairo.LinearGradient(0, 0, 0, 700); g.add_color_stop_rgb(0, .45, .58, .78); g.add_color_stop_rgb(1, .78, .85, .93)
    cr.set_source(g); cr.rectangle(0, 0, W, 700); cr.fill()
    cr.move_to(0, 380); cr.line_to(300, 180); cr.line_to(520, 330); cr.line_to(760, 120); cr.line_to(W, 300); cr.line_to(W, 700); cr.line_to(0, 700); cr.close_path()
    cr.set_source_rgb(.93, .95, .98); cr.fill()
    cr.rectangle(0, 700, W, H - 700); cr.set_source_rgb(.86, .9, .95); cr.fill()      # the snow you are under
    rnd = random.Random(5)
    for i in range(90):
        cr.arc(rnd.uniform(0, W), rnd.uniform(720, H), rnd.uniform(6, 30), 0, 2 * math.pi); cr.set_source_rgba(.7, .78, .88, .5); cr.fill()
    cr.move_to(0, 700); cr.line_to(W, 700); cr.set_source_rgb(.55, .62, .72); cr.set_line_width(6); cr.stroke()
    cr.set_source_rgb(.2, .25, .3); cr.set_line_width(4); cr.move_to(70, 720); cr.line_to(70, 1260); cr.stroke()
    font(cr, 40); cr.move_to(90, 1000); cr.set_source_rgb(.2, .25, .3); cr.show_text('1 m')
    x, y = W / 2 + 40, 1500
    cr.save(); cr.translate(x, y - 250); cr.rotate(.9); cr.translate(-x, -(y - 250))
    P.person(cr, x, y, 1.0, face=p['face'], top='#2a9d8f', pants='#1f2b3a', hair='short', arm='up', breath=p.get('strain', 0) * math.sin(t * 8) * 4)
    cr.restore()
    hx, hy = x + 1.0 * 0.78 * 430, y - 250 - 0.62 * 430 + 40      # roughly in front of the face
    cr.arc(hx - 170, hy - 30, 85, 0, 2 * math.pi); cr.set_source_rgba(.25, .3, .38, .35); cr.fill()   # the air pocket
    co2 = p.get('strain', 0)
    if co2 > .2:
        for k in range(6):
            cr.arc(hx - 170 + 50 * math.sin(t + k * 1.1), hy - 30 + 40 * math.cos(t * 1.3 + k), 10, 0, 2 * math.pi); cr.set_source_rgba(.7, .2, .2, .5 * co2); cr.fill()
    _vignette(cr, p.get('dark', 0))


def treefire(cr, t, p):
    """living room side view: frame 0 = a dry Christmas tree already catching fire; flames reach the ceiling in seconds; a black
    smoke layer comes down from the ceiling; the room goes dark (p['dark']); you get down low (p['y'] = how low, 0..1)"""
    ceil, floor = 420, 1520
    cr.set_source_rgb(.93, .86, .74); cr.rectangle(0, ceil, W, floor - ceil); cr.fill()
    cr.set_source_rgb(.55, .36, .22); cr.rectangle(0, floor, W, H - floor); cr.fill()
    cr.set_source_rgb(.30, .30, .34); cr.rectangle(0, 0, W, ceil); cr.fill()
    cr.rectangle(700, 760, 300, 760); cr.set_source_rgb(.62, .42, .25); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6); cr.stroke()  # door
    cr.arc(730, 1150, 12, 0, 2 * math.pi); cr.set_source_rgb(.9, .8, .3); cr.fill()
    tx, ty = 250, floor                                             # the tree
    burnt = min(1, t / 62)
    for k in range(4):
        w_ = 230 - k * 50; y0 = ty - 120 - k * 190
        cr.move_to(tx - w_, y0); cr.line_to(tx, y0 - 280); cr.line_to(tx + w_, y0); cr.close_path()
        c = (.12 + .2 * burnt, .45 - .35 * burnt, .2 - .12 * burnt); cr.set_source_rgb(*c); cr.fill()
    cr.rectangle(tx - 25, ty - 120, 50, 120); cr.set_source_rgb(.35, .2, .1); cr.fill()
    fire = min(1, .25 + t / 7) * (1 - .6 * max(0, (t - 55) / 8))
    rnd = random.Random(int(t * 15))
    for i in range(int(40 * fire)):                                 # flames
        fx = tx + rnd.uniform(-200, 200) * fire; fy = ty - 120 - rnd.uniform(0, 1000) * fire
        r = rnd.uniform(30, 90) * fire
        cr.move_to(fx - r * .6, fy); cr.curve_to(fx - r * .6, fy - r, fx, fy - r * 1.8, fx, fy - r * 2.2); cr.curve_to(fx, fy - r * 1.8, fx + r * .6, fy - r, fx + r * .6, fy)
        cr.set_source_rgba(1, rnd.uniform(.35, .8), .1, .8); cr.fill()
    if fire > .8:                                                   # flames rolling along the ceiling
        for i in range(10):
            cr.arc(tx + i * 70 * fire, ceil + 30 + 20 * math.sin(t * 6 + i), 45, 0, 2 * math.pi); cr.set_source_rgba(1, .5, .1, .7); cr.fill()
    smoke = min(1, max(0, (t - 8) / 40))                            # black layer coming down from the ceiling
    sb = ceil + smoke * (floor - ceil - 250)
    g = cairo.LinearGradient(0, 0, 0, sb + 80); g.add_color_stop_rgba(0, .05, .05, .06, .97); g.add_color_stop_rgba(.85, .1, .1, .12, .92); g.add_color_stop_rgba(1, .1, .1, .12, 0)
    cr.set_source(g); cr.rectangle(0, 0, W, sb + 80); cr.fill()
    low = p.get('y', 0)                                             # 0 = standing, 1 = crawling
    x = 560 + 140 * low
    if low < .5:
        P.person(cr, x, floor, 1.0, face=p['face'], top='#c1121f', pants='#1f2b3a', hair='short', arm='up' if t < 6 else 'down', look=-1)
    else:
        cr.save(); cr.translate(x, floor - 60); cr.rotate(-math.pi / 2.3); cr.translate(-x, -(floor - 60))
        P.person(cr, x, floor - 60, .85, face=p['face'], top='#c1121f', pants='#1f2b3a', hair='short', arm='point')
        cr.restore()
    _vignette(cr, p.get('dark', 0))


SCENES.update({'decompression': decompression, 'skydive': skydive, 'rocket': rocket, 'avalanche': avalanche, 'treefire': treefire})


def earthquake(cr, t, p):
    """living room side view: frame 0 = the first jolt (glass rattles on the table, lamp swings); from ~5 s the room shakes hard
    (p['strain'] = shaking 0..1); p['y'] = 0 standing .. 1 under the table holding its leg; the bookcase topples at p['flail'] > .5"""
    ceil, floor = 380, 1500
    sh = p.get('strain', 0)
    dx = sh * 26 * math.sin(t * 31) + sh * 12 * math.sin(t * 47); dy = sh * 10 * math.sin(t * 39)
    cr.save(); cr.translate(dx, dy)
    cr.set_source_rgb(.90, .86, .78); cr.rectangle(-60, ceil, W + 120, floor - ceil); cr.fill()
    cr.set_source_rgb(.50, .34, .22); cr.rectangle(-60, floor, W + 120, H - floor + 60); cr.fill()
    cr.set_source_rgb(.82, .78, .70); cr.rectangle(-60, -60, W + 120, ceil + 60); cr.fill()
    cr.rectangle(120, 560, 300, 320); cr.set_source_rgb(.55, .78, .95); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(10); cr.stroke()  # window
    cr.move_to(270, 560); cr.line_to(270, 880); cr.move_to(120, 720); cr.line_to(420, 720); cr.set_line_width(6); cr.stroke()
    if sh > .3:                                                     # cracks in the wall
        cr.move_to(640, ceil); cr.line_to(610, 520); cr.line_to(660, 600); cr.line_to(625, 700); cr.set_source_rgba(*P.INK, min(1, sh)); cr.set_line_width(5); cr.stroke()
    lx = 540; ang = .5 * sh * math.sin(t * 5) + (.08 * math.sin(t * 9) if t < 5 else 0)           # hanging lamp
    ex, ey = lx + 220 * math.sin(ang), ceil + 220 * math.cos(ang)
    cr.move_to(lx, ceil); cr.line_to(ex, ey); cr.set_source_rgb(*P.INK); cr.set_line_width(4); cr.stroke()
    cr.move_to(ex - 60, ey + 50); cr.line_to(ex - 25, ey); cr.line_to(ex + 25, ey); cr.line_to(ex + 60, ey + 50); cr.close_path()
    cr.set_source_rgb(1, .8, .2); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
    fall = ease(max(0, p.get('flail', 0) - .5) * 2)                 # the bookcase (right) topples to the left
    bx, by = 960, floor
    cr.save(); cr.translate(bx, by); cr.rotate(-fall * math.pi / 2 * .93 + (1 - fall) * .03 * sh * math.sin(t * 13))
    cr.rectangle(-90, -620, 180, 620); cr.set_source_rgb(.60, .40, .24); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6); cr.stroke()
    rnd = random.Random(8)
    for k in range(4):
        cr.move_to(-90, -150 - k * 150); cr.line_to(90, -150 - k * 150); cr.stroke()
        for j in range(5):
            cr.rectangle(-78 + j * 32, -150 - k * 150 - rnd.uniform(80, 120), 24, rnd.uniform(80, 115) - 4)
            cr.set_source_rgb(*rnd.choice(((.85, .25, .2), (.2, .45, .8), (.95, .75, .2), (.3, .65, .35)))); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(3); cr.stroke()
    cr.restore()
    if fall > .95:                                                  # books on the floor + dust
        rnd = random.Random(9)
        for j in range(9):
            cr.rectangle(420 + j * 48 + rnd.uniform(-10, 10), floor - 26, 40, 26); cr.set_source_rgb(*rnd.choice(((.85, .25, .2), (.2, .45, .8), (.95, .75, .2)))); cr.fill()
    tx, ty = 560, floor                                             # the table
    cr.rectangle(tx - 260, ty - 300, 520, 36); cr.set_source_rgb(.45, .30, .18); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6); cr.stroke()
    for lx_ in (tx - 230, tx + 200):
        cr.rectangle(lx_, ty - 264, 30, 264); cr.set_source_rgb(.45, .30, .18); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.stroke()
    jig = (3 + 9 * sh) * math.sin(t * 40)                           # the rattling glass on the table
    gx = tx + 120 + jig
    cr.move_to(gx - 22, ty - 300); cr.line_to(gx - 28, ty - 380); cr.line_to(gx + 28, ty - 380); cr.line_to(gx + 22, ty - 300); cr.close_path()
    cr.set_source_rgba(.75, .9, 1, .8); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(4); cr.stroke()
    if t < 5:
        for k in range(3):
            cr.arc(gx, ty - 340, 50 + k * 22 + 10 * math.sin(t * 20), -2.4, -.7); cr.set_source_rgba(*P.INK, .5); cr.set_line_width(4); cr.stroke()
    low = p.get('y', 0)
    if low < .3:
        P.person(cr, 300, floor, 1.0, face=p['face'], top='#3d7be0', pants='#1f2b3a', hair='short', arm='up' if sh > .4 else 'down', look=-1)
    elif low < .7:                                                  # dropping to the knees
        P.person(cr, 330, floor, .85, face=p['face'], top='#3d7be0', pants='#1f2b3a', hair='short', sitting=True, legs=False, arm='up', look=-1)
    else:                                                           # under the table, on the knees, one arm over the neck
        cr.save(); cr.translate(tx + 20, floor - 20); cr.rotate(-math.pi / 2.6); cr.translate(-(tx + 20), -(floor - 20))
        P.person(cr, tx + 20, floor - 20, .72, face=p['face'], top='#3d7be0', pants='#1f2b3a', hair='short', arm='up')
        cr.restore()
    cr.restore()
    if sh > .5:                                                     # dust in the air
        rnd = random.Random(int(t * 10))
        for i in range(25):
            cr.arc(rnd.uniform(0, W), rnd.uniform(ceil, floor), rnd.uniform(3, 9), 0, 2 * math.pi); cr.set_source_rgba(.7, .65, .55, .5 * sh); cr.fill()
    _vignette(cr, p.get('dark', 0))


def _bear(cr, x, y, s, t, stand=0.0, walk=0.0, facing=-1, sniff=0.0):
    """side-view brown bear, feet at y; stand 0..1 rears up on the hind legs; walk = leg swing speed"""
    cr.save(); cr.translate(x, y); cr.scale(s * facing * -1, s)     # drawn facing left (towards -x)
    BR, DK, MZ = (.45, .28, .15), (.30, .18, .09), (.82, .66, .45)
    def blob(cx, cy, rx, ry, c):
        cr.save(); cr.translate(cx, cy); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6 / s); cr.stroke()
    sw = math.sin(t * 6) * 30 * walk
    if stand > .5:                                                  # upright on the hind legs, sniffing the air
        for lx in (-50, 50):
            cr.rectangle(lx - 30, -130, 60, 130); cr.set_source_rgb(*DK); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6 / s); cr.stroke()
        blob(0, -290, 120, 200, BR)
        for sx in (-1, 1):                                          # front paws hanging
            cr.save(); cr.translate(sx * 95, -400); cr.rotate(-sx * .5); cr.rectangle(-24, 0, 48, 120); cr.set_source_rgb(*BR); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.stroke(); cr.restore()
        hy = -540 + 6 * math.sin(t * 5)
        blob(0, hy, 80, 72, BR)
        for ex in (-55, 55): blob(ex, hy - 60, 22, 22, BR)
        blob(-40, hy + 22, 42, 30, MZ); cr.arc(-75, hy + 14, 11, 0, 2 * math.pi); cr.set_source_rgb(*P.INK); cr.fill()
        for ex in (-30, 25): cr.arc(ex, hy - 18, 8, 0, 2 * math.pi); cr.fill()
        cr.restore(); return
    cr.save()
    for k, lx in enumerate((-150, -60, 90, 170)):                   # legs
        a = sw if k % 2 else -sw
        cr.save(); cr.translate(lx, -120); cr.rotate(math.radians(a))
        cr.rectangle(-28, 0, 56, 125); cr.set_source_rgb(*(DK if k in (1, 3) else BR)); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6 / s); cr.stroke()
        cr.restore()
    blob(10, -200, 210, 120, BR)                                    # body + shoulder hump
    blob(-110, -275, 90, 60, BR)
    hy = -240 + 18 * sniff * math.sin(t * 8)
    blob(-235, hy, 78, 70, BR)                                      # head
    for ex in (-265, -200): blob(ex, hy - 62, 22, 22, BR)          # ears
    blob(-300, hy + 18, 42, 30, MZ)                                 # muzzle
    cr.arc(-335, hy + 8, 11, 0, 2 * math.pi); cr.set_source_rgb(*P.INK); cr.fill()
    cr.arc(-262, hy - 18, 8, 0, 2 * math.pi); cr.fill()
    cr.restore(); cr.restore()


def bearwalk(cr, t, p):
    """forest path: you (left) and a brown bear (right); p['y'] = distance in m (bear moves closer when it drops); p['flail']:
    0 bear on four legs, ~.5 rears up on hind legs, 1 you lie flat on your stomach, hands on the neck (play dead)"""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .55, .75, .88); g.add_color_stop_rgb(.5, .78, .88, .86)
    cr.set_source(g); cr.paint()
    rnd = random.Random(4)
    for layer, (col, base, hgt) in enumerate((((.24, .42, .30), 900, 420), ((.16, .32, .22), 1050, 520))):
        for i in range(9):
            px = rnd.uniform(-60, W + 60); ph = hgt * rnd.uniform(.7, 1.1)
            cr.move_to(px, base - ph); cr.line_to(px - 90, base); cr.line_to(px + 90, base); cr.close_path(); cr.set_source_rgb(*col); cr.fill()
    cr.rectangle(0, 1050, W, H - 1050); cr.set_source_rgb(.36, .52, .26); cr.fill()
    cr.move_to(0, 1700); cr.curve_to(400, 1500, 700, 1300, W, 1180); cr.line_to(W, 1300); cr.curve_to(700, 1420, 400, 1640, 0, 1900); cr.close_path()
    cr.set_source_rgb(.72, .62, .45); cr.fill()                    # the path
    flail = p.get('flail', 0); dist = p.get('y', 30)
    stand = max(0, 1 - abs(flail - .5) * 6) if flail < .7 else 0
    bx = 740 + 7 * dist                                             # 30 m = right edge, 2 m = right next to you
    running = 0 if dist > 25 or dist < 3 else 1
    bs = .9 + .25 * (1 - dist / 30)
    if flail > .8:                                                  # you lie flat, the bear sniffs over you
        x, y = 300, 1500
        cr.save(); cr.translate(x, y); cr.rotate(math.pi / 2); cr.translate(-x, -y)
        P.person(cr, x, y, .95, face=p['face'], top='#2a9d8f', pants='#1f2b3a', hair='short', arm='up')
        cr.rectangle(x + 20, y - 350, 70, 160); cr.set_source_rgb(.85, .45, .15); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()  # backpack
        cr.restore()
        _bear(cr, max(bx, 900), 1480, 1.0, t, sniff=1.0 if dist < 6 else 0, walk=.3 if dist >= 6 else 0, facing=-1 if dist < 6 else 1)
    else:
        P.person(cr, 280, 1560, 1.05, face=p['face'], top='#2a9d8f', pants='#1f2b3a', hair='short',
                 arm='up' if 11 < t < 17 else 'down', breath=p.get('strain', 0) * math.sin(t * 9) * 4)
        cr.rectangle(310, 1180, 60, 150); cr.set_source_rgb(.85, .45, .15); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
        _bear(cr, bx, 1540 - 300 * (dist / 30), bs * (1 - .35 * dist / 30), t, stand=stand, walk=running, facing=-1)
    _vignette(cr, p.get('dark', 0))


SCENES.update({'earthquake': earthquake, 'bearwalk': bearwalk})


def _car_top(cr, x, y, yaw, brake=0.0, col=(.86, .18, .16)):
    """top-down car, centre x,y, nose up; yaw in degrees (+ = nose to the right)"""
    cr.save(); cr.translate(x, y); cr.rotate(math.radians(yaw))
    for wx, wy in ((-92, -100), (92, -100), (-92, 100), (92, 100)):          # wheels
        P.rrect(cr, wx - 18, wy - 36, 36, 72, 10); cr.set_source_rgb(.08, .08, .1); cr.fill()
    P.rrect(cr, -85, -170, 170, 340, 46); cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(7); cr.stroke()
    P.rrect(cr, -66, -92, 132, 60, 16); cr.set_source_rgb(.55, .75, .9); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()  # windscreen
    P.rrect(cr, -62, -26, 124, 110, 18); cr.set_source_rgb(col[0] * .8, col[1] * .8, col[2] * .8); cr.fill_preserve(); cr.stroke()  # roof
    P.rrect(cr, -60, 92, 120, 40, 12); cr.set_source_rgb(.55, .75, .9); cr.fill_preserve(); cr.stroke()   # rear window
    for sx in (-1, 1):
        cr.arc(sx * 55, -160, 14, 0, 2 * math.pi); cr.set_source_rgb(1, .96, .7); cr.fill()                     # headlights
        P.rrect(cr, sx * 55 - 22, 160, 44, 14, 5); cr.set_source_rgb(.5 + .5 * brake, .05, .05); cr.fill()      # rear lights
        if brake > .1:
            g = cairo.RadialGradient(sx * 55, 170, 4, sx * 55, 170, 90); g.add_color_stop_rgba(0, 1, .1, .1, .55 * brake); g.add_color_stop_rgba(1, 1, 0, 0, 0)
            cr.set_source(g); cr.arc(sx * 55, 170, 90, 0, 2 * math.pi); cr.fill()
    cr.restore()


def blackice(cr, t, p):
    """bridge at dawn, seen from above; you drive up the screen at the speed of the 'speed' extra (km/h) over glossy black ice.
    extra: speed (km/h), yaw (deg, + nose right), lat (px from lane centre), gaze (-1 off, 0 at the guardrail, 1 down the road),
    steer (deg of the steering wheel), brake 0..1, inset (0 driver, 1 ABS pedal, 2 NO ABS pedal, 3 dry-vs-ice stopping bars),
    side (0..1: cross-fade to the side view of the bridge with cold air from above and below)"""
    x_ = p['x']; ep = p['ep']; sec = min(t, ep['seconds'])
    sp = ep.get('extra', {}).get('speed', [[0, 80]])
    roll = sum(kf(sp, k * .1) for k in range(int(sec * 10))) * .1 / 3.6 * 22      # metres driven * 22 px
    side = x_.get('side', 0)
    if side < 1:
        cr.set_source_rgb(.12, .22, .32); cr.paint()                                 # the river far below
        rnd = random.Random(2)
        for i in range(26):                                                          # ripples drift with the scroll
            rx = rnd.uniform(0, W); ry = (rnd.uniform(0, H) + roll * .35) % H
            cr.move_to(rx - 40, ry); cr.curve_to(rx - 15, ry - 10, rx + 15, ry + 10, rx + 40, ry); cr.set_source_rgba(.6, .75, .85, .35); cr.set_line_width(4); cr.stroke()
        L, R = 260, 820
        cr.rectangle(L - 30, 0, R - L + 60, H); cr.set_source_rgb(.62, .63, .66); cr.fill()      # bridge deck edges
        cr.rectangle(L, 0, R - L, H); cr.set_source_rgb(.22, .23, .26); cr.fill()                # asphalt
        for xr in (L - 30, R + 18):                                                  # guardrails with posts
            cr.rectangle(xr, 0, 12, H); cr.set_source_rgb(.85, .86, .88); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(3); cr.stroke()
            for k in range(-1, 14):
                yy = (k * 160 + roll) % (H + 160) - 80
                cr.rectangle(xr - 6, yy, 24, 22); cr.set_source_rgb(.5, .52, .55); cr.fill()
        for k in range(-1, 12):                                                      # dashed centre line
            yy = (k * 200 + roll) % (H + 200) - 100
            cr.rectangle(536, yy, 10, 100); cr.set_source_rgb(.92, .92, .9); cr.fill()
        rnd = random.Random(7)
        cr.save(); cr.rectangle(L, 0, R - L, H); cr.clip()
        for i in range(11):                                                          # black ice: glossy, almost invisible patches
            ix = rnd.uniform(L + 30, R - 30); iy = (rnd.uniform(0, H + 400) + roll) % (H + 400) - 200; iw = rnd.uniform(120, 260)
            cr.save(); cr.translate(ix, iy); cr.scale(iw, iw * .45); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(.30, .38, .48, .45); cr.fill()
            for j in range(3):
                cr.move_to(ix - iw * .5 + j * 30, iy - 8 + j * 10); cr.line_to(ix - iw * .1 + j * 30, iy - 20 + j * 10)
                cr.set_source_rgba(1, 1, 1, .35 + .15 * math.sin(t * 3 + i + j)); cr.set_line_width(4); cr.stroke()
        cr.restore()
        cx, cy = 680 + x_.get('lat', 0), 1080
        yaw = x_.get('yaw', 0) + (1.5 * math.sin(t * 9) if 5 < t < 11 else 0)
        if yaw > 4:                                                                  # sliding tyre marks behind the rear
            for sx in (-1, 1):
                cr.move_to(cx + sx * 80, cy + 120); cr.curve_to(cx + sx * 80 - yaw * 2, cy + 300, cx + sx * 80 - yaw * 4, cy + 450, cx - yaw * 5 + sx * 80, cy + 640)
                cr.set_source_rgba(.75, .85, .95, .45); cr.set_line_width(14); cr.stroke()
        gz = x_.get('gaze', -1)
        if gz > -.5:                                                                 # where your eyes go
            hx, hy = cx + 150 * math.sin(math.radians(yaw)), cy - 150 * math.cos(math.radians(yaw))
            tx_, ty_ = (R + 24, cy - 260) if gz < .5 else (680, 800)
            col = (1, .25, .2) if gz < .5 else (.3, 1, .45)
            cr.set_dash([26, 18], -t * 80); cr.move_to(hx, hy); cr.line_to(tx_, ty_); cr.set_source_rgb(*col); cr.set_line_width(9); cr.stroke(); cr.set_dash([])
            cr.arc(tx_, ty_, 34 + 6 * math.sin(t * 8), 0, 2 * math.pi); cr.set_source_rgb(*col); cr.set_line_width(8); cr.stroke()
            if gz < .5:
                for s_ in (-1, 1): cr.move_to(tx_ - 20, ty_ - 20 * s_); cr.line_to(tx_ + 20, ty_ + 20 * s_); cr.stroke()
        _car_top(cr, cx, cy, yaw, x_.get('brake', 0))
        if t < 5:                                                                    # frame 0: point at the ice right in front of you
            u = (t * 1.5) % 1
            cr.save(); cr.translate(680, 820); cr.scale(1, .45); cr.arc(0, 0, 120 + 60 * u, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(1, .85, .2, 1 - u); cr.set_line_width(8); cr.stroke()
        # inset (left, over the river): the driver / the pedal / the stopping bars
        ix, iy, ir = 175, 1060, 140
        mode = int(round(x_.get('inset', 0)))
        cr.arc(ix, iy, ir, 0, 2 * math.pi); cr.set_source_rgb(.95, .93, .88); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(8); cr.stroke()
        cr.save(); cr.arc(ix, iy, ir - 4, 0, 2 * math.pi); cr.clip()
        if mode == 0:
            P.person(cr, ix, iy + 340 * .62 + 40, .62, face=p['face'], top='#2f6fd6', pants='#1f2b3a', hair='short', arm='up', legs=False,
                     breath=p.get('strain', 0) * math.sin(t * 10) * 4, sweat=5 < t < 35)
            st = math.radians(x_.get('steer', 0) + (14 * math.sin(t * 7) if 5 < t < 11 else 0))
            cr.save(); cr.translate(ix, iy + 95); cr.rotate(st)
            cr.arc(0, 0, 70, 0, 2 * math.pi); cr.set_source_rgb(*P.INK); cr.set_line_width(14); cr.stroke()
            cr.move_to(-70, 0); cr.line_to(70, 0); cr.move_to(0, 0); cr.line_to(0, 70); cr.set_line_width(10); cr.stroke()
            cr.restore()
        elif mode in (1, 2):
            press = (.95 if mode == 1 else .35 + .1 * math.sin(t * 6))
            cr.set_source_rgb(.3, .3, .32); cr.rectangle(ix - 140, iy + 85, 280, 70); cr.fill()                 # car floor
            py0 = iy + 5 + 45 * press                                                                           # pedal on its arm
            cr.move_to(ix + 40, iy - 150); cr.line_to(ix + 40, py0 - 20); cr.set_source_rgb(.25, .25, .27); cr.set_line_width(16); cr.stroke()
            P.rrect(cr, ix - 15, py0 - 24, 110, 48, 10); cr.set_source_rgb(.2, .2, .22); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
            for k in range(3): cr.move_to(ix - 5, py0 - 12 + k * 12); cr.line_to(ix + 85, py0 - 12 + k * 12); cr.set_source_rgb(.45, .45, .48); cr.set_line_width(3); cr.stroke()
            cr.move_to(ix - 150, iy - 140); cr.line_to(ix - 30, py0 - 60); cr.set_source_rgb(.12, .17, .23); cr.set_line_width(56); cr.stroke()   # your leg
            cr.save(); cr.translate(ix + 5, py0 - 40); cr.rotate(.25)                                                 # your shoe
            cr.move_to(-70, -30); cr.line_to(30, -30); cr.curve_to(80, -30, 95, 0, 90, 22); cr.line_to(-70, 22); cr.close_path()
            cr.set_source_rgb(.35, .22, .14); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
            cr.rectangle(-72, 22, 164, 10); cr.set_source_rgb(.1, .1, .1); cr.fill()
            cr.restore()
            if mode == 1:                                                                                       # ABS buzzing under the foot
                for k in range(3):
                    cr.move_to(ix + 110 + k * 10, py0 - 30 + k * 4); cr.line_to(ix + 125 + k * 10, py0 + 20); cr.set_source_rgb(.1, .55, .2); cr.set_line_width(4); cr.stroke()
            font(cr, 36); lab = 'ABS' if mode == 1 else ('NO ABS' if p['lang'] == 'en' else 'BEZ ABS'); e = cr.text_extents(lab)
            P.rrect(cr, ix - e[4] / 2 - 12, iy + 66, e[4] + 24, 48, 10); cr.set_source_rgb(*((.1, .55, .2) if mode == 1 else (.85, .15, .12))); cr.fill()
            cr.move_to(ix - e[4] / 2, iy + 103); cr.set_source_rgb(1, 1, 1); cr.show_text(lab)
        else:
            for k, (lab, val, col) in enumerate(((('DRY' if p['lang'] == 'en' else 'SUCHO'), 1, (.3, .6, .3)), (('ICE' if p['lang'] == 'en' else 'ĽAD'), 10, (.3, .55, .9)))):
                bx = ix - 70 + k * 80; h_ = 16 * val * min(1, (t - 47) / 1.5 if t > 47 else 1)
                cr.rectangle(bx, iy + 70 - h_, 56, h_); cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(4); cr.stroke()
                font(cr, 26); e = cr.text_extents(lab); cr.move_to(bx + 28 - e[4] / 2, iy + 104); cr.set_source_rgb(*P.INK); cr.show_text(lab)
            font(cr, 44); cr.move_to(ix - 92, iy - 10); cr.set_source_rgb(.85, .15, .12); cr.show_text('10×')
        cr.restore()
    if side > 0:                                                                     # side view: why the bridge freezes first
        cr.push_group()
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .55, .66, .80); g.add_color_stop_rgb(1, .82, .88, .94)
        cr.set_source(g); cr.paint()
        dy = 1080
        cr.rectangle(0, dy + 20, 220, H); cr.set_source_rgb(.45, .32, .22); cr.fill()               # earth under the normal road (keeps warmth)
        cr.rectangle(W - 220, dy + 20, 220, H); cr.fill()
        for xx in (0, W - 220):
            g = cairo.LinearGradient(0, dy + 20, 0, dy + 400); g.add_color_stop_rgba(0, 1, .55, .2, .45); g.add_color_stop_rgba(1, 1, .55, .2, 0)
            cr.set_source(g); cr.rectangle(xx, dy + 20, 220, 380); cr.fill()
        cr.rectangle(220, 1420, W - 440, H); cr.set_source_rgb(.14, .30, .45); cr.fill()          # river
        cr.rectangle(0, dy, W, 40); cr.set_source_rgb(.25, .25, .28); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
        cr.rectangle(220, dy, W - 440, 40); cr.set_source_rgb(.62, .76, .88); cr.fill_preserve(); cr.stroke()   # icy deck
        for px_ in (420, 660):
            cr.rectangle(px_, dy + 40, 40, 380); cr.set_source_rgb(.62, .63, .66); cr.fill_preserve(); cr.stroke()
        u = (t * .8) % 1
        for k in range(4):                                                            # cold air from above and from below
            ax = 290 + k * 150
            for y0, y1 in ((dy - 300 + 80 * u, dy - 60 + 80 * u), (dy + 330 - 80 * u, dy + 90 - 80 * u)):
                cr.move_to(ax, y0); cr.line_to(ax, y1); cr.set_source_rgba(.15, .45, .95, .9); cr.set_line_width(12); cr.stroke()
                d_ = 1 if y1 > y0 else -1
                cr.move_to(ax - 22, y1 - 26 * d_); cr.line_to(ax, y1); cr.line_to(ax + 22, y1 - 26 * d_); cr.stroke()
        rnd = random.Random(int(t * 3))
        for i in range(30):
            cr.arc(rnd.uniform(0, W), rnd.uniform(600, 1400), rnd.uniform(3, 7), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
        cr.save(); cr.translate(110 + 8 * (t - 53), dy - 4); cr.scale(.8, .8)                    # your car, slowly, before the bridge
        P.rrect(cr, -120, -90, 240, 70, 20); cr.set_source_rgb(.86, .18, .16); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6); cr.stroke()
        P.rrect(cr, -70, -140, 130, 60, 18); cr.set_source_rgb(.55, .75, .9); cr.fill_preserve(); cr.stroke()
        for wx in (-70, 70): cr.arc(wx, -20, 26, 0, 2 * math.pi); cr.set_source_rgb(.08, .08, .1); cr.fill()
        cr.restore()
        cr.pop_group_to_source(); cr.paint_with_alpha(side)
    _vignette(cr, p.get('dark', 0))


def _hiker(cr, x, y, s, face, t, arm='down', sit=False, scarf=0.0, walk=0.0):
    """you in an orange winter jacket and beanie; scarf 0..1 pulls a scarf over the face"""
    bob = 6 * abs(math.sin(t * 5)) * walk
    P.person(cr, x, y - bob, s, face=face, top='#f07a1a', pants='#2a3550', hair='cap', hair_col='#1f6fb5', arm=arm,
             sitting=sit, legs=not sit, breath=2 * math.sin(t * 3))
    if scarf > .02:
        hy = y - bob - s * ((120 if sit else 150) + (0 if sit else 170) + 78 - 10)      # head centre
        cr.save(); cr.rectangle(x - 100 * s, hy + 8 * s, 200 * s, 90 * s * scarf); cr.clip()
        cr.arc(x, hy, 80 * s, 0, 2 * math.pi); cr.set_source_rgb(.75, .12, .15); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(6 * s); cr.stroke()
        cr.restore()


def whiteout(cr, t, p):
    """caught in a whiteout on an open mountain ridge. extra: fog 0..1 (how white), walk 0..1, map 0..1 (top-down view of your
    footprints going round in a circle), phone 0..1, crouch 0..1 (dug into the snow behind a rock, out of the wind), scarf 0..1,
    rescue 0..1 (headlamps of the rescuers appear)"""
    x_ = p['x']; fog = x_.get('fog', .8); lang = p['lang']
    cr.set_source_rgb(.72, .76, .82); cr.paint()
    crouch = x_.get('crouch', 0)
    # faint ground: a slope you can barely see
    cr.move_to(0, 1300); cr.curve_to(300, 1250, 700, 1340, W, 1280); cr.line_to(W, H); cr.line_to(0, H); cr.close_path()
    cr.set_source_rgb(.84, .86, .90); cr.fill()
    if fog < .7:                                                                  # before the whiteout: ridge and trail pole
        cr.move_to(0, 1000); cr.line_to(260, 820); cr.line_to(520, 940); cr.line_to(820, 760); cr.line_to(W, 900); cr.line_to(W, 1300); cr.line_to(0, 1300)
        cr.close_path(); cr.set_source_rgba(.55, .6, .68, 1 - fog); cr.fill()
    pole_a = max(0, 1 - fog) * (1 if t < 17 else 0) + (.25 * (1 - abs(math.sin(t * .9))) if 11 < t < 17 else 0)
    if pole_a > 0:                                                                # red-white trail pole far right, fading
        for k in range(6):
            cr.rectangle(930, 1060 + k * 40, 22, 40); cr.set_source_rgba(*((.85, .15, .15) if k % 2 == 0 else (1, 1, 1)), pole_a); cr.fill()
    if crouch > 0:                                                                # rock + snow wall you dig in behind
        cr.move_to(520, 1370); cr.curve_to(530, 1200, 620, 1110, 720, 1120); cr.curve_to(820, 1130, 860, 1260, 870, 1370); cr.close_path()
        cr.set_source_rgba(.45, .47, .52, crouch); cr.fill_preserve(); cr.set_source_rgba(*P.INK, crouch); cr.set_line_width(7); cr.stroke()
        cr.move_to(560, 1180); cr.curve_to(620, 1130, 720, 1120, 800, 1150); cr.set_source_rgba(1, 1, 1, crouch); cr.set_line_width(26); cr.stroke()  # snow cap
    walk = x_.get('walk', 0)
    hx = 470 + 70 * min(1, max(0, (t - 11) / 6)) * walk if crouch < .5 else 430
    arm = 'point' if x_.get('phone', 0) > .5 else ('up' if t < 5 else 'down')
    if crouch < .5:
        _hiker(cr, hx, 1520, 1.0, p['face'], t, arm=arm, scarf=x_.get('scarf', 0), walk=walk)
    else:
        _hiker(cr, 400, 1370, 1.0, p['face'], t, arm='down', sit=True, scarf=x_.get('scarf', 0))
        cr.move_to(200, 1372); cr.curve_to(260, 1290, 480, 1290, 540, 1372); cr.close_path(); cr.set_source_rgb(.95, .96, .99); cr.fill_preserve()  # snow hollow lip
        cr.set_source_rgb(.6, .65, .72); cr.set_line_width(4); cr.stroke()
        if t > 52:                                                               # wiggle fingers and toes: little motion marks at the hands
            for sx in (-1, 1):
                for k in range(3):
                    a_ = -1.2 + k * .5 + .2 * math.sin(t * 14)
                    cr.move_to(400 + sx * 78 + math.cos(a_) * 20 * sx, 1190 + math.sin(a_) * 20); cr.line_to(400 + sx * 78 + math.cos(a_) * 38 * sx, 1190 + math.sin(a_) * 38)
                    cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
    if x_.get('phone', 0) > .02:                                                  # the phone and the number you call
        a_ = min(1, x_.get('phone', 0) * 1.5)
        px_, py_ = hx + 52 + 126, 1520 - 170 - 150 + 30 - 8
        P.rrect(cr, px_ - 26, py_ - 50, 52, 96, 10); cr.set_source_rgba(.1, .1, .12, a_); cr.fill()
        P.rrect(cr, px_ - 20, py_ - 42, 40, 76, 6); cr.set_source_rgba(.5, .9, .6, a_); cr.fill()
        for k in range(3):
            cr.arc(px_, py_ - 50, 40 + k * 24 + 8 * ((t * 2) % 1), -2.4, -.7); cr.set_source_rgba(*P.INK, a_ * .7); cr.set_line_width(5); cr.stroke()
        txt = '112' if lang == 'sk' else '112 / 911'; font(cr, 64); e = cr.text_extents(txt)
        bx = min(W - 60 - e[4], px_ - e[4] / 2)
        P.rrect(cr, bx - 24, 820, e[4] + 48, 96, 22); cr.set_source_rgba(.1, .55, .2, a_); cr.fill()
        cr.move_to(bx, 890); cr.set_source_rgba(1, 1, 1, a_); cr.show_text(txt)
    resc = x_.get('rescue', 0)
    if resc > 0:                                                                  # headlamps of the rescuers in the white
        for k, lx in enumerate((900, 990)):
            ly = 1000 + 8 * math.sin(t * 3 + k)
            g = cairo.RadialGradient(lx, ly, 2, lx, ly, 70); g.add_color_stop_rgba(0, 1, .95, .6, resc); g.add_color_stop_rgba(1, 1, .95, .6, 0)
            cr.set_source(g); cr.arc(lx, ly, 70, 0, 2 * math.pi); cr.fill()
    # the whiteout itself: white veil + snow driven sideways
    cr.set_source_rgba(.92, .94, .97, .30 * fog * (1 - .5 * crouch)); cr.paint()
    rnd = random.Random(11)
    wind = 900 * (1 - .4 * crouch)
    for i in range(int(90 * fog) + 20):
        sy = rnd.uniform(600, H); sp = rnd.uniform(.7, 1.3) * wind; L = rnd.uniform(30, 90)
        sx = (rnd.uniform(0, W + 400) + t * sp) % (W + 400) - 200
        cr.move_to(sx, sy + 8 * math.sin(t * 4 + i)); cr.line_to(sx - L, sy + 8 * math.sin(t * 4 + i) - 6)
        cr.set_source_rgba(1, 1, 1, .9); cr.set_line_width(rnd.uniform(4, 8)); cr.stroke()
    mp = x_.get('map', 0)
    if mp > 0:                                                                    # top-down: your footprints go round in a circle
        cr.push_group()
        cr.set_source_rgb(.80, .84, .90); cr.paint()
        rnd = random.Random(5)
        for i in range(70):
            cr.arc(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), 0, 2 * math.pi); cr.set_source_rgba(.75, .8, .88, .7); cr.fill()
        cx, cy, R = 560, 1060, 250
        prog = min(1, max(0, (t - 17.5) / 9.5))                                    # one loop in ~9.5 s
        n = int(60 * prog)
        sx0, sy0 = cx, cy + R
        cr.move_to(sx0 - 40, sy0 + 40); cr.line_to(sx0 - 40, sy0 - 40); cr.set_source_rgb(*P.INK); cr.set_line_width(6); cr.stroke()   # start flag
        cr.move_to(sx0 - 40, sy0 - 40); cr.line_to(sx0 + 10, sy0 - 25); cr.line_to(sx0 - 40, sy0 - 10); cr.close_path(); cr.set_source_rgb(.85, .15, .15); cr.fill()
        # where you THINK you walk: straight ahead
        cr.set_dash([20, 16]); cr.move_to(sx0, sy0); cr.line_to(sx0 + 420, sy0 - 40); cr.set_source_rgba(.2, .6, .25, .8); cr.set_line_width(6); cr.stroke(); cr.set_dash([])
        for k in range(n):
            a_ = math.pi / 2 - k / 60 * 2 * math.pi * 1.02                            # counter-clockwise from the bottom
            fx, fy = cx + R * math.cos(a_) + (8 if k % 2 else -8) * math.cos(a_), cy + R * math.sin(a_) + (8 if k % 2 else -8) * math.sin(a_)
            cr.save(); cr.translate(fx, fy); cr.rotate(a_); cr.scale(1, .6); cr.arc(0, 0, 13, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgb(.35, .4, .5); cr.fill()
        a_ = math.pi / 2 - n / 60 * 2 * math.pi * 1.02                             # you, from above: beanie + shoulders
        ux, uy = cx + R * math.cos(a_), cy + R * math.sin(a_)
        cr.save(); cr.translate(ux, uy); cr.rotate(a_)
        P.rrect(cr, -30, -55, 60, 110, 24); cr.set_source_rgb(.94, .48, .1); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.set_line_width(5); cr.stroke()
        cr.arc(0, 0, 30, 0, 2 * math.pi); cr.set_source_rgb(.12, .44, .71); cr.fill_preserve(); cr.set_source_rgb(*P.INK); cr.stroke()
        cr.restore()
        if t > 23:                                                                # the size: under 20 m across
            a2 = min(1, (t - 23) / .6)
            cr.move_to(cx - R, cy); cr.line_to(cx + R, cy); cr.set_source_rgba(.85, .15, .15, a2); cr.set_line_width(7); cr.stroke()
            for ex_ in (cx - R, cx + R): cr.move_to(ex_, cy - 22); cr.line_to(ex_, cy + 22); cr.stroke()
            lab = '< 20 m'; font(cr, 56); e = cr.text_extents(lab)
            P.rrect(cr, cx - e[4] / 2 - 18, cy - 92, e[4] + 36, 74, 16); cr.set_source_rgba(1, 1, 1, .9 * a2); cr.fill()
            cr.move_to(cx - e[4] / 2, cy - 35); cr.set_source_rgba(.85, .15, .15, a2); cr.show_text(lab)
        rnd = random.Random(12)
        for i in range(50):                                                       # snow blowing across the map
            sx = (rnd.uniform(0, W + 400) + t * 700) % (W + 400) - 200; sy = rnd.uniform(600, H)
            cr.move_to(sx, sy); cr.line_to(sx - 50, sy - 4); cr.set_source_rgba(1, 1, 1, .9); cr.set_line_width(5); cr.stroke()
        cr.pop_group_to_source(); cr.paint_with_alpha(mp)
    _vignette(cr, p.get('dark', 0))


SCENES.update({'blackice': blackice, 'whiteout': whiteout})


# ------------------------------------------------------------------ overlays
def clock_hud(cr, sec, total, lang, a=1.0, shown=None, series=None):
    sv = shown if shown is not None else sec; s = int(sv); m = s // 60; txt = f'{m}:{s % 60:02d}'
    pulse = 1 + .05 * max(0, 1 - (sv - s) * 5)            # a small tick on every new second
    cx, cy = W / 2, 330
    cr.save(); cr.translate(cx, cy); cr.scale(pulse, pulse); cr.translate(-cx, -cy)
    r = 175; cr.arc(cx, cy, r, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, .55 * a); cr.fill()
    cr.set_line_width(18); cr.arc(cx, cy, r - 14, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, .15 * a); cr.stroke()
    fr = min(1, sec / total)
    cr.arc(cx, cy, r - 14, -math.pi / 2, -math.pi / 2 + 2 * math.pi * fr); cr.set_source_rgba(*B.YELLOW, a); cr.stroke()
    outlined(cr, txt, cx, cy + 38, 120, col=(1, 1, 1, a), lw=10, a=a)
    cr.restore()
    font(cr, 34); lab = series or SERIES[lang]; e = cr.text_extents(lab)
    P.rrect(cr, cx - e[4] / 2 - 22, 548, e[4] + 44, 56, 14); cr.set_source_rgba(*B.YELLOW, a); cr.fill()
    cr.move_to(cx - e[4] / 2, 588); cr.set_source_rgba(.05, .05, .08, a); cr.show_text(lab)


def gauge(cr, g, val, x, y, lang, a=1.0):
    """compact live gauge: label, big number, bar"""
    w = 300; col = P.hexc(g.get('color', '#ffd24a'))[:3]
    P.rrect(cr, x, y, w, 150, 22); cr.set_source_rgba(0, 0, 0, .5 * a); cr.fill()
    font(cr, 30); cr.move_to(x + 22, y + 44); cr.set_source_rgba(1, 1, 1, .85 * a); cr.show_text(g['label'][lang])
    unit = g.get('unit', ''); unit = unit.get(lang, '') if isinstance(unit, dict) else unit
    raw = val; val = val * (g.get('mul') or {}).get(lang, 1) + (g.get('add') or {}).get(lang, 0)   # e.g. metres -> feet, °C -> °F
    shown = f"{val:,.0f}{unit}".replace(',', ' ' if lang == 'sk' else ',') if g.get('fmt') != 'pct' else f'{val * 100:.0f} %'
    font(cr, 58); cr.move_to(x + 22, y + 105); cr.set_source_rgba(*col, a); cr.show_text(shown)
    fr = min(1, max(0, raw / g.get('max', 1)))                 # bar from the raw value (max may be negative, e.g. -40 °C)
    P.rrect(cr, x + 22, y + 120, w - 44, 14, 7); cr.set_source_rgba(1, 1, 1, .18 * a); cr.fill()
    P.rrect(cr, x + 22, y + 120, max(14, (w - 44) * fr), 14, 7); cr.set_source_rgba(*col, a); cr.fill()


def tag_pop(cr, text, t, a=1.0):
    k = outback(t / .3); a *= ease(t / .1)
    if a <= 0: return
    cr.save(); cr.translate(W / 2, 700); cr.scale(max(.01, k), max(.01, k)); cr.translate(-W / 2, -700)
    font(cr, 60); e = cr.text_extents(text)
    P.rrect(cr, W / 2 - e[4] / 2 - 30, 650, e[4] + 60, 92, 20); cr.set_source_rgba(.85, .12, .15, .92 * a); cr.fill()
    cr.move_to(W / 2 - e[4] / 2, 718); cr.set_source_rgba(1, 1, 1, a); cr.show_text(text)
    cr.restore()


# ------------------------------------------------------------------ build
def render(ep, lang, out_dir, preview=False, stills=None):
    slug = ep['slug']; secs = ep['seconds']; seed = sum(map(ord, slug)); beats = ep['beats']
    tmp = os.path.join(out_dir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    starts, pcms, words = [], [], []
    t_free = 0.0
    for i, b in enumerate(beats):
        pcm, wb = E.voice(b['text'][lang], lang, os.path.join(tmp, f'v{i}.mp3'), preview)
        d = len(pcm) / SR if not preview else (wb[-1][1] if wb else 1)
        st = max(b['at'], t_free)                         # a line never starts before the previous one ended
        if st - b['at'] > .6: print(f'WARNING {lang} beat {i} late by {st - b["at"]:.1f}s: shorten the line', flush=True)
        starts.append(st); pcms.append(pcm); words += [(st + s_, st + e_, w) for s_, e_, w in wb]; t_free = st + d + .15
    if t_free > secs + .5: print(f'WARNING {lang}: voice runs to {t_free:.1f}s, past {secs}s', flush=True)
    epcm, ewb = E.voice(ep['ending'][lang], lang, os.path.join(tmp, 'vend.mp3'), preview)
    end_start = max(secs + .4, t_free + .2); edur = len(epcm) / SR if not preview else (ewb[-1][1] if ewb else 2)
    words += [(end_start + s_, end_start + e_, w) for s_, e_, w in ewb]
    total = end_start + edur + .5
    print(f'{lang}: {len(beats)} beats, {total:.1f}s', flush=True)
    emph = set(re.sub(r'\W', '', w).lower() for b in beats for x in b.get('emph', []) for w in x.split())
    n = int(total * SR) + SR; vt = np.zeros(n, np.float32)
    for st, pcm in zip(starts + [end_start], pcms + [epcm]):
        a = int(st * SR); vt[a:a + len(pcm)] += pcm[:max(0, n - a)]
    fx = np.zeros(n, np.float32)
    def add(name, at, g=1.0):
        s_ = WF.sfx(name); a = int(max(0, at) * SR); fx[a:a + len(s_)] += g * s_[:max(0, n - a)]
    for s in range(0, secs + 1): add('tick', s, .18 if s % 10 else .4)
    for i, b in enumerate(beats):
        for name in b.get('sfx', []) or ['whoosh']: add(name, b['at'], .7)
    add('thud', secs, 1.0)
    for name, at in ep.get('sfx_at', []): add(name, at, 1.0)
    env = np.convolve(np.abs(vt), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total + 1, ep.get('mood', 'tension'), seed)[:n]; mus = np.pad(mus, (0, n - len(mus)))
    mix = (vt + mus * (0.22 - 0.15 * env) + fx * 0.8)[:int(total * SR)]
    wav = os.path.join(tmp, 'mix.f32'); mix.astype(np.float32).tofile(wav)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    scene = SCENES[ep.get('scene', 'underwater')]; phs = E.phrases(words)

    def frame(t):
        sec = min(t, secs)
        face = kfs(ep.get('face', [[0, 'neutral']]), sec); strain = kf(ep.get('strain', [[0, 0]]), sec)
        scene(cr, t, {'face': face, 'strain': strain, 'y': kf(ep['pos'], sec) if ep.get('pos') else 1330,
                      'flail': kf(ep['flail'], sec) if ep.get('flail') else 0, 'dark': kf(ep['dark'], sec) if ep.get('dark') else 0,
                      'x': {k_: kf(v_, sec) for k_, v_ in ep.get('extra', {}).items()}, 'ep': ep, 'lang': lang})
        if t > secs:                                      # the 60th second: freeze-flash then the question
            u = t - secs; cr.set_source_rgba(1, 1, 1, max(0, .6 - u * 2)); cr.paint()
            cr.set_source_rgba(0, 0, 0, min(.55, u * .8)); cr.paint()
        clock_hud(cr, sec, secs, lang, shown=kf(ep['clock'], sec) if ep.get('clock') else None, series=(ep.get('series') or {}).get(lang))
        for k, g in enumerate(ep.get('gauges', [])[:3]):
            xs = [40, W - 340, 40][k]; ys = [1500 - 0, 1500, 1665][k] if len(ep['gauges']) > 2 else [1500, 1500][k]
            gauge(cr, g, kf(g['kf'], sec), xs, 1380 + (175 if k == 2 else 0), lang)
        if t < 2.6 and ep.get('hook'):                       # hook text on frame 0 (picture + words + sound)
            hk = ep['hook'][lang].upper(); a_ = 1 - ease((t - 2.2) / .4)
            font(cr, 84); e_ = cr.text_extents(hk); sz = 84 * min(1, (W - 100) / max(1, e_[4]))
            outlined(cr, hk, W / 2, 690, sz, col=(*B.YELLOW, a_), lw=12, a=a_)
        cur = [i for i, b in enumerate(beats) if b.get('tag') and starts[i] <= t < starts[i] + 2.6]
        if cur: i = cur[-1]; tag_pop(cr, beats[i]['tag'][lang].upper(), t - starts[i], 1 - ease((t - starts[i] - 2.3) / .3))
        cp = [p for p in phs if p[0] - .05 <= t <= p[1] + .3]
        if cp: E.phrase_caption(cr, words, cp[-1], t, emph, y=1640)
        B.tag(cr, B.BRANDS[BRAND][lang], B.BRANDS[BRAND]['accent'], .9)

    if stills:
        for s in stills:
            frame(float(s)); surf.write_to_png(os.path.join(out_dir, f'{slug}_{lang}_{s}.png'))
        return
    out = os.path.join(out_dir, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for k in range(int(total * FPS)):
        frame(k / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    frame(min(ep.get('thumb_at', secs * .7), secs)); surf.write_to_png(os.path.join(out_dir, f'{slug}_{lang}_thumb.png'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(out_dir, f'{slug}_{lang}_thumb.png'), '-q:v', '3', os.path.join(out_dir, f'{slug}_{lang}_thumb.jpg')])
    for k in ('title', 'description', 'hashtags', 'question', 'thumbtext'):
        v = {'thumbtext': ep.get('thumb_text', {}), 'question': ep.get('ending', {})}.get(k, ep.get(k, {}))
        if isinstance(v, dict) and v.get(lang): open(os.path.join(out_dir, f'{slug}_{lang}_{k}.txt'), 'w', encoding='utf-8').write(v[lang])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('out')
    ap.add_argument('--langs', default='en,sk'); ap.add_argument('--preview', action='store_true'); ap.add_argument('--still', default='')
    a = ap.parse_args(); ep = json.load(open(a.episode, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    for lang in a.langs.split(','):
        render(ep, lang, a.out, a.preview, [x for x in a.still.split(',') if x] or None)


if __name__ == '__main__':
    main()
