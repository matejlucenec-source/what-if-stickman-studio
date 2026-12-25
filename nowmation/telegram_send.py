#!/usr/bin/env python3
"""Send finished videos to Telegram: the 7 messages of week/tgpack.py (the same on every channel, owner 2026-12-25).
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
            r = json.load(urllib.request.urlopen(req, timeout=900))
            if r.get('ok'): return r
            err = str(r)[:200]
        except Exception as e:
            err = str(e).replace(TOKEN, '***')[:200]
        print(method, 'retry', attempt + 1, err, flush=True); time.sleep(5 * (attempt + 1))
    sys.exit(f'telegram {method} failed: {err}')



def fit(t, n=3500):
    """owner 2026-12-20: one copy box per text, never split; YouTube allows 5000 but Telegram only 4096.
    Keep the first paragraphs and the last one (hashtags), drop what does not fit in between."""
    t = t.strip()
    if len(t) <= n: return t
    ps = t.split('\n\n'); last = ps[-1] if ps[-1].lstrip().startswith('#') else ''
    body = ps[:-1] if last else ps; out = []
    for p in body:
        if len('\n\n'.join(out + [p, last])) > n: break
        out.append(p)
    res = '\n\n'.join(out + ([last] if last else []))
    return res if res else t[:n]


def text(t, code=False):
    t = fit(t)
    post('sendMessage', {'text': f'<code>{html.escape(t)}</code>' if code else t, 'parse_mode': 'HTML', 'disable_web_page_preview': 'true'})


FOLLOW = {'en': 'Follow for more 🔔', 'sk': 'Sleduj ma pre viac 🔔', 'de': 'Folge uns für mehr 🔔'}


def _unused_tags_social(tags):
    """Instagram / TikTok: max 5 hashtags = the 4 most specific ones of the video + #fyp (no #shorts)"""
    t = [h for h in tags.split() if h.lower() not in ('#shorts', '#fyp')][:4]
    return ' '.join(t + ['#fyp'])


KEYS = {'get new infos': 'gni', 'naučíme sa': 'naucime', 'nowmation': 'nowmation', 'príbehobox': 'pribehobox', '3d versteht': '3d'}


def send(od, slug, lang, channel, long_):
    """owner 2026-12-25: the same 7 messages on every channel, week/tgpack.py; TG_SLOT = LONG, 1, 2 or 3 comes from week.yml"""
    sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'week')]; import tgpack
    def rd(k): p = os.path.join(od, f'{slug}_{lang}_{k}.txt'); return open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''
    credit = open('/tmp/music_credit.txt').read().strip() if os.path.exists('/tmp/music_credit.txt') else ''; desc = '\n\n'.join(x for x in (rd('description'), rd('cta')) if x)
    tgpack.simple(KEYS[channel.lower()], os.environ.get('TG_SLOT') or ('LONG' if long_ else '1'), os.path.join(od, f'{slug}_{lang}.mp4'), os.path.join(od, f'{slug}_{lang}_thumb.jpg'), rd('title'), desc, rd('hashtags') or desc, rd('question'), lang, credit, rd('social'), rd('tags'))


if __name__ == '__main__':
    if sys.argv[1] == '--long':
        od, slug, ch_en, ch_sk = sys.argv[2:6]; ch_de = sys.argv[6] if len(sys.argv) > 6 else 'DE'
        for L_, ch in (('en', ch_en), ('sk', ch_sk), ('de', ch_de)):
            if os.path.exists(os.path.join(od, f'{slug}_{L_}.mp4')): send(od, slug, L_, ch, True)
        print('telegram: done'); sys.exit(0)
    if sys.argv[1] == '--text' and sys.argv[2].lstrip()[:1] in '⏸⚠❌⏰ℹ🧪':      # owner 2026-12-24: no daily technical messages, they stay in the log and Claude fixes them
        print('quiet:', sys.argv[2]); sys.exit(0)
    if sys.argv[1] == '--text':
        text(sys.argv[2]); sys.exit(0)
    od, slug, ch_en, ch_sk = sys.argv[1:5]; ch_de = sys.argv[5] if len(sys.argv) > 5 else 'DE'
    for L_, ch in (('en', ch_en), ('sk', ch_sk), ('de', ch_de)):
        if os.path.exists(os.path.join(od, f'{slug}_{L_}.mp4')): send(od, slug, L_, ch, False)
    print('telegram: done')
