# S04-S08 (331-894) on set H. exec after set_hand.py, set_fix.py, anim_k.py, anim_late.py.

def nrm(v): return V(v).normalized()

def hand_keys():
    P_ar, n_ar = bpy.app.driver_namespace["cactus_h"]["areole"]
    A = dict(C=P_ar + V((.085, -.075, -.015)), N=nrm((-.8, -.55, .05)), F=nrm((.15, .05, 1.)))
    Pp = dict(C=P_ar + n_ar * .0075 + V((.004, 0, .006)), N=-n_ar, F=nrm((.05, 0, 1.)))
    S_ = dict(C=HO + V((.06, -.17, .37)), N=V((0, -1, 0)), F=nrm((-.06, 0, 1.)))
    return A, Pp, S_

def hblend(a, b, t):
    return dict(C=V(a["C"]).lerp(V(b["C"]), t), N=V(a["N"]).lerp(V(b["N"]), t).normalized(), F=V(a["F"]).lerp(V(b["F"]), t).normalized())

def hand_state(f):
    A, Pp, S_ = hand_keys()
    if f < 404:
        h = dict(A); h["C"] = V(A["C"]) + V((0, 0, .002 * math.sin(f / 9.)))
    elif f < 413:
        h = hblend(A, Pp, ease5(seg(f, 404, 413)) ** 1.2)
    elif f < 417:
        k = seg(f, 413, 417); h = dict(Pp); h["C"] = V(Pp["C"]) - V(Pp["N"]) * .0018 * math.sin(math.pi * k)   # presses in, settles
    elif f < 440:
        k = ease5(seg(f, 417, 440)); h = hblend(Pp, S_, k)
        h["C"] = V(h["C"]) + V((0, -.03, .02)) * math.sin(math.pi * k)                                       # recoils toward camera
    else:
        h = dict(S_)
        h["C"] = V(S_["C"]) + V((.0008 * math.sin(f / 23.), 0, .0012 * math.sin(f / 31.)))                 # alive, barely
        if 447 <= f < 453:                                                                                      # tape slap: palm gives
            h["C"] = V(h["C"]) + V((0, .0035, 0)) * math.sin(math.pi * seg(f, 447, 453)) * math.exp(-seg(f, 447, 453) * 1.5)
    return h

def place_hand(f):
    fr = palm_frame(); h = hand_state(f)
    D.objects["HAND_RIG"].matrix_world = hand_matrix(h["C"], h["N"], h["F"], fr)
    return h

# ---------------------------------------------------------------- tweezers (generic grip)
def tweezers_at(grip, d, face, scale, want):
    """Prong tips centred on `grip`, pointing along -d, prongs opening along `face`, inner gap `want` (m)."""
    o = D.objects["TWEEZERS"]; me = o.data
    rest = np.empty(len(me.vertices) * 3); me.attributes["rest_co"].data.foreach_get("vector", rest); rest = rest.reshape(-1, 3)
    y0, y1 = rest[:, 1].min(), rest[:, 1].max(); zc = .5 * (rest[:, 2].min() + rest[:, 2].max())
    tipz = rest[rest[:, 1] > y1 - .003][:, 2]; gap = (tipz.max() - tipz.min()) - .002
    dd = np.clip((rest[:, 1] - y0) / (y1 - y0), 0, 1) ** 1.3
    shift = .5 * max(0., gap - want / scale) * dd
    new = rest.copy(); new[:, 2] -= np.sign(rest[:, 2] - zc) * shift
    me.vertices.foreach_set("co", new.ravel()); me.update()
    xc = .5 * (rest[:, 0].min() + rest[:, 0].max())
    Y = -nrm(d); Z = (V(face) - Y * V(face).dot(Y)).normalized(); X = Y.cross(Z)
    Rm = M.Identity(4)
    for i in range(3): Rm[i][0], Rm[i][1], Rm[i][2] = X[i], Y[i], Z[i]
    o.matrix_world = M.Translation(V(grip)) @ Rm @ M.Diagonal((scale,) * 3 + (1,)) @ M.Translation(-V((xc, y1 - .0015, zc)))
    o.hide_render = False; o.hide_viewport = False
    return o

