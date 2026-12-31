"""They Sealed the Door, plane episode v2 (realistic): renders the frames of a timed episode with Blender Cycles.
python3 -I sealed/blender/render_plane.py <episode.json> <framesdir> <k0> <k1>     frames k0..k1-1 at ep['fps'] (resumes)
env RES (default 720x1280), SAMP (default 12). The scene is built once; every frame only moves the camera, poses and lights.
Who faints when comes from the simulation (ep['sim']['down'], minutes), never from here. Passengers: Microsoft Rocketbox (MIT)."""
import bpy, math, random, sys, os, json, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from rbpose import load_rb, R
EPF, OUTD, K0, K1 = sys.argv[-4], sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1]); EP = json.load(open(EPF)); FPS = EP['fps']
W, H = [int(v) for v in os.environ.get('RES', '720x1280').split('x')]; SAMP = int(os.environ.get('SAMP', 12)); os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(4)
cl = lambda x: max(0., min(1., x)); ease = lambda x: (lambda u: u * u * (3 - 2 * u))(cl(x)); lerp = lambda a, b, u: a + (b - a) * u
def mat(name, col, rough=.6, metal=0, emit=None, es=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def cube(size, loc, m, bev=.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 3; md.limit_method = 'NONE'
    o.data.materials.append(m); return o
# ---------------------------------------------------------------- cabin
LEN, RAD, CY = 34, 1.95, .75
plastic = mat('plastic', (.82, .81, .78), .5); fabric = mat('fabric', (.06, .1, .22), .95); carpet = mat('carpet', (.1, .11, .17), 1); cover = mat('cover', (.78, .8, .84), .8); dark = mat('dark', (.04, .04, .05), .4)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=RAD, depth=LEN, location=(0, 0, CY), rotation=(math.radians(90), 0, 0)); cab = bpy.context.object; cab.data.materials.append(plastic)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
cube((3.7, LEN, .1), (0, 0, -.05), carpet, 0)
for s in (-1, 1): cube((.58, LEN, .44), (s * 1.02, 0, 1.97), plastic, .05); cube((.02, LEN, .02), (s * .73, 0, 1.76), dark, 0)
cube((1.5, LEN, .05), (0, 0, 2.2), plastic, 0); cube((3.9, .1, 3), (0, LEN / 2 - .05, 1.2), plastic, 0)
lamp = mat('lamp', (1, 1, 1), .5, emit=(1, .8, .6), es=1.0); LAMPB = lamp.node_tree.nodes['Principled BSDF']
for s in (-1, 1): cube((.05, LEN - 1, .03), (s * .72, 0, 2.15), lamp, 0)
parts = [cube((.46, .48, .12), (0, 0, .44), fabric, .04), cube((.46, .1, .7), (0, .27, .84), fabric, .04, (math.radians(-10), 0, 0)), cube((.34, .12, .2), (0, .32, 1.16), cover, .05, (math.radians(-10), 0, 0)),
         cube((.05, .44, .05), (.25, 0, .62), dark, .01), cube((.04, .04, .4), (0, -.15, .2), dark, .01)]
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); seat = bpy.context.object; seat.location = (0, 0, -50)
SX = [-1.42, -.96, -.5, .5, .96, 1.42]; ROWS = [-13.6 + r * .8 for r in range(34)]; SEATS = [(x, y) for y in ROWS for x in SX]
for x, y in SEATS: o = seat.copy(); sc.collection.objects.link(o); o.location = (x, y, 0)
# front wall with the door (left, x < 0): a bright jet bridge behind a sliding door leaf
fw = cube((3.9, .1, 3), (0, -LEN / 2 + .05, 1.2), plastic, 0)
bridgeM = mat('bridge', (1, 1, 1), .5, emit=(1, .95, .85), es=0); BRB = bridgeM.node_tree.nodes['Principled BSDF']
bpy.ops.mesh.primitive_plane_add(size=1, location=(-.95, -LEN / 2 + .12, 1.0), rotation=(math.radians(90), 0, 0)); br = bpy.context.object; br.scale = (.9, 1.9, 1); br.data.materials.append(bridgeM)
door = cube((.92, .06, 1.92), (-.95, -LEN / 2 + .16, 1.0), mat('door', (.8, .8, .78), .45), .02)
bpy.ops.object.light_add(type='AREA', location=(-.95, -LEN / 2 + .2, 1.2)); DL = bpy.context.object; DL.data.energy = 0; DL.data.size = .9; DL.data.color = (1, .95, .88); DL.rotation_euler = (math.radians(-90), 0, 0)
# windows: the sun is on the left (x < 0); every left window has its own beam (a spot) and its own shade state
coolwin = mat('coolwin', (1, 1, 1), .1, emit=(.65, .8, 1), es=8); WIN = []
for ri, y in enumerate(ROWS):
    for s in (-1, 1):
        xw = s * (math.sqrt(RAD * RAD - (1.3 - CY) ** 2) - .03)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(xw, y - .1, 1.3), rotation=(0, math.radians(90), 0)); w = bpy.context.object; w.scale = (.34, .24, 1)
        if s > 0: w.data.materials.append(coolwin); continue
        m = mat(f'sun{ri}', (1, 1, 1), .1, emit=(1, .86, .65), es=60); w.data.materials.append(m)
        bpy.ops.object.light_add(type='SPOT', location=(xw + .1, y - .1, 1.32)); L = bpy.context.object; L.data.energy = 2500; L.data.color = (1, .78, .5); L.data.spot_size = math.radians(22); L.data.spot_blend = .25; L.data.shadow_soft_size = .02
        L.rotation_euler = Vector((1.0, -.12, -.62)).to_track_quat('-Z', 'Y').to_euler(); WIN.append((ri, m.node_tree.nodes['Principled BSDF'], L, w))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.1)); vol = bpy.context.object; vol.scale = (3.8, LEN, 2.4); vm = bpy.data.materials.new('haze'); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
