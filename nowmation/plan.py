#!/usr/bin/env python3
"""ONE weekly plan for this repo (owner 2026-12-24: fewer videos, better quality; the LONG video first, its Short the day after).
    python3 plan.py due <kind>      -> prints yes / no for today (Zurich)
    python3 plan.py lang <kind>     -> en / sk: the ONE channel that gets today's video (owner 2026-12-24: never the same video in two languages)
    python3 plan.py today           -> prints every kind due today
    python3 plan.py next <channel_kind>  -> days until the next one
Weekdays: 1 = Monday ... 7 = Sunday. Every workflow and the watchdog read this table; change days only here."""
import datetime, sys
from zoneinfo import ZoneInfo

PLAN = {'nori_long': 1, 'nori_short': 2, 'gni_long': 4, 'gni_short': 5,          # Get New Infos + Naučíme sa
        'story_long': (2, 5), 'story_short': (3, 6)}                              # nowMation + Príbehobox


def days(kind): v = PLAN[kind]; return v if isinstance(v, tuple) else (v,)
def today(): return datetime.datetime.now(ZoneInfo('Europe/Zurich')).date()
def lang(kind, day=None):
    """Each pair of channels shares the week: one long + its Short for one channel, the other long + its Short for the other;
    they swap every week, so both get every format."""
    d = day or today(); first = kind.startswith('nori') or (kind.startswith('story') and d.isoweekday() < 5)
    return 'en' if first == (((d.toordinal() - 1) // 7) % 2 == 1) else 'sk'
def due(kind, day=None): return (day or today()).isoweekday() in days(kind)


if __name__ == '__main__':
    if sys.argv[1] == 'due': print('yes' if due(sys.argv[2]) else 'no')
    elif sys.argv[1] == 'lang': print(lang(sys.argv[2]))
    elif sys.argv[1] == 'today': print(' '.join(k for k in PLAN if due(k)))
    elif sys.argv[1] == 'next': print(next(n for n in range(8) if due(sys.argv[2], today() + datetime.timedelta(n))))
