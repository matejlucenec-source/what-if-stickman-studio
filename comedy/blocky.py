"""PANZERTAPE PAPA – blocky (Minecraft-like) look. Everything is cubes: rigid limbs, pixel-art faces that change
expression, pixel textures. Fully procedural, so every motion is exactly where the story needs it.
Run: blender -b -P blocky.py -- <out_dir>   env STILLS=f1,f2 | SHOT=n
"""
import bpy, sys, os, math, random
from mathutils import Vector, Euler
import numpy as np

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
TEX = os.path.join(OUT, '_tex'); os.makedirs(TEX, exist_ok=True)
FPS = 24
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS


# ------------------------------------------------------------ pixel textures
def save_px(name, arr):
    """arr: HxWx3 uint8 pixel art -> png (nearest filtering in material)"""
    from PIL import Image
    p = os.path.join(TEX, name + '.png'); Image.fromarray(arr).save(p); return p


def px_mat(name, arr):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.85
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(save_px(name, arr)); im.interpolation = 'Closest'
    nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    return m


def col_mat(name, c, rough=0.8, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    return m


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def noise_tile(base, var=14, n=16, seed=0):
    rng = np.random.default_rng(seed); a = np.zeros((n, n, 3), np.int16)
    a[:] = hexc(base); a += rng.integers(-var, var + 1, (n, n, 1))
    return np.clip(a, 0, 255).astype(np.uint8)


def planks(n=16):
    a = noise_tile('#9a6a3e', 10, n, 1)
    for y in range(0, n, 4):
        a[y, :] = hexc('#6e4826')
    for y in range(0, n, 4):
        a[y:y + 4, (y * 5) % n] = hexc('#6e4826')
    return a


# faces: 8x8 pixel art on the head's front, one material per expression, swapped over time
SKIN, SKIN_D = hexc('#e0ac7e'), hexc('#c48a5c')


def face_px(kind, hair, beard=None, brows='#3b2a1a'):
    a = np.zeros((8, 8, 3), np.uint8); a[:] = SKIN
    a[0:2, :] = hexc(hair); a[2, 0] = a[2, 7] = hexc(hair)
    W, P, B = (245, 245, 245), (40, 30, 30), hexc(brows)
    eyes = {'neutral': (3, 4), 'deadpan': (4, 4), 'angry': (3, 4), 'shock': (3, 5), 'talk': (4, 4)}
    if kind in ('deadpan', 'talk'):       # half-closed, bored eyes
        a[3, 1:3] = B; a[3, 5:7] = B; a[4, 1] = W; a[4, 2] = P; a[4, 5] = W; a[4, 6] = P
    elif kind == 'shock':
        a[2, 1:3] = B; a[2, 5:7] = B; a[3:5, 1] = W; a[3:5, 2] = P; a[3:5, 5] = W; a[3:5, 6] = P
    elif kind == 'angry':
        a[3, 1] = B; a[3, 2] = B; a[2, 2] = B; a[3, 5] = B; a[3, 6] = B; a[2, 5] = B
        a[4, 1] = W; a[4, 2] = P; a[4, 5] = W; a[4, 6] = P
    else:
        a[3, 1:3] = B; a[3, 5:7] = B; a[4, 1] = W; a[4, 2] = P; a[4, 5] = W; a[4, 6] = P
    a[5, 3:5] = SKIN_D                               # nose
    if beard:
        a[6, 1:7] = hexc(beard)                       # moustache
    mouth = {'neutral': [(7, 3), (7, 4)], 'deadpan': [(7, 2), (7, 3), (7, 4), (7, 5)], 'talk': [(7, 3), (7, 4)],
             'angry': [(7, 2), (7, 3), (7, 4), (7, 5)], 'shock': [(7, 3), (7, 4)]}[kind]
    for y, x in mouth:
        a[y, x] = (90, 30, 30) if kind in ('talk', 'shock') else (120, 60, 50)
    if kind == 'shock':
        a[6, 3:5] = (90, 30, 30)
    if kind == 'angry':
        a[7, 2] = a[7, 5] = (60, 30, 30)
    return a


def box(name, size, loc=(0, 0, 0), m=None, parent=None, origin=(0, 0, 0)):
    """cube of size (x,y,z); origin offset lets limbs pivot at the shoulder/hip"""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        v.co = Vector((v.co.x * size[0] - origin[0], v.co.y * size[1] - origin[1], v.co.z * size[2] - origin[2]))
    o.location = loc
    if m:
        o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


# ------------------------------------------------------------ characters
class Guy:
    """Minecraft-like person: head 0.5, body 0.5x0.25x0.75, limbs 0.25 wide. Height ~2 units (scaled to 1.8 m)."""
    def __init__(self, name, shirt, pants, hair, beard=None, belly=0.0, s=0.9):
        self.name = name
        self.root = bpy.data.objects.new(name, None); sc.collection.objects.link(self.root); self.root.scale = (s, s, s)
        self.root.rotation_mode = 'XYZ'
        SH, PA = col_mat(name + 'shirt', shirt), col_mat(name + 'pants', pants)
        SK, HA = col_mat(name + 'skin', tuple(c / 255 for c in SKIN)), col_mat(name + 'hair', tuple(c / 255 for c in hexc(hair)))
        self.body = box(name + '_body', (0.5 + belly, 0.28 + belly, 0.75), (0, 0, 1.125), PA, self.root)
        box(name + '_chest', (0.52 + belly, 0.30 + belly, 0.35), (0, 0, 0.2), SH, self.body)    # shirt top
        self.head = box(name + '_head', (0.5, 0.5, 0.5), (0, 0, 0.375), SK, self.body, origin=(0, 0, -0.25))
        box(name + '_hair', (0.54, 0.54, 0.14), (0, 0.02, 0.49), HA, self.head)
        box(name + '_hairb', (0.54, 0.1, 0.3), (0, 0.25, 0.32), HA, self.head)
        self.faces = {}
        for k in ('neutral', 'deadpan', 'talk', 'angry', 'shock'):
            f = box(name + '_face_' + k, (0.44, 0.01, 0.44), (0, -0.255, 0.25), px_mat(name + k, face_px(k, hair, beard)), self.head)
            # UV for the front: map whole texture onto the front quad
            self.faces[k] = f
        self.arms, self.legs = {}, {}
        for side, x in (('L', 0.375 + belly / 2), ('R', -0.375 - belly / 2)):
            a = box(name + '_arm' + side, (0.25, 0.25, 0.75), (x, 0, 0.36), SH, self.body, origin=(0, 0, 0.3))
            box(name + '_hand' + side, (0.25, 0.25, 0.18), (0, 0, -0.6), SK, a)
            self.arms[side] = a
            l = box(name + '_leg' + side, (0.25, 0.25, 0.75), (x * 0.33, 0, -0.375), PA, self.body, origin=(0, 0, 0.375))
            box(name + '_shoe' + side, (0.27, 0.32, 0.12), (0, -0.03, -0.7), col_mat(name + 'shoe', (0.15, 0.1, 0.08)), l)
            self.legs[side] = l
        for f in self.faces.values():
            uv_front(f)
        self.cur = None

    def hand(self, side='R'):
        return self.arms[side].children[0]

    def set_face(self, frame, kind):
        for k, f in self.faces.items():
            f.hide_render = (k != kind); f.keyframe_insert('hide_render', frame=frame)

    def key(self, frame, pos=None, rot=None, arms=None, legs=None, head=None, body=None):
        if pos is not None:
            self.root.location = pos; self.root.keyframe_insert('location', frame=frame)
        if rot is not None:
            self.root.rotation_euler = (0, 0, math.radians(rot)); self.root.keyframe_insert('rotation_euler', frame=frame)
        for side, v in (arms or {}).items():
            self.arms[side].rotation_euler = [math.radians(a) for a in v]; self.arms[side].keyframe_insert('rotation_euler', frame=frame)
        for side, v in (legs or {}).items():
            self.legs[side].rotation_euler = [math.radians(a) for a in v]; self.legs[side].keyframe_insert('rotation_euler', frame=frame)
        if head is not None:
            self.head.rotation_euler = [math.radians(a) for a in head]; self.head.keyframe_insert('rotation_euler', frame=frame)
        if body is not None:
            self.body.rotation_euler = [math.radians(a) for a in body]; self.body.keyframe_insert('rotation_euler', frame=frame)

    def idle(self, f0, f1, pos, rot, look=0.0):
        """standing: tiny breathing sway, arms hang, head looks"""
        for f in range(f0, f1 + 1, 6):
            t = f / FPS
            self.key(f, pos=pos, rot=rot, arms={'L': (0, 0, 2 + 2 * math.sin(t * 2)), 'R': (0, 0, -2 - 2 * math.sin(t * 2))},
                     legs={'L': (0, 0, 0), 'R': (0, 0, 0)}, head=(0, 0, look + 3 * math.sin(t * 0.8)), body=(1.5 * math.sin(t * 1.7), 0, 0))

    def walk(self, f0, f1, p0, p1):
        """Minecraft walk: arms and legs swing opposite, body bobs, faces the direction of travel"""
        d = Vector(p1) - Vector(p0); rot = math.degrees(math.atan2(d.y, d.x)) + 90
        for f in range(f0, f1 + 1, 2):
            u = (f - f0) / max(1, f1 - f0); sw = 38 * math.sin((f - f0) / FPS * 2 * math.pi * 1.6)
            p = Vector(p0).lerp(Vector(p1), u)
            self.key(f, pos=(p.x, p.y, 0.03 * abs(math.sin((f - f0) / FPS * 2 * math.pi * 1.6))), rot=rot,
                     arms={'L': (-sw, 0, 0), 'R': (sw, 0, 0)}, legs={'L': (sw, 0, 0), 'R': (-sw, 0, 0)}, head=(0, 0, 0), body=(0, 0, 0))


def uv_front(o):
    """give the face quad a full 0-1 UV on its front side"""
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (v.x / 0.44 + 0.5, v.z / 0.44 + 0.5) if poly.normal.y < 0 else (0.5, 0.5)


# ------------------------------------------------------------ room
FL = px_mat('planks', planks())
WALLM = px_mat('wallpaper', noise_tile('#d9c7a0', 6, 16, 2))
for name, size, loc, m in (('floor', (8, 6, 0.2), (0, 0.5, -0.1), FL), ('wallb', (8, 0.2, 5), (0, 2.6, 2.5), WALLM),
                           ('walll', (0.2, 6, 5), (-3.4, 0.5, 2.5), WALLM), ('wallr', (0.2, 6, 5), (3.4, 0.5, 2.5), WALLM), ('ceil', (8, 6, 0.2), (0, 0.5, 3.2), WALLM)):
    o = box(name, size, loc, m)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode='OBJECT')
