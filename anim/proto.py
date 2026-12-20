"""Prototype: AI pictures cut into layers and ANIMATED (owner 2026-12-20: 'chcem to animované').
background + characters as separate cut-out layers; the cobra really slithers (sine-wave body warp), the hen walks (step bob + tilt),
then the cobra rears up and strikes. 1080x1920, 30 fps."""
import base64, json, os, sys, urllib.request, subprocess
import numpy as np, cv2
W, H, FPS = 1080, 1920, 30
STY = ", flat 2D illustration in a calm minimalist storybook style, soft muted warm colours, clean shapes, no text"
def flux(p, path):
    if os.path.exists(path): return
    for k in ('', '_2'):
        acc, tok = os.environ.get('CLOUDFLARE_ACCOUNT_ID' + k), os.environ.get('CLOUDFLARE_API_TOKEN' + k)
        if not acc: continue
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell',
                json.dumps({'prompt': p + STY, 'steps': 8}).encode(), {'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'}), timeout=120))
            open(path, 'wb').write(base64.b64decode(r['result']['image'])); return
        except Exception as e: print('cf', e)
    raise SystemExit('flux failed')
def cutout(src, dst):
    from rembg import remove
    from PIL import Image
    im = remove(Image.open(src).convert('RGB')); bb = im.getbbox(); im.crop(bb).save(dst)
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
flux('an empty vast desert landscape at golden dusk with a few tall saguaro cactus on the sides, wide open sand in the middle, soft sky, vertical composition', f'{out}/bg.jpg')
flux('a dark olive green cobra snake with a hood, side view, full body stretched horizontally, isolated on a plain white background', f'{out}/cobra.jpg')
flux('a plump brown farm hen, side view, full body, standing, isolated on a plain white background', f'{out}/hen.jpg')
cutout(f'{out}/cobra.jpg', f'{out}/cobra.png'); cutout(f'{out}/hen.jpg', f'{out}/hen.png')
bg = cv2.imread(f'{out}/bg.jpg'); bg = cv2.resize(bg, (1920, 1920))[:, 420:1500]
def rgba(p, w):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED); k = w / im.shape[1]; return cv2.resize(im, (w, int(im.shape[0] * k)), interpolation=cv2.INTER_AREA)
cobra, hen = rgba(f'{out}/cobra.png', 620), rgba(f'{out}/hen.png', 300)
def over(fr, im, x, y, alpha=1.0):
    h, w = im.shape[:2]; x0, y0 = int(x - w / 2), int(y - h)
    a0, b0 = max(0, -x0), max(0, -y0); a1, b1 = min(w, W - x0), min(h, H - y0)
    if a1 <= a0 or b1 <= b0: return
    roi = fr[y0 + b0:y0 + b1, x0 + a0:x0 + a1].astype(np.float32); src = im[b0:b1, a0:a1]
    al = src[:, :, 3:4].astype(np.float32) / 255 * alpha
    fr[y0 + b0:y0 + b1, x0 + a0:x0 + a1] = (roi * (1 - al) + src[:, :, :3] * al).astype(np.uint8)
def shadow(fr, x, y, w):
    ov = fr.copy(); cv2.ellipse(ov, (int(x), int(y)), (int(w / 2), int(w / 10)), 0, 0, 360, (0, 0, 0), -1); cv2.addWeighted(ov, 0.25, fr, 0.75, 0, fr)
def slither(im, ph, amp=14):
    h, w = im.shape[:2]; xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    ys2 = ys + amp * np.sin(xs / w * 2 * np.pi * 1.5 + ph) * (xs / w)          # tail moves more than the head
    return cv2.remap(im, xs, ys2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
def rear(im, k):
    """the front part of the body lifts: rotate the head half upward"""
    h, w = im.shape[:2]; pad = 260; big = np.zeros((h + pad, w, 4), np.uint8); big[pad:] = im
    head = big.copy(); head[:, :int(w * 0.55)] = 0; body = big.copy(); body[:, int(w * 0.55):] = 0
    M = cv2.getRotationMatrix2D((w * 0.55, pad + h * 0.8), 50 * k, 1.0)
    head = cv2.warpAffine(head, M, (w, h + pad), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = head[:, :, 3:4] / 255.0; return (body * (1 - a) + head * a).astype(np.uint8)
ease = lambda u: 0 if u <= 0 else 1 if u >= 1 else u * u * (3 - 2 * u)
mp4 = f'{out}/proto.mp4'; N = 9 * FPS
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', mp4], stdin=subprocess.PIPE)
for f in range(N):
    t = f / FPS; z = 1 + 0.03 * t / 9
    fr = cv2.warpAffine(bg, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    # cobra slithers in from the left (0-4 s), stops, rears (5.5-6.5 s), strikes (7-7.3 s)
    cx = -300 + 760 * ease(t / 4.0); lunge = 120 * ease((t - 7.0) / 0.25) - 60 * ease((t - 7.4) / 0.6)
    c = slither(cobra, t * 7 if t < 4.2 else 4.2 * 7, 14 if t < 4.2 else 4)
    if t > 5.3: c = rear(c, ease((t - 5.5) / 1.0))
    shadow(fr, cx + lunge, 1380, 560); over(fr, c, cx + lunge, 1395)
    # hen walks in from the right (1.5-5 s) with a step bob, then freezes when the cobra rears
    hx = 1300 - 440 * ease((t - 1.5) / 3.5); walking = 1.5 < t < 5.0
    bob = abs(np.sin(t * 9)) * 14 if walking else 0; tilt = (np.sin(t * 9) * 4) if walking else (-8 * ease((t - 5.6) / 0.3))
    h_ = cv2.flip(hen, 1); M = cv2.getRotationMatrix2D((h_.shape[1] / 2, h_.shape[0]), tilt, 1.0)
    h_ = cv2.warpAffine(h_, M, (h_.shape[1], h_.shape[0]), borderValue=(0, 0, 0, 0))
    shadow(fr, hx, 1385, 220); over(fr, h_, hx, 1390 - bob)
    if 7.0 < t < 7.12: fr = cv2.addWeighted(fr, 0.5, np.full_like(fr, 255), 0.5, 0)      # flash on the strike
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait(); print('ok', mp4)
