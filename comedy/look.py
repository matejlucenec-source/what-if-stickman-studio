"""Look samples for the German/Slovak AI comedy channel (owner 2026-12-20: 'teraz sa pustíme do výroby týchto videí' = eene_roochen style:
crude low-poly 3D game look, real photographic faces on blocky bodies, deadpan dialogue). Cloudflare flux-1-schnell, free quota.
python3 look.py outdir"""
import base64, io, json, os, sys, urllib.request, urllib.error, urllib.parse
from PIL import Image

LOOK = ('low-poly 3D render in the style of an early 2000s PC game cutscene, blocky simple polygon bodies and props with flat cheap textures, '
        'but the face is a realistic photographic human face pasted on the low-poly head, slightly uncanny, deadpan expression, '
        'overcast flat lighting, muted colours, vertical 9:16 phone video frame, no text, no watermark')
SHOTS = {
 'van_driver': 'close-up of a grumpy 60 year old German delivery van driver with grey moustache and stubble, cigarette, plaid shirt and dark green knitted vest, sitting at the steering wheel inside a white van cab, dashboard with cassette tapes and snacks',
 'van_buddy': 'close-up of a tired 40 year old German man with blond mullet and stubble in a teal patterned 90s sweater, passenger seat of a white van, holding a cassette tape, pine tree air freshener hanging',
 'autobahn': 'wide shot of a white delivery van with a red company logo stuck in a long traffic jam on a grey German autobahn, pine forest, foggy sky',
 'oma_kitchen': 'medium shot of a stern 75 year old German grandmother with grey perm hair and glasses in a flowery apron, standing in a 1990s brown wooden kitchen, coffee pot and cake on the table',
}


def flux(prompt):
    err = []
    for k in ('', '_2', '_3'):
        acc, tok = os.environ.get('CLOUDFLARE_ACCOUNT_ID' + k, ''), os.environ.get('CLOUDFLARE_API_TOKEN' + k, '')
        if not (acc and tok): continue
        try:
            req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell',
                                         json.dumps({'prompt': prompt, 'steps': 8}).encode(), {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'})
            r = json.load(urllib.request.urlopen(req, timeout=180))
            return Image.open(io.BytesIO(base64.b64decode(r['result']['image']))).convert('RGB')
        except urllib.error.HTTPError as e: err.append(f'{e.code} {e.read().decode()[:150]}')
    try:                                                   # free fallback without a key: pollinations.ai (flux)
        import random; from urllib.parse import quote
        url = 'https://image.pollinations.ai/prompt/' + quote(prompt[:900]) + f'?width=1024&height=1024&model=flux&nologo=true&seed={random.randint(1, 99999)}'
        data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=240).read()
        return Image.open(io.BytesIO(data)).convert('RGB')
    except Exception as e: err.append(f'pollinations {e}')
    raise RuntimeError(' | '.join(err))


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, shot in SHOTS.items():
        for v in range(2):
            try: flux(f'{shot}, {LOOK}, variation {v}').save(f'{out}/{name}_{v}.jpg', quality=90); print('ok', name, v)
            except Exception as e: print('ERR', name, e)
