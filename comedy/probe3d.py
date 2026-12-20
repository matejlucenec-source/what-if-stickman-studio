"""Blender probe (run inside blender -b -P): Quaternius CC0 mannequin + its animations, a photo face on the head (eene_roochen look),
a simple van cab / kitchen built from boxes. Renders stills + a short clip with the engine given in env ENGINE (EEVEE / WORKBENCH / CYCLES)."""
import bpy, os, sys, glob, math, json
OUT = os.environ.get('OUT', '/tmp/rv'); os.makedirs(OUT, exist_ok=True)
ENG = os.environ.get('ENGINE', 'BLENDER_EEVEE_NEXT')
bpy.ops.wm.read_factory_settings(use_empty=True)
glbs = sorted(glob.glob('assets/**/*.glb', recursive=True) + glob.glob('assets/**/*.gltf', recursive=True))
info = {'files': glbs}
bpy.ops.import_scene.gltf(filepath=glbs[0])
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
info['actions'] = [a.name for a in bpy.data.actions]
info['bones'] = [b.name for b in arm.data.bones][:80]
json.dump(info, open(f'{OUT}/info.json', 'w'), indent=1)

def pick(*keys):
    for k in keys:
        for a in bpy.data.actions:
            if a.name.lower().startswith(k.lower()): return a
    return bpy.data.actions[0]

# clothes without a clothes pack: colour the mannequin by which bone moves each vertex (shirt / trousers / skin / shoes)
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
def mat(name, col, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; return m
SHIRT, PANTS, SKIN, SHOE = (mat('shirt', (0.08, 0.32, 0.36, 1)), mat('pants', (0.12, 0.12, 0.16, 1)), mat('skin', (0.85, 0.62, 0.5, 1)), mat('shoe', (0.05, 0.04, 0.04, 1)))
mesh.data.materials.clear()
for m in (SHIRT, PANTS, SKIN, SHOE): mesh.data.materials.append(m)
gname = {g.index: g.name.lower() for g in mesh.vertex_groups}
def part(v):
    best = max(v.groups, key=lambda g: g.weight, default=None)
    n = gname.get(best.group, '') if best else ''
    if any(k in n for k in ('hand', 'finger', 'thumb', 'f_', 'palm', 'head', 'neck', 'jaw', 'eye')): return 2
    if any(k in n for k in ('foot', 'toe')): return 3
    if any(k in n for k in ('thigh', 'shin', 'leg', 'hips', 'pelvis')): return 1
    return 0
vp = [part(v) for v in mesh.data.vertices]
for poly in mesh.data.polygons:
    ps = [vp[i] for i in poly.vertices]; poly.material_index = max(set(ps), key=ps.count)
info['groups'] = sorted(set(gname.values()))[:90]

act = pick(os.environ.get('ACTION', 'Idle'), 'Idle')
arm.animation_data_create(); arm.animation_data.action = act
# face: photo on a plane parented to the head bone
head = next((b.name for b in arm.data.bones if 'head' in b.name.lower()), None)
if head and os.path.exists('face.png'):
    img = bpy.data.images.load(os.path.abspath('face.png'))
    bpy.ops.mesh.primitive_plane_add(size=1)
    pl = bpy.context.object; pl.name = 'Face'
    mat = bpy.data.materials.new('face'); mat.use_nodes = True; nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']; tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color']); nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    bsdf.inputs['Roughness'].default_value = 0.8
    try: mat.blend_method = 'CLIP'
    except Exception: pass
    pl.data.materials.append(mat)
    pl.parent = arm; pl.parent_type = 'BONE'; pl.parent_bone = head
    bb = arm.data.bones[head]
    pl.rotation_euler = (math.radians(0), 0, 0)
    pl.location = (0, bb.length * 0.55, 0.14); pl.scale = (0.30, 0.36, 1)
    pl.rotation_euler = (math.radians(-90 + 180), 0, 0)
# set: floor + back wall + table, cheap colours
def box(name, loc, size, col):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name; o.scale = size
    m = bpy.data.materials.new(name); m.diffuse_color = col; m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col
    o.data.materials.append(m)
box('floor', (0, 0, -0.05), (4, 4, 0.05), (0.42, 0.3, 0.2, 1))
box('wall', (0, 2.0, 1.5), (4, 0.05, 1.5), (0.75, 0.68, 0.5, 1))
box('table', (0.9, 0.3, 0.4), (0.5, 0.4, 0.4), (0.45, 0.25, 0.12, 1))
bpy.ops.object.light_add(type='SUN', location=(2, -3, 5)); bpy.context.object.data.energy = 3.5; bpy.context.object.rotation_euler = (0.8, 0.2, 0.6)
bpy.ops.object.camera_add(location=(0.4, -2.6, 1.55), rotation=(math.radians(84), 0, math.radians(8)))
cam = bpy.context.object; bpy.context.scene.camera = cam; cam.data.lens = 35
sc = bpy.context.scene; sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.6, 0.62, 0.65)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 72
try: sc.render.engine = ENG
except Exception as e: sc.render.engine = 'BLENDER_WORKBENCH'; info['engine_fallback'] = str(e)
if sc.render.engine == 'CYCLES': sc.cycles.samples = 16; sc.cycles.use_denoising = True
if sc.render.engine == 'BLENDER_WORKBENCH': sc.display.shading.light = 'STUDIO'; sc.display.shading.show_cavity = True; sc.display.render_aa = 'FXAA'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.show_shadows = True
import time
if os.environ.get('CLIP'):
    sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = f'{OUT}/clip_{act.name}_'; t = time.time()
    bpy.ops.render.render(animation=True); info['clip_s'] = round(time.time() - t, 1)
for f in (1, 36):
    sc.frame_set(f); sc.render.filepath = f'{OUT}/{sc.render.engine}_{act.name}_{f:03d}.png'; t = time.time(); bpy.ops.render.render(write_still=True)
    info.setdefault('times', []).append([sc.render.engine, f, round(time.time() - t, 2)])
json.dump(info, open(f'{OUT}/info.json', 'w'), indent=1)
