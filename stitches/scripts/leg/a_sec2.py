# Section set v2 (247-672): the real calf at ten times life size, sliced by a moving plane. x = across the cut, y = up the leg (away from the lens), z = out of the skin.
_o = open(WS + "leg/a_sec.py").read()
for a, b in (("SO = V((10., 0., 0.))", "SO = V((40., 0., 0.))"),
    ("n = .006 * np.sin(z * 38 + 1.)", "btm = np.clip((d - .40) / .13, 0, 1); n = .006 * np.sin(z * 38 + 1.)"), ("hol = .056 + n;", "hol = (.056 + n) * (1 - btm * btm * (3 - 2 * btm)) + .0005;"),
    ("np.linspace(.50, .12, 26)", "np.linspace(.38, .12, 26)"), ("C = np.array((.42, .30))", "C = np.array((.33, .30))"), ("rr = .012", "rr = .0015"), ("np.linspace(.12, .014, 64)", "np.linspace(.12, .005, 64)"), ("(.014 - .014 * sin(a), .014 - .014 * cos(a))", "(.005 - .005 * sin(a), .005 - .005 * cos(a))"), ("np.linspace(.014, .20, 44)", "np.linspace(.005, .20, 44)"), ("fr * .05 * sin(j * 2.1 + hf * 1.3 + i)", "-fr * .05 * abs(sin(j * 2.1 + hf * 1.3 + i))"), ("ec=s.mix(vt, lin(a), e)", "ec=s.mix(vt, lin(a), e) if k else lin(a)"), ("np.linspace(-.66, -.012, 230)", "np.r_[np.linspace(-.66, -.06, 190)[:-1], np.linspace(-.06, -.004, 40)]"),
    # fat: soft wet lobules, no hairy streaks
    ('s.f("MULTIPLY", fb, .55)', 's.f("MULTIPLY", s.f("MULTIPLY", fb, .42), s.f("SUBTRACT", 1., s.f("MULTIPLY", fat, .9)))'), ('s.f("MULTIPLY", s.noise(P, 120., 4, .6), .35)', 's.f("MULTIPLY", s.f("MULTIPLY", s.noise(P, 120., 4, .6), .30), s.f("SUBTRACT", 1., s.f("MULTIPLY", fat, .75)))'), ("fat), 2.4)", "fat), 1.25)"),
    ('lin("#F2CC78"), lin("#F8E2A6")', 'lin("#EDC070"), lin("#F6D893")'), ('.13, .55, 0., True), fa_, lin("#E09A72"))', '.20, .52, 0., True), fa_, lin("#D98560"))'), ('.35), fa_, lin("#FFF2CC"))', '.30), fa_, lin("#FBE3AE"))'),
    ('spec=.5, coat=s.f("ADD", .12, s.f("MULTIPLY", wl, .5)), coatr=.2)', 'spec=.5, coat=s.f("SUBTRACT", .42, s.f("MULTIPLY", wl, .20)), coatr=s.f("ADD", .18, s.f("MULTIPLY", wl, .14)))'),
    # cells: translucent body, nucleus shows through
    ('es=s.f("ADD", .10, s.f("MULTIPLY", vt, 2.2 if k else 0.))))', 'es=s.f("ADD", .16, s.f("MULTIPLY", vt, 2.2 if k else .12)), alpha=None))'), ('c = s.mix(s.f("MULTIPLY", gr, s.attr("me")), c, lin("#8F9794"))', 'c = c if k else s.mix(s.mr(s.attr("nuc"), .72, 1.12, .62, 0., True), c, lin("#12707A")); c = s.mix(s.f("MULTIPLY", gr, s.attr("me")), c, lin("#8F9794"))'), ('"#1FA7A6", "#6FE0D6"', '"#2FA9A4", "#8FEDE2"'), ("spec=.6, coat=.5, coatr=.12", "spec=.5, coat=.35, coatr=.2")):
    assert a in _o, a; _o = _o.replace(a, b)
exec(_o[:_o.index("TG = {}")]); exec(_o[_o.index("def cell_set"):_o.index("SV = [")])
TG = {}; U0 = .0006; OLDK = 0.; VC = float(deform(npw([U0]), npw([1e-6]), npw([1.]), dict(front=HL, amp=0., rag=0., ridge=0.), w.hm)[0, 1]); H00 = float(hsamp(w.hm, npw([U0]), npw([VC]))[0]); A0 = .55; US = np.linspace(U0, U0 + .15, 9); NA, NRG = 240, 40; OUT = []
def bend(x, y): s_ = x.shape; return (10 * (hsamp(w.hm, U0 - y.ravel() / 10, VC + x.ravel() / 10) - H00)).reshape(s_)
def outlines():
    """true calf cross-sections at nine heights, as radius per angle about a shared centre line"""
    me = D.meshes["LEG_BASE"]; Mi = npw(w.m.inverted()); co = co_of(me) @ Mi[:3, :3].T + Mi[:3, 3]; ed = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2); th = np.linspace(-pi, pi, NA, endpoint=False)
    for u in US:
        a, b = co[ed[:, 0]], co[ed[:, 1]]; m_ = (a[:, 0] - u) * (b[:, 0] - u) < 0; a, b = a[m_], b[m_]; t = ((u - a[:, 0]) / (b[:, 0] - a[:, 0]))[:, None]; p = (a + (b - a) * t)[:, 1:]; p = np.c_[10 * (p[:, 0] - VC), 10 * (p[:, 1] - H00)]; c = (p.max(0) + p.min(0)) / 2; q = p - c; an = np.arctan2(q[:, 1], q[:, 0]); o = np.argsort(an); r_ = np.interp(th, an[o], np.linalg.norm(q, axis=1)[o], period=2 * pi); OUT.append((c, np.c_[np.cos(th), np.sin(th)] * r_[:, None]))
    print("outline x", (OUT[0][0] + OUT[0][1]).min(0).round(2), (OUT[0][0] + OUT[0][1]).max(0).round(2))
