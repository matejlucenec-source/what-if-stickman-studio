"""Kennwerte-style FABLES (owner 2026-12-21: invented stories are fine, but each must lead to a reflection about people).
python3 kbank/build_fables.py -> kbank/05_fence.json, 06_cracked_pot.json, 07_starfish.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def P(x, base, k):
    d = dict(type='person', x=x, y=0.86, s=0.8, hair='short', hair_col='#3b2a20', top='#5a6f8a', face=1); d.update(base); d.update(k); return d
def S(en, sk, set, actors, props=(), **k):
    d = dict(en=en, sk=sk, set=set, actors=list(actors), props=list(props)); d.setdefault('tone', 'warm, lively storyteller'); d.update(k); return d
REFL_TONE = 'slow, warm, thoughtful'

# ---------------- 05: the fence and the nails
BOY = lambda x=0.35, **k: P(x, dict(s=0.6, hair_col='#6b3a1a', top='#c0392b'), k)
DAD = lambda x=0.7, **k: P(x, dict(hair_col='#555555', top='#3f5f3a'), k)
F = lambda nails=0, holes=0: dict(type='fence', x=0.5, y=0.8, s=0.9, nails=nails, holes=holes)
f = [
 S('There once was a boy with a terrible temper.', 'Bol raz jeden chlapec, ktorý mal strašnú povahu.', 'village', [BOY(mood='angry', arms='up', talk=1)], cam=[0.35, 0.7, 2.2]),
 S('He shouted at everyone. He broke things. He said things he did not mean.', 'Kričal na všetkých. Rozbíjal veci. Hovoril veci, ktoré nemyslel vážne.', 'room', [BOY(0.45, mood='angry', talk=1, arms='talk'), P(0.75, dict(s=0.6, hair='long', hair_col='#c08040', top='#8e44ad'), dict(face=-1, mood='sad', tear=True))], [dict(type='window_broken', x=0.2, y=0.55, s=0.6)], sfx=[[0.4, 'glass']]),
 S('So his father gave him a bag of nails and a hammer.', 'Otec mu preto dal vrecko klincov a kladivo.', 'village', [BOY(mood='normal'), DAD(talk=1, face=-1)], [dict(type='hammer', x=0.42, y=0.62, s=0.8)]),
 S('Every time you lose your temper, hammer one nail into the fence.', 'Zakaždým, keď sa nahneváš, zatĺč jeden klinec do plota.', 'village', [DAD(0.8, talk=1, arms='point', face=-1)], [F(0)]),
 S('On the first day, the boy hammered in thirty-seven nails.', 'Prvý deň chlapec zatĺkol tridsaťsedem klincov.', 'village', [BOY(0.3, mood='angry')], [F([[0, 0], [1, 37]]), dict(type='hammer', x=0.38, y=0.6, s=0.8, swing=[[0, 0], [0.1, 1], [0.2, 0], [0.3, 1], [0.4, 0], [0.5, 1], [0.6, 0], [0.7, 1], [0.8, 0], [0.9, 1], [1, 0]])],
   counter={'label': {'en': 'NAILS', 'sk': 'KLINCE'}, 'value': [[0, 0], [1, 37]]}, sfx=[[0.1, 'door'], [0.3, 'door'], [0.5, 'door'], [0.7, 'door'], [0.9, 'door']]),
 S('Hammering was hard work. Slowly, it became easier to stay calm.', 'Zatĺkať bola drina. Pomaly sa mu ľahšie darilo zostať pokojným.', 'village', [BOY(0.3, mood='sad')], [F(37)], counter={'label': {'en': 'NAILS', 'sk': 'KLINCE'}, 'value': [[0, 37], [1, 40]]}),
 S('Then came a day without a single nail.', 'Potom prišiel deň, keď nezatĺkol ani jeden klinec.', 'village', [BOY(0.3, mood='normal', arms='up')], [F(40)], counter={'label': {'en': 'TODAY', 'sk': 'DNES'}, 'value': 0}),
 S('Now pull out one nail for every day you stay calm, said his father.', 'Teraz vytiahni jeden klinec za každý deň, keď zostaneš pokojný, povedal otec.', 'village', [DAD(0.75, talk=1, face=-1), BOY(0.3)], [F(40)]),
 S('Weeks passed. One day, the last nail came out.', 'Prešli týždne. Jedného dňa vytiahol aj posledný klinec.', 'village', [BOY(0.3, mood='normal', arms='up')], [F([[0, 40], [1, 0]], 40)], counter={'label': {'en': 'NAILS', 'sk': 'KLINCE'}, 'value': [[0, 40], [1, 0]]}),
 S('His father took him to the fence. Look at the holes, he said.', 'Otec ho zobral k plotu. Pozri sa na tie diery, povedal.', 'village', [DAD(0.78, face=-1, arms='point'), BOY(0.55, look=(-1, 0))], [F(0, 40)], cam=[0.45, 0.72, 1.5]),
 S('The fence will never be the same.', 'Plot už nikdy nebude taký ako predtým.', 'village', [], [F(0, 40)], cam=[0.5, 0.72, 2.4], twist=True, tone='slow, heavy'),
 S('Words said in anger leave holes like these. Even after you say sorry.', 'Slová povedané v hneve nechávajú presne také diery. Aj keď sa potom ospravedlníš.', 'room', [BOY(0.4, mood='sad'), P(0.72, dict(s=0.6, hair='long', hair_col='#c08040', top='#8e44ad'), dict(face=-1, mood='sad'))], tone=REFL_TONE),
]
st = dict(slug='fence_nails', langs=['en', 'sk'], music='Penumbra', cover_scene=10, cover_u=0.5, scenes=f,
  cover={'en': 'he pulled out every nail|the holes stayed', 'sk': 'vytiahol každý klinec|diery ostali'},
  reflection=[{'en': 'You can take back a word. You cannot take back the hole it left.', 'sk': 'Slovo môžeš vziať späť. Dieru, ktorú urobilo, nie.'}],
  question={'en': 'Which words do you still remember, years later? Tell me in the comments.', 'sk': 'Ktoré slová si pamätáš aj po rokoch? Napíš to do komentárov.'},
  title={'en': 'He pulled out every nail. The holes stayed.', 'sk': 'Vytiahol každý klinec. Diery ostali.'},
  description={'en': 'A short story about a boy, a fence and forty nails, and what angry words leave behind.', 'sk': 'Krátky príbeh o chlapcovi, plote a štyridsiatich klincoch. A o tom, čo po sebe nechávajú slová povedané v hneve.'},
  hashtags={'en': '#lifelessons #storytime #motivation #animation', 'sk': '#zivotnamudrost #pribeh #motivacia #slovensko'},
  cta={'en': 'Send this to someone who needs to hear it.', 'sk': 'Pošli to niekomu, kto to potrebuje počuť.'})
json.dump(st, open(os.path.join(HERE, '05_fence.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- 06: the cracked pot
CAR = lambda x=0.5, **k: P(x, dict(hair_col='#2b211b', top='#a0522d'), k)
def sh(x, d): return [[u, v + d] for u, v in x] if isinstance(x, list) else x + d
def carrier(x, crack_leak=0.0, mood='normal', walk_=0):
    return [CAR(x, mood=mood, walk=walk_, arms='out'), dict(type='yoke', x=x, y=0.62, s=0.42, front=True),
            dict(type='pot', x=sh(x, -0.2), y=0.735, s=0.45, front=True), dict(type='pot', x=sh(x, 0.2), y=0.735, s=0.45, crack=True, leak=crack_leak, front=True)]
c = [
 S('Every morning, an old water carrier walked to the river with two clay pots.', 'Každé ráno chodil starý nosič vody k rieke s dvoma hlinenými džbánmi.', 'village', carrier(0.5, walk_=1), cam=[0.5, 0.72, 1.5]),
 S('One pot was perfect. The other had a crack.', 'Jeden džbán bol dokonalý. Druhý mal puklinu.', 'village', [dict(type='pot', x=0.35, y=0.8, s=0.9), dict(type='pot', x=0.65, y=0.8, s=0.9, crack=True, leak=[[0, 0], [1, 2]])], cam=[0.5, 0.72, 2.0]),
 S('By the time he reached home, the cracked pot was only half full.', 'Kým prišiel domov, puknutý džbán bol už len poloprázdny.', 'village', carrier([[0, 0.25], [1, 0.75]], [[0, 0], [1, 3]], walk_=1)),
 S('For two years it went like this, every single day.', 'Takto to išlo dva roky, každý jeden deň.', 'village', carrier(0.5, [[0, 0], [1, 3]], walk_=1), counter={'label': {'en': 'DAYS', 'sk': 'DNÍ'}, 'value': [[0, 1], [1, 730]]}),
 S('The perfect pot was proud. The cracked one was ashamed.', 'Dokonalý džbán bol na seba hrdý. Puknutý sa hanbil.', 'village', [dict(type='pot', x=0.35, y=0.8, s=0.9), dict(type='pot', x=0.65, y=0.8, s=0.9, crack=True, leak=[[0, 0], [1, 2]])], cam=[0.5, 0.72, 2.0], tone='gentle, a little sad'),
 S('One day it spoke: I am sorry. Because of me, you lose half your water.', 'Jedného dňa prehovoril: Prepáč. Kvôli mne prídeš o polovicu vody.', 'village', carrier(0.5, [[0, 0], [1, 2]], mood='sad'), cam=[0.62, 0.68, 2.0], tone='ashamed, quiet'),
 S('The old man smiled. On the way home today, look at the side of the path.', 'Starček sa usmial. Cestou domov sa dnes pozri na kraj chodníka.', 'village', [CAR(0.5, talk=1, mood='normal')], cam=[0.5, 0.7, 1.8]),
 S('On the side of the cracked pot, the whole path was full of flowers.', 'Na strane puknutého džbánu bol celý chodník plný kvetov.', 'village', carrier([[0, 0.2], [1, 0.6]], [[0, 0], [1, 2]], walk_=1) + [dict(type='flowers', x=0.5, y=0.9, s=0.9, n=9, grow=[[0, 0], [0.6, 1]], front=True)], twist=True),
 S('On the other side, there was nothing.', 'Na druhej strane nebolo nič.', 'village', [dict(type='flowers', x=0.5, y=0.9, s=0.9, n=9, grow=1, front=True)], cam=[[0, [0.5, 0.75, 1.6]], [1, [0.5, 0.65, 1.6]]]),
 S('I knew about your crack. So I planted seeds on your side. Every day, you watered them.', 'Vedel som o tvojej pukline. Tak som na tvoju stranu zasadil semienka. Každý deň si ich polieval.', 'village', carrier(0.55, [[0, 0], [1, 2]], mood='normal') + [dict(type='flowers', x=0.5, y=0.92, s=0.9, n=9, grow=1, front=True)], tone=REFL_TONE),
]
st2 = dict(slug='cracked_pot', langs=['en', 'sk'], music='Penumbra', cover_scene=7, cover_u=0.7, scenes=c,
  cover={'en': 'the broken pot|did this', 'sk': 'puknutý džbán|urobil toto'},
  reflection=[{'en': 'The thing you are ashamed of may be the very thing that makes life beautiful for someone else.', 'sk': 'To, za čo sa hanbíš, môže byť práve to, čo niekomu inému robí život krajším.'}],
  question={'en': 'What is your crack? Tell me in the comments.', 'sk': 'Aká je tvoja puklina? Napíš to do komentárov.'},
  title={'en': 'The cracked pot was ashamed. Then it saw the path.', 'sk': 'Puknutý džbán sa hanbil. Potom uvidel chodník.'},
  description={'en': 'An old story about a water carrier, two pots and a path of flowers. About the flaws we hide.', 'sk': 'Starý príbeh o nosičovi vody, dvoch džbánoch a chodníku plnom kvetov. O chybách, ktoré skrývame.'},
  hashtags={'en': '#lifelessons #storytime #selflove #animation', 'sk': '#zivotnamudrost #pribeh #motivacia #slovensko'},
  cta={'en': 'Send this to someone who is too hard on themselves.', 'sk': 'Pošli to niekomu, kto je na seba príliš prísny.'})
json.dump(st2, open(os.path.join(HERE, '06_cracked_pot.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- 07: the starfish
KID = lambda x=0.55, **k: P(x, dict(s=0.6, hair_col='#2b211b', top='#2e86c1'), k)
OLD = lambda x=0.2, **k: P(x, dict(hair_col='#cccccc', top='#7d6608'), k)
import random
R = random.Random(4)
SEA = [dict(type='starfish', x=R.uniform(0.05, 0.95), y=R.uniform(0.75, 0.97), s=R.uniform(0.5, 0.8), rot=R.uniform(0, 6), col=R.choice(['#f28c28', '#e74c3c', '#f5b041'])) for _ in range(26)]
sf = [
 S('After a storm, thousands of starfish lay on the beach.', 'Po búrke ležali na pláži tisíce hviezdic.', 'beach', SEA, cam=[[0, [0.5, 0.7, 1.0]], [1, [0.5, 0.8, 1.4]]]),
 S('In the sun, they would all die by noon.', 'Na slnku by do obeda všetky uhynuli.', 'beach', SEA[:12], cam=[0.5, 0.85, 2.2], tone='quiet'),
 S('A boy walked along the water, picked one up and threw it back into the sea.', 'Chlapec kráčal popri vode, jednu zdvihol a hodil ju späť do mora.', 'beach', SEA + [KID([[0, 0.3], [1, 0.55]], walk=1, arms=[[0, 'down'], [0.6, 'up']]), dict(type='starfish', x=[[0, 0.55], [0.6, 0.55], [1, 0.8]], y=[[0, 0.82], [0.6, 0.6], [1, 0.48]], s=0.6, rot=[[0, 0], [1, 6]], front=True)], sfx=[[0.95, 'paper']]),
 S('Then another. And another.', 'Potom ďalšiu. A ďalšiu.', 'beach', SEA + [KID(0.6, arms=[[0, 'down'], [0.3, 'up'], [0.5, 'down'], [0.8, 'up']])]),
 S('An old man stopped and laughed. Boy, there are thousands of them.', 'Starý muž zastal a zasmial sa. Chlapče, veď ich sú tisíce.', 'beach', SEA + [OLD(0.25, talk=1, arms='out'), KID(0.62, look=(-1, 0))], tone='mocking, kind'),
 S('You cannot save them all. What difference does it make?', 'Všetky nezachrániš. Aký to má zmysel?', 'beach', SEA + [OLD(0.25, talk=1, arms='talk')], cam=[0.3, 0.7, 1.8]),
 S('The boy bent down, picked up one more starfish, and threw it into the waves.', 'Chlapec sa zohol, zdvihol ďalšiu hviezdicu a hodil ju do vĺn.', 'beach', SEA + [KID(0.6, arms=[[0, 'down'], [0.6, 'up']]), dict(type='starfish', x=[[0, 0.6], [0.6, 0.6], [1, 0.85]], y=[[0, 0.82], [0.6, 0.6], [1, 0.48]], s=0.6, rot=[[0, 0], [1, 6]], front=True)]),
 S('For this one, it made all the difference.', 'Pre túto jednu to malo obrovský zmysel.', 'beach', [KID(0.55, talk=1, mood='normal'), OLD(0.25, mood='sad')], cam=[0.45, 0.7, 1.6], twist=True, tone='simple, strong'),
 S('The old man said nothing. Then he bent down too.', 'Starý muž nepovedal nič. Potom sa zohol aj on.', 'beach', SEA + [OLD(0.3, arms=[[0, 'down'], [0.7, 'up']]), KID(0.62, arms='up')], tone=REFL_TONE),
]
st3 = dict(slug='starfish', langs=['en', 'sk'], music='Penumbra', cover_scene=4, cover_u=0.5, scenes=sf,
  cover={'en': 'you cannot save them all|so what?', 'sk': 'všetky nezachrániš|tak čo?'},
  reflection=[{'en': 'You cannot fix the whole world. But you can change the world for one person.', 'sk': 'Celý svet nezmeníš. Ale jednému človeku môžeš zmeniť celý svet.'}],
  question={'en': 'Who once picked you up and threw you back into the sea? Tell me in the comments.', 'sk': 'Kto teba kedysi zdvihol a hodil späť do mora? Napíš to do komentárov.'},
  title={'en': 'You cannot save them all. The boy did not care.', 'sk': 'Všetky nezachrániš. Chlapca to nezaujímalo.'},
  description={'en': 'Thousands of starfish on a beach, one boy, and an old man who thinks it makes no difference. A story inspired by Loren Eiseley.', 'sk': 'Tisíce hviezdic na pláži, jeden chlapec a starý muž, ktorý si myslí, že to nemá zmysel. Príbeh podľa Lorena Eiseleyho.'},
  hashtags={'en': '#lifelessons #storytime #kindness #animation', 'sk': '#zivotnamudrost #pribeh #dobrota #slovensko'},
  cta={'en': 'Send this to someone who helps without asking for anything.', 'sk': 'Pošli to niekomu, kto pomáha a nič za to nechce.'})
json.dump(st3, open(os.path.join(HERE, '07_starfish.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(f), len(c), len(sf))

# ---------------- 08: the empty pot (old Chinese folktale)
EMP = lambda x=0.72, **k: P(x, dict(hair='bald', hair_col='#dddddd', top='#9b1c1c', big=1.15), k)
BOYP = lambda x=0.3, **k: P(x, dict(s=0.6, hair_col='#1b1b1b', top='#2e86c1'), k)
def kidf(x, top, hair_col='#1b1b1b', hair='short', **k): return P(x, dict(s=0.6, hair=hair, hair_col=hair_col, top=top), k)
def held_pot(x, full=1.0, s=0.32):
    out = [dict(type='pot', x=x, y=0.79, s=s, front=True)]
    if full: out.append(dict(type='flowers', x=x + 500 * 0.8 / 1080, y=0.757, s=0.8, n=1, grow=full, front=True))
    return out
KIDS = [(0.12, '#e67e22', '#6b3a1a', 'long'), (0.3, '#27ae60', '#1b1b1b', 'short'), (0.48, '#8e44ad', '#c08040', 'long')]
def row(full=1.0, extra=()):
    a, p = [], []
    for x, top, hc, hs in KIDS: a.append(kidf(x, top, hc, hs)); p += held_pot(x, full)
    return a + list(extra), p
r1a, r1p = row(1.0)
e = [
 S('An old emperor had no children, and he needed someone to rule after him.', 'Starý cisár nemal deti a potreboval niekoho, kto bude vládnuť po ňom.', 'square', [EMP(0.5, mood='sad')], cam=[0.5, 0.7, 1.8]),
 S('So he gave every child in the land one seed.', 'Tak dal každému dieťaťu v krajine jedno semienko.', 'square', [EMP(0.72, face=-1, arms='point', talk=1), BOYP(0.3, arms='up'), kidf(0.15, '#e67e22', '#6b3a1a', 'long')], [dict(type='seed', x=0.42, y=0.73, s=0.35)]),
 S('Whoever grows the most beautiful flower in one year will rule after me, he said.', 'Kto do roka vypestuje najkrajší kvet, bude vládnuť po mne, povedal.', 'square', [EMP(0.6, face=-1, talk=1, arms='talk')], [dict(type='flowers', x=0.32, y=0.88, s=0.6, n=5, grow=[[0, 0.3], [0.6, 1]], front=True)], cam=[0.5, 0.74, 1.25]),
 S('One boy planted his seed in a pot and watered it every day.', 'Jeden chlapec zasadil semienko do kvetináča a každý deň ho polieval.', 'village', [BOYP(0.4, arms='out')], [dict(type='pot', x=0.6, y=0.86, s=0.5, front=True)], cam=[0.5, 0.75, 2.0]),
 S('Weeks went by. Nothing grew.', 'Prešli týždne. Nevyrástlo nič.', 'village', [BOYP(0.4, mood='sad')], [dict(type='pot', x=0.6, y=0.86, s=0.5, front=True)], counter={'label': {'en': 'DAYS', 'sk': 'DNÍ'}, 'value': [[0, 1], [1, 60]]}, cam=[0.5, 0.75, 2.0]),
 S('He moved it into better soil. Still nothing.', 'Dal do kvetináča lepšiu zeminu. Stále nič.', 'village', [BOYP(0.4, mood='sad', arms='out')], [dict(type='pot', x=0.6, y=0.86, s=0.5, front=True)], cam=[0.55, 0.78, 2.4]),
 S('A year later, the other children came to the palace with beautiful flowers.', 'Po roku prišli ostatné deti do paláca s nádhernými kvetmi.', 'square', *row(1.0), counter={'label': {'en': 'DAYS', 'sk': 'DNÍ'}, 'value': 365}),
 S('The boy came with an empty pot. He was ashamed.', 'Chlapec prišiel s prázdnym kvetináčom. Hanbil sa.', 'square', [BOYP([[0, 0.15], [0.6, 0.5]], mood='sad', walk=[[0, 1], [0.6, 0]])], [dict(type='pot', x=[[0, 0.15], [0.6, 0.5]], y=0.79, s=0.32, front=True)], cam=[0.5, 0.72, 1.8], tone='gentle, a little sad'),
 S('The emperor walked past every flower and did not smile once.', 'Cisár prešiel okolo všetkých kvetov a ani raz sa neusmial.', 'square', r1a + [EMP([[0, 0.95], [1, 0.62]], face=-1, walk=1, mood='normal')], r1p),
 S('Then he stopped at the empty pot.', 'Potom zastal pri prázdnom kvetináči.', 'square', [BOYP(0.4, mood='sad'), EMP(0.68, face=-1, look=(-1, 0.4))], [dict(type='pot', x=0.4, y=0.79, s=0.32, front=True)], cam=[0.52, 0.72, 2.0]),
 S('The seeds I gave you were cooked. Nothing could grow from them.', 'Semienka, ktoré som vám dal, boli uvarené. Nemohlo z nich vyrásť nič.', 'square', [EMP(0.6, face=-1, talk=1, arms='talk')], [dict(type='seed', x=0.33, y=0.66, s=0.7, n=3, steam=[[0, 0], [0.4, 1]])], twist=True, tone='calm, then revealing'),
 S('You are the only one who brought me the truth. You will rule after me.', 'Si jediný, kto mi priniesol pravdu. Budeš vládnuť po mne.', 'square', [BOYP(0.4, mood='happy', arms='up'), EMP(0.7, face=-1, mood='happy', talk=1)], [dict(type='pot', x=0.4, y=0.79, s=0.32, front=True)], cam=[0.52, 0.72, 1.7], tone=REFL_TONE),
]
st4 = dict(slug='empty_pot', langs=['en', 'sk'], music='Penumbra', cover_scene=9, cover_u=0.6, scenes=e,
  cover={'en': 'he brought an empty pot|and won', 'sk': 'priniesol prázdny kvetináč|a vyhral'},
  reflection=[{'en': 'Sometimes an empty pot takes more courage than the most beautiful flower.', 'sk': 'Niekedy treba na prázdny kvetináč viac odvahy než na najkrajší kvet.'}],
  question={'en': 'When did telling the truth cost you something? Tell me in the comments.', 'sk': 'Kedy ťa pravda niečo stála? Napíš to do komentárov.'},
  title={'en': 'Every child brought a flower. He brought an empty pot.', 'sk': 'Všetky deti priniesli kvet. On priniesol prázdny kvetináč.'},
  description={'en': 'An old Chinese folktale about an emperor, a handful of seeds and the one child who did not fake it. About honesty when it hurts.', 'sk': 'Stará čínska rozprávka o cisárovi, semienkach a jedinom dieťati, ktoré nepodvádzalo. O pravde, aj keď bolí.'},
  hashtags={'en': '#lifelessons #storytime #honesty #animation', 'sk': '#zivotnamudrost #pribeh #motivacia #slovensko'},
  cta={'en': 'Send this to someone who chose the truth.', 'sk': 'Pošli to niekomu, kto si vybral pravdu.'})
json.dump(st4, open(os.path.join(HERE, '08_empty_pot.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
