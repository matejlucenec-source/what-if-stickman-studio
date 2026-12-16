#!/usr/bin/env python3
"""Send finished videos to Telegram. For every language, as SEPARATE messages:
cover photo, video, title, description, hashtags (title/description/hashtags in grey blocks: tap to copy).
    python3 telegram_send.py <out_dir> <slug> <channel name EN> <channel name SK>
    python3 telegram_send.py --text "message"
env TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Exits with an error if anything fails, so a failed send shows up red."""
import html, json, os, subprocess, sys, time, urllib.request, uuid

TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
CHAT = os.environ.get('TELEGRAM_CHAT_ID', '').strip()


def post(method, fields, files=()):
    if not TOKEN or not CHAT: sys.exit('TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID missing')
    b = uuid.uuid4().hex; body = b''
    for k, v in {**fields, 'chat_id': CHAT}.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, path in files:
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(path)}"\r\n\r\n'.encode() + open(path, 'rb').read() + b'\r\n'
    body += f'--{b}--\r\n'.encode()
    err = ''
    for attempt in range(4):
        try:
            req = urllib.request.Request(f'https://api.telegram.org/bot{TOKEN}/{method}', data=body,
                                         headers={'Content-Type': 'multipart/form-data; boundary=' + b})
            r = json.load(urllib.request.urlopen(req, timeout=300))
            if r.get('ok'): return r
            err = str(r)[:200]
        except Exception as e:
            err = str(e).replace(TOKEN, '***')[:200]
        print(method, 'retry', attempt + 1, err, flush=True); time.sleep(5 * (attempt + 1))
    sys.exit(f'telegram {method} failed: {err}')


def text(t, code=False):
    post('sendMessage', {'text': f'<code>{html.escape(t)}</code>' if code else t, 'parse_mode': 'HTML', 'disable_web_page_preview': 'true'})


def send_video(od, slug, lang, channel):
    flag = {'en': '🇬🇧', 'sk': '🇸🇰'}[lang]
    v = os.path.join(od, f'{slug}_{lang}.mp4'); th = os.path.join(od, f'{slug}_{lang}_thumb.jpg')
    rd = lambda k: open(os.path.join(od, f'{slug}_{lang}_{k}.txt'), encoding='utf-8').read().strip()
    if os.path.getsize(v) > 48e6:
        small = v[:-4] + '_tg.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', 'scale=720:1280', '-crf', '27', '-c:a', 'copy', small], check=True); v = small
    text(f'{flag} <b>{html.escape(channel)}</b>')
    post('sendPhoto', {'caption': f'{flag} Náhľadovka'}, [('photo', th)])
    post('sendVideo', {'width': 1080, 'height': 1920, 'supports_streaming': 'true'}, [('video', v), ('thumbnail', th)])
    text(f'{flag} <b>Názov</b>\n<code>{html.escape(rd("title"))}</code>')
    text(f'{flag} <b>Popis</b>\n<code>{html.escape(rd("description"))}</code>')
    text(f'{flag} <b>Hashtagy</b>\n<code>{html.escape(rd("hashtags"))}</code>')


if __name__ == '__main__':
    if sys.argv[1] == '--text':
        text(sys.argv[2]); sys.exit(0)
    od, slug, ch_en, ch_sk = sys.argv[1:5]
    send_video(od, slug, 'en', ch_en)
    send_video(od, slug, 'sk', ch_sk)
    print('telegram: done')
