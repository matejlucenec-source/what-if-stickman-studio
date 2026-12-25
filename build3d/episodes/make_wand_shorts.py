"""Three German 3D Shorts that follow from the long video 'Was steckt hinter deinen Wänden?' (house_steps_long).
python3 make_wand_shorts.py -> wand_radon.json, wand_leopard.json, wand_dachregen.json. Facts + sources are in the descriptions."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); LONG = 'So wird ein Haus wirklich gebaut'
HOUSE = lambda a, b, d0, d1: dict(set='house', P='all', cut=0.6, cam0=dict(target=[.6, 2.6, 0], az=a, el=14, dist=d0, fov=30), cam1=dict(target=[.6, 2.6, 0], az=b, el=12, dist=d1, fov=30))
def cam(p0, l0, p1, l1, f=42): return dict(cam0=dict(pos=p0, look=l0, fov=f), cam1=dict(pos=p1, look=l1, fov=f))
def ep(slug, title, thumb, hook, question, desc, src, tags, beats, thumb_at, labels=None):
    t, B, S = 0.0, [], []
    for i, (txt, tag, shot) in enumerate(beats):
        d = max(2.0, len(txt) / 15); B.append(dict(at=round(t, 2), text=dict(de=txt), **(dict(tag=dict(de=tag)) if tag else {})))
        S.append(dict(labelSide='r', **shot, t0=round(t, 2), t1=round(t + d, 2), scene=i + 1) if 'labelSide' not in shot else dict(shot, t0=round(t, 2), t1=round(t + d, 2), scene=i + 1)); t += d
    d = dict(slug=slug, format='short', fps=30, video_seconds=round(t + 1.5, 2), mood='tense', thumb_at=thumb_at, title=dict(de=title + ' #shorts'),
             description=dict(de=f"{desc}\n\nDer ganze Hausbau, Schicht für Schicht, in 3D: „{LONG}“ (langes Video auf diesem Kanal)\n\nQuellen:\n" + '\n'.join('- ' + s for s in src) + '\n\n#shorts #hausbau #technik'),
             hashtags=dict(de=tags), thumb_text=dict(de=thumb), question=dict(de=question), hook=dict(de=hook), labelText=labels or {}, beats=B, shots=S)
    json.dump(d, open(os.path.join(HERE, slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(slug, len(B), 'beats', sum(len(b['text']['de'].split()) for b in B), 'words')

R = lambda m, c, **k: dict(set='demo_radonroom', mode=m, **c, **k)
ep('wand_radon', 'Unter deinem Haus steigt radioaktives Gas auf', '*Radioaktiv* unter deinem Haus', 'RADIOAKTIVES GAS', 'Hast du bei dir zu Hause schon mal Radon gemessen?',
   'Radon kommt aus dem Boden, ist unsichtbar und geruchlos und gilt nach dem Rauchen als zweithäufigste Ursache für Lungenkrebs. So kommt es ins Haus, und so bleibt es draußen.',
   ['Deutsches Ärzteblatt / Bundesamt für Strahlenschutz, zweithäufigste Ursache: https://www.aerzteblatt.de/nachrichten/105493/Bundesamt-fuer-Strahlenschutz-warnt-vor-unterschaetzter-Gefahr-durch-Radon',
    'aponet.de, geschätzt 2.800 Todesfälle pro Jahr (2024): https://www.aponet.de/artikel/lungenkrebs-2800-todesfaelle-pro-jahr-durch-radon-31077'],
   '#radon #hausbau #keller #gesundwohnen #technik', [
   ('Durch diesen Riss strömt gerade radioaktives Gas in ein Wohnzimmer.', 'RADIOAKTIVES GAS', R('leak', cam([-.6, .55, 2.6], [-.6, .25, .6], [-.1, .75, 5.6], [0, .4, 0]), labels=[dict(id='crack', at=.3)])),
   ('Du siehst es nicht. Du riechst es nicht. Es heißt Radon.', 'RADON', R('leak', cam([.2, 1.0, 3.6], [0, .75, 0], [.15, .95, 2.9], [.05, .75, -.3]))),
   ('Es steigt aus dem Boden auf und findet jeden Riss und jeden Spalt an einem Rohr.', None, R('leak', cam([-.2, -.7, 3.6], [-.1, -.6, .8], [.8, .45, 2.5], [.6, .12, .8]), labels=[dict(id='pipe', at=2.4)])),
   ('Nach dem Rauchen ist es die zweithäufigste Ursache für Lungenkrebs.', 'NR. 2 NACH DEM RAUCHEN', dict(HOUSE(-70, -58, 30, 25), hl=[dict(id='slab', t0=.2)])),
   ('In Deutschland sind das geschätzt rund zweitausendachthundert Tote. Jedes Jahr.', '≈ 2.800 TOTE / JAHR', R('leak', cam([-.3, 1.3, 4.6], [-.1, .7, 0], [.1, .95, 2.9], [.1, .7, -.4]))),
   ('Und was hält es auf? Eine Schicht, nur ein paar Millimeter dick.', 'NUR EIN PAAR MILLIMETER', R('blocked', cam([0, .1, 4.4], [0, -.2, .8], [.1, .05, 2.5], [.05, -.1, .9]), labels=[dict(id='membrane', at=.8)])),
   ('Aber nur, wenn wirklich jedes Rohr eine dichte Manschette hat.', None, R('collar', cam([1.2, .6, 2.5], [.6, .02, .9], [.85, .4, 2.1], [.62, .02, .9]))),
   ('In alten Häusern saugen Rohre das Gas unter dem Boden ab.', None, R('suction', cam([.5, -.1, 3.4], [.5, -.3, .9], [.55, .8, 5.0], [.5, .5, .5]), labels=[dict(id='vent', at=1.2)])),
   ('Ob es bei dir reinkommt, zeigt nur eine Messung. Denn sehen wirst du es nie.', 'NUR MESSEN HILFT', R('leak', cam([-.1, .75, 5.6], [0, .4, 0], [-.6, .55, 2.6], [-.6, .25, .6]))),
   ], 1.6)

F = lambda m, c, **k: dict(set='demo_leofacade', mode=m, **c, **k)
C = lambda m, c, **k: dict(set='demo_leocut', mode=m, **c, **k)
ep('wand_leopard', 'Warum bekommt dieses Haus Leopardenflecken?', 'Haus mit *Leopardenflecken*', 'LEOPARDENHAUS', 'Hast du so ein Haus in deiner Straße?',
   'Helle Punkte in Reih und Glied auf einer gedämmten Fassade: Unter jedem sitzt ein Dübel. Der Putz darüber ist etwas wärmer, trocknet schneller, und rundherum wachsen Algen.',
   ['Baunetz Wissen, Typische Problemzonen von WDVS-Fassaden: https://www.baunetzwissen.de/daemmstoffe/fachwissen/schaeden-maengel/typische-problemzonen-von-wdvs-fassaden-3945875'],
   '#fassade #dämmung #hausbau #baufehler #technik', [
   ('Dieses Haus bekommt gerade Leopardenflecken. Und niemand hat sie gemalt.', 'LEOPARDENHAUS', F('hook', cam([.3, 2.4, 6.6], [0, 2.8, 0], [-.6, 2.5, 9.6], [0, 2.85, 0]))),
   ('Alle in einer Reihe. Alle gleich groß. Das ist kein Zufall.', None, F('done', cam([-.4, 2.4, 1.9], [-.2, 2.6, 0], [.5, 2.7, 2.4], [.3, 2.7, 0]))),
   ('Unter jedem Fleck steckt ein Dübel. Er hält die Dämmung an der Wand.', 'EIN DÜBEL', C('dowel', cam([1.6, .5, 3.6], [-.1, 0, .2], [.7, .25, 2.5], [-.05, .05, .3]), labels=[dict(id='dowels', at=.8)])),
   ('Aber er leitet auch Wärme nach draußen, mitten durch die Dämmung.', 'WÄRME ENTWEICHT', C('dowel', cam([-.5, .3, 2.0], [-.3, .05, .4], [.4, .25, 2.0], [.1, .05, .4]))),
   ('Genau da ist der Putz ein bisschen wärmer und trocknet schneller.', 'WARM = TROCKEN', F('heat', cam([.5, 2.5, 3.0], [.2, 2.7, 0], [0, 2.4, 6.6], [0, 2.7, 0]))),
   ('Rundherum bleibt es feucht. Und da wachsen Algen.', 'FEUCHT = ALGEN', F('grow', cam([.1, 2.6, 2.6], [0, 2.7, 0], [.3, 2.6, 3.6], [.1, 2.7, 0]))),
   ('Die Flecken sind also das Einzige, was noch sauber ist.', 'SAUBER IST DER FLECK', F('done', cam([.35, 2.85, 1.1], [.25, 2.93, 0], [.2, 2.7, 2.6], [.1, 2.8, 0]))),
   ('Und jetzt das Gemeine: Je dicker die Dämmung, desto deutlicher die Punkte.', 'DICKER = DEUTLICHER', C('thick', cam([.5, .25, 3.0], [-.05, 0, .2], [.8, .2, 3.0], [.05, 0, .2]), labels=[dict(id='boards', at=.4)])),
   ('Verhindern kann man das: Dübel tiefer versenken und mit Dämmstoff abdecken.', 'TIEFER SETZEN', C('sunk', cam([1.1, .3, 2.1], [.05, .05, .4], [.8, .25, 1.9], [0, .05, .4]))),
   ('Schau heute mal in deiner Straße. Einmal gesehen, siehst du sie überall.', None, F('done', cam([-.6, 2.5, 9.6], [0, 2.85, 0], [.3, 2.4, 6.6], [0, 2.8, 0]))),
   ], 3.6, dict(dowels=dict(de='DÜBEL'), boards=dict(de='DÄMMUNG')))

V = lambda m, c, **k: dict(set='demo_roofbath', mode=m, **c, **k)
ep('wand_dachregen', 'Es tropft im Dach, aber kein Ziegel ist kaputt', 'Es regnet *im* Dach', 'KEIN LOCH IM DACH', 'Lüftest du nach dem Duschen, oder lässt du es drauf ankommen?',
   'Das Wasser in diesem Dach kommt nicht vom Regen, sondern aus dem Zimmer darunter. Ein Schlitz von einem Millimeter in der Dampfbremse reicht. Zahlen für einen Normwintertag: rund 800 g pro Meter Fuge, rund 0,5 g pro Quadratmeter dichte Folie (sd-Wert 30 m).',
   ['pro clima, Grundlagen Bauphysik (Herstellerangabe): https://de.proclima.com/media-download/2/Bauphysik.pdf', 'Verbraucherzentrale RLP, Dachdämmung: https://www.verbraucherzentrale-rlp.de/node/64553'],
   '#dach #dachausbau #hausbau #schimmel #technik', [
   ('In diesem Dach steht Wasser. Aber kein einziger Ziegel ist kaputt.', 'KEIN LOCH IM DACH', V('drip', cam([.2, 1.2, 2.6], [0, 1.25, .4], [0, .75, 5.0], [0, .65, 0]))),
   ('Es kommt nicht vom Regen. Es kommt von dir.', 'ES KOMMT VON DIR', V('room', cam([-.5, .1, 3.4], [-.4, 0, 0], [-.1, .45, 3.8], [-.1, .4, 0]))),
   ('Duschen, kochen, atmen: Die warme Luft im Haus ist voller Wasserdampf.', None, V('room', cam([-.8, -.1, 2.4], [-.7, 0, -.2], [-.2, .8, 3.0], [-.1, .9, .2]))),
   ('Steigt er in die Dämmung, kühlt er ab und wird zu Tropfen. Bei Frost sogar zu Eis.', 'DAMPF · WASSER · EIS', V('soak', cam([.3, 1.3, 2.3], [.2, 1.45, .6], [-.3, 1.55, 1.9], [-.2, 1.55, .7]), labels=[dict(id='wool', at=.4)])),
   ('Dagegen gibt es nur eine dünne Folie. Sie hält den Dampf im Zimmer.', 'DIE DAMPFBREMSE', V('foil', cam([0, .8, 3.8], [0, .9, .3], [.35, 1.35, 2.0], [.3, 1.35, .7]), labels=[dict(id='vapour', at=.7)])),
   ('Und jetzt mach einen Schlitz rein. Nur einen Millimeter breit.', '1 MILLIMETER', V('slit', cam([.2, 1.2, 2.6], [.2, 1.3, .7], [.3, 1.4, 1.75], [.26, 1.5, .8]), labels=[dict(id='slit', at=.6)])),
   ('Durch einen Meter Schlitz kommen an einem Wintertag rund achthundert Gramm Wasser.', '≈ 800 g / TAG', V('slit', cam([.5, 1.5, 2.1], [.3, 1.55, .7], [.1, 1.1, 3.8], [.05, 1.15, .4]))),
   ('Durch einen Quadratmeter dichte Folie? Ein halbes Gramm.', '≈ 0,5 g / TAG', V('foil', cam([-.5, 1.0, 2.4], [-.3, 1.15, .7], [0, 1.2, 2.2], [0, 1.3, .7]))),
   ('Deshalb klebt man da oben jeden Stoß ab. Ein Schlitz genügt, und es passiert das:', None, V('mould', cam([.5, .5, 2.9], [.2, 1.2, .4], [.2, 1.2, 2.6], [0, 1.25, .4]))),
   ], 1.2, dict(wool=dict(de='DÄMMUNG'), vapour=dict(de='DAMPFBREMSE')))
