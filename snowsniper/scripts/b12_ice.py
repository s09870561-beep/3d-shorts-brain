"""S09-S12 props.
ICE_PATCH : a 0.8 m snow-conforming grid in front of Simo's muzzle (where the blast plume starts). Its material reads
            ob.color: R = wet radius / 0.5 m, G = freeze radius / 0.5 m (frost front), B = sparkle. Outside the wet
            radius it is transparent, so the normal snow shows.
WATER     : the pour stream, a bevelled curve (s_shots moves its 3 points and bevel depth).
SCOPE_FROST : a frost disc on RIFLE_SCOPE's eyepiece glass, grown by ob.color R (0..1).
"""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import layout

C = {c.name: c for c in bpy.data.collections}
O = bpy.data.objects


def link(ob, col='05_FX'):
    if not ob.users_collection:
        C[col].objects.link(ob)
    return ob


def M(t, name):
    return t


# ---------------- ICE_PATCH ----------------
rs = O['RIFLE_S']
mz = rs.matrix_world.translation.copy()
fwd = (rs.matrix_world.to_3x3() @ Vector((0, 1, 0)))
flat = Vector((fwd.x, fwd.y, 0)).normalized()
centre = mz + flat * 0.25
centre.z = layout.ground_z(centre.x, centre.y)
me = bpy.data.meshes.get('ICE_PATCH') or bpy.data.meshes.new('ICE_PATCH')
bm = bmesh.new()
n = 64
S = 0.8
vs = {}
for j in range(n + 1):
    for i in range(n + 1):
        x = (i / n - 0.5) * S
        y = (j / n - 0.5) * S
        wx, wy = centre.x + x, centre.y + y
        vs[i, j] = bm.verts.new((x, y, layout.ground_z(wx, wy) - centre.z + 0.0025))
for j in range(n):
    for i in range(n):
        bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
patch = link(O.get('ICE_PATCH') or O.new('ICE_PATCH', me))
patch.location = centre
# the grid samples ground_z every 1.25 cm but GROUND_NEAR is a coarser mesh: the patch sat under the rendered snow in
# most places (only blotches showed). Wrap it onto the real ground along Z, 3 mm above.
sw = patch.modifiers.get('ONGROUND') or patch.modifiers.new('ONGROUND', 'SHRINKWRAP')
sw.target = O['GROUND_NEAR']
sw.wrap_method = 'PROJECT'
sw.use_project_z = True
sw.use_negative_direction = True
sw.use_positive_direction = True
sw.offset = 0.003
patch.color = (0, 0, 0, 1)
patch.visible_shadow = False

m = bpy.data.materials.get('MAT_WETICE') or bpy.data.materials.new('MAT_WETICE')
m.use_nodes = True
nt = m.node_tree
for nd in list(nt.nodes):
    nt.nodes.remove(nd)
N = nt.nodes.new
L = nt.links.new
out = N('ShaderNodeOutputMaterial')
b = N('ShaderNodeBsdfPrincipled')
L(b.outputs[0], out.inputs['Surface'])
tc = N('ShaderNodeTexCoord')
oi = N('ShaderNodeObjectInfo')
sepc = N('ShaderNodeSeparateColor')
L(oi.outputs['Color'], sepc.inputs[0])
sxyz = N('ShaderNodeSeparateXYZ')
L(tc.outputs['Object'], sxyz.inputs[0])
cxy = N('ShaderNodeCombineXYZ')
L(sxyz.outputs['X'], cxy.inputs['X'])
yk = N('ShaderNodeMath'); yk.operation = 'MULTIPLY'; yk.inputs[1].default_value = 1.35   # longer along the line
L(sxyz.outputs['Y'], yk.inputs[0])
L(yk.outputs[0], cxy.inputs['Y'])
ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
L(cxy.outputs[0], ln.inputs[0])
nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 5.0
L(tc.outputs['Object'], nz.inputs['Vector'])
jit = N('ShaderNodeMath'); jit.operation = 'MULTIPLY_ADD'; jit.inputs[1].default_value = 0.09; jit.inputs[2].default_value = -0.045
L(nz.outputs[0], jit.inputs[0])
dist = N('ShaderNodeMath'); dist.operation = 'ADD'
L(ln.outputs['Value'], dist.inputs[0]); L(jit.outputs[0], dist.inputs[1])   # LENGTH: outputs[0] is the Vector socket


