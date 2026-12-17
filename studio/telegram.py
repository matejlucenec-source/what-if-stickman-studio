#!/usr/bin/env python3
"""Send the EN and SK Shorts to Telegram. For every language: cover photo, video, then the TITLE and the DESCRIPTION + HASHTAGS as two separate
copy-able messages (tap a grey block to copy). A cover photo ALWAYS arrives (falls back to a frame of the video).
    python3 studio/telegram.py script.json out        (env TG_TOKEN, TG_CHAT; DRY_RUN=1 prints instead of sending)"""
import html, json, os, subprocess, sys, time, urllib.request, uuid

TOKEN = os.environ.get('TG_TOKEN', '').strip(); DRY = bool(os.environ.get('DRY_RUN'))

def post(method, fields, files=()):
    if DRY:
        print('[dry-run]', method, {k: str(v)[:90] for k, v in fields.items()}, [f for f, _ in files]); return {'ok': True}
    b = uuid.uuid4().hex; body = b''
    for k, v in fields.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, path in files:
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(path)}"\r\n\r\n'.encode() + open(path, 'rb').read() + b'\r\n'
    body += f'--{b}--\r\n'.encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(f'https://api.telegram.org/bot{TOKEN}/{method}', data=body, headers={'Content-Type': 'multipart/form-data; boundary=' + b})
            r = json.load(urllib.request.urlopen(req, timeout=300))
            if r.get('ok'): print(method, 'ok'); return r
            raise RuntimeError(str(r)[:200])
        except Exception as e:
            print(method, 'retry', attempt + 1, str(e).replace(TOKEN, '***')[:200], flush=True); time.sleep(4 * (attempt + 1))
    sys.exit(f'telegram {method} failed')

s = json.load(open(sys.argv[1], encoding='utf-8')); od = sys.argv[2]; chat = os.environ.get('TG_CHAT', '').strip()
if not chat and not DRY:   # no chat id given: take it from the last message sent to the bot
    up = json.load(urllib.request.urlopen(f'https://api.telegram.org/bot{TOKEN}/getUpdates', timeout=60)).get('result', [])
    ids = [i for i in [(u.get('message') or u.get('my_chat_member') or {}).get('chat', {}).get('id') for u in up] if i]
    if not ids: sys.exit('TELEGRAM_CHAT_ID missing: send any message to your bot first, then run again')
    chat = str(ids[-1]); print('chat id found automatically')
def say(t): post('sendMessage', {'chat_id': chat, 'text': t, 'parse_mode': 'HTML', 'disable_web_page_preview': 'true'})
try: dur = int(json.load(open(os.path.join(od, 'result.json')))['duration'])
except Exception: dur = 0
say(f'🎬 <b>Nové video je hotové</b>\n{html.escape(s.get("title_sk") or s.get("title_en", ""))}')
for l, flag, lt, ld in (('en', '🇬🇧', 'Názov videa (EN)', 'Popis a hashtagy (EN)'), ('sk', '🇸🇰', 'Názov videa (SK)', 'Popis a hashtagy (SK)')):
    v = os.path.join(od, f"{s['slug']}_{l}.mp4"); th = os.path.join(od, f"{s['slug']}_{l}_thumb.jpg")
    if not os.path.exists(v): sys.exit('missing ' + v)
    if not os.path.exists(th):   # the cover photo must ALWAYS arrive
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.2', '-i', v, '-frames:v', '1', '-q:v', '2', th], check=True)
    if os.path.getsize(v) > 48e6:
        small = v.replace('.mp4', '_720.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', 'scale=720:1280', '-crf', '28', '-c:a', 'copy', small], check=True); v = small
    post('sendPhoto', {'chat_id': chat, 'caption': f'{flag} Náhľadová fotka'}, [('photo', th)])
    post('sendVideo', {'chat_id': chat, 'caption': f'{flag} {s.get("hook_" + l, "")}'.strip(), 'width': 1080, 'height': 1920, 'duration': dur, 'supports_streaming': 'true'}, [('video', v), ('thumbnail', th)])
    say(f'{flag} <b>{lt}</b>\n<code>{html.escape(s.get("title_" + l, ""))}</code>')
    say(f'{flag} <b>{ld}</b>\n<code>{html.escape(s.get("desc_" + l, "").strip())}\n\n{html.escape(s.get("hashtags_" + l, "").strip())}</code>')
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'nowmation')); from yt_tags import yt_tags
    say(f'{flag} <b>Tagy</b>\n<code>{html.escape(yt_tags(s.get("title_" + l, ""), s.get("hashtags_" + l, "")))}</code>')
print('telegram: done')
