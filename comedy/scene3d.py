"""Blender renderer for PANZERTAPE PAPA (run: blender -b -P scene3d.py -- ep.json timeline.json outdir [still]).
Quaternius CC0 mannequin (Universal Animation Library) dressed per character + photo face on the head (eene_roochen look),
a living room built from boxes, duct-tape strips that grow when Jens tapes something, workbench render (fast on CPU)."""
import bpy, bmesh, os, sys, glob, json, math
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:]
EP = json.load(open(argv[0])); TL = json.load(open(argv[1])); OUT = argv[2]; STILL = len(argv) > 3
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24
W_, H_ = (540, 960) if STILL else (1080, 1920)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

TEXDIR = os.path.join(HERE, 'tex')
def texfor(name):
    n = name.lower()
    for k, keys in (('floor', ('floor', 'plank')), ('wall', ('wall', 'stripe')), ('sofa', ('sofa',)), ('carpet', ('rug',))):
        if any(w in n for w in keys): return k
    return None

def mat(name, col, img=None, rough=0.8, metal=0.0, tex='auto', scale=2.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    m.diffuse_color = (*col, 1); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    m.roughness = rough; m.metallic = metal
    tk = texfor(name) if tex == 'auto' else tex
    tp = os.path.join(TEXDIR, f'{tk}.png') if tk else None
    if tp and os.path.exists(tp) and not img:            # pixelated photo texture tinted with the colour (PS1 look)
        nt = m.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tp); t.interpolation = 'Closest'; t.projection = 'BOX'; t.projection_blend = 0.1
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
        nt.links.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = tuple(min(1, c * 1.8) for c in col) + (1,)
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    if img:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img)
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color']); m.node_tree.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        m.blend_method = 'CLIP'; m.alpha_threshold = 0.5
    return m

def box(name, loc, size, col, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); o.data.materials.append(mat(name, col))
    if parent: o.parent = parent
    return o

def cyl(name, loc, r, d, col, verts=16, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d, location=loc)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat(name, col)); return o

# ------------------------------------------------------------------ room
GREY = (0.55, 0.57, 0.6)
box('floor', (0, 0, -0.05), (6.4, 8, 0.1), (0.42, 0.28, 0.17))
for i in range(12): box(f'plank{i}', (-3.2 + i * 0.55, 0, 0.002), (0.02, 8, 0.004), (0.33, 0.21, 0.12))
pivot = bpy.data.objects.new('wallpivot', None); sc.collection.objects.link(pivot); pivot.location = (0, 2.0, 0)
wall = box('backwall', (0, 2.05, 1.5), (6.4, 0.1, 3.0), (0.78, 0.7, 0.52)); wall.parent = pivot; wall.location = (0, 0.05, 1.5)
for i in range(16):
    s_ = box(f'stripe{i}', (-3.0 + i * 0.4, -0.006, 1.5), (0.12, 0.01, 3.0), (0.72, 0.62, 0.45)); s_.parent = pivot; s_.location = (-3.0 + i * 0.4, -0.006, 1.5)
win = box('window', (1.6, -0.01, 1.85), (1.2, 0.02, 0.9), (0.12, 0.16, 0.3)); win.parent = pivot; win.location = (1.6, -0.012, 1.85)
for dx, dz, sx, sz in ((0, 0.47, 1.3, 0.06), (0, -0.47, 1.3, 0.06), (0.62, 0, 0.06, 1.0), (-0.62, 0, 0.06, 1.0), (0, 0, 0.04, 0.9)):
    f_ = box('wframe', (0, 0, 0), (sx, 0.04, sz), (0.95, 0.95, 0.92)); f_.parent = pivot; f_.location = (1.6 + dx, -0.03, 1.85 + dz)
