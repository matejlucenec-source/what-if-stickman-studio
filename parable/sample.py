"""Still samples for the parable format (cobra and hen): one consistent picture style, every noun shown."""
import base64, json, os, sys, urllib.request
STYLE = (", minimalist cinematic illustration, soft painterly 2D, muted warm desert palette, gentle film grain, "
         "simple clean shapes, calm composition, plenty of empty space at the top, no text, no letters, vertical 9:16")
SHOTS = {
 '1_cactus': 'a lone dark olive cobra with a spread hood slithering into a field of tall cactus in a vast desert at dusk, seen from a low angle',
 '2_wounded': 'an exhausted dark olive cobra with a hood lying weakly on the sand among cactus spines, a plump brown farm chicken (a hen) walking toward it carrying a green leaf with a drop of water in her beak',
 '3_care': 'a plump brown farm chicken (a hen) gently tending a resting dark olive cobra beside a little desert pool, warm morning light',
 '4_bite': 'a strong dark olive cobra with a wide spread hood rearing up tall above a plump brown farm chicken (a hen) that looks up at it surprised, dramatic long shadows, dusk, tension, no blood',
}
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for k in ('', '_2'):
    acc, tok = os.environ.get('CLOUDFLARE_ACCOUNT_ID' + k), os.environ.get('CLOUDFLARE_API_TOKEN' + k)
    if not acc or not tok: continue
    try:
        for name, p in SHOTS.items():
            if os.path.exists(f'{out}/{name}.jpg'): continue
            req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell',
                                         json.dumps({'prompt': p + STYLE, 'steps': 8}).encode(),
                                         {'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
            r = json.load(urllib.request.urlopen(req, timeout=120))
            open(f'{out}/{name}.jpg', 'wb').write(base64.b64decode(r['result']['image'])); print('ok', name)
        break
    except Exception as e:
        print('account failed:', e)
