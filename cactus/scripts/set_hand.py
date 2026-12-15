# Set H (S04-S08): life-size CC0 hand rig + Opuntia + glochid patch on the palm. exec in the cactus namespace.
from mathutils.bvhtree import BVHTree
HO = V((-3.0, 0.0, 0.0))
GL_N = 26                       # glochid tufts on the palm
GL_PER = 14                     # glochids per tuft
GL_LEN = .0050                  # glochid length (drawn ~2x life so they read at hand scale)
GL_R = .00015                   # glochid base radius (a hair is ~ the same: the S04 comparison)
BIG_N = 3                       # big spines in the palm (plucked first in S06)

def hand_rest_frame():
    """Palm frame in rig rest space: centre C on the palm skin, normal N, finger direction F, across A."""
    rg = D.objects["HAND_RIG"]; b = rg.data.bones
    F = (b["middle1"].head_local - b["root"].head_local).normalized()
    A = (b["little1"].head_local - b["index1"].head_local).normalized()
    N = F.cross(A).normalized()
    if N.x > 0: N = -N                                                    # rest palm faces -X (checked in render 2026-12-10: +X was the back of the hand)
    A = N.cross(F).normalized()
    me = D.objects["HAND"].data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    me.calc_loop_triangles(); tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", tri)
    bvh = BVHTree.FromPolygons([tuple(x) for x in co], [tuple(t) for t in tri.reshape(-1, 3)])
    mid = .5 * (b["root"].tail_local + .5 * (b["middle1"].head_local + b["ring1"].head_local)) - F * .012
    hit = bvh.ray_cast(mid + N * .1, -N)
    C = hit[0]
    return dict(C=C, N=N, F=F, A=A, bvh=bvh, co=co)

def hand_matrix(C_w, N_w, F_w, fr):
    """Rig world matrix putting the palm centre at C_w, palm normal N_w, fingers along F_w."""
    def basis(n, f):
        n = V(n).normalized(); f = (V(f) - n * V(f).dot(n)).normalized(); a = n.cross(f)
        m = M.Identity(3)
        for i in range(3): m[i][0], m[i][1], m[i][2] = n[i], f[i], a[i]
        return m
    Rl = basis(fr["N"], fr["F"]); Rw = basis(N_w, F_w)
    Rm = (Rw @ Rl.inverted()).to_4x4()
    return M.Translation(V(C_w)) @ Rm @ M.Translation(-V(fr["C"]))

def hand_pose(curl=1., spread=0.):
    rg = D.objects["HAND_RIG"]
    base = {"index1": 8, "index2": 10, "index3": 6, "middle1": 9, "middle2": 12, "middle3": 7, "ring1": 11, "ring2": 14, "ring3": 8, "little1": 13, "little2": 16, "little3": 9}
    for pb in rg.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (R(base.get(pb.name, 0) * curl), 0, 0)

def hand_skin_material():
    s = NT(mat_replace("HandSkin"))
    P = s.tc("Object"); n1 = s.noise(P, 60., 3, .55); n2 = s.noise(P, 900., 3, .5); n3 = s.noise(P, 3000., 2, .5)
    c = s.mix(s.mr(n1, .3, .75), lin("#C98670"), lin("#D9A08A"))
    c = s.mix(s.f("MULTIPLY", s.mr(n2, .5, .75), .25), c, lin("#B8675A"))
    # inflamed blooms (S05 "worse"): attribute infl painted round the snapped stubs, keyed by scene prop "inflame"
    inf = s.f("MULTIPLY", s.attr("infl"), s.prop("inflame"))
    c = s.mix(s.f("MULTIPLY", s.mr(inf, .0, .7, 0, 1, True), .75), c, lin("#D4555A"))
    c = s.mix(s.f("MULTIPLY", s.mr(inf, .7, 1.3, 0, 1, True), .6), c, lin("#B02E38"))
    # glint sweep (S08 "gone"): a soft band of extra spec travels across the palm
    gl = s.prop("glint")
    rough = s.mr(n2, 0, 1, .42, .56)
    sh = s.bsdf(col=c, rough=s.f("SUBTRACT", rough, s.f("MULTIPLY", gl, .25)), nrm=s.bump(s.f("ADD", n2, s.f("MULTIPLY", n3, .5)), .25, .0003),
                sss=1., sssr=.006, spec=.5, coat=s.f("MULTIPLY", gl, .5), coatr=.15, sheen=.2)
    sh.node.inputs["Subsurface Radius"].default_value = (1., .32, .17)
    return s.fin(sh)

def glochid_material():
    s = NT(mat_replace("Glochid")); tw = s.attr("tipw")
    c = s.mix(tw, lin("#B78A4E"), lin("#E8CF98"))
    sh = s.bsdf(col=c, rough=.35, sss=.3, sssr=.0004, spec=.6, coat=.3, coatr=.2)
    return s.fin(sh)

# ---------------------------------------------------------------- glochid field (dynamic: posed per frame)
def glochid_layout(fr, seed=21):
    """Tufts on the palm (rig rest space): base point, outward dir, length, tuft id."""
    rng = np.random.default_rng(seed); bvh = fr["bvh"]; C, N, F, A = fr["C"], fr["N"], fr["F"], fr["A"]
    out = []
    for t in range(GL_N):
        u = rng.normal(0, .011); v = rng.normal(0, .014)
        u = max(-.024, min(.024, u)); v = max(-.026, min(.026, v))
        for g in range(GL_PER):
            uu = u + rng.normal(0, .0013); vv = v + rng.normal(0, .0013)
            o = C + A * uu + F * vv + N * .03
            hit = bvh.ray_cast(o, -N, .08)
            if hit[0] is None: continue
            p, n = hit[0], hit[1]
            if n.dot(N) < 0: n = -n
            tilt = R(rng.uniform(15, 55)); az = rng.uniform(0, 2 * math.pi)
            tg = (A * math.cos(az) + F * math.sin(az)); d = (n * math.cos(tilt) + tg * math.sin(tilt)).normalized()
            out.append((*p, *d, GL_LEN * rng.uniform(.6, 1.15), t, rng.uniform()))
    return np.array(out)

