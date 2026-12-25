#!/usr/bin/env python3
"""3D how-it's-built Short: voice + captions + music + sfx over the rendered 3D frames (render.js), one mp4 per language.
    python3 build3d/make.py <episode.json> <framesdir> <outdir> [--langs en,sk] [--preview] [--fps 30]
The 3D frames have no text; this script draws (PIL): hook text on frame 0, beat tags (top), karaoke captions (safe zone y 1150-1500,
white bold Montserrat + soft shadow, the spoken word in the accent colour, never the Nori yellow box), the 1975/2025 labels on the
split-screen ending. Beats start at their fixed 'at' time (the 3D cuts are timed to them), like nowmation/rt60.py.
Writes <slug>_<lang>.mp4, _thumb.jpg, _title/_description/_hashtags/_question/_thumbtext.txt for nowmation/telegram_send.py."""
import argparse, glob, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); NOW = os.path.join(os.path.dirname(HERE), 'nowmation')
sys.path.insert(0, NOW)
import engine as E            # noqa: E402  voice(text, lang, path, preview) -> (pcm, [(start, end, word)])
import whatif as WF           # noqa: E402  sfx
from music import music, SR   # noqa: E402

W, H = 1080, 1920
ACC75, ACC25 = (255, 179, 71), (95, 211, 255)


def font_path():
    for pat in ('/usr/share/fonts/**/Montserrat-ExtraBold.*', '/usr/share/fonts/**/Montserrat-Black.*', '/usr/share/fonts/**/Montserrat-Bold.*',
                '/usr/share/fonts/**/Montserrat*wght*.ttf', '/usr/share/fonts/**/Montserrat*.ttf', '/usr/share/fonts/**/*.ttf'):
        f = sorted(x for x in glob.glob(pat, recursive=True) if 'italic' not in x.lower())
        if f: return f[0]


FONT = font_path(); _fc = {}


def font(size):
    size = max(8, int(size))
    if size not in _fc:
        f = ImageFont.truetype(FONT, size)
        try: f.set_variation_by_axes([820])          # variable Montserrat -> ExtraBold
        except Exception: pass
        _fc[size] = f
    return _fc[size]


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def shadow_text(img, items, s, blur=10, off=(0, 6), sh_a=150):
    """items: [(x, y, text, size, rgb, alpha)] drawn white/colour with a soft dark shadow and a thin dark outline"""
    if not items: return
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, t, sz, col, a in items:
        d.text((x + off[0] * s, y + off[1] * s), t, font=font(sz), fill=(0, 0, 0, int(sh_a * a)))
    lay = lay.filter(ImageFilter.GaussianBlur(blur * s)); img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    for x, y, t, sz, col, a in items:
        d.text((x, y), t, font=font(sz), fill=(*col, int(255 * a)), stroke_width=max(1, int(3 * s)), stroke_fill=(20, 20, 24, int(170 * a)))


def centered(text, size, cx, y, s):
    w = font(size).getlength(text); return cx - w / 2, y


def fit(text, size, maxw):
    """shrink a one-line title until it fits maxw (the 9:16 hook was cut off on both sides)"""
    w = font(size).getlength(text); return size if w <= maxw else size * maxw / w


SAY = {'sk': [(r'\b([Cc])entimet', r'\1entymet'), (r'\b([Mm])ilimet', r'\1ilymet'), (r'\b([Rr])ádioaktív', r'\1ádyoaktýv'), (r'\b([Dd])ifúzn', r'\1yfúzn'),
              (r'\b([Ff])iligrán', r'\1ilygrán'), (r'energetick', 'energetyck'), (r'\b([Ss])klotextil', r'\1klotextyl'), (r'\b([Ll])eopardi', r'\1eopardy'),
              (r'\bTip\b', 'Typ'), (r'\btip\b', 'typ'), (r'\b([Pp])oter', r'\1oťer'),
              # ^ owner, 2026-12-23 ("rozlišuj D a Ď"): loan words with a HARD d/t/n/l before i/í are respelled with y/ý for the voice only
(r'\bna m³', 'na meter kubický'), (r'\bbecquerel', 'bekerel'), (r'\bXPS\b', 'iks pé es'), (r'\bEPS\b', 'é pé es'), (r'\bm³', 'metrov kubických'), (r'\bBq\b', 'bekerelov')],
       'en': [(r'\bXPS\b', 'X P S'), (r'\bEPS\b', 'E P S'), (r'\bBq/m³', 'becquerels per cubic metre')]}
TENS = 'dvadsať|tridsať|štyridsať|päťdesiat|šesťdesiat|sedemdesiat|osemdesiat|deväťdesiat'
UNITS = 'jeden|jedna|jedno|dva|dve|tri|štyri|päť|šesť|sedem|osem|deväť'


def say(text, lang):
    """spoken text: fixed pronunciations + Slovak long number words split into parts (TTS misreads 'päťdesiatjeden')"""
    for a, b in SAY.get(lang, []): text = re.sub(a, b, text)
    if lang == 'sk':
        NUMW = rf'(?:{TENS}|{UNITS}|desať|\w+násť|dvesto|tristo|štyristo|päťsto|šesťsto|sedemsto|osemsto|deväťsto|sto)'
        text = re.sub(rf'\b(dvesto|tristo|štyristo|päťsto|šesťsto|sedemsto|osemsto|deväťsto|sto)(?={NUMW})', r'\1 ', text)
        text = re.sub(rf'\b(tisíc|dvetisíc)(?={NUMW})', r'\1 ', text)
        text = re.sub(rf'\b({TENS})({UNITS})', r'\1 \2', text)

    return text


