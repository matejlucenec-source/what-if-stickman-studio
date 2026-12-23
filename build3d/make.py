#!/usr/bin/env python3
"""3D how-it's-built Short: voice + captions + music + sfx over the rendered 3D frames (render.js), one mp4 per language.
    python3 build3d/make.py <episode.json> <framesdir> <outdir> [--langs en,sk] [--preview] [--fps 30]
The 3D frames have no text; this script draws (PIL): hook text on frame 0, beat tags (top), karaoke captions (safe zone y 1150-1500,
white bold Montserrat + soft shadow, the spoken word in the accent colour, never the Nori yellow box), the 1975/2025 labels on the
split-screen ending. Beats start at their fixed 'at' time (the 3D cuts are timed to them), like nowmation/rt60.py.
Writes <slug>_<lang>.mp4, _thumb.jpg, _title/_description/_hashtags/_question/_thumbtext.txt for nowmation/telegram_send.py."""
import argparse, glob, json, os, re, subprocess, sys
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


def voice_track(ep, lang, tmp, preview):
    beats = ep['beats']; starts, pcms, words = [], [], []; t_free = 0.0
    for i, b in enumerate(beats):
        pcm, wb = E.voice(b['text'][lang], lang, os.path.join(tmp, f'v{i}.mp3'), preview)
        d = len(pcm) / SR if not preview else (wb[-1][1] if wb else 1)
        st = max(b['at'], t_free)
        if st - b['at'] > .6: print(f'WARNING {lang} beat {i} late by {st - b["at"]:.1f}s: shorten the line', flush=True)
        starts.append(st); pcms.append(pcm); words.append([(st + a, st + e, w) for a, e, w in wb]); t_free = st + d + .12
    comp = next((s for s in ep['shots'] if s['set'] == 'compare'), None)
    end_start = max((comp['t0'] + .3) if comp else 0, t_free + .2)
    epcm, ewb = E.voice(ep['ending'][lang], lang, os.path.join(tmp, 'vend.mp3'), preview)
    edur = len(epcm) / SR if not preview else (ewb[-1][1] if ewb else 2)
    words.append([(end_start + a, end_start + e, w) for a, e, w in ewb])
    total = end_start + edur + .7
    if total > ep.get('video_seconds', 44): print(f'WARNING {lang}: {total:.1f}s is longer than the rendered {ep["video_seconds"]}s; cut', flush=True); total = ep['video_seconds']
    return starts + [end_start], pcms + [epcm], words, total


def mix_audio(ep, starts, pcms, total, path):
    n = int(total * SR) + SR; vt = np.zeros(n, np.float32)
    for st, pcm in zip(starts, pcms):
        a = int(st * SR); vt[a:a + len(pcm)] += pcm[:max(0, n - a)]
    fx = np.zeros(n, np.float32)
    def add(name, at, g=1.0):
        s_ = WF.sfx(name); a = int(max(0, at) * SR); fx[a:a + len(s_)] += g * s_[:max(0, n - a)]
    add('thud', 0.0, .8)                                           # sound hit on frame 0
    for s in ep['shots'][1:]: add('whoosh', s['t0'] - .12, .55)  # a sound on every cut
    for name, at in ep.get('sfx_at', []): add(name, at, .8)
    env = np.convolve(np.abs(vt), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); env = np.clip(env / max(1e-6, env.max()) * 4, 0, 1)
    mus = music(total + 1, ep.get('mood', 'warm'), sum(map(ord, ep['slug'])), root=os.path.join(NOW, 'music'))[:n]; mus = np.pad(mus, (0, n - len(mus)))
    mix = (vt + mus * (0.24 - 0.16 * env) + fx * 0.8)[:int(total * SR)]
    fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    mix.astype(np.float32).tofile(path)


def frame_files(framesdir):
    fs = sorted(glob.glob(os.path.join(framesdir, 'f_*.jpg')) + glob.glob(os.path.join(framesdir, 'f_*.png')))
    return {int(re.findall(r'f_(\d+)', os.path.basename(f))[0]): f for f in fs}


def render_lang(ep, lang, framesdir, outdir, preview, fps_r, fps_o):
    slug = ep['slug']; tmp = os.path.join(outdir, f'tmp_{lang}'); os.makedirs(tmp, exist_ok=True)
    starts, pcms, words, total = voice_track(ep, lang, tmp, preview)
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
            a = 1 - ease((t - 2.1) / .4); txt = ep['hook'][lang]; sz = 150 * s
            x, y = centered(txt, sz, ow / 2, 300 * s, s); items.append((x, y, txt, sz, (255, 255, 255), a))
        for i, b in enumerate(beats):                                          # beat tag, top area, 2.6 s
            if b.get('tag') and starts[i] <= t < starts[i] + 2.6:
                lt = t - starts[i]; a = ease(lt / .15) * (1 - ease((lt - 2.3) / .3)); txt = b['tag'][lang]; sz = 86 * s * (0.9 + 0.1 * ease(lt / .2))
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
    def base(t):
        k = min(kmax, int(round(t * fps_r)))
        while k not in files and k > 0: k -= 1
        im = Image.open(files[k]).convert('RGBA')
        return im if im.size == (ow, oh) else im.resize((ow, oh), Image.LANCZOS)
    for k in range(int(total * fps_o)):
        t = k / fps_o; ff.stdin.write(draw(base(t), t).convert('RGB').tobytes())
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
    shadow_text(th, it, s2, blur=14, sh_a=200); th.convert('RGB').save(os.path.join(outdir, f'{slug}_{lang}_thumb.jpg'), quality=90)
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


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('frames'); ap.add_argument('out')
    ap.add_argument('--langs', default='en,sk'); ap.add_argument('--preview', action='store_true')
    ap.add_argument('--fps', type=float, default=30, help='fps the frames were rendered at'); ap.add_argument('--out-fps', type=float, default=None)
    a = ap.parse_args(); ep = json.load(open(a.episode, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    for lang in a.langs.split(','):
        render_lang(ep, lang, a.frames, a.out, a.preview, a.fps, a.out_fps or a.fps)


if __name__ == '__main__':
    main()
