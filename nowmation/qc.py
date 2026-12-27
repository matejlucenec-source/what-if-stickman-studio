#!/usr/bin/env python3
"""The gate (owner 2026-12-24: "dlhé video musí byť topka, nastav prísne pravidlá"). Rules: PRAVIDLA_DLHE.md
    python3 qc.py collage/million.json        exit 1 + the list of problems when the item may not be made
Extra keys a LONG item must have: "kind":"long","only","title5":[5 titles],"promise","better_than","turns":[scene numbers],"choice":scene,
"payoff":scene,"objection":scene,"sources":[urls],"thumb":{scene},"shorts":[3 slugs],"review":[{"who","hook","twist","tension","truth","weakest"} x3]
A SHORT: "kind":"short","pair","angle":"shock|choice|number","only"."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BAD = r"(what if|imagine|welcome|hey guys|in this video|today we|let's dive|did you know|predstav si|čo keby|vitaj|dnes si pov|v tomto videu|vedeli ste|vedel si)"
FILL = r"\b(basically|essentially|in conclusion|as we can see|it is important to note|interestingly|mind-blowing|game.changer|unleash|v podstate|je dôležité poznamenať|na záver|zaujímavosťou je)\b"
W = lambda s: len(re.findall(r"[\w'’]+", s))


def check(p):
    it = json.load(open(p, encoding='utf-8')); S = it.get('scenes', []); bad = []; no = bad.append; lang = it.get('only'); says = [s.get('say', '') for s in S]; n = [W(s) for s in says]; tot = sum(n); long_ = it.get('kind') == 'long'
    if lang not in ('en', 'sk'): no('chýba "only"')
    if it.get('kind') not in ('long', 'short'): no('chýba "kind"')
    post = it.get('post', {}).get(lang, {}); title = post.get('title', '')
    if not 15 <= len(title) <= 60: no(f'názov má {len(title)} znakov (15–60)')
    for k in ('description', 'hashtags', 'question'):
        if not post.get(k): no(f'chýba post.{k}')
    if says and re.match(r'\W*' + BAD, says[0], re.I): no('zakázaný začiatok: ' + says[0][:50])
    for i, s in enumerate(says):
        if re.search(FILL, s, re.I): no(f'výplňová fráza v scéne {i}: {s[:60]}')
        for q in re.split(r'(?<=[.!?…])\s+', s):
            if W(q) > 24: no(f'veta má {W(q)} slov (najviac 24), scéna {i}')
    sent = [W(q) for s in says for q in re.split(r'(?<=[.!?…])\s+', s) if q.strip()]
    if sent and sum(sent) / len(sent) > 12: no(f'priemerná veta má {sum(sent) / len(sent):.1f} slova (najviac 12)')
    use = {}
    for i, s in enumerate(S):
        ev = len(s.get('items', [])) + len(s.get('labels', [])) + len(s.get('marks', [])) + sum(1 + ('arm_at' in q) for q in s.get('puppets', [])) + bool(s.get('red')) + len(s.get('big', [])) + 1
        if not it.get('story') and n[i] / 2.8 / max(1, ev) > 3: no(f'scéna {i}: {n[i] / 2.8:.0f} s a len {ev} zmeny obrazu')
        if not it.get('story') and not (s.get('items') or s.get('puppets') or s.get('red') or s.get('quake') or s.get('labels')): no(f'scéna {i} je prázdna')
        for f in {q.get('img') for q in s.get('items', [])}: use[f] = use.get(f, 0) + 1
    if not long_:
        lim = {'en': 100, 'sk': 95, 'de': 95}.get(lang, 100)          # owner 2026-12-27: Shorts over ~45 s flop (week/gate.py)
        if not 40 <= tot <= lim: no(f'Short má {tot} slov (40–{lim})')
        if not it.get('pair') and not it.get('trend'): no('Short nemá "pair" (svoje dlhé video)')
        if it.get('angle') not in ('shock', 'choice', 'number'): no('chýba "angle"')
        return bad
    for f, k in use.items():
        if k > 4: no(f'obrázok {f} je v {k} scénach (najviac 4)')
    lo_ = 640 if lang == 'sk' else 480 if it.get('story') else 850      # nature films breathe: the picture tells a part of the story
    # Slovak words are longer: 640 = about 5 minutes
    if not lo_ <= tot <= 1500: no(f'scenár má {tot} slov ({lo_}–1500)')
    if n and W(re.split(r'(?<=[.!?…])\s+', says[0])[0]) > 14: no('prvá veta je dlhšia ako 14 slov')
    cum = [sum(n[:i]) for i in range(len(n) + 1)]; pos = lambda i: cum[min(max(0, int(i)), len(n))]; T = sorted(it.get('turns', []))
    if len(T) < 7: no(f'len {len(T)} otočiek (aspoň 7)')
    else:
        if pos(T[0]) > 60: no('prvá otočka je neskôr než po 20 sekundách')
        for a, b in zip(T, T[1:]):
            if pos(b) - pos(a) > 150: no(f'medzi otočkami v scénach {a} a {b} je {pos(b) - pos(a)} slov (najviac 150)')
    if 'payoff' not in it or not .70 <= pos(it['payoff']) / max(1, tot) <= .92: no('odmena ("payoff") nie je medzi 70 a 92 % videa')
    if 'choice' not in it or not .3 <= pos(it['choice']) / max(1, tot) <= .8: no('chýba voľba pre diváka uprostred ("choice")')
    if 'objection' not in it: no('chýba námietka diváka ("objection")')
    if '?' not in ' '.join(says[-2:]): no('video nekončí otázkou')
    tf = os.path.join(os.path.dirname(os.path.abspath(p)), it.get('thumb_file') or '-')
    if os.path.exists(tf):                                   # owner 2026-12-25: no words under YouTube's length badge, one clear strong subject
        sys.path.insert(0, os.path.join(HERE, '..', 'week')); import thumbguard
        for x in thumbguard.faults(tf): no('náhľadovka: ' + x)
    for k in ('promise', 'better_than', 'thumb'):
        if not it.get(k): no(f'chýba "{k}"')
    if len(it.get('title5', [])) < 5: no('chýba 5 návrhov názvu ("title5")')
    if len(set(it.get('sources', []))) < 4: no('menej než 4 zdroje')
    R = it.get('review', [])
    if not any(x.get('who') == 'fakty' for x in R): no('chýba nezávislý posudok s kontrolou faktov ("review", "who": "fakty")')
    for r in R:
        for k in ('hook', 'twist', 'tension', 'truth'):
            if float(r.get(k, 0)) < (8 if k == 'truth' and r.get('who') == 'fakty' else 7): no(f"posudok {r.get('who')}: {k} = {r.get(k)} (treba 7, pravda od overovateľa faktov 8); najslabšie: {r.get('weakest', '')[:80]}")
    d = os.path.dirname(p)
    for s in it.get('shorts', []):
        q = os.path.join(d, s + '.json')
        if not os.path.exists(q): no(f'chýba Short {s}'); continue
        j = json.load(open(q, encoding='utf-8'))
        if j.get('pair') != it.get('slug'): no(f'Short {s} nepatrí k tomuto videu')
        bad += [f'{s}: {x}' for x in check(q)]
    if len(it.get('shorts', [])) != 3 and not it.get('story'): no('dlhé video musí mať presne 3 Shorty ("shorts")')
    return bad


if __name__ == '__main__':
    b = check(sys.argv[1]); print('\n'.join('✗ ' + x for x in b) or 'QC OK'); sys.exit(1 if b else 0)