def out_at(u): k = np.clip((u - US[0]) / (US[1] - US[0]), 0, len(US) - 1.001); i = int(k); k -= i; return OUT[i][0] * (1 - k) + OUT[i + 1][0] * k, OUT[i][1] * (1 - k) + OUT[i + 1][1] * k
RGF = np.linspace(0, 1, NRG) ** .75
def cap_co(y, u):
    c, o = out_at(u); P = np.empty((NRG, NA, 3)); P[..., 0] = c[0] + RGF[:, None] * o[None, :, 0]; P[..., 2] = c[1] + RGF[:, None] * o[None, :, 1]; P[..., 1] = y; return P
def depth_of(x, z):
    """distance from the skin, for the layer colours"""
    q = OUT[0][0] + OUT[0][1]; out = np.empty(x.size); X_ = np.c_[x.ravel(), z.ravel()]
    for i in range(0, len(X_), 4000): out[i:i + 4000] = np.linalg.norm(X_[i:i + 4000, None] - q[None], axis=2).min(1)
    return out.reshape(x.shape)
def baked_tissue():
    """SecTissue from two maps (b_bake_tissue.py). bu = distance along the front face, negative = depth into the gap wall"""
    s = NT("SecTissueB"); bu, sd, z = s.attr("bu"), s.attr("bsd"), s.sep(s.attr("rest", "Vector"))[2]; u_ = s.f("DIVIDE", s.f("ADD", bu, .22), .88); u_ = s.f("MULTIPLY", s.f("ADD", u_, s.f("MULTIPLY", s.f("GREATER_THAN", sd, 0.), 1.)), .5); uv = s.comb(u_, s.f("DIVIDE", s.f("ADD", z, .68), .70), 0.)
    def im(k, cub): i = D.images.load(VD + "tex/sec_" + k + ".exr", check_existing=True); i.colorspace_settings.name = "Non-Color"; q = s.n("ShaderNodeTexImage", image=i); q.extension = "MIRROR"; q.interpolation = "Cubic" if cub else "Linear"; s.put(q.inputs[0], uv); return q.outputs[0]
    c = im("col", False); h = s.rgb(im("hgt", True))[0]; wl = s.attr("wall"); sh = s.bsdf(col=c, rough=s.f("ADD", .32, s.f("MULTIPLY", s.f("SUBTRACT", 1., wl), .10)), nrm=s.bump(s.f("MULTIPLY", h, 10.), .5, .0085), sss=.5, sssr=.018, spec=.5, coat=s.f("SUBTRACT", .42, s.f("MULTIPLY", wl, .20)), coatr=s.f("ADD", .18, s.f("MULTIPLY", wl, .14))); sh.node.inputs["Subsurface Radius"].default_value = (1., .4, .25); return s.fin(sh)
def scar_material():
    s = NT("ScarFill"); P = s.attr("rest", "Vector"); fb = s.noise(s.mp(P, None, (0, .12, 0), (14., 30., 150.)), 1., 5, .62, dist=.9); n = s.noise(P, 30., 4, .6); c = s.mix(s.mr(fb, .34, .68, 0, 1, True), lin("#D9857A"), lin("#F3C4B6")); c = s.mix(s.f("MULTIPLY", s.mr(n, .48, .70, 0, 1, True), .40), c, lin("#CC6A60")); vs = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", s.noise(P, 22., 3, .5, dist=1.4), .5)), 0., .022, 1., 0., True); c = s.mix(s.f("MULTIPLY", vs, .45), c, lin("#9C2226")); c = s.mix(s.f("MULTIPLY", s.attr("rl"), .88), c, lin("#9A2420"))
    s.fin(s.bsdf(col=c, rough=s.mr(n, .3, .7, .30, .48), nrm=s.bump(s.f("ADD", fb, s.f("MULTIPLY", n, 1.4)), .7, .008), sss=.5, sssr=.018, spec=.5, coat=.55, coatr=.18, ec=c, es=.22))
NFZ, NFT = 90, 26; FZ = np.linspace(-.006, -.52, NFZ); FT = np.linspace(0, 1, NFT); _r = np.random.default_rng(5); FRAG = [sum(a * np.sin(FZ * k + p) for a, k, p in zip((.5, .3, .2, .14), (21., 47., 96., 170.), _r.uniform(0, 6.3, 4))) for _ in range(2)]
def layer_z(dp, z):
    """layer depth near the skin, true height in the muscle so its fibres stay level"""
    k = np.clip((dp - .25) / .10, 0, 1); k = k * k * (3 - 2 * k); r_ = -dp * (1 - k) + z * k; return np.where(dp > .285, np.minimum(r_, -.285), r_)
def smooth_mesh(src):
    """subdivide once into real geometry: a live SUBSURF on the cells costs 10 s per frame"""
    o = D.objects.new("_ss", src.copy()); link(o, "04_Rope"); md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = 1; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o, do_unlink=True); return me
