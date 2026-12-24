#!/usr/bin/env python3
"""Writes kbank/07a_universe25.json: John Calhoun's 'mouse utopia' Universe 25 (1968-1973), Kennwerte style
(owner 2026-12-23: "alebo potkany, ktoré sú v klietke"; the real experiment used mice, so the story says mice)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def m(x, y=0.8, s=0.5, **k):
    d = {"type": "rodent", "x": x, "y": y, "s": s, "col": k.pop('col', '#a7a7b0'), "face": k.pop('face', 1)}; d.update(k); return d


def crowd(n, y0=0.78, s=0.42, seed=1, **k):
    out = []
    for j in range(n):
        x = 0.06 + ((j * 0.137 + seed * 0.05) % 0.9); y = y0 + ((j * 0.071) % 0.12)
        out.append(m(round(x, 3), round(y, 3), s, face=1 if j % 2 else -1, walk=j % 3 == 0, **k))
    return out


pellets = {"type": "food", "kind": "pellet", "x": 0.82, "y": 0.86, "s": 1.6, "n": 8}
sc = [
    dict(en="These mice had everything: food, water, safety. And still, every one of them died out.",
         sk="Tieto myši mali všetko: jedlo, vodu aj bezpečie. A predsa všetky vymreli.",
         set="enclosure", set_args={"crowd": [[0, 0.2], [1, 1]]}, actors=crowd(14, mood="sad"), props=[pellets],
         tone="fast, dark hook", cam=[0.5, 0.72, 1.3]),
    dict(en="In 1968, scientist John Calhoun built a paradise for mice.",
         sk="V roku 1968 postavil vedec John Calhoun myšiam raj.",
         set="enclosure", actors=[{"type": "person", "x": 0.75, "y": 0.86, "s": 0.6, "hair": "short", "hair_col": "#555555", "top": "#f2f2f2", "face": -1, "arms": "point"}],
         tone="brisk, curious storyteller"),
    dict(en="Endless food and water. No cats, no cold, and every mouse checked for disease.",
         sk="Jedla a vody, koľko chceli. Žiadne mačky, žiadna zima a každá myš bola zdravá.",
         set="enclosure", actors=[m(0.4, mood="happy", sniff=1)], props=[dict(pellets, x=0.62, glow=True)], tone="warm, inviting", cam=[0.5, 0.74, 1.8]),
    dict(en="He let in just four males and four females.",
         sk="Pustil dnu len štyroch samcov a štyri samice.",
         set="enclosure", actors=[m(0.2 + 0.08 * j, s=0.42, face=1, walk=1, col='#a7a7b0' if j < 4 else '#c9b8a8') for j in range(8)],
         tone="brisk", counter={"label": {"en": "MICE", "sk": "MYŠI"}, "value": 8}),
    dict(en="They multiplied fast. After about a year and a half, there were around 2200.",
         sk="Rýchlo sa množili. Po roku a pol ich bolo asi 2200.",
         set="enclosure", set_args={"crowd": 0.5}, actors=crowd(22), tone="building up, faster",
         counter={"label": {"en": "MICE", "sk": "MYŠI"}, "value": [[0, 8], [1, 2200]]}),
    dict(en="But then, something strange began.",
         sk="Lenže potom sa začalo diať niečo zvláštne.",
         set="enclosure", set_args={"crowd": 0.7}, actors=crowd(18, mood="scared"), tone="tense, a turn", cam=[0.5, 0.74, 1.4]),
    dict(en="Mothers pushed their babies out of the nest, and many pups died.",
         sk="Matky vyháňali mláďatá z hniezda a veľa mláďat uhynulo.",
         set="enclosure", set_args={"crowd": 0.7}, actors=[m(0.35, s=0.6, mood="angry", bite=[[0, 0], [0.3, 1], [0.5, 0]]), m(0.6, s=0.28, face=-1, mood="sad", lie=[[0.5, 0], [0.9, 1]])],
         tone="dark, serious", cam=[0.48, 0.74, 1.8]),
    dict(en="Some males only fought. Others hid and did nothing but eat, sleep and clean their fur.",
         sk="Niektoré samce sa stále bili. Iné sa stiahli do kúta a už len jedli, spali a čistili si srsť.",
         set="enclosure", set_args={"crowd": 0.8}, actors=[m(0.25, s=0.55, mood="angry", bite=[[0, 0], [0.2, 1], [0.35, 0], [0.5, 1], [0.65, 0]]),
                                                            m(0.45, s=0.55, face=-1, mood="angry"), m(0.78, s=0.55, groom=1, face=-1)],
         tone="tense"),
    dict(en="Calhoun called them the beautiful ones.",
         sk="Calhoun ich nazval krásavcami.",
         set="enclosure", actors=[m(0.5, s=0.9, groom=1, glow=True)], tone="ironic, quiet", cam=[0.5, 0.72, 1.9]),
    dict(en="From about day six hundred of the experiment, almost no babies survived.",
         sk="Asi od šesťstého dňa pokusu už takmer žiadne mláďa neprežilo.",
         set="enclosure", set_args={"crowd": 1, "night": 0.4}, actors=crowd(8, mood="sad"), tone="heavy, the twist", twist=True, hold=0.5,
         counter={"label": {"en": "BIRTHS", "sk": "MLÁĎATÁ"}, "value": [[0, 40], [1, 0]]}),
    dict(en="Year after year there were fewer of them, until the last mouse was gone.",
         sk="Myší bolo rok čo rok menej, až kým neuhynula aj posledná.",
         set="enclosure", set_args={"crowd": 1, "night": [[0, 0.4], [1, 0.75]]}, actors=[m(0.5, s=0.6, mood="sad", lie=[[0.4, 0], [0.9, 1]])],
         tone="slow, heavy", counter={"label": {"en": "MICE", "sk": "MYŠI"}, "value": [[0, 2200], [1, 0]]}),
    dict(en="They had everything they needed. Except a reason to do anything.",
         sk="Mali všetko, čo potrebovali. Chýbal im len dôvod niečo robiť.",
         set="enclosure", set_args={"crowd": 1}, actors=[], props=[dict(pellets, x=0.5, glow=True, n=12)],
         tone="slow, clear, the point of the story", cam=[0.5, 0.76, 1.7]),
]
DROP = ['Calhoun called them the beautiful ones.', 'But then, something strange began.']   # owner 2026-12-24: shorter stories (about 45-55 s)
sc = [s for s in sc if s['en'] not in DROP]
for s in sc: s.setdefault('actors', []); s.setdefault('props', []); s.setdefault('cam', [0.5, 0.74, 1.25])

st = dict(
    slug="universe25", langs=["en", "sk"], music="Uprising", tempo=1.18, cover_scene=0, cover_u=0.7,
    cover={"en": "They had everything.|And they all *died*", "sk": "Mali všetko.|A všetky *vymreli*"},
    scenes=sc,
    reflection=[{"en": "Food delivered to the door, a soft sofa, a phone full of fun. Comfort is not the same as a good life.",
                 "sk": "Jedlo ti donesú až k dverám, máš mäkký gauč a mobil plný zábavy. Pohodlie ešte nie je dobrý život."},
                {"en": "Without a goal, even paradise can become a trap.", "sk": "Bez cieľa sa aj raj môže zmeniť na pascu."}],
    question={"en": "What gets you off the sofa? Tell me in the comments.",
              "sk": "Čo ťa vytiahne z gauča? Napíš to do komentárov."},
    title={"en": "They had everything. And still, they all died.", "sk": "Mali všetko. A predsa všetky vymreli."},
    description={
        "en": "In 1968 John Calhoun put four male and four female mice into a disease-free pen with plenty of food and water, 'Universe 25'. "
              "The colony peaked at about 2,200 mice in its 19th month. Then mothers pushed pups out early, males brawled or withdrew, "
              "'the beautiful ones' only ate, slept and groomed, births stopped, and by spring 1973 the population had fallen to zero.\n\n"
              "Sources: Science History Institute, 'Mouse Heaven or Mouse Hell?'; Smithsonian Magazine, 'How Mouse Utopias of the 1960s Led to "
              "Grim Predictions'; Calhoun, J. B. (1973), 'Death squared', Proceedings of the Royal Society of Medicine.",
        "sk": "V roku 1968 pustil John Calhoun štyroch samcov a štyri samice do veľkej ohrady, kde mali dosť jedla a vody a žiadne choroby: "
              "„Universe 25“. Najviac myší, asi 2 200, tam bolo v devätnástom mesiaci. Potom matky vyháňali mláďatá z hniezda, samce sa bili "
              "alebo sa stiahli, „krásavci“ len jedli, spali a čistili sa, takmer žiadne mláďa už neprežilo a na jar 1973 neostala ani jedna myš.\n\n"
              "Zdroje: Science History Institute, „Mouse Heaven or Mouse Hell?“; Smithsonian Magazine; Calhoun, J. B. (1973), „Death squared“."},
    hashtags={"en": "#psychology #experiment #history #animation", "sk": "#psychologia #experiment #historia #pribeh"},
    cta={"en": "Send this to someone who needs a reason to get up.", "sk": "Pošli to niekomu, kto potrebuje dôvod vstať z gauča."})
json.dump(st, open(os.path.join(HERE, '07a_universe25.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
