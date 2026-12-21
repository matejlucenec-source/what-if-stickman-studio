"""PANZERTAPE PAPA episode builder: voices (edge-tts) -> timeline -> Blender frames -> DE + SK videos with captions -> Telegram.
python3 make.py ep01.json out [--still]"""
import asyncio, json, os, subprocess, sys, wave, math, glob, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24; SR = 48000
EP = json.load(open(sys.argv[1])); OUT = sys.argv[2]; STILL = '--still' in sys.argv
os.makedirs(OUT, exist_ok=True); LANGS = ['de', 'sk']

def tts(text, voice, pitch, rate, path):
    if os.path.exists(path): return
    if os.environ.get('FAKE'):
        a = (np.sin(np.arange(int(len(text) * 0.06 * SR)) * 0.05) * 3000).astype(np.int16)
        with wave.open(path, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
        return
    import edge_tts
    mp3 = path[:-4] + '.mp3'
    async def go(): await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(mp3)
    for k in range(4):
        try: asyncio.run(go()); break
        except Exception as e: print('tts retry', e)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                    '-ac', '1', '-ar', str(SR), path], check=True)

def load(path):
    w = wave.open(path); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return a

# ---------------- voices + timeline (shots are as long as the longer language needs)
vo = {L: [] for L in LANGS}; frames = {}; t0 = 0.0; caps = {L: [] for L in LANGS}; sfx = []
for sh in EP['shots']:
    t = sh.get('lead', 0.25)
    for i, ln in enumerate(sh['lines']):
        c = EP['cast'][ln['who']]; durs = {}
        for L in LANGS:
            p = os.path.join(OUT, f"{sh['id']}_{i}_{L}.wav")
            tts(ln[L], c[L], c.get(f'{L}_pitch', '+0Hz'), c.get('rate', '-6%'), p); a = load(p); durs[L] = len(a) / SR
            vo[L].append((t0 + t, a)); caps[L].append((t0 + t, t0 + t + durs[L] + 0.15, ln[L]))
        t += max(durs.values()) + ln.get('pause', 0.35)
    dur = max(t + 0.15, sh.get('min', 0))
    frames[sh['id']] = int(round(dur * FPS))
    for u, name in sh.get('sfx', []): sfx.append((t0 + u * dur, name))
    t0 += frames[sh['id']] / FPS
TOTAL = t0; END = 1.6
json.dump({'frames': frames}, open(os.path.join(OUT, 'timeline.json'), 'w'))
print('total', round(TOTAL, 1), 's')

# ---------------- Blender
bl = os.environ.get('BLENDER', os.path.join(HERE, 'bl', 'blender'))
cmd = [bl, '-b', '-P', os.path.join(HERE, 'scene3d.py'), '--', sys.argv[1], os.path.join(OUT, 'timeline.json'), os.path.join(OUT, 'frames')] + (['still'] if STILL else [])
if os.environ.get('FAKE'):
    for sh in EP['shots']:
        d = os.path.join(OUT, 'frames', sh['id']); os.makedirs(d, exist_ok=True)
        for f in range(frames[sh['id']]): Image.new('RGB', (1080, 1920), (90, 60, 40)).save(os.path.join(d, f'{f:05d}.jpg'))
else:
    r = subprocess.run(cmd, capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-1500:])