box('ceiling', (0, 0, 3.02), (6.4, 8, 0.05), (0.9, 0.88, 0.8)); box('leftwall', (-3.2, 0, 1.5), (0.1, 8, 3.0), (0.74, 0.66, 0.5))
box('rightwall_a', (3.2, -1.6, 1.5), (0.1, 4.8, 3.0), (0.74, 0.66, 0.5)); box('rightwall_b', (3.2, 1.75, 1.5), (0.1, 0.5, 3.0), (0.74, 0.66, 0.5))
box('rightwall_top', (3.2, 0.9, 2.6), (0.1, 1.2, 0.8), (0.74, 0.66, 0.5)); box('doorframe', (3.17, 0.9, 1.1), (0.06, 1.3, 2.2), (0.95, 0.95, 0.92))
box('hall', (4.5, 0.9, 1.1), (0.1, 1.4, 2.2), (0.55, 0.5, 0.42))
door = box('door', (3.2, 0.9, 1.05), (0.06, 1.1, 2.1), (0.5, 0.32, 0.18))
# outside (seen when the wall falls): snowy night
box('night', (0, 6.5, 2.5), (20, 0.1, 9), (0.05, 0.07, 0.18)); box('snow', (0, 4.5, -0.02), (20, 5, 0.05), (0.9, 0.92, 0.95))
for i in range(5): box(f'house{i}', (-6 + i * 3, 6.2, 1.3), (2.2, 0.3, 2.6 + (i % 2) * 0.8), (0.25, 0.22, 0.3))
for i in range(5):
    for j in range(2): box(f'hw{i}{j}', (-6.5 + i * 3 + j * 0.9, 6.0, 1.6), (0.4, 0.05, 0.5), (0.95, 0.8, 0.35))
# furniture
box('sofa_seat', (-0.5, -0.65, 0.22), (1.0, 0.8, 0.44), (0.35, 0.42, 0.3)); box('sofa_back', (-0.5, -0.25, 0.55), (1.0, 0.2, 0.9), (0.32, 0.38, 0.27))
box('sofa_armL', (-1.05, -0.65, 0.35), (0.14, 0.8, 0.7), (0.32, 0.38, 0.27)); box('sofa_armR', (0.05, -0.65, 0.35), (0.14, 0.8, 0.7), (0.32, 0.38, 0.27))
SOFA = [o for o in bpy.data.objects if o.name.startswith('sofa')]
lampb = cyl('lamp_pole', (2.7, 1.55, 0.9), 0.025, 1.8, (0.2, 0.2, 0.2)); cyl('lamp_shade', (2.7, 1.55, 1.85), 0.28, 0.35, (0.95, 0.85, 0.6), 20, 0.16)
box('tvtable', (-2.6, -1.2, 0.3), (0.5, 1.2, 0.6), (0.3, 0.2, 0.12)); box('tv', (-2.55, -1.2, 0.9), (0.12, 1.1, 0.65), (0.05, 0.05, 0.06))
for i, c in enumerate([(0.75, 0.1, 0.1), (0.1, 0.4, 0.7), (0.85, 0.7, 0.1)]): box(f'gift{i}', (-0.9 + i * 0.35, 1.5 - i * 0.1, 0.12), (0.28, 0.28, 0.24), c)
# Christmas tree (pivot at the base, falls toward the camera)
tree = bpy.data.objects.new('tree', None); sc.collection.objects.link(tree)
tree.location = (-1.55, 1.45, 0)
def tpart(o): o.parent = tree; o.location = Vector(o.location) - Vector((-1.55, 1.45, 0)); return o
tpart(cyl('trunk', (-1.55, 1.45, 0.2), 0.07, 0.4, (0.35, 0.2, 0.1)))
for k, (z, r, d) in enumerate([(0.62, 0.6, 0.7), (1.12, 0.46, 0.6), (1.55, 0.32, 0.55)]):
    tpart(cyl(f'cone{k}', (-1.55, 1.45, z), r, d, (0.1, 0.36, 0.17), 10, 0.04))
tpart(cyl('star', (-1.55, 1.45, 1.9), 0.09, 0.05, (1, 0.85, 0.2), 5))
baubles = []
for k, (dx, dy, z, c) in enumerate([(-0.33, -0.25, 0.7, (0.8, 0.1, 0.1)), (0.3, -0.3, 0.6, (0.9, 0.75, 0.1)), (-0.05, -0.4, 1.05, (0.2, 0.3, 0.85)),
                                     (0.25, -0.22, 1.2, (0.8, 0.1, 0.1)), (-0.2, -0.22, 1.42, (0.9, 0.75, 0.1)), (0.1, -0.15, 1.6, (0.85, 0.85, 0.9))]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=(-1.55 + dx, 1.45 + dy, z), segments=12, ring_count=8)
    b_ = bpy.context.object; b_.data.materials.append(mat(f'baub{k}', c, rough=0.3)); tpart(b_); baubles.append(b_)

