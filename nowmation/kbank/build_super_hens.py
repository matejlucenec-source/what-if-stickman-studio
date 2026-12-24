#!/usr/bin/env python3
"""Writes kbank/05a_super_hens.json (William Muir's 'super-chicken' experiment, Kennwerte style; owner 2026-12-23)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def hen(x, y=0.86, s=0.62, **k):
    d = {"type": "hen", "x": x, "y": y, "s": s, "face": k.pop('face', 1)}; d.update(k); return d


def sci(x, **k):
    d = {"type": "person", "x": x, "y": 0.86, "s": 0.62, "hair": "short", "hair_col": "#555555", "top": "#f2f2f2", "pants": "#2c3e50",
         "face": k.pop('face', -1)}
    d.update(k); return d


fence = {"type": "fence", "x": 0.5, "y": 0.88, "s": 0.28}
PK = [[0, 0], [0.12, 1], [0.22, 0], [0.34, 1], [0.44, 0], [0.56, 1], [0.66, 0], [0.78, 1], [0.9, 0]]
ordinary = [hen(0.14, s=0.5), hen(0.34, face=-1, s=0.5)]
stars = [hen(0.66, mood='angry', s=0.5), hen(0.86, face=-1, mood='angry', s=0.5)]
walker = hen(0.15, walk=[[0, 1], [0.8, 1], [1, 0]]); walker['x'] = [[0, 0.12], [1, 0.38]]

sc = [
    dict(en="A scientist put only the very best hens together. In the end, just three survived.",
         sk="Vedec dal dokopy len tie najlepšie sliepky. Nakoniec z nich prežili len tri.",
         set="barn", actors=[hen(0.3, mood='angry', peck=PK), hen(0.5, face=-1, mood='sad', lie=[[0, 0], [0.6, 0], [0.8, 1]]),
                             hen(0.7, face=-1, mood='angry', peck=PK)],
         tone="fast, urgent hook, grabbing attention", cam=[0.5, 0.72, 1.6]),
    dict(en="American scientist William Muir wanted hens that would lay more eggs.",
         sk="Americký vedec William Muir chcel sliepky, ktoré by znášali viac vajec.",
         set="barn", actors=[sci(0.75, talk=1), walker], tone="brisk, curious storyteller"),
    dict(en="He took two cages and put nine hens in each.",
         sk="Vzal dve klietky a do každej dal deväť sliepok.",
         set="barn", actors=ordinary + stars, props=[fence], tone="brisk, clear"),
    dict(en="In the first cage: ordinary hens that got along well.",
         sk="V prvej klietke boli obyčajné sliepky, ktoré spolu dobre vychádzali.",
         set="barn", actors=[hen(0.2, mood='happy'), hen(0.42, face=-1, mood='happy'), hen(0.64, mood='happy')],
         tone="light, friendly", cam=[0.42, 0.74, 1.5]),
    dict(en="In the second were only the stars. He picked the hens that laid the most eggs.",
         sk="V druhej boli len hviezdy. Zo všetkých sliepok vybral tie, ktoré zniesli najviac vajec.",
         set="barn", actors=[dict(hen(0.3, flap=[[0, 0], [0.4, 1], [0.7, 0]]), glow=True), hen(0.52, face=-1), hen(0.74, face=-1)],
         tone="proud, building up", counter={"label": {"en": "EGGS", "sk": "VAJCIA"}, "value": [[0, 0], [1, 300]]}),
    dict(en="Then he repeated it with their chicks, generation after generation.",
         sk="Potom to opakoval s ich kuriatkami, generáciu za generáciou.",
         set="barn", actors=ordinary + stars, props=[fence], tone="brisk, time passing",
         counter={"label": {"en": "GENERATION", "sk": "GENERÁCIA"}, "value": [[0, 1], [1, 6]]}),
    dict(en="You would expect the stars to lay the most eggs.",
         sk="Každý by čakal, že hviezdy znesú najviac vajec.",
         set="barn", actors=[sci(0.3, face=1, mood='happy', arms='up'), hen(0.72, face=-1)], tone="confident, then a hint of doubt"),
    dict(en="But in the cage with the stars, something went wrong.",
         sk="Lenže v klietke s hviezdami sa niečo pokazilo.",
         set="barn", actors=[hen(0.3, mood='angry'), hen(0.52, face=-1, mood='scared'), hen(0.74, face=-1, mood='angry')],
         tone="tense, slowing down", cam=[0.52, 0.74, 1.8]),
    dict(en="The best hens fought and pecked at each other.",
         sk="Najlepšie sliepky sa totiž medzi sebou bili a ďobali.",
         set="barn", actors=[hen(0.35, mood='angry', peck=PK), hen(0.55, face=-1, mood='scared', flap=1)],
         tone="tense, dramatic", cam=[0.45, 0.74, 2.2]),
    dict(en="Six of the nine died. The three that survived had almost all their feathers pecked out.",
         sk="Šesť z deviatich uhynulo. Tie tri, ktoré prežili, mali skoro všetko perie vyďobané.",
         set="barn", actors=[hen(0.27, mood='sad', lie=1, s=0.5), hen(0.43, face=-1, mood='sad', s=0.5), hen(0.57, mood='sad', s=0.5),
                             hen(0.73, face=-1, mood='sad', lie=1, s=0.5)], cam=[0.5, 0.76, 1.3],
         tone="heavy, shocked", twist=True, hold=0.6, counter={"label": {"en": "ALIVE", "sk": "NAŽIVE"}, "value": [[0, 9], [1, 3]]}),
    dict(en="And the cage with the ordinary hens? All were fine, and they laid more eggs with every generation.",
         sk="A klietka s obyčajnými sliepkami? Všetky boli v poriadku a s každou generáciou znášali viac vajec.",
         set="barn", actors=[hen(0.3, mood='happy', s=0.5), hen(0.5, face=-1, mood='happy', s=0.5, flap=[[0, 0], [0.5, 1], [0.8, 0]]), hen(0.7, mood='happy', s=0.5)],
         tone="warm surprise", counter={"label": {"en": "EGGS", "sk": "VAJCIA"}, "value": [[0, 150], [1, 400]]}),
    dict(en="Alone, every star was the best. Together, they destroyed each other.",
         sk="Každá hviezda bola sama osebe najlepšia. Spolu sa ale navzájom zničili.",
         set="barn", actors=[hen(0.3, mood='sad', lie=1), hen(0.7, face=-1, mood='sad')], props=[fence],
         tone="slow, clear, the point of the story", cam=[0.5, 0.72, 1.5]),
]
DROP = ['You would expect the stars to lay the most eggs.']   # owner 2026-12-24: shorter stories (about 45-55 s)
sc = [s for s in sc if s['en'] not in DROP]
for s in sc: s.setdefault('actors', []); s.setdefault('props', []); s.setdefault('cam', [0.5, 0.76, 1.6])

st = dict(
    slug="super_hens", langs=["en", "sk"], music="Uprising", tempo=1.18, cover_scene=8, cover_u=0.5,
    cover={"en": "They put the best together.|Only *3* survived", "sk": "Dali dokopy najlepšie.|Prežili len *3*"},
    scenes=sc,
    reflection=[{"en": "It is the same in sport. A football or hockey team full of stars often loses to a team that plays together.",
                 "sk": "Rovnako je to v športe. Futbalové alebo hokejové mužstvo plné hviezd často prehrá s tímom, ktorý hrá spolu."},
                {"en": "And at work? The best team is not the best people, but the ones who help each other.",
                 "sk": "A v práci? Najlepší tím nie sú najlepší ľudia, ale tí, čo si pomáhajú."}],
    question={"en": "Have you ever seen a team of stars fall apart? Tell me in the comments.",
              "sk": "Videl si už, ako sa tím plný hviezd rozpadol? Napíš to do komentárov."},
    title={"en": "He put the 9 best hens together. Only 3 survived.", "sk": "Dal dokopy 9 najlepších sliepok. Prežili len 3."},
    description={
        "en": "Purdue scientist William Muir bred two groups of hens: an ordinary flock that got along, and a flock of only the most "
              "productive hens. After a few generations, six of the nine 'super hens' were dead and the three survivors were pecked bare; "
              "the ordinary flock thrived and laid more eggs every generation (published 1996, Poultry Science).\n\n"
              "Sources: Purdue Alumnus, 'Down with the pecking order'; Margaret Heffernan, TED 2015 'Forget the pecking order at work'; "
              "Wikipedia: Super-chicken model.",
        "sk": "Vedec William Muir z Purdueovej univerzity choval dve skupiny sliepok: obyčajné sliepky, ktoré spolu dobre vychádzali, a skupinu "
              "len z tých, ktoré znášali najviac vajec. Po niekoľkých generáciách šesť z deviatich „supersliepok“ uhynulo a tri, ktoré prežili, "
              "nemali takmer žiadne perie. Obyčajné sliepky sa mali dobre a s každou generáciou znášali viac vajec. Štúdia vyšla v roku 1996 "
              "v časopise Poultry Science.\n\n"
              "Zdroje: Purdue Alumnus, „Down with the pecking order“; Margaret Heffernan, TED 2015; Wikipédia: Super-chicken model."},
    hashtags={"en": "#psychology #teamwork #experiment #animation", "sk": "#psychologia #praca #experiment #pribeh"},
    cta={"en": "Send this to your boss.", "sk": "Pošli to svojmu šéfovi."})
json.dump(st, open(os.path.join(HERE, '05a_super_hens.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