if STILL:
    ims = [Image.open(sorted(glob.glob(os.path.join(OUT, 'frames', s['id'], '*.jpg')))[0]) for s in EP['shots']]
    sheet = Image.new('RGB', (270 * 8, 480 * 2))
    for i, im in enumerate(ims): sheet.paste(im.resize((270, 480)), ((i % 8) * 270, (i // 8) * 480))
    sheet.save(os.path.join(OUT, 'sheet.jpg'), quality=88); sys.exit(0)

# ---------------- end card (series logo: a duct-tape strip with the name)
def font(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
for L in LANGS:
    im = Image.new('RGB', (1080, 1920), (18, 18, 20)); d = ImageDraw.Draw(im)
    d.polygon([(40, 830), (1040, 790), (1050, 1010), (50, 1050)], fill=(150, 152, 158))
    for x in range(40, 1050, 14): d.line([(x, 800 + (x % 3) * 4), (x + 6, 1040)], fill=(135, 137, 143), width=3)
    f = font(112); txt = EP['series'][L]; w = d.textlength(txt, font=f)
    if w > 960: f = font(int(112 * 960 / w)); w = d.textlength(txt, font=f)
    d.text((540 - w / 2, 860), txt, font=f, fill=(25, 25, 28))
    im.save(os.path.join(OUT, f'end_{L}.jpg'), quality=92)

# ---------------- picture: all shots in order + end card
lst = os.path.join(OUT, 'frames.txt')
with open(lst, 'w') as fo:
    for sh in EP['shots']:
        for p in sorted(glob.glob(os.path.join(OUT, 'frames', sh['id'], '*.jpg'))): fo.write(f"file '{os.path.abspath(p)}'\nduration {1 / FPS:.6f}\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-r', str(FPS), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast',
                os.path.join(OUT, 'pic.mp4')], check=True)

# ---------------- sound effects (synth, no licences)
rng = np.random.default_rng(7)
def env(n, a, d): e = np.exp(-np.arange(n) / (d * SR)); k = max(1, int(a * SR)); e[:k] *= np.linspace(0, 1, k); return e
def noise(n, lp): x = rng.standard_normal(n); k = max(1, int(SR / lp)); return np.convolve(x, np.ones(k) / k, 'same') * math.sqrt(k)
def fx(name):
    if name == 'rip':                                    # duct tape: a fast crackling tear
        n = int(0.55 * SR); x = noise(n, 6000) * 0.5
        clicks = (rng.random(n) < 0.012) * rng.uniform(0.5, 1.0, n); x = x * (0.4 + np.convolve(clicks, np.ones(60) / 6, 'same'))
        return (x * env(n, 0.01, 0.3) * np.linspace(1, 0.6, n) * 0.6).astype(np.float32)
    if name == 'crash':
        n = int(1.6 * SR); t = np.arange(n) / SR
        x = noise(n, 3000) * env(n, 0.002, 0.25) * 0.8 + np.sin(2 * np.pi * 55 * t) * env(n, 0.002, 0.3)
        for k in range(14):
            i = int(rng.uniform(0.02, 0.9) * SR); m = int(0.3 * SR); f = rng.uniform(1800, 5000)
            x[i:i + m] += np.sin(2 * np.pi * f * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.05 * SR)) * 0.25
        return (x * 0.8).astype(np.float32)
    if name == 'doorbell':
        n = int(0.7 * SR); t = np.arange(n) / SR
        a = np.sin(2 * np.pi * 784 * t) * env(n, 0.003, 0.35); b = np.sin(2 * np.pi * 622 * t) * env(n, 0.003, 0.5)
        return (np.concatenate([a, b]) * 0.5).astype(np.float32)
    if name == 'creak':
        n = int(1.4 * SR); t = np.arange(n) / SR; f = 90 + 40 * np.sin(t * 7)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15 * (0.5 + 0.5 * np.sin(t * 23)) * env(n, 0.2, 0.9)
        return x.astype(np.float32)
    return np.zeros(1, np.float32)
n = int((TOTAL + END) * SR)
base = (noise(n, 400) * 0.004).astype(np.float32)        # room tone
for t, name in sfx:
    s = fx(name); i = int(t * SR); base[i:i + len(s)] += s[:max(0, n - i)]
i = int((TOTAL + 0.05) * SR); s = fx('rip'); base[i:i + len(s)] += s[:max(0, n - i)] * 0.9

def ass_time(t): return '%d:%02d:%02d.%02d' % (t // 3600, (t % 3600) // 60, int(t % 60), int((t % 1) * 100))
meta = {}
for L in LANGS:
    a = base.copy()
    for t, v in vo[L]:
        i = int(t * SR); a[i:i + len(v)] += v[:max(0, n - i)] * 0.95
    a = np.clip(a, -1, 1); wp = os.path.join(OUT, f'mix_{L}.wav')
    with wave.open(wp, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    ass = os.path.join(OUT, f'cap_{L}.ass')
    with open(ass, 'w', encoding='utf-8') as fo:
        fo.write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, '
                 'BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\nStyle: C,DejaVu Sans,78,&H00FFFFFF,&H00000000,&H64000000,1,0,1,5,2,2,90,90,560\n\n'
                 '[Events]\nFormat: Layer, Start, End, Style, Text\n')
        for a_, b_, txt in caps[L]: fo.write(f'Dialogue: 0,{ass_time(a_)},{ass_time(b_)},C,{txt}\n')
    final = os.path.join(OUT, f"{EP['slug']}_{L}.mp4")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'pic.mp4'), '-loop', '1', '-t', str(END), '-i', os.path.join(OUT, f'end_{L}.jpg'), '-i', wp,
                    '-filter_complex', f"[0:v]ass={ass},format=yuv420p,setsar=1[v0];[1:v]scale=1080:1920,setsar=1,fps={FPS},format=yuv420p[v1];[v0][v1]concat=n=2:v=1[v]",
                    '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', final], check=True)
    # cover: the wide shot full of tape + the series name
    sh8 = sorted(glob.glob(os.path.join(OUT, 'frames', 's8', '*.jpg'))); cov = Image.open(sh8[len(sh8) // 2]).convert('RGB'); d = ImageDraw.Draw(cov)
    for j, (txt, sz, col) in enumerate([({'de': 'ALLES', 'sk': 'VŠETKO'}[L], 230, (255, 214, 46)), ({'de': 'MIT PANZERTAPE', 'sk': 'PÁSKOU'}[L], 120, (255, 255, 255))]):
        f = font(sz); w = d.textlength(txt, font=f)
        if w > 1000: f = font(int(sz * 1000 / w)); w = d.textlength(txt, font=f)
        y = 230 + j * 250; d.text((540 - w / 2, y), txt, font=f, fill=col, stroke_width=max(8, sz // 14), stroke_fill=(0, 0, 0))
    cov.save(os.path.join(OUT, f"{EP['slug']}_{L}_cover.jpg"), quality=92)
    meta[L] = final
print('done', meta)
