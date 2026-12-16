#!/usr/bin/env python3
"""nowMation / Príbehobox video engine: story JSON -> vertical 1080x1920 Short in EN and SK.
    python3 engine.py stories/<slug>.json out [--langs en,sk] [--preview]
Voices: Microsoft Edge neural voices (free, word-exact timing). --preview renders without voice (estimated timing)."""
import argparse, asyncio, json, math, os, re, subprocess, sys
import numpy as np
import cairocffi as cairo
import draw as D
from music import music, SR

W, H, FPS = D.W, D.H, 30
GY = 1360                         # ground line
VOICES = {'en': os.environ.get('VOICE_EN', 'en-US-AndrewNeural'), 'sk': os.environ.get('VOICE_SK', 'sk-SK-LukasNeural')}
RATE = {'en': '-4%', 'sk': '-2%'}
FONT = os.environ.get('CAPTION_FONT', 'Montserrat')
GAP = 0.30                        # silence between scenes
TAIL = 2.6                        # end card after the last line


# ----------------------------------------------------------------------------- voice
async def _tts(text, voice, rate, path):
    import edge_tts
    try: com = edge_tts.Communicate(text, voice, rate=rate, boundary='WordBoundary')
    except TypeError: com = edge_tts.Communicate(text, voice, rate=rate)
    words = []
    with open(path, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary': words.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    return words


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def voice(text, lang, path, preview=False):
    """Returns (pcm float32, [(start, end, word)])."""
    toks = text.split()
    if preview:
        t, words = 0.0, []
        for w in toks:
            d = 0.16 + 0.055 * len(re.sub(r'\W', '', w)) + (0.25 if w[-1] in '.,!?…:' else 0)
            words.append((t, t + d * 0.9, w)); t += d
        return np.zeros(int(t * SR), np.float32), words
    for attempt in range(4):
        try:
            wb = asyncio.run(_tts(text, VOICES[lang], RATE[lang], path)); pcm = decode(path)
            if len(pcm) > SR * 0.3: break
        except Exception as e:
            print('tts retry', attempt + 1, e, flush=True)
    else:
        raise SystemExit('voice failed: ' + text[:60])
    # map boundaries back onto the original tokens (keeps punctuation and *emphasis* marks)
    words, j = [], 0
    for tok in toks:
        core = re.sub(r'\W', '', tok).lower()
        while j < len(wb) and re.sub(r'\W', '', wb[j][2]).lower() == '': j += 1
        if j < len(wb):
            s, e = wb[j][0], wb[j][1]
            if re.sub(r'\W', '', wb[j][2]).lower() == core or not core: j += 1
            words.append((s, e, tok))
        else:
            last = words[-1][1] if words else 0; words.append((last, last + 0.3, tok))
    return pcm, words


# ----------------------------------------------------------------------------- helpers
class _E:
    def __init__(s, t): s.x_bearing, s.y_bearing, s.width, s.height, s.x_advance, s.y_advance = t


def te(cr, s): return _E(cr.text_extents(s))


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def caption(cr, word, alpha, emph, y=770, size=118):
    if alpha <= 0.01: return
    w = word.strip('*')
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    ext = te(cr, w)
    if ext.width > W * 0.86: size *= W * 0.86 / ext.width; cr.set_font_size(size); ext = te(cr, w)
    x = (W - ext.width) / 2 - ext.x_bearing
    pop = 1 + 0.08 * (1 - alpha)
    cr.save(); cr.translate(W / 2, y); cr.scale(pop, pop); cr.translate(-W / 2, -y)
    cr.move_to(x, y); cr.text_path(w)
    cr.set_source_rgba(0, 0, 0, 0.55 * alpha); cr.set_line_width(14); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    r, g, b = (0.92, 0.27, 0.23) if emph else (1, 1, 1)
    cr.set_source_rgba(r, g, b, alpha); cr.fill()
    cr.restore()


def wrap_text(cr, text, size, maxw):
    cr.set_font_size(size); lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if te(cr, t).width > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines


def block_text(cr, text, y, size, alpha, color=(1, 1, 1), maxw=W * 0.84):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = wrap_text(cr, text, size, maxw)
    for i, ln in enumerate(lines):
        ext = te(cr, ln); x = (W - ext.width) / 2 - ext.x_bearing; yy = y + i * size * 1.22
        cr.move_to(x, yy); cr.text_path(ln)
        cr.set_source_rgba(0, 0, 0, 0.6 * alpha); cr.set_line_width(12); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(*color, alpha); cr.fill()
    return len(lines) * size * 1.22


def counter(cr, label, value, alpha):
    if alpha <= 0.01: return
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(40); cr.move_to(64, 250); cr.set_source_rgba(0.85, 0.85, 0.85, alpha); cr.show_text(label)
    cr.set_font_size(124); cr.move_to(56, 385); cr.set_source_rgba(0.98, 0.86, 0.36, alpha); cr.show_text(str(value))


def progress(cr, f):
    cr.rectangle(0, H - 10, W * f, 10); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()


# ----------------------------------------------------------------------------- scene drawing
def draw_world(cr, sc, lt, dur, seed):
    bg = sc.get('bg', 'night')
    D.background(cr, bg, lt, seed=seed)
    props = sc.get('props', [])
    if bg != 'indoor' and not any(p['kind'] == 'hills' for p in props): D.hills(cr, GY, seed=seed + 2)
    if bg in ('night', 'dark') and not any(p['kind'] in ('moon', 'sun') for p in props) and sc.get('moon', True): D.moon(cr, 840, 330, 52)
    for p in props:
        k, x = p['kind'], p.get('x', 0.5) * W; s = p.get('scale', 1.0)
        if k == 'house': D.house(cr, x, GY, s, p.get('lit', True))
        elif k == 'fence': D.fence(cr, p.get('x1', 0.2) * W, p.get('x2', 0.8) * W, GY, s)
        elif k == 'tree': D.tree(cr, x, GY, s, math.sin(lt * 0.8))
        elif k == 'wall': D.wall(cr, p.get('x1', 0.0) * W, p.get('x2', 1.0) * W, GY, p.get('h', 150))
        elif k == 'well': D.well(cr, x, GY, s)
        elif k == 'bucket': D.bucket(cr, x, GY, s)
        elif k == 'campfire': D.campfire(cr, x, GY, lt, s)
        elif k == 'coins': D.coins(cr, x, GY, p.get('n', 5), s)
        elif k == 'cage': D.cage(cr, x, GY, s)
        elif k == 'moon': D.moon(cr, x, p.get('y', 0.17) * H, 60 * s)
        elif k == 'sun': D.sun(cr, x, p.get('y', 0.2) * H, 70 * s)
        elif k == 'hills': D.hills(cr, GY, p.get('color', '#161c19'), seed + 5)
        elif k == 'stake_rope':
            tx = p.get('to_x', x / W + 0.2) * W; D.stake_rope(cr, x, GY, tx, GY - 300 * s, s)
    actors = sorted(sc.get('actors', []), key=lambda a: a.get('z', 0))
    for i, a in enumerate(actors):
        x = a.get('x', 0.5); face = a.get('face', 1); pose = a.get('pose', 'stand'); move = a.get('move')
        prog = ease(lt / max(0.1, dur * 0.85))
        alpha = 1.0
        prog = ease(lt / max(0.1, min(2.2, dur * 0.5)))
        if move == 'enter_left': x = (x - 0.55) + 0.55 * prog
        elif move == 'enter_right': x = (x + 0.55) - 0.55 * prog
        elif move == 'exit_right': x = x + (1.6 - x) * ease((lt - 0.8) / max(0.1, dur * 0.7))
        elif move == 'exit_left': x = x - (x + 0.6) * ease((lt - 0.8) / max(0.1, dur * 0.7))
        elif move == 'appear': alpha = ease(lt / 0.6)
        elif move == 'fade_out': alpha = 1 - ease((lt - dur * 0.4) / (dur * 0.5))
        pt = lt / 0.9 if pose == 'fall' else lt
        if move in ('enter_left', 'enter_right', 'exit_left', 'exit_right') and pose == 'stand':
            pose = 'walk'
            if (move.startswith('enter') and prog >= 0.999): pose = 'stand'
        y = GY + a.get('dy', 0)
        D.actor(cr, a['kind'], x * W, y, pt, face=face, pose=pose, scale=a.get('scale', 1.0), alpha=alpha, phase=i * 1.7)


def vignette():
    v = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(v)
    g = cairo.RadialGradient(W / 2, H * 0.5, H * 0.28, W / 2, H * 0.5, H * 0.72)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint(); return v


def frame_of(sc):
    """Automatic framing: fit all actors (their resting positions) big in the frame, ground at ~78% of the height."""
    cam = sc.get('cam', {})
    acts = sc.get('actors', [])
    if cam.get('close'):
        a = next((a for a in acts if a['kind'] == cam['close']), acts[0] if acts else {'kind': 'man', 'x': 0.5})
        h = D.PEOPLE.get(a['kind'], {'h': 300}).get('h', 300) * a.get('scale', 1.0)
        return 2.9, a.get('x', 0.5) * W + 20 * a.get('face', 1), GY - 0.80 * h
    xs = []
    for a in acts:
        x = a.get('x', 0.5); xs.append(x)
        if a.get('pose') in ('fall', 'lie'): xs += [x - 0.3 * a.get('face', 1), x + 0.12 * a.get('face', 1)]
    if not xs: xs = [0.5]
    lo, hi = min(xs), max(xs)
    need = (hi - lo) * W + 430
    z = min(1.75, max(1.05, W / need)) * cam.get('zoom_mul', 1.0)
    fx = (lo + hi) / 2 * W
    fy = GY - 0.23 * H / z
    return z, fx, fy


def camera(sc, lt, dur):
    z, fx, fy = frame_of(sc)
    push = 1 + 0.06 * ease(lt / max(0.5, dur))       # slow push-in
    return z * push, fx, fy + 10 * math.sin(lt * 0.4)


def render(story, lang, out_dir, preview=False):
    scenes = story['scenes']; slug = story['slug']; seed = sum(map(ord, slug))
    tmp = os.path.join(out_dir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    # 1) voice per scene -> timeline
    pcms, words, starts = [], [], []
    t = 0.6
    for i, sc in enumerate(scenes):
        text = sc['text'][lang]
        pcm, wb = voice(text.replace('*', ''), lang, os.path.join(tmp, f'v{i}.mp3'), preview)
        # keep emphasis marks from the script: tokens of the original text
        orig = text.split()
        if len(orig) == len(wb): wb = [(s, e, o) for (s, e, _), o in zip(wb, orig)]
        starts.append(t); pcms.append(pcm)
        words += [(t + s, t + e, w) for s, e, w in wb]
        t += len(pcm) / SR + GAP if not preview else (wb[-1][1] if wb else 1) + GAP
    ends = starts[1:] + [t]
    total = t + TAIL
    print(f'{lang}: {len(scenes)} scenes, {total:.1f}s', flush=True)
    emph = set(w.lower() for sc in scenes for w in sc.get('emph', []))
    # 2) audio
    vtrack = np.zeros(int(total * SR) + SR, np.float32)
    for st, pcm in zip(starts, pcms):
        a = int(st * SR); vtrack[a:a + len(pcm)] += pcm
    vtrack = vtrack[:int(total * SR)]
    env = np.convolve(np.abs(vtrack), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
    env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total, story.get('mood', 'sad'), seed)
    gain = 0.30 - 0.20 * env
    mix = vtrack * 1.0 + mus[:len(vtrack)] * gain[:len(mus)]
    wav = os.path.join(tmp, 'mix.f32')
    mix.astype(np.float32).tofile(wav)
    # 3) video
    mp4 = os.path.join(out_dir, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav,
                           '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    vig = vignette()
    nfr = int(total * FPS)
    wi = 0
    for fi in range(nfr):
        t = fi / FPS
        s = max(0, min(len(scenes) - 1, next((i for i, e in enumerate(ends) if t < e), len(scenes) - 1)))
        sc = scenes[s]; lt = t - starts[s] + 0.3; dur = ends[s] - starts[s]
        z, fx, fy = camera(sc, lt, dur)
        cr.save(); cr.translate(W / 2, H * 0.55); cr.scale(z, z); cr.translate(-fx, -fy)
        draw_world(cr, sc, lt, dur, seed + s)
        cr.restore()
        cr.set_source_surface(vig); cr.paint()
        # cut flash: quick dark dip at scene start
        if s > 0 and t - starts[s] < 0.16:
            cr.set_source_rgba(0, 0, 0, 1 - (t - starts[s]) / 0.16); cr.paint()
        if sc.get('counter'):
            c = sc['counter']; counter(cr, c.get(lang, c.get('en', '')), c['value'], ease((t - starts[s]) / 0.4))
        # caption: current word
        while wi + 1 < len(words) and words[wi + 1][0] <= t: wi += 1
        if words and words[wi][0] <= t <= words[wi][1] + 0.25 and t < ends[-1]:
            w = words[wi][2]; a = ease((t - words[wi][0]) / 0.07)
            caption(cr, w, a, w.startswith('*') or re.sub(r'\W', '', w).lower() in emph)
        if t >= ends[-1] - 0.1:
            a = ease((t - ends[-1] + 0.1) / 0.5)
            cr.set_source_rgba(0, 0, 0, 0.55 * a); cr.paint()
            block_text(cr, story['ending'][lang], 760, 78, a)
        progress(cr, t / total)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg failed')
    # 4) thumbnail
    thumb(story, lang, os.path.join(out_dir, f'{slug}_{lang}_thumb.jpg'), seed)
    return mp4, total


def thumb(story, lang, path, seed):
    sc = story['scenes'][story.get('thumb_scene', 0)]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    z, fx, fy = frame_of(sc); z *= 1.05
    cr.save(); cr.translate(W / 2, H * 0.62); cr.scale(z, z); cr.translate(-fx, -fy)
    draw_world(cr, sc, 1.2, 4, seed); cr.restore()
    g = cairo.LinearGradient(0, 0, 0, H * 0.5); g.add_color_stop_rgba(0, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.paint()
    block_text(cr, story['thumb_text'][lang].upper(), 330, 104, 1.0, (1, 1, 1))
    png = path[:-4] + '.png'; surf.write_to_png(png)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-q:v', '2', path], check=True); os.remove(png)


def post_files(story, lang, out_dir):
    p = story['post'][lang]; slug = story['slug']
    for k in ('title', 'description', 'hashtags'):
        open(os.path.join(out_dir, f'{slug}_{lang}_{k}.txt'), 'w', encoding='utf-8').write(p[k].strip())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('out'); ap.add_argument('--langs', default='en,sk')
    ap.add_argument('--preview', action='store_true'); a = ap.parse_args()
    story = json.load(open(a.story, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    res = {}
    for lang in a.langs.split(','):
        mp4, dur = render(story, lang, a.out, a.preview); post_files(story, lang, a.out); res[lang] = {'video': mp4, 'duration': dur}
    json.dump(res, open(os.path.join(a.out, 'result.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
