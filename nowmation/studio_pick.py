#!/usr/bin/env python3
"""What do the new engines make today?  python3 studio_pick.py [YYYY-MM-DD]  -> "engine file fmt kind lang" or nothing
Get New Infos = collage (EN), Príbehobox = shadow (SK). A LONG only when qc.py passes it; a SHORT only when its long video was already sent
(owner 2026-12-24: "dlhé sa vždy spraví ako prvé, Shorty naň musia nadväzovať"). Sent items: studio_done.txt"""
import datetime, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plan, qc
CH = {'collage': ('gni', 'en'), 'shadow': ('story', 'sk'), 'nature': ('story', 'en')}


def done(): p = os.path.join(HERE, 'studio_done.txt'); return [l.split()[1] for l in open(p) if len(l.split()) > 1] if os.path.exists(p) else []


def main():
    """No weekdays: a long goes out as soon as it is ready and the last one is at least 6 days old; every other day one of its Shorts."""
    day = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else plan.today(); dn = done(); p = os.path.join(HERE, 'studio_done.txt')
    log = [l.split() for l in open(p) if len(l.split()) > 2] if os.path.exists(p) else []
    for eng, (br, lang) in CH.items():
        if any(l[0] == str(day) and l[2].startswith(eng) for l in log): continue
        last = max((l[0] for l in log if l[2] == f'{eng}-long'), default=None); age = (day - datetime.date.fromisoformat(last)).days if last else 99
        for kind in (('long', 'short') if age >= 6 else ('short',)):
            its = []
            for f in sorted(glob.glob(os.path.join(HERE, eng, '*.json'))):
                try: d = json.load(open(f, encoding='utf-8'))
                except Exception: continue
                if isinstance(d, dict) and d.get('kind') == kind and d.get('slug') not in dn and d.get('date', '0') <= str(day): its.append((d.get('date', '0'), f, d))
            if kind == 'short': its = [x for x in its if x[2].get('pair') in dn]; its.sort(key=lambda x: (-dn.index(x[2]['pair']), ('shock', 'choice', 'number').index(x[2].get('angle', 'number'))))
            else: its.sort(key=lambda x: x[0])
            for _, f, d in its:
                bad = qc.check(f)
                if bad: print(f"QC {d['slug']}: " + '; '.join(bad[:4]), file=sys.stderr); continue
                print(eng, os.path.relpath(f, HERE), '16x9' if kind == 'long' else '9x16', kind, lang, d['slug']); return


if __name__ == '__main__': main()
