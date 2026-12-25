#!/usr/bin/env python3
"""Príbehobox: baník a klopanie (dlhé + 3 Shorts). python3 scripts/shadow/banik_make.py"""
import json, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shadow')
def P(kind, x, s=.56, face=-1, arm=(.4, .6), **k): return dict(kind=kind, x=x, s=s, face=face, arm=list(arm), **k)
def S(say, set_, cam, puppets=(), red=None, big=(), **k):
    d = dict(say=say, set=set_, cam=list(cam), puppets=list(puppets), hold=k.pop('hold', .14), **k)
    if red: d['red'] = dict(kind=red[0], x=red[1], y=red[2], at=red[3] if len(red) > 3 else 0)
    if big: d['big'] = [dict(t=t, at=a, x=x, y=y) for t, a, x, y in big]
    return d
A = (.5, .5, 1.0, 1.14); IN = (.5, .52, 1.05, 1.4); L = 'lamp'
ty = lambda x=.36, s=.52, face=1, **k: P('banik', x, s, face, **k)
ma = lambda x=.64, s=.56, face=-1, **k: P('martin', x, s, face, **k)
zv = lambda s=.13, y=.347, x=.47: P('banik', x, s, 1, (1.7, .5), y=y, hold='pick', beat=.7)   # the man with the mallet up in the tower
K = lambda *w: [['knock', x] for x in w]
scenes = [
 S('Stojíš hlboko pod zemou a zo steny sa ozve klopanie.', 'mine', (.62, .5, 1.0, 1.25), [ty(.34, hold='pick', arm=(1.2, .6))], (L, .5, .66), sfx=K('@klopanie')),
 S('Za tou stenou nikto nie je. Len skala.', 'minelow', (.7, .5, 1.1, 1.45), [ty(.3, arm=(.5, .5), arm2=[1.4, .1], arm_at='@skala')], (L, .46, .68)),
 S('Starý baník zbledne. Pustí čakan a zakričí: Von!', 'mine', (.6, .5, 1.05, 1.35), [ty(.28), ma(.64, arm=(1.1, .6), arm2=[2.3, .2], arm_at='@von')], (L, .46, .7), [('VON!', '@von', .5, .24)]),
 S('Máš len pár sekúnd. A ešte nevieš, kto ťa varoval.', 'minedark', IN, [ty(.5, lean=.12, arm=(1.3, .8))]),
 S('Na konci to zistíš. A nebude to ten, koho čakáš.', 'minelow', (.6, .5, 1.0, 1.3), [ty(.26)], ('permonik', .7, .62, '@koho')),
 # rano
 S('O pár hodín skôr. Je pol tretej ráno. Štiavnica spí.', 'townnight', A, [P('banik', .5, .3, 1, from_=.3, dur=4)], None, [('2:30', '@pol', .5, .2)]),
 S('Potom sa nad strechami ozve drevo. Klop. Klop. Klop.', 'klopacka', (.5, .3, 1.0, 1.5), [zv()], None, sfx=K('@klop')),
 S('To je klopačka. Veža z roku tisícšesťstoosemdesiatjeden. Klopaním volá baníkov do práce.', 'klopacka', (.5, .5, 1.4, 1.0), [zv(), ty(.16, .3, from_=-.1), P('banik', .84, .3, -1)], None, [('1681', '@tisícšesťstoosemdesiatjeden', .8, .18)]),
 S('Stará banícka pieseň varuje: kto príde neskoro, toho dolu nepustia.', 'mouth', A, [ty(.12, .4, from_=-.15), P('banik', .3, .4, 1, from_=0, at=.3), P('banik', .46, .4, 1, from_=.15, at=.6)]),
 S('Mama ti vtlačí do ruky chlieb. Nepovie nič. Dobre vie, kedy ešte tá veža klope.', 'room', (.5, .5, 1.25, 1.02), [P('zena', .36, .5, 1, (.8, .9)), ty(.64, .5, -1, arm=(.7, .8))], ('candle', .5, .5)),
 S('Keď horí. A keď baníka nesú na cintorín.', 'church', IN, [P('zena', .3, .46, 1, (.6, 1.2)), P('muz', .48, .5, 1, (.6, 1.2))]),
 S('Do tej istej veže potom chodia vdovy. Pýtať si skromný dôchodok po mužoch, ktorí sa nevrátili.', 'klopacka', (.5, .6, 1.0, 1.3), [P('zena', .2, .34, 1, (.6, 1.0), from_=-.1, dur=2.5), P('zena', .06, .33, 1, (.6, 1.0), from_=-.3, dur=2.5), P('chlapec', .3, .22, 1, (.6, .5), from_=0, dur=2.5)]),
 S('Dnes ideš do bane ty. Prvý raz.', 'townnight', IN, [ty(.5, .46, from_=.1, dur=2)]),
 # zakazy
 S('Pri štôlni ťa čaká starý Martin. Podá ti kahanec, malú olejovú lampu. A tri zákazy.', 'mouth', (.45, .5, 1.0, 1.3), [ty(.24, .5), ma(.5, .54, arm=(.6, .6), arm2=[1.2, .3], arm_at='@kahanec')], (L, .37, .62, '@kahanec'), [('3', '@tri', .14, .24)]),
 S('Prvý: dolu sa nepíska. Druhý: dolu sa nekričí.', 'mouth', (.5, .5, 1.3, 1.1), [ma(.4, .62, arm=(1.8, .5), beat=.12)], None, [('1.', '@prvý', .72, .2), ('2.', '@druhý', .86, .2)]),
 S('A tretí: keď zaklope stena a ja zakričím, na nič sa nepýtaj. Utekaj.', 'mouth', (.6, .5, 1.1, 1.45), [ma(.5, .6, 1, arm=(1.0, .6), arm2=[1.7, .1], arm_at='@utekaj')], None, [('3.', '@tretí', .22, .2)], sfx=K('@zaklope')),
 S('Zasmeješ sa. Veď steny neklopú. Martin sa nesmeje.', 'mouth', IN, [ty(.28, .5, lean=-.1), ma(.52, .56, arm=(.2, .3))]),
 S('Dolu žijú permoníci, povie. Malí strážcovia rudy. Klopú, keď hrozí nešťastie.', 'mine', A, [ma(.26, .54, 1, arm=(.8, .5))], ('permonik', .68, .62, '@permoníci'), sfx=K('@klopú')),
 S('A keď niektorého uvidíš na vlastné oči, je zle.', 'minelow', (.68, .55, 1.0, 1.6), [], ('permonik', .66, .6)),
 S('Preto im baníci nechávajú dary. Aj ty odlomíš kúsok chleba a položíš ho na kameň.', 'mine', (.45, .6, 1.0, 1.4), [ty(.34, .5, lean=.14, arm=(1.0, .3), hold='bread')], ('permonik', .72, .62, '@kameň')),
 S('Lebo permoník vraj pomáha slušným. A trestá tých, čo pod zemou hvízdajú.', 'minelow', A, [ty(.28, .5), ma(.46, .54, -1, arm=(1.2, .3), beat=.15)], ('permonik', .74, .62, '@trestá')),
 S('Pred štôlňou sa všetci spoločne pomodlíte. Baníci sa takto modlili pred zostupom aj po návrate. Každý vedel, že cesta von nie je istá.', 'mouth', (.35, .5, 1.05, 1.35), [ty(.1, .46, arm=(.7, 1.6), lean=.08), P('banik', .26, .46, 1, (.7, 1.6), lean=.1), ma(.42, .5, 1, arm=(.7, 1.6), lean=.08)], ('candle', .72, .6)),
 # dnu
 S('Ideš dnu. Po chvíli zmizne denné svetlo. Potom zmizne aj hluk zhora.', 'mine', (.5, .5, 1.3, 1.0), [ty(.42, .46, from_=-.1, dur=2.6), ma(.66, .5, 1, from_=.1, dur=2.6)], (L, .52, .7)),
 S('Nad hlavou máš celý kopec. Drží ho skala. A niekoľko kmeňov dreva.', 'mine', (.5, .3, 1.0, 1.35), [ty(.4, .46, lean=-.08)], (L, .52, .7)),
 S('Kvapká voda. Kdesi vŕzga vozík. Každý zvuk tu znie, akoby bol hneď za tebou.', 'minelow', (.36, .5, 1.1, 1.5), [ty(.38, .52, arm=(.4, .5), lean=.05)], (L, .52, .7)),
 S('Teraz si hovoríš: permoníci sú rozprávka. Máš pravdu. Nikto nikdy žiadneho nechytil.', 'tavern', A, [P('muz', .5, .52, 1, (.6, .8), arm2=[1.7, .4], arm_at='@pravdu'), P('banik', .76, .52)]),
 S('Lenže tí chlapi neboli hlúpi. V roku tisícšesťstodvadsaťsedem tu v bani odpálili pušný prach.', 'mine', (.5, .5, 1.0, 1.2), [ty(.24, .5), ma(.42, .54, 1, arm=(1.2, .2))], (L, .56, .7), [('1627', '@tisícšesťstodvadsaťsedem', .5, .24)], quake='@odpálili'),
 S('Mesto dodnes hovorí, že ako prví na svete. Vedeli rozbiť kopec. A predsa sa báli jedného ťuknutia.', 'mouth', A, [P('banik', .16, .46, 1), ma(.32, .5, 1), P('banik', .47, .46, -1)], None, sfx=K('@ťuknutia')),
 S('Prečo? Lebo to klopanie naozaj počuli.', 'minelow', IN, [ma(.4, .56, 1, arm=(1.9, .9), lean=.06)], (L, .62, .7), sfx=K('@klopanie')),
 # tri klopnutia
 S('Prvý raz ho počuješ po pár hodinách práce. Ťuk.', 'mine', (.6, .5, 1.0, 1.25), [ty(.36, hold='pick', arm=(1.4, .5), beat=.4), ma(.7, .54, 1, hold='pick', arm=(1.4, .5), beat=.4)], (L, .52, .72), [('1', '@ťuk', .5, .2)], sfx=K('@ťuk')),
 S('Pozrieš na Martina. Kope ďalej. To je len voda, povie.', 'mine', (.66, .5, 1.1, 1.3), [ty(.34, arm=(.3, .4)), ma(.68, .54, 1, hold='pick', arm=(1.4, .5), beat=.4)], (L, .5, .72)),
 S('Druhý raz. Ťuk. Ťuk. Martin prestane kopať.', 'mine', (.64, .5, 1.1, 1.5), [ty(.3), ma(.66, .56, 1, arm=(1.3, .5), arm2=[.3, .3], arm_at='@prestane')], (L, .48, .72), [('2', '@druhý', .4, .2)], sfx=K('@ťuk')),
 S('Srdce ti bije tak hlasno, že nevieš, čo je klopanie a čo si ty.', 'minelow', (.36, .5, 1.2, 1.7), [ty(.36, .6, arm=(1.6, 1.5))], ('heart', .36, .52, '@srdce')),
 S('Zdvihne ruku. Nikto ani nedýcha.', 'minelow', IN, [ty(.28, arm=(.2, .2)), ma(.62, .58, -1, arm=(.4, .4), arm2=[2.5, .2], arm_at='@zdvihne')], (L, .45, .72)),
 S('A vtedy sa pred tebou v skale zaleskne striebro. Hrubá žila. Z odmeny za ňu by tvoja rodina prežila zimu.', 'minelow', (.66, .5, 1.0, 1.45), [ty(.34, arm=(.8, .4), arm2=[1.5, .1], arm_at='@striebro')], ('silver', .72, .48, '@striebro')),
 S('Ešte tri údery a odmena je tvoja. Čo urobíš? Kopeš, alebo utekáš?', 'minelow', (.55, .5, 1.1, 1.3), [ty(.4, hold='pick', arm=(1.6, .5))], ('silver', .74, .62), [('KOPAŤ?', '@kopeš', .72, .17), ('UTEKAŤ?', '@utekáš', .72, .37)]),
 S('Rozhodni sa. Hneď.', 'minedark', IN, [ty(.5, .6, hold='pick', arm=(1.6, .5))]),
 S('Tretí raz už nezaklope. Zapraská.', 'mine', (.12, .45, 1.2, 1.9), [], ('crack', .081, .46, '@zapraská'), [('3', '@tretí', .32, .3)], quake='@zapraská'),
 S('Von! kričí Martin a schmatne ťa za kabát. Striebro aj čakan necháš tak.', 'mine', A, [ma(.5, .56, -1, arm=(1.6, .1), from_=.8, dur=1.2), ty(.3, .52, -1, lean=.16, arm=(1.2, .8))], None, quake=0.1),
 S('Bežíš po tme. Kahanec zhasol. A za tebou sa láme les.', 'minedark', (.4, .5, 1.0, 1.2), [ty(.1, .54, -1, lean=.2, arm=(1.4, .9), from_=.75, dur=3), ma(.3, .56, -1, lean=.18, arm=(1.3, .9), from_=1.0, dur=3)], None, quake='@láme'),
 S('Potkneš sa. Martin ťa ťahá ďalej. Vpredu je bod svetla, menší ako špendlíková hlavička.', 'minedark', (.3, .5, 1.1, 1.4), [ty(.42, .5, -1, lean=.5, arm=(1.7, .2)), ma(.24, .56, 1, arm=(1.3, .1))], ('candle', .06, .52, '@svetla')),
 S('Potom rana. Prach. A ticho.', 'crash', (.5, .5, 1.2, 1.0), [], None, quake=0.1, hold=.5),
 # vonku
 S('Vonku vás spočítajú. Raz. Druhý raz. Nechýba nikto.', 'mouth', A, [P('banik', .1, .46, 1), P('banik', .24, .46, 1), ty(.38, .46), ma(.52, .5, -1, arm=(1.2, .2), beat=.2)]),
 S('Miesto, kde si pred chvíľou stál, už neexistuje.', 'crash', (.6, .5, 1.0, 1.35), [], (L, .2, .74)),
 S('Chlapi si zložia čiapky a ďakujú permoníkom. Ty tiež.', 'mouth', (.3, .5, 1.1, 1.3), [P('muz', .1, .46, 1, (.6, 1.3), lean=.1), P('muz', .25, .46, 1, (.6, 1.3), lean=.1), P('chlapec', .4, .44, 1, (.6, 1.3), lean=.1)]),
 # odmena
 S('Lenže Martin ťa zavolá nabok. Do ruky ti položí kus dreva, akým podopierajú strop.', 'mouth', (.36, .5, 1.1, 1.5), [ty(.24, .54, arm=(.9, .5)), ma(.5, .58, arm=(1.1, .3))], ('splint', .37, .6, '@kus')),
 S('Toto klopalo, povie.', 'mouth', (.37, .58, 1.5, 1.9), [ty(.24, .54, arm=(.9, .5)), ma(.5, .58, arm=(1.1, .3))], ('splint', .37, .6)),
 S('Kmeň, ktorý drží strop, sa pod horou nezlomí naraz. Najprv stoná. Potom ťuká. Potom praská.', 'mine', (.14, .45, 1.1, 1.8), [], ('crack', .081, .46, '@praská'), sfx=K('@ťuká')),
 S('Baníci to drevo počúvali po stáročia. Možno práve preto dostal ten zvuk malú postavu s lampou.', 'mine', A, [P('banik', .28, .5, 1, (1.9, .9))], ('permonik', .66, .62, '@malú')),
 S('A nielen tu. V anglickom Cornwalle hovorili baníci o malých klopkároch. Aj tí vraj klopali na steny, keď sa blížil zával.', 'mine', A, [P('muz', .3, .52, 1, (1.2, .4)), P('muz', .5, .5, -1, (.5, .6))], ('permonik', .74, .62, '@klopkároch'), sfx=K('@klopali')),
 S('Dve krajiny. Dva jazyky. Ten istý zvuk v tme. To sotva bude náhoda.', 'minelow', IN, [P('banik', .3, .52, 1, (1.7, .8)), P('muz', .66, .52, -1, (1.7, .8))], (L, .48, .72), [('2', '@dve', .5, .2)], sfx=K('@zvuk')),
 S('Istotu nemáme. Ale kto to praskanie poznal, získal niekoľko sekúnd. A niekoľko sekúnd znamenalo život.', 'mine', IN, [ty(.34, .5), ma(.56, .54, -1, arm=(1.9, .9))], (L, .46, .72)),
 S('Nezachránil ťa duch. Zachránil ťa strom, ktorý stihol zakričať.', 'mine', (.16, .45, 1.05, 1.5), [ty(.4, .5, -1, arm=(.8, .3), arm2=[1.4, .1], arm_at='@strom')], (L, .54, .7)),
 # posledny zvrat
 S('A teraz to najčudnejšie. Neskôr prišlo do baní železo. Pevnejšie. A drevo mali baníci aj tak radšej.', 'mine', A, [P('banik', .34, .52, 1, (.8, .5), arm2=[1.6, .1], arm_at='@železo'), P('banik', .62, .52, -1, (.6, .5))], (L, .48, .7)),
 S('Zapísal to spisovateľ George Orwell. V roku tisícdeväťstotridsaťšesť preliezal anglické bane.', 'minelow', (.5, .5, 1.0, 1.25), [P('muz', .42, .56, 1, (1.0, .6), lean=.22), P('banik', .7, .46, -1)], (L, .55, .7), [('1936', '@tisícdeväťstotridsaťšesť', .5, .2)]),
 S('Drevo pred pádom zavŕzga. Železo vyletí bez slova.', 'mine', (.14, .45, 1.3, 1.6), [], ('crack', .081, .46, '@zavŕzga')),
 S('Silnejšia opora mlčala až do konca.', 'crash', (.4, .5, 1.0, 1.3), [P('banik', .14, .46, 1, (.3, .3), lean=.08)]),
 S('Také drevo máš aj doma. Niekoho, kto dlho drží všetko nad tebou. A občas potichu zapraská.', 'room', (.5, .5, 1.02, 1.3), [P('zena', .36, .52, 1, (.6, .9), lean=.06), P('chlapec', .64, .42, -1, (.3, .4))], ('candle', .5, .5)),
 S('Počul si to dnes? Alebo kopeš ďalej?', 'mine', (.5, .5, 1.1, 1.45), [ty(.4, .56, hold='pick', arm=(1.5, .5))], (L, .6, .7), hold=.8, sfx=K('@počul')),
]
def fix(ss):
    for s in ss:
        for p in s['puppets']:
            if 'from_' in p: p['from'] = p.pop('from_')
    return ss
