#!/usr/bin/env python3
"""Supermarket, story version: the same air sums as sim.py plus three events. python3 sealed/sim2.py -> episodes/supermarket2_sim.json
party: evening of day 1, 4 hours, everybody breathes 3.5 x as much (dancing); candle: goes out below about 16 % oxygen;
hatch: YOU open it at HATCH (day). One opening lets in about 360 m3 fresh air per hour (ASSUMPTION). Who lay unconscious longer than 24 h does not get up again (ASSUMPTION)."""
import json, os, random
from sim import N, VOL, CO2, O2
HATCH, ADM = 6.0, 360 / VOL
def run(seed=7, party=True, hatch=HATCH):
    R = random.Random(seed); P = [dict(tol=R.gauss(8.0, .9), size=min(1.35, max(.7, R.gauss(1, .13))), down=None, up=None, dead=False) for _ in range(N)]
    you = max(range(N), key=lambda i: -abs(P[i]['tol'] - 9.1)); c, o, log, candle = .04, 20.9, [], None
    for h in range(9 * 24):
        d = h / 24; sl = (h + 8) % 24 >= 23 or (h + 8) % 24 < 7      # door closes at 8:00
        for p in P:
            if p['dead']: continue
            m = p['size'] * (.7 if sl or (p['down'] is not None and p['up'] is None) else 1) * (3.5 if party and 9 <= h < 13 else 1); c += CO2 * m / VOL * 100; o -= O2 * m / VOL * 100
        if hatch and d >= hatch: c -= ADM * (c - .04); o += ADM * (20.9 - o)
        if candle is None and o < 16: candle = d
        for p in P:
            if p['down'] is None and (c > p['tol'] or o < 10): p['down'] = round(d + p['size'] % .04, 3)
            if p['down'] is not None and p['up'] is None and not p['dead']:
                if d - p['down'] > 1: p['dead'] = True
                elif hatch and d > hatch and c < 4: p['up'] = round(d + (p['tol'] * 7 % 1) * .15, 3)
        log.append((round(d, 3), round(c, 3), round(o, 2), sum(p['down'] is None or p['up'] is not None for p in P)))
    return P, log, candle, you
if __name__ == '__main__':
    P, log, candle, you = run(); A = run(party=False, hatch=None)[0]; B = run(hatch=None)[0]; f = lambda Q: max(p['down'] for p in Q)
    print('candle out day', candle, '| first down', min(p['down'] for p in P if p['down']), '| you', you, P[you]); [print(x) for x in log[::12]]
    print('at the hatch standing', [x for x in log if x[0] >= HATCH][0], '| dead', sum(p['dead'] for p in P), '| alive', sum(not p['dead'] for p in P), '| no party: last down', f(A), 'party:', f(B), 'cost h', round((f(A) - f(B)) * 24, 1))
    for hh in (0.5, 3, 4, 5, 5.5, 6, 6.5): print('hatch', hh, 'alive', sum(not p['dead'] for p in run(hatch=hh)[0]))
    json.dump(dict(down=[p['down'] or 99 for p in P], up=[p['up'] or 99 for p in P], dead=[p['dead'] for p in P], log=log, you=you, candle=candle), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'episodes', 'supermarket2_sim.json'), 'w'))
