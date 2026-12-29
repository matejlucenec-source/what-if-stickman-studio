#!/usr/bin/env python3
"""Príbehobox 2027-01-04: Jánošík started as a prison guard (long + 3 Shorts).  python3 janosik_make.py
"Ty" is Juraj Jánošík himself; every event, name and number is from the sources in the item (noviny.sk with historian Diana
Duchoňová SAV, ČT24 2013, en.wikipedia, noviny.sk 2017 + 2018). Thoughts and small scenes in between are told, not documented:
the description says so. No execution and no torture is shown.
STATUS 2026-12-29: did NOT pass the review gate (3 rounds, tension 6/6/6, truth 7/6/7): not in week/sets.json. janosik.json keeps the reviews."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))


def P(kind, x, s=.42, face=1, **k):
    d = dict(kind=kind, x=x, s=s, face=face, **k)
    if 'from_' in d: d['from'] = d.pop('from_')
    return d
GU = lambda x=.3, s=.44, face=1, **k: P('straz', x, s, face, **{'hold': 'halberd', 'arm': [.5, 1.2], **k})          # you as the guard
ZB = lambda x=.3, s=.44, face=1, **k: P('zbojnik', x, s, face, **{'hold': 'valaska', 'arm': [.5, 1.1], **k})       # you as the outlaw
UH = lambda x=.6, s=.44, face=-1, **k: P('uhorcik', x, s, face, **k)
def S(say, set_, cam=(.5, .5, 1.0, 1.14), pup=(), red=None, big=None, sfx=None):
    d = {'say': say, 'set': set_, 'cam': list(cam), 'puppets': list(pup), 'hold': .14}
    if red: d['red'] = red
    if big: d['big'] = [dict(t=t, at=a, x=.5, y=y) for t, a, y in big]
    if sfx: d['sfx'] = sfx
    return d
R = lambda kind, x, y, at=0: dict(kind=kind, x=x, y=y, at=at)

JU = lambda x=.7, s=.48, face=-1, **k: P('zbojnik', x, s, face, **{'hold': None, 'arm': [.2, .3], **k})      # you in court, hands down
L = [
 # 0-3 hook: the question in court, the lie, what is at stake, the promise
 S('Súd sa ťa pýta, kde je tvoj kamarát. Povieš: je mŕtvy.', 'council', (.5, .5, 1.0, 1.3), [P('richtar', .3, .5, 1, arm=[.4, .5], arm2=[1.6, .3], arm_at='@pýta'), JU()], R('candle', .5, .6, 0), big=[('MŔTVY', '@mŕtvy', .2)], sfx=[['knock', '@mŕtvy']]),
 S('Lenže ten kamarát žije. Sedí v tom istom väzení ako ty. Pod cudzím menom.', 'cell', (.5, .5, 1.0, 1.3), [P('uhorcik', .5, .5, 1, arm=[.2, .3])], big=[('ŽIJE', '@žije', .2)], sfx=[['knock', '@žije']]),
 S('Stačí, aby ho niekto spoznal. Volajú ťa Juro Jánošík.', 'forest', (.5, .55, 1.0, 1.25), [ZB(.5, .52, 1)], big=[('JÁNOŠÍK', '@Jánošík', .2)]),
 S('Na konci zistíš, či tvoja lož vydržala. A čo z legendy o tebe je naozaj pravda.', 'cell', (.5, .5, 1.1, 1.0), [ZB(.5, .46, 1, hold=None, arm=[.3, .5])]),
 # 4-7 the court opens
 S('Šestnásty marec tisíc sedemsto trinásť. Súd v Liptovskom Mikuláši. Máš dvadsaťpäť rokov.', 'council', (.5, .5, 1.0, 1.15), [P('richtar', .3, .46, 1), P('richtar', .5, .5, 1), JU(.78, .42)], big=[('16. 3. 1713', '@Šestnásty', .18)]),
 S('Obžaloba hovorí, že si okrádal dobrých a statočných ľudí.', 'council', (.5, .5, 1.1, 1.3), [P('muz', .42, .48, 1, arm=[1.3, .5])], R('letter', .62, .42, '@Obžaloba')),
 S('Vo väzení v Palúdzke medzitým sedí muž, ktorého chytili s tebou. Hovorí si Martin Mravec.', 'cell', (.5, .5, 1.0, 1.25), [UH(.5, .48, 1, arm=[.2, .3], lean=.08)], big=[('MARTIN MRAVEC', '@Martin', .2)]),
 S('Súd netuší, kto to je. Ty to vieš. Poznáte sa už roky.', 'cell', (.5, .5, 1.15, 1.4), [UH(.5, .5, 1, arm=[.2, .3])], big=[('?', '@netuší', .2)]),
 # 8-18 how it began: Bytča
 S('Jeseň tisíc sedemsto desať. Si cisársky vojak a strážiš väzňov na hrade v Bytči.', 'castle', (.5, .5, 1.25, 1.0), [GU(.5, .34, 1, from_=.3, dur=3)], big=[('1710', '@tisíc', .18)]),
 S('Ako mladík si bojoval proti cisárovi. Po prehratej bitke pri Trenčíne ťa vzali k cisárskym.', 'road', (.5, .5, 1.0, 1.15), [GU(.3, .36, 1, lean=.1, from_=.6, dur=3)], R('crack', .7, .45, '@prehratej')),
 S('V cele sedí zbojník Tomáš Uhorčík. Je len o pár rokov starší.', 'cell', (.4, .55, 1.0, 1.25), [UH(.36, .48, 1, arm=[.2, .4], lean=.08)], big=[('UHORČÍK', '@Uhorčík', .2)]),
 S('Nosíš mu jedlo. Rozprávate sa. Stanete sa kamarátmi.', 'cell', (.5, .55, 1.05, 1.3), [GU(.66, .46, -1, arm=[.8, .5], arm2=[1.4, .4], arm_at='@Rozprávate'), UH(.34, .46, 1, arm=[.4, .5], arm2=[1.3, .5], arm_at='@kamarátmi')], R('heart', .5, .34, '@kamarátmi')),
 S('A jednej noci je cela prázdna.', 'cell', (.5, .5, 1.0, 1.35), [], R('candle', .3, .62, 0), sfx=[['knock', '@prázdna']]),
 S('Historici si myslia, že si mu pomohol utiecť.', 'castle', (.5, .55, 1.0, 1.2), [UH(.7, .3, 1, from_=.4, dur=4, walk=True), GU(.3, .36, 1, arm=[.8, .5], arm2=[1.8, .2], arm_at='@utiecť')], R('key', .5, .4, '@pomohol')),
 S('Rodičia ťa z armády vykúpia. Ideš domov do Terchovej.', 'town', (.5, .5, 1.0, 1.15), [P('muz', .62, .36, -1, hold='purse', arm=[.9, .5]), GU(.36, .36, 1, from_=.1, dur=3)], R('purse', .5, .4, '@vykúpia'), big=[('TERCHOVÁ', '@Terchovej', .18)]),
 S('Ale Uhorčík ťa nájde. Má partiu v horách. Pridáš sa.', 'forest', (.5, .55, 1.0, 1.15), [UH(.62, .42, -1, hold='valaska', arm=[.5, 1.1]), ZB(.3, .42, 1, hold=None, arm=[.3, .5], arm2=[1.6, .4], arm_at='@Pridáš'), P('zbojnik', .82, .36, -1, at='@partiu')]),
 S('Na Morave prepadnete kupcov. Ich plátno predáte za sedemdesiat zlatých.', 'road', (.5, .5, 1.0, 1.2), [P('muz', .7, .36, -1, hold='purse', lean=-.15), ZB(.3, .4, 1, from_=.1, dur=1.5, arm2=[2.2, .3], arm_at='@prepadnete')], R('bale', .5, .66, '@plátno'), big=[('70 ZLATÝCH', '@sedemdesiat', .18)]),
 S('Potom sa Uhorčík chce oženiť. Odíde do Klenovca a dá si nové meno.', 'night', (.6, .5, 1.0, 1.3), [UH(.4, .44, 1, from_=.2, dur=3), P('zena', .66, .4, -1)], R('heart', .54, .36, '@oženiť')),
 S('Martin Mravec. Áno, ten muž, čo teraz sedí v Palúdzke.', 'cell', (.5, .5, 1.2, 1.5), [UH(.5, .52, 1, arm=[.2, .3])], big=[('MARTIN MRAVEC', '@Martin', .2)], sfx=[['knock', '@Mravec']]),
 S('Partiu nechá tebe. Máš dvadsaťtri rokov a si kapitán zbojníkov.', 'forest', (.5, .55, 1.0, 1.3), [ZB(.5, .54, 1, arm2=[2.4, .3], arm_at='@kapitán'), P('zbojnik', .2, .4, 1, hold='valaska', arm=[.5, 1.1]), P('zbojnik', .82, .4, -1, hold='valaska', arm=[.5, 1.1])], big=[('KAPITÁN', '@kapitán', .18)]),
 # 20-26 back in court: the defence, the question, the lie
 S('Späť na súde. Obhajca Baltazár Palugyay hovorí: je mladý a pri lúpežiach nikoho nezranil ani nezabil.', 'council', (.5, .5, 1.0, 1.2), [P('richtar', .4, .48, 1, arm=[.4, .5], arm2=[1.5, .4], arm_at='@mladý'), JU(.72, .42)]),
 S('A vinu zvalí na Uhorčíka. Vraj ťa k partii zaviazal prísahou.', 'council', (.5, .5, 1.05, 1.25), [P('richtar', .4, .48, 1, arm=[1.6, .3]), JU(.72, .42)], R('heart', .56, .3, '@prísahou')),
 S('Súd sa spýta: A kde je Uhorčík?', 'council', (.5, .45, 1.2, 1.45), [P('richtar', .5, .5, 1, arm=[.4, .5], arm2=[2.3, .2], arm_at='@kde')], big=[('KDE JE?', '@kde', .2)], sfx=[['knock', '@Uhorčík']]),
 S('Môžeš ukázať na Martina Mravca. Možno by sa to obrátilo proti nemu, nie proti tebe.', 'cell', (.5, .5, 1.1, 1.35), [ZB(.34, .46, 1, hold=None, arm=[.3, .5], arm2=[1.5, .3], arm_at='@ukázať'), UH(.68, .46, -1, arm=[.2, .3])]),
 S('Čo urobíš ty? Povieš pravdu, alebo budeš kryť kamaráta?', 'council', (.5, .5, 1.25, 1.0), [JU(.5, .5, 1)], big=[('?', '@Čo', .2)]),
 S('Povieš: Uhorčík zahynul v Kremnických vrchoch.', 'council', (.6, .5, 1.1, 1.4), [JU(.6, .5, arm=[.3, .5])], big=[('ZAHYNUL', '@zahynul', .2)], sfx=[['ding', '@zahynul']]),
 S('Súd zatiaľ netuší, že Martin Mravec je Uhorčík.', 'cell', (.5, .5, 1.0, 1.3), [UH(.5, .5, 1, arm=[.2, .3])]),
 # 27-29 the objection
 S('Teraz si asi myslíš: no jasné, Jánošík. Bral bohatým a dával chudobným.', 'town', (.5, .5, 1.0, 1.15), [ZB(.4, .44, 1, hold='purse', arm=[.6, .4], arm2=[1.4, .4], arm_at='@dával'), P('zena', .64, .38, -1, arm=[.6, .9], arm2=[1.3, .6], arm_at='@chudobným')], R('purse', .52, .4, '@dával')),
 S('Tak to hovorí legenda. Historička Diana Duchoňová zo Slovenskej akadémie vied hovorí: v prameňoch o tom nie je ani zmienka.', 'desk', (.5, .5, 1.0, 1.25), [P('zena', .42, .46, 1, arm=[.9, .5], arm2=[1.3, .1], arm_at='@ani')], R('letter', .7, .5, '@prameňoch'), big=[('0', '@ani', .2)]),
 S('Pár prsteňov vraj mali dostať dievčatá v Terchovej. Inak ste brali hlavne veci pre seba.', 'town', (.5, .5, 1.0, 1.15), [P('zena', .36, .36, 1, arm=[.6, .9], arm2=[1.4, .5], arm_at='@prsteňov'), ZB(.64, .42, -1, hold='purse', arm=[1.2, .5])], R('purse', .5, .36, '@seba')),
 # 30-38 what the court holds against you
 S('A súd má proti tebe viac. V septembri tisíc sedemsto dvanásť jeden z tvojej partie postrelí farára z Domaniže.', 'road', (.5, .5, 1.0, 1.2), [P('zbojnik', .3, .38, 1, hold='valaska', arm=[.5, 1.1]), P('muz', .66, .36, -1, lean=.3)], R('candle', .5, .3, '@farára'), big=[('1712', '@tisíc', .18)]),
 S('O mesiac farár zomrie. Že si tam bol, nikto nedokázal. Ale obviňujú teba.', 'council', (.5, .55, 1.0, 1.25), [P('richtar', .4, .5, 1, arm2=[2.2, .3], arm_at='@teba'), JU(.7, .44)], big=[('TY?', '@teba', .2)]),
 S('Lúpeže priznáš. Vraždu farára popieraš.', 'council', (.6, .5, 1.1, 1.35), [JU(.6, .5, arm=[.3, .5], arm2=[1.8, .1], arm_at='@popieraš')], big=[('NIE', '@popieraš', .2)]),
 S('Súd vie, že ťa už raz chytili. Na jeseň tisíc sedemsto dvanásť. A čoskoro ťa pustili.', 'cell', (.5, .5, 1.0, 1.2), [ZB(.4, .46, 1, hold=None, from_=.3, dur=3, at='@pustili')], R('key', .7, .42, '@pustili')),
 S('Za teba sa vtedy prihovoril podžupan Pavol Láni. Partia mu vraj predtým dala syr a líščie kožušiny.', 'council', (.55, .55, 1.1, 1.35), [P('richtar', .4, .52, 1, arm=[1.2, .5])], R('cheese', .66, .5, '@syr'), sfx=[['ding', '@syr']]),
 S('Potom prišiel lup, po ktorom sa po tebe začalo pátrať naozaj.', 'forest', (.5, .5, 1.0, 1.3), [ZB(.5, .5, 1, from_=.2, dur=2)], sfx=[['knock', '@naozaj']]),
 S('Pri Garajovom potoku ste prepadli vdovu po dôstojníkovi. Cennosti si skryl pod kmeň.', 'road', (.5, .55, 1.0, 1.2), [P('zena', .66, .4, -1, arm=[.6, .9], arm2=[2.2, .2], arm_at='@vdovu'), ZB(.3, .44, 1, hold='purse', from_=.15, dur=1.5)], R('purse', .5, .74, '@kmeň')),
 S('Kamarát dostal pušku. A ty si si nechal dve parochne.', 'forest', (.5, .5, 1.1, 1.4), [ZB(.36, .5, 1, hold=None, arm=[1.3, .3])], R('wig', .64, .44, '@parochne'), big=[('2 PAROCHNE', '@dve', .18)], sfx=[['ding', '@parochne']]),
 S('Vdova mala známych. Liptovská župa jej musela škodu zaplatiť.', 'council', (.5, .5, 1.0, 1.2), [P('zena', .36, .46, 1, arm=[.6, .9], arm2=[2.3, .2], arm_at='@známych'), P('richtar', .66, .5, -1)], R('purse', .52, .32, '@zaplatiť')),
 # 39-41 the capture
 S('Začiatkom roka tisíc sedemsto trinásť obkľúči dom Martina Mravca v Klenovci asi tridsať ozbrojených mužov.', 'night', (.5, .5, 1.0, 1.3), [P('straz', .12, .36, 1, hold='halberd'), P('straz', .24, .36, 1, hold='halberd', at='@tridsať'), P('straz', .5, .36, -1, hold='halberd', at='@ozbrojených'), P('straz', .62, .36, -1, hold='halberd', at='@mužov')], big=[('30', '@tridsať', .2)], sfx=[['knock', '@obkľúči']]),
 S('Legenda hovorí o starej žene a hrachu pod nohami. Pre to nemáme žiadny doklad.', 'tavern', (.5, .55, 1.0, 1.2), [P('zena', .3, .38, 1, arm=[.6, .9], arm2=[1.6, -.2], arm_at='@hrachu'), ZB(.64, .44, -1, hold=None, lean=-.35)], R('book', .5, .3, '@Legenda')),
 S('Vojaci odvedú teba aj Martina Mravca. Netušia, koho to vlastne majú.', 'cell', (.5, .55, 1.0, 1.3), [ZB(.36, .46, 1, hold=None, arm=[.2, .3]), UH(.64, .46, -1, arm=[.2, .3])], big=[('?', '@Netušia', .2)], sfx=[['knock', '@odvedú']]),
 # 42-46 the night between the two court days, the verdict
 S('Večer po prvom dni súdu. Súd nariadi mučenie, najprv miernejšie, potom tvrdšie.', 'cell', (.5, .5, 1.0, 1.25), [ZB(.5, .46, 1, hold=None, arm=[.2, .3], lean=.2)], R('candle', .76, .6, '@mučenie')),
 S('Chcú mená. Kto ešte bol v partii? Kto vám pomáhal?', 'cell', (.5, .45, 1.2, 1.45), [ZB(.5, .5, 1, hold=None, arm=[.2, .3], lean=.2)], big=[('MENÁ', '@mená', .2)]),
 S('Mená živých kamarátov nepovieš. Vymenuješ len tých, čo sú už mŕtvi.', 'cell', (.5, .5, 1.15, 1.45), [ZB(.5, .5, 1, hold=None, arm=[.2, .3])], R('heart', .7, .36, '@živých'), big=[('MLČÍŠ', '@nepovieš', .2)]),
 S('Sedemnásty marec. Rozsudok: smrť.', 'council', (.5, .5, 1.2, 1.0), [P('richtar', .5, .52, 1, arm=[.4, .5], arm2=[2.3, .5], arm_at='@smrť')], big=[('17. 3.', '@Sedemnásty', .18)], sfx=[['ding', '@smrť']]),
 S('Kedy presne ťa popravili, pramene neuvádzajú jednotne.', 'townnight', (.5, .5, 1.0, 1.1), [], R('candle', .5, .6, 0)),
 # 47-50 the last turn: Martin Mravec
 S('A muž vo väzení, ktorý si hovorí Martin Mravec?', 'cell', (.5, .5, 1.0, 1.3), [UH(.5, .5, 1, arm=[.2, .3])], big=[('?', '@Mravec', .2)]),
 S('Najneskôr v apríli súd vie, kto to je. Súdia Tomáša Uhorčíka.', 'council', (.5, .5, 1.0, 1.2), [P('richtar', .4, .5, 1, arm=[.4, .5], arm2=[2.2, .4], arm_at='@Uhorčíka'), UH(.72, .44, -1, arm=[.2, .3])], big=[('APRÍL', '@apríli', .18)], sfx=[['knock', '@Uhorčíka']]),
 S('Aj jeho odsúdia na smrť.', 'council', (.5, .5, 1.2, 1.0), [P('richtar', .5, .52, 1, arm=[.4, .5], arm2=[2.3, .5], arm_at='@smrť')], sfx=[['ding', '@smrť']]),
 S('Jedna prázdna cela v Bytči. O necelé tri roky dva rozsudky smrti.', 'cell', (.5, .5, 1.1, 1.4), [], R('key', .5, .42, '@cela'), big=[('2', '@dva', .2)]),
 # 51-55 the legend and the question
 S('Takmer o stopäťdesiat rokov napíše Ján Botto báseň Smrť Jánošíkova. Učia ju v škole.', 'desk', (.5, .5, 1.0, 1.15), [P('muz', .4, .46, 1, arm=[1.2, .4])], R('book', .7, .46, '@Smrť'), big=[('1862', '@stopäťdesiat', .2)]),
 S('Ľudové príbehy ti pridajú čarovný opasok, valašku aj dávanie chudobným.', 'forest', (.5, .5, 1.0, 1.2), [ZB(.4, .52, 1, arm2=[2.3, .3], arm_at='@chudobným')], R('valaska', .7, .42, '@valašku')),
 S('Historička to hovorí jednoducho: ľudia chcú mať svojich hrdinov.', 'desk', (.5, .5, 1.0, 1.15), [P('zena', .42, .46, 1, arm=[.9, .5])], R('heart', .7, .4, '@hrdinov')),
 S('V spisoch je iný chlap. Na súde klamal, asi aby kryl kamaráta. A kamaráta to nezachránilo.', 'cell', (.5, .5, 1.0, 1.3), [ZB(.34, .46, 1, hold=None, arm=[.2, .3]), UH(.66, .46, -1, arm=[.2, .3])], R('heart', .5, .36, '@kryl')),
 S('Klamal by si za kamaráta aj ty, keby si vedel, že ho to nezachráni? Napíš to do komentárov.', 'cell', (.6, .5, 1.0, 1.3), [GU(.3, .46), UH(.64, .46, -1)], R('key', .5, .42, '@kamaráta')),
]

SRC = ['https://www.noviny.sk/slovensko/313425-hrdina-alebo-zlodej-janosik-lup-chudobe-nerozdaval-tvrdia-historici',
       'https://www.noviny.sk/zaujimavosti/315506-kratky-proces-narodneho-hrdinu-odsudili-a-popravili-v-priebehu-dvoch-dni',
       'https://www.noviny.sk/zaujimavosti/236958-janosika-zavesili-pre-parochne-ktore-ukradol-vdove',
       'https://www.noviny.sk/zaujimavosti/559199-kto-to-bol-uhorcik-toto-je-pribeh-jedneho-z-najvacsich-zbojnikov-slovenska',
       'https://ct24.ceskatelevize.cz/clanek/svet/janosik-skoncil-na-haku-za-zebro-tak-se-zrodila-legenda-300129',
       'https://en.wikipedia.org/wiki/Juraj_J%C3%A1no%C5%A1%C3%ADk',
       'https://www.zaujimavysvet.sk/juraj-janosik-chcete-vediet-ako-bolo-naozaj/',
       'https://www.teraz.sk/regiony/obec-domaniza-mos-zaujimavosti/272791-clanok.html']
TITLE = 'Jánošík na súde klamal. Kvôli komu?'
LONG = {
 'slug': 'janosik', 'kind': 'long', 'only': 'sk', 'date': '2027-01-04', 'mood': 'tension', 'scenes': L, 'review': [],
 'shorts': ['janosik_klam', 'janosik_syr', 'janosik_parochne'], 'thumb_file': 'janosik_thumb.jpg',
 'title5': [TITLE, 'Jánošík strážil väzňa. Potom väzeň zmizol', 'Jánošík povedal súdu, že jeho kamarát je mŕtvy', 'Z väzenia ho pustili za syr a kožušiny', 'Čo o Jánošíkovi v škole nepovedia'],
 'promise': 'Komu Jánošík na súde klamal do očí, prečo, a ktorá časť legendy je naozaj pravdivá.',
 'better_than': 'Iné videá prerozprávajú legendu alebo suchý životopis; naše ťa postaví do jeho kože od cely v Bytči po súd, kde klame, aby zachránil muža, ktorého kedysi strážil, a ukáže, čo pridali básnici.',
 'turns': [1, 6, 12, 18, 22, 25, 28, 31, 33, 37, 39, 41, 44, 45, 48, 51, 54],
 'choice': 24, 'objection': 27, 'payoff': 48, 'thumb': {'set': 'cell', 'cam': [.5, .5, 1, 1], 'puppets': []}, 'sources': SRC,
 'post': {'sk': {'title': TITLE, 'question': 'Pustil by si väzňa, keby si vedel, kam ťa to dovedie?', 'hashtags': '#jánošík #história #slovensko #terchová #príbeh',
   'description': 'Juraj Jánošík začínal ako cisársky vojak, ktorý na hrade v Bytči strážil väzňa Tomáša Uhorčíka. O dva a pol roka neskôr ich chytili spolu a Jánošík na súde tvrdil, že Uhorčík zahynul v Kremnických vrchoch. Súd vtedy ešte nevedel, že muž chytený s ním pod menom Martin Mravec je Uhorčík. Udalosti, mená a čísla sú z prameňov a z výkladu historikov (zdroje nižšie). Rozhovory a pocity sú dokreslené, nie doložené. Že Jánošík pomohol Uhorčíkovi utiecť, historici považujú za pravdepodobné. Farára z Domaniže postrelil v septembri 1712 iný člen partie; Jánošíkovu účasť nikto nedokázal. Dôvody prepustenia v roku 1712 pramene uvádzajú rôzne (príhovor podžupana Lániho, úplatok). Dátum popravy pramene neuvádzajú jednotne.\n\nZdroje:\n' + '\n'.join(SRC)}}}

def short(slug, angle, title, desc, q, scenes):
    return {'slug': slug, 'kind': 'short', 'only': 'sk', 'pair': 'janosik', 'angle': angle, 'mood': 'tension', 'date': '2027-01-04', 'scenes': scenes,
            'thumb_file': slug + '_thumb.jpg', 'sources': SRC,
            'post': {'sk': {'title': title, 'question': q, 'hashtags': '#jánošík #história #slovensko #shorts', 'description': desc + '\n\nZdroje:\n' + '\n'.join(SRC[:3] + SRC[4:5])}}}

SH = [
 short('janosik_klam', 'shock', 'Jánošík povedal súdu, že jeho kamarát je mŕtvy', 'Na súde v marci 1713 Jánošík tvrdil, že Uhorčík zahynul v Kremnických vrchoch. Uhorčík bol chytený s ním pod menom Martin Mravec; súd to zistil až neskôr. Rozhovory sú dokreslené.', 'Klamal by si za kamaráta?', [
  S('Jánošík povedal súdu, že jeho kamarát je mŕtvy. Pritom ten kamarát sedel v tom istom väzení.', 'council', (.5, .5, 1.0, 1.3), [P('richtar', .3, .48, 1, arm2=[1.6, .3], arm_at='@mŕtvy'), P('zbojnik', .7, .44, -1, arm=[.2, .3])], big=[('MŔTVY?', '@mŕtvy', .2)], sfx=[['knock', '@mŕtvy']]),
  S('Bol to Tomáš Uhorčík. Kedysi ho Jánošík ako vojak strážil v cele v Bytči.', 'cell', (.6, .5, 1.0, 1.3), [GU(.3, .44), UH(.64, .44, -1)], R('key', .5, .42, '@strážil')),
  S('Uhorčík utiekol. Historici si myslia, že mu Jánošík pomohol.', 'castle', (.5, .55, 1.0, 1.2), [UH(.7, .3, 1, from_=.4, dur=3, walk=True)], sfx=[['knock', '@utiekol']]),
  S('Neskôr Uhorčík žil v Klenovci pod iným menom. Martin Mravec.', 'night', (.6, .5, 1.0, 1.3), [UH(.4, .44, 1)], big=[('MARTIN MRAVEC', '@Martin', .2)]),
  S('Začiatkom roka tisíc sedemsto trinásť chytili oboch v jeho dome.', 'night', (.5, .5, 1.0, 1.25), [P('straz', .16, .34, 1, hold='halberd'), P('straz', .3, .34, 1, hold='halberd'), ZB(.64, .4, -1, hold=None)], big=[('1713', '@tisíc', .2)]),
  S('Súd sa pýtal: Kde je Uhorčík? Jánošík odpovedal: zahynul v Kremnických vrchoch.', 'council', (.6, .5, 1.1, 1.4), [ZB(.6, .48, -1, hold=None, arm=[.3, .5])], big=[('ZAHYNUL', '@zahynul', .2)], sfx=[['ding', '@zahynul']]),
  S('Súd zatiaľ netušil, kto je Martin Mravec. Ako dlho lož vydržala, je v dlhom videu.', 'cell', (.5, .5, 1.1, 1.35), [ZB(.34, .44, 1, hold=None), UH(.66, .44, -1)], R('heart', .5, .36, '@lož'))]),
 short('janosik_syr', 'choice', 'Jánošíka pustili z väzenia. Pomohol syr?', 'Na jeseň 1712 Jánošíka zatkli a čoskoro pustili. Za neho sa prihovoril malohontský podžupan Pavol Láni, ktorý podľa prameňov predtým od partie dostal syr a líščie kožušiny (niektoré zdroje spomínajú aj pušku a úplatok).', 'Domov, alebo do hôr?', [
  S('Syr a líščie kožušiny. A zbojník je zrazu z väzenia von.', 'cell', (.5, .55, 1.0, 1.3), [ZB(.4, .46, 1, hold=None, arm=[.2, .3])], R('cheese', .66, .48, '@Syr'), sfx=[['ding', '@Syr']]),
  S('Jeseň tisíc sedemsto dvanásť. Si Juro Jánošík a sedíš v cele.', 'cell', (.5, .5, 1.0, 1.25), [ZB(.5, .46, 1, hold=None, lean=.1)], big=[('1712', '@tisíc', .2)]),
  S('Za teba sa prihovorí Pavol Láni, podžupan Malohontu.', 'council', (.5, .5, 1.0, 1.2), [P('richtar', .46, .5, 1, arm2=[1.4, .6], arm_at='@prihovorí')]),
  S('Partia mu vraj predtým dala dary. Syr a líščie kožušiny.', 'council', (.55, .55, 1.1, 1.35), [P('richtar', .4, .5, 1, arm=[1.2, .5])], R('cheese', .66, .5, '@Syr')),
  S('Dvere sa otvoria. Si voľný. Prešlo ti to.', 'cell', (.5, .5, 1.0, 1.2), [ZB(.4, .46, 1, hold=None, from_=.3, dur=2)], R('key', .7, .42, '@otvoria')),
  S('V horách na teba čaká partia. Doma pokoj a práca.', 'road', (.5, .5, 1.0, 1.15), [ZB(.5, .44, 1, hold=None)]),
  S('Kam pôjdeš ty, domov, alebo do hôr? A kam išiel Jánošík, je v dlhom videu.', 'road', (.5, .5, 1.2, 1.0), [ZB(.5, .48, 1, hold=None, arm=[.3, .5])], big=[('?', '@Kam', .2)])]),
 short('janosik_parochne', 'number', 'Jánošík ukradol dve parochne. Vdova sa nedala', 'Prepadnutie vdovy po dôstojníkovi Schardonovi pri Garajovom potoku medzi Východnou a Važcom: Jánošík si podľa prameňov nechal dve parochne. Vdova sa sťažovala a Liptovská župa jej škodu zaplatila.', 'Čo by si si z lupu nechal ty?', [
  S('Dve. Toľko parochní si Jánošík nechal z jedného lupu.', 'forest', (.5, .5, 1.1, 1.35), [ZB(.36, .48, 1, hold=None, arm=[1.3, .3])], R('wig', .64, .44, '@parochní'), big=[('2', '@Dve', .2)], sfx=[['ding', '@Dve']]),
  S('Pri Garajovom potoku medzi Východnou a Važcom prepadne vdovu po dôstojníkovi.', 'road', (.5, .55, 1.0, 1.2), [P('zena', .66, .4, -1, arm=[.6, .9], arm2=[2.2, .2], arm_at='@vdovu'), ZB(.3, .44, 1, from_=.15, dur=1.5)]),
  S('Cennosti skryje pod kmeň. Kamarát dostane pušku.', 'forest', (.5, .6, 1.0, 1.3), [ZB(.4, .44, 1, hold='purse', arm=[1.6, .2], lean=.25), P('zbojnik', .7, .42, -1, arm=[1.2, .4])], R('purse', .5, .74, '@kmeň')),
  S('A sebe dve parochne. Nie peniaze. Parochne.', 'forest', (.5, .5, 1.15, 1.45), [ZB(.4, .5, 1, hold=None, arm=[1.3, .3])], R('wig', .66, .44, '@Parochne')),
  S('Vdova sa nedá. Cez známych po mužovi sa sťažuje. Liptovská župa jej škodu zaplatí.', 'council', (.5, .5, 1.0, 1.2), [P('zena', .36, .46, 1, arm2=[2.3, .2], arm_at='@sťažuje'), P('richtar', .66, .5, -1)], R('purse', .52, .32, '@zaplatí')),
  S('Neskôr Jánošíka chytia. Má dvadsaťpäť rokov a pred súdom urobí niečo, čo by si nečakal.', 'forest', (.5, .5, 1.0, 1.2), [ZB(.6, .42, 1, from_=.3, dur=2), P('straz', .22, .38, 1, hold='halberd', from_=-.1, dur=3)], sfx=[['knock', '@chytia']]),
  S('Čo urobil a koho tým kryl, je v dlhom videu.', 'cell', (.5, .5, 1.1, 1.3), [ZB(.5, .48, 1, hold=None)], R('wig', .72, .4, '@kryl'))]),
]

if __name__ == '__main__':
    old = os.path.join(D, 'janosik.json')
    if os.path.exists(old): LONG['review'] = json.load(open(old, encoding='utf-8')).get('review', [])
    json.dump(LONG, open(old, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for it in SH: json.dump(it, open(os.path.join(D, it['slug'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', len(L), 'scenes')
