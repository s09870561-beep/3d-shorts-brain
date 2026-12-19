# FX for S09-S12: map PIN + "PUERTO RICO" label, a STREAKS pool (fireworks, water splashes, sparks; quads written by go()),
# RIPPLE rings on water, MG muzzle flash (FLASH2 at the machine-gun muzzle).
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix
D = bpy.data
FX = D.collections["05_FX"]; GR = D.collections["06_Graphics"]
for o in [o for o in D.objects if o.name.startswith(("PIN", "LBL_pr", "STREAKS", "RIPPLE", "FLASH2", "MI_MZ"))]: D.objects.remove(o)
def mat(name):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new, nt.links.new
def oprop(N, name):
    a = N("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = name; return a.outputs["Fac"]
def emit_mat(name, col, strength=5.0, alpha=1.0, prop=None):
    m, nt, N, L = mat(name); out = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
    st = N("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[0].default_value = strength
    a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[0].default_value = alpha
    if prop: p = oprop(N, prop); L(p, st.inputs[1]); L(p, a.inputs[1])
    else: st.inputs[1].default_value = 1; a.inputs[1].default_value = 1
    L(st.outputs[0], em.inputs["Strength"]); L(a.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    m.use_backface_culling = False; return m
def obj(name, me, coll=FX):
    o = D.objects.new(name, me); coll.objects.link(o); o.visible_shadow = False; return o

# ---------------------------------------------------------------- map pin (unit: 1 = 100 m tall pin)
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.30, matrix=Matrix.Translation((0, 0, .72)))
bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=.0, radius2=.205, depth=.62, matrix=Matrix.Translation((0, 0, .31)))
bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=.11, matrix=Matrix.Translation((0, -.27, .78)))   # white dot (front)
me = D.meshes.new("PIN"); bm.to_mesh(me); bm.free()
pin = obj("PIN", me, GR); pin.visible_shadow = True; pin["amt"] = 1.0
m, nt, N, L = mat("M_Pin"); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
bs.inputs["Base Color"].default_value = (.78, .06, .05, 1); bs.inputs["Roughness"].default_value = .25; bs.inputs["Coat Weight"].default_value = .6
bs.inputs["Emission Color"].default_value = (1, .12, .08, 1); bs.inputs["Emission Strength"].default_value = .6
me.materials.append(m)
for p in me.polygons: p.use_smooth = True
FONT = D.fonts.get("Montserrat-ExtraBold") or D.fonts.load(r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf")
t = D.curves.new("LBL_pr", "FONT"); t.body = "PUERTO RICO"; t.font = FONT; t.size = 1.0; t.align_x = "CENTER"; t.align_y = "CENTER"; t.extrude = .03
lb = obj("LBL_pr", t, GR); t.materials.append(emit_mat("M_LBL_pr", (1.0, .95, .88), 4, prop="amt")); lb["amt"] = 0.0

# ---------------------------------------------------------------- streak pool: NS thin quads with per-face colour + strength
NS = 900
me = D.meshes.new("STREAKS"); me.vertices.add(NS * 4); me.loops.add(NS * 4); me.loops.foreach_set("vertex_index", np.arange(NS * 4, dtype=np.int32))
me.polygons.add(NS); me.polygons.foreach_set("loop_start", (np.arange(NS) * 4).astype(np.int32)); me.update(calc_edges=True)
me.attributes.new("scol", "FLOAT_COLOR", "FACE"); me.attributes.new("sstr", "FLOAT", "FACE")
st = obj("STREAKS", me, FX)
m, nt, N, L = mat("M_Streaks"); out = N("ShaderNodeOutputMaterial")
ac = N("ShaderNodeAttribute"); ac.attribute_name = "scol"; asr = N("ShaderNodeAttribute"); asr.attribute_name = "sstr"
em = N("ShaderNodeEmission"); L(ac.outputs["Color"], em.inputs["Color"]); L(asr.outputs["Fac"], em.inputs["Strength"])
# soft across the streak width (uv-less: use the face's own generated coords is unreliable) -> plain additive look via transparency mix
tr = N("ShaderNodeBsdfTransparent"); ad = N("ShaderNodeAddShader"); L(em.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs["Surface"])
try: m.surface_render_method = "BLENDED"
except Exception: pass
m.use_backface_culling = False; me.materials.append(m)

# ---------------------------------------------------------------- ripple rings (pool of 14), on water
bm = bmesh.new(); RR, rr = 1.0, .05; nu, nv = 64, 6
for i in range(nu):
    for j in range(nv):
        u = i / nu * 2 * math.pi; w = j / nv * 2 * math.pi
        bm.verts.new(((RR + rr * math.cos(w)) * math.cos(u), (RR + rr * math.cos(w)) * math.sin(u), rr * .3 * math.sin(w)))
bm.verts.ensure_lookup_table()
for i in range(nu):
    for j in range(nv):
        a_ = i * nv + j; b_ = ((i + 1) % nu) * nv + j; c_ = ((i + 1) % nu) * nv + (j + 1) % nv; d_ = i * nv + (j + 1) % nv
        bm.faces.new((bm.verts[a_], bm.verts[b_], bm.verts[c_], bm.verts[d_]))
rme = D.meshes.new("RIPPLE"); bm.to_mesh(rme); bm.free()
rm = emit_mat("M_Ripple", (.85, .95, 1.0), .8, alpha=.8, prop="amt")
for k in range(14):
    o = obj("RIPPLE_%02d" % k, rme, FX); o["amt"] = 0.0
    if k == 0: rme.materials.append(rm)

# ---------------------------------------------------------------- MG muzzle + its flash
mg = D.objects["MG_ROOT"]; bpy.context.view_layer.update()
mz = next((o for o in D.objects if o.name.startswith("muzzle") and o.type == "MESH"), None)
top = max((o.matrix_world @ V(c) for o in [mz] for c in o.bound_box), key=lambda p: p.z) if mz else mg.matrix_world.translation + V((0, 0, 1))
e = D.objects.new("MI_MZ", None); D.collections["02_Sets"].objects.link(e); e.location = V((mg.matrix_world.translation.x, mg.matrix_world.translation.y, top.z + .02))
e.rotation_euler = (math.radians(-90), 0, 0)        # local +Y -> world +Z (bore axis up)
f2 = D.objects.new("FLASH2", D.objects["FLASH"].data); FX.objects.link(f2); f2.parent = e; f2.matrix_parent_inverse = Matrix.Identity(4); f2["amt"] = 0.0; f2.visible_shadow = False
print("fx2 ok, MG muzzle at", e.location[:])
