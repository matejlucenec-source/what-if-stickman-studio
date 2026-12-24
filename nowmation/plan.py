#!/usr/bin/env python3
"""ONE weekly plan for this repo (owner 2026-12-24: fewer videos, better quality; the LONG video first, its Short the day after).
    python3 plan.py due <kind>      -> prints yes / no for today (Zurich)
    python3 plan.py lang <kind>     -> en / sk: the ONE channel that gets today's video (owner 2026-12-24: never the same video in two languages)
    python3 plan.py today           -> prints every kind due today
    python3 plan.py next <channel_kind>  -> days until the next one
Weekdays: 1 = Monday ... 7 = Sunday. Every workflow and the watchdog read this table; change days only here."""
import datetime, sys
from zoneinfo import ZoneInfo

# owner 2026-12-24: every channel its own engine and its own videos; a week = 1 LONG + 3 SHORTS about that long video
PLAN = {'nori_long': 1, 'nori_short': (2, 3, 4),                 # Naučíme sa (SK): Nori, only here
        'gni_long': 4, 'gni_short': (5, 6, 7),                   # Get New Infos (EN): paper collage
        'story_long': (2, 5), 'story_short': (3, 4, 5, 6, 7, 1)}  # Tue long + Wed-Fri: nowMation (EN); Fri long + Sat-Mon: Príbehobox (SK)


def days(kind): v = PLAN[kind]; return v if isinstance(v, tuple) else (v,)
def today(): return datetime.datetime.now(ZoneInfo('Europe/Zurich')).date()
def lang(kind, day=None):
    """the one channel (language) this kind belongs to on that day"""
    d = (day or today()).isoweekday()
    if kind.startswith('nori'): return 'sk'
    if kind.startswith('gni'): return 'en'
    if kind == 'story_long': return 'en' if d < 5 else 'sk'
    return 'en' if d in (3, 4, 5) else 'sk'
def due(kind, day=None): return (day or today()).isoweekday() in days(kind)


if __name__ == '__main__':
    if sys.argv[1] == 'due': print('yes' if due(sys.argv[2]) else 'no')
    elif sys.argv[1] == 'lang': print(lang(sys.argv[2]))
    elif sys.argv[1] == 'today': print(' '.join(k for k in PLAN if due(k)))
    elif sys.argv[1] == 'next': print(next(n for n in range(8) if due(sys.argv[2], today() + datetime.timedelta(n))))
