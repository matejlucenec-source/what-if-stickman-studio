"""PANZERTAPE PAPA / OCINO S PÁSKOU, episode 1: 'Der Baum' / 'Stromček'.
Jens fixes EVERYTHING with duct tape, and we SEE him do it (insert shots of the hands, strips growing, RRRIP).
python3 ep01.py -> ep01.json"""
import json, os

# characters: name -> look (face photo cast/<name>.png, clothes colours), voices per language
CAST = {
 'jens':   dict(shirt=(0.45, 0.12, 0.10), pants=(0.16, 0.18, 0.24), size=1.0,  de='de-DE-KillianNeural', sk='sk-SK-LukasNeural', de_pitch='-6Hz', sk_pitch='-4Hz'),
 'sabine': dict(shirt=(0.72, 0.62, 0.45), pants=(0.22, 0.2, 0.2),  size=0.96, de='de-DE-KatjaNeural',   sk='sk-SK-ViktoriaNeural', de_pitch='-4Hz', sk_pitch='-6Hz'),
 'lea':    dict(shirt=(0.25, 0.27, 0.32), pants=(0.10, 0.12, 0.2), size=0.95, de='de-DE-AmalaNeural',   sk='sk-SK-ViktoriaNeural', de_pitch='+0Hz', sk_pitch='+14Hz'),
 'oma':    dict(shirt=(0.42, 0.18, 0.32), pants=(0.25, 0.2, 0.22), size=0.9,  de='de-AT-IngridNeural',  sk='sk-SK-ViktoriaNeural', de_pitch='-8Hz', sk_pitch='-14Hz', rate='-12%'),
}
NAMES = {'de': {'jens': 'Jens', 'sabine': 'Sabine', 'lea': 'Lea', 'oma': 'Oma'}, 'sk': {'jens': 'Jano', 'sabine': 'Zuzka', 'lea': 'Lenka', 'oma': 'babka'}}

def L(who, de, sk, pause=0.35): return dict(who=who, de=de, sk=sk, pause=pause)
C_WIDE = dict(loc=(0.2, -5.2, 1.55), at=(-0.3, 0.6, 1.1), lens=24)
def close(x, y, h=1.62, dx=0.0, lens=55): return dict(loc=(x + dx, y - 2.1, h), at=(x, y, h - 0.03), lens=lens)
def med(x, y, h=1.35, lens=38): return dict(loc=(x, y - 3.0, h + 0.1), at=(x, y, h), lens=lens)

TREE_BASE = (-1.55, 1.45)
WALL_PT = lambda x, z: (x, 1.97, z)          # a point on the back wall (y = 2)
# tape strips: [start point, end point, width]; every strip appears (grows) in the shot that lists it and stays for the rest
S3_TAPE = [[(-1.55, 1.05, 1.0), WALL_PT(-2.7, 1.2), 0.07], [(-1.5, 1.05, 1.0), WALL_PT(-0.4, 1.3), 0.07], [(-1.55, 1.2, 1.5), (-1.55, 1.7, 2.98), 0.07]]
S6_TAPE = [[(-2.3, 1.3, 1.7), WALL_PT(-2.6, 2.4), 0.06], [(-0.8, 1.3, 1.4), WALL_PT(-0.4, 2.2), 0.06], [(-1.55, 1.4, 1.95), (-1.55, 1.7, 2.9), 0.06],
           [(-2.0, 1.2, 1.0), (-2.9, 1.0, 0.0), 0.06], [(-1.1, 1.2, 1.0), (-0.3, 1.0, 0.0), 0.06], [WALL_PT(-2.9, 2.6), WALL_PT(-0.2, 2.6), 0.06]]
S7_TAPE = [[(-1.95, 1.18, 0.78), (-1.8, 1.12, 0.62), 0.05], [(-1.18, 1.12, 0.66), (-1.3, 1.08, 0.5), 0.05], [(-1.65, 1.02, 1.12), (-1.5, 1.0, 0.98), 0.05], [(-1.3, 1.2, 1.3), (-1.42, 1.12, 1.15), 0.05]]
S8_TAPE = [[(1.0, 1.95, 1.4), (2.2, 1.95, 2.3), 0.07], [(1.0, 1.95, 2.3), (2.2, 1.95, 1.4), 0.07],             # X on the window
           [(2.7, 1.55, 2.98), (2.7, 1.55, 1.95), 0.05], [(2.55, 1.5, 2.98), (2.85, 1.45, 1.95), 0.05]]          # the lamp taped to the ceiling