def beat_voice(b, i, lang, tmp, preview, vdir=None):
    """(pcm, [(start, end, word)]) of one beat; captions keep the written words. vdir = the clips voicefirst.py made (same audio
    the 3D shots were timed to: TTS is not deterministic, so it must never be generated twice)"""
    if vdir and os.path.exists(os.path.join(vdir, lang, f'v{i}.npy')):
        pcm = np.load(os.path.join(vdir, lang, f'v{i}.npy')); wb = [tuple(x) for x in json.load(open(os.path.join(vdir, lang, f'v{i}.json'), encoding='utf-8'))['words']]
        return pcm, wb
    spoken = (b.get('say') or b.get('tts') or {}).get(lang) or say(b['text'][lang], lang)
    pcm, wb = E.voice(spoken, lang, os.path.join(tmp, f'v{i}.mp3'), preview)
    cw = b['text'][lang].split()
    if spoken != b['text'][lang] and wb and len(wb) != len(cw):          # captions keep the written words, timed proportionally on the spoken ones
        ns, nc = len(wb), len(cw); wb = [(wb[j * ns // nc][0], wb[min(ns - 1, (j + 1) * ns // nc - 1)][1], cw[j]) for j in range(nc)]
    if spoken != b['text'][lang] and len(wb) == len(cw):                 # captions show the written words, timed by the spoken ones
        wb = [(a, e, w) for (a, e, _), w in zip(wb, cw)]
    return pcm, wb


def voice_track(ep, lang, tmp, preview, vdir=None):
    beats = ep['beats']; starts, pcms, words = [], [], []; t_free = 0.0
    for i, b in enumerate(beats):
        pcm, wb = beat_voice(b, i, lang, tmp, preview, vdir)
        d = len(pcm) / SR if not preview else (wb[-1][1] if wb else 1)
        if preview and wb and i + 1 < len(beats):                         # preview only: fake timings squeezed into the beat's slot
            slot = beats[i + 1]['at'] - b['at'] - .25
            if d > slot > .5: k = slot / d; wb = [(a * k, e * k, w) for a, e, w in wb]; d = slot
        st = max(b['at'], t_free)
        if st - b['at'] > .6: print(f'WARNING {lang} beat {i} late by {st - b["at"]:.1f}s: shorten the line', flush=True)
        starts.append(st); pcms.append(pcm); words.append([(st + a, st + e, w) for a, e, w in wb]); t_free = st + d + .12
    comp = next((s for s in ep['shots'] if s['set'] == 'compare'), None)
    if not ep.get('ending'):                                             # long videos: the ending is a normal beat
        total = t_free + ep.get('tail', 6.0)
        if total > ep.get('video_seconds', 1e9): print(f'WARNING {lang}: {total:.1f}s is longer than the rendered {ep["video_seconds"]}s; cut', flush=True); total = ep['video_seconds']
        return starts, pcms, words, total
    end_start = max((comp['t0'] + .3) if comp else 0, t_free + .2)
    epcm, ewb = E.voice(ep['ending'][lang], lang, os.path.join(tmp, 'vend.mp3'), preview)
    edur = len(epcm) / SR if not preview else (ewb[-1][1] if ewb else 2)
    words.append([(end_start + a, end_start + e, w) for a, e, w in ewb])
    total = end_start + edur + .7
    if total > ep.get('video_seconds', 44): print(f'WARNING {lang}: {total:.1f}s is longer than the rendered {ep["video_seconds"]}s; cut', flush=True); total = ep['video_seconds']
    return starts + [end_start], pcms + [epcm], words, total


def chapter_sting():
    """chapter transition sound: a soft filtered-noise riser into a warm low hit + a quiet bell chord (own synth, no samples)"""
    x = np.arange(int(1.0 * SR)) / SR; rng = np.random.default_rng(7); n = rng.standard_normal(len(x))
    f = np.fft.rfftfreq(len(n), 1 / SR); n = np.fft.irfft(np.fft.rfft(n) * np.exp(-((f - 1400) / 1100) ** 2), len(n))
    rise = n / (np.abs(n).max() + 1e-9) * (x / x[-1]) ** 2.2 * 0.22
    y = np.arange(int(2.2 * SR)) / SR
    hit = np.sin(2 * np.pi * (70 - 25 * y) * y) * np.exp(-y * 6) * 0.45
    bell = sum(np.sin(2 * np.pi * fr * y) * g for fr, g in ((523.25, .5), (659.25, .35), (783.99, .3), (1046.5, .15))) * np.exp(-y * 2.2) * 0.16
    out = np.zeros(len(x) + len(y), np.float32); out[:len(x)] += rise; out[len(x):] += hit + bell
    return out, len(x) / SR           # (sound, time of the hit inside it)


def mix_audio(ep, starts, pcms, total, path, chs=None):
    n = int(total * SR) + SR; vt = np.zeros(n, np.float32)
    for st, pcm in zip(starts, pcms):
        a = int(st * SR); vt[a:a + len(pcm)] += pcm[:max(0, n - a)]
    fx = np.zeros(n, np.float32)
    def add(name, at, g=1.0):
        s_ = WF.sfx(name); a = int(max(0, at) * SR); fx[a:a + len(s_)] += g * s_[:max(0, n - a)]
    add('thud', 0.0, .8)                                           # sound hit on frame 0
    if ep.get('format') == 'long':                                 # long: the cuts inside a chapter dissolve quietly, the chapters get the sting
        st_, hit_ = chapter_sting()
        for k, (ct, _) in enumerate(chs or []):
            if k == 0: continue
            a = int(max(0, ct + .35 - hit_) * SR); fx[a:a + len(st_)] += st_[:max(0, n - a)]
    else:
        for s in ep['shots'][1:]: add('whoosh', s['t0'] - .12, .55)  # Short: a sound on every cut
    for name, at in ep.get('sfx_at', []): add(name, at, .8)
    env = np.convolve(np.abs(vt), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total + 1, ep.get('mood', 'warm'), sum(map(ord, ep['slug'])), root=os.path.join(NOW, 'music'))[:n]; mus = np.pad(mus, (0, n - len(mus)))
    mix = (vt + mus * (0.24 - 0.16 * env) + fx * 0.8)[:int(total * SR)]
    fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    peak = np.abs(mix).max()
    if peak > .98: mix *= .98 / peak
    mix.astype(np.float32).tofile(path)


def frame_files(framesdir):
    fs = sorted(glob.glob(os.path.join(framesdir, 'f_*.jpg')) + glob.glob(os.path.join(framesdir, 'f_*.png')))
    return {int(re.findall(r'f_(\d+)', os.path.basename(f))[0]): f for f in fs}


def render_lang(ep, lang, framesdir, outdir, preview, fps_r, fps_o, vdir=None):
    slug = ep['slug']; tmp = os.path.join(outdir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    starts, pcms, words, total = voice_track(ep, lang, tmp, preview, vdir)
    print(f'{lang}: {total:.1f}s', flush=True)
    wav = os.path.join(tmp, 'mix.f32'); mix_audio(ep, starts, pcms, total, wav)
    files = frame_files(framesdir); kmax = max(files)
    first = Image.open(files[min(files)]); ow, oh = (first.size if preview else (W, H)); s = ow / W
    allw = [w for grp in words for w in grp]; phs = []
    for grp in words:
        if grp: phs += [(a, b, [allw.index(grp[i]) for i in idx]) for a, b, idx in E.phrases(grp, maxw=3)]
    beats = ep['beats']; comp = next((x for x in ep['shots'] if x['set'] == 'compare'), None)
    t25 = next((b['at'] for b in beats if b.get('tag', {}).get('en') == 'SLAB'), 17.0)

    def draw(img, t):
        acc = ACC25 if t >= t25 - .05 else ACC75; items = []
        if t < 2.5 and ep.get('hook'):                                         # hook text on frame 0
            a = 1 - ease((t - 2.1) / .4); txt = ep['hook'][lang]; sz = fit(txt, 150 * s, ow * 0.86)
            x, y = centered(txt, sz, ow / 2, 300 * s, s); items.append((x, y, txt, sz, (255, 255, 255), a))
        for i, b in enumerate(beats):                                          # beat tag, top area, 2.6 s
            if b.get('tag') and starts[i] <= t < starts[i] + 2.6 and not (ep.get('hook') and t < 2.5):   # never on top of the hook
                lt = t - starts[i]; a = ease(lt / .15) * (1 - ease((lt - 2.3) / .3)); txt = b['tag'][lang]; sz = fit(txt, 86 * s, ow * 0.86) * (0.9 + 0.1 * ease(lt / .2))
                x, y = centered(txt, sz, ow / 2, 300 * s, s)
                bar = ImageDraw.Draw(img); bw = 120 * s; bar.rounded_rectangle([ow / 2 - bw / 2, y + sz * 1.18, ow / 2 + bw / 2, y + sz * 1.18 + 10 * s], 5 * s, fill=(*acc, int(255 * a)))
                items.append((x, y, txt, sz, (255, 255, 255), a))
        if comp and t >= comp['t0']:                                           # split-screen labels
            a = ease((t - comp['t0']) / .3); lb = ep.get('compare_labels', {'top': '1975', 'bottom': '2025'})
            items.append((60 * s, 250 * s, lb['top'], 120 * s, ACC75, a)); items.append((60 * s, (960 + 60) * s, lb['bottom'], 120 * s, ACC25, a))
        cp = [p for p in phs if p[0] - .05 <= t <= p[1] + .3]                    # karaoke caption, max 3 words
        if cp:
            a0, a1, idx = cp[-1]; a = ease((t - a0 + .05) / .12) * (1 - ease((t - a1 - .25) / .12)); sz = 88 * s
            toks = [allw[i][2] for i in idx]; sp = font(sz).getlength(' ')
            full = sum(font(sz).getlength(w) for w in toks) + sp * (len(toks) - 1)
            if full > ow * .86: sz *= ow * .86 / full; sp = font(sz).getlength(' '); full = sum(font(sz).getlength(w) for w in toks) + sp * (len(toks) - 1)
            x = (ow - full) / 2; y = 1300 * s
            for i, w in zip(idx, toks):
                said = t >= allw[i][0] - .02; cur = said and t <= allw[i][1] + .05
                items.append((x, y, w, sz, acc if cur else (255, 255, 255), a * (1 if said else .6))); x += font(sz).getlength(w) + sp
        shadow_text(img, items, s)
        return img

    out = os.path.join(outdir, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(fps_o), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast' if preview else 'slow', '-crf', '16', '-tune', 'animation',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    def base(t, with_labels=False):
        k = min(kmax, int(round(t * fps_r)))
        while k not in files and k > 0: k -= 1
        im = Image.open(files[k]).convert('RGBA'); im = im if im.size == (ow, oh) else im.resize((ow, oh), Image.LANCZOS)
        js = files[k].rsplit('.', 1)[0] + '.json'
        if with_labels and os.path.exists(js): draw_labels(im, json.load(open(js)), ow, oh, s, lang, ep.get('labelText', {}), False)
        return im
    for k in range(int(total * fps_o)):
        t = k / fps_o; ff.stdin.write(draw(base(t, True), t).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode: sys.exit('ffmpeg failed')
    fit_telegram(out, total)
    # thumbnail: a strong frame + the thumb text big
    th = base(ep.get('thumb_at', 33.8)); s2 = th.size[0] / W; tt = ep['thumb_text'][lang]; parts = re.split(r'\s+vs\s+', tt)
    it = []
    if len(parts) == 2:
        for j, (p_, col) in enumerate(((parts[0], ACC75), ('vs', (255, 255, 255)), (parts[1], ACC25))):
            sz = (150 if j != 1 else 90) * s2; sz = min(sz, 0.9 * th.size[0] / max(1, font(sz).getlength(p_)) * sz)
            x, y = centered(p_, sz, th.size[0] / 2, (300 + [0, 165, 270][j]) * s2, s2); it.append((x, y, p_, sz, col, 1))
    else:
        sz = 140 * s2; x, y = centered(tt, sz, th.size[0] / 2, 320 * s2, s2); it.append((x, y, tt, sz, (255, 255, 255), 1))
    import thumbstyle   # owner 2026-12-23: the 3D channels' own look (light, technical labels, one orange word)
    thumbstyle.compose(base(ep.get('thumb_at', 33.8)).convert('RGB'), tt, 'build').save(os.path.join(outdir, f'{slug}_{lang}_thumb.jpg'), quality=90)
    for k, v in (('title', ep['title']), ('description', ep['description']), ('hashtags', ep['hashtags']), ('question', ep['question']), ('thumbtext', ep['thumb_text'])):
        open(os.path.join(outdir, f'{slug}_{lang}_{k}.txt'), 'w', encoding='utf-8').write(v[lang])
    print('wrote', out, flush=True)


LIMIT = 47e6   # nowmation/telegram_send.py re-encodes anything over 48 MB at crf 27 / 720p: stay under it ourselves


def fit_telegram(path, total):
    """If the crf-16 file is over ~47 MB, re-encode it 2-pass (preset slow, tune animation) at the highest bitrate that fits,
    so Telegram gets our best-quality 1080x1920 file instead of telegram_send.py's crf-27 720p shrink."""
    if os.path.getsize(path) <= LIMIT: return
    big = path[:-4] + '_crf16.mp4'; os.replace(path, big); br = int(LIMIT * 8 / total / 1000 - 160 - 150)   # kbit/s video
    for k in range(3):
        for ps in (1, 2):
            cmd = ['ffmpeg', '-v', 'error', '-y', '-i', big, '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-b:v', f'{br}k',
                   '-maxrate', f'{int(br * 1.5)}k', '-bufsize', f'{br * 2}k', '-pix_fmt', 'yuv420p', '-pass', str(ps), '-passlogfile', big + '.log']
            cmd += ['-an', '-f', 'null', '/dev/null'] if ps == 1 else ['-c:a', 'copy', '-movflags', '+faststart', path]
            subprocess.run(cmd, check=True)
        if os.path.getsize(path) <= LIMIT: break
        br = int(br * 0.9)
    print(f'fit for Telegram: {os.path.getsize(path) / 1e6:.1f} MB at {br} kbit/s (crf-16 master kept as {os.path.basename(big)})', flush=True)
    for f in glob.glob(big + '.log*'): os.remove(f)


# ------------------------------------------------------------------ LONG video (16:9, 1920x1080)
LW, LH = 1920, 1080
CH_NAME = {'en': os.environ.get('CHANNEL_EN', 'nowMation'), 'sk': 'Príbehobox', 'de': os.environ.get('CHANNEL_DE', '')}   # owner 2026-12-23: new EN + DE channels, names follow
SUB = {'en': 'SUBSCRIBE', 'sk': 'ODBERAŤ', 'de': 'ABONNIEREN'}; CHAP = {'en': 'CHAPTER', 'sk': 'KAPITOLA', 'de': 'KAPITEL'}


def fmt_ts(t): t = int(t); return f'{t // 60}:{t % 60:02d}'


def chapter_times(ep, starts):
    """[(seconds, title)] from ep['chapters'] = [{beat: i, title: {en, sk}}]; the first chapter is always 0:00 (YouTube rule)"""
    out = []
    for i, c in enumerate(ep.get('chapters', [])):
        out.append((0.0 if i == 0 else c.get('at', starts[min(c['beat'], len(starts) - 1)]), c['title']))
    return out


def with_chapters(desc, chs, lang):
    """replace the 'Chapters:' / 'Kapitoly:' block of the description with the real voice-over times"""
    block = '\n'.join(f'{fmt_ts(t)} {ti[lang]}' for t, ti in chs)
    head = {'en': 'Chapters:', 'sk': 'Kapitoly:', 'de': 'Kapitel:'}[lang]
    lines = desc.split('\n')
    if any(l.strip().startswith(head) for l in lines):
        out, skip = [], False
        for l in lines:
            if l.strip().startswith(head): out.append(head); out.append(block); skip = True; continue
            if skip and re.match(r'^\s*\d+:\d\d', l): continue
            skip = False; out.append(l)
        return '\n'.join(out)
    parts = desc.split('\n\n'); parts.insert(1, head + '\n' + block); return '\n\n'.join(parts)


def layout_labels(labs, W_, H_, fs, long=True):
    """same layout as episode.js layoutLabels: a column per side, sorted by anchor height, kept between the top and the caption band"""
    top, bot = H_ * .11, H_ * (.76 if long else .6); out = [dict(L, px=L['x'] * W_, py=L['y'] * H_) for L in labs]
    for side in ('l', 'r'):
        col = sorted([L for L in out if L['side'] == side], key=lambda L: L['py'])
        if not col: continue
        gap = min(fs * 1.9, (bot - top) / max(1, len(col) - 1)); last = -1e9
        for L in col: L['ly'] = max(top, min(bot, L['py'] - fs * .6), last + gap); last = L['ly']
        over = col[-1]['ly'] - bot
        if over > 0:
            for L in col: L['ly'] -= over
        prev = top - gap
        for L in col: L['ly'] = max(L['ly'], prev + gap); prev = L['ly']
        ex = W_ - 40 if side == 'r' else 40                       # leader lines must not cross: swap label slots until no pair intersects
        def cross(a, b):
            def ccw(p, q, r): return (r[1] - p[1]) * (q[0] - p[0]) > (q[1] - p[1]) * (r[0] - p[0])
            A, B, C, D_ = (a['px'], a['py']), (ex, a['ly']), (b['px'], b['py']), (ex, b['ly'])
            return ccw(A, C, D_) != ccw(B, C, D_) and ccw(A, B, C) != ccw(A, B, D_)
        for _ in range(20):
            sw = False
            for i in range(len(col)):
                for j in range(i + 1, len(col)):
                    if cross(col[i], col[j]): col[i]['ly'], col[j]['ly'] = col[j]['ly'], col[i]['ly']; sw = True
            if not sw: break
    return out


LABEL_DE = {'0.8 m': '0,8 m', '1 · PLASTERBOARD': '1 · GIPSKARTON', '2 · VAPOUR BARRIER': '2 · DAMPFBREMSE', '3 · BETWEEN RAFTERS · ≈ 20 cm': '3 · ZWISCHEN DEN SPARREN · ≈ 20 cm', '3 · INSULATION UNDER RAFTERS': '3 · UNTERSPARRENDÄMMUNG', '4 · DIFFUSION MEMBRANE': '4 · UNTERSPANNBAHN', '5 · COUNTER-BATTENS · AIR GAP': '5 · KONTERLATTUNG · LUFTSCHICHT', '6 · BATTENS': '6 · DACHLATTEN', '7 · TILES': '7 · DACHZIEGEL', 'ADHESIVE: EDGE STRIP + DABS': 'KLEBER: RANDWULST + PUNKTE', 'AIR GAP': 'LUFTSCHICHT', 'BACKFILL': 'VERFÜLLUNG', 'BASE COAT + MESH': 'UNTERPUTZ + GEWEBE', 'BELOW THE FROST LINE': 'UNTER DER FROSTGRENZE', 'CLAY BLOCK WALL': 'ZIEGELWAND', 'CLAY BLOCKS · 1 mm JOINTS': 'ZIEGEL · 1-mm-FUGEN', 'COLD EDGE': 'KALTE KANTE', 'COMPACTED GRAVEL': 'VERDICHTETER SCHOTTER', 'CONCRETE SLAB · 15 cm': 'BODENPLATTE · 15 cm', 'CONCRETE SLAB': 'BODENPLATTE', 'CRACK': 'RISS', 'DIFFUSION MEMBRANE': 'UNTERSPANNBAHN', 'DOWELS · 6 PER m²': 'DÜBEL · JE NACH SYSTEM', 'DOWELS': 'DÜBEL', 'EDGE STRIP': 'RANDDÄMMSTREIFEN', 'FACADE INSULATION': 'FASSADENDÄMMUNG', 'FIRST ROW · min. 10 mm MORTAR': 'ERSTE REIHE · 1–3 cm MÖRTEL', 'FIRST ROW': 'ERSTE REIHE', 'FLOOR LAYERS': 'BODENAUFBAU', 'FLOOR': 'BODEN', 'FOAM': 'SCHAUM', 'FOIL': 'FOLIE', 'FOUNDATION STRIP · ≥ 0.8 m deep': 'STREIFENFUNDAMENT · ≥ 0,8 m tief', 'FOUNDATIONS': 'FUNDAMENTE', 'FROST LINE · 0.8 m': 'FROSTGRENZE · ab 0,8 m', 'GAP AROUND THE PIPE': 'SPALT UM DAS ROHR', 'GRAVEL': 'SCHOTTER', 'INSIDE TAPE · VAPOUR-TIGHT': 'INNENBAND · DAMPFDICHT', 'INSULATION BOARDS · 15–20 cm': 'DÄMMPLATTEN · ab 12 cm', 'INSULATION STRIP': 'DÄMMSTREIFEN', 'INSULATION': 'DÄMMUNG', 'LEVELLING MORTAR · min. 10 mm': 'AUSGLEICHSMÖRTEL · 1–3 cm', 'LINTEL · bearing ≥ 125 mm': 'STURZ · Auflager ≥ 115 mm', 'MEMBRANE': 'BAHN', 'OUTSIDE TAPE · BREATHABLE': 'AUSSENBAND · DIFFUSIONSOFFEN', 'PLASTERBOARD': 'GIPSKARTON', 'PRIMER': 'GRUNDIERUNG', 'REBAR CAGE': 'BEWEHRUNGSKORB', 'RING BEAM · REINFORCED CONCRETE': 'RINGANKER · STAHLBETON', 'RING BEAM': 'RINGANKER', 'ROOF': 'DACH', 'SCREED · ≥ 45 mm over pipes': 'ESTRICH · ≥ 45 mm über den Rohren', 'SHUTTERING BLOCKS + CONCRETE': 'SCHALUNGSSTEINE + BETON', 'SOIL': 'ERDREICH', 'THERMAL INSULATION · 12 cm': 'WÄRMEDÄMMUNG · 12 cm', 'THIN RENDER': 'DÜNNPUTZ', 'TILES': 'FLIESEN', 'TOO SHALLOW': 'ZU FLACH', 'UNDERFLOOR HEATING': 'FUSSBODENHEIZUNG', 'VAPOUR BARRIER': 'DAMPFBREMSE', 'VENT PIPE': 'ENTLÜFTUNGSROHR', 'WALL BASE': 'SOCKEL', 'WALLS': 'WÄNDE', 'WATERPROOFING = RADON BARRIER': 'ABDICHTUNG = RADONSPERRE', 'WATERPROOFING · RADON': 'ABDICHTUNG · RADON', 'WINDOW FRAME': 'FENSTERRAHMEN', 'XPS · CLOSED CELLS': 'XPS · GESCHLOSSENE ZELLEN'}   # German texts of the 3D set labels (sections.js etc. carry en/sk only; owner 2026-12-23: DE channel)


LABEL_EN = {'FIRST ROW · min. 10 mm MORTAR': 'FIRST ROW · 1–3 cm MORTAR', 'LEVELLING MORTAR · min. 10 mm': 'LEVELLING MORTAR · 1–3 cm',
            'LINTEL · bearing ≥ 125 mm': 'LINTEL · bearing ≥ 115 mm', 'DOWELS · 6 PER m²': 'DOWELS · BY SYSTEM',
            'INSULATION BOARDS · 15–20 cm': 'INSULATION BOARDS · 12 cm +', 'FROST LINE · 0.8 m': 'FROST LINE · from 0.8 m'}   # owner 2026-12-24: EN/DE follow German/EU sources, not SK


def draw_labels(img, labs, ow, oh, s, lang, ltext, long=True):
    """3D labels (anchors from render.js) in side columns with leader lines; drawn on a transparent layer"""
    if not labs: return
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); fs = (30 if long else 34) * s
    for L in layout_labels(labs, ow, oh, fs, long):
        tdict = (L.get('text') or ltext.get(L['id']) or {}); txt = tdict.get(lang) or (LABEL_DE.get(tdict.get('en', ''), tdict.get('en')) if lang == 'de' else None) or L['id']
        if lang == 'en': txt = LABEL_EN.get(txt, txt)
        tw = font(fs).getlength(txt); pw, ph = tw + 36 * s, fs * 1.6; a = L['a']
        lx = ow - 40 * s - pw if L['side'] == 'r' else 40 * s; ly = L['ly'] - ph / 2
        d.line([(L['px'], L['py']), (lx if L['side'] == 'r' else lx + pw, L['ly'])], fill=(255, 255, 255, int(230 * a)), width=max(1, int(3 * s)))
        d.ellipse([L['px'] - 7 * s, L['py'] - 7 * s, L['px'] + 7 * s, L['py'] + 7 * s], fill=(255, 255, 255, int(255 * a)))
        d.rounded_rectangle([lx, ly, lx + pw, ly + ph], ph * .3, fill=(18, 22, 30, int(215 * a)))
        d.text((lx + 18 * s, ly + ph / 2), txt, font=font(fs), fill=(255, 255, 255, int(255 * a)), anchor='lm')
    img.alpha_composite(ov)


def render_long(ep, lang, framesdir, outdir, preview, fps_r, fps_o, vdir=None):
    slug = ep['slug']; tmp = os.path.join(outdir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    starts, pcms, words, total = voice_track(ep, lang, tmp, preview, vdir)
    print(f'{lang}: long {total:.1f}s', flush=True)
    sub = ep.get('subscribe'); sub_t = starts[sub['beat']] + sub.get('offset', 0.3) if sub else None
    if sub_t is not None: ep = dict(ep, sfx_at=list(ep.get('sfx_at', [])) + [['pop', sub_t + .9], ['ding', sub_t + 1.0]])
    chs = chapter_times(ep, starts)
    wav = os.path.join(tmp, 'mix.f32'); mix_audio(ep, starts, pcms, total, wav, chs)
    files = frame_files(framesdir); kmax = max(files)
    first = Image.open(files[min(files)]); ow, oh = (first.size if preview else (LW, LH)); s = ow / LW
    allw = [w for grp in words for w in grp]; phs = []
    for grp in words:
        if grp: phs += [(a, b, [allw.index(grp[i]) for i in idx]) for a, b, idx in E.phrases(grp, maxw=4)]
    beats = ep['beats']; acc = tuple(int(ep.get('accent', '#ffb347')[i:i + 2], 16) for i in (1, 3, 5))
    ltext = ep.get('labelText', {})

    def pill(ov, x, y, w, h, a, fill=(18, 22, 30), alpha=.85):
        d = ImageDraw.Draw(ov); d.rounded_rectangle([x, y, x + w, y + h], h * .3, fill=(*fill, int(255 * alpha * a)))

    def draw(img, t, labs):
        items = []; ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        draw_labels(img, labs, ow, oh, s, lang, ltext, True)
        # beat label (the script's one on-screen label), top left
        for i, b in enumerate(beats):
            lab = (b.get('label') or {}).get(lang)
            if lab and starts[i] <= t < starts[i] + 3.2:
                lt = t - starts[i]; a = ease(lt / .2) * (1 - ease((lt - 2.9) / .3)); sz = 46 * s; tw = font(sz).getlength(lab)
                pill(ov, 60 * s, 56 * s, tw + 60 * s, sz * 1.7, a); d = ImageDraw.Draw(ov)
                d.rounded_rectangle([60 * s, 56 * s, 70 * s, 56 * s + sz * 1.7], 4 * s, fill=(*acc, int(255 * a)))
                d.text((95 * s, 56 * s + sz * .85), lab, font=font(sz), fill=(255, 255, 255, int(255 * a)), anchor='lm')
        # chapter card: drawn by chapter_card() before draw() (it blurs the picture under it)
        # mid-video subscribe gag (the channel's own look): a red button pops in, gets pressed, the bell rings
        if sub_t is not None and sub_t <= t < sub_t + 3.0:
            lt = t - sub_t; a = ease(lt / .25) * (1 - ease((lt - 2.6) / .4)); press = 1 - .08 * max(0, 1 - abs(lt - .95) / .15)
            sz = 54 * s * press; txt = SUB[lang] + ' 🔔'.replace(' 🔔', ''); tw = font(sz).getlength(txt); bw, bh = tw + 110 * s, sz * 1.9
            bx, by = ow / 2 - bw / 2, oh * .2
            pill(ov, bx, by, bw, bh, a, fill=(214, 40, 40), alpha=1); d = ImageDraw.Draw(ov)
            d.text((bx + 40 * s, by + bh / 2), txt, font=font(sz), fill=(255, 255, 255, int(255 * a)), anchor='lm')
            cx, cy, r = bx + bw - 45 * s, by + bh / 2, 16 * s * press; sw = .35 * math.sin(lt * 30) if 1.0 < lt < 1.8 else 0
            d.pieslice([cx - r, cy - r, cx + r, cy + r * 1.3], 180 + sw * 57, 360 + sw * 57, fill=(255, 255, 255, int(255 * a)))
            d.ellipse([cx - 4 * s, cy + r * .9, cx + 4 * s, cy + r * .9 + 8 * s], fill=(255, 255, 255, int(255 * a)))
        # end card: the last 6 s, channel name + the comment question
        if t > total - 6.0 and ep.get('question'):
            a = ease((t - (total - 6.0)) / .6)
            band = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(band).rectangle([0, 0, ow, oh], fill=(10, 12, 16, int(120 * a))); img.alpha_composite(band)
            if CH_NAME[lang]: items.append((*centered(CH_NAME[lang], 64 * s, ow / 2, oh * .2, s), CH_NAME[lang], 64 * s, acc, a))   # no name yet = no name on the card
            q = ep['question'][lang]; qs = 60 * s
            while font(qs).getlength(q) > ow * .84 and qs > 30 * s: qs -= 2 * s
            items.append((*centered(q, qs, ow / 2, oh * .34, s), q, qs, (255, 255, 255), a))
        # captions: lower third, max 4 words, spoken word in the accent colour
        cp = [p for p in phs if p[0] - .05 <= t <= p[1] + .3]
        if cp:
            a0, a1, idx = cp[-1]; a = ease((t - a0 + .05) / .12) * (1 - ease((t - a1 - .25) / .12)); sz = 60 * s
            toks = [allw[i][2] for i in idx]; sp = font(sz).getlength(' ')
            full = sum(font(sz).getlength(w) for w in toks) + sp * (len(toks) - 1)
            if full > ow * .8: sz *= ow * .8 / full; sp = font(sz).getlength(' '); full = sum(font(sz).getlength(w) for w in toks) + sp * (len(toks) - 1)
            x = (ow - full) / 2; y = oh * .84
            for i, w in zip(idx, toks):
                said = t >= allw[i][0] - .02; cur = said and t <= allw[i][1] + .05
                items.append((x, y, w, sz, acc if cur else (255, 255, 255), a * (1 if said else .6))); x += font(sz).getlength(w) + sp
        img.alpha_composite(ov); shadow_text(img, items, s)
        return img

    P = ep.get('chapter_pause', 2.8); NCH = len(chs)

    def chapter_card(img, t):
        """chapter transition (owner, 2026-12-23: "ide sa z jednej kapitoly do ďalšej bez pauzy, vyzerá to amatérsky"): the picture blurs and
        darkens, the cut to the new chapter's shot happens under it, 'KAPITOLA 4 / 10' + the title slide in with a growing accent line and the
        chapter dots, then everything clears just before the first sentence of the new chapter"""
        for k, (ct, ti) in enumerate(chs):
            if k == 0 or not (ct - .45 <= t < ct + P): continue
            lt = t - ct; b_ = ease((lt + .45) / .45) * (1 - ease((lt - (P - .75)) / .6))
            if b_ <= 0: continue
            bl = img.filter(ImageFilter.GaussianBlur(16 * s * b_)); dk = Image.new('RGBA', img.size, (8, 10, 14, int(165 * b_)))
            bl.alpha_composite(dk); img.paste(bl)
            items = []; ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            ta = ease((lt - .05) / .35) * (1 - ease((lt - (P - .75)) / .5))
            kick = f'{CHAP[lang]} {k} / {NCH - 1}'; ks = 38 * s
            items.append((*centered(kick, ks, ow / 2, oh * .335 - 14 * s * (1 - ease((lt - .05) / .4)), s), kick, ks, acc, ta))
            title = ti[lang].upper(); ts = 92 * s
            while font(ts).getlength(title) > ow * .84 and ts > 40 * s: ts -= 2 * s
            ya = ease((lt - .2) / .5); tw = font(ts).getlength(title)
            items.append((*centered(title, ts, ow / 2, oh * .40 + 40 * s * (1 - ya), s), title, ts, (255, 255, 255), ta * ya))
            lw = tw * ease((lt - .45) / .6); ly = oh * .40 + ts * 1.32
            if lw > 1: d.rounded_rectangle([ow / 2 - lw / 2, ly, ow / 2 + lw / 2, ly + 8 * s], 4 * s, fill=(*acc, int(255 * ta)))
            n_ = NCH - 1; gap_ = 46 * s; x0 = ow / 2 - gap_ * (n_ - 1) / 2; dy = oh * .66
            for j in range(1, NCH):
                cx = x0 + gap_ * (j - 1); da = ta * ease((lt - .3 - .04 * j) / .3)
                if j < k: d.ellipse([cx - 8 * s, dy - 8 * s, cx + 8 * s, dy + 8 * s], fill=(*acc, int(230 * da)))
                elif j == k:
                    r_ = (11 + 3 * math.sin(lt * 6)) * s; d.ellipse([cx - r_, dy - r_, cx + r_, dy + r_], fill=(*acc, int(255 * da)))
                else: d.ellipse([cx - 7 * s, dy - 7 * s, cx + 7 * s, dy + 7 * s], outline=(255, 255, 255, int(150 * da)), width=max(1, int(2 * s)))
            img.alpha_composite(ov); shadow_text(img, items, s, blur=14, sh_a=190)
        return img

    cuts = [x['t0'] for x in ep['shots'][1:] if all(abs(x['t0'] - ct) > .05 for ct, _ in chs)]   # in-chapter cuts dissolve (0.35 s)

    out = os.path.join(outdir, f'{slug}_{lang}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(fps_o), '-i', '-',
                           '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast' if preview else 'slow', '-crf', '18', '-tune', 'animation',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    def base(t):
        k = min(kmax, int(round(t * fps_r)))
        while k not in files and k > 0: k -= 1
        im = Image.open(files[k]).convert('RGBA'); js = files[k].rsplit('.', 1)[0] + '.json'
        labs = json.load(open(js)) if os.path.exists(js) else []
        return (im if im.size == (ow, oh) else im.resize((ow, oh), Image.LANCZOS)), labs
    for k in range(int(total * fps_o)):
        t = k / fps_o; im, labs = base(t)
        c0 = next((c for c in cuts if c <= t < c + .35), None)
        if c0 is not None:                                                   # dissolve from the last frame of the previous shot
            prev, _ = base(c0 - 1.5 / fps_r); im = Image.blend(prev, im, ease((t - c0) / .35))
        if any(ct - .45 <= t < ct + P - .3 for ct, _ in chs[1:]): labs = []     # no 3D labels on top of the chapter card
        im = chapter_card(im, t)
        ff.stdin.write(draw(im, t, labs).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode: sys.exit('ffmpeg failed')
    # YouTube thumbnail 1280x720: a strong frame + 2 lines of big text (thumb_text, '|' = line break)
    th, _ = base(ep.get('thumb_at', total * .5)); th = th.resize((1280, 720), Image.LANCZOS); s2 = 1280 / LW
    lines = ep['thumb_text'][lang].split('|'); it = []
    for j, ln in enumerate(lines):
        sz = 150 * s2
        while font(sz).getlength(ln) > 1280 * .6 and sz > 40: sz -= 4
        it.append((60, 90 + j * sz * 1.12, ln, sz, acc if j == len(lines) - 1 else (255, 255, 255), 1))
    import thumbstyle
    thumbstyle.compose(base(ep.get('thumb_at', total * .5))[0].resize((1280, 720), Image.LANCZOS).convert('RGB'), ep['thumb_text'][lang], 'build').save(os.path.join(outdir, f'{slug}_{lang}_thumb.jpg'), quality=92)
    for k_, tt_ in ((2, total * .3), (3, total * .72)):       # owner 2026-12-24: 3 variants for YouTube 'Test & compare'
        thumbstyle.compose(base(tt_)[0].resize((1280, 720), Image.LANCZOS).convert('RGB'), ep['thumb_text'][lang], 'build').save(os.path.join(outdir, f'{slug}_{lang}_thumb{k_}.jpg'), quality=92)
    desc = with_chapters(ep['description'][lang], chs, lang)
    for k, v in (('title', ep['title'][lang]), ('description', desc), ('hashtags', ep['hashtags'][lang]), ('question', ep.get('question', {}).get(lang, '')), ('thumbtext', ep['thumb_text'][lang])):
        open(os.path.join(outdir, f'{slug}_{lang}_{k}.txt'), 'w', encoding='utf-8').write(v)
    print('wrote', out, '| chapters:', ', '.join(fmt_ts(t) for t, _ in chs), flush=True)


def own_thumb(ep, outdir, langs):
    """thumb_file (next to the episode, composed by hand, e.g. episodes/thumb_lift.py) replaces the automatic thumbnail"""
    f = os.path.join(HERE, 'episodes', ep.get('thumb_file') or '-')
    if os.path.exists(f):
        for lang in langs: Image.open(f).convert('RGB').save(os.path.join(outdir, f"{ep['slug']}_{lang}_thumb.jpg"), quality=93)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('frames'); ap.add_argument('out')
    ap.add_argument('--langs', default='en,sk'); ap.add_argument('--preview', action='store_true')
    ap.add_argument('--fps', type=float, default=30, help='fps the frames were rendered at'); ap.add_argument('--out-fps', type=float, default=None)
    ap.add_argument('--voice', default=None, help='voicefirst.py output dir (its episode.json + voice clips)')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    vdir = os.path.join(a.voice, 'voice') if a.voice else None
    ep = json.load(open(os.path.join(a.voice, 'episode.json') if a.voice else a.episode, encoding='utf-8'))
    for lang in a.langs.split(','):
        (render_long if ep.get('format') == 'long' else render_lang)(ep, lang, a.frames, a.out, a.preview, a.fps, a.out_fps or a.fps, vdir)
    own_thumb(ep, a.out, a.langs.split(','))


if __name__ == '__main__':
    main()
