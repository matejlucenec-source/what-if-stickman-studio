#!/usr/bin/env python3
"""Writes kbank/06a_capuchin.json: Brosnan & de Waal's 'unequal pay' capuchin experiment (Nature 2003), Kennwerte style
(owner 2026-12-23: "2 opice v klietke vedľa seba... na konci vysvetlenie prenesené na človeka: 3000 € kým nezistíš, že kolega má 3700 €")."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
L, R = 0.28, 0.72                       # the two cages


def mon(x, **k):
    d = {"type": "monkey", "x": x, "y": 0.8, "s": 0.78, "face": 1 if x < 0.5 else -1}; d.update(k); return d


def cages():
    return [{"type": "cage", "x": L, "y": 0.8, "s": 0.8, "w": 0.72, "front": True}, {"type": "cage", "x": R, "y": 0.8, "s": 0.8, "w": 0.72, "front": True}]


def hand_to(x, item, side=1, reach=None):
    # the scientist's arm comes in from the edge and stops in front of the cage
    return {"type": "hand", "x": x, "y": 0.64, "s": 0.9, "side": side, "hold": item,
            "reach": reach if reach is not None else [[0, 0], [0.45, 1], [0.8, 1], [1, 0.2]], "front": True}


sc = [
    dict(en="This monkey was happy with its cucumber. Until it saw what its neighbour got.",
         sk="Táto opica bola so svojou uhorkou spokojná. Kým neuvidela, čo dostala jej suseda.",
         set="lab", actors=[mon(L, hold="cucumber", eat=[[0, 1], [0.5, 1], [0.6, 0]], mood="happy", look=[[0, [0.5, 0]], [0.55, [0.5, 0]], [0.6, [1, 0]]]),
                            mon(R, hold="grape", eat=1, mood="happy")],
         props=cages(), tone="fast, punchy hook", cam=[0.5, 0.7, 1.35]),
    dict(en="Two capuchin monkeys sat in cages, side by side.",
         sk="Dve opice kapucínky sedeli v klietkach vedľa seba.",
         set="lab", actors=[mon(L), mon(R)], props=cages(), tone="brisk storyteller"),
    dict(en="Scientists Sarah Brosnan and Frans de Waal gave them a simple job.",
         sk="Vedci Sarah Brosnanová a Frans de Waal im dali jednoduchú úlohu.",
         set="lab", actors=[{"type": "person", "x": 0.5, "y": 0.86, "s": 0.55, "hair": "long", "hair_col": "#6b3a1a", "top": "#f2f2f2", "face": 1, "talk": 1},
                            mon(0.85, s=0.6, face=-1, look=[-0.6, 0])],
         props=[], tone="brisk, curious"),
    dict(en="Hand the scientist a stone, and you get a piece of cucumber.",
         sk="Podaj vedcovi kamienok a dostaneš kúsok uhorky.",
         set="lab", actors=[mon(L, s=0.95, hold=[[0, "stone"], [0.5, "cucumber"]], reach=[[0, 0], [0.4, 1], [0.6, 1], [0.8, 0]], mood="happy")],
         props=[{"type": "cage", "x": L, "y": 0.8, "s": 0.95, "w": 0.72, "front": True}, hand_to(L + 0.3, "cucumber", -1)],
         tone="clear, simple", cam=[0.4, 0.7, 1.6]),
    dict(en="Both monkeys handed over their stones almost every time.",
         sk="Obe kamienok skoro vždy ochotne podali.",
         set="lab", actors=[mon(L, hold="cucumber", eat=[[0, 0], [0.3, 1], [0.6, 0], [0.9, 1]], mood="happy"),
                            mon(R, hold="cucumber", eat=[[0, 1], [0.3, 0], [0.6, 1], [0.9, 0]], mood="happy")],
         props=cages(), tone="brisk, light", counter={"label": {"en": "TRADES", "sk": "VÝMENY"}, "value": [[0, 1], [1, 25]]}),
    dict(en="Then the scientists changed one thing.",
         sk="Potom vedci zmenili jednu vec.",
         set="lab", actors=[mon(L), mon(R)], props=cages(), tone="tense, a turn", cam=[0.5, 0.7, 1.2]),
    dict(en="For the same stone, the neighbour now got a grape.",
         sk="Za ten istý kamienok teraz suseda dostala hrozno.",
         set="lab", actors=[mon(R, s=0.95, hold=[[0, "stone"], [0.5, "grape"]], reach=[[0, 0], [0.4, 1], [0.6, 1], [0.8, 0]], mood="happy", glow=True)],
         props=[{"type": "cage", "x": R, "y": 0.8, "s": 0.95, "w": 0.72, "front": True}, hand_to(R - 0.3, "grape", 1)],
         tone="building up", cam=[0.6, 0.7, 1.6]),
    dict(en="Capuchins like grapes far more than cucumber.",
         sk="Hrozno majú kapucínky oveľa radšej ako uhorku.",
         set="lab", actors=[mon(R, s=1.0, hold="grape", eat=1, mood="happy")], props=[], tone="playful", cam=[0.72, 0.68, 2.0]),
    dict(en="The first monkey handed over its stone, and got cucumber again.",
         sk="Prvá opica podala kamienok a znova dostala uhorku.",
         set="lab", actors=[mon(L, s=0.95, hold=[[0, "stone"], [0.5, "cucumber"]], reach=[[0, 0], [0.4, 1], [0.6, 1], [0.8, 0]],
                                look=[[0, [0.5, 0]], [0.7, [1, -0.2]]])],
         props=[{"type": "cage", "x": L, "y": 0.8, "s": 0.95, "w": 0.72, "front": True}, hand_to(L + 0.3, "cucumber", -1)],
         tone="tense, slower", cam=[0.4, 0.7, 1.6]),
    dict(en="It threw the cucumber straight back at the scientist.",
         sk="Uhorku hodila vedcovi rovno späť.",
         set="lab", actors=[mon(L, s=1.0, hold="cucumber", throw=[[0, 0], [0.5, 1]], mood="angry", jump=[[0.5, 0], [1, 1]])],
         props=[{"type": "food", "kind": "cucumber", "s": 1.4, "x": [[0, -1], [0.55, -1], [0.56, L + 0.1], [0.85, 1.05]], "y": [[0.55, 0.5], [0.7, 0.4], [0.85, 0.5]],
                 "front": True}],
         tone="explosive, the twist", twist=True, hold=0.4, cam=[0.45, 0.68, 1.6]),
    dict(en="The same cucumber it had happily eaten a minute ago.",
         sk="Tú istú uhorku, ktorú pred chvíľou s radosťou jedla.",
         set="lab", actors=[mon(L, s=1.0, mood="angry", bang=1)], props=[{"type": "food", "kind": "cucumber", "x": 0.62, "y": 0.8, "s": 1.5, "glow": True}],
         tone="ironic, slower", cam=[0.42, 0.7, 1.6]),
    dict(en="And when the neighbour got grapes for nothing, the first monkey handed over its stone only once in five times.",
         sk="A keď suseda dostávala hrozno úplne zadarmo, prvá opica podala kamienok už len raz z piatich.",
         set="lab", actors=[mon(L, mood="angry", look=[1, 0]), mon(R, hold="grape", eat=1, mood="happy")],
         props=cages() + [{"type": "card", "x": 0.5, "y": 0.4, "s": 0.8, "text": "1 / 5", "sub": {"en": "STONES GIVEN", "sk": "PODANÉ KAMIENKY"}}],
         tone="factual, firm"),
    dict(en="The cucumber never changed. Only what it saw next to it did.",
         sk="Uhorka sa vôbec nezmenila. Zmenilo sa len to, čo videla vedľa seba.",
         set="lab", actors=[], props=[{"type": "food", "kind": "cucumber", "x": 0.38, "y": 0.8, "s": 2.4}, {"type": "food", "kind": "grape", "x": 0.64, "y": 0.8, "s": 2.4, "glow": True}],
         tone="slow, clear, the point of the story", cam=[0.5, 0.72, 1.8]),
]
DROP = ['The same cucumber it had happily eaten a minute ago.', 'Capuchins like grapes far more than cucumber.']   # owner 2026-12-24: shorter stories (about 45-55 s)
sc = [s for s in sc if s['en'] not in DROP]
for s in sc: s.setdefault('actors', []); s.setdefault('props', []); s.setdefault('cam', [0.5, 0.72, 1.25])

st = dict(
    slug="capuchin_pay", langs=["en", "sk"], music="Uprising", tempo=1.18, cover_scene=8, cover_u=0.6,
    cover={"en": "Less pay.|Watch her *revenge*", "sk": "Menej peňazí.|Pozri jej *pomstu*"},
    scenes=sc,
    reflection=[{"en": "You are happy with 3000 euros a month. Until you find out your colleague gets 3700.",
                 "sk": "Si spokojný s platom 3000 eur. Kým nezistíš, že kolega má 3700."},
                {"en": "You love your car. Until the neighbour buys a better one.",
                 "sk": "Tešíš sa zo svojho auta. Kým si sused nekúpi lepšie."}],
    question={"en": "When did you last feel like the monkey with the cucumber? Tell me in the comments.",
              "sk": "Kedy si sa naposledy cítil ako opica s uhorkou? Napíš to do komentárov."},
    title={"en": "Same work, a worse reward. Watch what the monkey does.", "sk": "Rovnaká práca, horšia odmena. Pozri, čo urobí opica."},
    description={
        "en": "In 2003 Sarah Brosnan and Frans de Waal let pairs of capuchin monkeys trade a token for food. With equal pay (cucumber for both) "
              "95% of trades went through; when the partner got a grape for the same work, 60%; when the partner got a grape for no work at all, "
              "only 20%. In a famous later video a capuchin throws its cucumber back at the researcher.\n\n"
              "Sources: Brosnan & de Waal, 'Monkeys reject unequal pay', Nature 425 (2003); Emory Report, 29 Sept 2003; Frans de Waal, TED 2011 "
              "'Moral behavior in animals'.",
        "sk": "V roku 2003 nechali Sarah Brosnanová a Frans de Waal dvojice opíc kapucínok vymieňať kamienok za jedlo. Keď obe dostávali uhorku, "
              "kamienok podali v 95 % prípadov. Keď suseda dostala za tú istú prácu hrozno, už len v 60 %. A keď dostala hrozno úplne zadarmo, "
              "len v 20 %. Na známom videu z neskoršieho pokusu opica hodí uhorku vedcovi späť.\n\n"
              "Zdroje: Brosnan & de Waal, „Monkeys reject unequal pay“, Nature 425 (2003); Emory Report, 29. 9. 2003; Frans de Waal, TED 2011."},
    hashtags={"en": "#psychology #experiment #money #animation", "sk": "#psychologia #experiment #peniaze #pribeh"},
    cta={"en": "Send this to the colleague who always compares salaries.", "sk": "Pošli to kolegovi, ktorý stále porovnáva platy."})
json.dump(st, open(os.path.join(HERE, '06a_capuchin.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
