#!/usr/bin/env python3
"""Upload a finished video to YouTube as PRIVATE (owner publishes by hand).
    python3 ytup.py <out_dir> <slug> <lang> "<channel title>" [--long]
Texts come from the same files as the Telegram hand-over (title / description / hashtags / question / cta).
Channel keys: ../yt/tokens/<channel_id>.enc (encrypted with YT_CLIENT_SECRET), names in ../yt/channels.json.
Prints the video link; nothing secret is printed."""
import json, os, subprocess, sys, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
YT = os.path.join(HERE, '..', 'yt')


def norm(s):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())


def access_token(channel):
    chans = json.load(open(os.path.join(YT, 'channels.json')))
    cid = next((k for k, v in chans.items() if norm(v) == norm(channel)), None)
    if not cid: sys.exit(f'YouTube channel "{channel}" is not connected ({", ".join(chans.values())})')
    rt = subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:YT_CLIENT_SECRET',
                         '-in', os.path.join(YT, 'tokens', cid + '.enc')], capture_output=True, check=True).stdout.decode().strip()
    body = urllib.parse.urlencode(dict(client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'],
                                       refresh_token=rt, grant_type='refresh_token')).encode()
    at = json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token', body))['access_token']
    if os.environ.get('GITHUB_ACTIONS'): print('::add-mask::' + at)
    return at


def texts(od, slug, lang, long=False):
    rd = lambda k: (open(os.path.join(od, f'{slug}_{lang}_{k}.txt'), encoding='utf-8').read().strip()
                    if os.path.exists(os.path.join(od, f'{slug}_{lang}_{k}.txt')) else '')
    credit = open('/tmp/music_credit.txt').read().strip() if os.path.exists('/tmp/music_credit.txt') else ''
    sys.path.insert(0, HERE)
    from yt_tags import yt_tags
    title = rd('title')
    if long:
        desc = '\n\n'.join(x for x in (rd('description'), credit) if x)
        tags = yt_tags(title, rd('description'))
    else:
        h = rd('hashtags')
        if '#shorts' not in h.lower(): h = (h + ' #shorts').strip()
        desc = '\n\n'.join(x for x in (rd('description'), rd('question'), rd('cta'), credit, h) if x)
        tags = yt_tags(title, h)
    return title[:100], desc[:4900], [t.strip() for t in tags.split(',') if t.strip()]


def upload(video, thumb, title, desc, tags, lang, channel):
    at = access_token(channel)
    meta = {'snippet': {'title': title, 'description': desc, 'tags': tags, 'categoryId': '27',
                        'defaultLanguage': lang, 'defaultAudioLanguage': lang},
            'status': {'privacyStatus': 'private', 'selfDeclaredMadeForKids': False}}
    req = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
                                 data=json.dumps(meta).encode(), method='POST',
                                 headers={'Authorization': 'Bearer ' + at, 'Content-Type': 'application/json; charset=UTF-8',
                                          'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(os.path.getsize(video))})
    try:
        loc = urllib.request.urlopen(req).headers['Location']
        up = urllib.request.Request(loc, data=open(video, 'rb').read(), method='PUT', headers={'Content-Type': 'video/mp4'})
        vid = json.load(urllib.request.urlopen(up, timeout=900))['id']
    except urllib.error.HTTPError as e:
        sys.exit('YouTube upload failed: ' + e.read().decode()[:400])
    note = ''
    if thumb and os.path.exists(thumb):
        try:
            t = urllib.request.Request(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}',
                                       data=open(thumb, 'rb').read(), method='POST',
                                       headers={'Authorization': 'Bearer ' + at, 'Content-Type': 'image/jpeg'})
            urllib.request.urlopen(t)
        except urllib.error.HTTPError as e:
            note = ' (miniatúra sa nenahrala: ' + json.loads(e.read().decode()).get('error', {}).get('message', '')[:120] + ')'
    url = f'https://youtu.be/{vid}'
    print('uploaded', url, note)
    return url, note


if __name__ == '__main__':
    od, slug, lang, channel = sys.argv[1:5]
    long = '--long' in sys.argv
    title, desc, tags = texts(od, slug, lang, long)
    url, note = upload(os.path.join(od, f'{slug}_{lang}.mp4'), os.path.join(od, f'{slug}_{lang}_thumb.jpg'), title, desc, tags, lang, channel)
    open('/tmp/yt_links.txt', 'a').write(f'{channel}: {url}{note}\n')