WOOD = col_mat('wood', (0.45, 0.28, 0.14))
WHITE = col_mat('white', (0.92, 0.92, 0.9))
TAPE = col_mat('tape', (0.72, 0.73, 0.76), rough=0.35, metal=0.5)
# door
box('doorframe', (1.1, 0.12, 2.3), (2.0, 2.52, 1.15), WHITE); box('door', (0.95, 0.1, 2.15), (2.0, 2.48, 1.08), col_mat('doorc', (0.55, 0.36, 0.2)))
box('knob', (0.08, 0.08, 0.08), (2.35, 2.4, 1.05), col_mat('brass', (0.85, 0.65, 0.2), metal=1, rough=0.3))
# sofa (blocky)
SOF = col_mat('sofa', (0.25, 0.35, 0.55))
box('sofa', (2.0, 0.8, 0.45), (-2.2, 1.9, 0.22), SOF); box('sofab', (2.0, 0.25, 0.6), (-2.2, 2.25, 0.7), SOF)
box('sofaa1', (0.25, 0.8, 0.35), (-3.1, 1.9, 0.6), SOF); box('sofaa2', (0.25, 0.8, 0.35), (-1.3, 1.9, 0.6), SOF)
# table
TABLE = Vector((0.9, 0.6, 0.8))
box('tabletop', (1.6, 0.9, 0.1), (TABLE.x, TABLE.y, 0.78), WOOD)
for dx in (-0.7, 0.7):
    for dy in (-0.35, 0.35):
        box('tleg', (0.1, 0.1, 0.75), (TABLE.x + dx, TABLE.y + dy, 0.37), WOOD)
