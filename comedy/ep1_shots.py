"""Shot frame ranges of PANZERTAPE PAPA ep1 from the shared timeline (used by ep1.py and the assembly)."""
FPS = 24


def shots(TL):
    LN = TL['lines']
    F = lambda t: int(round(t * FPS)) + 1
    T = lambda k: LN[k]['t']; E = lambda k: LN[k]['t'] + LN[k]['dur']
    cuts = [0, T(1) - 0.05, T(2) - 0.35, T(4) - 0.7, T(5) - 0.35, T(7) - 0.35, T(9) - 0.15, T(10) - 3.0, T(11) - 0.25, E(13) + 0.25, TL['end']]
    return {k + 1: (F(cuts[k]), F(cuts[k + 1]) - 1) for k in range(10)}
