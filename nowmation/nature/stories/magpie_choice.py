"""SHORT 2 (choice) for 'This Bird Pays Protection Money': a stranger's egg in your nest, throw it out or keep it? 9:16, EN. Facts: see magpie.py."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nature import *
from magpie_lib import *
META = dict(slug='magpie_choice', only='en', mood='tension', hot={'egg': '#ffd23c', 'throw': '#ff5a4f', 'keep': '#7ddb5a', 'cuckoo': '#ffd23c', 'fewer': '#ff5a4f', 'wrecking': '#ff5a4f', 'comments': '#ffd23c', 'every': '#7ddb5a'},
    post=dict(en=dict(title="A Stranger's Egg in Your Nest: Keep It or Throw It?", description="A magpie finds a great spotted cuckoo's egg in her nest. Keeping it costs her own chicks. Throwing it out looks smart, until something starts wrecking those nests. What scientists in Spain found is in the long video 'This Bird Pays Protection Money'.\n\nThe single nest is a dramatisation.", hashtags='#nature #birds #cuckoo #magpie #shorts', question='Keep it, or throw it?')))
SCENES = [dict(say="A stranger's egg in your nest. Would you throw it out?"),
          dict(say="This magpie has one. It belongs to a great spotted cuckoo."),
          dict(say="Keep it, and the cuckoo chick hatches first. It takes most of the food."),
          dict(say="On average, fewer than one of her own chicks survives."),
          dict(say="Throw it out, and her own chicks get every bite. Easy choice, right?"),
          dict(say="But when scientists took the cuckoo egg out for them, something started wrecking those nests.", hold=.3),
          dict(say="So what would you do? Keep it, or throw it?", hold=.6),
          dict(say="Tell me in the comments. Then see what the scientists found in the long video.", hold=.3)]
SOUNDS = [('whoosh', 0, 'throw'), ('whoosh', 1, 'cuckoo'), ('pop', 2, 'hatches'), ('pop', 4, 'every'), ('hit', 5, 'wrecking'), ('whoosh', 6, 'so')]
Q = {}


def prepare(S, n):
    a, en = S.at, S.end; Q['a'], Q['en'] = a, en
    K = [(0, 14, -64, 3.4), (en(0), 14, -64, 3.2), (a(1, 'has'), -20, -62, 1.6), (a(1, 'belongs'), -63, -60, 2.6), (a(1, 'cuckoo'), -64, -60, 2.8), (a(2), 4, -62, 3.0), (a(2, 'hatches'), 3, -62, 3.6), (en(3), 3, -62, 3.4),
         (a(4), 10, -64, 2.8), (en(4), 6, -62, 3.2), (a(5, 'wrecking', -.4), 4, -60, 2.0), (en(5), 4, -60, 1.9), (a(6), 14, -64, 3.0), (en(6), 14, -64, 3.3), (en(7) + 1, 14, -64, 3.4)]
    Q['cam'] = camtrack(K, n)


def take(c, S, t, k):
    a, en = Q['a'], Q['en']; cam = tuple(float(q[min(k, len(q) - 1)]) for q in Q['cam']); c.save(); box = begin(c, S.W, S.H, cam)
    st = dict(eggs=5, cegg=False); hold = t < a(2) or t >= a(6)
    st['mag'] = (*PERCH, -1, 'stand', dict(hold='egg' if hold else None, look=.2 * math.sin(t), peck=pulse(t, a(4, 'every', -.2), .2, .2, .3)))
    if a(1) <= t < a(2): st['cu'] = (*CPERCH, 1, 'stand', dict(crest=1, mean=.6))
    if a(2) <= t < en(3):                      # KEEP: the cuckoo chick takes over
        st['cegg'] = t < a(2, 'hatches'); st['eggs'] = 5
        if t >= a(2, 'hatches'): st['cuck'] = L(.8, 1.45, seg(t, a(2, 'hatches'), en(3))); st['mch'] = 1 - seg(t, a(3, 'survives'), en(3) + .2); st['mdroop'] = seg(t, a(3), a(3, 'survives')); st['eggs'] = 0
    if a(4) <= t < a(5):                       # THROW: her own chicks are fed
        st['mch'] = 1; st['mgape'] = 1; st['eggs'] = 0
    if a(5) <= t < a(6):                       # ... and the nest gets wrecked
        w = a(5, 'wrecking'); st['shake'] = pulse(t, w - .3, .1, .3, .2); st['burst'] = E(seg(t, w, w + 1.2)); st['mch'] = 0 if t > w else 1
        if t > w: st['mag'] = None
    if a(6) <= t: st['cu'] = (*CPERCH, 1, 'stand', dict(crest=1, mean=1))
    draw_set(c, S, t, box, st)
    if a(5) <= t < a(6):
        w = a(5, 'wrecking'); x, y = fly(t, w - 1.4, w, (-110, -96), (8, -64), -4)
        if t < w + .3: cuckoo(c, x, y, t, 1, 1, 'fly', flap=t * 3.8, crest=1, mean=1)
    big(c, PERCH[0] - 6, PERCH[1] - 14, 'THROW IT OUT?', seg(t, a(0, 'throw'), a(0, 'throw', .25)) * (1 - seg(t, en(0), en(0) + .3)), '#ff5a4f', .4)
    big(c, 3, -79, 'KEEP', pulse(t, a(2), .2, 1.4, .3), '#7ddb5a', .55); big(c, 3, -79, 'THROW', pulse(t, a(4), .2, 1.4, .3), '#ff5a4f', .55)
    tag(c, -64, -78, -64, -71, 'great spotted cuckoo', pulse(t, a(1, 'great'), .3, 1.3, .3), s=.65)
    tag(c, 3, -78, 3, -66, '< 1 of hers', pulse(t, a(3, 'fewer'), .3, 1.6, .3), '#ff5a4f', .7)
    v = seg(t, a(6, 'keep'), a(6, 'keep', .2)); u = seg(t, a(6, 'throw'), a(6, 'throw', .2)); o = 1 - seg(t, en(7) - .3, en(7))
    big(c, 14, -84, 'KEEP?', v * o, '#7ddb5a', .5); big(c, 14, -77, 'THROW?', u * o, '#ff5a4f', .5)
    c.restore()


THUMB_FILE = 'magpie_choice_thumb.jpg'
