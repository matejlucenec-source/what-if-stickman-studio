#!/usr/bin/env python3
"""One list of every topic, made or waiting, across all our banks (owner 2026-12-23: "Panamský prieplav už máme... vianočný
stromček už máme v 60 sekundách": topics must never repeat between formats).
    python3 topics.py list            -> writes ALL_TOPICS.md (made + waiting, per bank)
    python3 topics.py check           -> lists waiting items that look like a topic already made (exit 1 if any)
    python3 topics.py check "title"   -> is this new title close to anything we have?
Banks: kbank wbank rbank xbank lbank (nowmation), nori/videos, build3d/episodes. Made = in that bank's done file (or nori/done.txt).
Similarity: shared content words of slug + English title (Jaccard >= 0.5, or a shared rare 'key' word like panama, titanic)."""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
STOP = set('the a an of in on at to is are was why how what if your you it its and or for with from by do does did can this that into over under '
           'when who where which one two my me we our be been being than then there their they them he she his her not no all every really '
           'happens happen would could will just'.split())
SYN = {'christmas': 'xmas', 'tree': 'tree', 'trees': 'tree', 'canal': 'canal', 'planes': 'plane', 'airplane': 'plane', 'aircraft': 'plane',
       'ice': 'ice', 'icy': 'ice', 'cold': 'cold', 'freezing': 'cold', 'water': 'water', 'fire': 'fire', 'burn': 'fire', 'burns': 'fire'}


def words(s):
    return {SYN.get(w, w.rstrip('s') if len(w) > 4 else w) for w in re.findall(r'[a-z0-9]+', s.lower().replace('_', ' ')) if w not in STOP and len(w) > 2}


def en_title(d):
    for k in ('title', 'yt_title', 'title_long', 'topic', 'hook'):
        v = d.get(k)
        if isinstance(v, dict): v = v.get('en')
        if isinstance(v, list): v = ' '.join(map(str, v))
        if isinstance(v, str) and v.strip(): return v
    p = d.get('post', {})
    for l_ in ('en', 'sk'):
        if isinstance(p, dict) and isinstance(p.get(l_), dict): return p[l_].get('title', '')
    return ''


def done_set(f):
    p = os.path.join(HERE, f)
    return set(open(p).read().split()) if os.path.exists(p) else set()


def items():
    out = []
    for bank, done in (('kbank', 'pdone.txt'), ('wbank', 'wdone.txt'), ('rbank', 'rdone.txt'), ('xbank', 'xdone.txt'), ('lbank', 'ldone.txt')):
        ds = done_set(done)
        for f in sorted(glob.glob(os.path.join(HERE, bank, '*.json'))):
            try: data = json.load(open(f, encoding='utf-8'))
            except Exception: continue
            for d in (data if isinstance(data, list) else [data]):
                if isinstance(d, dict) and d.get('slug'): out.append((bank, d['slug'], en_title(d), d['slug'] in ds))
    nd = set(open(os.path.join(ROOT, 'nori', 'done.txt')).read().split()) if os.path.exists(os.path.join(ROOT, 'nori', 'done.txt')) else set()
    for m in sorted(glob.glob(os.path.join(ROOT, 'nori', 'videos', '*_*', 'meta.json'))):
        slug = os.path.basename(os.path.dirname(m))[:-3]
        try: out.append(('nori', slug, json.load(open(m, encoding='utf-8')).get('title', ''), slug in nd))
        except Exception: pass
    for f in sorted(glob.glob(os.path.join(ROOT, 'build3d', 'episodes', '*.json'))):
        try: d = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        if isinstance(d, dict) and d.get('slug'): out.append(('build3d', d['slug'], en_title(d), False))
    for f in sorted(glob.glob(os.path.join(HERE, 'made', '*.json'))):             # old story engine, all made
        try: d = json.load(open(f, encoding='utf-8')); out.append(('made', d.get('slug', os.path.basename(f)), en_title(d), True))
        except Exception: pass
    return out


RARE = {'panama', 'titanic', 'moon', 'gps', 'elevator', 'escalator', 'skeleton', 'aurora', 'earthquake', 'avalanche', 'lightning', 'seawater',
        'desert', 'microsleep', 'capuchin', 'hen', 'horse', 'starfish', 'scorpion', 'pot', 'fence', 'asch', 'milgram', 'marshmallow', 'decompression'}


def close(a, b):
    wa, wb = words(a), words(b)
    if not wa or not wb: return False
    if (wa & wb) & RARE and len(wa & wb) >= 2: return True
    return len(wa & wb) / len(wa | wb) >= 0.5


def _raw():
    """(bank, slug) -> the item's own dict, for the optional key 'pair' (= slug of the LONG video this Short belongs to)"""
    out = {}
    for bank in ('kbank', 'wbank', 'rbank', 'xbank', 'lbank'):
        for f in sorted(glob.glob(os.path.join(HERE, bank, '*.json'))):
            try: data = json.load(open(f, encoding='utf-8'))
            except Exception: continue
            for d in (data if isinstance(data, list) else [data]):
                if isinstance(d, dict) and d.get('slug'): out[bank, d['slug']] = d
    for m in glob.glob(os.path.join(ROOT, 'nori', 'videos', '*_*', 'meta.json')):
        out['nori', os.path.basename(os.path.dirname(m))[:-3]] = json.load(open(m, encoding='utf-8'))
    return out


