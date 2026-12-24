#!/usr/bin/env python3
"""Candidate photos for the collage engine (Get New Infos): Openverse, only CC0 / public domain.
    python3 fetch.py queries.json outdir      queries: {"key": "search words", ...}  -> outdir/<key>_<n>.jpg + credits.json"""
import io, json, os, sys, time, urllib.parse, urllib.request
from PIL import Image
UA = {'User-Agent': 'nowmation-collage/1.0 (github.com/matejlucenec-source)'}
def get(u, t=40): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
if __name__ == '__main__':
    q, out = json.load(open(sys.argv[1])), sys.argv[2]; os.makedirs(out, exist_ok=True); cred = {}
    for key, words in q.items():
        n = 0
        for extra in ('&category=photograph', ''):
            if n >= 5: break
            try: r = json.loads(get('https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(dict(q=words, license='cc0,pdm', page_size=14, mature='false')) + extra))['results']
            except Exception as e: print(key, 'search', str(e)[:120]); time.sleep(5); continue
            for it in r:
                if n >= 5: break
                try:
                    im = Image.open(io.BytesIO(get(it['url']))).convert('RGB')
                    if min(im.size) < 500: continue
                    im.thumbnail((1500, 1500)); im.save(f'{out}/{key}_{n}.jpg', quality=88); cred[f'{key}_{n}'] = dict(title=it.get('title'), by=it.get('creator'), license=it.get('license'), page=it.get('foreign_landing_url')); n += 1
                except Exception as e: print(key, str(e)[:80])
            time.sleep(3)
        print(key, n, flush=True)
    json.dump(cred, open(f'{out}/credits.json', 'w'), indent=1, ensure_ascii=False)
