# Meteor reel - hook upgrade: blinding fireball (layered corona + anamorphic streak + sky glow sprites),
# light that rides the meteor (shadows sweep through the room), thicker smoke trail, sky brightening to the peak.
import bpy, bmesh, math
from mathutils import Vector
D = bpy.data; sc = bpy.context.scene
FX = D.collections['06_FX']
head = D.objects['METEOR_Head']; cam = D.objects['CAM_Main']
CAM_EYE = Vector((0.45, -2.05, 1.25))

# ---------------- brightness envelope (frames -> multiplier) ----------------
ENV = [(1, 0.55), (30, 0.75), (50, 1.0), (62, 1.35), (70, 2.2), (74, 1.6), (83, 1.2), (118, 0.8), (160, 0.35), (240, 0.12), (300, 0.0)]

# ---------------- sprite material: radial gradient emission, additive ----------------
def sprite_mat(name, rgb, strength, power, aspect=1.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    tc = N.new('ShaderNodeTexCoord')
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0)
    L.new(tc.outputs['UV'], sub.inputs[0])
    scl = N.new('ShaderNodeVectorMath'); scl.operation = 'MULTIPLY'; scl.inputs[1].default_value = (2.0, 2.0 * aspect, 0)
    L.new(sub.outputs[0], scl.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(scl.outputs[0], ln.inputs[0])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; inv.use_clamp = True
    L.new(ln.outputs['Value'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power
    L.new(inv.outputs[0], pw.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.name = 'STRENGTH'; st.inputs[1].default_value = strength
    L.new(pw.outputs[0], st.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*rgb, 1)
    L.new(st.outputs[0], em.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader')
    L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs[0])
    m.surface_render_method = 'BLENDED'
    return m

def sprite(name, size_x, size_y, mat):
    o = D.objects.get(name)
    if o: D.objects.remove(o, do_unlink=True)
    me = D.meshes.new(name); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    vs = [bm.verts.new(v) for v in ((-size_x, -size_y, 0), (size_x, -size_y, 0), (size_x, size_y, 0), (-size_x, size_y, 0))]
    f = bm.faces.new(vs)
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = D.objects.new(name, me); FX.objects.link(o)
    o.parent = head; o.location = (0, 0, 0)
    tt = o.constraints.new('TRACK_TO'); tt.target = cam; tt.track_axis = 'TRACK_Z'; tt.up_axis = 'UP_Y'
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = True
    return o

core = sprite('METEOR_Corona', 160, 160, sprite_mat('M_Corona', (1.0, 0.86, 0.66), 70.0, 2.6))
glow = sprite('METEOR_SkyGlow', 1400, 1400, sprite_mat('M_SkyGlow', (1.0, 0.72, 0.45), 2.2, 2.2))
streak = sprite('METEOR_Streak', 900, 60, sprite_mat('M_Streak', (1.0, 0.80, 0.60), 9.0, 3.0))
# the streak stays horizontal on screen: TRACK_TO with up_axis Y keeps its X roughly level

def key_strength(mat, base):
    s = mat.node_tree.nodes['STRENGTH'].inputs[1]
    for fr, k in ENV:
        s.default_value = base * k; s.keyframe_insert('default_value', frame=fr)
key_strength(D.materials['M_Corona'], 70.0)
key_strength(D.materials['M_SkyGlow'], 2.2)
key_strength(D.materials['M_Streak'], 9.0)
em_head = next(n for n in D.materials['M_MeteorHead'].node_tree.nodes if n.type == 'EMISSION').inputs['Strength']
for fr, k in ENV:
    em_head.default_value = 4000 * k; em_head.keyframe_insert('default_value', frame=fr)

# ---------------- the light rides the meteor: shadows sweep ----------------
lf = D.objects['L_Fireball']
for c in list(lf.constraints): lf.constraints.remove(c)
tgt = D.objects.get('FIREBALL_Target') or D.objects.new('FIREBALL_Target', None)
if tgt.name not in D.collections['07_Lights_Cams'].objects: D.collections['07_Lights_Cams'].objects.link(tgt)
tgt.location = CAM_EYE
cl = lf.constraints.new('COPY_LOCATION'); cl.target = head
dt = lf.constraints.new('DAMPED_TRACK'); dt.target = tgt; dt.track_axis = 'TRACK_NEGATIVE_Z'
ld = lf.data
ld.angle = math.radians(1.2)          # crisp shadows from a small, bright source
# energy follows the envelope but only for the hook + pull-back (other shots keep their own keys)
fc_exist = ld.animation_data and ld.animation_data.action
for fr, k in ENV:
    ld.energy = 10.0 * k; ld.keyframe_insert('energy', frame=fr)
    ld.color = (1.0, 0.62 + 0.10 * min(k, 2) / 2, 0.32 + 0.20 * min(k, 2) / 2); ld.keyframe_insert('color', frame=fr)

# ---------------- sky brightens toward the peak (world strength) ----------------
wnt = sc.world.node_tree
bg = next(n for n in wnt.nodes if n.type == 'BACKGROUND')
for fr, k in ENV:
    bg.inputs['Strength'].default_value = 0.45 * (0.85 + 0.4 * k); bg.inputs['Strength'].keyframe_insert('default_value', frame=fr)
bg.inputs['Strength'].default_value = 0.45; bg.inputs['Strength'].keyframe_insert('default_value', frame=300)

# ---------------- thicker, longer smoke trail ----------------
ng = D.node_groups['GN_MeteorTrail']
age = next(n for n in ng.nodes if n.type == 'MAP_RANGE')
age.inputs['To Min'].default_value = 85.0; age.inputs['To Max'].default_value = 520.0
md = D.objects['METEOR_Trail'].modifiers['Trail']
gid = [i.identifier for i in ng.interface.items_tree if getattr(i, 'name', '') == 'GlowLen' and i.in_out == 'INPUT'][0]
getattr(md.properties.inputs, gid).value = 650.0
amp = [n for n in ng.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 60.0) < 1e-3]
if amp: amp[0].inputs[1].default_value = 110.0
tm = D.materials['M_Trail']; pb = next(n for n in tm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
pb.inputs['Base Color'].default_value = (0.78, 0.76, 0.73, 1)
print('hook fireball ok')

# trail opacity: solid core, soft rim (was inverted: rim-only)
nt = tm.node_tree
lw = next(n for n in nt.nodes if n.type == 'LAYER_WEIGHT')
pw = next(n for n in nt.nodes if n.type == 'MATH' and n.operation == 'POWER')
for l in list(pw.inputs[0].links): nt.links.remove(l)
nt.links.new(lw.outputs['Facing'], pw.inputs[0])
pw.inputs[1].default_value = 0.65
lw.inputs['Blend'].default_value = 0.35
print('trail opacity fixed')

# Blender 5: Curve to Mesh ignores curve radius unless it is fed into Scale
c2m = next(n for n in ng.nodes if n.type == 'CURVE_TO_MESH')
if not c2m.inputs['Scale'].is_linked:
    rad = ng.nodes.new('GeometryNodeInputRadius')
    ng.links.new(rad.outputs[0], c2m.inputs['Scale'])
print('trail radius wired')