HAZE = nt.nodes.new('ShaderNodeVolumeScatter'); HAZE.inputs['Anisotropy'].default_value = .6; nt.links.new(HAZE.outputs[0], nt.nodes['Material Output'].inputs['Volume']); vol.data.materials.append(vm)
# the air vent above YOU (a little ribbon flutters while the AC runs)
HERO = (SX[3], ROWS[14])
gasp = cube((.08, .08, .04), (HERO[0], HERO[1] - .2, 1.73), dark, .01)
bpy.ops.mesh.primitive_plane_add(size=1, location=(HERO[0], HERO[1] - .2, 1.64)); rib = bpy.context.object; rib.scale = (.03, .001, .16); rib.data.materials.append(mat('ribbon', (.9, .1, .05), .6))
# ---------------------------------------------------------------- people
NAMES = ['Male_Adult_01', 'Male_Adult_02', 'Male_Adult_05', 'Male_Adult_08', 'Male_Adult_12', 'Female_Adult_01', 'Female_Adult_03', 'Female_Adult_06', 'Female_Adult_10', 'Female_Adult_12']
SRC = []; HEADMATS = []
for nm in NAMES:
    arm, objs = load_rb(nm); arm.location = (200 + len(SRC) * 4, 0, 0); SRC.append((nm, arm, objs))
    for o in objs:
        if o.type == 'MESH':
            for m in o.data.materials:
                b = m.node_tree.nodes.get('Principled BSDF')
                if b and 'head' in m.name:                    # sweat only on the skin of the head
                    b.inputs['Roughness'].default_value = .4; b.inputs['Coat Roughness'].default_value = .12
                    tx = m.node_tree.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 900; bm = m.node_tree.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .08
                    m.node_tree.links.new(tx.outputs['Fac'], bm.inputs['Height']); m.node_tree.links.new(bm.outputs['Normal'], b.inputs['Coat Normal']); HEADMATS.append(b)
