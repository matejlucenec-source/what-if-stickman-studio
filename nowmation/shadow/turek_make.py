#!/usr/bin/env python3
"""Príbehobox 2027-01-04: Kempelen's chess Turk, told from inside the box (long + 3 Shorts).  python3 turek_make.py
"Ty" is the hidden chess player: over 84 years several men sat in the box, the first ones are unknown; the video says so.
Every event, date, name and number is from the sources in the item (en.wikipedia Mechanical Turk with Standage/Levitt/Allen,
history.com, discovermagazine, spectator.sme.sk, Deutsches Museum). Small scenes in between are told, not documented: the
description says so. Where the old accounts differ (Napoleon 1809), the script says so aloud.
STATUS 2026-12-30: did NOT pass the review gate (3 rounds, tension 6/6/6, truth 6/6/7, twist 6/7/6): not in week/sets.json. turek.json keeps the reviews."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))


def P(kind, x, s=.42, face=1, **k):
    d = dict(kind=kind, x=x, s=s, face=face, **k)
    if 'from_' in d: d['from'] = d.pop('from_')
    return d
TU = lambda x=.6, s=.52, face=-1, **k: P('turek', x, s, face, **{'arm': [.9, .6], **k})           # the automaton on its cabinet
TY = lambda x=.46, s=.46, face=-1, **k: P('muz', x, s, face, **{'sit': True, 'lean': .15, 'arm': [1.4, .6], **k})   # you, inside
KE = lambda x=.2, s=.44, face=1, **k: P('muz', x, s, face, **k)                                   # Kempelen
MT = lambda x=.84, s=.44, face=-1, **k: P('zena', x, s, face, **{'crown': True, **k})             # Maria Theresa
NA = lambda x=.2, s=.42, face=1, **k: P('napoleon', x, s, face, **k)
def S(say, set_, cam=(.5, .5, 1.0, 1.14), pup=(), red=None, big=None, sfx=None, quake=None):
    d = {'say': say, 'set': set_, 'cam': list(cam), 'puppets': list(pup), 'hold': .14}
    if quake: d['quake'] = quake
    if red: d['red'] = red
    if big: d['big'] = [dict(t=t, at=a, x=.5, y=y) for t, a, y in big]
    if sfx: d['sfx'] = sfx
    return d
R = lambda kind, x, y, at=0: dict(kind=kind, x=x, y=y, at=at)
INSIDE = lambda **k: TU(.5, .78, cut=True, **k)                                                     # the cabinet cut open, you inside it
YOU_IN = lambda **k: P('muz', .556, .173, -1, **{'sit': True, 'y': .737, 'lean': .2, 'arm': [1.7, .5], **k})

L = [
 # 0-3 hook: the strongest moment from later, the contrast, the promise
 S('Napoleon práve prehral šach so strojom. Ten stroj si ty.', 'salon', (.5, .5, 1.0, 1.25), [NA(.2, .44, 1, arm=[.6, .4], arm2=[1.5, .2], arm_at='@prehral'), TU(.6, .52, arm2=[1.6, .3], arm_at='@Napoleon')], R('king', .4, .45, '@prehral'), big=[('TY', '@ty', .18)], sfx=[['knock', '@ty']]),
 S('Sedíš skrčený v drevenej skrini. Nad hlavou šachovnica, vedľa sviečka.', 'skrina', (.5, .55, 1.0, 1.2), [TY(arm2=[1.9, .3], arm_at='@šachovnica')], R('candle', .76, .64, '@sviečka')),
 S('Celá Európa verí, že hrá stroj. Ak ťa nájdu, podvod je odhalený.', 'salon', (.5, .5, 1.0, 1.2), [INSIDE(), YOU_IN(at='@ťa')], big=[('PODVOD', '@podvod', .18)], sfx=[['knock', '@nájdu']]),
 S('Raz ťa naozaj uvidia. A potom sa stane niečo, čo by si nečakal.', 'skrina', (.5, .5, 1.15, 1.0), [TY(arm=[.4, .6], arm2=[.2, .3], arm_at='@uvidia')], R('gear', .74, .45, '@rozobral'), big=[('?', '@nečakal', .18)]),
 # 4-9 1769: the promise at Schönbrunn
 S('Viedeň, rok tisíc sedemsto šesťdesiat deväť. Zámok Schönbrunn.', 'salon', (.5, .5, 1.0, 1.15), [MT(.5, .46, 1)], big=[('1769', '@tisíc', .18)]),
 S('Pred cisárovnou Máriou Teréziou čaruje francúzsky kúzelník Pelletier.', 'salon', (.5, .5, 1.0, 1.2), [MT(.82, .44), P('muz', .4, .42, 1, arm=[.5, .5], arm2=[2.6, .2], arm_at='@čaruje')], R('heart', .55, .3, '@kúzelník')),
 S('Pozerá aj úradník z Prešporka, dnešnej Bratislavy. Volá sa Wolfgang Kempelen.', 'salon', (.4, .5, 1.0, 1.25), [KE(.3, .46, 1, from_=.1, dur=2)], big=[('KEMPELEN', '@Kempelen', .18)]),
 S('Kempelen cisárovnej sľúbi, že prinesie niečo lepšie.', 'salon', (.5, .5, 1.05, 1.25), [KE(.3, .44, 1, arm=[.5, .5], arm2=[1.6, .3], arm_at='@sľúbi'), MT(.72, .44)]),
 S('O pol roka ho prinesie. Drevená skriňa a na nej figurína v turbane.', 'salon', (.5, .55, 1.0, 1.2), [TU(.58, .5, from_=1.2, dur=2.5), KE(.18, .42)], big=[('1770', '@pol', .18)], sfx=[['knock', '@skriňa']]),
 S('Volajú ho Turek. A hrá šach.', 'salon', (.6, .5, 1.2, 1.45), [TU(.6, .52, arm2=[1.7, .3], arm_at='@hrá')], R('king', .36, .44, '@šach'), sfx=[['ding', '@šach']]),
 # 10-14 the show and the first turn: you are there
 S('Kempelen postupne otvára všetky dvierka skrine. Vnútri sú kolieska.', 'salon', (.5, .55, 1.0, 1.2), [TU(.58, .5, open=True), KE(.22, .44, 1, arm=[.4, .5], arm2=[1.4, .3], arm_at='@otvára')], R('gear', .58, .28, '@kolieska')),
 S('Do skrine posvieti sviečkou. Každý vidí, že vnútri nikto nie je.', 'salon', (.5, .55, 1.05, 1.3), [TU(.58, .5, open=True), KE(.3, .44, 1, hold='candle', arm=[1.3, .3])], big=[('NIKTO', '@nikto', .18)]),
 S('Lenže ty tam si. Práve sa posúvaš na sedadle tam, kam svetlo nedosiahne.', 'salon', (.5, .6, 1.0, 1.3), [INSIDE(), YOU_IN(from_=.49, dur=2.2, at='@posúvaš')], R('candle', .2, .62, '@svetlo'), sfx=[['knock', '@ty']]),
 S('Kolieska sú len kulisa. Za nimi je miesto pre teba.', 'salon', (.45, .62, 1.1, 1.4), [INSIDE(), YOU_IN()], big=[('KULISA', '@kulisa', .18)]),
 S('Prvý si sadne šľachtic z cisárskeho dvora, Ludwig Cobenzl.', 'salon', (.5, .5, 1.0, 1.2), [P('muz', .2, .44, 1, from_=0, dur=1.5), TU(.6, .52)]),
 # 15-21 how you play
 S('Ako vieš, kam potiahol? Každá figúrka má na spodku magnet.', 'skrina', (.5, .45, 1.0, 1.3), [TY(arm=[1.6, .3])], R('magnet', .7, .5, '@magnet'), big=[('?', '@Ako', .18)]),
 S('Pod doskou visia na nitkách kovové pliešky. Keď figúrku zdvihne, jeden pliešok spadne.', 'skrina', (.5, .3, 1.2, 1.6), [TY(arm=[1.9, .2])], R('king', .3, .5, '@zdvihne'), sfx=[['knock', '@spadne']]),
 S('Keď ju položí, iný pliešok vyskočí hore. Vidíš celú partiu zospodu.', 'skrina', (.5, .35, 1.3, 1.1), [TY(arm=[1.9, .2], arm2=[2.3, .1], arm_at='@vyskočí')], big=[('64', '@celú', .7)]),
 S('Ty pohneš pákou. Ruka Turka nad tebou zdvihne figúrku a položí ju.', 'salon', (.5, .5, 1.0, 1.25), [INSIDE(arm=[.5, .6], arm2=[1.6, .3], arm_at='@zdvihne'), YOU_IN(arm=[1.4, .6], arm2=[2.2, .3], arm_at='@pákou')]),
 S('Svieti ti sviečka. Dym ide rúrkou hore a von cez turban.', 'skrina', (.6, .5, 1.0, 1.3), [TY(arm=[.4, .6])], R('candle', .76, .62, '@sviečka')),
 S('Na stole horia ďalšie sviečky. Tvoj dym medzi nimi nikto nezbadá.', 'salon', (.5, .4, 1.0, 1.25), [TU(.6, .52)], R('candle', .3, .5, '@sviečky')),
 S('Cobenzl prehrá rýchlo. A Viedeň nehovorí o ničom inom.', 'salon', (.5, .5, 1.1, 1.3), [P('muz', .2, .44, 1, lean=.2), TU(.6, .52, arm2=[1.7, .3], arm_at='@prehrá')], R('king', .4, .4, '@prehrá'), big=[('MAT', '@prehrá', .18)], sfx=[['ding', '@prehrá']]),
 # 22-25 the inventor turns away
 S('Lenže Kempelen svoj stroj ukazovať nechce.', 'desk', (.5, .5, 1.0, 1.25), [KE(.4, .46, 1, arm=[.4, .5], arm2=[1.5, .1], arm_at='@nechce')], big=[('NIE', '@nechce', .2)], sfx=[['knock', '@nechce']]),
 S('Vraví, že je to len hračka. Návštevám klame, že je pokazený.', 'desk', (.5, .5, 1.05, 1.3), [KE(.4, .46, 1, arm=[1.2, .5]), P('muz', .7, .42, -1, at='@Návštevám')], R('gear', .6, .32, '@pokazený')),
 S('Za desať rokov si s Turkom zahrá jediný súper, škótsky diplomat. Potom ho Kempelen rozoberie.', 'room', (.5, .5, 1.0, 1.2), [KE(.3, .44, 1, arm2=[1.8, .4], arm_at='@rozoberie')], R('gear', .66, .5, '@rozoberie'), big=[('1 SÚPER', '@jediný', .18)]),
 S('Ty si voľný. Ale nie nadlho.', 'skrina', (.5, .5, 1.0, 1.3), [], R('candle', .5, .62, 0), sfx=[['knock', '@nadlho']]),
 # 26-30 1781-1784: back and out into Europe
 S('V roku tisíc sedemsto osemdesiat jeden prikáže cisár Jozef Druhý: postav ho znova.', 'throne', (.5, .5, 1.0, 1.2), [P('cisar', .7, .46, -1, arm=[.4, .5], arm2=[2.1, .3], arm_at='@prikáže'), KE(.3, .42, 1)], big=[('1781', '@tisíc', .18)]),
 S('Do Viedne príde ruský veľkovojvoda Pavol. Turek ho nadchne a Pavol navrhne, aby Turek cestoval po Európe.', 'salon', (.5, .5, 1.0, 1.2), [P('cisar', .25, .44, 1, arm2=[1.6, .3], arm_at='@navrhne'), TU(.62, .5)], R('heart', .44, .3, '@nadchne')),
 S('Paríž, tisíc sedemsto osemdesiat tri. K Turkovi si sadne najlepší hráč Európy, Philidor.', 'salon', (.5, .5, 1.0, 1.2), [P('muz', .2, .44, 1, from_=0, dur=1.5), TU(.6, .52)], big=[('PARÍŽ', '@Paríž', .18)]),
 S('A ty prehráš. Philidor vraj potom povedal, že takú vyčerpávajúcu partiu ešte nehral.', 'skrina', (.5, .5, 1.0, 1.3), [TY(lean=.4, arm=[.3, .4])], R('king', .7, .48, '@prehráš'), big=[('PREHRA', '@prehráš', .18)], sfx=[['knock', '@prehráš']]),
 S('Proti tebe hrá aj Benjamin Franklin, americký vyslanec v Paríži.', 'salon', (.5, .5, 1.0, 1.2), [P('richtar', .22, .44, 1, arm2=[1.5, .4], arm_at='@hrá'), TU(.6, .52, arm2=[1.6, .3], arm_at='@Franklin')], big=[('FRANKLIN', '@Franklin', .18)]),
 # 31-35 London: the man who points at the box (the objection, played out)
 S('Londýn. Vstupné je päť šilingov. Pri skrini stojí spisovateľ Philip Thicknesse a ukazuje prstom.', 'salon', (.5, .5, 1.0, 1.2), [P('muz', .24, .44, 1, arm=[.4, .5], arm2=[1.6, .1], arm_at='@ukazuje'), TU(.62, .5)], big=[('5 ŠILINGOV', '@päť', .18)]),
 S('Píše, že vnútri sedí dieťa. A ty sedíš pár centimetrov od jeho prsta.', 'salon', (.5, .6, 1.1, 1.4), [INSIDE(), YOU_IN(lean=.35)], R('letter', .2, .4, '@Píše'), big=[('DIEŤA?', '@dieťa', .18)], sfx=[['knock', '@prsta']]),
 S('Možno si myslíš: veď je to jasné. Každý musel tušiť, že vnútri je človek.', 'salon', (.5, .5, 1.0, 1.2), [TU(.6, .52), P('zena', .22, .42, 1, arm2=[1.5, .3], arm_at='@tušiť')], big=[('?', '@jasné', .18)]),
 S('Máš pravdu, mnohí to tušia. Ale potom Kempelen otvorí dvierka a posvieti dnu. A ty sa v tme posunieš.', 'salon', (.5, .55, 1.0, 1.25), [INSIDE(), YOU_IN(from_=.5, dur=1.5, at='@posunieš'), KE(.18, .44, 1, hold='candle', arm=[1.3, .3])], R('candle', .3, .5, '@posvieti')),
 S('Ako presne to robíš, nikto nevie dokázať. Tušiť nestačí.', 'skrina', (.5, .5, 1.1, 1.3), [TY(arm=[1.6, .4])], big=[('TUŠIŤ', '@Tušiť', .18)]),
 # 36: Kempelen dies, the Turk is sold
 S('V roku tisíc osemsto štyri Kempelen zomrie. Jeho syn predá Turka mechanikovi Johannovi Mälzelovi.', 'townnight', (.5, .5, 1.0, 1.2), [P('muz', .3, .44, 1, hold='purse', arm=[.9, .5]), P('muz', .66, .44, -1, arm2=[1.3, .5], arm_at='@Mälzelovi')], R('purse', .48, .38, '@predá'), big=[('1804', '@tisíc', .18)]),
 # 37-42 1809: Napoleon
 S('Tisíc osemsto deväť. Napoleon dobyl Viedeň a býva na zámku Schönbrunn.', 'salon', (.5, .5, 1.0, 1.2), [NA(.4, .46, 1, from_=.1, dur=2.5)], big=[('1809', '@Tisíc', .18)]),
 S('Sadne si k Turkovi. Ty pod doskou vidíš, ako sa pohne prvá figúrka.', 'salon', (.5, .5, 1.0, 1.2), [NA(.22, .44, 1, arm2=[1.5, .2], arm_at='@pohne'), TU(.6, .52)], R('magnet', .42, .3, '@figúrka')),
 S('Napoleon urobí ťah, ktorý sa nesmie. Turek figúrku vráti na miesto.', 'salon', (.45, .45, 1.1, 1.35), [NA(.22, .44, 1, arm=[.4, .5], arm2=[1.6, .2], arm_at='@urobí'), TU(.6, .52, arm2=[1.6, .3], arm_at='@vráti')], R('king', .42, .44, '@ťah')),
 S('Napoleon to skúsi znova. Turek figúrku zoberie zo šachovnice úplne.', 'skrina', (.5, .4, 1.1, 1.4), [TY(arm=[1.9, .2], arm2=[2.4, .1], arm_at='@zoberie')], R('king', .3, .5, '@znova'), big=[('2×', '@znova', .7)]),
 S('Na tretí raz zmetie Turek rukou všetky figúrky zo stola.', 'salon', (.5, .45, 1.15, 1.45), [NA(.22, .44, 1, lean=-.2), TU(.6, .52, arm=[1.6, .3], arm2=[.6, .6], arm_at='@zmetie')], big=[('3×', '@tretí', .18)], sfx=[['knock', '@zmetie']]),
 S('Potom Napoleon hrá poctivo. Po devätnástich ťahoch sa vzdá. A ty si vyhral nad cisárom.', 'skrina', (.5, .5, 1.0, 1.3), [TY(arm=[1.4, .6], arm2=[2.6, .3], arm_at='@vyhral')], R('king', .72, .5, '@vzdá'), big=[('19 ŤAHOV', '@devätnástich', .7)], sfx=[['ding', '@vyhral']]),
 # 43-51 America: you are seen, the choice, the paradox
 S('Mälzel vezie Turka cez oceán do Ameriky. V skrini teraz sedí William Schlumberger.', 'road', (.5, .5, 1.0, 1.2), [TU(.5, .44, from_=.1, dur=4)], big=[('AMERIKA', '@Ameriky', .18)]),
 S('Baltimore, máj tisíc osemsto dvadsať sedem. Predstavenie skončilo, sála je prázdna.', 'town', (.5, .45, 1.0, 1.2), [], R('candle', .5, .5, 0), big=[('1827', '@tisíc', .18)]),
 S('Po hodinách v skrini si celý spotený. Konečne sa postavíš a vylezieš.', 'skrina', (.5, .5, 1.0, 1.35), [TY(lean=.3, arm=[.3, .4], arm2=[2.6, .2], arm_at='@postavíš')], R('candle', .72, .62, '@spotený')),
 S('Lenže na streche kôlne za sálou sedia dvaja chlapci. A vidia ťa.', 'town', (.5, .4, 1.0, 1.2), [P('chlapec', .24, .16, 1, y=.68), P('chlapec', .32, .16, 1, y=.68), P('muz', .66, .42, -1, lean=.1, from_=.56, dur=1.5, at='@vidia')], big=[('2', '@dvaja', .18)], sfx=[['knock', '@vidia']]),
 S('Noviny Baltimore Gazette to napíšu. Šachista odhalený!', 'desk', (.5, .5, 1.0, 1.25), [P('muz', .36, .44, 1, arm=[1.2, .4])], R('letter', .66, .46, '@napíšu'), sfx=[['ding', '@odhalený']]),
 S('Si Mälzel. Čo urobíš ty? Priznáš to, alebo zaprieš?', 'salon', (.5, .5, 1.2, 1.0), [P('muz', .3, .46, 1, arm=[.4, .5], arm2=[1.4, .3], arm_at='@Priznáš'), TU(.66, .5)], big=[('?', '@Čo', .18)]),
 S('Mälzel hneď a nahlas všetko zaprie. A potom príde to najčudnejšie.', 'salon', (.5, .5, 1.0, 1.25), [P('muz', .3, .46, 1, arm=[.4, .5], arm2=[1.6, .1], arm_at='@zaprie'), TU(.66, .5)], big=[('NIE!', '@zaprie', .18)], sfx=[['knock', '@zaprie']]),
 S('Iné, veľké noviny napíšu, že celý ten objav je len Mälzelov reklamný trik.', 'desk', (.5, .5, 1.05, 1.3), [P('muz', .36, .44, 1, arm=[1.2, .4], arm2=[1.7, .2], arm_at='@trik')], R('letter', .66, .46, '@noviny'), big=[('TRIK?', '@trik', .18)]),
 S('A na Turka príde viac ľudí ako kedykoľvek predtým. Pravda je v novinách a sála je plná.', 'salon', (.5, .5, 1.0, 1.2), [TU(.62, .5), P('zena', .14, .4, 1), P('muz', .24, .42, 1, at='@viac'), P('muz', .36, .4, 1, at='@kedykoľvek')], big=[('PLNO', '@plná', .18)]),
 # 52-54 the second time the truth comes out
 S('Tisíc osemsto tridsať štyri. Parížsky časopis prezradí celý trik. Vraj za ním stojí bývalý hráč zo skrine, Jacques Mouret.', 'desk', (.5, .5, 1.0, 1.25), [P('muz', .36, .44, 1, arm=[1.2, .4])], R('book', .66, .46, '@prezradí'), big=[('1834', '@Tisíc', .18)], sfx=[['knock', '@trik']]),
 S('Aj Edgar Allan Poe píše, že stroj riadi človek. A Turek hrá ďalej.', 'salon', (.5, .5, 1.0, 1.25), [P('muz', .22, .44, 1, arm2=[1.6, .3], arm_at='@píše'), TU(.62, .52, arm2=[1.7, .3], arm_at='@hrá')], R('king', .42, .44, '@ďalej'), big=[('POE', '@Poe', .18)]),
 S('V roku tisíc osemsto tridsať osem zomrie Schlumberger aj Mälzel. Turek skončí zabudnutý v kúte Čínskeho múzea vo Filadelfii.', 'burn', (.5, .5, 1.0, 1.2), [], R('candle', .5, .6, 0), big=[('1838', '@tisíc', .18)]),
 # 55-59 the end of the machine, the reveal: payoff
 S('Piateho júla tisíc osemsto päťdesiat štyri múzeum horí. Skriňa, v ktorej si sedel, horí s ním.', 'burn', (.5, .45, 1.0, 1.3), [], R('flames', .5, .42, '@horí'), big=[('1854', '@tisíc', .18)], quake='@Skriňa'),
 S('O tri roky neskôr syn posledného majiteľa, Silas Mitchell, opíše v šachovom časopise všetko. Sedadlo, magnety, sviečku.', 'desk', (.5, .5, 1.0, 1.25), [P('muz', .36, .44, 1, arm=[1.2, .4])], R('magnet', .66, .44, '@magnety'), big=[('1857', '@tri', .18)]),
 S('A napíše: možno žiadne tajomstvo nevydržalo tak ako toto.', 'salon', (.5, .55, 1.0, 1.3), [INSIDE(), YOU_IN()], sfx=[['ding', '@toto']]),
 S('Lenže ono nevydržalo. Pravdu dvakrát napísali noviny. Ľudia prišli aj tak.', 'skrina', (.5, .5, 1.1, 1.4), [TY(arm=[.4, .6])], big=[('2× PRAVDA', '@dvakrát', .2)], sfx=[['knock', '@dvakrát']]),
 S('Ľudia nechodili kvôli šachu. Chodili kvôli zázraku. A zázrak im nechcel nikto zobrať.', 'salon', (.5, .5, 1.0, 1.25), [TU(.62, .52), P('zena', .16, .4, 1), P('muz', .28, .42, 1)], R('heart', .45, .3, '@zázraku')),
 # 60-62 the last turn: the real machine, the name today, the question
 S('A Kempelen postavil aj stroj, ktorý naozaj hovoril krátke vety. Jeho kópia je dnes v múzeu v Mníchove. Slávny je však podvod.', 'desk', (.6, .45, 1.0, 1.3), [KE(.36, .46, 1, arm=[1.3, .3])], R('bellows', .66, .44, '@hovoril'), big=[('PODVOD', '@podvod', .18)]),
 S('Amazon dnes podľa Turka pomenoval službu, kde ľudia za drobné robia úlohy, ktoré počítač nezvládne.', 'salon', (.5, .55, 1.0, 1.25), [INSIDE(), YOU_IN()], R('purse', .2, .4, '@drobné')),
 S('V novinách pravda, pred očami zázrak. Komu by si uveril ty? Napíš to do komentárov.', 'skrina', (.5, .5, 1.25, 1.0), [TY(arm=[1.4, .6])], R('candle', .76, .62, '@zázrak')),
]

SRC = ['https://en.wikipedia.org/wiki/Mechanical_Turk',
       'https://www.history.com/articles/how-a-phony-18th-century-chess-robot-fooled-the-world',
       'https://www.discovermagazine.com/the-mechanical-turk-how-a-chess-playing-hoax-inspired-real-computers-40766',
       'https://spectator.sme.sk/c/20913877/kempelen-invented-much-more-than-just-the-turk-a-chess-playing-automaton.html',
       'https://en.wikipedia.org/wiki/Wolfgang_von_Kempelen%27s_speaking_machine',
       'https://www.deutsches-museum.de/en/museum-island/programme/event/vorfuehrung-kempelenscher-sprechapparat',
       'https://en.wikipedia.org/wiki/Wolfgang_von_Kempelen',
       'https://www.americanheritage.com/echec?page=7',
       'https://www.chess.com/blog/batgirl/the-last-of-a-veteran-chess-player---the-turk']
TITLE = 'Napoleon prehral so strojom. V stroji si sedel ty'
NOTE = ('„Ty“ je hráč ukrytý v skrini. Za 84 rokov sa v nej vystriedalo viac hráčov; kto sedel vnútri za Kempelena a pri Napoleonovi, nevieme isto. '
        'Udalosti, mená, dátumy a čísla sú z prameňov nižšie. Pocity a drobné scény sú dokreslené. Partiu s Napoleonom (1809) staré pramene opisujú rôzne; '
        'v podstate sa zhodujú v tom, že skúšal neplatné ťahy a prehral. Baltimore 1827 opisujeme podľa American Heritage (chlapci na streche kôlne, Mälzel zaprel, prišlo viac ľudí); iné podanie hovorí o omdletí v horúčave. Že správu iné noviny (National Intelligencer) označili za Mälzelov reklamný trik, uvádza Wikipédia. Článok v Le Magasin pittoresque (1834) podľa historikov pochádza od bývalého hráča Jacquesa Moureta, nie je to isté.')
LONG = {
 'slug': 'turek', 'kind': 'long', 'only': 'sk', 'date': '2027-01-04', 'mood': 'tension', 'scenes': L, 'review': [],
 'shorts': ['turek_napoleon', 'turek_horucava', 'turek_dvakrat'], 'thumb_file': 'turek_thumb.jpg',
 'title5': [TITLE, 'Stroj z Bratislavy porazil Napoleona. Mal tajomstvo', 'Pravda bola v novinách. Ľudí prišlo ešte viac', 'Prečo Kempelen svoj slávny stroj rozobral', 'Napoleon prehral so skriňou'],
 'promise': 'Ako sa hrá šach zavretý v skrini, ako dlho tajomstvo vydržalo a čo sa stalo, keď pravdu napísali noviny.',
 'better_than': 'Iné videá o Kempelenovom Turkovi vysvetľujú trik zvonka ako výklad; naše ťa zavrie do skrine a prevedie Napoleonom až po noviny, ktoré ťa dvakrát odhalia, a ľudí príde ešte viac.',
 'turns': [2, 8, 12, 15, 22, 24, 29, 32, 34, 37, 40, 42, 46, 49, 50, 52, 55, 58, 60, 61],
 'choice': 48, 'objection': 33, 'payoff': 58, 'thumb': {'set': 'salon', 'cam': [.5, .5, 1, 1], 'puppets': []}, 'sources': SRC,
 'post': {'sk': {'title': TITLE, 'question': 'Sedel by si roky v skrini za slávu, ktorú dostane stroj?', 'hashtags': '#kempelen #šach #história #bratislava #napoleon',
   'description': 'Wolfgang Kempelen z Prešporka postavil v roku 1770 šachový automat Turek. Porazil Napoleona, hral s Benjaminom Franklinom a hoci pravdu o ňom dvakrát napísali noviny, ľudia chodili ďalej. ' + NOTE + '\n\nZdroje:\n' + '\n'.join(SRC)}}}


def short(slug, angle, title, desc, q, scenes):
    return {'slug': slug, 'kind': 'short', 'only': 'sk', 'pair': 'turek', 'angle': angle, 'mood': 'tension', 'date': '2027-01-04', 'scenes': scenes,
            'thumb_file': slug + '_thumb.jpg', 'sources': SRC, 'thumb': {'set': 'salon', 'cam': [.5, .5, 1, 1], 'puppets': []},
            'post': {'sk': {'title': title, 'question': q, 'hashtags': '#kempelen #šach #história #shorts', 'description': desc + ' Celý príbeh je v dlhom videu.\n\nZdroje:\n' + '\n'.join(SRC)}}}

ST = lambda x=.6, s=.34, **k: TU(x, s, **k)                       # in 9:16 the frame is tall: smaller sizes
IN9 = lambda **k: TU(.5, .5, cut=True, **k)
YI9 = lambda **k: P('muz', .615, .111, -1, **{'sit': True, 'y': .76, 'lean': .2, 'arm': [1.7, .5], **k})
SY = lambda **k: P('muz', .5, .3, -1, **{'sit': True, 'lean': .15, 'arm': [1.4, .6], **k})
SH = [
 short('turek_napoleon', 'shock', 'Napoleon prehral šach so skriňou', 'Schönbrunn 1809: Napoleon hral proti Kempelenovmu Turkovi, skúšal neplatné ťahy a prehral. V skrini sedel ukrytý hráč. Staré rozprávania sa v detailoch líšia.', 'Skúšal by si stroj oklamať?', [
  S('Napoleon prehral šach so skriňou. A v skrini sedel človek.', 'salon', (.5, .5, 1.0, 1.25), [NA(.22, .3, 1, arm2=[1.5, .2], arm_at='@prehral'), ST(arm2=[1.6, .3], arm_at='@skriňou')], R('king', .4, .5, '@prehral'), big=[('ČLOVEK', '@človek', .2)], sfx=[['knock', '@človek']]),
  S('Viedeň, tisíc osemsto deväť. Napoleon si sadne k slávnemu stroju z Prešporka.', 'salon', (.5, .5, 1.0, 1.2), [NA(.26, .3, 1, from_=.05, dur=2), ST()], big=[('1809', '@tisíc', .2)]),
  S('Na skrini sedí figurína v turbane. Volajú ju Turek.', 'salon', (.6, .5, 1.1, 1.35), [ST(.6, .36, arm2=[1.6, .3], arm_at='@Turek')]),
  S('Napoleon urobí ťah, ktorý sa nesmie. Turek figúrku vráti.', 'salon', (.45, .5, 1.1, 1.3), [NA(.22, .3, 1, arm2=[1.6, .2], arm_at='@urobí'), ST(arm2=[1.6, .3], arm_at='@vráti')], R('king', .42, .5, '@ťah')),
  S('Skúsi to znova. Na tretí raz Turek zmetie všetky figúrky zo stola.', 'salon', (.5, .5, 1.15, 1.4), [NA(.22, .3, 1, lean=-.2), ST(arm=[1.6, .3], arm2=[.6, .6], arm_at='@zmetie')], big=[('3×', '@tretí', .2)], sfx=[['knock', '@zmetie']]),
  S('Pod doskou sa krčí hráč pri sviečke. Vďaka magnetom vie, kam sa ktorá figúrka pohla.', 'skrina', (.5, .5, 1.0, 1.3), [SY()], R('magnet', .72, .44, '@magnetom')),
  S('Napoleon odohrá poctivú partiu. Po devätnástich ťahoch sa vzdá.', 'skrina', (.5, .5, 1.1, 1.35), [SY(arm2=[2.6, .3], arm_at='@vzdá')], R('king', .72, .5, '@vzdá'), big=[('19', '@devätnástich', .62)], sfx=[['ding', '@vzdá']]),
  S('Ako sa trik prezradil a čo urobili ľudia, je v dlhom videu. Ty by si stroju veril?', 'salon', (.5, .5, 1.25, 1.0), [NA(.22, .3, 1), ST()], big=[('?', '@Kto', .2)])]),
 short('turek_horucava', 'choice', 'Šachový stroj odhalili. Priznáš, alebo zaprieš?', 'Baltimore, máj 1827: dvaja chlapci zo strechy kôlne videli, ako hráč William Schlumberger po predstavení vylieza zo skrine šachového automatu Turek. Baltimore Gazette to napísal, majiteľ Mälzel všetko hneď zaprel. Pocity sú dokreslené.', 'Priznal by si to, alebo zaprel?', [
  S('Noviny píšu, že tvoj stroj je podvod. A majú pravdu.', 'desk', (.5, .5, 1.0, 1.3), [P('muz', .36, .3, 1, arm=[1.2, .4])], R('letter', .66, .46, 0), big=[('PODVOD', '@podvod', .2)], sfx=[['knock', '@pravdu']]),
  S('Baltimore, máj tisíc osemsto dvadsať sedem. Tvoj šachový stroj Turek je slávny.', 'salon', (.6, .5, 1.1, 1.35), [ST(.6, .36, arm2=[1.6, .3], arm_at='@Turek')], big=[('1827', '@tisíc', .2)]),
  S('Ľudia veria, že figúrky ťahá stroj. V skrini však sedí hráč William Schlumberger.', 'salon', (.5, .55, 1.0, 1.2), [IN9(), YI9()], R('king', .3, .3, '@figúrky')),
  S('Po predstavení vylezie zo skrine celý spotený.', 'skrina', (.5, .5, 1.1, 1.4), [SY(lean=.3, arm2=[2.6, .2], arm_at='@vylezie')], R('candle', .72, .62, '@spotený')),
  S('Dvaja chlapci zo strechy kôlne za sálou ho uvidia.', 'town', (.5, .4, 1.0, 1.2), [P('chlapec', .26, .1, 1, y=.7), P('chlapec', .36, .1, 1, y=.7), P('muz', .66, .3, -1, lean=.1, from_=.56, dur=1.5)], big=[('2', '@Dvaja', .2)], sfx=[['knock', '@uvidia']]),
  S('A noviny Baltimore Gazette to napíšu.', 'desk', (.5, .5, 1.0, 1.25), [P('muz', .36, .3, 1, arm=[1.2, .4])], R('letter', .66, .46, '@napíšu'), sfx=[['ding', '@napíšu']]),
  S('Si majiteľ stroja. Priznáš to, alebo zaprieš? A čo sa stane potom?', 'salon', (.5, .5, 1.2, 1.0), [P('muz', .26, .3, 1, arm=[.4, .5], arm2=[1.4, .3], arm_at='@Priznáš'), ST(.66, .34)], big=[('?', '@Priznáš', .2)]),
  S('Čo urobil majiteľ Mälzel a čo urobili ľudia, je v dlhom videu. Ty by si to priznal?', 'salon', (.5, .5, 1.25, 1.0), [ST(.6, .36)], big=[('?', '@priznal', .2)])]),
 short('turek_dvakrat', 'number', 'Noviny dvakrát prezradili trik. Ľudia prišli aj tak', 'Šachový automat Turek od Wolfganga Kempelena: v roku 1827 Baltimore Gazette napísal, že vnútri sedí hráč, iné noviny to nazvali reklamným trikom a ľudí prišlo viac. V roku 1834 trik opísal parížsky časopis Le Magasin pittoresque, podľa historikov podľa bývalého hráča Jacquesa Moureta.', 'Uveril by si novinám, alebo zázraku?', [
  S('Dvakrát. Toľkokrát noviny prezradili trik šachového stroja. A ľudí prišlo ešte viac.', 'salon', (.5, .5, 1.0, 1.25), [ST(.6, .36, arm2=[1.6, .3], arm_at='@trik')], big=[('2×', '@Dvakrát', .2)], sfx=[['knock', '@Dvakrát']]),
  S('Stroj sa volá Turek. Postavil ho Wolfgang Kempelen z Prešporka.', 'salon', (.4, .5, 1.0, 1.2), [KE(.3, .3, 1, arm2=[1.6, .3], arm_at='@Postavil'), ST()], big=[('1770', '@Turek', .2)]),
  S('Vnútri skrine nie sú len kolieska. Za nimi sedí človek a hrá.', 'salon', (.5, .62, 1.1, 1.45), [IN9(), YI9()], big=[('ČLOVEK', '@človek', .2)], sfx=[['knock', '@človek']]),
  S('Prvýkrát: Baltimore, tisíc osemsto dvadsať sedem. Dvaja chlapci zo strechy uvidia hráča vyliezať.', 'town', (.5, .4, 1.0, 1.2), [P('chlapec', .26, .1, 1, y=.7), P('chlapec', .36, .1, 1, y=.7), P('muz', .66, .3, -1, lean=.1, from_=.56, dur=1.5)], big=[('1', '@Prvýkrát', .2)]),
  S('Noviny to napíšu. Iné povedia, že je to reklamný trik majiteľa.', 'desk', (.5, .5, 1.0, 1.25), [P('muz', .36, .3, 1, arm=[1.2, .4])], R('letter', .66, .46, '@Noviny'), big=[('TRIK?', '@trik', .2)]),
  S('Druhýkrát: parížsky časopis opíše celý trik. Vraj podľa bývalého hráča zo skrine.', 'desk', (.5, .5, 1.05, 1.3), [P('muz', .36, .3, 1, arm=[1.2, .4])], R('book', .66, .46, '@časopis'), big=[('2', '@Druhýkrát', .2)], sfx=[['knock', '@trik']]),
  S('A Turek hrá ďalej. Ľudia nechodili kvôli šachu, ale kvôli zázraku.', 'salon', (.5, .5, 1.1, 1.35), [ST(.62, .36, arm2=[1.6, .3], arm_at='@hrá'), P('zena', .2, .28, 1)], R('heart', .4, .3, '@zázraku')),
  S('Ako sa to celé skončilo, je v dlhom videu. Komu by si uveril ty?', 'skrina', (.5, .5, 1.25, 1.0), [SY(lean=.3)], R('candle', .72, .62, '@uveril'))]),
]

if __name__ == '__main__':
    old = os.path.join(D, 'turek.json')
    if os.path.exists(old): LONG['review'] = json.load(open(old, encoding='utf-8')).get('review', [])
    json.dump(LONG, open(old, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for it in SH: json.dump(it, open(os.path.join(D, it['slug'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', len(L), 'scenes')
