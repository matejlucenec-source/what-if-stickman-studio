#!/usr/bin/env python3
"""'60 SEKÚND / 60 SECONDS' (owner 2026-12-17: replaces Stickman): the video runs in REAL TIME with a huge clock.
Every sentence lands on the second it describes; gauges (heart rate, CO2, O2...) move live; the last second loops to the first.
    python3 rt60.py rbank/<slug>.json out [--langs en,sk] [--preview] [--still 1,20,45]
Episode JSON: slug, seconds, scene, mood, title/hook/thumb_text/ending {en,sk},
  gauges: [{"key","label":{en,sk},"unit","kf":[[t,v],...],"max","color"}], face: [[t,face],...],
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
    shown = f"{val:.0f}{g.get('unit', '')}" if g.get('fmt') != 'pct' else f'{val * 100:.0f} %'
    font(cr, 58); cr.move_to(x + 22, y + 105); cr.set_source_rgba(*col, a); cr.show_text(shown)
    fr = min(1, max(0, val / g.get('max', 1)))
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
                      'flail': kf(ep['flail'], sec) if ep.get('flail') else 0, 'dark': kf(ep['dark'], sec) if ep.get('dark') else 0})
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
