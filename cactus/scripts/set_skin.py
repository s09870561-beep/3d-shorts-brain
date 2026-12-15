# S03 set K: side slice through palm skin at spine scale (spine drawn 4x life, so the layers are 4x too).
# Cut face at local y = 0 faces -Y (the Witness camera). exec in the cactus namespace after spine.py / barbs.py.
KO = V((3.0, 0.0, 0.30))                       # set origin = where the spine enters the skin (rest surface)
EPI, DERM = .0028, .0113                       # epidermis bottom, dermis bottom (depth below the surface, m)
K_TILT = 9.                                    # spine lean (deg, in the cut plane)
K_EMB = .0125                                  # spine length inside the skin (tip just into the fat)
K_AXY = -.0003                                 # spine axis just in front of the cut plane: the whole spine reads, half-buried in the face

def k_surf(x, y):
    return -1.8 * x * x - 4.0 * y * y

def _warp(n, lo, hi, k):
    t = np.linspace(-1, 1, n); s = np.sinh(k * t) / np.sinh(k); return np.where(s < 0, s * -lo, s * hi)

def skin_slice_material():
    s = NT(mat_replace("SkinSlice"))
    P = s.tc("Object"); x, y, z = s.sep(P)
    dep = s.attr("dep"); cut = s.attr("cut"); crw = s.attr("crw"); chan = s.attr("chan")
    # --- cut face strata (dep = rest depth below the skin surface)
    wav = s.f("MULTIPLY", s.f("SINE", s.f("MULTIPLY", x, 950.)), .00055)                     # rete ridges on the epidermis/dermis line
    n1 = s.noise(P, 260., 4, .6); n2 = s.noise(P, 900., 3, .55)
    d2 = s.f("ADD", s.f("ADD", dep, wav), s.f("MULTIPLY", s.f("SUBTRACT", n1, .5), .0012))
    strat = s.ramp(s.f("DIVIDE", d2, .04), [
        (0.000, (*lin("#EAC9B0"), 1)), (.018, (*lin("#E0A894"), 1)),                       # stratum corneum -> living epidermis
        (EPI / .04 - .004, (*lin("#D58C80"), 1)), (EPI / .04 + .006, (*lin("#C8505C"), 1)), # papillary dermis
        (.20, (*lin("#B43C4A"), 1)), (DERM / .04 - .012, (*lin("#A8343F"), 1)),            # reticular dermis
        (DERM / .04 + .010, (*lin("#F0CC74"), 1)), (1., (*lin("#E0B05A"), 1))])            # fat
    fib = s.noise(s.mp(P, sc=(1., 1., 4.)), 700., 3, .6)                                    # collagen streaks in the dermis
    indm = s.f("MULTIPLY", s.mr(d2, EPI, EPI + .001, 0, 1, True), s.mr(d2, DERM - .001, DERM, 1, 0, True))
    strat = s.mix(s.f("MULTIPLY", s.f("MULTIPLY", s.mr(fib, .45, .7), indm), .35), strat, lin("#8E2633"))
    lp = s.vf("ADD", P, s.vf("SCALE", s.noise(P, 180., 2, out=1), sc=.0015))
    lob = s.vor(lp, 230., "DISTANCE_TO_EDGE")                                                # fat lobules: septa lines
    dome = s.vor(lp, 230., "F1")                                                             # ... and a dome per lobule (bubbly fat)
    infat = s.mr(d2, DERM, DERM + .0015, 0, 1, True)
    strat = s.mix(s.f("MULTIPLY", s.mr(dome, .15, .65, 0, 1, True), s.f("MULTIPLY", infat, .45)), strat, lin("#C98E3C"))
    strat = s.mix(s.f("MULTIPLY", s.mr(lob, .0, .05, 1, 0, True), s.f("MULTIPLY", infat, .8)), strat, lin("#C2703A"))
    s.fat_h = s.f("MULTIPLY", s.f("SUBTRACT", 1., s.f("MULTIPLY", dome, dome)), infat)
    ves = s.vor(s.mp(P, sc=(1., 1., 2.2)), 140., "F1")                                      # a few vessels, dermis only
    strat = s.mix(s.f("MULTIPLY", s.mr(ves, .0, .07, 1, 0, True), s.f("MULTIPLY", indm, .8)), strat, lin("#6E1420"))
    strat = s.mix(s.f("MULTIPLY", chan, s.prop("k_channel")), strat, lin("#5A0F18"))      # empty wound channel after the rip
    # --- top: palm skin with ridges, pores; crater shows raw dermis after the rip
    rp = s.vf("ADD", P, s.vf("SCALE", s.noise(P, 40., 2, out=1), sc=.004))
    ridge = s.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X"); s.put(ridge.inputs["Vector"], s.mp(rp, rot=(0, 0, R(28)))); s.put(ridge.inputs["Scale"], 420.); s.put(ridge.inputs["Distortion"], 3.); s.put(ridge.inputs["Detail"], 2.)
    rg = ridge.outputs["Fac"]
    top = s.mix(s.mr(n1, .3, .7), lin("#D89884"), lin("#E3AE98"))
    top = s.mix(s.f("MULTIPLY", s.mr(rg, .3, .9), .18), top, lin("#C47C6C"))
    crat = s.f("MULTIPLY", crw, s.prop("k_crater"))
    top = s.mix(s.mr(crat, .15, .6, 0, 1, True), top, lin("#B03442"))
    top = s.mix(s.mr(crat, .6, .95, 0, 1, True), top, lin("#7A1824"))
    c = s.mix(cut, top, strat)
    rough = s.mix(cut, s.mr(rg, 0, 1, .42, .58), s.mr(n2, 0, 1, .30, .42))
    rough = s.mix(s.mr(crat, .1, .4, 0, 1, True), rough, (.22, .22, .22))
    h = s.f("ADD", s.f("MULTIPLY", s.f("SUBTRACT", 1., cut), s.f("MULTIPLY", rg, .6)), s.f("MULTIPLY", n2, .4))
    h = s.f("ADD", h, s.f("MULTIPLY", s.f("MULTIPLY", s.fat_h, cut), 2.2))
    sh = s.bsdf(col=c, rough=s.rgb(rough)[0], nrm=s.bump(h, .35, .00025), sss=.55, sssr=.0025, spec=.5, coat=s.f("ADD", .12, s.f("MULTIPLY", cut, .3)), coatr=.2)
    sh.node.inputs["Subsurface Radius"].default_value = (1., .35, .2)
    return s.fin(sh)

