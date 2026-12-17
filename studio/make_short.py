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
import scenes as SCN

W, H, FPS, SR = 1080, 1920, 30, 48000
VOICES = {'en': ('en-US-Chirp3-HD-Puck', 'en-US-AndrewNeural'), 'sk': ('sk-SK-Chirp3-HD-Puck', 'sk-SK-LukasNeural')}
PALETTE = ['#ffe8a3', '#c8e7ff', '#ffd6e0', '#d8f3dc', '#e9d5ff', '#ffdcc2', '#cdeffd', '#fff1c1']

# ------------------------------------------------------------------ voice
def tts(text, lang, path):
    if lang == 'sk':
        import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'nowmation')); import sknum; text = sknum.say(text)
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
FY = H * 0.74   # floor line

def rect(cr, x, y, w, h, col, line=0):
    cr.rectangle(x, y, w, h); cr.set_source_rgba(*K.hx(col)); 
    if line: cr.fill_preserve(); K.stroke(cr, line)
    else: cr.fill()

def rrect(cr, x, y, w, h, r, col, line=6):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()
    cr.set_source_rgba(*K.hx(col)); cr.fill_preserve(); K.stroke(cr, line)

def window(cr, x, y, w, h, t, night=False):
    rrect(cr, x - 14, y - 14, w + 28, h + 28, 10, '#ffffff', 6)
    g = cairo.LinearGradient(0, y, 0, y + h)
    if night: g.add_color_stop_rgb(0, 0.08, 0.1, 0.3); g.add_color_stop_rgb(1, 0.2, 0.2, 0.45)
    else: g.add_color_stop_rgb(0, 0.45, 0.75, 1); g.add_color_stop_rgb(1, 0.78, 0.92, 1)
    cr.rectangle(x, y, w, h); cr.set_source(g); cr.fill()
    if not night:
        cx = x + ((t * 25) % (w + 200)) - 100
        for dx, r in ((0, 34), (40, 44), (85, 32)):
            cr.save(); cr.rectangle(x, y, w, h); cr.clip(); cr.arc(cx + dx, y + h * 0.4, r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.95); cr.fill(); cr.restore()
    cr.move_to(x + w / 2, y); cr.line_to(x + w / 2, y + h); cr.move_to(x, y + h / 2); cr.line_to(x + w, y + h / 2); K.stroke(cr, 10, (1, 1, 1, 1))
    cr.rectangle(x, y, w, h); K.stroke(cr, 6)

def floor(cr, col, lines=True):
    rect(cr, 0, FY, W, H - FY, col)
    if lines:
        for k in range(-6, 7):
            cr.move_to(W / 2 + k * 60, FY); cr.line_to(W / 2 + k * 260, H); K.stroke(cr, 3, (0, 0, 0, 0.12))
    cr.move_to(0, FY); cr.line_to(W, FY); K.stroke(cr, 7)

def vignette(cr, a=0.35):
    g = cairo.RadialGradient(W / 2, H * 0.48, W * 0.35, W / 2, H * 0.5, W * 1.15); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()

