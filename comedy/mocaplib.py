"""Shared animation library: MakeHuman retarget (CMU mocap / Quaternius UAL), natural standing, faces.
Run: blender -b -P proto.py -- <assets_zip> <bvh_dir> <hdri> <out_dir> <tv_model_or_->
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh_look as L

ZIP, BVH, HDRI, OUT, ASSETS = sys.argv[sys.argv.index("--") + 1:][:5]
FPS, SRC_FPS = 24, 120
STEP = SRC_FPS // FPS


UALMAP = {'Hips': 'def-hips', 'LowerBack': 'def-spine.001', 'Spine': 'def-spine.002', 'Spine1': 'def-spine.003',
          'Neck': 'def-neck', 'Head': 'def-head'}
for side, sd in (('Left', 'l'), ('Right', 'r')):
    UALMAP.update({side + 'Shoulder': 'def-shoulder.' + sd, side + 'Arm': 'def-upper_arm.' + sd, side + 'ForeArm': 'def-forearm.' + sd,
                   side + 'Hand': 'def-hand.' + sd, side + 'UpLeg': 'def-thigh.' + sd, side + 'Leg': 'def-shin.' + sd,
                   side + 'Foot': 'def-foot.' + sd, side + 'ToeBase': 'def-toe.' + sd})
SOMA_FT = [1 / 30]
SOMAMAP = {'Hips': 'Hips', 'LowerBack': 'Spine1', 'Spine': 'Spine2', 'Spine1': 'Chest', 'Neck': 'Neck1', 'Neck1': 'Neck2', 'Head': 'Head'}
for side in ('Left', 'Right'):
    SOMAMAP.update({side + 'Shoulder': side + 'Shoulder', side + 'Arm': side + 'Arm', side + 'ForeArm': side + 'ForeArm', side + 'Hand': side + 'Hand',
                    side + 'UpLeg': side + 'Leg', side + 'Leg': side + 'Shin', side + 'Foot': side + 'Foot', side + 'ToeBase': side + 'ToeBase'})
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
    if ual == 'soma':                                  # Kimodo SOMA skeleton
        w = SOMAMAP.get(name)
        return w if w and w in src.pose.bones else None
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
    if clip.startswith('soma:'):                       # Kimodo text-to-motion BVH (30 fps)
        src = L.load_bvh(clip[5:]); ual = 'soma'
        step = 30 / FPS
    elif ual:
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
        fr = f0 + i * step
        sc.frame_set(int(fr), subframe=fr - int(fr)); bpy.context.view_layer.update()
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
    if ual != True:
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


_TS = [None]


def _svc():
    if _TS[0] is None:
        from bl_ext.user_default.mpfb.services import TargetService, LocationService
        _TS[0] = (TargetService, LocationService.get_mpfb_data('targets') + '/expression/units/caucasian/')
    return _TS[0]


def sk(body, unit):
    TS, UNITS = _svc()
    kb = body.data.shape_keys.key_blocks if body.data.shape_keys else {}
    if unit not in kb:
        TS.load_target(body, UNITS + unit + '.target.gz', weight=0.0, name=unit)
    return body.data.shape_keys.key_blocks[unit]


def face(body, frame, **w):
    for u, v in w.items():
        k = sk(body, u.replace('_', '-')); k.value = v; k.keyframe_insert('value', frame=frame)


def talk(body, t0, t1):
    k = sk(body, 'mouth-open')
    f = int(t0 * FPS)
    k.value = 0; k.keyframe_insert('value', frame=f - 1)
    while f < t1 * FPS:
        k.value = 0.10 + 0.32 * abs(math.sin(f * 0.85)); k.keyframe_insert('value', frame=f); f += 2
    k.value = 0; k.keyframe_insert('value', frame=f + 1)