def build_skin_slice():
    old = D.objects.get("SKIN_SLICE")
    if old: D.objects.remove(old, do_unlink=True)
    gx = _warp(171, -.075, .075, 2.4); gy = np.linspace(0, .09, 70) ** 1.0
    gy = .09 * (np.linspace(0, 1, 70) ** 1.6)
    X, Y = np.meshgrid(gx, gy); Z = k_surf(X, Y)
    top = np.stack([X, Y, Z], -1).reshape(-1, 3); nx, ny = len(gx), len(gy)
    F = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; F.append((a, a + 1, a + nx + 1, a + nx))
    # cut face (separate verts along the top edge: hard corner)
    zb = -.075; gz = 1. - (np.linspace(0, 1, 80) ** 1.7)                 # 1 at the surface -> 0 at the bottom, fine near the skin
    off = len(top); cutv = []
    for k, t in enumerate(gz):
        for i, x in enumerate(gx):
            zs = k_surf(x, 0.); cutv.append((x, 0., zb + (zs - zb) * t))
    cutv = np.array(cutv); nz = len(gz)
    for k in range(nz - 1):
        for i in range(nx - 1):
            a = off + k * nx + i; F.append((a, a + nx, a + nx + 1, a + 1))
    Vt = np.vstack([top, cutv])
    m = D.materials.get("SkinSlice") or skin_slice_material()
    o = mesh("SKIN_SLICE", Vt + np.array(KO), F, m, "02_Slice")
    o.data.transform(M.Translation(-KO)); o.location = KO
    nt = len(top); ncut = len(cutv)
    isc = np.r_[np.zeros(nt), np.ones(ncut)]
    dep = np.r_[np.zeros(nt), k_surf(cutv[:, 0], 0.) - cutv[:, 2]]
    sm = np.ones(len(o.data.polygons), bool); sm[(nx - 1) * (ny - 1):] = False   # flat cut face, smooth skin
    o.data.polygons.foreach_set("use_smooth", sm)
    attrf(o.data, "cut", isc); attrf(o.data, "dep", dep)
    # static weights used by the animation
    ax_x = lambda z: -np.tan(np.radians(K_TILT)) * z                    # spine axis x at depth z (local; leans right going up)
    r_top = np.hypot(Vt[:, 0] - ax_x(Vt[:, 2]), Vt[:, 1])
    attrf(o.data, "crw", np.exp(-(r_top / .0045) ** 2) * (isc < .5))
    zz = Vt[:, 2]; along = np.clip(-zz / K_EMB, 0, 1.15)
    chan = np.exp(-((Vt[:, 0] - ax_x(zz)) / .0022) ** 2) * (isc > .5) * (zz < 0) * (zz > -K_EMB * np.cos(np.radians(K_TILT)) - .001)
    attrf(o.data, "chan", chan)
    co = Vt.copy()
    bpy.app.driver_namespace.setdefault("cactus_k", {})["rest"] = co
    bpy.app.driver_namespace["cactus_k"]["isc"] = isc
    bpy.app.driver_namespace["cactus_k"]["dep"] = dep
    return o