def room(cr, kind, t, u=0.0):
    if kind == 'kitchen':
        rect(cr, 0, 0, W, FY, '#ffe1b3')
        for k in range(0, W, 70): rect(cr, k, 0, 30, FY, '#ffd79e')
        for yy in range(int(FY - 300), int(FY - 120), 60):   # tiled backsplash
            for xx in range(0, W, 60): cr.rectangle(xx + 3, yy + 3, 54, 54); cr.set_source_rgba(1, 1, 1, 0.55); cr.fill()
        window(cr, W * 0.6, H * 0.1, W * 0.3, H * 0.17, t)
        rrect(cr, -30, FY - 520, 230, 520, 18, '#e8f1f5', 6)    # fridge
        cr.move_to(170, FY - 440); cr.line_to(170, FY - 360); K.stroke(cr, 10)
        rect(cr, W - 290, FY - 170, 330, 170, '#a0603a', 6); rect(cr, W - 310, FY - 190, 350, 26, '#e9e2d4', 6)   # counter
        cr.move_to(W * 0.5, 0); cr.line_to(W * 0.5, H * 0.07); K.stroke(cr, 5)                          # lamp
        cr.move_to(W * 0.5 - 90, H * 0.11); cr.line_to(W * 0.5 - 40, H * 0.07); cr.line_to(W * 0.5 + 40, H * 0.07); cr.line_to(W * 0.5 + 90, H * 0.11); cr.close_path()
        cr.set_source_rgba(*K.hx('#ff6b6b')); cr.fill_preserve(); K.stroke(cr, 6)
        floor(cr, '#c98b5a')
    elif kind == 'bathroom':
        rect(cr, 0, 0, W, FY, '#d6f1ff')
        for yy in range(0, int(FY), 90):
            for xx in range(0, W, 90): cr.rectangle(xx, yy, 90, 90); K.stroke(cr, 3, (0.55, 0.75, 0.88, 1))
        rrect(cr, 80, H * 0.18, 260, 330, 120, '#eaf9ff', 7)
        floor(cr, '#9fc3d6', False)
        for xx in range(0, W, 120):
            for i, yy in enumerate(range(int(FY), H, 120)): rect(cr, xx + (60 if i % 2 else 0), yy, 60, 60, '#b8d6e6')
    elif kind == 'clinic':
        rect(cr, 0, 0, W, FY, '#e2f5ec'); rect(cr, 0, FY - 200, W, 200, '#c9eadb')
        rrect(cr, 90, H * 0.12, 250, 340, 12, '#ffffff', 6)   # poster with a heart and a cross
        cr.save(); cr.translate(215, H * 0.12 + 140); cr.move_to(0, 50); cr.curve_to(-120, -30, -50, -110, 0, -50); cr.curve_to(50, -110, 120, -30, 0, 50)
        cr.set_source_rgba(*K.hx('#ff4d6d')); cr.fill_preserve(); K.stroke(cr, 5); cr.restore()
        rect(cr, 195, H * 0.12 + 230, 40, 100, '#2ec4b6'); rect(cr, 165, H * 0.12 + 260, 100, 40, '#2ec4b6')
        window(cr, W * 0.62, H * 0.1, W * 0.28, H * 0.16, t)
        floor(cr, '#b9c9c4')
    elif kind == 'hospital':
        rect(cr, 0, 0, W, FY, '#dbeef0'); window(cr, W * 0.08, H * 0.1, W * 0.32, H * 0.16, t, night=True)
        for k in range(6):   # curtain
            cr.move_to(W - 260 + k * 45, 40); cr.curve_to(W - 280 + k * 45, FY * 0.4, W - 240 + k * 45, FY * 0.7, W - 260 + k * 45, FY - 40)
            K.stroke(cr, 40, K.hx('#8ecae6')); 
        rect(cr, 0, 30, W, 14, '#9aa5ab')
        floor(cr, '#a9bcc2')
    elif kind == 'xray':
        g = cairo.RadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.5, W); g.add_color_stop_rgb(0, 0.05, 0.22, 0.42); g.add_color_stop_rgb(1, 0.01, 0.04, 0.12)
        cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()
        for k in range(0, W, 90): cr.move_to(k, 0); cr.line_to(k, H); K.stroke(cr, 2, (0.3, 0.8, 1, 0.12))
        for k in range(0, H, 90): cr.move_to(0, k); cr.line_to(W, k); K.stroke(cr, 2, (0.3, 0.8, 1, 0.12))
        sy = (t * 500) % H; g2 = cairo.LinearGradient(0, sy - 120, 0, sy)
        g2.add_color_stop_rgba(0, 0.3, 1, 0.9, 0); g2.add_color_stop_rgba(1, 0.3, 1, 0.9, 0.35); cr.rectangle(0, sy - 120, W, 120); cr.set_source(g2); cr.fill()
    elif kind == 'alarm':
        g = cairo.RadialGradient(W / 2, H * 0.4, 50, W / 2, H * 0.45, W * 1.1); g.add_color_stop_rgb(0, 1, 0.42, 0.3); g.add_color_stop_rgb(1, 0.55, 0.0, 0.05)
        cr.rectangle(0, 0, W, H); cr.set_source(g); cr.fill()
        cr.save(); cr.translate(W / 2, H * 0.4); cr.rotate(t * 0.6)
        for k in range(16):
            cr.move_to(0, 0); cr.arc(0, 0, H, k * math.pi / 8, k * math.pi / 8 + math.pi / 16); cr.close_path(); cr.set_source_rgba(1, 0.9, 0.3, 0.12); cr.fill()
        cr.restore()
        floor(cr, '#5e0b15', False)
    vignette(cr)

