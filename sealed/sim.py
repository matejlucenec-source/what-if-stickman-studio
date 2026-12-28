#!/usr/bin/env python3
"""They Sealed the Door: the simulation behind a video. python3 sealed/sim.py -> sealed/episodes/supermarket_sim.json
100 people in an AIRTIGHT supermarket (30 x 20 x 5 m). Nothing is scripted: the numbers below decide on which day each person goes down.
Sources of the constants: a resting/slightly active adult breathes out about 18 l CO2 per hour and uses about 21 l O2; NIOSH calls 4 % CO2
immediately dangerous; about 5 % = headache and gasping, 7-10 % = unconscious within minutes to an hour. A supermarket this size holds roughly 20 t of
food (ASSUMPTION, about 1,500 kcal per kg)."""
import json, os, random
N, VOL = 100, 30 * 20 * 5 * 0.9          # m3, 10 % is taken by shelves and goods
CO2, O2 = 0.018, 0.021                    # m3 per person and hour (asleep: x 0.7)
FOOD = 20000 * 1500                       # kcal
def run(seed=7, vent=0.0):
    R = random.Random(seed); P = [dict(tol=R.gauss(8.0, 0.9), size=min(1.35, max(0.7, R.gauss(1, 0.13))), down=None) for _ in range(N)]
    co2, o2, days = 0.04, 20.9, []
    for h in range(100 * 24):
        sleep = h % 24 < 8
        for i, p in enumerate(P):
            m = p['size'] * (0.7 if sleep or p['down'] is not None else 1.0)       # who lies unconscious still breathes
            co2 += CO2 * m / VOL * 100; o2 -= O2 * m / VOL * 100
        co2 -= vent * (co2 - 0.04)
        for p in P:
            if p['down'] is None and (co2 > p['tol'] or o2 < 10): p['down'] = round(h / 24, 2)
        if h % 24 == 23: days.append(dict(day=h // 24 + 1, co2=round(co2, 2), o2=round(o2, 1), up=sum(p['down'] is None for p in P)))
        if all(p['down'] is not None for p in P) and h % 24 == 23: break
    return P, days
if __name__ == '__main__':
    P, days = run(); [print(d) for d in days]; print('first', min(p['down'] for p in P), 'last', max(p['down'] for p in P), '| food for', round(FOOD / N / 2000), 'days')
    ends = [max(p['down'] for p in run(s)[0]) for s in range(200)]; print('200 runs: last one down on day', min(ends), '-', max(ends))
    json.dump(dict(down=[p['down'] for p in P], days=days), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'episodes', 'supermarket_sim.json'), 'w'))
