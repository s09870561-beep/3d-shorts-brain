# Veins v2: the oval cutaway window at the inner elbow (boolean cutter + layered cavity shader).
# exec(open(r"D:\3d shorts\veins\scripts\world\window.py").read())
exec(open(r"D:\3d shorts\veins\scripts\world\common_w.py").read())
from mathutils.bvhtree import BVHTree
from mathutils import kdtree

WA, WB = 0.040, 0.021        # oval semi-axes: along the arm / across (m)
DEPTH = 0.0130               # floor depth below the skin (vein rests on the muscle floor)
FAT_B = 0.0098               # fat / fascia boundary depth
LIP = 0.012                  # cutter extends this far above the skin
NT_, ND, NR, NC = 288, 56, 36, 8   # ring verts, wall rings, floor rings, top-cap rings
rng = np.random.default_rng(7)
def ART_Y(x): return -0.0135 + 0.0025 * np.sin(np.asarray(x) / 0.03)   # artery path across the window (y offset)

def fossa_frame():
    arm = D.objects['ARM']
    bools = [m for m in arm.modifiers if m.type == 'BOOLEAN']
    for m in bools: m.show_viewport = False          # raycast the uncut skin
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = arm.evaluated_get(dg); me = ev.to_mesh()
    mw = arm.matrix_world
    bvh = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
    for m in bools: m.show_viewport = True
    E = V((0.296, -0.006, 1.085)); Wr = V((0.374, -0.062, 0.885)); ax = (Wr - E).normalized()
    hits = []
    for s_ in np.linspace(-0.02, 0.02, 5):
        for t_ in np.linspace(-0.012, 0.012, 3):
            p = E + ax * s_ + V((1, 0, 0)) * t_
            h = bvh.ray_cast(p + V((0, -0.3, 0)), V((0, 1, 0)))
            if h[0]: hits.append(h)
    o = sum((h[0] for h in hits), V()) / len(hits)
    n = sum((h[1] for h in hits), V()).normalized()
    u = (ax - n * ax.dot(n)).normalized()          # along the arm, toward the hand
    v = n.cross(u)
    return o, u, v, n, bvh

def frame_matrix(o, u, v, n):
    Mx = M.Identity(4)
    for i in range(3):
        Mx[i][0], Mx[i][1], Mx[i][2], Mx[i][3] = u[i], v[i], n[i], o[i]
    return Mx

def globule_field(th, dep, centres):
    """bulge (m) for wall points given (theta*R_mean, depth) param coords"""
    pts = np.stack([th, dep], -1)
    kd = kdtree.KDTree(len(centres))
    for i, c in enumerate(centres): kd.insert((c[0], c[1], 0), i)
    kd.balance()
    out = np.zeros(len(pts))
    for i, (a, b) in enumerate(pts):
        for (co, j, dist) in kd.find_range((a, b, 0), 0.0045):
            rr = centres[j][2]
            if dist < rr:
                out[i] = max(out[i], np.sqrt(rr * rr - dist * dist) * 0.55)
    return out

