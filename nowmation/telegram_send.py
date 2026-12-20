#!/usr/bin/env python3
"""Send finished videos to Telegram. For every language, as SEPARATE messages:
cover photo, video, then 3 tap-to-copy blocks without labels: title / YouTube description+hashtags / Instagram+TikTok caption+hashtags.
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


FOLLOW = {'en': 'Follow for more 🔔', 'sk': 'Sleduj ma pre viac 🔔'}


def tags_social(tags):
    """Instagram / TikTok: max 5 hashtags = the 4 most specific ones of the video + #fyp (no #shorts)"""
    t = [h for h in tags.split() if h.lower() not in ('#shorts', '#fyp')][:4]
    return ' '.join(t + ['#fyp'])


def send_video(od, slug, lang, channel):
    flag = {'en': '🇬🇧', 'sk': '🇸🇰'}[lang]
    v = os.path.join(od, f'{slug}_{lang}.mp4'); th = os.path.join(od, f'{slug}_{lang}_thumb.jpg')
    def rd(k):
        p = os.path.join(od, f'{slug}_{lang}_{k}.txt')
        return open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''
    if os.path.getsize(v) > 48e6:
        small = v[:-4] + '_tg.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', 'scale=720:1280', '-crf', '27', '-c:a', 'copy', small], check=True); v = small
    title, desc, tags, q, cta = rd('title'), rd('description'), rd('hashtags'), rd('question'), rd('cta')
    if '#shorts' not in tags.lower(): tags = (tags + ' #shorts').strip()
    credit = open('/tmp/music_credit.txt').read().strip() if os.path.exists('/tmp/music_credit.txt') else ''
    youtube = '\n\n'.join(x for x in (desc, q, cta, credit, tags) if x)
    social = '\n\n'.join(x for x in (title, q + (' 👇' if q else ''), FOLLOW[lang], tags_social(tags)) if x.strip())
    post('sendPhoto', {'caption': f'{flag} {channel}'}, [('photo', th)])
    post('sendVideo', {'width': 1080, 'height': 1920, 'supports_streaming': 'true'}, [('video', v), ('thumbnail', th)])
    # three messages, each one tap-to-copy and ready to paste: title / YouTube / Instagram + TikTok
    from yt_tags import yt_tags
    for block in (title, youtube, social, yt_tags(title, tags)):   # last: YouTube tags alone
        text(block, code=True)


def shrink(v, limit=47e6):
    """long videos: two-pass 1280x720 copy under Telegram's 50 MB (the only delivery: nothing is stored on GitHub)"""
    if os.path.getsize(v) <= limit: return v
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
    small = v[:-4] + '_tg.mp4'; br = int(44 * 8 * 1024 / dur - 128)
    for k in range(3):
        for ps in (1, 2):
            cmd = ['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-b:v', f'{br}k', '-pass', str(ps), '-passlogfile', v + '.log']
            cmd += ['-an', '-f', 'null', '/dev/null'] if ps == 1 else ['-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', small]
            subprocess.run(cmd, check=True)
        if os.path.getsize(small) <= limit: return small
        br = int(br * 0.85)
    sys.exit('could not shrink the video under 50 MB')


def send_long(od, slug, lang, channel):
    """LONG video (16:9): thumbnail, video, then title / YouTube description (chapters, sources, hashtags) / Instagram + TikTok text"""
    flag = {'en': '🇬🇧', 'sk': '🇸🇰'}[lang]
    rd = lambda k: open(os.path.join(od, f'{slug}_{lang}_{k}.txt'), encoding='utf-8').read().strip()
    v = shrink(os.path.join(od, f'{slug}_{lang}.mp4'))
    post('sendPhoto', {'caption': f'{flag} {channel} – DLHÉ VIDEO (miniatúra na YouTube)'}, [('photo', os.path.join(od, f'{slug}_{lang}_thumb.jpg'))])
    post('sendVideo', {'width': 1280, 'height': 720, 'supports_streaming': 'true'}, [('video', v)])
    credit = open('/tmp/music_credit.txt').read().strip() if os.path.exists('/tmp/music_credit.txt') else ''
    for k in ('title', 'description', 'social'):
        t_ = rd(k)
        if k == 'description' and credit: t_ = t_ + '\n\n' + credit
        text(t_, code=True)
    from yt_tags import yt_tags
    text(yt_tags(rd('title'), rd('description')), code=True)   # YouTube tags alone


if __name__ == '__main__':
    if sys.argv[1] == '--long':
        od, slug, ch_en, ch_sk = sys.argv[2:6]
        for L_, ch in (('en', ch_en), ('sk', ch_sk)):
            if os.path.exists(os.path.join(od, f'{slug}_{L_}.mp4')): send_long(od, slug, L_, ch)
        print('telegram: done'); sys.exit(0)
    if sys.argv[1] == '--text':
        text(sys.argv[2]); sys.exit(0)
    od, slug, ch_en, ch_sk = sys.argv[1:5]
    for L_, ch in (('en', ch_en), ('sk', ch_sk)):
        if os.path.exists(os.path.join(od, f'{slug}_{L_}.mp4')): send_video(od, slug, L_, ch)
    print('telegram: done')