SHOTS = [
 dict(id='s1', cam=C_WIDE, tree='falls', chars={'jens': dict(pos=(0.3, 0.2), rot=0, act='Idle_Loop'), 'sabine': dict(pos=(1.3, 0.7), rot=-20, act='Idle_Loop'),
      'lea': dict(pos=(-0.5, -0.8), rot=15, act='Sitting_Idle_Loop', sit=True)}, lead=0.15, sfx=[[0.05, 'crash']],
      lines=[L('sabine', 'Jens. Der Baum.', 'Jano. Stromček.', 0.5)]),
 dict(id='s2', cam=close(0.3, 0.2, 1.62, -0.25), tree='down', chars={'jens': dict(pos=(0.3, 0.2), rot=0, act='Idle_Talking_Loop', tape_hand=True)},
      sfx=[[0.75, 'rip']], lines=[L('jens', 'Kein Problem.', 'Žiadny problém.', 0.7)]),
 dict(id='s3', insert=True, cam=dict(loc=(-0.75, -1.1, 1.45), at=(-1.45, 1.4, 1.35), lens=30), tree='up', min=3.4,
      chars={'jens': dict(pos=(-0.85, 0.95), rot=-55, act='Interact', tape_hand=True)}, tape=S3_TAPE, sfx=[[0.1, 'rip'], [0.42, 'rip'], [0.72, 'rip']], lines=[]),
 dict(id='s4', cam=med(-0.5, -0.6, 1.2), tree='up', chars={'lea': dict(pos=(-0.5, -0.6), rot=0, act='Sitting_Talking_Loop', sit=True, phone=True)},
      lines=[L('lea', 'Papa. Das ist eine Wand.', 'Oci. To je stena.')]),
 dict(id='s5', cam=close(-0.6, 0.6, 1.62, 0.2), tree='up', chars={'jens': dict(pos=(-0.6, 0.6), rot=-10, act='Idle_Talking_Loop', tape_hand=True)},
      lines=[L('jens', 'Jetzt ist es ein Ständer.', 'Teraz je to stojan.', 0.8)]),
 dict(id='s6', cam=C_WIDE, tree='up', min=3.6, chars={'jens': dict(pos=(-1.2, 0.6), rot=160, act='Interact', tape_hand=True), 'sabine': dict(pos=(1.3, 0.7), rot=-20, act='Idle_Talking_Loop')},
      tape=S6_TAPE, sfx=[[0.05, 'rip'], [0.22, 'rip'], [0.4, 'rip'], [0.58, 'rip'], [0.76, 'rip']], lines=[L('sabine', 'Und die Kugeln?', 'A gule?', 0.4)]),
 dict(id='s7', insert=True, cam=dict(loc=(-1.0, -0.35, 1.3), at=(-1.5, 1.4, 1.15), lens=36), tree='up', min=2.6, baubles=True,
      chars={'jens': dict(pos=(-0.85, 0.95), rot=-55, act='Interact', tape_hand=True)}, tape=S7_TAPE, sfx=[[0.12, 'rip'], [0.45, 'rip'], [0.75, 'rip']], lines=[]),
 dict(id='s8', cam=dict(loc=(0.6, -4.6, 1.4), at=(0.0, 0.8, 1.3), lens=22), tree='up', baubles=True, min=3.0,
      chars={'jens': dict(pos=(0.0, 0.1), rot=0, act='Idle_Talking_Loop', tape_hand=True), 'sabine': dict(pos=(1.3, 0.7), rot=-25, act='Idle_Loop'),
             'lea': dict(pos=(-0.5, -0.8), rot=15, act='Sitting_Idle_Loop', sit=True, phone=True)},
      tape=S8_TAPE, sfx=[[0.02, 'rip'], [0.1, 'rip']], lines=[L('jens', 'Hält bombenfest.', 'Drží ako pribité.', 0.9)]),
 dict(id='s9', cam=dict(loc=(1.2, -1.6, 1.5), at=(2.6, 0.9, 1.3), lens=30), tree='up', baubles=True, door=True,
      chars={'oma': dict(pos=[[0, (3.4, 0.9)], [0.45, (2.3, 0.6)]], rot=-110, act=[[0, 'Walk_Loop'], [0.45, 'Idle_Talking_Loop']])},
      lead=0.9, sfx=[[0.02, 'doorbell']], lines=[L('oma', 'Frohe Weihnachten! Wo ist mein Geschenk?', 'Veselé Vianoce! Kde mám darček?', 0.4)]),
 dict(id='s10', cam=close(0.0, 0.1, 1.5, 0.15, 45), tree='up', baubles=True, chars={'jens': dict(pos=(0.0, 0.1), rot=0, act='Idle_Loop', ball=True)},
      lines=[L('jens', 'Hab ich schön eingepackt.', 'Pekne som ho zabalil.', 0.5)]),
 dict(id='s11', cam=close(2.3, 0.6, 1.5, -0.2), tree='up', baubles=True, chars={'oma': dict(pos=(2.3, 0.6), rot=-30, act='Idle_Talking_Loop')},
      lines=[L('oma', 'Und was ist drin?', 'A čo je vnútri?', 0.3)]),
 dict(id='s12', cam=close(0.0, 0.1, 1.5, 0.15, 60), tree='up', baubles=True, chars={'jens': dict(pos=(0.0, 0.1), rot=0, act='Idle_Loop', ball=True)},
      lead=1.4, lines=[L('jens', 'Gute Frage.', 'Dobrá otázka.', 0.6)]),
 dict(id='s13', cam=med(-0.5, -0.6, 1.2, 45), tree='up', baubles=True, chars={'lea': dict(pos=(-0.5, -0.6), rot=0, act='Sitting_Talking_Loop', sit=True, phone=True)},
      lines=[L('lea', 'Letztes Jahr war die Fernbedienung drin. Wir suchen sie heute noch.', 'Minulý rok tam bol ovládač. Doteraz ho hľadáme.', 0.6)]),
 dict(id='s14', cam=C_WIDE, tree='wallfalls', baubles=True, min=3.4, lead=0.3,
      chars={'jens': dict(pos=(0.0, 0.1), rot=0, act='Idle_Loop', ball=True), 'sabine': dict(pos=(1.3, 0.7), rot=-25, act='Idle_Loop'),
             'oma': dict(pos=(2.3, 0.6), rot=-40, act='Idle_Loop'), 'lea': dict(pos=(-0.5, -0.8), rot=15, act='Sitting_Idle_Loop', sit=True, phone=True)},
      sfx=[[0.15, 'creak'], [0.55, 'crash']], lines=[]),
 dict(id='s15', cam=close(0.0, 0.1, 1.5, 0.15, 50), tree='gone', baubles=True, outside=True, min=2.2,
      chars={'jens': dict(pos=(0.0, 0.1), rot=0, act='Idle_Talking_Loop', tape_hand=True)}, lead=1.0,
      sfx=[[0.85, 'rip']], lines=[L('jens', 'Kein Problem.', 'Žiadny problém.', 0.9)]),
]

