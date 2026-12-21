"""Realistic look test: MakeHuman people (MPFB2, CC0 system assets) + CMU motion capture (BVH)
+ Poly Haven interior HDRI (CC0) as a real photographic room. Cycles, shadow catcher floor.
Run: blender -b -P mh_look.py -- <assets_zip> <bvh_dir> <hdri.hdr> <out_dir>
"""
import bpy, sys, os, math, zipfile, addon_utils
from mathutils import Vector

ZIP, BVH, HDRI, OUT = sys.argv[sys.argv.index('--') + 1:][:4]
os.makedirs(OUT, exist_ok=True)
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
from bl_ext.user_default.mpfb.services import LocationService, HumanService, TargetService, AssetService

ud = LocationService.get_user_data_dir() if hasattr(LocationService, 'get_user_data_dir') else LocationService.get_user_data()
print('USERDATA', ud)
if not os.path.exists(os.path.join(ud, 'clothes')):
    zipfile.ZipFile(ZIP).extractall(ud)
    for sub in os.listdir(ud):  # packs may have one top folder
        p = os.path.join(ud, sub)
        if os.path.isdir(p) and sub not in ('clothes', 'skins', 'hair', 'eyes', 'eyebrows', 'eyelashes', 'teeth', 'tongue', 'proxymeshes', 'poses'):
            for x in os.listdir(p):
                if not os.path.exists(os.path.join(ud, x)):
                    os.rename(os.path.join(p, x), os.path.join(ud, x))
print('DATA', sorted(os.listdir(ud)))


def pick(sub, *keys, ext='mhclo'):
    fs = [str(f) for f in (AssetService.list_mhmat_assets(sub) if ext == 'mhmat' else AssetService.list_mhclo_assets(sub))]
    print('LIST', sub, [os.path.basename(f) for f in fs][:40])
    for k in keys:
        c = [f for f in fs if k in os.path.basename(f).lower()]
        if c:
            return c[0]
    return fs[0] if fs else None


def human(gender, age, weight, muscle, clothes, hair, skinkeys):
    m = TargetService.get_default_macro_info_dict()
    m['gender'], m['age'], m['weight'], m['muscle'] = gender, age, weight, muscle
    b = HumanService.create_human(macro_detail_dict=m)
    rig = HumanService.add_builtin_rig(b, 'standard.cmu_mb')
    sk = pick('skins', *skinkeys, ext='mhmat')
    if sk:
        try:
            HumanService.set_character_skin(sk, b)
        except Exception as e:
            print('SKIN FAIL', e)
    for sub, keys, typ in (('eyes', ('brown', 'blue', ''), 'Eyes'), ('eyebrows', ('eyebrow001', ''), 'Eyebrows'),
                           ('eyelashes', ('', ), 'Eyelashes'), ('hair', hair, 'Hair')) + tuple(('clothes', (c,), 'Clothes') for c in clothes):
        f = pick(sub, *keys)
        if f:
            try:
                HumanService.add_mhclo_asset(f, b, asset_type=typ)
            except Exception as e:
                print('ASSET FAIL', sub, e)
    return b, rig


def mocap(rig, bvh, frame):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_anim.bvh(filepath=bvh, axis_forward='Y', axis_up='Z', rotate_mode='XYZ')
    src = bpy.context.object
    bpy.context.view_layer.objects.active = src
    bpy.ops.object.mode_set(mode='EDIT'); rolls = {b.name: b.roll for b in src.data.edit_bones}
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active = rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for b in rig.data.edit_bones:
        if b.name in rolls:
            b.roll = rolls[b.name]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones:
        n = pb.name.replace('Finger1', 'Index1') if pb.name not in src.pose.bones else pb.name
        if n in src.pose.bones:
            c = pb.constraints.new('COPY_ROTATION')
            c.target, c.subtarget = src, n
            c.owner_space = c.target_space = 'LOCAL'
    src.hide_render = True; src.hide_viewport = True
    bpy.context.scene.frame_set(frame)
    return src


def tape_roll(rig, bone='RightHand'):
    p = rig.matrix_world @ rig.pose.bones[bone].tail
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.028, location=p, rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.scale.z = 1.5
    m = bpy.data.materials.new('tape'); m.use_nodes = True
    n = m.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value = (0.6, 0.61, 0.63, 1)
    n.inputs['Metallic'].default_value = 0.5; n.inputs['Roughness'].default_value = 0.35
    o.data.materials.append(m)


def world():
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDRI)
    nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.is_shadow_catcher = True


def cam(pos, look, lens=30):
    bpy.ops.object.camera_add(location=pos); c = bpy.context.object
    c.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens
    bpy.context.scene.camera = c


def render(name):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, 50
    s.view_settings.view_transform = 'AgX'
    s.render.image_settings.file_format = 'JPEG'; s.render.filepath = OUT + '/' + name + '.jpg'
    bpy.ops.render.render(write_still=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
addon_utils.enable('io_anim_bvh', default_set=True)
world()
papa, prig = human(1.0, 0.75, 0.75, 0.5, ['worksuit', 'casualsuit'], ('short02', 'short'), ('middleage_caucasian_male', 'caucasian_male', 'male'))
prig.location = (0.3, 0, 0); prig.rotation_euler[2] = math.radians(-20)
mocap(prig, BVH + '/13_14.bvh', 300)
tape_roll(prig)
mama, mrig = human(0.0, 0.7, 0.6, 0.5, ['casualsuit'], ('bob', 'long', ''), ('middleage_caucasian_female', 'caucasian_female', 'female'))
mrig.location = (-0.6, 0.6, 0); mrig.rotation_euler[2] = math.radians(25)
mocap(mrig, BVH + '/13_04.bvh', 400)
cam((0, -3.2, 1.45), (-0.1, 0, 1.0), 32)
render('mh_01')
bpy.context.scene.frame_set(900)
cam((0.6, -1.4, 1.6), (0.3, 0, 1.45), 45)
render('mh_02_closeup')
print('MH OK')
