"""They Sealed the Door, plane episode, realistic look: Blender Cycles + Microsoft Rocketbox avatars (MIT).
python3 -I plane3d.py <shot> <out.png> [samples] [w h]   shots: hero | wide | sun | thumb"""
import bpy, math, random, sys, os, time
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from rbpose import load_rb, R
SHOT, OUT = sys.argv[-2], sys.argv[-1]; SAMP = int(os.environ.get('SAMP', 32)); W, H = [int(v) for v in os.environ.get('RES', '540x960').split('x')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(4)
def mat(name, col, rough=.6, metal=0, emit=None, es=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def cube(size, loc, m, bev=.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 3; md.limit_method = 'NONE'
    o.data.materials.append(m); return o
LEN, RAD, CY = 34, 1.95, .75
plastic = mat('plastic', (.82, .81, .78), .5); fabric = mat('fabric', (.06, .1, .22), .95); carpet = mat('carpet', (.1, .11, .17), 1); cover = mat('cover', (.78, .8, .84), .8); dark = mat('dark', (.04, .04, .05), .4)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=RAD, depth=LEN, location=(0, 0, CY), rotation=(math.radians(90), 0, 0)); cab = bpy.context.object; cab.data.materials.append(plastic)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
cube((3.7, LEN, .1), (0, 0, -.05), carpet, 0)
for s in (-1, 1): cube((.58, LEN, .44), (s * 1.02, 0, 1.97), plastic, .05); cube((.02, LEN, .02), (s * .73, 0, 1.76), dark, 0)
cube((1.5, LEN, .05), (0, 0, 2.2), plastic, 0)
for y in (-LEN / 2 + .05, LEN / 2 - .05): cube((3.9, .1, 3), (0, y, 1.2), plastic, 0)
lamp = mat('lamp', (1, 1, 1), .5, emit=(1, .8, .6), es=float(os.environ.get('LAMP', 3)))
for s in (-1, 1): cube((.05, LEN - 1, .03), (s * .72, 0, 2.15), lamp, 0)
# one seat, then linked copies (3 + 3 per row)
parts = [cube((.46, .48, .12), (0, 0, .44), fabric, .04), cube((.46, .1, .7), (0, .27, .84), fabric, .04, (math.radians(-10), 0, 0)), cube((.34, .12, .2), (0, .32, 1.16), cover, .05, (math.radians(-10), 0, 0)),
         cube((.05, .44, .05), (.25, 0, .62), dark, .01), cube((.04, .04, .4), (0, -.15, .2), dark, .01)]
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); seat = bpy.context.object; seat.location = (0, 0, -50)
SX = [-1.42, -.96, -.5, .5, .96, 1.42]; ROWS = [-13.6 + r * .8 for r in range(34)]; SEATS = [(x, y) for y in ROWS for x in SX]
for x, y in SEATS: o = seat.copy(); sc.collection.objects.link(o); o.location = (x, y, 0)
# windows: the sun is on the left (x < 0); every left window throws a beam into the haze
sunwin = mat('sunwin', (1, 1, 1), .1, emit=(1, .86, .65), es=60); coolwin = mat('coolwin', (1, 1, 1), .1, emit=(.65, .8, 1), es=8)
SHADES = float(os.environ.get('SHADES', 0))
for y in ROWS:
    for s in (-1, 1):
        xw = s * (math.sqrt(RAD * RAD - (1.3 - CY) ** 2) - .03)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(xw, y - .1, 1.3), rotation=(0, math.radians(90), 0)); w = bpy.context.object; w.scale = (.34, .24, 1); w.data.materials.append(sunwin if s < 0 else coolwin)
        if s < 0 and rnd.random() > SHADES:
            bpy.ops.object.light_add(type='SPOT', location=(xw + .1, y - .1, 1.32)); L = bpy.context.object; L.data.energy = float(os.environ.get('SUN', 420)); L.data.color = (1, .78, .5); L.data.spot_size = math.radians(22); L.data.spot_blend = .25; L.data.shadow_soft_size = .02
            L.rotation_euler = Vector((1.0, -.12, -.62)).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.1)); vol = bpy.context.object; vol.scale = (3.8, LEN, 2.4); vm = bpy.data.materials.new('haze'); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
v = nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = float(os.environ.get('HAZE', .03)); v.inputs['Anisotropy'].default_value = .6; nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume']); vol.data.materials.append(vm)
# passengers
NAMES = ['Male_Adult_01', 'Male_Adult_02', 'Male_Adult_05', 'Male_Adult_08', 'Male_Adult_12', 'Female_Adult_01', 'Female_Adult_03', 'Female_Adult_06', 'Female_Adult_10', 'Female_Adult_12']
SRC = []
for nm in NAMES:
    arm, objs = load_rb(nm); arm.location = (200 + len(SRC) * 4, 0, 0); SRC.append((nm, arm, objs))
for nm, arm, objs in SRC:                       # sweat: a little glossier skin
    for o in objs:
        if o.type == 'MESH':
            for m in o.data.materials:
                b = m.node_tree.nodes.get('Principled BSDF')
                if b and ('head' in m.name or 'body' in m.name):
                    b.inputs['Roughness'].default_value = .38; b.inputs['Coat Weight'].default_value = float(os.environ.get('WET', .5)); b.inputs['Coat Roughness'].default_value = .12
                    tx = m.node_tree.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 900; bm = m.node_tree.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .12 * float(os.environ.get('WET', .5)); m.node_tree.links.new(tx.outputs['Fac'], bm.inputs['Height']); m.node_tree.links.new(bm.outputs['Normal'], b.inputs['Coat Normal'])
