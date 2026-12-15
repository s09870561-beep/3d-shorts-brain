# S04-S08 props: areole tuft + hair, palm sheets (tape, glue, gauze) conforming to the palm, peel map, 95 % pop.
# Rig space throughout for palm things (parented to HAND_RIG). exec after set_hand.py.

SHEET = .046          # gauze / glue square (m)
TAPE_W, TAPE_H = .030, .062
SN = 46               # sheet grid resolution

def palm_frame():
    return bpy.app.driver_namespace["cactus_h"]["fr"]

def conform_grid(w, h, n_u, n_v, lift, cu=0., cv=0.):
    """Grid over the palm (rig space): surface point + normal per vertex. u along A, v along F."""
    fr = palm_frame(); C, N, F, A, bvh = fr["C"], fr["N"], fr["F"], fr["A"], fr["bvh"]
    us = np.linspace(-w / 2, w / 2, n_u) + cu; vs = np.linspace(-h / 2, h / 2, n_v) + cv
    P = np.zeros((n_v, n_u, 3)); Nn = np.zeros((n_v, n_u, 3)); ok = np.zeros((n_v, n_u), bool)
    for j, v in enumerate(vs):
        for i, u in enumerate(us):
            o = C + A * u + F * v + N * .04
            hit = bvh.ray_cast(o, -N, .1)
            if hit[0] is not None:
                n_ = hit[1] if hit[1].dot(N) > 0 else -hit[1]
                P[j, i] = hit[0]; Nn[j, i] = n_; ok[j, i] = True
            else:
                P[j, i] = C + A * u + F * v; Nn[j, i] = N
    # holes (between fingers / off the edge): fill by smoothing from neighbours, keep normals near N
    for _ in range(40):
        Pm = P.copy()
        Pm[1:-1, 1:-1] = .25 * (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:])
        P = np.where(ok[..., None], P, Pm)
    # relax slightly so the sheet bridges skin creases instead of hugging them
    for _ in range(6):
        Pm = P.copy(); Pm[1:-1, 1:-1] = .25 * (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]); P = .5 * P + .5 * Pm
    Nn = Nn / np.linalg.norm(Nn, axis=-1, keepdims=True)
    S = P + Nn * lift
    U, Vv = np.meshgrid(us, vs)
    return dict(S=S, N=Nn, U=U, V=Vv, nu=n_u, nv=n_v)

def grid_faces_(nv, nu):
    F_ = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i; F_.append((a, a + 1, a + nu + 1, a + nu))
    return F_

def peel_map(g, wdir, wp, h=None, rho=.006, thmax=R(160)):
    """Peel a conformed grid back from the side where (U,V)·wdir is smallest. Points with w < wp are lifted.
    wdir: unit 2D (u,v) direction of the peel travel; returns new points (n,3) in rig space."""
    fr = palm_frame(); A, F, N = np.array(fr["A"]), np.array(fr["F"]), np.array(fr["N"])
    S = g["S"].reshape(-1, 3); Nn = g["N"].reshape(-1, 3); U = g["U"].ravel(); Vv = g["V"].ravel()
    hh = np.zeros(len(S)) if h is None else h
    w = U * wdir[0] + Vv * wdir[1]
    s = np.maximum(0., wp - w)                                       # distance already peeled behind the line
    lifted = s > 0
    e = A * wdir[0] + F * wdir[1]; e /= np.linalg.norm(e)              # peel travel direction (in the palm plane)
    # anchor: the point on the peel line with the same across-coordinate
    across = U * (-wdir[1]) + Vv * wdir[0]
    base = S + e[None] * s[:, None]                                    # surface point under the peel line (approx: flat palm)
    th = np.minimum(s / rho, thmax)
    arc = np.minimum(s, rho * thmax)
    X = -rho * np.sin(th); Z = rho * (1 - np.cos(th))
    rest = s - arc                                                     # straight tail beyond the curl
    tx = -np.cos(thmax); tz = np.sin(thmax)
    X = X + rest * tx; Z = Z + rest * tz
    nx = np.where(rest > 0, np.sin(thmax), np.sin(th)); nz = np.where(rest > 0, np.cos(thmax), np.cos(th))
    out = base + e[None] * X[:, None] + N[None] * Z[:, None] + (e[None] * nx[:, None] + N[None] * nz[:, None]) * hh[:, None]
    flat = S + Nn * hh[:, None]
    return np.where(lifted[:, None], out, flat)

# ---------------------------------------------------------------- materials
def tape_material():
    s = NT(mat_replace("Tape")); P = s.tc("Object")
    edge = s.attr("edge")
    sh = s.bsdf(col=lin("#EEF3F6"), rough=.06, spec=.9, alpha=s.mr(edge, 0, 1, .07, .45), coat=1., coatr=.03,
                nrm=s.bump(s.noise(P, 1800., 2), .06, .0001))
    m = s.fin(sh); m.surface_render_method = "DITHERED"; return m

