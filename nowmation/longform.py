#!/usr/bin/env python3
"""LONG videos (5-10 min, 16:9 1920x1080) for Get New Infos / Naučíme sa (engine "explainer": animated infographic scenes)
and nowMation / Príbehobox (engine "story": the drawn people / animals world), EN + SK from one chaptered script.
    python3 longform.py lbank/<file>.json out [--langs en,sk] [--preview] [--still 0.5,s12,c2,sub,end]
    python3 longform.py --pick lbank <done.txt> <brand>      -> prints the next due, undone item (date <= today, Bratislava)

Script (one file = one video, written + fact-checked by Claude, never by an AI on the runner):
  {"slug": "...", "kind": "long", "engine": "explainer" | "story", "brand": "gni" | "story", "date": "YYYY-MM-DD", "mood": "wonder",
   "hook_text": {"en": "BIG HOOK WORDS", "sk": ...},          shown on frame 0 for ~2.5 s (3-7 words)
   "thumb_text": {"en": "2-4 WORDS", "sk": ...}, "thumb_scene": [chapter, scene]  (chapter -1 = intro),
   "intro": [scene, ...],                                     the hook part before chapter 1 (0:00 in the YouTube chapters)
   "intro_title": {"en": "The hook", "sk": "Úvod"},
   "chapters": [{"title": {"en": ..., "sk": ...}, "scenes": [scene, ...]}, ...],    3-7 chapters
   "subscribe": {"en": ..., "sk": ...},                       optional, spoken at the chapter break nearest the middle
   "ending": {"en": "comment question", "sk": ...},
   "post": {"en": {"title", "description", "sources": [..], "hashtags": "#a #b #c", "social"}, "sk": {...}}}
Scenes = the same JSON as the Shorts: explainer.py scenes (bg, items, arrows, stat, chip, text, emph) or engine.py story scenes
(bg, props, actors, counter, cam, text, emph). One sentence (or two short ones) per scene, every scene its own picture.
Rules for every video: RULES_VIDEO.md (hook in 1-2 s, new picture every few seconds, payoff, true facts, no padding)."""
import argparse, datetime, json, math, os, re, subprocess, sys
import numpy as np
import cairocffi as cairo

W, H, FPS = 1920, 1080, 30
TW, TH = 1280, 720

import draw as D
import brand as B
import engine as E
import icons as I
import explainer as X
from music import music, SR

# ---- switch every shared module to the landscape canvas (globals are read at call time)
for m in (D, B, E, X):
    m.W, m.H = W, H
E.GY = 880
_frame_of = E.frame_of
def _frame_land(sc):
    z, fx, fy = _frame_of(sc)
    return (min(z, 1.85), fx, fy) if sc.get('cam', {}).get('close') else (z, fx, fy)
E.frame_of = _frame_land
X.CAP_Y = H - 120

SUB = {'gni': {'en': "Quick thing: if facts like this surprise you, hit subscribe. A new one comes every week, and it would be a shame to miss it.",
               'sk': 'Rýchlo jedna vec: ak ťa takéto veci prekvapujú, daj odber. Každý týždeň pribudne nové video a bola by škoda, keby ti ušlo.'},
       'story': {'en': "Quick thing: if you like stories like this one, subscribe. A new one comes every week.",
                 'sk': 'Rýchlo jedna vec: ak máš rád takéto príbehy, daj odber. Každý týždeň pribudne nový.'}}
CHAPTER = {'en': 'CHAPTER', 'sk': 'KAPITOLA'}
YOURTURN = {'en': 'YOUR TURN', 'sk': 'TVOJ NÁZOR'}
TELL = {'en': 'Tell me in the comments', 'sk': 'Napíš mi to do komentárov'}


