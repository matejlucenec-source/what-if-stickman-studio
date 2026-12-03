#!/usr/bin/env python3
"""Send the EN and SK Shorts with thumbnails and ready-to-paste titles/descriptions to Telegram."""
import json, os, subprocess, sys, urllib.request, uuid

def post(method, fields, files=()):
    b = uuid.uuid4().hex; body = b''
    for k, v in fields.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, path in files:
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(path)}"\r\n\r\n'.encode() + open(path, 'rb').read() + b'\r\n'
    body += f'--{b}--\r\n'.encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{os.environ['TG_TOKEN']}/{method}", data=body,
                                 headers={'Content-Type': 'multipart/form-data; boundary=' + b})
    try: print(method, json.load(urllib.request.urlopen(req, timeout=300)).get('ok'))
    except Exception as e: print(method, 'failed', e)

s = json.load(open(sys.argv[1])); od = sys.argv[2]; chat = os.environ.get('TG_CHAT', '').strip()
if not chat:   # no chat id given: take it from the last message sent to the bot
    up = json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{os.environ['TG_TOKEN']}/getUpdates", timeout=60)).get('result', [])
    ids = [(u.get('message') or u.get('my_chat_member') or {}).get('chat', {}).get('id') for u in up]
    ids = [i for i in ids if i]
    if not ids: sys.exit('TELEGRAM_CHAT_ID missing: send any message to your bot first, then run again')
    chat = str(ids[-1]); print('chat id found automatically')
dur = json.load(open(os.path.join(od, 'result.json')))['duration']
for l, flag in (('en', '🇬🇧'), ('sk', '🇸🇰')):
    v = os.path.join(od, f"{s['slug']}_{l}.mp4"); th = os.path.join(od, f"{s['slug']}_{l}_thumb.jpg")
    if os.path.getsize(v) > 48e6:
        small = v.replace('.mp4', '_720.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', 'scale=720:1280', '-crf', '28', '-c:a', 'copy', small], check=True); v = small
    cap = f"{flag} {s.get('title_' + l, '')}\n\n{s.get('desc_' + l, '')}\n\n{s.get('hashtags_' + l, '')}"
    post('sendPhoto', {'chat_id': chat, 'caption': f'{flag} Náhľad / cover'}, [('photo', th)])
    post('sendVideo', {'chat_id': chat, 'caption': cap[:1000], 'width': 1080, 'height': 1920, 'duration': int(dur), 'supports_streaming': 'true'},
         [('video', v), ('thumbnail', th)])
