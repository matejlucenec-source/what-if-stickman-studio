"""3D Versteht: "Der Aufzug fällt nach oben" (long, German) + 3 Shorts. python3 make_lift.py -> lift_long.json, lift_oben.json, lift_springen.json, lift_seil.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); LONG = 'Dein Aufzug fällt nach oben. Und kein Seil ist gerissen'
SRC = ['TÜV-Verband, Aufzüge (mindestens drei Tragmittel, Fangvorrichtung): https://www.tuev-verband.de/anlagen/aufzuege',
       'TU Wien, Diplomarbeit Dolnik (zwölffache Seilsicherheit): https://repositum.tuwien.at/bitstream/20.500.12708/8382/2/Dolnik%20Stephan%20-%202014%20-%20Modernisierung%20von%20Aufzugsanlagen%20Prozessanalyse%20und...pdf',
       'KONE, Gefahren an Aufzügen (Gegengewicht, „Sturz nach oben“, EN 81-20): https://www.kone.de/Images/KONE_Live-Onlinetraining_Gefahren-an-Aufzuegen_Handout_tcm26-147475.pdf',
       'Wikipedia, Absturz nach oben (Gegengewicht = Kabine mit halber Nennlast): https://de.wikipedia.org/wiki/Absturz_nach_oben',
       'Global News, Chile 2014, 31 Stockwerke in 15 Sekunden: https://globalnews.ca/news/1383142/watch-out-of-control-elevator-climbs-31-floors-in-15-seconds-with-man-inside-smashes-into-roof',
       'Elevator World, 75 Years, 75 Floors (Empire State Building 1945): https://elevatorworld.com/article/75-years-75-floors/']
def cam(p0, l0, p1, l1, f=42): return dict(cam0=dict(pos=list(p0), look=list(l0), fov=f), cam1=dict(pos=list(p1), look=list(l1), fov=f))
def X(ref, y0, y1, dur, fl, c, N=10, **k): return dict(set='demo_lift', mode=f'x|{ref}|{y0}|{y1}|{dur}|{N}|{fl}', **c, **k)
def O(m, c, **k): return dict(set='demo_otis', mode=m, **c, **k)
lab = lambda i, at=.4, side='r': dict(id=i, at=at, side=side)
# cameras (origin = the car floor, the drive, the pit ...)
CAR = cam((-1.6, 1.7, 5.4), (-.2, 1.25, 0), (-.7, 1.4, 4.3), (-.25, 1.2, 0)); CARL = cam((1.5, 1.2, 4.6), (-.2, 1.2, 0), (.5, 1.5, 5.6), (-.1, 1.3, 0)); FACE = cam((-.9, 1.75, 2.9), (-.35, 1.5, 0), (-.5, 1.65, 2.3), (-.35, 1.5, .1))
WIDE = cam((-2.5, 3, 15), (0, 2.5, 0), (-1.2, 2.6, 12), (0, 2.2, 0)); TALL = cam((-6, 6, 25), (0, 0, 0), (-3, 2, 19), (0, 0, 0)); ROPE = cam((-1.5, 4.2, 3.2), (-.35, 3.2, 0), (-1.0, 3.7, 2.4), (-.3, 3.1, 0))
DRV = cam((-1.0, 1.5, 5.0), (.1, .7, 0), (-.3, 1.0, 4.0), (.2, .7, 0)); BRK = cam((1.6, 1.4, 3.0), (.3, .7, .2), (1.1, 1.0, 2.5), (.3, .7, .3)); GOV = cam((-2.6, 1.2, 2.5), (-1.7, .6, .2), (-2.0, .8, 1.7), (-1.75, .58, .2)); CLMP = cam((-1.3, .5, 2.4), (-.35, -.1, 0), (-.9, .1, 1.9), (-.35, -.15, 0))
WDG = cam((1.2, .5, 2.2), (.25, -.15, 0), (.95, .1, 1.45), (.35, -.2, .05)); UND = cam((-1.6, -.3, 3.8), (-.3, .2, 0), (-1.0, -.5, 3.2), (-.3, .1, 0)); CWT = cam((2.2, 1.6, 4.6), (.6, 1.1, 0), (1.6, 1.3, 3.6), (.7, 1.1, 0)); PIT = cam((-1.8, .9, 4.6), (-.1, -.1, 0), (-1.0, .4, 3.6), (-.2, -.3, 0))
OW = cam((-1.4, 2.6, 9.4), (0, 2.6, 0), (.3, 2.9, 7.0), (0, 2.8, 0)); OC = cam((1.0, 3.6, 5.2), (.1, 3.3, 0), (.8, 4.0, 4.4), (.1, 3.6, 0)); OS = cam((1.9, 4.3, 2.4), (.6, 4.0, 0), (1.6, 4.2, 1.7), (.8, 4.0, 0)); OH = cam((.8, 2.8, 5.0), (0, 3.0, 0), (.2, 2.6, 6.8), (0, 2.8, 0))

B = [  # (text, label, shot)
 ('Du steigst allein in einen Aufzug. Und dann reißt ein Seil.', None, X('c', 9, 9, 4, 'r1', CAR, labels=[lab('rope', 2.2)])),
 ('Dein Kopf sagt: Jetzt falle ich. Nach unten.', None, X('c', 9, 9, 4, 'r1', FACE)),
 ('Aber die Richtung, vor der dich niemand warnt, ist oben.', 'FALSCHE RICHTUNG', X('c', 3, 26, 3.4, 'gBu', CARL)),
 ('Es gab einen Mann, den sein Aufzug in fünfzehn Sekunden einunddreißig Stockwerke nach oben riss.', '31 STOCKWERKE · 15 s', X('c', 3, 88, 6.5, 'gB', WIDE, 34)),
 ('Und eine Frau, die fünfundsiebzig Stockwerke tief fiel. Was sie wohl gerettet hat, siehst du am Ende.', '75 STOCKWERKE', X('c', 230, 120, 7, 'goRk', WIDE, 80)),
 # 1
 ('Fangen wir mit deiner Angst an: dem Seil.', None, X('c', 6, 9, 3, '', ROPE, labels=[lab('rope', .5)])),
 ('Es ist nämlich fast nie nur eins. Meist sind es mindestens drei, hier sind es fünf.', '5 SEILE', X('c', 9, 9, 5, '', ROPE)),
 ('Zusammen könnten sie das Zwölffache von dem halten, was an ihnen hängt.', '12-FACHE SICHERHEIT', X('c', 9, 9, 5, 'f', CAR, labels=[lab('rope', .3)])),
 ('Machen wir den Test. Ein Seil reißt. Nichts passiert.', '4 VON 5', X('c', 9, 9, 5, 'fr1', ROPE)),
 ('Noch eins. Und noch eins. Die Kabine hängt weiter da.', '2 VON 5', X('c', 9, 9, 5, 'fr3', CAR)),
 ('Rechnerisch reicht am Ende sogar ein einziges.', '1 VON 5', X('c', 9, 9, 5, 'fr4', ROPE, labels=[lab('rope', .5)])),
 # 2
 ('Aber gut. Du hast heute richtig Pech. Alle fünf reißen.', '0 VON 5', X('c', 12, 9.6, 2.6, 'gR', cam((-1.5, 3.4, 5.4), (-.3, 2.1, 0), (-1.0, 2.2, 4.8), (-.3, 1.4, 0)))),
 ('Genau für diesen Fall stellte sich ein Mann in New York auf eine Plattform. Hoch über dem Publikum.', 'NEW YORK, 1854', O('stand', OW)),
 ('Er hieß Elisha Otis. Und er ließ das einzige Seil durchschlagen.', 'ELISHA OTIS', O('cut', OC)),
 ('Die Plattform sackte ein Stück ab. Und blieb stehen.', None, O('hold', OS, labels=[lab('spring', .4), lab('teeth', 1.2)])),
 ('Der Trick: Solange das Seil zieht, ist die Feder gebogen. Reißt es, schnellt sie auseinander und greift in die Zähne.', 'DER TRICK', O('cut', OS, labels=[lab('spring', .3)])),
 ('Nicht die Kraft des Seils rettet dich. Sondern dass es plötzlich fehlt.', None, O('hold', OH)),
 # 3
 ('Diese Idee fährt bis heute unter deinen Füßen mit.', None, X('c', 6, 12, 5, '', UND, labels=[lab('wedge', .8)])),
 ('Oben im Schacht dreht sich ein kleines Rad mit. Wird die Kabine zu schnell, treibt es zwei Gewichte nach außen.', 'DER BEGRENZER', X('t', 9, 9, 6.5, 'G', GOV, labels=[lab('fly', 1)])),
 ('Klack. Das Rad blockiert. Sein Seil zieht unten an zwei Keilen.', 'KLACK', X('c', 14, 11.5, 2.4, 'gRs', WDG, labels=[lab('wedge', .3)])),
 ('Und die beißen sich in die Schienen. Ganz ohne Strom.', 'OHNE STROM', X('c', 14, 10.5, 2.2, 'gRs', CAR)),
 ('Nach unten passt also ein ganzes System auf dich auf. Und nach oben?', None, X('c', 10.5, 10.5, 4, 'Rp', CARL)),
 # 4
 ('Jetzt eine Frage. Die Bremse versagt. In welcher Kabine wärst du lieber: in der vollen oder in der leeren?', 'VOLL ODER LEER?', X('t', 9, 9, 6, 'B', DRV, labels=[lab('brake', .8)])),
 ('Die meisten denken: leer. Weniger Gewicht, weniger Gefahr.', 'LEER?', X('c', 9, 9, 5, 'e', CAR)),
 ('Falsch. Schau, was auf der anderen Seite hängt.', None, X('w', 16, 16, 4, '', CWT, labels=[lab('cw', .8)])),
 ('Ein Gegengewicht. Es wiegt so viel wie die Kabine plus die halbe erlaubte Last.', 'KABINE + ½ LAST', X('w', 16, 11, 6, '', CWT, labels=[lab('cw', .2)])),
 ('So muss der Motor viel weniger heben. Es ist eine Waage.', 'EINE WAAGE', X('13.5', 9, 15, 5, '', WIDE, labels=[lab('car', .4, 'l'), lab('cw', .9)])),
 ('Bist du allein drin, ist die andere Seite schwerer. Viel schwerer.', None, X('12', 12, 12, 5, 'p', cam((-.8, 2.6, 9), (.1, 2.2, 0), (.6, 2.0, 7.4), (.1, 1.9, 0)), labels=[lab('cw', .5)])),
 ('Nur die Bremse hält die Waage fest. Lässt sie los, kippt sie.', 'NUR DIE BREMSE', X('t', 9, 14, 5, 'gBS', BRK, labels=[lab('brake', .3)])),
 ('Und du fällst. Nach oben.', 'NACH OBEN', X('c', 3, 24, 3.4, 'gB', FACE)),
 ('Fachleute nennen das wirklich so: Absturz nach oben. In der vollen Kabine ginge es nach unten. Und da greifen die Keile.', 'ABSTURZ NACH OBEN', X('c', 3, 27, 4.6, 'gBu', CARL)),
 # 5
 ('Chile, zweitausendvierzehn. Ein Mann steigt unten in einem Hochhaus ein. Die Tür ist noch offen, da fährt der Aufzug schon los.', 'CHILE, 2014', X('c', 0, 2.0, 7, 'gd', CAR, 34)),
 ('Er drückt verzweifelt auf die Knöpfe. Nichts reagiert.', None, X('c', 6, 30, 4, 'lp', FACE, 34)),
 ('Fünfzehn Sekunden später prallt die Kabine oben gegen das Schachtende. Der Mann überlebt, schwer verletzt.', '15 SEKUNDEN', X('t', 80, 99, 5.5, 'g', cam((-3, -1, 10), (0, -1.5, 0), (-2, -1.2, 8), (0, -1.2, 0)), 34)),
 ('Das Problem war nicht das Seil, vor dem sich alle fürchten. Es war die Richtung, an die keiner denkt.', None, X('c', 96, 96, 5, 'e', WIDE, 34)),
 ('Darum müssen neue Seilaufzüge in Europa heute auch nach oben bremsen können. Zum Beispiel mit Backen, die das Seil packen.', 'SEILBREMSE', X('t', 6, 13, 5, 'DA', CLMP, labels=[lab('clamp', .4)])),
 ('Ältere Anlagen wurden oft ohne diesen Schutz gebaut. Man kann ihn nachrüsten.', None, X('c', 6, 9, 4, 'D', CAR)),
 # 6
 ('Und jetzt die Frau vom Anfang. Betty Lou Oliver, zwanzig Jahre alt. New York, neunzehnhundertfünfundvierzig.', 'BETTY LOU OLIVER, 1945', X('c', 225, 225, 6, 'ok', FACE, 80)),
 ('Ein Flugzeug rast im Nebel in das Empire State Building. Es zerstört die Seile. Sogar das Seil für die Notbremse.', 'EMPIRE STATE BUILDING', X('c', 225, 225, 6, 'okr4', ROPE, 80)),
 ('Alles, was sie hätte halten können, war ausgefallen. Und sie fiel. Fünfundsiebzig Stockwerke.', '75 STOCKWERKE', X('c', 225, 40, 6, 'goRk', CARL, 80)),
 ('Sie hätte sterben müssen. Aber schau unter die Kabine.', None, X('c', 150, 60, 4, 'loRk', UND, 80, labels=[lab('comp', .6)])),
 ('Dort hingen noch mehr Seile, zum Ausgleich. Sie kamen zuerst unten an und türmten sich auf. Schlinge auf Schlinge.', 'DIE SEILE VON UNTEN', X('b', 30, 6, 6, 'loRkc', PIT, 80, labels=[lab('coil', 2.5)])),
 ('Unter ihr entstand eine Feder. Und die Luft im engen Schacht konnte kaum entweichen.', 'FEDER + LUFTPOLSTER', X('c', 7, 1.2, 5.5, 'DoRCa', UND, 80)),
 ('Sie überlebte. Schwer verletzt, aber sie lebte. Bis heute ist kein tieferer Sturz im Aufzug bekannt, den jemand überlebt hat.', 'WELTREKORD', X('b', -.55, -.55, 6, 'oRC', PIT, 80, labels=[lab('coil', .4)])),
 ('Warum, weiß man nicht ganz sicher. Die wahrscheinlichste Erklärung: Gerettet haben sie ausgerechnet Seile.', 'GERETTET VON SEILEN', X('b', -.55, -.55, 6, 'oRC', cam((-1.2, .3, 3.0), (-.3, -.4, 0), (-2.2, 1.5, 6.5), (0, .4, 0)), 80)),
 ('Und wenn du morgen einsteigst: Springen hilft dir nicht. Brauchst du auch nicht.', None, X('c', 9, 9, 5, 'j', CAR)),
 ('Denn auf dich passen fünf Seile, ein Rad, zwei Keile und eine Bremse auf. Frag dich nur kurz, was auf der anderen Seite hängt.', None, X('13.5', 9, 15, 6, '', TALL, labels=[lab('cw', 2)])),
]
CH = [(0, 'Die falsche Richtung'), (5, 'Fünf Seile'), (11, 'Der Mann auf der Plattform'), (17, 'Das Rad und die Keile'), (22, 'Voll oder leer?'), (31, 'Nach oben'), (37, 'Fünfundsiebzig Stockwerke')]
def write(slug, d): json.dump(d, open(os.path.join(HERE, slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(slug, len(d['beats']), 'beats', sum(len(b['text']['de'].split()) for b in d['beats']), 'words')
def build(beats, key):
    t, b, s = 0.0, [], []
    for i, (txt, tag, shot) in enumerate(beats):
        d = max(2.0, len(txt) / 15); b.append(dict(at=round(t, 2), text=dict(de=txt), **({key: dict(de=tag)} if tag else {}))); s.append(dict(shot, t0=round(t, 2), t1=round(t + d, 2), scene=i + 1)); t += d
    return b, s, t
b, s, t = build(B, 'label')
write('lift_long', dict(slug='lift_long', format='long', fps=30, parts=20, video_seconds=round(t + 6, 1), accent='#ffb347', mood='tension', tail=6.0, title=dict(de=LONG),
  description=dict(de='Ein Seil reißt, und du denkst, du fällst nach unten. Aber die Richtung, vor der dich niemand warnt, ist oben. Wir schneiden einen Aufzugsschacht in 3D auf: Seile, Fangvorrichtung, Gegengewicht, Bremse und der tiefste Sturz, den je ein Mensch im Aufzug überlebt hat.\n\nKapitel:\n0:00 Die falsche Richtung\n\nGut zu wissen: Die 3D-Szenen sind vereinfacht nachgebaut. Warum Betty Lou Oliver überlebte, ist nicht restlos geklärt; die aufgetürmten Ausgleichsseile und das Luftpolster gelten als wahrscheinlichste Erklärung. Im Ernstfall gilt: ruhig bleiben, Notruftaste drücken, nicht selbst aussteigen.\n\nQuellen:\n' + '\n'.join('- ' + x for x in SRC) + '\n\n#aufzug #technik #3d'),
  hashtags=dict(de='#aufzug #technik #physik #wissen #ingenieur #sicherheit #empirestatebuilding #3danimation'), thumb_text=dict(de='Er fällt|*nach oben*'), question=dict(de='Voll oder leer: In welcher Kabine wärst du lieber?'), thumb_at=round(s[30]['t0'] + 1.5, 1),
  chapters=[dict(beat=i, title=dict(de=x)) for i, x in CH], subscribe=dict(beat=26, offset=.4), sfx_at=[], beats=b, shots=s, labelText={}, thumb_file='lift_long_thumb.jpg', review=[dict(who='fakty', hook=8.5, twist=9, tension=8, truth=8.5, weakest='Mittelteil (Begrenzer, Keile) ist am trockensten')]))
def short(slug, title, thumb, hook, q, desc, tags, beats, tb):
    b, s, t = build(beats, 'tag'); write(slug, dict(slug=slug, format='short', fps=30, video_seconds=round(t + 1.5, 2), mood='tense', thumb_at=round(s[tb]['t0'] + 1.2, 1), title=dict(de=title + ' #shorts'), description=dict(de=desc + f'\n\nDer ganze Aufzug, aufgeschnitten in 3D: „{LONG}“ (langes Video auf diesem Kanal)\n\nQuellen:\n' + '\n'.join('- ' + x for x in SRC[:5]) + '\n\n#shorts #aufzug #technik'), hashtags=dict(de=tags), thumb_text=dict(de=thumb), question=dict(de=q), hook=dict(de=hook), labelText={}, thumb_file=slug + '_thumb.jpg', beats=b, shots=s))
sc = lambda z, y0=1.2, y1=1.2, x=-.6, z2=None: cam((x, y0 + .4, z), (-.1, y0, 0), (x * .5, y1 + .2, z2 or z * .8), (-.1, y1, 0))
short('lift_oben', 'Dieser Aufzug fällt nach oben', 'Er fällt *nach oben*', 'ER FÄLLT NACH OBEN', 'Voll oder leer: Wo würdest du einsteigen?', 'Bei einem Seilaufzug ist das Gegengewicht schwerer als eine fast leere Kabine. Versagt die Bremse, geht es nach oben.', '#aufzug #technik #physik #wissen #3d', [
 ('Dieser Aufzug stürzt gerade ab. Nach oben.', None, X('c', 3, 24, 3, 'gB', sc(6.2))),
 ('Kein Seil ist gerissen. Der Strom ist auch nicht weg.', None, X('c', 9, 9, 4, '', cam((-.8, 4.4, 5.2), (-.1, 3.2, 0), (-.6, 3.6, 4.2), (-.1, 2.8, 0)), labels=[lab('rope', .4)])),
 ('Nur die Bremse hat losgelassen.', 'DIE BREMSE', X('t', 9, 13, 4, 'gBS', cam((1.0, 1.3, 4.6), (.2, .6, 0), (.7, 1.0, 3.6), (.22, .65, .2)), labels=[lab('brake', .3)])),
 ('Denn neben dir hängt ein Gegengewicht. Und das ist schwerer als du mitsamt der Kabine.', 'DAS GEGENGEWICHT', X('12', 12, 12, 6, 'p', cam((.4, 2.4, 8.2), (.1, 2.0, 0), (.6, 2.0, 6.6), (.15, 1.8, 0)), labels=[lab('cw', .8)])),
 ('Es fällt nach unten. Also fliegst du nach oben.', 'WIE EINE WAAGE', X('13.5', 6, 19, 4, 'g', sc(12, 0, 0))),
 ('In Chile riss es einen Mann einunddreißig Stockwerke hoch. In fünfzehn Sekunden.', '31 STOCKWERKE · 15 s', X('c', 3, 85, 6, 'gB', sc(8.5), 34)),
 ('Eine halb volle Kabine wäre übrigens im Gleichgewicht. Eine volle sogar schwerer.', 'VOLL ODER LEER?', X('c', 9, 9, 5, 'f', sc(5.6))),
 ('Und das Teil, das dich davor schützt, siehst du fast nie.', None, X('t', 6, 13, 3.6, 'DA', cam((-1.3, .7, 3.6), (-.3, .2, 0), (-.9, .2, 2.7), (-.33, -.05, 0)), labels=[lab('clamp', .9)]))], 0)
short('lift_springen', 'Aufzug fällt: Springst du im letzten Moment?', 'Springst du? *JETZT?*', 'SPRINGST DU?', 'Springen oder hinlegen? Sei ehrlich.', 'Springen hilft im fallenden Aufzug nicht: Ein Sprung bringt etwa drei Meter pro Sekunde, der Fall ein Vielfaches davon. Rechnung: 30 Meter freier Fall ergeben rund 24 m/s, also etwa 87 km/h.', '#aufzug #physik #mythos #wissen #3d', [
 ('Dein Aufzug fällt. Springst du kurz vor dem Aufprall hoch?', None, X('c', 27, 6, 3.6, 'gR', sc(5.6))),
 ('Du hast eine Sekunde. Springen? Oder hinlegen?', 'SPRINGEN ODER LIEGEN?', X('c', 9, 9, 4, 'j', sc(4.4))),
 ('Rechnen wir. Zehn Stockwerke freier Fall, das sind am Ende fast neunzig Kilometer pro Stunde.', '≈ 87 km/h', X('c', 30, 3, 5.6, 'gR', sc(8.5))),
 ('Dein bester Sprung nimmt dir davon vielleicht zehn weg.', '− 10 km/h', X('c', 9, 9, 4, 'j', sc(4.6, 1.4, 1.4))),
 ('Du triffst also immer noch mit fast achtzig auf. Und den richtigen Moment siehst du nicht einmal.', '≈ 76 km/h', X('b', 12, .2, 5.6, 'gR', cam((-1.0, 2.2, 8), (-.1, 1.6, 0), (-.6, 1.2, 6.4), (-.1, .8, 0)))),
 ('Flach hinlegen verteilt den Stoß besser. Ein Rettungsplan ist auch das nicht.', 'FLACH HINLEGEN', X('c', 9, 9, 5, 'x', sc(4.4, 1.0, .9))),
 ('Zum Glück brauchst du keinen. Unter deinen Füßen sitzen zwei Keile, die schneller sind als du.', 'ZWEI KEILE', X('c', 14, 11.5, 3, 'gRs', cam((1.0, .5, 3.6), (0, -.1, 0), (.7, .15, 2.7), (.05, -.15, 0)), labels=[lab('wedge', .5)])),
 ('Nur in eine Richtung helfen sie meist nicht.', None, X('c', 3, 22, 3.2, 'gB', sc(6.4)))], 0)
short('lift_seil', 'Wie viele Seile halten dich im Aufzug?', 'Ein Seil *reicht*', '1 VON 5', 'Hättest du gewusst, dass es so viele sind?', 'Tragseile eines Aufzugs sind meist auf das Zwölffache der Last ausgelegt. Rechnerisch hält bei fünf Seilen schon eines die Kabine.', '#aufzug #technik #sicherheit #wissen #3d', [
 ('Vier von fünf Seilen sind gerissen. Und du hängst noch da.', None, X('c', 9, 9, 4.4, 'r4', cam((-.8, 4.2, 5.4), (-.1, 2.6, 0), (-.6, 3.6, 5.8), (-.1, 1.9, 0)))),
 ('Ein Aufzug hat fast nie nur ein Seil. Meistens sind es mindestens drei.', 'MINDESTENS 3', X('c', 9, 12, 5, '', cam((-1.2, 4.6, 3.6), (-.3, 3.2, 0), (-.8, 4.0, 2.9), (-.3, 3.1, 0)), labels=[lab('rope', .4)])),
 ('Und zusammen könnten sie das Zwölffache der Last tragen.', '12-FACHE LAST', X('c', 9, 9, 5, 'f', sc(5.4, 1.6, 1.5))),
 ('Deshalb hält dich bei fünf Seilen rechnerisch schon ein einziges.', '1 REICHT', X('c', 9, 9, 5, 'fr4', cam((-1.0, 4.4, 4.2), (-.2, 3.0, 0), (-.8, 3.8, 3.6), (-.25, 2.9, 0)))),
 ('Und wenn auch das letzte reißt? Dann merkt es ein kleines Rad.', 'DAS KLEINE RAD', X('t', 9, 9, 5, 'G', cam((-2.4, 1.1, 2.9), (-1.7, .45, .2), (-2.0, .8, 2.2), (-1.75, .5, .2)), labels=[lab('fly', .5)])),
 ('Es zieht zwei Keile gegen die Schienen. Und du stehst.', 'KLACK', X('c', 14, 11.6, 2.4, 'gRs', sc(5.2, .9, .8), labels=[lab('wedge', .3)])),
 ('Das Seil ist also nicht das, wovor du Angst haben solltest. Es ist das, was auf der anderen Seite hängt.', None, X('w', 16, 11, 6, '', cam((1.4, 1.6, 5.4), (.5, 1.2, 0), (1.1, 1.2, 4.2), (.6, 1.1, 0)), labels=[lab('cw', 2.5)]))], 0)
