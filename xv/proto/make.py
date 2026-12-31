#!/usr/bin/env python3
"""Local prototype build: frames (xv style, stretched to the voice) + karaoke captions in the channel's own look + voice, the
style's own procedural music and sfx (core/audio/mix_master.py).   python3 xv/proto/make.py <name> [--out dir]"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
X = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = os.path.dirname(X); FONTS = os.path.join(R, 'build3d', 'fonts')
FPS, W, H, SR = 24, 1080, 1920, 48000
def font(name, size):
    for d in ('build3d/fonts', 'nowmation/fonts', 'nori/fonts'):
        p = os.path.join(R, d, name)
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.truetype(name, size)
LOOK = {   # caption look per channel (never Nori's word boxes outside Nori channels)
 'They Sealed the Door': dict(font='Anton-Regular.ttf', size=112, y=.64, hi='#FFC21A', n=3, up=True),
 '3D Versteht': dict(font='ArchivoBlack-Regular.ttf', size=86, y=.66, hi='#FFB347', n=3, up=True),
 'Get New Infos': dict(font='Poppins-Bold.ttf', size=92, y=.66, hi='#1FD5FF', n=3, up=False),
 'Naučíme sa': dict(font='Montserrat-Black.ttf', size=90, y=.66, hi='#FFBE0B', n=3, up=False),
 'Nowmation': dict(font='CrimsonText-Bold.ttf', size=130, y=.62, hi='#FFFFFF', n=1, up=False),
 'Príbehobox': dict(font='CrimsonText-Bold.ttf', size=130, y=.62, hi='#FFFFFF', n=1, up=False),
 'Atlas Geography': dict(font='AbrilFatface-Regular.ttf', size=96, y=.68, hi='#E8B04B', n=3, up=False),
 'Quietly Legendary': dict(font='CrimsonText-Bold.ttf', size=96, y=.66, hi='#F3E6C8', n=4, up=False, soft=True),
}
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def groups(L, k, voices, n):
    out = []
    for i, (l, v) in enumerate(zip(L['lines'], voices)):
        t0 = l['t0'] * k + 0.15; ws = [(t0 + a, t0 + b, w) for a, b, w in v['words']]
        for j in range(0, len(ws), n):
            g = ws[j:j + n]; nxt = ws[j + n][0] if j + n < len(ws) else g[-1][1] + 0.35
            out.append(dict(t0=g[0][0], t1=nxt, w=g))
    return out

def frame(args):
    k, raw, out, caps, look = args; src = os.path.join(raw, f'f_{k:05d}.jpg'); dst = os.path.join(out, f'f_{k:05d}.jpg')
    t = k / FPS; im = Image.open(src).convert('RGB')
    g = next((c for c in caps if c['t0'] <= t < c['t1']), None)
    if g:
        F = font(look['font'], look['size'])
        words = [w[2].upper() if look['up'] else w[2] for w in g['w']]
        sp = look['size'] * .25; ws = [F.getlength(w) for w in words]; tot = sum(ws) + sp * (len(ws) - 1)
        f = min(1, (W - 200) / tot); F = font(look['font'], int(look['size'] * f))
        ws = [F.getlength(w) for w in words]; sp *= f; tot = sum(ws) + sp * (len(ws) - 1); x = (W - 120 - tot) / 2 + 30; y = H * look['y']
        if look.get('soft'):
            sh = Image.new('RGBA', im.size); ds = ImageDraw.Draw(sh); xx = x
            for j, w in enumerate(words): ds.text((xx + 4, y + 5), w, font=F, fill=(0, 0, 0, 200), anchor='ls'); xx += ws[j] + sp
            im.paste(sh.filter(ImageFilter.GaussianBlur(6)), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(im)
        for j, w in enumerate(words):
            on = t >= g['w'][j][0]; col = hexc(look['hi']) if (on and look['n'] > 1 and (j == len(words) - 1 or t < g['w'][j + 1][0])) else (255, 255, 255)
            if look.get('soft'): d.text((x, y), w, font=F, fill=hexc(look['hi']) if on else (200, 190, 170), anchor='ls')
            else: d.text((x, y), w, font=F, fill=col, anchor='ls', stroke_width=max(3, int(F.size * .1)), stroke_fill=(8, 9, 12))
            x += ws[j] + sp
    im.save(dst, quality=92)

def main():
    name = sys.argv[1]; d = os.path.join(X, 'films', name); L = json.load(open(os.path.join(d, 'lines.json'), encoding='utf-8'))
    out_dir = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else '/tmp/claude-0/xvp'
    V = [json.load(open(os.path.join(d, 'voice', f'l{i}.json'), encoding='utf-8')) for i in range(len(L['lines']))]
    k = max(1.0, max((v['dur'] + 0.35) / (l['t1'] - l['t0']) for l, v in zip(L['lines'], V)))
    sec = 24 * k + 0.6; w = os.path.join(out_dir, name); raw, ov = os.path.join(w, 'raw'), os.path.join(w, 'ov'); os.makedirs(ov, exist_ok=True)
    print(name, f'k={k:.2f}', f'{sec:.1f}s', flush=True)
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], cwd=X, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); import time; time.sleep(1.5)
    try: subprocess.run(['node', os.path.join(X, 'proto', 'frames.cjs'), f'http://localhost:8765/films/{name}/index.html', str(k), str(FPS), str(sec), raw], check=True)
    finally: srv.terminate()
    caps = groups(L, k, V, LOOK[L['channel']]['n']); n = len([f for f in os.listdir(raw) if f.endswith('.jpg')])
    with Pool(2) as p: p.map(frame, [(i, raw, ov, caps, LOOK[L['channel']]) for i in range(n)])
    # voice track
    tot = int(n / FPS * SR); vt = np.zeros(tot, np.float32)
    for i, l in enumerate(L['lines']):
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(d, 'voice', f'l{i}.mp3'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        a = np.frombuffer(pcm, np.float32); s = int((l['t0'] * k + 0.15) * SR); e = min(tot, s + len(a)); vt[s:e] += a[:e - s]
    vw = os.path.join(w, 'voice.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', vw], input=vt.tobytes(), check=True)
    meta = json.load(open(os.path.join(w, 'meta.json'))); ev = [dict(e, t=e['t'] * k) for e in (meta.get('events') or [])]
    ej = os.path.join(w, 'events.json'); json.dump(ev, open(ej, 'w')); mix = os.path.join(w, 'mix.wav')
    subprocess.run([sys.executable, os.path.join(X, 'core', 'audio', 'mix_master.py'), '--duration', f'{n / FPS:.3f}', '--bgm', meta.get('bgm') or 'editorial_pulse',
                    '--events-json', ej, '--voice', vw, '--voice-offset', '0', '--out', mix], check=True)
    mp4 = os.path.join(out_dir, f"{L['channel']} - prototyp - {L['style']}.mp4".replace('í', 'i').replace('č', 'c').replace('š', 's'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(ov, 'f_%05d.jpg'), '-i', mix, '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', mp4], check=True)
    print('done', mp4, flush=True)

if __name__ == '__main__':
    main()