def _gl_geo(lay, grow, extra_off=None, extra_rot=None, length_scale=None):
    """6-sided needle per glochid: 6 base + 1 apex. grow 0..1 (array), optional per-glochid offsets."""
    p = lay[:, 0:3].copy(); d = lay[:, 3:6].copy(); L = lay[:, 6] * grow
    if length_scale is not None: L = L * length_scale
    if extra_off is not None: p = p + extra_off
    up = np.where(np.abs(d[:, 2:3]) < .9, np.array([[0, 0, 1.]]), np.array([[1., 0, 0]]))
    t1 = np.cross(d, up); t1 /= np.linalg.norm(t1, axis=1, keepdims=True); t2 = np.cross(d, t1)
    r = GL_R * np.clip(grow * 3, 0, 1)
    V_ = np.zeros((len(lay), 7, 3))
    for i in range(6):
        a = 2 * math.pi * i / 6
        V_[:, i] = p - d * GL_R * 2 + (t1 * math.cos(a) + t2 * math.sin(a)) * r[:, None]
    V_[:, 6] = p + d * L[:, None]
    return V_.reshape(-1, 3)

def build_glochids(name, lay, parent):
    old = D.objects.get(name)
    if old: D.objects.remove(old, do_unlink=True)
    n = len(lay); F_ = []
    for b in range(n):
        o = b * 7
        for i in range(6): F_.append((o + i, o + (i + 1) % 6, o + 6))
        F_.append(tuple(o + i for i in range(5, -1, -1)))
    mat = D.materials.get("Glochid") or glochid_material()
    ob = mesh(name, _gl_geo(lay, np.ones(n)), F_, mat, "03_Spines", smooth=True)
    attrf(ob.data, "tipw", np.tile(np.r_[np.zeros(6), 1.], n))
    if parent: ob.parent = parent; ob.matrix_parent_inverse = M.Identity(4)
    return ob

def pose_glochids(name, lay, grow, off=None, lscale=None):
    o = D.objects[name]; v = _gl_geo(lay, np.broadcast_to(np.asarray(grow, float), (len(lay),)).copy(), off, None, lscale)
    o.data.vertices.foreach_set("co", v.ravel()); o.data.update()

def big_spines_layout(fr, seed=5):
    rng = np.random.default_rng(seed); C, N, F, A = fr["C"], fr["N"], fr["F"], fr["A"]; out = []
    for (u, v) in ((-.012, .010), (.009, -.004), (.002, .019))[:BIG_N]:
        hit = fr["bvh"].ray_cast(C + A * u + F * v + N * .03, -N, .08)
        p, n = hit[0], hit[1]
        if n.dot(N) < 0: n = -n
        tg = (A * rng.uniform(-1, 1) + F * rng.uniform(-1, 1)).normalized()
        d = (n * math.cos(R(28)) + tg * math.sin(R(28))).normalized()
        out.append((p, d))
    return out

def build_big_spines(fr):
    rg = D.objects["HAND_RIG"]; out = []
    for i, (p, d) in enumerate(big_spines_layout(fr)):
        nm = "BIGSPINE_%d" % i
        o = build_spine(nm, L=.019, r0=.0008, nseg=40, nrad=12, bend=.0004)
        o.parent = rg; o.matrix_parent_inverse = M.Identity(4)
        o["rest_p"] = list(p); o["rest_d"] = list(d)
        out.append(o)
    return out

def big_spine_place(i, pull=0., extra=None):
    """Spine i embedded 4 mm, pulled `pull` metres out along its axis (rig space)."""
    o = D.objects["BIGSPINE_%d" % i]; p = V(o["rest_p"]); d = V(o["rest_d"])
    tip = p - d * (.004 - pull)
    q = d.to_track_quat("Z", "Y")
    m = M.Translation(tip) @ q.to_matrix().to_4x4()
    o.matrix_basis = (extra @ m) if extra is not None else m

def h_lights():
    E = HO + V((0, 0, .35))
    light("KEY_H", "AREA", E + V((-.45, -.60, .55)), 60., kelvin(5000), .6, aim_at=E)
    light("FILL_H", "AREA", E + V((.65, -.45, -.05)), 10., kelvin(8000), .8, aim_at=E, shadow=False)
    light("RIM_H", "AREA", E + V((.30, .55, .30)), 40., kelvin(9000), .35, aim_at=E)

def build_set_h():
    rg = D.objects["HAND_RIG"]; h = D.objects["HAND"]
    for o in (rg, h):
        for c in list(o.users_collection): c.objects.unlink(o)
        coll("01_Hand").objects.link(o)
    rg.hide_render = True
    hand_pose(1.)
    m = D.materials.get("HandSkin") or hand_skin_material()
    h.data.materials.clear(); h.data.materials.append(m)
    if hasattr(h.data, "shade_smooth"): h.data.shade_smooth()
    fr = hand_rest_frame()
    attrf(h.data, "infl", np.zeros(len(h.data.vertices)))
    lay = glochid_layout(fr)
    build_glochids("GLOCH_PALM", lay, rg)
    build_big_spines(fr)
    h_lights()
    bpy.app.driver_namespace["cactus_h"] = dict(fr=fr, lay=lay)
    for n in ("inflame", "glint"): sc[n] = 0.
    print("set H: glochids", len(lay), "palm C", tuple(round(x, 3) for x in fr["C"]))
    return fr

print("set_hand loaded")
