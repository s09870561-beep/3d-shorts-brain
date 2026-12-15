# Cactus hero frame S01 f65: one spine, held by tweezers, lifts the pork slab; yellow 1/2 LB pop.
# exec(open(r"D:/3d shorts/cactus/scripts/look_c.py").read()); exec(open(r"D:/3d shorts/cactus/scripts/spine.py").read())
# exec(open(r"D:/3d shorts/cactus/scripts/hero_s01.py").read())

H = V((0., 0., .24))          # hook point: where the spine enters the rind (world)
EMBED = .007                  # spine depth inside the meat
SWING = 4.                    # degrees of pendulum swing at f65
HOOK_IN = .014                # 14 mm from the min-x end (the max-x end carries the herb garnish); 2026-12-10 anim pass
HOOK_END = globals().get("HOOK_END", -1)   # which end of the slab the spine hooks (+1 = max x, -1 = min x)
YAW = 22.                     # turn the slab so its thickness and fat edge show

def once_prepare():
    """First run only: move imports into place, flatten to real metres."""
    if "PORK_ROOT" in D.objects:
        flatten("PORK_SLAB"); _remove_empty_tree("PORK_ROOT")
    if "TWEEZERS_ROOT" in D.objects:
        flatten("TWEEZERS"); _remove_empty_tree("TWEEZERS_ROOT")
        o = D.objects["TWEEZERS"]
        co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co)
        attrf(o.data, "rest_co", co.reshape(-1, 3), "FLOAT_VECTOR")
        for c in list(o.users_collection): c.objects.unlink(o)
        coll("05_Props").objects.link(o)
    b = D.objects.get("wooden_cutting_board")
    if b and "04_Pork" not in [c.name for c in b.users_collection]:
        for c in list(b.users_collection): c.objects.unlink(b)
        coll("04_Pork").objects.link(b)
        co = np.array([b.matrix_world @ v.co for v in b.data.vertices]); b.location.z -= co[:, 2].min()

def _remove_empty_tree(root_name):
    root = D.objects.get(root_name)
    if not root: return
    def walk(o):
        yield o
        for c in o.children: yield from walk(c)
    for o in reversed(list(walk(root))):
        if o.type == "EMPTY": D.objects.remove(o, do_unlink=True)