ROOM_OF = {'xray': 'xray', 'run': 'bathroom', 'toilet': 'bathroom', 'doctor': 'clinic', 'hospital': 'hospital', 'faint': 'hospital',
           'warning': 'alarm', 'explode': 'alarm'}

def motion_lines(cr, x, y, n, t):
    for k in range(n):
        yy = y - 300 + k * 90; L = 120 + 60 * math.sin(t * 9 + k)
        cr.move_to(x - 120 - L, yy); cr.line_to(x - 120, yy); K.stroke(cr, 8, (0, 0, 0, 0.35))

def pile(cr, prop, n, cx, base, size, shown):
    """a heap of n props (rows 6,5,4...) that grows as 'shown' rises"""
    k = 0; row = 0
    while k < shown:
        per = max(1, 6 - row)
        for i in range(per):
            if k >= shown: break
            x = cx + (i - (per - 1) / 2) * size * 0.85; y = base - size * 0.45 - row * size * 0.7
            K.emoji(cr, prop, x, y, size, math.sin(k * 1.7) * 0.3); k += 1
        row += 1

def cold_open(cr, b, t, u, speaking, prop):
    """the first 3 seconds: the most extreme moment first (stuffed x-ray belly, alarm, props raining), then we rewind"""
    has_bg = bool(b.get('bg'))
    if has_bg: SCN.backdrop(cr, b['bg'], t, W, H, FY); vignette(cr, 0.4)
    else: room(cr, 'xray', t)
    for k in range(10):   # props raining down
        rs = random.Random(k); x = rs.uniform(60, W - 60); y = (rs.uniform(-H, 0) + t * 900) % (H + 200) - 100
        K.emoji(cr, prop, x, y, rs.uniform(90, 150), t * rs.uniform(-3, 3), 0.85)
    mouth = (0.5 + 0.5 * math.sin(t * 22)) * 0.8 if speaking else 0.3
    sw = 1.0 + 0.55 * K.ease(t / 1.2) + 0.05 * math.sin(t * 14)
    K.draw_stickman(cr, W / 2, FY, H * 0.46, K.animate_pose('shock', t), 'scared', t, mouth, (1, 0.8, 0.75, 1),
                    (None if has_bg else {'prop': prop, 'n': 9, 'bubbles': True, 'swell': sw}), False, ['sweat'])
    if has_bg: K.emoji(cr, prop, W * 0.5, H * 0.3, 430 * K.back(min(1.0, t * 2.5)), math.sin(t * 5) * 0.1)
    a = 0.35 + 0.25 * math.sin(t * 12)   # red alarm pulse
    cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 0, 0, max(0, a) * (0.10 if has_bg else 0.35)); cr.fill()

