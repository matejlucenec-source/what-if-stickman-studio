#!/usr/bin/env python3
"""Next story: first a ready one from bank/, otherwise turn the next topic from topics.json into a ready story JSON with Gemini (free tier).
    python3 writer.py <out_story.json>          -> picks the next unused topic (done.txt)
    python3 writer.py <out_story.json> "topic"   -> writes this topic
The API key is sent in a request header (never in the URL), so it can not leak into logs."""
import json, os, random, re, sys, time, urllib.request
import draw as D

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get('GEMINI_API_KEY', '').strip()
MODELS = [m for m in [os.environ.get('GEMINI_MODEL', ''), 'gemini-flash-latest', 'gemini-2.5-flash', 'gemini-2.0-flash'] if m]

PEOPLE = sorted(D.PEOPLE); ANIMALS = sorted(D.QUAD | D.BIRDS | D.SMALL)
PROPS = ['house', 'fence', 'tree', 'wall', 'well', 'bucket', 'campfire', 'coins', 'cage', 'stake_rope', 'moon', 'sun']
POSES = ['stand', 'walk', 'run', 'sad', 'joy', 'point', 'fall', 'lie', 'sit', 'give', 'think', 'carry']

PROMPT = """You write scripts for "nowMation", a viral YouTube Shorts / Instagram Reels channel of short animated parables
(flat 2D, dark night look, one big word of subtitle at a time). Same video in English (nowMation) and Slovak (Príbehobox).

TOPIC: {topic}

WHAT MAKES IT VIRAL (follow strictly):
- Line 1 is the hook: max 10 words, a strange situation or conflict that makes people stay. No "Once upon a time".
- 9 to 13 scenes, one or two short sentences each. Whole story 110-160 English words (45-60 seconds).
- Real tension, at least one surprising turn, and a clear, simple ending.
- The second to last scene turns the parable into a truth about PEOPLE today (work, money, family, love, envy, patience).
- The ending is a personal question that makes people comment (about their own life), then "Tell me in the comments." / "Napíš to do komentárov."
- Slovak must be natural, spoken, everyday Slovak (not a literal translation), correct diacritics.

VISUALS: every scene is drawn from this library only.
people kinds: {people}
animal kinds: {animals}
props: {props}
poses: {poses}  (fall = falls down during the scene, lie = lying, sit = sitting)
bg: night, dusk, day, indoor, dark
actor fields: kind, x (0.1-0.9 horizontal position), face (1 = looks right, -1 = looks left), pose, optional move (enter_left, enter_right, exit_left, exit_right, appear, fade_out), optional scale (0.6-1.4)
prop fields: kind, x (0-1); fence uses x1, x2; sun/moon may use y (0.1-0.3)
Max 4 actors per scene. Characters who talk should face each other. Keep the same kinds for the same characters in every scene.
"cam": {{"close": "<kind>"}} gives a dramatic close-up of that actor (use it 1-3 times for key lines).
"counter": {{"en": "label", "sk": "label", "value": "3"}} optional big number in the corner (days, coins, years...) when a number matters.
"emph": the 1-2 most important words of the line (copied exactly as written in en and sk, with punctuation) -> shown in red.

POST TEXTS (each language separately):
- title: max 60 characters, curiosity gap, no clickbait lies, no hashtags.
- description: 1-2 sentences + the question to the viewers.
- hashtags: 4-5 hashtags that people really search for this exact theme (specific first, then 1 broad), last one #shorts.

Reply with ONLY this JSON (no markdown):
{{"slug": "short_snake_case", "mood": "sad|wonder|warm|tension|mystery", "thumb_scene": 0,
 "thumb_text": {{"en": "max 6 words", "sk": "max 6 words"}},
 "scenes": [{{"bg": "night", "props": [...], "actors": [...], "cam": {{}}, "counter": null,
   "text": {{"en": "...", "sk": "..."}}, "emph": ["word", "slovo"]}}],
 "ending": {{"en": "question ... Tell me in the comments.", "sk": "otázka ... Napíš to do komentárov."}},
 "post": {{"en": {{"title": "", "description": "", "hashtags": ""}}, "sk": {{"title": "", "description": "", "hashtags": ""}}}}}}

EXAMPLE OF A GOOD RESULT (different topic, same format):
{example}
"""


def gemini(prompt):
    if not KEY: sys.exit('GEMINI_API_KEY missing')
    body = json.dumps({'contents': [{'parts': [{'text': prompt}]}],
                       'generationConfig': {'temperature': 0.9, 'responseMimeType': 'application/json'}}).encode()
    last = ''
    for model in MODELS:
        for attempt in range(3):
            try:
                req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', data=body,
                                             headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
                r = json.load(urllib.request.urlopen(req, timeout=180))
                return ''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts'])
            except urllib.error.HTTPError as e:
                last = f'{model}: HTTP {e.code}'; print(last, flush=True)
                if e.code in (400, 403, 404): break
                time.sleep(20 * (attempt + 1))
            except Exception as e:
                last = f'{model}: {type(e).__name__}'; print(last, flush=True); time.sleep(10)
    sys.exit('Gemini failed: ' + last)


