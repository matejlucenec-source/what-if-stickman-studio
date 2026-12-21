"""Černák long v2 (owner 2026-12-21: 'like Ujo Hugo': fast narrator, a new literal picture every 3-4 s, place label, keyword,
whip-pan cuts, serious but drawn, SK only). python3 mbank/build2.py -> mbank/04_cernak_long2.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import ty, thug, woman, man, walk, S as _S, SOURCES_SK

def miki(x, **k):   d = dict(type='person', x=x, y=0.86, hair='short', hair_col='#2b211b', top='#a8322a', skin='#eec09a'); d.update(k); return d
def boss(x, **k):   d = dict(type='person', x=x, y=0.86, hair='short', hair_col='#2b211b', big=1.15, top='#1f2024', tie='#8c1c22', skin='#eec09a'); d.update(k); return d
def kid(x, **k):    d = dict(type='person', x=x, y=0.86, s=0.6, hair='short', hair_col='#2b211b', top='#3a6ea5', skin='#eec09a'); d.update(k); return d
def cop(x, **k):    d = dict(type='person', x=x, y=0.86, hair='short', cap='#2d3e5c', top='#2d3e5c'); d.update(k); return d
def card(t, sub): return dict(type='card', x=0.5, y=0.62, s=1.0, text=t, sub=sub)
CC = [0.5, 0.56, 1.4]
L = []
def A(sk, set, actors=(), props=(), **k):
    d = dict(sk=sk, set=set, actors=list(actors), props=list(props)); d.setdefault('tone', 'fast, tense true-crime narration'); d.update(k); L.append(d)

A('Je devätnásty december 1997. Polícia po ňom pátra po celom Slovensku.', 'square', [cop(0.3, face=1), cop(0.55, face=1)], [dict(type='car', x=walk(-0.3, 0.2), y=0.9, s=1.1, col='#e8e8ee')], set_args={'night': 0.6}, place='BANSKÁ BYSTRICA, 1997', key='PÁTRANIE', sfx=[[0.0, 'car']])
A('A on príde na políciu sám. Pred kamerami novinárov.', 'square', [boss(walk(0.15, 0.45), face=1, walk=1), man(0.75, face=-1, top='#4a5a6a', arms='out'), man(0.9, face=-1, top='#6a5a4a', arms='out')], key='SÁM NA POLÍCII')
A('Na druhý deň ho súd vezme do väzby.', 'cell', [boss(0.45, mood='angry')], [dict(type='bars', x=0, y=0, front=True)], key='VÄZBA', sfx=[[0.05, 'clang']])
A('Ešte pred pár rokmi pritom šoféroval autobus.', 'square', [miki(0.8, face=-1, cap='#3a5a7a', top='#3a5a7a')], [dict(type='bus', x=walk(-0.3, 0.3), y=0.88, s=0.75)], key='ŠOFÉR', sfx=[[0.0, 'car']])
A('A neskôr sa prizná k štrnástim vraždám.', 'cell', [], [card('14', 'VRÁŽD')], cam=CC, key=None, sfx=[[0.0, 'hit']])
A('Toto je príbeh Mikuláša Černáka, najobávanejšieho bossa na Slovensku.', 'square', [thug(0.3, sunglasses=True), boss(0.52, mood='evil', sunglasses=True), thug(0.74, face=-1, sunglasses=True)], set_args={'night': 1.0}, key='ČERNÁK')
A('Narodil sa v decembri 1966 v Brezne.', 'village', [], sign='BREZNO', place='BREZNO, 1966', chapter={'sk': '1. ŠOFÉR'}, tone='calm, fast storytelling')
A('Vyrastal v Telgárte, v malej dedine pod Kráľovou hoľou.', 'village', [kid(walk(0.25, 0.5), face=1, walk=1)], sign='TELGÁRT', place='TELGÁRT, 70. ROKY')
A('Detstvo mal podľa všetkého pokojné.', 'room', [man(0.35, face=1), woman(0.65, face=-1, hair_col='#4a3020', top='#c27b5a'), kid(0.5, face=1)])
A('Vyučil sa za automechanika v Banskej Bystrici.', 'garage', [miki(0.62, face=-1, arms='out')], [dict(type='car', x=0.32, y=0.88, s=1.1, col='#c8bfa8')], key='AUTOMECHANIK', place='BANSKÁ BYSTRICA')
A('Tam spoznal kamaráta, ktorý sa neskôr stal jeho pravou rukou.', 'garage', [miki(0.4, face=1, talk=0.5), man(0.66, face=-1, top='#5a5f3a', hair_col='#111111')], key='PRAVÁ RUKA')
A('Ako devätnásťročný s ním ukradol magnetofón.', 'room', [miki(walk(0.3, 0.75), face=1, walk=1), man(walk(0.12, 0.57), face=1, walk=1, top='#5a5f3a', hair_col='#111111')], [dict(type='recorder', x=walk(0.4, 0.85), y=0.66, s=0.8)], set_args={'night': 1.0}, key='MAGNETOFÓN')
A('Bol to jeho prvý záznam v registri trestov.', 'court', [], [card('1.', 'ZÁZNAM V REGISTRI')], cam=CC, sfx=[[0.4, 'gavel']])
A('Neskôr šoféroval autobus.', 'square', [], [dict(type='bus', x=walk(-0.4, 0.6), y=0.88, s=0.85)], key='ŠOFÉR', sfx=[[0.0, 'car']])
A('A s bratom pracoval ako lesný robotník v Nemecku.', 'forest', [miki(0.4, face=1, arms='out'), man(0.62, face=-1, top='#6a4a2a')], place='NEMECKO', key='LES')
A('A prišli deväťdesiate roky.', 'square', [man(walk(0.1, 0.4), face=1, walk=1), woman(walk(0.9, 0.65), face=-1, walk=1, hair_col='#4a3020')], counter=dict(label={'sk': 'ROK'}, value=[[0, 1989], [1, 1993]]))
A('Komunizmus padol a podnikať mohol zrazu každý.', 'square', [man(0.3, face=1, hold='envelope', arms='out', top='#3a5f8a'), man(0.6, face=-1, top='#8a5f3a'), woman(0.82, face=-1)], key='PODNIKANIE')
A('Černák si v Bystrici otvoril posilňovňu so soláriom.', 'gym', [miki(0.4, face=1, big=1.3, arms='crossed')], key='FITKO', place='BANSKÁ BYSTRICA, 1995')
A('Potom aj bezpečnostnú agentúru.', 'office', [miki(0.5, face=1, top='#1f2024', tie='#8c1c22'), thug(0.25, sunglasses=True), thug(0.78, face=-1)], key='OCHRANKA')
A('A odvtedy k jeho podnikaniu patrilo aj násilie.', 'road', [thug(0.35, face=1, sunglasses=True, arms='crossed'), thug(0.6, face=-1)], key='NÁSILIE', tone='dark, fast')
A('V knihe, ktorú neskôr napísal, sám opísal obchod s kradnutými autami.', 'road', [], [dict(type='car', x=walk(-0.3, 1.3), y=0.88, s=1.1), dict(type='car', x=walk(-1.0, 0.7), y=0.9, s=1.1, col='#6a1f1f')], key='KRADNUTÉ AUTÁ', sfx=[[0.0, 'car']])
A('Aj podvody s faktúrami, daňami a úvermi.', 'office', [miki(0.5, face=1, top='#1f2024', tie='#8c1c22', hold='envelope', arms='out')], key='PODVODY', sfx=[[0.3, 'paper']])
A('Teraz si predstav, že máš v Bystrici malý bufet.', 'bufet', [ty(0.5, face=1, apron=True, arms='out')], chapter={'sk': '2. VÝPALNÉ'}, sfx=[[0.05, 'bell']], tone='personal, fast')
A('Jedno ráno pred ním zastaví čierne auto.', 'square', [], [dict(type='car', x=walk(-0.3, 0.4), y=0.88, s=1.1)], sfx=[[0.0, 'car']], tone='tense')
A('Vystúpia z neho štyria holohlaví chlapi.', 'square', [thug(walk(0.25, 0.55), face=1, walk=1, sunglasses=True), thug(walk(0.15, 0.42), face=1, walk=1), thug(walk(0.05, 0.3), face=1, walk=1, chain=True)], [dict(type='car', x=0.15, y=0.88, s=1.1)], sfx=[[0.1, 'door']])
A('„Od dnes nám platíš. Za ochranu.“', 'bufet', [thug(0.42, face=1, s=1.1, sunglasses=True, chain=True, talk=1, arms='talk'), ty(0.78, face=-1, apron=True, mood='scared')], key='VÝPALNÉ', tone='cold threat, quick')
A('„A pred kým ma budete chrániť?“', 'bufet', [ty(0.62, face=-1, apron=True, talk=1, mood='sad'), thug(0.28, face=1, sunglasses=True)], tone='nervous')
A('„Pred nami.“', 'bufet', [thug(0.5, face=1, s=1.15, sunglasses=True, chain=True, talk=1)], sfx=[[0.2, 'heart']], tone='chilling')
A('Presne takto to opísala pani z Bystrice, ktorá to zažila.', 'square', [woman(0.7, face=-1, mood='sad')], key='SVEDKYŇA')
A('Chodili si po peniaze za bieleho dňa, pred očami ľudí.', 'square', [thug(walk(0.2, 0.5), face=1, walk=1, sunglasses=True), man(0.8, face=-1, mood='scared'), woman(0.92, face=-1)], key='ZA BIELEHO DŇA')
A('A kto nezaplatil, ten podľa nej dopadol zle.', 'square', [woman(0.72, face=-1, mood='sad')], [dict(type='window_broken', x=0.38, y=0.62, s=1.0)], sfx=[[0.1, 'glass']])
A('Tak platíš. Každý mesiac jednu obálku.', 'bufet', [thug(0.3, face=1, sunglasses=True), dict(ty(0.66, face=-1, apron=True, mood='sad', hold='envelope', arms='out'), front=True)], counter={'label': {'sk': 'MESIAC'}, 'value': [[0, 1], [1, 12]]}, sfx=[[0.2, 'paper']])
A('Černákova skupina sa stala najobávanejšou na Slovensku.', 'square', [thug(0.28, sunglasses=True), boss(0.5, mood='evil', sunglasses=True), thug(0.72, face=-1, sunglasses=True)], set_args={'night': 1.0}, chapter={'sk': '3. KRÁĽ BYSTRICE'}, key='NAJOBÁVANEJŠÍ')
A('Uniesli aj bohatého poľského podnikateľa. Chceli za neho výkupné.', 'road', [], [dict(type='car', x=walk(-0.3, 1.3), y=0.88, s=1.1)], key='ÚNOS', sfx=[[0.0, 'car']])
A('Domov sa už nevrátil.', 'road', [], key=None, tone='grave, short pause after')
A('V knihe Černák tvrdí, že podplácali aj niektorých policajtov, prokurátorov a sudcov.', 'office', [thug(0.35, face=1, hold='envelope', arms='out', sunglasses=True), cop(0.68, face=-1)], set_args={'night': 1.0}, key='ÚPLATKY', sfx=[[0.3, 'paper']])
A('Dvanásteho decembra 1997 oslavoval v bare Šark tridsiate prvé narodeniny.', 'bufet', [boss(0.5, face=1, talk=0.4, arms='up'), thug(0.25, sunglasses=True), thug(0.78, face=-1)], set_args={'night': 1.0}, place='BAR SHARK, 1997', key='OSLAVA')
A('Prišli mu zablahoželať bossovia z celého Slovenska.', 'bufet', [thug(0.2, face=1, sunglasses=True, chain=True), boss(0.42, face=1), thug(0.62, face=-1), thug(0.84, face=-1, sunglasses=True)], set_args={'night': 1.0}, key='BOSS BOSSOV')
A('O týždeň neskôr sa sám vydal polícii.', 'square', [boss(walk(0.2, 0.55), face=1, walk=1), cop(0.8, face=-1)], key='POLÍCIA')
A('A dvadsiateho decembra 1997 skončil vo väzbe.', 'cell', [boss(0.45, mood='angry')], [dict(type='bars', x=0, y=0, front=True)], place='DECEMBER 1997', chapter={'sk': '4. PÁD'}, sfx=[[0.05, 'clang']])
A('V roku 2000 dostal pätnásť rokov za vraždu toho Poliaka a za vydieranie.', 'court', [], [card('15', 'ROKOV')], cam=CC, place='SÚD, 2000', sfx=[[0.5, 'gavel']])
A('A ešte v tom istom roku si podľa súdu z väzenia objednal vraždu podnikateľa, ktorý proti nemu vypovedal.', 'cell', [boss(0.45, mood='evil', top='#5b6770', tie=None, hold='envelope', arms='out')], [dict(type='bars', x=0, y=0, front=True)], key='Z VÄZENIA')
A('V novembri 2002 ho podmienečne prepustili.', 'square', [boss(walk(0.2, 0.5), face=1, walk=1)], key='NA SLOBODE', place='2002', sfx=[[0.0, 'door']])
A('No už v apríli 2003 sa musel vrátiť za mreže.', 'cell', [boss(0.45, mood='sad')], [dict(type='bars', x=0, y=0, front=True)], place='2003', sfx=[[0.2, 'clang']])
A('V roku 2009 ho súd v Prešove uznal vinným zo šiestich vrážd a z prípravy ďalšej.', 'court', [], [dict(type='headline', x=0.5, y=0.62, s=1.0, text='Černák dostal doživotie za šesť vrážd', src='SME / TASR, 2009')], cam=CC, place='PREŠOV, 2009', sfx=[[0.6, 'gavel']])
A('Dostal doživotie.', 'court', [], [card('DOŽIVOTIE', '2009')], cam=CC, sfx=[[0.1, 'gavel']], tone='heavy, short')
A('Ak ťa bavia takéto príbehy z našej histórie, daj odber. Ďalšie už chystáme.', 'bufet', [ty(0.5, face=1, apron=True, arms='point')], tone='friendly, quick')
A('Roky mlčal. Až v roku 2015 prehovoril.', 'cell', [boss(0.45, hair_col='#6a6a6a', top='#5b6770', tie=None, talk=1)], [dict(type='bars', x=0, y=0, front=True)], place='LEOPOLDOV, 2015', chapter={'sk': '5. PRIZNANIE'})
A('Vyšetrovateľom opísal podrobnosti o viac ako tridsiatich šiestich vraždách.', 'court', [], [card('36+', 'VRÁŽD')], cam=CC)
A('A v roku 2020 sa priznal k šestnástim zločinom. Štrnásť z nich boli vraždy.', 'cell', [], [card('14', 'VRÁŽD')], cam=CC, place='2020', twist=True, sfx=[[0.0, 'hit']], tone='slow, heavy')
A('V roku 2024 vznikol o jeho živote film Miki.', 'room', [], [dict(type='tv', x=0.5, y=0.86, s=1.2)], cam=[0.5, 0.64, 1.7], key='FILM MIKI')
A('Tento mesiac oslávil šesťdesiatku. Za mrežami.', 'cell', [boss(0.45, hair_col='#b0b0b0', top='#5b6770', tie=None, mood='sad')], [dict(type='bars', x=0, y=0, front=True)], key='60 ROKOV', chapter={'sk': '6. SLOBODA?'})
A('Po dvadsiatich piatich rokoch vo väzení môže človek odsúdený na doživotie požiadať o prepustenie.', 'court', [], [card('25', 'ROKOV')], cam=CC)
A('V septembri 2025 mu to súd zamietol.', 'court', [], [card('NIE', 'SEPTEMBER 2025')], cam=CC, sfx=[[0.4, 'gavel']])
A('V máji 2026 vyšší súd toto rozhodnutie zrušil. Súd teraz rozhoduje znova.', 'court', [], [card('?', 'MÁJ 2026')], cam=CC)
A('Keby ho pustili, bol by prvým človekom na Slovensku odsúdeným na doživotie, ktorý by sa dostal na slobodu.', 'square', [boss(walk(0.2, 0.45), face=1, walk=1, hair_col='#9a9a9a', top='#5b6770', tie=None)], key='PRVÝ?')
long2 = dict(slug='cernak_dlhe2', langs=['sk'], fmt='long', style='crime', music='Uprising', music_level=[0.26, 0.12], captions=False, whip=True, thumb='long_b',
  ai_thumb=dict(prompt='dramatic cinematic illustration, 1990s Slovak mafia boss in a dark suit and sunglasses, seen from the side, standing in front of a black luxury car at night on a small central European town square, police blue lights behind him, cash envelopes on the car roof, gritty high contrast, face in shadow, no text', l1={'sk': 'Mikuláš Černák'}, l2={'sk': '14 vrážd'}, arrow=True, accent='#ff2a2a'),
  scenes=L, cover={'sk': '14 vrážd|a teraz|chce von'},
  reflection=[{'sk': 'Mafia nikdy nepredávala ochranu. Predávala strach.'}],
  question={'sk': 'Mal by Černák dostať druhú šancu? Napíš to do komentárov.'},
  title={'sk': 'Mikuláš Černák: šofér autobusu, ktorý sa priznal k 14 vraždám'},
  description={'sk': 'Ako sa šofér autobusu z Telgártu stal najobávanejším bossom 90. rokov? Fakty zo súdov a tlače, a k tomu otázka: čo keby si vtedy mal v Bystrici bufet ty?\n\n{CHAPTERS}\n\n' + SOURCES_SK + '\n\n#cernak #mafia #slovensko #90teroky #pribeh'},
  social={'sk': 'Šofér autobusu, ktorý sa priznal k 14 vraždám 😶 Celý príbeh Mikuláša Černáka. Mal by dostať druhú šancu? 👇\n\n#cernak #mafia #slovensko #pribeh #90teroky'},
  hashtags={'sk': '#cernak #mafia #slovensko #90teroky #pribeh'})
json.dump(long2, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '04_cernak_long2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('scenes', len(L), 'words', sum(len(s['sk'].split()) for s in L))
