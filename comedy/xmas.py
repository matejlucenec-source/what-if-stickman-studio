"""PANZERTAPE PAPA ep. 1 'Weihnachten bei Klaus' (plan A: MakeHuman + mocap + 3D room).
Run: blender -b -P xmas.py -- <mh_zip> <bvh_dir> <hdri> <out_dir> <assets_dir>
env SHOT=1..8 renders one shot, STILLS=f1,f2,... renders stills, nothing = all shots.
"""
import bpy, sys, os, math, json, random, bmesh
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mocaplib as M
import mh_look as L
import addon_utils

FPS = 24
SHOTS = {1: (1, 96), 2: (97, 228), 3: (229, 348), 4: (349, 456), 5: (457, 624), 6: (625, 792), 7: (793, 900), 8: (901, 1015)}
random.seed(4)
A = M.ASSETS
LINES = json.load(open(A + '/lines.json')) if os.path.exists(A + '/lines.json') else []

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
addon_utils.enable('io_anim_bvh', default_set=True)
sc = bpy.context.scene
sc.render.fps = FPS


# ---------------------------------------------------------------- helpers
def mat(name, col, metal=0.0, rough=0.6, emit=0.0, tex=None, scale=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if tex and os.path.exists(tex.get('diff', '')):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex['diff'])
        im.projection = 'BOX'; im.projection_blend = 0.2
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        if col != (1, 1, 1):
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1.0
            nt.links.new(im.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*col, 1)
            nt.links.new(mix.outputs[2], b.inputs['Base Color'])
        else:
            nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
        if os.path.exists(tex.get('rough', '')):
            r = nt.nodes.new('ShaderNodeTexImage'); r.image = bpy.data.images.load(tex['rough']); r.image.colorspace_settings.name = 'Non-Color'
            r.projection = 'BOX'; nt.links.new(mp.outputs['Vector'], r.inputs['Vector']); nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    return m


