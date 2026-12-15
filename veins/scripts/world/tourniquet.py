# Veins v2 animation: blue latex tourniquet round the upper arm (window space, parented to WIN_FRAME).
# tq_update(bite, ripple_t) squeezes the band (m) and runs crease ripples. Built from rays off the upper-arm axis.
# exec(open(r"D:\3d shorts\veins\scripts\world\tourniquet.py").read())   (after skin.py helpers are loaded)
TQ_D = 0.068        # band centre: distance above the elbow joint along the upper arm (m)
TQ_W = 0.024        # band width
TQ_T = 0.0009       # latex thickness
NA_TQ, NW_TQ = 144, 14

def tq_material():
    s = NT(mat_replace("Latex"))
    P = s.tc("Object")
    st = s.noise(s.mp(P, sc=(60., 60., 900.)), 1., 3, .5)
    c = s.mix(s.mr(st, .3, .7, 0, 1, True), lin("#2C6FD0"), lin("#3F8AE8"))
    sh = s.bsdf(col=c, rough=s.mr(st, .3, .7, .28, .4), spec=.5, coat=.35, coatr=.15, sss=.15, sssr=.002)
    return s.fin(sh)

def tq_build():
    arm = D.objects["ARM"]; fr = D.objects["WIN_FRAME"]
    Mw = fr.matrix_world.inverted() @ arm.matrix_world
    S_ = Mw @ V((0.247, 0.005, 1.185)); E_ = Mw @ V((0.296, -0.006, 1.085))
    ax = (S_ - E_).normalized(); c0 = E_ + ax * TQ_D
    bx = ax.cross(V((0, 0, 1))).normalized(); by = ax.cross(bx).normalized()
    if by.z < 0: by = -by
    bvh = skin_bvh()
    angs = np.linspace(0, 2 * np.pi, NA_TQ, endpoint=False)
    prof = np.linspace(-1, 1, NW_TQ)
    base = np.zeros((NW_TQ, NA_TQ)); dirs = []
    for j, a in enumerate(angs):
        d = (bx * math.cos(a) + by * math.sin(a)).normalized(); dirs.append(d)
    for i, p in enumerate(prof):
        cc = c0 + ax * (p * TQ_W / 2)
        for j, d in enumerate(dirs):
            h = bvh.ray_cast(cc, d, 0.2)
            base[i, j] = (h[0] - cc).length if h[0] is not None else 0.04
    # smooth the hit radii (no hair-raycast noise) round the ring
    k = np.exp(-np.linspace(-2, 2, 9) ** 2); k /= k.sum()
    for i in range(NW_TQ):
        base[i] = np.convolve(np.r_[base[i, -4:], base[i], base[i, :4]], k, mode="valid")
    ns_ = bpy.app.driver_namespace
    ns_["vw_tq"] = dict(c0=tuple(c0), ax=tuple(ax), bx=tuple(bx), by=tuple(by), base=base, angs=angs, prof=prof)
    verts = tq_verts(0.0, 0.0)
    F = []
    for i in range(NW_TQ - 1):
        for j in range(NA_TQ):
            a = i * NA_TQ + j; b = i * NA_TQ + (j + 1) % NA_TQ
            F.append((a, b, b + NA_TQ, a + NA_TQ))
    old = D.objects.get("TOURNIQUET")
    if old: D.objects.remove(old, do_unlink=True)
    ob = mesh("TOURNIQUET", verts, F, [tq_material()], "05_Props")
    ob.parent = fr; ob.matrix_parent_inverse.identity(); ob.matrix_basis.identity()
    tq_tails(c0, ax, bx, by, base)
    return ob

def tq_verts(bite, rip_t):
    t = bpy.app.driver_namespace["vw_tq"]
    c0, ax, bx, by = V(t["c0"]), V(t["ax"]), V(t["bx"]), V(t["by"])
    out = []
    for i, p in enumerate(t["prof"]):
        edge = 1 - abs(p) ** 6                                    # rounded edges dip into the skin
        cc = c0 + ax * (p * TQ_W / 2)
        for j, a in enumerate(t["angs"]):
            rip = 0.00028 * (0.5 + 0.5 * math.sin(a * 9 + rip_t * 0.9 + p * 1.5)) * math.exp(-max(rip_t, 0) / 14.) if rip_t > 0 else 0.
            crease = 0.00012 * math.sin(a * 23 + p * 3.0)
            r_ = t["base"][i, j] - bite + TQ_T * edge - 0.0006 * (1 - edge) + rip + crease
            d = bx * math.cos(a) + by * math.sin(a)
            out.append(tuple(cc + d * r_))
    return out

def tq_update(bite, rip_t):
    ob = D.objects["TOURNIQUET"]
    ob.data.vertices.foreach_set("co", np.array(tq_verts(bite, rip_t), np.float32).ravel()); ob.data.update()

def tq_tails(c0, ax, bx, by, base):
    """the tucked loop + free tail on the front-lateral side (camera side, -y)"""
    old = D.objects.get("TQ_TAILS")
    if old: D.objects.remove(old, do_unlink=True)
    a0 = math.atan2(-0.85, 0.5)                            # direction in (bx, by) plane toward front / -y
    d0 = (bx * math.cos(a0) + by * math.sin(a0)).normalized()
    r0 = float(np.mean(base[:, int((a0 % (2 * np.pi)) / (2 * np.pi) * NA_TQ) % NA_TQ])) + TQ_T * 1.5
    knot = c0 + d0 * r0
    side = ax.cross(d0).normalized()
    V_ = []; F_ = []
    def strip(path, wid, twist=0.):
        b0 = len(V_); n = len(path)
        for i, (p, w_) in enumerate(zip(path, wid)):
            tgt = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            sd = tgt.cross(d0).normalized()
            sd = Q(tgt, twist * i / n) @ sd
            for s_ in (-1, 1): V_.append(tuple(p + sd * (w_ * .5 * s_)))
        for i in range(n - 1):
            F_.append((b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2))
    # tail 1: long free end hanging toward the hand, lifting off the skin
    p1 = [knot + ax * (-0.012 * t) + side * (0.004 * t) + d0 * (0.006 * math.sin(t * 2.2) + 0.002 * t) for t in np.linspace(0, 6, 34)]
    strip(p1, [TQ_W * (0.95 - 0.1 * t / 6) for t in np.linspace(0, 6, 34)], 0.4)
    # tail 2: tucked loop toward the shoulder
    p2 = [knot + ax * (0.010 * math.sin(t * .5) * 1.0 + 0.004 * t) + d0 * (0.007 * math.sin(t)) - side * 0.003 * t for t in np.linspace(0, math.pi, 24)]
    strip(p2, [TQ_W * .9] * 24, -0.3)
    ob = mesh("TQ_TAILS", V_, F_, [D.materials["Latex"]], "05_Props")
    so = ob.modifiers.new("thick", 'SOLIDIFY'); so.thickness = TQ_T; so.offset = 0
    fr = D.objects["WIN_FRAME"]; ob.parent = fr; ob.matrix_parent_inverse.identity(); ob.matrix_basis.identity()
    return ob

if __name__ != "veins_bg_noexec":
    tq_build(); print("tourniquet ok")
