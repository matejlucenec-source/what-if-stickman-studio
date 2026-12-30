#!/usr/bin/env python3
"""They Sealed the Door, episode 'plane': 200 people in a parked airliner at the gate, Las Vegas in July, the air conditioning dead,
the doors shut for three hours (the US rule: passengers must be offered to get off after 3 hours on the tarmac, DOT 14 CFR 259.4).
python3 sealed/sim_plane.py -> sealed/episodes/plane_sim.json.  Nothing in the video is written by hand: every number comes from here.

Physics, minute by minute (one well-mixed cabin):
- outside 45.5 C (114 F, Las Vegas 17 July 2023, Delta 555), outside air very dry (4 g water per m3)
- cabin air 300 m3 (ASSUMPTION, a long narrow-body), seats/panels/air together store 3,400 kJ per degree (ASSUMPTION)
- the hot fuselage leaks heat inwards: 0.55 kW per degree between a 58 C skin and the cabin (ASSUMPTION)
- sun through the open window shades: 3.0 kW; shades down let through 30 % (ASSUMPTION; the National Academies 2026 report says
  closing shades "can significantly reduce the heat load")
- outflow valve and door seals exchange 6 cabin volumes per hour with the outside air (ASSUMPTION)
- every person makes 100 W (National Academies: 80-100 W per seated passenger). A body gives heat to the air at 8 W per degree
  between 34 C skin and the air; the rest must leave as sweat. Sweat can only evaporate at 90 W per kPa of vapour pressure
  difference between wet skin (5.3 kPa) and the air. What cannot leave is stored: 245 kJ per degree of body heat (70 kg).
- a person faints when the body is 1.5-2.5 C above normal (heat exhaustion; threshold differs per person, ASSUMPTION).
Fainted people keep breathing and sweating; nobody dies in this model. The door opens at minute 180."""
import json, math, os, random
N, V, C_CAB, UA, T_SKIN, SOLAR, SHADE, ACH, T_OUT, W_OUT = 200, 300.0, 3400.0, 0.55, 58.0, 3.0, 0.30, 6.0, 45.5, 4.0
END = 180


def psat(T): return 0.6108 * math.exp(17.27 * T / (T + 237.3))          # kPa
def wsat(T): return psat(T) * 1000 / (0.4615 * (T + 273.15))                # g/m3 at saturation


def run(seed=5, shades_at=None, ac=False):
    R = random.Random(seed); P = [dict(tol=R.gauss(2.0, .3), k=min(1.25, max(.8, R.gauss(1, .1))), core=0.0, down=None) for _ in range(N)]
    T, W, log = 24.0, 6.6, []                    # cabin starts at 24 C, 30 % humidity
    for m in range(END + 1):
        pa = W * 0.4615 * (T + 273.15) / 1000; sens = 0.0; evap = 0.0; stored = 0.0
        for p in P:
            q = 100 * p['k']; s = 8 * p['k'] * (34 - T); need = q - s; emax = max(0, 90 * p['k'] * (5.3 - pa)); e = min(max(need, 0), emax)
            p['core'] = max(0, p['core'] + (need - e) * 60 / 245000 - (0.004 if need <= e else 0)); sens += s; evap += e; stored += need - e
            if p['down'] is None and p['core'] > p['tol']: p['down'] = m
        sun = SOLAR * (SHADE if shades_at is not None and m >= shades_at else 1)
        vent = ACH * V * 1.2 * (T_OUT - T) / 3600                                  # kW
        gain = sens / 1000 + sun + UA * (T_SKIN - T) + vent - (12 if ac else 0)
        log.append(dict(m=m, T=round(T, 2), rh=round(min(100, 100 * W / wsat(T)), 1), awake=sum(p['down'] is None for p in P),
                        people_kw=round(sens / 1000, 2), sun_kw=round(sun, 2), skin_kw=round(UA * (T_SKIN - T), 2), sweat_kg_h=round(evap / 2430 * 3.6, 1)))
        T += gain * 60 / C_CAB
        W += (evap / 2430 + N * 0.011) * 60 / V - ACH / 3600 * 60 * (W - W_OUT)  # sweat + breath (about 40 g/h each)
        W = min(W, wsat(T))
    return P, log


def wet_bulb(T, rh):   # Stull 2011
    return T * math.atan(.151977 * (rh + 8.313659) ** .5) + math.atan(T + rh) - math.atan(rh - 1.676331) + .00391838 * rh ** 1.5 * math.atan(.023101 * rh) - 4.686035


if __name__ == '__main__':
    P0, L0 = run()                                                   # shades open all the time
    first = min(p['down'] for p in P0 if p['down'] is not None)
    SH = first + 6                                                    # YOU close the shades a few minutes after the first one goes down
    P, L = run(shades_at=SH)
    for x in L[::15]: print(x, 'wet bulb', round(wet_bulb(x['T'], x['rh']), 1))
    you = min(range(N), key=lambda i: -(P[i]['tol']))                 # the toughest one is YOU, so YOU stay awake to the end
    a0, a1 = L0[-1]['awake'], L[-1]['awake']
    print('first down minute', first, '| shades down at', SH, '| awake at 180: shades', a1, 'open', a0, '| T40', L[40]['T'], 'T180', L[-1]['T'])
    print('sweat in the air per hour at 60 min', L[60]['sweat_kg_h'], 'kg | people heat', L[40]['people_kw'], 'kW at minute 40')
    json.dump(dict(down=[p['down'] if p['down'] is not None else 999 for p in P], log=L, log_open=L0, you=you, first=first, shades=SH,
                   awake_end=a1, awake_open=a0), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'episodes', 'plane_sim.json'), 'w'))
