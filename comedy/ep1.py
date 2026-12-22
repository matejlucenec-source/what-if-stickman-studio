"""PANZERTAPE PAPA ep. 1 v3 'Weihnachten bei Klaus' (Naked Gun style): MakeHuman people moved by Kimodo text-to-motion.
Run: blender -b -P ep1.py -- <mh_zip> <motions_dir> <hdri> <out_dir> <assets_dir(with timeline.json, wedding.jpg)>
env SHOT=1..10 renders one shot, STILLS=f1,f2,... renders stills.
"""
import bpy, sys, os, math, json, random, bmesh
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mocaplib as M
import mh_look as L
import addon_utils

FPS = 24
random.seed(4)
A = M.ASSETS
MOT = M.BVH
TL = json.load(open(A + '/timeline.json')); LN = TL['lines']
F = lambda t: int(round(t * FPS)) + 1
T = lambda k: LN[k]['t']; E = lambda k: LN[k]['t'] + LN[k]['dur']
from ep1_shots import shots
SHOTS = shots(TL)
print('SHOTS', SHOTS)

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
addon_utils.enable('io_anim_bvh', default_set=True)
sc = bpy.context.scene
sc.render.fps = FPS


# ---------------------------------------------------------------- helpers
def mat(name, col, metal=0.0, rough=0.6, emit=0.0, tex=None, scale=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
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
TP = Vector((-0.55, 2.05, 0))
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



# window with snowy night outside (left part of the back wall)
box('win', (-1.85, BACK - 0.035, 1.55), (1.1, 0.01, 1.0), mat('night', (0.35, 0.45, 0.7), emit=1.2))
for dx, dz, sx, sz in ((0, 0.52, 1.2, 0.06), (0, -0.52, 1.2, 0.06), (0.57, 0, 0.06, 1.1), (-0.57, 0, 0.06, 1.1), (0, 0, 0.04, 1.0)):
    box('wf', (-1.85 + dx, BACK - 0.05, 1.55 + dz), (sx, 0.04, sz), WHITE)

# ---------------------------------------------------------------- people + Kimodo motions
papa, prig = L.human(1.0, 0.85, 1.0, 0.3, ['worksuit'], ('short02', 'short'), ('middleage_caucasian_male', 'caucasian_male', 'male'))
mama, mrig = L.human(0.0, 0.8, 0.75, 0.5, ['female_casualsuit02', 'casualsuit'], ('bob02', 'bob', ''), ('middleage_caucasian_female', 'caucasian_female', 'female'))
for r in (prig, mrig):
    for pb in r.pose.bones:
        pb.rotation_mode = 'QUATERNION'

if os.environ.get('WEDDING'):   # a posed wedding portrait for the photo gag (rendered once in prep)
    M.stand(prig, 30, 1, (-0.3, 1.0), -90, seed=1); M.stand(mrig, 30, 1, (0.3, 1.0), -90, seed=2)
    bpy.ops.object.camera_add(location=(0, -1.0, 1.5)); c = bpy.context.object
    c.rotation_euler = (Vector((0, 1.0, 1.4)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 30
    sc.camera = c; sc.frame_set(20); sc.render.engine = 'CYCLES'; sc.cycles.samples = 16
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 800, 600, 100
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = A + '/wedding.jpg'
    bpy.ops.render.render(write_still=True); print('WEDDING OK'); sys.exit(0)


def mo(rig, name, a, b, pos, face, walk=False, start=1):
    """Kimodo clip <name>.bvh on rig for output frames a..b"""
    p = os.path.join(MOT, name + '.bvh')
    if not os.path.exists(p):
        print('MISSING MOTION', name); M.stand(rig, b - a + 1, a, pos, face, seed=a); return
    M.animate(rig, 'soma:' + p, start, b - a + 1, a, pos, face, walk=walk)


def bone_w(rig, b, f):
    sc.frame_set(f); bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones[b].tail


OFF = (9, 9)
S = SHOTS
KWIN = (-1.75, 1.95)
# shot 1: Klaus at the window (back to us), catches the falling tree behind him without looking
mo(prig, 'k_window_catch', S[1][0], S[1][1], KWIN, 90)
M.stand(mrig, S[3][0] - 1, 1, OFF, 0)
# shot 2: wedding photo insert (Klaus holds still off camera)
M.stand(prig, S[2][1] - S[2][0] + 1, S[2][0], KWIN, -80, seed=2)
# shot 3: Petra walks in from the door side and asks; Klaus by the tree answers
KT = (-1.25, 1.45)
mo(prig, 'k_idle_talk', S[3][0], S[3][1], KT, -45)
mo(mrig, 'p_walk_talk', S[3][0], S[3][1], (1.4, 1.3), 195, walk=True)
# shot 4: Klaus taped to the tree, hugging it
KH = (TP.x, TP.y - 0.42)
mo(prig, 'k_hug_tree', S[4][0], S[4][1], KH, 90)
M.stand(mrig, S[4][1] - S[4][0] + 1, S[4][0], OFF, 0)
# shot 5: Lametta
PP = (0.55, 0.95)
mo(mrig, 'p_idle_arms', S[5][0], S[5][1], PP, 160)
KL = (TP.x - 0.55, TP.y - 0.35)
mo(prig, 'k_lametta', S[5][0], S[5][1], KL, 35)
# shot 6: "Christkind!" -> Klaus walks to the door and tapes an X over it
DOORF = Vector(((DOOR_X0 + DOOR_X1) / 2, BACK - 0.55, 0))
d6 = math.degrees(math.atan2(DOORF.y - 1.45, DOORF.x - 0.2))
mo(prig, 'k_tape_door', S[6][0], S[6][1], (DOORF.x - 0.1, BACK - 1.05), 90, walk=True)
mo(mrig, 'p_idle_arms', S[6][0], S[6][1], PP, 170)
# shot 7: he walks away; tape on his shoe drags the room after him
K7 = (1.7, -0.15)
mo(prig, 'k_walk_away', S[7][0], S[7][1], K7, 180, walk=True)
M.stand(mrig, S[7][1] - S[7][0] + 1, S[7][0], OFF, 0)
# shot 8: Petra gives the gift, Klaus opens it: super glue
K8, P8 = (-0.7, 0.45), (0.1, 0.45)
gift_t = (S[8][1] - S[8][0]) // 3
mo(mrig, 'p_give_gift', S[8][0], S[8][1], P8, 180)
M.stand(prig, gift_t, S[8][0], K8, 0, seed=8)
mo(prig, 'k_open_gift', S[8][0] + gift_t, S[8][1], K8, -10)
# shot 9: lament, Petra tapes his mouth
mo(prig, 'k_lament', S[9][0], S[9][1], K8, -10)
mo(mrig, 'p_tape_mouth', max(S[9][0], F(T(12)) - 60), S[9][1], P8, 180)
if F(T(12)) - 60 > S[9][0]:
    M.stand(mrig, F(T(12)) - 60 - S[9][0], S[9][0], P8, 180, seed=9)
# shot 10: Petra slaps the camera
mo(mrig, 'p_slap_camera', S[10][0], S[10][1], (0.0, 0.25), -90)
M.stand(prig, S[10][1] - S[10][0] + 1, S[10][0], K8, -60, seed=10)

# ---------------------------------------------------------------- the tree: falls in shot 1 into Klaus' hand
fc = S[1][0] + int((S[1][1] - S[1][0]) * 0.62)
hand = bone_w(prig, 'RightHand', fc)
v = hand - TP
ang = math.atan2(math.hypot(v.x, v.y), max(0.2, v.z))          # how far the top must tip to reach the hand
axis = Vector((0, 0, 1)).cross(Vector((v.x, v.y, 0))).normalized()   # tip the top toward Klaus
tree.rotation_mode = 'QUATERNION'
for f in range(0, S[1][1] + 2, 2):
    u = max(0.0, min(1.0, (f - (fc - 26)) / 26.0))
    a_ = ang * u * u if f < fc else ang + math.radians(2.5) * math.sin((f - fc) / 3.0) * math.exp(-(f - fc) / 8.0)
    tree.rotation_quaternion = Quaternion(axis, a_); tree.keyframe_insert('rotation_quaternion', frame=f)
tree.rotation_quaternion = Quaternion(); tree.keyframe_insert('rotation_quaternion', frame=S[2][0])

# ---------------------------------------------------------------- tape props
def ring(c, rx, ry, z, w=0.06, name='ring'):
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.02, major_segments=40, minor_segments=6, location=(c[0], c[1], z))
    o = bpy.context.object; o.name = name; o.scale = (rx, ry, w * 2.5); o.data.materials.append(TAPE); return o

# shot 4: rings around Klaus + tree
hug = [ring(((KH[0] + TP.x) / 2, (KH[1] + TP.y) / 2), 0.55, 0.45, z) for z in (0.75, 1.05, 1.3, 1.55)]
vis(hug, [S[4]])
# shot 5: lametta = thin strips hanging on the tree, appearing one by one
lam = []
for k in range(14):
    a = random.uniform(-1.2, 1.9); z = random.uniform(0.7, 1.7); r = 0.62 * (1 - (z - 0.45) / 1.7) + 0.05
    p = TP + Vector((r * math.cos(a), -abs(r * math.sin(a)) - 0.05, z))
    o = strip(p, p + Vector((0, -0.01, -random.uniform(0.25, 0.45))), 0.03, name='lametta'); lam.append(o)
    f0 = F(T(6)) - 30 + k * 3
    vis(o, [(f0, S[5][1])])
# shot 6: the door X grows while he works
fx0 = S[6][0] + int((S[6][1] - S[6][0]) * 0.4)
dx = [strip((DOOR_X0 + 0.05, BACK - 0.07, 0.2), (DOOR_X1 - 0.05, BACK - 0.07, 2.0), 0.07, grow=(fx0, fx0 + 26), name='doorx1'),
      strip((DOOR_X1 - 0.05, BACK - 0.07, 0.2), (DOOR_X0 + 0.05, BACK - 0.07, 2.0), 0.07, grow=(fx0 + 30, fx0 + 56), name='doorx2')]
vis(dx, [(fx0, 99999)])
# shot 7: the drag chain behind his right foot
CH = bpy.data.materials.new('chair'); CH.use_nodes = True; CH.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.35, 0.2, 0.1, 1)
chair = bpy.data.objects.new('chair', None); sc.collection.objects.link(chair)
for loc, size in (((0, 0, 0.45), (0.45, 0.45, 0.05)), ((0, 0.2, 0.75), (0.45, 0.05, 0.6))) + tuple((((sx * 0.2, sy * 0.2, 0.22), (0.04, 0.04, 0.45))) for sx in (-1, 1) for sy in (-1, 1)):
    b_ = box('ch', loc, size, CH); b_.parent = chair
lampo = bpy.data.objects.new('lampo', None); sc.collection.objects.link(lampo)
prim('cylinder', 'lp', (0, 0, 0.8), mat('lpole', (0.15, 0.15, 0.15), metal=0.8), lampo, radius=0.02, depth=1.6)
prim('cone', 'ls', (0, 0, 1.65), mat('shade', (0.95, 0.85, 0.6), emit=0.6), lampo, radius1=0.25, radius2=0.12, depth=0.3)
chain = [tree, chair, lampo]
vis([chair, lampo] + [c for c in chair.children] + [c for c in lampo.children], [S[7]])
links = [strip((0, 0, 0), (1, 0, 0), 0.05, name='drag%d' % i) for i in range(3)]
vis(links, [S[7]])
base_t = TP.copy()
for f in range(S[7][0], S[7][1] + 1, 2):
    foot = bone_w(prig, 'RightFoot', f); foot.z = 0.03
    prev = foot; delay = 0
    for i, o in enumerate(chain):
        delay += 22
        fb = max(S[7][0], f - delay)
        pf = bone_w(prig, 'Hips', fb); tgt = Vector((pf.x + 0.9 * (i + 1), pf.y + 0.15, 0)) if f - delay > S[7][0] else (base_t if o is tree else Vector((1.0 + 0.8 * i, 1.6, 0)))
        o.location = tgt; o.keyframe_insert('location', frame=f)
        if o is tree:
            o.rotation_quaternion = Quaternion((0, 1, 0), math.radians(4 * math.sin(f / 4))); o.keyframe_insert('rotation_quaternion', frame=f)
        else:
            o.rotation_euler = (0, 0, 0.15 * math.sin(f / 5 + i)); o.keyframe_insert('rotation_euler', frame=f)
        bpy.context.view_layer.update()
        p1 = Vector((o.location.x, o.location.y, 0.08))
        L_ = links[i]; d = p1 - prev
        L_.location = prev; L_.rotation_quaternion = d.to_track_quat('X', 'Z'); L_.scale = (max(0.01, d.length), 1, 1)
        L_.keyframe_insert('location', frame=f); L_.keyframe_insert('rotation_quaternion', frame=f); L_.keyframe_insert('scale', frame=f)
        prev = p1
tree.location = TP; tree.keyframe_insert('location', frame=S[8][0]); tree.rotation_quaternion = Quaternion(); tree.keyframe_insert('rotation_quaternion', frame=S[8][0])

# shot 8: gift box (Petra's hands -> Klaus' hands), glue tube in Klaus' right hand
def in_hand(o, rig, bone='RightHand', off=(0, 0.08, 0.03)):
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone; o.location = off

gb = prim('cube', 'giftbox', (0, 0, 0), mat('gpaper', (0.8, 0.05, 0.08)), size=0.14)
gb2 = prim('cube', 'giftbox2', (0, 0, 0), bpy.data.materials['gpaper'], size=0.14)
in_hand(gb, mrig); in_hand(gb2, prig)
hand_over = S[8][0] + gift_t
vis(gb, [(S[8][0], hand_over)]); vis(gb2, [(hand_over + 1, hand_over + 30)])
tube = prim('cylinder', 'tube', (0, 0, 0), mat('tube', (0.92, 0.92, 0.9), rough=0.35), radius=0.022, depth=0.15)
cap = prim('cone', 'cap', (0, 0, 0.095), mat('cap', (0.85, 0.05, 0.05)), radius1=0.022, radius2=0.005, depth=0.045); cap.parent = tube
bpy.ops.object.text_add(location=(0.0, -0.023, -0.03), rotation=(math.radians(90), math.radians(90), 0)); tx = bpy.context.object
tx.data.body = 'KLEBER'; tx.data.size = 0.024; tx.data.align_x = 'CENTER'; tx.data.materials.append(bpy.data.materials['cap']); tx.parent = tube
in_hand(tube, prig, off=(0, 0.07, 0.02)); vis([tube, cap, tx], [(hand_over + 31, S[9][0] + 20)])
# shot 9: tape across Klaus' mouth
mt = prim('cube', 'mouthtape', (0, 0, 0), TAPE, size=1); mt.scale = (0.12, 0.004, 0.035)
mt.parent = prig; mt.parent_type = 'BONE'; mt.parent_bone = 'Head'; mt.location = (0, -0.02, -0.1); mt.rotation_euler = (0, 0, 0)
vis(mt, [(F(T(12)) - 8, 99999)])

# ---------------------------------------------------------------- faces and mouths
try:
    M.face(papa, 0, eye_left_slit=0.35, eye_right_slit=0.35)
    M.face(papa, hand_over + 30, eyebrows_left_inner_up=0.0, eyebrows_right_inner_up=0.0)
    M.face(papa, hand_over + 40, eyebrows_left_inner_up=0.8, eyebrows_right_inner_up=0.8)
    M.face(mama, 0, eyebrows_left_down=0.6, eyebrows_right_down=0.6, mouth_depression=0.4)
    for ln in LN[:-1]:
        M.talk(papa if ln['who'] == 'Klaus' else mama, ln['t'] + 0.05, ln['t'] + ln['dur'] - 0.1)
except Exception as e:
    print('FACE FAIL', e)

# ---------------------------------------------------------------- cameras (one per shot, some move)
def headpos(rig, f):
    return bone_w(rig, 'Head', f)

CAMS = {}
CAMS[1] = ((-1.0, -1.2, 1.55), (-1.25, 1.9, 1.2), 24, None)
CAMS[3] = ((-0.2, -2.0, 1.55), (0.0, 1.3, 1.1), 22, None)
CAMS[4] = ((-1.4, 0.6, 1.6), (TP.x, TP.y - 0.2, 1.3), 26, None)
CAMS[5] = ((-0.3, -0.9, 1.55), (TP.x, 1.6, 1.25), 24, None)
CAMS[6] = ((1.5, -0.9, 1.95), (2.0, 2.2, 1.1), 24, None)
CAMS[7] = ((0.3, -2.6, 1.7), (0.2, 0.9, 0.7), 20, None)
CAMS[8] = ((-0.3, -1.5, 1.6), (-0.3, 0.45, 1.35), 30, ('push', 55))
CAMS[9] = ((-0.35, -1.3, 1.6), (-0.3, 0.45, 1.45), 32, None)
CAMS[10] = ((-0.2, -1.7, 1.45), (-0.2, 0.3, 1.35), 26, None)
cams = {}
for k in range(1, 11):
    if k == 2:
        continue
    p, look, lens, mv = CAMS[k]
    bpy.ops.object.camera_add(location=p); c = bpy.context.object; c.name = 'cam%d' % k
    c.rotation_euler = (Vector(look) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; cams[k] = c
    if mv and mv[0] == 'push':
        c.data.lens = lens; c.data.keyframe_insert('lens', frame=hand_over + 30); c.data.lens = mv[1]; c.data.keyframe_insert('lens', frame=F(T(10)) + 10)
    sc.timeline_markers.new('S%d' % k, frame=SHOTS[k][0]).camera = c
# shot 2: the wedding photo on the wall (left half fine, Klaus' half upside down, taped)
wp = A + '/wedding.jpg'
bpy.ops.object.camera_add(location=(3.15 - 0.9, 0.4, 1.55)); c2 = bpy.context.object; c2.name = 'cam2'
c2.rotation_euler = (Vector((3.15, 0.4, 1.55)) - c2.location).to_track_quat('-Z', 'Y').to_euler(); c2.data.lens = 40; cams[2] = c2
c2.location.x -= 0.0; c2.keyframe_insert('location', frame=S[2][0]); c2.location.x += 0.25; c2.keyframe_insert('location', frame=S[2][1])
sc.timeline_markers.new('S2', frame=SHOTS[2][0]).camera = c2
if os.path.exists(wp):
    img = bpy.data.images.load(wp); ar = img.size[0] / max(1, img.size[1])
    for half, rot in ((0, 0), (1, 180)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(3.15 - 0.03, 0.4 + (half - 0.5) * 0.3 * ar, 1.55), rotation=(math.radians(90), 0, math.radians(-90)))
        o = bpy.context.object; o.scale = (0.3 * ar, 0.6, 1)
        m = bpy.data.materials.new('wed%d' % half); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = img
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (0.5, 1, 1); mp.inputs['Location'].default_value = (0.5 * half, 0, 0)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t_.inputs['Vector']); nt.links.new(t_.outputs['Color'], b.inputs['Base Color'])
        o.data.materials.append(m)
        if rot:
            o.rotation_euler[1] += math.radians(180)
    box('wframe', (3.15 - 0.015, 0.4, 1.55), (0.02, 0.6 * ar + 0.08, 0.68), WOOD)
    strip((3.15 - 0.05, 0.4 - 0.02, 1.2), (3.15 - 0.05, 0.4 + 0.02, 1.9), 0.07, name='wedtape')

sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', '12')); sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, int(os.environ.get('PCT', '50'))
sc.view_settings.view_transform = 'AgX'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
OUT = M.OUT
if os.environ.get('STILLS'):
    st = os.environ['STILLS']
    for f in ([(x + y) // 2 for k, (x, y) in SHOTS.items() if k != 2] if st == 'auto' else [int(x) for x in st.split(',')]):
        sc.frame_set(f); sc.camera = cams[next(k for k, (a, b) in SHOTS.items() if a <= f <= b)]
        sc.render.filepath = OUT + '/still_%04d' % f
        bpy.ops.render.render(write_still=True)
else:
    sh = os.environ.get('SHOT')
    for k in ([int(sh)] if sh else [k for k in SHOTS if k != 2]):
        if k == 2:
            continue
        a, b = SHOTS[k]; sc.frame_start, sc.frame_end = a, b; sc.camera = cams[k]
        sc.render.filepath = OUT + '/f_'
        bpy.ops.render.render(animation=True)
print('EP1 OK')
