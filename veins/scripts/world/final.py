# Veins v2 animation: S10 macrophages + trapped cells, S12 robin nest + egg, camera-space FX card (swap cover + iris).
# exec after anim_world.py, clot.py, outside.py (same namespace).
rngf = np.random.default_rng(57)
EGG_LT, EGG_DK = lin("#9ED8CF"), lin("#6FB9B0")
POOL = V((EXIT.x - 0.0006, EXIT.y - 0.0026, 0.0)); POOL.z = floor_z(POOL.x, POOL.y)

# ---------------------------------------------------------------- trapped cells + macrophages (S10)
NTR = 34
TRP = dict(p=np.array([(POOL.x + rngf.uniform(-0.007, 0.004), POOL.y + rngf.uniform(-0.004, 0.0015), 0.) for _ in range(NTR)]),
           rot=rand_rot(NTR), ph=rngf.uniform(0, 6.28, NTR))
for i in range(NTR): TRP["p"][i, 2] = floor_z(TRP["p"][i, 0], TRP["p"][i, 1]) + 0.0009
MAC = [dict(c0=V((POOL.x - 0.0055, POOL.y - 0.0030, 0)), v=V((0.00009, 0.00003, 0)), r=0.0017, eat=None),
       dict(c0=V((POOL.x + 0.0022, POOL.y + 0.0006, 0)), v=V((-0.00005, -0.00004, 0)), r=0.0019, eat=7),
       dict(c0=V((POOL.x - 0.0095, POOL.y + 0.0008, 0)), v=V((0.00006, -0.00002, 0)), r=0.0016, eat=None),
       dict(c0=V((POOL.x + 0.0006, POOL.y - 0.0058, 0)), v=V((-0.00003, 0.00007, 0)), r=0.0016, eat=None)]
EAT_CELLS = (3, 7, 12, 19)           # cells already inside macrophages (green-tinted), + the one eaten on "eats"

def mac_mats():
    s = NT(mat_replace("Macrophage"))
    lw = s.n("ShaderNodeLayerWeight"); s.put(lw.inputs["Blend"], .35)
    P = s.tc("Object"); n_ = s.noise(P, 1800., 3, .55)
    c = s.mix(s.mr(n_, .3, .7, 0, 1, True), lin("#E9DCC6"), lin("#F4EEE2"))
    sh = s.bsdf(col=c, rough=.42, spec=.45, sss=.6, sssr=.0008, coat=.4, coatr=.2, nrm=s.bump(n_, .25, .0002))
    s.put(sh.node.inputs["Alpha"], s.mr(lw.outputs["Facing"], 0., 1., .82, .38))
    m = s.fin(sh, blend=True); m.use_backface_culling = True
    s2 = NT(mat_replace("RBC_Green"))
    g_ = s2.prop("eat_g")
    c2 = s2.mix(g_, lin("#9A1A14"), lin("#5F7A22"))
    sh2 = s2.bsdf(col=c2, rough=.45, spec=.25, sss=.3, sssr=.0004)
    s2.fin(sh2)

def mac_build():
    for n_ in ("MACROPHAGES", "RBC_TRAP", "RBC_EATEN"):
        o = D.objects.get(n_)
        if o: D.objects.remove(o, do_unlink=True)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.)
    sv = np.array([v.co[:] for v in bm.verts]); sf = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    bpy.app.driver_namespace["vw_mac_sphere"] = (sv, sf)
    V_ = np.zeros((len(sv) * len(MAC), 3)); F_ = []
    for k in range(len(MAC)): F_ += [tuple(i + k * len(sv) for i in f) for f in sf]
    me = D.meshes.new("MACROPHAGES"); me.from_pydata(V_.tolist(), [], F_); me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(D.materials["Macrophage"])
    ob = D.objects.new("MACROPHAGES", me); link(ob, "04_Blood"); to_frame(ob)
    tv, tf = rbc_template()
    for nm_, n, mat in (("RBC_TRAP", NTR, "RBC"), ("RBC_EATEN", len(EAT_CELLS), "RBC_Green")):
        me = D.meshes.new(nm_); faces = []
        for k in range(n): faces += [tuple(i + k * len(tv) for i in f) for f in tf]
        me.from_pydata(np.zeros((n * len(tv), 3)).tolist(), [], faces); me.update()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(D.materials[mat])
        o = D.objects.new(nm_, me); link(o, "04_Blood"); to_frame(o)

