#!/usr/bin/env python3
"""Candidate photos for the collage engine (Get New Infos): Openverse, only CC0 / public domain.
    python3 fetch.py queries.json outdir      queries: {"key": "search words", ...}  -> outdir/<key>_<n>.jpg + credits.json"""
import io, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from PIL import Image
UA = {'User-Agent': 'nowmation-collage/1.0 (github.com/matejlucenec-source)'}
def get(u, t=25):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 3: raise
            time.sleep(12 * (k + 1))
if __name__ == '__main__':
    q, out = json.load(open(sys.argv[1])), sys.argv[2]; os.makedirs(out, exist_ok=True); cred = {}
    for key, words in q.items():
        n = 0
        if words.startswith('commons:'):                 # old public-domain paintings from Wikimedia Commons (nowMation)
            try:
                R = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', generator='search', gsrnamespace=6, gsrlimit=8, gsrsearch=words[8:] + ' filetype:bitmap', prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=1600))))['query']['pages'].values()
            except Exception as e: print(key, str(e)[:120]); continue
            for it in sorted(R, key=lambda x: x['index']):
                ii = it['imageinfo'][0]; em = ii['extmetadata']; lic = em.get('LicenseShortName', {}).get('value', '')
                if n >= 3 or not ('public domain' in lic.lower() or 'cc0' in lic.lower() or lic.startswith('PD')) or min(ii['width'], ii['height']) < 700: continue
                try: im = Image.open(io.BytesIO(get(ii.get('thumburl') or ii['url']))).convert('RGB'); im.thumbnail((1600, 1600)); im.save(f'{out}/{key}_{n}.jpg', quality=90); cred[f'{key}_{n}'] = dict(title=it['title'], license=lic, page=ii['descriptionurl']); n += 1
                except Exception as e: print(key, str(e)[:80])
                time.sleep(2)
            print(key, n, flush=True); json.dump(cred, open(f'{out}/credits.json', 'w'), indent=1, ensure_ascii=False); continue
        for extra in ('', '&page=2'):
            if n >= 5: break
            try: r = json.loads(get('https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(dict(q=words, license='cc0,pdm', page_size=14, mature='false')) + extra))['results']
            except Exception as e: print(key, 'search', str(e)[:120]); time.sleep(65); continue
            for it in r:
                if n >= 5: break
                try:
                    im = Image.open(io.BytesIO(get(it['url']))).convert('RGB')
                    if min(im.size) < 500: continue
                    im.thumbnail((1500, 1500)); im.save(f'{out}/{key}_{n}.jpg', quality=88); cred[f'{key}_{n}'] = dict(title=it.get('title'), by=it.get('creator'), license=it.get('license'), page=it.get('foreign_landing_url')); n += 1
                except Exception as e: print(key, str(e)[:80])
            time.sleep(9)
        print(key, n, flush=True); json.dump(cred, open(f'{out}/credits.json', 'w'), indent=1, ensure_ascii=False)