def k_lights():
    E = KO + V((0, 0, .01))
    light("KEY_K", "AREA", E + V((-.32, -.40, .42)), 22., kelvin(5000), .45, aim_at=E)
    light("FILL_K", "AREA", E + V((.45, -.32, -.02)), 4.0, kelvin(8000), .6, aim_at=E, shadow=False)
    light("RIM_K", "AREA", E + V((.20, .40, .25)), 14., kelvin(9000), .25, aim_at=E)

# ---------------------------------------------------------------- snap pieces + rip coat
def add_clip(m, prop, keep_above):
    """Mix the material's surface with Transparent where object-z is on the wrong side of scene[prop]."""
    t = m.node_tree; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    if not out.inputs[0].links: return
    src = out.inputs[0].links[0].from_socket
    if src.node.type == "MIX_SHADER" and src.node.label == "clip": return
    s = NT.__new__(NT); s.m = m; s.t = t; s.out = out
    z = s.sep(s.tc("Object"))[2]
    keep = s.f("GREATER_THAN", z, s.prop(prop)) if keep_above else s.f("LESS_THAN", z, s.prop(prop))
    mx = s.n("ShaderNodeMixShader"); mx.label = "clip"
    s.put(mx.inputs[0], keep); t.links.new(s.transp(), mx.inputs[1]); t.links.new(src, mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs[0])

def copy_mat(name, new):
    m = D.materials[name].copy(); old = D.materials.get(new)
    if old: old.name = new + "_old"
    m.name = new; return m

