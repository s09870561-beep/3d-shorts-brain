# Meteor reel - fireball head + GN smoke/plasma trail for the hook sky (seen through the classroom window).
# Path param s: s=0 at f1, s=1 at f81 (hook speed). GN line runs s=-3 .. s=6; head factor h=(s+3)/9.
import bpy, math
from mathutils import Vector

sc = bpy.context.scene
FX = bpy.data.collections['06_FX']
LC = bpy.data.collections['07_Lights_Cams']
CAM_EYE = Vector((0.45, -2.05, 1.25))
D = 1400.0

def sky_dir(az, el):
    az, el = math.radians(az), math.radians(el)
    return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))

Q1 = CAM_EYE + D * sky_dir(5, 17.0)    # head at f1
Q2 = CAM_EYE + D * sky_dir(-9, 10.0)    # head at f81
def S(s):
    return Q1 + (Q2 - Q1) * s
P0, P1 = S(-3.0), S(6.0)
sc['met_P0'] = list(P0); sc['met_P1'] = list(P1)

for n in ('METEOR_Head', 'METEOR_Halo', 'METEOR_Trail', 'L_Fireball'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)

# ---------- materials ----------
def emit_mat(name, rgb, strength, halo=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
    em = nt.nodes.new('ShaderNodeEmission'); em.location = (0, 0)
    em.inputs['Color'].default_value = (*rgb, 1); em.inputs['Strength'].default_value = strength
    if not halo:
        nt.links.new(em.outputs[0], out.inputs[0]); return m
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.location = (-400, 200); lw.inputs['Blend'].default_value = 0.5
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.location = (-200, 200)
    inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.location = (0, 200)
    pw.inputs[1].default_value = 4.0; nt.links.new(inv.outputs[0], pw.inputs[0])
    ms = nt.nodes.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.location = (150, 200)
    ms.inputs[1].default_value = strength; nt.links.new(pw.outputs[0], ms.inputs[0])
    nt.links.new(ms.outputs[0], em.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.location = (0, -150)
    ad = nt.nodes.new('ShaderNodeAddShader'); ad.location = (300, 0)
    nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0])
    m.surface_render_method = 'BLENDED'
    return m

M_head = emit_mat('M_MeteorHead', (1.0, 0.78, 0.52), 4000.0)
M_halo = emit_mat('M_MeteorHalo', (1.0, 0.60, 0.28), 4.0, halo=True)

