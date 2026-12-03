#!/usr/bin/env python3
"""Render one animated stickman 'What if' Short (1080x1920, 30 fps) once, then dub it: an English and a Slovak MP4.

    python3 studio/make_short.py script.json out/<slug>

script.json: {"slug", "title_en", "title_sk", "hook_en", "hook_sk", "beats": [{"en", "sk", "action", "prop", "count"}...], ...}
Voices: Google Chirp 3 HD when GOOGLE_TTS_KEY is set, otherwise Microsoft Edge voices (edge-tts).
"""
import base64, json, math, os, random, re, subprocess, sys, time, urllib.request, wave
import numpy as np, cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'audio'))
import stick as K

W, H, FPS, SR = 1080, 1920, 30, 48000
VOICES = {'en': ('en-US-Chirp3-HD-Puck', 'en-US-AndrewNeural'), 'sk': ('sk-SK-Chirp3-HD-Puck', 'sk-SK-LukasNeural')}
PALETTE = ['#ffe8a3', '#c8e7ff', '#ffd6e0', '#d8f3dc', '#e9d5ff', '#ffdcc2', '#cdeffd', '#fff1c1']

# ------------------------------------------------------------------ voice
def tts(text, lang, path):
    key = os.environ.get('GOOGLE_TTS_KEY', '').strip()
    if key:
        body = {'input': {'text': text}, 'voice': {'languageCode': VOICES[lang][0][:5], 'name': VOICES[lang][0]},
                'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': SR, 'speakingRate': 1.08}}
        for attempt in range(3):
            try:
                req = urllib.request.Request('https://texttospeech.googleapis.com/v1/text:synthesize?key=' + key, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
                open(path, 'wb').write(base64.b64decode(json.load(urllib.request.urlopen(req, timeout=60))['audioContent'])); return
            except Exception as e:
                print('google tts retry', e, flush=True); time.sleep(3)
    import asyncio, edge_tts   # free fallback
    mp3 = path + '.mp3'
    asyncio.run(edge_tts.Communicate(text, VOICES[lang][1], rate='+8%').save(mp3))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ar', str(SR), '-ac', '1', path], check=True); os.remove(mp3)

def read_wav(path):
    with wave.open(path) as f:
        x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; sr = f.getframerate()
    if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
    a = np.abs(x); idx = np.where(a > 0.01)[0]
    return x[max(0, idx[0] - 800): idx[-1] + 2400] if len(idx) else x

# ------------------------------------------------------------------ scene drawing
def bgfill(cr, col, t):
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(*K.hx(col)); cr.fill()
    g = cairo.RadialGradient(W / 2, H * 0.45, W * 0.2, W / 2, H * 0.5, W * 1.1); g.add_color_stop_rgba(0, 1, 1, 1, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0.12)
    cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()
    cr.move_to(0, H * 0.74); cr.line_to(W, H * 0.74); K.stroke(cr, 6, (0, 0, 0, 0.25))

def motion_lines(cr, x, y, n, t):
    for k in range(n):
        yy = y - 300 + k * 90; L = 120 + 60 * math.sin(t * 9 + k)
        cr.move_to(x - 120 - L, yy); cr.line_to(x - 120, yy); K.stroke(cr, 8, (0, 0, 0, 0.35))

def draw_beat(cr, b, t, u, dur, speaking, idx):
    act = b.get('action', 'talk'); prop = b.get('prop') or '❓'
    gx, gy, S = W * 0.5, H * 0.74, H * 0.42
    mouth = (0.5 + 0.5 * math.sin(t * 22)) * 0.8 if speaking else 0.0
    zoom, cx, cy, shake = 1.0, W / 2, H / 2, 0.0
    if act in ('xray',): zoom, cy = 1.0 + 0.7 * K.ease(u * 3), H * 0.6
    if act in ('shock', 'warning', 'explode'): shake = 14 * max(0.0, 1 - u * 2)
    zoom *= 1 + 0.08 * max(0.0, 1 - (t - b['_t0']) / 0.3)   # punch-in at every new beat
    cr.save(); cr.translate(cx + math.sin(t * 61) * shake, cy + math.cos(t * 53) * shake); cr.scale(zoom, zoom); cr.translate(-cx, -cy)
    bgfill(cr, PALETTE[idx % len(PALETTE)], t)
    pose, face, tint, extras, xray, flip = 'talk' if speaking else 'idle', 'talk', (1, 1, 1, 1), [], None, False
    px = gx
    if act == 'intro':
        pose, face = ('wave' if u < 0.5 else 'point'), 'happy'
        sc = K.back(u * 3); K.emoji(cr, prop, W * 0.5, H * 0.25, 330 * max(0.01, sc), math.sin(t * 3) * 0.15)
        for k in range(2): K.emoji(cr, '❓', W * (0.15 + 0.7 * k), H * 0.2 + math.sin(t * 4 + k) * 20, 110)
    elif act == 'think':
        pose, face = 'think', 'normal'
        for k, (bx, by, r) in enumerate(((0.62, 0.34, 18), (0.67, 0.3, 26))): cr.arc(W * bx, H * by, r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); K.stroke(cr, 6)
        K.ell(cr, W * 0.72, H * 0.2, 190, 130); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); K.stroke(cr, 7)
        K.emoji(cr, prop, W * 0.72, H * 0.2, 170, math.sin(t * 2) * 0.2)
    elif act == 'eat':
        pose, face = 'eat', 'happy'
    elif act == 'gulp':
        pose, face = 'idle', 'wide'
    elif act == 'xray':
        pose, face, xray = 'belly', 'wide', {'prop': prop, 'n': 3, 'bubbles': True}
    elif act == 'sick':
        pose, face, tint, extras = 'sick', 'sick', (0.75, 0.95, 0.65, 1), ['sweat']
    elif act == 'hot':
        pose, face, tint, extras = 'shock', 'wide', (1, 0.55, 0.5, 1), ['steam', 'sweat']
        for k in range(3): K.emoji(cr, '🔥', W * (0.25 + 0.25 * k), H * 0.66 + math.sin(t * 9 + k) * 12, 160)
    elif act == 'shock':
        pose, face = 'shock', 'scared'
        K.emoji(cr, '❗', W * 0.75, H * 0.24, 200 * K.back(u * 4))
    elif act == 'run':
        pose, face, extras = 'run', 'scared', ['sweat']; px = W * (-0.1 + 1.25 * u)
        motion_lines(cr, px, gy - 80, 4, t)
        K.toilet(cr, W * 0.86, gy, 420)
    elif act == 'toilet':
        K.toilet(cr, gx, gy, 520); pose, face, tint, extras = 'sit', 'sick', (0.8, 0.95, 0.7, 1), ['sweat']; px = gx + math.sin(t * 40) * 4
        for k in range(2): K.emoji(cr, '🪰', gx + math.cos(t * 3 + k * 3) * 260, H * 0.38 + math.sin(t * 4 + k) * 60, 70)
    elif act == 'doctor':
        pose, face = 'sick', 'sick'; px = W * 0.32; tint = (0.85, 0.95, 0.8, 1)
        h2 = K.draw_stickman(cr, W * 0.72, gy, S, K.animate_pose('talk', t), 'normal', t, mouth * 0.0, extras=('cap_doctor',), flip=True)
        K.emoji(cr, '📋', h2['ra'][0], h2['ra'][1], 110)
    elif act == 'hospital':
        K.bed(cr, gx, gy, 700); K.heart_monitor(cr, W * 0.66, H * 0.3, 280, 170, t, fast=True)
        cr.save(); cr.translate(gx + 310, gy - 215); cr.rotate(-math.pi / 2)
        K.draw_stickman(cr, 0, 0, S * 0.72, K.POSES['lie'], 'sick', t, mouth, (0.85, 0.95, 0.8, 1)); cr.restore()
        cr.restore(); return 'hospital'
    elif act == 'faint':
        a = -math.pi / 2 * K.ease(u * 2.5); face = 'spiral'
        cr.save(); cr.translate(gx, gy); cr.rotate(a); cr.translate(-gx, -gy)
        K.draw_stickman(cr, gx, gy, S, K.POSES['faint'], face, t, 0.0); cr.restore()
        if u > 0.35:
            for k in range(3): K.emoji(cr, '💫', gx - 240 + math.cos(t * 5 + k * 2) * 120, gy - 140 + math.sin(t * 5 + k * 2) * 40, 80)
        cr.restore(); return 'faint'
    elif act == 'clock':
        K.clock(cr, W * 0.5, H * 0.28, 230, t * 3); pose, face = 'idle', 'sleep'
        K.emoji(cr, '💤', W * 0.7, H * 0.45, 120)
    elif act == 'stat':
        n = max(1, min(int(b.get('count', 12)), 40)); shown = int(n * K.ease(u * 1.6))
        cols = 5 if n > 12 else 4
        for k in range(shown):
            K.emoji(cr, prop, W * (0.14 + 0.18 * (k % cols)), H * (0.1 + 0.075 * (k // cols)), 120)
        pose, face = 'shock', 'wide'; S *= 0.8
    elif act == 'happy':
        pose, face = 'happy', 'happy'
        for k in range(14):
            rs = random.Random(k); fx_ = rs.uniform(0, W); fy_ = (rs.uniform(0, H) + t * 400) % H
            cr.rectangle(fx_, fy_, 18, 30); cr.set_source_rgba(*K.hx(PALETTE[k % 8])); cr.fill()
    elif act == 'warning':
        pose, face = 'idle', 'angry'
        K.emoji(cr, '⚠️', W * 0.5, H * 0.22, 330 * (1 + 0.06 * math.sin(t * 8)))
        K.emoji(cr, '🚫', W * 0.8, H * 0.42, 150)
    elif act == 'explode':
        pose, face, tint = 'shock', 'x', (0.55, 0.5, 0.45, 1)
        K.emoji(cr, '💥', W * 0.5, H * 0.38, 600 * K.back(u * 3))
    elif act == 'outro':
        pose, face = ('point' if u < 0.6 else 'wave'), 'happy'
        K.emoji(cr, '👍', W * 0.25, H * 0.25, 200); K.emoji(cr, '🔔', W * 0.75, H * 0.25, 200 * (1 + 0.1 * math.sin(t * 10)))
    hands = K.draw_stickman(cr, px, gy, S, K.animate_pose(pose, t), face, t, mouth, tint, xray, flip, extras)
    if act == 'eat':   # the prop in his hand gets smaller with every bite
        K.emoji(cr, prop, hands['ra'][0] + 20, hands['ra'][1] - 20, 150 * (1 - 0.6 * u))
        for k in range(3):
            v = (t * 2 + k / 3) % 1.0; cr.arc(px + 60 + v * 120, gy - S * 0.92 - v * 60, 6, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, 0.5 * (1 - v)); cr.fill()
    if act == 'gulp':   # a lump travels down the throat into the belly
        v = (t * 0.9) % 1.0; ly = gy - S * 0.78 + v * S * 0.35
        cr.arc(px, ly, 26, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); K.stroke(cr, 7)
        K.emoji(cr, prop, px, ly, 46)
    if act == 'hold' or act == 'stat':
        pass
    cr.restore()
    return act

SFX_OF = {'intro': 'pop', 'think': 'tap', 'eat': 'chomp', 'gulp': 'sip', 'xray': 'whoosh', 'sick': 'groan', 'hot': 'steam', 'shock': 'boing',
          'run': 'whoosh', 'toilet': 'groan', 'doctor': 'ding', 'hospital': 'camera_beep', 'faint': 'thud', 'clock': 'tick', 'stat': 'pop',
          'happy': 'ding', 'warning': 'record_scratch', 'explode': 'thud', 'outro': 'pop'}

# ------------------------------------------------------------------ captions (ASS, burned in per language)
def ass_time(s): s = max(0, s); return f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'

def make_ass(beats, lang, starts, durs, hook, path):
    head = ('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
            'Style: Cap,Poppins,96,&H00FFFFFF,&H0000D7FF,&H00101010,&H64000000,1,0,0,0,100,100,0,0,1,9,4,2,60,60,190,1\n'
            'Style: Hook,Poppins,92,&H0000D7FF,&H00FFFFFF,&H00101010,&H64000000,1,0,0,0,100,100,0,0,1,10,5,8,50,50,140,1\n\n'
            '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    ev = [f'Dialogue: 1,{ass_time(0.15)},{ass_time(3.2)},Hook,,0,0,0,,{{\\fad(120,200)\\t(0,180,\\fscx112\\fscy112)\\t(180,320,\\fscx100\\fscy100)}}{hook.upper()}']
    for b, st, d in zip(beats, starts, durs[lang]):
        words = b[lang].split(); tot = sum(len(w) + 2 for w in words) or 1; t = st; chunk, cs = [], st
        times = []
        for w in words:
            dd = d * (len(w) + 2) / tot; times.append((w, t, t + dd)); t += dd
        for i in range(0, len(times), 3):
            grp = times[i:i + 3]; a, e = grp[0][1], grp[-1][2]
            txt = ''.join(f'{{\\k{max(1, int((we - ws) * 100))}}}{re.sub(r"[,.;:]$", "", w).upper()} ' for w, ws, we in grp).strip()
            ev.append(f'Dialogue: 0,{ass_time(a)},{ass_time(e + 0.05)},Cap,,0,0,0,,{{\\fad(40,40)}}{txt}')
    open(path, 'w', encoding='utf8').write(head + '\n'.join(ev) + '\n')

# ------------------------------------------------------------------ main
def main():
    script = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True); tmp = os.path.join(od, 'tmp'); os.makedirs(tmp, exist_ok=True)
    beats = script['beats']; langs = ('en', 'sk')
    voice = {l: [] for l in langs}
    for i, b in enumerate(beats):
        for l in langs:
            p = os.path.join(tmp, f'{l}_{i:02d}.wav'); tts(b[l], l, p); voice[l].append(read_wav(p))
    durs = {l: [len(x) / SR for x in voice[l]] for l in langs}
    starts, beat_len = [], []; t = 0.35
    for i in range(len(beats)):
        L = max(durs['en'][i], durs['sk'][i]) + 0.3; starts.append(t); beat_len.append(L); beats[i]['_t0'] = t; t += L
    END = t + 0.8
    # --- picture, once
    pic = os.path.join(tmp, 'picture.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', pic], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf); st_ = time.time()
    thumb_t = None
    for n in range(int(END * FPS)):
        t = n / FPS; i = max([k for k, s in enumerate(starts) if s <= t] or [0]); u = min(1.0, (t - starts[i]) / beat_len[i])
        speaking = (t - starts[i]) < max(durs['en'][i], durs['sk'][i])
        cr.identity_matrix(); draw_beat(cr, beats[i], t, u, beat_len[i], speaking, i)
        if t < 0.3:   # fade in from white
            cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, 1 - t / 0.3); cr.fill()
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
        if thumb_t is None and beats[i].get('action') in ('xray', 'shock', 'hot', 'sick') and u > 0.6:
            thumb_t = t; surf.write_to_png(os.path.join(tmp, 'thumb_base.png'))
    ff.stdin.close(); ff.wait(); print(f'picture {END:.1f}s in {time.time() - st_:.0f}s', flush=True)
    if thumb_t is None: surf.write_to_png(os.path.join(tmp, 'thumb_base.png'))
    # --- sound bed + effects (shared), narration per language
    import score as SC, sfx_lib
    n = int((END + 1) * SR)
    bed = np.zeros((2, n), np.float32)
    mus = SC.score(END, [(0, END, 'day')], bpm=118, seed=len(script.get('slug', 'x'))).astype(np.float32)[:, :n]
    mus /= np.abs(mus).max() + 1e-6; bed[:, :mus.shape[1]] += mus * 0.10
    def put(name, t0, g):
        x = sfx_lib.render(name, None, seed=int(t0 * 7)).astype(np.float32); i0 = int(t0 * SR); m = min(x.shape[1], n - i0)
        if m > 0: bed[:, i0:i0 + m] += x[:, :m] * g
    for b, s0, L in zip(beats, starts, beat_len):
        act = b.get('action', 'talk'); put('whoosh_soft', max(0, s0 - 0.15), 0.25)
        if act in SFX_OF: put(SFX_OF[act], s0 + 0.15, 0.35)
        if act == 'eat':
            for k in range(1, int(L / 0.5)): put('chomp', s0 + k * 0.48, 0.3)
        if act == 'hospital':
            for k in range(1, int(L / 0.45)): put('camera_beep', s0 + k * 0.45, 0.12)
    outs = {}
    for l in langs:
        mix = bed.copy()
        for x, s0 in zip(voice[l], starts):
            i0 = int(s0 * SR); m = min(len(x), n - i0); mix[:, i0:i0 + m] += x[:m] * 0.95
        aud = os.path.join(tmp, f'{l}.wav')
        with wave.open(aud, 'wb') as f:
            f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix.T, -1, 1) * 32767).astype(np.int16).tobytes())
        ass = os.path.join(tmp, f'{l}.ass'); make_ass(beats, l, starts, durs, script.get(f'hook_{l}', ''), ass)
        out = os.path.join(od, f"{script.get('slug', 'short')}_{l}.mp4")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pic, '-i', aud, '-vf', f"subtitles={ass}:fontsdir={os.path.join(HERE, 'fonts')}",
                        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True)
        outs[l] = out; print('video ->', out, flush=True)
        # thumbnail per language: the most dramatic frame + 2-4 big words
        ts = cairo.ImageSurface.create_from_png(os.path.join(tmp, 'thumb_base.png')); c = cairo.Context(ts)
        words = (script.get(f'thumb_{l}') or script.get(f'hook_{l}', '')).upper().split()
        lines = [' '.join(words[i:i + 2]) for i in range(0, len(words), 2)][:3]
        c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for k, ln in enumerate(lines):
            size = 150; c.set_font_size(size); e = c.text_extents(ln)
            if e.x_advance > W * 0.9: size *= W * 0.9 / e.x_advance; c.set_font_size(size); e = c.text_extents(ln)
            c.move_to(W / 2 - e.x_advance / 2, 260 + k * size * 1.1); c.text_path(ln)
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(0.06, 0.06, 0.06, 1); c.set_line_width(size * 0.2); c.stroke_preserve()
            c.set_source_rgba(*((1, 0.84, 0.0, 1) if k == len(lines) - 1 else (1, 1, 1, 1))); c.fill()
        ts.write_to_png(os.path.join(tmp, f'thumb_{l}.png'))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(tmp, f'thumb_{l}.png'), '-q:v', '2', os.path.join(od, f"{script.get('slug', 'short')}_{l}_thumb.jpg")], check=True)
    json.dump({'duration': round(END, 1), 'videos': outs}, open(os.path.join(od, 'result.json'), 'w'))

if __name__ == '__main__':
    main()
