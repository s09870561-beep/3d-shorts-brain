# FX kit: BRACKET (4 cm depth bracket, yellow), ARROW_00..07 (pale-blue spread arrows), MACH (supersonic shock cone),
# FIBRES (impact fibre puff, driven per frame), FLASH (muzzle flash petals + FLASH_L light), CRACK (rib crack line),
# BRUISE (soft red-purple glow on the skin under the impact). Materials read scene props (VIEW_LAYER attributes)
# so one keyable number fades each effect: a_bracket, a_arrows, a_mach, a_fibres, a_flash, a_crack, a_bruise.
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix
D = bpy.data; S = bpy.context.scene
for k in ("a_bracket", "a_arrows", "a_mach", "a_fibres", "a_flash", "a_crack", "a_bruise"):
    if k not in S: S[k] = 0.0
FX = D.collections["05_FX"]

def emit_mat(name, col, strength, prop, base=None, mult_alpha=1.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    sh = em.outputs[0]
    if base is not None:
        b = N("ShaderNodeBsdfDiffuse"); b.inputs["Color"].default_value = (*base, 1); ad = N("ShaderNodeAddShader"); L(b.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); sh = ad.outputs[0]
    at = N("ShaderNodeAttribute"); at.attribute_type = "VIEW_LAYER"; at.attribute_name = prop
    mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = mult_alpha; L(at.outputs["Fac"], mu.inputs[0])
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(sh, mx.inputs[2])
    out = N("ShaderNodeOutputMaterial"); L(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "DITHERED"; return m, nt

def new_obj(name, bm, mat, col=FX):
    old = D.objects.get(name)
    if old: D.objects.remove(old)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); col.objects.link(o); me.materials.append(mat)
    o.visible_shadow = False; return o

def box(bm, c, s):
    r = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=s, verts=r["verts"]); bmesh.ops.translate(bm, vec=c, verts=r["verts"])

# ---------- BRACKET: along +Y from 0 to 1 (object scale.y = depth); ticks at both ends; lies in the YZ plane
yel, _ = emit_mat("M_YELLOW", (1.0, .72, .10), 1.6, "a_bracket", base=(.8, .6, .1))
bm = bmesh.new()
box(bm, (0, .5, 0), (.0012, 1.0, .0022))                 # shaft (scaled in Y by the object)
o = new_obj("BRACKET", bm, yel)
bm = bmesh.new(); box(bm, (0, 0, 0), (.0012, .0022, .018)); new_obj("BRACKET_T0", bm, yel)
bm = bmesh.new(); box(bm, (0, 0, 0), (.0012, .0022, .018)); new_obj("BRACKET_T1", bm, yel)

# ---------- ARROWS: flat 3D arrows (shaft + head) pointing +X in local space, length 1 = 22 mm
blu, _ = emit_mat("M_ARROW", (.62, .85, 1.0), 2.2, "a_arrows", base=(.6, .8, .95))
for i in range(8):
    bm = bmesh.new()
    pts = [(0, -.0016), (.014, -.0016), (.014, -.0042), (.022, 0), (.014, .0042), (.014, .0016), (0, .0016)]
    top = [bm.verts.new((x, y, .0008)) for x, y in pts]; bot = [bm.verts.new((x, y, -.0008)) for x, y in pts]
    bm.faces.new(top); bm.faces.new(bot[::-1])
    for k in range(len(pts)):
        j = (k + 1) % len(pts); bm.faces.new((top[k], bot[k], bot[j], top[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    new_obj("ARROW_%02d" % i, bm, blu)

# ---------- MACH: open cone, apex at origin pointing +X, half-angle 59.5 deg (Mach 1.16), length 6 cm; fresnel streak shader
m, nt = emit_mat("M_MACH", (.85, .93, 1.0), 1.2, "a_mach")
N, L = nt.nodes.new, nt.links.new
em = next(n for n in nt.nodes if n.type == "EMISSION")
lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .25
tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0])
fd = N("ShaderNodeMapRange"); fd.inputs[1].default_value = 0; fd.inputs[2].default_value = -.06; fd.inputs[3].default_value = 1; fd.inputs[4].default_value = 0; L(sp.outputs["X"], fd.inputs[0])
mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(lw.outputs["Fresnel"], mu.inputs[0]); L(fd.outputs[0], mu.inputs[1])
mu2 = N("ShaderNodeMath"); mu2.operation = "MULTIPLY"; mu2.inputs[1].default_value = 2.5; L(mu.outputs[0], mu2.inputs[0]); L(mu2.outputs[0], em.inputs["Strength"])
mx = next(n for n in nt.nodes if n.type == "MIX_SHADER"); amu = mx.inputs[0].links[0].from_node
mu3 = N("ShaderNodeMath"); mu3.operation = "MULTIPLY"; L(amu.outputs[0], mu3.inputs[0]); L(fd.outputs[0], mu3.inputs[1]); L(mu3.outputs[0], mx.inputs[0])
bm = bmesh.new(); ha = math.radians(59.5); Lc = .06; NS_ = 64; NR = 10
rings = []
for k in range(NR + 1):
    x = -Lc * k / NR; r = -x * math.tan(ha)
    rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * i / NS_), r * math.sin(2 * math.pi * i / NS_))) for i in range(NS_)])