def mac_centre(k, f):
    m = MAC[k]; c = m["c0"] + m["v"] * (f - 833) + V((0.0003 * math.sin(f * .05 + k), 0.0003 * math.cos(f * .04 + 2 * k), 0))
    c.z = floor_z(c.x, c.y) + m["r"] * 0.62
    return c

def mac_state(f):
    on = 826 <= f < 892 and win_open(f) > 0.02
    for n_ in ("MACROPHAGES", "RBC_TRAP", "RBC_EATEN"):
        o = D.objects[n_]; o.hide_render = not on; o.hide_viewport = not on
    if not on: return
    sv, sf = bpy.app.driver_namespace["vw_mac_sphere"]
    out = []
    for k, m in enumerate(MAC):
        c = mac_centre(k, f); dirv = m["v"].normalized()
        d = np.array(tuple(dirv))
        lam = np.clip(sv @ d, 0, 1) ** 3 * 0.55 * (0.8 + 0.2 * math.sin(f * .21 + k))      # leading lamellipod
        pods = 0.22 * np.maximum(0, np.sin(sv[:, 0] * 5 + f * .09 + k) * np.sin(sv[:, 1] * 4 - f * .07 + 2 * k)) ** 2
        wob = 0.06 * np.sin(sv[:, 2] * 6 + f * .15 + k)
        if m["eat"] is not None:
            # cup opening toward the cell it eats, then closing (846-858)
            tc = np.array(trap_pos(m["eat"], f)) - np.array(tuple(c)); tc /= np.linalg.norm(tc) + 1e-9
            cup = np.clip(sv @ tc, 0, 1) ** 4 * 0.45 * bump(f, 840, 849, 858)
        else: cup = 0.
        r = m["r"] * (1 + lam + pods + wob + cup)
        p = sv * r[:, None] * np.array([1.0, 1.0, 0.62]) + np.array(tuple(c))
        out.append(p)
    ob = D.objects["MACROPHAGES"]; ob.data.vertices.foreach_set("co", np.vstack(out).ravel().astype(np.float32)); ob.data.update()
    # trapped cells (jiggling in the pool), one is pulled into macrophage 1 on "eats"
    tv, tf = rbc_template(); P_ = []
    for i in range(NTR):
        p = np.array(trap_pos(i, f)); P_.append((TRP["rot"][i] @ tv.T).T * (0. if i in EAT_CELLS[:3] else 1.) + p)
    o = D.objects["RBC_TRAP"]; o.data.vertices.foreach_set("co", np.vstack(P_).ravel().astype(np.float32)); o.data.update()
    P_ = []
    for j, i in enumerate(EAT_CELLS):
        mk = (j % 3) if j < 3 else 1
        c = np.array(tuple(mac_centre(mk if j < 3 else 1, f)))
        if j < 3: p = c + np.array([0.0006 * math.cos(j * 2 + f * .03), 0.0006 * math.sin(j * 2 + f * .03), 0.0001])
        else: p = np.array(trap_pos(i, f)) + (c - np.array(trap_pos(i, f))) * ss(f, 846, 858)
        P_.append((TRP["rot"][i] @ tv.T).T * 0.85 + p)
    o = D.objects["RBC_EATEN"]; o.data.vertices.foreach_set("co", np.vstack(P_).ravel().astype(np.float32)); o.data.update()
    sc["eat_g"] = 0.7 + 0.3 * ss(f, 856, 876)
    # the newest one turns from red to green inside: drive with the same prop (all eaten cells share it)

