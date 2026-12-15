# One continuous rig: upper, 3 forearm twist bones, hand, 4 fingers x3, thumb x3. Weights are analytic, smoothed over the surface.
exec(open("D:/3d shorts/stitches/scripts/common_s.py").read())
S_ = V((0.247, 0.005, 1.185)); E_ = V((0.296, -0.006, 1.085)); W_ = V((0.374, -0.062, 0.885)); K_ = V((0.405, -0.112, 0.795))
THUMB = [V((.3705, -.1000, .8620)), V((.3687, -.1365, .8370)), V((.3699, -.1590, .8175)), V((.3686, -.1795, .8103))]
FN = ["index", "middle", "ring", "little", "thumb"]
sm_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def build_rig():
    g = D.objects["GHAND_RIG"].data.bones
    F = {k: [g[k + "1"].head_local.copy(), g[k + "2"].head_local.copy(), g[k + "3"].head_local.copy(), g[k + "3"].tail_local.copy()] for k in FN[:4]}
    F["thumb"] = THUMB
    arm = D.objects["ARM"]; me = arm.data; co = co_of(me); n = len(co)
    for nm in ("SRIG",):
        if D.objects.get(nm): D.objects.remove(D.objects[nm], do_unlink=True)
    ad = D.armatures.new("SRIG"); rig = D.objects.new("SRIG", ad); link(rig, "01_Arm")
    vl = bpy.context.view_layer
    for o in vl.objects: o.select_set(False)
    vl.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
    def bone(nm, h, t, par, z):
        b = eb.new(nm); b.head = h; b.tail = t; b.align_roll(V(z))
        if par: b.parent = eb[par]
    f = [E_.lerp(W_, i / 3) for i in range(4)]
    bone("upper", S_, E_, None, (0, -1, 0)); bone("fore1", f[0], f[1], "upper", (0, -1, 0)); bone("fore2", f[1], f[2], "fore1", (0, -1, 0)); bone("fore3", f[2], f[3], "fore2", (0, -1, 0))
    bone("hand", W_, K_, "fore3", (1, 0, 0))                 # local +Z = back of the hand; -X rotation = flexion toward the palm
    for k in FN:
        par = "hand"
        for i in range(3): bone(k + str(i + 1), F[k][i], F[k][i + 1], par, (1, 0, 0) if k != "thumb" else (.75, -.2, .6)); par = k + str(i + 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    # ---- weights
    def along(a, b):
        a = np.array(a); d = np.array(b) - a; L = np.linalg.norm(d); return ((co - a) @ (d / L)) / L
    tF = along(E_, W_); tH = along(W_, K_); bw = .035 / (W_ - E_).length
    wf = sm_(tF, -bw, bw); wh = sm_(tH, -.14, .18) * wf; wfa = wf - wh
    c = np.array([1 / 6, .5, 5 / 6]); x = np.clip(tF, c[0], c[2]); tri = np.array([np.clip(1 - np.abs(x - q) * 3, 0, 1) for q in c]); tri /= tri.sum(0)
    names = ["upper", "fore1", "fore2", "fore3", "hand"] + [k + str(i) for k in FN for i in (1, 2, 3)]
    W = np.zeros((n, len(names))); W[:, 0] = 1 - wf; W[:, 1:4] = (tri * wfa).T
    dist, us = [], []
    for k in FN:
        P = [np.array(q) for q in F[k]]; best = np.full(n, 9.); u = np.zeros(n); acc = 0.
        for i in range(3):
            d_ = P[i + 1] - P[i]; l_ = np.linalg.norm(d_); t = ((co - P[i]) @ d_) / l_ ** 2; tc = np.clip(t, -.45 if i == 0 else 0, 1.5 if i == 2 else 1)
            q = np.linalg.norm(co - P[i] - tc[:, None] * d_, axis=1); w = q < best; best[w] = q[w]; u[w] = acc + tc[w] * l_; acc += l_
        dist.append(best); us.append(u)
    dist = np.array(dist); near = dist.argmin(0); hw = np.zeros((n, 15))
    for j, k in enumerate(FN):
        P = [np.array(q) for q in F[k]]; L1 = np.linalg.norm(P[1] - P[0]); L2 = L1 + np.linalg.norm(P[2] - P[1]); u = us[j]
        if k == "thumb":
            lim = 1 - sm_(dist[j], .017 + .010 * (1 - sm_(u, .02, .045)), .027 + .012 * (1 - sm_(u, .02, .045)))
            own = (dist[j] < dist[:4].min(0) + .006) * lim; w1 = sm_(u, .000, .030) * own
        else:
            lim = 1 - sm_(dist[j], .014, .022); own = (near == j) * lim; w1 = sm_(u, -.004, .020) * own
        w2 = np.minimum(sm_(u, L1 - .008, L1 + .008), 1) * own; w3 = sm_(u, L2 - .006, L2 + .006) * own
        hw[:, 3 * j] = w1 - np.minimum(w2, w1); hw[:, 3 * j + 1] = np.minimum(w2, w1) - np.minimum(w3, w1); hw[:, 3 * j + 2] = np.minimum(w3, w1)
    hw /= np.maximum(hw.sum(1, keepdims=True), 1.)
    ed = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2); deg = np.bincount(ed.ravel(), minlength=n)[:, None]
    for it in range(14):
        s = np.zeros_like(hw); np.add.at(s, ed[:, 0], hw[ed[:, 1]]); np.add.at(s, ed[:, 1], hw[ed[:, 0]]); hw = .4 * hw + .6 * s / deg
    hw *= sm_(tH, -.02, .12)[:, None] * 1.; W[:, 5:] = hw * wh[:, None]; W[:, 4] = wh * (1 - hw.sum(1))
    arm.vertex_groups.clear()
    for j, nm in enumerate(names):
        vg = arm.vertex_groups.new(name=nm); w = np.round(W[:, j], 3); lay = {}
        for i in np.nonzero(w > .0015)[0]: lay.setdefault(float(w[i]), []).append(int(i))
        for val, ids in lay.items(): vg.add(ids, val, "REPLACE")
    for m in list(arm.modifiers): arm.modifiers.remove(m)
    md = arm.modifiers.new("Armature", "ARMATURE"); md.object = rig; md.use_deform_preserve_volume = True
    arm.parent = rig; arm.matrix_parent_inverse = M.Identity(4); arm.matrix_basis = M.Identity(4)
    old = D.objects.get("ARM_RIG")
    if old: D.objects.remove(old, do_unlink=True)
    for b in rig.pose.bones: b.rotation_mode = "XYZ"
    print("rig ok", len(rig.data.bones), "weight sum", W.sum(1).min(), W.sum(1).max()); return rig
if __name__ != "lib": build_rig()
