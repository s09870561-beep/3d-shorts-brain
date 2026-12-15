# Veins v2: butterfly needle (built here: the only downloadable ones are NonCommercial) + vein tenting/holes.
# Window space: x along the arm (toward the hand), y across, z out of the skin. Units m.
# exec(open(r"D:\3d shorts\veins\scripts\world\props.py").read())
exec(open(r"D:\3d shorts\veins\scripts\world\common_w.py").read())
exec(open(r"D:\3d shorts\veins\scripts\world\anatomy.py").read().split("# ---------------- build ----------------")[0])

NR_ = 0.0010         # needle outer radius (21G drawn ~2.5x so it reads next to the 2.5x vein)
NLEN = 0.082         # shaft length from hub to heel of bevel
BEV = R(17)          # bevel angle
ALPHA = R(19)        # insertion angle to the skin (venipuncture 15-30 deg)
X_SKIN = 0.045       # skin entry, just distal to the window rim

EXIT_X = -0.006        # where the tip leaves the vein
EXIT_ANG = R(-50)      # around the vein from straight down; negative = toward -y (the hero camera's side)

def exit_point():
    c = VPATH(np.array([EXIT_X]))[0]
    return V((c[0], c[1] + VR * math.sin(EXIT_ANG), c[2] - VR * math.cos(EXIT_ANG)))

def needle_axis():
    """skin entry just distal to the window, aimed so the tip exits the vein's lower flank facing the camera"""
    y0 = float(VPATH(np.array([X_SKIN]))[0, 1]) + 0.0016
    p_skin = V((X_SKIN, y0, float(skin_h(X_SKIN, y0)[0])))
    d = (exit_point() - p_skin).normalized()
    return p_skin, d

def steel():
    s = NT(mat_replace("Steel"))
    P = s.tc("Object")
    br = s.noise(s.mp(P, sc=(4000., 40., 40.)), 1., 2, .5)
    sh = s.bsdf(col=lin("#C9CED6"), metal=1., rough=s.mr(br, .3, .7, .12, .22), spec=.5)
    return s.fin(sh)

def plastic(name, hexc, alpha=1.0, rough=.35):
    s = NT(mat_replace(name))
    sh = s.bsdf(col=lin(hexc), rough=rough, spec=.5, coat=.3, coatr=.1)
    if alpha < 1:
        lw = s.n("ShaderNodeLayerWeight"); s.put(lw.inputs["Blend"], .3)
        s.put(sh.node.inputs["Alpha"], s.mr(lw.outputs["Facing"], 0, 1, alpha, min(1, alpha + .45)))
        m = s.fin(sh, blend=True); m.use_backface_culling = False; return m
    return s.fin(sh)

def lumen_mat():
    m = D.materials.get("NeedleLumen")
    if m: return m
    s_ = NT("NeedleLumen")
    sh = s_.bsdf(col=lin("#14110F"), rough=.6, spec=.25, metal=.0)
    return s_.fin(sh)

