# Section set, S05-S09 (257-655): a slice through the healing cut, ten times life size, at x = 10 m. Pure function of the frame.
SO = V((10., 0., 0.)); SECN = []; rgs = np.random.default_rng(21); Z5 = -.185; SZ = [-.065 - .030 * i for i in range(10)]; SZ = [z + (Z5 - SZ[4]) for z in SZ]; ORD = [4, 3, 5, 2, 6, 1, 7, 0, 8, 9]; YS = .030
for _p in ("s_vit", "s_grey", "s_flash"):
    if _p not in sc: sc[_p] = 0.
def sadd(o): o.parent = D.objects["SEC_ROOT"]; o.matrix_parent_inverse = M.Identity(4); SECN.append(o.name); return o
def gapw(z, y, st):
    """half width of the hollow at height z. closed 1 = skin shut by the stitches"""
    d = np.maximum(-z, 0.); n = .006 * np.sin(z * 38 + 1.) + .0035 * np.sin(z * 91 + y * 20.) + .004 * np.sin(y * 31 + z * 12.); hol = .056 + n; pin = np.clip((d - .016) / .060, 0, 1); pin = pin * pin * (3 - 2 * pin); opn = hol + .004 * np.exp(-d / .02)
    return ((hol * pin) * st["closed"] + opn * (1 - st["closed"])) * st["q"]