EP = dict(slug='panzertape_01', cast=CAST, names=NAMES, shots=SHOTS,
  series={'de': 'PANZERTAPE PAPA', 'sk': 'OCINO S PÁSKOU'},
  title={'de': 'Papa repariert den Weihnachtsbaum. Mit Panzertape.', 'sk': 'Ocino opravil vianočný stromček. Páskou.'},
  caption={'de': 'Papa hat für alles eine Lösung. Leider ist es immer dieselbe 🎄🩶\nWas würde dein Papa mit Panzertape reparieren? 👇\n\n#panzertape #weihnachten #papa #familie #comedy',
           'sk': 'Ocino má riešenie na všetko. Žiaľ, vždy to isté 🎄🩶\nČo by tvoj ocino opravil páskou? 👇\n\n#vianoce #ocino #rodina #humor #slovensko'},
  tags={'de': 'panzertape, papa, weihnachten, weihnachtsbaum, familie, comedy, lustig, sketch, ki, deutsch',
        'sk': 'páska, ocino, vianoce, stromček, rodina, humor, scénka, vtipné, slovensko, AI'})
json.dump(EP, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep01.json'), 'w'), ensure_ascii=False, indent=1)
print('shots', len(SHOTS), 'lines', sum(len(s['lines']) for s in SHOTS))
