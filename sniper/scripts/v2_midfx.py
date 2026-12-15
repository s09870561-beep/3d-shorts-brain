# effects for S02-S09 and S14 (exec inside v2_anim.py after v2_fx.py)
import json, os
F2 = lambda a, b, st=.5: [a + st * i for i in range(int(round((b - a) / st)) + 1)]
seg_f = lambda a, b: [f for f in CF if a - .5 <= f <= b + .5]
def proj(f, P):
    c, q, l = CAMAT[round(f, 3)]; v = q.inverted() @ (V(P) - c); k = 18 / l; return .5 + v.x / -v.z / (2 * k) * 16 / 9, .5 - v.y / -v.z / (2 * k)
PEACH, WHITE, YELLOW = (1.0, .50, .22), (.92, .97, 1.0), (1.0, .60, .05)
def emat(name, c, s):
    m, N, L = newmat(name); o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s; t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); oi = N("ShaderNodeObjectInfo")
    L(oi.outputs["Alpha"], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
E_W, E_P, E_Y = emat("G2_White", WHITE, 1.9), emat("G2_Peach", PEACH, 1.9), emat("G2_Yellow", YELLOW, 1.7)
alpha = lambda o, T: key(o, "color", sorted(T), [(1, 1, 1, T[k]) for k in sorted(T)])

# ====================================================== beams: one Bezier tube with keyed ends
def gn_beam():
    g = D.node_groups.new("GN_Beam", "GeometryNodeTree"); I = g.interface; I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ids = [I.new_socket(n, in_out="INPUT", socket_type="NodeSocketVector").identifier for n in ("P0", "H0", "H1", "P1")] + [I.new_socket(n, in_out="INPUT", socket_type="NodeSocketFloat").identifier for n in ("R0", "R1")]
    I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N = g.nodes.new; L = g.links.new; gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    b = N("GeometryNodeCurvePrimitiveBezierSegment"); b.mode = "POSITION"; b.inputs["Resolution"].default_value = 96
    for a, n in zip(("Start", "Start Handle", "End Handle", "End"), ("P0", "H0", "H1", "P1")): L(gi.outputs[n], b.inputs[a])
    c = N("GeometryNodeCurvePrimitiveCircle"); c.inputs["Resolution"].default_value = 10; c.inputs["Radius"].default_value = 1.0
    sp = N("GeometryNodeSplineParameter"); mr = N("ShaderNodeMapRange"); L(sp.outputs["Factor"], mr.inputs[0]); L(gi.outputs["R0"], mr.inputs[3]); L(gi.outputs["R1"], mr.inputs[4])
    tm = N("GeometryNodeCurveToMesh"); L(b.outputs[0], tm.inputs["Curve"]); L(c.outputs[0], tm.inputs["Profile Curve"]); L(mr.outputs[0], tm.inputs["Scale"]); tm.inputs["Fill Caps"].default_value = True
    s = N("GeometryNodeSetMaterial"); s.name = "MAT"; L(tm.outputs[0], s.inputs[0]); L(s.outputs[0], go.inputs[0]); return g, ids
GB, GI = gn_beam(); GBM = {}
for m_ in (E_W, E_P, E_Y): g = GB.copy(); g.nodes["MAT"].inputs["Material"].default_value = m_; GBM[m_.name] = g
def beam(name, rng, fn, mat, al):
    """fn(f) -> P0, H0, H1, P1, r0, r1"""
    me = D.meshes.new(name); me.from_pydata([(0, 0, 0)], [], []); o = D.objects.new(name, me); col("06_Graphics").objects.link(o); md = o.modifiers.new("GR", "NODES"); md.node_group = GBM[mat.name]
    fs = seg_f(*rng); R_ = [fn(f) for f in fs]
    for j, i in enumerate(GI): key(o, f'modifiers["GR"].properties.inputs.{i}.value', fs, [tuple(r[j]) if j < 4 else r[j] for r in R_])
    o.visible_shadow = False; alpha(o, al); vis(o, [rng]); return o
def straight(a, b): a, b = V(a), V(b); return a, a.lerp(b, 1 / 3), a.lerp(b, 2 / 3), b
def gline(name, rng, A, B, g, r, mat): return beam(name, rng, lambda f: (*straight(A, V(A).lerp(V(B), max(.002, g(f)))), r(f), r(f)), mat, {rng[0]: 1})
def torus(name, R_, r, mat, nrm=(1, 0, 0)):
    bm = bmesh.new(); A, B = 128, 12
    v = [[bm.verts.new(((R_ + r * math.cos(2 * math.pi * j / B)) * math.cos(2 * math.pi * i / A), (R_ + r * math.cos(2 * math.pi * j / B)) * math.sin(2 * math.pi * i / A), r * math.sin(2 * math.pi * j / B))) for j in range(B)] for i in range(A)]
    for i in range(A):
        for j in range(B): bm.faces.new((v[i][j], v[(i + 1) % A][j], v[(i + 1) % A][(j + 1) % B], v[i][(j + 1) % B])).smooth = True
    m = D.meshes.new(name); bm.to_mesh(m); bm.free(); m.materials.append(mat); o = D.objects.new(name, m); col("06_Graphics").objects.link(o)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V(nrm).to_track_quat('Z', 'Y'); o.visible_shadow = False; return o
def pop(f, a, n=9):
    """0 -> 1 with a small overshoot"""
    t = cl((f - a) / n) - 1; return max(.0001, 1 + 2.4 * t ** 3 + 1.4 * t ** 2) if f > a else .0001

# ====================================================== sniper: sand under the body, recoil, breath, wind in the ghillie
X, Y = np.meshgrid(np.arange(SX - 5, SX + 3.4, .03), np.arange(-4, 4, .03), indexing="ij"); u = X - SX; wp = .5 * np.sin(u * 1.1 + np.sin(Y * .8)) + .25 * np.sin(u * 2.3 - Y * 1.4); ph = 2 * np.pi * (Y * .8 + u * .6 + wp * .5) / .24
ed_ = np.clip(np.minimum.reduce([u + 5, 3.4 - u, Y + 4, 4 - Y]) / .9, 0, 1); ed_ = ed_ * ed_ * (3 - 2 * ed_); am_ = np.clip(.35 + .6 * np.sin(u * .9 + 1.6 * np.sin(Y * .7)), .05, 1) * .011; Z = H - .03 + ed_ * (.027 + (.5 + .5 * np.sin(ph + .5 * np.sin(ph))) ** 1.3 * am_)
def gridmesh(name, X, Y, Z, rngs):
    nx, ny = X.shape; P = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(nx - 1)[:, None] * ny + np.arange(ny - 1)[None]; Fq = np.stack([i, i + ny, i + ny + 1, i + 1], -1).reshape(-1, 4)
    me = D.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(Fq.size); me.loops.foreach_set("vertex_index", Fq.ravel().astype(np.int32)); me.polygons.add(len(Fq)); me.polygons.foreach_set("loop_start", np.arange(0, Fq.size, 4, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(Fq), bool)); me.materials.append(D.materials["M_Sand"]); o = D.objects.new(name, me); col("01_Terrain").objects.link(o); vis(o, rngs); return o
gridmesh("SNPATCH", X, Y, Z, [(150, 265), (746, 867), (1123, 1157)])
rif, srg, gil = D.objects["Sketchfab_model.001"], D.objects["SNIPER_rig"], D.objects["SNIPER_ghillie"]
def rk(f, lag): return sum((lambda g: 0 if g <= 0 else .058 * min(1, g / 1.2) * math.exp(-max(0, g - 1.2) / 4.2))(f - a + .4 - lag) for a in (189, 1157))
def br_(f): return 0 if f < 100 else .0030 * math.sin(2 * math.pi * f / 88) * (1 - sm(1150, 1176, f))
fs = sorted(set([1.0] + F2(130, 265, 1) + F2(188, 208) + F2(745, 868, 1) + F2(1122, 1185, 1) + F2(1156, 1176))); L0, L1_, L2_ = rif.location.copy(), srg.location.copy(), gil.location.copy()
key(rif, "location", fs, [(L0.x - rk(f, 0), L0.y, L0.z + rk(f, 0) * .22) for f in fs])
key(srg, "location", fs, [(L1_.x - .85 * rk(f, .9), L1_.y, L1_.z + br_(f) + .10 * rk(f, 1.5)) for f in fs])
key(gil, "location", fs, [(L2_.x - .85 * rk(f, 1.2), L2_.y, L2_.z + br_(f) + .22 * rk(f, 2.2)) for f in fs])
m = gil.modifiers.new("wind", "DISPLACE"); m.texture = tx_; m.texture_coords = "OBJECT"; m.texture_coords_object = we; m.mid_level = .5
key(gil, 'modifiers["wind"].strength', [1, 100, 130, 188, 190, 200, 745, 1157, 1159, 1170, 1180, 1185], [0, 0, .02, .02, .06, .02, .024, .02, .06, .02, 0, 0])
for pb in srg.pose.bones:         # the trigger finger squeezes before the second shot
    if "RightHandIndex" in pb.name and short(pb.name)[-1] in "123":
        pb.rotation_mode = "QUATERNION"; q0 = pb.rotation_quaternion.copy(); q1 = q0 @ Quaternion((1, 0, 0), math.radians(13)); key(srg, f'pose.bones["{pb.name}"].rotation_quaternion', [1, 840, 848, 852, 1143, 1156, 1160, 1172], [q[:] for q in (q0, q0, q0.slerp(q1, .5), q0.slerp(q1, .4), q0.slerp(q1, .4), q1, q1, q0)])
cardk("FILL_S02", (150, 186), lambda f: ((SX + 2.6, -2.6, H + 1.5), (SX, 0, H + .3)), 1.2, 95, (1, .88, .74), SM)
# S03: the flight leaves the sniper's hill and faces its unlit back slopes; warm bounce keeps them sand, not navy
_bl = D.lights.new("BOUNCE_S03", "SUN"); _bl.color = (1, .80, .62); _bl.use_shadow = False; _bl.angle = .5; _bl.specular_factor = .25; _bo = D.objects.new("BOUNCE_S03", _bl); col("07_Camera_Light").objects.link(_bo); _bo.rotation_mode = "QUATERNION"; _bo.rotation_quaternion = V((-.35, .90, -.22)).to_track_quat('-Z', 'Y')
key(_bl, "energy", [1, 191.5, 196.5, 265.4, 265.5], [0, 0, 2.1, 2.1, 0])
cardk("FILL_S03", (187, 215), lambda f: ((SX + .9, -3.4, H + 1.7), (SX - .1, 0, H + .3)), 1.4, 70, (1, .88, .74), SM)
cardk("FILL_S08", (746, 867), lambda f: (cs_(f, .9, .75, .4), (SX - .3, 0, H + .3)), 1.3, 100, (1, .88, .76), SM)
cardk("EYE_S08", (800, 867), lambda f: (cs_(f, -.35, -.10, .6), (SX - .5, 0, H + .38)), .5, 12, (1, .90, .80), SM)
o = cardk("FILL_S14", (1123, 1185), lambda f: ((SX + 3, -1.6, H + 1.4), (SX, 0, H + .3)), 1.2, 60, (1, .88, .74), SM); key(o.data, "energy", [1123, 1157, 1168, 1182], [170, 170, 110, 60])
cardk("KEY_14", (1158, 1185), lambda f: (camp(f) + V((-.1, -.55, .45)), bp_(f)), .5, 3.0, (1, .86, .70), [bu])
cardk("KEY_03", (190, 265), lambda f: (cs_(f, .55, .60, .75), bp_(f)), .8, 8, (1, .85, .66), [bu]); cardk("KEY_032", (190, 265), lambda f: (cs_(f, -1.0, -.1, 1.0), bp_(f)), .6, 2.4, (.62, .79, 1), [bu])
cardk("KEY_07", (635, 745), lambda f: (cs_(f, -.15, .85, .75), bp_(f)), 2.1, 62, (1, .90, .78), [bu]); cardk("KEY_072", (635, 745), lambda f: (cs_(f, .55, -.65, .75), bp_(f)), 1.0, 8, (.45, .70, 1), [bu]); cardk("KEY_073", (635, 745), lambda f: (cs_(f, -.9, -.2, .25), bp_(f)), 1.9, 38, (1, .78, .58), [bu])
cardk("KEY_09", (868, 986), lambda f: (cs_(f, -.5, .6, .55), bp_(f)), 1.2, 20, (1, .83, .62), [bu]); cardk("KEY_092", (868, 986), lambda f: (cs_(f, .9, .1, .9), bp_(f)), .5, 2, (.65, .80, 1), [bu])

# ====================================================== muzzle flash (sprite that faces the lens) and blast dust
def flashmat(name, seed):
    m, N, L = newmat(name); o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); t = N("ShaderNodeBsdfTransparent"); a = N("ShaderNodeAddShader"); tc = N("ShaderNodeTexCoord"); M_ = lambda op, x, y=None: mathn(N, L, op, x, y)
    sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0]); x, y = sp.outputs[0], sp.outputs[1]; r = M_("SQRT", M_("ADD", M_("MULTIPLY", x, x), M_("MULTIPLY", y, y))); an = M_("ARCTAN2", y, x)
    n = N("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 5; n.inputs["Roughness"].default_value = .62; n.inputs["W"].default_value = seed
    cv = N("ShaderNodeCombineXYZ"); L(M_("MULTIPLY", M_("COSINE", an), 1.3), cv.inputs[0]); L(M_("MULTIPLY", M_("SINE", an), 1.3), cv.inputs[1]); L(M_("MULTIPLY", r, .9), cv.inputs[2]); L(cv.outputs[0], n.inputs["Vector"])
    ed = M_("SUBTRACT", M_("MULTIPLY", n.outputs[0], 1.75), M_("ADD", M_("MULTIPLY", r, 1.25), .18)); ed = M_("MAXIMUM", M_("MINIMUM", ed, 1.0), 0.0); cr = N("ShaderNodeValToRGB"); L(ed, cr.inputs[0]); el = cr.color_ramp.elements; el[0].position = 0; el[0].color = (.9, .16, .02, 1); el[1].position = .6; el[1].color = (1, .80, .45, 1)
    L(cr.outputs[0], e.inputs[0]); L(M_("MULTIPLY", M_("POWER", ed, 1.6), 34.0), e.inputs[1]); L(t.outputs[0], a.inputs[0]); L(e.outputs[0], a.inputs[1]); L(a.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
def quad(name, mat, c="05_FX"):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = D.objects.new(name, me); col(c).objects.link(o); o.visible_shadow = False; o.rotation_mode = "QUATERNION"; return o
for f0, side in ((189, True), (1157, False)):
    for j, (s0, ox) in enumerate(((1.0, .30), (1.25, .42), (.55, .5))):
        f = f0 + j; o = quad(f"FL_{f0}_{j}", flashmat(f"FX_Flash{f0}{j}", 3.1 * j + f0 * .01)); q_ = CAMAT[round(float(f), 3)][1]; o.location = (SX + .78 + (ox if side else .05), -.1 if side else 0, H + .24); o.rotation_quaternion = q_; k = .62 if side else .25
        o.scale = (k * s0 * (1.5 if side else 1), k * s0 * (.75 if side else 1), 1); vis(o, [(f, f)])
    li = D.lights.new(f"FLL_{f0}", "POINT"); li.color = (1, .60, .28); li.shadow_soft_size = .15; lo = D.objects.new(li.name, li); col("05_FX").objects.link(lo); lo.location = (SX + 1.15, -.15, H + .42); key(li, "energy", [f0 - .6, f0 - .4, f0 + 1, f0 + 2, f0 + 5], [0, 190 if f0 < 999 else 55, 120 if f0 < 999 else 34, 35 if f0 < 999 else 10, 0]); vis(lo, [(f0, f0 + 5)])
for f0, T_, rng in ((189, {187: -.6, 189: 0, 192: .10, 215: 1.0}, (187, 215)), (1157, {1123: -1, 1157: 0, 1160: .10, 1186: 1.1}, (1157, 1185))):
    G_ = []
    for _ in range(900):
        x = SX + .75 + abs(rd.gauss(0, .55)); sd = rd.choice((-1, 1)); y = sd * (.04 + abs(rd.gauss(0, .30))); s = abs(rd.gauss(0, 1))
        G_.append(((x, y, H + .012), (U(.4, 2.6) * (.4 + s), sd * U(.3, 2.6) * (.4 + .6 * s), U(.3, 1.5) + 1.2 * s), U(0, .05), U(.0012, .0048), 2.6, 9.8, H - .004))
    grains(f"GR_m{f0}", G_, T_, rng)
dustk("DV_s3a", (189, 202), 12.0, 1.7, {189: (SX + 1.0, .25, H + .10), 222: (SX + 1.7, .7, H + .50)}, {189: (.30, .30, .08), 194: (1.0, .9, .34), 222: (1.9, 1.5, .85)}, {188.5: 0, 189.5: 9, 196: 5, 222: 1.6})
dustk("DV_s3b", (189, 202), 15.0, 1.9, {189: (SX + 1.0, -.30, H + .08), 222: (SX + 1.9, -.75, H + .34)}, {189: (.28, .25, .07), 194: (.9, .65, .24), 222: (1.7, 1.0, .55)}, {188.5: 0, 189.5: 7, 196: 3.6, 222: 1.1})
W0 = (1186 - 1157) * .012        # the second shot's cloud grows into exactly the cloud of frame 1
dustk("DV_muzL14", (1157, 1185), 2.0 - W0, 1.5, {1157: (SX + .95, .35, H + .12), 1186: (SX + 1.5, 1.45, H + .62)}, {1157: (.25, .25, .08), 1163: (1.1, .75, .40), 1186: (2.1, 1.35, .90)}, {1156.5: 0, 1158: 9, 1168: 4.6, 1186: 2.6})
dustk("DV_muzR14", (1157, 1185), 7.0 - W0, 1.6, {1157: (SX + .95, -.35, H + .10), 1186: (SX + 1.6, -1.6, H + .45)}, {1157: (.25, .25, .07), 1163: (1.0, .6, .30), 1186: (1.9, 1.1, .70)}, {1156.5: 0, 1158: 8, 1168: 4.0, 1186: 2.2})
dustk("DV_gnd14", (1157, 1185), 5.0 - W0, 1.8, {1157: (SX + 1.2, .0, H + .03), 1186: (SX + 2.3, .2, H + .05)}, {1157: (.3, .3, .05), 1186: (2.6, 2.4, .26)}, {1156.5: 0, 1159: 6, 1186: 1.8})
g_ = D.objects["GR_A"]; key(g_, f'modifiers["GR"].properties.inputs.{TID}.value', [1, 30, 1156.5, 1186], [0, 1.0, -1.0, 0]); vis(g_, [(1, 30), (1160, 1185)])

# ====================================================== S02: the distance painted on the desert floor
FD = r"D:\3d shorts\_temp\sniper\fonts"; FONT = next(n for n in os.listdir(FD) if n.lower().endswith((".ttf", ".otf")))
PAINT, N, L = newmat("G2_Paint"); o_ = N("ShaderNodeOutputMaterial"); b_ = N("ShaderNodeBsdfPrincipled"); b_.inputs["Base Color"].default_value = (.80, .78, .74, 1); b_.inputs["Roughness"].default_value = .9; b_.inputs["Emission Color"].default_value = (1, .96, .9, 1); b_.inputs["Emission Strength"].default_value = .55; L(b_.outputs[0], o_.inputs[0])
def ground_text(txt, xc, width, deep):
    c = D.curves.new("t", "FONT"); c.body = txt; c.align_x = "CENTER"; c.align_y = "CENTER"; c.font = D.fonts.load(FD + "\\" + FONT, check_existing=True); o = D.objects.new("t", c); sc.collection.objects.link(o); bpy.context.view_layer.update()
    me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me); xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
    sx_, sy_ = width / (max(xs) - min(xs)), deep / (max(ys) - min(ys)); mx_, my_ = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in bm.verts: v.co = ((v.co.x - mx_) * sx_, (v.co.y - my_) * sy_, 0)
    for ax, ext in ((0, width / 2), (1, deep / 2)):
        k = -ext + 2.5
        while k < ext:
            n = V((1, 0, 0)) if ax == 0 else V((0, 1, 0)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * k, plane_no=n); k += 2.5
    for v in bm.verts: x, y = xc - v.co.y, v.co.x; v.co = (x, y, tz(x, y) + .45)       # read while flying toward -X
    bm.normal_update()
    for fc in bm.faces:
        if fc.normal.z < 0: fc.normal_flip()
    me2 = D.meshes.new("GT_" + txt); bm.to_mesh(me2); bm.free(); me2.materials.clear(); me2.materials.append(PAINT); o = D.objects.new("GT_" + txt, me2); col("06_Graphics").objects.link(o); o.visible_shadow = False; vis(o, [(130, 180)]); return o
ground_text("1 MILE", -600, 58, 95); ground_text("2 MILES", -1262, 52, 92); bm = bmesh.new()
for k in range(1, 22):
    x0 = -64.0 * k
    if abs(x0 + 600) < 60 or x0 < -1200 or x0 > -300: continue
    row = []
    for j in range(13): y = -15 + 30 * j / 12; row.append((bm.verts.new((x0 - .8, y, tz(x0 - .8, y) + .30)), bm.verts.new((x0 + .8, y, tz(x0 + .8, y) + .30))))
    for a, b in zip(row, row[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new("GT_ticks"); bm.to_mesh(me); bm.free(); me.materials.append(PAINT); o = D.objects.new("GT_ticks", me); col("06_Graphics").objects.link(o); o.visible_shadow = False; vis(o, [(130, 170)])
GP2 = dict(GP); GP2.update({129: 46, 133: 50, 140: 40, 150: 12, 156: 0}); fs = [f for f in CF if 64.5 <= f < 157 or 986.5 <= f < 1023.5]; lo, ro, s3 = [], [], []
for f in fs:
    c, q, l = CAMAT[round(f, 3)]; dv = (V((SX + .3, 0, H + .45)) - c).normalized(); px = max(.01, kf(GP2, f)) * (1 + .07 * math.sin(f * 1.1) * math.sin(f * .47)); s = px * (36 / l) * 60.0 / 1920 * 2.2; lo.append((c + dv * 60.0)[:]); ro.append(q[:]); s3.append((s, s, 1))
cc = [i for i in range(len(fs) - 1) if fs[i + 1] - fs[i] > 2]; key(GL, "location", fs, lo, const=cc); key(GL, "rotation_quaternion", fs, ro, const=cc); key(GL, "scale", fs, s3, const=cc); vis(GL, [(81, 155), (987, 1023)])

# ====================================================== S03: rings of sound, left behind
for k, f0 in enumerate((203, 209, 215, 221)):
    o = torus(f"SND_{k}", 1, .010, E_W); fs = F2(f0, f0 + 22); key(o, "location", fs, [(p03(f) - V((.10 + .0048 * (f - f0) ** 1.75, 0, 0)))[:] for f in fs]); key(o, "scale", fs, [(.035 + .0125 * (f - f0),) * 3 for f in fs]); alpha(o, {f0: 0, f0 + 2: .75, f0 + 10: .55, f0 + 22: 0}); vis(o, [(f0, f0 + 21)])

# ====================================================== S04: scope and pyramid
def scopemat():
    m, N, L = newmat("G2_Scope"); o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(tc.outputs["Object"], ln.inputs[0])
    a = N("ShaderNodeMapRange"); a.interpolation_type = "SMOOTHSTEP"; a.inputs[1].default_value = .60; a.inputs[2].default_value = .675; L(ln.outputs["Value"], a.inputs[0]); L(a.outputs[0], x.inputs[0])
    g = N("ShaderNodeMath"); g.operation = "COMPARE"; g.inputs[1].default_value = .688; g.inputs[2].default_value = .006; L(ln.outputs["Value"], g.inputs[0]); e.inputs[0].default_value = (.10, .20, .32, 1); q = N("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = .35; L(g.outputs[0], q.inputs[0]); L(q.outputs[0], e.inputs[1])
    L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
mk = quad("SCOPE_mask", scopemat(), "06_Graphics"); mk.data.transform(Matrix.Scale(7, 4)); BLK = emat("G2_Black", (.004, .004, .005), 1.0); bm = bmesh.new()
def box(x0, x1, y0, y1): bm.faces.new([bm.verts.new((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
th = .0014
for s in (1, -1): box(*sorted((s * .018, s * .62)), -th, th); box(-th, th, *sorted((s * .018, s * .62))); box(*sorted((s * .36, s * .64)), -.0065, .0065)
box(-.0065, .0065, -.64, -.36); box(-.0026, .0026, -.0026, .0026)
for k in range(1, 9):
    w = .011 if k % 2 else .020; box(-w, w, -k * .040 - .0011, -k * .040 + .0011)
    for s in (1, -1): box(*sorted((s * k * .040 - .0011, s * k * .040 + .0011)), -w * .6, w * .6)
me = D.meshes.new("SCOPE_ret"); bm.to_mesh(me); bm.free(); me.materials.append(BLK); rt = D.objects.new("SCOPE_ret", me); col("06_Graphics").objects.link(rt); rt.visible_shadow = False; fs = seg_f(266, 423); un = [.2 * 18 / CAMAT[round(f, 3)][2] for f in fs]
for o, zz, g_ in ((mk, -.2, lambda f: 1 + 1.7 * sm(338, 370, f)), (rt, -.1995, lambda f: 1 + .10 * sm(338, 370, f))):
    o.parent = ca; o.rotation_mode = "QUATERNION"; key(o, "location", fs, [(0, (.5 - SY4(f)) * 2 * u_, zz) for f, u_ in zip(fs, un)]); key(o, "scale", fs, [(u_ * g_(f), u_ * g_(f), 1) for f, u_ in zip(fs, un)]); vis(o, [(266, 423 if o is rt else 372)])
py = D.objects["PYRAMID"]; fs = F2(374, 412); key(py, "location", [1] + fs, [(900, 0, -155)] + [(900, 0, lp(-155, -7, 1 - (1 - cl((f - 377) / 24)) ** 4) + 3.2 * math.sin(math.pi * cl((f - 392) / 13)) - 1.2 * math.sin(math.pi * cl((f - 405) / 7))) for f in fs]); vis(py, [(375, 423)])
nt = D.materials["M_Pyramid"].node_tree; b_ = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = .55; n1.inputs["Detail"].default_value = 6; nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = 2.5; nt.links.new(n1.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b_.inputs["Normal"])
def puffmat():
    m, N, L = newmat("FX_Puff"); o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (.60, .44, .31, 1); e.inputs[1].default_value = .95; t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(tc.outputs["Object"], ln.inputs[0]); oi = N("ShaderNodeObjectInfo"); M_ = lambda op, a, b=None: mathn(N, L, op, a, b)
    n = N("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = 1.7; n.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], n.inputs["Vector"]); L(M_("MULTIPLY", oi.outputs["Random"], 40.0), n.inputs["W"])
    a = M_("SUBTRACT", M_("ADD", 1.0, M_("MULTIPLY", M_("SUBTRACT", n.outputs[0], .5), 1.7)), M_("MULTIPLY", ln.outputs["Value"], 1.35)); a = M_("MAXIMUM", M_("MINIMUM", a, 1.0), 0.0); a = M_("MULTIPLY", M_("MULTIPLY", a, a), oi.outputs["Alpha"]); L(a, x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
PUF = puffmat(); rp_ = random.Random(8)
for k in range(22):
    o = quad(f"PUF_{k:02d}", PUF); y = rp_.uniform(-185, 185); s = rp_.uniform(26, 52); f0 = 377 + rp_.uniform(0, 7); fs = [f0, f0 + 5, f0 + 14, f0 + 30, f0 + 50]; gr_ = [.25, .62, .85, 1.05, 1.2]; x = 900 - 172 - rp_.uniform(0, 25); z = tz(x, y)
    key(o, "location", fs, [(x, y * (1 + .10 * g), z + s * .42 * g) for g in gr_]); key(o, "scale", fs, [(s * g * 1.25, s * g * .8, 1) for g in gr_]); alpha(o, dict(zip([f0 - .1] + fs, [0, .25, .85, .70, .38, .12]))); o.rotation_quaternion = V((-1, 0, .12)).to_track_quat('Z', 'Y'); vis(o, [(377, 423)])
key(cd, "dof.use_dof", [1, 265.5, 423.5], [1, 0, 1], "CONSTANT")
key(sc.compositing_node_group, 'nodes["SHIMAMT"].inputs[1].default_value', [1, 32, 38, 64.4, 64.5, 265.4, 265.5, 322, 345, 345.1], [0, 0, 7, 7, 0, 0, 6, 6, 0, 0])

# ====================================================== S05: straight line against the real fall
def ghost5():
    m, N, L = newmat("FX_Ghost5"); o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (.90, .96, 1, 1); e.inputs[1].default_value = 2.3; t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; oi = N("ShaderNodeObjectInfo")
    L(mathn(N, L, "MULTIPLY", mathn(N, L, "ADD", mathn(N, L, "MULTIPLY", lw.outputs["Facing"], .55), .38), oi.outputs["Alpha"]), x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; m.use_backface_culling = True; return m
gb_ = D.objects.new("BULLET_GHOST", bu.data.copy()); gb_.data.materials.clear(); gb_.data.materials.append(ghost5()); [setattr(p, "material_index", 0) for p in gb_.data.polygons]; col("05_FX").objects.link(gb_); gb_.visible_shadow = False; gb_.rotation_mode = "QUATERNION"; fs = seg_f(424, 525); B_ = [b05g(f) for f in fs]
key(gb_, "location", fs, [b[0][:] for b in B_]); key(gb_, "rotation_quaternion", fs, [(b[1].to_track_quat('X', 'Z'))[:] for b in B_]); key(gb_, "scale", fs, [(b[2],) * 3 for b in B_]); alpha(gb_, {424: 0, 431: 0, 438: 1}); vis(gb_, [(430, 525)])
tail5 = lambda f: .036 * b05(f)[2]; w5 = lambda f: dist5(f) * 36 / CAMAT[round(f, 3)][2]
def bm5(f): x1 = max(.02, gx(f) - tail5(f)); a, b = real5(0), real5(x1); m_ = x1 / 3; return a, a + RD5(V((m_, 0, m_ * SL5))), b - RD5(V((m_, 0, m_ * (SL5 - 2 * G5 * x1 / L5 ** 2)))), b, .0022 * w5(f), .0030 * w5(f)
beam("TR5_real", (440, 525), bm5, E_P, {440: 0, 452: .9})
beam("TR5_aim", (432, 525), lambda f: (*straight(line5(0), line5(max(.02, gx(f) - tail5(f)))), .0012 * w5(f), .0016 * w5(f)), E_W, {432: 0, 444: .75})
xm = line5(L5 - 20).x; zt, zb = line5(L5 - 20).z - 5, real5(L5 - 20).z + 5
gline("MS5", (500, 525), (xm, 2, zt), (xm, 2, zb), lambda f: 1 - (1 - cl((f - 500) / 9)) ** 3, lambda f: .0020 * w5(f), E_Y)
for nm, z, fa in (("a", zt, 500), ("b", zb, 507)): gline("MS5" + nm, (fa, 525), (xm - 9, 2, z), (xm + 9, 2, z), lambda f: 1, lambda f: .0020 * w5(f), E_Y)
def cardD(name, rng, off, size, e, color, sc0, mul=lambda f: 1):
    o = cardk(name, rng, lambda f: (cs_(f, *(k * sc0(f) for k in off)), bp_(f)), size, e, color, [bu]); fs = seg_f(*rng); key(o.data, "energy", fs, [e * mul(f) * sc0(f) ** 2 for f in fs]); key(o.data, "size", fs, [size * sc0(f) for f in fs])
cardD("KEY_05", (424, 525), (-.55, .65, .9), .8, 11, (1, .85, .66), lambda f: dist5(f) / 1.95); cardD("KEY_052", (424, 525), (.9, -.5, 1.0), .6, 3.5, (.6, .78, 1), lambda f: dist5(f) / 1.95)

# ====================================================== S06: breeze, gust, ten metres
cardD("KEY_06", (526, 634), (-.5, .6, .6), .9, 12, (1, .85, .66), lambda f: max(.8, (bp_(f) - camp(f)).length) / 1.0, lambda f: lp(1, 4.5, sm(580, 594, f)))
GU = lambda f, y: cl((f - 576 - (y + 12) * .28) / 5) * math.exp(-max(0, f - 584 - (y + 12) * .28) / 24); fs = F2(526, 634, 1); nb = 0
for o in D.objects:
    if o.name.startswith("scat_") and o.data.materials and o.data.materials[0].name.startswith("wild") and -70 < o.location.x < 14 and abs(o.location.y) < 26:
        q0 = o.rotation_euler.to_quaternion(); s_ = int(o.name[5:]) % 97 * .13; y = o.location.y; th_ = [math.radians(3.5 * sm(556, 566, f) * (1 + .7 * math.sin(f * .34 + s_)) + 34 * GU(f, y) * (1 + .20 * math.sin(f * 1.35 + s_ * 2))) for f in fs]
        o.rotation_mode = "QUATERNION"; key(o, "rotation_quaternion", [500] + fs + [640], [q0[:]] + [(Quaternion((1, 0, 0), -t_) @ q0)[:] for t_ in th_] + [q0[:]]); nb += 1
G6 = []
for _ in range(5200):
    x = U(-52, 4); z = .06 + abs(rd.gauss(0, 1.0)) ** 1.3; G6.append(((x, U(-30, -13), tz(x, 0) + z), (U(-1.5, 3), U(22, 34), U(-.3, .6)), U(0, 1.0), U(.012, .038) * (1 if x > -32 else .35), .12, 0, None))
grains("GR_6", G6, {526: -1, 569: 0, 634: 2.6}, (570, 634))
for k, (x, sx_, t0, d_) in enumerate(((-30, 11, 570, .15), (-15, 10, 573, .18), (-1, 10, 576, .20))): dustk(f"DV_6{k}", (t0, 634), 20.0 + k * 3, 1.6, {t0: (x, -30, 1.0), t0 + 34: (x + 2, 34, 1.9)}, {t0: (sx_, 10, 1.3), t0 + 34: (sx_, 18, 2.2)}, {t0: d_, t0 + 18: d_, t0 + 32: 0})
gr6 = lambda x, y: V((x, y, tz(x, y) + .07)); r6 = lambda f: .042 * sm(575, 600, f) + .006
beam("TR6_aim", (578, 634), lambda f: (*straight(gr6(-38, 0), gr6(lp(-30, -1.2, sm(578, 594, f)), 0)), r6(f), r6(f)), E_W, {578: 0, 588: .85})
def tr6(f):
    P_ = p06(f); a = gr6(-48, 0); x = max(-47.5, P_.x - .032 * s06(f)); y = y6x(x); b = gr6(x, y); k = (x + 48) / 3; return a, a + V((k, 0, 0)), b - V((k, k * 20 * (x + 48) / 45.2 ** 2, 0)), b, r6(f), r6(f) * 1.25
beam("TR6_real", (582, 634), tr6, E_P, {582: 0, 590: .95})
y6 = torus("YOU6", 1.15, .055, E_W, (0, 0, 1)); y6.location = (0, 0, .12); fs = F2(584, 600); key(y6, "scale", fs, [(pop(f, 586, 11),) * 3 for f in fs]); alpha(y6, {584: .9}); vis(y6, [(586, 634)])
xm6 = -2.2; gline("MS6", (594, 634), (xm6, 1.25, .10), (xm6, 8.7, .10), lambda f: 1 - (1 - cl((f - 594) / 14)) ** 3, lambda f: .058, E_Y)
for nm, y, fa in (("a", 1.25, 594), ("b", 8.7, 605)): gline("MS6" + nm, (fa, 634), (xm6 - .9, y, .10), (xm6 + .9, y, .10), lambda f: 1, lambda f: .058, E_Y)

# ====================================================== S07: cloud, planet, the target slides away
def cloudmat():
    m, N, L = newmat("FX_Cloud"); o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.name = "MV"; n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.1; n.inputs["Detail"].default_value = 7; n.inputs["Roughness"].default_value = .56; n.inputs["Distortion"].default_value = .25; L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], n.inputs["Vector"])
    a = N("ShaderNodeMath"); a.name = "DENS"; a.operation = "ADD"; L(n.outputs[0], a.inputs[0]); r = N("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = .5; r.inputs[2].default_value = .78; L(a.outputs[0], r.inputs[0]); L(r.outputs[0], x.inputs[0])
    c = N("ShaderNodeValToRGB"); c.color_ramp.elements[0].position = .35; c.color_ramp.elements[0].color = (.42, .50, .62, 1); c.color_ramp.elements[1].position = .68; c.color_ramp.elements[1].color = (.95, .93, .90, 1); L(n.outputs[0], c.inputs[0]); L(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = .95; L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
CM = cloudmat(); cp_ = quad("CLOUD", CM); cp_.parent = ca; cp_.location = (0, 0, -6); cp_.scale = (4, 6, 1); vis(cp_, [(646, 671)]); key(CM.node_tree, 'nodes["DENS"].inputs[1].default_value', [645.5, 649, 653.5, 659, 665, 671], [-.5, -.12, .45, .45, -.08, -.6])
mi_ = [i.name for i in CM.node_tree.nodes["MV"].inputs].index("Location"); key(CM.node_tree, f'nodes["MV"].inputs[{mi_}].default_value', [645, 671], [(0, 0, 0), (.4, 5.2, .5)])
EX = r"D:\3d shorts\assets\earth" + "\\"
def sph(name, R_, mat, n=192):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=R_); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat); o = D.objects.new(name, me); col("04_Props").objects.link(o); o.rotation_mode = "QUATERNION"; o.location = E0; o.visible_shadow = False; vis(o, [(657, 745)]); return o
def eqtex(N, L, img, nc):
    tc = N("ShaderNodeTexCoord"); m = N("ShaderNodeVectorMath"); m.operation = "MULTIPLY"; m.inputs[1].default_value = (1, -1, 1); nrm = N("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; L(tc.outputs["Object"], m.inputs[0]); L(m.outputs[0], nrm.inputs[0]); e = N("ShaderNodeTexEnvironment"); e.image = D.images.load(EX + img, check_existing=True); e.interpolation = "Cubic"; L(nrm.outputs[0], e.inputs[0])
    if nc: e.image.colorspace_settings.name = "Non-Color"
    return e.outputs[0]
m, N, L = newmat("M_Earth"); o_ = N("ShaderNodeOutputMaterial"); b_ = N("ShaderNodeBsdfPrincipled"); t_ = eqtex(N, L, "8k_earth_daymap.jpg", False); hs = N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .80; L(t_, hs.inputs["Color"]); L(hs.outputs[0], b_.inputs["Base Color"])
sp = N("ShaderNodeSeparateColor"); L(t_, sp.inputs[0]); oc = mathn(N, L, "GREATER_THAN", mathn(N, L, "SUBTRACT", sp.outputs[2], mathn(N, L, "MULTIPLY", sp.outputs[0], 1.5)), .02); ro_ = N("ShaderNodeMapRange"); ro_.inputs[3].default_value = .92; ro_.inputs[4].default_value = .36; L(oc, ro_.inputs[0]); L(ro_.outputs[0], b_.inputs["Roughness"])
bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = 3; bw = N("ShaderNodeRGBToBW"); L(t_, bw.inputs[0]); L(bw.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b_.inputs["Normal"])
ge = N("ShaderNodeNewGeometry"); lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .30; sd_ = N("ShaderNodeVectorMath"); sd_.operation = "DOT_PRODUCT"; sd_.inputs[1].default_value = SD[:]; L(ge.outputs["Normal"], sd_.inputs[0]); li_ = mathn(N, L, "MAXIMUM", mathn(N, L, "ADD", sd_.outputs["Value"], .18), 0.0); em = N("ShaderNodeEmission"); em.inputs[0].default_value = (.20, .46, 1.0, 1)
L(mathn(N, L, "MULTIPLY", mathn(N, L, "MULTIPLY", mathn(N, L, "POWER", lw.outputs["Facing"], 2.2), li_), 1.1), em.inputs[1]); ad = N("ShaderNodeAddShader"); L(b_.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], o_.inputs[0]); EA = sph("EARTH8K", ER, m)
m, N, L = newmat("M_Clouds8K"); o_ = N("ShaderNodeOutputMaterial"); df = N("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (.80, .80, .80, 1); t_ = eqtex(N, L, "8k_earth_clouds.jpg", True); tr = N("ShaderNodeBsdfTransparent"); x_ = N("ShaderNodeMixShader"); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .06; mr.inputs[2].default_value = .85; L(t_, mr.inputs[0]); L(mr.outputs[0], x_.inputs[0]); L(tr.outputs[0], x_.inputs[1]); L(df.outputs[0], x_.inputs[2]); L(x_.outputs[0], o_.inputs[0]); m.surface_render_method = "BLENDED"; m.use_backface_culling = True; ECL = sph("CLOUDS8K", ER * 1.006, m)
m, N, L = newmat("M_Atmo"); o_ = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); em.inputs[0].default_value = (.22, .50, 1, 1); tr = N("ShaderNodeBsdfTransparent"); ad = N("ShaderNodeAddShader"); ge = N("ShaderNodeNewGeometry"); dt = N("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; L(ge.outputs["Normal"], dt.inputs[0]); L(ge.outputs["Incoming"], dt.inputs[1]); fa = mathn(N, L, "ABSOLUTE", dt.outputs["Value"])
nn = N("ShaderNodeVectorMath"); nn.operation = "SUBTRACT"; nn.inputs[1].default_value = E0[:]; L(ge.outputs["Position"], nn.inputs[0]); nz_ = N("ShaderNodeVectorMath"); nz_.operation = "NORMALIZE"; L(nn.outputs[0], nz_.inputs[0]); sd_ = N("ShaderNodeVectorMath"); sd_.operation = "DOT_PRODUCT"; sd_.inputs[1].default_value = SD[:]; L(nz_.outputs[0], sd_.inputs[0]); li_ = mathn(N, L, "MAXIMUM", mathn(N, L, "ADD", sd_.outputs["Value"], .25), 0.0)
L(mathn(N, L, "MULTIPLY", mathn(N, L, "MULTIPLY", mathn(N, L, "POWER", mathn(N, L, "MULTIPLY", fa, 3.2), 2.6), li_), 2.2), em.inputs[1]); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], o_.inputs[0]); m.surface_render_method = "BLENDED"; m.use_backface_culling = True; ATM = sph("ATMO", ER * 1.045, m); ATM.data.flip_normals()       # only the far inside wall glows, so the planet masks it
no0 = (V((0, 1, 0)) - nT * nT.y).normalized(); nN = Quaternion(nT, math.radians(16)) @ no0
la, lo_ = math.radians(34), math.radians(43); nl = V((math.cos(la) * math.cos(lo_), math.cos(la) * math.sin(lo_), math.sin(la))); ntl = V((-math.sin(la) * math.cos(lo_), -math.sin(la) * math.sin(lo_), math.cos(la))); Wm = Matrix((nT, nN, nT.cross(nN))).transposed(); Lm = Matrix((nl, ntl, nl.cross(ntl))).transposed(); ME = (Wm @ Lm.transposed()).to_quaternion()
SPN = lambda f: math.radians(8.0) * (1 - (1 - cl((f - 681) / 50)) ** 2.2) * sm(679, 688, f); fs = seg_f(657, 745); eq = [ME @ Quaternion((0, 0, 1), SPN(f)) for f in fs]
key(EA, "rotation_quaternion", fs, [q[:] for q in eq]); key(ECL, "rotation_quaternion", fs, [q[:] for q in eq]); tpos = lambda f: E0 + (ME @ Quaternion((0, 0, 1), SPN(f))) @ nl * ER * 1.012; AIM7 = E0 + nT * ER * 1.012
for nm, R_, r_ in (("T7_ring", 46, 3.0), ("T7_dot", 5, 5.5)):
    o = torus(nm, R_, r_, E_P); key(o, "location", fs, [tpos(f)[:] for f in fs]); key(o, "rotation_quaternion", fs, [(tpos(f) - E0).to_track_quat('Z', 'Y')[:] for f in fs]); key(o, "scale", fs, [(pop(f, 667),) * 3 for f in fs]); alpha(o, {657: 1}); vis(o, [(668, 745)])
def bm7(f):
    b = bp_(f); dr = mbul(f, (656.5, 745.5))[1]; a = b + dr * .118; L_ = (AIM7 - a).length; e = max(.001, sm(664, 678, f)); p1 = a.lerp(AIM7, e); up = (a - E0).normalized(); bow = up * 0; return a, a.lerp(p1, .33) + bow, a.lerp(p1, .67) + bow, p1, .0016, .0019 * L_ * e + .0005
beam("TR7", (664, 745), bm7, E_W, {664: 0, 668: .85})
for j, an in enumerate((45, 135)): t2 = nT.cross(nN); v_ = (nN * math.cos(math.radians(an)) + t2 * math.sin(math.radians(an))) * 26; gline(f"T7_x{j}", (686, 745), AIM7 - v_, AIM7 + v_, lambda f: 1, lambda f: 2.6 * pop(f, 685), E_W)
beam("MS7", (692, 745), lambda f: (*straight(AIM7, AIM7.lerp(tpos(f), .80)), 2.6, 2.6), E_Y, {692: 0, 698: 1})
w_ = sc.world.node_tree; N, L = w_.nodes.new, w_.links.new; bs = w_.nodes["SPACE"].inputs[2].links[0].from_node; st_ = N("ShaderNodeTexEnvironment"); st_.image = D.images.load(EX + "8k_stars_milky_way.jpg", check_existing=True); tcw = N("ShaderNodeTexCoord"); mpw = N("ShaderNodeMapping"); mpw.inputs["Rotation"].default_value = (.6, .3, 1.2); L(tcw.outputs["Generated"], mpw.inputs[0]); L(mpw.outputs[0], st_.inputs[0]); [w_.links.remove(k) for k in list(bs.inputs[1].links)]; L(st_.outputs[0], bs.inputs[0]); bs.inputs[1].default_value = .55
key(D.objects["SUN"].data, "use_shadow", [1, 656.5, 745.5], [1, 0, 1], "CONSTANT")
tc0 = w_.nodes["Texture Coordinate"]; mx = N("ShaderNodeVectorMath"); mx.name = "ZCLAMP"; mx.operation = "MAXIMUM"; mx.inputs[1].default_value = (-1, -1, -1); src = tc0.outputs["Generated"]
for lk_ in [k for k in w_.links if k.from_node == tc0 and k.to_node.name in ("Mapping", "Separate XYZ")]: src = lk_.from_socket; ts = lk_.to_socket; w_.links.remove(lk_); L(mx.outputs[0], ts)
L(src, mx.inputs[0]); key(w_, 'nodes["ZCLAMP"].inputs[1].default_value', [1, 423.5, 525.5], [(-1, -1, -1), (-1, -1, .012), (-1, -1, -1)], "CONSTANT")       # high shots: no ground colour showing between terrain edge and sky
key(w_, 'nodes["SPACE"].inputs[0].default_value', [1, 656.5, 745.5], [0, 1, 0], "CONSTANT")

# ====================================================== S09: three gates, each one straightens the path
def snap(f, a): t = (f - a - 2) / 11; return 1.0 if t <= 0 else (0.0 if t >= 1.6 else math.exp(-5.2 * t) * math.cos(t * 5.4))
CH9 = V((-.16, 0, 1.22)); k9 = lambda f: lp(1.0, .45, sm(868, 945, f))
def bm9(f):
    """control points are placed on screen and spread geometrically in depth, so the bend reads as one clean arc in perspective"""
    b = bp_(f); a = b + mbul(f, (867.5, 986.5))[1] * .118; c, q, l = CAMAT[round(f, 3)]; k = 18 / l; dep = lambda P_: -(q.inverted() @ (P_ - c)).z; at_ = lambda sx, sy, z: c + q @ V(((sx - .5) * 2 * k * z * 9 / 16, (.5 - sy) * 2 * k * z, -z))
    s0, ch, z0, zE = proj(f, a), proj(f, CH9), dep(a), dep(CH9); g = max(.02, sm(869, 884, f)); dx = -.15 * snap(f, 913) - .11 * snap(f, 940); dy = .060 * snap(f, 895) + .012 * snap(f, 913); ms = (ch[0] + dx, ch[1] + dy); r = (zE / z0) ** g
    L2 = lambda t, o_: (lp(s0[0], ch[0], t * g) + dx * o_ * g, lp(s0[1], ch[1], t * g) - dy * .25 * g * (1 - o_)); e_ = (lp(s0[0], ms[0], g), lp(s0[1], ms[1], g)); return a, at_(*L2(.36, 0), z0 * r ** (1 / 3)), at_(*L2(.80, .22), z0 * r ** (2 / 3)), at_(*e_, z0 * r), .0013, .0016 * z0 * r * 36 / l
beam("TR9", (868, 986), bm9, E_P, {868: 0, 874: .95, 972: .95, 984: .55})
for k, fc in enumerate((895, 913, 940)):
    fp = fc + 3.0; c = camp(fp); b = bp_(fp); o = torus(f"GT9_{k}", .30 * (b - c).length / .9, .0050, E_W); fs = F2(fc - 17, fc + 14); o.location = b + (b - c).normalized() * .05; key(o, "scale", fs, [(pop(f, fc - 16) * (1 + .9 * (1 - (1 - cl((f - fp) / 9)) ** 3)),) * 3 for f in fs]); alpha(o, {fc - 16: .9, fp: 1, fp + 1: .9, fp + 5: 0}); vis(o, [(fc - 16, fc + 12)])
lk9 = torus("LOCK9", 1, .030, E_P); lk9.location = (-.42, 0, 1.22); fs = F2(950, 986); key(lk9, "scale", fs, [(lp(1.08, .36, 1 - (1 - cl((f - 952) / 14)) ** 3) - .05 * math.sin(math.pi * cl((f - 963) / 8)),) * 3 for f in fs]); alpha(lk9, {950: 0, 955: 1}); vis(lk9, [(951, 986)])

# ====================================================== what is visible when
for o in D.objects:
    if o.name.startswith("scat_"):
        x = o.location.x; vis(o, [(1, 30), (145, 265), (746, 867), (1123, 1185)] if x < SX + 25 else [(1, 30), (130, 265), (424, 525), (746, 867), (1123, 1185)] if x < -95 else [(31, 160), (266, 423), (526, 656), (868, 1122)])
for o in D.objects:          # dark boulders right behind the rifle would swallow its outline in the side view
    if o.name.startswith("scat_") and o.data.materials[0].name.startswith("nama") and (SX - 4 < o.location.x < SX + 30 and -1 < o.location.y < 24 or SX - 25 < o.location.x < SX + 60 and 4 < o.location.y < 90): vis(o, [(1, 30), (145, 186), (1123, 1185)])
vis(D.objects["SNIPER_ROOT"], [(1, 30), (145, 265), (746, 867), (1123, 1185)]); vis(rw, [(1, 30), (1123, 1185)]); vis(TER, [(1, 656), (746, 1185)]); vis(D.objects["FILL_C"], [(65, 140)])
for n in ("PEBBLES", "FINE", "PATCH"): vis(D.objects[n], [(31, 160), (266, 423), (526, 656), (868, 1122)])

# ====================================================== screen positions for the 2D overlay
AN = {}
for f in range(498, 526): AN[f"drop:{f}"] = proj(f, (xm, 2, (zt + zb) / 2))
for f in range(594, 635): AN[f"ten:{f}"] = proj(f, (xm6, 5.0, .1))
for f in range(667, 746): AN[f"you:{f}"] = proj(f, tpos(f))
json.dump(AN, open(r"D:\3d shorts\sniper\previews\v2_anchors.json", "w")); print("MIDFX ok, bushes", nb, "anchors", {k: [round(v, 3) for v in AN[k]] for k in ("drop:520", "ten:630", "you:670", "you:740")})
exec(open(r"D:/3d shorts/sniper/scripts/v2_terrfix.py", encoding="utf8").read())
