# Stitches look: real skin (polygonal creases, pores, uneven colour), torn tissue, torn collagen fibres, sky, lights.
for _p in ("w_red", "w_open", "w_white", "age", "w_holes"):
    if _p not in sc: sc[_p] = 0.
SKY_TOP = lin("#1390C4"); SKY_MID = lin("#45B2DE"); SKY_LOW = lin("#8ED3EE")
# fitted on ortho views of every fingertip (0.115 mm per px): view angle round the bone, centre x/y, half width/height (px), lean (deg)
NAIL = dict(index=(-40, 32, 0, 47, 51, 15), middle=(-40, -18, 26, 47, 55, 5), ring=(0, -30, 10, 42, 52, -5), little=(40, -25, 10, 34, 40, -8), thumb=(-60, 4, -10, 55, 54, 0))
def nail_mask():
    rg = D.objects["SRIG"]; k_ = .030 / 260
    for me in (D.objects["ARM"].data, D.meshes["ARM_BASE"]):
        co = co_of(me); nr = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3); m_ = np.zeros(len(co)); ln = np.zeros(len(co))
        for k, (an, cx, cy, hw, hh, tl) in NAIL.items():
            b = rg.data.bones[k + "3"]; m = b.matrix_local; mid = np.array(m @ V((0, b.length * .7, 0))); d = (m.to_3x3() @ V((-sin(R(an)), 0, cos(R(an))))).normalized(); y = (m.to_3x3() @ V((0, 1, 0))).normalized(); x = y.cross(d)
            q = co - mid; px = q @ np.array(x) / k_ - cx; py = q @ np.array(y) / k_ - cy; c_, s_ = cos(R(tl)), sin(R(tl)); ax_, ay_ = px * c_ - py * s_, px * s_ + py * c_
            e = (np.abs(ax_ / hw) ** 3. + np.abs(ay_ / hh) ** 3.) ** (1 / 3.); a = np.clip((1.10 - e) / .16, 0, 1) * (nr @ np.array(d) > .15) * (np.linalg.norm(q, axis=1) < .016); up = a > m_; m_[up] = a[up]; ln[up] = np.clip((ay_[up] + hh) / (2 * hh), 0, 1)
        attrf(me, "nail", m_); attrf(me, "nail_y", ln)
