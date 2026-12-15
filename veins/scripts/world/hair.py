# Veins v2: fine arm hair around the window. Strands are built in REST space, carry the arm's bone weights
# (barycentric from the root face) and get the same Armature modifier, so they follow every pose.
# Hairs inside the open window are hidden in the shader (scene prop win_open scales the oval).
# exec(open(r"D:\3d shorts\veins\scripts\world\hair.py").read())
exec(open(r"D:\3d shorts\veins\scripts\world\common_w.py").read())
WA, WB = 0.040, 0.021
N_HAIR = 2600
rng = np.random.default_rng(23)

def hair_material():
    s = NT(mat_replace("ArmHair"))
    t = s.attr("hair_t")                 # 0 root -> 1 tip
    wx, wy = s.attr("wx"), s.attr("wy")  # root position in window space
    op = s.prop("win_open")
    sx = s.f("ADD", s.f("MULTIPLY", WA, op), 0.0015); sy = s.f("ADD", s.f("MULTIPLY", WB, op), 0.0015)
    e = s.f("ADD", s.f("POWER", s.f("DIVIDE", wx, sx), 2.), s.f("POWER", s.f("DIVIDE", wy, sy), 2.))
    vis = s.f("GREATER_THAN", e, 1.45)       # keep a hair-free margin so strands never lie across the open window
    c = s.mix(t, lin("#4A3222"), lin("#A07B58"))
    sh = s.bsdf(col=c, rough=.38, spec=.5, sss=.2, sssr=.0003)
    s.put(sh.node.inputs["Alpha"], s.f("MULTIPLY", vis, s.mr(t, .85, 1., 1., .25)))
    m = s.fin(sh); m.surface_render_method = "DITHERED"
    return m

