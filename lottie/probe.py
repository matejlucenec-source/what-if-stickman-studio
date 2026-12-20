"""Probe: search LottieFiles' public library for animal animations and render a contact sheet (Lottie Simple License = free, commercial ok)."""
import json, os, sys, urllib.request
from PIL import Image, ImageDraw
from rlottie_python import LottieAnimation
Q = """query($q:String!){searchPublicAnimations(query:$q, first:6){edges{node{id name jsonUrl url createdBy{username}}}}}"""
WORDS = sys.argv[2:] or ['snake', 'cobra', 'chicken', 'hen', 'elephant', 'frog', 'butterfly', 'crab', 'eagle']
out = sys.argv[1]; os.makedirs(out, exist_ok=True); rows = []; info = {}
for w in WORDS:
    try:
        req = urllib.request.Request('https://graphql.lottiefiles.com/2022-08', json.dumps({'query': Q, 'variables': {'q': w}}).encode(),
                                     {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
        r = json.load(urllib.request.urlopen(req, timeout=60))
        nodes = [e['node'] for e in r['data']['searchPublicAnimations']['edges']]
    except Exception as e:
        print(w, 'search failed', e); continue
    row = []
    for n in nodes:
        if not n.get('jsonUrl'): continue
        p = os.path.join(out, f"{w}_{n['id']}.json")
        try:
            open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(n['jsonUrl'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
            a = LottieAnimation.from_file(p); tf = a.lottie_animation_get_totalframe()
            fr = [a.render_pillow_frame(frame_num=int(tf * k / 3)).convert('RGBA').resize((160, 160)) for k in range(3)]
            tile = Image.new('RGB', (480, 190), (235, 235, 235)); [tile.paste(f, (k * 160, 0), f) for k, f in enumerate(fr)]
            ImageDraw.Draw(tile).text((4, 172), f"{w} {n['id']} {n['name'][:40]}", fill=(0, 0, 0))
            row.append(tile); info[f"{w}_{n['id']}"] = {'name': n['name'], 'by': (n.get('createdBy') or {}).get('username'), 'url': n.get('url'), 'frames': tf}
        except Exception as e:
            print(w, n['id'], 'render failed', e)
    if row: rows.append(row)
    print(w, len(row))
W_ = 480 * 3; Hh = sum(190 * ((len(r) + 2) // 3) for r in rows)
sheet = Image.new('RGB', (W_, max(1, Hh)), (255, 255, 255)); y = 0
for r in rows:
    for k, t in enumerate(r): sheet.paste(t, ((k % 3) * 480, y + (k // 3) * 190))
    y += 190 * ((len(r) + 2) // 3)
sheet.save(os.path.join(out, 'sheet.jpg'), quality=85); json.dump(info, open(os.path.join(out, 'info.json'), 'w'), indent=1)
for f in os.listdir(out):
    if f.endswith('.json') and f != 'info.json': os.remove(os.path.join(out, f))