def repeats(bank, slug):
    """the already made item this waiting one repeats, or '' (a Short may share the topic of its own long video = 'pair')"""
    its = items(); raw = _raw(); pair = raw.get((bank, slug), {}).get('pair')
    me = next((s + ' ' + t for b, s, t, m in its if (b, s) == (bank, slug)), slug)
    for b, s, t, m in its:
        if m and (b, s) != (bank, slug) and s != pair and close(me, s + ' ' + t): return f'{b}/{s}'
    return ''


def allowed(d, lang): return d.get('only') in (None, '', lang)      # optional key 'only': 'en' | 'sk'


def pick(bank, slugs, lang=None):
    """next Short: first the one that belongs to the newest long video, never one that repeats a made topic (owner 2026-12-24)"""
    raw = _raw(); order = []; slugs = [s for s in slugs if not lang or allowed(raw.get((bank, s), {}), lang)]
    for f in ('ldone.txt', '../nori/done.txt'):
        p = os.path.join(HERE, f); order += open(p).read().split()[-6:] if os.path.exists(p) else []
    slugs = sorted(slugs, key=lambda s: 0 if raw.get((bank, s), {}).get('pair') in order and raw.get((bank, s), {}).get('pair') else 1)
    for s in slugs:
        if raw.get((bank, s), {}).get('pair') not in order and not (bank == 'nori' and raw.get((bank, s), {}).get('long')): continue      # owner 2026-12-24: a Short only after its long video
        r = repeats(bank, s)
        if not r: return s
        print(f'skip {bank}/{s}: repeats {r}', file=sys.stderr)
    return ''


def pair_title(slug, lang):
    """title of the long video that belongs to this Short ('' = none)"""
    raw = _raw(); pair = next((d.get('pair') for (b, s), d in raw.items() if s == slug and d.get('pair')), None)
    if not pair: return ''
    if ('lbank', pair) in raw: return raw['lbank', pair].get('post', {}).get(lang, {}).get('title', '')
    p = os.path.join(ROOT, 'nori', 'videos', f'{pair}_{lang}', 'meta.json')
    return json.load(open(p, encoding='utf-8')).get('title', '') if os.path.exists(p) else ''


def main():
    its = items(); raw = _raw()
    if len(sys.argv) > 1 and sys.argv[1] == 'list':
        lines = ['# Všetky témy (vyrobené ✓ / čakajú ·), generuje topics.py', '']
        for bank in sorted({i[0] for i in its}):
            lines.append(f'## {bank}')
            lines += [f"- {'✓' if m else '·'} {s}: {t}" for b, s, t, m in its if b == bank]
            lines.append('')
        open(os.path.join(HERE, 'ALL_TOPICS.md'), 'w', encoding='utf-8').write('\n'.join(lines)); print('ALL_TOPICS.md:', len(its), 'items'); return
    if len(sys.argv) > 2 and sys.argv[1] == 'check':
        hits = [(b, s, t) for b, s, t, m in its if close(sys.argv[2], s + ' ' + t)]
        print('\n'.join(f'{b}/{s}: {t}' for b, s, t in hits) or 'nothing close'); sys.exit(1 if hits else 0)
    made = [(b, s, t) for b, s, t, m in its if m]
    bad = []
    for b, s, t, m in its:
        if m: continue
        for b2, s2, t2 in made:
            if (b2, s2) != (b, s) and s2 != raw.get((b, s), {}).get('pair') and close(s + ' ' + t, s2 + ' ' + t2): bad.append(f'{b}/{s} ~ already made {b2}/{s2} ({t2})')
    # owner 2026-12-24: every number needs a source: a waiting item with numbers in its text but no source at all is flagged
    for bank in ('kbank', 'wbank', 'rbank', 'xbank', 'lbank'):
        for f in sorted(glob.glob(os.path.join(HERE, bank, '*.json'))):
            raw = open(f, encoding='utf-8').read(); low = raw.lower()
            try: data = json.loads(raw)
            except Exception: continue
            for d in (data if isinstance(data, list) else [data]):
                if not isinstance(d, dict) or not d.get('slug') or any(d['slug'] == s_ and m for b_, s_, t_, m in its): continue
                spoken = []
                def grab(o, key=None):
                    if isinstance(o, dict): [grab(v, k) for k, v in o.items() if k not in ('description', 'post', 'sources', 'hashtags')]
                    elif isinstance(o, list): [grab(v, key) for v in o]
                    elif isinstance(o, str) and key in ('en', 'say', 'text', 'line'): spoken.append(o)
                grab(d.get('scenes', d.get('beats', d.get('chapters', d.get('segments', [])))))
                sub = json.dumps(d, ensure_ascii=False).lower()
                if re.search(r'\d', ' '.join(spoken)) and not any(k in sub for k in ('source', 'zdroj', 'http')):
                    bad.append(f'{bank}/{d["slug"]}: numbers without any source')
    print('\n'.join(bad) or 'no duplicates'); sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
