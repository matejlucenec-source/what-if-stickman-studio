#!/usr/bin/env python3
"""Voice check (owner 2026-12-23: "skontroluj SK hlasy"): lists the Chirp 3 HD voices Google offers for sk-SK / en-US / de-DE,
says which narrator of the voice map exists, voices one sample sentence per rubric and sends the samples to Telegram.
    GOOGLE_TTS_KEY=... TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=... python3 voice_samples.py"""
import base64, json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import telegram_send as T

KEY = os.environ['GOOGLE_TTS_KEY'].strip()
MAP = [('Nori (GNI + Naučíme sa)', 'Puck'), ('Krátke vysvetľovačky', 'Achird'), ('Dlhé vysvetľovačky', 'Iapetus'),
       ('Dlhé príbehy', 'Enceladus'), ('3D Ako sa robí', 'Sadaltager'), ('Quietly Legendary', 'Orus'), ('Bájky (Gemini, tu Chirp ukážka)', 'Charon')]
TEXT = {'sk': 'Vedec dal dokopy len tie najlepšie sliepky. Nakoniec z nich prežili len tri.',
        'en': 'A scientist put only the very best hens together. In the end, just three survived.',
        'de': 'Ein Forscher setzte nur die besten Hühner zusammen. Am Ende überlebten nur drei.'}
LOC = {'sk': 'sk-SK', 'en': 'en-US', 'de': 'de-DE'}


def api(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None, {'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    return json.load(urllib.request.urlopen(req, timeout=60))


have = {}
for lang, loc in LOC.items():
    vs = api(f'https://texttospeech.googleapis.com/v1/voices?languageCode={loc}').get('voices', [])
    have[lang] = {v['name'].split('-')[-1] for v in vs if 'Chirp3-HD' in v['name']}
lines = ['🎙 Kontrola hlasov (Google Chirp 3 HD)']
for rub, v in MAP:
    lines.append(f"{rub}: {v} – SK {'✅' if v in have['sk'] else '❌'}  EN {'✅' if v in have['en'] else '❌'}  DE {'✅' if v in have['de'] else '❌'}")
print('\n'.join(lines)); T.text('\n'.join(lines))
os.makedirs('/tmp/vs', exist_ok=True)
for rub, v in MAP:
    for lang in (('sk', 'en') if rub != '3D Ako sa robí' else ('en', 'de')):
        if v not in have[lang]: continue
        name = f'{LOC[lang]}-Chirp3-HD-{v}'
        r = api('https://texttospeech.googleapis.com/v1/text:synthesize', {'input': {'text': TEXT[lang]}, 'voice': {'languageCode': LOC[lang], 'name': name},
                                                                           'audioConfig': {'audioEncoding': 'MP3'}})
        p = f'/tmp/vs/{v}_{lang}.mp3'; open(p, 'wb').write(base64.b64decode(r['audioContent']))
        T.post('sendAudio', {'caption': f'{rub} – {v} ({lang.upper()})', 'title': f'{v} {lang}'}, [('audio', p)])
print('done')