# trail: emission by 'glow' attribute (hot near head), smoke body, soft fresnel edges
m = bpy.data.materials.get('M_Trail') or bpy.data.materials.new('M_Trail')
m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (1200, 0)
at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'glow'; at.location = (-800, 300)
smoke = nt.nodes.new('ShaderNodeBsdfPrincipled'); smoke.location = (200, -200)
smoke.inputs['Base Color'].default_value = (0.74, 0.73, 0.71, 1); smoke.inputs['Roughness'].default_value = 1.0
smoke.inputs['Subsurface Weight'].default_value = 0.0
smoke.inputs['Emission Color'].default_value = (1.0, 0.62, 0.30, 1)
gs = nt.nodes.new('ShaderNodeMath'); gs.operation = 'MULTIPLY'; gs.location = (-500, 300)
gs.inputs[1].default_value = 22.0
nt.links.new(at.outputs['Fac'], gs.inputs[0]); nt.links.new(gs.outputs[0], smoke.inputs['Emission Strength'])
lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.location = (-800, 0); lw.inputs['Blend'].default_value = 0.5
inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.location = (-600, 0)
inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.location = (-400, 0)
pw.inputs[1].default_value = 1.6; nt.links.new(inv.outputs[0], pw.inputs[0])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.location = (-600, -250)
nz.inputs['Scale'].default_value = 0.004; nz.inputs['Detail'].default_value = 5.0; nz.inputs['Roughness'].default_value = 0.6
tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-800, -250)
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
nr = nt.nodes.new('ShaderNodeMapRange'); nr.location = (-400, -250)
nr.inputs['From Min'].default_value = 0.35; nr.inputs['From Max'].default_value = 0.65
nr.inputs['To Min'].default_value = 0.35; nr.inputs['To Max'].default_value = 1.0
nt.links.new(nz.outputs['Fac'], nr.inputs['Value'])
al = nt.nodes.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; al.location = (-200, 0)
nt.links.new(pw.outputs[0], al.inputs[0]); nt.links.new(nr.outputs['Result'], al.inputs[1])
al2 = nt.nodes.new('ShaderNodeMath'); al2.operation = 'MULTIPLY'; al2.location = (0, 0)
al2.inputs[1].default_value = 0.9; nt.links.new(al.outputs[0], al2.inputs[0])
tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.location = (400, 100)
mx = nt.nodes.new('ShaderNodeMixShader'); mx.location = (800, 0)
nt.links.new(al2.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(smoke.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs[0])
m.surface_render_method = 'BLENDED'
M_trail = m

# ---------- GN trail ----------
ng = bpy.data.node_groups.get('GN_MeteorTrail')
if ng: bpy.data.node_groups.remove(ng)
ng = bpy.data.node_groups.new('GN_MeteorTrail', 'GeometryNodeTree')
ng.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
s_head = ng.interface.new_socket(name='Head', in_out='INPUT', socket_type='NodeSocketFloat')
s_head.default_value = 0.333
s_glow = ng.interface.new_socket(name='GlowLen', in_out='INPUT', socket_type='NodeSocketFloat')
s_glow.default_value = 260.0
ng.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes; L = ng.links
gi = N.new('NodeGroupInput'); gi.location = (-1600, 0)
go = N.new('NodeGroupOutput'); go.location = (1400, 0)
line = N.new('GeometryNodeCurvePrimitiveLine'); line.location = (-1400, 200)
line.inputs['Start'].default_value = P0; line.inputs['End'].default_value = P1
trim = N.new('GeometryNodeTrimCurve'); trim.location = (-1200, 200); trim.mode = 'FACTOR'
L.new(line.outputs[0], trim.inputs['Curve'])
end_sock = [s for s in trim.inputs if s.name == 'End' and s.enabled][0]
L.new(gi.outputs['Head'], end_sock)
rs = N.new('GeometryNodeResampleCurve'); rs.location = (-1000, 200)
rs.inputs['Mode'].default_value = 'Length'
L.new(trim.outputs[0], rs.inputs['Curve'])
len_sock = [s for s in rs.inputs if s.name == 'Length' and s.enabled]
if len_sock: len_sock[0].default_value = 15.0
else:
    rs.inputs['Count'].default_value = 600
sp = N.new('GeometryNodeSplineParameter'); sp.location = (-1000, -200)
sl = N.new('GeometryNodeSplineLength'); sl.location = (-1000, -400)
dist = N.new('ShaderNodeMath'); dist.operation = 'SUBTRACT'; dist.location = (-800, -300)
L.new(sl.outputs['Length'], dist.inputs[0]); L.new(sp.outputs['Length'], dist.inputs[1])
# radius: 9 m at head, widening to ~55 m over 4 km of age
age = N.new('ShaderNodeMapRange'); age.location = (-600, -300)
age.inputs['From Min'].default_value = 0.0; age.inputs['From Max'].default_value = 4000.0
age.inputs['To Min'].default_value = 34.0; age.inputs['To Max'].default_value = 230.0
L.new(dist.outputs[0], age.inputs['Value'])
setr = N.new('GeometryNodeSetCurveRadius'); setr.location = (-600, 200)
L.new(rs.outputs[0], setr.inputs['Curve']); L.new(age.outputs['Result'], setr.inputs['Radius'])
# glow = exp(-dist / GlowLen)
dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.location = (-600, -550)
L.new(dist.outputs[0], dv.inputs[0]); L.new(gi.outputs['GlowLen'], dv.inputs[1])
ng_ = N.new('ShaderNodeMath'); ng_.operation = 'MULTIPLY'; ng_.location = (-450, -550)
ng_.inputs[1].default_value = -1.0; L.new(dv.outputs[0], ng_.inputs[0])
ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; ex.location = (-300, -550)
L.new(ng_.outputs[0], ex.inputs[0])
st = N.new('GeometryNodeStoreNamedAttribute'); st.location = (-400, 200)
st.data_type = 'FLOAT'; st.domain = 'POINT'; st.inputs['Name'].default_value = 'glow'
L.new(setr.outputs[0], st.inputs['Geometry']); L.new(ex.outputs[0], st.inputs['Value'])
prof = N.new('GeometryNodeCurvePrimitiveCircle'); prof.location = (-400, -100)
prof.inputs['Resolution'].default_value = 14; prof.inputs['Radius'].default_value = 1.0
c2m = N.new('GeometryNodeCurveToMesh'); c2m.location = (-150, 200)
L.new(st.outputs[0], c2m.inputs['Curve']); L.new(prof.outputs[0], c2m.inputs['Profile Curve'])
if 'Fill Caps' in c2m.inputs: c2m.inputs['Fill Caps'].default_value = True
# billow: displace along normal by noise
pos = N.new('GeometryNodeInputPosition'); pos.location = (0, -200)
nzn = N.new('ShaderNodeTexNoise'); nzn.location = (150, -200)
nzn.inputs['Scale'].default_value = 0.006; nzn.inputs['Detail'].default_value = 3.0
L.new(pos.outputs[0], nzn.inputs['Vector'])
nrm = N.new('GeometryNodeInputNormal'); nrm.location = (150, -450)
sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.location = (350, -200)
sub.inputs[1].default_value = 0.5; L.new(nzn.outputs['Fac'], sub.inputs[0])
sc_ = N.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.location = (500, -350)
L.new(nrm.outputs[0], sc_.inputs[0])
amp = N.new('ShaderNodeMath'); amp.operation = 'MULTIPLY'; amp.location = (500, -200)
amp.inputs[1].default_value = 60.0; L.new(sub.outputs[0], amp.inputs[0])
L.new(amp.outputs[0], sc_.inputs['Scale'])
setp = N.new('GeometryNodeSetPosition'); setp.location = (700, 200)
L.new(c2m.outputs[0], setp.inputs['Geometry']); L.new(sc_.outputs[0], setp.inputs['Offset'])
ssm = N.new('GeometryNodeSetShadeSmooth'); ssm.location = (900, 200)
L.new(setp.outputs[0], ssm.inputs['Geometry'])
smat = N.new('GeometryNodeSetMaterial'); smat.location = (1100, 200)
smat.inputs['Material'].default_value = M_trail
L.new(ssm.outputs[0], smat.inputs['Geometry']); L.new(smat.outputs[0], go.inputs[0])

me = bpy.data.meshes.new('METEOR_Trail')
trail = bpy.data.objects.new('METEOR_Trail', me); FX.objects.link(trail)
md = trail.modifiers.new('Trail', 'NODES'); md.node_group = ng
trail.visible_shadow = False

def set_head(frame, s):
    h = (s + 3.0) / 9.0
    md.properties.inputs['Head'].value = h if hasattr(md, 'properties') else None

# head + halo
bpy.ops.mesh.primitive_uv_sphere_add  # (not used: context-free build below)
import bmesh
def sphere(name, r, mat):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); FX.objects.link(o); me.materials.append(mat)
    o.visible_shadow = False
    return o
