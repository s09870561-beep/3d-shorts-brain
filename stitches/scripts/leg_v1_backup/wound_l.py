# The cut on the outer calf: the reel's parametric wound re-aimed at the leg, plus a running suture.
_w = open("D:/3d shorts/stitches/scripts/wound.py").read()
for a, b in (('"ARM_BASE"', '"LEG_BASE"'), ('"ARM_CUT"', '"LEG_CUT"'), ('"ARM_CUT_old"', '"LEG_CUT_old"'), ('"ARM"', '"LEG"'), ('"SRIG"', '"LEG_RIG"'),
             ("HL = .044 ", "HL = .0525 "), ("GM = .0172", "GM = .0046"), (".62 + .75 * np.clip(av", ".30 + .95 * np.clip(av"), ("np.arange(-.075, .0751, .001)", "np.arange(-.090, .0901, .001)"),
             ("((.068, .038, 6), (.058, .021, 6), (.052, .0095, 5))", "((.078, .034, 6), (.068, .020, 6), (.060, .0098, 5))"), ("< .074)", "< .086)"), ("(.073 - np.abs", "(.085 - np.abs"),
             ('("fore1", "fore2", "fore3", "upper", "hand")', '("shin.L",)'), ("def wave(u): return .0011 * np.sin(u / .0135 + .6) + .0005 * np.sin(u / .0051 + 2.)", "def wave(u): x = np.clip((u + HL) / (2 * HL), 0, 1); return -.0056 * np.sin(pi * x ** .78) + .0007 * np.sin(u / .0062 + 2.) + .0005 * np.sin(u / .0033)"),
             ("(1 - av / .02, 0, 1) ** 2", "(1 - av / .036, 0, 1) ** 2"), ("DEPTH = .0105", "DEPTH = .0085"),
             ("dict(enumerate(BONES))", "{g.index: g.name for g in D.objects['LEG'].vertex_groups}")):
    assert a in _w, a
    _w = _w.replace(a, b)
BN = [g.name for g in D.objects["LEG"].vertex_groups]; exec(_w); BONES = BN; HLmm = HL * 1000
def shin_rest():
    """world -> rest space for anything carried by the near shin"""
    rg = D.objects["LEG_RIG"]; bpy.context.view_layer.update(); pb = rg.pose.bones["shin.L"]; return (rg.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()).inverted()
def pix_ray(cam_, px, py, W=800, H=1422):
    setcam(cam_); bpy.context.view_layer.update(); c = sc.camera; m = c.matrix_world; d = V(((px / W - .5) * 20.25, (.5 - py / H) * 36, -c.data.lens)); return m.translation.copy(), (m.to_3x3() @ d).normalized()
def wound_frame(top=(383, 520), bot=(414, 885)):
    """aimed at the cut in Zack's frame 21: both ends ray-cast through the solved camera, then taken to rest space"""
    I = shin_rest(); I3 = I.to_3x3(); me = D.meshes["LEG_BASE"]; co = co_of(me); me.calc_loop_triangles(); tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", tri); bvh = BVHTree.FromPolygons(co.tolist(), tri.reshape(-1, 3).tolist()); pts = []
    for p in (top, bot): o, d = pix_ray("med", *p); h = bvh.ray_cast(I @ o, I3 @ d); pts.append(h[0])
    a, b = pts; print("cut length mm", round((b - a).length * 1000, 1)); ax = (b - a).normalized(); mid = (a + b) / 2; n = V((0, 0, 0)); cd = bvh.find_nearest(mid)[1]; o = bvh.ray_cast(mid + cd * .04, -cd)[0]
    for i in (-.03, -.015, 0, .015, .03):
        for j in (-.01, 0, .01): q = bvh.ray_cast(o + ax * i + ax.cross(cd) * j + cd * .05, -cd); n += q[1] if q[0] else V((0, 0, 0))
    n.normalize(); u = (ax - n * ax.dot(n)).normalized(); v = n.cross(u); m = M.Identity(4)
    for i in range(3): m[i][0], m[i][1], m[i][2], m[i][3] = u[i], v[i], n[i], o[i]
    return m, bvh
# ---- running suture. u runs down the leg, v across. SV = which v sign is screen-left
NL = 12; LU = np.linspace(-HL + .0022, HL - .0012, NL); HV = .0050; SL = .0021
def holes(i): k = (.45 + .75 * np.clip((LU[i] + .03) / .05, 0, 1)); return (LU[i] + SL * k, -HV), (LU[i] - SL * k, HV)         # screen-left, screen-right
def skin_pt(w, st, u, v, h=0.):
    u, v = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(v, float)); p = deform(u, v, np.where(v < 0, -1., 1.), st, w.hm); p[:, 2] += h; return p
def resample(P, n):
    P = np.array(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, k]) for k in range(3)], 1)