def glue_material():
    s = NT(mat_replace("Glue")); P = s.tc("Object")
    rr = s.attr("rr"); gr = s.prop("glue_r"); dry = s.prop("glue_dry")
    mask = s.mr(s.f("SUBTRACT", gr, s.f("ADD", rr, s.f("MULTIPLY", s.f("SUBTRACT", s.noise(P, 300., 2), .5), .006))), -.001, .0015, 0, 1, True)
    c = s.mix(dry, lin("#F4F2EC"), lin("#ECE9E2"))
    rough = s.f("ADD", .06, s.f("MULTIPLY", dry, .55))
    sh = s.bsdf(col=c, rough=rough, sss=s.f("SUBTRACT", .6, s.f("MULTIPLY", dry, .4)), sssr=.002, coat=s.f("SUBTRACT", 1., dry), coatr=.03,
                nrm=s.bump(s.noise(P, 500., 3), s.f("ADD", .05, s.f("MULTIPLY", dry, .2)), .0002), alpha=mask)
    m = s.fin(sh); m.surface_render_method = "DITHERED"; return m

def gauze_material():
    s = NT(mat_replace("Gauze")); uv = s.attr("guv", "Vector"); x, y, _ = s.sep(uv)
    k = 900.
    wx = s.f("ABSOLUTE", s.f("SINE", s.f("MULTIPLY", x, k))); wy = s.f("ABSOLUTE", s.f("SINE", s.f("MULTIPLY", y, k)))
    thread = s.f("MAXIMUM", s.mr(wx, .55, .9), s.mr(wy, .55, .9))
    holes = s.f("MULTIPLY", s.mr(wx, .55, .2), s.mr(wy, .55, .2))
    wick = s.f("MULTIPLY", s.attr("wk"), s.prop("wick"))
    c = s.mix(s.mr(s.noise(uv, 40., 2), .3, .7), lin("#EFE6D2"), lin("#F4EEDF"))
    c = s.mix(s.f("MULTIPLY", wick, .6), c, lin("#DCD3BE"))
    alpha = s.f("SUBTRACT", 1., s.f("MULTIPLY", holes, s.f("SUBTRACT", .85, s.f("MULTIPLY", wick, .5))))
    sh = s.bsdf(col=c, rough=s.f("SUBTRACT", .85, s.f("MULTIPLY", wick, .35)), sheen=.6, sss=.3, sssr=.001, alpha=alpha,
                nrm=s.bump(thread, .5, .00015))
    m = s.fin(sh); m.surface_render_method = "DITHERED"; return m

# ---------------------------------------------------------------- objects
def build_sheet(name, w, h, nu, nv, lift, mat, cu=0., cv=0.):
    old = D.objects.get(name)
    if old: D.objects.remove(old, do_unlink=True)
    g = conform_grid(w, h, nu, nv, lift, cu, cv)
    o = mesh(name, g["S"].reshape(-1, 3), grid_faces_(nv, nu), mat, "05_Props")
    o.parent = D.objects["HAND_RIG"]; o.matrix_parent_inverse = M.Identity(4)
    bpy.app.driver_namespace.setdefault("cactus_sheets", {})[name] = g
    return o, g

def build_palm_props():
    gt = D.materials.get("Tape") or tape_material()
    o, g = build_sheet("TAPE", TAPE_W, TAPE_H, 18, 34, .0009, gt, cv=.002)
    eu = np.minimum(np.abs(g["U"] / (TAPE_W / 2)), 1.); edge = np.maximum(eu, np.abs(g["V"] / (TAPE_H / 2))) ** 6
    attrf(o.data, "edge", edge.ravel())
    o2, g2 = build_sheet("GLUE", SHEET * .92, SHEET * .92, SN, SN, .0005, D.materials.get("Glue") or glue_material())
    attrf(o2.data, "rr", np.hypot(g2["U"], g2["V"]).ravel())
    o3, g3 = build_sheet("GAUZE", SHEET, SHEET, SN, SN, .0011, D.materials.get("Gauze") or gauze_material())
    attrf(o3.data, "guv", np.stack([g3["U"], g3["V"], 0 * g3["U"]], -1).reshape(-1, 3), "FLOAT_VECTOR")
    attrf(o3.data, "wk", np.clip(1. - np.hypot(g3["U"], g3["V"]) / (SHEET * .5), 0, 1).ravel() ** .7)
    for o_ in (o, o2, o3):
        o_.modifiers.new("Solid", "SOLIDIFY").thickness = .00025 if o_ is not o3 else .0004
    for n in ("glue_r", "glue_dry", "wick"): sc[n] = 0.

# ---- S04: areole + tuft + hair
def areole_frame():
    op = D.objects["OPUNTIA"]; op.hide_viewport = False; op.hide_render = False; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); o_ = HO + V((-.125, -.6, .35))
    for _ in range(12):                                                 # ignore anything that is not the cactus (the hand may be in the way)
        ok, loc, nrm, idx, ob, mw = sc.ray_cast(dg, o_, V((0, 1, 0)))
        if not ok: raise RuntimeError("areole ray missed the cactus")
        if ob.name == "OPUNTIA": break
        o_ = V(loc) + V((0, .0005, 0))
    n = V(nrm).normalized()
    if n.y > 0: n = -n
    return V(loc), n