def tweezers_hide():
    o = D.objects["TWEEZERS"]; o.hide_render = True; o.hide_viewport = True

# ---------------------------------------------------------------- glochid bookkeeping (palm)
def gl_info():
    h = bpy.app.driver_namespace["cactus_h"]
    if "uvh" in h: return h
    fr = h["fr"]; lay = h["lay"]; C, A, F = np.array(fr["C"]), np.array(fr["A"]), np.array(fr["F"])
    rel = lay[:, 0:3] - C
    h["u"] = rel @ A; h["v"] = rel @ F
    rng = np.random.default_rng(77)
    tufts = int(lay[:, 7].max()) + 1
    taken = rng.uniform(size=tufts) < .30                                   # tape takes ~30 % of the tufts
    h["taken"] = taken[lay[:, 7].astype(int)]
    h["stay"] = rng.uniform(size=len(lay)) < .05                            # 5 % stay after the peel ("95 % gone")
    h["uvh"] = True
    return h

def gl_offsets_with_sheet(g_name, wdir, wp, rigid=None, sel=None):
    """Glochids that ride a peeling sheet: move their 7 verts with the sheet's peel map (rig space)."""
    h = gl_info(); lay = h["lay"]; n = len(lay)
    fr = h["fr"]; C, A, F, N = np.array(fr["C"]), np.array(fr["A"]), np.array(fr["F"]), np.array(fr["N"])
    base = _gl_geo(lay, np.ones(n)).reshape(n, 7, 3)
    rel = base - C; u = rel @ A; v = rel @ F; hh = rel @ N
    # surface height at each glochid base: use its own base vertex height as zero
    h0 = hh[:, :6].mean(1, keepdims=True); hrel = hh - h0
    g = dict(S=(base - (hh - h0)[..., None] * N).reshape(-1, 3), N=np.tile(N, (n * 7, 1)), U=u.ravel(), V=v.ravel())
    w = u * wdir[0] + v * wdir[1]
    lifted = (w.mean(1) < wp)[:, None]                                       # once free, the shaft that was in the skin bristles out of the sheet
    hsign = np.where(lifted, -1.4, 1.)
    moved = peel_map(g, wdir, wp, (hrel * hsign).ravel()).reshape(n, 7, 3)
    if rigid is not None:
        mm = np.array(rigid); moved = moved @ mm[:3, :3].T + mm[:3, 3]
    if sel is not None: moved = np.where(sel[:, None, None], moved, base)
    return moved

def set_gl_verts(arr):
    o = D.objects["GLOCH_PALM"]; o.data.vertices.foreach_set("co", np.asarray(arr).ravel()); o.data.update()

# ---------------------------------------------------------------- sheets
def sheet_pose(name, wdir=None, wp=-1., rigid=None, approach=0., squash=0.):
    g = bpy.app.driver_namespace["cactus_sheets"][name]
    if wdir is None: pts = g["S"].reshape(-1, 3).copy()
    else: pts = peel_map(g, wdir, wp)
    if approach:
        fr = palm_frame(); N = np.array(fr["N"]); pts = pts + N * approach
    if rigid is not None:
        mm = np.array(rigid); pts = pts @ mm[:3, :3].T + mm[:3, 3]
    o = D.objects[name]; o.data.vertices.foreach_set("co", pts.ravel()); o.data.update()
    return pts

def gauze_drop(k, f):
    """k 0..1 landing progress; centre lands first, edges flutter down after."""
    g = bpy.app.driver_namespace["cactus_sheets"]["GAUZE"]; fr = palm_frame(); N = np.array(fr["N"])
    S = g["S"].reshape(-1, 3); r = np.hypot(g["U"], g["V"]).ravel() / (SHEET * .7)
    land = np.clip((k * 1.5 - r * .5), 0, 1); land = land * land * (3 - 2 * land)
    air = .045 * (1 - land) + .004 * (1 - land) * np.sin(f * .5 + g["U"].ravel() * 120) * np.cos(g["V"].ravel() * 90)
    over = .0012 * np.sin(np.pi * land) * (land < 1)
    pts = S + N * (air + over)[:, None]
    o = D.objects["GAUZE"]; o.data.vertices.foreach_set("co", pts.ravel()); o.data.update()

def rig_world(): return D.objects["HAND_RIG"].matrix_world