box('cloth', (1.3, 0.35, 0.02), (TABLE.x, TABLE.y, 0.84), col_mat('red', (0.75, 0.08, 0.08)))
# window with snow outside
box('window', (1.2, 0.05, 1.0), (-1.0, 2.49, 1.7), col_mat('sky', (0.75, 0.85, 1.0), emit=1.2))
box('wframe', (1.3, 0.06, 0.08), (-1.0, 2.46, 1.7), WHITE); box('wframe2', (0.08, 0.06, 1.1), (-1.0, 2.46, 1.7), WHITE)

# blocky Christmas tree (pivot at its foot)
TP = Vector((0.2, 2.0, 0))
tree = bpy.data.objects.new('tree', None); sc.collection.objects.link(tree); tree.location = TP
GREEN = px_mat('needles', noise_tile('#2f6b2a', 18, 16, 5))
box('pot', (0.5, 0.5, 0.4), (0, 0, 0.2), col_mat('pot', (0.6, 0.12, 0.08)), tree)
for i, (w, z) in enumerate(((1.3, 0.6), (1.05, 1.0), (0.8, 1.4), (0.55, 1.75), (0.3, 2.05))):
    o = box('t%d' % i, (w, w, 0.42), (0, 0, z), GREEN, tree)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=0.5); bpy.ops.object.mode_set(mode='OBJECT')
    for k in range(4 - i // 2):
        a = random.uniform(0, 6.28); c = random.choice([(0.9, 0.1, 0.1), (0.95, 0.8, 0.2), (0.2, 0.4, 0.95)])
        box('ball', (0.1, 0.1, 0.1), (math.cos(a) * w / 2, math.sin(a) * w / 2, z - 0.1), col_mat('b', c, rough=0.3, emit=0.4), tree)
star = box('star', (0.22, 0.06, 0.22), (0, 0, 2.38), col_mat('gold', (1, 0.8, 0.2), emit=2.0), tree)
star.rotation_euler = (0, math.radians(45), 0)
for dx, c in ((0.55, (0.8, 0.1, 0.1)), (-0.5, (0.1, 0.5, 0.2))):
    box('gift', (0.35, 0.35, 0.3), (dx, -0.4, 0.15), col_mat('g', c), tree)

# lights
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.55, 0.65, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.5
bpy.ops.object.light_add(type='AREA', location=(0.5, 0.0, 3.0)); L = bpy.context.object; L.data.energy = 260; L.data.size = 4; L.data.color = (1, 0.9, 0.78)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(20))); bpy.context.object.data.energy = 1.0

