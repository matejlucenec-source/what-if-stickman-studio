#!/usr/bin/env python3
"""Public-domain archive photos from Wikimedia Commons for Nori episodes (owner 2026-12-26: "Nori + archívne fotky").
    python3 nori/photos_fetch.py queries.json outdir      queries: {"key": "search words", ...}
Only public domain / CC0 (licence read from Commons), shortest side >= 600 px. Writes outdir/<key>_<n>.jpg + credits.json (title, licence, page)."""
import io, json, os, sys, time, urllib.parse, urllib.request
from PIL import Image
UA = {'User-Agent': 'nori-photos/1.0 (github.com/matejlucenec-source; educational channel)'}
API = 'https://commons.wikimedia.org/w/api.php?'
def get(u, t=30):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except Exception as e:
            if k == 3: raise
            time.sleep(6 * (k + 1))
def free(lic): l = lic.lower(); return 'public domain' in l or 'cc0' in l or l.startswith('pd')
if __name__ == '__main__':
    q, out = json.load(open(sys.argv[1])), sys.argv[2]; os.makedirs(out, exist_ok=True); cred = {}; seen = {}
    for key, words in q.items():
        n = 0
        try:
            r = json.loads(get(API + urllib.parse.urlencode(dict(action='query', format='json', list='search', srnamespace=6, srlimit=25, srsearch=words))))
            titles = [x['title'] for x in r.get('query', {}).get('search', [])]
        except Exception as e: print(key, 'search', str(e)[:100]); continue
        for i in range(0, len(titles), 10):
            if n >= 4: break
            try: P = json.loads(get(API + urllib.parse.urlencode(dict(action='query', format='json', titles='|'.join(titles[i:i + 10]), prop='imageinfo', iiprop='url|extmetadata|size|mime', iiurlwidth=1600))))['query']['pages'].values()
            except Exception as e: print(key, 'info', str(e)[:100]); continue
            for it in P:
                if n >= 4: break
                ii = (it.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {}); lic = em.get('LicenseShortName', {}).get('value', ''); seen.setdefault(key, []).append((it['title'], lic))
                if not free(lic) or ii.get('mime') not in ('image/jpeg', 'image/png', 'image/tiff') or min(ii.get('width', 0), ii.get('height', 0)) < 600: continue
                try:
                    im = Image.open(io.BytesIO(get(ii.get('thumburl') or ii['url']))).convert('RGB'); im.thumbnail((1600, 1600)); im.save(f'{out}/{key}_{n}.jpg', quality=88)
                    cred[f'{key}_{n}'] = dict(title=it['title'], license=lic, page=ii.get('descriptionurl'), artist=em.get('Artist', {}).get('value', '')[:200], date=em.get('DateTimeOriginal', {}).get('value', '')[:60]); n += 1
                except Exception as e: print(key, str(e)[:80])
                time.sleep(1.5)
        print(key, n, flush=True); json.dump(cred, open(f'{out}/credits.json', 'w'), indent=1, ensure_ascii=False); json.dump(seen, open(f'{out}/seen.json', 'w'), indent=1, ensure_ascii=False)