def pose(a, look=0, turn=0, shock=0, slump=0, fan=0, hands=0, t=0, ph=0):
    for s_, k in (('L', 1), ('R', -1)):
        R(a, f'Bip01 {s_} Thigh', (0, -6 * k, 90)); R(a, f'Bip01 {s_} Calf', (0, 0, -88))
        if hands: R(a, f'Bip01 {s_} UpperArm', (0, -30 * k, 95)); R(a, f'Bip01 {s_} Forearm', (0, 0, 120))
        else: R(a, f'Bip01 {s_} UpperArm', (0, lerp(62, 75, slump) * k, lerp(34, 10, slump))); R(a, f'Bip01 {s_} Forearm', (0, 0, lerp(38, 8, slump)))
    if fan and not slump: R(a, 'Bip01 R UpperArm', (0, -10, 75)); R(a, 'Bip01 R Forearm', (0, 0, 95 + 18 * math.sin(t * 13 + ph)))
    R(a, 'Bip01 Head', (0, turn * (1 - slump), look + 40 * slump)); R(a, 'Bip01 Neck', (0, 0, 15 * slump)); R(a, 'Bip01 Spine1', (0, 8 * slump, 8 * slump))
    R(a, 'Bip01 MJaw', (0, 0, 22 * shock + 6 * slump))
P = []                                         # every seated person: armature, sim index, seat
def place(src, x, y, sim_i):
    nm, arm, objs = src; na = arm.copy(); na.animation_data_clear(); na.data = arm.data.copy(); sc.collection.objects.link(na)
    for o in objs:
        if o.type == 'MESH':
            no = o.copy(); sc.collection.objects.link(no); no.parent = na
            for md in no.modifiers:
                if md.type == 'ARMATURE': md.object = na
    pose(na); bpy.context.view_layer.update(); hz = (na.matrix_world @ na.pose.bones['Bip01 Pelvis'].head).z
    na.location = (x, y + .06, na.location.z + .55 - hz)
    P.append(dict(a=na, i=sim_i, x=x, y=y, look=rnd.uniform(-2, 14), turn=rnd.uniform(-15, 15), fan=rnd.random() < .3, ph=rnd.uniform(0, 6), state=None)); return P[-1]
SIM = EP['sim']; YOU = SIM['you']; others = [i for i in range(len(SIM['down'])) if i != YOU]; k = 0
for x, y in SEATS:
    if (x, y) == HERO: hero = place(SRC[0], x, y, YOU); continue
    if k < len(others): place(rnd.choice(SRC[1:]), x, y, others[k]); k += 1
for nm, arm, objs in SRC: arm.location = (500, 500, -50)
bpy.context.view_layer.update(); HH = hero['a'].matrix_world @ hero['a'].pose.bones['Bip01 Head'].head
# camera, world, render
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; BG = sc.world.node_tree.nodes['Background']
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
LOG = SIM['log']
def temp(m, open_=False):
    L_ = SIM['log_open'] if open_ else LOG; k = max(0, min(len(L_) - 2, int(m))); return lerp(L_[k]['T'], L_[k + 1]['T'], m - k)
def P3(v):
    if isinstance(v, dict): return HH + Vector(v['rel'])
    return Vector(v)