def skin_material():
    s = NT(mat_replace("SkinS")); P = s.attr("rest_co", "Vector"); ax = (W_ - E_).normalized()
    wu, wv = s.attr("wu"), s.attr("wv"); av = s.f("ABSOLUTE", wv)
    # arm-aligned coordinates: x along the arm. Skin cells are wider across the arm than along it.
    q = V((0, -1, 0)); q = (q - ax * q.dot(ax)).normalized(); w_ = ax.cross(q)
    X = s.vf("DOT_PRODUCT", P, tuple(ax)); Y = s.vf("DOT_PRODUCT", P, tuple(q)); Z = s.vf("DOT_PRODUCT", P, tuple(w_)); A = s.comb(X, Y, Z)
    warp = s.n("ShaderNodeTexNoise"); s.put(warp.inputs["Vector"], A); s.put(warp.inputs["Scale"], 380.); s.put(warp.inputs["Detail"], 2.)
    Aw = s.vf("ADD", A, s.vf("SCALE", s.vf("SUBTRACT", warp.outputs["Color"], (.5, .5, .5)), sc=.0011))
    # --- relief: primary creases (about 1 mm polygons), secondary creases, pores, soft lumps
    e1 = s.vor(s.mp(Aw, sc=(1050., 720., 720.)), 1., "DISTANCE_TO_EDGE"); e2 = s.vor(s.mp(Aw, sc=(2300., 1900., 1900.)), 1., "DISTANCE_TO_EDGE")
    cr1 = s.mr(e1, 0., .13, 1., 0., True); cr2 = s.mr(e2, 0., .16, 1., 0., True); reg = s.mr(s.noise(A, 45., 3, .6), .35, .65, .30, .85, True)
    cr1 = s.f("MULTIPLY", cr1, reg); cell = s.mr(e1, 0., .45, 0., 1., True)
    pd = s.vor(Aw, 620., "F1"); pore = s.mr(pd, .03, .16, 1., 0., True); lump = s.noise(A, 190., 4, .55); fine = s.noise(A, 5200., 2, .5)
    h = s.f("ADD", s.f("MULTIPLY", cr1, -1.), s.f("MULTIPLY", cr2, -.38)); h = s.f("ADD", h, s.f("MULTIPLY", cell, .35)); h = s.f("ADD", h, s.f("MULTIPLY", pore, -.8)); h = s.f("ADD", h, s.f("MULTIPLY", lump, .9)); h = s.f("ADD", h, s.f("MULTIPLY", fine, .12))
    big = s.noise(A, 95., 5, .60); mid = s.noise(s.vf("ADD", A, (1.7, 4.1, .3)), 420., 4, .62); gd = s.vor(s.vf("ADD", A, (.5, .2, .9)), 330., "F1"); goose = s.f("MULTIPLY", s.mr(gd, .05, .40, 1., 0., True), s.mr(big, .40, .62, .25, 1., True))
    grain = s.noise(s.mp(Aw, sc=(260., 1500., 1500.)), 1., 3, .6); h = s.f("ADD", h, s.f("ADD", s.f("MULTIPLY", big, 8.0), s.f("ADD", s.f("MULTIPLY", mid, 2.9), s.f("ADD", s.f("MULTIPLY", goose, .30), s.f("MULTIPLY", grain, .7)))))
    age = s.prop("age"); fold = s.noise(s.mp(Aw, sc=(150., 34., 34.)), 1., 4, .6); wr = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", fold, .5)), 0., .07, 1., 0., True); h = s.f("ADD", h, s.f("MULTIPLY", s.f("MULTIPLY", wr, age), -3.2))
    # stretched smooth where the wound pulls (blanched band)
    white = s.f("MULTIPLY", s.prop("w_white"), s.f("MULTIPLY", s.mr(av, 1.5, 11., 1., 0., True), s.mr(s.f("ABSOLUTE", wu), 37., 49., 1., 0., True)))
    nrm = s.bump(h, s.f("SUBTRACT", .72, s.f("MULTIPLY", white, .35)), .00020)
    # --- colour: melanin + blood at several scales
    base, warm, pale, tan = lin("#D29472"), lin("#C66E54"), lin("#E3B18C"), lin("#AB6B4A")
    n1 = s.noise(A, 11., 4, .62); n2 = s.noise(s.vf("ADD", A, (3., 1., 2.)), 46., 5, .62); n3 = s.noise(A, 230., 4, .6)
    c = s.mix(s.f("MULTIPLY", s.mr(n1, .40, .70, 0, 1, True), .50), base, warm); c = s.mix(s.f("MULTIPLY", s.mr(n2, .42, .72, 0, 1, True), .42), c, pale)
    c = s.mix(s.f("MULTIPLY", s.mr(n3, .44, .78, 0, 1, True), .26), c, tan)
    n4 = s.noise(s.vf("ADD", A, (5., 2., 7.)), 640., 3, .6); c = s.mix(s.f("MULTIPLY", s.mr(n4, .54, .74, 0, 1, True), .30), c, lin("#B8604A")); c = s.mix(s.f("MULTIPLY", s.mr(goose, .55, .95, 0, 1, True), .05), c, lin("#B0604A"))
    fr = s.vor(A, 175., "F1"); fc = s.rgb(s.vor(A, 175., "F1", 1., "Color")); fk = s.f("MULTIPLY", s.f("MULTIPLY", s.mr(fr, .10, .03, 0, 1, True), s.f("GREATER_THAN", fc[0], .965)), s.mr(fc[1], 0, 1, .15, .45))
    c = s.mix(fk, c, lin("#8A5236")); c = s.mix(s.f("MULTIPLY", pore, .30), c, lin("#A4604A")); c = s.mix(s.f("MULTIPLY", cr1, .24), c, lin("#B06C55"))
    # knuckles, finger tips and the palm carry more blood
    hd = s.mr(X, (W_.dot(ax)) + .03, (W_.dot(ax)) + .10, 0., 1., True); c = s.mix(s.f("MULTIPLY", hd, s.mr(n2, .35, .7, .10, .42)), c, lin("#CF6F5C"))
    vw = s.noise(s.mp(A, sc=(9., 42., 42.)), 1., 3, .5, dist=.7); vl = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", vw, .5)), 0., .075, 1., 0., True); c = s.mix(s.f("MULTIPLY", s.f("MULTIPLY", vl, s.mr(s.noise(A, 8., 2), .48, .62, 0, 1, True)), .20), c, lin("#A58A80"))
    # --- wound: angry margin, suture holes, raw torn rim
    inu = s.mr(s.f("ABSOLUTE", wu), 41., 51., 1., 0., True); red = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_red"), inu), s.mr(s.f("ADD", av, s.f("MULTIPLY", s.f("SUBTRACT", s.noise(A, 260., 4, .65), .5), 7.)), .4, 8.5, 1., 0., True))
    c = s.mix(s.f("MULTIPLY", red, .74), c, lin("#B93A35")); hole = None
    for k in ST_U:
        for sg in (-1, 1):
            d = s.vf("LENGTH", s.comb(s.f("SUBTRACT", wu, k * 1000 + .5 * sg), s.f("SUBTRACT", wv, 5.6 * sg), 0)); hole = d if hole is None else s.f("MINIMUM", hole, d)
    hl = s.prop("w_holes"); c = s.mix(s.f("MULTIPLY", hl, s.f("MULTIPLY", s.mr(hole, .7, 3.6, 1., 0., True), .72)), c, lin("#A9302D")); c = s.mix(s.f("MULTIPLY", hl, s.mr(hole, .48, .85, 1., 0., True)), c, lin("#4A0E10"))
    h2 = s.f("MULTIPLY", hl, s.mr(hole, .3, 1.2, -1., 0., True)); nrm = s.bump(h2, .8, .0005, nrm)
    c = s.mix(s.f("MULTIPLY", white, .62), c, lin("#EBCDB8"))
    rim = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_open"), s.mr(av, .12, .75, 1., 0., True)), s.f("LESS_THAN", s.f("ABSOLUTE", wu), 44.)); c = s.mix(s.f("MULTIPLY", rim, .9), c, lin("#A8322E"))
    spot = s.mr(s.noise(A, 120., 2, .5), .60, .68, 0, 1, True); c = s.mix(s.f("MULTIPLY", s.f("MULTIPLY", spot, age), .55), c, lin("#8A5A3A"))
    ro = s.f("ADD", s.mr(s.noise(A, 70., 4, .6), .3, .7, .36, .54), s.f("MULTIPLY", s.f("ADD", cr1, pore), .14)); ro = s.f("SUBTRACT", ro, s.f("MULTIPLY", rim, .22)); ro = s.f("SUBTRACT", ro, s.f("MULTIPLY", white, .08))
    nl, ny = s.attr("nail"), s.attr("nail_y"); nl = s.mr(nl, .25, .75, 0, 1, True); nc = s.mix(s.mr(ny, .02, .22, .65, 0., True), lin("#DDA08C"), lin("#EFD3C4")); nc = s.mix(s.mr(ny, .93, .98, 0., .7, True), nc, lin("#EADBC8")); c = s.mix(nl, c, nc); ro = s.f("ADD", s.f("MULTIPLY", ro, s.f("SUBTRACT", 1., nl)), s.f("MULTIPLY", nl, .24))
    edge = s.f("MULTIPLY", s.mr(s.attr("nail"), .02, .3, 0, 1, True), s.mr(s.attr("nail"), .3, .7, 1, 0, True)); c = s.mix(s.f("MULTIPLY", edge, .45), c, lin("#9C5546")); geo = s.n("ShaderNodeNewGeometry").outputs["Normal"]; mx = s.n("ShaderNodeMix", data_type="VECTOR"); s.put(mx.inputs[0], nl); s.put(mx.inputs[4], nrm); s.put(mx.inputs[5], geo); nrm = mx.outputs[1]
    sh = s.bsdf(col=c, rough=ro, nrm=nrm, sss=.60, sssr=.0020, spec=.50, coat=s.f("MULTIPLY", rim, .5), coatr=.15); b = sh.node; b.inputs["Subsurface Radius"].default_value = (1., .34, .18)
    m = s.fin(sh); me = D.objects["ARM"].data; me.materials.clear(); me.materials.append(m); b_ = D.meshes["ARM_BASE"]; b_.materials.clear(); b_.materials.append(m); return m

