"""PANZERTAPE PAPA look test v2: ready-made CC0 game assets (My Summer Car-like low poly).
Characters: Quaternius Ultimate Modular Men/Women (CC0, 24 animations each).
Furniture: Kenney Furniture Kit (CC0, fbx) + KayKit Furniture Bits (CC0, gltf).
Street/cars: KayKit City Builder Bits (CC0, gltf).
Run: blender -b -P kit3d.py -- <assets_dir> <out_dir>
"""
import bpy, sys, os, math, glob
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
A, OUT = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)
CHAR = A + '/chars'
KEN = A + '/kenney'
KF = A + '/kayfurn'
KC = A + '/kaycity'


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, col, metal=0.0, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m


def bbox(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi


def load(path, pos=(0, 0, 0), rot=0, h=None, w=None):
    before = set(bpy.data.objects)
    if path.endswith('.obj'):
        bpy.ops.wm.obj_import(filepath=path)
    else:
        bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('root_' + os.path.basename(path), None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.rotation_euler[2] = math.radians(rot)
    bpy.context.view_layer.update()
    lo, hi = bbox(new)
    s = 1.0
    if h:
        s = h / max(hi.z - lo.z, 1e-4)
    elif w:
        s = w / max(hi.x - lo.x, hi.y - lo.y, 1e-4)
    root.scale = (s, s, s)
    bpy.context.view_layer.update()
    lo, hi = bbox(new)
    c = (lo + hi) / 2
    root.location = (pos[0] - c.x, pos[1] - c.y, pos[2] - lo.z)
    bpy.context.view_layer.update()
    return root, new


def person(file, pos, rot, anim, frame=10, h=1.78):
    old = set(bpy.data.actions)
    root, objs = load(CHAR + '/' + file, pos, rot, h=h)
    arm = [o for o in objs if o.type == 'ARMATURE'][0]
    new = [a for a in bpy.data.actions if a not in old] or list(bpy.data.actions)
    print('ACTIONS', [a.name for a in new][:30])
    key = lambda a: a.name.split('|')[-1].split('.')[0].replace('_CharacterArmature', '').lower()
    act = [a for a in new if key(a) == anim.lower()] or [a for a in new if anim.lower() in a.name.lower()] or new
    if arm.animation_data is None:
        arm.animation_data_create()
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    arm.animation_data.action = act[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); mz = 1e9
    for o in objs:
        if o.type == 'MESH':
            oe = o.evaluated_get(dg); me = oe.to_mesh()
            mz = min([mz] + [(oe.matrix_world @ v.co).z for v in me.vertices]); oe.to_mesh_clear()
    bz = min(min((arm.matrix_world @ pb.head).z, (arm.matrix_world @ pb.tail).z) for pb in arm.pose.bones)
    print('GROUND mesh', round(mz, 3), 'bones', round(bz, 3), 'root', round(root.location.z, 3))
    root.location.z -= max(mz, bz - 0.03) - pos[2]
    bpy.context.view_layer.update()
    return root, arm


def hand(arm, side='R'):
    names = [b.name for b in arm.pose.bones]
    for k in ('Wrist', 'Hand', 'Palm', 'Fist', 'LowerArm'):
        c = [n for n in names if k.lower() in n.lower() and (n.endswith('.' + side) or n.endswith('_' + side) or side + '_' in n)]
        if c:
            pb = arm.pose.bones[c[0]]
            return arm.matrix_world @ pb.tail
    print('BONES', names)
    return arm.matrix_world.translation + Vector((0, 0, 1.0))


def front(objs):
    lo, hi = bbox(objs)
    return lo, hi


TAPE = None


def tape_roll(pos, r=0.07, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.45, location=pos, rotation=rot)
    o = bpy.context.object
    o.scale.z = 1.6
    o.data.materials.append(TAPE)
    return o


def strip(pos, length, rot=(0, 0, 0), wdt=0.05):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object
    o.scale = (length, wdt, 0.006)
    o.data.materials.append(TAPE)
    return o


def room(wall=(0.78, 0.72, 0.52), floor=(0.45, 0.30, 0.18)):
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    bpy.context.object.data.materials.append(mat('floor', floor, rough=0.8))
    for loc, rot in (((0, 3, 1.4), (90, 0, 0)), ((-3, 0, 1.4), (90, 0, 90)), ((3, 0, 1.4), (90, 0, 90))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
        o = bpy.context.object
        o.scale = (6, 2.8, 1)
        o.data.materials.append(mat('wall', wall, rough=0.9))
    # window with blue sky
    bpy.ops.mesh.primitive_plane_add(size=1, location=(1.6, 2.98, 1.6), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.scale = (1.2, 0.9, 1)
    m = mat('sky', (0.55, 0.78, 1.0)); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (0.55, 0.78, 1, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.5
    o.data.materials.append(m)


def light(sun=2.5, area=120, apos=(0, -1, 2.6)):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.6, 0.65, 0.75, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.45
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), math.radians(10), math.radians(30)))
    bpy.context.object.data.energy = sun
    bpy.ops.object.light_add(type='AREA', location=apos)
    bpy.context.object.data.energy = area; bpy.context.object.data.size = 3


def cam(pos, look, lens=28):
    bpy.ops.object.camera_add(location=pos)
    c = bpy.context.object
    d = Vector(look) - Vector(pos)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.data.lens = lens
    bpy.context.scene.camera = c


def render(name):
    s = bpy.context.scene
    try:
        s.render.engine = 'BLENDER_EEVEE_NEXT'
        s.eevee.taa_render_samples = 16
    except Exception:
        s.render.engine = 'BLENDER_WORKBENCH'
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.resolution_percentage = 50
    s.view_settings.view_transform = 'AgX'
    try:
        s.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    s.render.image_settings.file_format = 'JPEG'
    s.render.filepath = OUT + '/' + name + '.jpg'
    bpy.ops.render.render(write_still=True)


def setup():
    global TAPE
    clear()
    TAPE = mat('tape', (0.72, 0.73, 0.76), metal=0.35, rough=0.38)


# 1 living room: Papa tapes the TV
setup(); room(); light()
load(KEN + '/loungeSofa.obj', (-1.4, 2.2, 0), 180, w=2.2)
_, cab = load(KEN + '/cabinetTelevision.obj', (0.9, 2.55, 0), 180, w=1.3)
_, tv = load(KEN + '/televisionVintage.obj', (0.9, 2.55, bbox(cab)[1].z), 180, w=0.85)
lo, hi = bbox(tv)
for a in (35, -35, 90):
    strip((0.9, lo.y - 0.015, (lo.z + hi.z) / 2), 0.8, (90, a, 0), 0.07)
load(KF + '/rug_rectangle_stripes_A.gltf', (0, 1.2, 0), 0, w=2.6)
load(KF + '/lamp_standing.gltf', (-2.6, 2.6, 0), 0, h=1.7)
_, a = person('Male/Worker.glb', (0.2, 1.75, 0), 20, 'Interact', 14)
tape_roll(hand(a), rot=(math.radians(90), 0, 0))
cam((-0.6, -1.3, 1.45), (0.55, 2.3, 1.05), 24)
render('01_tv')

# 2 close-up: the broken chair leg wrapped in tape, Papa proud
setup(); room(wall=(0.55, 0.68, 0.55)); light()
_, ch = load(KF + '/chair_A_wood.gltf', (-0.3, 1.0, 0), 20, h=0.95)
lo, hi = bbox(ch)
for z in (0.10, 0.17, 0.24, 0.31):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.06, location=(lo.x + 0.07, lo.y + 0.07, z))
    bpy.context.object.data.materials.append(TAPE)
_, a = person('Male/Worker.glb', (0.55, 1.5, 0), -30, 'Idle', 20)
tape_roll(hand(a), rot=(math.radians(90), 0, 0))
cam((-1.3, -1.2, 1.0), (0.0, 1.3, 0.75), 26)
render('02_chair')

# 3 kitchen: fridge taped shut, Mama is not amused
setup(); room(wall=(0.80, 0.84, 0.74), floor=(0.42, 0.46, 0.52)); light()
_, fr = load(KEN + '/kitchenFridge.obj', (-1.6, 2.55, 0), 180, h=1.85)
load(KEN + '/kitchenCabinet.obj', (-0.75, 2.6, 0), 180, h=0.9)
load(KEN + '/kitchenStove.obj', (0.15, 2.6, 0), 180, h=0.9)
load(KEN + '/kitchenSink.obj', (1.05, 2.6, 0), 180, h=0.9)
lo, hi = bbox(fr)
for z in (0.5, 0.85, 1.2, 1.55):
    strip(((lo.x + hi.x) / 2, lo.y - 0.015, z), (hi.x - lo.x) * 1.15, (90, 0, 0), 0.08)
person('Female/Casual.glb', (-0.5, 1.3, 0), -25, 'Idle', 30, h=1.68)
_, a = person('Male/Worker.glb', (0.7, 1.4, 0), 30, 'Wave', 18)
tape_roll(hand(a, 'L'), rot=(math.radians(90), 0, 0))
cam((0.0, -1.6, 1.5), (-0.4, 2.2, 1.0), 24)
render('03_kitchen')

# 4 street: the Kombi with a taped bumper, Papa runs after it
setup()
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('grass', (0.35, 0.55, 0.25)))
for x in (-4, 0, 4):
    load(KC + '/road_straight.gltf', (x, 0, 0.0), 90, w=4)
load(KC + '/building_B.gltf', (-3, 6, 0), 0, h=7)
load(KC + '/building_D.gltf', (4, 7, 0), 0, h=9)
load(KC + '/streetlight.gltf', (2, 2.4, 0), 0, h=4)
_, car = load(KC + '/car_stationwagon.gltf', (0, 0, 0), 90, w=4.2)
lo, hi = bbox(car)
for dz, a in ((0.0, 0), (0.12, 15), (-0.1, -12)):
    strip((lo.x - 0.01, 0 + dz, 0.55 + dz), 1.2, (a, 90, 90), 0.09)
person('Male/Worker.glb', (-3.4, -1.0, 0), -100, 'Run', 8)
light(sun=4, area=0)
cam((-6.5, -4.5, 1.6), (-1.2, 0.3, 0.9), 30)
render('04_kombi')
print('KIT OK')