def T(v, lang): return v.get(lang, v.get('en', '')) if isinstance(v, dict) else (v or '')
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def font(cr, size, bold=True):
    cr.select_font_face('Montserrat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)


def outlined(cr, s, x, y, size, col=(1, 1, 1), a=1.0, lw=12, anchor='c'):
    font(cr, size); e = cr.text_extents(s)
    xx = x - e[4] / 2 - e[0] if anchor == 'c' else x
    cr.move_to(xx, y); cr.text_path(s)
    cr.set_source_rgba(0, 0, 0, 0.85 * a); cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill()
    return e


def wrap(cr, text, size, maxw):
    font(cr, size); lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if cr.text_extents(t)[4] > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines


# ----------------------------------------------------------------------------- sound effects (own, synthesized)
def sfx(name):
    t = lambda d: np.arange(int(d * SR)) / SR
    rng = np.random.default_rng(len(name))
    if name == 'whoosh':
        x = t(0.6); n = rng.standard_normal(len(x)); env = np.sin(np.pi * x / x[-1]) ** 2
        k = np.exp(-((np.fft.rfftfreq(len(n), 1 / SR) - 900) / 700) ** 2); n = np.fft.irfft(np.fft.rfft(n) * k, len(n))
        return (n / (np.abs(n).max() + 1e-9) * env * 0.30).astype(np.float32)
    if name == 'pop':
        x = t(0.12); return (np.sin(2 * np.pi * (500 + 900 * x / x[-1]) * x) * np.exp(-x * 40) * 0.22).astype(np.float32)
    if name == 'ding':
        x = t(1.2); return ((np.sin(2 * np.pi * 1320 * x) + .5 * np.sin(2 * np.pi * 2640 * x)) * np.exp(-x * 4) * 0.16).astype(np.float32)
    if name == 'hit':
        x = t(0.6); return (np.sin(2 * np.pi * (80 - 30 * x) * x) * np.exp(-x * 7) * 0.55).astype(np.float32)
    return np.zeros(1, np.float32)


# ----------------------------------------------------------------------------- timeline
def segments(sc):
    """flatten the script into segments: intro scenes, chapter cards + scenes, subscribe ask (middle break), ending"""
    segs = [{'type': 'scene', 'sc': s, 'ch': -1} for s in sc.get('intro', [])]
    chs = sc['chapters']
    nwords = [sum(len(T(s['text'], 'en').split()) for s in c['scenes']) for c in chs]
    total = sum(nwords) + sum(len(T(s['text'], 'en').split()) for s in sc.get('intro', []))
    acc, best, bi = sum(len(T(s['text'], 'en').split()) for s in sc.get('intro', [])), 9, 1
    for i in range(1, len(chs)):                     # break before chapter i: pick the one closest to 50 %
        acc += nwords[i - 1]; d = abs(acc / max(1, total) - 0.5)
        if d < best: best, bi = d, i
    for i, c in enumerate(chs):
        if i == bi: segs.append({'type': 'subscribe', 'ch': i - 1})
        segs.append({'type': 'card', 'ch': i, 'title': c['title'], 'n': i + 1})
        segs += [{'type': 'scene', 'sc': s, 'ch': i} for s in c['scenes']]
    segs.append({'type': 'ending'})
    return segs


def build_timeline(script, lang, tmp, preview):
    brand = script.get('brand', 'gni')
    segs = segments(script); t = 0.0; words = []; voice = []; fx = []; last_scene = None
    for i, sg in enumerate(segs):
        sg['start'] = t
        if sg['type'] == 'card':
            fx.append((t, 'whoosh')); sg['dur'] = 1.9; t += 1.9; continue
        if sg['type'] == 'scene':
            text = T(sg['sc']['text'], lang); last_scene = sg['sc']
        elif sg['type'] == 'subscribe':
            text = T(script.get('subscribe') or SUB[brand], lang); sg['sc'] = last_scene; fx.append((t + 0.2, 'pop'))
        else:
            text = T(script['ending'], lang); sg['sc'] = last_scene; fx.append((t, 'ding'))
        pcm, wb = E.voice(text.replace('*', ''), lang, os.path.join(tmp, f'v{i}.mp3'), preview)
        orig = text.split()
        if len(orig) == len(wb): wb = [(a, b, o) for (a, b, _), o in zip(wb, orig)]
        d = len(pcm) / SR if not preview else (wb[-1][1] if wb else 1)
        voice.append((t, pcm)); sg['words'] = [(t + a, t + b, w) for a, b, w in wb]
        if sg['type'] == 'scene': words += sg['words']
        gap = 2.2 if sg['type'] == 'ending' else (0.6 if sg['type'] == 'subscribe' else E.gap_after(text))
        sg['dur'] = d + gap; t += d + gap
    return segs, words, voice, fx, t


# ----------------------------------------------------------------------------- drawing
def draw_picture(cr, script, sc, lt, dur, seed):
    if script.get('engine') == 'story':
        z, fx, fy = E.camera(sc, lt + 0.3, dur)
        cr.save(); cr.translate(W / 2, H * 0.55); cr.scale(z, z); cr.translate(-fx, -fy)
        E.draw_world(cr, sc, lt + 0.3, dur, seed); cr.restore()
    else:
        X.draw_scene(cr, landscape_scene(sc), lt, dur, seed, LANG[0])


_LS = {}
def landscape_scene(sc):
    """explainer scenes are laid out for 9:16; spread them sideways for 16:9 and make icons a bit bigger"""
    k = id(sc)
    if k in _LS: return _LS[k]
    s = json.loads(json.dumps(sc))
    def mx(x): return 0.5 + (x - 0.5) * 1.3
    def my(y): return 0.5 + (y - 0.47) * 1.25
    for it in s.get('items', []):
        it['x'] = mx(it.get('x', 0.5)); it['y'] = my(it.get('y', 0.5)); it['size'] = it.get('size', 0.25) * 1.6
    for ar in s.get('arrows', []):
        ar['x1'], ar['x2'] = mx(ar['x1']), mx(ar['x2']); ar['y1'], ar['y2'] = my(ar['y1']), my(ar['y2'])
    if s.get('ground'): s['ground'] = my(s['ground'])
    _LS[k] = s; return s


LANG = ['en']


_PH = {}


def caption(cr, words, t):
    """phrase captions at the bottom: up to 6 words, the spoken word in yellow"""
    if not words: return
    # owner 2026-12-17: fixed phrases (no sliding window), the phrase stays until it is fully said
    key = id(words)
    if _PH.get('k') != key:
        import engine as _E
        _PH.update(k=key, ph=_E.phrases(words, maxw=6))
    cur = [p for p in _PH['ph'] if p[0] - 0.05 <= t <= p[1] + 0.3]
    if not cur: return
    grp = [words[k] for k in cur[-1][2]]
    i = max([k for k in cur[-1][2] if words[k][0] <= t] or [cur[-1][2][0]])
    size = 62; font(cr, size)
    txt = [w[2].strip('*') for w in grp]
    widths = [cr.text_extents(s + ' ')[4] for s in txt]
    tot = sum(widths)
    if tot > W * 0.86: size *= W * 0.86 / tot; font(cr, size); widths = [cr.text_extents(s + ' ')[4] for s in txt]; tot = sum(widths)
    x = (W - tot) / 2; y = H - 92
    B.rrect(cr, x - 30, y - size * 0.95, tot + 40, size * 1.35, 18); cr.set_source_rgba(0, 0, 0, 0.55); cr.fill()
    for w, s, wd in zip(grp, txt, widths):
        cur = w is words[i]
        cr.move_to(x, y); cr.text_path(s)
        cr.set_source_rgba(0, 0, 0, 0.9); cr.set_line_width(8); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(*((1, 0.82, 0.2) if cur else (1, 1, 1)), 1); cr.fill(); x += wd


def hook_overlay(cr, text, t, dur=2.6):
    if t > dur + 0.4 or not text: return
    a = 1 - ease((t - dur) / 0.4); k = 1.0
    lines = wrap(cr, text.upper(), 104, W * 0.8)
    g = cairo.LinearGradient(0, 0, 0, 200 + 118 * len(lines)); g.add_color_stop_rgba(0, 0, 0, 0, 0.75 * a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.paint()
    cr.save(); cr.translate(W / 2, 170); cr.scale(k, k); cr.translate(-W / 2, -170)
    for j, ln in enumerate(lines):
        outlined(cr, ln, W / 2, 170 + j * 118, 104, (1, 0.82, 0.2) if j == len(lines) - 1 else (1, 1, 1), a, 16)
    cr.restore()


def chapter_label(cr, script, ch, lang, a):
    if ch < 0: return
    s = f"{ch + 1}. {T(script['chapters'][ch]['title'], lang)}"
    font(cr, 30); e = cr.text_extents(s)
    B.rrect(cr, W - e[4] - 80, 36, e[4] + 44, 54, 27); cr.set_source_rgba(0, 0, 0, 0.45 * a); cr.fill()
    cr.move_to(W - e[4] - 58 - e[0], 72); cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.show_text(s)


def chapter_card(cr, script, sg, lang, u):
    acc = B.BRANDS[script.get('brand', 'gni')]['accent']
    a = ease(u / 0.25) * (1 - ease((u - sg['dur'] + 0.3) / 0.3))
    cr.set_source_rgba(0.02, 0.03, 0.06, 0.82 * a); cr.paint()
    wipe = ease(u / 0.45)
    cr.rectangle(W * 0.5 - 300 * wipe, H * 0.40, 600 * wipe, 8); cr.set_source_rgba(*acc, a); cr.fill()
    outlined(cr, f"{CHAPTER[lang]} {sg['n']}", W / 2, H * 0.40 - 34, 46, acc, a, 8)
    lines = wrap(cr, T(sg['title'], lang).upper(), 96, W * 0.82)
    for j, ln in enumerate(lines):
        e = outlined(cr, ln, W / 2 + 60 * (1 - ease(u / 0.4)), H * 0.40 + 120 + j * 108, 96, (1, 1, 1), a, 14)


def subscribe_overlay(cr, script, lang, u, dur):
    acc = B.BRANDS[script.get('brand', 'gni')]['accent']
    a = ease(u / 0.3) * (1 - ease((u - dur + 0.3) / 0.3))
    cr.set_source_rgba(0, 0, 0, 0.45 * a); cr.paint()
    c0 = min(2.2, dur * 0.45); clicked = u > c0
    k = ease(u / 0.3) * (1 + (0.05 * math.sin(u * 7) if not clicked else -0.08 * math.exp(-(u - c0) * 10)))
    font(cr, 64); s = B.BUTTON[lang]; e = cr.text_extents(s)
    bw, bh = e[4] + 200, 130; bx, by = (W - bw) / 2, H * 0.42 - bh / 2
    cr.save(); cr.translate(W / 2, by + bh / 2); cr.scale(k, k); cr.translate(-W / 2, -(by + bh / 2))
    B.rrect(cr, bx, by, bw, bh, bh / 2); cr.set_source_rgba(*((0.35, 0.35, 0.38) if clicked else B.RED), a); cr.fill()
    b2x, b2y = bx + 74, by + bh / 2
    cr.move_to(b2x - 24, b2y + 15); cr.curve_to(b2x - 20, b2y - 32, b2x + 20, b2y - 32, b2x + 24, b2y + 15); cr.close_path()
    cr.set_source_rgba(1, 1, 1, a); cr.fill(); cr.arc(b2x, b2y + 22, 7, 0, 2 * math.pi); cr.fill()
    cr.move_to(bx + 126 - e[0], by + bh / 2 + 23); cr.show_text(s)
    cr.restore()
    if u < c0 + 1.0:
        p = ease((u - (c0 - 0.9)) / 0.8); hx = W * 0.78 + (W / 2 + 80 - W * 0.78) * p; hy = H * 0.75 + (by + bh * 0.7 - H * 0.75) * p
        pr = 0.85 if c0 - 0.1 < u < c0 + 0.15 else 1
        cr.save(); cr.translate(hx, hy); cr.scale(pr, pr); cr.arc(0, 0, 30, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.fill()
        cr.arc(0, 0, 30, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, 0.8 * a); cr.set_line_width(5); cr.stroke(); cr.restore()
    B.tag(cr, B.BRANDS[script.get('brand', 'gni')][lang], acc, a)


def ending_overlay(cr, script, lang, u):
    acc = B.BRANDS[script.get('brand', 'gni')]['accent']
    a = ease(u / 0.4)
    cr.set_source_rgba(0.02, 0.03, 0.06, 0.78 * a); cr.paint()
    outlined(cr, YOURTURN[lang], W / 2, H * 0.26, 52, acc, a, 8)
    lines = wrap(cr, T(script['ending'], lang), 72, W * 0.8)
    y = H * 0.26 + 120
    for ln in lines: outlined(cr, ln, W / 2, y, 72, (1, 1, 1), a, 12); y += 90
    font(cr, 44); s = TELL[lang]; e = cr.text_extents(s); bw = e[4] + 80
    B.rrect(cr, (W - bw) / 2, y + 10, bw, 84, 42); cr.set_source_rgba(*acc, 0.95 * a); cr.fill()
    cr.move_to((W - e[4]) / 2 - e[0], y + 66); cr.set_source_rgba(0.05, 0.05, 0.08, a); cr.show_text(s)


def frame_at(cr, script, segs, words, lang, t, seed, vig, total):
    i = max(0, next((k for k, s in enumerate(segs) if t < s['start'] + s['dur']), len(segs) - 1))
    sg = segs[i]; u = t - sg['start']
    if sg['type'] == 'card':
        nxt = segs[i + 1]['sc'] if i + 1 < len(segs) and segs[i + 1]['type'] == 'scene' else None
        prev = next((segs[k]['sc'] for k in range(i - 1, -1, -1) if segs[k].get('sc')), nxt)
        sc = prev if u < sg['dur'] / 2 or nxt is None else nxt
        draw_picture(cr, script, sc, 0.2, 3, seed)
    else:
        sc = sg.get('sc') or next(s['sc'] for s in segs if s.get('sc'))
        if sg['type'] == 'scene': draw_picture(cr, script, sc, u, sg['dur'], seed + i)
        else: draw_picture(cr, script, sc, 3 + u * 0.3, 6, seed + i)
    cr.set_source_surface(vig); cr.paint()
    if sg['type'] == 'scene':
        if i > 0 and u < 0.12: cr.set_source_rgba(0, 0, 0, 0.7 * (1 - u / 0.12)); cr.paint()
        if sg['sc'].get('counter'):
            c = sg['sc']['counter']; E.counter(cr, T(c, lang) if (lang in c or 'en' in c) else '', c.get('value', ''), ease(u / 0.4))
        caption(cr, words, t)
        if sg['ch'] < 0: hook_overlay(cr, T(script.get('hook_text') or script['thumb_text'], lang), t)
        chapter_label(cr, script, sg['ch'], lang, 1.0)
        B.tag(cr, B.BRANDS[script.get('brand', 'gni')][lang], B.BRANDS[script.get('brand', 'gni')]['accent'], 0.75)
    elif sg['type'] == 'card': chapter_card(cr, script, sg, lang, u)
    elif sg['type'] == 'subscribe': subscribe_overlay(cr, script, lang, u, sg['dur']); caption(cr, sg['words'], t)
    else: ending_overlay(cr, script, lang, u)
    E.progress(cr, t / total)


def render(script, lang, out, preview=False, stills=None):
    LANG[0] = lang
    slug = script['slug']; seed = sum(map(ord, slug))
    tmp = os.path.join(out, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    segs, words, voice, fx, total = build_timeline(script, lang, tmp, preview)
    print(f'{lang}: {len(segs)} segments, {total / 60:.1f} min, {len(words)} words', flush=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf); vig = E.vignette()
    if stills:
        for st in stills.split(','):
            if st[0] == 's' and st[1:].isdigit(): k = [j for j, s in enumerate(segs) if s['type'] == 'scene'][int(st[1:])]; t = segs[k]['start'] + segs[k]['dur'] * 0.6
            elif st.startswith('c'): t = [s for s in segs if s['type'] == 'card'][int(st[1:])]['start'] + 0.9
            elif st == 'sub': s = next(s for s in segs if s['type'] == 'subscribe'); t = s['start'] + 1.5
            elif st == 'end': t = total - 1.0
            else: t = float(st)
            frame_at(cr, script, segs, words, lang, t, seed, vig, total); surf.write_to_png(os.path.join(out, f'still_{lang}_{st}.png'))
        thumb(script, lang, os.path.join(out, f'{slug}_{lang}_thumb.jpg'), seed)
        return None, total, segs
    # audio: voice + music ducked under it + sound hits
    vt = np.zeros(int(total * SR) + SR, np.float32)
    for st, pcm in voice:
        a = int(st * SR); vt[a:a + len(pcm)] += pcm[:max(0, len(vt) - a)]
    vt = vt[:int(total * SR)]
    env = np.convolve(np.abs(vt), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total, script.get('mood', 'wonder'), seed)[:len(vt)]
    mix = vt + mus * (0.26 - 0.18 * env[:len(mus)])
    for st, name in fx:
        s = sfx(name); a = int(st * SR); mix[a:a + len(s)] += s[:max(0, len(mix) - a)]
    wav = os.path.join(tmp, 'mix.f32'); mix.astype(np.float32).tofile(wav)
    mp4 = os.path.join(out, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
                           '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        frame_at(cr, script, segs, words, lang, fi / FPS, seed, vig, total)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
        if fi % 1800 == 0: print(f'  {lang} {fi / FPS / 60:.1f} / {total / 60:.1f} min', flush=True)
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg failed')
    thumb(script, lang, os.path.join(out, f'{slug}_{lang}_thumb.jpg'), seed)
    chs = script.get('chapters', [])                     # owner 2026-12-24: 2 more variants (other chapters' key scenes) for 'Test & compare'
    for k_, ci_ in ((2, len(chs) // 3), (3, (2 * len(chs)) // 3)):
        if ci_ < len(chs) and chs[ci_].get('scenes') and [ci_, 0] != script.get('thumb_scene', [0, 0]):
            try: thumb(dict(script, thumb_scene=[ci_, min(1, len(chs[ci_]['scenes']) - 1)]), lang, os.path.join(out, f'{slug}_{lang}_thumb{k_}.jpg'), seed)
            except Exception as e: print('thumb variant failed', e)
    open(os.path.join(out, f'{slug}_{lang}_thumbtext.txt'), 'w', encoding='utf-8').write(T(script['thumb_text'], lang))   # hand-written words for the AI thumbnail
    return mp4, total, segs


# ----------------------------------------------------------------------------- thumbnail 1280x720
def thumb(script, lang, path, seed):
    ci, si = script.get('thumb_scene', [0, 0])
    sc = (script.get('intro', []) if ci < 0 else script['chapters'][ci]['scenes'])[si]
    sc = dict(sc); sc.pop('stat', None); sc.pop('chip', None); sc.pop('counter', None)
    big = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(big)
    cr.save(); cr.translate(W * 0.18, 0)                 # picture to the right, text on the left
    if script.get('engine') == 'story':
        z, fx, fy = E.frame_of(sc); z *= 1.25
        cr.translate(W / 2, H * 0.6); cr.scale(z, z); cr.translate(-fx, -fy); E.draw_world(cr, sc, 1.2, 4, seed)
    else:
        X.draw_scene(cr, landscape_scene(sc), 3.0, 4.0, seed, lang)
    cr.restore()
    if script.get('brand', 'gni') != 'gni':             # owner 2026-12-23: nowMation / Príbehobox stories get their own look (thumbstyle 'story')
        import thumbstyle
        from PIL import Image
        small = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); c2 = cairo.Context(small); c2.scale(TW / W, TH / H); c2.set_source_surface(big); c2.paint()
        small.flush(); im = Image.frombuffer('RGBA', (TW, TH), bytes(small.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')
        thumbstyle.compose(im, T(script['thumb_text'], lang), 'story').save(path, quality=92); return
    acc = B.BRANDS[script.get('brand', 'gni')]['accent']
    B.glow(cr, W * 0.68, H * 0.5, 650, acc, 0.35)
    g = cairo.LinearGradient(0, 0, W * 0.62, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.9); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.paint()
    words = T(script['thumb_text'], lang).upper().split()
    lines = wrap(cr, ' '.join(words), 150, W * 0.48)
    size = 150 if len(lines) <= 3 else 120
    lines = wrap(cr, ' '.join(words), size, W * 0.48)
    y = H * 0.5 - (len(lines) - 1) * size * 0.55 + size * 0.35
    for j, ln in enumerate(lines):
        outlined(cr, ln, 70, y + j * size * 1.1, size, (1, 0.82, 0.2) if j == len(lines) - 1 else (1, 1, 1), 1, 22, anchor='l')
    font(cr, size); ex = max(cr.text_extents(l)[4] for l in lines)
    B.arrow(cr, 70 + ex + 40, H * 0.5, W * 0.62, H * 0.5 - 30)
    B.tag(cr, B.BRANDS[script.get('brand', 'gni')][lang], acc, 1.0)
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); c2 = cairo.Context(small); c2.scale(TW / W, TH / H); c2.set_source_surface(big); c2.paint()
    png = path[:-4] + '.png'; small.write_to_png(png)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-vf', 'eq=saturation=1.3:contrast=1.08:brightness=0.03', '-q:v', '2', path], check=True); os.remove(png)


# ----------------------------------------------------------------------------- texts for Telegram
def ts(s): s = int(s); return f'{s // 60}:{s % 60:02d}'


def post_files(script, lang, out, segs):
    p = script['post'][lang]; slug = script['slug']
    chap = [f"0:00 {T(script.get('intro_title', {'en': 'The hook', 'sk': 'Úvod'}), lang)}"]
    for s in segs:
        if s['type'] == 'card': chap.append(f"{ts(s['start'])} {T(s['title'], lang)}")
    head = {'en': ('Chapters', 'Sources'), 'sk': ('Kapitoly', 'Zdroje')}[lang]
    desc = '\n\n'.join([p['description'].strip(), head[0] + ':\n' + '\n'.join(chap), head[1] + ':\n' + '\n'.join(p.get('sources', [])),
                        T(script['ending'], lang), p['hashtags'].strip()])
    tags = [h for h in p['hashtags'].split() if h.lower() not in ('#fyp', '#viral', '#foryou', '#shorts')][:5]
    social = p.get('social', '').strip() + '\n\n' + T(script['ending'], lang) + ' 👇\n\n' + ' '.join(tags)
    for k, v in (('title', p['title']), ('description', desc), ('social', social)):
        open(os.path.join(out, f'{slug}_{lang}_{k}.txt'), 'w', encoding='utf-8').write(v.strip())


def pick(bank, done_file, brand):
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).date().isoformat()
    done = set(open(done_file).read().split()) if os.path.exists(done_file) else set()
    for f in sorted(os.listdir(bank)):
        if not f.endswith('.json'): continue
        d = json.load(open(os.path.join(bank, f), encoding='utf-8'))
        if d.get('brand') == brand and d['slug'] not in done and d.get('date', '0') <= today: return os.path.join(bank, f)
    return ''


def main():
    if sys.argv[1] == '--pick':
        print(pick(*sys.argv[2:5])); return
    ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('out'); ap.add_argument('--langs', default='en,sk')
    ap.add_argument('--preview', action='store_true'); ap.add_argument('--still', default=None); a = ap.parse_args()
    script = json.load(open(a.script, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    res = {}
    for lang in a.langs.split(','):
        mp4, dur, segs = render(script, lang, a.out, a.preview or bool(a.still), a.still)
        post_files(script, lang, a.out, segs); res[lang] = {'video': mp4, 'duration': dur}
    json.dump(res, open(os.path.join(a.out, 'result.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