def front(sock_radius_norm, soft):
    """1 inside radius (R*0.5 m), soft edge."""
    r = N('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = 0.5
    L(sock_radius_norm, r.inputs[0])
    d = N('ShaderNodeMath'); d.operation = 'SUBTRACT'
    L(r.outputs[0], d.inputs[0]); L(dist.outputs[0], d.inputs[1])
    k = N('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = 1.0 / soft; k.inputs[2].default_value = 0.5
    k.use_clamp = True
    L(d.outputs[0], k.inputs[0])
    return k.outputs[0]


wet = front(sepc.outputs[0], 0.03)
ice = front(sepc.outputs[1], 0.015)


def mixc(fac, a, bb):
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
    L(fac, mx.inputs['Factor'])
    if isinstance(a, tuple):
        mx.inputs[6].default_value = a
    else:
        L(a, mx.inputs[6])
    mx.inputs[7].default_value = bb
    return mx.outputs[2]


def mixf(fac, a, bb):
    mx = N('ShaderNodeMix'); mx.data_type = 'FLOAT'
    L(fac, mx.inputs['Factor'])
    if isinstance(a, float):
        mx.inputs[2].default_value = a
    else:
        L(a, mx.inputs[2])
    mx.inputs[3].default_value = bb
    return mx.outputs[0]


# v3: the coat reflection carries the ice, not a pale albedo (it read as a matte grey 'fried egg')
col = mixc(ice, mixc(wet, (0.74, 0.77, 0.80, 1), (0.56, 0.60, 0.66, 1)), (0.18, 0.24, 0.30, 1))
L(col, b.inputs['Base Color'])
L(mixf(ice, mixf(wet, 0.8, 0.22), 0.05), b.inputs['Roughness'])
L(ice, b.inputs['Coat Weight'])
b.inputs['Coat Roughness'].default_value = 0.02
L(wet, b.inputs['Alpha'])
# ice crackle + sparkle
vor = N('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 34.0
L(tc.outputs['Object'], vor.inputs['Vector'])
crk = N('ShaderNodeMapRange'); crk.inputs['From Min'].default_value = 0.0; crk.inputs['From Max'].default_value = 0.018   # thin cracks, not paving
L(vor.outputs['Distance'], crk.inputs['Value'])
bmp = N('ShaderNodeBump'); bmp.inputs['Distance'].default_value = 0.002
L(crk.outputs['Result'], bmp.inputs['Height'])
bs = N('ShaderNodeMath'); bs.operation = 'MULTIPLY'; bs.inputs[1].default_value = 0.22
L(ice, bs.inputs[0]); L(bs.outputs[0], bmp.inputs['Strength'])
# a low ripple on the glaze: the gold sky streaks across it
rip = N('ShaderNodeTexNoise'); rip.inputs['Scale'].default_value = 2.0; rip.inputs['Detail'].default_value = 3.0
L(tc.outputs['Object'], rip.inputs['Vector'])
br2 = N('ShaderNodeBump'); br2.inputs['Distance'].default_value = 0.004
L(rip.outputs[0], br2.inputs['Height'])
bs2 = N('ShaderNodeMath'); bs2.operation = 'MULTIPLY'; bs2.inputs[1].default_value = 0.05
L(ice, bs2.inputs[0]); L(bs2.outputs[0], br2.inputs['Strength'])
L(br2.outputs['Normal'], bmp.inputs['Normal'])
L(bmp.outputs['Normal'], b.inputs['Normal'])
vr = N('ShaderNodeTexVoronoi'); vr.inputs['Scale'].default_value = 450.0   # sparse points, not confetti
L(tc.outputs['Object'], vr.inputs['Vector'])
th = N('ShaderNodeMath'); th.operation = 'GREATER_THAN'; th.inputs[1].default_value = 0.985
L(vr.outputs['Color'], th.inputs[0])
sp1 = N('ShaderNodeMath'); sp1.operation = 'MULTIPLY'
L(th.outputs[0], sp1.inputs[0]); L(ice, sp1.inputs[1])
sp2 = N('ShaderNodeMath'); sp2.operation = 'MULTIPLY'
L(sp1.outputs[0], sp2.inputs[0]); L(sepc.outputs[2], sp2.inputs[1])
sp3 = N('ShaderNodeMath'); sp3.operation = 'MULTIPLY'; sp3.inputs[1].default_value = 70.0
L(sp2.outputs[0], sp3.inputs[0])
L(sp3.outputs[0], b.inputs['Emission Strength'])
b.inputs['Emission Color'].default_value = (1.0, 0.86, 0.66, 1)
try:
    m.surface_render_method = 'DITHERED'
except Exception:
    pass
patch.data.materials.clear()
patch.data.materials.append(m)

# ---------------- WATER stream ----------------
cu = bpy.data.curves.get('WATER') or bpy.data.curves.new('WATER', 'CURVE')
cu.dimensions = '3D'
cu.splines.clear()
spl = cu.splines.new('BEZIER')
spl.bezier_points.add(2)
for bp in spl.bezier_points:
    bp.handle_left_type = bp.handle_right_type = 'AUTO'
cu.bevel_depth = 0.006
cu.bevel_resolution = 3
cu.resolution_u = 16
wm = bpy.data.materials.get('MAT_WATER') or bpy.data.materials.new('MAT_WATER')
wm.use_nodes = True
wb = next(nd for nd in wm.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
# glassy, see-through (EEVEE refraction is off here: transmission rendered an opaque pale tube)
wb.inputs['Base Color'].default_value = (0.80, 0.86, 0.92, 1)
wb.inputs['Roughness'].default_value = 0.02
wb.inputs['Transmission Weight'].default_value = 0.0
wb.inputs['Coat Weight'].default_value = 1.0
wb.inputs['Coat Roughness'].default_value = 0.0
wb.inputs['Alpha'].default_value = 0.45
try:
    wm.surface_render_method = 'BLENDED'
except Exception:
    pass
wb.inputs['IOR'].default_value = 1.33
try:
    wm.use_raytrace_refraction = True
except Exception:
    pass
cu.materials.clear()
cu.materials.append(wm)
water = link(O.get('WATER') or O.new('WATER', cu))
water.hide_render = True
water.visible_shadow = False

# ---------------- SCOPE_FROST disc on the eyepiece ----------------
sc = O['RIFLE_SCOPE']
# parked beside him on his LEFT, the sun side (on his right it lay in his shadow, so 'the sun catches it' could not
# happen), rolled onto its side with the scope turned up toward the sun, lifted clear of the snow
sc.location = (-0.80, -0.05, layout.height(-0.80, -0.05) + 0.075)
sc.rotation_euler = (0, math.radians(-62), math.radians(-5))
bpy.context.view_layer.update()
ep = O['RIFLE_SCOPE_SCOPE_EYEPIECE']
fme = bpy.data.meshes.get('SCOPE_FROST') or bpy.data.meshes.new('SCOPE_FROST')
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=0.016)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))  # face -Y/+Y
bm.to_mesh(fme)
bm.free()
fr = link(O.get('SCOPE_FROST') or O.new('SCOPE_FROST', fme), '04_Props')
fr.parent = sc
fr.matrix_parent_inverse = Matrix.Identity(4)
fr.location = ep.location + Vector((0, 0.004, 0))          # 2 mm inside the tube end (outside it showed edge-on)
fr.color = (0, 0, 0, 1)
fm = bpy.data.materials.get('MAT_SCOPEFROST') or bpy.data.materials.new('MAT_SCOPEFROST')
fm.use_nodes = True
ft = fm.node_tree
for nd in list(ft.nodes):
    ft.nodes.remove(nd)
fo = ft.nodes.new('ShaderNodeOutputMaterial')
fb = ft.nodes.new('ShaderNodeBsdfPrincipled')
ft.links.new(fb.outputs[0], fo.inputs['Surface'])
fb.inputs['Base Color'].default_value = (0.78, 0.80, 0.82, 1)
fb.inputs['Roughness'].default_value = 0.6
ftc = ft.nodes.new('ShaderNodeTexCoord')
foi = ft.nodes.new('ShaderNodeObjectInfo')
fsep = ft.nodes.new('ShaderNodeSeparateColor')
ft.links.new(foi.outputs['Color'], fsep.inputs[0])
fln = ft.nodes.new('ShaderNodeVectorMath'); fln.operation = 'LENGTH'
ft.links.new(ftc.outputs['Object'], fln.inputs[0])
fvr = ft.nodes.new('ShaderNodeTexVoronoi'); fvr.inputs['Scale'].default_value = 900.0
ft.links.new(ftc.outputs['Object'], fvr.inputs['Vector'])
# frost grows inward from the rim: alpha = smooth(grow*0.016 - (0.016 - r)) with crystal noise
inv = ft.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 0.0165
ft.links.new(fln.outputs['Value'], inv.inputs[1])
gr = ft.nodes.new('ShaderNodeMath'); gr.operation = 'MULTIPLY'; gr.inputs[1].default_value = 0.019
ft.links.new(fsep.outputs[0], gr.inputs[0])
cr = ft.nodes.new('ShaderNodeMath'); cr.operation = 'MULTIPLY_ADD'; cr.inputs[1].default_value = 0.004
ft.links.new(fvr.outputs['Distance'], cr.inputs[0])
ft.links.new(inv.outputs[0], cr.inputs[2])
dd = ft.nodes.new('ShaderNodeMath'); dd.operation = 'SUBTRACT'
ft.links.new(gr.outputs[0], dd.inputs[0]); ft.links.new(cr.outputs[0], dd.inputs[1])
al = ft.nodes.new('ShaderNodeMath'); al.operation = 'MULTIPLY_ADD'; al.inputs[1].default_value = 400.0
al.inputs[2].default_value = 0.5; al.use_clamp = True
ft.links.new(dd.outputs[0], al.inputs[0])
ft.links.new(al.outputs[0], fb.inputs['Alpha'])
try:
    fm.surface_render_method = 'DITHERED'
except Exception:
    pass
fr.data.materials.clear()
fr.data.materials.append(fm)
print('b12 ok patch at', tuple(round(v, 3) for v in centre))
