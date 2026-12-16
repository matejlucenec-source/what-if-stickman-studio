#!/usr/bin/env python3
"""Send one finished Short to Telegram, per language: thumbnail, video, then the title and the description+hashtags as SEPARATE copy-able messages.

    python3 studio/telegram_send.py out/<slug> requests/<slug>.json      (DRY_RUN=1 prints instead of sending)
Needs TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID. Tap a code block in Telegram to copy it.
"""
import html, json, os, subprocess, sys, time, urllib.request, uuid

TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip(); CHAT = os.environ.get('TELEGRAM_CHAT_ID', '').strip(); DRY = bool(os.environ.get('DRY_RUN'))
LANGS = (('en', '🇬🇧', 'Názov videa (EN)', 'Popis a hashtagy (EN)'), ('sk', '🇸🇰', 'Názov videa (SK)', 'Popis a hashtagy (SK)'))

def call(method, fields, files=None):
    if DRY:
        print(f'[dry-run] {method}', {k: (v if len(str(v)) < 160 else str(v)[:160] + '…') for k, v in fields.items()}, list((files or {}).keys())); return
    b = uuid.uuid4().hex; body = b''
    for k, v in fields.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, p in (files or {}).items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(p)}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode() + open(p, 'rb').read() + b'\r\n'
    body += f'--{b}--\r\n'.encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(f'https://api.telegram.org/bot{TOKEN}/{method}', data=body, headers={'Content-Type': f'multipart/form-data; boundary={b}'})
            r = json.load(urllib.request.urlopen(req, timeout=300))
            if r.get('ok'): return r
            raise RuntimeError(str(r)[:300])
        except Exception as e:
            print(f'telegram {method} retry {attempt + 1}:', str(e).replace(TOKEN, '***')[:300], flush=True); time.sleep(4 * (attempt + 1))
    raise SystemExit(f'telegram {method} failed')

def text(s): call('sendMessage', {'chat_id': CHAT, 'text': s, 'parse_mode': 'HTML', 'disable_web_page_preview': 'true'})

def main():
    od, script_path = sys.argv[1], sys.argv[2]; S = json.load(open(script_path, encoding='utf-8')); slug = S['slug']
    if not DRY and not (TOKEN and CHAT): raise SystemExit('TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID missing')
    text(f'🎬 <b>Nové video je hotové</b>\n{html.escape(S.get("title_sk") or S.get("title_en", slug))}')
    for lang, flag, lab_title, lab_desc in LANGS:
        mp4 = os.path.join(od, f'{slug}_{lang}.mp4'); jpg = os.path.join(od, f'{slug}_{lang}_thumb.jpg')
        if not os.path.exists(mp4): raise SystemExit(f'missing {mp4}')
        if not os.path.exists(jpg):   # a thumbnail must ALWAYS arrive: fall back to a frame from the video
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.2', '-i', mp4, '-frames:v', '1', '-q:v', '2', jpg], check=True)
        call('sendPhoto', {'chat_id': CHAT, 'caption': f'{flag} Náhľadová fotka'}, {'photo': jpg})
        if os.path.getsize(mp4) > 49 * 1024 * 1024: text(f'⚠️ {flag} video má nad 49 MB, Telegram ho nepustí. Nájdeš ho v Actions → Artifacts.')
        else: call('sendVideo', {'chat_id': CHAT, 'supports_streaming': 'true', 'width': '1080', 'height': '1920', 'caption': f'{flag} {S.get(f"hook_{lang}", "")}'.strip()}, {'video': mp4})
        text(f'{flag} <b>{lab_title}</b>\n<code>{html.escape(S[f"title_{lang}"])}</code>')
        desc = S[f'desc_{lang}'].strip(); tags = S[f'hashtags_{lang}'].strip()
        text(f'{flag} <b>{lab_desc}</b>\n<code>{html.escape(desc)}\n\n{html.escape(tags)}</code>')
    print('telegram: done')

if __name__ == '__main__':
    main()
