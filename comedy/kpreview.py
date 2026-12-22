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
bpy.ops.mesh.primitive_cone_add(radius1=0.5, radius2=0.02, depth=1.6, location=(0.4, 0.9, 1.0))
tr = bpy.context.object; m = bpy.data.materials.new('fir'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.25, 0.08, 1); tr.data.materials.append(m)
bpy.ops.object.camera_add(location=(0.0, -3.4, 1.5)); c = bpy.context.object
from mathutils import Vector
c.rotation_euler = (Vector((-0.3, 0.5, 1.0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 24; sc.camera = c
sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 40
sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'
OUT = M.OUT; os.makedirs(OUT, exist_ok=True)
frames = [int(x) for x in os.environ.get('STILLS', '').split(',') if x] or list(range(1, n, max(1, n // 12)))
for f in frames:
    sc.frame_set(f); sc.render.filepath = OUT + '/k_%04d' % f; bpy.ops.render.render(write_still=True)
print('KPREVIEW OK', n)