def build_cutter(o, u, v, n):
    old = D.objects.get("WIN_CUTTER")
    if old: D.objects.remove(old, do_unlink=True)
    th = np.linspace(0, 2 * np.pi, NT_, endpoint=False)
    wob = 1 + 0.045 * np.sin(3 * th + 1.1) + 0.028 * np.sin(5 * th + 2.3) + 0.015 * np.sin(9 * th + .4)
    ex, ey = np.cos(th) * WA * wob, np.sin(th) * WB * wob
    perim = np.sqrt(np.diff(np.r_[ex, ex[0]]) ** 2 + np.diff(np.r_[ey, ey[0]]) ** 2)
    arc = np.r_[0, np.cumsum(perim)[:-1]]; L = perim.sum()
    def taper(d):  # d = depth >= 0
        return 1 - 0.30 * (np.clip(d / DEPTH, 0, 1) ** 1.2)
    rings = []
    # top cap (closed, above skin)
    for k in range(NC, 0, -1):
        f = k / NC
        rings.append(np.stack([ex * f, ey * f, np.full(NT_, LIP)], -1))
    rings.append(np.stack([ex, ey, np.full(NT_, LIP)], -1))
    # walls: from above the skin down to the floor
    deps = np.r_[np.linspace(-LIP, 0, 6)[1:-1], np.linspace(0, DEPTH, ND)]
    # fat globules on the wall (param: arc length, depth)
    cen = []
    tries = 0
    while len(cen) < 520 and tries < 20000:
        tries += 1
        a = rng.uniform(0, L); b = rng.uniform(0.0028, FAT_B - 0.0008); rr = rng.uniform(0.0016, 0.0029)
        if all((a - c[0]) ** 2 + (b - c[1]) ** 2 > (rr + c[2]) ** 2 * 0.62 for c in cen[-400:]):
            cen.append((a, b, rr))
    cen_wrap = cen + [(c[0] + L, c[1], c[2]) for c in cen if c[0] < 0.006] + [(c[0] - L, c[1], c[2]) for c in cen if c[0] > L - 0.006]
    for d in deps:
        s_ = taper(max(d, 0))
        bul = np.zeros(NT_)
        if 0.0022 < d < FAT_B:
            bul = globule_field(arc, np.full(NT_, d), cen_wrap)
        # muscle zone: faint fibre-bundle ridges
        if d > FAT_B + 0.0006:
            bul = 0.00025 * np.abs(np.sin(arc / 0.0026 * np.pi + 1.3 * np.sin(arc / 0.011))) ** 0.7
        rx, ry = ex * s_, ey * s_
        nr = np.stack([rx / (WA ** 2), ry / (WB ** 2)], -1); nr /= np.linalg.norm(nr, axis=1, keepdims=True)
        rings.append(np.stack([rx - nr[:, 0] * bul, ry - nr[:, 1] * bul, np.full(NT_, -max(d, -LIP) if d >= 0 else -d)], -1))
    # floor: concentric rings to the centre, muscle-bundle relief along u
    sF = taper(DEPTH)
    for k in range(1, NR + 1):
        f = 1 - k / NR
        x = ex * sF * f; y = ey * sF * f
        ph = y / 0.0062 * np.pi + 0.9 * np.sin(x / 0.017 + 0.7) + 0.35 * np.sin(x / 0.0071 + y / 0.004)
        relief = 0.0008 * np.abs(np.sin(ph)) ** 0.9 + 0.0003 * np.sin(x / 0.005 + 2 * np.sin(y / 0.009))
        # artery channel: a groove along the arm on the medial side
        ya = ART_Y(x)
        groove = -0.0042 * np.exp(-((y - ya) / 0.0034) ** 2)
        rings.append(np.stack([x, y, -DEPTH + (relief + groove) * (1 - f ** 6)], -1))
    rings = np.array(rings)                      # (nring, NT_, 3)
    nring = len(rings)
    verts_local = rings.reshape(-1, 3).tolist()
    top_c = len(verts_local); verts_local.append([0, 0, LIP])
    bot_c = len(verts_local); verts_local.append([0, 0, -DEPTH + 0.0016])
    faces = []
    for i in range(nring - 1):
        for j in range(NT_):
            a = i * NT_ + j; b = i * NT_ + (j + 1) % NT_
            faces.append((a, b, b + NT_, a + NT_))
    for j in range(NT_):
        faces.append((top_c, (j + 1) % NT_, j))
        a = (nring - 1) * NT_
        faces.append((a + j, a + (j + 1) % NT_, bot_c))
    me = D.meshes.new("WIN_CUTTER"); me.from_pydata(verts_local, [], faces); me.update()
    me.validate()
    ob = D.objects.new("WIN_CUTTER", me); link(ob, "02_Window")
    ob.matrix_world = frame_matrix(o, u, v, n)
    for p in me.polygons: p.use_smooth = True
    # make normals point outward
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    ob.display_type = 'WIRE'; ob.hide_render = True
    return ob

def frame_empty(o, u, v, n):
    e = D.objects.get("WIN_FRAME") or empty("WIN_FRAME", "02_Window", s=.02)
    e.matrix_world = frame_matrix(o, u, v, n); e.empty_display_type = 'ARROWS'
    return e

