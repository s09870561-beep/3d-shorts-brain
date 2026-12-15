# Veins v2: vessels inside the window (glass-blue vein + red cells, red artery, nerve).
# Built in WIN_FRAME local space: x along the arm (toward the hand), y across, z out of the skin.
# exec(open(r"D:\3d shorts\veins\scripts\world\anatomy.py").read())
exec(open(r"D:\3d shorts\veins\scripts\world\common_w.py").read())
DEPTH = 0.0130
VR = 0.0052            # vein outer radius (drawn ~2.5x life so it reads)
VWALL = 0.0007        # vein wall thickness
XR = 0.070             # vessels run +-XR along the arm (hidden in tissue past the window)
rng = np.random.default_rng(11)

exec(open("D:/3d shorts/veins/scripts/world/skin.py").read())

def _corr(key, x):
    """skin-following correction table (built once per rebuild): pulls a vessel down where the skin drops"""
    t = bpy.app.driver_namespace.get("vw_corr", {}).get(key)
    return 0.0 if t is None else np.interp(np.asarray(x, float), t[0], t[1])

def VY(x): x = np.asarray(x, float); return 0.0035 - 0.07 * x + 0.0015 * np.sin(x / 0.021)
def VZ0(x):
    x = np.asarray(x, float)
    dive = np.clip((np.abs(x) - 0.031) / 0.014, 0, 1)            # ends dive under the window walls
    return -DEPTH + VR - 0.0004 + 0.0006 * np.sin(x / 0.03 + 1) - 0.009 * dive * dive * (3 - 2 * dive)
def VPATH(x):
    """vein centreline in window space: slightly oblique, resting on (sunk 1.2 mm into) the floor"""
    x = np.asarray(x, float)
    return np.stack([x, VY(x), VZ0(x) + _corr("vein", x)], -1)

def ART_Y(x): return -0.0135 + 0.0025 * np.sin(np.asarray(x) / 0.03)
def AZ0(x): return np.full_like(np.asarray(x, float), -DEPTH - 0.0042 + 0.0029 + 0.0007)
def APATH(x):
    x = np.asarray(x, float); return np.stack([x, ART_Y(x), AZ0(x) + _corr("art", x)], -1)
def NY(x): return ART_Y(x) - 0.0058
def NZ0(x): return np.full_like(np.asarray(x, float), -DEPTH - 0.0012)
def NPATH(x):
    x = np.asarray(x, float); return np.stack([x, NY(x), NZ0(x) + _corr("nerve", x)], -1)

def build_corr():
    """for each vessel: z = plane value inside the window, but always >= its depth below the real skin outside it"""
    xs = np.linspace(-XR, XR, 241)
    out = {}
    for key, fy, fz, depth, rad in (("vein", VY, VZ0, 0.0042, VR), ("art", ART_Y, AZ0, 0.0105, 0.0029), ("nerve", NY, NZ0, 0.0120, 0.0016)):
        ys = fy(xs); z0 = fz(xs)
        zs = skin_h(xs, ys, default=-0.05)
        lim = zs - depth - rad           # top of the vessel stays `depth` below the skin
        w = np.clip((np.abs(xs) - 0.028) / 0.016, 0, 1); w = w * w * (3 - 2 * w)
        corr = np.minimum(0.0, lim - z0) * w
        # smooth the correction a little so the tube bends softly
        k = np.exp(-np.linspace(-2, 2, 15) ** 2); k /= k.sum()
        corr = np.convolve(np.pad(corr, 7, mode="edge"), k, mode="valid")
        out[key] = (xs, corr)
    bpy.app.driver_namespace["vw_corr"] = out
    return out

def frames(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 0, 1.])
    N = np.cross(up, T); N /= np.linalg.norm(N, axis=1, keepdims=True)
    B = np.cross(T, N)
    return T, N, B