def sec_build():
    e = D.objects.get("SEC_ROOT") or empty("SEC_ROOT", "03_Section"); e.location = SO; sec_materials(); scar_material(); mt = baked_tissue(); outlines()
    for sd, nm in ((-1, "SEC_L"), (1, "SEC_R")):
        X = tissue_grid(sd); nr, nc = X.shape[:2]; ix = np.arange(nr * nc).reshape(nr, nc); f = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); f = f if sd < 0 else f[:, ::-1]; o = sadd(mesh(nm, (X * (sd, 1, 1)).reshape(-1, 3), f.tolist(), mt, "03_Section")); x_ = sd * X[..., 0]; bz = bend(x_, X[..., 1]); zt = X[..., 2] + bend(x_, X[..., 1] * 0); rz = layer_z(depth_of(x_, zt), zt); rz = np.where(X[..., 2] > -.03, X[..., 2], rz)
        Xr = np.stack([x_, X[..., 1], rz], -1).reshape(-1, 3); attrf(o.data, "rest", Xr, "FLOAT_VECTOR"); attrf(o.data, "bu", (X[..., 0] - X[..., 1]).ravel()); attrf(o.data, "bsd", np.full(len(Xr), float(sd))); attrf(o.data, "wall", np.clip(1 - X[..., 0].ravel() / .016, 0, 1)); TG[nm] = (X, sd, bz)
    ix = np.arange(NRG * NA).reshape(NRG, NA); jx = np.roll(ix, -1, 1); f = np.stack([ix[:-1], ix[1:], jx[1:], jx[:-1]], -1).reshape(-1, 4); P = cap_co(0., U0); dp = depth_of(P[..., 0], P[..., 2])
    for nm, hole in (("SEC_CAP", False), ("SEC_CAPH", True)):
        F_ = f
        if hole: q = P.reshape(-1, 3); z_ = q[:, 2] - bend(q[:, 0], q[:, 0] * 0); ins = (np.abs(q[:, 0]) < .34) & (z_ > -.60); F_ = f[~ins[f].any(1)]
        o = sadd(mesh(nm, (P + (0, .004, 0)).reshape(-1, 3), F_[:, ::-1].tolist(), mt, "03_Section")); attrf(o.data, "rest", np.stack([P[..., 0], P[..., 1], layer_z(dp, P[..., 2])], -1).reshape(-1, 3), "FLOAT_VECTOR"); attrf(o.data, "bu", np.abs(P[..., 0]).ravel()); attrf(o.data, "bsd", np.sign(P[..., 0]).ravel()); attrf(o.data, "wall", np.zeros(NRG * NA))
    gx, gz = np.meshgrid(np.linspace(-.14, .14, 60), np.linspace(-.80, -.004, 110)); gy = .165 + .012 * np.sin(gx * 60) * np.sin(gz * 33 + 1.) + .008 * np.sin(gz * 80 + gx * 30); global BK; BK = np.stack([gx, gy, gz], -1); bk = BK; ix = np.arange(60 * 110).reshape(110, 60); sadd(mesh("SEC_BACK", bk.reshape(-1, 3), np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4).tolist(), D.materials["SecBack"], "03_Section"))
    for sd in (-1, 1):
        ix = np.arange(NFZ * NFT).reshape(NFZ, NFT); f = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); o = sadd(mesh("SEC_FILL_%d" % (sd > 0), np.zeros((NFZ * NFT, 3)), (f if sd > 0 else f[:, ::-1]).tolist(), D.materials["ScarFill"], "03_Section")); zz, tt = np.meshgrid(FZ, FT, indexing="ij"); attrf(o.data, "rest", np.stack([sd * (1 - tt) * .05, tt * 0, zz], -1).reshape(-1, 3), "FLOAT_VECTOR")
    rope_build("SEC_ROPE", D.materials["Rope"], 10); rope_build("SEC_GHOST", D.materials["Ghost"], 9)
    lib = append(ROOT + "assets/stitches/fibroblast_lib.blend", ["FIBRO_LIB_0", "FIBRO_LIB_1"]); lib.sort(key=lambda o: o.name); c = co_of(lib[0].data); mid = (c.max(0) + c.min(0)) / 2; nc = co_of(lib[1].data); nm_, ne = (nc.max(0) + nc.min(0)) / 2 - mid, np.ptp(nc, axis=0) / 2; print("nucleus", nm_, ne, "body", np.ptp(c, axis=0))
    for k in range(3):
        e = sadd(empty("CELL%d" % k, "04_Rope", s=.02)); e.rotation_mode = "QUATERNION"
        for q, l in enumerate(lib): me = smooth_mesh(l.data); me.transform(M.Translation(V(-mid))); me.materials.clear(); me.materials.append(D.materials["CellNuc" if q else "CellBody"]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); attrf(me, "me", np.full(len(me.vertices), float(k == 2))); o = D.objects.new("CELL%d_%d" % (k, q), me); link(o, "04_Rope"); o.parent = e; o.matrix_parent_inverse = M.Identity(4); SECN.append(o.name); CELLCO[o.name] = co_of(me); attrf(me, "nuc", np.linalg.norm((co_of(me) - nm_)[:, :2] / ne[:2] / 1.15, axis=1))
    for l in lib: D.objects.remove(l)
    for k in range(5): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.); me = D.meshes.new("BEAD"); bm.to_mesh(me); bm.free(); me.materials.append(D.materials["BeadC"]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); o = D.objects.new("BEAD%d" % k, me); link(o, "04_Rope"); sadd(o)
    light("SEC_FILL", "AREA", SO + V((-.35, -1.0, .05)), 3.2, kelvin(5600), .5, aim_at=SO + V((0, .1, -.18)), shadow=False); light("SEC_IN", "AREA", SO + V((.02, -.35, -.10)), .55, kelvin(5200), .12, aim_at=SO + V((0, .16, -.20)), shadow=False); light("SEC_VIT", "POINT", SO, 0., lin("#FF8A1C"), .01, shadow=False)
    ic = D.collections.get("SEC_INST") or D.collections.new("SEC_INST"); [ic.objects.unlink(o) for o in list(ic.objects)]; [ic.objects.link(D.objects[n]) for n in ("LEG", "LEG_FAR", "SHORTS", "WOUND_IN", "SHOE_FAR", "SOCK_FAR")]; cut_objects(); [ic.objects.link(D.objects[n]) for n in ("SEC_SKIN", "SEC_BED")]; e = D.objects.get("SEC_LEG") or empty("SEC_LEG", "03_Section"); e.instance_type = "COLLECTION"; e.instance_collection = ic; e.rotation_mode = "QUATERNION"