def box(name, loc, size, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def prim(kind, name, loc, m, parent=None, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=loc, **kw)
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def vis(objs, ranges):
    """objs visible only in the given frame ranges"""
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
        for a, b in ranges:
            o.hide_render = False; o.keyframe_insert('hide_render', frame=a)
            o.hide_render = True; o.keyframe_insert('hide_render', frame=b + 1)
        for fc in (o.animation_data.action.fcurves if o.animation_data else []):
            if fc.data_path != 'hide_render':
                continue
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'


def load(path, pos, rot, size=None, h=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.rotation_euler[2] = math.radians(rot); bpy.context.view_layer.update()

    def bb():
        lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
        for o in new:
            if o.type == 'MESH':
                for c in o.bound_box:
                    w = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        return lo, hi
    lo, hi = bb()
    s = (h / (hi.z - lo.z)) if h else (size / max(hi.x - lo.x, hi.y - lo.y)) if size else 1
    root.scale = (s, s, s); bpy.context.view_layer.update(); lo, hi = bb()
    root.location = (pos[0] - (lo.x + hi.x) / 2, pos[1] - (lo.y + hi.y) / 2, pos[2] - lo.z)
    bpy.context.view_layer.update()
    return root


TAPE = mat('tape', (0.66, 0.67, 0.70), metal=0.45, rough=0.32)


def strip(p0, p1, w=0.05, grow=None, name='strip'):
    """flat tape strip from p0 to p1; grow=(f0,f1) animates it rolling out from p0"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for x in (0, 1):
        for y in (-w / 2, w / 2):
            for z in (-0.002, 0.002):
                bm.verts.new((x, y, z))
    bm.verts.ensure_lookup_table()
    bmesh.ops.convex_hull(bm, input=bm.verts); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(TAPE)
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o.location = p0; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('X', 'Z')
    o.scale = (d.length, 1, 1)
    if grow:
        o.scale = (0.001, 1, 1); o.keyframe_insert('scale', frame=grow[0])
        o.scale = (d.length, 1, 1); o.keyframe_insert('scale', frame=grow[1])
        o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
        o.hide_render = False; o.keyframe_insert('hide_render', frame=grow[0])
    return o


def ease(a, b, t):
    t = max(0.0, min(1.0, t)); t = t * t * (3 - 2 * t)
    return a + (b - a) * t


# ---------------------------------------------------------------- room
L.world()  # HDRI light + shadow catcher (removed below, the room has a real floor)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        bpy.data.objects.remove(o)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.35
TX = lambda k: {'diff': A + f'/{k}_diff.jpg', 'rough': A + f'/{k}_rough.jpg'}
FLOOR = mat('floor', (1, 1, 1), rough=0.55, tex=TX('floor'), scale=0.5)
WALL = mat('wall', (0.93, 0.86, 0.74), rough=0.9, tex=TX('wall'), scale=0.6)
WOOD = mat('wood', (0.42, 0.26, 0.14), rough=0.5)
WHITE = mat('white', (0.9, 0.9, 0.88), rough=0.5)
box('floor', (0, 0.6, -0.01), (7, 5, 0.02), FLOOR)
box('ceiling', (0, 0.6, 2.71), (7, 5, 0.02), WHITE)
box('wall_l', (-3.2, 0.6, 1.35), (0.05, 5, 2.7), WALL)
box('wall_r', (3.2, 0.6, 1.35), (0.05, 5, 2.7), WALL)
DOOR_X0, DOOR_X1, BACK = 1.55, 2.45, 2.6
box('wall_b1', ((-3.2 + DOOR_X0) / 2, BACK, 1.35), (DOOR_X0 + 3.2, 0.05, 2.7), WALL)
box('wall_b2', ((DOOR_X1 + 3.2) / 2, BACK, 1.35), (3.2 - DOOR_X1, 0.05, 2.7), WALL)
box('wall_b3', ((DOOR_X0 + DOOR_X1) / 2, BACK, 2.4), (DOOR_X1 - DOOR_X0, 0.05, 0.6), WALL)
for x in (DOOR_X0 - 0.04, DOOR_X1 + 0.04):
    box('frame', (x, BACK - 0.04, 1.05), (0.08, 0.06, 2.1), WHITE)
box('frame_t', ((DOOR_X0 + DOOR_X1) / 2, BACK - 0.04, 2.12), (DOOR_X1 - DOOR_X0 + 0.16, 0.06, 0.08), WHITE)
door = box('door', ((DOOR_X0 + DOOR_X1) / 2, BACK - 0.01, 1.05), (DOOR_X1 - DOOR_X0 - 0.02, 0.04, 2.08), WHITE)
HANDLE = Vector((DOOR_X1 - 0.12, BACK - 0.07, 1.05))
prim('cylinder', 'handle', HANDLE, mat('brass', (0.8, 0.62, 0.3), metal=1, rough=0.3), radius=0.015, depth=0.13, rotation=(0, math.radians(90), 0))
for z0, z1 in ((0.5, 0.9), (1.3, 0.95), (1.75, 1.95)):  # "against the draught"
    strip((DOOR_X1 - 0.05, BACK - 0.035, z0), (DOOR_X1 + 0.25, BACK - 0.035, z1), 0.06)
box('skirting', (0, BACK - 0.03, 0.05), (6.4, 0.02, 0.1), WHITE)

# furniture from Poly Haven (if downloaded)
for role, pos, rot, kw in (('sofa', (-2.3, 0.55), 90, {'size': 2.0}), ('armchair', (-2.4, 1.85), 60, {'size': 0.95}),
                           ('shelf', (2.85, 1.2), -90, {'h': 1.8}), ('plant', (2.8, 2.25), 0, {'h': 1.1})):
    f = A + f'/ph/{role}/{role}.gltf'
    if os.path.exists(f):
        try:
            load(f, (pos[0], pos[1], 0), rot, **kw)
        except Exception as e:
            print('FURN FAIL', role, e)

# dining table
TABLE = Vector((1.0, 0.75, 0.76))
tf = A + '/ph/table/table.gltf'
if os.path.exists(tf):
    load(tf, (TABLE.x, TABLE.y, 0), 0, h=0.76)
else:
    box('top', (TABLE.x, TABLE.y, 0.74), (1.4, 0.8, 0.04), WOOD)
    for dx in (-0.62, 0.62):
        for dy in (-0.32, 0.32):
            box('leg', (TABLE.x + dx, TABLE.y + dy, 0.37), (0.06, 0.06, 0.72), WOOD)
CLOTH = mat('cloth', (0.62, 0.08, 0.08), rough=0.8)
box('runner', (TABLE.x, TABLE.y, 0.765), (1.2, 0.3, 0.004), CLOTH)

# lights
bpy.ops.object.light_add(type='AREA', location=(0.6, 0.9, 2.55)); l = bpy.context.object; l.data.energy = 420; l.data.size = 3; l.data.color = (1, 0.88, 0.72)
bpy.ops.object.light_add(type='AREA', location=(0.5, -2.2, 2.0), rotation=(math.radians(55), 0, 0)); l = bpy.context.object; l.data.energy = 160; l.data.size = 2.5

# ---------------------------------------------------------------- the Christmas tree (pivot at its foot)
TP = Vector((0.1, 2.15, 0))
tree = bpy.data.objects.new('tree', None); sc.collection.objects.link(tree); tree.location = TP
GREEN = mat('fir', (0.05, 0.22, 0.08), rough=0.85)
prim('cylinder', 'pot', TP + Vector((0, 0, 0.12)), mat('pot', (0.55, 0.08, 0.06), rough=0.5), tree, radius=0.2, depth=0.24)
prim('cylinder', 'trunk', TP + Vector((0, 0, 0.35)), mat('bark', (0.25, 0.15, 0.08)), tree, radius=0.05, depth=0.3)
for i, (r, z, h) in enumerate(((0.62, 0.45, 0.65), (0.5, 0.8, 0.6), (0.38, 1.15, 0.55), (0.25, 1.48, 0.5))):
    prim('cone', 'fir%d' % i, TP + Vector((0, 0, z + h / 2)), GREEN, tree, radius1=r, radius2=0.02, depth=h, vertices=24)
    for k in range(7 - i):
        a = random.uniform(0, 2 * math.pi); zz = random.uniform(0.15, 0.7) * h
        rr = r * (1 - zz / h) + 0.01
        col = random.choice([(0.8, 0.05, 0.05), (0.9, 0.7, 0.2), (0.15, 0.3, 0.8)])
        prim('uv_sphere', 'ball', TP + Vector((rr * math.cos(a), rr * math.sin(a), z + zz)), mat('ball', col, metal=0.6, rough=0.25), tree, radius=0.045, segments=16, ring_count=8)
    for k in range(10 - 2 * i):
        a = random.uniform(0, 2 * math.pi); zz = random.uniform(0.1, 0.8) * h; rr = r * (1 - zz / h) + 0.012
        prim('uv_sphere', 'light', TP + Vector((rr * math.cos(a), rr * math.sin(a), z + zz)), mat('bulb', (1, 0.8, 0.4), emit=6), tree, radius=0.014, segments=8, ring_count=4)
# star
me = bpy.data.meshes.new('star'); bm = bmesh.new()
pts = [(0.13 * (1 if k % 2 == 0 else 0.45) * math.sin(k * math.pi / 5), 0, 0.13 * (1 if k % 2 == 0 else 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
f = bm.faces.new([bm.verts.new(p) for p in pts]); bmesh.ops.solidify(bm, geom=[f], thickness=0.03); bm.to_mesh(me); bm.free()
star = bpy.data.objects.new('star', me); sc.collection.objects.link(star); me.materials.append(mat('gold', (1, 0.75, 0.2), metal=1, rough=0.25, emit=1.5))
star.location = TP + Vector((0, 0, 2.08)); star.parent = tree; star.matrix_parent_inverse = tree.matrix_world.inverted()
for i, (dx, dy, s, col) in enumerate(((0.45, -0.25, 0.28, (0.7, 0.05, 0.08)), (-0.4, -0.3, 0.22, (0.1, 0.4, 0.15)), (0.15, -0.5, 0.2, (0.15, 0.25, 0.7)))):
    b = box('gift', TP + Vector((dx, dy, s / 2)), (s, s, s * 0.8), mat('paper', col, rough=0.6), tree)
    box('ribbon', TP + Vector((dx, dy, s / 2)), (s * 1.01, 0.04, s * 0.81), mat('rib', (0.95, 0.85, 0.3), metal=0.5, rough=0.3), tree)


def tree_ang(f):
    if f <= 30:
        return -10 - 24 * (f / 30) ** 2
    if f <= 36:
        return -34 + 3 * math.sin((f - 30) / 6 * math.pi)
    if f <= 100:
        return -34
    if f <= 112:
        return ease(-34, 0, (f - 100) / 12)
    if f <= 876:
        return 0
    if f <= 892:
        return 72 * ((f - 876) / 16) ** 2
    if f <= 897:
        return 72 - 5 * math.sin((f - 892) / 5 * math.pi)
    return 74


for f in list(range(0, 115, 2)) + list(range(874, 1016, 1)):
    tree.rotation_euler = (0, math.radians(tree_ang(f)), 0); tree.keyframe_insert('rotation_euler', frame=f)


def trunk_pt(f, r, side=0.0):
    a = math.radians(tree_ang(f))
    return Vector((TP.x + r * math.sin(a), TP.y + side, r * math.cos(a)))


# tape: tree to the back wall (S2, grows while Klaus wraps) and door -> tree (planted, pulls the tree in S7)
WRAP = [((TP.x + 0.42 - 0.08 * i, TP.y - 0.42 + 0.06 * i, h - 0.08), (TP.x - 0.75, BACK - 0.03, h + 0.1), (130 + 22 * i, 148 + 22 * i)) for i, h in enumerate((0.75, 1.1, 1.45))]
wall_strips = [strip(a, b, 0.06, grow=g) for a, b, g in WRAP]
vis(wall_strips, [(130, 880)])
pull = strip((DOOR_X1 - 0.05, BACK - 0.04, 1.45), (TP.x + 0.08, TP.y + 0.0, 1.35), 0.055, name='pull')
vis(pull, [(0, 884)])

# ---------------------------------------------------------------- goose, gifts, scissors, glue
GOOSE = Vector((0.95, 0.85, 0.77))
plat = prim('cylinder', 'platter', GOOSE + Vector((0, 0, 0.01)), WHITE, radius=0.24, depth=0.02)
ROAST = mat('roast', (0.55, 0.25, 0.08), rough=0.35)
g_ok = [prim('uv_sphere', 'goose', GOOSE + Vector((0, 0, 0.09)), ROAST, radius=0.13, segments=24, ring_count=12)]
g_ok[0].scale = (1.35, 1, 0.75)
broken = [prim('uv_sphere', 'g_body', GOOSE + Vector((0.05, 0, 0.08)), ROAST, radius=0.11, segments=24, ring_count=12),
          prim('uv_sphere', 'g_leg1', GOOSE + Vector((-0.22, 0.12, 0.05)), ROAST, radius=0.06),
          prim('uv_sphere', 'g_leg2', GOOSE + Vector((0.28, -0.15, 0.05)), ROAST, radius=0.06),
          prim('uv_sphere', 'g_wing', GOOSE + Vector((-0.05, -0.2, 0.04)), ROAST, radius=0.05)]
taped = [prim('uv_sphere', 'g_taped', GOOSE + Vector((0, 0, 0.1)), TAPE, radius=0.14, segments=24, ring_count=12)]
taped[0].scale = (1.4, 1.05, 0.8)
for i in range(4):
    taped.append(strip(GOOSE + Vector((-0.2 + 0.13 * i, -0.16, 0.02)), GOOSE + Vector((-0.2 + 0.13 * i + 0.05, 0.16, 0.02)), 0.05))
vis(g_ok, [(0, 228)]); vis(broken, [(229, 348)]); vis(taped, [(349, 1100)])
SCIS = Vector((0.45, 0.48, 0.775))
sc_objs = [box('blade1', SCIS + Vector((0.08, 0, 0)), (0.16, 0.014, 0.004), mat('steel', (0.8, 0.8, 0.82), metal=1, rough=0.2), rot=(0, 0, 0.12)),
           box('blade2', SCIS + Vector((0.08, 0, 0.003)), (0.16, 0.014, 0.004), bpy.data.materials['steel'], rot=(0, 0, -0.12)),
           prim('torus', 'h1', SCIS + Vector((-0.04, 0.025, 0)), mat('red', (0.8, 0.05, 0.05)), major_radius=0.025, minor_radius=0.006),
           prim('torus', 'h2', SCIS + Vector((-0.04, -0.025, 0)), bpy.data.materials['red'], major_radius=0.025, minor_radius=0.006)]
for i in range(3):
    strip(SCIS + Vector((-0.02 + 0.07 * i, -0.09, 0.008)), SCIS + Vector((0.01 + 0.07 * i, 0.09, 0.008)), 0.045)
blob = prim('ico_sphere', 'blob', (0, 0, 0), TAPE, subdivisions=3, radius=0.16)
blob.scale = (1.15, 0.95, 0.85)
for v in blob.data.vertices:
    v.co *= 1 + random.uniform(-0.08, 0.08)
GLUE = []

# ---------------------------------------------------------------- people
papa, prig = L.human(1.0, 0.85, 1.0, 0.3, ['worksuit'], ('short02', 'short'), ('middleage_caucasian_male', 'caucasian_male', 'male'))
mama, mrig = L.human(0.0, 0.8, 0.75, 0.5, ['female_casualsuit02', 'casualsuit'], ('bob02', 'bob', ''), ('middleage_caucasian_female', 'caucasian_female', 'female'))
for r in (prig, mrig):
    for pb in r.pose.bones:
        pb.rotation_mode = 'QUATERNION'

K1 = (-0.55, 1.7)        # Klaus at the tree
K2 = (2.25, 0.55)        # Klaus at the table
KD = (2.0, 2.02)         # Klaus at the door
P0, P1 = (-2.7, 0.45), (-0.1, 0.45)
# Klaus
M.stand(prig, 228, 1, K1, -30, look_deg=-40, seed=1)
M.stand(prig, 120, 229, K1, -100, look_deg=-55, seed=2)
M.stand(prig, 452, 349, K2, 220, look_deg=-10, seed=3)
dist = (Vector(KD) - Vector(K2)).length; walk_n = int(dist / 1.2 * FPS)
wdeg = math.degrees(math.atan2(KD[1] - K2[1], KD[0] - K2[0]))
M.animate(prig, '82_08.bvh', 420, walk_n, 801, K2, wdeg, speed=1.2)
M.stand(prig, 900 - 800 - walk_n, 801 + walk_n, KD, 90, seed=4)


def lying(dst, n, out0, head):
    """Klaus flat on his back under the tree, head toward +x"""
    dw = dst.matrix_world
    R = Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_quaternion()
    for i in range(n):
        for pb in dst.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        bpy.context.view_layer.update()
        hp = dst.pose.bones['Hips']
        q = R @ (dw @ dst.data.bones['Hips'].matrix_local).to_quaternion()
        loc = Vector((head[0] - 0.78, head[1], 0.13 + 0.004 * math.sin(i * 0.3)))
        hp.matrix = dw.inverted() @ (Matrix.Translation(loc) @ q.to_matrix().to_4x4())
        bpy.context.view_layer.update()
        for pb in dst.pose.bones:
            pb.keyframe_insert('rotation_quaternion', frame=out0 + i)
        hp.keyframe_insert('location', frame=out0 + i)


lying(prig, 115, 901, (2.45, 2.02))
# Petra (off stage at the start, walks in for shot 3)
M.stand(mrig, 228, 1, (6, -3), 180)
walk2 = int((Vector(P1) - Vector(P0)).length / 1.15 * FPS)
M.animate(mrig, '82_08.bvh', 420, walk2, 229, P0, 0, speed=1.15)
M.stand(mrig, 348 - 229 - walk2 + 1, 229 + walk2, P1, -15, look_deg=25, seed=5)
M.stand(mrig, 108, 349, P1, -30, look_deg=20, seed=6)
PG = (0.05, 0.28)
M.stand(mrig, 168, 457, PG, -20, look_deg=10, seed=7)
M.stand(mrig, 1015 - 624, 625, P1, -10, look_deg=40, seed=8)

# ---------------------------------------------------------------- hands: IK to things (catch the tree, tape, thumbs up, gift, handle)
def ik(rig, side, keys, name):
    tgt = bpy.data.objects.new('ik_' + name, None); sc.collection.objects.link(tgt)
    for b in (side + 'Arm', side + 'ForeArm'):
        pb = rig.pose.bones[b]
        pb.lock_ik_x = pb.lock_ik_y = pb.lock_ik_z = False; pb.ik_stretch = 0.0
        pb.use_ik_limit_x = pb.use_ik_limit_y = pb.use_ik_limit_z = False
    c = rig.pose.bones[side + 'ForeArm'].constraints.new('IK'); c.target = tgt; c.chain_count = 2
    c.use_tail = True; c.use_stretch = False
    c.influence = 0; c.keyframe_insert('influence', frame=0)
    on = False
    for f, p in keys:
        if p is None:
            if on:
                c.influence = 0; c.keyframe_insert('influence', frame=f); on = False
            continue
        tgt.location = p; tgt.keyframe_insert('location', frame=f)
        if not on:
            c.influence = 0; c.keyframe_insert('influence', frame=max(0, f - 5))
            c.influence = 1; c.keyframe_insert('influence', frame=f); on = True
    return tgt


def kpos(base, deg, fwd=0.0, right=0.0, z=0.0):
    a = math.radians(deg); f = Vector((math.cos(a), math.sin(a), 0)); r = f.cross(Vector((0, 0, 1)))
    return Vector((base[0], base[1], 0)) + f * fwd + r * right + Vector((0, 0, z))


keys = [(f, trunk_pt(f, 1.15, -0.05)) for f in range(18, 113, 2)]
keys += [(116, None)]
for (a, b, (g0, g1)) in WRAP:
    a, b = Vector(a), Vector(b)
    keys += [(g0 - 4, a + Vector((0.03, -0.06, 0)))] + [(g0 + k, a.lerp(b, k / (g1 - g0)) + Vector((0, -0.07, 0))) for k in range(0, g1 - g0 + 1, 3)]
keys += [(200, None)]
keys += [(840, HANDLE + Vector((-0.02, -0.08, 0)))] + [(f, HANDLE + Vector((-0.02, -0.08 - 0.03 * abs(math.sin(f / 4)), 0))) for f in range(846, 880, 3)] + [(890, None)]
ik(prig, 'Left', keys, 'kl')
head = lambda base, deg: kpos(base, deg, 0.12, 0, 1.6)
ik(prig, 'Right', [(112, kpos(K1, -30, 0.35, 0.2, 1.25)), (118, head(K1, -30) + Vector((0, 0, -0.02))), (126, head(K1, -30)), (130, kpos(K1, -30, 0.35, 0.2, 1.2)), (195, None),
                   (204, kpos(K1, -30, 0.32, 0.22, 1.5)), (226, kpos(K1, -30, 0.33, 0.22, 1.52)), (230, None),
                   (652, kpos(K2, 220, 0.3, 0.1, 1.42)), (790, kpos(K2, 220, 0.3, 0.1, 1.44)), (794, None),
                   (842, HANDLE + Vector((0.03, -0.08, -0.02)))] + [(f, HANDLE + Vector((0.03, -0.08 - 0.03 * abs(math.sin(f / 4)), -0.02))) for f in range(846, 880, 3)] + [(890, None)], 'kr')
# Petra holds the silver gift, tugs at it, then reaches for the taped scissors
bpos = lambda f: kpos(PG, -20, 0.33, 0, 1.08 + 0.025 * math.sin(f * 0.9))
for f in range(457, 556, 2):
    blob.location = bpos(f); blob.keyframe_insert('location', frame=f)
blob.location = TABLE + Vector((0.15, 0.0, 0.17)); blob.keyframe_insert('location', frame=558)
vis(blob, [(457, 1015)])
ik(mrig, 'Left', [(f, bpos(f) + kpos((0, 0), -20, -0.05, -0.17, 0)) for f in range(457, 556, 2)] + [(558, None), (566, SCIS + Vector((0.02, -0.06, 0.06)))] +
   [(f, SCIS + Vector((0.02, -0.06, 0.06 + 0.02 * abs(math.sin(f / 3))))) for f in range(570, 622, 3)] + [(624, None)], 'pl')
ik(mrig, 'Right', [(f, bpos(f) + kpos((0, 0), -20, -0.05, 0.17, 0)) for f in range(457, 556, 2)] + [(558, None)], 'pr')

# props in Klaus's right hand: tape roll (shots 1-5), the glue tube (shot 6)
def in_hand(o, bone='RightHand', off=(0, 0.08, 0.03)):
    o.parent = prig; o.parent_type = 'BONE'; o.parent_bone = bone; o.location = off


roll = prim('torus', 'roll', (0, 0, 0), TAPE, major_radius=0.045, minor_radius=0.02)
in_hand(roll); vis(roll, [(0, 624), (793, 900)])
tube = prim('cylinder', 'tube', (0, 0, 0), mat('tube', (0.92, 0.92, 0.9), rough=0.35), radius=0.018, depth=0.13)
cap = prim('cone', 'cap', (0, 0, 0.08), mat('cap', (0.85, 0.05, 0.05)), radius1=0.018, radius2=0.004, depth=0.04)
cap.parent = tube
bpy.ops.object.text_add(location=(0.0, -0.019, -0.03), rotation=(math.radians(90), math.radians(90), 0)); tx = bpy.context.object
tx.data.body = 'KLEBER'; tx.data.size = 0.022; tx.data.align_x = 'CENTER'; tx.data.materials.append(bpy.data.materials['cap']); tx.parent = tube
in_hand(tube, off=(0, 0.07, 0.02)); vis([tube, cap, tx], [(625, 792)])

# ---------------------------------------------------------------- faces and mouths
try:
    M.face(papa, 0, eye_left_slit=0.45, eye_right_slit=0.45, mouth_depression=0.15)
    M.face(papa, 640, eyebrows_left_inner_up=0.0, eyebrows_right_inner_up=0.0)
    M.face(papa, 650, eyebrows_left_inner_up=0.7, eyebrows_right_inner_up=0.7)
    M.face(mama, 0, eyebrows_left_down=0.6, eyebrows_right_down=0.6, mouth_depression=0.5)
    for ln in LINES:
        M.talk(papa if ln['who'] == 'k' else mama, ln['t'] + 0.05, ln['t'] + ln['dur'] - 0.1)
except Exception as e:
    print('FACE FAIL', e)

sc.frame_set(60); bpy.context.view_layer.update()
_h = prig.matrix_world @ prig.pose.bones['LeftForeArm'].tail
print('IKDEBUG hand', tuple(round(v, 2) for v in _h), 'target', tuple(round(v, 2) for v in bpy.data.objects['ik_kl'].matrix_world.translation),
      'cons', [(c.type, round(c.influence, 2)) for c in prig.pose.bones['LeftForeArm'].constraints], 'iksolver', prig.pose.ik_solver)

# ---------------------------------------------------------------- cameras
CAMS = {1: ((-0.15, 0.15, 1.45), (-0.3, 1.9, 1.15), 26), 2: ((-0.55, 0.3, 1.45), (-0.2, 2.0, 1.15), 24),
        3: ((0.25, -1.4, 1.55), (-0.45, 1.0, 1.1), 22), 4: ((1.85, -0.75, 1.55), (1.75, 0.65, 1.12), 22),
        5: ((0.7, -1.25, 1.45), (0.15, 0.45, 1.05), 30), 6: ((1.45, -0.2, 1.6), (2.25, 0.55, 1.58), 40),
        7: ((1.25, -0.2, 1.95), (1.15, 2.1, 0.95), 22), 8: ((2.6, 1.05, 0.85), (2.25, 2.0, 0.2), 30)}
cams = {}
for k, (p, look, lens) in CAMS.items():
    bpy.ops.object.camera_add(location=p); c = bpy.context.object; c.name = 'cam%d' % k
    c.rotation_euler = (Vector(look) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens
    cams[k] = c
    sc.timeline_markers.new('S%d' % k, frame=SHOTS[k][0]).camera = c
c6 = cams[6].data; c6.lens = 40; c6.keyframe_insert('lens', frame=640); c6.lens = 58; c6.keyframe_insert('lens', frame=730)
c1 = cams[1]; c1.location = (-0.15, 0.15, 1.45); c1.keyframe_insert('location', frame=1); c1.location = (-0.2, 0.45, 1.42); c1.keyframe_insert('location', frame=96)

sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', '12')); sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, int(os.environ.get('PCT', '50'))
sc.view_settings.view_transform = 'AgX'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
OUT = M.OUT
if os.environ.get('STILLS'):
    for f in [int(x) for x in os.environ['STILLS'].split(',')]:
        sc.frame_set(f); sc.camera = next(cams[k] for k, (a, b) in SHOTS.items() if a <= f <= b)
        sc.render.filepath = OUT + '/still_%04d' % f
        bpy.ops.render.render(write_still=True)
else:
    sh = os.environ.get('SHOT')
    rng = [SHOTS[int(sh)]] if sh else list(SHOTS.values())
    for a, b in rng:
        sc.frame_start, sc.frame_end = a, b
        sc.render.filepath = OUT + '/f_'
        bpy.ops.render.render(animation=True)
print('XMAS OK')
