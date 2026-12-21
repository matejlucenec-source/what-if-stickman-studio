"""Send a finished PANZERTAPE episode to Telegram: per language cover, video, then title / caption+hashtags / tags, each its own message."""
import json, os, sys, urllib.request, uuid
TOK, CHAT = os.environ['TELEGRAM_BOT_TOKEN'], os.environ['TELEGRAM_CHAT_ID']
def call(method, fields, files=()):
    b = uuid.uuid4().hex; body = b''
    for k, v in fields.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, p in files:
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(p)}"\r\n\r\n'.encode() + open(p, 'rb').read() + b'\r\n'
    body += f'--{b}--\r\n'.encode()
    req = urllib.request.Request(f'https://api.telegram.org/bot{TOK}/{method}', body, {'Content-Type': f'multipart/form-data; boundary={b}'})
    return json.load(urllib.request.urlopen(req, timeout=300))
EP = json.load(open(sys.argv[1])); OUT = sys.argv[2]
for L, flag in (('de', '🇩🇪'), ('sk', '🇸🇰')):
    v = os.path.join(OUT, f"{EP['slug']}_{L}.mp4")
    if not os.path.exists(v): continue
    call('sendPhoto', {'chat_id': CHAT}, [('photo', os.path.join(OUT, f"{EP['slug']}_{L}_cover.jpg"))])
    call('sendVideo', {'chat_id': CHAT, 'caption': f"{flag} {EP['series'][L]}", 'supports_streaming': 'true'}, [('video', v)])
    for txt in (EP['title'][L], EP['caption'][L], EP['tags'][L]):
        call('sendMessage', {'chat_id': CHAT, 'text': txt})
print('telegram ok')
