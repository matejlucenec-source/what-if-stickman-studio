"""PANZERTAPE PAPA prototype (plan A): MakeHuman people + CMU mocap + Poly Haven room, 2 shots, 9:16.
Run: blender -b -P proto.py -- <assets_zip> <bvh_dir> <hdri> <out_dir> <tv_model_or_->
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh_look as L

ZIP, BVH, HDRI, OUT, TV = sys.argv[sys.argv.index('--') + 1:][:5]
FPS, SRC_FPS = 24, 120
STEP = SRC_FPS // FPS


UALMAP = {'Hips': 'def-hips', 'LowerBack': 'def-spine.001', 'Spine': 'def-spine.002', 'Spine1': 'def-spine.003',
          'Neck': 'def-neck', 'Head': 'def-head'}
for side, sd in (('Left', 'l'), ('Right', 'r')):
    UALMAP.update({side + 'Shoulder': 'def-shoulder.' + sd, side + 'Arm': 'def-upper_arm.' + sd, side + 'ForeArm': 'def-forearm.' + sd,
                   side + 'Hand': 'def-hand.' + sd, side + 'UpLeg': 'def-thigh.' + sd, side + 'Leg': 'def-shin.' + sd,
                   side + 'Foot': 'def-foot.' + sd, side + 'ToeBase': 'def-toe.' + sd})
UAL = [None]


def ual_src():
    if UAL[0] is None:
        import glob
        g = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/**/*.glb'), recursive=True))[0]
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=g)
        new = [o for o in bpy.data.objects if o not in before]
        arm = next(o for o in new if o.type == 'ARMATURE')
        for o in new:
            o.hide_render = True
        for act in bpy.data.actions:
            for fc in act.fcurves:
                if not fc.modifiers:
                    fc.modifiers.new('CYCLES')
        print('UAL bones', [b.name for b in arm.data.bones if 'f_' not in b.name])
        print('UAL acts', sorted(a.name for a in bpy.data.actions)[:80])
        UAL[0] = arm
    return UAL[0]


def src_name(src, name, ual):
    if not ual:
        return name if name in src.pose.bones else name.replace('Finger1', 'Index1')
    want = UALMAP.get(name)
    if not want:
        return None
    for b in src.pose.bones:
        if b.name.lower() == want:
            return b.name
    return None


def facing(src, f, ual):
    sc = bpy.context.scene
    src.rotation_euler = (0, 0, 0); sc.frame_set(f); bpy.context.view_layer.update()
    w = src.matrix_world
    r = (w @ src.pose.bones[src_name(src, 'RightUpLeg', ual)].head) - (w @ src.pose.bones[src_name(src, 'LeftUpLeg', ual)].head)
    fw = Vector((0, 0, 1)).cross(Vector((r.x, r.y, 0)))
    return math.atan2(fw.y, fw.x)


def animate(dst, clip, f0, n, out0, origin, face_deg, walk=False, speed=0.0):
    """Retarget n output frames of a clip onto dst. clip = 'xx_yy.bvh' (CMU mocap) or 'ual:Action_Name' (Quaternius UAL).
    speed > 0 moves an in-place loop forward (m/s) along face_deg."""
    sc = bpy.context.scene
    ual = clip.startswith('ual:')
    if ual:
        src = ual_src()
        nm = clip[4:]
        act = next((a for a in bpy.data.actions if a.name.replace('_Rig', '') == nm), None) or next(a for a in bpy.data.actions if a.name.startswith(nm))
        src.animation_data_create(); src.animation_data.action = act
        step = 1
    else:
        src = L.load_bvh(BVH + '/' + clip)
        step = STEP
    yaw = math.radians(face_deg) - facing(src, f0, ual)
    src.rotation_euler = (0, 0, yaw)
    sc.frame_set(f0); bpy.context.view_layer.update()
    sw = src.matrix_world
    hip = src_name(src, 'Hips', ual)
    sp0 = (sw @ src.pose.bones[hip].matrix).translation.copy()
    dw = dst.matrix_world

    def leg(arm, w, nmap):
        return sum(((w @ arm.data.bones[nmap(x)].tail_local) - (w @ arm.data.bones[nmap(x)].head_local)).length for x in ('LeftUpLeg', 'LeftLeg'))
    k = leg(dst, dw, lambda x: x) / max(leg(src, sw, lambda x: src_name(src, x, ual)), 1e-4)
    names = L.order(dst)
    ALIGN = {}
    for name in names:
        sn = src_name(src, name, ual)
        if not sn:
            continue
        sb, db = src.data.bones[sn], dst.data.bones[name]
        sv = sw.to_3x3() @ (sb.tail_local - sb.head_local)
        dv = dw.to_3x3() @ (db.tail_local - db.head_local)
        ALIGN[name] = dv.rotation_difference(sv) if sv.length > 1e-6 and dv.length > 1e-6 else Quaternion()
    fwd = Vector((math.cos(math.radians(face_deg)), math.sin(math.radians(face_deg)), 0))
    for i in range(n):
        sc.frame_set(f0 + i * step); bpy.context.view_layer.update()
        for name in names:
            sn = src_name(src, name, ual)
            if not sn:
                continue
            spb, dpb = src.pose.bones[sn], dst.pose.bones[name]
            db = dst.data.bones[name]
            r_dr = (dw @ db.matrix_local).to_quaternion()
            if name == 'Hips':
                r = (sw @ spb.matrix).to_quaternion() @ ((sw @ src.data.bones[sn].matrix_local).to_quaternion().inverted() @ ALIGN[name] @ r_dr)
            else:  # copy the bone DIRECTION (robust across different rest poses), keep the rest twist
                sv = sw.to_3x3() @ (spb.tail - spb.head)
                dv = dw.to_3x3() @ (db.tail_local - db.head_local)
                r = dv.rotation_difference(sv) @ r_dr
            loc = (dw @ dpb.matrix).translation
            if name == 'Hips':
                sp = (sw @ spb.matrix).translation
                d = (sp - sp0) * k if walk else Vector((0, 0, 0))
                d = d + fwd * speed * i / FPS
                loc = Vector((origin[0] + d.x, origin[1] + d.y, (dw @ db.head_local).z + (sp.z - sp0.z) * k))
            dpb.matrix = dw.inverted() @ (Matrix.Translation(loc) @ r.to_matrix().to_4x4())
            bpy.context.view_layer.update()
        feet = [x for x in ('LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot') if x in dst.pose.bones]
        mz = min(min((dw @ dst.pose.bones[x].head).z, (dw @ dst.pose.bones[x].tail).z) for x in feet)
        hp = dst.pose.bones['Hips']; m = dw @ hp.matrix; m.translation.z -= mz - 0.035
        hp.matrix = dw.inverted() @ m
        bpy.context.view_layer.update()
        for pb in dst.pose.bones:
            pb.keyframe_insert('rotation_quaternion', frame=out0 + i)
        hp.keyframe_insert('location', frame=out0 + i)
    if not ual:
        bpy.data.objects.remove(src)


def stand(dst, n, out0, origin, face_deg, look_deg=0.0, seed=0.0):
    """Natural standing: arms hanging, straight legs, breathing, small weight shift and head turns."""
    sc = bpy.context.scene
    dw = dst.matrix_world
    yawq = Quaternion((0, 0, 1), math.radians(face_deg + 90))
    fwd = Vector((math.cos(math.radians(face_deg)), math.sin(math.radians(face_deg)), 0))
    side = fwd.cross(Vector((0, 0, 1)))  # character's right

    def setw(name, q, loc=None):
        pb = dst.pose.bones[name]
        cur = dw @ pb.matrix
        m = Matrix.Translation(loc if loc is not None else cur.translation) @ q.to_matrix().to_4x4()
        pb.matrix = dw.inverted() @ m
        bpy.context.view_layer.update()

    def rest(name):
        return (dw @ dst.data.bones[name].matrix_local).to_quaternion()

    def aim(name, v):
        db = dst.data.bones[name]
        dv = yawq @ (dw.to_3x3() @ (db.tail_local - db.head_local))
        setw(name, dv.rotation_difference(v) @ yawq @ rest(name))

    hz = (dw @ dst.data.bones['Hips'].head_local).z
    for i in range(n):
        t = (out0 + i) / FPS + seed
        for pb in dst.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
        if 'Hips' in dst.pose.bones:
            dst.pose.bones['Hips'].location = (0, 0, 0)
        bpy.context.view_layer.update()
        sway = 0.012 * math.sin(t * 0.7)
        setw('Hips', yawq @ rest('Hips'), Vector((origin[0], origin[1], hz)) + side * sway)
        for nm in ('LowerBack', 'Spine', 'Spine1'):
            if nm in dst.pose.bones:
                db = dst.data.bones[nm]
                up = Vector((0, 0, 1)) + fwd * (0.03 * math.sin(t * 1.6)) - side * sway * 0.8
                dv = yawq @ (dw.to_3x3() @ (db.tail_local - db.head_local))
                setw(nm, dv.rotation_difference(up) @ yawq @ rest(nm))
        for sd, sg in (('Left', -1), ('Right', 1)):
            aim(sd + 'Arm', side * (0.16 * sg) + fwd * 0.04 + Vector((0, 0, -1)))
            aim(sd + 'ForeArm', side * (0.07 * sg) + fwd * (0.22 + 0.02 * math.sin(t * 1.6)) + Vector((0, 0, -1)))
        for sd in ('Left', 'Right'):
            aim(sd + 'UpLeg', Vector((0, 0, -1)) + side * (0.05 if sd == 'Right' else -0.05))
            aim(sd + 'Leg', Vector((0, 0, -1)))
        hq = Quaternion((0, 0, 1), math.radians(look_deg + 7 * math.sin(t * 0.45)))
        for nm in ('Neck', 'Head'):
            if nm in dst.pose.bones:
                db = dst.data.bones[nm]
                dv = yawq @ (dw.to_3x3() @ (db.tail_local - db.head_local))
                setw(nm, hq @ dv.rotation_difference(Vector((0, 0, 1)) + fwd * 0.05) @ yawq @ rest(nm))
        feet = [x for x in ('LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot') if x in dst.pose.bones]
        mz = min(min((dw @ dst.pose.bones[x].head).z, (dw @ dst.pose.bones[x].tail).z) for x in feet)
        hp = dst.pose.bones['Hips']; m = dw @ hp.matrix; m.translation.z -= mz - 0.035
        hp.matrix = dw.inverted() @ m
        bpy.context.view_layer.update()
        for pb in dst.pose.bones:
            pb.keyframe_insert('rotation_quaternion', frame=out0 + i)
        hp.keyframe_insert('location', frame=out0 + i)


def cam(name, pos, look, lens):
    bpy.ops.object.camera_add(location=pos); c = bpy.context.object; c.name = name
    c.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens
    return c


bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
addon_utils.enable('io_anim_bvh', default_set=True)
L.world()
bpy.ops.object.light_add(type='AREA', location=(0.5, -0.5, 3.0)); bpy.context.object.data.energy = 250; bpy.context.object.data.size = 2

# the TV, taped with an X
tvb = None
if TV != '-' and os.path.exists(TV):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=TV)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('tv', None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in new:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    s = 0.75 / max(hi.x - lo.x, 1e-4); root.scale = (s, s, s)
    root.location = (1.05 - (lo.x + hi.x) / 2 * s, 1.1 - (lo.y + hi.y) / 2 * s, -lo.z * s)
    bpy.context.view_layer.update()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in new:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    tvb = (lo, hi)
    tape = bpy.data.materials.new('tape'); tape.use_nodes = True
    bs = tape.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (0.62, 0.63, 0.66, 1)
    bs.inputs['Metallic'].default_value = 0.5; bs.inputs['Roughness'].default_value = 0.35
    cx, cz = (lo.x + hi.x) / 2, (lo.z + hi.z) / 2
    for a in (38, -38, 0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, lo.y - 0.01, cz), rotation=(0, math.radians(a), 0))
        o = bpy.context.object; o.scale = ((hi.x - lo.x) * 1.05, 0.004, 0.055); o.data.materials.append(tape)
    print('TV', lo, hi)

papa, prig = L.human(1.0, 0.85, 1.0, 0.3, ['worksuit'], ('short02', 'short'), ('middleage_caucasian_male', 'caucasian_male', 'male'))
mama, mrig = L.human(0.0, 0.8, 0.75, 0.5, ['female_casualsuit02', 'casualsuit'], ('bob02', 'bob', ''), ('middleage_caucasian_female', 'caucasian_female', 'female'))
for r in (prig, mrig):
    for pb in r.pose.bones:
        pb.rotation_mode = 'QUATERNION'

A, B = 132, 132  # shot lengths in frames (5.5 s each)
# shot A: Papa stands proudly next to his taped TV, Mama walks in (real walk mocap), stops and talks (real conversation mocap)
stand(prig, A, 1, (0.45, 0.9), -100, look_deg=-25)
animate(mrig, '82_08.bvh', 400, 44, 1, (-2.3, 0.5), 0, walk=True)
animate(mrig, '18_08.bvh', 300, A - 44, 45, (-0.95, 0.5), -40)
# shot B: Papa explains his genius (real conversation gestures), Mama stands and listens
stand(prig, B, A + 1, (0.45, 0.9), -110, look_deg=-20, seed=7)
stand(mrig, B, A + 1, (-0.4, 0.7), -50, look_deg=20, seed=3)

# faces: expression unit targets (MakeHuman, CC0) keyed over time; mouth flaps while talking
from bl_ext.user_default.mpfb.services import TargetService, LocationService
UNITS = LocationService.get_mpfb_data('targets') + '/expression/units/caucasian/'


def sk(body, unit):
    kb = body.data.shape_keys.key_blocks if body.data.shape_keys else {}
    if unit not in kb:
        TargetService.load_target(body, UNITS + unit + '.target.gz', weight=0.0, name=unit)
    return body.data.shape_keys.key_blocks[unit]


def face(body, frame, **w):
    for u, v in w.items():
        k = sk(body, u.replace('_', '-')); k.value = v; k.keyframe_insert('value', frame=frame)


def talk(body, t0, t1):
    k = sk(body, 'mouth-open')
    f = int(t0 * FPS)
    k.value = 0; k.keyframe_insert('value', frame=f - 1)
    while f < t1 * FPS:
        k.value = 0.12 + 0.38 * abs(math.sin(f * 0.85)); k.keyframe_insert('value', frame=f); f += 2
    k.value = 0; k.keyframe_insert('value', frame=f + 1)


try:
    face(papa, 1, mouth_corner_puller=0.7, eyebrows_left_up=0.4, eyebrows_right_up=0.4)
    face(mama, 1, eyebrows_left_down=0.0, eyebrows_right_down=0.0, mouth_depression=0.0)
    face(mama, 20, eyebrows_left_down=0.8, eyebrows_right_down=0.8, mouth_depression=0.6)
    talk(mama, 1.0, 3.8)
    face(papa, A + 1, mouth_corner_puller=0.9, eye_left_slit=0.3, eye_right_slit=0.3)
    talk(papa, 5.8, 8.9)
    face(papa, 225, mouth_corner_puller=1.0, eye_left_slit=0.5, eye_right_slit=0.5)
    talk(papa, 9.3, 10.4)
except Exception as e:
    print('FACE FAIL', e)

sc = bpy.context.scene
ca = cam('A', (0.0, -3.1, 1.4), (0.0, 0.7, 1.0), 30)
cb = cam('B', (0.15, -1.0, 1.55), (0.45, 0.9, 1.45), 45)
sc.timeline_markers.new('A', frame=1).camera = ca
sc.timeline_markers.new('B', frame=A + 1).camera = cb
sc.camera = ca
sc.frame_start, sc.frame_end = 1, A + B
sc.render.fps = FPS
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', '12')); sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, int(os.environ.get('PCT', '50'))
sc.view_settings.view_transform = 'AgX'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.render.filepath = OUT + '/f_'
if os.environ.get('STILLS'):
    for f in [int(x) for x in os.environ['STILLS'].split(',')]:
        sc.frame_set(f); sc.camera = ca if f <= A else cb
        sc.render.filepath = OUT + '/still_%03d' % f
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print('PROTO OK')