def tissue_grid(sd):
    """(rows, cols): cols follow the outline front face -> rounded corner -> gap wall, rows go up, over the top edge and across the skin"""
    xs = np.r_[np.linspace(.50, .12, 26)[:-1], np.linspace(.12, .014, 64)]; c = [(x, 0.) for x in xs] + [(.014 - .014 * sin(a), .014 - .014 * cos(a)) for a in np.linspace(0, pi / 2, 9)[1:]] + [(0., y) for y in np.linspace(.014, .20, 44)[1:]]; c = np.array(c); n = np.gradient(c, axis=0); n = np.stack([n[:, 1], -n[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)
    C = np.array((.42, .30)); zs = np.r_[np.linspace(-.66, -.012, 230)]; rows = [(c, np.full(len(c), z)) for z in zs]; rr = .012
    for a in np.linspace(0, pi / 2, 8)[1:]: q = c + (C - c) / np.linalg.norm(C - c, axis=1, keepdims=True) * rr * (1 - cos(a)); rows.append((q, np.full(len(c), -rr + rr * sin(a))))
    q0 = rows[-1][0]
    for t in np.linspace(0, 1, 60)[1:] ** 1.5: rows.append((q0 + (C - q0) * t, np.zeros(len(c))))
    X = np.array([np.c_[a, b] for a, b in rows]); return X          # x0, y0, z0
def sec_materials():
    uvm = lambda s, P: s.comb(s.f("ADD", .55, s.f("MULTIPLY", s.sep(P)[1], .278)), s.f("ADD", .52, s.f("MULTIPLY", s.sep(P)[0], .192)), 0.)
    s = NT("SecTissue"); P = s.attr("rest", "Vector"); x, y, z = s.sep(P)[:3]; top = s.attr("top"); wl = s.attr("wall"); n1 = s.f("SUBTRACT", s.noise(P, 9., 4, .55), .5); n2 = s.f("SUBTRACT", s.noise(P, 34., 3, .55), .5); d = s.f("ADD", s.f("MULTIPLY", z, -1.), s.f("ADD", s.f("MULTIPLY", n1, .030), s.f("MULTIPLY", n2, .010)))
    def im(k): i = D.images.load(TEX + "leg_" + k + ".exr", check_existing=True); i.colorspace_settings.name = "Non-Color"; q = s.n("ShaderNodeTexImage", image=i); s.put(q.inputs[0], uvm(s, P)); return q.outputs[0]
    n2_ = s.f("SUBTRACT", s.noise(P, 60., 3, .55), .5); sk = im("col"); hh, ro_, _ = s.rgb(im("rel"))[:3]; ag = s.prop("age"); sp, wr, ve = s.rgb(im("age"))[:3]; hsv = s.n("ShaderNodeHueSaturation"); s.put(hsv.inputs["Hue"], .512); s.put(hsv.inputs["Saturation"], .80); s.put(hsv.inputs["Value"], .98); s.put(hsv.inputs["Color"], sk); sk = s.mix(ag, sk, s.mix(s.f("MULTIPLY", sp, .62), hsv.outputs[0], lin("#7A4C32")))
    sk = s.mix(s.f("MULTIPLY", s.f("MULTIPLY", s.mr(s.f("ABSOLUTE", x), .0, .055, 1., 0., True), .45), s.f("SUBTRACT", 1., ag)), sk, lin("#B4402F")); sk = s.mix(s.f("MULTIPLY", s.mr(s.f("ADD", s.f("ABSOLUTE", x), s.f("MULTIPLY", n2_, .010)), .011, .020, 1., 0., True), ag), sk, lin("#F2DDD0"))
    fb = s.noise(s.mp(P, None, (0, 0, .25), (30., 30., 170.)), 1., 5, .65, dist=.7); fb2 = s.noise(s.mp(P, None, (0, .5, 0), (26., 60., 130.)), 1., 4, .6, dist=1.); dr = s.mix(s.mr(fb, .34, .68, 0, 1, True), lin("#D98E84"), lin("#F3C4B4")); dr = s.mix(s.f("MULTIPLY", s.mr(fb2, .58, .74, 0, 1, True), .5), dr, lin("#FBE3D6"))
    Pw = s.vf("ADD", P, s.vf("SCALE", s.vf("SUBTRACT", s.noise(P, 30., 3, .5, out=1), (.5, .5, .5)), sc=.016)); v = s.vor(Pw, 40., "SMOOTH_F1", .85); ve_ = s.vor(Pw, 40., "DISTANCE_TO_EDGE", .85); vc = s.rgb(s.vor(Pw, 40., "F1", .85, "Color")); fa_ = s.mix(vc[0], lin("#F2CC78"), lin("#F8E2A6")); fa_ = s.mix(s.mr(ve_, 0., .13, .55, 0., True), fa_, lin("#E09A72")); fa_ = s.mix(s.f("MULTIPLY", s.mr(v, .0, .35, 1., 0., True), .35), fa_, lin("#FFF2CC"))
    mu = s.noise(s.mp(P, None, None, (12., 12., 120.)), 1., 5, .6, dist=.5); mc = s.mix(s.mr(mu, .35, .65, 0, 1, True), lin("#8E2420"), lin("#C24A3E"))
    c = s.mix(s.mr(d, .0065, .0095, 0, 1, True), lin("#E3B08E"), dr); c = s.mix(s.mr(d, .086, .094, 0, 1, True), c, fa_); c = s.mix(s.mr(d, .262, .270, 0, 1, True), c, mc); wet = s.mix(s.mr(s.noise(P, 46., 4, .6), .35, .68, 0, 1, True), lin("#B8443C"), lin("#E08A7C")); c = s.mix(s.f("MULTIPLY", wl, s.mr(d, .010, .03, 0., .72, True)), c, wet); c = s.mix(top, c, sk)
    fat = s.f("MULTIPLY", s.mr(d, .086, .096, 0, 1, True), s.mr(d, .262, .270, 1, 0, True)); h = s.f("ADD", s.f("MULTIPLY", s.f("MULTIPLY", s.mr(v, 0., .62, 1., 0., True), fat), 2.4), s.f("ADD", s.f("MULTIPLY", fb, .55), s.f("MULTIPLY", s.noise(P, 120., 4, .6), .35))); h = s.f("ADD", s.f("MULTIPLY", h, s.f("SUBTRACT", 1., top)), s.f("MULTIPLY", s.f("MULTIPLY", s.f("ADD", hh, s.f("MULTIPLY", s.f("MULTIPLY", ag, wr), .16)), 4.6), top))
    sh = s.bsdf(col=c, rough=s.f("ADD", s.f("MULTIPLY", s.f("SUBTRACT", 1., wl), .12), s.f("ADD", .30, s.f("MULTIPLY", top, .05))), nrm=s.bump(h, .7, .0085), sss=.5, sssr=.018, spec=.5, coat=s.f("ADD", .12, s.f("MULTIPLY", wl, .5)), coatr=.2); sh.node.inputs["Subsurface Radius"].default_value = (1., .4, .25); s.fin(sh)
    s = NT("SecBack"); P = s.tc("Object"); n = s.noise(P, 22., 5, .6); v = s.vor(P, 60., "SMOOTH_F1"); c = s.mix(s.mr(n, .35, .68, 0, 1, True), lin("#CF6A5E"), lin("#F2B0A0")); s.fin(s.bsdf(col=c, rough=.34, nrm=s.bump(s.f("ADD", s.f("MULTIPLY", v, -1.2), n), .7, .012), sss=.5, sssr=.02, spec=.5, coat=.5, coatr=.2, ec=c, es=.85))
    for nm, gh in (("Rope", 0), ("Ghost", 1)):
        s = NT(nm); tl, ta = s.attr("tl"), s.attr("ta"); fl = s.attr("fl")
        if gh:
            lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; e = s.mr(lw.outputs["Facing"], .15, .95, .10, .95, True); s.fin(s.mixs(s.f("MULTIPLY", s.f("MULTIPLY", e, fl), .85), s.transp(), s.emis(lin("#F4FBFF"), 2.1)), blend=True); s.m.use_backface_culling = True
        else:
            ph = s.f("ADD", s.f("MULTIPLY", ta, 7.), s.f("MULTIPLY", tl, 260.)); st_ = s.f("SINE", ph); nz = s.noise(s.comb(s.f("MULTIPLY", tl, 900.), s.f("MULTIPLY", ta, 2.), 0.), 1., 3, .6); c = s.mix(s.mr(s.f("ADD", st_, s.f("MULTIPLY", nz, 1.4)), -.6, 1.6, 0, 1, True), lin("#D9C49C"), lin("#FBF3DF")); c = s.mix(s.f("MULTIPLY", s.f("SINE", s.f("MULTIPLY", tl, 1500.)), .10), c, lin("#C9AE86"))
            s.fin(s.bsdf(col=c, rough=.42, nrm=s.bump(s.f("ADD", st_, nz), .55, .0011), sss=.3, sssr=.004, spec=.5, coat=.2, coatr=.25, ec=lin("#FF6A00"), es=s.f("MULTIPLY", fl, 1.2)))
    for nm, a, b, k in (("CellBody", "#1FA7A6", "#6FE0D6", 0), ("CellNuc", "#0E6C78", "#2A97A0", 1)):
        s = NT(nm); P = s.tc("Object"); lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .4; fa = lw.outputs["Facing"]; gr = s.prop("s_grey"); vt = s.f("MULTIPLY", s.prop("s_vit"), s.attr("me")); c = s.mix(s.mr(fa, .1, .8), lin(a), lin(b)); c = s.mix(s.f("MULTIPLY", s.mr(s.noise(P, 190., 4, .6), .45, .7, 0, 1, True), .35), c, lin(b)); c = s.mix(s.f("MULTIPLY", gr, s.attr("me")), c, lin("#8F9794")); e = lin("#FF6A00") if k else lin("#FF7A10")
        s.fin(s.bsdf(col=c, rough=.30, nrm=s.bump(s.noise(P, 260., 4, .6), .35, .0012), sss=.6, sssr=.012, spec=.6, coat=.5, coatr=.12, ec=s.mix(vt, lin(a), e), es=s.f("ADD", .10, s.f("MULTIPLY", vt, 2.2 if k else 0.))))
    s = NT("BeadC"); P = s.tc("Object"); lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .4; gr = s.prop("s_grey"); c = s.mix(gr, lin("#FF8200"), lin("#6B5A4C")); s.fin(s.bsdf(col=c, rough=.16, sss=.4, sssr=.006, spec=.6, coat=1., coatr=.05, ec=s.mix(s.mr(lw.outputs["Facing"], 0., .9), lin("#FF9A20"), lin("#FF7000")), es=s.f("MULTIPLY", s.f("SUBTRACT", 1., gr), .5)))
NSG, NSR = 44, 9
def rope_build(name, mats, n):
    """n strands x 3 plies x 2 halves, fixed topology"""
    f = []; k = 0
    for _ in range(n * 6): f += [(k + i * NSR + j, k + i * NSR + (j + 1) % NSR, k + (i + 1) * NSR + (j + 1) % NSR, k + (i + 1) * NSR + j) for i in range(NSG - 1) for j in range(NSR)]; k += NSG * NSR
    o = sadd(mesh(name, np.zeros((k, 3)), f, mats, "04_Rope")); attrf(o.data, "ta", np.tile(np.arange(NSR) / NSR * 2 * pi, n * 6 * NSG)); attrf(o.data, "tl", np.zeros(k)); attrf(o.data, "fl", np.zeros(k)); return o
def strand(i, st, p):
    """p: rv (3 plies' reveal 0..1, left to right), tw twist 0..1, sag, vib, br (3 half gaps), rad, lump, gl (glow centre, amount). returns (6,NSG,NSR,3), tl, fl"""
    z = SZ[i]; g0 = float(gapw(np.array([z]), YS, st)[0]); xL, xR = -g0 - .016, g0 + .016; V_, T_, F_ = [], [], []; ph0 = i * 1.7
    for j in range(3):
        for hf in (0, 1):
            s0 = np.linspace(0, .506, NSG) if hf == 0 else np.linspace(.494, 1, NSG); rv = p["rv"][j]; s = np.minimum(s0, rv); b = p["br"][j]; dm = 1 - np.abs(s - .5) * 2; s2 = s + (-b if hf == 0 else b) * np.clip(dm, 0, 1) ** .8 * 1.
            x = xL + (xR - xL) * s2; en = np.exp(-np.minimum(s, 1 - s) * (xR - xL) / .010); a = ph0 + j * 2 * pi / 3 + s * p["tw"] * 2 * pi * 3.6; R_ = p["rad"] * (1.02 + 1.9 * en) * (.35 + .65 * p["tw"]) + p["lump"] * .0035 * np.exp(-((s - .5) / .055) ** 2); w_ = np.sin(pi * s); fr = b * 3. * np.clip(dm, 0, 1) ** 3
            y = YS + np.cos(a) * R_ + fr * .05 * sin(j * 2.1 + hf * 1.3 + i); zz = z + np.sin(a) * R_ - p["sag"] * w_ ** 1. + p["vib"] * w_ * (1 if hf else 1) + fr * .075 * cos(j * 2.4 + hf * 2. + i * .7) - b * .10 * np.clip(dm, 0, 1) ** 2
            C = np.stack([x, y, zz], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.cross(T, (0., 1., 0.)); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; B = np.cross(T, N); r_ = p["rad"] * .98 * np.where((s0 > rv) | (rv <= 0.), 0., 1.) * np.clip((rv - s0) / .05 + .25, 0, 1); r_ = r_ * (np.clip(dm * -1 + 1 + .12, .0, 1) ** .5 if b > .004 else 1.); an = np.arange(NSR) / NSR * 2 * pi
            V_.append(C[:, None] + r_[:, None, None] * (N[:, None] * np.cos(an)[None, :, None] + B[:, None] * np.sin(an)[None, :, None])); T_.append(np.repeat(s * (xR - xL), NSR)); gl = p["gl"]; F_.append(np.repeat(gl[1] * np.exp(-((s - gl[0]) / .07) ** 2) if gl else np.full(NSG, p.get("al", 0.)), NSR))
    return np.array(V_), np.concatenate(T_), np.concatenate(F_)
def rope_set(o, ids, st, ps):
    A = [strand(i, st, p) for i, p in zip(ids, ps)]; me = o.data; me.vertices.foreach_set("co", np.concatenate([a[0].reshape(-1, 3) for a in A]).ravel()); me.attributes["tl"].data.foreach_set("value", np.concatenate([a[1] for a in A]).astype(np.float32)); me.attributes["fl"].data.foreach_set("value", np.concatenate([a[2] for a in A]).astype(np.float32)); me.update()
TG = {}
def sec_build():
    e = D.objects.get("SEC_ROOT") or empty("SEC_ROOT", "03_Section"); e.location = SO; sec_materials(); mt = D.materials["SecTissue"]
    for sd, nm in ((-1, "SEC_L"), (1, "SEC_R")):
        X = tissue_grid(sd); nr, nc = X.shape[:2]; ix = np.arange(nr * nc).reshape(nr, nc); f = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); f = f if sd < 0 else f[:, ::-1]; o = sadd(mesh(nm, (X * (sd, 1, 1)).reshape(-1, 3), f.tolist(), mt, "03_Section")); Xs = X.reshape(-1, 3).copy(); Xs[:, 0] = Xs[:, 0] * sd + (3. if sd > 0 else 0.); Xr = X.reshape(-1, 3) * (sd, 1, 1); attrf(o.data, "rest", Xr, "FLOAT_VECTOR"); attrf(o.data, "top", np.clip((Xr[:, 2] + .0065) / .003, 0, 1)); attrf(o.data, "wall", np.clip(1 - X[..., 0].ravel() / .016, 0, 1)); TG[nm] = (X, sd)
    gx, gz = np.meshgrid(np.linspace(-.14, .14, 60), np.linspace(-.80, .0, 110)); gy = .165 + .012 * np.sin(gx * 60) * np.sin(gz * 33 + 1.) + .008 * np.sin(gz * 80 + gx * 30); bk = np.stack([gx, gy, gz], -1); ix = np.arange(60 * 110).reshape(110, 60); sadd(mesh("SEC_BACK", bk.reshape(-1, 3), np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4).tolist(), D.materials["SecBack"], "03_Section"))
    rope_build("SEC_ROPE", D.materials["Rope"], 10); rope_build("SEC_GHOST", D.materials["Ghost"], 9)
    lib = append(ROOT + "assets/stitches/fibroblast_lib.blend", ["FIBRO_LIB_0", "FIBRO_LIB_1"]); lib.sort(key=lambda o: o.name); c = co_of(lib[0].data); mid = (c.max(0) + c.min(0)) / 2
    for k in range(3):
        e = D.objects.get("CELL%d" % k) or sadd(empty("CELL%d" % k, "04_Rope", s=.02)); e.rotation_mode = "QUATERNION"
        for q, l in enumerate(lib): me = l.data.copy(); me.transform(M.Translation(V(-mid))); me.materials.clear(); me.materials.append(D.materials["CellNuc" if q else "CellBody"]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); attrf(me, "me", np.full(len(me.vertices), float(k == 2))); o = D.objects.new("CELL%d_%d" % (k, q), me); link(o, "04_Rope"); o.parent = e; o.matrix_parent_inverse = M.Identity(4); SECN.append(o.name); md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = 1
    for l in lib: D.objects.remove(l)
    for k in range(5): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.); me = D.meshes.new("BEAD"); bm.to_mesh(me); bm.free(); me.materials.append(D.materials["BeadC"]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); o = D.objects.new("BEAD%d" % k, me); link(o, "04_Rope"); sadd(o)
    light("SEC_FILL", "AREA", SO + V((-.35, -1.0, .05)), 3.2, kelvin(5600), .5, aim_at=SO + V((0, .1, -.18)), shadow=False); light("SEC_IN", "AREA", SO + V((.02, -.35, -.10)), .55, kelvin(5200), .12, aim_at=SO + V((0, .16, -.20)), shadow=False); light("SEC_VIT", "POINT", SO, 0., lin("#FF8A1C"), .01, shadow=False)
