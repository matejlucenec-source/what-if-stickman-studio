#!/usr/bin/env python3
"""Voice first, then the picture (owner, 2026-12-23: "niektoré ukážky zmiznú skôr, ako sa dopovie veta").
    python3 build3d/voicefirst.py <episode.json> <outdir> [--langs en,sk]
Voices every beat in every language ONCE (make.py later reuses exactly these clips: TTS differs on every call), then re-times the
episode so that every shot stays on screen until the LONGER language has finished its sentence, plus a short breath:
  beat i starts   = end of the longer clip of beat i-1 + gap
  long videos: before every chapter (except the first) a pause of CHAPTER_PAUSE s for the chapter card; the new chapter's shot starts
  under the card, its voice starts when the card has gone.
Writes <outdir>/episode.json (the re-timed episode: the frames job renders it) and <outdir>/voice/<lang>/v<i>.npy + .json."""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np                       # noqa: E402
import make as M                         # noqa: E402

CHAPTER_PAUSE = 3.4      # s between the last sentence of a chapter and the first one of the next (the card is on screen)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('out'); ap.add_argument('--langs', default='en,sk')
    ap.add_argument('--preview', action='store_true'); a = ap.parse_args()
    ep = json.load(open(a.episode, encoding='utf-8')); beats = ep['beats']; long = ep.get('format') == 'long'
    langs = a.langs.split(','); dur = np.zeros((len(beats), len(langs)))
    for li, lang in enumerate(langs):
        vd = os.path.join(a.out, 'voice', lang); os.makedirs(vd, exist_ok=True)
        for i, b in enumerate(beats):
            pcm, wb = M.beat_voice(b, i, lang, vd, a.preview)
            d = len(pcm) / M.SR if not a.preview else (wb[-1][1] if wb else 1.0)
            dur[i, li] = d
            np.save(os.path.join(vd, f'v{i}.npy'), pcm.astype(np.float32))
            spoken = (b.get('say') or b.get('tts') or {}).get(lang) or M.say(b['text'][lang], lang)
            json.dump(dict(text=b['text'][lang], spoken=spoken, dur=d, words=[list(w) for w in wb]),
                      open(os.path.join(vd, f'v{i}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
            print(f'{lang} {i:3d} {d:5.2f}s  {b["text"][lang][:70]}', flush=True)
    gap = 0.55 if long else 0.32
    chap_beats = {c['beat']: k for k, c in enumerate(ep.get('chapters', [])) if k > 0} if long else {}
    old_at = [b['at'] for b in beats]; new_at, shot_t0, card_at = [], [], {}
    t = beats[0]['at']
    for i, b in enumerate(beats):
        if i > 0:
            t = new_at[-1] + dur[i - 1].max() + gap
            if i in chap_beats:
                card_at[chap_beats[i]] = round(t, 3); shot_t0.append(round(t, 3)); t += CHAPTER_PAUSE; new_at.append(round(t, 3)); continue
        shot_t0.append(round(max(0.0, t - (0.15 if i else 0)), 3)); new_at.append(round(t, 3))   # the cut comes just before the first word
    end = new_at[-1] + dur[-1].max()
    tail = ep.get('tail', 6.0) if long else ep.get('tail', 1.2)
    ep['tail'] = tail; ep['video_seconds'] = round(end + tail + 0.5, 2)
    for i, b in enumerate(beats): b['at'] = new_at[i]
    shots = ep['shots']
    if len(shots) == len(beats):                          # one shot per beat (make_house_steps.py)
        for i, s in enumerate(shots):
            s['t0'] = 0.0 if i == 0 else shot_t0[i]; s['t1'] = shot_t0[i + 1] if i + 1 < len(shots) else ep['video_seconds']
    else:                                                 # other episodes: map every shot boundary through the beat times
        def remap(x):
            k = max([j for j in range(len(old_at)) if old_at[j] <= x] or [0]); nxt = old_at[k + 1] if k + 1 < len(old_at) else old_at[k] + 1
            n_nxt = shot_t0[k + 1] if k + 1 < len(shot_t0) else ep['video_seconds']
            return round(shot_t0[k] + (x - old_at[k]) / max(1e-3, nxt - old_at[k]) * (n_nxt - shot_t0[k]), 3)
        for s in shots: s['t0'], s['t1'] = remap(s['t0']), min(ep['video_seconds'], remap(s['t1']))
        shots[-1]['t1'] = ep['video_seconds']
    for k, c in enumerate(ep.get('chapters', [])):
        c['at'] = 0.0 if k == 0 else card_at.get(k, new_at[c['beat']])
    ep['chapter_pause'] = CHAPTER_PAUSE
    if 'thumb_at' in ep:
        k = max([j for j in range(len(old_at)) if old_at[j] <= ep['thumb_at']] or [0]); ep['thumb_at'] = round(new_at[k] + min(1.5, ep['thumb_at'] - old_at[k]), 2)
    ep['voicefirst'] = True
    json.dump(ep, open(os.path.join(a.out, 'episode.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for li, lang in enumerate(langs): print(f'{lang}: speech {dur[:, li].sum():.1f}s', flush=True)
    print(f'video {ep["video_seconds"]:.1f}s (was {old_at[-1]:.1f}s to the last beat), {len(card_at)} chapter cards', flush=True)


if __name__ == '__main__':
    main()