# ---------------------------------------------------------------- cameras on set H
def cam_h_wide(f):
    P_ar, n_ar = bpy.app.driver_namespace["cactus_h"]["areole"]; A, _, _ = hand_keys()
    T = P_ar.lerp(V(A["C"]), .45) + V((0, 0, .01)); P = T + nrm((-.10, -1., .12)) * .36
    return dict(P=P, T=T, eq=35., F=T, fst=11., roll=0.)

def cam_h_areole(f):
    P_ar, n_ar = bpy.app.driver_namespace["cactus_h"]["areole"]
    T = P_ar + n_ar * .002; P = T + nrm(V(n_ar) + V((-.25, 0, .18))) * .036
    return dict(P=P, T=T, eq=96., F=P_ar + n_ar * .0025, fst=28., roll=-4.)

def cam_h_press(f):
    P_ar, n_ar = bpy.app.driver_namespace["cactus_h"]["areole"]; _, Pp, _ = hand_keys()
    T = P_ar.lerp(V(Pp["C"]), .5) + V((.02, 0, .03)); P = T + nrm((.35, -1., .15)) * .30
    return dict(P=P, T=T, eq=42., F=T, fst=10., roll=0.)

def palm_world():
    fr = palm_frame(); m = rig_world()
    return m @ V(fr["C"]), (m.to_3x3() @ V(fr["N"])).normalized(), (m.to_3x3() @ V(fr["F"])).normalized(), (m.to_3x3() @ V(fr["A"])).normalized()

def cam_h_palm(dist=.16, eq=50., tilt=0., roll=0., off=V((0, 0, 0)), orb=0.):
    C, N, F, A = palm_world()
    T = C + off; dv = (N * math.cos(R(tilt)) - F * math.sin(R(tilt)))
    dv = M.Rotation(R(orb), 3, N) @ dv
    P = T + dv * dist
    return dict(P=P, T=T, eq=eq, F=C, fst=12., roll=roll)

def cam_h_graze(f):
    C, N, F, A = palm_world()
    T = C + F * .004 + N * .008
    P = C - F * .115 + N * .085 + A * .045
    return dict(P=P, T=T, eq=38., F=C - F * .012, fst=8., roll=-3.)

def tilt_pose(cs, deg):
    out = dict(cs); P = V(cs["P"]); d = V(cs["T"]) - P
    right = d.cross(V((0, 0, 1))).normalized()
    out["T"] = P + M.Rotation(R(deg), 3, right) @ d
    return out

def arc_blend(A_, B_, w, lift=.9):
    out = pose_blend(A_, B_, w); up = V((0, 0, lift * math.sin(math.pi * w)))
    out["P"] = V(out["P"]) + up; out["T"] = V(out["T"]) + up; out["F"] = V(out["F"]) + up
    return out

# ---------------------------------------------------------------- the per-frame state
def h_visibility(f):
    vis = {"OPUNTIA": f < 441, "AREOLE": f < 441, "GLOCH_TUFT": f < 414, "HAIR": 394 <= f <= 414,
           "GLOCH_PALM": f >= 413, "TAPE": 438 <= f < 500, "GLUE": f >= 600, "GAUZE": f >= 638,
           "POP_95": 834 <= f < 878, "GLUE_BOTTLE": 588 <= f < 628, "HAND": f >= 331}
    for n, v in vis.items():
        o = D.objects.get(n)
        if o: o.hide_render = not v; o.hide_viewport = not v
    pv = D.objects.get("POP_95_OUT")
    if pv: pv.hide_render = not vis["POP_95"]
    for i in range(BIG_N):
        o = D.objects.get("BIGSPINE_%d" % i)
        if o: o.hide_render = not (413 <= f < (532, 549, 573)[i] + 12); o.hide_viewport = o.hide_render
    for n in ("KEY_H", "FILL_H", "RIM_H"):
        o = D.objects.get(n)
        if o: o.hide_render = not (331 <= f < 886)

