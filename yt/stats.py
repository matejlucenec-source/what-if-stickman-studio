"""Public numbers of the owner's own channels (views, likes, length, date). Prints only data everybody can see on YouTube.
Owner 2026-12-27: no YouTube account keys in the repo any more (the old encrypted refresh tokens were deleted).
Access, in this order:
  YT_API_KEY          GitHub secret: a plain Google API key with 'YouTube Data API v3' enabled. Reads PUBLIC data only, cannot touch any channel.
  YT_REFRESH_TOKENS   GitHub secret (optional, for private analytics later): JSON {"<channel_id>": "<refresh token>"} made with READ-ONLY scopes
                      (youtube.readonly + yt-analytics.readonly), plus YT_CLIENT_ID / YT_CLIENT_SECRET.
Without either, it says so and stops (no error)."""
import json, os, re, sys, urllib.parse, urllib.request, urllib.error
KEY = os.environ.get('YT_API_KEY', '').strip(); RT = json.loads(os.environ.get('YT_REFRESH_TOKENS') or '{}')
if not KEY and not RT: print('Bez prístupu: pridaj GitHub secret YT_API_KEY (len verejné čísla), pozri yt/README.md.'); sys.exit(0)


def access(ch):
    if KEY: return None
    cid, sec = os.environ['YT_CLIENT_ID'], os.environ['YT_CLIENT_SECRET']; rt = RT[ch]; print('::add-mask::' + rt)
    t = json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token', urllib.parse.urlencode(dict(client_id=cid, client_secret=sec, refresh_token=rt, grant_type='refresh_token')).encode()))
    print('::add-mask::' + t['access_token']); print('scopes:', ' '.join(s.split('/')[-1] for s in t.get('scope', '').split())); return t['access_token']


def get(u, at):
    url = 'https://www.googleapis.com/youtube/v3/' + u + (f'&key={KEY}' if KEY else '')
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={} if KEY else {'Authorization': 'Bearer ' + at})))


for ch, name in json.load(open('yt/channels.json')).items():
    try:
        if not KEY and ch not in RT: print('##', name, 'bez prístupu'); continue
        at = access(ch); print('##', name)
        c = get(f'channels?part=statistics,contentDetails&' + (f'forHandle={ch[1:]}' if ch.startswith('@') else f'id={ch}'), at)['items'][0]; print('CH', c['statistics'].get('viewCount'), 'views', c['statistics'].get('subscriberCount'), 'subs', c['statistics'].get('videoCount'), 'videos')
        ids, tok = [], ''
        while len(ids) < 200:
            p = get(f"playlistItems?part=contentDetails&maxResults=50&playlistId={c['contentDetails']['relatedPlaylists']['uploads']}" + (f'&pageToken={tok}' if tok else ''), at)
            ids += [x['contentDetails']['videoId'] for x in p['items']]; tok = p.get('nextPageToken', '')
            if not tok: break
        for k in range(0, len(ids), 50):
            for v in get('videos?part=snippet,statistics,contentDetails,status&id=' + ','.join(ids[k:k + 50]), at)['items']:
                if v['status']['privacyStatus'] != 'public': continue
                m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', v['contentDetails']['duration']); d, h, mi, s = (int(x or 0) for x in m.groups())
                st = v['statistics']; flags = ','.join(x for x, on in (('KIDS', v['status'].get('madeForKids')), ('AGE', v['contentDetails'].get('contentRating', {}).get('ytRating')), ('REGION', v['contentDetails'].get('regionRestriction')), ('NOEMBED', not v['status'].get('embeddable', True)), ('LICENSED', v['contentDetails'].get('licensedContent'))) if on) or '-'
                print('V', v['snippet']['publishedAt'][:16], h * 3600 + mi * 60 + s, st.get('viewCount'), st.get('likeCount'), st.get('commentCount'), flags, v['snippet']['title'][:95], sep='\t')
    except urllib.error.HTTPError as e: print('##', name, 'ERR', e.code, e.read().decode()[:900])
    except Exception as e: print('##', name, 'ERR', type(e).__name__)