for A_, B_ in zip(rings, rings[1:]):
    for i in range(NS_): bm.faces.new((A_[i], A_[(i + 1) % NS_], B_[(i + 1) % NS_], B_[i]))
for f in bm.faces: f.smooth = True
new_obj("MACH", bm, m)

# ---------- FIBRES: 90 short strands (quads), positions written per frame by s_shots
fib, _ = emit_mat("M_FIBRE", (.0, .0, .0), 0.0, "a_fibres", base=(.62, .48, .14))
bm = bmesh.new()
for i in range(90):
    vs = [bm.verts.new((0, 0, 0)) for _ in range(4)]; bm.faces.new(vs)
o = new_obj("FIBRES", bm, fib)

# ---------- FLASH: muzzle flash, 7 petals around +X + a core sphere; FLASH_L point light
fl, _ = emit_mat("M_FLASH", (1.0, .62, .22), 14.0, "a_flash")
bm = bmesh.new()
r = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=.012); bmesh.ops.scale(bm, vec=(2.2, 1, 1), verts=r["verts"]); bmesh.ops.translate(bm, vec=(.02, 0, 0), verts=r["verts"])
for i in range(7):
    a = 2 * math.pi * i / 7; d = V((.55, math.cos(a), math.sin(a))).normalized()
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=.007, radius2=0, depth=.05)
    q = V((0, 0, 1)).rotation_difference(d); bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 0), matrix=q.to_matrix())
    bmesh.ops.translate(bm, vec=d * .03, verts=r["verts"])
new_obj("FLASH", bm, fl)
ol = D.objects.get("FLASH_L")
if ol is None:
    ld = D.lights.new("FLASH_L", "POINT"); ol = D.objects.new("FLASH_L", ld); D.collections["07_Lights"].objects.link(ol)
ol.data.color = (1, .62, .3); ol.data.shadow_soft_size = .05; ol.data.energy = 0

# ---------- CRACK: jagged line (thin strip) along Z, 3 cm; parented later to the chest bone
ck, _ = emit_mat("M_CRACK", (1.0, .85, .45), 5.0, "a_crack")
bm = bmesh.new(); rng = np.random.default_rng(5); zs = np.linspace(-.016, .016, 13); xs = rng.normal(0, .0018, 13); xs[0] = xs[-1] = 0
L_ = [bm.verts.new((x, -.0006, z)) for x, z in zip(xs, zs)]; R_ = [bm.verts.new((x + .0009, -.0006, z)) for x, z in zip(xs, zs)]
for i in range(12): bm.faces.new((L_[i], R_[i], R_[i + 1], L_[i + 1]))
new_obj("CRACK", bm, ck)

# ---------- BRUISE: disc with radial falloff, faces -Y (out of the chest)
m, nt = emit_mat("M_BRUISE", (.55, .04, .22), 1.6, "a_bruise")
N, L = nt.nodes.new, nt.links.new
tc = N("ShaderNodeTexCoord"); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(tc.outputs["Object"], ln.inputs[0])
mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .045; mr.inputs[2].default_value = 0; mr.interpolation_type = "SMOOTHSTEP"; L(ln.outputs[0], mr.inputs[0])
ns = N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 60; mm = N("ShaderNodeMath"); mm.operation = "MULTIPLY"; L(mr.outputs[0], mm.inputs[0]); L(ns.outputs[0], mm.inputs[1])
mx = next(n for n in nt.nodes if n.type == "MIX_SHADER"); amu = mx.inputs[0].links[0].from_node
m4 = N("ShaderNodeMath"); m4.operation = "MULTIPLY"; L(amu.outputs[0], m4.inputs[0]); L(mm.outputs[0], m4.inputs[1]); L(m4.outputs[0], mx.inputs[0])
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=.05)
bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
new_obj("BRUISE", bm, m)
for n in ("BRACKET", "BRACKET_T0", "BRACKET_T1", "MACH", "FIBRES", "FLASH", "CRACK", "BRUISE") + tuple("ARROW_%02d" % i for i in range(8)):
    D.objects[n].hide_render = True; D.objects[n].hide_viewport = True
print("FX OK")