def apply_h(f):
    k_lights_on(False)
    for n in ("KEY", "FILL", "RIM"):
        o = D.objects.get(n)
        if o: o.hide_render = not (f >= 878)
    for n in ("KEY_K", "FILL_K", "RIM_K"):
        o = D.objects.get(n)
        if o: o.hide_render = not (f < 341)
    sc["clip_lo"] = -1.; sc["clip_hi"] = -1.
    h_visibility(f)
    hinfo = gl_info(); lay = hinfo["lay"]; n = len(lay)
    place_hand(f)
    # ---------------- S04: tuft bloom, hair, press
    tl = bpy.app.driver_namespace["cactus_h"]["tuft"]
    if f < 414:
        order = np.linspace(0, 1, len(tl)) ** 1.
        on = 379. + 14. * np.random.default_rng(4).permutation(len(tl)) / len(tl)
        grow = np.array([eback((f - o) / 5., 1.8) if f > o else 0. for o in on])
        pose_glochids("GLOCH_TUFT", tl, np.maximum(grow, 0.))
    if 394 <= f <= 414:
        P_ar, n_ar = bpy.app.driver_namespace["cactus_h"]["areole"]
        k = seg(f, 394, 414); side = n_ar.cross(V((0, 0, 1))).normalized()
        hp = P_ar + n_ar * .0045 + side * (.022 - .05 * k) + V((0, 0, .0018 * math.sin(k * 6)))
        X = side; Z = V(n_ar); Y = Z.cross(X).normalized(); Bm = M.Identity(4)
        for i_ in range(3): Bm[i_][0], Bm[i_][1], Bm[i_][2] = X[i_], Y[i_], Z[i_]
        D.objects["HAIR"].matrix_world = M.Translation(hp) @ Bm @ M.Rotation(R(14. * math.sin(k * 3)), 4, "Z")
    # ---------------- glochids on the palm: S05 tape rip, S07 peel
    gl = _gl_geo(lay, np.ones(n)).reshape(n, 7, 3); lscale = np.ones(n)
    stub = ~hinfo["taken"]
    if f >= 480:                                                         # the tape snaps the rest at the skin line
        tw = seg(f, 480, 488); lscale = np.where(stub & (lay[:, 4] * 0 + tw > hinfo["v"] / TAPE_H + .5), .22, 1.)
        lscale = np.where(stub & (f >= 488), .22, lscale)
        gl = _gl_geo(lay, np.ones(n), None, None, lscale).reshape(n, 7, 3)
    for i in range(BIG_N):
        pull = 0.; extra = None
        f0 = (532, 549, 573)[i]
        if f >= f0 - 2:
            pull = -.0006 * math.sin(math.pi * seg(f, f0 - 2, f0)) if f < f0 else .045 * eout(seg(f, f0, f0 + 9)) ** 1.2
        big_spine_place(i, pull)
    # tape
    if 438 <= f < 500:
        if f < 447:
            k = ease5(seg(f, 438, 447)); sheet_pose("TAPE", approach=.06 * (1 - k) ** 1.6)
            gl_now = gl
        elif f < 480:
            sheet_pose("TAPE"); gl_now = gl
        else:
            wp = -TAPE_H / 2 + (TAPE_H + .02) * ease5(seg(f, 480, 489))
            fly = None
            if f >= 489:
                kk = eout(seg(f, 489, 499)); C, N_, F_, A_ = palm_frame()["C"], palm_frame()["N"], palm_frame()["F"], palm_frame()["A"]
                fly = M.Translation(V(N_) * .05 * kk + V(F_) * .07 * kk) @ M.Translation(V(C)) @ M.Rotation(R(-40 * kk), 4, V(A_)) @ M.Translation(-V(C))
            sheet_pose("TAPE", (0., 1.), wp, fly)
            mv = gl_offsets_with_sheet("TAPE", (0., 1.), wp, fly, sel=hinfo["taken"])
            gl_now = np.where(hinfo["taken"][:, None, None], mv, gl)
        set_gl_verts(gl_now)
    elif f >= 500 and f < 741:
        gl_now = gl.copy(); gl_now[hinfo["taken"]] = 0.                     # gone with the tape (collapsed out of sight)
        set_gl_verts(gl_now)
    elif f < 438:
        set_gl_verts(gl)
    # inflamed blooms round the stubs
    sc["inflame"] = ease5(seg(f, 499, 514)) * (1. - ease5(seg(f, 760, 860)))
    # ---------------- S06: glue + gauze
    if f >= 588:
        C, N, F, A = palm_world()
        bo = D.objects["GLUE_BOTTLE"]
        if f < 628:
            k_in = ease5(seg(f, 588, 600)); k_out = ease5(seg(f, 612, 627))
            tip = C + N * (.006 + .02 * (1 - k_in) + .02 * k_out) + F * .004 + (F + A) * (.07 * (1 - k_in) + .07 * k_out)
            sq = 1. - .10 * math.sin(math.pi * seg(f, 601, 607))
            bo.matrix_world = glue_bottle_matrix(tip, N, F, sq, f)
        sc["glue_r"] = .006 * eout(seg(f, 602, 612)) + .013 * ease5(seg(f, 617, 640))
        sc["glue_dry"] = ease5(seg(f, 690, 699))
    if f >= 600 and f < 741: sheet_pose("GLUE")
    if 638 <= f < 741:
        gauze_drop(ease5(seg(f, 640, 664)), f)
    sc["wick"] = ease5(seg(f, 660, 692))
    # ---------------- S07: the peel (glue + gauze + glochids as one sheet)
    PE_DIR = (0., 1.); w0 = -SHEET / 2
    bpy.app.driver_namespace["cactus_fly"] = V((0., 0., 0.))
    if f >= 741:
        wp = w0 + (SHEET + .006) * ease5(seg(f, 741, 776)) ** .9
        rig = None
        if f >= 778:
            k = ease5(seg(f, 778, 812))
            fr = palm_frame(); C = V(fr["C"]); Fv = V(fr["F"]); Av = V(fr["A"]); Nv = V(fr["N"])
            piv = C - Fv * (SHEET / 2) + Nv * .02
            kx = ein(seg(f, 834, 846))                                            # tweezers whip the full sheet up and out of frame
            fly = Nv * .06 * kx + Fv * .17 * kx; bpy.app.driver_namespace["cactus_fly"] = fly
            rig = M.Translation(Nv * .022 * k - Fv * .006 * k + fly)
        sheet_pose("GAUZE", PE_DIR, wp, rig); sheet_pose("GLUE", PE_DIR, wp, rig)
        sel = ~hinfo["taken"] & ~hinfo["stay"]
        mv = gl_offsets_with_sheet("GAUZE", PE_DIR, wp, rig, sel=sel)
        gl_now = np.where(sel[:, None, None], mv, gl)
        gl_now[hinfo["taken"]] = 0.
        set_gl_verts(gl_now)
        for nm in ("GAUZE", "GLUE"):
            o = D.objects[nm]; o.hide_render = f >= 846; o.hide_viewport = o.hide_render
        if f >= 846:
            gl_now[sel] = 0.; set_gl_verts(gl_now)
    k_g = seg(f, 846, 874)                                                      # S08 clean-skin shine sweep, lands before "gone" (875)
    sc["glint"] = math.sin(math.pi * k_g) ** .5 if 0. < k_g < 1. else 0.
    sc["glint_pos"] = glint_pos_at(f)
    pose_sparkles(f)
    # ---------------- tweezers through S06-S08
    tweezers_h(f)
    # ---------------- 95 % pop
    if 834 <= f < 878:
        p = D.objects["POP_95"]; k = seg(f, 834, 850); val = int(round(95 * ease5(k)))
        p.data.body = "%d%%" % val; D.objects["POP_95_OUT"].data.body = p.data.body
        s = eback(seg(f, 834, 840), 2.0) * (1. + .12 * math.sin(math.pi * seg(f, 850, 855))) * (1. - ein(seg(f, 872, 878)))
        cs = cam_state_h(min(f, 876.)); Pc = V(cs["P"]); fw = (V(cs["T"]) - Pc).normalized()
        q = aim(Pc, cs["T"], cs.get("roll", 0.)); up = q @ V((0, 1, 0))
        dist = .88 * (V(cs["F"]) - Pc).length; hgt = 2 * dist * math.tan(math.atan(18. / cs["eq"]))
        p.location = Pc + fw * dist + up * hgt * .27
        p.rotation_mode = "QUATERNION"; p.rotation_quaternion = q @ Q((0, 0, 1), R(-5))
        p.scale = (max(s * hgt * .30 / .05, 1e-5),) * 3