def crom(P, k=14):
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, k, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]
TR = .00060
def tube(name, P, mat, rad=TR, ns=12, step=.00022, taper=None):
    P = np.array(P); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = int(np.clip(L / step, 12, 2600)); P = resample(P, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; N = np.zeros_like(P); q = np.cross(T[0], (.3, .2, .9)); N[0] = q / np.linalg.norm(q)
    for i in range(1, n): q = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = q / np.linalg.norm(q)
    B = np.cross(T, N); a = np.arange(ns) / ns * 2 * pi; rr = (np.full(n, rad) if taper is None else rad * np.interp(np.linspace(0, 1, n), *taper))[:, None, None]; v = P[:, None] + rr * (N[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]); f = [(i * ns + j, i * ns + (j + 1) % ns, (i + 1) * ns + (j + 1) % ns, (i + 1) * ns + j) for i in range(n - 1) for j in range(ns)]
    f += [tuple(range(ns))[::-1], tuple((n - 1) * ns + j for j in range(ns))]; o = mesh(name, v.reshape(-1, 3), f, mat, "02_Wound"); attrf(o.data, "tl", np.repeat(np.linspace(0, L, n), ns)); attrf(o.data, "ta", np.tile(a, n)); return o
def carry(o, w):
    """wound-space object carried by the shin"""
    o.data.transform(w.m); vg = o.vertex_groups.new(name="shin.L"); vg.add(list(range(len(o.data.vertices))), 1., "REPLACE"); o.parent = D.objects["LEG_RIG"]; md = o.modifiers.new("Armature", "ARMATURE"); md.object = D.objects["LEG_RIG"]; return o
def over(w, st, i):
    (u0, v0), (u1, v1) = holes(i); a = skin_pt(w, st, u0, v0)[0]; b = skin_pt(w, st, u1, v1)[0]; P = [a + (0, -.0002, -.0024), a + (0, -.0001, -.0006)]; g = b[1] - a[1]
    for t in (.06, .18, .36, .5, .64, .82, .94): q = a + (b - a) * t; s_ = skin_pt(w, st, u0 + (u1 - u0) * t, v0 if t < .2 else v1 if t > .8 else 0.)[0]; P.append(np.array([q[0] - .0011 * np.sin(pi * t) + .0005 * np.exp(-t / .12), q[1], max(a[2], b[2]) * .5 + min(a[2], b[2]) * .5 + TR * .6 + .0036 * np.sin(pi * t) ** .7]))
    return P + [b + (0, .0001, -.0006), b + (0, .0002, -.0024)]
def suture(w, st, count, tail, mat):
    """count loops laid; tail: None or a list of wound-space points that the free end follows after the last hole"""
    for o in [o for o in D.objects if o.name.startswith("SUT_T")]: D.objects.remove(o, do_unlink=True)
    for i in range(count):
        carry(tube("SUT_T_over%02d" % i, crom(over(w, st, i)), mat), w)
        if i < count - 1 or tail == "under":
            (ua, va), (ub, vb) = holes(i)[0], holes(min(i + 1, NL - 1))[1]; a = skin_pt(w, st, ua, va)[0]; b = skin_pt(w, st, ub, vb)[0]; m_ = (a + b) / 2; y0 = skin_pt(w, st, m_[0], -1e-6)[0]; y1 = skin_pt(w, st, m_[0], 1e-6)[0]; z = min(y0[2], y1[2]) - .0024
            carry(tube("SUT_T_in%02d" % i, crom([a + (0, 0, -.0024), np.array([m_[0] - .0004, y0[1] - .0010, z]), np.array([m_[0], (y0[1] + y1[1]) / 2, z - .0003]), np.array([m_[0] + .0004, y1[1] + .0010, z]), b + (0, 0, -.0024)]), mat), w)
def hole_attr(w, n):
    me = D.objects["LEG"].data; u = np.empty(len(me.vertices), np.float32); v = u.copy(); me.attributes["wu"].data.foreach_get("value", u); me.attributes["wv"].data.foreach_get("value", v); d = np.full(len(u), 99.)
    for i in range(n):
        for (a, b) in holes(i): d = np.minimum(d, np.hypot(u - a * 1000, v - b * 1000))
    attrf(me, "hole", d)
def thread_material():
    s = NT(mat_replace("Suture")); tl, ta = s.attr("tl"), s.attr("ta"); br = s.f("MAXIMUM", s.f("SINE", s.f("ADD", s.f("MULTIPLY", tl, 2 * pi / .0016), s.f("MULTIPLY", ta, 2.))), s.f("SINE", s.f("SUBTRACT", s.f("MULTIPLY", tl, 2 * pi / .0016), s.f("MULTIPLY", ta, 2.))))
    c = s.mix(s.mr(br, -.4, .6, 0, 1, True), lin("#DCDEDE"), lin("#F2F2EF")); sh = s.bsdf(col=c, rough=.42, nrm=s.bump(br, .25, .00006), sss=.15, sssr=.0006, spec=.5, coat=.25, coatr=.25); return s.fin(sh)