def build_needle(insert):
    """insert = distance (m) the tip has travelled along the axis from the skin entry point"""
    p_skin, d = needle_axis()
    tip = p_skin + d * insert
    # local frame: z along the axis (toward the tip), x across, y = bevel-facing side (up)
    zax = d; xax = zax.cross(V((0, 0, 1))).normalized(); yax = xax.cross(zax).normalized()
    nseg, nring = 40, 90
    ang = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    ts = np.r_[np.linspace(-NLEN, -0.004, 30), np.linspace(-0.004, 0.0, nring - 30)]
    verts = []
    for rad in (NR_, NR_ * .62):
        for t in ts:
            for a in ang:
                lx, ly = math.cos(a) * rad, math.sin(a) * rad
                # lancet bevel: the tip face is a plane rising from the bottom (ly=-NR_) at the point
                zcut = -(ly + NR_) / math.tan(BEV)
                tz = min(t, zcut)
                verts.append(tip + xax * lx + yax * ly + zax * tz)
    F = []; MI = []
    nt = len(ts)
    off = nt * nseg
    for i in range(nt - 1):
        for j in range(nseg):
            a = i * nseg + j; b = i * nseg + (j + 1) % nseg
            F.append((a, b, b + nseg, a + nseg)); MI.append(0)                       # outer
            F.append((off + a, off + a + nseg, off + b + nseg, off + b)); MI.append(1)  # inner (lumen): dark bore
    # bevel face ring: join outer and inner at the tip end
    last = (nt - 1) * nseg
    for j in range(nseg):
        a = last + j; b = last + (j + 1) % nseg
        F.append((a, off + a, off + b, b)); MI.append(0)
    # back end cap ring
    for j in range(nseg):
        a = j; b = (j + 1) % nseg
        F.append((a, b, off + b, off + a)); MI.append(1)
    old = D.objects.get("NEEDLE")
    if old: D.objects.remove(old, do_unlink=True)
    ob = mesh("NEEDLE", [tuple(v) for v in verts], F, [D.materials.get("Steel") or steel(), lumen_mat()], "05_Props")
    ob.data.polygons.foreach_set("material_index", MI)
    to_frame(ob)
    # hub + wings + tubing at the back end
    back = tip - zax * NLEN
    build_butterfly(back, zax, xax, yax)
    return ob, tip, d

def build_butterfly(back, zax, xax, yax):
    for n_ in ("BF_HUB", "BF_WINGS", "BF_TUBE"):
        o_ = D.objects.get(n_)
        if o_: D.objects.remove(o_, do_unlink=True)
    blue = plastic("WingBlue", "#2A9BE0", rough=.42)
    clear = plastic("TubeClear", "#E6F2F2", alpha=.18, rough=.08)
    # hub: tapered cylinder behind the needle
    hp = [back - zax * (0.0005 + i * 0.0009) for i in range(12)]
    hr = [0.0012 + 0.0007 * ss(i / 11, 0, .4) for i in range(12)]
    hub = tube("BF_HUB", np.array([tuple(p) for p in hp]), np.array(hr), "05_Props", blue, 32)
    to_frame(hub)
    # wings: tapered butterfly wings lying on the skin, either side of the hub, with grip ridges
    hz = back - zax * 0.004
    side = V((0, 0, 1)).cross(V((zax.x, zax.y, 0)).normalized()).normalized()
    fw = V((zax.x, zax.y, 0)).normalized()
    W_ = []; F_ = []
    nu, nv = 26, 14
    for sgn in (1, -1):
        base = len(W_)
        for i in range(nu):                      # out from the hub
            t = i / (nu - 1)
            half = 0.0021 + 0.0012 * math.sin(t * math.pi * .9) - 0.0010 * t * t   # chord half-width
            sweep = -0.0016 * t * t                                            # swept slightly back
            for j in range(nv):
                q = -1 + 2 * j / (nv - 1)
                p = hz + side * sgn * (0.0013 + t * 0.0068) + fw * (sweep + q * half)
                zs_ = float(skin_h(p.x, p.y)[0])
                ridge = 0.00018 * (math.cos(q * math.pi * 3.5) ** 2) * ss(t, .25, .5) * (1 - ss(t, .85, 1))
                for k, hz_ in enumerate((0.0013 + ridge, 0.0004)):
                    W_.append((p.x, p.y, zs_ + hz_ + 0.0004 * (1 - t)))
        idx = lambda i, j, k: base + (i * nv + j) * 2 + k
        for i in range(nu - 1):
            for j in range(nv - 1):
                a, b, c, d_ = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
                F_.append(tuple(idx(*q_, 0) for q_ in ((a), (b), (c), (d_))) if sgn > 0 else tuple(idx(*q_, 0) for q_ in ((d_), (c), (b), (a))))
                F_.append(tuple(idx(*q_, 1) for q_ in ((d_), (c), (b), (a))) if sgn > 0 else tuple(idx(*q_, 1) for q_ in ((a), (b), (c), (d_))))
        # rim
        ring = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            F_.append((idx(*a, 0), idx(*a, 1), idx(*b, 1), idx(*b, 0)) if sgn > 0 else (idx(*b, 0), idx(*b, 1), idx(*a, 1), idx(*a, 0)))
    wings = mesh("BF_WINGS", W_, F_, [blue], "05_Props"); to_frame(wings)
    # tubing: from the hub back along the forearm toward the hand, then curling off
    ts = np.linspace(0, 1, 60)
    start = back - zax * 0.013
    pts = []
    for t in ts:
        p = start + V((zax.x, zax.y, 0)).normalized() * (-0.09 * t) + side * (0.025 * math.sin(t * 2.4))
        p.z = float(skin_h(p.x, p.y, default=p.z)[0]) + 0.0016 + 0.010 * ss(t, .55, 1.)
        pts.append(tuple(p))
    tb = tube("BF_TUBE", np.array(pts), 0.0014, "05_Props", clear, 24); to_frame(tb)

