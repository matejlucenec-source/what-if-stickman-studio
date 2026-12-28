#!/usr/bin/env python3
"""Príbehobox 2027-01-04: the town gate in the plague summer of 1713 (long + 3 Shorts).  python3 mor_make.py
Story people (ty, the woman and her son, the merchant, the servant, the mayor) are invented; the measures, the numbers and the 2018 study are real (sources in mor.json).
STATUS 2026-12-28: did NOT pass the review gate (3 rounds, tension 6/6/5): not in week/sets.json. Kept as an example of the gate sets."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))


def P(kind, x, s=.42, face=1, **k): return dict(kind=kind, x=x, s=s, face=face, **k)
TY = lambda x=.3, s=.44, face=1, **k: P('straz', x, s, face, **{'hold': 'halberd', 'arm': [.5, 1.2], **k})
def S(say, set_, cam=(.5, .5, 1.0, 1.14), pup=(), red=None, big=None, sfx=None, quake=None):
    d = {'say': say, 'set': set_, 'cam': list(cam), 'puppets': list(pup), 'hold': .14}
    if red: d['red'] = red
    if big: d['big'] = [dict(t=t, at=a, x=.5, y=y) for t, a, y in big]
    if sfx: d['sfx'] = sfx
    if quake: d['quake'] = quake
    return d
R = lambda kind, x, y, at=0: dict(kind=kind, x=x, y=y, at=at)

L = [
 # 0 hook: the strongest moment from later, then its opposite and the promise
 S('Pustil si dnu muža s pečaťou. A mor vošiel s ním.', 'gateshut', (.5, .55, 1.0, 1.3), [TY(.28), P('muz', .66, .4, -1, hold='purse')], R('bale', .72, .66, '@mor'), sfx=[['knock', '@mor']]),
 S('Ženu s dieťaťom si nechal vonku. A práve ona prežila.', 'lazaret', (.45, .55, 1.0, 1.2), [P('zena', .4, .4, 1, arm=[.6, .9]), P('chlapec', .5, .24, 1)], R('heart', .62, .36, '@prežila')),
 S('Na konci zistíš, čo naozaj prenieslo mor cez bránu. A nebolo to nič z toho, čoho sa všetci báli.', 'gateshut', (.5, .5, 1.1, 1.0), [TY(.3, face=1)], R('flea', .66, .36, '@nebolo')),
 # 1 the summer of 1713
 S('Leto tisíc sedemsto trinásť. Si strážnik pri mestskej bráne.', 'citygate', (.4, .5, 1.25, 1.0), [TY(.3)], big=[('1713', '@tisíc', .18)]),
 S('Mor už je v Prahe aj vo Viedni. Ide sem po cestách.', 'road', (.5, .5, 1.0, 1.15), [P('muz', .25, .3, 1, from_=.05, dur=4)], R('rat', .62, .74, '@Ide')),
 S('Richtár ti dal jeden príkaz. Bez zdravotného listu nikto dnu.', 'council', (.5, .5, 1.0, 1.2), [P('richtar', .45, .5, 1, arm=[.4, .5], arm2=[1.6, .2], arm_at='@nikto')], R('pass', .76, .4, '@zdravotného')),
 S('Je to papier s pečaťou. Potvrdzuje, že ideš z miesta, kde mor nie je.', 'citygate', (.6, .45, 1.1, 1.35), [TY(.3, arm2=[1.3, .3], arm_at='@papier')], R('pass', .62, .4, '@pečaťou')),
 S('Listy od poslov nechytáš rukou. Držíš ich kliešťami nad dymom.', 'gateshut', (.6, .45, 1.0, 1.3), [TY(.32, arm=[1.3, .4])], R('tongs', .6, .45, '@kliešťami')),
 S('Lekári si myslia, že mor šíri zlý vzduch. Dym ho má vyčistiť.', 'desk', (.5, .5, 1.0, 1.15), [P('muz', .4, .5, 1, arm=[.4, .6], arm2=[1.5, .3], arm_at='@vzduch')], R('candle', .7, .6, '@Dym')),
 S('Ráno stojí pred bránou rad. Sedliaci, kupci, žobráci.', 'citygate', (.5, .55, 1.0, 1.1), [TY(.2), P('muz', .58, .36, -1, from_=.9), P('zena', .7, .36, -1, at='@kupci'), P('muz', .84, .36, -1, at='@žobráci', hold='cane')]),
 # 2 day one
 S('Prvá príde žena s malým synom. Nemá žiadny papier.', 'citygate', (.55, .55, 1.0, 1.25), [TY(.28), P('zena', .62, .4, -1, from_=.9, dur=2), P('chlapec', .72, .24, -1, from_=1.0, dur=2)], big=[('DEŇ 1', 0, .17)]),
 S('Prosí ťa. Tvrdí, že je zdravá. Nemá ako to dokázať.', 'citygate', (.5, .6, 1.2, 1.45), [TY(.34), P('zena', .6, .4, -1, arm=[.4, .5], arm2=[1.4, .6], arm_at='@Prosí')]),
 S('Pozrieš hore na hradby. Richtár pokrúti hlavou.', 'citygate', (.5, .3, 1.0, 1.25), [P('richtar', .5, .2, 1, y=.42)]),
 S('Zavrieš bránu. Žena si sadne pred ňu a plače.', 'gateshut', (.5, .55, 1.0, 1.3), [TY(.28), P('zena', .56, .34, -1, arm=[1.6, .4], lean=.2), P('chlapec', .64, .2, -1)], sfx=[['knock', '@Zavrieš']]),
 S('Na obed príde kupec. Má voz plný balíkov súkna.', 'road', (.5, .55, 1.0, 1.2), [P('muz', .3, .34, 1, hold='purse', from_=.1, dur=3)], R('bale', .58, .68, '@súkna')),
 S('Jeho papier má veľkú pečať. Všetko sedí.', 'citygate', (.6, .45, 1.1, 1.4), [TY(.3), P('muz', .62, .4, -1, hold='purse')], R('pass', .74, .38, '@pečať')),
 S('Súkno je drahé a mesto ho potrebuje. Otvoríš bránu a pustíš ho dnu.', 'citygate', (.5, .55, 1.0, 1.15), [TY(.24), P('muz', .5, .36, 1, from_=.75, dur=3, at='@pustíš')], R('bale', .5, .7, '@Súkno')),
 S('Žena sedí pred bránou a všetko vidí. Nepovie nič.', 'gateshut', (.56, .6, 1.25, 1.45), [P('zena', .56, .4, -1, lean=.2), P('chlapec', .64, .22, -1)]),
 # 3 day three: the lazaret
 S('Richtár pošle ženu so synom do lazaretu za hradbami.', 'lazaret', (.5, .55, 1.0, 1.15), [P('zena', .3, .38, 1, from_=.1, dur=3), P('chlapec', .38, .22, 1, from_=.18, dur=3)], big=[('DEŇ 3', 0, .17)]),
 S('Lazaret je pár drevených búd. Kto tam ide, čaká štyridsať dní.', 'lazaret', (.55, .6, 1.0, 1.3), [P('zena', .5, .38, 1)], big=[('40', '@štyridsať', .22)]),
 S('Kto prežije štyridsať dní, smie ísť dnu. Kto nie, toho tam pochovajú.', 'lazaret', (.3, .55, 1.15, 1.35), [P('chlapec', .4, .26, -1)], R('candle', .7, .55, '@pochovajú')),
 S('V meste sú zatiaľ všetci zdraví. Richtár ťa pred radou pochváli.', 'council', (.5, .5, 1.0, 1.15), [P('richtar', .42, .5, 1, arm=[.4, .5], arm2=[1.2, .8], arm_at='@pochváli'), TY(.72, .42, -1)]),
 S('Vyzerá to, že brána funguje.', 'citygate', (.5, .5, 1.1, 1.0), [TY(.3, lean=-.05)]),
 # 4 day nine: it is inside
 S('Piaty deň. Kupec je zdravý. Ale v jeho dome ochorie sluha.', 'room', (.5, .55, 1.0, 1.2), [P('muz', .42, .42, 1, lean=.25, arm=[.2, .3])], R('candle', .7, .6, '@ochorie'), big=[('DEŇ 5', 0, .17)]),
 S('Ten, čo vybaľoval súkno. Má horúčku a na krku mu navrú hrče.', 'room', (.55, .5, 1.2, 1.4), [P('muz', .42, .44, 1, lean=.35, arm=[.6, 1.6])], R('bale', .7, .7, '@súkno')),
 S('O dva dni je mŕtvy. Potom ochorie kupcova žena.', 'church', (.5, .5, 1.0, 1.15), [P('zena', .6, .4, -1, lean=.2)], R('candle', .4, .6, '@mŕtvy'), sfx=[['ding', '@mŕtvy']]),
 S('Richtár zvolá radu. A rada sa dohodne, že bude mlčať.', 'council', (.5, .5, 1.15, 1.0), [P('richtar', .46, .52, 1, arm=[.3, .5], arm2=[.1, .2], arm_at='@mlčať')]),
 S('Keď sa to rozkríkne, nikto nepríde. Mesto bez obchodu nemá z čoho žiť.', 'square', (.5, .5, 1.0, 1.1), [P('richtar', .3, .34, 1, arm=[1.4, .4])], R('purse', .64, .42, '@obchodu')),
 S('Presne toto sa v tom roku stalo v Bratislave. Rada mor tajila, až kým naň nezomrel mestský lekár.', 'townnight', (.5, .45, 1.0, 1.2), [P('muz', .4, .3, 1, lean=.3)], big=[('BRATISLAVA', '@Bratislave', .18)]),
 # 5 day twelve: the choice
 S('Desiaty deň. Už o tom vie každý.', 'townnight', (.5, .5, 1.0, 1.1), [P('zena', .3, .3, 1, at='@deň'), P('muz', .5, .3, -1, at='@vie'), P('muz', .7, .3, 1, at='@každý')], big=[('DEŇ 10', 0, .17)]),
 S('Ľudia sa ženú k bráne. Chcú von, k rodinám na dedinách.', 'gateshut', (.5, .55, 1.0, 1.2), [TY(.5, .42, -1), P('muz', .2, .36, 1, from_=-.1), P('zena', .3, .36, 1, from_=-.05), P('muz', .78, .36, -1, from_=1.1)]),
 S('Richtár kričí z hradieb: Brána ostane zavretá. Nikto von.', 'gateshut', (.5, .3, 1.0, 1.25), [P('richtar', .5, .2, 1, y=.42, arm=[.4, .5], arm2=[2.4, .2], arm_at='@kričí')], sfx=[['knock', '@zavretá']]),
 S('Kľúč máš ty. Za tebou mesto s morom. Pred tebou dediny, kam by ho ľudia odniesli.', 'gateshut', (.5, .6, 1.2, 1.5), [TY(.5, .46, 1, arm2=[1.2, .4], arm_at='@Kľúč')], R('key', .68, .5, '@Kľúč')),
 S('Otvoríš bránu? Alebo ich zamkneš dnu a seba s nimi?', 'gateshut', (.5, .55, 1.4, 1.1), [TY(.5, .5, -1)], big=[('?', '@Otvoríš', .2)]),
 S('Zapamätaj si, čo si odpovedal. O chvíľu to uvidíš inak.', 'citygate', (.5, .5, 1.0, 1.2), [TY(.32, lean=.05)], sfx=[['knock', '@inak']]),
 # 6 day forty: the twist of the story and what the closed gate did
 S('Štyridsiaty deň. Z lazaretu prichádza žena so synom. Obaja sú zdraví.', 'citygate', (.5, .55, 1.0, 1.2), [TY(.24), P('zena', .56, .4, -1, from_=.85, dur=3), P('chlapec', .66, .24, -1, from_=.95, dur=3)], R('heart', .74, .34, '@zdraví'), big=[('DEŇ 40', 0, .17)]),
 S('Tá, ktorej si neveril, bola zdravá. Muž s pečaťou priniesol smrť.', 'citygate', (.5, .5, 1.2, 1.4), [TY(.3), P('zena', .6, .4, -1)], R('pass', .76, .36, '@pečaťou'), sfx=[['knock', '@smrť']]),
 S('V uliciach okolo kupcovho domu pochovali štyridsať ľudí. Ale do dedín sa mor nedostal. Brána ho zavrela s nami.', 'townnight', (.5, .5, 1.0, 1.2), [P('muz', .36, .3, 1, lean=.3), P('zena', .56, .3, -1, lean=.2)], R('candle', .74, .6, '@pochovali')),
 S('Ale ako? Kupec predsa nebol chorý. Bolo choré jeho súkno?', 'road', (.5, .55, 1.0, 1.25), [P('muz', .3, .34, 1, hold='purse')], R('bale', .6, .68, '@súkno')),
 # 7 what really carried it
 S('V tom roku to nevedel nikto. Ani lekár, ani richtár.', 'desk', (.5, .5, 1.0, 1.12), [P('muz', .36, .48, 1, lean=.15), P('richtar', .66, .5, -1)]),
 S('Čo mor spôsobuje, zistili až o skoro dvesto rokov. Je to baktéria.', 'desk', (.6, .5, 1.1, 1.35), [P('muz', .34, .48, 1, arm=[1.3, .4])], R('candle', .7, .6, '@baktéria'), big=[('1894', '@dvesto', .18)]),
 S('Do tela sa najčastejšie dostane, keď ťa pohryzie blcha.', 'room', (.6, .4, 1.0, 1.3), [P('muz', .3, .42, 1, arm=[1.0, 1.2])], R('flea', .62, .38, '@blcha'), sfx=[['pop', '@blcha']]),
 S('A blchy sa vedia skryť v súkne, v perí aj v šatách.', 'road', (.6, .6, 1.1, 1.4), [], R('bale', .6, .66, '@súkne')),
 S('Ty si pri bráne prezeral tváre a pečate. Šaty a balíky nikdy.', 'citygate', (.5, .55, 1.15, 1.4), [TY(.3, arm2=[1.3, .3], arm_at='@pečate'), P('muz', .62, .4, -1, hold='purse')], R('bale', .74, .7, '@balíky')),
 S('Teraz si povieš: jasné, blchy z potkanov. To sa učí v škole.', 'townnight', (.5, .6, 1.0, 1.3), [P('chlapec', .3, .28, 1)], R('rat', .6, .72, '@potkanov')),
 S('Presne tak. Tak sa to učilo vyše sto rokov.', 'townnight', (.5, .5, 1.1, 1.0), [P('chlapec', .3, .28, 1, arm=[.3, .5], arm2=[1.6, .4], arm_at='@Presne')], R('rat', .64, .72, 0)),
 S('Lenže v roku dvetisíc osemnásť vedci prepočítali deväť veľkých epidémií moru v Európe. Aj Gdansk a Štokholm z tej istej vlny.', 'desk', (.5, .5, 1.0, 1.2), [P('muz', .36, .48, 1, arm=[.3, .5], arm2=[1.2, .5], arm_at='@prepočítali')], big=[('9', '@deväť', .2)]),
 S('V siedmich prípadoch z deviatich lepšie sedelo iné vysvetlenie.', 'desk', (.5, .5, 1.2, 1.0), [P('muz', .36, .48, 1)], big=[('7 Z 9', '@siedmich', .2)]),
 S('Podľa ich výpočtov mor nešírili hlavne potkany. Šírili ho blchy a vši, ktoré nosili ľudia na tele a v šatách.', 'citygate', (.5, .55, 1.0, 1.3), [P('muz', .6, .4, -1, hold='purse'), P('zena', .76, .38, -1)], R('flea', .62, .3, '@vši'), sfx=[['pop', '@vši']]),
 S('Nie všetci vedci s tým súhlasia. Ale ak majú pravdu, otočí to celý príbeh.', 'desk', (.5, .5, 1.0, 1.15), [P('muz', .36, .48, 1), P('muz', .66, .48, -1, arm=[.4, .5], arm2=[1.5, .3], arm_at='@súhlasia')]),
 # 8 the payoff: the gate works only when it stops everybody and everything
 S('Tvoja brána teda nebola zbytočná. Keď zastavíš ľudí aj ich batožinu, zastavíš aj blchy, ktoré nesú so sebou.', 'gateshut', (.5, .55, 1.3, 1.05), [TY(.42, .5, 1)], R('flea', .64, .36, '@blchy'), sfx=[['knock', '@zbytočná']]),
 S('Ale len ak zastavíš všetkých. Aj tých s pečaťou. Aj ich súkno.', 'citygate', (.5, .5, 1.0, 1.25), [TY(.3, arm2=[1.6, .3], arm_at='@všetkých'), P('muz', .62, .4, -1, hold='purse')], R('bale', .76, .7, '@súkno')),
 S('Ak si chcel bránu otvoriť, teraz vieš, čo by si poslal do dedín.', 'road', (.5, .5, 1.0, 1.2), [P('muz', .3, .3, 1, from_=.1, dur=3)], R('flea', .62, .4, '@dedín')),
 S('A čísla ukazujú, že oddeliť chorých pomáha. Päť rokov predtým Segedín chorých prísne oddelil. Zomrelo sto osemdesiat dva ľudí.', 'lazaret', (.5, .55, 1.0, 1.15), [P('zena', .5, .36, 1)], big=[('182', '@osemdesiat', .2)]),
 S('Arad bol skoro rovnako veľký a chorých nechal medzi zdravými. Zomrelo vyše tritisíc.', 'townnight', (.5, .5, 1.0, 1.15), [P('muz', .3, .3, 1, lean=.3), P('zena', .6, .3, -1, lean=.2)], big=[('3 000+', '@tritisíc', .2)], sfx=[['ding', '@tritisíc']]),
 # 9 the last turn: the same mistake, for real; plague today; the question
 S('Posledný zvrat. O sedem rokov neskôr tvoju chybu naozaj zopakovali v Marseille.', 'road', (.5, .55, 1.0, 1.3), [], R('bale', .6, .66, '@chybu'), sfx=[['knock', '@zvrat']]),
 S('Do prístavu prišla loď s látkami a bavlnou. Mala čakať v karanténe.', 'road', (.6, .6, 1.1, 1.35), [P('muz', .3, .34, 1, hold='purse')], R('bale', .62, .66, '@látkami')),
 S('Bohatí kupci chceli tovar na veľký jarmok. Tlačili na úrady, aby karanténu zrušili.', 'council', (.5, .5, 1.0, 1.15), [P('richtar', .4, .5, 1), P('muz', .66, .46, -1, hold='purse', arm=[.4, .5], arm2=[1.5, .3], arm_at='@Tlačili')], R('purse', .54, .42, '@tovar')),
 S('O necelý mesiac bol mor v meste. Zomreli desaťtisíce ľudí.', 'townnight', (.5, .6, 1.0, 1.35), [], R('rat', .5, .72, '@mor'), sfx=[['ding', '@desaťtisíce']]),
 S('A mor nezmizol. Žije dodnes medzi divými hlodavcami a v ich blchách.', 'road', (.5, .55, 1.0, 1.2), [], R('flea', .6, .4, '@nezmizol')),
 S('Lieči sa antibiotikami. Ak ich človek dostane včas.', 'desk', (.5, .5, 1.0, 1.12), [P('muz', .36, .48, 1, arm=[.4, .5], arm2=[1.4, .5], arm_at='@antibiotikami')], R('candle', .7, .6, '@včas')),
 S('Ženu si nechal vonku a kupca pustil dnu. Pečať ťa oklamala.', 'citygate', (.5, .55, 1.25, 1.0), [TY(.3), P('zena', .7, .4, -1)], R('pass', .5, .36, '@Pečať')),
 S('A komu by si dnes uveril ty: papieru, alebo človeku pred sebou? Napíš to do komentárov.', 'gateshut', (.5, .55, 1.0, 1.3), [TY(.42, .46, 1)], R('pass', .68, .4, '@papieru')),
]
for s in L:                                      # 'from' is a Python word
    for p in s['puppets']:
        if 'from_' in p: p['from'] = p.pop('from_')

SRC = ['https://krakow.pl/krakow_open_city/240606,artykul,epidemic_diseases_and_their_reminders_in_the_city_of_bratislava.html',
       'https://library.hungaricana.hu/en/view/ORSZ_ORVO_OK_Suppl_1997_021/?pg=213',
       'https://en.wikipedia.org/wiki/Great_Northern_War_plague_outbreak',
       'https://www.nationalgeographic.com/science/article/rats-plague-black-death-humans-lice-health-science',
       'https://pmc.ncbi.nlm.nih.gov/articles/PMC5819418',
       'https://doinghistoryinpublic.org/2018/12/13/13-a-fumigated-letter-from-the-lazzaretto-in-verona',
       'https://www.pasteur.fr/en/research-journal/news/alexandre-yersin-man-who-discovered-bacterium-responsible-plague',
       'https://who.int/news-room/fact-sheets/detail/plague',
       'https://wellcomecollection.org/stories/wool--fleas--plague',
       'https://en.wikipedia.org/wiki/Great_Plague_of_Marseille']
TITLE = 'Žena bez papiera ostala vonku. Mor vošiel s papierom'
LONG = {
 'slug': 'mor', 'kind': 'long', 'only': 'sk', 'date': '2027-01-04', 'mood': 'tension', 'scenes': L,
 'review': [], 'shorts': ['mor_papier', 'mor_kluc', 'mor_7z9'], 'thumb_file': 'mor_thumb.jpg',
 'title5': [TITLE, 'Strážiš bránu pred morom. Pustíš nesprávneho', 'Mor možno nenosili potkany. Prešiel bránou',
            'Pečať ho pustila dnu. A s ním aj mor', 'Leto 1713: brána, pečať a mor'],
 'promise': 'Čo naozaj prenieslo mor cez mestskú bránu a prečo brána fungovala, hoci ľudia verili v zlý vzduch.',
 'better_than': 'Cudzie videá o more opakujú potkany a morové stĺpy; naše ukáže jednu bránu zblízka, otočí to štúdiou z roku 2018, číslami zo Segedína a Aradu ukáže, kedy brána naozaj chráni, a skončí skutočnou chybou Marseille 1720.',
 'turns': [1, 8, 13, 16, 22, 23, 28, 31, 33, 35, 36, 37, 41, 44, 46, 48, 50, 51, 54, 57, 60],
 'choice': 33, 'objection': 43, 'payoff': 50,
 'thumb': {'set': 'gateshut', 'cam': [.5, .5, 1, 1], 'puppets': []},
 'sources': SRC,
 'post': {'sk': {'title': TITLE,
  'question': 'Komu by si uveril ty: papieru s pečaťou, alebo človeku pred sebou?',
  'hashtags': '#mor #história #bratislava #príbeh #slovensko',
  'description': ('Leto 1713, mor je v Prahe aj vo Viedni a ty strážiš mestskú bránu. Žena bez zdravotného listu ostane vonku, kupec s pečaťou ide dnu. '
                  'Mesto, ty, žena, jej syn, kupec, sluha, richtár a štyridsať mŕtvych v meste sú vymyslení. Skutočné sú: veľká morová vlna zo začiatku 18. storočia (Gdansk 1709, Štokholm 1710, Praha a Viedeň 1713, Uhorsko), zdravotné listy, '
                  'listy dezinfikované dymom, 40-dňová karanténa, bratislavská rada, ktorá v roku 1713 mor tajila, kým naň nezomrel mestský lekár, '
                  'Segedín 1708 (182 mŕtvych, chorých prísne oddelili, podľa tamojšieho lekára) a Arad (vyše 3 000 bez nej), objav pôvodcu moru v roku 1894 (Alexandre Yersin), štúdia z roku 2018 (Dean a kol., PNAS), podľa ktorej '
                  'v 7 z 9 prípadov lepšie sedí šírenie blchami a všami na ľuďoch než potkanmi (štúdia je sporná), a Marseille 1720: mor prišiel o necelý mesiac po lodi, kupci chceli náklad lode s hodvábom a bavlnou na jarmok v Beaucaire a tlačili na úrady, aby zrušili karanténu. '
                  '\n\nZdroje:\n' + '\n'.join(SRC))}}}

SH = {
 'mor_papier': ('shock', 'Mor vošiel s pečaťou. Žena bez papiera prežila', [
  S('Pustil si dnu muža s pečaťou. A ženu bez papiera nie.', 'citygate', (.5, .55, 1.0, 1.3), [TY(.24), P('muz', .5, .36, 1, hold='purse', from_=.7, dur=2), P('zena', .78, .38, -1)], R('pass', .5, .3, '@pečaťou')),
  S('Leto tisíc sedemsto trinásť. Strážiš mestskú bránu. Vonku je mor.', 'gateshut', (.5, .5, 1.2, 1.0), [TY(.3)], big=[('1713', '@tisíc', .2)], sfx=[['knock', '@mor']]),
  S('Kupec má voz plný súkna a papier s veľkou pečaťou. Žena len prosí.', 'road', (.5, .55, 1.0, 1.25), [P('muz', .3, .34, 1, hold='purse')], R('bale', .62, .68, '@súkna')),
  S('Kupca pustíš dnu. Ženu pošleš do drevených búd za mestom na štyridsať dní.', 'lazaret', (.5, .55, 1.0, 1.2), [P('zena', .4, .38, 1), P('chlapec', .48, .22, 1)], big=[('40', '@štyridsať', .22)]),
  S('Piaty deň ochorie kupcov sluha. Ten, čo vybaľoval súkno.', 'room', (.55, .5, 1.1, 1.4), [P('muz', .42, .44, 1, lean=.35, arm=[.6, 1.6])], R('bale', .7, .7, '@súkno'), sfx=[['ding', '@ochorie']]),
  S('Štyridsiaty deň príde žena k bráne. Zdravá. Aj jej syn.', 'citygate', (.5, .55, 1.0, 1.2), [TY(.24), P('zena', .6, .4, -1, from_=.85, dur=2), P('chlapec', .7, .24, -1, from_=.95, dur=2)], R('heart', .74, .34, '@Zdravá')),
  S('Chorý nebol kupec. Smrť sa skrývala v jeho súkne.', 'road', (.6, .6, 1.1, 1.5), [], R('flea', .6, .42, '@skrývala'), sfx=[['pop', '@súkne']]),
  S('Čo to bolo a prečo brána predsa pomohla, je v dlhom videu na kanáli.', 'gateshut', (.5, .55, 1.0, 1.3), [TY(.3)], R('pass', .66, .36, '@brána')),
 ]),
 'mor_kluc': ('choice', 'V meste je mor. Máš kľúč od brány. Otvoríš?', [
  S('V meste je mor. Kľúč od brány máš ty.', 'gateshut', (.5, .55, 1.0, 1.3), [TY(.42, .46, 1, arm2=[1.3, .3], arm_at='@Kľúč')], R('key', .66, .5, '@Kľúč'), sfx=[['knock', '@mor']]),
  S('Je leto tisíc sedemsto trinásť. Za tebou kričia ľudia. Chcú von, k rodinám na dedinách.', 'gateshut', (.5, .55, 1.0, 1.2), [TY(.5, .42, -1), P('muz', .2, .36, 1, from_=-.1), P('zena', .3, .36, 1, from_=-.05), P('muz', .78, .36, -1)]),
  S('Richtár kričí z hradieb: Nikto von.', 'gateshut', (.5, .3, 1.0, 1.25), [P('richtar', .5, .2, 1, y=.42, arm=[.4, .5], arm2=[2.4, .2], arm_at='@Nikto')]),
  S('Otvoríš, a mor pôjde s nimi do dedín.', 'road', (.5, .5, 1.0, 1.15), [P('muz', .3, .3, 1, from_=.1, dur=3)], R('flea', .62, .4, '@mor')),
  S('Zamkneš, a zostaneš tu aj ty. S morom.', 'gateshut', (.5, .55, 1.3, 1.05), [TY(.3)], sfx=[['knock', '@Zamkneš']]),
  S('Skutočné čísla z tých rokov: Segedín chorých zavrel oddelene od zdravých. Sto osemdesiat dva mŕtvych.', 'lazaret', (.5, .55, 1.0, 1.15), [P('zena', .5, .36, 1)], big=[('182', '@osemdesiat', .2)]),
  S('Arad, skoro rovnako veľký, nechal chorých medzi zdravými. Vyše tritisíc mŕtvych.', 'townnight', (.5, .5, 1.0, 1.15), [P('muz', .3, .3, 1, lean=.3)], big=[('3 000+', '@tritisíc', .2)]),
  S('Tak čo, otvoríš? Kto mal pravdu, ukáže dlhé video na kanáli.', 'gateshut', (.5, .55, 1.0, 1.3), [TY(.42, .46, 1)], big=[('?', '@otvoríš', .2)]),
 ]),
 'mor_7z9': ('number', 'Mor nenosili potkany? Vedci: 7 z 9', [
  S('Mor vraj roznášali potkany. Možno vôbec nie.', 'townnight', (.5, .6, 1.0, 1.35), [], R('rat', .5, .72, '@potkany'), sfx=[['knock', '@nie']]),
  S('V roku dvetisíc osemnásť vedci prepočítali deväť veľkých epidémií moru v Európe.', 'desk', (.5, .5, 1.0, 1.2), [P('muz', .36, .48, 1, arm=[.3, .5], arm2=[1.2, .5], arm_at='@prepočítali')], big=[('9', '@deväť', .2)]),
  S('Od Londýna po Moskvu. Aj Gdansk, kde v roku tisíc sedemsto deväť zomrela skoro polovica ľudí.', 'road', (.5, .5, 1.0, 1.15), [P('muz', .25, .3, 1, from_=.05, dur=4)], big=[('1709', '@tisíc', .2)]),
  S('V siedmich prípadoch z deviatich lepšie sedelo iné vysvetlenie.', 'desk', (.5, .5, 1.2, 1.0), [P('muz', .36, .48, 1)], big=[('7 Z 9', '@siedmich', .2)]),
  S('Podľa ich výpočtov mor šírili hlavne blchy a vši priamo na ľuďoch. Nie na potkanoch.', 'citygate', (.5, .55, 1.0, 1.3), [P('muz', .6, .4, -1, hold='purse'), P('zena', .76, .38, -1)], R('flea', .6, .3, '@vši'), sfx=[['pop', '@vši']]),
  S('Nie všetci vedci súhlasia. Ale vysvetlilo by to jednu vec.', 'desk', (.5, .5, 1.0, 1.15), [P('muz', .36, .48, 1), P('muz', .66, .48, -1, arm=[.4, .5], arm2=[1.5, .3], arm_at='@súhlasia')]),
  S('Prečo sa mor šíril tak rýchlo z človeka na človeka.', 'gateshut', (.5, .5, 1.0, 1.25), [TY(.3)], R('rat', .7, .3, '@človeka')),
  S('Celý príbeh jednej mestskej brány je v dlhom videu na kanáli.', 'citygate', (.5, .55, 1.25, 1.0), [TY(.3)], R('pass', .66, .36, '@brány')),
 ]),
}
for slug, (angle, title, sc) in SH.items():
    for s in sc:
        for p in s['puppets']:
            if 'from_' in p: p['from'] = p.pop('from_')
    q = {'leto': 'Strážiš bránu', 'mor_papier': 'Komu by si veril ty: papieru, alebo človeku?', 'mor_kluc': 'Otvoríš bránu, alebo zamkneš mesto aj so sebou?', 'mor_7z9': 'Vedel si, že s potkanmi to nemusí byť také jasné?'}[slug]
    it = {'slug': slug, 'kind': 'short', 'only': 'sk', 'pair': 'mor', 'angle': angle, 'mood': 'tension', 'date': '2027-01-04', 'scenes': sc, 'thumb_file': slug + '_thumb.jpg',
          'post': {'sk': {'title': title, 'question': q, 'hashtags': '#mor #história #príbeh #slovensko',
                          'description': f'{title}. Postavy sú vymyslené, čísla a štúdia z roku 2018 sú skutočné (štúdia je sporná). Celý príbeh: {TITLE}.\n\nZdroje:\n' + '\n'.join(SRC[:5])}}}
    json.dump(it, open(os.path.join(D, slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
old = os.path.join(D, 'mor.json')
if os.path.exists(old): LONG['review'] = json.load(open(old, encoding='utf-8')).get('review', [])
json.dump(LONG, open(old, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(L), 'scenes')