head = sphere('METEOR_Head', 28.0, M_head)
halo = sphere('METEOR_Halo', 190.0, M_halo)
halo.parent = head
halo.hide_render = True; halo.hide_viewport = True   # bloom comes from the compositor glare

# keyframes: linear motion along s
def key_linear(fr, s):
    head.location = S(s); head.keyframe_insert('location', frame=fr)
for fr, s in ((1, 0.0), (81, 1.0)):
    key_linear(fr, s)

# animate GN Head input with the same linear timing
def gn_key(fr, s):
    ident = [i.identifier for i in ng.interface.items_tree
             if getattr(i, 'name', '') == 'Head' and getattr(i, 'in_out', '') == 'INPUT'][0]
    sock = getattr(md.properties.inputs, ident)
    sock.value = (s + 3.0) / 9.0
    sock.keyframe_insert('value', frame=fr)
gn_key(1, 0.0); gn_key(81, 1.0)

def linearize(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return
    act = ad.action
    curves = []
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])):
        curves = list(act.fcurves)
    else:
        for layer in getattr(act, 'layers', []):
            for strip in layer.strips:
                for cb in strip.channelbags:
                    curves += list(cb.fcurves)
    for fc in curves:
        fc.extrapolation = 'LINEAR'
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
linearize(head); linearize(trail)

# fireball light (warm, from the meteor direction into the room)
ld = bpy.data.lights.new('L_Fireball', 'SUN')
ld.color = (1.0, 0.58, 0.28); ld.energy = 7.0; ld.angle = math.radians(3)
lf = bpy.data.objects.new('L_Fireball', ld); LC.objects.link(lf)
lf.location = CAM_EYE + Vector((0, 5, 3))
tc_ = lf.constraints.new('TRACK_TO'); tc_.target = head; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
# sun lamp points along -Z toward target; we want light travelling FROM head INTO room -> track the room instead
lf.constraints.remove(tc_)
d = (CAM_EYE - S(0.5)).normalized()
lf.rotation_mode = 'QUATERNION'
lf.rotation_quaternion = d.to_track_quat('-Z', 'Y')
print('meteor ok, P0', [round(v) for v in P0], 'Q1', [round(v) for v in Q1])