def draw_beat(cr, b, t, u, dur, speaking, idx):
    act = b.get('action', 'talk'); prop = b.get('_prop') or b.get('prop') or '❓'
    gx, gy, S = W * 0.5, FY, H * 0.42
    mouth = (0.5 + 0.5 * math.sin(t * 22)) * 0.8 if speaking else 0.0
    t0 = b['_t0']; zoom, cx, cy, shake = 1.0, W / 2, H / 2, 0.0
    if idx == 0:
        zoom, cy, shake = 1.4 - 0.3 * K.ease(t / 0.9), H * 0.4, 16 * max(0.0, 1 - t / 1.5)
    else:
        if act == 'xray': zoom, cy = 1.0 + 0.5 * K.ease(u * 3), H * 0.6
        if act in ('shock', 'warning', 'explode'): shake = 12 * max(0.0, 1 - u * 2)
        zoom *= 1 + 0.07 * max(0.0, 1 - (t - t0) / 0.3) + 0.04 * u   # punch-in at every new beat, then a slow push
    cr.save(); cr.translate(cx + math.sin(t * 61) * shake, cy + math.cos(t * 53) * shake); cr.scale(zoom, zoom); cr.translate(-cx, -cy)
    if idx == 0:
        cold_open(cr, b, t, u, speaking, prop); cr.restore()
        if t < 0.15: cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, 1 - t / 0.15); cr.fill()
        return
    if b.get('card') == 'place':
        SCN.place_card(cr, W, H, t - t0, u, b); cr.restore(); return
    if b.get('bg') and SCN.backdrop(cr, b['bg'], t, W, H, FY): vignette(cr, 0.3)
    else: room(cr, ROOM_OF.get(act, 'kitchen'), t, u)
    pose, face, tint, extras, xray, flip = 'talk' if speaking else 'idle', 'normal', (1, 1, 1, 1), [], None, False
    px = gx
    if act == 'intro':
        pose, face = ('wave' if u < 0.5 else 'point'), 'happy'
        K.emoji(cr, prop, W * 0.72, H * 0.33, 380 * max(0.01, K.back(u * 3)), math.sin(t * 3) * 0.12); px = W * 0.35
    elif act == 'think':
        pose, face = 'think', 'normal'; px = W * 0.38
        for k, (bx, by, r) in enumerate(((0.52, 0.36, 18), (0.57, 0.32, 26))): cr.arc(W * bx, H * by, r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); K.stroke(cr, 6)
        K.ell(cr, W * 0.7, H * 0.2, 260, 180); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); K.stroke(cr, 7)
        K.emoji(cr, prop, W * 0.7, H * 0.2, 260 * K.back(u * 4), math.sin(t * 2) * 0.15)
    elif act == 'eat':
        pose, face = 'eat', 'happy'
    elif act == 'gulp':
        pose, face = 'idle', 'wide'
    elif act == 'xray':
        pose, face, xray = 'belly', 'wide', {'prop': prop, 'n': 6, 'bubbles': True, 'swell': 1.0 + 0.3 * u}
    elif act == 'sick':
        pose, face, tint, extras = 'sick', 'sick', (0.75, 0.95, 0.65, 1), ['sweat']
    elif act == 'hot':
        pose, face, tint, extras = 'shock', 'wide', (1, 0.55, 0.5, 1), ['steam', 'sweat']
    elif act == 'shock':
        pose, face = 'shock', 'scared'
        K.emoji(cr, prop, W * 0.76, H * 0.3, 260 * K.back(u * 4), math.sin(t * 9) * 0.2)
    elif act == 'run':
        pose, face, extras = 'run', 'scared', ['sweat']; px = W * (-0.1 + 1.0 * u)
        motion_lines(cr, px, gy - 80, 4, t)
        if not b.get('bg'): K.toilet(cr, W * 0.86, gy, 420)
    elif act == 'toilet':
        K.toilet(cr, gx, gy, 520); pose, face, tint, extras = 'sit', 'sick', (0.8, 0.95, 0.7, 1), ['sweat']; px = gx + math.sin(t * 40) * 4
    elif act == 'doctor':
        pose, face = 'sick', 'sick'; px = W * 0.3; tint = (0.85, 0.95, 0.8, 1)
        h2 = K.draw_stickman(cr, W * 0.72, gy, S, K.animate_pose('talk', t), 'normal', t, mouth, extras=('cap_doctor',), flip=True)
        K.emoji(cr, '📋', h2['ra'][0], h2['ra'][1], 110)
        mouth = 0.0
    elif act == 'hospital':
        K.bed(cr, gx, gy, 700); K.heart_monitor(cr, W * 0.7, H * 0.3, 280, 170, t, fast=True)
        cr.save(); cr.translate(gx + 310, gy - 215); cr.rotate(-math.pi / 2)
        K.draw_stickman(cr, 0, 0, S * 0.72, K.POSES['lie'], 'sick', t, mouth, (0.85, 0.95, 0.8, 1)); cr.restore()
        cr.restore(); return
    elif act == 'faint':
        a = -math.pi / 2 * K.ease(u * 2.5)
        cr.save(); cr.translate(gx, gy); cr.rotate(a); cr.translate(-gx, -gy)
        K.draw_stickman(cr, gx, gy, S, K.POSES['faint'], 'spiral', t, 0.0); cr.restore()
        if u > 0.35:
            for k in range(3): K.emoji(cr, '💫', gx - 240 + math.cos(t * 5 + k * 2) * 120, gy - 140 + math.sin(t * 5 + k * 2) * 40, 80)
        cr.restore(); return
    elif act == 'clock':
        K.clock(cr, W * 0.5, H * 0.22, 200, t * 3); pose, face = 'idle', 'sleep'
    elif act == 'stat':
        n = max(1, min(int(b.get('count') or 12), 30)); px = W * 0.27; S *= 0.85
        pile(cr, prop, n, W * 0.68, gy + 10, 150 if n <= 12 else 115, int(n * K.ease(u * 1.5)) + 1)
        pose, face = 'shock', 'wide'
    elif act == 'happy':
        pose, face = 'happy', 'happy'
        for k in range(14):
            rs = random.Random(k); fx_ = rs.uniform(0, W); fy_ = (rs.uniform(0, H) + t * 400) % H
            cr.rectangle(fx_, fy_, 18, 30); cr.set_source_rgba(*K.hx(PALETTE[k % 8])); cr.fill()
    elif act == 'warning':
        pose, face = 'idle', 'angry'; px = W * 0.35
        K.emoji(cr, prop, W * 0.72, H * 0.4, 280, math.sin(t * 2) * 0.1)
        cr.set_line_width(26); cr.set_source_rgba(0.85, 0.05, 0.1, 1); cr.arc(W * 0.72, H * 0.4, 190, 0, 2 * math.pi); cr.stroke()
        cr.move_to(W * 0.72 - 134, H * 0.4 - 134); cr.line_to(W * 0.72 + 134, H * 0.4 + 134); cr.stroke()
    elif act == 'explode':
        pose, face, tint = 'shock', 'x', (0.55, 0.5, 0.45, 1)
        K.emoji(cr, '💥', W * 0.5, H * 0.38, 600 * K.back(u * 3))
    elif act == 'outro':
        pose, face = ('point' if u < 0.6 else 'wave'), 'happy'; px = W * 0.4
        K.emoji(cr, prop, W * 0.75, H * 0.62, 200, math.sin(t * 3) * 0.2)
    hands = K.draw_stickman(cr, px, gy, S, K.animate_pose(pose, t), face, t, mouth, tint, xray, flip, extras)
    if act == 'eat':   # the prop in his hand gets smaller with every bite
        K.emoji(cr, prop, hands['ra'][0] + 20, hands['ra'][1] - 20, 190 * (1 - 0.55 * u))
        for k in range(4):
            v = (t * 2 + k / 4) % 1.0; cr.arc(px + 60 + v * 140, gy - S * 0.92 - v * 70, 7, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9 * (1 - v)); cr.fill()
    if act == 'gulp':   # a lump travels down the throat into the belly
        v = (t * 0.9) % 1.0; ly = gy - S * 0.78 + v * S * 0.35
        cr.arc(px, ly, 30, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); K.stroke(cr, 7)
        K.emoji(cr, prop, px, ly, 56)
    cr.restore()
    if idx == 1 and t - t0 < 0.4:   # rewind effect after the cold open
        v = (t - t0) / 0.4
        for k in range(9):
            y = (k * 230 + t * 3000) % H; cr.rectangle(0, y, W, 26); cr.set_source_rgba(1, 1, 1, 0.5 * (1 - v)); cr.fill()
        cr.rectangle(0, 0, W, H); cr.set_source_rgba(0.1, 0.1, 0.2, 0.35 * (1 - v)); cr.fill()
    if b.get('timer'): SCN.timer_overlay(cr, W, H, b['timer'][0], b['timer'][1], u, t)

