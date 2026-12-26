"""LONG for nowMation: the magpie that keeps the great spotted cuckoo's egg (the 'mafia hypothesis'). One continuous shot, 16:9, EN.
Facts (checked 2026-12-26, independent review 'fakty' in ../magpie_mafia.json): Soler, Soler, Martinez & Moller, Evolution 49 (1995) 770 (29 nests with the cuckoo egg
removed 1990-92: 16 destroyed; 28 controls with the egg left in: 3), NWF 1997 'Bullies of the Bird World' (Israel, Japan found nothing), Soler et al. PLoS ONE 2017
PMC5396876 (3.6 vs 0.7 magpie young; host chicks starve in the first days), Hoover & Robinson PNAS 2007 (cowbird: 56 % vs 6 %), Smithsonian 2014 (cuckoo lays while
the magpie sits on the nest, pecked, still lays), Zahavi 1979."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nature import *
from magpie_lib import *

HOT = {k: '#ffd23c' for k in ('magpie', 'egg', 'cuckoo', 'guadix', 'twenty', 'sixteen', 'three', 'half', 'mafia', 'fifty', 'six', 'protection', 'africa', '1990', 'cowbird', 'zahavi')}
HOT.update({k: '#ff5a4f' for k in ('smashed', 'stupid', 'starve', 'destroyed', 'gone', 'barges', 'nothing', 'smashing', 'suspect')}); HOT.update({'keeps': '#7ddb5a', 'keep': '#7ddb5a', 'peace': '#7ddb5a'})
META = dict(slug='magpie_mafia', kind='long', only='en', mood='tension', hot=HOT,
    sources=['doi.org/10.2307/2410329 (Soler, Soler, Martinez & Moller 1995, Evolution 49: cuckoo eggs removed from 29 magpie nests, 16 destroyed; 3 of 28 controls)', 'nwf.org/Magazines/National-Wildlife/1997/Bullies-of-the-Bird-World (the Guadix experiment; studies in Israel and Japan found no such behaviour)', 'ncbi.nlm.nih.gov/pmc/articles/PMC5396876 (Soler et al. 2017: 3.6 vs 0.7 magpie fledglings; host chicks starve in the first days)', 'pmc.ncbi.nlm.nih.gov/articles/PMC1838626 (Hoover & Robinson 2007, PNAS: cowbird, 56 % vs 6 % of warbler nests depredated)', 'smithsonianmag.com/smart-news/cuckoos-arent-secretly-jerks-theyre-just-jerks-180951916 (Granada 2014: the cuckoo lays while the magpie sits on the nest)', 'en.wikipedia.org/wiki/Mafia_hypothesis (Zahavi 1979, farming)'],
    post=dict(en=dict(title='This Bird Pays Protection Money', description="A magpie finds a great spotted cuckoo's egg in her nest. Throwing it out looks like the smart move. In southern Spain, scientists tested what happens when the egg disappears, and the answer sounds like a crime movie.\n\nThe birds and the numbers are real; this one nest is a dramatisation. The 'mafia hypothesis' is still debated: studies in Israel and Japan did not find it.", hashtags='#nature #animals #birds #cuckoo #magpie', question='Victim, or the smartest bird in the tree?')))
SAY = ["If this magpie throws this egg out, her nest may get smashed.",
 "So she keeps it. People call that stupid. But she may be paying for protection.",
 "To whom? And how can keeping a stranger's egg be the better deal? It sounds like a crime movie.",
 "Southern Spain. A high, windy plain near Guadix. Spring.",
 "Two magpies are building a nest at the top of a tree.",
 "It's not a cup. It's a ball of thorny sticks, with a roof, and a door on the side.",
 "Inside, she lays her eggs. Blue green, with brown spots. One every morning.",
 "But someone has been watching this nest. From the next tree.",
 "A great spotted cuckoo. Just back from Africa.",
 "She has never built a nest. She will never feed a single chick.",
 "She doesn't sneak in. She likes to wait until the magpie is sitting on her eggs. And then she barges right in.",
 "The magpie pecks her, hard. It doesn't help. When the cuckoo leaves, there's one more egg.",
 "And it looks a lot like the others.",
 "Here's what that egg costs. The cuckoo chick usually hatches first. And it grows fast.",
 "It begs the loudest. It gets most of the food.",
 "The magpie chicks starve, often in their first few days.",
 "A normal magpie nest raises three or four young. A nest with a cuckoo raises, on average, fewer than one magpie chick.",
 "So what would you do? Throw the egg out? Or keep it?",
 "You'd throw it out. And some magpies do exactly that. Mostly the older, experienced ones.",
 "Starting in 1990, scientists from the University of Granada tested what happens next.",
 "In twenty-nine nests with a cuckoo egg, they took it out themselves. In twenty-eight others, they left the cuckoo egg in.",
 "Then they kept watching.",
 "Of the nests that kept the cuckoo egg, three were destroyed.",
 "Of the nests where they took it out, sixteen. Eggs broken. Nests wrecked.",
 "More than half. Gone.",
 "And the scientists had one main suspect. The cuckoos.",
 "Years before, a biologist named Amotz Zahavi had predicted this. Today it's called the mafia hypothesis.",
 "Keep our egg, and your nest stays. Throw it out, and we come back.",
 "Now do the math like a magpie. Keep the egg, and maybe one chick of your own survives. Throw it out, and maybe you're left with a smashed nest and nothing.",
 "Maybe that's why she leaves it there. She isn't stupid. She may be paying protection money.",
 "But careful. In Israel and in Japan, scientists looked for cuckoo mafias. They didn't find any.",
 "In America, another bird plays the same game. The cowbird also lays its eggs in other birds' nests.",
 "Scientists repeated the test with warblers. Where they took the cowbird egg out, fifty-six percent of nests were destroyed. Where they left it in, only six percent.",
 "And some scientists think the smashing has a second purpose. A bird that loses her nest builds a new one. And the parasite gets another chance.",
 "So look at this magpie one more time. Victim? Or the smartest bird in the tree.",
 "And you? Have you ever kept quiet, just to keep the peace? Tell me in the comments."]
HOLD = {0: .35, 2: .3, 3: .3, 6: .25, 11: .25, 15: .35, 16: .3, 17: 2.6, 21: .4, 23: .3, 24: .5, 25: .3, 26: .3, 29: .4, 32: .3, 33: .3, 35: 1.2}
CH = {0: 'The egg', 3: 'Spring in Guadix', 7: 'The visitor', 13: 'The cost', 19: 'The experiment', 26: 'The mafia', 30: 'Not everywhere', 34: 'Look again'}
SCENES = [dict(say=x, hold=HOLD.get(i, .12), **({'chapter': CH[i]} if i in CH else {})) for i, x in enumerate(SAY)]
SOUNDS = [('hit', 0, 'smashed'), ('pop', 1, 'keeps'), ('whoosh', 3, 'southern'), ('whoosh', 7, 'next'), ('whoosh', 10, 'barges'), ('hit', 11, 'pecks'), ('pop', 11, 'egg'), ('pop', 13, 'hatches'), ('whoosh', 17, 'so'), ('whoosh', 18, 'throw'),
          ('hit', 18, 'some'), ('whoosh', 19, 'starting'), ('pop', 22, 'three'), ('hit', 23, 'sixteen'), ('hit', 24, 'gone'), ('whoosh', 25, 'cuckoos'), ('hit', 26, 'mafia'), ('hit', 27, 'back'), ('pop', 29, 'protection'), ('whoosh', 31, 'cowbird'), ('hit', 33, 'smashing'), ('whoosh', 34, 'look')]
BOARD = (40, -132)
LEFT = [(BOARD[0] - 42 + (i % 6) * 6.2, BOARD[1] - 12 + (i // 6) * 5.6) for i in range(29)]
RIGHT = [(BOARD[0] + 11 + (i % 6) * 6.2, BOARD[1] - 12 + (i // 6) * 5.6) for i in range(28)]
_r = random.Random(5); WRL = sorted(_r.sample(range(29), 16)); WRR = sorted(_r.sample(range(28), 3))
BUSH = (52, -1)
Q = {}


def prepare(S, n):
    a, en = S.at, S.end; Q['a'], Q['en'] = a, en
    K = [(0, 10, -64, 3.0), (a(1, 'paying'), 10, -64, 2.8), (a(1, 'protection'), -28, -60, 1.45), (a(2, 'whom'), -64, -60, 2.7), (a(2, 'crime'), -64, -61, 3.3), (en(2), -64, -61, 3.4),
         (a(3, 'southern', .2), -22, -42, .95), (a(3, 'spring'), -15, -44, 1.0), (a(4, 'building'), 6, -62, 1.6), (a(5, 'cup'), 5, -64, 2.5), (a(5, 'roof'), 4, -66, 2.8), (a(5, 'door'), 10, -65, 3.3),
         (a(6, 'lays'), 1.5, -62.5, 3.6), (en(6), 1, -62, 3.8), (a(7, 'someone'), -30, -60, 1.45), (a(7, 'next'), -66, -59, 2.6), (a(8, 'africa'), -66, -60, 3.1), (en(9), -66, -60, 2.9),
         (a(10, 'magpie'), 0, -63, 2.3), (a(10, 'barges', -.3), -24, -61, 1.6), (a(10, 'barges', 1.2), 3, -63, 2.9), (a(11, 'pecks'), 3, -63, 3.1), (a(11, 'leaves'), -5, -62, 2.2), (a(11, 'egg'), 2, -62, 3.8),
         (a(12, 'looks'), 2, -62, 4.3), (en(12), 2, -62, 4.4), (a(13, 'costs'), 2, -62, 3.6), (a(13, 'hatches'), 2.4, -62, 4.2), (a(14), 7, -63, 3.0), (a(15, 'starve'), 2, -62, 3.6), (en(15), 2, -62, 3.4),
         (a(16), 5, -66, 2.3), (en(16), 5, -66, 2.2), (a(17), 10, -64, 3.0), (en(17), 10, -64, 3.1), (a(18, 'throw', .3), 14, -46, 1.6), (a(18, 'some', -.2), 32, -10, 2.1), (a(18, 'older'), 8, -60, 1.7),
         (a(19, 'starting', .3), BOARD[0], BOARD[1] + 10, 1.25), (a(20, 'twenty'), BOARD[0] - 8, BOARD[1] + 8, 1.45), (a(20, 'twenty-eight'), BOARD[0] + 8, BOARD[1] + 8, 1.45), (a(21), BOARD[0], BOARD[1] + 10, 1.25),
         (a(22, 'three'), BOARD[0] + 8, BOARD[1] + 8, 1.45), (a(23, 'sixteen'), BOARD[0] - 8, BOARD[1] + 8, 1.45), (a(24), BOARD[0], BOARD[1] + 10, 1.3), (en(24), BOARD[0], BOARD[1] + 10, 1.25),
         (a(25, 'suspect', -.4), -66, -60, 2.7), (a(26, 'biologist'), -60, -66, 2.1), (a(26, 'mafia'), -60, -68, 2.0), (a(27), -30, -62, 1.5), (a(27, 'come'), -20, -62, 1.7),
         (a(28, 'math'), 6, -65, 2.2), (a(29), 2, -63, 2.9), (en(29), 2, -63, 3.1), (a(30, 'israel'), -10, -55, .95), (en(30), -10, -55, .95), (a(31, 'america'), BUSH[0], -12, 2.6), (a(31, 'cowbird'), BUSH[0], -11, 3.0),
         (a(32, 'scientists'), BUSH[0], -12, 2.5), (en(32), BUSH[0], -12, 2.4), (a(33, 'smashing'), 4, -64, 1.8), (a(33, 'parasite'), -14, -62, 1.5), (a(34), 10, -64, 2.4), (en(34), 10, -64, 2.6), (en(35) + 1, 10, -64, 3.0)]
    K.sort(key=lambda k: k[0]); Q['cam'] = [track([(k[0], k[1]) for k in K], n, .34), track([(k[0], k[2]) for k in K], n, .34), np.exp(track([(k[0], math.log(k[3])) for k in K], n, .38))]


def seg(t, t0, t1): return min(1, max(0, (t - t0) / max(1e-3, t1 - t0)))


def fly(t, t0, t1, A, B, lift=8):
    """position on a flight from A to B (arc)"""
    u = E(seg(t, t0, t1)); return L(A[0], B[0], u), L(A[1], B[1], u) - lift * math.sin(PI * u)


def take(c, S, t, k):
    a, en = Q['a'], Q['en']; cam = tuple(float(q[min(k, len(q) - 1)]) for q in Q['cam']); wd = S.world
    c.save(); box = begin(c, S.W, S.H, cam); wd.back(c, cam, 'day', t, box); ground(c, box)
    # ---- nest state ----
    rew3 = a(3, 'southern'); build = 1
    if rew3 <= t < en(5): build = 1 - E(seg(t, rew3, rew3 + .5)) if t < a(4, 'building') else E(seg(t, a(4, 'building'), a(5, 'door')))
    sm0, sm1 = a(33, 'smashing'), a(33, 'builds'); burst = 0
    if sm0 <= t < sm1: burst = E(seg(t, sm0, sm0 + 1.2)); build = 1 if burst < .02 else 0
    elif sm1 <= t < a(34): build = E(seg(t, sm1, a(33, 'parasite')))
    shake = pulse(t, a(0, 'smashed'), .1, .3, .3) + pulse(t, a(27, 'come'), .1, .4, .3)
    # eggs (5 magpie eggs) and the cuckoo egg / chicks
    n_eggs = 5
    if rew3 <= t < en(6): n_eggs = 0 if t < a(6, 'lays') else sum(t >= a(6, w) for w in ('lays', 'blue', 'brown', 'one', 'morning'))
    hatch, mhatch, stv = a(13, 'hatches'), a(14), a(15, 'starve')
    chicks_on = hatch <= t < a(17)
    cegg = (t < rew3 and t >= a(1, 'keeps', .3)) or (a(11, 'egg') <= t < hatch) or (a(17) <= t < a(17, 'throw', .1)) or (t >= a(27, 'egg') and not (sm0 <= t < a(34))) or t >= a(34)
    if t < a(1, 'keeps', .3) or t >= a(34): cegg = t >= a(1, 'keeps', .3) and t < rew3
    # ---- far tree, oak (back) ----
    tree(c, CT[0], 0, CT[1], 22, t, seed=3); tree(c, 0, 0, -62, 30, t, seed=1)
    # ---- board in the sky (the experiment) ----
    if box[1] < -100 and a(19) - 1 < t < a(25) + 1:
        bo = E(seg(t, a(19, 'starting', .4), a(19, 'starting', 1.2))) * (1 - E(seg(t, a(25), a(25) + .6)))
        if bo > .01:
            c.push_group()
            for side, P, W_, lab, t_on in ((0, LEFT, WRL, 'EGG TAKEN OUT', a(20, 'twenty')), (1, RIGHT, WRR, 'EGG LEFT IN', a(20, 'twenty-eight'))):
                for i, (x, y) in enumerate(P):
                    t1 = a(19, 'tested') + i * .025; on = E(seg(t, t1, t1 + .3))
                    if on < .01: continue
                    eg = 1 if side else 1 - E(seg(t, a(20, 'took') + i * .04, a(20, 'took') + i * .04 + .25))
                    tw = a(23, 'sixteen') if not side else a(22, 'three'); wr = 1 if i in W_ and t > tw + W_.index(i) * .1 else 0
                    mini_nest(c, x, y, 1.15 * on, wrecked=wr, egg_=eg)
                big(c, (P[0][0] + P[5][0]) / 2, BOARD[1] - 18, lab, E(seg(t, t_on, t_on + .4)), '#ffffff', .62)
            v = E(seg(t, a(22, 'three'), a(22, 'three') + .3)); big(c, (RIGHT[0][0] + RIGHT[5][0]) / 2, BOARD[1] + 21, '3 of 28', v, '#7ddb5a', .9)
            v = E(seg(t, a(23, 'sixteen'), a(23, 'sixteen') + .3)); big(c, (LEFT[0][0] + LEFT[5][0]) / 2, BOARD[1] + 21, '16 of 29', v, '#ff5a4f', .9)
            big(c, BOARD[0], BOARD[1] + 32, 'MORE THAN HALF', E(seg(t, a(24, 'half'), a(24, 'half') + .3)), '#ffd23c', 1.1)
            c.pop_group_to_source(); c.paint_with_alpha(bo)
        tag(c, BOARD[0], BOARD[1] - 8, BOARD[0], BOARD[1] - 2, 'University of Granada, 1990-92', pulse(t, a(19, 'starting', .3), .3, 2.6, .4), s=1.3)
    # ---- nest + inside ----
    nest(c, *N, t, build=build, burst=burst, shake=shake)
    if build > .6 and burst < .05:
        for i, (x, y) in enumerate(EGGS):
            if i >= n_eggs: continue
            if chicks_on and t >= mhatch and i in (0, 2, 4): continue
            if chicks_on and t >= mhatch: continue
            pop = 1 + .4 * pulse(t, a(6, ('lays', 'blue', 'brown', 'one', 'morning')[i]), .08, 0, .25) if rew3 <= t < en(6) else 1
            egg(c, x, y, pop)
        if cegg:
            g = pulse(t, a(12, 'looks'), .3, 1.6, .5) + pulse(t, a(27, 'egg'), .2, .8, .4) + (pulse(t, 0, .01, 1.2, .5) if t < 2 else 0)
            egg(c, *CEGG, 1, -.1, 'c', glow_=g); ring(c, CEGG[0], CEGG[1], 2.4 + .3 * math.sin(t * 6), pulse(t, a(12, 'looks'), .3, 1.6, .5))
        if a(13, 'hatches', -.6) <= t < hatch: egg(c, *CEGG, 1, .15 * math.sin(t * 30), 'c', crack=seg(t, a(13, 'hatches', -.6), hatch))
        if chicks_on:
            gr = L(.75, 1.45, E(seg(t, hatch, en(16)))); gp = .6 + .4 * math.sin(t * 7) if t < en(14) else .3 * (1 + math.sin(t * 5))
            if t >= mhatch:
                dr = E(seg(t, stv, stv + 1.4)); al = 1 - E(seg(t, en(15) - .6, en(15) + .4))
                for j, x in enumerate((-4.6, -1.6)): chick(c, x, -59.6, t + j, .62, 'm', gape=.8 * (1 - dr) * (.5 + .5 * math.sin(t * 6 + j)), droop=dr, a=al)
                chick(c, 5.8, -59.6, t + 3, .62, 'm', gape=.7 * (1 - dr), droop=dr, a=al)
            chick(c, 2.0, -59.4, t, gr, 'c', gape=gp)
    # magpie sitting inside
    sit = (a(10, 'sitting') <= t < a(11, 'leaves', .2)) or (a(29, 'leaves') <= t < a(30))
    if sit and build > .8: magpie(c, -1.5, -59.3, t, .95, 1, 'sit', peck=(.5 + .5 * math.sin(t * 16)) if a(11, 'pecks') <= t < a(11, 'help') + .4 else 0, look=-.2 if t < a(10, 'barges', 1.2) else 0)
    # cuckoo inside (laying)
    cin = a(10, 'barges', 1.2) <= t < a(11, 'leaves')
    if cin and build > .8: cuckoo(c, 6.5, -59.6, t, .9, -1, 'sit', crest=1, mean=.6)
    nest_front(c, *N, t, build=build, burst=burst)
    tree(c, 0, 0, -62, 30, t, seed=1, back=False, hole=(N[0], N[1], NR[0] + 2.5, NR[1] + 2.5)); tree(c, CT[0], 0, CT[1], 22, t, seed=3, back=False); perches(c)
    # ---- the magpie outside ----
    hold = None; mp = None; pose = 'stand'; fl = 0; face = -1; pk = 0; tilt = 0
    if t < rew3: mp = PERCH; hold = 'egg' if t < a(1, 'keeps', .3) else None; pk = pulse(t, a(1, 'keeps', -.2), .25, .1, .3)
    elif a(4) <= t < en(5):            # two magpies bring sticks
        for j in range(2):
            per = 3.0; ph = ((t - a(4) - j * 1.5) % per) / per; A, B = (112 + j * 14, -86 - j * 6), (PERCH[0] - 1 + j * 3, PERCH[1] - j * 9)
            if t - a(4) - j * 1.5 < 0: continue
            if ph < .45: x, y = fly(ph, 0, .45, A, B); magpie(c, x, y, t, 1, -1, 'fly', flap=t * 3.6 + j, hold='stick')
            elif ph < .6: magpie(c, *B, t, 1, -1, 'stand', peck=pulse(ph, .47, .04, .03, .05), hold='stick' if ph < .5 else None)
            else: x, y = fly(ph, .6, 1, B, A); magpie(c, x, y, t, 1, 1, 'fly', flap=t * 3.6 + j)
    elif en(5) <= t < a(10, 'sitting', -.5): mp = PERCH; pk = .3 * pulse(t, a(6, 'lays'), .3, 2, .4)
    elif a(11, 'leaves', .2) <= t < a(14, 'begs', -1.4): mp = PERCH
    elif a(14, 'begs', -1.4) <= t < a(14, 'begs'): x, y = fly(t, a(14, 'begs', -1.4), a(14, 'begs'), (40, -86), PERCH); magpie(c, x, y, t, 1, -1, 'fly', flap=t * 3.6, hold='bug')
    elif a(14, 'begs') <= t < a(17): mp = PERCH; hold = 'bug' if t < a(14, 'most', .1) else None; pk = pulse(t, a(14, 'most', -.3), .3, .2, .3) * 1.4
    elif a(17) <= t < a(19): mp = PERCH; hold = 'egg' if a(17, 'throw', .1) <= t < a(18, 'throw', .15) else None; pk = pulse(t, a(17, 'throw', -.25), .25, .1, .2) * 1.4 + pulse(t, a(18, 'throw'), .12, .05, .3) * -.8
    elif a(25) <= t < a(29, 'leaves'): mp = PERCH
    elif a(30) <= t < sm0: mp = PERCH
    elif sm0 <= t < sm1: x, y = fly(t, sm0, sm0 + 1.4, PERCH, (90, -96), 3); magpie(c, x, y, t, 1, 1, 'fly', flap=t * 3.6)
    elif sm1 <= t < a(34): x, y = fly(t, sm1, sm1 + 1.3, (95, -90), PERCH); magpie(c, x, y, t, 1, -1, 'fly' if t < sm1 + 1.3 else 'stand', flap=t * 3.6, hold='stick' if t < sm1 + 1.3 else None)
    elif t >= a(34): mp = PERCH; hold = 'egg'
    if mp: magpie(c, *mp, t, 1, face, pose, peck=pk, hold=hold, look=.25 * math.sin(t * .9))
    # the thrown egg
    th = a(18, 'throw', .15)
    if th <= t < a(19):
        u = t - th; x = PERCH[0] + 4 + 9 * u; y = PERCH[1] - 5.5 - 14 * u + 28 * u * u
        if y < -.6: egg(c, x, y, 1, u * 9, 'c')
        else:
            x = PERCH[0] + 4 + 9 * ((14 + math.sqrt(14 * 14 + 4 * 28 * (PERCH[1] - 5.5 + .6) * -1)) / 56); ell(c, x, -.3, 1.6, .5); rgb(c, '#f6e7a8'); c.fill(); egg(c, x - 1, -.6, .8, 1.4, 'c', crack=1)
    # ---- the cuckoo ----
    cp = None; cf = 1; cr = 0; mn = 0
    if t < rew3: cp = CPERCH; cr = pulse(t, a(1, 'protection'), .3, 2.5, .5) + E(seg(t, a(2, 'crime'), a(2, 'crime') + .3)); mn = cr
    elif a(7, 'next', -.4) <= t < a(10, 'barges', -.2): cp = (CPERCH[0] - 3 * (1 - E(seg(t, a(7, 'next', -.4), a(7, 'next', .4)))), CPERCH[1]); cr = pulse(t, a(8, 'great'), .3, 2, .5); mn = .4
    elif a(10, 'barges', -.2) <= t < a(10, 'barges', 1.2): x, y = fly(t, a(10, 'barges', -.2), a(10, 'barges', 1.2), CPERCH, (10, -61), 4); cuckoo(c, x, y, t, 1, 1, 'fly', flap=t * 3.8, crest=1)
    elif a(11, 'leaves') <= t < a(11, 'leaves', 1.6): x, y = fly(t, a(11, 'leaves'), a(11, 'leaves', 1.6), (10, -61), CPERCH, 6); cuckoo(c, x, y, t, 1, -1, 'fly', flap=t * 3.8)
    elif a(11, 'leaves', 1.6) <= t < a(13): cp = CPERCH
    elif a(25) <= t < sm0: cp = CPERCH; cr = E(seg(t, a(25, 'suspect'), a(25, 'suspect') + .3)); mn = cr
    elif a(33, 'parasite', -.6) <= t < a(34): x, y = fly(t, a(33, 'parasite', -.6), a(33, 'parasite', 1.2), (-120, -96), CPERCH, -6); cuckoo(c, x, y, t, 1, 1, 'fly' if t < a(33, 'parasite', 1.2) else 'stand', flap=t * 3.8, crest=1, mean=1)
    elif t >= a(34): cp = CPERCH; mn = .5
    if cp: cuckoo(c, *cp, t, 1, cf, 'stand', crest=cr, mean=mn, look=.15 * math.sin(t * .7))
    if a(11, 'pecks') <= t: feathers(c, t, a(11, 'pecks'), 6, -63, 12, (.55, .52, .6), 4, 9)
    # ---- the warbler bush (America) ----
    if box[2] > BUSH[0] - 20 and a(31) - 1 < t < a(33):
        bx, by = BUSH
        for col, pts in (('#3f6f3a', ((-8, -6, 7), (0, -9, 8), (8, -6, 7))), ('#58894a', ((-5, -4, 5), (5, -5, 5)))):
            for x, y, e in pts: ell(c, bx + x, by + y, e * 1.2, e); rgb(c, col); c.fill()
        ell(c, bx, by - 8.6, 3.4, 1.6); rgb(c, '#8a6440'); c.fill(); ell(c, bx, by - 9.1, 2.6, .9); rgb(c, '#3b2a1a'); c.fill()
        songbird(c, bx - 1, by - 9.2, t, .75, 1, body='#e3b81e', head='#f0cf34')
        u = seg(t, a(31, 'cowbird', -.8), a(31, 'cowbird', .2)); songbird(c, L(bx + 30, bx + 6, E(u)), by - 12 - 10 * math.sin(PI * u) + 3.4 * E(u), t, .8, -1)
        tag(c, bx, by - 24, bx, by - 16, 'USA: the cowbird', pulse(t, a(31, 'america'), .3, 3, .4), s=.8)
        tag(c, bx - 13, by - 26, bx - 3, by - 11, 'egg taken out: 56 %', E(seg(t, a(32, 'fifty'), a(32, 'fifty') + .3)) * (1 - E(seg(t, en(32), en(32) + .4))), '#ff5a4f', .7)
        tag(c, bx + 13, by - 18, bx + 3, by - 10, 'egg left in: 6 %', E(seg(t, a(32, 'only'), a(32, 'only') + .3)) * (1 - E(seg(t, en(32), en(32) + .4))), '#7ddb5a', .7)
    # ---- labels ----
    tag(c, -20, -80, -12, -68, 'Guadix, southern Spain', pulse(t, a(3, 'guadix', -.2), .3, 2.2, .4), s=1.6)
    tag(c, DOOR[0] + 6, DOOR[1] - 9, DOOR[0] + .5, DOOR[1] - 1, 'door', pulse(t, a(5, 'door'), .2, 1, .3), s=.5); tag(c, N[0] - 8, N[1] - 13, N[0] - 2, N[1] - 9.5, 'roof', pulse(t, a(5, 'roof'), .2, .9, .3), s=.5)
    tag(c, CPERCH[0] + 2, CPERCH[1] - 17, CPERCH[0] + 3, CPERCH[1] - 9, 'great spotted cuckoo', pulse(t, a(8, 'great'), .3, 1.6, .4), s=.6)
    tag(c, CPERCH[0] + 2, CPERCH[1] - 17, CPERCH[0] + 3, CPERCH[1] - 9, 'winters in Africa', pulse(t, a(8, 'africa', -.1), .2, .9, .3), s=.6)
    for w_, txt, col in (('three', 'normal nest: 3-4 young', '#7ddb5a'), ('fewer', 'with a cuckoo: < 1', '#ff5a4f')):
        v = E(seg(t, a(16, w_, -.1), a(16, w_, .2))) * (1 - E(seg(t, en(16), en(16) + .3))); tag(c, N[0] + (-10 if col[1] == '7' else 12), N[1] - 18 + (0 if col[1] == '7' else 6), N[0], N[1] - 4, txt, v, col, .75)
    for w_, txt, col, dx in (('throw', 'THROW?', '#ff5a4f', -14), ('keep', 'KEEP?', '#7ddb5a', 14)):
        v = E(seg(t, a(17, w_), a(17, w_, .2))) * (1 - E(seg(t, en(17), en(17) + .3))); big(c, PERCH[0] - 6 + dx * .8, PERCH[1] - 12.5, txt, v * (1 + .05 * math.sin(t * 6)), col, .55)
    tag(c, PERCH[0] + 2, PERCH[1] - 22, PERCH[0], PERCH[1] - 10, 'mostly older magpies', pulse(t, a(18, 'older'), .3, 1.2, .3), s=.8)
    tag(c, -60, -90, -62, -80, 'Amotz Zahavi, 1979', pulse(t, a(26, 'biologist', -.1), .3, 2, .4), s=.9)
    big(c, -60, -84, 'THE MAFIA HYPOTHESIS', E(seg(t, a(26, 'mafia'), a(26, 'mafia', .3))) * (1 - E(seg(t, en(26), en(26) + .4))), '#ffd23c', .62)
    for w_, txt, col, dy in (('keep', 'KEEP: maybe 1 chick', '#7ddb5a', -17), ('throw', 'THROW: maybe 0', '#ff5a4f', -11)):
        v = E(seg(t, a(28, w_, -.1), a(28, w_, .2))) * (1 - E(seg(t, en(28), en(28) + .3))); tag(c, N[0] - 22, N[1] + dy + 10, N[0] - 4, N[1] + (dy + 17) * .3, txt, v, col, .7)
    big(c, 2, -79, 'PROTECTION MONEY', E(seg(t, a(29, 'protection'), a(29, 'protection', .3))) * (1 - E(seg(t, en(29), en(29) + .3))), '#ffd23c', .4)
    for w_, txt, x in (('israel', 'Israel: none found', -55), ('japan', 'Japan: none found', 35)):
        tag(c, x, -90, x, -80, txt, E(seg(t, a(30, w_), a(30, w_, .3))) * (1 - E(seg(t, en(30), en(30) + .3))), '#ffffff', 1.5)
    # memory flashes: the film jumps back to the egg (rewind)
    for t0 in (rew3, a(17), a(34)): flash(c, box, pulse(t, t0 - .08, .08, .02, .3) * .85)
    nt = a(21, 'kept'); v = sum(pulse(t, nt + i * .55, .15, .05, .2) for i in range(4)); flash(c, box, .5 * v, (.05, .08, .25))
    flash(c, box, .35 * pulse(t, a(0, 'smashed'), .05, .15, .3), (.8, .1, .05))
    c.restore()


THUMB_FILE = 'magpie_thumb.jpg'