def tube(name, P, rad, coll_, mat, nseg=64, inward=False, caps=True):
    T, N, B = frames(P)
    ang = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    rad = np.broadcast_to(np.asarray(rad, float), (len(P),))
    ring = (np.cos(ang)[None, :, None] * N[:, None, :] + np.sin(ang)[None, :, None] * B[:, None, :]) * rad[:, None, None]
    V_ = (P[:, None, :] + ring).reshape(-1, 3)
    F = []
    n = len(P)
    for i in range(n - 1):
        for j in range(nseg):
            a = i * nseg + j; b = i * nseg + (j + 1) % nseg
            F.append((a, a + nseg, b + nseg, b) if inward else (a, b, b + nseg, a + nseg))
    V_ = V_.tolist()
    if caps:
        c0 = len(V_); V_.append(P[0].tolist()); c1 = len(V_); V_.append(P[-1].tolist())
        for j in range(nseg):
            F.append((c0, (j + 1) % nseg, j) if not inward else (c0, j, (j + 1) % nseg))
            a = (n - 1) * nseg
            F.append((a + j, a + (j + 1) % nseg, c1) if not inward else (a + (j + 1) % nseg, a + j, c1))
    old = D.objects.get(name)
    if old: D.objects.remove(old, do_unlink=True)
    ob = mesh(name, V_, F, [mat], coll_)
    # store the along-path coordinate (for flow/stripe shading)
    s_ = np.repeat(P[:, 0], nseg).tolist() + ([P[0, 0], P[-1, 0]] if caps else [])
    attrf(ob.data, "along", s_)
    return ob

def to_frame(ob):
    fr = D.objects["WIN_FRAME"]
    ob.parent = fr; ob.matrix_parent_inverse.identity(); ob.matrix_basis.identity()

# ---------------- materials ----------------
def vein_glass():
    """front wall: nearly clear where it faces the lens (cells keep their true red), deep blue at the rims"""
    s = NT(mat_replace("VeinGlass"))
    lw = s.n("ShaderNodeLayerWeight"); s.put(lw.inputs["Blend"], .35)
    face = lw.outputs["Facing"]
    blue_dk, blue_lt = lin("#0A1F80"), lin("#2A5BEA")
    col = s.mix(s.mr(face, .35, .95, 0, 1, True), blue_lt, blue_dk)
    P = s.tc("Object")
    fib = s.noise(s.mp(P, sc=(250., 2200., 2200.)), 1., 2, .5)
    col = s.mix(s.f("MULTIPLY", s.mr(fib, .35, .7), .18), col, blue_dk)
    sh = s.bsdf(col=col, rough=.12, spec=.8, coat=.45, coatr=.04, nrm=s.bump(fib, .12, .0002))
    alpha = s.mr(face, .55, .95, .03, .99, True)            # stay clear over most of the face so the cells do not tint magenta
    along = s.f("ABSOLUTE", s.attr("along"))
    alpha = s.f("MAXIMUM", alpha, s.mr(along, .022, .030, 0., 1., True))   # opaque where it dives under the walls
    s.put(sh.node.inputs["Alpha"], alpha)
    m = s.fin(sh, blend=True)
    m.use_backface_culling = True
    try: m.use_transparency_overlap = True
    except Exception: pass
    return m

def vein_inner():
    """inner back wall, seen through the clear front: opaque saturated blue endothelium"""
    s = NT(mat_replace("VeinInner"))
    P = s.tc("Object")
    fib = s.noise(s.mp(P, sc=(300., 2600., 2600.)), 1., 3, .55)
    lw = s.n("ShaderNodeLayerWeight"); s.put(lw.inputs["Blend"], .45)
    c = s.mix(s.mr(lw.outputs["Facing"], .2, .9), lin("#0C2590"), lin("#2350E0"))
    c = s.mix(s.f("MULTIPLY", s.mr(fib, .3, .7), .25), c, lin("#0A1C70"))
    sh = s.bsdf(col=c, rough=.28, spec=.55, coat=.4, coatr=.1, nrm=s.bump(fib, .2, .0002))
    m = s.fin(sh); m.use_backface_culling = True
    return m