def trap_pos(i, f):
    p = TRP["p"][i]
    return (p[0] + 0.00012 * math.sin(f * .07 + TRP["ph"][i]), p[1] + 0.0001 * math.cos(f * .05 + TRP["ph"][i]), p[2])

# ---------------------------------------------------------------- robin nest + egg (S12)
NEST_AT = V((2.6, -0.4, 1.0))
def nest_setup():
    if D.objects.get("NEST_FRAME"): return
    before = set(D.objects)
    bpy.ops.import_scene.gltf(filepath="D:/3d shorts/assets/sketchfab/veins/robin_nest/gltf/scene.gltf")
    new = [o for o in D.objects if o not in before]
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        link(o, "08_Asset_Anchors")
    meshes = [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    allv = np.array([o.matrix_world @ v.co for o in meshes for v in o.data.vertices])
    lo, hi = allv.min(0), allv.max(0); size = (hi - lo)[:2].max()
    s_ = 0.16 / size                                        # a robin's nest is ~16 cm across
    root = [o for o in new if o.parent is None][0]
    root.matrix_world = M.Translation(NEST_AT) @ M.Diagonal((s_, s_, s_, 1)) @ M.Translation(-V(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))) @ root.matrix_world
    bpy.context.view_layer.update()
    eggs = [o for o in meshes if o.name.lower().startswith("egg")]
    # eggshell material (same recipe as the skin's egg layer, object space in metres)
    s = NT(mat_replace("Eggshell"))
    P = s.tc("Object")
    egm = s.noise(s.mp(P, sc=(1., 1., 1.)), 55., 4, .6)
    egc = s.mix(s.mr(egm, .35, .7, 0, 1, True), EGG_DK, EGG_LT)
    egc = s.mix(s.f("MULTIPLY", s.mr(s.noise(P, 420., 2, .5), .55, .75, 0, 1, True), .25), egc, lin("#C8ECE6"))
    sh = s.bsdf(col=egc, rough=.42, spec=.45, sss=.15, sssr=.001, coat=.2, coatr=.3)
    em = s.fin(sh)
    for e in eggs:
        e.data.materials.clear(); e.data.materials.append(em)
        for p in e.data.polygons: p.use_smooth = True
    hero = max(eggs, key=lambda o: (o.matrix_world @ V(o.bound_box[6])).z)
    bb = [hero.matrix_world @ V(c) for c in hero.bound_box]
    ec = sum(bb, V()) / 8; top = max(bb, key=lambda v: v.z).z
    fr = empty("NEST_FRAME", "08_Asset_Anchors", s=.02); fr.location = ec
    bpy.app.driver_namespace["vw_nest"] = dict(egg=hero.name, c=tuple(ec), top=top, r=(max(b.z for b in bb) - min(b.z for b in bb)) / 2)
    l = light("NEST_KEY", "AREA", ec + V((-0.25, -0.35, 0.45)), 18., kelvin(5200), .4, aim_at=ec)
    l.data.use_custom_distance = True; l.data.cutoff_distance = 1.2
    l2 = light("NEST_RIM", "AREA", ec + V((0.3, 0.35, 0.2)), 8., kelvin(9000), .3, aim_at=ec)
    l2.data.use_custom_distance = True; l2.data.cutoff_distance = 1.2

def nest_poses():
    nd = bpy.app.driver_namespace["vw_nest"]; r_ = nd["r"]
    EGGC = pose((0., -0.003, r_ * 0.55), -95, 70, .010, -30, 50, 0., 24, sp="N")
    NESTW = pose((0., 0.01, -0.01), -100, 28, .30, -12, 50, 0., 8, sp="N", fp=(0, 0, 0))
    NESTH = pmod(NESTW, az=-92, dist=.285)
    EGGIN = pose((0., -0.002, r_ * 0.4), -98, 55, .009, -20, 50, 0., 24, sp="N")
    return EGGC, NESTW, NESTH, EGGIN
