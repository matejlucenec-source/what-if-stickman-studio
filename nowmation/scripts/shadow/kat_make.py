import json,sys
def P(k,x,s=.56,f=-1,a=(.4,.6),a2=None,aa=None,at=None,fr=None,**q):
    d=dict(kind=k,x=x,s=s,face=f,arm=list(a))
    if a2: d['arm2']=list(a2); d['arm_at']=aa
    if at is not None: d['at']=at
    if fr is not None: d['from']=fr
    d.update(q); return d
K=lambda x=.3,f=1,**q:P('kat',x,q.pop('s',.6),f,**q)
SW=dict(hold='sword',sword=.05); R='richtar'; M='muz'; Z='zena'; B='chlapec'
C1=[.5,.5,1.0,1.12]; CL=[.35,.5,1.05,1.35]; CR=[.65,.5,1.05,1.35]; CO=[.5,.5,1.25,1.02]
S=[]
def s(say,st,pp,cam=C1,red=None,big=None,sfx=None,hold=.12,tag=None):
    d=dict(say=say,set=st,cam=cam,puppets=pp,hold=hold)
    if red: d['red']=dict(kind=red[0],x=red[1],y=red[2],at=red[3] if len(red)>3 else 0)
    if big: d['big']=[dict(t=b[0],at=b[1],x=b[2] if len(b)>2 else .5,y=b[3] if len(b)>3 else .13) for b in big]
    if sfx: d['sfx']=[sfx]
    if tag: d['tag']=tag
    S.append(d)