def artery_mat():
    s = NT(mat_replace("Artery"))
    P = s.tc("Object")
    fib = s.noise(s.mp(P, sc=(300., 2600., 2600.)), 1., 3, .55)
    c = s.mix(s.mr(fib, .3, .75), lin("#B80F18"), lin("#F2343A"))
    sh = s.bsdf(col=c, rough=.2, spec=.7, coat=.85, coatr=.05, sss=.25, sssr=.002, nrm=s.bump(fib, .15, .00025))
    return s.fin(sh)

def nerve_mat():
    s = NT(mat_replace("Nerve"))
    P = s.tc("Object")
    fib = s.noise(s.mp(P, sc=(150., 5200., 5200.)), 1., 2, .5)
    c = s.mix(s.mr(fib, .35, .7), lin("#D9B85A"), lin("#F6E7A8"))
    sh = s.bsdf(col=c, rough=.4, spec=.45, sss=.3, sssr=.002, nrm=s.bump(fib, .35, .0002))
    return s.fin(sh)

def rbc_mat():
    s = NT(mat_replace("RBC"))
    lw = s.n("ShaderNodeLayerWeight"); s.put(lw.inputs["Blend"], .4)
    c = s.mix(s.mr(lw.outputs["Facing"], .1, .9), lin("#C81A10"), lin("#640806"))
    sh = s.bsdf(col=c, rough=.45, spec=.22, sss=.3, sssr=.0004)
    return s.fin(sh)

# ---------------- red cells ----------------
def rbc_template(R=0.00075, nr=7, na=20):
    """Evans-Fung biconcave disc"""
    c0, c2, c4 = 0.207, 2.002, -1.123
    rr = np.linspace(0, 1, nr + 1)[1:]
    V_ = [(0, 0, c0 * R * .5), (0, 0, -c0 * R * .5)]
    for sgn in (1, -1):
        for r_ in rr:
            h = np.sqrt(max(1 - r_ * r_, 0.0)) * (c0 + c2 * r_ ** 2 + c4 * r_ ** 4) * R * .5
            h = max(h, R * 0.03)
            for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
                V_.append((np.cos(a) * r_ * R, np.sin(a) * r_ * R, sgn * h))
    V_ = np.array(V_)
    F = []
    top = lambda i, j: 2 + i * na + j % na
    bot = lambda i, j: 2 + nr * na + i * na + j % na
    for j in range(na):
        F.append((0, top(0, j), top(0, j + 1)))
        F.append((1, bot(0, j + 1), bot(0, j)))
        for i in range(nr - 1):
            F.append((top(i, j), top(i + 1, j), top(i + 1, j + 1), top(i, j + 1)))
            F.append((bot(i, j), bot(i, j + 1), bot(i + 1, j + 1), bot(i + 1, j)))
        F.append((top(nr - 1, j), bot(nr - 1, j), bot(nr - 1, j + 1), top(nr - 1, j + 1)))
    return V_, F