# ------------------------------------------------------------ cast
klaus = Guy('klaus', (0.92, 0.92, 0.9), (0.25, 0.42, 0.7), '#6b4a2b', beard='#4a3220', belly=0.12)
petra = Guy('petra', (0.75, 0.2, 0.35), (0.2, 0.2, 0.3), '#c9a050')
box('petra_hairlong', (0.54, 0.12, 0.55), (0, 0.25, 0.05), col_mat('ph', (0.79, 0.63, 0.31)), petra.head)
roll = bpy.data.objects.new('roll', None); sc.collection.objects.link(roll)
bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.1, vertices=12); r = bpy.context.object; r.data.materials.append(TAPE); r.parent = klaus.hand('R')
r.location = (0, -0.14, -0.05); r.rotation_euler = (0, math.radians(90), 0)

# ------------------------------------------------------------ test scene for the look
klaus.idle(1, 120, (-0.6, 1.2, 0), 20, look=-15)
klaus.key(60, arms={'R': (-70, 0, -10)})
klaus.set_face(1, 'deadpan')
petra.walk(1, 60, (-2.8, 0.2), (-1.4, 0.3)); petra.idle(61, 120, (-1.4, 0.3, 0), -60); petra.set_face(1, 'angry')
for i, h in enumerate((0.7, 1.1, 1.5)):
    box('tapestrip', (1.0, 0.04, 0.12), (TP.x - 0.35, TP.y - 0.62 - 0.1 * (2 - i) * 0, h), TAPE).rotation_euler = (0, math.radians(18 - 18 * i), 0)

bpy.ops.object.camera_add(location=(0.0, -2.6, 1.5)); cam = bpy.context.object
cam.rotation_euler = (Vector((-0.4, 1.3, 1.1)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 26; sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.view_settings.view_transform = 'AgX'
sc.render.image_settings.file_format = 'JPEG'
for f in [int(x) for x in os.environ.get('STILLS', '40,100').split(',')]:
    sc.frame_set(f); sc.render.filepath = OUT + '/still_%04d' % f
    bpy.ops.render.render(write_still=True)
print('BLOCKY OK')
