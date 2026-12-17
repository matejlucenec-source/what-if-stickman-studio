"""Exchange a one-time Google auth code for a YouTube refresh token.
The token is stored ENCRYPTED (key = YT_CLIENT_SECRET) in yt/tokens/<channel_id>.enc,
the channel title in yt/channels.json. Nothing secret is printed."""
import json, os, subprocess, sys, urllib.parse, urllib.request, urllib.error

raw = sys.argv[1].strip()
code = urllib.parse.parse_qs(urllib.parse.urlparse(raw).query).get('code', [raw])[0]
cid, sec = os.environ['YT_CLIENT_ID'], os.environ['YT_CLIENT_SECRET']
body = urllib.parse.urlencode(dict(code=code, client_id=cid, client_secret=sec,
    redirect_uri='https://developers.google.com/oauthplayground', grant_type='authorization_code')).encode()
try:
    tok = json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token', body))
except urllib.error.HTTPError as e:
    sys.exit('Google odmietol kód: ' + e.read().decode()[:300])
rt, at = tok.get('refresh_token'), tok['access_token']
print('::add-mask::' + at)
if not rt: sys.exit('Google nevrátil refresh token.')
print('::add-mask::' + rt)
req = urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true',
                             headers={'Authorization': 'Bearer ' + at})
items = json.load(urllib.request.urlopen(req)).get('items', [])
if not items: sys.exit('Účet nemá YouTube kanál.')
chid, title = items[0]['id'], items[0]['snippet']['title']
os.makedirs('yt/tokens', exist_ok=True)
subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-salt', '-pass', 'env:YT_CLIENT_SECRET',
                '-out', f'yt/tokens/{chid}.enc'], input=rt.encode(), check=True)
p = 'yt/channels.json'
d = json.load(open(p)) if os.path.exists(p) else {}
d[chid] = title
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
open('/tmp/yt_title.txt', 'w').write(title)
print('OK', title, chid)
