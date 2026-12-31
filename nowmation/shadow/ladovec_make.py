#!/usr/bin/env python3
"""Príbehobox 2027-01-04: Ötzi, the man in the ice: his LAST DAY told to "you", then the find in 1991 and the arrow found in 2001 (long + 3 Shorts).
    python3 ladovec_make.py
Sources in SRC: en.wikipedia Ötzi, iceman.it (South Tyrol Museum of Archaeology, the discovery), National Geographic (final climb 2019; what we know
after 30 years), history.com and livescience.com (the profile by the Munich detective Alexander Horn), archaeology.org 1998 (return to Bolzano).
Where sources differ (how long before death he ate: 30 min to 2 h; the age of the hand wound), the script avoids the exact figure.
Feelings and small gestures of "you" are told, not documented: the description says so."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))


def P(kind, x, s=.44, face=1, **k):
    d = dict(kind=kind, x=x, s=s, face=face, **k)
    if 'from_' in d: d['from'] = d.pop('from_')
    return d
OT = lambda x=.45, s=.44, face=1, **k: P('otzi', x, s, face, **{'arm': [.5, .5], **k})            # you, the man from the ice
OB = lambda x=.45, s=.44, face=1, **k: OT(x, s, face, **{'hold': 'bow', 'arm': [1.0, .6], **k})
SIT = lambda x=.42, s=.42, face=1, **k: P('otzi', x, s, face, **{'sit': True, 'arm': [1.4, .6], **k})
ICE = lambda x=.5, s=.3, y=.83, **k: P('otzi', x, s, 1, y=y, lean=1.45, **k)                     # lying in the ice
HU = lambda x=.24, s=.42, face=1, **k: P('muz', x, s, face, **k)                                  # a man of 1991 / 2001
ER = lambda x=.34, s=.4, face=1, **k: P('zena', x, s, face, **k)


def S(say, set_, cam=(.5, .5, 1.0, 1.14), pup=(), red=None, big=None, sfx=None):
    d = {'say': say, 'set': set_, 'cam': list(cam), 'puppets': list(pup), 'hold': .14}
    if red: d['red'] = red
    if big: d['big'] = [dict(t=t, at=a, x=x, y=y) for t, a, x, y in big]
    if sfx: d['sfx'] = sfx
    return d
R = lambda kind, x, y, at=0: dict(kind=kind, x=x, y=y, at=at)

L = [
 # 0-4 hook
 S('V ľadovci leží mŕtvy muž. Všetci si myslia, že je to horolezec.', 'ladovec', (.5, .6, 1.0, 1.25), [ICE(), HU(.2, .36), ER(.28, .34)], sfx=[['knock', '@horolezec']]),
 S('Mýlia sa o vyše päťtisíc rokov.', 'ladovec', (.5, .6, 1.25, 1.0), [ICE()], big=[('5000+', '@päťtisíc', .5, .2)], sfx=[['knock', '@päťtisíc']]),
 S('A desať rokov sa budú mýliť aj v tom, ako zomrel.', 'ladovec', (.5, .5, 1.0, 1.3), [OB(.5, .38, lean=.2)], big=[('?', '@zomrel', .5, .2)]),
 S('Pravdu ukáže až röntgen. A potom príde otázka, na ktorú dodnes nikto nevie odpovedať.', 'room', (.5, .5, 1.0, 1.3), [ICE(.4, .26, y=.79)], big=[('?', '@otázka', .5, .2)]),
 # 5-12 the find, 1991
 S('Ötztalské Alpy, devätnásteho septembra tisíc deväťsto deväťdesiat jeden.', 'ladovec', (.5, .5, 1.0, 1.15), [HU(.2, .36, from_=.02, dur=3), ER(.3, .34, from_=.1, dur=3)], big=[('1991', '@tisíc', .5, .2)]),
 S('Nemeckí turisti, manželia Helmut a Erika Simonovci, uvidia, ako z ľadu trčí horná polovica tela.', 'ladovec', (.45, .6, 1.0, 1.25), [HU(.22, .36, arm2=[1.6, .3], arm_at='@uvidia'), ER(.3, .34), ICE(.6)]),
 S('Ľad ho chránil tisíce rokov.', 'ladovec', (.55, .65, 1.2, 1.4), [ICE(.6)]),
 S('Polícia aj záchranári si myslia, že je to obeť nehody v horách.', 'ladovec', (.5, .6, 1.05, 1.3), [P('straz', .3, .38, 1), HU(.4, .36), ICE(.6)]),
 S('Preto ho z ľadu vysekávajú nahrubo, bez archeológa. Pri vysekávaní mu poškodia bedro a pri prevoze mu zlomia ľavú ruku.', 'ladovec', (.55, .65, 1.1, 1.35), [HU(.42, .36, arm=[1.6, .5], arm2=[2.6, .2], arm_at='@poškodia', beat=.5), ICE(.6)], sfx=[['knock', '@zlomia']]),
 S('Pri tele nájdu sekeru. Slávny horolezec Reinhold Messner uvidí jej kresbu a spozornie.', 'desk', (.5, .5, 1.0, 1.25), [HU(.36, .42, arm2=[1.5, .3], arm_at='@spozornie')], R('axe', .66, .46, '@sekeru'), sfx=[['knock', '@spozornie']]),
 S('Toto nie je sekera dnešného horolezca. Toto je niečo veľmi staré.', 'desk', (.6, .45, 1.2, 1.5), [HU(.36, .42)], R('axe', .66, .46, 0)),
 S('Pri tele ležia aj kúsky kože, šnúrky, seno a palica, o ktorej sa neskôr ukáže, že je to luk.', 'ladovec', (.55, .65, 1.1, 1.4), [ICE(.6)], R('arrow', .4, .6, '@palica')),
 S('Odvezú ho do Innsbrucku a uložia do chladiacej komory, kde je zima ako v ľadovci.', 'room', (.4, .5, 1.0, 1.25), [ICE(.4, .26, y=.79)], R('candle', .8, .5, '@komory'), big=[('INNSBRUCK', '@Innsbrucku', .5, .2)]),
 S('Archeológ Konrad Spindler povie: aspoň štyritisíc rokov. Neskoršie merania ukážu vyše päťtisíc.', 'room', (.5, .5, 1.0, 1.3), [HU(.6, .42, -1, arm2=[1.6, .3], arm_at='@povie'), ICE(.32, .26, y=.79)], big=[('5000+', '@päťtisíc', .5, .2)], sfx=[['knock', '@päťtisíc']]),
 S('Je to najstaršia prirodzená múmia človeka v Európe. Dostane meno Ötzi.', 'room', (.5, .5, 1.0, 1.25), [ICE(.4, .26, y=.79)], big=[('ÖTZI', '@Ötzi', .5, .2)]),
 # 15-18 the theory, the objection
 S('A ako zomrel? Muž vysoko v horách, zima, možno búrka.', 'ladovec', (.5, .5, 1.1, 1.35), [OB(.5, .38, lean=.35)], big=[('ZIMA?', '@zima', .5, .2)]),
 S('Podľa jednej teórie pred niečím utekal a hory ho vyčerpali.', 'ladovec', (.5, .5, 1.0, 1.3), [OB(.6, .38, from_=.3, dur=3, lean=.2)]),
 S('Takto sa o ňom hovorí celých desať rokov.', 'ladovec', (.5, .6, 1.2, 1.0), [ICE()], big=[('10 ROKOV', '@desať', .5, .2)]),
 S('Priznaj sa, aj ty by si si to myslel. Znie to logicky.', 'ladovec', (.5, .6, 1.0, 1.2), [ICE()]),
 # 19-27 the X-ray, the missing shaft
 S('Lenže v roku dvetisíc jeden ho znova zrentgenujú.', 'room', (.5, .5, 1.0, 1.3), [ICE(.4, .26, y=.79), HU(.66, .42, -1)], big=[('2001', '@dvetisíc', .5, .2)]),
 S('V ľavom pleci má kamenný hrot šípu.', 'room', (.4, .5, 1.2, 1.6), [ICE(.4, .26, y=.79)], R('arrow', .42, .42, '@hrot'), sfx=[['knock', '@šípu']]),
 S('Päťtisíc rokov ležal v ľade a desať rokov ho skúmali vedci. A celý ten čas mal v pleci hrot, ktorý si nikto nevšimol.', 'room', (.4, .5, 1.5, 1.2), [ICE(.4, .26, y=.79)], R('arrow', .42, .42, 0)),
 S('Ötzi neumrzol. Niekto ho zozadu trafil šípom.', 'sedlo', (.35, .6, 1.4, 1.1), [ICE(.32, .3, y=.8)], big=[('ZABITÝ', '@trafil', .5, .2)], sfx=[['knock', '@šípom']]),
 S('Neskoršie vyšetrenia ukážu, že šíp mu pretrhol tepnu pod kľúčnou kosťou. Vykrvácal veľmi rýchlo.', 'sedlo', (.35, .6, 1.2, 1.4), [ICE(.32, .3, y=.8)], R('heart', .34, .5, '@tepnu')),
 S('A ešte niečo. Drievko šípu chýba.', 'room', (.4, .5, 1.0, 1.3), [ICE(.4, .26, y=.79)], R('arrow', .42, .42, '@Drievko'), big=[('?', '@chýba', .5, .2)], sfx=[['knock', '@chýba']]),
 S('Niekto ho zrejme vytiahol a hrot zostal v rane. Vytiahol ho Ötzi sám? Alebo k nemu prišiel vrah?', 'sedlo', (.45, .55, 1.0, 1.3), [ICE(.32, .3, y=.8), P('muz', .7, .32, -1, from_=.95, dur=3, at='@prišiel')]),
 S('Ak to bol vrah, stál pri ňom, keď umieral.', 'sedlo', (.45, .55, 1.3, 1.5), [ICE(.32, .3, y=.8), P('muz', .5, .32, -1, hold='bow')], sfx=[['knock', '@umieral']]),
 S('Čo sa stalo predtým? Aby to zistili, musia vedci poskladať jeho posledných tridsaťtri hodín.', 'desk', (.5, .5, 1.0, 1.25), [HU(.36, .42, arm=[1.2, .4])], R('book', .66, .46, '@vrátiť'), big=[('33 HODÍN', '@tridsaťtri', .5, .2)]),
 # 28-38 his last day, each step a new threat
 S('Prezradí to peľ stromov v jeho čreve. Každý úsek cesty mu tam zanechal iný peľ.', 'forest', (.5, .45, 1.1, 1.35), [OB(.45)], R('heart', .3, .4, '@peľ')),
 S('Tridsaťtri hodín pred smrťou je Ötzi v ihličnatom lese vysoko v horách. Je koniec jari alebo začiatok leta.', 'forest', (.5, .5, 1.0, 1.2), [OB(.4, from_=.2, dur=3)], R('heart', .7, .36, '@leta'), big=[('33 HODÍN', '@Tridsaťtri', .5, .2)]),
 S('Potom zíde dolu do údolia. V tých dňoch sa stane niečo zlé.', 'udolie', (.5, .6, 1.0, 1.2), [OB(.6, face=-1, from_=.9, dur=3)], sfx=[['knock', '@zlé']]),
 S('Pravú ruku má porezanú až po kosť, medzi palcom a ukazovákom. Rana sa ešte nestihla zahojiť.', 'udolie', (.45, .45, 1.2, 1.5), [OT(.45, arm=[1.6, .3])], R('heart', .62, .36, '@kosť')),
 S('Vyzerá to ako obranná rana z boja zblízka. Niekto naňho zrejme už raz zaútočil.', 'udolie', (.5, .5, 1.0, 1.2), [OT(.36, arm2=[2.0, .2], arm_at='@obranná'), HU(.6, .44, -1, arm2=[1.7, .3], arm_at='@zaútočil')], sfx=[['knock', '@zaútočil']]),
 S('Kriminalista Alexander Horn z Mníchova si myslí, že ten boj Ötzi vyhral. Lenže súper možno žije.', 'udolie', (.6, .5, 1.0, 1.3), [OT(.36, arm2=[2.8, .2], arm_at='@vyhral'), HU(.8, .4, -1, from_=1.0, dur=2.5, at='@žije')]),
 S('A Ötzi stúpa späť do hôr. Asi dvetisíc metrov do kopca za pol dňa.', 'ladovec', (.5, .55, 1.0, 1.2), [OB(.6, .4, from_=.2, dur=4)], big=[('2000 m', '@dvetisíc', .5, .2)]),
 S('Uteká? Ak áno, na útek má dosť čudnú výzbroj.', 'udolie', (.5, .5, 1.05, 1.3), [OB(.45)], big=[('?', '@Uteká', .5, .2)]),
 S('Luk nemá hotový. Zo štrnástich šípov majú hrot len dva.', 'udolie', (.5, .5, 1.1, 1.35), [OB(.45, arm2=[1.4, .5], arm_at='@Luk')], R('arrow', .72, .4, '@šípov'), big=[('2 / 14', '@štrnástich', .5, .2)]),
 S('Ide vysoko do hôr s lukom, z ktorého sa nedá strieľať.', 'ladovec', (.5, .5, 1.2, 1.0), [OB(.5, .38)], sfx=[['knock', '@nestrieľa']]),
 # 38-45 the pass
 S('Vyjde až na sedlo vo výške vyše tritisíc metrov.', 'sedlo', (.45, .55, 1.0, 1.25), [SIT(.42)], R('axe', .7, .64, '@Zloží'), big=[('3210 m', '@tritisíc', .5, .2)]),
 S('Niekedy v posledných hodinách sa poriadne naje: sušené mäso z kozorožca a jeleňa, tuk a obilie.', 'sedlo', (.42, .6, 1.2, 1.5), [SIT(.42, arm=[2.2, .4], beat=.2)]),
 S('Kriminalista Horn si myslí, že jedol práve tu. Zloží si luk aj sekeru a sadne si.', 'sedlo', (.45, .55, 1.1, 1.3), [SIT(.42, arm2=[.4, .5], arm_at='@Odloží')], R('axe', .7, .64, '@sekeru')),
 S('Podľa Horna neuteká, ale odpočíva.', 'sedlo', (.45, .55, 1.0, 1.2), [SIT(.42)], R('book', .76, .4, '@Horn')),
 S('Čo by si urobil ty? Sedel by si a jedol, alebo by si sa ešte raz obzrel?', 'sedlo', (.45, .55, 1.1, 1.3), [SIT(.42, arm2=[.6, .4], arm_at='@obzrel')], big=[('?', '@obzrel', .5, .2)]),
 S('Ötzi sedí. A niekto za ním, podľa Horna asi tridsať metrov ďaleko, napne luk. Ötzi nič netuší.', 'sedlo', (.6, .55, 1.0, 1.25), [SIT(.3), P('muz', .86, .3, -1, hold='bow', arm=[1.6, .2], arm2=[1.7, .1], arm_at='@napne')], big=[('30 m', '@tridsať', .5, .2)]),
 S('Šíp ho zasiahne zozadu. Strelca asi ani nevidí.', 'sedlo', (.35, .55, 1.3, 1.6), [SIT(.3, lean=.7)], R('arrow', .38, .42, '@Šíp'), sfx=[['knock', '@zasiahne']]),
 S('Má aj ťažké zranenie hlavy, možno z pádu, možno z úderu.', 'sedlo', (.35, .6, 1.4, 1.2), [ICE(.32, .3, y=.8)]),
 # 46-55 the axe, the end
 S('Horn postupuje ako pri každej vražde. Čo zostalo na mieste činu?', 'desk', (.5, .5, 1.0, 1.25), [HU(.36, .42, arm2=[1.7, .4], arm_at='@zostalo')], R('book', .66, .46, '@vražde')),
 S('Spomínaš si na sekeru, pri ktorej Messner spozornel?', 'desk', (.6, .45, 1.2, 1.0), [HU(.36, .42)], R('axe', .66, .46, '@sekeru')),
 S('Ležala pri ňom celých päťtisíc rokov. Medená sekera, najcennejšia vec, akú mal.', 'sedlo', (.66, .58, 1.4, 1.7), [ICE(.32, .3, y=.8)], R('axe', .66, .6, '@Ležala'), big=[('ZOSTALA', '@najcennejšia', .5, .2)], sfx=[['knock', '@najcennejšia']]),
 S('Zlodej by ju zobral. Horn preto lúpež vylučuje.', 'desk', (.5, .5, 1.0, 1.2), [HU(.36, .42, arm2=[1.7, .4], arm_at='@vylučuje')], R('axe', .66, .46, '@zobral')),
 S('Podľa neho to bolo osobné. Možno pokračovanie boja, z ktorého má tú ranu na ruke.', 'udolie', (.5, .5, 1.0, 1.25), [OT(.36), HU(.6, .44, -1, arm2=[1.7, .3], arm_at='@osobné')], R('heart', .48, .36, '@osobné')),
 S('Vrah ho možno poznal. Možno k nemu prišiel, vytiahol drievko šípu a sekeru nechal ležať.', 'sedlo', (.55, .58, 1.0, 1.35), [ICE(.32, .3, y=.8), P('muz', .56, .32, -1, hold='bow')], R('axe', .7, .62, '@sekeru')),
 S('Kto to bol, už nezistí nikto. Novinári tomu hovoria najstarší nevyriešený prípad na svete.', 'ladovec', (.5, .5, 1.0, 1.2), [P('muz', .7, .36, -1, hold='bow')], big=[('?', '@nikto', .5, .2)]),
 S('Ötzi dnes leží v múzeu v Bolzane, v chladenej komore.', 'room', (.5, .5, 1.0, 1.2), [ICE(.45, .26, y=.79), HU(.2, .34), ER(.28, .32)], R('candle', .8, .5, '@Bolzane')),
 S('Kto podľa teba vytiahol drievko šípu: Ötzi sám, alebo vrah? Napíš to do komentárov.', 'sedlo', (.5, .5, 1.25, 1.0), [SIT(.42)], R('axe', .7, .62, '@nechal')),
]
IX = lambda *ps: [next(i for i, sc in enumerate(L) if sc['say'].startswith(q)) for q in ps]

SRC = ['https://en.wikipedia.org/wiki/%C3%96tzi', 'https://www.iceman.it/en/the-discovery/',
       'https://www.nationalgeographic.com/history/article/scientists-reconstruct-otzi-iceman-final-climb',
       'https://www.nationalgeographic.com/history/article/tzi-the-iceman-what-we-know-30-years-after-his-discovery',
       'https://www.history.com/articles/cracking-the-worlds-oldest-cold-case', 'https://www.livescience.com/56199-otzi-iceman-killed-by-sneak-attack.html',
       'https://archive.archaeology.org/9805/newsbriefs/iceman.html']
TITLE = 'Desať rokov si mysleli, že umrzol. Potom röntgen'
NOTE = ('Udalosti, miesta a čísla sú z prameňov nižšie; drobné gestá v obraze sú dokreslené. '
        'Priebeh posledných hodín poznáme z peľu a zvyškov jedla v jeho tele; pramene sa líšia v detailoch (kedy presne jedol: pol hodiny až dve hodiny pred smrťou; či bola rana na ruke stará deň-dva alebo viac dní; kde zjedol posledné jedlo: podľa Horna priamo na sedle, podľa botanikov v lese pod ním). Telo bolo v rokoch 1991 až 1998 v Innsbrucku, od roku 1998 je v múzeu v Bolzane. '
        'Že strieľal niekto zozadu asi z 30 metrov, že išlo o osobný spor a nie o lúpež je záver kriminalistu Alexandra Horna, nie istota.')
LONG = {
 'slug': 'ladovec', 'kind': 'long', 'only': 'sk', 'date': '2027-01-04', 'mood': 'tension', 'scenes': L, 'review': [],
 'shorts': ['ladovec_sip', 'ladovec_obzri', 'ladovec_metre'], 'thumb_file': 'ladovec_thumb.jpg',
 'title5': [TITLE, 'Zabili ho pri jedle. Pred 5000 rokmi', 'Vrah nechal to najcennejšie. Prečo?', 'Muž z ľadu nezamrzol', 'Toto je najstarší nevyriešený prípad vraždy'],
 'promise': 'Posledný deň muža z ľadovca hodinu po hodine, prečo si desať rokov všetci mysleli, že zamrzol, a čo vrah nechal na mieste.',
 'better_than': 'Iné videá o Ötzim vymenúvajú, čo všetko o ňom vedci zistili; naše ide ako vyšetrovanie: najprv omyl, potom röntgen, chýbajúce drievko šípu a nakoniec jedna otázka: prečo vrah nechal medenú sekeru.',
 'turns': IX('Mýlia sa', 'Preto ho', 'Toto nie je', 'Archeológ', 'Lenže v roku', 'Ötzi neumrzol', 'A ešte niečo', 'Ak to bol', 'Potom zíde', 'Vyzerá to', 'Uteká', 'Ötzi sedí', 'Spomínaš', 'Ležala', 'Vrah ho možno'),
 'choice': IX('Čo by si urobil')[0], 'objection': IX('Priznaj sa')[0], 'payoff': IX('Ležala')[0], 'thumb': {'set': 'sedlo', 'cam': [.5, .5, 1, 1], 'puppets': []}, 'sources': SRC,
 'post': {'sk': {'title': TITLE, 'question': 'Kto podľa teba vytiahol drievko šípu: Ötzi sám, alebo vrah?', 'hashtags': '#ötzi #história #alpy #záhada #príbeh',
   'description': 'V septembri 1991 našli turisti v ľadovci na hranici Rakúska a Talianska telo muža. Mysleli si, že je to horolezec. Bol starý vyše 5000 rokov a až v roku 2001 röntgen ukázal hrot šípu v jeho pleci. ' + NOTE + '\n\nZdroje:\n' + '\n'.join(SRC)}}}


def short(slug, angle, title, desc, q, scenes):
    return {'slug': slug, 'kind': 'short', 'only': 'sk', 'pair': 'ladovec', 'angle': angle, 'mood': 'tension', 'date': '2027-01-04', 'scenes': scenes,
            'thumb_file': slug + '_thumb.jpg', 'sources': SRC, 'thumb': {'set': 'sedlo', 'cam': [.5, .5, 1, 1], 'puppets': []},
            'post': {'sk': {'title': title, 'question': q, 'hashtags': '#ötzi #história #alpy #shorts', 'description': desc + ' Celý príbeh je v dlhom videu.\n\nZdroje:\n' + '\n'.join(SRC)}}}

I9 = lambda x=.5, **k: ICE(min(.86, x + .26), .26, y=.8, **k)
SH = [
 short('ladovec_sip', 'shock', 'Mysleli si, že umrzol. Potom našli hrot šípu', 'Ötzi, muž z ľadovca v Alpách: našli ho v roku 1991, je starý vyše 5000 rokov a v roku 2001 röntgen ukázal v jeho ľavom pleci kamenný hrot šípu.', 'Čo by si si myslel ty, keby si ho našiel?', [
  S('Desať rokov si mysleli, že umrzol. Potom našli hrot šípu.', 'ladovec', (.5, .6, 1.0, 1.25), [I9()], R('arrow', .5, .5, '@šípu'), big=[('10 ROKOV', 0, .5, .2)], sfx=[['knock', '@šípu']]),
  S('Alpy, september tisíc deväťsto deväťdesiat jeden. Turisti uvidia v ľade telo muža.', 'ladovec', (.5, .6, 1.0, 1.2), [HU(.24, .24), ER(.36, .22), I9(.62)], big=[('1991', '@tisíc', .5, .2)]),
  S('Všetci si myslia, že je to horolezec, ktorý tu nedávno zahynul.', 'ladovec', (.5, .6, 1.05, 1.3), [HU(.3, .24, arm2=[1.6, .3], arm_at='@myslia'), I9(.62)]),
  S('Lenže pri ňom leží medená sekera. Neskôr sa ukáže, že je starý vyše päťtisíc rokov.', 'room', (.5, .5, 1.0, 1.25), [I9(.4)], R('axe', .66, .46, '@sekeru'), big=[('5000+', '@päťtisíc', .5, .2)], sfx=[['knock', '@päťtisíc']]),
  S('Volajú ho Ötzi. A vraj ho v horách zabila zima.', 'ladovec', (.5, .5, 1.0, 1.2), [OB(.5, .26, lean=.2)], big=[('ÖTZI', '@Ötzi', .5, .2)]),
  S('V roku dvetisíc jeden ho znova zrentgenujú.', 'room', (.5, .5, 1.0, 1.3), [I9(.4), HU(.7, .28, -1)], big=[('2001', '@dvetisíc', .5, .2)]),
  S('V ľavom pleci má kamenný hrot šípu. Niekto ho zozadu trafil šípom.', 'sedlo', (.4, .55, 1.2, 1.5), [SIT(.5, .26, lean=.7)], R('arrow', .4, .45, '@hrot'), big=[('ZABITÝ', '@trafil', .5, .2)], sfx=[['knock', '@trafil']]),
  S('A vrah mu nevzal najcennejšiu vec. Akú a prečo, sa dozvieš v dlhom videu.', 'sedlo', (.6, .6, 1.0, 1.3), [I9(.36)], R('axe', .66, .6, '@najcennejšiu'), big=[('?', '@Akú', .5, .2)])]),
 short('ladovec_obzri', 'choice', 'Za tebou niekto napína luk. Obzrieš sa?', 'Ötzi pred vyše 5000 rokmi: posledné jedlo zjedol krátko pred smrťou vo výške vyše 3000 metrov a šíp ho zasiahol zozadu. Že strieľal asi z 30 metrov, je záver kriminalistu Alexandra Horna. Pocity sú dokreslené.', 'Ostal by si sedieť, alebo by si sa obzrel?', [
  S('Za tebou niekto napína luk. Obzrieš sa?', 'sedlo', (.6, .55, 1.0, 1.25), [SIT(.3, .28), P('muz', .86, .2, -1, hold='bow', arm=[1.6, .2], arm2=[1.7, .1], arm_at='@napína')], big=[('?', 0, .5, .2)], sfx=[['knock', '@luk']]),
  S('Alpy, pred vyše päťtisíc rokmi. Sedíš vo výške vyše tritisíc metrov.', 'sedlo', (.5, .5, 1.0, 1.2), [SIT(.42, .28)], big=[('3210 m', '@tritisíc', .5, .2)]),
  S('Pol dňa si stúpal z údolia. Pravú ruku máš porezanú až po kosť.', 'ladovec', (.5, .5, 1.05, 1.3), [OB(.5, .26, from_=.2, dur=3)], R('heart', .5, .36, '@kosť')),
  S('Teraz si zložíš veci, sadneš si a ješ mäso z kozorožca. Aspoň tak si to myslí vyšetrovateľ.', 'sedlo', (.45, .55, 1.1, 1.35), [SIT(.42, .28, arm2=[2.2, .4], arm_at='@ješ')], R('axe', .74, .62, '@veci')),
  S('Tvoj luk ešte nie je hotový. Skoro žiadny šíp nemá hrot.', 'udolie', (.5, .5, 1.05, 1.3), [OB(.45, .28)], R('arrow', .72, .4, '@hrot')),
  S('Ostaneš sedieť, alebo sa obzrieš?', 'sedlo', (.45, .55, 1.2, 1.4), [SIT(.42, .28, arm2=[.6, .4], arm_at='@obzrieš')], big=[('?', '@obzrieš', .5, .2)]),
  S('Podľa vyšetrovateľa ostal Ötzi sedieť. Šíp ho zasiahol zozadu, asi z tridsiatich metrov.', 'sedlo', (.4, .55, 1.2, 1.5), [SIT(.5, .26, lean=.7)], R('arrow', .4, .45, '@Šíp'), big=[('30 m', '@tridsiatich', .5, .2)], sfx=[['knock', '@zasiahol']]),
  S('Prečo pri ňom zostala medená sekera, je v dlhom videu.', 'sedlo', (.5, .5, 1.25, 1.0), [I9(.4)], R('axe', .7, .62, '@sekera'))]),
 short('ladovec_metre', 'number', '92 metrov rozhodlo, komu patrí múmia', 'Ötzi: telo našli v septembri 1991 na hranici Rakúska a Talianska, odviezli ho do Innsbrucku a meranie 2. októbra 1991 ukázalo, že ležal 92,56 metra v Taliansku. Dnes je v múzeu v Bolzane.', 'Komu by si ho dal ty?', [
  S('Deväťdesiatdva metrov. Práve toľko rozhodlo, ktorej krajine patrí najstaršia prirodzená múmia Európy.', 'ladovec', (.5, .6, 1.0, 1.25), [I9(.5)], big=[('92 m', '@Deväťdesiatdva', .5, .2)], sfx=[['knock', '@metrov']]),
  S('September tisíc deväťsto deväťdesiat jeden. Na ľadovci medzi Rakúskom a Talianskom leží telo.', 'ladovec', (.5, .6, 1.0, 1.2), [I9(.5), HU(.24, .24)], big=[('1991', '@tisíc', .5, .2)]),
  S('Všetci si myslia, že je to horolezec. Odvezú ho do rakúskeho Innsbrucku.', 'room', (.5, .5, 1.0, 1.25), [I9(.4), HU(.7, .28, -1)], big=[('INNSBRUCK', '@Innsbrucku', .5, .2)]),
  S('Tam archeológ zistí, že muž je starý aspoň štyritisíc rokov.', 'room', (.5, .5, 1.1, 1.35), [I9(.4)], R('axe', .7, .46, '@zistí'), big=[('4000+', '@štyritisíc', .5, .2)], sfx=[['knock', '@štyritisíc']]),
  S('Až potom zmerajú hranicu. Telo ležalo deväťdesiatdva metrov za hranicou, v Taliansku.', 'ladovec', (.5, .6, 1.0, 1.25), [I9(.6), HU(.3, .24, arm2=[1.7, .2], arm_at='@zmerajú')], big=[('ITÁLIA', '@Taliansku', .5, .2)]),
  S('Dnes leží v múzeu v talianskom Bolzane. Volajú ho Ötzi.', 'room', (.5, .5, 1.0, 1.2), [I9(.45), HU(.2, .24), ER(.3, .22)], big=[('ÖTZI', '@Ötzi', .5, .2)]),
  S('A desať rokov po náleze našli v jeho pleci hrot šípu.', 'room', (.4, .5, 1.2, 1.5), [I9(.45)], R('arrow', .46, .44, '@hrot'), sfx=[['knock', '@šípu']]),
  S('Kto ho zabil, nevie nikto. Jeho posledný deň je v dlhom videu.', 'sedlo', (.5, .5, 1.25, 1.0), [SIT(.42, .28)], R('axe', .7, .62, '@posledný'))]),
]

# independent reviews (separate subagents, fact checker + head writer + Slovak editor in one, who did not write the script); only what they said
HISTORY = [
 {'round': 1, 'who': 'fakty', 'hook': 8, 'twist': 4, 'tension': 6, 'truth': 7, 'weakest': 'Röntgenový zvrat odhaľuje to, čo divák už videl (šíp v úvode), a pasáž o vyslobodzovaní a hranici zabíja napätie.'},
 {'round': 2, 'who': 'fakty', 'hook': 8, 'twist': 6, 'tension': 6, 'truth': 8, 'weakest': 'Sekera nie je odhalenie, divák ju pozná od scény 10; pasáže o datovaní a peľovej trase sú ako prednáška.'},
 {'round': 3, 'who': 'fakty', 'hook': 8, 'twist': 8, 'tension': 7, 'truth': 7, 'weakest': 'Scéna 22 si vymyslela desať rokov v múzeu a sloveso zamrzol znamená niečo iné ako umrzol.'},
 {'round': 4, 'who': 'fakty', 'hook': 8, 'twist': 8, 'tension': 7, 'truth': 8, 'weakest': 'Úsek od scény 6 po 14 (vyslobodzovanie, veci pri tele, chladiaca komora, datovanie) je pokojný zoznam postupu bez rastúcej hrozby.'}]
REVIEW = [HISTORY[-1]]   # passed in round 4 (the rule says 3 rounds: the owner is told in the run summary)

for it in SH:                                       # 9:16: the body lies low in the frame; lift it into view above the captions
    for sc in it['scenes']:
        if any(q.get('lean') == 1.45 for q in sc['puppets']) and sc['cam'][1] < .7: sc['cam'] = [sc['cam'][0], .72, max(1.3, sc['cam'][2]), max(1.3, sc['cam'][3])]

if __name__ == '__main__':
    old = os.path.join(D, 'ladovec.json')
    LONG['review'] = REVIEW; LONG['review_history'] = HISTORY
    json.dump(LONG, open(old, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for it in SH: json.dump(it, open(os.path.join(D, it['slug'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', len(L), 'scenes')