def pork_pose():
    o = D.objects["PORK_SLAB"]
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    com = co.mean(0)
    xh = (co[:, 0].max() - HOOK_IN) if HOOK_END > 0 else (co[:, 0].min() + HOOK_IN)   # hook point in from one end (clear of the model's herb garnish)
    near = co[(abs(co[:, 0] - xh) < .004) & (abs(co[:, 1] - com[1]) < .006)]
    Pl = V((xh, com[1], near[:, 2].max()))                              # rind surface at the hook
    v = V(com) - Pl
    th = math.atan2(-v.x, v.z)                                          # x' = 0
    if (-v.x * math.sin(th) + v.z * math.cos(th)) > 0: th += math.pi    # COM must hang below
    th += R(SWING)
    o.matrix_world = M.Translation(H) @ M.Rotation(R(YAW), 4, "Z") @ M.Rotation(th, 4, "Y") @ M.Translation(-Pl)
    # rind tent: subsurf + hook empty at the entry, lifted a few mm (the spine pulls the rind up)
    e = D.objects.get("HOOK_PORK") or empty("HOOK_PORK", "04_Pork", s=.01)
    e.parent = o; e.matrix_parent_inverse = M.Identity(4); e.location = Pl
    for md in list(o.modifiers): o.modifiers.remove(md)
    sub = o.modifiers.new("Subsurf", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    hk = o.modifiers.new("Tent", "HOOK"); hk.object = e; hk.falloff_type = "SMOOTH"; hk.falloff_radius = .016
    bpy.context.view_layer.update()
    hk.matrix_inverse = e.matrix_world.inverted() @ o.matrix_world
    hk.center = Pl
    e.location = Pl + o.matrix_world.to_3x3().inverted() @ V((0, 0, .0035))   # lift along world up (the spine's pull)
    return o, Pl, th

def spine_pose():
    sp = build_spine(L=SPINE_L, r0=SPINE_R)
    tip = H - V((0, 0, EMBED))
    sp.matrix_world = M.Translation(tip) @ M.Rotation(R(2.5), 4, "X")
    return sp

def tweezers_pose(sp, scale=1.3, close=1.):
    """Tips closed on the spine 3 mm below its base; flat face to camera (edge-on, the slanted tips flared and read as a gap)."""
    o = D.objects["TWEEZERS"]; me = o.data
    rest = np.empty(len(me.vertices) * 3); me.attributes["rest_co"].data.foreach_get("vector", rest); rest = rest.reshape(-1, 3)
    y0, y1 = rest[:, 1].min(), rest[:, 1].max(); zc = .5 * (rest[:, 2].min() + rest[:, 2].max())
    tipz = rest[rest[:, 1] > y1 - .003][:, 2]; gap = (tipz.max() - tipz.min()) - .002      # inner gap at the tips
    want = 2 * SPINE_R * .9 / scale                                       # bite slightly into the spine
    d = np.clip((rest[:, 1] - y0) / (y1 - y0), 0, 1) ** 1.3
    shift = .5 * max(0., gap - want) * close * d
    new = rest.copy(); new[:, 2] -= np.sign(rest[:, 2] - zc) * shift
    me.vertices.foreach_set("co", new.ravel()); me.update()
    xc = .5 * (rest[:, 0].min() + rest[:, 0].max())
    tip_local = V((xc, y1 - .0015, zc))
    grip = sp.matrix_world @ V((0, 0, SPINE_L - .003))
    rot = M.Rotation(R(-90), 4, "X") @ M.Rotation(R(2.5), 4, "Y")   # +Y -> -Z; broad flat face to camera, prongs open in depth
    S = M.Diagonal((scale, scale, scale, 1))
    o.matrix_world = M.Translation(grip) @ rot @ S @ M.Translation(-tip_local)
    # centre the two real prong tips on the spine axis (the mesh is not symmetric about its bbox centre)
    sel = new[:, 1] > y1 - .004
    mw = o.matrix_world
    tips = [np.array([mw @ V(p) for p in new[sel & (np.sign(rest[:, 2] - zc) == k)]]) for k in (-1, 1)]
    mid = .5 * (tips[0].mean(0) + tips[1].mean(0))
    off = V((grip.x - mid[0], grip.y - mid[1], 0.))
    o.matrix_world = M.Translation(off) @ mw
    return o

def stat_pop(txt="\u00bd LB", loc=None, size=.024):
    """Bold yellow stat pop with a dark outline, facing the camera."""
    font = D.fonts.load(ROOT + "assets/fonts/montserrat/Montserrat-ExtraBold.ttf", check_existing=True)
    for nm in ("POP_HALF_LB", "POP_HALF_LB_OUT"):
        o = D.objects.get(nm)
        if o: D.objects.remove(o, do_unlink=True)
    def mk(nm, off, ext, mat):
        cu = D.curves.new(nm, "FONT"); cu.body = txt; cu.font = font; cu.size = size
        cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = ext; cu.bevel_depth = .00035; cu.offset = off
        o = D.objects.new(nm, cu); link(o, "05_Props"); cu.materials.append(mat); return o
    if not D.materials.get("PopYellow"):
        s = NT("PopYellow"); sh = s.bsdf(col=lin("#FFC928"), rough=.35, ec=lin("#FFC928"), es=.55); s.fin(sh)
        s = NT("PopOutline"); sh = s.bsdf(col=lin("#3B2310"), rough=.6); s.fin(sh)
    a = mk("POP_HALF_LB", 0., .0016, D.materials["PopYellow"])
    b = mk("POP_HALF_LB_OUT", .0011, .0009, D.materials["PopOutline"])
    b.parent = a; b.location = (0, 0, -.0012)
    return a

def hero_camera(foc_target):
    T = H + V((.0, 0., -.045))
    P = T + V((.018, -.36, -.035))
    cam(P, T, 50, foc=(V(foc_target) - P).length, fst=8.)
    return P, T

once_prepare()
pork, Pl, th = pork_pose()
sp = spine_pose()
tw = tweezers_pose(sp)
studio_lights(H + V((0, 0, -.05)))
sky_world()
pop = stat_pop()
P, T = hero_camera(H + V((0, -.02, -.04)))
rig = D.objects["CAM_RIG_MASTER"]
pop.location = H + V((-.036, -.03, .018))
pop.rotation_mode = "QUATERNION"; pop.rotation_quaternion = rig.rotation_quaternion @ Q((0, 0, 1), R(7))
sc.frame_set(65)
print("hero_s01 ok: hang angle", round(math.degrees(th), 1), "pork bbox z",
      round(min((pork.matrix_world @ v.co).z for v in pork.data.vertices), 3), "->", round(max((pork.matrix_world @ v.co).z for v in pork.data.vertices), 3))