s('Je polnoc. Na dvere ti búcha muž, ktorý ti ráno napľul pod nohy.','night',[P(M,.72,.56,-1,(.8,.9),(1.5,.7),'@búcha',at=.2,fr=1.1,beat=.3)],[.62,.5,1.1,1.35],sfx=['knock','@búcha'])
s('Neprišiel sa ospravedlniť. Chce, aby si sa ho dotkol.','room',[P(M,.62,.54,-1,(1.0,1.2),(1.7,.3),'@dotkol',lean=-.14),K(.3,a=(.4,.6),a2=(1.2,.2),aa='@dotkol')],CO,('candle',.47,.62),tag='turn')
s('A pritom ráno pred tebou celé mesto cúvalo.','town',[K(.35,**SW),P(Z,1.1,.48,1,(.9,1.0),at='@celé',fr=.62,dur=1.4),P(B,1.2,.34,1,(1.4,.2),at='@mesto',fr=.75,dur=1.4)])
s('Dnes je tvoj prvý deň v práci. Si mestský kat.','gate',[K(.4,s=.6,a=(.35,.5),a2=(1.1,.3),aa='@kat',**SW)],[.5,.5,1.0,1.35],big=[('KAT','@kat',.8,.25)])
s('Na konci ti ukážem dve čísla zo života skutočného kata. To druhé by si od kata nikdy nečakal.','desk',[K(.24,f=1,a=(.8,1.0),a2=(1.2,.4),aa='@druhé')],CL,('candle',.62,.5),big=[('1.','@dve',.42,.22),('2.','@druhé',.6,.22)],tag='turn')
s('Šesť hodín ráno. Mestská rada ti podpisuje zmluvu.','council',[K(.2,a=(.3,.4),fr=-.15)],CO,big=[('6:00','@šesť',.5,.13)])
s('Dostaneš dom. Dostaneš plat. A dostaneš meč.','town',[P(R,.68,.54,-1,(.5,.6),(1.25,.25),'@plat'),K(.32,a=(.4,.6),a2=(1.0,.5),aa='@meč',hold='sword',sword=.1)],C1,('purse',.52,.52,'@plat'))
s('Potom ti richtár podá pero. Nie ruku. Iba pero.','council',[K(.22,a=(.6,.6),a2=(1.3,.2),aa='@ruku'),P(R,.46,.5,-1,(.5,.6),(1.2,.3),'@podá')],CL,tag='turn')
s('Meč musíš nosiť aj po ulici. Nie na ochranu.','townnight',[K(.75,fr=.1,dur=2.4,**SW),P(R,.95,.48,-1,(.4,.5),(1.4,.2),'@ochranu')])
s('Ale preto, aby ťa každý spoznal už z diaľky. V Libáni to katovi v roku šestnásťstošestnásť nariadili výslovne.','town',[K(.3,**SW),P(Z,1.12,.46,1,(.9,1.0),at='@diaľky',fr=.66,dur=1.4),P(R,.8,.5,-1,(.4,.6),(1.5,.2),'@nariadili',at='@libáni',fr=1.2)],big=[('1616','@šestnásťstošestnásť',.55,.13)])
s('Tvoj nový dom je pekný. Stojí až za hradbami.','gate',[K(.62,fr=-.1,dur=2.2,a=(.4,.5)),P(R,-.2,.5,1,(.9,.9),at='@až',fr=.3,dur=1.6)],CR)
s('Osem hodín. Ideš na trh kúpiť chlieb.','town',[K(.4,fr=-.15,dur=1.8),P(Z,.82,.48,-1,(.9,.8)),P(M,.68,.5,-1,(.6,.8))],big=[('8:00','@osem',.15,.13)])
s('Pekár ti ho nepodá do ruky. Položí ho na dosku a ustúpi.','tavern',[K(.62,f=-1,a=(1.1,.3)),P(M,.16,.52,1,(1.3,.3),(.4,.5),'@ustúpi')],CO)
s('Žena vedľa teba si pritiahne dieťa. A jej muž ti napľuje pod nohy. Zapamätaj si ho.','town',[K(.26,a=(.4,.5)),P(M,.5,.52,-1,(.6,.8),(1.3,.1),'@napľuje',at='@muž',fr=.7,dur=.5,lean=-.08),P(Z,.78,.5,1,(.9,1.0),(1.2,.6),'@pritiahne'),P(B,.87,.34,1,at='@dieťa',fr=.62,dur=.7)])
s('Verili totiž, že hanba sa prenáša. Dotykom. Pohárom. Aj spoločným stolom.','tavern',[K(.24,a=(.9,1.1),a2=(1.4,.3),aa='@dotykom'),P(M,.7,.5,1,(1.5,.5),(.6,.9),'@pohárom'),P(R,.88,.5,-1,(1.4,.5))],tag='turn')
s('Zdá sa ti to prehnané? V Novom Meste nad Metují si jeden muž zahral s katom kolky.','square',[K(.42,s=.5,y=.655,a=(.4,.5),a2=(1.5,.2),aa='@kolky'),P(M,.6,.45,-1,(.5,.7),(1.4,.3),'@zahral',y=.655)],big=[('1746','@meste',.5,.1)])
s('Za jednu hru skončil na pár dní vo väzení.','night',[P(M,.72,.54,1,(1.2,.9),at=.1,fr=.4),P(R,.5,.54,1,(1.3,.2),at=.1,fr=.2)],CR,tag='turn')
s('Teraz si možno hovoríš: tak tú prácu nemal brať.','gate',[K(.5,s=.66,a=(.35,.5),a2=(.8,1.2),aa='@prácu')],CO,tag='objection')
s('Máš pravdu. Lenže drevorubač Heinrich Schmidt ju tiež nechcel.','town',[P(M,.4,.58,1,(.6,.8),(1.4,.4),'@nechcel')],CL)
s('Stál v dave a pozeral sa. Mesto nemalo vlastného kata.','square',[P(R,.55,.42,-1,(.4,.6),(1.2,.2),'@kata',y=.655)])
s('Vtom naňho knieža ukázalo prstom. Ty. Ty ich obesíš. Ak odmietneš, budeš visieť vedľa nich.','square',[P('cisar',.42,.48,1,(.6,.6),(1.55,.05),'@ukázalo',y=.655),P(M,.7,.42,-1,(.4,.5),(1.7,.6),'@odmietneš',y=.655)],[.5,.45,1.05,1.4],big=[('TY.','@ty',.56,.14)],tag='turn')
s('Jeden prst. A celá rodina prišla o česť.','town',[P(M,.3,.56,1,(.3,.3),lean=.1),P(Z,.5,.5,1,(.8,1.0),at='@celá',fr=.3),P(B,.64,.34,1,at='@rodina',fr=.4)])
s('Jeho syn Frantz sa už nemohol vyučiť poctivému remeslu. Zostal mu iba otcov meč.','room',[P(M,.3,.56,1,(.8,.5),(1.3,.2),'@meč',hold='sword',sword=-.8),P(B,.58,.36,-1,(.4,.4),(1.8,.3),'@meč')],[.45,.5,1.0,1.3],tag='turn')
s('Ty dnes stojíš na Frantzovom mieste. A blíži sa poludnie.','gate',[K(.5,s=.66,a=(.35,.5),a2=(.9,.3),aa='@blíži',**SW)],[.5,.5,1.4,1.0],big=[('12:00','@poludnie',.24,.13)])
s('Námestie je plné. Prišli všetci, čo sa ti ráno vyhýbali.','square',[K(.48,s=.48,y=.655,fr=.2,a=(.35,.5),**SW)],[.5,.55,1.0,1.2])
s('Na popravisku kľačí odsúdený. Trasú sa ti ruky. A celé námestie to vidí.','square',[K(.42,s=.48,y=.655,a=(.6,.5),a2=(1.0,.4),aa='@trasú',**SW),P(M,.62,.4,-1,(.9,1.4),y=.7,lean=.25)],[.5,.45,1.1,1.5])
s('Lebo dnes nesúdia iba jeho. Súdia aj teba.','square',[K(.48,s=.48,y=.655,a=(.35,.5),a2=(.9,.2),aa='@teba',**SW)],[.48,.42,1.2,1.7],tag='turn')
s('V Prahe kat v roku tisícpäťstodeväť zle zasiahol. Druhý to musel dokončiť. Dav ukameňoval oboch.','townnight',[K(.3,s=.54,lean=-.15,a=(1.5,.9)),P(M,.78,.52,-1,(.6,.6),(2.0,.3),'@dav',at='@dav',fr=1.15,beat=.3),P(R,.92,.52,-1,(.6,.6),(2.1,.3),'@ukameňoval',at='@dav',fr=1.3,beat=.3)],big=[('1509','@tisícpäťstodeväť',.55,.13)])
s('Aj plzenského kata v Kladruboch zabil dav. Predtým ešte sám musel vykopať hrob odsúdenému.','night',[K(.72,s=.54,f=-1,a=(.9,.4),a2=(1.3,.6),aa='@vykopať',beat=.2,lean=.1)],CR)
s('Máš teda jeden pokus. Meč v ruke a celé mesto za chrbtom. Čo urobíš? Zdvihneš ho, alebo utečieš?','square',[K(.48,s=.5,y=.655,a=(.6,.4),a2=(1.6,.2),aa='@zdvihneš',**SW),P(M,.64,.38,-1,(.9,1.4),y=.7,lean=.25)],[.48,.45,1.0,1.55],big=[('MEČ','@zdvihneš',.22,.2),('ÚTEK','@utečieš',.8,.13)],hold=.9,tag='choice')
s('Doma ťa čaká syn. Raz bude stáť presne tu.','room',[P(B,.5,.42,-1,(.4,.4),(1.6,.3),'@raz')],[.5,.55,1.0,1.4],('candle',.68,.55))
s('Zatajíš dych. Meč dopadne. A ty čakáš na prvý kameň. Nepriletí.','gate',[K(.5,s=.66,a=(1.8,.2),a2=(.4,.3),aa='@dopadne',hold='sword',sword=.1)],CO,hold=.7,tag='turn')
s('Prežil si. Lenže tvoj deň sa ešte neskončil.','town',[K(.3,a=(.4,.5)),P(R,.66,.54,-1,(.5,.6),(1.3,.2),'@neskončil',at=.2,fr=1.1)],big=[('15:00',0,.5,.18)])
s('Popoludní ťa čaká žumpa. Potom mršiny. Potom túlavé psy.','townnight',[K(.5,a=(.9,.5),a2=(1.3,.3),aa='@túlavé',lean=.12,fr=.2)],C1,('bone',.66,.66,'@mršiny'))
s('A výplata? Pražský kat Mydlář popravil dvadsaťsedem pánov za jediné dopoludnie. O deväť rokov stále čakal na doplatok.','council',[K(.2,a=(.4,.5),a2=(1.5,.2),aa='@čakal',**SW)],CL,('purse',.4,.42,'@doplatok'),big=[('27','@dvadsaťsedem',.4,.13),('+ 9 rokov','@deväť',.7,.13)],tag='turn')
s('V Libáni musel kat na Nový rok dať mestskej rade dar. Rukavice. Dotknúť sa ho nechceli. Rukavice si vzali.','council',[K(.2,a=(1.2,.2)),P(R,.46,.5,-1,(.5,.6),(1.3,.2),'@vzali',at='@dotknúť',fr=.7)],CL,('glove',.33,.46,'@rukavice'))
s('Sedem hodín večer. Vojdeš do krčmy a smiech stíchne.','tavern',[K(.2,fr=-.15,a=(.4,.5)),P(M,.7,.5,1,(1.5,.5),(.5,.8),'@stíchne'),P(R,.88,.5,-1,(1.4,.5),(.5,.8),'@stíchne')],big=[('19:00','@sedem',.45,.14)])
s('Máš tam vlastné miesto. Nikto iný si naň nesadne. V kostole je to rovnaké.','church',[K(.24,a=(.8,1.6),a2=(.4,.5),aa='@rovnaké'),P(Z,1.12,.46,1,(.9,1.0),at='@nikto',fr=.5,dur=1.5)])
s('Ľahneš si. A vtedy sa ozve to búchanie.','night',[P(M,.74,.56,-1,(.8,.9),(1.5,.7),'@búchanie',at='@vtedy',fr=1.1,beat=.3)],[.66,.5,1.0,1.4],sfx=['knock','@búchanie'],hold=.4,tag='turn')
s('Je to on. Muž, ktorý ti ráno napľul pod nohy. Drží sa za plece a zatína zuby.','room',[P(M,.64,.54,-1,(.6,1.4),(1.0,1.9),'@drží',at=.1,fr=1.1,lean=-.12),K(.28,a=(.4,.5),a2=(.8,.3),aa='@plece')],CR,('candle',.47,.62))
s('Obzrie sa, či ho nikto nevidí. A potom povie jediné slovo. Prosím.','room',[P(M,.62,.54,1,(.6,1.4),(.9,1.4),'@potom',lean=.05),K(.28,a=(.4,.5),a2=(.7,.3),aa='@prosím')],[.6,.45,1.1,1.6],('candle',.47,.62))
s('Prečo prišiel práve za tebou? Lebo kosti pozná najlepšie ten, kto ich láme.','room',[K(.32,s=.66,a=(.5,.6),a2=(1.3,.25),aa='@láme'),P(M,.66,.52,1,(.6,1.4),lean=.2)],CL,('bone',.5,.42,'@kosti'),tag='turn')
s('Kati naprávali kĺby, liečili zlomeniny a miešali masti.','room',[K(.32,a=(1.1,.3),a2=(1.3,.7),aa='@miešali',beat=.15),P(M,.62,.52,1,(.6,1.2),lean=.25)],C1,('candle',.47,.6))
s('Nebolo to nič výnimočné. V Chlumci sa felčiar sťažoval, že mu kat berie robotu. Susedia sa však zastali kata.','council',[P(M,.24,.54,1,(.6,.8),(1.5,.2),'@sťažoval'),K(.08,s=.52,at='@kata',fr=-.2)],CL,big=[('1684','@chlumci',.5,.13)])
s('Chytíš ho za plece. Trhneš. A bolesť povolí. Prvýkrát za celý deň ti niekto stisne ruku.','room',[K(.32,a=(.6,.4),a2=(1.35,.15),aa='@chytíš'),P(M,.6,.54,-1,(.6,1.4),(1.35,.15),'@stisne')],[.46,.45,1.05,1.6],('heart',.46,.36,'@stisne'),hold=.4)
s('Potom sa jeho ruka rýchlo stiahne. Obráti sa a zmizne v tme. Ani nepoďakuje.','townnight',[K(.34,a=(1.2,.2),a2=(.4,.4),aa='@zmizne'),P(M,1.15,.52,1,(.4,.5),at=.5,fr=.56,dur=2.2)],tag='turn')
s('A teraz tie dve čísla. Frantz Schmidt bol katom štyridsaťpäť rokov. A viedol si denník.','desk',[K(.24,f=1,a=(.8,1.0),a2=(1.25,.4),aa='@denník',beat=.05)],C1,('candle',.62,.5),big=[('45 rokov','@štyridsaťpäť',.55,.13)])
s('Prvé číslo. Popravil tristodeväťdesiatštyri ľudí.','square',[K(.48,s=.48,y=.655,a=(.35,.5),a2=(.9,.3),aa='@popravil',**SW)],[.48,.45,1.0,1.3],big=[('394','@tristodeväťdesiatštyri',.76,.13)],hold=.6)
s('Druhé číslo. Podľa vlastného odhadu liečil pätnásťtisíc.','room',[K(.3,a=(.6,.5),a2=(1.3,.2),aa='@liečil'),P(Z,.6,.48,-1,(1.2,.5),at='@odhadu',fr=1.1),P(M,.78,.5,-1,(1.1,.5),at='@liečil',fr=1.2)],C1,big=[('15 000','@pätnásťtisíc',.5,.13)],hold=.8,tag='payoff')
s('Na jedného, ktorého popravil, pripadá takmer štyridsať, ktorým sa snažil pomôcť. Mesto však videlo iba meč.','townnight',[K(.24,a=(.4,.5),a2=(.9,.3),aa='@videlo',**SW),P(Z,.6,.46,-1,(1.3,.4),at='@takmer',fr=1.1),P(M,.74,.5,-1,(1.3,.4),at='@štyridsať',fr=1.2),P(R,.9,.5,-1,(1.3,.4),at='@snažil',fr=1.3)],big=[('1 : 38','@štyridsať',.5,.18)],tag='turn')
s('Frantz sa s tým nezmieril. Ako asi sedemdesiatročný napísal list samotnému cisárovi.','desk',[K(.24,f=1,s=.58,a=(.9,1.0),a2=(1.25,.3),aa='@list',lean=.08)],CL,('letter',.55,.42,'@list'))
s('Nežiadal peniaze. Žiadal späť česť. Tú, o ktorú rodinu pripravil jeden prst.','throne',[K(.28,s=.52,a=(.6,.6),a2=(1.3,.2),aa='@česť',lean=.12),P('cisar',.76,.5,-1,(.4,.6),(1.4,.1),'@prst',y=.75)],C1,('letter',.45,.42))
s('A cisár povedal áno.','throne',[K(.28,s=.52,a=(.4,.5),a2=(1.9,.2),aa='@áno'),P('cisar',.76,.5,-1,(.5,.6),(1.3,.2),'@áno',y=.75)],[.6,.45,1.1,1.45],big=[('1624','@povedal',.4,.18)],hold=.5,tag='turn')
s('Muža, ktorý ti v noci búchal na dvere, som si vymyslel. Tých pätnásťtisíc nie.','night',[P(M,.72,.54,-1,(.8,.9),(1.5,.7),'@búchal',beat=.2),P(Z,.9,.48,-1,(.8,.8),at='@tých',fr=1.2)],[.65,.5,1.0,1.25],big=[('15 000','@pätnásťtisíc',.4,.18)])
s('Zajtra ho stretneš na trhu. Pred všetkými ti znova napľuje pod nohy. Povieš nahlas, kto ťa v noci prosil o pomoc? Alebo budeš mlčať?','town',[K(.32,a=(.4,.5),a2=(1.4,.2),aa='@povieš',**SW),P(M,.8,.52,1,(.8,.9),at=.2,fr=.52,dur=2.5),P(Z,.94,.46,1,(.9,1.0),at='@pred',fr=.7,dur=1.2)],[.45,.5,1.0,1.4],hold=1.4)
tags=[x.pop('tag',None) for x in S]; ix=lambda t:[i for i,g in enumerate(tags) if g==t]
S=[dict(x) for x in S]
it=dict(review=[{'who': 'fakty', 'hook': 8.5, 'twist': 8, 'tension': 8, 'truth': 9, 'weakest': 'scény 32-35: po poprave povinnosti namiesto hrozby'}, {'who': 'divák', 'hook': 8.3, 'twist': 7.5, 'tension': 7.2, 'truth': 7.5, 'weakest': 'scény 33-35'}, {'who': 'scenárista', 'hook': 8.6, 'twist': 8.0, 'tension': 8.0, 'truth': 8.2, 'weakest': 'suchá príhoda z Chlumca po emotívnom vrchole (presunutá)'}],slug='kat',kind='long',only='sk',date='2026-12-25',mood='tension',promise='Dve čísla zo života skutočného kata; druhé obráti celý príbeh.',
 better_than='Cudzie videá vymenúvajú kruté tresty; naše je jeden deň v tvojej koži a končí overeným číslom, ktoré kata obráti na liečiteľa.',
 title5=['Si kat. Cez deň ťa nenávidia, v noci ťa volajú','Prečo mesto v noci klopalo na katove dvere','394 popravených. To druhé číslo nečakáš','Tvoj prvý deň ako kat (a prvá noc)','Nikto mu nepodal ruku. Potom sa zotmelo'],
 turns=ix('turn'),choice=ix('choice')[0],payoff=ix('payoff')[0],objection=ix('objection')[0],shorts=['kat_prvy_den','kat_volba','kat_cislo'],
 sources=['https://news.vanderbilt.edu/2013/06/12/torturer-killer-honorable-life','https://en.wikipedia.org/wiki/Franz_Schmidt_(executioner)','https://www.executedtoday.com/tag/steinach/','https://www.history-of-emotions.mpg.de/texts/the-executioner-as-tabloid-author','https://www.novinky.cz/clanek/historie-kati-nejen-stinali-hlavy-dokonce-i-lecili-40341267'],
 thumb=dict(say='x',set='town',cam=[.5,.5,1.05,1.05],puppets=[K(.62,s=.72,f=-1,a=(.35,.5),**SW),P(Z,.93,.46,1,(.9,1.0))],words=['Nikto mu','nepodal','*ruku*']),
 post=dict(sk=dict(title='Si kat. Cez deň ťa nenávidia, v noci ťa volajú',description='Tvoj prvý deň ako mestský kat: meč, trh, námestie a zaklopanie o polnoci. Rámec príbehu je hypotetický (muž pri dverách je vymyslený), čísla a mestá sú skutočné. Frantz Schmidt popravil 394 ľudí a podľa vlastného odhadu mal okolo 15 000 pacientov.',question='Povedal by si nahlas, kto ťa v noci prosil o pomoc? Alebo by si mlčal?',hashtags='#história #stredovek #kat #príbeh')),scenes=S)
if __name__=='__main__':
    for x in S: x['say']=x['say'].replace('k tebu','k tebe')
    json.dump(it,open('kat.json','w'),ensure_ascii=False,indent=1)
    n=sum(len(x['say'].split()) for x in S); print(len(S),n)
