"""What Google really answers for every voice model (no key is printed)."""
import json, os, urllib.request, urllib.error
KEYS = os.environ['GEMINI_API_KEY'].replace(',', ' ').split(); print('number of keys', len(KEYS))
for i, K in enumerate(KEYS):
    ms = [m['name'].split('/')[-1] for m in json.load(urllib.request.urlopen(urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200', headers={'x-goog-api-key': K})))['models']]
    ms = [m for m in ms if 'tts' in m or 'native-audio' in m or 'live' in m]; print('key', i + 1, ms)
    for m in ms:
        if 'tts' not in m: continue
        try: r = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', data=json.dumps({'contents': [{'parts': [{'text': 'Say: Ja.'}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': 'Rasalgethi'}}}}}).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': K}), timeout=90)); print(' ', m, 'WORKS', r.get('usageMetadata', {}).get('totalTokenCount'))
        except urllib.error.HTTPError as e:
            b = e.read().decode(errors='ignore').replace(K, '***')
            try: j = json.loads(b)['error']; print(' ', m, e.code, j['message'][:300].replace('\n', ' '), [v for d in j.get('details', []) for v in d.get('violations', [])], [d.get('retryDelay') for d in j.get('details', []) if 'retryDelay' in d])
            except Exception: print(' ', m, e.code, b[:300])
        except Exception as e: print(' ', m, type(e).__name__)