# ------------------------------------------------------------------ duct tape
TAPE = mat('tape', GREY, rough=0.45, metal=0.3)
def strip(p1, p2, w):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1; L = d.length
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.data.materials.append(TAPE)
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts: v.co.x += 0.5                     # pivot at the start: x 0..1
    bm.to_mesh(o.data); bm.free()
    x = d.normalized(); z0 = Vector((0, -1, 0.15)).normalized()
    if abs(x.dot(z0)) > 0.9: z0 = Vector((0, 0, 1))
    y = z0.cross(x).normalized(); z = x.cross(y)
    mtx = Matrix((x, y, z)).transposed().to_4x4(); o.matrix_world = Matrix.Translation(p1) @ mtx
    o.scale = (L, w, 1); o['L'] = L
    # turn the strip so it lies flat against what it holds (normal roughly toward the camera)
    return o
tape_by_shot = {}
for sh in EP['shots']:
    tape_by_shot[sh['id']] = [strip(*t) for t in sh.get('tape', [])]
# strips that sit on the back wall fall with it
for lst in tape_by_shot.values():
    for o in lst:
        mw = o.matrix_world.copy()
        if mw.translation.y > 1.0: o.parent = pivot; o.matrix_world = mw

# ------------------------------------------------------------------ characters
glb = sorted(glob.glob(os.path.join(HERE, 'assets/**/*.glb'), recursive=True))[0]
bpy.ops.import_scene.gltf(filepath=glb)
A0 = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); M0 = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == A0]
for a in bpy.data.actions:
    for fc in a.fcurves:
        if not fc.modifiers: fc.modifiers.new('CYCLES')
ACT = {a.name.replace('_Rig', ''): a for a in bpy.data.actions}
def act(n): return ACT.get(n) or next((a for k, a in ACT.items() if k.startswith(n)), ACT['Idle_Loop'])
# clothes: which bone moves a vertex decides shirt / trousers / skin / shoes (4 material slots, per object)
for me in M0:
    gname = {g.index: g.name.lower() for g in me.vertex_groups}
    def part(v):
        best = max(v.groups, key=lambda g: g.weight, default=None); n = gname.get(best.group, '') if best else ''
        if any(k in n for k in ('hand', 'finger', 'thumb', 'palm', 'head', 'neck', 'jaw', 'eye')): return 2
        if any(k in n for k in ('foot', 'toe')): return 3
        if any(k in n for k in ('thigh', 'shin', 'leg', 'hips', 'pelvis')): return 1
        return 0
    vp = [part(v) for v in me.data.vertices]
    # remove the bald mannequin skull: the photo face is the head
    bm = bmesh.new(); bm.from_mesh(me.data); bm.verts.ensure_lookup_table()
    dl = layer = bm.verts.layers.deform.active
    kill = []
    for v in bm.verts:
        g = v[dl] if dl else {}
        if g:
            gi, w = max(g.items(), key=lambda t: t[1])
            if 'head' in gname.get(gi, '') and w > 0.5: kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me.data); bm.free()
    vp = [part(v) for v in me.data.vertices]
    me.data.materials.clear()
    for k in range(4): me.data.materials.append(mat(f'base{k}', (0.5, 0.5, 0.5)))
    for poly in me.data.polygons:
        ps = [vp[i] for i in poly.vertices]; poly.material_index = max(set(ps), key=ps.count)
