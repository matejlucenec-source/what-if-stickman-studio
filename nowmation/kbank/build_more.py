"""Two more Kennwerte-style experiment stories (people only). python3 kbank/build_more.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def P(x, **k):
    d = dict(type='person', x=x, y=0.86, s=0.8, hair='short', hair_col='#3b2a20', top='#5a6f8a', face=1); d.update(k); return d
def P2(x, base, k): b = dict(base); b.update(k); return P(x, **b)
def S(en, sk, set, actors, props=(), **k):
    d = dict(en=en, sk=sk, set=set, actors=list(actors), props=list(props)); d.setdefault('tone', 'lively storyteller'); d.update(k); return d
CTR = lambda v, en='MINUTES', sk='MINÚTY': {'label': {'en': en, 'sk': sk}, 'value': v}

# ---------------- 03 marshmallow (Mischel, Stanford ~1970; Kidd et al., Rochester 2012)
KID = lambda **k: P2(0.34, dict(s=0.55, hair_col='#7a4a1a', top='#e0a030'), k)
ADULT = lambda x=0.78, **k: P2(x, dict(top='#ffffff', hair_col='#555555', tie='#2a4a7a'), k)
TABLE = [dict(type='treat', x=0.62, y=0.69, s=0.7, n=1, front=True)]
m = [
 S('Stanford, around 1970. A four-year-old sits alone at a table.', 'Stanford, okolo roku 1970. Štvorročné dieťa sedí samo pri stole.', 'classroom', [KID()], TABLE, counter={'label': {'en': 'YEAR', 'sk': 'ROK'}, 'value': 1970}),
 S('In front of it lies one marshmallow.', 'Pred ním leží jeden cukrík.', 'classroom', [KID(look=(0, 0.6))], TABLE, cam=[0.5, 0.66, 1.8]),
 S('A researcher says: you can eat it now. Or wait until I come back, and you get two.', 'Výskumník povie: môžeš ho zjesť hneď. Alebo počkaj, kým sa vrátim, a dostaneš dva.', 'classroom', [KID(look=(1, -0.3)), ADULT(talk=1, arms='talk')], TABLE),
 S('Then he leaves the room.', 'Potom odíde z miestnosti.', 'classroom', [KID(look=(1, 0)), ADULT([[0, 0.78], [1, 1.25]], walk=1)], TABLE, sfx=[[0.8, 'door']]),
 S('One minute. The child stares at the sweet.', 'Jedna minúta. Dieťa hľadí na cukrík.', 'classroom', [KID(look=(0, 0.7))], TABLE + [dict(type='clock', x=0.82, y=0.3, s=0.8, m=[[0, 0], [1, 1]])], counter=CTR([[0, 0], [1, 1]])),
 S('Five minutes. It covers its eyes.', 'Päť minút. Zakryje si oči.', 'classroom', [KID(arms='up', mood='closed')], TABLE + [dict(type='clock', x=0.82, y=0.3, s=0.8, m=[[0, 1], [1, 5]])], counter=CTR([[0, 1], [1, 5]])),
 S('Ten minutes. It sings, it kicks the table, it smells the marshmallow.', 'Desať minút. Spieva si, kope do stola, ovonia cukrík.', 'classroom', [KID(talk=1, mood='sad')], TABLE + [dict(type='clock', x=0.82, y=0.3, s=0.8, m=[[0, 5], [1, 10]])], counter=CTR([[0, 5], [1, 10]])),
 S('Most children ate it before the time was up.', 'Väčšina detí cukrík zjedla skôr, než čas uplynul.', 'classroom', [KID(talk=0.6)], [dict(type='treat', x=0.62, y=0.69, s=0.7, n=1, front=True, gone=[[0, 0], [0.5, 1]])], tone='matter of fact'),
 S('For years people said: the children who waited do better in life. Willpower is everything.', 'Roky sa hovorilo: deti, ktoré počkali, sú v živote úspešnejšie. Všetko je o vôli.', 'classroom', [], [dict(type='card', x=0.5, y=0.5, s=1.0, text={'en': 'WILLPOWER?', 'sk': 'VÔĽA?'}, sub={'en': 'THE OLD ANSWER', 'sk': 'STARÁ ODPOVEĎ'})], cam=[0.5, 0.48, 1.3]),
 S('But in 2012, scientists in Rochester changed one thing.', 'No v roku 2012 vedci v Rochesteri zmenili jednu vec.', 'classroom', [KID(), ADULT(talk=1)], TABLE, counter={'label': {'en': 'YEAR', 'sk': 'ROK'}, 'value': 2012}, twist=True),
 S('Before the test, the adult promised some children new crayons, and then did not bring them.', 'Pred pokusom dospelý niektorým deťom sľúbil nové pastelky. A potom ich nepriniesol.', 'classroom', [KID(mood='sad'), ADULT(arms='out', hold='envelope')], []),
 S('Those children waited about three minutes. The children whose promise was kept waited about twelve.', 'Tie deti čakali asi tri minúty. Deti, ktorým sľub dodržali, čakali asi dvanásť.', 'classroom', [], [dict(type='card', x=0.5, y=0.5, s=1.0, text='3 : 12', sub={'en': 'MINUTES', 'sk': 'MINÚT'})], cam=[0.5, 0.48, 1.3]),
]
st = dict(slug='marshmallow_trust', langs=['en', 'sk'], music='Penumbra', cover_scene=6, cover_u=0.5, scenes=m,
  cover={'en': 'one sweet now|or two later?', 'sk': 'jeden cukrík hneď|alebo dva neskôr?'},
  reflection=[{'en': 'Maybe waiting is not only about willpower. It is about whether you believe the promise.', 'sk': 'Možno čakanie nie je len o vôli. Je o tom, či veríš sľubu.'},
              {'en': 'Children who were let down simply took what they could get.', 'sk': 'Deti, ktoré už raz sklamali, si jednoducho vzali, čo mohli.'}],
  question={'en': 'Whose promise do you no longer believe? Tell me in the comments.', 'sk': 'Komu už neveríš, keď ti niečo sľúbi? Napíš to do komentárov.'},
  title={'en': 'One sweet now or two later? The famous test had a twist.', 'sk': 'Jeden cukrík hneď, alebo dva neskôr? Slávny pokus mal háčik.'},
  description={'en': 'The Stanford marshmallow test (Walter Mischel, around 1970) and the 2012 Rochester follow-up (Kidd, Palmeri & Aslin) that showed trust changes how long children wait.\n\nSources: Mischel, Ebbesen & Zeiss 1972 (J. Personality and Social Psychology); Kidd, Palmeri & Aslin 2013 (Cognition); Watts, Duncan & Quan 2018 (Psychological Science).',
               'sk': 'Slávny marshmallow test zo Stanfordu (Walter Mischel, okolo roku 1970) a pokus z Rochestru z roku 2012, ktorý ukázal, že dôvera mení, ako dlho deti vydržia čakať.\n\nZdroje: Mischel, Ebbesen & Zeiss 1972; Kidd, Palmeri & Aslin 2013 (Cognition); Watts, Duncan & Quan 2018 (Psychological Science).'},
  hashtags={'en': '#psychology #experiment #trust #animation', 'sk': '#psychologia #experiment #dovera #pribeh'},
  cta={'en': 'Send this to someone who always keeps their word.', 'sk': 'Pošli to niekomu, kto vždy dodrží slovo.'})
json.dump(st, open(os.path.join(HERE, '03_marshmallow.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- 04 good samaritan (Darley & Batson, Princeton 1973)
STU = lambda x=0.5, **k: P2(x, dict(top='#3a5a8a', hair_col='#2b211b'), k)
PROF = lambda x=0.25, **k: P2(x, dict(top='#5a4a3a', hair_col='#888888', tie='#7a1f1f'), k)
LYING = dict(type='person', x=0.62, y=0.88, s=0.8, rot=-1.45, hair='short', hair_col='#555555', top='#6a6a5a', mood='closed', face=1)
DOOR = [dict(type='doorway', x=0.62, y=0.86, s=0.9)]
g = [
 S('Princeton, 1973. Young men are studying to become priests.', 'Princeton, rok 1973. Mladí muži študujú, aby sa stali kňazmi.', 'classroom', [STU(0.35), STU(0.6, top='#5a3a6a'), PROF(0.85, face=-1)], counter={'label': {'en': 'YEAR', 'sk': 'ROK'}, 'value': 1973}),
 S('Each one has to give a short talk in another building.', 'Každý má predniesť krátku reč v inej budove.', 'classroom', [STU(0.55), PROF(talk=1, arms='talk')]),
 S('Some of them are told to talk about the Good Samaritan, the man who helped a stranger lying on the road.', 'Niektorí majú hovoriť o milosrdnom Samaritánovi. O mužovi, ktorý pomohol cudziemu človeku ležiacemu pri ceste.', 'classroom', [STU(0.55, look=(0, 0.6))], [dict(type='headline', x=0.5, y=0.45, s=0.8, text={'en': 'The Good Samaritan', 'sk': 'Milosrdný Samaritán'}, src='Lk 10, 25-37')]),
 S('Then the professor looks at his watch. You are late. Hurry.', 'Potom sa profesor pozrie na hodinky. Meškáte. Ponáhľajte sa.', 'classroom', [STU(0.6, mood='scared'), PROF(talk=1, arms='point')], [dict(type='clock', x=0.82, y=0.3, s=0.8, m=[[0, 0], [1, 8]])], tone='urgent'),
 S('The student runs across the campus.', 'Študent beží cez areál univerzity.', 'square', [STU([[0, 0.05], [1, 0.9]], walk=1.6)], sfx=[[0.1, 'heart']], tone='fast'),
 S('In a doorway, a man lies slumped. He coughs and groans.', 'Vo vchode leží schúlený muž. Kašle a stoná.', 'square', [LYING], DOOR, cam=[0.62, 0.8, 2.2], tone='quiet'),
 S('The student is about to give a talk about helping a stranger.', 'Študent ide predniesť reč o tom, ako pomôcť cudziemu človeku.', 'square', [LYING, STU([[0, 0.1], [1, 0.4]], walk=1)], DOOR),
 S('And he walks past.', 'A prejde okolo.', 'square', [LYING, STU([[0, 0.45], [1, 0.95]], walk=1.6)], DOOR, twist=True, tone='slow, heavy'),
 S('Some even stepped over the man.', 'Niektorí cez muža dokonca prekročili.', 'square', [LYING, STU([[0, 0.4], [1, 0.85]], walk=1.6, top='#5a3a6a')], DOOR),
 S('Of those who were in a hurry, only one in ten stopped.', 'Z tých, ktorí sa ponáhľali, zastavil len jeden z desiatich.', 'classroom', [], [dict(type='card', x=0.5, y=0.5, s=1.0, text='1 / 10', sub={'en': 'IN A HURRY', 'sk': 'V ZHONE'})], cam=[0.5, 0.48, 1.3]),
 S('Of those who had time, six in ten helped.', 'Z tých, ktorí mali čas, pomohlo šesť z desiatich.', 'classroom', [], [dict(type='card', x=0.5, y=0.5, s=1.0, text='6 / 10', sub={'en': 'WITH TIME', 'sk': 'S ČASOM'})], cam=[0.5, 0.48, 1.3]),
 S('What the talk was about made almost no difference.', 'O čom mali hovoriť, nehralo takmer žiadnu rolu.', 'square', [LYING, STU(0.3, mood='sad')], DOOR),
]
st2 = dict(slug='good_samaritan', langs=['en', 'sk'], music='Penumbra', cover_scene=7, cover_u=0.4, scenes=g,
  cover={'en': 'on his way to preach kindness|he walked past', 'sk': 'išiel kázať o pomoci|a prešiel okolo'},
  reflection=[{'en': 'We like to think we are good people. Often we are just people with time.', 'sk': 'Radi si myslíme, že sme dobrí ľudia. Často sme len ľudia, ktorí majú čas.'},
              {'en': 'The hurry decides more than our values.', 'sk': 'Zhon rozhoduje viac ako naše hodnoty.'}],
  question={'en': 'When did you walk past someone because you were in a hurry? Tell me in the comments.', 'sk': 'Kedy si prešiel okolo niekoho, lebo si sa ponáhľal? Napíš to do komentárov.'},
  title={'en': 'They were going to preach about helping. Then they walked past.', 'sk': 'Išli kázať o pomoci druhým. Potom prešli okolo.'},
  description={'en': 'The Good Samaritan experiment (John Darley & Daniel Batson, Princeton, 1973): seminary students in a hurry mostly walked past a man in need, even when they were about to talk about helping.\n\nSource: Darley & Batson 1973, "From Jerusalem to Jericho", Journal of Personality and Social Psychology 27(1).',
               'sk': 'Pokus o milosrdnom Samaritánovi (John Darley a Daniel Batson, Princeton, 1973): študenti teológie v zhone väčšinou prešli okolo človeka v núdzi, hoci išli hovoriť práve o pomoci.\n\nZdroj: Darley & Batson 1973, „From Jerusalem to Jericho“, Journal of Personality and Social Psychology 27(1).'},
  hashtags={'en': '#psychology #experiment #kindness #animation', 'sk': '#psychologia #experiment #dobrota #pribeh'},
  cta={'en': 'Send this to someone who always finds time for others.', 'sk': 'Pošli to niekomu, kto má vždy čas na druhých.'})
json.dump(st2, open(os.path.join(HERE, '04_samaritan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(m), len(g))