def frame(t):
    s = next((x for x in EP['shots'] if t < x['t1']), EP['shots'][-1]); lt = t - s['t0']; D = s['t1'] - s['t0']; u = cl(lt / D); U = ease(u)
    m = lerp(s.get('m0', 0), s.get('m1', s.get('m0', 0)), cl(lt / D) ** s.get('pow', 1)); T = temp(m, s.get('openSim')); hot = cl((T - 26) / 16)
    a = P3(s['cam0'][0]).lerp(P3(s['cam1'][0]), U); b = P3(s['cam0'][1]).lerp(P3(s['cam1'][1]), U)
    if s.get('shake'): k_ = s['shake'] * math.exp(-max(0, lt - s.get('shakeAt', 0)) * 5) * (lt > s.get('shakeAt', 0)); a.x += .02 * k_ * math.sin(t * 61); a.z += .015 * k_ * math.cos(t * 53)
    a.x += .004 * math.sin(t * 1.3); a.z += .003 * math.sin(t * 1.7)                      # handheld breath
    co.location = a; co.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lerp(s.get('lens', 30), s.get('lens1', s.get('lens', 30)), U)
    cam.dof.use_dof = bool(s.get('dof')); cam.dof.focus_distance = (b - a).length; cam.dof.aperture_fstop = s.get('dof', 2.0)
    # lights: cabin lamps die with the AC, the sun gets hotter, shades fall one row after another
    ac_on = lt < s['ac'] if 'ac' in s else s.get('acOn', False); LAMPB.inputs['Emission Strength'].default_value = (1.6 if ac_on else .55) * (1 if not s.get('dark') else .5)
    rib.rotation_euler = (math.radians(70 + 15 * math.sin(t * 29)) if ac_on else math.radians(2 * math.sin(t * 2)), 0, 0)
    for ri, bs, L, w in WIN:
        d = 1 if s.get('down') else 0
        if 'shadesAt' in s: d = ease((lt - s['shadesAt'] - abs(ri - 14) * s.get('wave', .06)) / .2)
        L.data.energy = 2500 * (1 - .92 * d) * (1 + .3 * hot); bs.inputs['Emission Strength'].default_value = 60 * (1 - .95 * d)
    HAZE.inputs['Density'].default_value = lerp(.03, .11, hot) if not s.get('fresh') else lerp(.08, .02, u)
    BG.inputs[0].default_value = (lerp(.03, .09, hot), lerp(.025, .035, hot), .012, 1)
    op = ease((lt - s['open']) / .7) if 'open' in s else (1 if s.get('opened') else 0); door.location.x = -.95 + .95 * op; BRB.inputs['Emission Strength'].default_value = 30 * op; DL.data.energy = 900 * op
    for b_ in HEADMATS: b_.inputs['Coat Weight'].default_value = lerp(.1, 1, hot)
    # people
    yo = s.get('you', {})
    for p in P:
        if p is hero:
            st = (yo.get('shock', 0) * (ease((lt - yo.get('shockAt', 0)) / .25) if 'shockAt' in yo else 1), yo.get('hands', 0), yo.get('turn', 10) + yo.get('swing', 0) * math.sin(t * 1.4), round(t, 2))
            pose(p['a'], look=yo.get('look', -4), turn=st[2], shock=st[0], hands=st[1]); continue
        down = SIM['down'][p['i']]; f = 0
        if down <= m: tf = (down - s.get('m0', 0)) / max(1e-6, s.get('m1', s.get('m0', 0)) - s.get('m0', 0)) * D if s.get('m1', 0) > s.get('m0', 0) else -9; f = ease((lt - tf) / .9)
        if s.get('drop') == p['i']: f = ease((lt - s['dropAt']) / .9)
        fan = p['fan'] and T > 33 and not f
        st = (round(f, 2), fan and round(t, 2), round(T > 37, 0))
        if st == p['state'] and not fan: continue
        p['state'] = st; pose(p['a'], look=p['look'] + (8 if T > 37 else 0), turn=p['turn'], slump=f, fan=fan, t=t, ph=p['ph'])
    sc.view_settings.exposure = s.get('expo', 0) + (.6 * op if s.get('fresh') else 0)
for k in ([int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(K0, K1)):
    out = os.path.join(OUTD, f'f_{k:05d}.jpg')
    if os.path.exists(out) and os.path.getsize(out) > 2000: continue
    t0 = time.time(); frame(k / FPS); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print(f'frame {k} {time.time() - t0:.1f}s', flush=True)
