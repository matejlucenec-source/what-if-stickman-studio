"""Builds the mafia story files (owner 2026-12-20: Černák-style videos, facts + 'what if YOU', FAKT/HYPOTÉZA labels).
python3 mbank/build.py  -> mbank/01_cernak_short.json, mbank/02_cernak_long.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))

def ty(x, **k):    d = dict(type='person', x=x, y=0.86, hair='short', hair_col='#6b4a2f', top='#4f7fa8', skin='#f1c7a5'); d.update(k); return d
def thug(x, **k):  d = dict(type='person', x=x, y=0.86, hair='bald', big=1.35, top='#2a2a2e', skin='#e9b893'); d.update(k); return d
def boss(x, **k):  d = dict(type='person', x=x, y=0.86, hair='short', hair_col='#2b211b', big=1.15, top='#1f2024', tie='#8c1c22', skin='#eec09a'); d.update(k); return d
def woman(x, **k): d = dict(type='person', x=x, y=0.86, hair='long', hair_col='#8d8d8d', top='#9b5b7a', skin='#f3cbb0'); d.update(k); return d
def man(x, **k):   d = dict(type='person', x=x, y=0.86, hair='short', hair_col='#3b2a20', top='#7d8a5c'); d.update(k); return d
def walk(a, b):    return [[0, a], [1, b]]
def S(sk, en=None, tag=None, set='square', actors=(), props=(), **k):
    d = dict(sk=sk, set=set, actors=list(actors), props=list(props))
    if en: d['en'] = en
    if tag: d['tag'] = tag
    d.update(k); return d
Y = lambda v: {'label': {'sk': 'ROK', 'en': 'YEAR'}, 'value': v}
F, H_ = 'fact', 'hyp'

SOURCES_SK = """Zdroje:
• SME / The Slovak Spectator: rozsudok 10. 11. 2009 (šesť vrážd, doživotie), potvrdený 22. 9. 2010
• The Slovak Spectator, 11. 8. 2020: priznanie k 16 skutkom, z toho 14 vraždám
• Startitup: svedectvo pamätníčky o výpalnom v Banskej Bystrici; životopis M. Černáka
• Noviny.sk (TV JOJ): objednávka vraždy podnikateľa z väzenia podľa rozsudku
• TASR / Denník N / STVR: konanie o podmienečnom prepustení (2025, 2026)
Scény označené HYPOTÉZA sú vymyslené (čo keby si tam bol ty). Scény FAKT vychádzajú zo súdnych rozhodnutí a tlače. Postavy sú kreslené, nejde o podobizne skutočných ľudí."""
SOURCES_EN = """Sources: SME / The Slovak Spectator (life sentence 10 Nov 2009, upheld 22 Sep 2010; 14 murders confession, 11 Aug 2020), Startitup (eyewitness account, biography), Noviny.sk (murder ordered from prison, per the court), TASR / Denník N / STVR (parole proceedings 2025-2026).
Scenes marked WHAT IF are imagined; FACT scenes come from court rulings and the press. Characters are cartoons, not likenesses of real people."""

# ------------------------------------------------------------------ SHORT (9:16, SK + EN)
short = dict(slug='cernak_bufet', thumb='short_a', langs=['sk'], whip=True, style='crime', music='Uprising', music_level=[0.32, 0.15], cover_scene=5, cover_u=0.5,
  cover={'sk': '„pred nami.“|zaplatíš?', 'en': '"from us."|do you pay?'},
  cover_frame=dict(sk='', en='', set='bufet', actors=[thug(0.42, face=1, s=1.25, sunglasses=True, chain=True, talk=0.4, hold='envelope', arms='out'), ty(0.82, face=-1, apron=True, mood='scared')]),
  scenes=[
  S('Do tvojho bufetu práve vošli štyria holohlaví chlapi.', 'Four bald men just walked into your snack bar.', H_, 'bufet',
    [ty(0.78, face=-1, apron=True, mood='scared', look=(-0.6, 0)), thug(walk(0.3, 0.45), face=1, walk=1, sunglasses=True, chain=True), thug(walk(0.08, 0.2), face=1, walk=1)],
    sfx=[[0.02, 'bell']], tone='tense, urgent, gripping'),
  S('Je rok 1995. Banská Bystrica. Ten bufet si otvoril z posledných úspor.', "It's 1995. Banská Bystrica, Slovakia. You opened this place with your last savings.", H_, 'bufet',
    [ty(0.5, face=1, apron=True, mood='normal', arms='out')], counter=Y(1995), tone='calm, setting the scene'),
  S('Najväčší z nich sa nahne cez pult.', 'The biggest one leans over the counter.', H_, 'bufet',
    [ty(0.75, face=-1, apron=True, mood='scared'), thug(walk(0.2, 0.42), face=1, s=1.08, sunglasses=True, chain=True)], tone='slow, menacing'),
  S('„Od dnes nám platíš. Za ochranu.“', '"From today, you pay us. For protection."', H_, 'bufet',
    [thug(0.45, face=1, s=1.12, sunglasses=True, chain=True, talk=1, arms='talk'), ty(0.8, face=-1, apron=True, mood='scared')], tone='cold, quiet threat, slow'),
  S('„A pred kým ma budete chrániť?“', '"Protect me from whom?"', H_, 'bufet',
    [ty(0.6, face=-1, apron=True, talk=1, mood='sad'), thug(0.25, face=1, sunglasses=True, chain=True)], tone='nervous, unsure'),
  S('„Pred nami.“', '"From us."', H_, 'bufet',
    [thug(0.5, face=1, s=1.15, sunglasses=True, chain=True, talk=1)], hold=1.0, sfx=[[0.3, 'heart']], tone='very slow, chilling, almost smiling'),
  S('Toto si nevymýšľam. Jedna pani z Bystrice, ktorá to zažila, rozprávala, ako na námestí vystúpili z auta štyria holohlaví chlapi.',
    "I'm not making this up. A woman from the town remembers four bald men stepping out of a car on the square.", F, 'square',
    [woman(0.85, face=-1, mood='sad'), thug(walk(0.15, 0.4), face=1, walk=1, sunglasses=True), thug(walk(0.05, 0.28), face=1, walk=1)],
    [dict(type='car', x=0.2, y=0.88, s=1.1)], sfx=[[0.0, 'car']], tone='serious documentary, matter of fact'),
  S('Jeden zostal stáť vonku. Ostatní išli po výpalné. Za bieleho dňa.', 'One stayed outside. The rest went in for protection money. In broad daylight.', F, 'square',
    [thug(0.3, face=1, arms='crossed', sunglasses=True), thug(walk(0.5, 0.95), face=1, walk=1)], tone='serious, a little slower'),
  S('A kto nezaplatil, ten podľa nej dopadol zle.', "And anyone who didn't obey, she says, ended up badly.", F, 'square',
    [woman(0.7, face=-1, mood='sad', tear=True)], [dict(type='window_broken', x=0.35, y=0.62, s=1.0)], sfx=[[0.1, 'glass']], tone='grave, quiet'),
  S('Tak platíš. Každý mesiac jedna obálka.', 'So you pay. One envelope, every month.', H_, 'bufet',
    [thug(0.3, face=1, sunglasses=True), dict(ty(0.66, face=-1, apron=True, mood='sad', hold='envelope', arms='out'), front=True)],
    counter={'label': {'sk': 'MESIAC', 'en': 'MONTH'}, 'value': [[0, 1], [1, 12]]}, sfx=[[0.2, 'paper']], tone='resigned, heavy'),
  S('Rozmýšľaš, či nemáš ísť na políciu.', 'You think about going to the police.', H_, 'bufet',
    [ty(0.5, face=1, apron=True, mood='sad', look=(0.3, -0.5))], set_args={'night': 1.0}, tone='quiet, thoughtful'),
  S('Lenže ich šéf si neskôr podľa súdu objednal vraždu podnikateľa, ktorý proti nemu vypovedal. A to priamo z väzenia.',
    'But according to the court, their boss ordered the murder of a businessman who had testified against him. From prison.', F, 'cell',
    [boss(0.4, face=1, mood='evil', top='#5b6770', tie=None)], [dict(type='bars', x=0, y=0, front=True)], sfx=[[0.05, 'clang']], tone='dark, serious, slow'),
  S('Ten šéf sa volá Mikuláš Černák. Kedysi šoféroval autobus.', 'That boss was Mikuláš Černák. He used to drive a bus.', F, 'square',
    [boss(0.75, face=-1, cap='#3a5a7a', tie=None, top='#3a5a7a')], [dict(type='bus', x=0.35, y=0.88, s=0.75)], tone='revealing, steady'),
  S('V roku 2009 ho súd uznal vinným zo šiestich vrážd. Doživotie.', 'In 2009 a court found him guilty of six murders. Life in prison.', F, 'court',
    [], [dict(type='headline', x=0.5, y=0.62, s=1.0, text={'sk': 'Černák dostal doživotie za šesť vrážd', 'en': 'Černák gets life for six murders'}, src='SME / TASR, 2009')],
    counter=Y(2009), sfx=[[0.6, 'gavel']], cam=[0.5, 0.56, 1.3], tone='firm, serious'),
  S('A v roku 2020 sa priznal k štrnástim vraždám.', 'And in 2020, he confessed to fourteen murders.', F, 'cell',
    [], [dict(type='card', x=0.5, y=0.6, s=1.0, text='14', sub={'sk': 'VRÁŽD', 'en': 'MURDERS'})], counter=Y(2020), twist=True,
    sfx=[[0.0, 'hit']], cam=[0.5, 0.56, 1.3], tone='slow, heavy, a pause before the number'),
  S('Teraz má šesťdesiat rokov. Sedí v Leopoldove a súd znova rozhoduje, či ho pustí na slobodu.',
    "He's sixty now. He sits in Leopoldov prison, and a court is deciding again whether to set him free.", F, 'cell',
    [boss(0.45, face=1, hair_col='#9a9a9a', top='#5b6770', tie=None, look=(0.3, -0.6))], [dict(type='bars', x=0, y=0, front=True)], counter=Y(2026), tone='calm, reflective'),
  ],
  reflection=[{'sk': 'Mafia nikdy nepredávala ochranu. Predávala strach.', 'en': 'The mob never sold protection. It sold fear.'},
              {'sk': 'A platili zaň obyčajní ľudia ako ty.', 'en': 'And ordinary people like you paid for it.'}],
  question={'sk': 'Ak sa ti to páčilo, celý príbeh Mikuláša Černáka nájdeš v dlhom videu na našom kanáli. Zaplatil by si, alebo by si išiel na políciu? Napíš to do komentárov.', 'en': 'Would you have paid, or gone to the police? Tell me in the comments.'},
  title={'sk': 'Mikuláš Černák: jeho mafia ti vojde do bufetu. Zaplatíš?', 'en': 'The mob walks into your shop. Do you pay?'},
  ai_thumb=dict(prompt='dramatic cinematic illustration, 1995, three bald thugs in black leather jackets and sunglasses lean over the counter of a small cheap snack bar, the scared young owner behind the counter holds an envelope with cash, dim neon light, gritty high contrast, no text', l1={'sk': 'Černákovci'}, l2={'sk': 'Zaplatíš?'}, accent='#ff2a2a'),
  description={'sk': 'Čo keby si mal v roku 1995 bufet v Banskej Bystrici a prišli by si po teba černákovci? Hypotéza namiešaná so skutočnými faktami zo súdov.\n\n' + SOURCES_SK,
               'en': 'What if you ran a snack bar in 1995 Slovakia, and the country\'s most feared mob came for protection money? A what-if mixed with real court facts.\n\n' + SOURCES_EN},
  hashtags={'sk': '#cernak #mafia #slovensko #pribeh #90teroky', 'en': '#mafia #truecrime #slovakia #history #whatif'},
  cta={'sk': 'Pošli to niekomu, kto pamätá 90. roky.', 'en': 'Send this to someone who remembers the 90s.'})

# ------------------------------------------------------------------ LONG (16:9, SK)
C = lambda n: {'sk': n}
L = []
def A(*a, **k): L.append(S(*a, **k))
A('Je november 1997. Muž v drahom obleku si sadá pred novinárov.', tag=F, set='press', actors=[boss(0.5, face=1)], counter=Y(1997), tone='gripping, mysterious, slow')
A('A spýta sa ich, či pred sebou vidia bossa podsvetia.', tag=F, set='press', actors=[boss(0.5, face=1, talk=1, arms='talk')], hold=0.8, tone='ironic, cold')
A('O pár týždňov ho zatvoria. A celé Slovensko sa dozvie, kto je Mikuláš Černák.', tag=F, set='cell', actors=[boss(0.45, face=1)], props=[dict(type='bars', x=0, y=0, front=True)], sfx=[[0.1, 'clang']], tone='dramatic')
A('Toto je príbeh šoféra autobusu, ktorý sa stal najobávanejším mužom krajiny.', set='square', actors=[boss(0.78, face=-1, cap='#3a5a7a', top='#3a5a7a', tie=None)], props=[dict(type='bus', x=walk(-0.3, 0.3), y=0.88, s=0.75)], sfx=[[0.0, 'car']], tone='epic, serious')
A('A popri ňom aj tvoj príbeh. Predstav si, že v tých rokoch žiješ v Banskej Bystrici.', tag=H_, set='square', actors=[ty(0.5, face=1, mood='normal')], tone='inviting, personal')
A('Mikuláš Černák sa narodil v decembri 1966 v Brezne. Vyrastal v Telgárte.', tag=F, set='room', actors=[man(0.38, face=1), dict(type='person', x=0.6, y=0.86, s=0.55, hair='short', hair_col='#3b2a20', top='#d9822b', face=-1)], counter=Y(1966), chapter=C('1. ŠOFÉR'), tone='calm storyteller')
A('Vyučil sa za automechanika v Banskej Bystrici. Tam spoznal kamaráta, ktorý sa neskôr stal jeho pravou rukou.', tag=F, set='square', actors=[man(0.62, face=-1, top='#4a5a6a'), man(0.8, face=-1, top='#6a4a3a', hair_col='#1d1d1d')], props=[dict(type='car', x=0.3, y=0.88, s=1.1, col='#8a3a2a')], tone='calm storyteller')
A('Prvý záznam v registri trestov dostal ako devätnásťročný. Spolu s tým kamarátom ukradli magnetofón.', tag=F, set='court', props=[dict(type='card', x=0.5, y=0.62, s=1.0, text='19', sub='ROKOV, PRVÝ TREST')], cam=[0.5, 0.56, 1.4], sfx=[[0.4, 'gavel']], tone='slightly ironic')
A('Potom šoféroval autobus. Neskôr pracoval s bratom ako lesný robotník v Nemecku.', tag=F, set='square', actors=[boss(0.8, face=-1, cap='#3a5a7a', top='#3a5a7a', tie=None)], props=[dict(type='bus', x=0.35, y=0.88, s=0.75)], tone='calm storyteller')
A('Prišli deväťdesiate roky. Krajina sa menila a podnikať mohol zrazu každý.', set='square', actors=[man(walk(0.1, 0.4), face=1, walk=1), woman(walk(0.9, 0.65), face=-1, walk=1, hair_col='#4a3020')], counter=Y(1990), tone='hopeful, then darker')
A('V roku 1993 začal podnikať. O dva roky neskôr mal v Bystrici fitko so soláriom.', tag=F, set='room', actors=[boss(0.5, face=1, mood='normal', top='#c23b3b', tie=None, big=1.3)], counter=dict(label={'sk': 'ROK'}, value=[[0, 1993], [1, 1995]]), tone='calm storyteller')
A('Potom založil bezpečnostnú agentúru. A odvtedy k jeho biznisu patrilo aj násilie.', tag=F, set='square', actors=[boss(0.5, face=1, mood='evil'), thug(0.3, face=1, sunglasses=True), thug(0.72, face=-1)], tone='dark, slower')
A('Neskôr napísal knihu a v nej sám opísal podvody s faktúrami, daňami a úvermi, aj obchod s kradnutými autami.', tag=F, set='square', set_args={'night': 1.0}, actors=[thug(0.7, face=-1, sunglasses=True)], props=[dict(type='car', x=walk(0.0, 0.35), y=0.88, s=1.1)], sfx=[[0.0, 'car']], tone='serious documentary')
A('A teraz ty. Rok 1995. Bufet na námestí si otvoril z posledných úspor.', tag=H_, set='bufet', actors=[ty(0.5, face=1, apron=True, arms='out')], counter=Y(1995), chapter=C('2. VÝPALNÉ'), sfx=[[0.05, 'bell']], tone='warm, personal')
A('Jedno ráno pred ním zastaví čierne auto.', tag=H_, set='square', props=[dict(type='car', x=walk(-0.3, 0.4), y=0.88, s=1.1)], sfx=[[0.0, 'car']], tone='tense, slow')
A('Vystúpia z neho štyria holohlaví chlapi.', tag=H_, set='square', actors=[thug(walk(0.25, 0.55), face=1, walk=1, sunglasses=True), thug(walk(0.15, 0.42), face=1, walk=1), thug(walk(0.05, 0.3), face=1, walk=1, chain=True)], props=[dict(type='car', x=0.15, y=0.88, s=1.1)], sfx=[[0.1, 'door']], tone='tense')
A('Najväčší sa nahne cez pult. „Od dnes nám platíš. Za ochranu.“', tag=H_, set='bufet', actors=[thug(0.42, face=1, s=1.1, sunglasses=True, chain=True, talk=1, arms='talk'), ty(0.78, face=-1, apron=True, mood='scared')], tone='cold, quiet threat')
A('„A pred kým ma budete chrániť?“', tag=H_, set='bufet', actors=[ty(0.62, face=-1, apron=True, talk=1, mood='sad'), thug(0.28, face=1, sunglasses=True)], tone='nervous')
A('„Pred nami.“', tag=H_, set='bufet', actors=[thug(0.5, face=1, s=1.15, sunglasses=True, chain=True, talk=1)], hold=1.0, sfx=[[0.3, 'heart']], tone='very slow, chilling')
A('Toto nie je vymyslená scéna. Jedna pani z Bystrice, ktorá to zažila, rozprávala, ako štyria holohlaví vystúpili z auta na námestí.', tag=F, set='square', actors=[woman(0.85, face=-1, mood='sad'), thug(walk(0.25, 0.5), face=1, walk=1, sunglasses=True), thug(walk(0.15, 0.38), face=1, walk=1)], props=[dict(type='car', x=0.15, y=0.88, s=1.1)], tone='serious documentary')
A('Jeden zostal stáť vonku a ostatní išli po výpalné. Nie v noci. Za bieleho dňa, pred očami ľudí.', tag=F, set='square', actors=[thug(0.3, face=1, arms='crossed', sunglasses=True), woman(0.75, face=-1, mood='sad'), man(0.9, face=-1)], tone='serious, slower')
A('A kto nezaplatil, ten podľa nej dopadol zle.', tag=F, set='square', actors=[woman(0.72, face=-1, mood='sad', tear=True)], props=[dict(type='window_broken', x=0.38, y=0.62, s=1.0)], sfx=[[0.1, 'glass']], tone='grave, quiet')
A('Tvoj sused z vedľajšieho podniku povie nie.', tag=H_, set='square', actors=[man(0.6, face=-1, arms='crossed', mood='angry'), thug(0.35, face=1, sunglasses=True)], tone='tense')
A('O týždeň má rozbité okná.', tag=H_, set='square', set_args={'night': 0.6}, actors=[man(0.75, face=-1, mood='sad')], props=[dict(type='window_broken', x=0.4, y=0.62, s=1.0)], sfx=[[0.0, 'glass']], tone='quiet, heavy')
A('A ty platíš. Každý mesiac jedna obálka.', tag=H_, set='bufet', actors=[thug(0.3, face=1, sunglasses=True), dict(ty(0.66, face=-1, apron=True, mood='sad', hold='envelope', arms='out'), front=True)], counter={'label': {'sk': 'MESIAC'}, 'value': [[0, 1], [1, 12]]}, sfx=[[0.2, 'paper']], tone='resigned')
A('Takto podľa svedkov fungovalo výpalné. Ľudia platili za ochranu pred tými, ktorí ich „chránili“.', tag=F, set='bufet', actors=[thug(0.4, face=1, sunglasses=True, hold='envelope', arms='out'), ty(0.75, face=-1, apron=True, mood='sad')], tone='explaining, bitter')
A('Černákova skupina sa stala najobávanejšou na Slovensku.', tag=F, set='square', set_args={'night': 1.0}, actors=[boss(0.5, face=1, mood='evil', sunglasses=True), thug(0.28, face=1, sunglasses=True), thug(0.72, face=-1, sunglasses=True)], chapter=C('3. KRÁĽ BYSTRICE'), tone='dark, powerful')
A('Uniesli aj bohatého poľského podnikateľa. Chceli za neho výkupné. Domov sa už nevrátil.', tag=F, set='square', set_args={'night': 1.0}, props=[dict(type='car', x=walk(0.2, 1.3), y=0.88, s=1.1)], sfx=[[0.0, 'car']], tone='grave, slow')
A('Vo svojej knihe Černák tvrdí, že podplácali aj niektorých policajtov, prokurátorov a sudcov.', tag=F, set='bufet', set_args={'night': 1.0}, actors=[thug(0.35, face=1, hold='envelope', arms='out', sunglasses=True), man(0.7, face=-1, cap='#2d3e5c', top='#2d3e5c')], sfx=[[0.3, 'paper']], tone='serious, careful')
A('Ty už ani nerozmýšľaš, či ísť na políciu. Vieš, že tí chlapi poznajú tvoju adresu.', tag=H_, set='room', set_args={'night': 1.0}, actors=[ty(0.5, face=1, mood='sad', look=(0.4, -0.3))], sfx=[[0.4, 'heart']], tone='quiet fear')
A('V novembri 1997 Černák zvolal tlačovú konferenciu. Prišiel v obleku.', tag=F, set='press', actors=[boss(0.5, face=1)], counter=Y(1997), tone='calm, ironic')
A('A novinárov sa spýtal, či pred sebou vidia bossa podsvetia.', tag=F, set='press', actors=[boss(0.5, face=1, talk=1, arms='talk')], tone='ironic, cold')
A('Krátko nato oslavoval tridsiate prvé narodeniny. Video z oslavy odvysielala televízia Markíza.', tag=F, set='room', props=[dict(type='tv', x=0.5, y=0.86, s=1.2)], cam=[0.5, 0.64, 1.7], tone='calm storyteller')
A('Ty to sleduješ doma v telke. A je ti zle.', tag=H_, set='room', set_args={'night': 0.7}, actors=[ty(0.3, face=1, mood='sad')], props=[dict(type='sofa', x=0.3, y=0.9, s=0.9), dict(type='tv', x=0.75, y=0.86, s=0.9)], tone='quiet, disgusted')
A('Týždeň pred Vianocami 1997 ho vzali do väzby.', tag=F, set='cell', actors=[boss(0.45, face=1, mood='angry')], props=[dict(type='bars', x=0, y=0, front=True)], counter=Y(1997), chapter=C('4. PÁD'), sfx=[[0.05, 'clang']], tone='dramatic, firm')
A('Pre teba je to najkrajší vianočný darček. Konečne prestaneš platiť.', tag=H_, set='bufet', actors=[ty(0.5, face=1, apron=True, mood='normal', arms='up')], tone='relieved, warm')
A('V roku 2000 dostal pätnásť rokov za vraždu toho Poliaka a za vydieranie podnikateľov.', tag=F, set='court', props=[dict(type='card', x=0.5, y=0.62, s=1.0, text='15', sub='ROKOV')], counter=Y(2000), cam=[0.5, 0.56, 1.4], sfx=[[0.5, 'gavel']], tone='firm')
A('V tom istom roku si podľa súdu z väzenia objednal vraždu podnikateľa, ktorý proti nemu vypovedal.', tag=F, set='cell', actors=[boss(0.45, face=1, mood='evil', top='#5b6770', tie=None)], props=[dict(type='bars', x=0, y=0, front=True)], tone='dark, slow')
A('V roku 2002 ho podmienečne prepustili. Mal za sebou polovicu trestu.', tag=F, set='square', actors=[boss(walk(0.2, 0.5), face=1, walk=1)], counter=Y(2002), sfx=[[0.0, 'door']], tone='surprised')
A('Jedného dňa ho stretneš na námestí. Usmeje sa na teba.', tag=H_, set='square', actors=[boss(0.35, face=1, mood='normal', talk=0.2), ty(0.7, face=-1, mood='scared', hair_col='#5a3e26')], sfx=[[0.3, 'heart']], tone='creepy, quiet')
A('Na slobode však dlho nebol. V roku 2003 sa musel vrátiť do väzenia.', tag=F, set='cell', actors=[boss(0.45, face=1, mood='sad')], props=[dict(type='bars', x=0, y=0, front=True)], counter=Y(2003), sfx=[[0.2, 'clang']], tone='firm')
A('V roku 2009 ho súd v Prešove uznal vinným zo šiestich vrážd a z prípravy ďalšej vraždy.', tag=F, set='court', props=[dict(type='headline', x=0.5, y=0.62, s=1.0, text='Černák dostal doživotie za šesť vrážd', src='SME / TASR, 2009')], counter=Y(2009), cam=[0.5, 0.56, 1.4], sfx=[[0.6, 'gavel']], tone='firm, serious')
A('Trest: doživotie. O rok neskôr ho potvrdil aj odvolací súd.', tag=F, set='court', props=[dict(type='card', x=0.5, y=0.62, s=1.0, text='DOŽIVOTIE', sub='2010')], cam=[0.5, 0.56, 1.4], sfx=[[0.3, 'gavel']], tone='heavy, final')
A('Ak ťa bavia takéto príbehy z našej histórie, daj odber. Ďalšie už chystáme.', set='bufet', actors=[ty(0.5, face=1, apron=True, mood='normal', arms='point')], tone='friendly, quick')
A('Roky mlčal. Až v roku 2015 prehovoril.', tag=F, set='cell', actors=[boss(0.45, face=1, hair_col='#6a6a6a', top='#5b6770', tie=None, talk=1)], props=[dict(type='bars', x=0, y=0, front=True)], counter=Y(2015), chapter=C('5. PRIZNANIE'), tone='slow, mysterious')
A('Vyšetrovateľom opísal podrobnosti o viac ako tridsiatich šiestich vraždách. Ukázal im aj miesta, kde ležia obete.', tag=F, set='court', props=[dict(type='card', x=0.5, y=0.62, s=1.0, text='36+', sub='VRÁŽD')], cam=[0.5, 0.56, 1.4], tone='grave')
A('V roku 2016 sa priznal k vražde východoslovenského bossa a jeho ochrankára.', tag=F, set='court', props=[dict(type='headline', x=0.5, y=0.62, s=1.0, text='Černák uzavrel dohodu o vine a treste', src='Startitup / TASR, 2016')], counter=Y(2016), cam=[0.5, 0.56, 1.4], tone='serious')
A('A v roku 2020 prišlo najväčšie priznanie. Šestnásť skutkov, z toho štrnásť vrážd.', tag=F, set='cell', props=[dict(type='card', x=0.5, y=0.6, s=1.0, text='14', sub='VRÁŽD')], counter=Y(2020), twist=True, cam=[0.5, 0.56, 1.4], sfx=[[0.0, 'hit']], tone='slow, heavy')
A('Nový trest už nedostal. Doživotie si odpykáva aj tak.', tag=F, set='cell', actors=[boss(0.45, face=1, hair_col='#7a7a7a', top='#5b6770', tie=None)], props=[dict(type='bars', x=0, y=0, front=True)], tone='matter of fact')
A('Cez médiá sa za svoje činy ospravedlnil. Hovorí, že sa zmenil.', tag=F, set='press', actors=[boss(0.5, face=1, hair_col='#7a7a7a', top='#5b6770', tie=None, talk=1, mood='sad')], tone='neutral, careful')
A('V roku 2024 vznikol o jeho živote film Miki.', tag=F, set='room', props=[dict(type='tv', x=0.5, y=0.86, s=1.2)], counter=Y(2024), cam=[0.5, 0.64, 1.7], tone='calm')
A('Doživotne odsúdený môže na Slovensku žiadať o prepustenie po dvadsiatich piatich rokoch.', tag=F, set='court', props=[dict(type='card', x=0.5, y=0.62, s=1.0, text='25', sub='ROKOV')], cam=[0.5, 0.56, 1.4], chapter=C('6. SLOBODA?'), tone='explaining')
A('Černák je za mrežami takmer tri desaťročia.', tag=F, set='cell', actors=[boss(0.45, face=1, hair_col='#9a9a9a', top='#5b6770', tie=None, look=(0.3, -0.6))], props=[dict(type='bars', x=0, y=0, front=True)], tone='slow')
A('Riaditeľ väznice jeho prepustenie odporučil. Znalci u neho nenašli vážnu duševnú poruchu.', tag=F, set='court', actors=[man(0.35, face=1, cap='#2d3e5c', top='#2d3e5c', talk=1)], tone='neutral')
A('Prokurátorka bola proti. Pripomenula staršie vyšetrenie, podľa ktorého je Černák psychopat štvrtého stupňa z piatich.', tag=F, set='court', actors=[woman(0.65, face=-1, hair_col='#3a2a20', top='#1f2024', talk=1, mood='angry')], tone='neutral, firm')
A('V septembri 2025 súd jeho žiadosť zamietol. Podľa súdu sa nedalo čakať, že by na slobode žil slušne.', tag=F, set='court', props=[dict(type='card', x=0.5, y=0.62, s=1.0, text='NIE', sub='SEPTEMBER 2025')], counter=Y(2025), cam=[0.5, 0.56, 1.4], sfx=[[0.4, 'gavel']], tone='firm')
A('V máji 2026 vyšší súd toto rozhodnutie zrušil. O jeho slobode sa rozhoduje odznova.', tag=F, set='court', props=[dict(type='card', x=0.5, y=0.62, s=1.0, text='?', sub='MÁJ 2026')], counter=Y(2026), cam=[0.5, 0.56, 1.4], tone='suspense')
A('Keby ho pustili, bol by prvý doživotne odsúdený na Slovensku, ktorý by sa dostal na slobodu.', tag=F, set='square', actors=[boss(walk(0.2, 0.45), face=1, walk=1, hair_col='#9a9a9a', top='#5b6770', tie=None)], tone='suspense, slow')
A('Tento mesiac oslávil šesťdesiatku. Vo väzení.', tag=F, set='cell', actors=[boss(0.45, face=1, hair_col='#b0b0b0', top='#5b6770', tie=None, mood='sad')], props=[dict(type='bars', x=0, y=0, front=True)], tone='quiet')
A('A ty? Ty máš dnes vyše päťdesiat. Bufet už dávno nemáš.', tag=H_, set='square', actors=[ty(0.5, face=1, hair_col='#9a9a9a', mood='normal', look=(0.2, -0.3))], tone='personal, nostalgic')
A('Ale na tú prvú obálku nezabudneš nikdy.', tag=H_, set='square', actors=[ty(0.5, face=1, hair_col='#9a9a9a', mood='sad', hold='envelope', arms='out')], tone='slow, emotional')
long = dict(slug='cernak_dlhe', thumb='long_b', langs=['sk'], fmt='long', style='crime', music='Uprising', music_level=[0.32, 0.15], cover_scene=17, cover_u=0.5, scenes=L,
  cover={'sk': '14 vrážd|a teraz|chce von'},
  cover_frame=dict(sk='', set='square', set_args={'night': 1.0}, actors=[thug(0.62, face=-1, sunglasses=True, s=0.95), thug(0.92, face=-1, sunglasses=True, s=0.95), boss(0.77, face=-1, s=1.05, mood='evil', sunglasses=True, y=0.9)], props=[dict(type='car', x=0.45, y=0.88, s=1.3)], cam=[0.5, 0.665, 1.0]),
  reflection=[{'sk': 'Mafia nikdy nepredávala ochranu. Predávala strach.'}, {'sk': 'A platili zaň obyčajní ľudia.'}],
  question={'sk': 'Mal by Černák dostať druhú šancu? Napíš svoj názor do komentárov.'},
  title={'sk': 'Černák: šofér autobusu, ktorý sa priznal k 14 vraždám'},
  description={'sk': 'Ako sa šofér autobusu z Telgártu stal najobávanejším bossom 90. rokov? A čo keby si vtedy mal v Bystrici bufet ty? Fakty zo súdov a tlače, namiešané s hypotézou o tebe.\n\n'
               '{CHAPTERS}\n\n' + SOURCES_SK + '\n\n#cernak #mafia #slovensko #90teroky #pribeh'},
  social={'sk': 'Šofér autobusu, ktorý sa priznal k 14 vraždám 😶 Celý príbeh Mikuláša Černáka. Mal by dostať druhú šancu? 👇\n\n#cernak #mafia #slovensko #pribeh #90teroky'},
  hashtags={'sk': '#cernak #mafia #slovensko #90teroky #pribeh'})

if __name__ == "__main__":
  for name, st in (("01_cernak_short.json", short), ("02_cernak_long.json", long)):
    json.dump(st, open(os.path.join(HERE, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(name, len(st['scenes']), 'scenes', sum(len(s['sk'].split()) for s in st['scenes']), 'SK words')
