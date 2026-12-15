# World pose of the arm, and a contact solver that wraps every finger round the orange (bone chains only, then checked on the mesh).
ORR = .0375; SLOPE = 73.; WFLEX = 36.                         # orange radius, forearm slope below horizontal, wrist flexion
def rest_mats():
    return {b.name: b.matrix_local.copy() for b in D.objects["SRIG"].data.bones}, {b.name: (b.parent.name if b.parent else None) for b in D.objects["SRIG"].data.bones}
def fk(rot, RM, PA):
    """bone name -> pose matrix in armature space; rot: name -> Euler xyz degrees"""
    out = {}
    for n in PA:                                               # bones are stored parent-first
        loc = (RM[PA[n]].inverted() @ RM[n]) if PA[n] else RM[n]; base = out[PA[n]] @ loc if PA[n] else loc
        e = rot.get(n); out[n] = base @ Euler([R(x) for x in e], "XYZ").to_matrix().to_4x4() if e else base
    return out
def palm_frame(P):
    """from pose matrices: palm point, outward normal N, finger direction F, across A (index -> little)"""
    h = P["hand"]; N = -(h.to_3x3() @ V((0, 0, 1))).normalized(); F = (h.to_3x3() @ V((0, 1, 0))).normalized()
    A = (P["little1"].translation - P["index1"].translation); A = (A - N * A.dot(N) - F * A.dot(F)).normalized()
    c = (P["index1"].translation + P["middle1"].translation + P["ring1"].translation + P["little1"].translation) / 4
    return c, N, F, A
def blen(n): return D.objects["SRIG"].data.bones[n].length
RF = dict(index=.0085, middle=.0088, ring=.0084, little=.0074, thumb=.0105)
def solve_grip(rot, C, rad, squeeze=0.):
    """rot: base rotations (fore/hand); C: orange centre in armature space. Returns rot with the finger angles solved."""
    RM, PA = rest_mats(); rot = dict(rot)
    def cost(k, a):
        r_ = dict(rot)
        if k == "thumb": r_["thumb1"] = (a[0], a[1], a[2]); r_["thumb2"] = (a[3], 0, 0); r_["thumb3"] = (a[4], 0, 0)
        else: r_[k + "1"] = (a[0], 0, a[3]); r_[k + "2"] = (a[1], 0, 0); r_[k + "3"] = (a[2], 0, 0)
        P = fk(r_, RM, PA); e = 0.
        for i, wt in (("1", .25), ("2", 1.), ("3", 1.6)):
            m = P[k + i]; L = blen(k + i)
            for t in ((.35, .7, 1.) if i != "3" else (.4, .75)):
                d = (m @ V((0, L * t, 0)) - C).length - (rad + RF[k] - squeeze); e += wt * (d * 1000) ** 2 * (4. if d < 0 else 1.)
        if k == "thumb":
            m = P["thumb3"]; tip = m @ V((0, blen("thumb3") * .7, 0)); back = (m.to_3x3() @ V((0, 0, 1))).normalized()
            e += 60 * (1 - back.dot((tip - C).normalized())) ** 1           # pad faces the orange
            e += 900 * max(0, (tip - C).normalized().dot(TH_DIR) * -1 + .80) ** 2 + .02 * (a[0] ** 2 + a[2] ** 2) * .5 + .01 * a[1] ** 2 + .02 * a[3] ** 2 + .03 * (a[4] + 15) ** 2
        else:
            e += .004 * (a[0] + 35) ** 2 + .006 * (a[1] + 45) ** 2 + .012 * (a[2] - a[1] * .6) ** 2 + .12 * a[3] ** 2
            e += 5. * (max(0, a[0] - 5) ** 2 + max(0, a[1] - 2) ** 2 + max(0, a[2] - 0) ** 2)
        return e
    P0 = fk(rot, RM, PA); c, N, F, A = palm_frame(P0)
    TH_DIR = (-A * .62 + N * .62 + F * .25).normalized()                        # where on the orange the thumb pad should sit: near the camera-side crown
    for k in FN_:
        a = np.array([-20., 10., 0., -10., -15.]) if k == "thumb" else np.array([-35., -45., -25., 0.]); st = np.full(len(a), 14.); best = cost(k, a)
        for it in range(90):                                                  # pattern search
            imp = False
            for i in range(len(a)):
                for s in (1, -1):
                    b = a.copy(); b[i] += s * st[i]; e = cost(k, b)
                    if e < best: a, best, imp = b, e, True; st[i] *= 1.25; break
                else: st[i] *= .55
            if st.max() < .05: break
        if k == "thumb": rot["thumb1"] = tuple(a[:3]); rot["thumb2"] = (a[3], 0, 0); rot["thumb3"] = (a[4], 0, 0)
        else: rot[k + "1"] = (a[0], 0, a[3]); rot[k + "2"] = (a[1], 0, 0); rot[k + "3"] = (a[2], 0, 0)
        print(k, "cost", round(best, 1), [round(x, 1) for x in a])
    return rot
