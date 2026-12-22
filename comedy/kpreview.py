"""Preview a Kimodo motion on the MakeHuman Klaus in a photo room. blender -b -P kpreview.py -- <mh_zip> <bvh_dir> <hdri> <out> <motion.bvh>
env STILLS=frames or VIDEO=1"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mocaplib as M
import mh_look as L
import addon_utils
MOT = sys.argv[sys.argv.index('--') + 1:][4]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True); addon_utils.enable('io_anim_bvh', default_set=True)
sc = bpy.context.scene; sc.render.fps = 24
L.world()
bpy.ops.object.light_add(type='AREA', location=(0.5, -1.0, 3.0)); bpy.context.object.data.energy = 250; bpy.context.object.data.size = 2
papa, prig = L.human(1.0, 0.85, 1.0, 0.3, ['worksuit'], ('short02', 'short'), ('middleage_caucasian_male', 'caucasian_male', 'male'))
for pb in prig.pose.bones: pb.rotation_mode = 'QUATERNION'
# how long is the motion?
with open(MOT) as f:
    txt = f.read()
nfr = int(txt.split('Frames:')[1].split()[0]); n = int(nfr / 30 * 24) - 2
M.animate(prig, 'soma:' + MOT, 1, n, 1, (-1.2, 0.0), 30, walk=True)
# a simple tree where the walk ends, so we can judge the reach
from mathutils import Vector
sc.frame_set(110); bpy.context.view_layer.update()
hp = prig.matrix_world @ prig.pose.bones['Hips'].head
hd = prig.matrix_world @ prig.pose.bones['Head'].head
fw = Vector(((hd - hp).x, (hd - hp).y, 0))
fwd = (prig.matrix_world.to_3x3() @ Vector((0, -1, 0)))
sc.frame_set(1); bpy.context.view_layer.update(); h0 = prig.matrix_world @ prig.pose.bones['Hips'].head
d = Vector((hp.x - h0.x, hp.y - h0.y, 0)); d = d.normalized() if d.length > 0.2 else Vector((1, 0, 0))
TREE = Vector((hp.x, hp.y, 0)) + d * 0.55
print('PATH start', tuple(round(v, 2) for v in h0), 'at wrap', tuple(round(v, 2) for v in hp), 'tree', tuple(round(v, 2) for v in TREE))
bpy.ops.mesh.primitive_cone_add(radius1=0.45, radius2=0.02, depth=1.6, location=(TREE.x, TREE.y, 1.0))
tr = bpy.context.object; m = bpy.data.materials.new('fir'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.25, 0.08, 1); tr.data.materials.append(m)
mid = (Vector((h0.x, h0.y, 0)) + TREE) / 2
side = Vector((-d.y, d.x, 0))
bpy.ops.object.camera_add(location=mid - side * 3.6 + Vector((0, 0, 1.5))); c = bpy.context.object
if (c.location - Vector((0, 0, 0))).length > 0 and (mid - side * 3.6).y > mid.y: c.location = mid + side * 3.6 + Vector((0, 0, 1.5))
c.rotation_euler = (Vector((mid.x, mid.y, 1.0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 22; sc.camera = c
sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 40
sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'
OUT = M.OUT; os.makedirs(OUT, exist_ok=True)
frames = [int(x) for x in os.environ.get('STILLS', '').split(',') if x] or list(range(1, n, max(1, n // 12)))
for f in frames:
    sc.frame_set(f); bpy.context.view_layer.update()
    hh = prig.matrix_world @ prig.pose.bones['Hips'].head
    c.location = Vector((hh.x, hh.y, 0)) + Vector((0, -3.2, 1.45))           # follow Klaus, from the front-ish
    c.rotation_euler = (Vector((hh.x, hh.y, 0.95)) - c.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = OUT + '/k_%04d' % f; bpy.ops.render.render(write_still=True)
print('KPREVIEW OK', n)