SPARKS = [(855, -.011, .85), (861, .015, 1.2), (867, -.003, .75)]                  # (start frame, offset across the sweep, size)

def glint_pos_at(f):
    gd = bpy.app.driver_namespace.get("cactus_glint_dir")
    if gd is None: return 0.
    k = min(1., max(0., seg(f, 846, 874)))
    return V(palm_frame()["C"]).dot(gd) - .055 + .11 * (.6 * k + .4 * ease5(k))

def pose_sparkles(f):
    gd = bpy.app.driver_namespace.get("cactus_glint_dir")
    if gd is None or "SPARKLE_0" not in D.objects: return
    fr = palm_frame(); C = V(fr["C"]); N = V(fr["N"]); perp = N.cross(gd).normalized(); rw = rig_world()
    Pc = V(cam_state_h(min(f, 876.))["P"])
    for i, (f0, off, sz) in enumerate(SPARKS):
        o = D.objects["SPARKLE_%d" % i]; k = seg(f, f0, f0 + 10)
        vis = 0. < k < 1.
        o.hide_render = not vis; o.hide_viewport = not vis
        if not vis: continue
        p = rw @ (C + gd * (glint_pos_at(f0 + 3) - C.dot(gd)) + perp * off + N * .004)
        q = (Pc - p).to_track_quat("Z", "Y")
        r = max(1e-5, sz * .016 * math.sin(math.pi * k) ** 1.5)
        o.matrix_world = M.Translation(p) @ q.to_matrix().to_4x4() @ M.Rotation(R(10. + 70. * k + 25. * i), 4, "Z") @ M.Diagonal((r, r, r, 1.))

