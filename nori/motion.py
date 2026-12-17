"""Motion library for render.py (video maker v2, 2026-12-06). Our own code; ideas from Revideo timingFunctions/spring (MIT),
Manim rate_functions (MIT), editly easings (MIT) and the motion numbers in claude-video-2 references/motion-craft.md (MIT).
Rules (VIDEO_MAKER.md): landings ease-out, exits ease-in and shorter, overshoot <= ~4 % except pops, never linear on things the
eye follows, the picture lands 0.1-0.2 s before its word."""
import math


def clamp(u, a=0.0, b=1.0): return max(a, min(b, u))
def linear(u): return clamp(u)
def cubic_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def cubic_in(u): u = clamp(u); return u ** 3
def cubic_inout(u): u = clamp(u); return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
def expo_out(u): u = clamp(u); return 1.0 if u >= 1 else 1 - 2 ** (-10 * u)
def expo_inout(u):
    u = clamp(u)
    if u in (0.0, 1.0): return u
    return 2 ** (20 * u - 10) / 2 if u < 0.5 else (2 - 2 ** (-20 * u + 10)) / 2
def back_out(u, s=1.2):   # s 1.2 ~ 4 % overshoot (motion-craft rule), 1.7 for playful pops
    u = clamp(u) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
def sine_inout(u): u = clamp(u); return -(math.cos(math.pi * u) - 1) / 2


def spring(t, stiffness=170.0, damping=14.0, mass=1.0):
    """damped spring from 0 to 1 (t in seconds since start); a light settle like Remotion/Revideo spring()"""
    if t <= 0: return 0.0
    w0 = math.sqrt(stiffness / mass); z = damping / (2 * math.sqrt(stiffness * mass))
    if z < 1:
        wd = w0 * math.sqrt(1 - z * z)
        return 1 - math.exp(-z * w0 * t) * (math.cos(wd * t) + z * w0 / wd * math.sin(wd * t))
    return 1 - math.exp(-w0 * t) * (1 + w0 * t)


EASES = {'linear': linear, 'cubic_out': cubic_out, 'cubic_in': cubic_in, 'cubic_inout': cubic_inout, 'expo_out': expo_out,
         'expo_inout': expo_inout, 'back_out': back_out, 'sine_inout': sine_inout}


def kf_value(kf, t, ease='cubic_inout', default=0.0):
    """kf = [(time, value), ...] sorted; value between keys follows the easing"""
    if not kf: return default
    f = EASES.get(ease, cubic_inout) if isinstance(ease, str) else ease
    v = kf[0][1]
    for (ta, va), (tb, vb) in zip(kf, kf[1:]):
        if ta <= t < tb: return va + (vb - va) * f((t - ta) / max(0.01, tb - ta))
        if t >= tb: v = vb
    return v


def punch(t, at, amount=0.12, rise=0.18, hold=0.9, fall=0.5):
    """word-anchored punch-in: quick ease-out push to 1+amount in `rise` s, holds, then eases back"""
    d = t - at
    if d < 0 or d > rise + hold + fall: return 0.0
    if d < rise: return amount * expo_out(d / rise)
    if d < rise + hold: return amount
    return amount * (1 - cubic_inout((d - rise - hold) / fall))


def shake(t, at, amp=1.0, dur=0.35, freq=38.0):
    """decaying shake (for the turn / an impact); returns (dx, dy, rot) multipliers"""
    d = t - at
    if d < 0 or d > dur: return 0.0, 0.0, 0.0
    k = math.exp(-d * 9) * amp
    return math.sin(d * freq) * k, math.cos(d * freq * 0.9) * k, math.sin(d * freq * 0.7) * k


def drift(t, seed=0.0):
    """slow camera breathing that never stops (sine, 6-12 s periods)"""
    return (math.sin(t * 2 * math.pi / 9.0 + seed) * 0.5 + math.sin(t * 2 * math.pi / 6.5 + seed * 1.7) * 0.5,
            math.cos(t * 2 * math.pi / 11.0 + seed) * 0.5, math.sin(t * 2 * math.pi / 12.0 + seed * 0.3))