def tent_vein(tip, d, push=0.0, tear=0.0, which=("VEIN", "VEIN_INNER")):
    """tent the back wall out ahead of the tip; `tear` opens a ragged crater (petals) round the shaft"""
    rng_t = np.random.default_rng(5)
    for nm_ in which:
        ob = D.objects[nm_]; me = ob.data
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        if "rest" not in ob: ob["rest"] = co.ravel().tolist()
        rest = np.array(ob["rest"]).reshape(-1, 3)
        tp = np.array(tip); dd = np.array(d)
        ex = np.array(exit_point())
        rel = rest - ex
        along = rel @ dd
        radial = rel - along[:, None] * dd
        perp = np.linalg.norm(radial, axis=1) + 1e-9
        w = np.exp(-(perp / 0.0030) ** 2) * (along > -0.004)
        new = rest + dd[None, :] * (push * w)[:, None]
        if tear > 0:
            # ragged lip: wall right at the hole is dragged further out along the needle (a torn cone, no flange)
            bx = np.cross(dd, [0, 0, 1.]); bx /= np.linalg.norm(bx); by = np.cross(dd, bx)
            ang = np.arctan2(radial @ by, radial @ bx)
            lip = np.exp(-((perp - NR_) / 0.00045) ** 2) * (np.abs(along) < 0.002)
            rag = 0.55 + 0.45 * np.abs(np.sin(3 * ang + 0.9)) + 0.25 * np.sin(7 * ang)
            new = new + dd[None, :] * (tear * lip * rag)[:, None] + (radial / perp[:, None]) * (0.15 * tear * lip)[:, None]
        me.vertices.foreach_set("co", new.ravel().astype(np.float32)); me.update()

def insert_at_backwall(extra=0.0012):
    """insertion depth where the tip has just punched through the vein's back (bottom) wall"""
    p_skin, d = needle_axis()
    for k in range(4000):
        t = k * 0.00002
        p = p_skin + d * t
        c = VPATH(np.array([p.x]))[0]
        if p.z < c[2] and (V(tuple(c)) - p).length > VR:   # below the centreline and outside the wall
            return t + extra
    return 0.04

steel()
INS_BACK = insert_at_backwall()
needle, tip, d = build_needle(INS_BACK)
print("needle tip", tuple(round(c, 4) for c in tip), "dir", tuple(round(c, 3) for c in d))
# hero state (S01 f49): tip has just punched out of the back wall - tent + torn crater, cells cleared off the shaft
p_skin_, d_ = needle_axis()
bpy.app.driver_namespace["vw_corridor"] = (tuple(p_skin_), tuple(d_), INS_BACK, NR_ + 0.0011)
cells_mesh(bpy.app.driver_namespace["vw_cells"])
tent_vein(tip, d, push=0.0011, tear=0.0007)
