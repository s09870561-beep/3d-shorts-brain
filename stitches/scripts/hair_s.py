# Fine arm hair. Roots live on the uncut rest skin; each strand carries its root's bone weights and is carried by the wound's skin pull. Shaved round the wound.
N_HAIR = 5200; H_NS, H_SEG = 6, 3
def hair_material():
    s = NT(mat_replace("ArmHairS")); t = s.attr("hair_t"); i_ = s.attr("hid"); age = s.prop("age"); c = s.mix(i_, lin("#5A3B26"), lin("#9A7048")); c = s.mix(s.f("MULTIPLY", age, .85), c, lin("#C9C5BE")); c = s.mix(s.f("MULTIPLY", t, .5), c, lin("#C9A27A"))
    sh = s.bsdf(col=c, rough=.40, spec=.4, sss=.2, sssr=.0003); s.put(sh.node.inputs["Alpha"], s.mr(t, .55, 1., .85, .10)); m = s.fin(sh); m.surface_render_method = "DITHERED"; return m
def hair_build(w):
    rg = np.random.default_rng(23); me = D.meshes["ARM_BASE"]; rest = co_of(me); me.calc_loop_triangles(); tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
    E, Wr = np.array(E_), np.array(W_); ax = (Wr - E) / np.linalg.norm(Wr - E); L_ = np.linalg.norm(Wr - E); c = rest[tri].mean(1); s_ = (c - E) @ ax / L_
    Mi = np.array(w.m.inverted()); cw = c @ Mi[:3, :3].T + Mi[:3, 3]
    dens = np.clip((s_ + .35) / .25, 0, 1) * np.clip((1.10 - s_) / .18, 0, 1); a_, b_, c_ = (rest[tri[:, k]] for k in range(3)); cr = np.cross(b_ - a_, c_ - a_); area = np.linalg.norm(cr, axis=1) / 2
    e = np.sqrt((cw[:, 0] / .058) ** 2 + (cw[:, 1] / .017) ** 2); dens *= np.where(cw[:, 2] > -.03, np.clip((e - 1.) / .35, 0, 1), 1.); p = area * dens; pick = rg.choice(len(tri), N_HAIR, p=p / p.sum())
    u = rg.random(N_HAIR); v = rg.random(N_HAIR); fl = u + v > 1; u[fl] = 1 - u[fl]; v[fl] = 1 - v[fl]; k = 1 - u - v; T = tri[pick]; root = k[:, None] * rest[T[:, 0]] + u[:, None] * rest[T[:, 1]] + v[:, None] * rest[T[:, 2]]; nr = cr[pick] / (2 * area[pick][:, None] + 1e-15)
    comb_ = ax[None] + rg.normal(0, .30, (N_HAIR, 3)); comb_ -= (comb_ * nr).sum(1, keepdims=True) * nr; comb_ /= np.linalg.norm(comb_, axis=1, keepdims=True); sd = np.cross(nr, comb_); ln = rg.uniform(.004, .0105, N_HAIR); tt = np.linspace(0, 1, H_NS); curl = rg.normal(0, .18, N_HAIR); lf = rg.uniform(.10, .30, N_HAIR)
    C = root[:, None] + comb_[:, None] * (ln[:, None] * tt)[..., None] + nr[:, None] * (ln[:, None] * lf[:, None] * np.sin(np.pi * tt * .72) + .00003)[..., None] + sd[:, None] * (ln[:, None] * curl[:, None] * tt ** 2)[..., None]
    rad = .000034 * (1 - tt * .8); an = np.arange(H_SEG) / H_SEG * 2 * np.pi; vv = C[:, :, None] + (sd[:, None, None] * np.cos(an)[None, None, :, None] + nr[:, None, None] * np.sin(an)[None, None, :, None]) * rad[None, :, None, None]
    nv = H_NS * H_SEG; f = []
    for i in range(N_HAIR):
        for a in range(H_NS - 1):
            for j in range(H_SEG): q = i * nv + a * H_SEG; f.append((q + j, q + (j + 1) % H_SEG, q + H_SEG + (j + 1) % H_SEG, q + H_SEG + j))
    for n_ in ("ARM_HAIR", "ARM_HAIR_S"):
        if D.objects.get(n_): D.objects.remove(D.objects[n_], do_unlink=True)
    ob = mesh("ARM_HAIR_S", vv.reshape(-1, 3), f, hair_material(), "01_Arm"); attrf(ob.data, "hair_t", np.tile(np.repeat(tt, H_SEG), N_HAIR)); attrf(ob.data, "hid", np.repeat(rg.uniform(0, 1, N_HAIR), nv)); ob.parent = D.objects["SRIG"]; ob.matrix_parent_inverse = M.Identity(4)
    copy_weights(ob, np.repeat(root, nv, 0)); md = ob.modifiers.new("Armature", "ARMATURE"); md.object = D.objects["SRIG"]; md.use_deform_preserve_volume = True; ob.visible_shadow = False   # sub-pixel hairs cast fat shadow blobs that read as moles
    rl = root @ Mi[:3, :3].T + Mi[:3, 3]; near = np.nonzero((np.abs(rl[:, 0]) < .07) & (np.abs(rl[:, 1]) < REACH) & (rl[:, 2] > -.03))[0]; w.hair = dict(v=vv.reshape(N_HAIR, nv, 3), near=near, rl=rl[near]); return ob
def hair_set(w, st):
    h = w.hair; r_ = h["rl"]; d = deform(r_[:, 0], r_[:, 1], np.sign(r_[:, 1]), st, w.hm, r_[:, 2]) - r_; off = d @ w.Mn[:3, :3].T; v = h["v"].copy(); v[h["near"]] += off[:, None]; me = D.objects["ARM_HAIR_S"].data; me.vertices.foreach_set("co", v.ravel()); me.update()