def glue_bottle_matrix(tip, N, F, sq, f=600.):
    o = D.objects["GLUE_BOTTLE"]
    nz = V((0., 0., .12)); bs = V((0., 0., 0.)); axis_l = V((0., 0., 1.))          # measured: body z 0-.079, blue cap to the nozzle tip at z .12
    cs = cam_state_h(float(f))
    q_ = aim(cs["P"], cs["T"], cs.get("roll", 0.)); right = q_ @ V((1, 0, 0)); upv = q_ @ V((0, 1, 0)); toward = q_ @ V((0, 0, 1))
    body = (right * .45 + upv * .80 + toward * .40).normalized()                      # body leans up-right on screen, a little toward the lens
    want = -body                                                                       # base -> nozzle
    q = axis_l.rotation_difference(want)
    S = M.Diagonal((1., 1., 1., 1.))
    return M.Translation(V(tip)) @ q.to_matrix().to_4x4() @ M.Diagonal((.55 * sq, .55 * sq, .55, 1.)) @ M.Translation(-nz)

def tweezers_h(f):
    C, N, F, A = palm_world(); m = rig_world()
    scale = .62
    if 520 <= f < 590:
        for i, f0 in enumerate((532, 549, 573)):
            if f0 - 10 <= f < f0 + 10:
                o = D.objects["BIGSPINE_%d" % i]; d = (o.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
                grip = o.matrix_world @ V((0, 0, .019 - .004))
                k_in = ease5(seg(f, f0 - 10, f0 - 3))
                hover = grip + d * .03 + A * .02
                g = hover.lerp(grip, k_in)
                tweezers_at(g, d, A.cross(d), scale, .0016 if f >= f0 - 3 else .006)
                return
        tweezers_hide(); return
    if 706 <= f < 846:
        fr = palm_frame(); wp_k = ease5(seg(f, 741, 776)) ** .9
        g = bpy.app.driver_namespace["cactus_sheets"]["GAUZE"]
        o = D.objects["GAUZE"]; mw = o.matrix_world
        nu = g["nu"]; idx = nu // 2                                           # bottom edge centre vertex
        p = mw @ o.data.vertices[idx].co
        if f < 715:
            hover = p + N * .03 - F * .02; g_ = hover.lerp(p, ease5(seg(f, 706, 713)))
            tweezers_at(g_, (N - F * .4).normalized(), A, scale, .0025 if f >= 712 else .006)
        else:
            nxt = mw @ o.data.vertices[idx + nu].co
            d = (p - nxt).normalized()
            tweezers_at(p, -d, A, scale, .0012)
        return
    if 860 <= f < 878:                                                       # the last spine, carried in
        sp = D.objects["SPINE_HERO"]
        tweezers_pose(sp, scale=1.3); return
    tweezers_hide()

print("anim_h loaded")

# ---------------------------------------------------------------- camera S04-S08 + loop
def cam_state_h(f):
    if f < 352:
        if f < 339: return tilt_pose(k_cam_push(330.), 58. * ein(seg(f, 330, 339)))          # crane up off the slice into the sky ...
        return tilt_pose(cam_h_wide(f), 58. * (1. - eout(seg(f, 339, 352))))              # ... and down onto the pad + hand (same sky: one move)
    if f < 358: return cam_h_wide(f)
    if f < 396: return pose_blend(cam_h_wide(f), cam_h_areole(f), ease5(seg(f, 358, 393)))
    if f < 404: return cam_h_areole(f)
    if f < 417: return pose_blend(cam_h_areole(f), cam_h_press(f), ease5(seg(f, 404, 414)))
    if f < 431: return pose_blend(cam_h_press(f), cam_h_palm(.30, 35.), ease5(seg(f, 417, 436)))
    if f < 451:
        A_ = pose_blend(cam_h_press(f), cam_h_palm(.30, 35.), ease5(seg(f, 417, 436)))
        d = .14 - .006 * math.sin(math.pi * seg(f, 447, 451)) if f >= 447 else .14
        return pose_blend(A_, cam_h_palm(d, 50.), ein(seg(f, 431, 447)) if f < 447 else 1.)
    if f < 480: return cam_h_palm(.14, 50.)
    if f < 515:
        k = ease5(seg(f, 480, 514)); return cam_h_palm(.14 - .02 * k, 50., roll=4. * k)
    if f < 532:
        k = ease5(seg(f, 515, 531)); return pose_blend(cam_h_palm(.12, 50., roll=4.), cam_h_palm(.20, 40., tilt=16.), k)
    if f < 594:
        d = .20
        for f0 in (532, 549, 573):
            if f >= f0: d -= .006 * eout(seg(f, f0, f0 + 3))
        return cam_h_palm(d, 40., tilt=16.)
    if f < 700:
        orb = 15. * ease5(seg(f, 594, 680)); d = .182 - .02 * ein(seg(f, 685, 699))
        return cam_h_palm(d, 40., tilt=16., orb=orb)
    if f < 715:
        return pose_blend(cam_h_palm(.162, 40., tilt=16., orb=15.), cam_h_graze(f), ease5(seg(f, 700, 714)))
    if f < 782:
        g = cam_h_graze(f); C, N, F, A = palm_world(); k = ein(seg(f, 715, 745)) * .3 + .7 * seg(f, 715, 775)
        up = F * (.03 * k) + N * (.035 * k)
        g["P"] = V(g["P"]) + up * .6; g["T"] = V(g["T"]) + up; g["F"] = V(g["F"]) + up
        return g
    if f < 834:
        go = D.objects["GAUZE"]; gco = np.empty(len(go.data.vertices) * 3); go.data.vertices.foreach_get("co", gco)
        sc_ = go.matrix_world @ (V(gco.reshape(-1, 3).mean(0)) - V(bpy.app.driver_namespace.get("cactus_fly", (0, 0, 0))))   # framing ignores the fly-off
        C, N, F, A = palm_world()
        A_ = cam_state_h(781.); k = ease5(seg(f, 782, 812))
        B_ = cam_h_palm(.15, 50., tilt=12., off=sc_ - C, orb=-10. * seg(f, 790, 833))
        B_["F"] = sc_; B_["fst"] = 7.
        return pose_blend(A_, B_, k)
    if f < 877:
        A_ = cam_state_h(833.); k = ease5(seg(f, 834, 866))
        B_ = cam_h_palm(.24, 45., tilt=6., off=V((0, 0, .015)))
        return pose_blend(A_, B_, k)
    return None

def loop_spine_matrix_f1():
    hook = V((H.x, H.y, hook_height(1.)))
    return M.Translation(hook - V((0, 0, spine_embed(1.)))) @ M.Rotation(R(2.5), 4, "X")

def apply_loop(f):
    """866-894: the last spine is carried in, dropped, followed down into the pork: 894 == 1."""
    sp = D.objects["SPINE_HERO"]
    C, N, F, A = palm_world()
    M1 = loop_spine_matrix_f1()
    cam1 = pose_macro_tip(1., V((H.x, H.y, hook_height(1.))))
    held = M.Translation(C + N * .075 - F * .005 + A * .02) @ M.Rotation(R(-8.), 4, "Y")       # held above the palm, tip down
    if f < 875:
        k = ease5(seg(f, 862, 874))
        Ms = M.Translation(V((0, 0, .08)) * (1 - k)) @ held
    elif f < 882:
        t = (f - 875.) / 30.; drop = 4.9 * t * t + .05 * t                                  # free fall (m)
        Ms = M.Translation(V((0, 0, -drop))) @ M.Rotation(R(4. * t * 30 / 11), 4, "Y") @ held
    else:
        k = eout(seg(f, 882, 894))
        Ms = M.Translation(V((0, 0, .14 * (1 - k)))) @ M1
    if f >= 882:
        apply(1.)                                                           # the pork world exactly as frame 1, spine still arriving
    sp.matrix_world = Ms
    if f < 876 or f >= 882: tweezers_pose(sp)
    else: tweezers_hide()
    if f < 882: pose_barbs(0., .22)
    if f < 877:
        return "camera_h"
    # 877-894: the camera rides the falling spine; its spine-relative pose blends to frame 1's (exact at 894)
    A_ = cam_state_h(876.)
    relA = Ms_at(876.).inverted() @ cam_apply_pose_matrix(A_)
    relB = M1.inverted() @ cam_apply_pose_matrix(cam1)
    w = ein(seg(f, 877, 894)) if f < 894 else 1.
    rel = M.Translation(relA.translation.lerp(relB.translation, w)) @ relA.to_quaternion().slerp(relB.to_quaternion(), w).to_matrix().to_4x4()
    RIG, CAM, cd = rig_cam(); RIG.matrix_world = Ms @ rel
    cd.sensor_height = 12.; cd.sensor_width = 6.75; cd.clip_start = .001; cd.dof.use_dof = True
    cd.lens = lerplog(A_["eq"], cam1["eq"], w) / 3.
    fa = (V(A_["F"]) - V(A_["P"])).length; fb = (V(cam1["F"]) - V(cam1["P"])).length
    cd.dof.focus_distance = max(.004, fa + (fb - fa) * w); cd.dof.aperture_fstop = lerplog(A_["fst"], cam1["fst"], w) / 3.
    hand_withdraw(f)

def hand_withdraw(f):
    """876-882: the empty hand pulls back out of frame (screen-right, away) so the world swap at 882 happens over open sky."""
    if not (876 <= f < 882): return
    q = D.objects["CAM_RIG_MASTER"].matrix_world.to_3x3()                 # not rig_cam(): it resets the sensor
    right = (q @ V((1, 0, 0))).normalized(); fwd = (q @ V((0, 0, -1))).normalized()
    k = ein(seg(f, 876, 881))
    h = D.objects["HAND_RIG"]; h.matrix_world = M.Translation((right * .32 + fwd * .10) * k) @ h.matrix_world

def Ms_at(f):
    C, N, F, A = palm_world()
    return M.Translation(C + N * .075 - F * .005 + A * .02) @ M.Rotation(R(-8.), 4, "Y")

def cam_apply_pose_matrix(cs):
    return M.Translation(V(cs["P"])) @ aim(cs["P"], cs["T"], cs.get("roll", 0.)).to_matrix().to_4x4()

def apply_s04_s08(f):
    apply_h(f)
    if f >= 862:
        r_ = apply_loop(f)
        if r_ != "camera_h": return
    cs = cam_state_h(f)
    P = V(cs["P"])
    if 447 <= f < 450: P = P + shake(f, 447, .0012)
    cam_apply(P, cs["T"], cs["eq"], (V(cs["F"]) - P).length, cs["fst"], cs.get("roll", 0.))
    hand_withdraw(f)

LATE[:] = [x for x in LATE if x[2].__name__ != "apply_s04_s08"] + [(331, 894, apply_s04_s08)]