def rand_rot(n):
    q = rng.normal(size=(n, 4)); q /= np.linalg.norm(q, axis=1, keepdims=True)
    w, x, y, z = q.T
    return np.stack([
        np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
        np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
        np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)

def cells_state(n=1350, x0=-0.062, x1=0.062):
    """per-cell parameters, kept in the namespace so the animator can advance them"""
    s0 = rng.uniform(x0, x1, n)
    rr = np.sqrt(rng.uniform(0, 1, n)) * (VR - VWALL - 0.0009)
    aa = rng.uniform(0, 2 * np.pi, n)
    rot = rand_rot(n)
    spin = rng.normal(0, 1.0, (n, 3))
    sc_ = rng.uniform(.9, 1.08, n)
    return dict(s0=s0, rr=rr, aa=aa, rot=rot, spin=spin, sc=sc_, x0=x0, x1=x1)

def cells_mesh(st, offset=0.0, name="RBC_FLOW"):
    tv, tf = rbc_template()
    n = len(st["s0"])
    L = st["x1"] - st["x0"]
    # parabolic (Poiseuille-like) speed profile: faster in the middle of the lumen
    rn = st["rr"] / (VR - VWALL)
    s = st["x0"] + np.mod(st["s0"] - st["x0"] - offset * (1.25 - 0.6 * rn ** 2), L)
    C = VPATH(s)
    T, N, B = frames(VPATH(np.linspace(st["x0"], st["x1"], 200)))
    idx = np.clip(((s - st["x0"]) / L * 199).astype(int), 0, 199)
    pos = C + (np.cos(st["aa"])[:, None] * N[idx] + np.sin(st["aa"])[:, None] * B[idx]) * st["rr"][:, None]
    cor = bpy.app.driver_namespace.get("vw_corridor")      # (p0, dir, length, radius) of the needle shaft
    if cor is not None:
        p0, dd, Lc, rc = np.array(cor[0]), np.array(cor[1]), cor[2], cor[3]
        rel = pos - p0; t = np.clip(rel @ dd, 0, Lc); cl = p0 + t[:, None] * dd
        off = pos - cl; dist = np.linalg.norm(off, axis=1) + 1e-9
        push = np.clip(rc - dist, 0, None) * (t > 0) * (t < Lc)
        pos = pos + off / dist[:, None] * push[:, None]
        # keep pushed cells inside the lumen
        c2 = VPATH(pos[:, 0]); rr_ = pos - c2; rl = np.linalg.norm(rr_, axis=1) + 1e-9
        lim = VR - VWALL - 0.0008
        pos = np.where((rl > lim)[:, None], c2 + rr_ / rl[:, None] * lim, pos)
    Vt = np.einsum('nij,vj->nvi', st["rot"], tv) * st["sc"][:, None, None] + pos[:, None, :]
    ob = D.objects.get(name)
    if ob is None:
        me = D.meshes.new(name)
        verts = Vt.reshape(-1, 3).tolist()
        faces = []
        for k in range(n):
            o_ = k * len(tv); faces += [tuple(i + o_ for i in f) for f in tf]
        me.from_pydata(verts, [], faces); me.update()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(D.materials["RBC"])
        ob = D.objects.new(name, me); link(ob, "04_Blood"); to_frame(ob)
    else:
        ob.data.vertices.foreach_set("co", Vt.reshape(-1).astype(np.float32)); ob.data.update()
    return ob

# ---------------- build ----------------
skin_bvh(force=True); build_corr()
gl, gi, am, nm, rm = vein_glass(), vein_inner(), artery_mat(), nerve_mat(), rbc_mat()
xs = np.linspace(-XR, XR, 220)
vo = tube("VEIN", VPATH(xs), VR, "03_Anatomy", gl, 96); to_frame(vo)
vi = tube("VEIN_INNER", VPATH(xs), VR - VWALL, "03_Anatomy", gi, 96, inward=True); to_frame(vi)
ar = tube("ARTERY", APATH(xs), 0.0029, "03_Anatomy", am, 48); to_frame(ar)
nv = tube("NERVE", NPATH(xs), 0.0016, "03_Anatomy", nm, 32); to_frame(nv)
st = cells_state()
bpy.app.driver_namespace["vw_cells"] = st
old = D.objects.get("RBC_FLOW")
if old: D.objects.remove(old, do_unlink=True)
cells = cells_mesh(st)
for o_ in (vo, vi, ar, nv, cells):
    o_.data.polygons.foreach_set("use_smooth", [True] * len(o_.data.polygons))
print("anatomy ok: cells", len(st["s0"]), "cell verts", len(cells.data.vertices))
