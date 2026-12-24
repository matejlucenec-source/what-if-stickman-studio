#!/usr/bin/env python3
"""What do the new engines make today?  python3 studio_pick.py [YYYY-MM-DD]  -> "engine file fmt kind lang" or nothing
Get New Infos = collage (EN), Príbehobox = shadow (SK). A LONG only when qc.py passes it; a SHORT only when its long video was already sent
(owner 2026-12-24: "dlhé sa vždy spraví ako prvé, Shorty naň musia nadväzovať"). Sent items: studio_done.txt"""
import datetime, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plan, qc
CH = {'collage': ('gni', 'en'), 'shadow': ('story', 'sk')}


def done(): p = os.path.join(HERE, 'studio_done.txt'); return [l.split()[1] for l in open(p) if len(l.split()) > 1] if os.path.exists(p) else []


def main():
    day = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else plan.today(); dn = done(); p = os.path.join(HERE, 'studio_done.txt')
    today = {l.split()[2] for l in open(p) if l.startswith(str(day))} if os.path.exists(p) else set()
    for eng, (br, lang) in CH.items():
        for kind in ('long', 'short'):
            if not plan.due(f'{br}_{kind}', day) or plan.lang(f'{br}_{kind}', day) != lang or f'{eng}-{kind}' in today: continue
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
