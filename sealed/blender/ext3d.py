"""Outside shot: the airliner parked at the gate, Las Vegas July sun (Nishita sky). python3 -I ext3d.py <out.png>  env: CAM, TGT, LENS, SAMP, RES"""
import bpy, math, sys, os, time
from mathutils import Vector
OUT = sys.argv[-1]; SAMP = int(os.environ.get('SAMP', 32)); W, H = [int(v) for v in os.environ.get('RES', '540x960').split('x')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(name, col, rough=.5, metal=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; return m
def smooth(o, lvl=2):
    for p in o.data.polygons: p.use_smooth = True
    if lvl: md = o.modifiers.new('s', 'SUBSURF'); md.levels = lvl; md.render_levels = lvl
white = mat('paint', (.92, .93, .95), .25, 0, .6); belly = mat('belly', (.62, .65, .7), .35, .3); blue = mat('blue', (.04, .12, .4), .3, 0, .5); glass = mat('glass', (.02, .025, .03), .05, .2); metal = mat('metal', (.7, .72, .75), .25, .9)
L = 40.0; R = 1.9; Z = 3.4
# fuselage: a cylinder whose end rings are pulled into a nose and a tail cone
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=R, depth=L, location=(0, 0, Z), rotation=(math.radians(90), 0, 0)); f = bpy.context.object; f.data.materials.append(white)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
bm = bmesh.new(); bm.from_mesh(f.data)
for face in list(bm.faces):
    if len(face.verts) > 4: bmesh.ops.delete(bm, geom=[face], context='FACES_ONLY')
bm.to_mesh(f.data); bm.free()
def cap(y0, ys, scales, zs):
    bm = bmesh.new(); bm.from_mesh(f.data); bm.verts.ensure_lookup_table(); ring = [v for v in bm.verts if abs(v.co.z - y0) < 1e-3]   # local z = world -y after the rotation
    edges = [e for e in bm.edges if all(abs(v.co.z - y0) < 1e-3 for v in e.verts)]
    for dy, k, dz in zip(ys, scales, zs):
        r = bmesh.ops.extrude_edge_only(bm, edges=edges); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]; edges = [g for g in r['geom'] if isinstance(g, bmesh.types.BMEdge)]
        for v in nv: v.co.x *= k; v.co.y = v.co.y * k + dz; v.co.z += dy
    bmesh.ops.contextual_create(bm, geom=edges); bm.to_mesh(f.data); bm.free()
cap(L / 2, [1.2, 1.2, 1.0, .8, .5], [.95, .82, .62, .38, .12], [-.05, -.15, -.25, -.3, -.3])        # nose (local +z = world -y)
cap(-L / 2, [-2, -2.5, -2.5, -1.8], [.93, .78, .55, .25], [.15, .35, .55, .7])                      # tail cone rises
smooth(f, 2)
# cockpit windows + cabin window row + doors
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -L / 2 - 3.0, Z + .55)); cw = bpy.context.object; cw.scale = (2.4, 1.2, .35); cw.data.materials.append(glass)
for s in (-1, 1):
    for i in range(34):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.13, depth=.08, location=(s * (R - .01), -15.5 + i * .82, Z + .35), rotation=(0, math.radians(90), 0)); o = bpy.context.object; o.scale = (1, 1, .75); o.data.materials.append(glass)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(s * (R + .005), -16.3, Z - .1)); d = bpy.context.object; d.scale = (.02, .95, 1.85); d.data.materials.append(mat('door', (.85, .86, .88), .3))
    # cheatline
    bpy.ops.mesh.primitive_cube_add(size=1, location=(s * (R + .01), 0, Z - .35)); st = bpy.context.object; st.scale = (.01, L * .92, .12); st.data.materials.append(blue)
# wings, engines, tail
for s in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(size=1); w = bpy.context.object; w.data.materials.append(white)
    me = w.data; vs = me.vertices; root, tip = (0, 3.8, .45), (16 * s, .9, .18)
    for v in vs:
        xl = v.co.x + .5; x = s * (1.6 + xl * 15.0); ch = 6.5 - xl * 4.6; y = 2.0 - xl * 7.0 + (v.co.y + .5) * ch; th = .55 - xl * .38; v.co = Vector((x, y, Z - 1.2 + xl * 1.3 + v.co.z * th))
    smooth(w, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1.05, depth=3.6, location=(s * 5.8, -.6, Z - 2.35), rotation=(math.radians(90), 0, 0)); e = bpy.context.object; e.data.materials.append(belly); smooth(e, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.9, depth=.05, location=(s * 5.8, -2.42, Z - 2.35), rotation=(math.radians(90), 0, 0)); fan = bpy.context.object; fan.data.materials.append(mat('fan', (.05, .05, .06), .3, .8))
    bpy.ops.mesh.primitive_cube_add(size=1); hs = bpy.context.object; hs.data.materials.append(white)
    for v in hs.data.vertices:
        xl = v.co.x + .5; v.co = Vector((s * (.6 + xl * 6.5), L / 2 + 3.2 - xl * 2.2 + (v.co.y + .5) * (3.6 - xl * 2.0), Z + .9 + v.co.z * .25))
    smooth(hs, 1)
