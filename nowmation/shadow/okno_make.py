#!/usr/bin/env python3
"""Príbehobox 2027-01-04: the Prague defenestration of 23 May 1618, ONE day, told by the secretary nobody meant to throw (long + 3 Shorts).
    python3 okno_make.py
"Ty" is Filip Fabricius, the secretary of the Bohemian chancellery. Every event, name and number is from the sources in SRC
(the 1618 eyewitness account in German History in Documents, novinky.cz with the forensic doctor Jaromír Tesař, Radio Prague,
Wikipedia Defenestrations of Prague / Filip Fabricius / Slavata / Polyxena, worldhistory.org). Feelings and small gestures are told,
not documented: the description says so. Heights differ between sources (17 m Radio Prague and novinky.cz, 21 m Wikipedia): the script says "asi"."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))


def P(kind, x, s=.44, face=1, **k):
    d = dict(kind=kind, x=x, s=s, face=face, **k)
    if 'from_' in d: d['from'] = d.pop('from_')
    return d
TY = lambda x=.5, s=.42, face=-1, **k: P('muz', x, s, face, **{'hold': 'quill', 'arm': [1.0, .6], **k})      # you, the secretary
SL = lambda x=.7, s=.44, face=-1, **k: P('richtar', x, s, face, **k)                                          # Slavata
MA = lambda x=.82, s=.44, face=-1, **k: P('richtar', x, s, face, **k)                                         # Martinic
TH = lambda x=.24, s=.46, face=1, **k: P('pan', x, s, face, **k)                                              # Count Thurn
PN = lambda x, s=.42, face=1, **k: P('pan', x, s, face, **k)                                                  # the other lords
PO = lambda x=.62, s=.42, face=-1, **k: P('zena', x, s, face, **k)                                            # Polyxena
CI = lambda x=.78, s=.46, face=-1, **k: P('cisar', x, s, face, **k)
FALL = lambda kind, x, s=.22, spin=6.283, dur=1.3, at=0, y=.78, **k: P(kind, x, s, 1, yfrom=.1, y=y, spin=spin, dur=dur, at=at, **({'arm': [2.6, .3]} | k))
LIE = lambda kind, x, s=.22, y=.8, **k: P(kind, x, s, 1, y=y, lean=1.45, **k)


def S(say, set_, cam=(.5, .5, 1.0, 1.14), pup=(), red=None, big=None, sfx=None):
    d = {'say': say, 'set': set_, 'cam': list(cam), 'puppets': list(pup), 'hold': .14}
    if red: d['red'] = red
    if big: d['big'] = [dict(t=t, at=a, x=x, y=y) for t, a, x, y in big]
    if sfx: d['sfx'] = sfx
    return d
R = lambda kind, x, y, at=0: dict(kind=kind, x=x, y=y, at=at)
WIN = lambda at=0: R('okno', .545, .2, at)              # the open window high up in the castle wall (16:9)

L = [
 # 0-5 hook: the strongest moment from later, the contrast, the promise
 S('Vyhodia ťa z okna Pražského hradu. A ty vstaneš.', 'hradokno', (.5, .5, 1.0, 1.2), [FALL('muz', .45, dur=1.6, at='@okna')], WIN(), sfx=[['knock', '@vstaneš']]),
 S('Od okna k zemi je asi sedemnásť metrov. Nikto nečaká, že to prežiješ.', 'hradokno', (.55, .3, 1.3, 1.0), [P('muz', .45, .22, 1, y=.78)], WIN('@okna'), big=[('17 m', '@sedemnásť', .25, .2)]),
 S('Pritom teba dnes nikto vyhodiť nechcel.', 'kancel', (.5, .5, 1.0, 1.2), [TY(.5, arm2=[1.8, .4], arm_at='@nechcel')], R('pero', .22, .4, '@teba')),
 S('Chceli iného muža. A ten dnes ráno do kancelárie neprišiel.', 'kancel', (.6, .5, 1.1, 1.35), [TY(.4, arm=[.3, .4]), P('muz', .7, .42, -1, from_=.85, dur=1.2, at='@iného')], R('candle', .82, .5, '@neprišiel'), big=[('?', '@neprišiel', .5, .18)], sfx=[['knock', '@neprišiel']]),
 S('Z toho okna sa začne vzbura. Prerastie do vojny, ktorá potrvá tridsať rokov.', 'hradokno', (.55, .25, 1.0, 1.4), [], WIN('@okna'), big=[('30 ROKOV', '@tridsať', .25, .2)]),
 S('Toto je celý ten deň, od rána do večera, hodinu po hodine.', 'kancel', (.5, .5, 1.2, 1.0), [TY(.5, arm2=[1.7, .3], arm_at='@hodinu')], R('candle', .2, .5, '@deň')),
 # 6-15 morning
 S('Praha, dvadsiateho tretieho mája tisíc šesťsto osemnásť. Je ráno.', 'town', (.5, .5, 1.0, 1.15), [P('muz', .3, .3, 1, from_=.1, dur=2.5)], big=[('1618', '@tisíc', .5, .2)]),
 S('Voláš sa Filip Fabricius a pochádzaš z Moravy. Si tajomník v kancelárii na Pražskom hrade.', 'kancel', (.5, .5, 1.1, 1.3), [TY(.4, arm2=[1.7, .3], arm_at='@tajomník')], R('pero', .2, .42, '@tajomník')),
 S('Píšeš listy pre mužov, ktorí za cisára vládnu Čechám.', 'kancel', (.5, .5, 1.0, 1.15), [TY(.3, arm2=[1.6, .5], arm_at='@listy'), SL(.62), MA(.8)], R('letter', .46, .42, '@listy')),
 S('V kancelárii je ešte jeden tajomník, Pavel Michna. Zapamätaj si to meno.', 'kancel', (.5, .5, 1.05, 1.3), [TY(.3), P('muz', .62, .42, -1, arm2=[1.5, .3], arm_at='@Michna')], big=[('MICHNA', '@Michna', .5, .18)]),
 S('Večer predtým sa protestantskí páni potajme dohodli, čo urobia.', 'townnight', (.5, .5, 1.0, 1.2), [PN(.36, .38), TH(.5, .4, face=-1, arm2=[1.6, .3], arm_at='@dohodli'), PN(.64, .38, face=-1)], R('candle', .5, .5, '@potajme')),
 S('O pol deviatej prídu do kancelárie štyria miestodržitelia. Dvaja z nich, Slavata a Martinic, majú veľa nepriateľov.', 'kancel', (.6, .5, 1.0, 1.2), [SL(.55, from_=1.1, dur=2), MA(.72, from_=1.2, dur=2.2), P('richtar', .87, .42, -1, from_=1.3, dur=2.4), TY(.22, face=1)], big=[('8:30', '@deviatej', .5, .18)]),
 S('Páni ich obviňujú, že protestantom berú slobodu viery.', 'kancel', (.6, .5, 1.15, 1.3), [SL(.62, arm2=[.8, .9], arm_at='@obviňujú'), MA(.8)], R('book', .3, .42, '@viery')),
 S('O deviatej sa rozletia dvere. Dnu sa natlačí dav šľachticov.', 'kancel', (.5, .5, 1.0, 1.15), [TH(.26, from_=-.1, dur=1.2, at='@dvere'), PN(.14, from_=-.2, dur=1.4, at='@natlačí'), PN(.36, .4, from_=-.15, dur=1.6, at='@dav'), SL(.7), MA(.84)], big=[('9:00', '@deviatej', .5, .18)], sfx=[['knock', '@dvere']]),
 S('Na čele ide gróf Thurn. Niektorí majú zbrane schované pod plášťom.', 'kancel', (.3, .5, 1.1, 1.35), [TH(.3, arm2=[1.7, .3], arm_at='@Thurn'), PN(.16, lean=.05)]),
 S('A Michna? Ten dnes nie je. Ty áno.', 'kancel', (.8, .5, 1.1, 1.45), [TY(.82, arm=[.3, .4])], R('heart', .82, .28, '@áno'), sfx=[['knock', '@áno']]),
 # 16-23 the trial
 S('Jeden z pánov prečíta list. Chcú odpoveď hneď, nie zajtra.', 'kancel', (.4, .5, 1.05, 1.3), [PN(.3, arm=[1.5, .5], arm2=[1.7, .3], arm_at='@prečíta'), SL(.66), MA(.8)], R('letter', .45, .4, '@list')),
 S('Potom dvoch zo štyroch miestodržiteľov vyvedú von.', 'kancel', (.6, .5, 1.0, 1.15), [P('richtar', 1.15, .42, -1, from_=.7, dur=2.4, at='@vyvedú'), P('richtar', 1.25, .42, -1, from_=.82, dur=2.6, at='@vyvedú'), PN(.3)]),
 S('Martinic chytí jedného z nich za rukáv. Prosí ho, aby neodchádzal.', 'kancel', (.7, .5, 1.1, 1.35), [MA(.62, face=1, arm2=[1.8, .2], arm_at='@chytí'), P('richtar', .82, .42, -1, from_=.74, dur=1.5)]),
 S('Nepomôže to. V miestnosti ostanú len dvaja. A ty.', 'kancel', (.55, .5, 1.0, 1.2), [SL(.62), MA(.76), TY(.88)], big=[('A TY', '@ty', .5, .18)], sfx=[['knock', '@ty']]),
 S('Jeden z pánov ich vyhlási za nepriateľov krajiny.', 'kancel', (.45, .5, 1.05, 1.3), [PN(.28, arm2=[1.75, .1], arm_at='@vyhlási'), SL(.64), MA(.78)], R('letter', .44, .36, '@nepriateľov')),
 S('Slavata prosí, nech ich najprv riadne súdia.', 'kancel', (.65, .5, 1.1, 1.35), [SL(.64, arm2=[2.0, .6], arm_at='@prosí'), MA(.78)]),
 S('Kto súhlasí? Takmer všetci naraz zakričia: Áno!', 'kancel', (.35, .5, 1.0, 1.2), [PN(.1, arm2=[2.9, .1], arm_at='@Áno'), PN(.24, arm2=[2.9, .1], arm_at='@zakričia'), TH(.38, arm2=[2.8, .2], arm_at='@všetci')], big=[('ÁNO!', '@Áno', .5, .18)], sfx=[['knock', '@Áno']]),
 S('Pero sa ti trasie nad papierom. Kto bude ďalší, ešte nevieš.', 'kancel', (.7, .45, 1.4, 1.7), [TY(.8, arm=[1.2, .5], beat=.15)], R('pero', .62, .42, 0)),
 # 24-30 the window
 S('Šľachtici chytia Martinica a vlečú ho k oknu. On sa vzpiera.', 'kancel', (.55, .5, 1.0, 1.2), [MA(.66, from_=.3, dur=2.6, at='@vlečú', lean=.3), PN(.56, from_=.2, dur=2.6, at='@vlečú'), PN(.46, from_=.1, dur=2.6, at='@vlečú')], WIN('@oknu') | {'x': .68, 'y': .42}),
 S('Strhnú mu klobúk. Kričí: Panna Mária, ochraňuj ma!', 'kancel', (.68, .45, 1.2, 1.5), [MA(.7, lean=.4, arm2=[2.8, .2], arm_at='@Kričí'), PN(.56, arm2=[1.8, .3], arm_at='@Strhnú')]),
 S('Vyhodia ho aj s plášťom, kordom a dýkou.', 'hradokno', (.55, .4, 1.0, 1.2), [FALL('richtar', .46, spin=1.45, y=.82, dur=1.4)], WIN(), sfx=[['knock', '@dýkou']]),
 S('Pod oknom je kamenistá priekopa. Martinic zmizne v hĺbke.', 'hradokno', (.4, .7, 1.1, 1.35), [LIE('richtar', .4, y=.84)], WIN()),
 S('Thurn ukáže na Slavatu: Páni, tu máte toho druhého.', 'kancel', (.5, .5, 1.05, 1.3), [TH(.36, arm2=[1.75, .1], arm_at='@ukáže'), SL(.66), PN(.16)]),
 S('Slavata sa drží rámu okna. Bijú ho po prstoch, kým sa nepustí.', 'kancel', (.68, .4, 1.15, 1.5), [SL(.66, lean=.5, arm=[2.9, .1]), PN(.5, arm2=[2.7, .5], arm_at='@Bijú', beat=.4)], WIN('@rámu') | {'x': .68, 'y': .42}),
 S('Vyhodia ho s hlavou zakrútenou v plášti. Pri páde si udrie hlavu o rímsu a omdlie.', 'hradokno', (.55, .3, 1.2, 1.0), [FALL('richtar', .5, spin=1.45, y=.83, dur=1.3, at='@Pri')], WIN(), sfx=[['knock', '@udrie']]),
 # 31-39 you
 S('A potom sa všetky oči otočia na teba.', 'kancel', (.8, .5, 1.0, 1.6), [TY(.82, arm=[.3, .4]), PN(.5, face=1), TH(.62, face=1)], R('heart', .82, .28, '@teba'), sfx=[['knock', '@teba']]),
 S('Mladý pán Smiřický ukáže na teba. Vraj si o ňom písal zle.', 'kancel', (.6, .5, 1.05, 1.3), [TY(.8), PN(.4, arm2=[1.75, .1], arm_at='@ukáže')], R('letter', .62, .36, '@písal')),
 S('S tebou nikto nepočítal. Teraz chcú aj teba.', 'kancel', (.7, .5, 1.1, 1.4), [TY(.78, arm=[.3, .4]), PN(.5), PN(.6)], R('pero', .9, .42, '@nikto')),
 S('Ťahajú ťa za vlasy a za bradu.', 'kancel', (.65, .45, 1.0, 1.3), [TY(.66, from_=.5, dur=2.2, lean=.4, arm=[2.6, .3]), PN(.54, from_=.38, dur=2.2, arm2=[1.8, .2], arm_at='@vlasy')], WIN() | {'x': .68, 'y': .42}),
 S('Okno. Vzduch. Kričíš: Pane, zmiluj sa nad mojou dušou!', 'hradokno', (.55, .2, 1.4, 1.1), [FALL('muz', .48, spin=3.1, y=.5, dur=3.5, at='@Vzduch')], WIN()),
 S('Letíš asi sedemnásť metrov.', 'hradokno', (.5, .5, 1.1, 1.0), [P('muz', .46, .22, 1, yfrom=.4, y=.66, spin=3.1, dur=1.6, arm=[2.6, .3])], big=[('17 m', '@sedemnásť', .25, .2)]),
 S('Dopadneš. A žiješ.', 'hradokno', (.42, .7, 1.4, 1.2), [P('muz', .42, .22, 1, yfrom=.6, y=.8, spin=0, dur=.5, arm=[.3, .4], arm2=[1.2, .4], arm_at='@žiješ')], R('heart', .44, .5, '@žiješ'), sfx=[['knock', '@Dopadneš']]),
 S('Máš len zopár modrín. Nohy ťa poslúchnu.', 'hradokno', (.45, .7, 1.3, 1.5), [P('muz', .44, .22, 1, y=.79, arm2=[.6, .4], arm_at='@Nohy')]),
 S('Martinic leží kúsok od teba. Slavata o niečo ďalej, bez pohybu.', 'hradokno', (.35, .7, 1.2, 1.4), [P('muz', .44, .22, 1, y=.79), LIE('richtar', .3, y=.84), LIE('richtar', .16, y=.86)]),
 # 40-43 the objection, right at the landing
 S('Možno si teraz hovoríš: veď to vieme. Padli do hnoja.', 'hradokno', (.4, .6, 1.0, 1.25), [LIE('muz', .4, y=.79)], WIN(), big=[('HNOJ', '@hnoja', .25, .2)]),
 S('Lenže príbeh o hnoji je asi neskorší výmysel protestantských letákov.', 'desk', (.5, .5, 1.0, 1.25), [P('muz', .36, .42, 1, arm=[1.2, .4], arm2=[1.5, .3], arm_at='@výmysel')], R('letter', .66, .46, '@letákov'), big=[('VÝMYSEL?', '@výmysel', .5, .2)], sfx=[['knock', '@výmysel']]),
 S('Katolíci zase písali, že ich zachytila Panna Mária.', 'church', (.5, .4, 1.0, 1.2), [P('zena', .5, .5, -1, arm=[.6, .4], arm2=[2.6, .3], arm_at='@zachytila')], R('heart', .5, .3, '@Mária')),
 S('Súdny lekár Jaromír Tesař hovorí o niečom obyčajnejšom. Pod oknom je strmý svah a ten pád pribrzdil.', 'hradokno', (.4, .65, 1.0, 1.35), [P('muz', .3, .2, 1, yfrom=.68, y=.83, from_=.48, spin=0, lean=.5, dur=2, at='@svah')], WIN('@oknom'), big=[('SVAH', '@svah', .25, .2)]),
 # 44-53 the shots, the choice, the door, the evening
 S('A vtedy z okna nad vami tresknú výstrely.', 'hradokno', (.55, .3, 1.0, 1.25), [P('muz', .3, .2, 1, y=.83, arm2=[2.8, .2], arm_at='@výstrely')], WIN('@okna'), big=[('PRÁSK!', '@výstrely', .25, .2)], sfx=[['knock', '@výstrely']]),
 S('Strieľajú naslepo, dole nevidia. Jedna guľka škrabne Martinica po ruke.', 'hradokno', (.35, .7, 1.2, 1.4), [P('richtar', .2, .2, 1, y=.85, arm2=[1.6, .8], arm_at='@škrabne'), P('muz', .32, .2, 1, y=.83)]),
 S('Ostatné letia vedľa. Si celý od blata a niekto stále strieľa.', 'hradokno', (.35, .7, 1.3, 1.5), [P('muz', .32, .2, 1, y=.83, lean=.3)], sfx=[['knock', '@strieľa']]),
 S('Čo urobíš ty? Ostaneš pri Slavatovi, alebo utečeš?', 'hradokno', (.3, .7, 1.2, 1.3), [P('muz', .32, .2, -1, y=.83, arm2=[1.6, .3], arm_at='@Ostaneš'), LIE('richtar', .16, y=.86)], big=[('?', '@utečeš', .25, .2)]),
 S('Utečieš. Dolu do mesta a odtiaľ do Viedne, za cisárom.', 'road', (.5, .5, 1.0, 1.2), [P('muz', .7, .3, -1, from_=.2, dur=3.2)], big=[('VIEDEŇ', '@Viedne', .5, .2)]),
 S('Cesta je dlhá a ty sa celý čas obzeráš.', 'road', (.5, .5, 1.1, 1.3), [P('muz', .6, .3, 1, from_=.85, dur=3, arm2=[.4, .3], arm_at='@obzeráš')]),
 S('Slavatu v bezvedomí medzitým odnesú sluhovia do paláca Lobkovicovcov.', 'town', (.5, .55, 1.0, 1.2), [P('muz', .48, .32, -1, from_=.2, dur=3.5, at='@odnesú'), P('muz', .66, .32, -1, from_=.38, dur=3.5, at='@odnesú'), P('richtar', .58, .22, -1, from_=.3, dur=3.5, at='@odnesú', y=.64, lean=1.45)]),
 S('Ešte v ten deň tam búcha Thurn. Chce, aby mu Slavatu vydali.', 'night', (.65, .5, 1.0, 1.25), [TH(.8, face=-1, arm2=[1.9, .5], arm_at='@búcha', beat=.4), PO(.58, face=1)], sfx=[['knock', '@búcha']]),
 S('Pani domu Polyxena ho rázne odmietne. A Thurn odíde bez neho.', 'night', (.65, .5, 1.25, 1.05), [PO(.58, face=1, arm2=[1.5, .2], arm_at='@odmietne'), TH(1.15, face=1, from_=.8, dur=2.5, at='@odíde')], big=[('NIE', '@odmietne', .5, .2)]),
 S('Večer sa Martinic prezlečie a utečie z Prahy do Bavorska.', 'townnight', (.5, .5, 1.0, 1.2), [P('muz', .85, .32, -1, from_=.25, dur=4, at='@utečie', lean=.1)], big=[('VEČER', '@Večer', .5, .2)]),
 # 54-63 Vienna: the name you had to remember, the war, your new name
 S('Ty medzitým dorazíš do Viedne. Na cisárskom dvore to povieš medzi prvými.', 'throne', (.6, .5, 1.0, 1.2), [CI(.8), TY(.4, face=-1, from_=.1, dur=2, arm2=[1.7, .3], arm_at='@povieš')]),
 S('A teraz to meno, ktoré si si mal zapamätať.', 'kancel', (.5, .5, 1.2, 1.0), [P('muz', .6, .42, -1)], big=[('MICHNA', '@meno', .5, .18)]),
 S('Podľa jedného prameňa chceli páni potrestať tajomníka Michnu. Ten v to ráno chýbal. Tak potrestali teba.', 'kancel', (.6, .5, 1.0, 1.3), [P('muz', 1.15, .42, 1, from_=.62, dur=2, at='@chýbal'), TY(.4, at='@teba', from_=.2, dur=1.2)], WIN('@teba') | {'x': .68, 'y': .42}, sfx=[['knock', '@teba']]),
 S('Letel si z okna namiesto iného muža.', 'hradokno', (.55, .3, 1.2, 1.0), [FALL('muz', .45, spin=3.1, y=.5, dur=3)], WIN()),
 S('Z tej vzbury vyrastie vojna, ktorá potrvá tridsať rokov. Odhady hovoria o miliónoch mŕtvych.', 'burn', (.5, .5, 1.0, 1.25), [], R('flames', .5, .6, 0), big=[('30 ROKOV', '@tridsať', .5, .2)]),
 S('A tí dvaja z okna? Slavata aj Martinic prežijú celú vojnu.', 'castle', (.5, .5, 1.0, 1.2), [SL(.4, .4, face=1), MA(.6, .4)], big=[('ŽIJÚ', '@prežijú', .5, .2)], sfx=[['knock', '@prežijú']]),
 S('A ty? O pár rokov neskôr ti nový cisár k menu pridá prídomok.', 'throne', (.6, .5, 1.05, 1.3), [CI(.8, arm2=[1.6, .4], arm_at='@prídomok'), TY(.5, face=-1, lean=.2)], R('letter', .66, .36, '@menu')),
 S('Von Hohenfall. Po slovensky: pán z Vysokého pádu.', 'throne', (.55, .45, 1.2, 1.45), [CI(.8), TY(.5, face=-1)], big=[('HOHENFALL', '@Hohenfall', .5, .18), ('Z VYSOKÉHO PÁDU', '@pádu', .5, .32)], sfx=[['knock', '@pádu']]),
 S('Najhorší deň svojho života nosíš odteraz v mene. Kvôli mužovi, ktorý v ten deň neprišiel.', 'hradokno', (.55, .25, 1.0, 1.3), [], WIN('@deň')),
 S('A teraz ty. Ktorý svoj deň by si si dal do mena? Napíš to do komentárov.', 'kancel', (.6, .5, 1.25, 1.0), [TY(.6, arm2=[1.6, .3], arm_at='@mena')], R('pero', .3, .42, '@komentárov')),
]

IX = lambda *ps: [next(i for i, sc in enumerate(L) if sc['say'].startswith(q)) for q in ps]
SRC = ['https://en.wikipedia.org/wiki/Defenestrations_of_Prague', 'https://en.wikipedia.org/wiki/Filip_Fabricius',
       'https://www.novinky.cz/clanek/koktejl-da-habt-ihr-den-anderen-zazni-na-prazskem-hrade-a-slavata-leti-z-okna-15479',
       'https://english.radio.cz/node/8889193', 'https://germanhistorydocs.ghi-dc.org/pdf/eng/83_Defenstration_ENG.pdf',
       'https://en.wikipedia.org/wiki/Vilem_Slavata_of_Chlum', 'https://en.wikipedia.org/wiki/Polyxena_of_Lobkowicz',
       "https://www.worldhistory.org/Thirty_Years'_War/"]
TITLE = 'Vyhodili ťa z okna hradu. Namiesto iného muža'
NOTE = ('„Ty“ je Filip Fabricius, tajomník českej dvorskej kancelárie. Udalosti, mená a čísla sú z prameňov nižšie; pocity a drobné gestá sú dokreslené. Prečo vyhodili aj Fabriciusa, pramene uvádzajú rôzne: podľa Wikipédie preto, že chýbal druhý tajomník Pavel Michna; podľa svedectva z roku 1618 to žiadal mladý Smiřický, o ktorom Fabricius písal; podľa Novinky.cz sa miestodržiteľov príliš zastával. Rodisko (Mikulov alebo Mohelnica) pramene tiež uvádzajú rôzne. Prídomok von Hohenfall mu pridal cisár až po bitke na Bielej hore (1620). '
        'Výšku pádu pramene uvádzajú rôzne (asi 17 m Rádio Praha a Novinky.cz, 21 m Wikipédia). Príbeh o hnoji sa podľa historikov objavil až v neskorších protestantských letákoch; katolícki svedkovia písali o Panne Márii. '
        'Vysvetlenie so strmým svahom uvádza súdny lekár Jaromír Tesař (Novinky.cz). Počty mŕtvych v tridsaťročnej vojne sú odhady (často okolo 8 miliónov).')
LONG = {
 'slug': 'okno', 'kind': 'long', 'only': 'sk', 'date': '2027-01-04', 'mood': 'tension', 'scenes': L, 'review': [],
 'shorts': ['okno_pad', 'okno_dvere', 'okno_hnoj'], 'thumb_file': 'okno_thumb.jpg',
 'title5': [TITLE, 'Prežili pád z okna hradu. Hnoj to nebol', 'Cisár ťa za to odmenil. Menom', 'Jedno okno a tridsať rokov vojny', 'Sedemnásť metrov z okna. A všetci žijú'],
 'promise': 'Ako ten deň prebehol hodinu po hodine, prečo traja muži prežili pád z hradného okna a prečo letel z okna aj tajomník, ktorého nikto nechcel, a čo za to dostal.',
 'better_than': 'Iné videá o pražskej defenestrácii ju vysvetľujú zvonka a opakujú hnoj; naše ťa postaví do kože pisára, ktorého vyhodili namiesto iného muža, prejde jeden deň od rána do večera a ukáže, čo ich naozaj zachránilo.',
 'turns': IX('Chceli iného', 'Z toho okna', 'O deviatej', 'A Michna', 'Potom dvoch', 'Nepomôže', 'Šľachtici chytia', 'Vyhodia ho aj', 'A potom sa', 'Dopadneš', 'Lenže príbeh', 'A vtedy', 'Utečieš.', 'Pani domu', 'Podľa jedného', 'A tí dvaja', 'Von Hohenfall'),
 'choice': IX('Čo urobíš')[0], 'objection': IX('Možno si')[0], 'payoff': IX('Podľa jedného')[0], 'thumb': {'set': 'hradokno', 'cam': [.5, .5, 1, 1], 'puppets': []}, 'sources': SRC,
 'post': {'sk': {'title': TITLE, 'question': 'Ktorý svoj najhorší deň by si si dal do mena?', 'hashtags': '#história #praha #defenestrácia #príbeh #tridsaťročnávojna',
   'description': 'Praha, 23. mája 1618: šľachtici vyhodia z okna Pražského hradu dvoch cisárových miestodržiteľov aj ich pisára. Všetci traja prežijú a z toho dňa sa začne tridsaťročná vojna. ' + NOTE + '\n\nZdroje:\n' + '\n'.join(SRC)}}}

W9 = lambda at=0: R('okno', .5, .21, at)               # the window in 9:16 (the wall starts at x .42)
F9 = lambda kind='muz', x=.36, **k: FALL(kind, x, .14, **k)


def short(slug, angle, title, desc, q, scenes):
    return {'slug': slug, 'kind': 'short', 'only': 'sk', 'pair': 'okno', 'angle': angle, 'mood': 'tension', 'date': '2027-01-04', 'scenes': scenes,
            'thumb_file': slug + '_thumb.jpg', 'sources': SRC, 'thumb': {'set': 'hradokno', 'cam': [.5, .5, 1, 1], 'puppets': []},
            'post': {'sk': {'title': title, 'question': q, 'hashtags': '#história #praha #defenestrácia #shorts', 'description': desc + ' Celý príbeh je v dlhom videu.\n\nZdroje:\n' + '\n'.join(SRC)}}}

SH = [
 short('okno_pad', 'shock', 'Vyhodili ťa z okna hradu. A ty žiješ', 'Praha, 23. mája 1618: tajomník Filip Fabricius letel z okna Pražského hradu za dvoma cisárovými miestodržiteľmi. Všetci traja prežili. Prečo vyhodili aj jeho, pramene uvádzajú rôzne (napr. preto, že chýbal druhý tajomník Michna). Výška podľa prameňov asi 17 až 21 m. Pocity sú dokreslené.', 'Čo by si urobil ako prvé, keby si to prežil?', [
  S('Vyhodia ťa z okna hradu. Asi sedemnásť metrov.', 'hradokno', (.5, .4, 1.0, 1.2), [F9(dur=1.5, at='@okna')], W9(), big=[('17 m', '@sedemnásť', .5, .62)], sfx=[['knock', '@metrov']]),
  S('Praha, máj tisíc šesťsto osemnásť. Si tajomník na Pražskom hrade.', 'kancel', (.5, .5, 1.0, 1.2), [TY(.4, .3, arm2=[1.7, .3], arm_at='@tajomník')], R('pero', .76, .58, '@tajomník'), big=[('1618', '@tisíc', .5, .2)]),
  S('Šľachtici práve vyhodili z okna dvoch cisárových miestodržiteľov.', 'kancel', (.55, .5, 1.0, 1.25), [TH(.25, .3), PN(.12, .28), P('richtar', .7, .3, -1, lean=.4)], R('okno', .68, .42, '@okna'), sfx=[['knock', '@vyhodili']]),
  S('S tebou nikto nepočítal. Vraj chceli iného tajomníka, ale ten dnes chýba.', 'kancel', (.7, .5, 1.1, 1.4), [TY(.72, .3, arm=[.3, .4]), TH(.4, .3, arm2=[1.75, .1], arm_at='@chýba')], R('heart', .72, .3, '@chýba')),
  S('Ťahajú ťa za vlasy k oknu. A letíš.', 'hradokno', (.45, .4, 1.3, 1.0), [F9(spin=3.1, y=.5, dur=2.2, at='@letíš')], W9('@oknu')),
  S('Dopadneš. Máš len zopár modrín. A žijete všetci traja.', 'hradokno', (.4, .7, 1.3, 1.5), [P('muz', .36, .14, 1, yfrom=.6, y=.84, dur=.5), LIE('richtar', .24, .13, y=.87), LIE('richtar', .12, .13, y=.88)], big=[('3', '@traja', .5, .3)], sfx=[['knock', '@Dopadneš']]),
  S('Utečieš do Viedne. O pár rokov ti cisár k menu pridá prídomok.', 'throne', (.6, .5, 1.05, 1.3), [CI(.74, .3, arm2=[1.6, .4], arm_at='@prídomok'), TY(.4, .28, face=-1)], R('letter', .56, .4, '@menu')),
  S('Von Hohenfall. Pán z Vysokého pádu.', 'throne', (.55, .45, 1.2, 1.4), [CI(.74, .3), TY(.4, .28, face=-1)], big=[('HOHENFALL', '@Hohenfall', .5, .2), ('Z VYSOKÉHO PÁDU', '@pádu', .5, .3)], sfx=[['knock', '@pádu']]),
  S('Celý ten deň je v dlhom videu.', 'hradokno', (.5, .4, 1.2, 1.0), [], W9(0))]),
 short('okno_dvere', 'choice', 'Thurn búcha na dvere. Vydáš zraneného muža?', 'Praha, 23. mája 1618: sluhovia priniesli miestodržiteľa Viléma Slavatu, ktorého v ten deň vyhodili z okna Pražského hradu, do paláca Lobkovicovcov. Polyxena z Lobkovic ho grófovi Thurnovi nevydala. Pocity sú dokreslené.', 'Vydal by si ho, alebo by si povedal nie?', [
  S('Na dvere ti búcha gróf Thurn. Chce, aby si mu vydala zraneného muža.', 'night', (.65, .5, 1.0, 1.25), [TH(.82, .3, face=-1, arm2=[1.9, .5], arm_at='@búcha', beat=.4), PO(.56, .28, face=1)], big=[('BUM BUM', '@búcha', .5, .2)], sfx=[['knock', '@búcha']]),
  S('Praha, dvadsiateho tretieho mája tisíc šesťsto osemnásť.', 'town', (.5, .5, 1.0, 1.2), [P('muz', .4, .2, 1, from_=.15, dur=2)], big=[('1618', '@tisíc', .5, .2)]),
  S('Voláš sa Polyxena z Lobkovic. Tvoj muž je práve vo Viedni.', 'room', (.6, .5, 1.1, 1.35), [PO(.62, .3, arm2=[1.4, .4], arm_at='@Polyxena')], big=[('POLYXENA', '@Polyxena', .5, .2)]),
  S('V ten deň ráno vyhodili z okna hradu dvoch cisárových miestodržiteľov.', 'hradokno', (.5, .4, 1.0, 1.2), [F9('richtar', spin=1.45, y=.86, at='@vyhodili')], W9('@okna')),
  S('Jeden z nich, Slavata, teraz leží u teba doma v bezvedomí. Priniesli ho sluhovia.', 'room', (.5, .5, 1.05, 1.3), [LIE('richtar', .4, .18, y=.79), PO(.72, .28)], R('candle', .7, .5, '@bezvedomí')),
  S('Za dverami stojí muž, ktorý dnes ráno viedol dav na hrade.', 'night', (.6, .5, 1.1, 1.3), [TH(.82, .3, face=-1, arm2=[1.9, .5], arm_at='@viedol'), PO(.56, .28, face=1)]),
  S('Vydáš ho, alebo povieš nie?', 'night', (.6, .5, 1.2, 1.4), [PO(.56, .28, face=1, arm2=[1.2, .3], arm_at='@Vydáš'), TH(.82, .3, face=-1)], big=[('?', '@nie', .5, .2)]),
  S('Ty povieš nie. A Thurn odíde bez neho.', 'night', (.6, .5, 1.25, 1.05), [PO(.56, .28, face=1, arm2=[1.5, .2], arm_at='@nie'), TH(1.15, .3, face=1, from_=.8, dur=2.5, at='@odíde')], big=[('NIE', '@nie', .5, .2)], sfx=[['knock', '@nie']]),
  S('Prečo Slavata letel z okna a kto letel s ním, je v dlhom videu.', 'night', (.6, .5, 1.0, 1.25), [PO(.56, .28, face=1)], R('key', .3, .42, '@dlhom'))]),
 short('okno_hnoj', 'number', 'Traja muži vypadli z okna hradu. Nikto nezomrel', 'Praha, 23. mája 1618: z okna Pražského hradu vyhodili troch mužov a všetci prežili. Katolícki svedkovia písali o Panne Márii, neskoršie protestantské letáky o hnoji; súdny lekár Jaromír Tesař (Novinky.cz) vysvetľuje pád strmým svahom pod oknom. Výška podľa prameňov asi 17 až 21 m.', 'Čomu by si veril ty?', [
  S('Asi sedemnásť metrov z okna. Traja muži. Nikto nezomrel.', 'hradokno', (.5, .4, 1.0, 1.2), [F9(spin=1.45, y=.87, dur=1.2), F9('richtar', .26, spin=1.45, y=.88, dur=1.3, at='@Traja'), F9('richtar', .14, spin=1.45, y=.88, dur=1.3, at='@muži')], W9(), big=[('17 m', '@sedemnásť', .5, .62)], sfx=[['knock', '@Nikto']]),
  S('Pražský hrad, máj tisíc šesťsto osemnásť. Šľachtici vyhodia z okna dvoch miestodržiteľov a ich tajomníka.', 'kancel', (.55, .5, 1.0, 1.2), [TH(.25, .3, arm2=[1.75, .1], arm_at='@vyhodia'), P('richtar', .66, .3, -1), TY(.84, .28)], R('okno', .68, .42, '@okna'), big=[('1618', '@tisíc', .5, .2)]),
  S('Katolíci napíšu: zachytila ich Panna Mária.', 'church', (.5, .4, 1.0, 1.2), [P('zena', .5, .34, -1, arm=[.6, .4], arm2=[2.6, .3], arm_at='@zachytila')], R('heart', .5, .3, '@Mária')),
  S('Neskoršie protestantské letáky budú tvrdiť: spadli do hnoja.', 'desk', (.5, .5, 1.0, 1.25), [P('muz', .36, .3, 1, arm=[1.2, .4], arm2=[1.5, .3], arm_at='@tvrdiť')], R('letter', .66, .46, '@letáky'), big=[('HNOJ', '@hnoja', .5, .2)]),
  S('Príbeh o hnoji pozná každý. Lenže je to asi neskorší výmysel.', 'hradokno', (.4, .6, 1.25, 1.0), [LIE('muz', .36, .14, y=.85)], big=[('VÝMYSEL?', '@výmysel', .5, .3)], sfx=[['knock', '@výmysel']]),
  S('Súdny lekár hovorí o strmom svahu pod oknom. Ten ich pád pribrzdil.', 'hradokno', (.4, .65, 1.0, 1.35), [P('muz', .22, .13, 1, yfrom=.72, y=.86, from_=.38, lean=.5, dur=2, at='@pribrzdil')], W9('@oknom'), big=[('SVAH', '@svahu', .5, .3)]),
  S('Celý ten deň je v dlhom videu. Sedemnásť metrov a nikto nezomrel.', 'hradokno', (.5, .4, 1.2, 1.0), [LIE('muz', .36, .14, y=.85), LIE('richtar', .24, .13, y=.87), LIE('richtar', .12, .13, y=.88)], W9(0), big=[('17 m', '@Sedemnásť', .5, .62)])]),
]

# STATUS 2026-12-31: did NOT pass the review gate (3 independent rounds); not in week/sets.json. Only what the reviewers said:
REVIEW = [
 {'round': 1, 'who': 'fakty', 'hook': 8, 'twist': 5, 'tension': 6, 'truth': 6, 'weakest': 'Zvrat (svah namiesto zázraku a hnoja) je sklamanie podané ako prednáška hneď po vrchole; skutočný zvrat Hohenfall prezrádza názov.'},
 {'round': 2, 'who': 'fakty', 'hook': 8, 'twist': 5, 'tension': 6, 'truth': 7, 'weakest': 'Koniec je prednáška a zhrnutie a skutočný zvrat (chceli Michnu) ostal nevyužitý.'},
 {'round': 3, 'who': 'fakty', 'hook': 8, 'twist': 5, 'tension': 6, 'truth': 6, 'weakest': 'Zvrat s Michnom je prezradený v scénach 2-3 a 15 a scéna 32 mu odporuje; svedectvo z 1618 hovorí, že Smiřický Fabriciusa prenasledoval, nie naopak.'}]

if __name__ == '__main__':
    old = os.path.join(D, 'okno.json')
    LONG['review'] = REVIEW
    json.dump(LONG, open(old, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for it in SH: json.dump(it, open(os.path.join(D, it['slug'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', len(L), 'scenes')