def tissue_material():
    s = NT(mat_replace("TissueS")); d, du, ds, lob, lid = (s.attr(k) for k in ("depth", "du", "ds", "lob", "lobid")); P = s.comb(du, ds, s.f("MULTIPLY", d, .8))
    n = s.noise(P, .55, 5, .62); n2 = s.noise(P, 2.6, 4, .6); dd = s.f("ADD", d, s.f("ADD", s.f("MULTIPLY", s.f("SUBTRACT", n, .5), 1.5), s.f("MULTIPLY", s.f("SUBTRACT", n2, .5), .7)))
    epi = lin("#C98268"); derm = s.mix(s.mr(n2, .42, .75, 0, 1, True), lin("#E9BDAE"), lin("#CF6A60")); derm = s.mix(s.f("MULTIPLY", s.mr(s.noise(s.comb(s.f("MULTIPLY", du, 1.2), s.f("MULTIPLY", d, 7.), ds), 1., 3, .6), .45, .7, 0, 1, True), .5), derm, lin("#F0CDBE"))
    fat = s.mix(lid, lin("#E39A3A"), lin("#F0BE5E")); fat = s.mix(s.mr(lob, .05, .70, 1., 0., True), fat, lin("#B23A26")); fat = s.mix(s.f("MULTIPLY", s.mr(n, .40, .66, 0, 1, True), .80), fat, lin("#C23B30")); fat = s.mix(s.f("MULTIPLY", s.mr(s.noise(P, 1.3, 4, .65), .56, .70, 0, 1, True), .55), fat, lin("#EBC9B4"))
    fib = s.noise(s.comb(s.f("MULTIPLY", du, .9), s.f("MULTIPLY", ds, 1.6), 0.), 1., 5, .62); mus = s.mix(s.mr(fib, .3, .72), lin("#8C1518"), lin("#CC3F38")); mus = s.mix(s.f("MULTIPLY", s.mr(n2, .55, .75, 0, 1, True), .35), mus, lin("#DE8B7C"))
    c = s.mix(s.mr(d, .12, .4), epi, derm); c = s.mix(s.mr(dd, 2.75, 3.2, 0, 1, True), c, fat); c = s.mix(s.mr(dd, 7.4, 8.4, 0, 1, True), c, mus)
    ao = s.n("ShaderNodeAmbientOcclusion"); ao.samples = 8; s.put(ao.inputs["Distance"], .004); c = s.mix(s.f("MULTIPLY", s.f("SUBTRACT", 1., ao.outputs["AO"]), .55), c, lin("#4A0B0B"))
    hb = s.f("ADD", s.f("MULTIPLY", n2, .7), s.f("MULTIPLY", fib, s.mr(dd, 6.5, 7.5))); wet = s.mr(s.noise(P, 1.1, 3, .6), .35, .65, .10, .34)
    sh = s.bsdf(col=c, rough=s.f("ADD", wet, .22), nrm=s.bump(hb, .35, .0004), sss=.5, sssr=.0025, spec=.45, coat=.55, coatr=wet); sh.node.inputs["Subsurface Radius"].default_value = (1., .35, .2); return s.fin(sh)

