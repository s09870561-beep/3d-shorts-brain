# Sky-bullet FX kit (all procedural graphics, placed and animated by s_shots.go(f)).
# FLASH/FLASH_L/SMOKE at the muzzle, CONFETTI burst, WAKE shock cone, GLINT star, TRACER + TRAIL for wide shots,
# LADDER + GHOST_BURJ + labels (S04), GYRO ring (S05), force ARROWS (S06), PLANK (S07), GHOST_ARC + BRACKET (S08).
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix
D = bpy.data
FX = D.collections["05_FX"]; GR = D.collections["06_Graphics"]
FONT = D.fonts.get("Montserrat-ExtraBold") or D.fonts.load(r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf")

def clean(prefixes):
    for o in [o for o in D.objects if o.name.startswith(prefixes)]: D.objects.remove(o)
clean(("SHREDS", "FLASH", "SMOKE", "CONFETTI", "WAKE", "GLINT", "TRACER", "TRAIL", "LADDER", "GHOST_BURJ", "LBL_", "GYRO", "ARROW_", "PLANK", "DENT", "GHOST_ARC", "BRACKET", "DUST"))

def mat(name):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new, nt.links.new
def oprop(N, name):
    a = N("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = name; return a.outputs["Fac"]

def emit_mat(name, col, strength=5.0, alpha_fresnel=False, alpha=1.0, prop=None):
    """emission; optional object prop multiplies strength and alpha; optional fresnel-soft alpha"""
    m, nt, N, L = mat(name); out = N("ShaderNodeOutputMaterial")
    em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
    st = N("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[0].default_value = strength
    a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[0].default_value = alpha; a.inputs[1].default_value = 1
    if prop:
        p = oprop(N, prop); L(p, st.inputs[1]); L(p, a.inputs[1])
    else:
        st.inputs[1].default_value = 1
    if alpha_fresnel:
        lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .35
        inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L(lw.outputs["Facing"], inv.inputs[1])
        a2 = N("ShaderNodeMath"); a2.operation = "MULTIPLY"; L(a.outputs[0], a2.inputs[0]); L(inv.outputs[0], a2.inputs[1]); af = a2.outputs[0]
    else:
        af = a.outputs[0]
    L(st.outputs[0], em.inputs["Strength"]); L(af, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    m.use_backface_culling = False
    return m

def obj(name, me, coll=FX, parent=None):
    o = D.objects.new(name, me); coll.objects.link(o)
    if parent: o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4)
    o.visible_shadow = False
    return o

def cone(bm, base, tip, r, seg=16, r_tip=0.0):
    base = V(base); tip = V(tip); ax = (tip - base); q = ax.to_track_quat("Z", "Y"); M = Matrix.Translation(base) @ q.to_matrix().to_4x4()
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r_tip, depth=ax.length, matrix=M @ Matrix.Translation((0, 0, ax.length / 2)))
    return res

def mesh_from(bm, name):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return me

# ---------------------------------------------------------------- muzzle flash (local +Y = bore axis, origin = muzzle)
mz = D.objects["T_MUZZLE"]
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.045, matrix=Matrix.Translation((0, .05, 0)) @ Matrix.Diagonal((1, 1.7, 1, 1)))
cone(bm, (0, .02, 0), (0, .42, 0), .075, 20)
for k in range(5):
    a = k * 2 * math.pi / 5 + .3; d = V((math.cos(a), .25, math.sin(a))).normalized()
    cone(bm, (0, .03, 0), V((0, .03, 0)) + d * .15, .028, 10)
fl = obj("FLASH", mesh_from(bm, "FLASH"), parent=mz)
m, nt, N, L = mat("M_Flash"); out = N("ShaderNodeOutputMaterial")
em = N("ShaderNodeEmission"); lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .45
cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1, .78, .45, 1); cr.color_ramp.elements[1].color = (1, .32, .06, 1); L(lw.outputs["Facing"], cr.inputs[0]); L(cr.outputs[0], em.inputs["Color"])
st = N("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[0].default_value = 45; L(oprop(N, "amt"), st.inputs[1]); L(st.outputs[0], em.inputs["Strength"])
tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L(lw.outputs["Facing"], inv.inputs[1])
L(inv.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
try: m.surface_render_method = "BLENDED"
except Exception: pass
fl.data.materials.append(m); fl["amt"] = 0.0
ld = D.lights.new("FLASH_L", "POINT"); ld.color = (1, .62, .32); ld.shadow_soft_size = .1; ld.energy = 0
fll = obj("FLASH_L", ld, parent=mz); fll.location = (0, .15, 0)

# smoke puff: volume ball, density from object prop "dens"
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
sm = obj("SMOKE", mesh_from(bm, "SMOKE"), parent=mz); sm.location = (0, .35, 0); sm.scale = (.2, .2, .2); sm["dens"] = 0.0
m, nt, N, L = mat("M_Smoke"); out = N("ShaderNodeOutputMaterial"); pv = N("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (.62, .62, .62, 1)
tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; L(tc.outputs["Object"], nz.inputs["Vector"])
ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(tc.outputs["Object"], ln.inputs[0])
fall = N("ShaderNodeMapRange"); fall.inputs[1].default_value = .35; fall.inputs[2].default_value = 1.0; fall.inputs[3].default_value = 1; fall.inputs[4].default_value = 0; L(ln.outputs["Value"], fall.inputs[0])
d1 = N("ShaderNodeMath"); d1.operation = "MULTIPLY"; L(nz.outputs["Fac"], d1.inputs[0]); L(fall.outputs[0], d1.inputs[1])
d2 = N("ShaderNodeMath"); d2.operation = "MULTIPLY"; L(d1.outputs[0], d2.inputs[0]); L(oprop(N, "dens"), d2.inputs[1])
d3 = N("ShaderNodeMath"); d3.operation = "MULTIPLY"; d3.inputs[1].default_value = 30; L(d2.outputs[0], d3.inputs[0]); L(d3.outputs[0], pv.inputs["Density"])
L(pv.outputs[0], out.inputs["Volume"]); sm.data.materials.append(m)

# ---------------------------------------------------------------- confetti: 360 quads, positions written by go()
NC = 360; rng = np.random.default_rng(7)
me = D.meshes.new("CONFETTI"); v = np.zeros((NC * 4, 3), np.float32)
me.vertices.add(NC * 4); me.vertices.foreach_set("co", v.ravel())
F = np.arange(NC * 4).reshape(-1, 4); me.loops.add(NC * 4); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
me.polygons.add(NC); me.polygons.foreach_set("loop_start", (np.arange(NC) * 4).astype(np.int32)); me.update(calc_edges=True)
CC = np.array([[.80, .62, .22], [.78, .77, .74], [.78, .52, .50], [.62, .70, .56], [.80, .70, .40]])
ci = rng.integers(0, len(CC), NC); col = np.c_[CC[ci], np.ones(NC)]
a = me.attributes.new("ccol", "FLOAT_COLOR", "FACE"); a.data.foreach_set("color", col.ravel().astype(np.float32))
mt = me.attributes.new("cmet", "FLOAT", "FACE"); mt.data.foreach_set("value", (ci == 0).astype(np.float32) * .9 + (ci == 4).astype(np.float32) * .6)
cf = obj("CONFETTI", me); cf.visible_shadow = True
m, nt, N, L = mat("M_Confetti"); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
at = N("ShaderNodeAttribute"); at.attribute_name = "ccol"; L(at.outputs["Color"], bs.inputs["Base Color"])
am = N("ShaderNodeAttribute"); am.attribute_name = "cmet"; L(am.outputs["Fac"], bs.inputs["Metallic"]); bs.inputs["Roughness"].default_value = .35
m.use_backface_culling = False; me.materials.append(m)

# ---------------------------------------------------------------- shock cone + air ripple around the bullet (bullet +X = nose)
bl = D.objects["BULLET"]
bm = bmesh.new()
cone(bm, (-.20, 0, 0), (.0165, 0, 0), .095, 32)       # Mach cone opening back from the nose tip
bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES_ONLY")
wk = obj("WAKE", mesh_from(bm, "WAKE"), parent=bl); wk["amt"] = 0.0
wk.data.materials.append(emit_mat("M_Wake", (.85, .92, 1.0), 1.2, alpha_fresnel=True, alpha=.45, prop="amt"))
for p in wk.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- glint star (billboard)
me = D.meshes.new("GLINT"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
gl = obj("GLINT", me, GR); gl["amt"] = 0.0
m, nt, N, L = mat("M_Glint"); out = N("ShaderNodeOutputMaterial")
tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sx.inputs[0])
def lin(inp, a, b, op="MULTIPLY_ADD"):
    n = N("ShaderNodeMath"); n.operation = op; L(inp, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
def M_(op, a, b=None, v=None):
    n = N("ShaderNodeMath"); n.operation = op; L(a, n.inputs[0])
    if b is not None: L(b, n.inputs[1])
    elif v is not None: n.inputs[1].default_value = v
    return n.outputs[0]
x = M_("ABSOLUTE", lin(sx.outputs[0], 2, -1)); y = M_("ABSOLUTE", lin(sx.outputs[1], 2, -1))
def streak(u, w):   # thin bright line along the other axis
    a = M_("MAXIMUM", lin(u, -1 / w, 1), v=0)
    return a
h = M_("MULTIPLY", streak(y, .025), M_("MAXIMUM", lin(x, -1, 1), v=0)); vv = M_("MULTIPLY", streak(x, .025), M_("MAXIMUM", lin(y, -1, 1), v=0))
r = M_("SQRT", M_("ADD", M_("MULTIPLY", x, x), M_("MULTIPLY", y, y)))
blob = M_("POWER", M_("MAXIMUM", lin(r, -2.4, 1), v=0), v=2.5)
s = M_("ADD", M_("ADD", h, vv), blob); s = M_("MULTIPLY", s, oprop(N, "amt"))
em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, .92, .78, 1); L(M_("MULTIPLY", s, v=40), em.inputs["Strength"])
tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); L(M_("MINIMUM", s, v=1), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
try: m.surface_render_method = "BLENDED"
except Exception: pass
me.materials.append(m)
c = gl.constraints.new("TRACK_TO"); c.target = D.objects["CAM"]; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"

# ---------------------------------------------------------------- tracer + trail (wide shots)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
tc_ = obj("TRACER", mesh_from(bm, "TRACER"), GR); tc_["amt"] = 1.0
tc_.data.materials.append(emit_mat("M_Tracer", (1, .55, .22), 25, prop="amt"))
cu = D.curves.new("TRAIL", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(63); cu.bevel_depth = 1.0; cu.bevel_resolution = 2
cu.use_fill_caps = True
tl = obj("TRAIL", cu, GR); tl["amt"] = 1.0
cu.materials.append(emit_mat("M_Trail", (1, .62, .30), 6, alpha=.85, prop="amt"))

# ---------------------------------------------------------------- altitude ladder + ghost Burj Khalifa (S04)
def text(name, body, size, col, strength=4, coll=GR, align="CENTER"):
    t = D.curves.new(name, "FONT"); t.body = body; t.font = FONT; t.size = size; t.align_x = align; t.align_y = "CENTER"; t.extrude = size * .04
    o = obj(name, t, coll); t.materials.append(emit_mat("M_" + name, col, strength, prop="amt")); o["amt"] = 1.0; return o
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=1, radius2=1, depth=1, matrix=Matrix.Translation((0, 0, .5)))
ld_ = obj("LADDER", mesh_from(bm, "LADDER"), GR); ld_["amt"] = 1.0
ld_.data.materials.append(emit_mat("M_Ladder", (.70, .86, 1.0), 3, alpha=.9, prop="amt"))
for z, lab in ((828, "828 m"), (2700, "2.7 km")):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); tk = obj("LADDER_tick_%d" % z, mesh_from(bm, "tick"), GR); tk["amt"] = 1.0
    tk.data.materials.append(D.materials["M_Ladder"])
LBL = {}
LBL["828"] = text("LBL_828", "828 m", 1.0, (.75, .88, 1.0))
LBL["burj"] = text("LBL_burj", "TALLEST BUILDING", 1.0, (.75, .88, 1.0))
LBL["27"] = text("LBL_27", "2.7 km", 1.0, (1.0, .82, .18), 6)
# Burj: stepped Y-plan tower 585 m + spire to 828 m
bm = bmesh.new(); steps = [(0, 160, 30), (160, 290, 26), (290, 390, 21), (390, 470, 16), (470, 530, 12), (530, 585, 8)]
for (z0, z1, r) in steps:
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.pi / 2; c_ = V((math.cos(a) * r * .9, math.sin(a) * r * .9, 0))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r * .62, radius2=r * .55, depth=z1 - z0, matrix=Matrix.Translation(c_ + V((0, 0, (z0 + z1) / 2))))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r * .75, radius2=r * .7, depth=z1 - z0, matrix=Matrix.Translation((0, 0, (z0 + z1) / 2)))
bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=6, radius2=.6, depth=243, matrix=Matrix.Translation((0, 0, 585 + 121.5)))
bu = obj("GHOST_BURJ", mesh_from(bm, "GHOST_BURJ"), GR); bu["amt"] = 1.0
bu.data.materials.append(emit_mat("M_Burj", (.62, .82, 1.0), 2.2, alpha_fresnel=True, alpha=.75, prop="amt"))