FN_ = ["index", "middle", "ring", "little", "thumb"]
def apply_pose(rot):
    rg = D.objects["SRIG"]
    for b in rg.pose.bones: b.rotation_mode = "XYZ"; e = rot.get(b.name, (0, 0, 0)); b.rotation_euler = [R(x) for x in e]
def place_arm():
    """forearm slopes SLOPE deg below horizontal toward frame-left; palm normal up-left; thumb side toward the camera (-Y)."""
    rg = D.objects["SRIG"]; d = (W_ - E_).normalized(); n = V((-1, 0, 0)); n = (n - d * n.dot(d)).normalized(); t = -d.cross(n)
    s, c = math.sin(R(SLOPE)), math.cos(R(SLOPE)); d2 = V((-c, 0, -s)); n2 = V((-s, 0, c)); t2 = V((0, -1, 0))
    A_ = M((d, n, t)).transposed(); B_ = M((d2, n2, t2)).transposed(); Rm = (B_ @ A_.inverted()).to_4x4()
    rg.matrix_world = Rm @ M.Translation(-E_.lerp(W_, .55))                     # world origin = mid-forearm axis
W_ = V((0.374, -0.062, 0.885)); E_ = V((0.296, -0.006, 1.085))

def arm_setup():
    """final base pose + solved grip; returns (rot, C) with C = orange centre in rig space"""
    place_arm(); rot = {"hand": (-WFLEX + 8, 0, 0), "fore3": (0, 0, 0)}; RM, PA = rest_mats(); P = fk(rot, RM, PA); c, N, F, A = palm_frame(P); C = c + N * (ORR + .0125) - F * .004 - A * .004
    rot = solve_grip(rot, C, ORR); apply_pose(rot); D.objects["ORANGE"].matrix_world = M.Translation(D.objects["SRIG"].matrix_world @ C) @ Euler((R(38), R(-22), 0)).to_matrix().to_4x4(); return rot, C
def camp(az, el, dist, t, lens=60, roll=0., foc=0., fst=2.8):
    a, e = R(az), R(el); d = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); cam(V(t) + d * dist, V(t), lens, foc, fst, roll)

def orange_base():
    """dense copy of the peel (about 1 mm edges) whose vertices can dent"""
    o = D.objects["ORANGE"]
    if not D.meshes.get("ORANGE_BASE"):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True)
        me = D.meshes.new("ORANGE_BASE"); bm.to_mesh(me); bm.free(); me.use_fake_user = True
        for x in o.data.materials: me.materials.append(x)
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); o.data = me.copy()
    return o, co_of(D.meshes["ORANGE_BASE"])
def orange_dent(amount=1.):
    """push the peel out of every finger capsule, bulge it between them"""
    o, b = orange_base(); rg = D.objects["SRIG"]; bpy.context.view_layer.update(); Mi = o.matrix_world.inverted() @ rg.matrix_world; rr = np.linalg.norm(b, axis=1, keepdims=True); n = b / (rr + 1e-9); push = np.zeros(len(b))
    for k in FN_:
        for i in "123":
            pb = rg.pose.bones[k + i]; p0 = np.array(Mi @ pb.head); d = np.array(Mi @ pb.tail) - p0; L = np.linalg.norm(d); tt = np.clip(((b - p0) @ d) / L ** 2, 0, .92 if i == "3" else 1); q = np.linalg.norm(b - p0 - tt[:, None] * d, axis=1)
            pen = RF[k] * (1.04 if i != "3" else .98) - q; push = np.maximum(push, np.log1p(np.exp(np.clip(pen / .0011, -20, 20))) * .0011)
    push *= amount; bul = push.mean() * 1.6 * np.exp(-push / .0008); o.data.vertices.foreach_set("co", (b - n * push[:, None] + n * bul[:, None]).ravel()); o.data.update(); return push.max() * 1000