def _break_cap(name, r, up, seed):
    rng = np.random.default_rng(seed); n = 14
    v = [(0., 0., .0009 * up)]
    for i in range(n):
        a = 2 * math.pi * i / n; j = rng.uniform(-.0006, .0010) * up
        v.append((r * math.cos(a), r * math.sin(a), j))
    f = [(0, 1 + i, 1 + (i + 1) % n) if up > 0 else (0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    if not D.materials.get("SpineBreak"):
        s = NT("SpineBreak"); P = s.tc("Object")
        s.fin(s.bsdf(col=s.mix(s.noise(P, 4000., 2), lin("#D8B47E"), lin("#B98A4E")), rough=.7, nrm=s.bump(s.noise(P, 6000., 3), .5, .0001)))
    old = D.objects.get(name)
    if old: D.objects.remove(old, do_unlink=True)
    return mesh(name, v, f, D.materials["SpineBreak"], "03_Spines", smooth=False)

def build_snap_parts():
    sp = D.objects["SPINE_HERO"]; bb = D.objects["BARBS_HERO"]
    zb = K_EMB                                                     # break at the skin line (spine local z)
    for m_, prop, above in (("Spine", "clip_lo", True), ("Barb", "clip_lo", True)):
        add_clip(D.materials[m_], prop, above)
    sc["clip_lo"] = -1.; sc["clip_hi"] = -1.
    ms = copy_mat("Spine", "Spine_Stub"); mb = copy_mat("Barb", "Barb_Stub")
    for m_ in (ms, mb):                                            # flip the clip: the stub keeps z < clip_hi
        g = next(n for n in m_.node_tree.nodes if n.type == "MATH" and n.operation == "GREATER_THAN" and n.outputs[0].links and n.outputs[0].links[0].to_node.label == "clip")
        g.operation = "LESS_THAN"
        a = next(n for n in m_.node_tree.nodes if n.type == "ATTRIBUTE" and n.attribute_name == "clip_lo"); a.attribute_name = "clip_hi"
    # stub glow: peach rim on the stub only (prop stub_glow)
    t = ms.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    s = NT.__new__(NT); s.m = ms; s.t = t
    fr = s.n("ShaderNodeLayerWeight"); s.put(fr.inputs[0], .35)
    s.put(b.inputs["Emission Color"], lin("#FFA060"))
    s.put(b.inputs["Emission Strength"], s.f("MULTIPLY", s.f("ADD", .25, fr.outputs["Facing"]), s.f("MULTIPLY", s.prop("stub_glow"), 6.)))
    for nm, src, mat in (("STUB_SPINE", sp, ms), ("STUB_BARBS", bb, mb)):
        old = D.objects.get(nm)
        if old: D.objects.remove(old, do_unlink=True)
        o = D.objects.new(nm, src.data.copy()); link(o, "03_Spines"); o.data.materials.clear(); o.data.materials.append(mat)
    D.objects["STUB_BARBS"].parent = D.objects["STUB_SPINE"]
    # outline shell on the stub (Solidify, flipped normals, back faces culled)
    st = D.objects["STUB_SPINE"]
    if not D.materials.get("StubOutline"):
        s = NT("StubOutline"); m_ = s.fin(s.mixs(s.f("LESS_THAN", s.sep(s.tc("Object"))[2], s.prop("clip_hi")), s.transp(), s.emis(lin("#F5B88A"), s.f("MULTIPLY", s.prop("stub_glow"), 9.))))
        m_.use_backface_culling = True
    st.data.materials.append(D.materials["StubOutline"])
    so = st.modifiers.new("Outline", "SOLIDIFY"); so.thickness = .00075; so.offset = 1.; so.use_flip_normals = True; so.material_offset = 1; so.use_rim = False
    r = SPINE_R * (zb / SPINE_L) ** .62
    c1 = _break_cap("BREAK_TOP", r, -1, 4); c1.parent = sp; c1.location = (SPINE_BEND * math.sin(math.pi * zb / SPINE_L), 0, zb)
    c2 = _break_cap("BREAK_STUB", r, 1, 9); c2.parent = st; c2.location = (SPINE_BEND * math.sin(math.pi * zb / SPINE_L), 0, zb)
    return st

def build_coat():
    """Ragged red tissue the barbs tear out (worn by the spine after the rip). Spine local coords."""
    old = D.objects.get("TISSUE_COAT")
    if old: D.objects.remove(old, do_unlink=True)
    rng = np.random.default_rng(12); ns_, nr = 40, 22; H_ = K_EMB + .0016
    v = []
    for i in range(ns_ + 1):
        z = H_ * i / ns_; t = z / SPINE_L
        r0 = SPINE_R * max(t, 1e-3) ** .62
        for j in range(nr):
            a = 2 * math.pi * j / nr
            k = .0011 + .0009 * math.sin(3 * a + 5 * z / H_) + .0005 * rng.standard_normal()
            k *= min(1., z / .002 + .25) * (1. - .55 * max(0., (z - .75 * H_) / (.25 * H_)))   # thin at the tip, ragged collar on top
            if i == ns_: k *= rng.uniform(.3, 1.4)
            v.append((SPINE_BEND * math.sin(math.pi * t) + (r0 + max(k, .0002)) * math.cos(a), (r0 + max(k, .0002)) * math.sin(a), z + (rng.uniform(-.0012, .0012) if i == ns_ else 0)))
    f = []
    for i in range(ns_):
        for j in range(nr):
            a = i * nr + j; b_ = i * nr + (j + 1) % nr; f.append((a, b_, b_ + nr, a + nr))
    v.append((0, 0, -.0004)); f += [(len(v) - 1, (j + 1) % nr, j) for j in range(nr)]
    if not D.materials.get("TissueCoat"):
        s = NT("TissueCoat"); P = s.tc("Object"); z = s.sep(P)[2]
        c = s.ramp(s.f("DIVIDE", z, H_), [(0., (*lin("#E8B85A"), 1)), (.12, (*lin("#C8505C"), 1)), (.6, (*lin("#A82E3C"), 1)), (1., (*lin("#D27A78"), 1))])
        c = s.mix(s.f("MULTIPLY", s.mr(s.noise(P, 1500., 3), .45, .7), .5), c, lin("#6E1420"))
        sh = s.bsdf(col=c, rough=.25, sss=.6, sssr=.0015, coat=.6, coatr=.08, nrm=s.bump(s.noise(P, 2500., 4), .6, .0002))
        s.fin(sh)
    o = mesh("TISSUE_COAT", v, f, D.materials["TissueCoat"], "03_Spines")
    o.parent = D.objects["SPINE_HERO"]; o.matrix_parent_inverse = M.Identity(4)
    o.modifiers.new("Sub", "SUBSURF").levels = 1
    return o

def build_set_k():
    o = build_skin_slice(); k_lights(); build_snap_parts(); build_coat()
    for n in ("k_crater", "k_channel", "stub_glow"): sc[n] = 0.
    return o

print("set_skin loaded")