bone = lambda arm, *keys: next((b.name for b in arm.data.bones if all(k in b.name.lower() for k in keys)), None)
CH = {}
for name, look in EP['cast'].items():
    arm = A0.copy(); arm.data = A0.data; sc.collection.objects.link(arm); arm.name = name
    arm.animation_data_create(); arm.animation_data.action = act('Idle_Loop'); arm.scale = (look['size'],) * 3
    for m0 in M0:
        me = m0.copy(); sc.collection.objects.link(me); me.parent = arm
        for md in me.modifiers:
            if md.type == 'ARMATURE': md.object = arm
        for k, slot in enumerate(me.material_slots):
            slot.link = 'OBJECT'
            slot.material = mat(f'{name}{k}', [look['shirt'], look['pants'], (0.86, 0.64, 0.52), (0.08, 0.06, 0.05)][k],
                                tex=['knit', 'cord', None, 'leather'][k], scale=6.0)
    # photo face on the head (in front of the bald mannequin head)
    sc.frame_set(1); bpy.context.view_layer.update()
    hb = bone(arm, 'head'); pb = arm.pose.bones[hb]
    hw = arm.matrix_world @ ((pb.head + pb.tail) / 2)
    img = os.path.join(HERE, 'cast', f'{name}.png')
    if os.path.exists(img):
        im = bpy.data.images.load(img); ar = im.size[0] / max(1, im.size[1])
        bpy.ops.mesh.primitive_plane_add(size=1); fp = bpy.context.object; fp.name = f'{name}_face'
        fp.data.materials.append(mat(f'{name}face', (1, 1, 1), img=img, rough=0.9))
        fh = 0.33 * look['size']
        fp.matrix_world = Matrix.Translation(hw + Vector((0, -0.13 * look['size'], 0.015))) @ Euler((math.radians(90), 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((fh * ar, fh, 1, 1))
        mw = fp.matrix_world.copy(); fp.parent = arm; fp.parent_type = 'BONE'; fp.parent_bone = hb; fp.matrix_world = mw
        print('FACE', name, tuple(round(x, 2) for x in fp.matrix_world.translation), im.size, flush=True)
    else: print('NOFACE', name, img, flush=True)
    roll = None
    if name == 'jens':                                 # the duct tape roll in his right hand + the gift ball
        hand = bone(arm, 'hand', 'r') or bone(arm, 'hand'); ph = arm.pose.bones[hand]
        bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.03, major_segments=20, minor_segments=8)
        roll = bpy.context.object; roll.data.materials.append(TAPE)
        roll.matrix_world = Matrix.Translation(arm.matrix_world @ ph.tail)
        mw = roll.matrix_world.copy(); roll.parent = arm; roll.parent_type = 'BONE'; roll.parent_bone = hand; roll.matrix_world = mw
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.24, subdivisions=2); ball = bpy.context.object; ball.data.materials.append(TAPE)
        chest = bone(arm, 'spine.003') or bone(arm, 'spine'); pc = arm.pose.bones[chest]
        ball.matrix_world = Matrix.Translation(arm.matrix_world @ pc.head + Vector((0, -0.34, -0.3)))
        mw = ball.matrix_world.copy(); ball.parent = arm; ball.parent_type = 'BONE'; ball.parent_bone = chest; ball.matrix_world = mw
        CH['ball'] = ball
    phone = None
    if name == 'lea':
        lh = bone(arm, 'hand', 'l') or bone(arm, 'hand'); pl_ = arm.pose.bones[lh]
        phone = box('phone', (0, 0, 0), (0.08, 0.015, 0.15), (0.05, 0.05, 0.07))
        phone.matrix_world = Matrix.Translation(arm.matrix_world @ pl_.tail) @ Matrix.Diagonal((0.04, 0.008, 0.075, 1)); mw = phone.matrix_world.copy()
        phone.parent = arm; phone.parent_type = 'BONE'; phone.parent_bone = lh; phone.matrix_world = mw
    CH[name] = dict(arm=arm, roll=roll, phone=phone)
for o in [A0] + M0: o.hide_render = True; o.location.z = -50

# ------------------------------------------------------------------ camera, light, render
cam_t = bpy.data.objects.new('camtarget', None); sc.collection.objects.link(cam_t)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
c_ = cam.constraints.new('TRACK_TO'); c_.target = cam_t; c_.track_axis = 'TRACK_NEGATIVE_Z'; c_.up_axis = 'UP_Y'
sc.render.engine = 'BLENDER_EEVEE_NEXT'
try: sc.eevee.taa_render_samples = 16
except Exception: pass
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.55, 0.6, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.6
bpy.ops.object.light_add(type='AREA', location=(0.3, -1.0, 2.9)); _l = bpy.context.object; _l.data.energy = 380; _l.data.size = 4; _l.data.color = (1, 0.92, 0.8)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(25))); bpy.context.object.data.energy = 1.2
sh_ = sc.display.shading
sh_.light = 'STUDIO'; sh_.color_type = 'TEXTURE'; sh_.show_shadows = True; sh_.shadow_intensity = 0.45; sh_.show_cavity = True
sh_.cavity_type = 'BOTH'; sh_.show_specular_highlight = True
sc.display.light_direction = (0.45, -0.55, 0.7)
sc.display.render_aa = '5' if not STILL else 'FXAA'
sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.fps = FPS
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'AgX'