def build_tuft():
    P, n = areole_frame(); rng = np.random.default_rng(31); rows = []
    t1 = n.cross(V((0, 0, 1))).normalized(); t2 = n.cross(t1)
    for i in range(170):
        a = rng.uniform(0, 2 * math.pi); rr = .0016 * math.sqrt(rng.uniform())
        base = P + (t1 * math.cos(a) + t2 * math.sin(a)) * rr - n * .0003
        spread = R(rng.uniform(0, 62)) * (.4 + .6 * rr / .0016)
        b = rng.uniform(0, 2 * math.pi)
        d = (n * math.cos(spread) + (t1 * math.cos(b) + t2 * math.sin(b)) * math.sin(spread)).normalized()
        rows.append((*base, *d, GL_LEN * rng.uniform(.55, 1.05), 0, rng.uniform()))
    lay = np.array(rows)
    build_glochids("GLOCH_TUFT", lay, None)
    # areole: a felty dot (brown wool) the tuft hides in
    old = D.objects.get("AREOLE")
    if old: D.objects.remove(old, do_unlink=True)
    bpy_m = D.meshes.new("AREOLE"); import bmesh as _bm
    bm = _bm.new(); _bm.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=.0021); bm.to_mesh(bpy_m); bm.free()
    o = D.objects.new("AREOLE", bpy_m); link(o, "05_Props")
    if not D.materials.get("Areole"):
        s = NT("Areole"); Pp = s.tc("Object")
        s.fin(s.bsdf(col=s.mix(s.noise(Pp, 4000., 4), lin("#8A6A48"), lin("#C8A880")), rough=.9, sheen=1., nrm=s.bump(s.noise(Pp, 9000., 3), .8, .0002)))
    bpy_m.materials.append(D.materials["Areole"])
    o.matrix_world = M.Translation(P - n * .0010) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ M.Diagonal((1., 1., .45, 1.))
    bpy_m.shade_smooth() if hasattr(bpy_m, "shade_smooth") else None
    bpy.app.driver_namespace["cactus_h"]["tuft"] = lay
    bpy.app.driver_namespace["cactus_h"]["areole"] = (P, n)
    # the hair (same radius as a glochid): a long gentle S-curve tube
    old = D.objects.get("HAIR")
    if old: D.objects.remove(old, do_unlink=True)
    cu = D.curves.new("HAIR", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = GL_R * 1.1; cu.bevel_resolution = 2
    sp_ = cu.splines.new("POLY"); k = 40; sp_.points.add(k - 1)
    for i in range(k):
        t = i / (k - 1); sp_.points[i].co = (-.03 + .06 * t, .0015 * math.sin(t * 5), .0025 * math.sin(t * 3.1), 1.)
    if not D.materials.get("Hair"):
        s = NT("Hair"); s.fin(s.bsdf(col=lin("#3A2618"), rough=.3, spec=.7, coat=.4))
    cu.materials.append(D.materials["Hair"])
    ho = D.objects.new("HAIR", cu); link(ho, "05_Props")
    return lay

def build_pop95():
    font = D.fonts.load(ROOT + "assets/fonts/montserrat/Montserrat-ExtraBold.ttf", check_existing=True)
    for nm in ("POP_95", "POP_95_OUT"):
        o = D.objects.get(nm)
        if o: D.objects.remove(o, do_unlink=True)
    def mk(nm, off, ext, mat):
        cu = D.curves.new(nm, "FONT"); cu.body = "95%"; cu.font = font; cu.size = .05
        cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = ext; cu.bevel_depth = .0007; cu.offset = off
        o = D.objects.new(nm, cu); link(o, "05_Props"); cu.materials.append(mat); return o
    a = mk("POP_95", 0., .0032, D.materials["PopYellow"]); b = mk("POP_95_OUT", .0022, .0018, D.materials["PopOutline"])
    b.parent = a; b.location = (0, 0, -.0024)
    return a

def build_fix_props():
    build_palm_props(); build_tuft(); build_pop95()
    print("fix props ok")

print("set_fix loaded")

def build_infl():
    """Inflamed bloom weights on the hand mesh round each snapped stub (rig rest space)."""
    from mathutils.kdtree import KDTree
    hi = gl_info(); me = D.objects["HAND"].data; co = palm_frame()["co"]
    kd = KDTree(len(co))
    for i, c in enumerate(co): kd.insert(c, i)
    kd.balance()
    infl = np.zeros(len(co)); lay = hi["lay"]
    for j in np.where(~hi["taken"])[0]:
        for (c, i, d) in kd.find_range(V(lay[j, 0:3]), .0035):
            infl[i] += .6 * math.exp(-(d / .0016) ** 2)
    attrf(me, "infl", np.clip(infl, 0, 1.3))
    return int((infl > .05).sum())
