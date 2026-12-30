import bpy, math, sys, os, glob
from mathutils import Vector
D = os.environ.get('RBX', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rbx/'))
def load_rb(name):
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{D}{name}/{name}.fbx'); new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            for m in o.data.materials:
                if not m or not m.use_nodes: continue
                for n in m.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image:
                        b = os.path.basename(n.image.filepath).rsplit('.', 1)[0]; c = glob.glob(f'{D}{name}/{b}.*')
                        if c: n.image.filepath = c[0]; n.image.reload()
                        elif 'specular' in b: m.node_tree.nodes.remove(n)
                bs = m.node_tree.nodes.get('Principled BSDF')
                if bs: bs.inputs['Metallic'].default_value = 0; bs.inputs['Roughness'].default_value = .55; bs.inputs['Specular IOR Level'].default_value = .35
    arm = next(o for o in new if o.type == 'ARMATURE')
    for o in new:
        o.animation_data_clear()
    return arm, new
def R(arm, n, v):
    b = arm.pose.bones.get(n)
    if b: b.rotation_mode = 'XYZ'; b.rotation_euler = [math.radians(x) for x in v]
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    arm, objs = load_rb('Male_Adult_01'); a = [float(v) for v in sys.argv[-2].split(',')]
    for s, k in (('L', 1), ('R', -1)):
        R(arm, f'Bip01 {s} Thigh', (0, 0, 90)); R(arm, f'Bip01 {s} Calf', (0, 0, -90)); R(arm, f'Bip01 {s} UpperArm', (a[0] * k, a[1] * k, a[2])); R(arm, f'Bip01 {s} Forearm', (a[3] * k, a[4] * k, a[5]))
    for i, (loc, rot) in enumerate([((4, 0, .9), (90, 0, 90)), ((0, -4, .9), (90, 0, 0))]):
        cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); co.location = loc; co.rotation_euler = [math.radians(v) for v in rot]; cam.lens = 40
        sc.camera = co; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 300, 400; sc.render.filepath = sys.argv[-1] + f'_{i}.png'; bpy.ops.render.render(write_still=True)