def save(name, **d): json.dump(d, open(f'{H}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(name, sum(len(s['say'].split()) for s in d['scenes']), 'slov', len(d['scenes']), 'scén')
rv = f'{H}/banik_review.txt'; review = json.load(open(rv)) if os.path.exists(rv) else []
T = 'V bani zaklopala stena. Starý baník zakričal: Von!'
save('banik', slug='banik', kind='long', only='sk', date='2026-12-28', mood='tension', scenes=fix(scenes), review=review, shorts=['banik_stena', 'banik_striebro', 'banik_veza'], thumb_file='banik_thumb.jpg',
     title5=[T, 'Kto klopal v bani? Nebol to permoník', 'Keď zaklope stena, utekaj', 'Prečo baníci nechceli železo', 'Tvoj prvý deň v bani. A tri zákazy'],
     promise='Kto naozaj klopal v bani a zachraňoval baníkov.', better_than='Cudzie videá rozprávajú povesť o permoníkoch; naše ukáže, čo naozaj klopalo, a skončí pri ľuďoch, ktorí držia všetko nad nami.',
     turns=[1, 5, 10, 13, 16, 19, 23, 26, 28, 32, 34, 38, 40, 44, 48, 50, 53, 56], choice=35, objection=25, payoff=45,
     thumb=dict(set='mine', cam=[.5, .5, 1, 1], puppets=[]),
     sources=['http://banickepoklady.eu/aktivity/aktivita/klopacka-v-banskej-stiavnici', 'https://www.krasneslovensko.eu/banskobystricky-kraj/klopacka-banska-stiavnica', 'https://www.ludovakultura.sk/polozka-encyklopedie/permonik/', 'https://banskespolkynaslovensku.webnode.sk/zvyky-a-tradicie/', 'https://www.banskastiavnica.sk/mesto/historia-a-banictvo/banictvo/', 'https://iheart.com/podcast/105-stuff-to-blow-your-mind-21123915/episode/it-lurks-in-the-mine-shaft-299111534', 'https://www.inovinky.sk/vstavaj-hanzo-hore-na-banu-klopaju-ak-neskoro-prides-farat-ti-nedaju/', 'https://en.wikipedia.org/wiki/Knocker_(folklore)', 'https://unesco-slovakia.sk/kulturne-pamiatky.php?name=banska-stiavnica&p=2', 'George Orwell: The Road to Wigan Pier (1937)'],
     post=dict(sk=dict(title=T, question='Kto v tvojom okolí drží všetko a občas len potichu zapraská?', hashtags='#príbeh #banskáštiavnica #baníci #permoník #história',
       description='Tvoj prvý deň v štiavnickej bani: klopačka o pol tretej ráno, tri zákazy a klopanie v stene. Ty, Martin aj zával sú vymyslení. Klopačka, zákaz pískania, povera o permoníkoch, odstrel z roku 1627 aj praskanie drevenej výstuže sú skutočné. Že povera o klopaní vznikla práve z praskania dreva, je pravdepodobné vysvetlenie, nie dokázaný fakt.')))
def short(name, angle, title, q, desc, ss): save(name, slug=name, kind='short', only='sk', pair='banik', angle=angle, mood='tension', date='2026-12-28', scenes=fix(ss), thumb_file=name + '_thumb.jpg', thumb=dict(set='mine', cam=[.5, .5, 1, 1], puppets=[]), post=dict(sk=dict(title=title, question=q, description=desc + ' Celý príbeh je v dlhom videu.', hashtags='#príbeh #banskáštiavnica #baníci #permoník #história')))
short('banik_stena', 'shock', 'Keď v bani zaklope stena, utekaj', 'Veril by si klopaniu v stene?', 'Baníci verili, že ich pred závalom varujú permoníci. Príbeh je vymyslený, povera je skutočná.', [
 S('V bani zaklope stena. A za ňou nikto nie je.', 'mine', (.6, .5, 1.0, 1.25), [ty(.42, .4, hold='pick', arm=(1.2, .6))], (L, .7, .7), sfx=K('@zaklope')),
 S('Je tvoj prvý deň. Myslíš si, že je to voda. Starý Martin prestane kopať.', 'mine', IN, [ty(.26, .38), ma(.68, .42, arm=(1.2, .4), arm2=[.3, .3], arm_at='@prestane')], (L, .47, .72)),
 S('Povedal ti to už ráno. Dolu žijú permoníci. Klopú, keď hrozí nešťastie.', 'minelow', A, [ma(.28, .42, 1, arm=(.8, .5))], ('permonik', .7, .62, '@permoníci'), sfx=K('@klopú')),
 S('Ťuk. Ťuk. Nikto ani nedýcha.', 'mine', (.5, .5, 1.2, 1.5), [ty(.28, .38), ma(.68, .42, -1, arm=(2.5, .2))], (L, .48, .72), [('ŤUK', '@ťuk', .5, .22)], sfx=K('@ťuk')),
 S('A potom to zapraská. Von!', 'mine', (.4, .45, 1.1, 1.4), [ma(.72, .42, -1, arm=(2.0, .3))], ('crack', .292, .45, '@zapraská'), [('VON!', '@von', .6, .22)], quake='@zapraská'),
 S('Bežíš po tme. Za tebou padá celý kopec.', 'minedark', A, [ty(.12, .42, -1, lean=.2, arm=(1.4, .9), from_=.8, dur=2.4), ma(.45, .44, -1, lean=.18, arm=(1.3, .9), from_=1.15, dur=2.4)], None, quake='@padá'),
 S('Vonku ťa Martin chytí za rameno. To nebol permoník, povie. A do dlane ti položí to, čo naozaj klopalo.', 'mouth', (.45, .5, 1.05, 1.5), [ty(.26, .4, arm=(.9, .5)), ma(.6, .44, arm=(1.1, .3))], None, [('?', '@klopalo', .43, .24)], hold=.2)])
short('banik_striebro', 'choice', 'Striebro, alebo život? Máš tri sekundy', 'Kopal by si, alebo by si utekal?', 'Voľba, pred ktorou mohol stáť baník v Štiavnici. Situácia je vymyslená.', [
 S('Pred tebou je striebro na celú zimu. A nad tebou práve zapraskala baňa.', 'minelow', (.6, .5, 1.0, 1.3), [ty(.3, .42, arm=(.8, .4), arm2=[1.5, .1], arm_at='@striebro')], ('silver', .68, .47), quake='@zapraskala'),
 S('Si chudobný baník. Doma ťa čaká mama a tri malé sestry.', 'room', (.5, .5, 1.02, 1.25), [P('zena', .3, .4, 1, (.6, .8)), P('chlapec', .56, .28, -1), P('chlapec', .72, .24, -1), P('chlapec', .86, .2, -1)], ('candle', .44, .5)),
 S('Tá žila je hrubá ako tvoja ruka. Stačia tri údery.', 'minelow', (.66, .48, 1.1, 1.5), [ty(.32, .42, hold='pick', arm=(1.6, .5), beat=.3)], ('silver', .7, .47), [('3', '@tri', .3, .2)]),
 S('Prvý. Zo stropu padá prach.', 'mine', A, [ty(.42, .42, hold='pick', arm=(1.6, .5), beat=.4)], (L, .7, .7), [('1', '@prvý', .5, .2)], quake='@padá', sfx=K('@prvý')),
 S('Druhý. Starý baník ti kričí do chrbta: Nechaj to!', 'mine', IN, [ty(.34, .4, hold='pick', arm=(1.6, .5), beat=.4), ma(.74, .42, arm=(2.0, .2))], (L, .54, .72), [('2', '@druhý', .5, .2)], quake=.2),
 S('Ešte jeden. Jediný. Kopeš, alebo utekáš?', 'minedark', (.5, .5, 1.1, 1.4), [ty(.48, .44, hold='pick', arm=(2.0, .4))], None, [('KOPAŤ?', '@kopeš', .5, .16), ('UTEKAŤ?', '@utekáš', .5, .27)]),
 S('Niečo v tej bani ťa varuje už od rána. A nie je to duch ani človek.', 'mine', (.5, .5, 1.0, 1.35), [ty(.4, .42, -1)], (L, .6, .7), sfx=K('@varuje'), hold=.3)])
short('banik_veza', 'number', 'Prečo Štiavnicu budilo klopanie o 2:30?', 'Vstal by si do práce o pol tretej ráno?', 'Klopačka v Banskej Štiavnici je z roku 1681. Klopaním na drevenú dosku zvolávala baníkov, ohlasovala požiar aj pohreb a slúžila aj ako väzenie.', [
 S('Pol tretej ráno. Celé mesto zobudí kus dreva.', 'klopacka', (.5, .3, 1.0, 1.4), [zv()], None, [('2:30', '@pol', .5, .56)], sfx=K('@dreva')),
 S('Banská Štiavnica. Veža, ktorá nemá zvon. Má dosku a kladivo. Volá sa klopačka.', 'klopacka', (.5, .26, 1.6, 1.2), [zv()]),
 S('Klope. Baníci vstávajú do práce. V tme, v zime, každý pracovný deň.', 'townnight', A, [P('banik', .7, .36, 1, from_=-.1, dur=3), P('banik', .4, .36, 1, from_=-.35, dur=3)], None, sfx=K('@klope')),
 S('Inokedy klope, lebo horí. Celé mesto beží.', 'town', (.5, .5, 1.1, 1.3), [P('muz', .1, .4, -1, (1.6, .8), lean=.16, from_=1.1, dur=1.8), P('zena', .4, .38, -1, (1.4, .9), from_=1.3, dur=2)], ('candle', .72, .5), sfx=K('@klope')),
 S('A niekedy klope na pohreb. Vtedy nesú baníka na cintorín.', 'church', IN, [P('zena', .26, .38, 1, (.6, 1.2)), P('muz', .48, .4, 1, (.6, 1.2))], None, sfx=K('@klope')),
 S('V tej istej budove bolo aj väzenie pre baníkov.', 'gate', IN, [P('banik', .5, .42, -1, (.3, .3), lean=.08)]),
 S('Klopania sa tu ľudia báli aj pod zemou. Lenže tam dolu neklopal človek.', 'mine', (.55, .5, 1.0, 1.35), [ty(.34, .4)], ('permonik', .7, .62, '@dolu'), sfx=K('@neklopal'), hold=.3)])
