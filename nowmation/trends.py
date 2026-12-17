#!/usr/bin/env python3
"""What people talk about RIGHT NOW (owner 2026-12-17: "robme videá na aktuálne témy"). Free sources, no keys:
Google Trends 'Trending now' RSS (US + SK), Wikipedia most-read yesterday (en + sk), Hacker News front page, Reddit r/popular
(may be blocked on runners; skipped then). Writes nowmation/TRENDY.md, which the topic writers read before every new script.
    python3 trends.py [out.md]"""
import datetime as dt, json, re, sys, urllib.request, xml.etree.ElementTree as ET

UA = {'User-Agent': 'nowmation-trends/1.0 (github actions; contact via repo)'}


def get(url, timeout=30):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def google(geo):
    root = ET.fromstring(get(f'https://trends.google.com/trending/rss?geo={geo}'))
    ns = {'ht': 'https://trends.google.com/trending/rss'}
    out = []
    for it in root.iter('item'):
        t = it.findtext('title'); tr = it.findtext('ht:approx_traffic', '', ns)
        news = [n.findtext('ht:news_item_title', '', ns) for n in it.findall('ht:news_item', ns)][:2]
        out.append(f'{t} ({tr}) — ' + ' | '.join(x for x in news if x))
    return out[:20]


def wiki(lang):
    d = dt.date.today() - dt.timedelta(days=1)
    j = json.loads(get(f'https://api.wikimedia.org/feed/v1/wikipedia/{lang}/featured/{d:%Y/%m/%d}'))
    skip = ('Main_Page', 'Hlavná_stránka', 'Special:', 'Špeciálne:', 'Wikipedia:')
    return [f"{a['normalizedtitle']} ({a['views']:,} views) — {a.get('description', '')}" for a in j.get('mostread', {}).get('articles', [])
            if not a['title'].startswith(skip)][:20]


def hn():
    ids = json.loads(get('https://hacker-news.firebaseio.com/v0/topstories.json'))[:15]
    return [f"{json.loads(get(f'https://hacker-news.firebaseio.com/v0/item/{i}.json')).get('title')}" for i in ids]


def reddit():
    j = json.loads(get('https://www.reddit.com/r/popular/top.json?t=day&limit=20'))
    return [f"{c['data']['title']} (r/{c['data']['subreddit']}, {c['data']['ups']:,} up)" for c in j['data']['children']]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'TRENDY.md'
    parts = [f'# Trendy {dt.date.today()} (auto, {dt.datetime.utcnow():%H:%M} UTC)\n',
             'Pick topics from HERE first (owner 2026-12-17). Find an angle for our formats: what happens to YOU, 60 seconds in real time,',
             'what-if, how a giant thing works, a famous experiment. Skip: gore, victims of real crimes as entertainment, medical advice,',
             'taking political sides. Facts only from reputable sources.\n']
    for name, fn in (('Google Trends USA', lambda: google('US')), ('Google Trends Slovensko', lambda: google('SK')),
                     ('Google Trends Česko', lambda: google('CZ')), ('Wikipedia EN – najčítanejšie včera', lambda: wiki('en')),
                     ('Wikipedia SK – najčítanejšie včera', lambda: wiki('sk')), ('Hacker News', hn), ('Reddit r/popular (deň)', reddit)):
        try:
            items = fn(); parts.append(f'## {name}\n' + '\n'.join(f'- {re.sub(r"\s+", " ", x)}' for x in items) + '\n')
            print('ok', name, len(items))
        except Exception as e:
            print('skip', name, str(e)[:120])
    open(out, 'w', encoding='utf-8').write('\n'.join(parts))


if __name__ == '__main__':
    main()
