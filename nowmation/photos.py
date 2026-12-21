"""Wikimedia Commons photos for documentary scenes. probe: python3 photos.py probe out 'query' ... -> contact sheets to pick from.
get(file) -> local path + credit (used by kern_story for scenes with set 'photo')."""
import json, os, sys, urllib.parse, urllib.request
from PIL import Image, ImageDraw
UA = {'User-Agent': 'nowmation-video-bot/1.0 (github.com/matejlucenec-source)'}
API = 'https://commons.wikimedia.org/w/api.php?'
CACHE = '/tmp/photos'; os.makedirs(CACHE, exist_ok=True)

def api(**q):
    q.update(format='json'); return json.load(urllib.request.urlopen(urllib.request.Request(API + urllib.parse.urlencode(q), headers=UA), timeout=60))

def info(titles, width=1600):
    r = api(action='query', titles='|'.join(titles), prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=width)
    out = {}
    for p in r['query']['pages'].values():
        if 'imageinfo' not in p: continue
        ii = p['imageinfo'][0]; md = ii.get('extmetadata', {})
        import re
        art = re.sub('<[^>]+>', '', md.get('Artist', {}).get('value', '?')).strip()
        out[p['title']] = dict(url=ii.get('thumburl') or ii['url'], credit=f"{art}, {md.get('LicenseShortName', {}).get('value', '')}, Wikimedia Commons")
    return out

def get(title):
    title = title if title.startswith('File:') else 'File:' + title
    fn = os.path.join(CACHE, urllib.parse.quote(title, safe='')[:120] + '.jpg'); cj = fn + '.json'
    if not os.path.exists(fn):
        i = info([title])[title]
        Image.open(urllib.request.urlopen(urllib.request.Request(i['url'], headers=UA), timeout=120)).convert('RGB').save(fn, quality=92)
        json.dump(i, open(cj, 'w'))
    return fn, json.load(open(cj))['credit']

if __name__ == '__main__' and sys.argv[1] == 'probe':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True); allres = {}
    for qi, q in enumerate(sys.argv[3:]):
        r = api(action='query', list='search', srsearch=q, srnamespace=6, srlimit=8)
        if 'query' not in r: print('API', q, str(r)[:300]); continue
        titles = [x['title'] for x in r['query']['search'] if x['title'].lower().endswith(('.jpg', '.jpeg', '.png'))]; allres[q] = titles
        if not titles: continue
        inf = info(titles, 400); sheet = Image.new('RGB', (8 * 300, 260), (30, 30, 30)); d = ImageDraw.Draw(sheet)
        for i, t in enumerate(titles):
            try:
                im = Image.open(urllib.request.urlopen(urllib.request.Request(inf[t]['url'], headers=UA), timeout=60)).convert('RGB'); im.thumbnail((290, 220))
                sheet.paste(im, (i * 300 + 5, 5)); d.text((i * 300 + 5, 232), f'{i}', fill=(255, 255, 0))
            except Exception as e: print('ERR', t, e)
        sheet.save(f'{out}/q{qi:02d}.jpg', quality=85)
    json.dump(allres, open(f'{out}/results.json', 'w'), ensure_ascii=False, indent=1)