bpy.ops.mesh.primitive_cube_add(size=1); fin = bpy.context.object; fin.data.materials.append(blue)
for v in fin.data.vertices:
    zl = v.co.z + .5; v.co = Vector((v.co.x * .35, L / 2 + 1.2 + zl * 3.6 + (v.co.y + .5) * (6 - zl * 3.4), Z + 1.4 + zl * 6.5))
smooth(fin, 1)
for x, y in ((0, -L / 2 - 1), (-2.6, 3.2), (2.6, 3.2)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=.12, depth=Z - .6, location=(x, y, (Z - .6) / 2)); bpy.context.object.data.materials.append(metal)
    for dx in (-.35, .35):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.55, depth=.4, location=(x + dx, y, .55), rotation=(0, math.radians(90), 0)); bpy.context.object.data.materials.append(mat('tyre', (.02, .02, .02), .8))
# ground, markings, jet bridge, terminal, desert hills
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0)); gr = bpy.context.object; gm = mat('tarmac', (.32, .3, .28), .85)
nt = gm.node_tree; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; mix = nt.nodes.new('ShaderNodeMixRGB'); mix.inputs[1].default_value = (.36, .34, .31, 1); mix.inputs[2].default_value = (.24, .23, .22, 1)
nt.links.new(nz.outputs['Fac'], mix.inputs['Fac']); nt.links.new(mix.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); gr.data.materials.append(gm)
yel = mat('yellow', (.9, .7, .05), .6)
for i in range(30): bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -60 + i * 4, .01)); m_ = bpy.context.object; m_.scale = (.3, 2.2, 1); m_.data.materials.append(yel)
conc = mat('concrete', (.72, .7, .66), .8); gl = mat('tglass', (.12, .2, .28), .08, .6)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-8.5, -16.3, Z)); jb = bpy.context.object; jb.scale = (12, 2.7, 2.8); jb.data.materials.append(conc)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-2.9, -16.3, Z)); hb = bpy.context.object; hb.scale = (1.6, 3.0, 3.0); hb.data.materials.append(mat('hood', (.3, .32, .35), .5))
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.25, depth=Z, location=(-11, -16.3, Z / 2)); bpy.context.object.data.materials.append(metal)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-60, -70, 8)); t = bpy.context.object; t.scale = (90, 18, 16); t.data.materials.append(conc)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-60, -60.9, 9)); tg = bpy.context.object; tg.scale = (88, .2, 8); tg.data.materials.append(gl)
for i in range(9):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=40 + (i % 3) * 18, depth=18 + (i % 4) * 9, location=(-260 + i * 70, 300 + (i % 2) * 60, 0)); bpy.context.object.data.materials.append(mat('rock', (.55, .38, .26), .95))
# sky + sun (Nishita): low afternoon sun, very clear desert air
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; wn = sc.world.node_tree; sky = wn.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'NISHITA'
except Exception: pass
for k, v in (('sun_elevation', math.radians(38)), ('sun_rotation', math.radians(130)), ('altitude', 600), ('air_density', .6), ('dust_density', 1.6)):
    if hasattr(sky, k): setattr(sky, k, v)
wn.links.new(sky.outputs[0], wn.nodes['Background'].inputs[0]); wn.nodes['Background'].inputs[1].default_value = .12
bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.data.energy = 3.2; sun.data.angle = math.radians(.6); sun.data.color = (1, .93, .82); sun.rotation_euler = (math.radians(52), 0, math.radians(130))
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = Vector(eval(os.environ.get('CAM', '(17, -38, 1.6)'))); tgt = Vector(eval(os.environ.get('TGT', '(0, -6, 4.0)'))); co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = float(os.environ.get('LENS', 30))
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMP; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = OUT; t0 = time.time(); bpy.ops.render.render(write_still=True); print('render s', round(time.time() - t0, 1))