def build_hair():
    arm = D.objects["ARM"]; me = arm.data; fr = D.objects["WIN_FRAME"]
    rest = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", rest); rest = rest.reshape(-1, 3)
    # posed, uncut positions (same vertex order) to choose the region and the window mask
    bools = [m for m in arm.modifiers if m.type == 'BOOLEAN']
    for m in bools: m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = arm.evaluated_get(dg); em = ev.to_mesh()
    posed = np.empty(len(em.vertices) * 3); em.vertices.foreach_get("co", posed); posed = posed.reshape(-1, 3)
    ev.to_mesh_clear()
    for m in bools: m.show_viewport = True
    Mf = np.array(fr.matrix_world.inverted() @ arm.matrix_world)
    pw = posed @ Mf[:3, :3].T + Mf[:3, 3]                    # posed verts in window space
    tri = np.array([list(p.vertices)[:3] for p in me.polygons if len(p.vertices) >= 3])
    quads = [list(p.vertices) for p in me.polygons if len(p.vertices) == 4]
    tri = np.vstack([tri, np.array([[q[0], q[2], q[3]] for q in quads])]) if quads else tri
    c = pw[tri].mean(1)
    reg = (np.abs(c[:, 0]) < 0.13) & (np.abs(c[:, 1]) < 0.06) & (c[:, 2] > -0.025)
    tri = tri[reg]
    a_, b_, c_ = rest[tri[:, 0]], rest[tri[:, 1]], rest[tri[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b_ - a_, c_ - a_), axis=1)
    pick = rng.choice(len(tri), N_HAIR, p=area / area.sum())
    u = rng.random(N_HAIR); v = rng.random(N_HAIR); fl = u + v > 1; u[fl] = 1 - u[fl]; v[fl] = 1 - v[fl]; w = 1 - u - v
    T = tri[pick]
    root_r = w[:, None] * rest[T[:, 0]] + u[:, None] * rest[T[:, 1]] + v[:, None] * rest[T[:, 2]]
    root_w = w[:, None] * pw[T[:, 0]] + u[:, None] * pw[T[:, 1]] + v[:, None] * pw[T[:, 2]]
    nrm = np.cross(rest[T[:, 1]] - rest[T[:, 0]], rest[T[:, 2]] - rest[T[:, 0]]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    # comb direction: down the arm (elbow -> wrist, rest space), projected onto the skin, with jitter
    E = np.array((0.296, -0.006, 1.085)); Wr = np.array((0.374, -0.062, 0.885))
    comb = (Wr - E) / np.linalg.norm(Wr - E)
    comb = comb[None, :] + rng.normal(0, .35, (N_HAIR, 3))
    comb -= (comb * nrm).sum(1, keepdims=True) * nrm; comb /= np.linalg.norm(comb, axis=1, keepdims=True)
    side = np.cross(nrm, comb)
    L = rng.uniform(0.0022, 0.0055, N_HAIR); lift = np.radians(rng.uniform(14, 32, N_HAIR))
    NS, NSEG = 6, 3
    verts, faces, ht, wx, wy, owner = [], [], [], [], [], []
    for i in range(N_HAIR):
        base = len(verts)
        for k in range(NS):
            t = k / (NS - 1)
            ang = lift[i] * (1 - t) ** 1.4                        # leaves the skin at an angle, then lies down
            dirv = comb[i] * np.cos(ang) + nrm[i] * np.sin(ang)
            p = root_r[i] + comb[i] * (L[i] * t) + nrm[i] * (L[i] * 0.22 * np.sin(np.pi * t * .8) + 0.00004)
            rad = 0.000038 * (1 - t) + 0.000008
            for j in range(NSEG):
                a = 2 * np.pi * j / NSEG
                verts.append(p + (side[i] * np.cos(a) + np.cross(dirv, side[i]) * np.sin(a)) * rad)
                ht.append(t); wx.append(root_w[i, 0]); wy.append(root_w[i, 1]); owner.append(i)
        for k in range(NS - 1):
            for j in range(NSEG):
                a0 = base + k * NSEG + j; a1 = base + k * NSEG + (j + 1) % NSEG
                faces.append((a0, a1, a1 + NSEG, a0 + NSEG))
    old = D.objects.get("ARM_HAIR")
    if old: D.objects.remove(old, do_unlink=True)
    hm = D.meshes.new("ARM_HAIR"); hm.from_pydata(np.array(verts).tolist(), [], faces); hm.update()
    hm.polygons.foreach_set("use_smooth", [True] * len(hm.polygons))
    attrf(hm, "hair_t", ht); attrf(hm, "wx", wx); attrf(hm, "wy", wy)
    hm.materials.append(hair_material())
    ob = D.objects.new("ARM_HAIR", hm); link(ob, "01_Arm")
    ob.matrix_world = arm.matrix_world.copy()
    # bone weights from the root face (barycentric) for every strand vertex
    owner = np.array(owner)
    for vg in arm.vertex_groups:
        gi = vg.index
        wv = np.zeros(len(me.vertices))
        for v_ in me.vertices:
            for g in v_.groups:
                if g.group == gi: wv[v_.index] = g.weight
        wroot = w * wv[T[:, 0]] + u * wv[T[:, 1]] + v * wv[T[:, 2]]
        vals = wroot[owner]
        hg = ob.vertex_groups.new(name=vg.name)
        for val in np.unique(np.round(vals, 3)):
            if val <= 0.001: continue
            hg.add(np.where(np.round(vals, 3) == val)[0].tolist(), float(val), 'REPLACE')
    md = ob.modifiers.new("Armature", 'ARMATURE'); md.object = D.objects["ARM_RIG"]; md.use_deform_preserve_volume = True
    ob.parent = D.objects["ARM_RIG"]; ob.matrix_parent_inverse = D.objects["ARM_RIG"].matrix_world.inverted()
    return ob

if "win_open" not in sc: sc["win_open"] = 1.0
h = build_hair()
print("hair strands", N_HAIR, "verts", len(h.data.vertices))
