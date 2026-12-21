"""Kennwerte-style experiment story: the Asch conformity experiment (1951). python3 kbank/build_asch.py -> kbank/02_asch.json"""
import json, os
def P(x, **k):
    d = dict(type='person', x=x, y=0.86, s=0.42, hair='short', hair_col='#3b2a20', top='#5a6f8a', face=1); d.update(k); return d
ROW = lambda **k: [P(0.07 + i * 0.112, top=['#5a6f8a', '#7a5a3a', '#5a7a4a', '#6a4a6a', '#3a5a6a', '#7a6a3a', '#4a4a6a'][i], hair_col=['#3b2a20', '#111111', '#7a5a2a', '#2b211b', '#5a3a1a', '#111111', '#4a3a2a'][i], **k) for i in range(7)]
HERO = lambda x=0.89, **k: P(x, top='#b0412e', hair_col='#2b211b', **k)
CARD = lambda m=None: dict(type='linecard', x=0.5, y=0.38, s=0.75, mark=m)
def S(en, sk, actors, props=(), **k):
    d = dict(en=en, sk=sk, set='classroom', actors=list(actors), props=list(props)); d.setdefault('tone', 'calm, curious storyteller')
    if len(actors) > 3: d['cam'] = [[0, [0.2, 0.73, 2.1]], [1, [0.8, 0.73, 2.1]]]   # pan along the row
    d.update(k); return d
sc = [
 S('In 1951, a young man walks into a room at an American college.', 'V roku 1951 vojde mladý muž do miestnosti na americkej univerzite.', [HERO(walk=1, x=[[0, 0.8], [1, 0.55]])], cam=[0.62, 0.72, 2.0], counter={'label': {'en': 'YEAR', 'sk': 'ROK'}, 'value': 1951}),
 S('He thinks he is taking part in a simple test of eyesight.', 'Myslí si, že ide na jednoduchý test zraku.', [HERO(mood='normal', look=(-0.3, -0.3))]),
 S('Seven other students are already sitting at the table.', 'Pri stole už sedí sedem ďalších študentov.', ROW() + [HERO()]),
 S('What he does not know: all seven work for the scientist.', 'Čo nevie: všetkých sedem pracuje pre vedca.', ROW(mood='evil') + [HERO()], tone='quiet, a secret'),
 S('The task is easy. Which line on the right is as long as the one on the left?', 'Úloha je jednoduchá. Ktorá čiara vpravo je rovnako dlhá ako tá vľavo?', [], [CARD()], cam=[0.5, 0.4, 1.4]),
 S('The answer is obvious. It is B.', 'Odpoveď je jasná. Je to B.', [], [CARD('B')], cam=[0.5, 0.4, 1.4]),
 S('The first student says: A.', 'Prvý študent povie: A.', ROW() + [HERO(mood='normal')], [dict(type='bubble_txt', x=0.07, y=0.64, s=0.55, text='A')], tone='matter of fact'),
 S('The second one: A. The third one: A.', 'Druhý: A. Tretí: A.', ROW() + [HERO(mood='sad')], [dict(type='bubble_txt', x=0.182, y=0.64, s=0.55, text='A'), dict(type='bubble_txt', x=0.294, y=0.64, s=0.55, text='A')], tone='building tension'),
 S('All seven say A.', 'Všetkých sedem povie A.', ROW() + [HERO(mood='scared')], [dict(type='bubble_txt', x=0.07 + i * 0.112, y=0.64, s=0.5, text='A') for i in range(7)], sfx=[[0.6, 'heart']], tone='tense', cam=[[0, [0.2, 0.73, 1.9]], [1, [0.75, 0.73, 1.9]]]),
 S('Now it is his turn. Everyone is looking at him.', 'Teraz je na rade on. Všetci sa naňho pozerajú.', ROW(look=(1, 0)) + [HERO(mood='scared', tear=True)], tone='slow, tense', cam=[[0, [0.5, 0.73, 1.6]], [1, [0.86, 0.74, 2.6]]]),
 S('He knows the answer is B.', 'Vie, že správna odpoveď je B.', [], [CARD('B')], cam=[0.5, 0.4, 1.4]),
 S('And he says: A.', 'A povie: A.', ROW() + [HERO(mood='sad', talk=1)], [dict(type='bubble_txt', x=0.89, y=0.64, s=0.55, text='A')], cam=[0.84, 0.74, 2.6], twist=True, hold=0.9, tone='quiet, heavy, a pause before'),
 S('Asch repeated the test with many people.', 'Asch ten pokus zopakoval s mnohými ľuďmi.', ROW() + [HERO()], counter={'label': {'en': 'PEOPLE', 'sk': 'ĽUDÍ'}, 'value': [[0, 1], [1, 123]]}),
 S('Three out of four went along with the wrong answer at least once.', 'Traja zo štyroch aspoň raz zopakovali nesprávnu odpoveď.', [], [dict(type='card', x=0.5, y=0.5, s=1.0, text='3 / 4', sub={'en': 'WENT ALONG', 'sk': 'SA PRIDALI'})], cam=[0.5, 0.48, 1.3]),
 S('But when just one other person said B, almost everyone told the truth again.', 'Ale keď len jeden ďalší človek povedal B, takmer všetci opäť povedali pravdu.', ROW(mood='normal')[:6] + [P(0.742, top='#2e7d4f', mood='normal')] + [HERO(mood='normal')], [dict(type='bubble_txt', x=0.742, y=0.64, s=0.55, text='B'), dict(type='bubble_txt', x=0.89, y=0.64, s=0.55, text='B')], tone='hopeful turn'),
]
st = dict(slug='asch_lines', langs=['en', 'sk'], music='Penumbra', cover_scene=11, cover_u=0.5,
  cover={'en': 'he knew the answer|and lied', 'sk': 'vedel odpoveď|a klamal'},
  scenes=sc,
  reflection=[{'en': 'We rarely lie because we are bad. We lie because we do not want to stand alone.', 'sk': 'Neklameme preto, že sme zlí. Klameme, lebo nechceme stáť sami.'},
              {'en': 'And sometimes one voice is all it takes.', 'sk': 'A niekedy stačí jediný hlas.'}],
  question={'en': 'When did you agree with everyone, even though you knew they were wrong? Tell me in the comments.', 'sk': 'Kedy si súhlasil so všetkými, hoci si vedel, že nemajú pravdu? Napíš to do komentárov.'},
  title={'en': 'He knew the right answer. Then he said the wrong one.', 'sk': 'Vedel správnu odpoveď. Napriek tomu povedal zlú.'},
  description={'en': 'In 1951 psychologist Solomon Asch asked students a simple question about lines. Seven of them were secretly told to answer wrong. What the eighth one did is what most of us do.\n\nSource: Asch, S. E. (1951/1956), studies of independence and conformity; summary: Simply Psychology, Britannica.',
               'sk': 'V roku 1951 psychológ Solomon Asch položil študentom jednoduchú otázku o čiarach. Siedmi z nich mali tajne odpovedať zle. To, čo urobil ôsmy, robí väčšina z nás.\n\nZdroj: Asch, S. E. (1951/1956), pokusy o nezávislosti a prispôsobení sa; zhrnutie: Simply Psychology, Britannica.'},
  hashtags={'en': '#psychology #experiment #lifelessons #animation', 'sk': '#psychologia #experiment #zivotnamudrost #pribeh'},
  cta={'en': 'Send this to someone who always says what they think.', 'sk': 'Pošli to niekomu, kto vždy povie, čo si myslí.'})
json.dump(st, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '02_asch.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(sc))
