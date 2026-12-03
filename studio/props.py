"""Concrete props as cartoon stickers: Cloudflare FLUX draws the object on white, we cut the white away.
Cached by prompt in studio/prop_cache/ (kept between runs by actions/cache). Falls back to emoji when unavailable."""
import base64, hashlib, io, json, os, time, urllib.request
import numpy as np, cairo
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'prop_cache')
MODEL = '@cf/black-forest-labs/flux-1-schnell'
STYLE = ('single object, cute flat 2D cartoon sticker illustration, thick clean black outline, bright saturated colors, simple cel shading, '
         'centered, whole object visible, isolated on a pure plain white background, no text, no letters, no people, no hands')

def _flux(prompt):
    acc = os.environ.get('CLOUDFLARE_ACCOUNT_ID', '').strip(); tok = os.environ.get('CLOUDFLARE_API_TOKEN', '').strip()
    if not acc or not tok: return None
    for attempt in range(3):
        try:
            req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}',
                                         data=json.dumps({'prompt': prompt, 'steps': 4}).encode(),
                                         headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
            img = (json.load(urllib.request.urlopen(req, timeout=120)).get('result') or {}).get('image')
            if img: return base64.b64decode(img)
        except urllib.error.HTTPError as e:
            print('  prop picture HTTP', e.code, e.read()[:200], flush=True)
            if e.code in (401, 403, 429): return None
        except Exception as e:
            print('  prop picture error', e, flush=True)
        time.sleep(4 + 6 * attempt)
    return None

def cut_white(png_bytes):
    """white background -> transparent (flood fill from the border), trim, add a white sticker rim"""
    from PIL import Image
    a = np.array(Image.open(io.BytesIO(png_bytes)).convert('RGB')).astype(np.int16)
    light = (a.min(axis=2) > 222) & (np.ptp(a, axis=2) < 30)
    lab, _ = ndimage.label(light)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=2)
    lab2, n = ndimage.label(fg)
    if n == 0: return None
    sizes = ndimage.sum(fg, lab2, range(1, n + 1)); keep = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 0.02 * sizes.max()])
    if keep.sum() < 0.02 * keep.size: return None
    rim = ndimage.binary_dilation(keep, iterations=10)
    ys, xs = np.where(rim); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.zeros(a.shape[:2] + (4,), np.uint8)
    rgba[rim] = (255, 255, 255, 255); rgba[keep, :3] = a[keep].astype(np.uint8); rgba[keep, 3] = 255
    out = io.BytesIO(); Image.fromarray(rgba[y0:y1, x0:x1]).save(out, 'PNG'); return out.getvalue()

def sticker(desc):
    """returns a cairo surface (or None) for an object description such as 'a pile of white fluffy marshmallows'"""
    if not desc: return None
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.sha1(desc.lower().strip().encode()).hexdigest()[:16] + '.png')
    if not os.path.exists(path):
        raw = _flux(f'{desc}. {STYLE}')
        cut = cut_white(raw) if raw else None
        if not cut: return None
        open(path, 'wb').write(cut); print('  prop drawn:', desc, flush=True)
    return cairo.ImageSurface.create_from_png(path)
