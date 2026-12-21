"""Realistic look test: MakeHuman people (MPFB2, CC0 system assets) + CMU motion capture (BVH)
+ Poly Haven interior HDRI (CC0) as a real photographic room. Cycles, shadow catcher floor.
Run: blender -b -P mh_look.py -- <assets_zip> <bvh_dir> <hdri.hdr> <out_dir>
"""
import bpy, sys, os, math, zipfile, addon_utils
from mathutils import Vector, Matrix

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
    print('MACRO', m)
    m['gender'], m['age'], m['weight'], m['muscle'] = gender, age, weight, muscle
    m['race'] = {'asian': 0.0, 'caucasian': 1.0, 'african': 0.0}
    b = HumanService.create_human(macro_detail_dict=m)
    print('MACRO AFTER', TargetService.get_macro_info_dict_from_basemesh(b), len(b.data.shape_keys.key_blocks) if b.data.shape_keys else 0)
    rig = HumanService.add_builtin_rig(b, 'cmu_mb')
    sk = pick('skins', *skinkeys, ext='mhmat')
    if sk:
        try:
            HumanService.set_character_skin(sk, b)
        except Exception as e:
            print('SKIN FAIL', e)
    for sub, keys, typ in (('eyes', ('brown', 'blue', ''), 'Eyes'), ('eyebrows', ('eyebrow001', ''), 'Eyebrows'),
                           ('eyelashes', ('', ), 'Eyelashes'), ('hair', hair, 'Hair'), ('clothes', ('shoes02', 'shoes'), 'Clothes')) + tuple(('clothes', (c,), 'Clothes') for c in clothes):
        f = pick(sub, *keys)
        if f:
            try:
                HumanService.add_mhclo_asset(f, b, asset_type=typ)
            except Exception as e:
                print('ASSET FAIL', sub, e)
    return b, rig


def load_bvh(bvh):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_anim.bvh(filepath=bvh, axis_forward='-Z', axis_up='Y', rotate_mode='QUATERNION')
    src = bpy.context.object
    src.hide_render = True
    return src


def order(arm):
    out = []
    def rec(b):
        out.append(b.name)
        for c in b.children:
            rec(c)
    for b in arm.data.bones:
        if b.parent is None:
            rec(b)
    return out


def retarget(src, dst, frame, yaw=0.0, key=False):
    """World-space retarget: dst bone world rot = src pose world rot * (src rest^-1 * dst rest)."""
    sc = bpy.context.scene
    src.rotation_euler = (0, 0, math.radians(yaw))
    sc.frame_set(frame); bpy.context.view_layer.update()
    sw, dw = src.matrix_world, dst.matrix_world
    def leg(arm, w):
        return sum(((w @ arm.data.bones[n].tail_local) - (w @ arm.data.bones[n].head_local)).length for n in ('LeftUpLeg', 'LeftLeg'))
    k = leg(dst, dw) / max(leg(src, sw), 1e-4)
    print('RETARGET k', round(k, 4), 'src hips z', round((sw @ src.pose.bones['Hips'].matrix).translation.z, 3))
    if not hasattr(dst, '_s0'):
        pass
    for name in order(dst):
        sn = name if name in src.pose.bones else name.replace('Finger1', 'Index1')
        if sn not in src.pose.bones:
            continue
        spb, dpb = src.pose.bones[sn], dst.pose.bones[name]
        r_sp = (sw @ spb.matrix).to_quaternion()
        r_sr = (sw @ src.data.bones[sn].matrix_local).to_quaternion()
        r_dr = (dw @ dst.data.bones[name].matrix_local).to_quaternion()
        r = r_sp @ (r_sr.inverted() @ r_dr)
        cur = dw @ dpb.matrix
        loc = cur.translation
        if name == 'Hips':
            sp = (sw @ spb.matrix).translation
            loc = Vector((dw.translation.x, dw.translation.y, sp.z * k))
        m = Matrix.Translation(loc) @ r.to_matrix().to_4x4()
        dpb.matrix = dw.inverted() @ m
        bpy.context.view_layer.update()
        if key:
            dpb.keyframe_insert('rotation_quaternion', frame=frame)
    feet = [n for n in ('LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot') if n in dst.pose.bones]
    mz = min(min((dw @ dst.pose.bones[n].head).z, (dw @ dst.pose.bones[n].tail).z) for n in feet)
    hp = dst.pose.bones['Hips']
    m = dw @ hp.matrix
    m.translation.z -= mz - 0.04
    hp.matrix = dw.inverted() @ m
    bpy.context.view_layer.update()
    if key:
        hp.keyframe_insert('location', frame=frame)


def mocap(rig, bvh, frame, yaw=0.0):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    src = load_bvh(bvh)
    retarget(src, rig, frame, yaw)
    return src


def tape_roll(rig, bone='RightHand'):
    p = rig.matrix_world @ rig.pose.bones[bone].tail
    bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.02, location=p, rotation=(math.radians(90), 0, 0))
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


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
    addon_utils.enable('io_anim_bvh', default_set=True)
    world()
    papa, prig = human(1.0, 1.0, 1.0, 0.3, ['worksuit'], ('short02', 'short'), ('middleage_caucasian_male', 'caucasian_male', 'male'))
    prig.location = (0.35, 0.2, 0)
    mocap(prig, BVH + '/13_14.bvh', 300, yaw=60)
    tape_roll(prig)
    mama, mrig = human(0.0, 0.85, 0.7, 0.5, ['female_casualsuit02', 'casualsuit'], ('bob02', 'bob', ''), ('middleage_caucasian_female', 'caucasian_female', 'female'))
    mrig.location = (-0.55, 0.7, 0)
    mocap(mrig, BVH + '/14_04.bvh', 300, yaw=110)
    cam((0, -3.0, 1.45), (-0.1, 0.3, 1.0), 32)
    render('mh_01')
    cam((0.55, -1.2, 1.62), (0.35, 0.2, 1.5), 50)
    render('mh_02_closeup')
    print('MH OK')

