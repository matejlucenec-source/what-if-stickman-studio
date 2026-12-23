#!/usr/bin/env python3
"""Turn the writer's script (house_steps_long.md / _short.md + _meta.json) into episode JSONs for the 3D player:
    python3 build3d/episodes/make_house_steps.py      -> house_steps_long.json (16:9) + house_steps_short.json (9:16)
Every scene of the script = one beat (voice line + the script's on-screen label) and one shot. The shot is chosen from the scene's VISUAL
text: the step-by-step house (stage progress, cutaway, highlights) or a section close-up (layers assembling, the named layer lit, labels).
Scenes whose special demo does not exist yet (particles, ghost demos, thermal views...) fall back to the closest section/house shot;
they are listed in TODO at the end of the run. Beat times come from the script ('≈ t'); re-time after the first real voice-over."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda en, sk: {'en': en, 'sk': sk}


def table(md):
    rows = []
    for line in open(md, encoding='utf-8'):
        if line.startswith('| ') and not line.startswith('| #') and not line.startswith('|--') and not line.startswith('|---'):
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            if len(c) >= 7 and c[0].isdigit(): rows.append(dict(n=int(c[0]), t=float(c[1]), en=c[2], sk=c[3], vis=c[4], len_=c[5], lsk=c[6]))
    return rows


def chapters_from(md):
    ch = []
    for line in open(md, encoding='utf-8'):
        m = re.match(r'^### (.+?) / (.+?)\s+\(starts', line)
        if m: ch.append([re.sub(r'^(\d+\s+|Hook:\s*)', '', m.group(1).strip()), re.sub(r'^(\d+\s+|Úvod:\s*)', '', m.group(2).strip())])
    return ch


ALL = 'all'
def orbit(tg, az, el, d, fov=30): return dict(target=tg, az=az, el=el, dist=d, fov=fov)
CAM = {   # long (16:9) presets
    'wide': (orbit([0, 2.4, 0], 32, 22, 40), orbit([0, 2.4, 0], 42, 20, 36)),
    'site': (orbit([3.5, 0.5, 3], 28, 32, 20), orbit([3.5, 0.5, 3], 40, 28, 16)),
    'dig': (orbit([3, -0.3, 2], 30, 30, 20), orbit([2, -0.3, 2], 40, 28, 16)),
    'found': (orbit([2, 0.0, 3.5], 35, 25, 14), orbit([1, 0.0, 3.5], 45, 22, 11)),
    'walls': (orbit([0, 1.5, 0], 30, 28, 26), orbit([0, 1.5, 0], 45, 24, 22)),
    'top': (orbit([0, 3.0, 0], 25, 45, 26), orbit([0, 3.0, 0], 40, 40, 22)),
    'roof': (orbit([0, 4.5, 0], 30, 25, 30), orbit([0, 4.5, 0], 45, 22, 26)),
    'cut': (orbit([0.6, 2.4, 0], -62, 14, 26), orbit([0.6, 2.4, 0], -72, 12, 23)),
    'cutlow': (orbit([0.6, 0.0, 3.4], -80, 8, 9), orbit([0.6, 0.6, 3.4], -88, 6, 7.5)),
    'cutroof': (orbit([0.6, 5.0, 1.8], -75, 10, 10), orbit([0.6, 5.0, 1.8], -85, 8, 8.5)),
    'window': (orbit([2.1, 1.9, 4.3], 5, 8, 6), orbit([2.1, 1.9, 4.3], -10, 6, 5)),
    'etics': (orbit([4, 1.6, 4.3], 20, 10, 9), orbit([3, 1.6, 4.3], 35, 8, 7.5)),
}
SITE = dict(undig=1, site=1)
DONE_FOUND = dict(undig=0, site=1, strip=1, base=1, gravel=1, slab=1, membrane=1, xps=1, backfill=1)
SHELL = dict(DONE_FOUND, walls=1, ring=1, ceiling=1, props=1, upper=1, ring2=1)


def house(P, cam, anim=None, cut=None, hl=None, labels=None):
    s = dict(set='house', P=P, cam0=CAM[cam][0], cam1=CAM[cam][1])
    if anim: s['anim'] = anim
    if cut is not None: s['cut'] = cut
    if hl: s['hl'] = hl
    if labels: s['labels'] = labels
    return s


def sec(name, hl=None, labels=None, assemble=None):
    s = dict(set='sec_' + name, cam0='default', labelSide='r' if name in ('roof', 'floor', 'etics') else None)
    if hl: s['hl'] = [dict(id=hl, t0=0.3)]
    if labels: s['labels'] = labels
    if assemble is not None: s['assemble'] = assemble
    return s


def demo(name, mode=None, labels=None, marks=None, **kw):
    s = dict(set='demo_' + name, cam0='default', labelSide='r')
    if mode: s['mode'] = mode
    if labels: s['labels'] = labels
    if marks: s['marks'] = marks
    s.update(kw); return s


X = lambda x=0.12, y=0.2, at=2.0, **k: dict(type='x', x=x, y=y, at=at, **k)
OK = lambda x=0.12, y=0.2, at=2.0, **k: dict(type='check', x=x, y=y, at=at, **k)


def scene_map():
    """explicit shot for every scene of the long script (scene number -> shot); built after the review 2026-12-23"""
    A = lambda st, fr=0, to=1, t0=None, t1=None: [dict(stage=st, **{'from': fr, 'to': to}, **({'t0': t0} if t0 is not None else {}), **({'t1': t1} if t1 is not None else {}))]
    PF = dict(SHELL, truss=1, roof=1, windows=1)
    rev = []   # reverse time-lapse: the house un-builds stage by stage
    for k, st in enumerate(['etics', 'roof', 'truss', 'ring2', 'upper', 'ceiling', 'ring', 'walls', 'backfill', 'xps', 'membrane', 'slab', 'gravel', 'base', 'strip']):
        rev += A(st, 1, 0, t0=0.2 + k * 0.3, t1=0.5 + k * 0.3)
    rev += A('undig', 0, 1, t0=4.7, t1=4.9)
    return {
        1: demo('radon', 'blocked', ['membrane']), 2: house(ALL, 'cut', cut=0.6, hl=[dict(id='ring', t0=0.4)], labels=['ring']), 3: house(ALL, 'wide', cut=[0.6, 99]),
        4: house(dict(SHELL, truss=1, roof=1, windows=1, mep=1, plaster=1, floor=1, etics=1, propsOut=1), 'wide', anim=rev), 5: demo('corner', marks=[OK(0.3, 0.2, 0.8), X(0.7, 0.2, 1.2)]),
        6: demo('tools', 'station'), 7: house(SITE, 'site', anim=A('site')), 8: demo('radon', 'probe', ['probe']), 9: house(dict(SITE, exc=1), 'dig', anim=A('undig', 1, 0)),
        10: sec('foundation', 'frost', ['strip', 'frost']), 11: demo('frost', None, ['frost', 'shallow', 'deep'], marks=[X(0.3, 0.2, 3.2), OK(0.7, 0.2, 3.4)]),
        12: house(dict(undig=0, site=1), 'found', anim=A('strip')), 13: house(dict(undig=0, site=1, strip=1), 'found', anim=A('base')),
        14: house(dict(undig=0, site=1, strip=1, base=1, compactor=1), 'found', anim=A('gravel')), 15: house(dict(undig=0, site=1, strip=1, base=1, gravel=1), 'found', anim=A('slab')),
        16: house(dict(DONE_FOUND, membrane=0, xps=0, backfill=0), 'found', anim=A('membrane')), 17: sec('foundation', 'membrane', ['membrane']),
        18: demo('tools', 'torch'), 19: demo('radon', 'blocked', ['membrane', 'soil']), 20: demo('radon', 'leak', ['crack', 'pipe']),
        21: demo('radon', 'collar', ['pipe']), 22: demo('radon', 'suction', ['vent', 'gravel']), 23: demo('radon', 'blocked', card={'text': '300 Bq/m³', 'at': 0.4}),
        24: house(dict(DONE_FOUND, xps=0, backfill=0), 'found', anim=A('xps')), 25: sec('foundation', 'xps', ['xps']),
        26: demo('facade', 'thermal-plinth', ['plinth']), 27: sec('wall', 'blocks', ['blocks']), 28: sec('wall', 'blocks', ['blocks']),
        29: demo('tools', 'laser'), 30: demo('tools', 'roller'), 31: demo('tilt', None, ['first'], marks=[X(0.85, 0.2, 2.0, until=4.3), OK(0.85, 0.2, 4.6)]),
        32: demo('tools', 'foam'), 33: house(DONE_FOUND, 'walls', anim=A('walls')), 34: sec('wall', 'lintel', ['lintel']), 35: sec('wall', 'lintel', ['lintel']),
        36: house(dict(DONE_FOUND, walls=1), 'top', anim=A('ring', 0, 0.45)), 37: sec('wall', 'cage', ['cage', 'ring']),
        38: house(dict(DONE_FOUND, walls=1, ring=1), 'top', hl=[dict(id='ring', t0=0.5)]), 39: house(dict(DONE_FOUND, walls=1, ring=1), 'cut', cut=0.6, hl=[dict(id='ring', t0=0.3)], labels=['ring']),
        40: demo('facade', 'thermal-ring', ['ring']), 41: house(dict(DONE_FOUND, walls=1, ring=1, props=1), 'top', anim=A('ceiling', 0, 0.6)),
        42: house(dict(DONE_FOUND, walls=1, ring=1, props=1), 'top', anim=A('ceiling', 0.6, 1)),
        43: dict(house(dict(DONE_FOUND, walls=1, ring=1, ceiling=1, props=1), 'walls', anim=A('propsOut', 0, 1, t0=2.0, t1=2.6)), calendar={'days': 14, 'at': 0.2}),
        44: house(dict(DONE_FOUND, walls=1, ring=1, ceiling=1, props=1, propsOut=1), 'walls', anim=A('upper') + A('ring2', 0, 1)), 45: house(SHELL, 'top'),
        46: house(SHELL, 'roof', anim=A('truss')), 47: sec('roof', None, None), 48: sec('roof', 'vapour', ['plasterboard', 'vapour'], assemble=[0.12, 0.25]),
        49: sec('roof', 'rafters', ['woolUnder', 'rafters'], assemble=[0.25, 0.5]), 50: demo('vapour', 'room', ['plasterboard']), 51: demo('vapour', 'nofoil', ['wool'], marks=[X(0.12, 0.2, 2.5)]),
        52: demo('vapour', 'damage', ['plasterboard'], marks=[X(0.12, 0.2, 0.8)]), 53: demo('vapour', 'diffusion', ['vapour', 'diffusion'], marks=[OK(0.12, 0.2, 0.8)]),
        54: demo('vapour', 'airgap', ['gap']), 55: house(dict(SHELL, truss=1), 'roof', anim=A('roof')),
        56: house(PF, 'cut', cut=0.6, labels=['plasterboard', 'diffusion']), 57: house(dict(SHELL, truss=1, roof=1), 'window', anim=A('windows')),
        58: demo('facade', 'thermal-window', ['edge']), 59: demo('window', 'build', ['tapeIn', 'foam', 'tapeOut']), 60: demo('window', 'notape', ['foam'], marks=[X(0.12, 0.2, 2.0)]),
        61: demo('tools', 'chaser'), 62: demo('tools', 'chaser', marks=[OK(0.12, 0.2, 0.6)]), 63: house(dict(PF), 'cut', cut=0.6, anim=A('mep'), labels=['plaster']),
        64: house(dict(PF, mep=1), 'cut', cut=0.6, anim=A('plaster')), 65: sec('floor', None, None, assemble=[0.15, 0.3]), 66: sec('floor', 'insulation', ['insulation'], assemble=[0.3, 0.45]),
        67: house(dict(PF, mep=1, plaster=1), 'cut', cut=0.6, anim=A('floor', 0, 0.3), labels=['upperfloor']), 68: sec('floor', 'insulation', ['edge']), 69: sec('floor', 'screed', ['edge', 'screed']),
        70: demo('tools', 'tacker'), 71: sec('floor', 'screed', ['screed'], assemble=[0.72, 0.86]), 72: dict(sec('floor', 'ufh', ['ufh']), calendar={'days': 21, 'at': 0.2}),
        73: demo('tools', 'notched'), 74: house(PF, 'wide', anim=A('etics', 0, 0.5)), 75: sec('foundation', 'xps', ['xps']), 76: sec('etics', 'boards', ['boards']),
        77: sec('etics', 'adhesive', ['adhesive']), 78: dict(sec('etics', 'adhesive', ['adhesive']), card={'text': '≥ 30–40 %', 'at': 0.4}), 79: sec('etics', 'dowels', ['dowels']),
        80: demo('facade', 'leopard', ['dowel'], marks=[X(0.12, 0.2, 2.5)]), 81: sec('etics', 'basecoat', ['basecoat']), 82: sec('etics', 'basecoat', ['basecoat']),
        83: house(PF, 'etics', anim=A('etics', 0.6, 1)),
        84: house(ALL, 'cut', cut=0.6, labels=[dict(id=k, at=0.3 + 0.7 * j) for j, k in enumerate(['gravel', 'slab', 'membrane', 'xps', 'floor', 'blocks', 'ring', 'etics', 'roof'])]),
        85: house(ALL, 'wide', cut=[0.6, 99]), 86: house(ALL, 'cut', cut=0.6, labels=['xps', 'membrane', 'floor', 'ring', 'etics', 'roof']),
    }


def pick(r):
    """scene -> shot (first matching rule wins)"""
    v = (r['vis'] + ' ' + r['len_']).lower(); n = r['n']
    A = lambda st, fr=0, to=1: [dict(stage=st, **{'from': fr, 'to': to})]
    if 'lights up in order' in v:
        ids = ['gravel', 'slab', 'membrane', 'xps', 'floor', 'blocks', 'ring', 'etics', 'roof']
        return house(ALL, 'cut', cut=0.6, labels=[dict(id=k, at=0.3 + 0.7 * j) for j, k in enumerate(ids)])
    if n == 1: return house(ALL, 'cutlow', cut=0.6, labels=['membrane', 'xps'])
    if n == 2: return house(ALL, 'cut', cut=0.6, hl=[dict(id='ring', t0=0.4)], labels=['ring'])
    if n == 3: return house(ALL, 'wide', cut=[0.6, 99])
    if n == 4: return house(dict(ALL and {}, **SHELL, truss=1, roof=1, windows=1, etics=1), 'wide', anim=A('etics', 1, 0) + A('roof', 1, 0) + A('upper', 1, 0) + A('walls', 1, 0))
    if 'total station' in v or 'batter' in v or 'setting out' in v: return house(SITE, 'site', anim=A('site'))
    if 'probe' in v or 'flags' in v: return house(SITE, 'site')
    if 'excavator' in v or 'trench' in v and 'bucket' in v: return house(dict(SITE, exc=1), 'dig', anim=A('undig', 1, 0))
    if 'frost' in v or 'frost' in r['len_'].lower(): return sec('foundation', 'frost', ['strip', 'frost'])
    if 'foundation strips' in v or 'mixer truck' in v: return house(dict(undig=0, site=1, exc=0), 'found', anim=A('strip'))
    if 'shuttering' in v or 'formwork blocks' in v: return house(dict(undig=0, site=1, strip=1), 'found', anim=A('base'))
    if 'compactor' in v: return house(dict(undig=0, site=1, strip=1, base=1, compactor=1), 'found', anim=A('gravel'))
    if 'mesh' in v and 'slab' in v or 'screed bar' in v: return house(dict(undig=0, site=1, strip=1, base=1, gravel=1), 'found', anim=A('slab'))
    if 'bitumen' in v or 'continuous' in v or 'torch' in v: return house(dict(DONE_FOUND, membrane=0, xps=0, backfill=0), 'found', anim=A('membrane')) if 'roll' in v else sec('foundation', 'membrane', ['membrane'])
    if 'radon' in v or 'particles' in v and n < 30 or 'sealing' in v or 'vent' in v or 'bq' in v: return sec('foundation', 'membrane', ['membrane', 'gravel', 'slab'])
    if 'xps' in v or 'closed cells' in v: return house(dict(DONE_FOUND, xps=0, backfill=0), 'found', anim=A('xps')) if 'glued' in v else sec('foundation', 'xps', ['xps', 'backfill'])
    if 'cold bridge' in v or 'heat arrows leak' in v: return sec('foundation', 'xps', ['xps', 'floor'])
    if 'honeycomb' in v or 'thermal-style' in v and n < 40: return sec('wall', 'blocks', ['blocks'])
    if 'first course' in v or 'first row' in v or 'laser line' in v: return sec('wall', 'mortar', ['mortar', 'blocks'], assemble=[0.15, 0.5])
    if 'mortar roller' in v or '1 mm' in v or 'foam gun lays' in v or 'interlock' in v: return house(DONE_FOUND, 'walls', anim=A('walls'))
    if 'tilts' in v: return house(dict(DONE_FOUND, walls=1), 'walls')
    if 'lintel' in v: return sec('wall', 'lintel', ['lintel'])
    if 'u-shaped' in v or 'closed loop' in v: return house(dict(DONE_FOUND, walls=1), 'top', anim=A('ring', 0, 0.45))
    if 'stirrups' in v or 'reinforced concrete' in v: return sec('wall', 'cage', ['cage', 'ring'])
    if 'press pushes' in v or 'roof push' in v: return house(dict(DONE_FOUND, walls=1, ring=1), 'top', hl=[dict(id='ring', t0=0.3)])
    if 'thermal-camera' in v or 'insulation strip' in v: return sec('wall', 'ringstrip', ['ringstrip', 'ring'])
    if 'filigree' in v or 'precast panel' in v: return house(dict(DONE_FOUND, walls=1, ring=1, props=1), 'top', anim=A('ceiling', 0, 0.6))
    if 'topping' in v or 'pump hose pours' in v: return house(dict(DONE_FOUND, walls=1, ring=1, props=1), 'top', anim=A('ceiling', 0.6, 1))
    if 'calendar' in v and 'props' in v: return house(dict(DONE_FOUND, walls=1, ring=1, ceiling=1, props=1), 'walls', anim=A('propsOut', 0, 1))
    if 'upper floor walls' in v: return house(dict(DONE_FOUND, walls=1, ring=1, ceiling=1, props=1, propsOut=1), 'walls', anim=A('upper') + A('ring2', 0, 1))
    if 'subscribe' in v: return house(SHELL, 'top')
    if 'wall plate' in v or 'rafters are placed' in v: return house(SHELL, 'roof', anim=A('truss'))
    if 'roof cross-section' in v or 'layer counter' in v: return sec('roof', None, None, assemble=[0.0, 0.14])
    if 'plasterboard snaps' in v: return sec('roof', 'vapour', ['plasterboard', 'vapour'], assemble=[0, 0.25])
    if 'batts are pressed' in v: return sec('roof', 'rafters', ['woolUnder', 'rafters'], assemble=[0.25, 0.5])
    if 'attic' in v or 'without foil' in v or 'rafter darkens' in v: return sec('roof', 'vapour', ['vapour'])
    if 'breathable membrane' in v: return sec('roof', 'diffusion', ['diffusion'], assemble=[0.5, 0.63])
    if 'counter-battens' in v: return sec('roof', 'counter', ['counter'], assemble=[0.63, 0.75])
    if 'tiles hooked' in v or 'battens nailed' in v: return house(dict(SHELL, truss=1), 'roof', anim=A('roof'))
    if 'summary diagram' in v: return house(dict(SHELL, truss=1, roof=1, windows=1), 'cut', cut=0.6, labels=['plasterboard', 'diffusion'])
    if 'window' in v and ('bracket' in v or 'slides' in v or 'thermal' in v or 'joint' in v or 'tape' in v): return house(dict(SHELL, truss=1, roof=1), 'window', anim=A('windows'))
    if 'wall chaser' in v or 'grooves' in v or 'conduit' in v or 'pipes lying' in v: return house(dict(SHELL, truss=1, roof=1, windows=1), 'cut', cut=0.6, anim=A('mep'), labels=['plaster'])
    if 'plaster sprayed' in v: return house(dict(SHELL, truss=1, roof=1, windows=1, mep=1), 'cut', cut=0.6, anim=A('plaster'))
    if 'floor layers' in v or 'cutaway column' in v: return sec('floor', None, None, assemble=[0.15, 0.3])
    if 'insulation boards are laid' in v: return sec('floor', 'insulation', ['insulation'], assemble=[0.3, 0.45])
    if 'impact' in v or 'footsteps' in v: return house(dict(SHELL, truss=1, roof=1, windows=1, mep=1, plaster=1), 'cut', cut=0.6, anim=A('floor', 0, 0.3), labels=['upperfloor'])
    if 'edge strip' in v or 'floating' in v: return sec('floor', 'insulation', ['edge', 'screed'])
    if 'tacker' in v or 'underfloor' in v: return sec('floor', 'ufh', ['foil', 'ufh'], assemble=[0.45, 0.72])
    if 'screed' in v: return sec('floor', 'screed', ['screed'], assemble=[0.72, 0.86])
    if 'calendar flips 21' in v or 'thermostat' in v: return sec('floor', 'ufh', ['ufh'])
    if 'tiles pressed' in v or 'planks click' in v: return sec('floor', 'finish', ['slab', 'membrane', 'insulation', 'foil', 'ufh', 'screed', 'finish'], assemble=[0.86, 1])
    if 'scaffolding' in v and 'half' in v: return house(dict(SHELL, truss=1, roof=1, windows=1), 'wide', anim=A('etics', 0, 0.5))
    if 'plinth' in v or 'splash' in v: return sec('foundation', 'xps', ['xps'])
    if 'board held' in v or 'mineral wool board' in v: return sec('etics', 'boards', ['boards'])
    if 'adhesive frame' in v or 'glued area' in v: return sec('etics', 'adhesive', ['adhesive'])
    if 'dowel' in v or 'leopard' in v: return sec('etics', 'dowels', ['dowels'])
    if 'mesh' in v and 'trowel' in v or 'diagonal' in v or 'mesh patch' in v: return sec('etics', 'basecoat', ['basecoat'])
    if 'primer' in v or 'render' in v: return house(dict(SHELL, truss=1, roof=1, windows=1), 'etics', anim=A('etics', 0.6, 1))
    if 'lights up in order' in v: return house(ALL, 'cut', cut=0.6, labels=['gravel', 'slab', 'membrane', 'xps', 'floor', 'blocks', 'ring', 'etics', 'roof'])
    if 'cutaway closes' in v: return house(ALL, 'wide', cut=[0.6, 99])
    if 'frozen mid-explosion' in v or 'which layer' in v: return house(ALL, 'cut', cut=0.6, labels=['xps', 'membrane', 'floor', 'ring', 'etics', 'roof'])
    return None


def build_long():
    rows = table(os.path.join(HERE, 'house_steps_long.md')); meta = json.load(open(os.path.join(HERE, 'house_steps_meta.json'), encoding='utf-8'))
    chs = chapters_from(os.path.join(HERE, 'house_steps_long.md'))
    beats, shots, todo = [], [], []
    for i, r in enumerate(rows):
        t0 = r['t']; t1 = rows[i + 1]['t'] if i + 1 < len(rows) else r['t'] + 8.0
        b = dict(at=t0, text=D(r['en'], r['sk']))
        if r['len_'] not in ('–', '-', ''): b['label'] = D(r['len_'], r['lsk'])
        beats.append(b)
        sh = scene_map().get(r['n']) or pick(r)
        if sh is None: todo.append(r['n']); sh = house(ALL, 'wide')
        if sh['set'].startswith('sec_'): sh['camVar'] = i
        sh.update(t0=t0, t1=t1, scene=r['n']); shots.append(sh)
    # chapter starts: the first scene of each '###' block (scene numbers from the md)
    starts, cur = [], None
    for line in open(os.path.join(HERE, 'house_steps_long.md'), encoding='utf-8'):
        if line.startswith('### '): cur = 'new'
        elif cur == 'new' and line.startswith('| ') and line.split('|')[1].strip().isdigit(): starts.append(int(line.split('|')[1].strip())); cur = None
    cap = lambda x: x[:1].upper() + x[1:]
    chapters = [dict(beat=[r['n'] for r in rows].index(n), title=D(cap(chs[k][0]), cap(chs[k][1]))) for k, n in enumerate(starts) if k < len(chs)]
    sub = next((i for i, r in enumerate(rows) if 'subscribe' in r['vis'].lower()), len(rows) // 2)
    E_, S_ = meta['en'], meta['sk']
    ep = dict(slug='house_steps', format='long', fps=24, parts=20, video_seconds=round(rows[-1]['t'] + 12.0, 1), accent='#ffb347', mood='warm', tail=6.0,
              title=D(E_['title_long'], S_['title_long']), description=D(E_['description_long'], S_['description_long']),
              hashtags=D(' '.join(E_['youtube_hashtags_8']), ' '.join(S_['youtube_hashtags_8'])), thumb_text=D('BEHIND THE|PLASTER', 'ČO JE POD|OMIETKOU'),
              question=D(E_['comment_question_long'], S_['comment_question_long']), thumb_at=round(rows[-1]['t'] - 2, 1),
              chapters=chapters, subscribe=dict(beat=sub, offset=0.4), beats=beats, shots=shots,
              labelText={'membrane': D('WATERPROOFING · RADON', 'HYDROIZOLÁCIA · RADÓN'), 'xps': D('XPS', 'XPS'), 'ring': D('RING BEAM', 'VENIEC'),
                         'floor': D('FLOOR LAYERS', 'VRSTVY PODLAHY'), 'etics': D('FACADE INSULATION', 'ZATEPLENIE'), 'roof': D('ROOF LAYERS', 'VRSTVY STRECHY'),
                         'gravel': D('GRAVEL', 'ŠTRK'), 'slab': D('CONCRETE SLAB', 'ZÁKLADOVÁ DOSKA'), 'blocks': D('CLAY BLOCKS', 'TEHLY'),
                         'plaster': D('PLASTER', 'OMIETKA'), 'plasterboard': D('VAPOUR-TIGHT INSIDE', 'ZVNÚTRA TESNE'), 'diffusion': D('OPEN OUTSIDE', 'ZVONKA OTVORENE'),
                         'upperfloor': D('IMPACT-SOUND LAYER', 'KROČAJOVÁ IZOLÁCIA'), 'strip': D('FOUNDATION STRIP', 'ZÁKLADOVÝ PÁS')})
    json.dump(ep, open(os.path.join(HERE, 'house_steps_long.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'long: {len(beats)} beats, {ep["video_seconds"]} s, {len(chapters)} chapters, subscribe at scene {rows[sub]["n"]}; fallback shots for scenes {todo}')


def build_short():
    rows = table(os.path.join(HERE, 'house_steps_short.md')); meta = json.load(open(os.path.join(HERE, 'house_steps_meta.json'), encoding='utf-8'))
    o = lambda tg, az, el, d, fov=30: dict(target=tg, az=az, el=el, dist=d, fov=fov)
    sv = lambda name, hl, labels, asm=None: dict(set='sec_' + name, cam0='default', hl=[dict(id=hl, t0=0.2)], labels=labels, labelSide='r', **({'assemble': asm} if asm else {}))
    picks = {1: dict(set='house', P='all', cut=0.6, cam0=o([0.6, 2.6, 0], -55, 14, 34), cam1=o([0.6, 2.6, 0], -65, 12, 28), labels=['xps', 'floor', 'etics', 'ring', 'roof', 'window']),
             2: sv('foundation', 'xps', ['xps']), 3: sv('floor', 'insulation', ['insulation'], [0.2, 1]), 4: sv('etics', 'boards', ['adhesive', 'boards', 'dowels']),
             5: dict(set='demo_facade', mode='thermal-ring', cam0='default', labels=['ring'], labelSide='r'), 6: sv('roof', 'rafters', ['woolUnder', 'rafters']),
             7: dict(set='demo_window', mode='build', cam0='default', labels=['tapeIn', 'foam', 'tapeOut'], labelSide='r'),
             8: dict(set='demo_vapour', mode='nofoil', cam0='default', labels=['wool'], labelSide='r', marks=[dict(type='x', x=0.2, y=0.3, at=2.5)]),
             9: dict(set='house', P='all', cut=0.6, cam0=o([0.6, 2.6, 0], -70, 12, 26), cam1=o([0.6, 2.6, 0], -55, 14, 34))}
    beats, shots = [], []
    for i, r in enumerate(rows):
        t0 = r['t']; t1 = rows[i + 1]['t'] if i + 1 < len(rows) else r['t'] + 5.0
        b = dict(at=t0, text=D(r['en'], r['sk']))
        if r['len_'] not in ('–', '-', ''): b['tag'] = D(r['len_'], r['lsk'])
        beats.append(b); sh = dict(picks[r['n']]); sh.update(t0=t0, t1=t1, scene=r['n']); shots.append(sh)
    E_, S_ = meta['en'], meta['sk']
    ep = dict(slug='house_steps_short', format='short', fps=30, video_seconds=round(rows[-1]['t'] + 8.0, 1), mood='warm', thumb_at=1.0,
              title=D(E_['title_short'], S_['title_short']), description=D(E_['description_short'], S_['description_short']),
              hashtags=D(' '.join(E_['youtube_hashtags_8'][:5]), ' '.join(S_['youtube_hashtags_8'][:5])), thumb_text=D(E_['cover_text_short'], S_['cover_text_short']),
              question=D(E_['comment_question_short'], S_['comment_question_short']), hook=D(E_['cover_text_short'], S_['cover_text_short']),
              labelText={'xps': D('XPS', 'XPS'), 'floor': D('FLOOR', 'PODLAHA'), 'etics': D('FACADE', 'FASÁDA'), 'ring': D('RING BEAM', 'VENIEC'), 'roof': D('ROOF', 'STRECHA'), 'window': D('WINDOWS', 'OKNÁ')},
              beats=beats, shots=shots)
    json.dump(ep, open(os.path.join(HERE, 'house_steps_short.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'short: {len(beats)} beats, {ep["video_seconds"]} s')


if __name__ == '__main__':
    build_long(); build_short()
