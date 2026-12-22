"""PANZERTAPE PAPA ep1 dialogue, German + Slovak, Gemini multi-speaker TTS (one request per language).
python3 ep1_voice.py outdir   -> de.wav, sk.wav (+ lines json)"""
import json, os, sys, base64, urllib.request, subprocess, time
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
LINES = [  # (who, German, Slovak)
 ('Klaus', 'Heiligabend. Drei Rollen Panzertape. Kein Plan.', 'Štedrý večer. Tri kotúče pásky. Žiadny plán.'),
 ('Klaus', 'Ich habe schon Schlimmeres repariert.', 'Opravoval som už aj horšie veci.'),
 ('Petra', 'Klaus, kannst du mal kurz den Baum halten?', 'Klaus, môžeš na chvíľu podržať stromček?'),
 ('Klaus', 'Natürlich.', 'Samozrejme.'),
 ('Klaus', 'Hömma… dat hält.', 'Počuj… to drží.'),
 ('Petra', 'Wo ist eigentlich das Lametta?', 'A kde sú vlastne ozdoby?'),
 ('Klaus', 'Hier. Lametta.', 'Tu. Ozdoby.'),
 ('Petra', 'Das Christkind kommt gleich!', 'Ježiško už ide!'),
 ('Klaus', 'Dann kleb ich die Tür zu.', 'Tak zalepím dvere.'),
 ('Klaus', 'Alles war ruhig. Zu ruhig.', 'Všetko bolo tiché. Až príliš tiché.'),
 ('Klaus', 'Petra… dat is Fremdgehen.', 'Petra… to je nevera.'),
 ('Klaus', 'Zwanzig Jahre, Petra… zwanzig Jahre…', 'Dvadsať rokov, Petra… dvadsať rokov…'),
 ('Petra', 'Hömma… dat hält.', 'Počuj… to drží.'),
 ('Klaus', 'Mmmh.', 'Mmmh.'),
]
STYLE = {
 'de': ("Read this German comedy dialogue exactly as written. Klaus is a 55-year-old man from the Ruhr area with a clear Ruhrpott accent. "
        "He talks like Frank Drebin, the deadpan police detective from 'The Naked Gun': completely serious, dry, low and calm, slightly slow, "
        "like a film-noir narrator, never laughing, never excited, even when everything around him collapses; short pauses at '…'. "
        "Petra is his wife in her fifties: dry, tired, flat and unimpressed. Leave a short pause between the lines."),
 'sk': ("Read this Slovak comedy dialogue exactly as written, with natural Slovak pronunciation. Klaus is a 55-year-old man who talks like "
        "Frank Drebin, the deadpan police detective from 'The Naked Gun': completely serious, dry, low and calm, slightly slow, like a film-noir "
        "narrator, never laughing, never excited; short pauses at '…'. Petra is his wife in her fifties: dry, tired, flat and unimpressed. "
        "Leave a short pause between the lines."),
}
key = os.environ['GEMINI_API_KEY'].strip()
for lang, col in (('de', 1), ('sk', 2)):
    text = STYLE[lang] + '\n\n' + '\n'.join(f'{w}: {l[col]}' for l in LINES for w in [l[0]])
    body = {'contents': [{'parts': [{'text': text}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'multiSpeakerVoiceConfig': {
            'speakerVoiceConfigs': [{'speaker': 'Klaus', 'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': 'Charon'}}},
                                    {'speaker': 'Petra', 'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': 'Kore'}}}]}}}}
    pcm = None
    for model in ('gemini-2.5-pro-preview-tts', 'gemini-2.5-flash-preview-tts'):
        for k in range(3):
            try:
                req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', json.dumps(body).encode(),
                                             {'Content-Type': 'application/json', 'x-goog-api-key': key})
                r = json.load(urllib.request.urlopen(req, timeout=300))
                pcm = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']); print(lang, 'ok', model); break
            except urllib.error.HTTPError as e:
                print(lang, model, e.code, e.read().decode('utf8', 'ignore')[:200]); time.sleep(30 if e.code in (429, 503) else 2)
                if e.code in (400, 404): break
        if pcm:
            break
    if not pcm:
        print('NO VOICE', lang); continue
    open(f'{OUT}/{lang}.raw', 'wb').write(pcm)
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', f'{OUT}/{lang}.raw', '-ar', '44100', f'{OUT}/{lang}.wav'])
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/{lang}.wav', '-b:a', '96k', f'{OUT}/Klaus_dabing_{lang}.mp3'])
json.dump(LINES, open(f'{OUT}/lines.json', 'w'), ensure_ascii=False, indent=1)
