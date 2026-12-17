#!/usr/bin/env python3
"""Get New Infos (EN) / Naučíme sa (SK) explainer engine: script JSON -> vertical 1080x1920 Short in EN and SK.
    python3 explainer.py scripts/<slug>.json out [--langs en,sk] [--preview]
Same voice, captions, music and Telegram files as nowMation (engine.py); the picture is an animated
infographic built from icons.py: icons that move / grow / fill, arrows that draw themselves, labels and big numbers."""
import argparse, json, math, os, re, subprocess
import numpy as np
import cairocffi as cairo
import engine as E
import brand as B
import icons as I
from music import music, SR

W, H, FPS = 1080, 1920, 30
CAP_Y = 1540                       # captions below the picture
BGS = {'navy': ('#14243c', '#0b1320'), 'ocean': ('#0f3b57', '#08192a'), 'sky': ('#3b6fb6', '#16294a'), 'night': ('#151a33', '#07080f'),
       'lava': ('#4a1a12', '#120806'), 'green': ('#163d33', '#08150f'), 'purple': ('#2c1d4d', '#0d0818'), 'sand': ('#5a4426', '#1c140a')}


def T(v, lang):
    return v.get(lang, v.get('en', '')) if isinstance(v, dict) else (v or '')


def background(cr, bg, t, seed):
    top, bot = BGS.get(bg, BGS['navy'])
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *E.D.rgb(top)); g.add_color_stop_rgb(1, *E.D.rgb(bot))
    cr.set_source(g); cr.paint()
    # soft dots drifting = feels alive
    rnd = np.random.RandomState(seed)
    for i in range(40):
        x = (rnd.rand() * W + t * 6 * (1 + i % 3)) % W; y = rnd.rand() * H * 0.8
        cr.arc(x, y, 1.5 + (i % 3), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.06); cr.fill()


def item_pose(it, lt, dur):
    """position / scale / alpha / value of one icon at local time lt"""
    at = it.get('at', 0) * dur; u = lt - at
    if u < 0: return None
    p = E.ease(u / max(0.3, min(1.6, dur * 0.5)))
    x, y = it.get('x', 0.5) * W, it.get('y', 0.5) * H
    k, a = 1.0, 1.0
    mv = it.get('move', 'pop')
    if mv == 'pop': k = 0.6 + 0.4 * E.ease(u / 0.35) + 0.08 * math.sin(min(1, u / 0.35) * math.pi); a = E.ease(u / 0.2)
    elif mv == 'fade_in': a = E.ease(u / 0.6)
    elif mv == 'grow': k = 0.2 + 0.8 * p
    elif mv == 'left_to_right': x = (it.get('x', 0.5) - 0.45 + 0.9 * E.ease(u / max(0.5, dur - at))) * W
    elif mv == 'right_to_left': x = (it.get('x', 0.5) + 0.45 - 0.9 * E.ease(u / max(0.5, dur - at))) * W
    elif mv == 'rise': y -= 0.12 * H * p
    elif mv == 'sink': y += 0.12 * H * p
    elif mv == 'float': y += math.sin(u * 2) * 12
    elif mv == 'shake': x += math.sin(u * 40) * 8 * (1 - min(1, u / 1.5)); y += math.cos(u * 33) * 5 * (1 - min(1, u / 1.5))
    elif mv == 'fade_out': a = 1 - E.ease((u - dur * 0.4) / max(0.3, dur * 0.5))
    v = it.get('value')
    if v is not None and it.get('value_to') is not None: v = v + (it['value_to'] - v) * p
    return x, y, k, a, v, u


def draw_arrow(cr, ar, lt, dur, lang):
    at = ar.get('at', 0) * dur; u = lt - at
    if u < 0: return
    p = E.ease(u / 0.7)
    x1, y1, x2, y2 = ar['x1'] * W, ar['y1'] * H, ar['x2'] * W, ar['y2'] * H
    bend = ar.get('bend', 0.0)
    mx, my = (x1 + x2) / 2 - (y2 - y1) * bend, (y1 + y2) / 2 + (x2 - x1) * bend
    pts = []
    for i in range(41):
        s = i / 40 * p; pts.append(((1 - s) ** 2 * x1 + 2 * (1 - s) * s * mx + s * s * x2, (1 - s) ** 2 * y1 + 2 * (1 - s) * s * my + s * s * y2))
    col = E.D.rgb(I.PAL.get(ar.get('color', 'yellow'), ar.get('color', 'yellow')))
    cr.move_to(*pts[0])
    for q in pts[1:]: cr.line_to(*q)
    cr.set_source_rgb(*col); cr.set_line_width(12); cr.set_line_cap(1); cr.set_dash([28, 18], -u * 60) if ar.get('flow') else None; cr.stroke(); cr.set_dash([])
    if p > 0.95:
        (ax, ay), (bx, by) = pts[-3], pts[-1]; ang = math.atan2(by - ay, bx - ax)
        cr.move_to(bx + math.cos(ang) * 22, by + math.sin(ang) * 22)
        cr.line_to(bx + math.cos(ang + 2.5) * 34, by + math.sin(ang + 2.5) * 34); cr.line_to(bx + math.cos(ang - 2.5) * 34, by + math.sin(ang - 2.5) * 34)
        cr.close_path(); cr.fill()
    if ar.get('label') and p > 0.6:
        label(cr, T(ar['label'], lang), mx, my - 40, 46, E.ease((p - 0.6) / 0.4))


