"""AI thumbnail samples (owner 2026-12-17: "nase nahladovky su velmi slabe").
Background = one dramatic picture from Cloudflare Workers AI (flux-1-schnell, free daily quota), text and arrow drawn by us.
Rules (high-CTR thumbnail guides, e.g. charlie947/social-media-skills youtube-thumbnail, MIT): one focal object, 2-4 huge words,
two dominant colours (white + one accent), heavy contrast, readable at 320 px, nothing in the bottom-right corner (timestamp).
usage: python3 thumbai.py samples.json outdir      samples: [{"name","prompt","l1","l2","fmt":"16x9|9x16","accent":"#ffd400"}]"""
import base64, io, json, os, sys, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = next((p for p in ('/usr/share/fonts/truetype/montserrat/Montserrat-Black.ttf', '/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf',
                         '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)))
STYLE = (', cinematic, dramatic lighting, high contrast, vivid saturated colours, sharp focus, one clear main subject, '
         'simple uncluttered background, no text, no letters, no watermark')


def flux(prompt, seed=0):
    acc, tok = os.environ['CLOUDFLARE_ACCOUNT_ID'], os.environ['CLOUDFLARE_API_TOKEN']
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell',
                                 json.dumps({'prompt': prompt + STYLE, 'steps': 8, 'seed': seed}).encode(),
                                 {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    return Image.open(io.BytesIO(base64.b64decode(r['result']['image']))).convert('RGB')


def cover(img, w, h, focus=0.62):
    k = max(w / img.width, h / img.height); img = img.resize((int(img.width * k) + 1, int(img.height * k) + 1), Image.LANCZOS)
    x = int((img.width - w) * focus); y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def fit(d, text, maxw, size):
    while size > 40:
        f = ImageFont.truetype(FONT, size)
        if d.textlength(text, font=f) <= maxw: return f
        size -= 6
    return ImageFont.truetype(FONT, size)


def make(s, seed=0):
    tall = s.get('fmt') == '9x16'; W, H = (1080, 1920) if tall else (1280, 720)
    bg = cover(flux(s['prompt'], seed), W, H, 0.5 if tall else 0.7)
    bg = Image.eval(bg, lambda v: min(255, int(v * 1.08)))
    # darken the text side so the words pop
    sh = Image.new('L', (W, H)); d = ImageDraw.Draw(sh)
    if tall: [d.line([(0, y), (W, y)], fill=int(200 * max(0, 1 - y / (H * 0.42)))) for y in range(H)]
    else: [d.line([(x, 0), (x, H)], fill=int(215 * max(0, 1 - x / (W * 0.62)))) for x in range(W)]
    bg.paste((0, 0, 0), (0, 0), sh)
    d = ImageDraw.Draw(bg); acc = s.get('accent', '#ffd400')
    lines = [(s['l1'].upper(), '#ffffff'), (s.get('l2', '').upper(), acc)]
    maxw = W * (0.86 if tall else 0.56); x0, y = (W * 0.07, H * 0.07) if tall else (W * 0.05, H * 0.12)
    for txt, col in lines:
        if not txt: continue
        f = fit(d, txt, maxw, 230 if tall else 170)
        if tall: x = (W - d.textlength(txt, font=f)) / 2
        else: x = x0
        if col != '#ffffff':          # accent line on a solid block = maximum contrast
            bb = d.textbbox((x, y), txt, font=f); d.rounded_rectangle([bb[0] - 18, bb[1] - 14, bb[2] + 18, bb[3] + 16], 14, fill=acc)
            d.text((x, y), txt, font=f, fill='#111111')
        else:
            d.text((x, y), txt, font=f, fill=col, stroke_width=max(6, f.size // 14), stroke_fill='#000000')
        y += f.size * 1.18
    if s.get('arrow', True):          # red arrow from the text toward the subject
        ar = Image.new('RGBA', (W, H)); a = ImageDraw.Draw(ar)
        (x1, y1), (x2, y2) = ((W * .78, H * .30), (W * .62, H * .50)) if tall else ((W * .50, H * .70), (W * .66, H * .58))
        a.line([(x1, y1), (x2, y2)], fill='#ff2a2a', width=22 if not tall else 28)
        import math
        ang = math.atan2(y2 - y1, x2 - x1); L = 60 if not tall else 80
        a.polygon([(x2 + math.cos(ang) * L * .6, y2 + math.sin(ang) * L * .6),
                   (x2 + math.cos(ang + 2.4) * L, y2 + math.sin(ang + 2.4) * L), (x2 + math.cos(ang - 2.4) * L, y2 + math.sin(ang - 2.4) * L)], fill='#ff2a2a')
        glow = ar.filter(ImageFilter.GaussianBlur(10)); bg.paste((0, 0, 0), (6, 8), glow.split()[3].point(lambda v: v // 2)); bg.paste(ar, (0, 0), ar)
    return bg


if __name__ == '__main__':
    samples, out = json.load(open(sys.argv[1], encoding='utf-8')), sys.argv[2]; os.makedirs(out, exist_ok=True)
    for s in samples:
        for k in range(s.get('n', 2)):
            try: make(s, seed=11 + k * 97).save(os.path.join(out, f"{s['name']}_{k}.jpg"), quality=90); print('ok', s['name'], k)
            except Exception as e: print('fail', s['name'], k, str(e)[:300])
