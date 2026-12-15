# Cactus animation, S01-S02 (frames 1-199): frame-driven state(f). Everything is a pure function of the frame.
# exec after look_c.py, spine.py, barbs.py, fx.py, hero_s01.py (functions + world). Then: apply(f) or install_handler().
# Camera rule: sensor 12 mm everywhere (macro needs focus distance > focal length); lens = eq/3, f-stop = eq_fstop/3.

def easeio(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def ease5(x): x = min(1., max(0., x)); return x * x * x * (x * (x * 6 - 15) + 10)
def eout(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3
def ein(x): x = min(1., max(0., x)); return x ** 3
def eback(x, s=1.6):
    x = min(1., max(0., x)); x -= 1; return 1 + x * x * ((s + 1) * x + s)
def seg(f, a, b): return (f - a) / float(b - a)

# ---------------------------------------------------------------- pork physics
def pork_rest_data():
    ns = bpy.app.driver_namespace.setdefault("cactus_anim", {})
    if "co" in ns: return ns
    o = D.objects["PORK_SLAB"]
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    com = co.mean(0)
    xh = (co[:, 0].max() - HOOK_IN) if HOOK_END > 0 else (co[:, 0].min() + HOOK_IN)
    near = co[(abs(co[:, 0] - xh) < .004) & (abs(co[:, 1] - com[1]) < .006)]
    Pl = np.array([xh, com[1], near[:, 2].max()])
    v = com - Pl; th = math.atan2(-v[0], v[2])
    if (-v[0] * math.sin(th) + v[2] * math.cos(th)) > 0: th += math.pi
    th = math.atan2(math.sin(th), math.cos(th))
    hull = co[np.random.default_rng(3).choice(len(co), min(500, len(co)), replace=False)]
    b = D.objects["wooden_cutting_board"]
    btop = max((b.matrix_world @ V(c)).z for c in b.bound_box)
    z_rest = btop + (Pl[2] - co[:, 2].min()) + .0004
    ns.update(co=co, com=com, Pl=Pl, th=th, hull=hull, btop=btop, z_rest=z_rest)
    return ns

def pork_matrix(hook, ang, yaw):
    d = pork_rest_data()
    return M.Translation(V(hook)) @ M.Rotation(R(yaw), 4, "Z") @ M.Rotation(ang, 4, "Y") @ M.Translation(-V(d["Pl"]))

def lowest_z(hook_z, ang):
    d = pork_rest_data(); h = d["hull"] - d["Pl"]
    z = -h[:, 0] * math.sin(ang) + h[:, 2] * math.cos(ang)
    return hook_z + z.min()

LIFT0, LIFT1 = 42, 62          # lift window
def hook_height(f):
    d = pork_rest_data(); z0 = d["z_rest"]; z1 = H.z
    dip = -.0016 * math.sin(math.pi * min(1, max(0, seg(f, 37, 42))))           # tweezers press down (anticipation)
    lift = eback(seg(f, LIFT0, LIFT1), 1.2)
    return z0 + (z1 - z0) * lift + dip

def pork_angle(f, hz):
    """Pivot on the far corner while it still touches the board; free pendulum after."""
    d = pork_rest_data(); th = d["th"]
    lo, hi = 0., 1.
    if lowest_z(hz, th) < d["btop"]:
        for _ in range(24):                                                  # largest fraction of th that stays on/above the board
            mid = .5 * (lo + hi)
            if lowest_z(hz, th * mid) >= d["btop"]: lo = mid
            else: hi = mid
        a = th * lo
    else:
        a = th
    t0 = 57.
    if f > t0:
        k = f - t0; a += R(11.) * math.exp(-k / 19.) * math.sin(2 * math.pi * k / 17.)     # damped pendulum (~0.57 s period)
    return a

def pork_yaw(f):
    k = max(0., f - 55.)
    return YAW + 3.5 * math.exp(-k / 30.) * math.sin(2 * math.pi * k / 27.)

# ---------------------------------------------------------------- spine + tweezers
EMBED_F = (1, 9)
def spine_embed(f): return EMBED * eout(seg(f, *EMBED_F))

def spine_bend_update(bend):
    """Re-bow the hero spine in place (same topology as build_spine)."""
    o = D.objects["SPINE_HERO"]; me = o.data; n = len(me.vertices)
    nseg, nrad = 96, 20                                                  # build_spine defaults (rebuilt analytically: no cached state)
    assert n == 2 + nseg * nrad, "spine topology changed"
    t = np.repeat(np.arange(1, nseg + 1) / nseg, nrad); a = np.tile(2 * np.pi * np.arange(nrad) / nrad, nseg)
    r = SPINE_R * t ** .62 * (1. + .10 * np.maximum(0., t - .9) / .1)
    ring = np.stack([bend * np.sin(np.pi * t) + r * np.cos(a), r * np.sin(a), SPINE_L * t], 1)
    new = np.vstack([[0., 0., 0.], ring, [0., 0., SPINE_L * .985]])
    me.vertices.foreach_set("co", new.ravel()); me.update()

def place_spine(hook_w, embed, lean_x=2.5):
    sp = D.objects["SPINE_HERO"]
    tip = V(hook_w) - V((0, 0, embed))
    sp.matrix_world = M.Translation(tip) @ M.Rotation(R(lean_x), 4, "X")
    return sp

# ---------------------------------------------------------------- barbs
def barb_state(f):
    t = barb_t() / BARB_COVER
    on = 124. + 24. * t
    grow = np.array([eback((f - o) / 6., 2.0) if f > o else 0. for o in on])
    fl_on = 138. + 5. * t
    fl = np.where(f < fl_on, .22, .22 + .78 * np.array([eback((f - o) / 7., 2.4) for o in fl_on]))
    return grow, fl

# ---------------------------------------------------------------- camera
def cam_apply(P, T, eq, foc, fst_eq, roll=0.):
    RIG, CAM, cd = rig_cam()
    RIG.location = V(P); RIG.rotation_quaternion = aim(P, T, roll)
    cd.sensor_fit = "VERTICAL"; cd.sensor_height = 12.; cd.sensor_width = 6.75; cd.clip_start = .001
    cd.lens = eq / 3.
    cd.dof.use_dof = True; cd.dof.focus_distance = max(.004, foc); cd.dof.aperture_fstop = fst_eq / 3.

def lerpv(a, b, t): return V(a).lerp(V(b), t)
def lerplog(a, b, t): return math.exp(math.log(a) + (math.log(b) - math.log(a)) * t)

def pose_blend(A, B, t):
    out = dict(P=lerpv(A["P"], B["P"], t), T=lerpv(A["T"], B["T"], t), eq=lerplog(A["eq"], B["eq"], t),
                F=lerpv(A["F"], B["F"], t), fst=lerplog(A["fst"], B["fst"], t), roll=A.get("roll", 0) + (B.get("roll", 0) - A.get("roll", 0)) * t)
    if "S" in A: out["S"] = lerpv(A["S"], B["S"], t) if "S" in B else V(A["S"])
    return out

def shaft_point(h):
    """World point on the hero spine axis, h metres above the tip."""
    return D.objects["SPINE_HERO"].matrix_world @ V((0, 0, h))

def pose_macro_tip(f, hook):
    T = V(hook) + V((0, 0, .002)); dirv = V((-.22, -1., .10)).normalized()
    P = T + dirv * (.050 - .003 * easeio(seg(f, 1, 30)))
    return dict(P=P, T=T, eq=90., F=T, fst=30., roll=-3.)

def pose_shaft_up(f, hook):
    T = shaft_point(.025); dirv = V((-.25, -1., -.10)).normalized()       # rind at the bottom, tweezers at the top: the whole "lift" chain in one frame
    P = T + dirv * (.098 + .006 * easeio(seg(f, 30, 42)))
    return dict(P=P, T=T, eq=70., F=shaft_point(.022), fst=22., roll=-4.)

def hang_com(hook):
    """World centre of the slab at its rest hang (no swing): stable framing target."""
    d = pork_rest_data()
    return pork_matrix(hook, d["th"], YAW) @ V(d["com"])

def pose_hero(f, hook):
    com = hang_com(hook)
    T = V(hook).lerp(com, .62); T.y = hook[1]                                # spine + slab centred as one shape
    P = T + V((.018, -.36, -.035))
    drift = .006 * easeio(seg(f, 72, 98))                                  # slow breathing push during the hold
    P = P + (T - P).normalized() * drift
    return dict(P=P, T=T, eq=50., F=V(hook).lerp(com, .5) + V((0, -.02, 0)), fst=8., roll=0.)

def macro_dir(hook):
    """Camera direction for the macro: on the far side from the hanging slab, low and looking up (sky behind the barbs, rind as a soft corner)."""
    away = V(hook) - hang_com(hook); away.z = 0; away.normalize()
    hdir = (away * .75 + V((0, -1, 0)) * .25).normalized()
    return (hdir + V((0, 0, -.24))).normalized()

def pose_macro_shaft(h, hook, pull=0.):
    sp = D.objects["SPINE_HERO"]
    C = shaft_point(h); ax = (sp.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
    P = C + macro_dir(hook) * (.0490 + .010 * pull)
    sd = P - C; sd.z = 0; sd.normalize(); pan = ax.cross(sd).normalized() * .0024 * pull   # pan: shaft moves left of centre, room for the hook
    S = C.copy(); P = P + pan; C = C + pan
    return dict(S=S, P=P, T=C + ax * .0025, eq=96., F=C + (P - C).normalized() * .0018, fst=33., roll=-7.)

def camera_state(f, hook):
    if f < 10:
        return pose_macro_tip(f, hook)
    if f < 36:
        return pose_blend(pose_macro_tip(f, hook), pose_shaft_up(f, hook), ease5(seg(f, 10, 34)))
    if f < 42:
        return pose_shaft_up(f, hook)
    if f < 73:
        return pose_blend(pose_shaft_up(f, hook), pose_hero(f, hook), ease5(seg(f, 42, 72)))
    if f < 99:
        return pose_hero(f, hook)
    # S02: dive into the macro, then a slow lateral track up the shaft
    h_track = .0085 + .0098 * seg(f, 123, 180)                                # 8.5 mm -> 18.3 mm above the tip (embedded 7 mm)
    if f < 123:
        return pose_blend(pose_hero(98, hook), pose_macro_shaft(.0085, hook), ease5(seg(f, 99, 122)))
    if f < 181:
        return pose_macro_shaft(h_track, hook, ease5(seg(f, 163, 178)))
    if f < 191:
        return pose_macro_shaft(.0183, hook, 1.)
    # whip: pork macro -> S03 Witness on the skin slice (3 m across the screen-space sky; the spine jumps sets at 200, unseen)
    return match_pose(f)

def macro_lights_follow(cs):
    eqk = min(1., max(0., (cs["eq"] - 55.) / 30.))                         # only in macro
    C = V(cs["F"])
    for nm, off, e in (("RIM_MACRO", V((.05, .09, .035)), 1.0), ("KEY_MACRO", V((-.07, -.06, .05)), .35)):
        o = D.objects.get(nm)
        if not o: continue
        o.location = C + off; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = aim(C + off, C)
        o.data.energy = e * eqk; o.hide_render = eqk <= 0.

# ---------------------------------------------------------------- graphics
def pop_state(f):
    o = D.objects["POP_HALF_LB"]
    s = eback(seg(f, 65, 71), 2.2) if f >= 65 else 0.
    s *= 1. - ein(seg(f, 93, 98))
    o.scale = (max(s * 1.35, 1e-4),) * 3
    vis = s > .002
    for n in ("POP_HALF_LB", "POP_HALF_LB_OUT"):
        D.objects[n].hide_render = not vis; D.objects[n].hide_viewport = not vis

def arrow_state(f, cs):
    o = D.objects.get("ARROW_PULL") or build_arrow("ARROW_PULL", length=.0040, width=.0008, head=.0017, headw=.0019, depth=.0005)
    s = eback(seg(f, 138, 144), 2.0) if f >= 138 else 0.
    s *= 1. - ein(seg(f, 165, 170))
    sp = D.objects["SPINE_HERO"]; ax = (sp.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
    C = V(cs["S"]) if "S" in cs else V(cs["T"]) - ax * .0025; P = V(cs["P"])
    side = (P - C); side.z = 0; side.normalize(); left = ax.cross(side).normalized()
    bob = .0006 * math.sin(2 * math.pi * (f - 138) / 22.)
    o.matrix_world = M.Translation(C - left * .0030 - ax * (.0012 - bob) + side * .0018) @ aim_mat(ax, side) @ M.Diagonal((max(s, 1e-4),) * 3 + (1,))
    o.hide_render = s < .002

def fishhook_state(f, cs):
    o = D.objects.get("FISH_HOOK")
    if not o: return
    if "hook_ready" not in bpy.app.driver_namespace["cactus_anim"]:
        if "FISH_HOOK_ROOT" in D.objects:
            flatten("FISH_HOOK"); _remove_empty_tree("FISH_HOOK_ROOT")
            for c in list(o.users_collection): c.objects.unlink(o)
            coll("05_Props").objects.link(o)
        co = np.array([v.co[:] for v in o.data.vertices]); c0 = co.mean(0)
        o.data.transform(M.Translation(-V(c0))); o.data.update()
        bpy.app.driver_namespace["cactus_anim"]["hook_ready"] = True
        st = D.materials.get("Steel_Brushed")
        if st: o.data.materials.clear(); o.data.materials.append(st)
    t = seg(f, 168, 181)
    vis = 0. < t and f < 199
    o.hide_render = not vis; o.hide_viewport = not vis
    if not vis: return
    sp = D.objects["SPINE_HERO"]; ax = (sp.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
    C = V(cs["S"]) if "S" in cs else V(cs["T"]) - ax * .0025; P = V(cs["P"])
    side = (P - C); side.z = 0; side.normalize(); left = ax.cross(side).normalized()
    # flipped J: point and barb aim down the shaft like the spine tip, so the hook's barb and the spine's barbs point the same way
    base = M.Identity(4)
    for i, col in enumerate((-side, left, -ax)):                                   # mirrored J: point + barb toward the shaft, eye out in the sky
        for k in range(3): base[k][i] = col[k]
    k = eback(t, 1.8)
    swing = R(30.) * (1. - k) + R(4.) * math.exp(-max(0., f - 181.) / 6.) * math.sin(max(0., f - 181.) / 2.2)   # swings in, rocks, settles
    pos = C + left * (.0046 + .009 * (1. - k)) + ax * (.0028 + .004 * (1. - k)) + side * .0018
    o.matrix_world = M.Translation(pos) @ M.Rotation(swing, 4, side) @ base @ M.Diagonal((.25, .25, .25, 1))

# ---------------------------------------------------------------- main
def apply(f):
    f = float(f)
    if f >= 200:
        return apply_late(f)
    if "k_lights_on" in globals(): k_lights_on(False)
    for k_ in ("clip_lo", "clip_hi"): sc[k_] = -1.
    if "TWEEZERS" in D.objects: D.objects["TWEEZERS"].hide_render = False; D.objects["TWEEZERS"].hide_viewport = False
    for n_ in ("TISSUE_COAT", "STUB_SPINE", "STUB_BARBS", "BREAK_TOP", "BREAK_STUB", "SPARKLE_0", "SPARKLE_1", "SPARKLE_2"):
        if n_ in D.objects: D.objects[n_].hide_render = True
    d = pork_rest_data()
    hz = hook_height(f)
    ang = pork_angle(f, hz)
    hook = V((H.x, H.y, hz))
    pork = D.objects["PORK_SLAB"]
    pork.matrix_world = pork_matrix(hook, ang, pork_yaw(f))
    # rind: dimple while the tip bites in, tent under load once lifted
    e = D.objects["HOOK_PORK"]; Pl = V(d["Pl"])
    load = easeio(seg(f, 40, 50))
    bite = -.0014 * math.sin(math.pi * min(1., max(0., seg(f, 1, 12))))
    up = pork.matrix_world.to_3x3().inverted() @ V((0, 0, .0035 * load + bite))
    e.location = Pl + up
    # spine bow: flexes with the pendulum
    k = max(0., f - 57.)
    swing_v = math.exp(-k / 19.) * math.cos(2 * math.pi * k / 17.) if f > 57 else 0.
    global SPINE_BEND
    SPINE_BEND = .0012 + .0010 * swing_v * load
    spine_bend_update(SPINE_BEND)
    sp = place_spine(hook, spine_embed(f))
    tweezers_pose(sp)
    grow, fl = barb_state(f)
    pose_barbs(grow, fl)
    sc["barb_glow"] = easeio(seg(f, 149, 153)) * (1. - easeio(seg(f, 176, 186)))
    sc["barb_sweep"] = .006 + .034 * easeio(seg(f, 150, 176))
    cs = camera_state(f, hook)
    cam_apply(cs["P"], cs["T"], cs["eq"], (V(cs["F"]) - V(cs["P"])).length, cs["fst"], cs.get("roll", 0.))
    macro_lights_follow(cs)
    pop_state(f)
    pop = D.objects["POP_HALF_LB"]; rig = D.objects["CAM_RIG_MASTER"]
    ph = pose_hero(65, H); right = (V(ph["T"]) - V(ph["P"])).cross(V((0, 0, 1))).normalized()
    pop.location = V(ph["T"]) - right * .040 + V((0, 0, .046)) + (V(ph["P"]) - V(ph["T"])).normalized() * .03   # upper left of the hang, nearer the lens
    pop.rotation_mode = "QUATERNION"
    pop.rotation_quaternion = aim(ph["P"], ph["T"]) @ Q((0, 0, 1), R(7))
    arrow_state(f, cs)
    fishhook_state(f, cs)

def setup_anim():
    sc["barb_glow"] = 0.; sc["barb_sweep"] = 0.
    if "BARBS_HERO" not in D.objects: build_barbs()
    D.objects["BARBS_HERO"].hide_render = False; D.objects["BARBS_HERO"].hide_viewport = False
    for n in ("KEY_MACRO", "RIM_MACRO"):
        if n not in D.objects: macro_lights(V((0, 0, .25)))
    bpy.app.driver_namespace.pop("cactus_anim", None)
    pork_rest_data()

def _handler(scene, depsgraph=None):
    try: bpy.app.driver_namespace["cactus_apply"](scene.frame_current)
    except Exception as x: print("cactus apply error", x)

def install_handler():
    bpy.app.driver_namespace["cactus_apply"] = apply
    hs = bpy.app.handlers.frame_change_pre
    for h in list(hs):
        if getattr(h, "__name__", "") == "_handler": hs.remove(h)
    hs.append(_handler)

print("anim loaded")
