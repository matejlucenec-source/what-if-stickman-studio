"""SHORT 3 (number) for 'This Bird Pays Protection Money': one cuckoo egg turns three or four magpie chicks into fewer than one. 9:16, EN.
Facts: Soler et al. PLoS ONE 2017 (PMC5396876): 3.6 vs 0.7 magpie fledglings; host chicks starve in the first days; the cuckoo chick hatches first."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nature import *
from magpie_lib import *
META = dict(slug='magpie_number', only='en', mood='wonder', hot={'cuckoo': '#ffd23c', 'fewer': '#ff5a4f', 'three': '#7ddb5a', 'four': '#7ddb5a', 'starve': '#ff5a4f', 'strange': '#ff5a4f', 'crime': '#ff5a4f', 'first': '#ffd23c', 'one': '#ff5a4f'},
    post=dict(en=dict(title='One Egg Turns 4 Chicks Into Fewer Than 1', description="A great spotted cuckoo lays one egg in a magpie nest. A normal magpie nest raises three or four young; a nest with a cuckoo raises, on average, fewer than one magpie chick (Soler et al.). So why don't magpies throw the egg out? The answer is in the long video 'This Bird Pays Protection Money'.", hashtags='#nature #birds #cuckoo #magpie #shorts', question='Would you feed a chick that is not yours?')))
SCENES = [dict(say="One cuckoo egg turns three or four magpie chicks into fewer than one."),
          dict(say="In southern Spain, great spotted cuckoos lay their eggs in magpie nests."),
          dict(say="The cuckoo chick hatches first. It grows faster, and it begs louder."),
          dict(say="It gets most of the food. And most magpie chicks starve in their first days.", hold=.25),
          dict(say="A normal nest raises three or four young. A nest with a cuckoo, on average, fewer than one.", hold=.3),
          dict(say="So why don't magpies just throw the egg out? Some do. And then something strange happens to their nests."),
          dict(say="What it is, is in the long video. And it sounds like a crime movie.", hold=.3)]
SOUNDS = [('pop', 0, 'cuckoo'), ('hit', 0, 'fewer'), ('whoosh', 1, 'great'), ('pop', 2, 'hatches'), ('pop', 4, 'three'), ('hit', 4, 'fewer'), ('hit', 5, 'strange'), ('whoosh', 6, 'crime')]
Q = {}


def prepare(S, n):
    a, en = S.at, S.end; Q['a'], Q['en'] = a, en
    K = [(0, 3, -63, 3.8), (en(0), 3, -63, 3.6), (a(1, 'great'), -30, -62, 1.5), (a(1, 'magpie'), 0, -63, 2.2), (a(2, 'hatches'), 3, -62, 3.8), (en(3), 3, -62, 3.5), (a(4), 4, -64, 2.6), (en(4), 4, -64, 2.5),
         (a(5, 'throw'), 12, -63, 3.0), (a(5, 'strange'), 2, -60, 1.8), (a(6), -30, -60, 1.6), (a(6, 'long'), -63, -60, 2.8), (a(6, 'crime'), -63, -61, 3.0), (en(6), 0, -63, 3.0), (en(6) + 1, 3, -63, 3.8)]
    Q['cam'] = camtrack(K, n)


def take(c, S, t, k):
    a, en = Q['a'], Q['en']; cam = tuple(float(q[min(k, len(q) - 1)]) for q in Q['cam']); c.save(); box = begin(c, S.W, S.H, cam)
    st = dict(eggs=0)
    if t < a(1):                               # the opening: the number, the chick, the fading magpie chicks
        st['cuck'] = 1.3; st['mch'] = 1 - .6 * seg(t, a(0, 'fewer'), a(0, 'fewer', .6)); st['mdroop'] = .5 * seg(t, a(0, 'fewer'), a(0, 'fewer', .6))
        st['mag'] = (*PERCH, -1, 'stand', dict(hold='bug', peck=pulse(t, a(0, 'into'), .3, .3, .3)))
    elif t < a(2, 'hatches'):
        st['eggs'] = 5; st['cegg'] = True; st['cglow'] = .5
        c1, c2 = a(1, 'great', -.4), a(1, 'eggs')
        if t < c2: x, y = fly(t, c1, c2, CPERCH, (10, -61), 4); st['cu'] = (x, y, 1, 'fly', dict(flap=t * 3.8, crest=1))
        st['mag'] = None if t < c2 else (*PERCH, -1, 'stand', {})
    elif t < a(5):
        st['cuck'] = L(.8, 1.5, seg(t, a(2, 'hatches'), en(4))); st['cgape'] = 1 if t > a(2, 'begs') else .6
        st['mch'] = (seg(t, a(2, 'grows'), a(2, 'grows', .4))) * (1 - seg(t, a(3, 'starve'), en(3))); st['mdroop'] = seg(t, a(3, 'starve', -.4), a(3, 'starve', .6))
        st['mag'] = (*PERCH, -1, 'stand', dict(hold='bug' if t < a(3, 'most') else None, peck=pulse(t, a(3, 'most', -.2), .25, .2, .3) * 1.3))
    else:
        st['eggs'] = 5; st['cegg'] = t < a(5, 'throw', .2); st['thrown'] = a(5, 'throw', .2) if t < a(5, 'some') else None
        st['mag'] = (*PERCH, -1, 'stand', dict(hold='egg' if t < a(5, 'throw', .2) or t >= en(6) - .5 else None))
        w = a(5, 'strange'); st['shake'] = pulse(t, w, .1, .8, .3) if t < a(6) else 0
        if t >= a(6): st['cu'] = (*CPERCH, 1, 'stand', dict(crest=1, mean=1))
    draw_set(c, S, t, box, st)
    v = seg(t, a(0, 'three'), a(0, 'three', .2)) * (1 - seg(t, en(0), en(0) + .3)); big(c, -3, -73, '3-4', v, '#7ddb5a', .55)
    v = seg(t, a(0, 'fewer'), a(0, 'fewer', .2)) * (1 - seg(t, en(0), en(0) + .3)); big(c, 9.5, -73, '< 1', v, '#ff5a4f', .55)
    for w_, txt, col, x in (('three', '3-4 young', '#7ddb5a', -4), ('fewer', '< 1', '#ff5a4f', 14)):
        v = seg(t, a(4, w_), a(4, w_, .2)) * (1 - seg(t, en(4), en(4) + .3)); big(c, x, -82, txt, v, col, .55)
    tag(c, -24, -84, -26, -76, 'Guadix, southern Spain', pulse(t, a(1, 'southern'), .3, 1.2, .3), s=.95)
    tag(c, 3, -78, 2, -66, 'hatches first', pulse(t, a(2, 'hatches'), .2, 1.0, .3), s=.6)
    c.restore()


THUMB_FILE = 'magpie_number_thumb.jpg'