def cell_set(k, loc, rotz=0., sc_=1., tilt=0., on=True):
    e = D.objects["CELL%d" % k]; e.location = loc; e.rotation_quaternion = Q((0, 1, 0), tilt) @ Q((1, 0, 0), -pi / 2 + .5) @ Q((0, 0, 1), pi / 2 + rotz); e.scale = (sc_,) * 3
    for q in (0, 1): D.objects["CELL%d_%d" % (k, q)].hide_render = not on
SV = [(.040, 0), (.128, 1), (.180, 2)]
def sec_threads(st, f):
    """the stitches seen from inside; they slide out up and to the right, one after another"""
    for o in [o for o in D.objects if o.name.startswith("SEC_TH")]: me = o.data; D.objects.remove(o, do_unlink=True); D.meshes.remove(me)
    for y, k in SV:
        a = 391 + k * 4; t = ei(f, a, a + 13)
        if t >= 1 or f < 262: continue            # the lens passes right through the loops on the way in
        w_ = .062; P = [(w_ + .012, y, .020), (w_ + .004, y, .013), (w_ * .6, y, .019), (0, y, .024), (-w_ * .6, y, .019), (-w_ - .003, y, .010), (-w_ - .004, y, -.008), (-w_ * .8, y, -.026), (-.02, y, -.033), (.02, y, -.033), (w_ * .8, y, -.026), (w_ + .002, y, -.008), (w_ + .006, y, .012), (w_ + .03, y, .035), (w_ + .10, y - .01, .075), (w_ + .24, y - .03, .13), (w_ + .50, y - .05, .20)]
        P = npw(crom(P, 12)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s0 = .34 * t; i = np.searchsorted(L, s0, "right"); p0 = [np.interp(s0, L, P[:, q]) for q in range(3)]; o = tube("SEC_TH%d" % k, np.vstack([p0, P[i:]]), D.materials["SutureS"], .0052, 12, .0035); link_ = D.objects[o.name]; link_.parent = D.objects["SEC_ROOT"]; link_.matrix_parent_inverse = M.Identity(4)
def sec_state(f):
    st = dict(closed=1. - snap(f, 409, 4, .18) * (1 - es(f, 494, 516)), q=1. - .10 * es(f, 331, 338) + .10 * es(f, 405, 411) - .24 * snap(f, 513, 4, .1) * (f < 660) - .05 * es(f, 490, 513)); st["q"] += .03 * exp(-abs(f - 640) / 3.) if f > 600 else 0
    z0 = dict(rv=[0.] * 3, tw=1., sag=0., vib=0., br=[0.] * 3, rad=.0040, lump=0., gl=None); R_ = [dict(z0, rv=[0.] * 3, br=[0.] * 3) for _ in range(10)]; G_ = [dict(z0, rv=[1.] * 3, al=0.) for _ in range(10)]
    m = R_[4]; m["rv"] = [eo(f, 296, 304), es(f, 305, 314), es(f, 309, 318)]; m["tw"] = .0 + es(f, 308, 330); slack = .030 * (1 - es(f, 318, 328)) * es(f, 296, 303) + .007 * es(f, 396, 408) * (1 - es(f, 412, 415)); m["sag"] = slack; m["rad"] = .0040 + .0006 * es(f, 320, 345)
    m["vib"] = sum(a * exp(-(f - t) / 9.) * sin((f - t) * 1.9) for t, a in ((304, .006), (328, .004), (415, .010), (454, .005), (513, .004), (604, .004)) if f >= t)
    fill = dict(zip(ORD[1:], (490, 493, 496, 499, 502, 505, 508, 511, 513)))
    for i, a in fill.items():
        t = eo(f, a, a + 6); R_[i]["rv"] = [t, max(0, t * 1.1 - .1), max(0, t * 1.2 - .2)]; R_[i]["vib"] = .004 * exp(-(f - a - 5) / 5.) * sin((f - a) * 2.) if f > a + 5 else 0.; gi = ORD.index(i); G_[i]["al"] = es(f, 421 + gi * 1.5, 426 + gi * 1.5) * (1 - es(f, a + 2, a + 7)) * (.82 + .18 * sin(f * .16 + i)); G_[i]["rv"] = [eo(f, 420 + gi * 1.5, 427 + gi * 1.5)] * 3
        j = 644 + (gi - 1) * 1.6
        if f > j: b = snap(f, j, 3, .2) * .17; R_[i]["br"] = [b, b * .9, b * 1.1]
    fr = [.085 * snap(f, a, 3, .25) for a in (549, 555, 560)]; pull = .60 * es(f, 566, 577) - .42 * snap(f, 581, 3, .2); lock = es(f, 604, 609); m["br"] = [x * (1 - max(pull, 0.)) * (1 - lock) for x in fr]; m["lump"] = es(f, 604, 610) * (f < 640)
    if f >= 640: b = .19 * snap(f, 640, 3, .25); m["br"] = [b, b * .85, b * 1.1]
    if 604 <= f < 640: m["gl"] = (.5, 1.5 * exp(-(f - 604) / 9.))
    return st, R_, G_
SK = [(257, (V((.030, .088, 0.)), V((0, -.30, 1.)), .060, 0.), "io"), (276, (V((0, 0, -.160)), V((.06, -1., .13)), 1.0, 0.), "out"), (296, (V((-.012, 0, -.172)), V((.03, -1., .07)), .66, 0.), "io"), (318, (V((.012, 0, -.180)), V((-.05, -1., .05)), .58, 0.), "io"), (354, (V((0, .01, Z5)), V((-.16, -1., .06)), .27, 0.), "io"), (379, (V((0, .01, Z5)), V((-.06, -1., .05)), .26, 0.), "lin"),
      (397, (V((0, 0, -.172)), V((0, -1., .09)), .97, 0.), "out"), (479, (V((0, 0, -.172)), V((0, -1., .09)), .95, 0.), "lin"), (520, (V((0, .02, -.180)), V((.46, -1., .20)), .86, 0.), "io"), (534, (V((0, .02, -.180)), V((.50, -1., .18)), .84, 0.), "lin"), (553, (V((0, .02, Z5 + .006)), V((.10, -1., .10)), .30, 0.), "io"), (604, (V((0, .02, Z5 + .008)), V((-.06, -1., .12)), .272, 0.), "lin"), (642, (V((0, .02, Z5 + .004)), V((-.12, -1., .10)), .30, 0.), "lin"), (649, (V((.02, .02, -.02)), V((-.02, -1., .62)), .34, 0.), "in"), (656, (V((.034, .080, 0.)), V((0, -.30, 1.)), .060, 0.), "out")]
def sec_cam(f):
    for (a, A, _), (b, B, e) in zip(SK, SK[1:]):
        if f <= b or b == 656:
            t = min(1, max(0, (f - a) / (b - a))); t = dict(io=t * t * (3 - 2 * t), lin=t, **{"in": t ** 2.2, "out": 1 - (1 - t) ** 2.6})[e]; return A[0].lerp(B[0], t), A[1].normalized().slerp(B[1].normalized(), t), exp(lerp(math.log(A[2]), math.log(B[2]), t)), lerp(A[3], B[3], t)
def apply_sec(f):
    st, R_, G_ = sec_state(f); sc["age"] = es(f, 636, 650); sc["s_vit"] = es(f, 601, 606) * (1 - es(f, 626, 636)) * (1 + .25 * sin(f * .5)); sc["s_grey"] = es(f, 626, 638)
    for nm, (X, sd) in TG.items():
        P = X.copy(); g = gapw(X[..., 2], X[..., 1], st); dm = np.exp(-(X[..., 0] / .03) ** 2) * np.clip((X[..., 2] + .05) / .05, 0, 1); P[..., 0] = sd * (X[..., 0] + g + -.0004 * st["closed"]); P[..., 2] -= dm * .006 * st["closed"]; P[..., 2] += (1 - st["closed"]) * .010 * np.exp(-((X[..., 0] - .03) / .03) ** 2) * np.clip((X[..., 2] + .05) / .05, 0, 1); P[..., 1] += .0035 * np.sin(X[..., 0] * 50 + X[..., 2] * 30) * np.clip(X[..., 0] / .05, 0, 1) * (X[..., 1] < .001); me = D.objects[nm].data; me.vertices.foreach_set("co", P.ravel()); me.update(); me.update_tag()
    rope_set(D.objects["SEC_ROPE"], range(10), st, R_); gi = [i for i in range(10) if i != 4]; rope_set(D.objects["SEC_GHOST"], gi, st, [G_[i] for i in gi]); D.objects["SEC_GHOST"].hide_render = not (419 < f < 522); sec_threads(st, f)
    g5 = float(gapw(np.array([Z5]), YS, st)[0]); bob = lambda k: .0022 * sin(f * .13 + k * 2.)
    em = es(f, 278, 294); thr = pulse(f, 298, 4, 5); ct = pulse(f, 304, 2, 5); hl = pulse(f, 322, 5, 7); out = es(f, 383, 396)        # cells crawl out of the walls, throw, catch, haul
    cell_set(0, (-g5 - .030 + .030 * em + .012 * thr - .010 * hl, -.020, Z5 + .020 + bob(0) + .02 * out), .25 + .3 * thr, lerp(.35, .80, em) * (1 - .25 * out), -.45 + .35 * thr, f >= 278); cell_set(1, (g5 + .030 - .030 * em - .008 * ct + .010 * hl, -.020, Z5 - .016 + bob(1) - .02 * out), pi - .25, lerp(.35, .80, em) * (1 - .25 * out), -.35 - .3 * ct, f >= 278)
    k3 = es(f, 556, 567); gp = pulse(f, 581, 2, 5); fall = es(f, 634, 650); cell_set(2, (.004 + .0015 * sin(f * .2), -.004 - .006 * k3, Z5 + lerp(.085, .006, k3) + bob(2) * .5 + .006 * gp - .05 * fall * (f > 634)), .1 + .05 * sin(f * .3) * (1 - sc["s_grey"]), .80 * (.6 + .4 * k3) * (1 - .12 * es(f, 566, 577) * (f < 581)), .10 + .12 * gp, f >= 553)
    # vitamin C: the bead rolls in from the right, clicks into the cell; three more run along the rope
    b0 = D.objects["BEAD0"]; t = es(f, 586, 604); c2 = D.objects["CELL2"].location; a_, b_ = V((g5 + .012, -.006, Z5 + .055)), c2 + V((.004, -.012, .002)); b0.location = a_.lerp(b_, t) + V((0, -.012 * sin(pi * t), .014 * sin(pi * t))); b0.scale = (.0075 * (1 - .35 * es(f, 604, 608)) * es(f, 584, 590) * (1 - .9 * es(f, 628, 642)) + 1e-5,) * 3; b0.hide_render = not 585 <= f < 643
    for k, (i, a) in enumerate(((3, 606), (5, 610), (2, 614), (6, 618))): o = D.objects["BEAD%d" % (k + 1)]; t = (f - a) / 13.; o.hide_render = not 0 <= t <= 1; tt = min(1, max(0, t)); o.location = (lerp(g5, -g5, tt), YS - .010, SZ[i] + .004); o.scale = (.0052 * sin(pi * min(1, max(.02, tt))) ** .4 + 1e-5,) * 3
    lv = D.objects["SEC_VIT"]; lv.location = SO + b0.location + V((0, -.02, .01)); lv.data.energy = .016 * es(f, 586, 592) * (1 + 1.6 * exp(-abs(f - 605) / 4.)) * (1 - es(f, 626, 636)); lv.hide_render = lv.data.energy < 1e-4
    T, d, dist, ro = sec_cam(f); s = V((0, 0))
    for a, k in ((415, 1.), (513, 1.), (581, .4), (604, .5), (640, 1.)):
        if f >= a and f < a + 7: s += V((cos((f - a) * 2.4 + a), sin((f - a) * 2.9 + a))) * k * exp(-(f - a) / 1.7)
    d = d.normalized(); p = SO + T + d * dist; q = aim(p, SO + T, ro); p = p + (q @ V((s.x, s.y, 0))) * dist * .004; cam(p, p - (q @ V((0, 0, 1))), 60, dist - .02, 11. if dist < .5 else 16., ro); rig = D.objects["CAM_RIG_MASTER"]; rig.rotation_quaternion = q; sc.camera.data.dof.focus_distance = dist + .02
EXTN = None
def world_set(sec):
    """show one set, hide the other"""
    for n in ("LEG", "LEG_FAR", "ARM_HAIR_S", "SHOE", "SHOE_FAR", "SOCK", "SOCK_FAR", "SHORTS", "WOUND_IN", "SUT_T_run", "GHAND", "SLEEVE", "ORANGE", "ORANGE_STEM"):
        o = D.objects.get(n)
        if o: o.hide_render = sec
    for n in SECN: D.objects[n].hide_render = not sec
    for n, e in (("SEC_FILL", 3.2), ("SEC_IN", .55), ("SEC_VIT", 0.)): D.objects[n].hide_render = not sec
    D.objects["RIM"].hide_render = sec
def apply(f):
    sec = 257 <= f <= 655; world_set(sec)
    if sec: apply_sec(f)
    else: apply_ext(f)
def sec_init():
    for o in [o for o in D.objects if o.name.startswith(("SEC_", "CELL", "BEAD"))]: D.objects.remove(o, do_unlink=True)
    m = D.materials["Suture"].copy(); m.name = "SutureS"
    for n in m.node_tree.nodes:
        if n.type == "MATH":
            for s_ in n.inputs:
                if not s_.links and abs(s_.default_value - 2 * pi / .0016) < 1: s_.default_value = 2 * pi / .016
        if n.type == "BUMP": n.inputs["Distance"].default_value *= 10
        if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Color"].default_value = (*lin("#F2E6DC"), 1.); n.inputs["Emission Strength"].default_value = .35
    sec_build()
sec_init()