CELLCO = {}
def cut_objects():
    """SEC_SKIN = the leg skin bisected at the slice; SEC_BED = the wound bed behind it. They replace see-through shaders"""
    lg = D.objects["LEG"]; bm = bmesh.new(); me0 = lg.data; c0 = np.empty(len(me0.vertices) * 3, np.float32); me0.attributes["rest_co"].data.foreach_get("vector", c0); bm.from_mesh(me0); bm.verts.ensure_lookup_table()
    for v, c in zip(bm.verts, c0.reshape(-1, 3)): v.co = c
    n_ = (w.m.to_3x3() @ V((1, 0, 0))).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=w.m @ V((U0, 0, 0)), plane_no=n_, clear_outer=True, dist=1e-6); me = D.meshes.new("SEC_SKIN"); bm.to_mesh(me); bm.free(); o = D.objects.new("SEC_SKIN", me); link(o, "03_Section"); [o.vertex_groups.new(name=g.name) for g in lg.vertex_groups] if not len(o.vertex_groups) else None; me.materials.clear(); me.materials.append(D.materials["SkinB_leg"])
    for m_ in lg.modifiers:
        q = o.modifiers.new(m_.name, m_.type)
        for a in ("object", "use_deform_preserve_volume", "use_vertex_groups"): 
            if hasattr(m_, a): setattr(q, a, getattr(m_, a))
    o.parent = lg.parent; o.matrix_parent_inverse = lg.matrix_parent_inverse.copy(); o.matrix_basis = lg.matrix_basis.copy(); co = co_of(me); attrf(me, "rest_co", co, "FLOAT_VECTOR"); Mi = npw(w.m.inverted()); loc = co @ Mi[:3, :3].T + Mi[:3, 3]; sd = np.empty(len(co), np.float32); me.attributes["wside"].data.foreach_get("value", sd); k_ = np.clip(1 - (U0 - loc[:, 0]) / .014, 0, 1); dip = (npw(w.m.to_3x3() @ V((0, 0, 1))) * .0007)[None] * (k_ * k_ * (3 - 2 * k_) * np.clip((loc[:, 2] + .045) / .015, 0, 1))[:, None]; reg = np.nonzero((np.abs(loc[:, 0]) < .086) & (np.abs(loc[:, 1]) < REACH + .006) & (loc[:, 2] > -.03))[0]; CUT["sk"] = dict(co=co, reg=reg, loc=loc[reg], dip=dip, tuck=(k_ * k_ * (3 - 2 * k_))[reg] * np.exp(-(loc[reg, 1] / .014) ** 2) * .0012, side=np.where(sd[reg] < 0, -1., 1.))
    wi = D.objects["WOUND_IN"]; b = wi.copy(); b.data = wi.data.copy(); b.name = "SEC_BED"; link(b, "03_Section"); du = np.linspace(-HL, HL, NU) * 1000; keep = du < U0 * 1000 - 19; bm = bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(keep[v.index // NS] for v in f.verts)], context="FACES_ONLY"); bm.to_mesh(b.data); bm.free(); b.data.materials.clear(); b.data.materials.append(D.materials["TissueL"]); print("SEC_SKIN", len(co), [m_.type for m_ in o.modifiers])
CUT = {}
def cut_set(st):
    s_ = CUT["sk"]; L = s_["loc"]; new = deform(L[:, 0], L[:, 1], s_["side"], st, w.hm, L[:, 2]); fade = (np.clip((.085 - np.abs(L[:, 0])) / .02, 0, 1))[:, None]; new = L * (1 - fade) + new * fade; new[:, 1] += (s_["side"] > 0) * s_["tuck"] * min(1., st["amp"] * 6); co = s_["co"].copy(); co[s_["reg"]] = to_rest(w, new); co = co - s_["dip"]; me = D.objects["SEC_SKIN"].data; me.vertices.foreach_set("co", co.ravel()); me.update()
    a, b = D.objects["WOUND_IN"], D.objects["SEC_BED"]; c = np.empty(len(a.data.vertices) * 3, np.float32); a.data.vertices.foreach_get("co", c); b.data.vertices.foreach_set("co", c); b.data.update()
# ---- exterior <-> section space
L3 = M(((0, 1, 0), (-1, 0, 0), (0, 0, 1)))        # wound axes (u, v, n) -> section axes (v, -u, n)
def map_now():
    """world -> section matrix for the current pose of the shin"""
    W2 = (w.m.inverted() @ shin_rest()); return M.Translation(SO) @ M.Scale(10., 4) @ L3.to_4x4() @ M.Translation(-V((U0, VC, H00))) @ W2
def pose_ext(f, T):
    """exterior camera of frame f seen from section space: target, quaternion, distance"""
    p, q = cam_at(f); t, d, dist, ro = cam_state(f); R3 = (T.to_3x3() * .1).to_quaternion(); return T @ t - SO, R3 @ q, dist * 10.
def pq(t, d, dist, ro=0.): d = V(d).normalized(); return V(t), aim(V(t) + d, V(t), ro), dist
SK = [(276, pq((0, 0, -.13), (.10, -1., .46), 1.40), "io"), (296, pq((0, 0, -.135), (.05, -1., .27), .98), "io"), (318, pq((0, 0, -.13), (-.06, -1., .21), .68), "io"), (354, pq((0, 0, -.122), (-.17, -1., .17), .50), "io"), (379, pq((0, 0, -.122), (-.08, -1., .16), .475), "lin"), (398, pq((0, 0, -.135), (.10, -1., .42), 1.22), "io"), (430, pq((0, 0, -.14), (.06, -1., .38), 1.12), "lin"), (462, pq((0, 0, -.145), (-.02, -1., .20), .74), "io"), (480, pq((0, 0, -.145), (-.03, -1., .20), .72), "lin"),
      (520, pq((0, 0, -.15), (.46, -1., .36), 1.06), "io"), (534, pq((0, 0, -.15), (.50, -1., .34), 1.03), "lin"), (554, pq((0, 0, -.130), (.08, -1., .17), .50), "io"), (604, pq((0, 0, -.135), (-.06, -1., .15), .455), "lin"), (642, pq((0, 0, -.130), (-.12, -1., .16), .50), "lin")]
def blend_pose(A, B, t): return A[0].lerp(B[0], t), A[1].slerp(B[1], t), exp(lerp(math.log(A[2]), math.log(B[2]), t))
def sec_cam2(f, T):
    if f <= 276: return blend_pose(pose_ext(f, T), SK[0][1], es(f, 248, 276))
    if f >= 642: return blend_pose(SK[-1][1], pose_ext(f, T), es(f, 642, 671))
    for (a, A, _), (b, B, e) in zip(SK, SK[1:]):
        if f <= b: t = (f - a) / (b - a); return blend_pose(A, B, t * t * (3 - 2 * t) if e == "io" else t)
def slice_y(f):
    """where the cutting plane is: far down the leg, then swept up to the wound; back again on the way out"""
    if f < 251 or f > 664: return None
    if f < 267: return -1.48 * (1 - es(f, 251, 267))
    if f > 648: return -1.48 * es(f, 648, 664)
    return 0.
def tug_at(f): return .55 * (es(f, 431, 437) - es(f, 442, 448)) + 1. * es(f, 452, 458) * (1 - es(f, 480, 492)) + .10 * sin(f * 1.7) * es(f, 458, 462) * (1 - es(f, 478, 486))
def sec_state(f):
    c = 1. - snap(f, 409, 4, .18) * (1 - es(f, 494, 516)); st = dict(closed=c, q=es(f, 263, 277) - .10 * es(f, 331, 338) + .10 * es(f, 405, 411) + .20 * tug_at(f) - .24 * snap(f, 513, 4, .1) - .05 * es(f, 490, 513)); st["q"] += .22 * snap(f, 640, 4, .2) if f >= 640 else 0.
    z0 = dict(rv=[0.] * 3, tw=1., sag=0., vib=0., br=[0.] * 3, rad=.0040, lump=0., gl=None); R_ = [dict(z0, rv=[0.] * 3, br=[0.] * 3) for _ in range(10)]; G_ = [dict(z0, rv=[1.] * 3, al=0.) for _ in range(10)]
    m = R_[4]; m["rv"] = [eo(f, 296, 304), es(f, 305, 314), es(f, 309, 318)]; m["tw"] = .0 + es(f, 308, 330); m["sag"] = .030 * (1 - es(f, 318, 328)) * es(f, 296, 303) + .007 * es(f, 396, 408) * (1 - es(f, 412, 415)); tg = tug_at(f); m["rad"] = .0042 + .0006 * es(f, 320, 345) - .0011 * max(0, tg)
    m["vib"] = sum(a * exp(-(f - t) / 9.) * sin((f - t) * 1.9) for t, a in ((304, .006), (328, .004), (415, .010), (443, .007), (456, .009), (513, .004), (604, .004)) if f >= t) + .0016 * max(0, tg) * sin(f * 2.3)
    heal = 1 - es(f, 486, 496); m["br"] = [.10 * snap(f, 443, 3, .3) * heal, .115 * snap(f, 456, 3, .3) * heal, 0.]
    fill = dict(zip(ORD[1:], (490, 493, 496, 499, 502, 505, 508, 511, 513)))
    for i, a in fill.items():
        t = eo(f, a, a + 6); R_[i]["rv"] = [t, max(0, t * 1.1 - .1), max(0, t * 1.2 - .2)]; R_[i]["vib"] = .004 * exp(-(f - a - 5) / 5.) * sin((f - a) * 2.) if f > a + 5 else 0.; gi = ORD.index(i); G_[i]["al"] = es(f, 421 + gi * 1.5, 426 + gi * 1.5) * (1 - es(f, a + 2, a + 7)) * (.82 + .18 * sin(f * .16 + i)); G_[i]["rv"] = [eo(f, 420 + gi * 1.5, 427 + gi * 1.5)] * 3
        j = 643 + (gi - 1) * 1.3
        if f > j: b = snap(f, j, 3, .2) * .17; R_[i]["br"] = [b, b * .9, b * 1.1]
    if f >= 535:
        fr = [.095 * snap(f, a, 3, .25) for a in (549, 555, 560)]; pull = .66 * es(f, 571, 580) * (1 - es(f, 600, 606)) - .50 * (snap(f, 581, 3, .2)) * (1 - es(f, 594, 602)); lock = es(f, 602, 610); m["br"] = [x * (1 - max(pull, 0.)) * (1 - lock) for x in fr]; m["lump"] = es(f, 604, 612) * (f < 640)
    if f >= 640: b = .19 * snap(f, 640, 3, .25); m["br"] = [b, b * .85, b * 1.1]
    if 602 <= f < 640: m["gl"] = (.5, 1.8 * es(f, 602, 606) * exp(-max(0, f - 606) / 10.))
    return st, R_, G_
def skin_state(f, c):
    """what the same wound looks like from outside while we are under it"""
    o = 1 - c; y3 = es(f, 494, 520); old = es(f, 636, 652); a = max(0., o * A0)
    P = dict(w_scv=0., s_k=10., age=old, w_open=min(1., o * 3) * (1 - old), w_red=(.65 - .25 * y3) * (1 - old), w_line=max(0., 1 - o * 3) * (1 - .45 * y3) * (1 - old), w_holes=(1 - .75 * y3) * (1 - old), w_white=.5 * (1 - es(f, 240, 256)), w_scar=.45 * y3 * (1 - old) + old); return P, dict(front=HL, amp=a * (1 + .5 * .20 * tug_at(f)), rag=.5 * (1 - old), ridge=.5 * max(0, min(1, c)) + .05 * old)
def arms(tips, on, f):
    """two pseudopods from the repair cell down to the torn ends"""
    for o in [o for o in D.objects if o.name.startswith("SEC_ARM")]: me = o.data; D.objects.remove(o, do_unlink=True); D.meshes.remove(me)
    if on <= .01: return
    c2 = D.objects["CELL2"].location
    for s_, tip in zip((-1, 1), tips):
        a = npw(c2) + npw((s_ * .016, .002, -.004)); b = a + (npw(tip) + (0, -.010, .002) - a) * on; md = (a + b) / 2 + npw((s_ * .016, -.006, .006 + .002 * sin(f * .5 + s_))); P = npw(crom([a, (a + md) / 2 + npw((s_ * .004, 0, .002)), md, b], 10)); o = tube("SEC_ARM%d" % (s_ > 0), P, D.materials["CellBody"], .0056, 14, .0025, ([0, .18, .6, .9, 1.], [1.5, .80, .48, .34, .12])); attrf(o.data, "me", np.ones(len(o.data.vertices))); o.parent = D.objects["SEC_ROOT"]; o.matrix_parent_inverse = M.Identity(4)
def fill_set(f, st):
    g = gapw(FZ, YS, st); G = es(f, 490, 514); T_ = snap(f, 640, 9, .05) if f >= 640 else 0.
    for k, sd in enumerate((-1, 1)):
        o = D.objects["SEC_FILL_%d" % k]; o.hide_render = G <= .005
        if G <= .005: continue
        F = np.clip(G * 1.35 - .35 + .30 * FRAG[k] * 1., 0., 1.) if G < 1 else np.ones(NFZ); F = F * (1 - T_ * np.clip(.78 + .25 * FRAG[k], 0, 1)); roll = np.clip((1 - F) * 6, 0, 1)[:, None]; tt = FT[None, :]; x = (g[:, None] + .006) * (1 - tt) + (g * (1 - F) - .0015 * (F > .999))[:, None] * tt; xs_ = sd * x; y = .036 - .003 * es(f, 500, 518) - .006 * np.sin(pi * tt) * roll + .0030 * np.sin(FZ[:, None] * 74 + xs_ * 60) + .0022 * np.sin(FZ[:, None] * 160 + xs_ * 130 + 1.); y = y + roll * .06 * np.clip((tt - .72) / .28, 0, 1) ** 2
        z = np.repeat(FZ[:, None], NFT, 1); X_ = np.stack([sd * x, np.broadcast_to(y, x.shape), z + bend(sd * x, x * 0)], -1); o.data.vertices.foreach_set("co", X_.ravel()); rl = np.broadcast_to(roll * np.clip((tt - .45) / .4, 0, 1), x.shape).astype(np.float32); a_ = o.data.attributes.get("rl") or o.data.attributes.new("rl", "FLOAT", "POINT"); a_.data.foreach_set("value", rl.ravel()); o.data.update()
SUND = V((-.46, -.74, .60)).normalized()
def apply_sec(f):
    global OLDK; OLDK = es(f, 636, 650); st, R_, G_ = sec_state(f); k, t, fl = leg_state(f); hpose(k, t); c = st["closed"]; P_, sk = skin_state(f, c); yc = slice_y(f); P_["s_clip"] = 1e6 if yc is None else (U0 - yc / 10) * 1000; inn = yc is not None and yc > -.03
    for q, v in P_.items(): sc[q] = float(v)
    for n in ("LEG", "LEG_FAR"): D.objects[n].update_tag()
    D.objects["LEG"].data.materials[0] = D.materials["SkinB_leg_clip"]; wound_set(w, sk, fl * (1 - es(f, 247, 262)) if f < 400 else fl * es(f, 655, 672)); D.objects["WOUND_IN"].data.materials[0] = D.materials["TissueL_clip"]
    ic = D.collections["SEC_INST"]; still_ = yc == 0.
    for n, on in (("LEG", not still_), ("WOUND_IN", not still_), ("SEC_SKIN", still_), ("SEC_BED", still_)):
        o = D.objects[n]
        if on != (n in ic.objects): (ic.objects.link if on else ic.objects.unlink)(o)
        o.hide_render = not on if n != "WOUND_IN" and n != "SEC_BED" else (not on or sk["amp"] < .01)
    if still_: cut_set(sk)
    if f < 413:
        th = ext_state(246)[2]; s_ = .36 * ei(f, 390, 411); hand = th["hand"] + HD * s_; thread_set(w, thread_path(w, sk, th["h"], from_world(w, hand), 0.), s_); o = D.objects["SUT_T_run"]; o.data.materials[0] = D.materials["Suture_clip"]; ic.objects.link(o)
    else: thread_set(w, None, 0., True)
    T = map_now(); e = D.objects["SEC_LEG"]; e.matrix_world = T; hr = D.objects["ARM_HAIR_S"]; hv = yc is None
    if hv != (hr.name in ic.objects): (ic.objects.link if hv else ic.objects.unlink)(hr)
    for nm, (X, sd, bz) in TG.items():
        o = D.objects[nm]; o.hide_render = not inn
        if not inn: continue
        x0, y0, z0 = X[..., 0], X[..., 1], X[..., 2]; g = gapw(z0, y0, st); s3 = deform(U0 - y0.ravel() / 10, sd * np.maximum(x0.ravel(), 1e-5) / 10, np.full(x0.size, float(sd)), sk, w.hm); sx = (10 * (s3[:, 1] - VC)).reshape(x0.shape); sz = (10 * (s3[:, 2] - H00)).reshape(x0.shape); tw = np.exp(-(np.minimum(z0, 0) / .040) ** 2); P = X.copy(); P[..., 0] = tw * sx + (1 - tw) * sd * (x0 + g); P[..., 2] = z0 + tw * sz + (1 - tw) * bz - .0012 * (y0 > .0016) * (z0 > -.004); P[..., 1] -= .0022 * (y0 < .0016); P[..., 1] += .0035 * np.sin(x0 * 50 + z0 * 30) * np.clip(x0 / .05, 0, 1) * (y0 < .001) * (1 - tw); me = o.data; me.vertices.foreach_set("co", P.ravel()); me.update(); me.update_tag()
    cp = D.objects["SEC_CAP"]; cp.hide_render = yc is None or inn; D.objects["SEC_CAPH"].hide_render = not inn; D.objects["SEC_BACK"].hide_render = not inn
    if not cp.hide_render: cp.data.vertices.foreach_set("co", cap_co(yc + .002, U0 - yc / 10).ravel()); cp.data.update()
    fill_set(f, st); rope_set(D.objects["SEC_ROPE"], range(10), st, R_); gi = [i for i in range(10) if i != 4]; rope_set(D.objects["SEC_GHOST"], gi, st, [G_[i] for i in gi]); D.objects["SEC_GHOST"].hide_render = not (419 < f < 522)
    D.objects["SEC_ROPE"].hide_render = not inn
    if not inn: D.objects["SEC_FILL_0"].hide_render = D.objects["SEC_FILL_1"].hide_render = True
    if inn: bk = D.objects["SEC_BACK"]; gw = (gapw(BK[..., 2].ravel(), np.full(BK[..., 0].size, .10), st).reshape(BK.shape[:2]) + .014); c_ = BK.copy(); c_[..., 0] = BK[..., 0] / .14 * np.minimum(gw, .14); c_[..., 2] -= .016 * np.clip(1 + BK[..., 2] / .05, 0, 1); c_[..., 2] += bend(c_[..., 0], c_[..., 1]); bk.data.vertices.foreach_set("co", c_.ravel()); bk.data.update()
    # cells
    sc["s_vit"] = es(f, 601, 606) * (1 - es(f, 626, 636)) * (1 + .25 * sin(f * .5)); sc["s_grey"] = es(f, 626, 638); g5 = float(gapw(np.array([Z5]), YS, st)[0]); bob = lambda k: .0022 * sin(f * .13 + k * 2.); grey = sc["s_grey"]
    em = es(f, 278, 294); thr = pulse(f, 298, 4, 5); ct = pulse(f, 304, 2, 5); hl = pulse(f, 322, 5, 7); out = es(f, 383, 396); away = es(f, 486, 500)
    cell_set(0, (-g5 - .030 + .030 * em + .012 * thr - .010 * hl - .035 * away, -.020, Z5 + .020 + bob(0) + .02 * out), .25 + .3 * thr, lerp(.35, .80, em) * (1 - .25 * out), -.45 + .35 * thr, f >= 278 and inn); cell_set(1, (g5 + .030 - .030 * em - .008 * ct + .010 * hl + .035 * away, -.020, Z5 - .016 + bob(1) - .02 * out), pi - .25, lerp(.35, .80, em) * (1 - .25 * out), -.35 - .3 * ct, f >= 278 and inn)
    k3 = es(f, 556, 568); gp = pulse(f, 581, 2, 5); fall = es(f, 634, 650); lift = es(f, 612, 624); cell_set(2, (.002 + .002 * sin(f * .2), -.016, Z5 + lerp(.120, .052, k3) + bob(2) * .5 + .006 * gp + .014 * lift - .09 * fall * (f > 634)), .1 + .05 * sin(f * .3) * (1 - grey), .78 * (.5 + .5 * k3), .10 + .14 * gp, f >= 553 and inn)
    for n, c0 in CELLCO.items():        # the bodies breathe and the arms feel around
        k_ = int(n[4]); me = D.objects[n].data; L_ = np.ptp(c0[:, 0]) + 1e-9; far_ = np.linalg.norm(c0, axis=1) / L_ * 2; amp = .035 * L_ * np.clip(far_ - .35, 0, 1) ** 1.5 * (1 - grey * (k_ == 2)); ph = f * .28 + k_ * 2.; co = c0.copy(); co[:, 1] += amp * np.sin(ph + c0[:, 0] / L_ * 5); co[:, 2] += amp * np.cos(ph * .8 + c0[:, 1] / L_ * 6); me.vertices.foreach_set("co", co.ravel()); me.update()
    Vs = strand(4, st, R_[4])[0]; bz4 = 0.; tips = (Vs[0::2, -1].mean((0, 1)), Vs[1::2, 0].mean((0, 1))); arms(tips, (es(f, 563, 571) * (1 - .5 * pulse(f, 583, 2, 6)) * (1 - es(f, 611, 618))) if inn else 0., f)
    # vitamin C: the bead rolls in from the right, is taken up by the cell; three more run along the ropes
    b0 = D.objects["BEAD0"]; t = es(f, 586, 602); c2 = D.objects["CELL2"].location; a_, b_ = V((g5 + .045, -.030, Z5 + .085)), c2 + V((.004, -.012, .001)); b0.location = a_.lerp(b_, t) + V((0, -.014 * sin(pi * t), .012 * sin(pi * t))); b0.scale = (.0088 * (1 - .30 * es(f, 602, 608)) * es(f, 584, 590) * (1 - .9 * es(f, 628, 642)) + 1e-5,) * 3; b0.hide_render = not 585 <= f < 643
    for k, (i, a) in enumerate(((3, 606), (5, 610), (2, 614), (6, 618))): o = D.objects["BEAD%d" % (k + 1)]; t = (f - a) / 13.; o.hide_render = not 0 <= t <= 1; tt = min(1, max(0, t)); o.location = (lerp(g5, -g5, tt), YS - .014, SZ[i] + .006); o.scale = (.0056 * sin(pi * min(1, max(.02, tt))) ** .4 + 1e-5,) * 3
    lv = D.objects["SEC_VIT"]; lv.location = SO + b0.location + V((0, -.03, .01)); lv.data.energy = .020 * es(f, 586, 592) * (1 + 1.6 * exp(-abs(f - 604) / 4.)) * (1 - es(f, 626, 636)); lv.hide_render = lv.data.energy < 1e-4
    # light: at both joins the sun stands exactly where it does outside, in between it comes round to the front of the slice
    R3 = (T.to_3x3() * .1); dx = (R3 @ SUN_EXT).normalized(); ii = es(f, 248, 260) * (1 - es(f, 656, 671)); qx = dx.rotation_difference(SUND); d = Q().slerp(qx, ii) @ dx; sn = D.objects["SUN"]; sn.rotation_mode = "QUATERNION"; sn.rotation_quaternion = aim(d, V((0, 0, 0))); rm = D.objects["RIM"]; rm.location = T @ RIM_L; rm.rotation_quaternion = R3.to_quaternion() @ RIM_Q; rm.data.energy = RIM_E * 100 * (1 - ii); rm.data.size = RIM_S * 10; rm.hide_render = ii > .995
    D.objects["SEC_FILL"].data.energy = 3.0 * ii; D.objects["SEC_IN"].data.energy = .55 * es(f, 266, 278) * (1 - es(f, 640, 648)); sn.data.angle = lerp(SUN_A, R(9.), ii)
    tp, q, dist = sec_cam2(f, T); s = V((0, 0))
    for a, k in ((415, 1.), (443, .8), (456, 1.), (513, 1.), (581, .4), (604, .5), (640, 1.2)):
        if f >= a and f < a + 7: s += V((cos((f - a) * 2.4 + a), sin((f - a) * 2.9 + a))) * k * exp(-(f - a) / 1.7)
    p = SO + tp + q @ V((s.x * dist * .004, s.y * dist * .004, dist)); cam(p, p - (q @ V((0, 0, 1))), 60, dist, lerp(.9, lerp(7., 3.2, min(1, max(0, (dist - .5) / .6))), ii)); rig = D.objects["CAM_RIG_MASTER"]; rig.rotation_quaternion = q; sc.camera.data.clip_start = .01
EXT_ONLY = ("LEG", "LEG_FAR", "ARM_HAIR_S", "SHOE", "SHOE_FAR", "SOCK", "SOCK_FAR", "SHORTS", "WOUND_IN")
def world_set(sec):
    for n in ("GHAND", "SLEEVE", "ORANGE", "ORANGE_STEM", "SHOE", "SOCK"): D.objects[n].hide_render = sec
    for n in EXT_ONLY:
        if n not in ("SHOE", "SOCK"): D.objects[n].hide_render = False
    for n in SECN + ["SEC_LEG", "SEC_SKIN", "SEC_BED"]: D.objects[n].hide_render = not sec
    for n in ("SEC_FILL", "SEC_IN", "SEC_VIT"): D.objects[n].hide_render = not sec
    if not sec:
        sc["s_k"] = 1.; D.objects["SUN"].rotation_quaternion = SUN_Q; rm = D.objects["RIM"]; rm.location = RIM_L; rm.rotation_quaternion = RIM_Q; rm.data.energy = RIM_E; rm.data.size = RIM_S; rm.hide_render = False; D.objects["SUN"].data.angle = SUN_A; D.objects["WOUND_IN"].data.materials[0] = D.materials["TissueL"]; arms(None, 0., 0)
def apply(f):
    sec = 247 <= f < 673; world_set(sec)
    if sec: apply_sec(f)
    else: apply_ext(f)
for _o2 in [o for o in D.objects if o.name.startswith(("SEC_", "CELL", "BEAD"))]: D.objects.remove(_o2, do_unlink=True)
SUN_A = D.objects["SUN"].data.angle; SUN_Q = D.objects["SUN"].rotation_quaternion.copy(); SUN_EXT = SUN_Q @ V((0, 0, 1)); _r = D.objects["RIM"]; RIM_L, RIM_Q, RIM_E, RIM_S = _r.location.copy(), _r.rotation_quaternion.copy(), _r.data.energy, _r.data.size; print("sun", SUN_EXT, "rim", RIM_L, RIM_E, RIM_S)
sec_build()