# ---------------------------------------------------------------- gyro ring (S05): comet head runs round the ring (spin direction)
bm = bmesh.new(); RR, rr = 1.0, .022; nu, nv = 96, 8
for i in range(nu):
    for j in range(nv):
        u = i / nu * 2 * math.pi; w = j / nv * 2 * math.pi
        bm.verts.new(((RR + rr * math.cos(w)) * math.cos(u), (RR + rr * math.cos(w)) * math.sin(u), rr * math.sin(w)))
bm.verts.ensure_lookup_table()
for i in range(nu):
    for j in range(nv):
        a_ = i * nv + j; b_ = ((i + 1) % nu) * nv + j; c2 = ((i + 1) % nu) * nv + (j + 1) % nv; d_ = i * nv + (j + 1) % nv
        bm.faces.new((bm.verts[a_], bm.verts[b_], bm.verts[c2], bm.verts[d_]))
gy = obj("GYRO", mesh_from(bm, "GYRO"), GR); gy["amt"] = 0.0; gy["phase"] = 0.0; gy["draw"] = 0.0
m, nt, N, L = mat("M_Gyro"); out = N("ShaderNodeOutputMaterial")
tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx.inputs[0])
at2 = N("ShaderNodeMath"); at2.operation = "ARCTAN2"; L(sx.outputs[1], at2.inputs[0]); L(sx.outputs[0], at2.inputs[1])
u01 = N("ShaderNodeMath"); u01.operation = "MULTIPLY_ADD"; L(at2.outputs[0], u01.inputs[0]); u01.inputs[1].default_value = 1 / (2 * math.pi); u01.inputs[2].default_value = .5
ph = N("ShaderNodeMath"); ph.operation = "SUBTRACT"; L(u01.outputs[0], ph.inputs[0]); L(oprop(N, "phase"), ph.inputs[1])
fr = N("ShaderNodeMath"); fr.operation = "FRACT"; L(ph.outputs[0], fr.inputs[0])
tail = N("ShaderNodeMath"); tail.operation = "POWER"; L(fr.outputs[0], tail.inputs[0]); tail.inputs[1].default_value = 3
drawm = N("ShaderNodeMath"); drawm.operation = "LESS_THAN"; L(u01.outputs[0], drawm.inputs[0]); L(oprop(N, "draw"), drawm.inputs[1])
base = N("ShaderNodeMath"); base.operation = "MULTIPLY_ADD"; L(tail.outputs[0], base.inputs[0]); base.inputs[1].default_value = .6; base.inputs[2].default_value = .65
s1 = N("ShaderNodeMath"); s1.operation = "MULTIPLY"; L(base.outputs[0], s1.inputs[0]); L(drawm.outputs[0], s1.inputs[1])
s2 = N("ShaderNodeMath"); s2.operation = "MULTIPLY"; L(s1.outputs[0], s2.inputs[0]); L(oprop(N, "amt"), s2.inputs[1])
em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (.30, .66, 1, 1); s3 = N("ShaderNodeMath"); s3.operation = "MULTIPLY"; s3.inputs[1].default_value = 6; L(s2.outputs[0], s3.inputs[0]); L(s3.outputs[0], em.inputs["Strength"])
tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); mn = N("ShaderNodeMath"); mn.operation = "MINIMUM"; mn.inputs[1].default_value = 1; L(s2.outputs[0], mn.inputs[0])
L(mn.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
try: m.surface_render_method = "BLENDED"
except Exception: pass
gy.data.materials.append(m)

# ---------------------------------------------------------------- arrows (unit length along +Z, origin at the tail)
def arrow_mesh(name):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.045, radius2=.045, depth=.74, matrix=Matrix.Translation((0, 0, .37)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=.12, radius2=0, depth=.26, matrix=Matrix.Translation((0, 0, .74 + .13)))
    return mesh_from(bm, name)
am_ = arrow_mesh("ARROW"); am_.materials.append(None)
for n, colr, stv in (("ARROW_drag0", (.25, .62, 1.0), 1.6), ("ARROW_drag1", (.25, .62, 1.0), 1.6), ("ARROW_drag2", (.25, .62, 1.0), 1.6), ("ARROW_grav", (1.0, .62, .02), 1.8), ("ARROW_tail", (.85, .90, 1.0), 1.6)):
    o = obj(n, am_, GR); o["amt"] = 0.0
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = emit_mat("M_" + n, colr, stv, prop="amt")

# ---------------------------------------------------------------- the pine plank (S07) + dent decal + dust
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); pl = obj("PLANK", mesh_from(bm, "PLANK"), D.collections["04_Props"])
pl.scale = (1.30, .24, .038); pl.location = (2.15, -2.35, .019 + .32); pl.rotation_euler = (0, 0, math.radians(-12)); pl.visible_shadow = True
bv = pl.modifiers.new("bevel", "BEVEL"); bv.width = .004; bv.segments = 2
m, nt, N, L = mat("M_Pine"); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 14, 14); L(tc.outputs["Object"], mp.inputs[0])
wv = N("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 2.2; wv.inputs["Distortion"].default_value = 9; wv.inputs["Detail"].default_value = 3; L(mp.outputs[0], wv.inputs["Vector"])
cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.74, .56, .34, 1); cr.color_ramp.elements[1].color = (.58, .38, .20, 1); L(wv.outputs["Fac"], cr.inputs[0]); L(cr.outputs[0], bs.inputs["Base Color"])
rg = N("ShaderNodeMapRange"); rg.inputs[3].default_value = .55; rg.inputs[4].default_value = .80; L(wv.outputs["Fac"], rg.inputs[0]); L(rg.outputs[0], bs.inputs["Roughness"])
bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .15; L(wv.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"])
pl.data.materials.append(m)
# two cinder blocks under it (plank top at 0.238 m)
pl.location = (2.15, -2.35, .20 + .019)
for k, dx in enumerate((-.5, .5)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); b_ = obj("PLANK_block%d" % k, mesh_from(bm, "blk"), D.collections["04_Props"]); b_.visible_shadow = True
    a_ = math.radians(-12); b_.location = (2.15 + dx * math.cos(a_), -2.35 + dx * math.sin(a_), .10); b_.rotation_euler = (0, 0, a_); b_.scale = (.20, .40, .20)
    mb = D.materials.get("M_Plaster")
    if mb: b_.data.materials.append(mb)
me = D.meshes.new("DENT"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
dn = obj("DENT", me, D.collections["04_Props"]); dn["amt"] = 0.0
m, nt, N, L = mat("M_Dent"); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (.12, .08, .05, 1); bs.inputs["Roughness"].default_value = .7
tc = N("ShaderNodeTexCoord"); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(tc.outputs["Object"], ln.inputs[0])
rg = N("ShaderNodeMapRange"); rg.inputs[1].default_value = .35; rg.inputs[2].default_value = 1; rg.inputs[3].default_value = 1; rg.inputs[4].default_value = 0; L(ln.outputs["Value"], rg.inputs[0])
a2 = N("ShaderNodeMath"); a2.operation = "MULTIPLY"; L(rg.outputs[0], a2.inputs[0]); L(oprop(N, "amt"), a2.inputs[1])
tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); L(a2.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(bs.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
try: m.surface_render_method = "BLENDED"
except Exception: pass
me.materials.append(m)
# dust: 80 small quads written by go()
ND = 80; me = D.meshes.new("DUST"); me.vertices.add(ND * 4); me.loops.add(ND * 4); me.loops.foreach_set("vertex_index", np.arange(ND * 4, dtype=np.int32))
me.polygons.add(ND); me.polygons.foreach_set("loop_start", (np.arange(ND) * 4).astype(np.int32)); me.update(calc_edges=True)
du = obj("DUST", me, FX); du["amt"] = 0.0
du.data.materials.append(emit_mat("M_Dust", (.80, .72, .58), .6, alpha=.7, prop="amt"))

# balloon shreds: 40 latex scraps (white, like BAL_H4), positions written by go()
NS = 40; me = D.meshes.new("SHREDS"); me.vertices.add(NS * 4); me.loops.add(NS * 4); me.loops.foreach_set("vertex_index", np.arange(NS * 4, dtype=np.int32))
me.polygons.add(NS); me.polygons.foreach_set("loop_start", (np.arange(NS) * 4).astype(np.int32)); me.update(calc_edges=True)
shr = obj("SHREDS", me, FX); shr.visible_shadow = True
mw = D.materials.get("M_Bal_White")
if mw: me.materials.append(mw)

# ---------------------------------------------------------------- the tilted shot: ghost arc to TARGET, 3 km bracket
TARGET = V((-1030.0, -2816.0 - 26 - 1.3, -18.0 + .16))   # on the sidewalk in front of the target block (block centre -1024,-2816)
def arc_points(n=160):
    m0 = V(D.objects["T_MUZZLE"].matrix_world.translation); dxy = (TARGET - m0); dxy.z = 0; Lh = dxy.length; u = dxy.normalized()
    H = 1150.0; pts = []
    for i in range(n):
        s = i / (n - 1)
        # drag-shaped arc: steep climb, apex at 58 % of the range, steeper fall
        k = .58; z = H * (1 - ((s - k) / (k if s < k else (1 - k))) ** 2)
        z0 = m0.z * (1 - s) + TARGET.z * s
        pts.append(m0 + u * Lh * s + V((0, 0, z + z0 - m0.z)) if s > 0 else m0)
    pts[-1] = TARGET; return pts
cu = D.curves.new("GHOST_ARC", "CURVE"); cu.dimensions = "3D"; P = arc_points(); sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1)
for p_, q in zip(sp.points, P): p_.co = (*q, 1)
cu.bevel_depth = 3.0; cu.bevel_resolution = 2; cu.use_fill_caps = False
ga = obj("GHOST_ARC", cu, GR); ga["amt"] = 0.0
cu.materials.append(emit_mat("M_GhostArc", (.90, .95, 1.0), 5, alpha=.9, prop="amt"))
ga["pts"] = [c for p in P for c in p]
# bracket: line along the ground from the rooftop to the target + end posts + "3 km"
m0 = V((0, 0, 30)); m1 = V((TARGET.x, TARGET.y, 30)); d = m1 - m0
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=4, radius2=4, depth=d.length, matrix=Matrix.Translation((m0 + m1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
for p in (m0, m1): bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=4, radius2=4, depth=120, matrix=Matrix.Translation(p + V((0, 0, 10))))
br = obj("BRACKET", mesh_from(bm, "BRACKET"), GR); br["amt"] = 0.0
br.data.materials.append(emit_mat("M_Bracket", (1.0, .84, .25), 5, prop="amt"))
LBL["3km"] = text("LBL_3km", "3 km", 160, (1.0, .84, .25), 6); LBL["3km"].location = (m0 + m1) / 2 + V((0, 0, 140)); LBL["3km"]["amt"] = 0.0
print("fx ok", [o.name for o in FX.objects][:20], len(GR.objects))