def label(cr, text, x, y, size, a, color='white'):
    if not text or a <= 0.01: return
    cr.select_font_face(E.FONT, 0, 1); cr.set_font_size(size); e = E.te(cr, text)
    w, h = e.width + size * 0.9, size * 1.5
    I.rrect(cr, x - w / 2, y - h / 2, w, h, h / 2); cr.set_source_rgba(0.04, 0.07, 0.13, 0.82 * a); cr.fill()
    cr.move_to(x - e.width / 2 - e.x_bearing, y + e.height / 2 - (e.height + e.y_bearing) / 2 + 2)
    r, g, b = E.D.rgb(I.PAL.get(color, color)); cr.set_source_rgba(r, g, b, a); cr.show_text(text)


def big_stat(cr, text, lt, a=1.0):
    if not text: return
    k = 0.7 + 0.3 * E.ease(lt / 0.35)
    cr.save(); cr.translate(W / 2, 300); cr.scale(k, k); cr.translate(-W / 2, -300)
    E.block_text(cr, text, 300, 120, a * E.ease(lt / 0.25), color=E.D.rgb('#ffc83d'), maxw=W * 0.9)
    cr.restore()


def chip(cr, text, a):
    if not text: return
    cr.select_font_face(E.FONT, 0, 1); cr.set_font_size(40); e = E.te(cr, text.upper())
    w = e.width + 60; I.rrect(cr, (W - w) / 2, 120, w, 70, 35); cr.set_source_rgba(1, 0.78, 0.24, 0.95 * a); cr.fill()
    cr.move_to((W - e.width) / 2 - e.x_bearing, 168); cr.set_source_rgba(0.04, 0.07, 0.13, a); cr.show_text(text.upper())


def draw_scene(cr, sc, lt, dur, seed, lang):
    background(cr, sc.get('bg', 'navy'), lt, seed)
    # gentle push-in of the whole picture
    z = 1 + 0.04 * E.ease(lt / max(1, dur))
    cr.save(); cr.translate(W / 2, H * 0.45); cr.scale(z, z); cr.translate(-W / 2, -H * 0.45)
    if sc.get('ground'):
        gy = sc['ground'] * H; cr.rectangle(0, gy, W, H - gy); cr.set_source_rgb(*E.D.rgb(I.PAL.get(sc.get('ground_color', 'dark'), sc.get('ground_color', '#2a3346')))); cr.fill()
    for it in sc.get('items', []):
        st = item_pose(it, lt, dur)
        if not st: continue
        x, y, k, a, v, u = st
        if a < 0.99: cr.push_group()
        I.draw_icon(cr, it['icon'], x, y, it.get('size', 0.25) * H * 0.72 * k, lt, it.get('color'), v)
        if it.get('label'): label(cr, T(it['label'], lang), x, y + it.get('size', 0.25) * H * 0.42 * k + 40, 42, min(1, a * E.ease(u / 0.5)))
        if a < 0.99: cr.pop_group_to_source(); cr.paint_with_alpha(max(0, a))
    for ar in sc.get('arrows', []): draw_arrow(cr, ar, lt, dur, lang)
    cr.restore()
    chip(cr, T(sc.get('chip'), lang), E.ease(lt / 0.3))
    big_stat(cr, T(sc.get('stat'), lang), lt)