def nest_cam(f):
    EGGC, NESTW, NESTH, EGGIN = nest_poses()
    return cam_track(f, [(1014, EGGC, "lin"), (1035, NESTW, "io"), (1048, NESTH, "io"), (1059, EGGIN, "in2")])

# ---------------------------------------------------------------- camera-space card: hides the two swaps, irises open onto frame 1
def card_setup():
    o = D.objects.get("FX_CARD")
    if o: D.objects.remove(o, do_unlink=True)
    s = NT(mat_replace("FXCard"))
    uv = s.tc("UV"); u, v, _ = s.sep(uv)
    du = s.f("MULTIPLY", s.f("SUBTRACT", u, .5), 1.); dv = s.f("MULTIPLY", s.f("SUBTRACT", v, .5), 1.0)
    ell = s.f("SQRT", s.f("ADD", s.f("POWER", s.f("DIVIDE", du, .5), 2.), s.f("POWER", s.f("DIVIDE", dv, .28), 2.)))
    hole = s.prop("card_hole")
    nz = s.noise(uv, 9., 2, .5)
    edge = s.f("ADD", hole, s.f("MULTIPLY", s.f("SUBTRACT", nz, .5), .08))
    keep = s.mr(ell, s.f("SUBTRACT", edge, .03), edge, 0., 1., True)
    a = s.f("MULTIPLY", keep, s.prop("card_a"))
    egc = s.mix(s.mr(s.noise(uv, 14., 4, .6), .35, .7, 0, 1, True), (.36, .62, .58), (.52, .78, .74))
    blue = s.mix(s.mr(s.noise(uv, 10., 3, .6), .3, .7, 0, 1, True), (.05, .14, .62), (.12, .28, .86))
    c = s.mix(s.prop("card_blue"), egc, blue)
    rimc = s.mr(ell, s.f("SUBTRACT", edge, .03), s.f("ADD", edge, .06), 1., 0., True)
    c = s.mix(s.f("MULTIPLY", rimc, s.f("GREATER_THAN", hole, .02)), c, (.30, .06, .08))
    em = s.emis(c, 2.0)
    sh = s.mixs(a, s.transp(), em)
    m = s.fin(sh); m.surface_render_method = "BLENDED"
    me = D.meshes.new("FX_CARD"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.update()
    uvl = me.uv_layers.new();
    for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uvl.data[i].uv = (x, y)
    me.materials.append(m)
    o = D.objects.new("FX_CARD", me); link(o, "07_Camera"); o.parent = D.objects["Camera"]
    for k in ("card_a", "card_hole", "card_blue"):
        if k not in sc: sc[k] = 0.0
    return o

def card_state(f):
    a = keys(f, [(1010, 0), (1013, 1), (1015, 1), (1018, 0), (1052, 0), (1058, 1)]) if f < 1062 else 1.
    hole = keys(f, [(1061, 0), (1074, 1.6)], "in2") if f >= 1060 else 0.
    if f >= 1075: a = 0.
    sc["card_a"] = a; sc["card_hole"] = hole; sc["card_blue"] = keys(f, [(1054, 0), (1060, 1)]) if f > 1030 else 0.
    o = D.objects["FX_CARD"]; on = a > 0.001
    o.hide_render = not on; o.hide_viewport = not on
    cd = D.objects["Camera"].data
    d = 0.0035; hh = d * (cd.sensor_height / 2) / cd.lens * 1.25
    o.matrix_basis = M.Translation((0, 0, -d)) @ M.Diagonal((hh * 1080 / 1920 * 1.1, hh, 1, 1))

def final_setup():
    mac_mats(); mac_build(); nest_setup(); card_setup()
for fn in (mac_state,):
    if fn.__name__ not in [e.__name__ for e in EXTRA]: EXTRA.append(fn)
if "card_state" not in [e.__name__ for e in POST]: POST.append(card_state)