def cavity_material(fr):
    old = D.materials.get("Cavity")
    if old: old.name = "Cavity_old"
    s = NT("Cavity")
    P = s.tc("Object", fr)                       # window frame coords: x along arm, z out of the skin
    x, y, z = s.sep(P)
    dep = s.f("MULTIPLY", z, -1.)
    epi, derm = lin("#D99A80"), lin("#F2C7B4")
    fat, fat_dk, fat_lt = lin("#F2B530"), lin("#C97A12"), lin("#FAD566")
    fasc = lin("#E8E2D8")
    mus, mus_dk, mus_lt = lin("#8C1A1F"), lin("#45090D"), lin("#C04A40")
    # fat globule shading: voronoi cells in 3D, dark crevices
    vd = s.vor(s.vf("SCALE", P, sc=1.), 420., "F1", 1., "Distance")
    vd2 = s.vor(s.vf("SCALE", P, sc=1.), 420., "F2", 1., "Distance")
    edge = s.f("SUBTRACT", vd2, vd)
    glob = s.mr(edge, 0., .35, 0., 1., True)
    fatc = s.mix(glob, fat_dk, fat)
    fatc = s.mix(s.f("MULTIPLY", s.mr(vd, .0, .6, 1, 0, True), .35), fatc, fat_lt)
    # muscle: long bundles along the arm (x), separated by thin wet perimysium seams; fine fibres inside
    Pm = s.mp(P, sc=(18., 520., 40.))           # bundles are columns through depth: the floor relief must not slice cells into shards
    cell = s.vor(Pm, 1., "F1", 1., "Distance"); cell2 = s.vor(Pm, 1., "F2", 1., "Distance")
    cid = s.vor(Pm, 1., "F1", 1., "Color")
    seam = s.mr(s.f("SUBTRACT", cell2, cell), 0., .09, 1., 0., True)        # 1 on bundle borders (thin)
    fib = s.noise(s.mp(P, sc=(45., 5200., 260.)), 1., 3, .55)   # fibres are sheets through depth too (no z-slicing shards)
    tone = s.rgb(cid)[0]
    musc = s.mix(s.mr(tone, 0, 1), mus, mus_lt)
    musc = s.mix(s.f("MULTIPLY", s.mr(fib, .3, .7), .55), mus_dk, musc)
    musc = s.mix(s.f("MULTIPLY", seam, .35), musc, lin("#B06A62"))           # thin pinkish connective seams
    # stack the layers by depth
    c = s.mix(s.mr(dep, 0.0004, 0.0012), epi, derm)
    c = s.mix(s.mr(dep, 0.0022, 0.0030), c, fatc)
    c = s.mix(s.mr(dep, FAT_B - 0.0004, FAT_B), c, fasc)
    c = s.mix(s.mr(dep, FAT_B + 0.0003, FAT_B + 0.0009), c, musc)
    # cavity dirt: AO darkens the crevices and where vessels press into the tissue
    ao = s.n("ShaderNodeAmbientOcclusion"); ao.samples = 8; s.put(ao.inputs["Distance"], 0.0045)
    c = s.mix(s.f("MULTIPLY", s.f("SUBTRACT", 1., ao.outputs["AO"]), .55), c, lin("#3A0A08"), "MIX")
    rough = s.mr(dep, 0.0022, 0.003, .55, .32)
    rough = s.mix(s.mr(dep, FAT_B, FAT_B + 0.0009), rough, s.mr(fib, .3, .7, .52, .40))
    hb = s.f("ADD", s.f("MULTIPLY", glob, s.mr(dep, .0022, .003)), s.f("MULTIPLY", s.f("MULTIPLY", fib, .4), s.mr(dep, FAT_B, FAT_B + 0.001)))
    nrm = s.bump(hb, .22, .0005)          # no voronoi seams in the bump: their kinked gradient made white specular shards
    sh = s.bsdf(col=c, rough=rough, nrm=nrm, sss=.35, sssr=.003, spec=.42)
    sh.node.inputs["Subsurface Radius"].default_value = (1.0, .45, .25)
    return s.fin(sh)

def apply_boolean(cut):
    arm = D.objects["ARM"]
    for m in list(arm.modifiers):
        if m.type == 'BOOLEAN': arm.modifiers.remove(m)
    b = arm.modifiers.new("WINDOW", 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cut
    for solver in ("MANIFOLD", "EXACT"):
        try: b.solver = solver; break
        except TypeError: pass
    try: b.material_mode = 'TRANSFER'
    except Exception: pass
    return b

o, u, v, n, bvh = fossa_frame()
fr = frame_empty(o, u, v, n)
cut = build_cutter(o, u, v, n)
cm = cavity_material(fr)
cut.data.materials.clear(); cut.data.materials.append(cm)
# cutter follows the upper arm bone (the window sits on the elbow crease)
rig = D.objects["ARM_RIG"]
bpy.context.view_layer.update()
pb = rig.pose.bones["upper"]
bone_w = rig.matrix_world @ pb.matrix @ M.Translation((0, pb.length, 0))   # bone-parent space = tail
for ob_ in (cut, fr):
    mw = ob_.matrix_world.copy()
    ob_.parent = rig; ob_.parent_type = 'BONE'; ob_.parent_bone = "upper"
    ob_.matrix_parent_inverse = bone_w.inverted()
    ob_.matrix_basis = mw
bm_ = apply_boolean(cut)
print("window: o", tuple(round(c_, 4) for c_ in o), "n", tuple(round(c_, 3) for c_ in n), "solver", bm_.solver, "cutter verts", len(cut.data.vertices))