ALIAS = {'shepherd': 'farmer', 'poor_farmer': 'farmer', 'poor_man': 'man', 'grandfather': 'old_man', 'grandmother': 'old_woman',
         'scholar': 'young_man', 'traveler': 'man', 'traveller': 'man', 'villager': 'neighbor', 'master': 'monk', 'wise_man': 'monk'}


def clean(story):
    ok_kinds = set(D.ACTORS)
    for sc in story['scenes']:
        for a in sc.get('actors') or []:
            a['kind'] = ALIAS.get(a.get('kind'), a.get('kind'))
        if isinstance(sc.get('cam'), dict) and sc['cam'].get('close') in ALIAS: sc['cam']['close'] = ALIAS[sc['cam']['close']]
        sc['bg'] = sc.get('bg') if sc.get('bg') in ('night', 'dusk', 'day', 'indoor', 'dark') else 'night'
        acts = []
        for a in (sc.get('actors') or [])[:4]:
            k = str(a.get('kind', 'man'))
            if k not in ok_kinds: k = 'man' if k.endswith(('man', 'er', 'or')) else 'dog'
            a['kind'] = k
            a['x'] = min(0.92, max(0.08, float(a.get('x', 0.5))))
            a['face'] = 1 if float(a.get('face', 1)) >= 0 else -1
            if a.get('pose') not in POSES: a['pose'] = 'stand'
            if a.get('move') not in (None, 'enter_left', 'enter_right', 'exit_left', 'exit_right', 'appear', 'fade_out'): a.pop('move')
            a['scale'] = min(1.4, max(0.6, float(a.get('scale', 1.0))))
            acts.append(a)
        sc['actors'] = acts
        sc['props'] = [p for p in (sc.get('props') or []) if p.get('kind') in PROPS]
        if not isinstance(sc.get('cam'), dict) or (sc['cam'].get('close') and sc['cam']['close'] not in [a['kind'] for a in acts]): sc['cam'] = {}
        c = sc.get('counter')
        if not (isinstance(c, dict) and 'value' in c): sc.pop('counter', None)
        if not sc.get('text', {}).get('en') or not sc['text'].get('sk'): raise ValueError('scene without text')
    story['slug'] = re.sub(r'[^a-z0-9_]', '', story.get('slug', 'story').lower())[:40] or 'story'
    for l in ('en', 'sk'):
        p = story['post'][l]
        tags = re.findall(r'#\w+', p.get('hashtags', ''))
        if '#shorts' not in [t.lower() for t in tags]: tags.append('#shorts')
        p['hashtags'] = ' '.join(tags[:6])
        p['title'] = p['title'].strip()[:90]
    n = len(story['scenes'])
    if not 6 <= n <= 16: raise ValueError(f'{n} scenes')
    story['thumb_scene'] = min(n - 1, max(0, int(story.get('thumb_scene', 0))))
    return story


def next_topic():
    topics = json.load(open(os.path.join(HERE, 'topics.json'), encoding='utf-8'))
    done = done_set()
    left = [t for t in topics if t['id'] not in done]
    if not left: sys.exit('topics.json is used up - add new topics')
    return left[0]


def done_set():
    p = os.path.join(HERE, 'done.txt')
    return set(open(p, encoding='utf-8').read().splitlines()) if os.path.exists(p) else set()


def from_bank(out):
    """Ready, checked stories (written once, e.g. by ChatGPT) come first: bank/*.json (one story or a list), in name order."""
    d = os.path.join(HERE, 'bank'); done = done_set()
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith('.json'): continue
        data = json.load(open(os.path.join(d, f), encoding='utf-8'))
        for story in (data if isinstance(data, list) else [data]):
            sid = 'bank:' + story.get('slug', f[:-5])
            if sid in done: continue
            story = clean(story); story['topic_id'] = sid
            json.dump(story, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('story from bank:', f, story['slug']); return True
    return False


def main():
    out = sys.argv[1]
    if len(sys.argv) == 2 and from_bank(out): return
    if len(sys.argv) > 2: t = {'id': 'manual', 'topic': sys.argv[2]}
    else: t = next_topic()
    topic = t['topic'] + (f" (angle for the ending: {t['angle']})" if t.get('angle') else '')
    example = open(os.path.join(HERE, 'stories', 'maybe_horse.json'), encoding='utf-8').read()
    prompt = PROMPT.format(topic=topic, people=', '.join(PEOPLE), animals=', '.join(ANIMALS), props=', '.join(PROPS), poses=', '.join(POSES), example=example)
    err = ''
    for attempt in range(3):
        raw = gemini(prompt + (f'\n\nYour previous answer was invalid ({err}). Fix it.' if err else ''))
        try:
            raw = raw[raw.index('{'): raw.rindex('}') + 1]
            story = clean(json.loads(raw)); story['topic_id'] = t['id']
            json.dump(story, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('story:', story['slug'], len(story['scenes']), 'scenes'); return
        except Exception as e:
            err = f'{type(e).__name__}: {e}'[:200]; print('invalid:', err, flush=True)
    sys.exit('could not get a valid story: ' + err)


if __name__ == '__main__':
    main()