def kv(v, u):
    if isinstance(v, list) and v and isinstance(v[0], list):
        for k in range(len(v) - 1, -1, -1):
            if u >= v[k][0]:
                if k == len(v) - 1 or not isinstance(v[k][1], (list, tuple)): return v[k][1]
                a, b = v[k], v[k + 1]; t = min(1, (u - a[0]) / max(1e-6, b[0] - a[0])); return [x + (y - x) * t for x, y in zip(a[1], b[1])]
        return v[0][1]
    return v
ease = lambda t: t * t * (3 - 2 * t)

def state(sh, u, gf):
    ids = [s['id'] for s in EP['shots']]; k = ids.index(sh['id'])
    for i, s in enumerate(EP['shots']):                 # tape: earlier shots full, this shot growing, later hidden
        for j, o in enumerate(tape_by_shot[s['id']]):
            if i < k: g = 1
            elif i > k: g = 0
            else:
                n = len(tape_by_shot[s['id']]); a = 0.05 + 0.85 * j / max(1, n); g = min(1, max(0, (u - a) / (0.7 / max(1, n))))
            o.hide_render = g <= 0.001; o.scale.x = max(0.001, o['L'] * g)
    # tree / wall
    t = sh.get('tree', 'up'); tree.rotation_euler = (0, 0, 0); pivot.rotation_euler = (0, 0, 0)
    if t == 'falls': tree.rotation_euler.x = math.radians(82) * ease(min(1, u / 0.1)) ** 2
    elif t == 'down': tree.rotation_euler.x = math.radians(82)
    elif t == 'wallfalls':
        a = min(1, max(0, (u - 0.3) / 0.25)); ang = 90 * a ** 2
        if a >= 1: ang = 90 - 4 * abs(math.sin((u - 0.55) * 30)) * math.exp(-(u - 0.55) * 12)
        pivot.rotation_euler.x = math.radians(ang)
    elif t == 'gone': pivot.rotation_euler.x = math.radians(90)
    for j, b in enumerate(baubles):
        b.hide_render = not sh.get('baubles') and sh['id'] != 's7'
        if sh['id'] == 's7': b.hide_render = u < 0.1 + 0.13 * j
    door.rotation_euler.z = math.radians(80) if sh.get('door') else 0
    door.location = (3.2, 0.9 - (0.5 if sh.get('door') else 0), 1.05)
    for n, c in CH.items():
        if n == 'ball': continue
        cs = sh['chars'].get(n); arm = c['arm']
        vis = cs is not None
        for o in [arm] + list(arm.children): o.hide_render = not vis
        if not vis: arm.location = (0, 0, -50); continue
        p = kv(cs['pos'], u); arm.location = (p[0], p[1], 0.0)
        arm.rotation_euler = (0, 0, math.radians(cs.get('rot', 0)))
        arm.animation_data.action = act(kv(cs['act'], u))
        if c['roll']: c['roll'].hide_render = not cs.get('tape_hand')
        if c['phone']: c['phone'].hide_render = not cs.get('phone')
        if n == 'jens': CH['ball'].hide_render = not cs.get('ball')
    for o in SOFA: o.hide_render = False
    cm = sh['cam']; L0 = Vector(cm['loc']); T0 = Vector(cm['at'])
    push = 0.06 if not sh.get('insert') else 0.12
    cam.location = L0 + (T0 - L0).normalized() * push * u * (T0 - L0).length
    wob = Vector((math.sin(gf * 0.07) * 0.006, 0, math.sin(gf * 0.05 + 1) * 0.005))   # tiny handheld drift
    cam_t.location = T0 + wob; cam.data.lens = cm.get('lens', 35)

frames_done = 0
for sh in EP['shots']:
    n = TL['frames'][sh['id']]; d = os.path.join(OUT, sh['id']); os.makedirs(d, exist_ok=True)
    rng = [n // 2] if STILL else range(n)
    for f in rng:
        u = f / max(1, n - 1); gf = frames_done + f
        state(sh, u, gf); sc.frame_set(gf + 1)
        sc.render.filepath = os.path.join(d, f'{f:05d}.jpg'); bpy.ops.render.render(write_still=True)
    frames_done += n
    print('shot', sh['id'], n, flush=True)
