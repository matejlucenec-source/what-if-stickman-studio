"""SHORT 1 (shock) for 'This Bird Pays Protection Money': the magpie throws the cuckoo egg out, and the experiment. 9:16, EN. Facts: see magpie.py."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nature import *
from magpie_lib import *
META = dict(slug='magpie_mafia_s1', only='en', mood='tension', hot={'magpie': '#ffd23c', 'egg': '#ffd23c', 'everything': '#ff5a4f', 'cuckoo': '#ffd23c', 'starve': '#ff5a4f', 'sixteen': '#ff5a4f', 'three': '#7ddb5a', 'half': '#ffd23c', 'mafia': '#ffd23c', 'suspect': '#ff5a4f'},
    post=dict(en=dict(title="She Threw the Cuckoo's Egg Out. Then This Happened", description="A magpie throws a great spotted cuckoo's egg out of her nest. In southern Spain, scientists tested what happens next, and more than half of those nests were destroyed. The full story is in the long video 'This Bird Pays Protection Money'.\n\nSoler et al., Evolution 1995. The single nest is a dramatisation; the 'mafia hypothesis' is still debated.", hashtags='#nature #birds #cuckoo #magpie #shorts', question='Would you have thrown the egg out?')))
SCENES = [dict(say="This magpie just threw a cuckoo's egg out of her nest. That could cost her everything."),
          dict(say="In southern Spain, great spotted cuckoos lay their eggs in magpie nests."),
          dict(say="The cuckoo chick hatches first, and most magpie chicks starve."),
          dict(say="So throwing the egg out sounds smart. Scientists tested it."),
          dict(say="In twenty-nine nests, they took the cuckoo egg out. In twenty-eight, they left it in."),
          dict(say="With the egg left in, three nests were destroyed."),
          dict(say="With the egg taken out, sixteen. More than half.", hold=.3),
          dict(say="And the main suspect was the cuckoo."),
          dict(say="Scientists call it the mafia hypothesis. Why it's still debated is in the long video.", hold=.3)]
SOUNDS = [('whoosh', 0, 'threw'), ('hit', 0, 'everything'), ('whoosh', 1, 'great'), ('pop', 2, 'hatches'), ('whoosh', 3, 'scientists'), ('pop', 5, 'three'), ('hit', 6, 'sixteen'), ('whoosh', 7, 'cuckoo'), ('hit', 8, 'mafia')]
BX, BY = 40, -150
Q = {}


def prepare(S, n):
    a, en = S.at, S.end; Q['a'], Q['en'] = a, en
    K = [(0, 16, -62, 3.2), (a(0, 'out', -.2), 16, -62, 3.0), (a(0, 'out', .8), 28, -40, 1.6), (a(0, 'everything'), 12, -60, 1.9), (a(1, 'great'), -30, -60, 1.25), (en(1), 6, -62, 2.4), (a(2, 'hatches'), 3, -62, 3.4), (en(2), 3, -62, 3.2),
         (a(3, 'scientists'), BX, BY + 10, 1.25), (en(6), BX, BY + 10, 1.25), (a(7, 'suspect'), -66, -60, 2.6), (a(8, 'mafia'), -62, -66, 2.1), (a(8, 'long'), 16, -62, 2.9), (en(8) + 1, 16, -62, 3.2)]
    Q['cam'] = camtrack(K, n)


def take(c, S, t, k):
    a, en = Q['a'], Q['en']; cam = tuple(float(q[min(k, len(q) - 1)]) for q in Q['cam']); c.save(); box = begin(c, S.W, S.H, cam)
    th = a(0, 'threw', .1); st = dict(eggs=5, cegg=False)
    st['mag'] = (*PERCH, -1, 'stand', dict(hold='egg' if t < th or t >= a(8, 'long') else None, peck=pulse(t, th - .1, .1, .05, .3) * -.8, look=.2 * math.sin(t)))
    if t < a(1): st['thrown'] = th
    c1, c2 = a(1, 'great', -.3), a(1, 'magpie')
    if a(1) <= t < en(2):
        st['mag'] = None if t < en(1) else (*PERCH, -1, 'stand', dict(peck=pulse(t, a(2, 'starve'), .3, .4, .3)))
        if t < c2: x, y = fly(t, c1, c2, CPERCH, (10, -61), 4); st['cu'] = (x, y, 1, 'fly', dict(flap=t * 3.8, crest=1))
        elif t < en(1): st['sit_c'] = True
        else: st['cuck'] = L(.8, 1.4, seg(t, a(2, 'hatches'), en(2))); st['mch'] = 1 - seg(t, en(2) - .5, en(2) + .3); st['mdroop'] = seg(t, a(2, 'starve'), a(2, 'starve', 1)); st['eggs'] = 0
        if t >= en(1) and t < a(2, 'hatches'): st['cegg'] = True; st['mch'] = 0; st['cuck'] = 0; st['eggs'] = 5
    if a(7) <= t: st['cu'] = (*CPERCH, 1, 'stand', dict(crest=1, mean=1))
    if a(8, 'long') <= t: st['cu'] = None
    draw_set(c, S, t, box, st)
    if a(1) <= t < a(1, 'great', 1.5): tag(c, -30, -84, -30, -76, 'Guadix, southern Spain', pulse(t, a(1, 'southern'), .3, 1.4, .3), s=1.3)
    if a(3) - .5 < t < a(7) + .5:
        board(c, t, BX, BY, dict(on=a(3, 'tested', -.4), out=a(4, 'twenty'), took=a(4, 'took'), left=a(4, 'twenty-eight'), three=a(5, 'three'), sixteen=a(6, 'sixteen')), 1 - seg(t, a(7), a(7) + .5))
        big(c, BX - 19, BY - 15, 'MORE THAN HALF', seg(t, a(6, 'half'), a(6, 'half', .3)) * (1 - seg(t, a(7), a(7) + .4)), '#ffd23c', .55)
        tag(c, BX, BY - 26, BX, BY - 18, 'University of Granada', pulse(t, a(3, 'scientists'), .3, 1.5, .3), s=1.3)
    big(c, -62, -84, 'MAFIA', seg(t, a(8, 'mafia'), a(8, 'mafia', .3)) * (1 - seg(t, a(8, 'long', -.5), a(8, 'long'))), '#ffd23c', 1.5)
    flash(c, box, .35 * pulse(t, a(0, 'everything'), .05, .15, .3), (.8, .1, .05))
    c.restore()


THUMB_FILE = 'magpie_mafia_s1_thumb.jpg'