def fibre_material():
    s = NT(mat_replace("CollagenTorn")); t, i_ = s.attr("ft"), s.attr("fid"); c = s.mix(i_, lin("#F0DDB8"), lin("#F8ECD2")); c = s.mix(s.mr(t, .0, .35, .75, 0., True), c, lin("#C4564A")); c = s.mix(s.f("MULTIPLY", s.mr(t, .82, 1.), .45), c, lin("#C9544A"))
    st = s.noise(s.comb(s.f("MULTIPLY", t, 3.), s.f("MULTIPLY", s.attr("fa"), 14.), s.f("MULTIPLY", i_, 90.)), 1., 2); sh = s.bsdf(col=c, rough=.34, nrm=s.bump(st, .3, .0001), sss=.5, sssr=.0012, spec=.5, coat=.35, coatr=.2); return s.fin(sh)
# torn collagen: each strand is rooted in a wall, and frays into two or three ends
FB_N, FB_K, FB_R = 48, 16, 8
def fibre_layout():
    rg = np.random.default_rng(31); o = []
    for b in range(FB_N // 3 + 1):
        u = rg.uniform(-.039, .039); side = rg.choice([-1, 1]); dp = rg.uniform(.10, .30); L = rg.uniform(.006, .0125); dr = rg.normal(0, .30); up = rg.uniform(.10, .60)
        for k in range(3): o.append((u + rg.normal(0, .0003), side, dp + rg.normal(0, .006), L * rg.uniform(.6, 1.1), dr + rg.normal(0, .20), up + rg.normal(0, .18), rg.uniform(.00030, .00052), rg.uniform(0, 6.28), rg.uniform()))
    return np.array(o[:FB_N])
def fibres_build():
    old = D.objects.get("TORN_FIBRES")
    if old: D.objects.remove(old, do_unlink=True)
    nv = FB_K * FB_R; f = []
    for i in range(FB_N):
        for k in range(FB_K - 1):
            for j in range(FB_R): a = i * nv + k * FB_R; f.append((a + j, a + (j + 1) % FB_R, a + FB_R + (j + 1) % FB_R, a + FB_R + j))
        a = i * nv + (FB_K - 1) * FB_R; f.append(tuple(a + j for j in range(FB_R)))
    ob = mesh("TORN_FIBRES", np.zeros((FB_N * nv, 3)), f, fibre_material(), "02_Wound"); lay = fibre_layout(); tt = np.linspace(0, 1, FB_K)
    attrf(ob.data, "ft", np.tile(np.repeat(tt, FB_R), FB_N)); attrf(ob.data, "fid", np.repeat(lay[:, 8], nv)); attrf(ob.data, "fa", np.tile(np.tile(np.arange(FB_R) / FB_R, FB_K), FB_N))
    ob.parent = D.objects["SRIG"]; ob.matrix_parent_inverse = M.Identity(4); return ob, lay
def fibres_set(w, st, t=0., grid=None):
    """t: seconds, for the sway"""
    g, d = interior_grid(st, w.hm) if grid is None else grid; lay = w.fib; tt = np.linspace(0, 1, FB_K); C = np.zeros((FB_N, FB_K, 3)); rad = np.zeros((FB_N, FB_K))
    for i, (u, sd, dp, L, dr, up, r_, ph, _) in enumerate(lay):
        iu = int(np.clip((u + HL) / (2 * HL) * (NU - 1), 1, NU - 2)); js = int(np.clip((dp * .5 if sd < 0 else 1 - dp * .5) * (NS - 1), 1, NS - 2)); p = g[iu, js]; wd = g[iu, -1, 1] - g[iu, 0, 1]; op = np.clip(wd / .012, 0, 1) * (u < st["front"])
        di = np.array([dr + .10 * np.sin(t * 5.1 + ph), -sd, up + .12 * np.sin(t * 6.3 + ph * 2)]); di /= np.linalg.norm(di); l = min(L, wd * .62) * op; sg = np.array([np.sin(ph), 0, np.cos(ph)]) * .16
        C[i] = p + np.outer(tt * l, di) + np.outer(np.sin(tt * 5.5 + ph) * tt * l, sg) - np.outer(tt ** 2 * l * .30, (0, 0, 1.)) - di * .0004; rad[i] = r_ * (1.25 - .25 * np.clip(tt / .2, 0, 1) - .78 * tt ** 1.6) * (op > .02)
    T = np.gradient(C, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-12; n1 = np.cross(T, (0.1, .2, 1.)); n1 /= np.linalg.norm(n1, axis=2, keepdims=True) + 1e-12; n2 = np.cross(T, n1); a = np.arange(FB_R) / FB_R * 2 * np.pi
    vv = C[:, :, None] + (n1[:, :, None] * np.cos(a)[None, None, :, None] + n2[:, :, None] * np.sin(a)[None, None, :, None]) * rad[:, :, None, None]
    ob = D.objects["TORN_FIBRES"]; ob.data.vertices.foreach_set("co", to_rest(w, vv.reshape(-1, 3)).ravel()); ob.data.update(); ob.hide_render = ob.hide_viewport = st["amp"] < .05

def sky_world():
    w = NT("SKY_S", "WORLD"); win = w.tc("Window"); x, y = w.sep(win)[0], w.sep(win)[1]; g = w.ramp(y, [(0., (*SKY_LOW, 1)), (.45, (*SKY_MID, 1)), (1., (*SKY_TOP, 1))])
    rad = w.vf("LENGTH", w.vf("SUBTRACT", w.comb(x, w.f("MULTIPLY", y, 1.78), 0), w.comb(.5, .95, 0))); g = w.mix(w.mr(rad, 0., 1.1, .10, 0., True), g, (1, 1, 1), "SCREEN"); g = w.mix(w.mr(rad, .6, 1.4, 0., .22, True), g, lin("#0A4F86"), "MULTIPLY")
    cl = w.noise(w.comb(x, w.f("MULTIPLY", y, 1.8), 0), 3.2, 6, .62); g = w.mix(w.f("MULTIPLY", w.mr(cl, .38, .75, 0, 1, True), .09), g, (1, 1, 1), "SCREEN")
    cam_ = w.n("ShaderNodeLightPath").outputs["Is Camera Ray"]; b1 = w.n("ShaderNodeBackground"); w.put(b1.inputs[0], g); w.put(b1.inputs[1], 2 ** -EXPO)
    nz = w.sep(w.tc("Generated"))[2]; dome = w.ramp(w.mr(nz, -1, 1), [(0., (*lin("#C8A898"), 1)), (.5, (*lin("#C9D6DE"), 1)), (1., (*lin("#9FCFEA"), 1))]); b2 = w.n("ShaderNodeBackground"); w.put(b2.inputs[0], dome); w.put(b2.inputs[1], .42)
    w.t.links.new(w.mixs(cam_, b2.outputs[0], b1.outputs[0]), w.out.inputs[0]); sc.world = w.m
SUN = dict(az=-82., el=31., e=12.5, soft=1.0, k=5200)
KEYS = dict(FILL=((.55, -.80, .12), 3.), RIM=((.66, .40, .30), 46.), KICK=((-.70, .42, -.10), 6.))
def studio_lights():
    E = V((-.04, 0, -.05)); k = KEYS; a, e = R(SUN["az"]), R(SUN["el"]); d = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
    if D.objects.get("KEY"): D.objects["KEY"].hide_render = True; D.objects["KEY"].data.energy = 0
    light("SUN", "SUN", E + d, SUN["e"], kelvin(SUN["k"]), SUN["soft"], aim_at=E); light("FILL", "AREA", E + V(k["FILL"][0]), k["FILL"][1], kelvin(8000), .9, aim_at=E, shadow=False)
    light("RIM", "AREA", E + V(k["RIM"][0]), k["RIM"][1], kelvin(9000), .35, aim_at=E); light("KICK", "AREA", E + V(k["KICK"][0]), k["KICK"][1], kelvin(6500), .4, aim_at=E)
def clean_orange():
    o = D.objects["ORANGE"]; m = o.active_material; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Subsurface Weight"].default_value = .25; b.inputs["Subsurface Scale"].default_value = .003; b.inputs["Coat Weight"].default_value = .12; b.inputs["Coat Roughness"].default_value = .28
def look_all(w):
    setup_scene(); nail_mask(); skin_material(); t = tissue_material(); wi = D.objects["WOUND_IN"].data; wi.materials.clear(); wi.materials.append(t); _, w.fib = fibres_build(); copy_fib_weights(w); sky_world(); studio_lights(); clean_orange()
def copy_fib_weights(w):
    ob = D.objects["TORN_FIBRES"]; p = to_rest(w, np.stack([w.fib[:, 0], w.fib[:, 1] * .004, np.zeros(FB_N)], -1)); copy_weights(ob, np.repeat(p, FB_K * FB_R, 0)); md = ob.modifiers.new("Armature", "ARMATURE"); md.object = D.objects["SRIG"]; md.use_deform_preserve_volume = True
print("look loaded")
