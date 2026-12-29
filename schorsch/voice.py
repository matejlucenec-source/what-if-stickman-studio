"""Acted dialect voices: python3 schorsch/voice.py <lines.json> <outdir>. Gemini TTS with a stage direction per line; whisper writes down what it hears (a check, no taste)."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'nori')); import voice as V
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); rep = []
from faster_whisper import WhisperModel
W = WhisperModel('small', compute_type='int8')
for l in L['lines']:
    for v in L['voices'][l['who']]:
        w = f"/tmp/{l['id']}_{v}.wav"; r = V.gemini_tts(l['say'], v, w, L['style'][l['who']] + '. Sprich diesen Satz ' + l['how']); m = f"{out}/{l['id']}_{v}.mp3"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-2', '-ar', '48000', '-b:a', '160k', m], check=True)
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', m, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32)
        s, _ = W.transcribe(a, language='de', word_timestamps=True); s = list(s); d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', m], capture_output=True, text=True).stdout)
        rep.append(dict(id=l['id'], voice=v, say=l['say'], heard=' '.join(x.text.strip() for x in s), dur=round(d, 2), route=r, words=[[round(y.start, 2), round(y.end, 2), y.word.strip()] for x in s for y in x.words])); print(rep[-1], flush=True)
json.dump(rep, open(out + '/report.json', 'w'), ensure_ascii=False, indent=1)
