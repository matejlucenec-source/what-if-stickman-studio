"""Low-res photo textures (Poly Haven, CC0) for the PS1 / eene_roochen look: downscaled to 128 px, shown pixelated."""
import json, os, sys, urllib.request
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
H = {'User-Agent': 'nowmation'}
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60))
names = sorted(get('https://api.polyhaven.com/assets?t=textures'))
WANT = {'floor': ('wood_floor', 'laminate', 'parquet'), 'wall': ('wallpaper', 'painted_plaster', 'plaster'),
        'knit': ('knit', 'wool', 'fabric_pattern'), 'cord': ('denim', 'corduroy', 'fabric'), 'sofa': ('velour', 'fabric', 'leather'),
        'leather': ('leather',), 'carpet': ('carpet', 'rug'), 'tiles': ('tiles', 'tile')}
for key, rules in WANT.items():
    n = next((x for r in rules for x in names if r in x.lower()), None); print('TEX', key, n)
    if not n:
        continue
    f = get('https://api.polyhaven.com/files/' + n)
    p = f'{OUT}/{key}_src.jpg'; urllib.request.urlretrieve(f['Diffuse']['1k']['jpg']['url'], p)
    Image.open(p).convert('RGB').resize((128, 128), Image.BILINEAR).save(f'{OUT}/{key}.png'); os.remove(p)