SFX_OF = {'think': ('tap', 0.12), 'eat': ('chomp', 0.16), 'gulp': ('sip', 0.14), 'xray': ('whoosh', 0.10), 'sick': ('groan', 0.12),
          'shock': ('boing', 0.12), 'run': ('whoosh', 0.10), 'doctor': ('ding', 0.10), 'clock': ('tick', 0.10), 'stat': ('pop', 0.12),
          'happy': ('ding', 0.12), 'outro': ('pop', 0.12), 'intro': ('pop', 0.12)}

# ------------------------------------------------------------------ captions (ASS, burned in per language)
def ass_time(s): s = max(0, s); return f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'

def make_ass(beats, lang, starts, durs, hook, path):
    head = ('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
            'Style: Cap,Poppins,96,&H00FFFFFF,&H0000F0C8,&H00101010,&H64000000,1,0,0,0,100,100,0,0,1,9,4,2,60,60,190,1\n'
            'Style: Hook,Poppins,104,&H00101010,&H00FFFFFF,&H0000F0C8,&H00000000,1,0,0,0,100,100,0,-3,3,18,0,8,60,60,150,1\n\n'
            '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    ev = [f'Dialogue: 1,{ass_time(0.0)},{ass_time(3.0)},Hook,,0,0,0,,{{\\fad(0,200)\\fscx135\\fscy135\\frz-4\\t(0,160,\\fscx100\\fscy100)}}{hook.upper()}']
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
    # --- concrete props: AI-drawn stickers (main object + up to 5 more), emoji as fallback
    import props
    keys = {}
    def key_for(desc):
        if not desc: return None
        d = desc.strip().lower()
        if d not in keys and len(keys) < 6:
            surf_ = props.sticker(desc)
            keys[d] = None
            if surf_ is not None: keys[d] = f'img:{len(keys)}'; K.STICKERS[keys[d]] = surf_
        return keys.get(d)
    main_key = key_for(script.get('main_draw') or script.get('topic', '').replace('What if you ate', '').replace('?', '').strip() or None)
    FOOD = set() if script.get('story') else {'intro', 'think', 'eat', 'gulp', 'xray', 'stat', 'outro', 'shock', 'warning'}   # story: only the hook + outro use the hero object
    for i, b in enumerate(beats):
        k_ = key_for(b.get('draw'))
        hero = i == 0 or (bool(script.get('story')) and i == len(beats) - 1) or b.get('action') in FOOD
        b['_prop'] = k_ or (main_key if hero and main_key else None) or b.get('prop') or '❓'
    print('props:', {d: k for d, k in keys.items()}, flush=True)
    starts, beat_len = [], []; t = 0.1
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
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
        if thumb_t is None and i == 0 and t > min(1.4, starts[0] + beat_len[0] * 0.8):   # the cold open = the most extreme frame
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
        x = sfx_lib.render(name, None, seed=int(t0 * 7)).astype(np.float32); x /= np.abs(x).max() + 1e-6; i0 = int(t0 * SR); m = min(x.shape[1], n - i0)
        if m > 0: bed[:, i0:i0 + m] += x[:, :m] * g
    for b, s0, L in zip(beats, starts, beat_len):
        act = b.get('action', 'talk')
        if act in SFX_OF: put(SFX_OF[act][0], s0 + 0.15, SFX_OF[act][1])
        if act == 'eat':
            for k in range(1, min(4, int(L / 0.6))): put('chomp', s0 + k * 0.6, 0.10)
        if act == 'hospital':
            for k in range(1, int(L / 0.8)): put('camera_beep', s0 + k * 0.8, 0.05)
    put('whoosh', starts[1] - 0.05 if len(starts) > 1 else 1.0, 0.12)   # rewind after the cold open
    put('pop', 0.02, 0.14)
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
        SCN.thumbnail(os.path.join(tmp, 'thumb_base.png'), os.path.join(tmp, f'thumb_{l}.png'), script.get(f'thumb_{l}') or script.get(f'hook_{l}', ''), l, script.get(f'title_{l}', ''))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(tmp, f'thumb_{l}.png'), '-q:v', '2', os.path.join(od, f"{script.get('slug', 'short')}_{l}_thumb.jpg")], check=True)
    json.dump({'duration': round(END, 1), 'videos': outs}, open(os.path.join(od, 'result.json'), 'w'))

if __name__ == '__main__':
    main()