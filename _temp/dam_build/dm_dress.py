"""Set dressing from Poly Haven assets (GPU-instanced: one shared mesh per variant, GN Instance on Points).
Trees, rocks, grass, ferns, flowers, reeds, pebbles, cut-face rim grass + roots, hero river boulders, street lamps."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix
import dm_common as C, dm_layout as L, dm_terrain as TR, dm_village as V
from dm_mats import G, hx

ASSETS = os.path.join(C.PH, "dam_assets.blend")
FC = "05_Foliage"


# ------------------------------------------------------------------------------------------- assets + retint
def append_assets():
    with bpy.data.libraries.load(ASSETS, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith("AST_")]
    for c in dst.collections:
        c.use_fake_user = True
        for o in c.objects: o.hide_render = False
    return {c.name: c for c in dst.collections}


def _tint(mat, ramp_stops, sat=1.0, gain=1.0, per_instance=True):
    nt = mat.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or b.get("tinted"): return
    bc = b.inputs["Base Color"]
    if not bc.is_linked: return
    src = bc.links[0].from_socket; g = G(nt); g.x = 300
    oi = g.n("ShaderNodeObjectInfo")
    fac = oi.outputs["Random"] if per_instance else 0.5
    tint = g.ramp(fac, ramp_stops)
    lum = g.n("ShaderNodeRGBToBW"); g.l(src, lum.inputs[0])
    detail = g.maprange(lum.outputs[0], 0.02, 0.55, 0.55, 1.35)
    col = g.mix(1.0, tint, g.ramp(detail, [(0.0, (0, 0, 0)), (1.0, (1, 1, 1))]), "MULTIPLY")
    col = g.mix(1.0 - sat, col, g.mix(1.0, src, tint, "MULTIPLY"))
    col = g.mix(1.0, col, (gain, gain, gain), "MULTIPLY")
    g.l(g.clampcol(col, 0.03, 0.8), bc); b["tinted"] = 1
    try: b.inputs["Subsurface Weight"].default_value = 0.0
    except KeyError: pass


def retint():
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None: continue
        n = m.name.lower()
        if ("fir_sapling" in n or "pine_sapling" in n) and ("twig" in n or "needle" in n) and "dead" not in n:
            _tint(m, [(0.0, hx("#1B2C1B")), (0.35, hx("#24381F")), (0.65, hx("#34482A")), (1.0, hx("#4C5A2E"))], sat=0.85, gain=1.15)
        elif ("fir_sapling" in n or "pine_sapling" in n) and ("branch" in n or "bark" in n):
            _tint(m, [(0.0, hx("#3A2A1E")), (1.0, hx("#5A4430"))], sat=0.8)
        elif n.startswith(("tree_small_02_leaves", "island_tree_02_leaves", "searsia_lucida_leaves")):
            _tint(m, [(0.0, hx("#3E5A24")), (0.4, hx("#55702E")), (0.75, hx("#6E8236")), (1.0, hx("#8A8C3C"))], sat=0.8, gain=1.1)
        elif n.startswith(("tree_small_02_trunk", "tree_small_02_branches", "island_tree_02", "searsia_lucida")) and "leaves" not in n:
            _tint(m, [(0.0, hx("#4A3D32")), (1.0, hx("#6A5A4A"))], sat=0.6)
        elif n.startswith(("grass_medium_02", "grass_bermuda")):
            _tint(m, [(0.0, hx("#55682C")), (0.5, hx("#6E8236")), (0.8, hx("#8E8A44")), (1.0, hx("#A4924E"))], sat=0.7)
        elif n.startswith("fern_02"):
            _tint(m, [(0.0, hx("#3E5A26")), (1.0, hx("#5E7830"))], sat=0.7)
        elif n.startswith(("rock_moss_set", "namaqualand", "boulder_01", "mountainside", "drone_rock", "rock_face", "stone_01", "rock_07", "rock_09")):
            _tint(m, [(0.0, hx("#8A8274")), (0.5, hx("#9A8E7A")), (1.0, hx("#7E786E"))], sat=0.35, gain=1.25)
        for b in [x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"]:
            if any(k in n for k in ("twig", "needle", "leaves", "grass", "fern", "branches", "nettle", "celandine", "dandelion", "weed", "moss_01", "shrub")):
                try: b.inputs["Subsurface Weight"].default_value = 0.0
                except KeyError: pass
                try:          # light through leaves
                    b.inputs["Transmission Weight"].default_value = 0.0
                except KeyError: pass


def wet_boulders():
    import dm_mats as DM
    for m in bpy.data.materials:
        n = m.name.lower()
        if n.startswith(("namaqualand_boulder", "boulder_04", "boulder_02", "boulder_03", "boulder_01", "rock_moss_set_02", "rock_07", "rock_09", "stone_01")):
            DM.wet_rim(m)


# ------------------------------------------------------------------------------------------- instancing
def variant_set(name, colls):
    """SET collection whose children are the variant collections in alphabetical order (GN pick-instance order)."""
    s = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    for ch in list(s.children): s.children.unlink(ch)
    for c in sorted(colls, key=lambda c: c.name): s.children.link(c)
    s.use_fake_user = True
    return s, sorted(colls, key=lambda c: c.name)


def lod_variants(colls, ratio, tag):
    """Decimated copies of variant collections (same alphabetical order => same GN pick index). Far trees only:
    full-res leaf cards x 1100 trees x every TAA sample was ~2/3 of the frame time."""
    out = []
    dg = bpy.context.evaluated_depsgraph_get()
    for c in colls:
        name = f"{c.name}_{tag}"
        lc = bpy.data.collections.get(name) or bpy.data.collections.new(name)
        for o in list(lc.objects): bpy.data.objects.remove(o, do_unlink=True)
        for o in c.all_objects:
            if o.type != "MESH": continue
            tmp = bpy.data.objects.new("_lodtmp", o.data); bpy.context.scene.collection.objects.link(tmp)
            md = tmp.modifiers.new("dec", "DECIMATE"); md.ratio = ratio; md.use_collapse_triangulate = False
            dg.update(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
            bpy.data.objects.remove(tmp, do_unlink=True)
            me.name = f"{o.data.name}_{tag}"
            lo = bpy.data.objects.new(f"{o.name}_{tag}", me); lo.matrix_world = o.matrix_world.copy(); lc.objects.link(lo)
            lo.visible_shadow = o.visible_shadow
        lc.use_fake_user = True; out.append(lc)
    return out


def scatter(name, P, rot, scl, vidx, set_coll, cname=FC, shadow=True):
    me = bpy.data.meshes.get(name + "_pts")
    if me: bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name + "_pts"); me.vertices.add(len(P)); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    for an, arr, t in (("rot", rot, "FLOAT_VECTOR"), ("scl", scl, "FLOAT"), ("vidx", vidx, "INT")):
        a = me.attributes.new(an, t, "POINT")
        a.data.foreach_set("vector" if t == "FLOAT_VECTOR" else "value", np.asarray(arr, np.float32 if t != "INT" else np.int32).ravel())
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, me); C.coll(cname).objects.link(ob)
    ng = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    mp = N.new("GeometryNodeMeshToPoints"); Lk(gi.outputs[0], mp.inputs[0])
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = set_coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ip = N.new("GeometryNodeInstanceOnPoints"); Lk(mp.outputs[0], ip.inputs["Points"]); Lk(ci.outputs[0], ip.inputs["Instance"])
    ip.inputs["Pick Instance"].default_value = True
    def nattr(n, t):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = t; a.inputs["Name"].default_value = n; return a.outputs[0]
    Lk(nattr("vidx", "INT"), ip.inputs["Instance Index"]); Lk(nattr("rot", "FLOAT_VECTOR"), ip.inputs["Rotation"])
    Lk(nattr("scl", "FLOAT"), ip.inputs["Scale"]); Lk(ip.outputs[0], go.inputs[0])
    md = ob.modifiers.new("inst", "NODES"); md.node_group = ng
    ob.visible_shadow = shadow
    return ob


# ------------------------------------------------------------------------------------------- placement rules
def _exclusion(X, Y):
    """True where nothing may grow (structures, channels, lanes, houses, footbridge)."""
    ex = np.zeros_like(X, dtype=bool)
    ex |= (X > -0.6) & (X < L.DAM_TOE_X + 0.5) & (Y < L.DAM_Y1 + 0.25)                       # dam
    ex |= (X > L.SPILL_X0 - 1.6) & (X < L.SPILL_X1 + 0.3) & (Y > L.SPILL_Y0 - 0.6) & (Y < L.SPILL_Y1 + 0.55)
    cd, _ = L._seg_dist(X, Y, L.chute_path()); ex |= cd < 1.3
    ex |= (X > L.PH_X0 - 0.5) & (X < L.PH_X1 + 0.45) & (Y < L.PH_Y1 + 0.3)                     # powerhouse
    bd, _ = L._seg_dist(X, Y, [(7.55, 2.05), (8.05, 5.55)]); ex |= bd < 0.45                   # footbridge
    ld, _ = L._seg_dist(X, Y, V.LANE); ex |= ld < 0.24
    for (hx_, hy, yaw, ax, ay) in V.footprints(0.12):
        c, s = math.cos(-yaw), math.sin(-yaw); lx = (X - hx_) * c - (Y - hy) * s; ly = (X - hx_) * s + (Y - hy) * c
        ex |= (np.abs(lx) < ax) & (np.abs(ly) < ay)
    from dm_hero import POLES
    for (px, py) in POLES: ex |= np.hypot(X - px, Y - py) < 0.2
    return ex


LOD_C, LOD_R, LOD_RATIO = (5.0, 4.5), (10.0, 10.0), (0.15, 0.07)


def _sightline(X, Y, r=0.75):
    """True on the ground between the B8 hero camera (cine_04 pose) and every cottage: no tree may block a window."""
    import dm_cam as CM
    cx, cy = CM.POSES["village_payoff"][0][:2]
    m = np.zeros(np.shape(X), dtype=bool)
    for (hx_, hy, *_r) in V.HOUSES:
        d, t = L._seg_dist(X, Y, [(cx, cy), (hx_, hy)])
        m |= (d < r) & (t > 0.35) & (t < 0.97)
    return m


def _poisson(xr, yr, r, n_try, rnd, accept):
    """dart throwing with a grid for min distance r; accept(x,y) -> bool"""
    cell = r / math.sqrt(2); gx = int((xr[1] - xr[0]) / cell) + 1; gy = int((yr[1] - yr[0]) / cell) + 1
    grid = -np.ones((gy, gx), dtype=np.int64); pts = []
    xs = rnd.uniform(xr[0], xr[1], n_try); ys = rnd.uniform(yr[0], yr[1], n_try)
    ok = accept(xs, ys)
    for x, y, a in zip(xs, ys, ok):
        if not a: continue
        i, j = int((x - xr[0]) / cell), int((y - yr[0]) / cell)
        bad = False
        for jj in range(max(0, j - 2), min(gy, j + 3)):
            for ii in range(max(0, i - 2), min(gx, i + 3)):
                k = grid[jj, ii]
                if k >= 0 and (pts[k][0] - x) ** 2 + (pts[k][1] - y) ** 2 < r * r: bad = True; break
            if bad: break
        if bad: continue
        grid[j, i] = len(pts); pts.append((x, y))
    return np.array(pts) if pts else np.zeros((0, 2))


def _masks_at(x, y):
    xs, ys, Z = L.field()
    z = L.h_at(x, y)
    eps = 0.08
    sx = (L.h_at(x + eps, y) - L.h_at(x - eps, y)) / (2 * eps); sy = (L.h_at(x, y + eps) - L.h_at(x, y - eps)) / (2 * eps)
    return z, np.hypot(sx, sy)


def _water_ok(x, y, z, clear=0.12):
    lvl = L.river_level(x)
    dry = z > lvl + clear
    res = (x < 0.2) & (z < L.RES_LVL + clear)
    return dry, res


def _place(P, size_of, h_target, rnd, vset, sink=0.04, tilt=0.06):
    n = len(P); vid = rnd.integers(0, len(vset), n)
    sizes = np.array([size_of(c) for c in vset])
    sc = h_target / sizes[vid]
    z = L.h_at(P[:, 0], P[:, 1]) - sink * h_target
    rot = np.stack([rnd.normal(0, tilt, n), rnd.normal(0, tilt, n), rnd.uniform(0, 2 * math.pi, n)], 1)
    return np.stack([P[:, 0], P[:, 1], z], 1), rot, sc, vid


def build(A):
    rnd = np.random.default_rng(2026)
    H_ = lambda c: c["size"][2]
    out = {}
    def S(prefix, names=None):
        cs = [A[k] for k in A if k.startswith(prefix) and (names is None or any(n in k for n in names))]
        return cs
    conifer_set, conifers = variant_set("SET_Conifer", S("AST_fir_sapling__") + S("AST_pine_sapling_small__"))
    bigfir_set, bigfirs = variant_set("SET_BigFir", S("AST_fir_sapling_medium__"))
    # one broadleaf species (island_tree_02, 1.07M faces, full detail); tree_small_02 (2.06M) alone cost ~450 MB VRAM
    broad_set, broads = variant_set("SET_Broadleaf", S("AST_island_tree_02"))
    sears_set, sears = variant_set("SET_Searsia", S("AST_searsia_lucida__", ["__a", "__b", "__c", "__d", "__e"]))
    grass_set, grasses = variant_set("SET_Grass", S("AST_grass_medium_02__"))
    fern_set, ferns = variant_set("SET_Fern", S("AST_fern_02__"))
    flower_set, flowers = variant_set("SET_Flower", S("AST_celandine_01") + S("AST_dandelion_01") + S("AST_nettle_plant", ["tall", "medium"]) + S("AST_weed_plant_02"))
    shrub_set, shrubs = variant_set("SET_Shrub", S("AST_shrub_02__"))
    mossrock_set, mossrocks = variant_set("SET_MossRock", S("AST_rock_moss_set_01__") + S("AST_rock_moss_set_02__"))
    boulder_set, boulders = variant_set("SET_Boulder", S("AST_namaqualand_boulder_0") + S("AST_boulder_01"))
    pebble_set, pebbles = variant_set("SET_Pebble", S("AST_rock_07") + S("AST_rock_09") + S("AST_namaqualand_stones_01__", ["__b", "__c", "__e"]))
    root_set, roots = variant_set("SET_Root", S("AST_pine_roots__"))
    cliff_set, cliffs = variant_set("SET_Cliff", S("AST_namaqualand_cliff_01") + S("AST_mountainside") + S("AST_rock_face_0"))

    # ---- conifer forest: hills + mountains, below tree line, off cliffs, outside structures / village core / reservoir
    def acc_forest(x, y):
        z, sl = _masks_at(x, y); dry, res = _water_ok(x, y, z, 0.18)
        n = L.fbm(x * 0.22 + 3, y * 0.22, 3, seed=40)
        vill = (x > 7.0) & (y < 11.5) & (x < 13.6) & (y > 4.6)
        ok = dry & ~res & (sl < 1.05) & (z < 11.0 + 2.0 * n) & ~_exclusion(x, y) & (n > -0.28) & ~vill & ~_sightline(x, y)
        ok &= (y > L.yc(x) + L.half_w(x) + 0.6)
        return ok
    P = _poisson((-24.0, 24.0), (2.0, 30.0), 0.62, 60000, rnd, acc_forest)
    far = P[:, 1] > 17.5
    P = np.concatenate([P[~far], P[far][rnd.random(far.sum()) < 0.55]])
    big = rnd.random(len(P)) < 0.22
    for tag, Pp, vset, sc_set, hmin, hmax in (("Conifers", P[~big], conifers, conifer_set, 1.35, 2.5),
                                               ("BigFirs", P[big], bigfirs, bigfir_set, 2.1, 3.1)):
        ht = rnd.uniform(hmin, hmax, len(Pp)) * (1 - 0.25 * L.smooth(9.0, 13.0, L.h_at(Pp[:, 0], Pp[:, 1])))
        pts, rot, sc, vid = _place(Pp, H_, ht, rnd, vset, sink=0.02, tilt=0.03)
        # distance LODs from the action centre (dam / powerhouse / village edge): identical up close
        dd = np.hypot(pts[:, 0] - LOD_C[0], pts[:, 1] - LOD_C[1])
        for lt, sel, ratio in (("", dd < LOD_R[0], None), ("L1", (dd >= LOD_R[0]) & (dd < LOD_R[1]), LOD_RATIO[0]),
                               ("L2", dd >= LOD_R[1], LOD_RATIO[1])):
            if not sel.any(): continue
            if ratio is None: vs, scs = vset, sc_set
            else:
                lv = lod_variants(vset, ratio, lt); scs, vs = variant_set(f"{sc_set.name}_{lt}", lv)
            out[tag + lt] = scatter(f"FOL_{tag}{lt}", pts[sel], rot[sel], sc[sel], vid[sel], scs)
            print(f"DRESS {tag}{lt}: {int(sel.sum())}")
    # ---- broadleaf village/river trees (hand-placed around the cottages and the downstream bank)
    BL = [(7.6, 7.3), (8.9, 9.3), (10.0, 6.2), (11.6, 7.4), (12.8, 11.2), (11.4, 10.6), (13.3, 8.7), (9.0, 5.5), (6.4, 6.6), (13.6, 6.4)]
    BL = np.array([p for p in BL if not (_exclusion(np.array([p[0]]), np.array([p[1]]))[0] or _sightline(np.array([p[0]]), np.array([p[1]]))[0])])
    ht = rnd.uniform(1.05, 1.6, len(BL))
    pts, rot, sc, vid = _place(BL, H_, ht, rnd, broads, sink=0.02, tilt=0.02)
    out["Broadleaf"] = scatter("FOL_Broadleaf", pts, rot, sc, vid, broad_set)
    # searsia bushes along the river banks + village edges
    def acc_bush(x, y):
        z, sl = _masks_at(x, y); dry, res = _water_ok(x, y, z, 0.08)
        return dry & ~res & (sl < 0.9) & ~_exclusion(x, y) & (z < 6) & (L.fbm(x * 0.5, y * 0.5, 2, seed=41) > 0.05) & ~_sightline(x, y, 0.5)
    Pb = _poisson((2.6, 16.0), (1.8, 12.0), 0.45, 9000, rnd, acc_bush)
    pts, rot, sc, vid = _place(Pb, H_, rnd.uniform(0.35, 0.8, len(Pb)), rnd, sears, sink=0.03, tilt=0.05)
    out["Searsia"] = scatter("FOL_Searsia", pts, rot, sc, vid, sears_set)
    Ps = _poisson((-16.0, 16.0), (1.0, 14.0), 0.9, 9000, rnd, acc_bush)
    pts, rot, sc, vid = _place(Ps, H_, rnd.uniform(0.22, 0.45, len(Ps)), rnd, shrubs, sink=0.05)
    out["Shrubs"] = scatter("FOL_Shrubs", pts, rot, sc, vid, shrub_set)
    # ---- mossy rock outcrops on the hills, cliff hero rocks on steep ground
    def acc_rock(x, y):
        z, sl = _masks_at(x, y); dry, res = _water_ok(x, y, z, 0.05)
        return dry & (sl > 0.35) & ~_exclusion(x, y) & (y > 3.0)
    Pr = _poisson((-20.0, 20.0), (3.0, 22.0), 1.1, 9000, rnd, acc_rock)
    pts, rot, sc, vid = _place(Pr, H_, rnd.uniform(0.18, 0.55, len(Pr)), rnd, mossrocks, sink=0.35, tilt=0.25)
    out["MossRocks"] = scatter("FOL_MossRocks", pts, rot, sc, vid, mossrock_set)
    def acc_cliff(x, y):
        z, sl = _masks_at(x, y)
        return (sl > 0.95) & ~_exclusion(x, y) & (y > 6.0) & (z > 3.0)
    Pc = _poisson((-24.0, 24.0), (6.0, 26.0), 2.6, 6000, rnd, acc_cliff)
    pts, rot, sc, vid = _place(Pc, H_, rnd.uniform(0.9, 1.8, len(Pc)), rnd, cliffs, sink=0.45, tilt=0.2)
    out["Cliffs"] = scatter("FOL_CliffRocks", pts, rot, sc, vid, cliff_set)
    # ---- riverbank boulders (wet rims) + pebbles on gravel bars
    def acc_bank(x, y):
        z, sl = _masks_at(x, y); lvl = L.river_level(x); d = np.abs(y - L.yc(x)) / L.half_w(x)
        return (d > 0.7) & (d < 1.45) & (z < lvl + 0.35) & ~_exclusion(x, y) & ~((x > -0.8) & (x < 1.4))
    Pk = _poisson((-20.0, 20.0), (0.05, 6.0), 0.55, 7000, rnd, acc_bank)
    pts, rot, sc, vid = _place(Pk, H_, rnd.uniform(0.12, 0.34, len(Pk)), rnd, boulders, sink=0.3, tilt=0.3)
    out["BankBoulders"] = scatter("FOL_BankBoulders", pts, rot, sc, vid, boulder_set)
    def acc_peb(x, y):
        z, sl = _masks_at(x, y); lvl = L.river_level(x); d = np.abs(y - L.yc(x)) / L.half_w(x)
        return (d > 0.85) & (d < 1.6) & (z < lvl + 0.45) & ~_exclusion(x, y) & (x > -12) & (x < 12)
    Pp = _poisson((-12.0, 12.0), (0.03, 6.0), 0.11, 40000, rnd, acc_peb)
    pts, rot, sc, vid = _place(Pp, H_, rnd.uniform(0.025, 0.07, len(Pp)), rnd, pebbles, sink=0.35, tilt=0.6)
    out["Pebbles"] = scatter("FOL_Pebbles", pts, rot, sc, vid, pebble_set)
    # ---- meadow: grass clumps, ferns at forest edges, flowers; denser near the camera / cut rim
    def acc_grass(x, y):
        z, sl = _masks_at(x, y); dry, res = _water_ok(x, y, z, 0.10)
        A, _ = TR.mask_at(x, y)
        return dry & (sl < 0.75) & ~_exclusion(x, y) & (A[:, 0] < 0.3) & (A[:, 1] < 0.3) & (A[:, 3] < 0.4)
    Pg = _poisson((-13.0, 13.5), (0.0, 9.0), 0.085, 160000, rnd, acc_grass)
    keep = rnd.random(len(Pg)) < (1.0 - 0.55 * L.smooth(2.0, 9.0, Pg[:, 1]))
    Pg = Pg[keep]
    resz = (Pg[:, 0] < 0.2) & (L.h_at(Pg[:, 0], Pg[:, 1]) < L.RES_LVL + 0.1)
    for tag, sel in (("Grass", ~resz), ("GrassResZone", resz)):
        pts, rot, sc, vid = _place(Pg[sel], H_, rnd.uniform(0.05, 0.12, sel.sum()), rnd, grasses, sink=0.05, tilt=0.15)
        out[tag] = scatter("FOL_" + tag, pts, rot, sc, vid, grass_set, shadow=False)
        print(f"DRESS {tag}: {len(pts)}")
    # B1-B6: the powerhouse terrace + pit lid is plain valley meadow (hidden from B7 when the pit is revealed)
    Ph = _poisson((L.PH_X0 - 0.5, L.PH_X1 + 0.45), (0.02, L.PH_Y1 + 0.3), 0.085, 8000, rnd,
                  lambda x, y: np.ones(np.shape(x), dtype=bool))
    hph = rnd.uniform(0.05, 0.12, len(Ph))
    pts, rot, sc, vid = _place(Ph, H_, hph, rnd, grasses, sink=0.05, tilt=0.15)
    pts[:, 2] = L.height(Ph[:, 0], Ph[:, 1], pit=False) + 0.003 - 0.05 * hph
    out["GrassPH"] = scatter("FOL_GrassPH", pts, rot, sc, vid, grass_set, shadow=False)
    print(f"DRESS GrassPH: {len(pts)}")
    Pf = _poisson((-13.0, 13.5), (2.0, 11.0), 0.32, 30000, rnd, lambda x, y: acc_grass(x, y) & (L.fbm(x * 0.6, y * 0.6, 2, seed=44) > 0.12))
    pts, rot, sc, vid = _place(Pf, H_, rnd.uniform(0.09, 0.17, len(Pf)), rnd, ferns, sink=0.05, tilt=0.12)
    out["Ferns"] = scatter("FOL_Ferns", pts, rot, sc, vid, fern_set, shadow=False)
    Pw = _poisson((-13.0, 13.5), (0.0, 9.0), 0.20, 30000, rnd, lambda x, y: acc_grass(x, y) & (L.fbm(x * 0.9, y * 0.9, 2, seed=45) > 0.2))
    pts, rot, sc, vid = _place(Pw, H_, rnd.uniform(0.04, 0.09, len(Pw)), rnd, flowers, sink=0.05, tilt=0.12)
    out["Flowers"] = scatter("FOL_Flowers", pts, rot, sc, vid, flower_set, shadow=False)
    # ---- reeds: tall grass at the waterline (downstream bank + reservoir margins)
    def acc_reed(x, y):
        z, sl = _masks_at(x, y); lvl = L.river_level(x)
        return (z > lvl - 0.02) & (z < lvl + 0.12) & ~_exclusion(x, y) & (L.fbm(x * 0.8, y * 0.8, 2, seed=46) > 0.0) & (x > 1.0)
    Pq = _poisson((1.0, 16.0), (0.0, 6.0), 0.07, 30000, rnd, acc_reed)
    pts, rot, sc, vid = _place(Pq, H_, rnd.uniform(0.12, 0.22, len(Pq)), rnd, grasses, sink=0.04, tilt=0.12)
    out["Reeds"] = scatter("FOL_Reeds", pts, rot, sc * np.array([1.0]), vid, grass_set, shadow=False)
    # ---- cut-face rim: overhanging grass tufts and roots poking out of the topsoil
    xs = np.arange(-13.4, 13.4, 0.05)
    top = TR.cut_top(xs); lvl = L.river_level(xs)
    dry = top > lvl + 0.06
    dry &= ~((xs > -0.6) & (xs < L.PH_X1 + 0.4))
    xr = xs[dry] + rnd.uniform(-0.02, 0.02, dry.sum())
    Pe = np.stack([xr, rnd.uniform(0.0, 0.05, len(xr))], 1)
    pts, rot, sc, vid = _place(Pe, H_, rnd.uniform(0.07, 0.14, len(Pe)), rnd, grasses, sink=0.0, tilt=0.0)
    rot[:, 0] = rnd.uniform(-0.55, -0.25, len(rot))           # lean out over the edge (towards -Y)
    out["RimGrass"] = scatter("FOL_RimGrass", pts, rot, sc, vid, grass_set, shadow=False)
    xr2 = xs[dry][::5] + rnd.uniform(-0.05, 0.05, len(xs[dry][::5]))
    Pr2 = np.stack([xr2, np.full(len(xr2), -0.004)], 1)
    pts, rot, sc, vid = _place(Pr2, H_, rnd.uniform(0.05, 0.09, len(Pr2)), rnd, roots, sink=0.0, tilt=0.0)
    pts[:, 2] = TR.cut_top(xr2) - rnd.uniform(0.05, 0.22, len(xr2))
    rot = np.stack([np.full(len(xr2), math.pi / 2) + rnd.normal(0, 0.15, len(xr2)), rnd.uniform(-0.4, 0.4, len(xr2)), rnd.uniform(0, 2 * math.pi, len(xr2))], 1)
    out["Roots"] = scatter("FOL_CutRoots", pts, rot, sc * 0.6, vid, root_set, shadow=False)
    return out, {"boulder_set": boulder_set, "boulders": boulders, "lamp": A.get("AST_street_lamp_01__main")}


def hero_boulders(info, M):
    """Beat-1 boulder line across the river at x ~ 0.25 (individual objects so they can drop in at Gate 4)."""
    rnd = random.Random(12)
    bl = info["boulders"]; out = []; gaps = []
    ys = [0.28, 0.86, 1.44, 2.02, 2.58]          # all seated inside the channel (y -0.43..2.87 at x=0.25), none past the cut
    picks = [4, 2, 0, 3, 1]
    TOPS = [0.44, 0.49, 0.42, 0.47, 0.43]          # g4fix: seated deeper          # crest line above the clay rim (0.33) and the brimming lake (0.37)
    prev_edge = None
    for k, (y, pi) in enumerate(zip(ys, picks)):
        c = bl[pi % len(bl)]; sz = Vector(c["size"])
        s = rnd.uniform(0.70, 0.85) / max(sz.z, 1e-3) * 0.75
        s = min(s, 0.58 / max(sz.x, sz.y))
        e = bpy.data.objects.new(f"HERO_Boulder_{k}", None)
        e.instance_type = "COLLECTION"; e.instance_collection = c
        x = 0.25 + rnd.uniform(-0.06, 0.06); bed = float(L.h_at(x, y))
        H = (TOPS[k] - bed) / 0.88                                    # Gate 4: every row boulder stands clear of the water
        z = bed - 0.12 * H
        e.location = (x, y, z); e.rotation_euler = (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0, 6.28))
        s *= 1.25; e.scale = (s, s, H / max(sz.z, 1e-3)); e["r"] = 0.5 * s * max(sz.x, sz.y); C.coll("03_Build").objects.link(e); out.append(e)
    TOP2 = [0.55, 0.30, 0.34]
    for k, (x, y, sc_) in enumerate(((0.30, 3.02, 0.95), (-0.16, 1.70, 0.9), (-0.14, 0.62, 0.85)), start=5):
        c = bl[(k * 3) % len(bl)]; sz = Vector(c["size"])
        s = min(rnd.uniform(0.70, 0.85) / max(sz.z, 1e-3) * 0.75, 0.58 / max(sz.x, sz.y)) * sc_
        e = bpy.data.objects.new(f"HERO_Boulder_{k}", None)
        e.instance_type = "COLLECTION"; e.instance_collection = c
        bed = float(L.h_at(x, y)); H = max(s * sz.z * 1.5, (TOP2[k - 5] - bed) / 0.88)
        e.location = (x, y, bed - 0.12 * H)
        e.rotation_euler = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(0, 6.28))
        e.scale = (s, s, H / max(sz.z, 1e-3)); e["r"] = 0.5 * s * max(sz.x, sz.y); C.coll("03_Build").objects.link(e); out.append(e)
    for a, b in zip(ys, ys[1:]):
        gaps.append(((a + b) / 2, 0.14))
    return out, gaps


def clay_fill(M, ys=(0.0, 3.0), x=0.25):
    """Organically packed wet clay pressed between the boulders: lumpy ridge across the river (bmesh + noise)."""
    import bmesh
    from mathutils import noise
    bm = bmesh.new(); nu, nv = 160, 28
    rows = []
    for i in range(nu + 1):
        y = ys[0] + (ys[1] - ys[0]) * i / nu; zb = float(L.h_at(x, y)) - 0.05
        row = []
        for j in range(nv + 1):
            t = j / nv; a = math.pi * t
            top = max(L.CLAY_RIM + 0.03 - zb, 0.06) + 0.03 * noise.noise(Vector((y * 3.0, 0.3, 1.0)))   # level crest
            px = x + 0.36 * math.cos(a) * (1 + 0.15 * noise.noise(Vector((y * 6, t * 3, 2.0))))
            pz = zb + (top - 0.0) * math.sin(a) ** 0.7 + 0.025 * noise.noise(Vector((y * 14, t * 9, 4.0)))
            row.append(bm.verts.new((px, y, pz)))
        rows.append(row)
    # one plug per gap (split between boulder centres) so Gate 4 can pack them in one by one
    import dm_geo as GE
    cuts = [ys[0], 0.28, 0.86, 1.44, 2.02, 2.58, ys[1] + 1e-6]; yi = [ys[0] + (ys[1] - ys[0]) * i / nu for i in range(nu + 1)]
    obs = []
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        ii = [i for i, yv in enumerate(yi) if a - 1e-9 <= yv <= b + (ys[1] - ys[0]) / nu]
        pb = bmesh.new(); pr = [[pb.verts.new(v.co) for v in rows[i]] for i in ii]
        for i in range(len(pr) - 1):
            for j in range(nv): pb.faces.new((pr[i][j], pr[i + 1][j], pr[i + 1][j + 1], pr[i][j + 1]))
        for cap in (pr[0], pr[-1][::-1]):
            if len(cap) > 2: pb.faces.new(cap)
        ob = GE.to_obj(f"HERO_ClayFill_{k}", pb, "03_Build", [M["clay"]], smooth_angle=80); obs.append(ob)
    bm.free()
    return obs


def street_lamps(info, M):
    c = info["lamp"]; out = []
    if c is None: return out
    s = 0.46 / c["size"][2]
    for k, (x, y) in enumerate(V.LAMPS):
        e = bpy.data.objects.new(f"VIL_Lamp_{k}", None); e.instance_type = "COLLECTION"; e.instance_collection = c
        e.location = (x, y, float(L.h_at(x, y)) - 0.01); e.scale = (s, s, s); e.rotation_euler = (0, 0, random.Random(k).uniform(0, 6.28))
        C.coll("06_Village").objects.link(e); out.append((e, (x, y, float(L.h_at(x, y)) + 0.43)))
    for m in bpy.data.materials:
        if m.name.startswith(("street_lamp_01_glass", "street_lamp_01_bulb")):
            nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is None: continue
            g = G(nt); b.inputs["Emission Color"].default_value = (*hx("#FFB25A"), 1)
            g.l(g.add(g.mul(g.vat("night"), 25.0 if "bulb" in m.name else 6.0), 0.0), b.inputs["Emission Strength"])
    return out


def prune_unused_assets():
    """Remove appended AST_ collections nothing instances (saves RAM; they never reach VRAM anyway)."""
    used = set()
    def mark(c):
        if c is None or c.name in used: return
        used.add(c.name)
        for ch in c.children: mark(ch)
        for o in c.objects:
            if o.instance_type == "COLLECTION": mark(o.instance_collection)
    for o in bpy.context.scene.objects:
        if o.instance_type == "COLLECTION": mark(o.instance_collection)
        for md in o.modifiers:
            if md.type == "NODES" and md.node_group:
                for n in md.node_group.nodes:
                    if n.bl_idname == "GeometryNodeCollectionInfo": mark(n.inputs["Collection"].default_value)
    gone = 0
    for c in list(bpy.data.collections):
        if c.name.startswith("AST_") and c.name not in used:
            for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c); gone += 1
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    print(f"PRUNE removed {gone} unused asset collections; kept {sum(1 for c in bpy.data.collections if c.name.startswith('AST_'))}")