def render(script, lang, out_dir, preview=False):
    scenes = script['scenes']; slug = script['slug']; seed = sum(map(ord, slug))
    tmp = os.path.join(out_dir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    pcms, words, starts = [], [], []
    t = 0.2
    for i, sc in enumerate(scenes):
        text = T(sc['text'], lang)
        pcm, wb = E.voice(text.replace('*', ''), lang, os.path.join(tmp, f'v{i}.mp3'), preview)
        orig = text.split()
        if len(orig) == len(wb): wb = [(a, b, o) for (a, b, _), o in zip(wb, orig)]
        starts.append(t); pcms.append(pcm); words += [(t + a, t + b, w) for a, b, w in wb]
        t += (len(pcm) / SR if not preview else (wb[-1][1] if wb else 1)) + E.gap_after(text, i == len(scenes) - 1)
    ends = starts[1:] + [t]
    epcm, ewb = E.voice(T(script['ending'], lang), lang, os.path.join(tmp, 'vend.mp3'), preview)
    end_start = t + 0.25; edur = len(epcm) / SR if not preview else (ewb[-1][1] if ewb else 2)
    cpcm, cwb = E.voice(B.CTA['gni'][lang], lang, os.path.join(tmp, 'vcta.mp3'), preview)
    cta_start = end_start + edur + 0.35
    total = cta_start + (len(cpcm) / SR if not preview else 2.2) + 1.0
    print(f'{lang}: {len(scenes)} scenes, {total:.1f}s', flush=True)
    emph = set(re.sub(r'\W', '', w).lower() for sc in scenes for e in sc.get('emph', []) for w in e.split())
    vt = np.zeros(int(total * SR) + SR, np.float32)
    for st, pcm in zip(starts + [end_start, cta_start], pcms + [epcm, cpcm]):
        a = int(st * SR); vt[a:a + len(pcm)] += pcm[:max(0, len(vt) - a)]
    vt = vt[:int(total * SR)]
    env = np.convolve(np.abs(vt), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total, script.get('mood', 'wonder'), seed)
    mix = vt + mus[:len(vt)] * (0.30 - 0.20 * env)[:len(mus)]
    wav = os.path.join(tmp, 'mix.f32'); mix.astype(np.float32).tofile(wav)
    mp4 = os.path.join(out_dir, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
                           '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    vig = E.vignette(); wi = 0
    for fi in range(int(total * FPS)):
        t = fi / FPS
        s = next((i for i, e in enumerate(ends) if t < e), len(scenes) - 1)
        sc = scenes[s]; lt = t - starts[s]; dur = ends[s] - starts[s]
        draw_scene(cr, sc, lt, dur, seed + s, lang)
        cr.set_source_surface(vig); cr.paint()
        if s > 0 and lt < 0.14: cr.set_source_rgba(0, 0, 0, 1 - lt / 0.14); cr.paint()
        while wi + 1 < len(words) and words[wi + 1][0] <= t: wi += 1
        if words and words[wi][0] <= t <= words[wi][1] + 0.25 and t < ends[-1]:
            w = words[wi][2]; E.caption(cr, w, E.ease((t - words[wi][0]) / 0.07), re.sub(r'\W', '', w).lower() in emph, y=CAP_Y, size=104)
        if t < ends[-1] - 0.1:
            if not scenes[0].get('stat'): B.hook(cr, T(script['thumb_text'], lang), t)
            B.tag(cr, B.BRANDS['gni'][lang], B.BRANDS['gni']['accent'], 0.8)
        else:
            B.end_card(cr, T(script['ending'], lang), 'gni', lang, t - ends[-1], E.ease((t - ends[-1] + 0.1) / 0.5), cta_start - ends[-1] + 0.5)
        E.progress(cr, t / total)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg failed')
    thumb(script, lang, os.path.join(out_dir, f'{slug}_{lang}_thumb.jpg'), seed)
    open(os.path.join(out_dir, f'{slug}_{lang}_thumbtext.txt'), 'w', encoding='utf-8').write(T(script['thumb_text'], lang))   # hand-written words for the AI thumbnail
    return mp4, total


def thumb(script, lang, path, seed):
    sc = script['scenes'][script.get('thumb_scene', 0)]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    sc2 = dict(sc); sc2.pop('stat', None); sc2.pop('chip', None)
    background(cr, sc.get('bg', 'navy'), 3.0, seed)
    # picture pushed down and enlarged so the text has its own space at the top
    cr.save(); cr.translate(0, H * 0.24)
    draw_scene(cr, sc2, 3.0, 4.0, seed, lang); cr.restore()
    B.thumb_overlay(cr, T(script['thumb_text'], lang), 'gni', lang, (W * 0.5, H * 0.68))
    png = path[:-4] + '.png'; surf.write_to_png(png)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-vf', 'eq=saturation=1.35:contrast=1.08:brightness=0.03', '-q:v', '2', path], check=True); os.remove(png)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('out'); ap.add_argument('--langs', default='en,sk')
    ap.add_argument('--preview', action='store_true'); a = ap.parse_args()
    script = json.load(open(a.script, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    res = {}
    for lang in a.langs.split(','):
        mp4, dur = render(script, lang, a.out, a.preview); E.post_files(script, lang, a.out, 'gni'); res[lang] = {'video': mp4, 'duration': dur}
    json.dump(res, open(os.path.join(a.out, 'result.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