def pose(a, look=0, turn=0, shock=0, slump=0, fan=0, hands=0):
    for s_, k in (('L', 1), ('R', -1)):
        R(a, f'Bip01 {s_} Thigh', (0, -6 * k, 90)); R(a, f'Bip01 {s_} Calf', (0, 0, -88)); R(a, f'Bip01 {s_} UpperArm', (0, 62 * k, 34)); R(a, f'Bip01 {s_} Forearm', (0, 0, 38))
    if fan: R(a, 'Bip01 R UpperArm', (0, -10, 75)); R(a, 'Bip01 R Forearm', (0, 0, 95))
    if hands:
        for s_, k in (('L', 1), ('R', -1)):
            hv = [float(v) for v in os.environ.get('HV', '0,-30,95,0,0,120').split(',')]; R(a, f'Bip01 {s_} UpperArm', (hv[0] * k, hv[1] * k, hv[2])); R(a, f'Bip01 {s_} Forearm', (hv[3] * k, hv[4] * k, hv[5]))
    R(a, 'Bip01 Head', (0, turn, look + slump)); R(a, 'Bip01 Neck', (0, 0, slump * .5)); R(a, 'Bip01 Spine1', (0, 0, slump * .3))
    R(a, 'Bip01 MJaw', (0, 0, 22 * shock))
    for b in ('Bip01 RInnerEyebrow', 'Bip01 LInnerEyebrow', 'Bip01 MMiddleEyebrow'):
        pb = a.pose.bones.get(b)
        if pb: pb.location = (0, .008 * shock, 0)
def place(src, x, y, **k):
    nm, arm, objs = src; na = arm.copy(); na.animation_data_clear(); na.data = arm.data.copy(); sc.collection.objects.link(na)
    for o in objs:
        if o.type == 'MESH':
            no = o.copy(); sc.collection.objects.link(no); no.parent = na
            for md in no.modifiers:
                if md.type == 'ARMATURE': md.object = na
    pose(na, **k); bpy.context.view_layer.update(); hz = (na.matrix_world @ na.pose.bones['Bip01 Pelvis'].head).z
    na.location = (x, y + .06, na.location.z + .55 - hz); return na
HERO = (SX[3], ROWS[14])
for x, y in SEATS:
    if (x, y) == HERO: hero = place(SRC[0], x, y, shock=float(os.environ.get('SHOCK', 1)), look=-4, turn=float(os.environ.get('TURN', 12)), hands=int(os.environ.get('HANDS', 0))); continue
    if SHOT == 'thumb' and HERO[1] - 1.7 < y < HERO[1] - .1: continue
    place(rnd.choice(SRC[1:]), x, y, look=rnd.uniform(-2, 14), turn=rnd.uniform(-15, 15), fan=rnd.random() < float(os.environ.get('FAN', .15)), slump=rnd.choice([0] * 9 + [25]) * float(os.environ.get('SLUMP', 0)))
for nm, arm, objs in SRC: arm.location = (500, 500, -50)
bpy.context.view_layer.update(); hh = hero.matrix_world @ hero.pose.bones['Bip01 Head'].head
# a warm sun patch through YOUR window on YOUR face (hero shots)
if SHOT in ('hero', 'thumb'):
    bpy.ops.object.light_add(type='AREA', location=hh + Vector((-.9, -.5, .25))); k = bpy.context.object; k.data.energy = float(os.environ.get('KEY', 60)); k.data.color = (1, .62, .3); k.data.size = .35
    k.rotation_euler = (hh - k.location).to_track_quat('-Z', 'Y').to_euler()
# camera
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
if SHOT == 'thumb':
    co.location = hh + Vector((-.25, -1.0, .1)); tgt = hh + Vector((0, 0, -.05)); cam.lens = 32; cam.dof.use_dof = True; cam.dof.focus_distance = (tgt - co.location).length; cam.dof.aperture_fstop = 2.2
elif SHOT == 'hero':   # in the aisle in front of YOU, low, looking back at the face; the passengers behind melt into the haze
    co.location = hh + Vector((-.62, -1.05, .02)); tgt = hh + Vector((0, 0, .04)); cam.lens = 42; cam.dof.use_dof = True; cam.dof.focus_distance = (tgt - co.location).length; cam.dof.aperture_fstop = 1.8
elif SHOT == 'wide':  # from the front galley looking back along the aisle: 200 faces, beams across
    co.location = Vector((.05, -16.4, 1.62)); tgt = Vector((0, -2, 1.0)); cam.lens = 24
else:                 # sun: along the left windows, beams and faces
    co.location = Vector((-1.25, HERO[1] - 3.4, 1.35)); tgt = Vector((-.7, HERO[1] + 4, 1.15)); cam.lens = 30
co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.06, .03, .012, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = float(os.environ.get('EXPO', 0)); sc.render.filepath = OUT; t = time.time(); bpy.ops.render.render(write_still=True); print('render s', round(time.time() - t, 1))
