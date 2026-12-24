#!/usr/bin/env python3
"""Picture generator for thumbnails: several candidates, real 16:9 / 9:16.  python3 thumbgen.py jobs.json outdir
jobs: [{"name","prompt","tall":false,"n":2,"models":["klein","pol","schnell"]}]   (free daily quota of Cloudflare Workers AI)"""
import base64, io, json, os, sys, urllib.error, urllib.parse, urllib.request, uuid
from PIL import Image

ACC = [(os.environ.get('CLOUDFLARE_ACCOUNT_ID' + k, ''), os.environ.get('CLOUDFLARE_API_TOKEN' + k, '')) for k in ('', '_2')]


def _cf(model, fields, multipart):
    err = ''
    for acc, tok in ACC:
        if not acc or not tok: continue
        if multipart:
            b = uuid.uuid4().hex
            body = ''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in fields.items()).encode() + f'--{b}--\r\n'.encode()
            ct = 'multipart/form-data; boundary=' + b
        else: body, ct = json.dumps(fields).encode(), 'application/json'
        try:
            r = urllib.request.urlopen(urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{model}', body,
                                       {'Authorization': 'Bearer ' + tok, 'Content-Type': ct}), timeout=180)
            raw = r.read()
            if 'json' in (r.headers.get('Content-Type') or ''): raw = base64.b64decode(json.loads(raw)['result']['image'])
            return Image.open(io.BytesIO(raw)).convert('RGB')
        except urllib.error.HTTPError as e: err = f'{e.code} {e.read().decode()[:160]}'
        except Exception as e: err = str(e)[:160]
    raise RuntimeError(f'{model}: {err}')


def klein(p, tall, seed): return _cf('@cf/black-forest-labs/flux-2-klein-4b', dict(prompt=p, width=768 if tall else 1344, height=1344 if tall else 768, seed=seed), True)
def klein9(p, tall, seed): return _cf('@cf/black-forest-labs/flux-2-klein-9b', dict(prompt=p, width=768 if tall else 1344, height=1344 if tall else 768, seed=seed), True)
def schnell(p, tall, seed): return _cf('@cf/black-forest-labs/flux-1-schnell', dict(prompt=p, steps=8), False)
def pol(p, tall, seed):
    w, h = (768, 1344) if tall else (1344, 768)
    u = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(p[:900]) + f'?width={w}&height={h}&model=flux&nologo=true&seed={seed}'
    return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=200).read())).convert('RGB')


MODELS = {'klein9': klein9, 'klein': klein, 'schnell': schnell, 'pol': pol}


def generate(prompt, tall=False, seed=1, models=('klein', 'schnell', 'pol')):       # klein9 eats the free daily quota after ~14 pictures (2026-12-24)
    for m in models:
        try: return MODELS[m](prompt, tall, seed), m
        except Exception as e: print('  ', m, str(e)[:220], flush=True)
    return None, ''


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    for j in json.load(open(sys.argv[1], encoding='utf-8')):
        for k in range(j.get('n', 2)):
            im, m = generate(j['prompt'], j.get('tall'), 101 + 57 * k, j.get('models', ('klein', 'schnell', 'pol')))
            if im: im.save(os.path.join(sys.argv[2], f"{j['name']}_{k}.jpg"), quality=92); print(j['name'], k, m, im.size, flush=True)
