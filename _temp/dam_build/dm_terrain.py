"""Terrain + cutaway face meshes from dm_layout's heightfield (bpy.data only, numpy-vectorised).
Per-vertex masks are baked as FLOAT_COLOR point attributes so the shaders stay cheap and art-directable:
  mA = (rock, gravel, soil, path)   mB = (wet, meadow_var, strata, snow)
Cut face (Y = 0) attributes: cA = (depth below surface, subsoil depth, alluvium, root zone)."""
import bpy, math
import numpy as np
import dm_layout as L
import dm_common as C


def _grid_mesh(name, V, nx, ny, cname, attrs=None):
    """V: (ny*nx, 3) vertices in row-major (j, i). Builds quads."""
    me = bpy.data.meshes.get(name)
    if me: bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    i = np.arange(nx - 1); j = np.arange(ny - 1)
    I, J = np.meshgrid(i, j)
    a = (J * nx + I).ravel()
    quads = np.stack([a, a + 1, a + 1 + nx, a + nx], 1).astype(np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(quads.size); me.loops.foreach_set("vertex_index", quads.ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(quads), 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate(clean_customdata=False)
    me.polygons.foreach_set("use_smooth", np.ones(len(quads), dtype=bool))
    for an, arr in (attrs or {}).items():
        ca = me.color_attributes.new(an, "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", arr.astype(np.float32).ravel())
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, me); C.coll(cname).objects.link(ob)
    return ob


def masks(X, Y, Z, chute=True):
    """Material masks from geometry: slope, height, river proximity, paths."""
    gy, gx = np.gradient(Z, axis=(0, 1))
    dx = np.gradient(X, axis=1); dyy = np.gradient(Y, axis=0)
    sx, sy = gx / np.maximum(dx, 1e-6), gy / np.maximum(dyy, 1e-6)
    slope = np.sqrt(sx * sx + sy * sy)                          # tan(angle)
    n1 = L.fbm(X * 0.6, Y * 0.6, 4, seed=21); n2 = L.fbm(X * 2.1, Y * 2.1, 3, seed=22)
    c = L.yc(X); w = L.half_w(X); dyc = np.abs(Y - c) / w
    # rock: steep slopes + strata benches + high peaks; broken edges with noise
    rock = L.smooth(0.95, 1.45, slope + 0.30 * n1 + 0.12 * n2)      # alpine meadow up to ~45 deg; granite only on true steeps
    rock = np.maximum(rock, L.smooth(8.0, 11.0, Z + 1.5 * n1) * 0.9)
    # river gravel: bed + banks up to ~0.35 above river level
    lvl = L.river_level(X)
    grav = (1 - L.smooth(1.05, 1.55, dyc + 0.25 * n2)) * (1 - L.smooth(lvl + 0.15, lvl + 0.55, Z + 0.1 * n2))
    # spillway approach + chute + powerhouse terrace: gravel/stone floor
    sd, _ = L._seg_dist(X, Y, [(L.SPILL_X0 - 1.2, 6.8), (L.SPILL_X1, 6.8)])
    cd, _ = L._seg_dist(X, Y, L.chute_path())
    grav = np.maximum(grav, (1 - L.smooth(0.7, 1.3, sd)) * (X > L.SPILL_X0 - 2.0))
    if chute: grav = np.maximum(grav, 1 - L.smooth(0.62, 0.9, cd))       # chute: gravel only right at the masonry
    # soil patches (erosion scars, under trees), wet dark mud along the waterline
    soil = L.smooth(0.30, 0.52, L.fbm(X * 0.35 + 7, Y * 0.35, 4, seed=23) + 0.15 * n2) * (1 - rock) * (1 - grav)
    soil = np.maximum(soil * 0.55, 0.22 * L.smooth(0.7, 1.1, slope) * (1 - rock))   # only thin erosion scars
    # dirt footpaths: village lane loop, path to the footbridge, path along the river bank
    paths = [[(5.2, 1.9), (6.0, 2.3)], [(6.6, 5.3), (7.6, 6.1), (8.9, 6.6), (10.4, 7.4), (11.8, 8.6), (12.6, 10.4)],
             [(8.9, 6.6), (9.3, 8.4), (10.6, 9.9), (11.8, 8.6)], [(-12.0, 3.4), (-8.0, 3.7), (-4.5, 4.4), (-2.2, 5.2)]]
    path = np.zeros_like(Z)
    for p in paths:
        dd, _ = L._seg_dist(X, Y, p)
        path = np.maximum(path, 1 - L.smooth(0.10, 0.26, dd + 0.05 * n2))
    path *= (1 - rock)
    wet = 1 - L.smooth(lvl + 0.02, lvl + 0.22, Z + 0.04 * n2)
    meadow = 0.5 + 0.5 * L.fbm(X * 0.25, Y * 0.25, 3, seed=24)
    strata = (Z * 1.8 + 0.4 * n1) % 1.0
    snow = L.smooth(10.0, 13.0, Z + 1.5 * n1) * (1 - L.smooth(1.2, 1.9, slope))
    mA = np.stack([rock, grav, soil, path], -1)
    mB = np.stack([wet, meadow, strata, snow], -1)
    return np.clip(mA, 0, 1), np.clip(mB, 0, 1)


_mc = {}


def mask_grid():
    if "m" not in _mc:
        xs, ys, Z = L.field(); X, Y = np.meshgrid(xs, ys); mA, mB = masks(X, Y, Z); _mc["m"] = (xs, ys, mA, mB)
    return _mc["m"]


def mask_at(x, y):
    xs, ys, mA, mB = mask_grid()
    i = np.clip(np.searchsorted(xs, x), 0, len(xs) - 1); j = np.clip(np.searchsorted(ys, y), 0, len(ys) - 1)
    return mA[j, i], mB[j, i]


def build_terrain():
    xs, ys, Z = L.field()
    X, Y = np.meshgrid(xs, ys)
    _, _, mA, mB = mask_grid()
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    ob = _grid_mesh("Terrain_Valley", V, len(xs), len(ys), "01_Terrain",
                    {"mA": mA.reshape(-1, 4), "mB": mB.reshape(-1, 4)})
    print(f"TERRAIN verts {len(V)} faces {(len(xs)-1)*(len(ys)-1)}")
    return ob


def cut_top(x):
    xs, ys, Z = L.field()
    return np.interp(x, xs, Z[0])


def _cutface_mesh(name, xs, top, z_bot=None, y=0.0, cname="01_Terrain", strata_top=None):
    """Front section at Y=0: top follows the terrain edge, bottom at z_bot (BASE_Z). Geometric relief: hard bedrock
    ledges protrude, soft subsoil recedes, topsoil crumbles; all within ~2.5 cm of the plane."""
    z_bot = L.BASE_Z if z_bot is None else z_bot
    nz = int(round((top.max() - z_bot) / 0.04)) + 1
    # rows at fixed heights, clamped to each column's top: a lower column (the wheel-pit notch) simply ends lower,
    # it never skews its neighbours' rows (no shading seams running down the face)
    XX = np.repeat(xs[None, :], nz, 0)
    ZZ = np.minimum(z_bot + (top.max() - z_bot) * np.linspace(0.0, 1.0, nz)[:, None], top[None, :])
    st = top if strata_top is None else strata_top       # strata follow the natural ground, not a carved notch
    d_top = st[None, :] - ZZ
    n1 = L.fbm(XX * 0.9, ZZ * 0.9, 4, seed=31); n2 = L.fbm(XX * 3.0, ZZ * 3.0, 3, seed=32)
    t_soil = 0.30 + 0.07 * L.fbm(XX * 1.3, 0 * ZZ, 3, seed=33)
    sub_d = np.maximum(t_soil + 0.45, st[None, :] - (-1.15 + 0.35 * L.fbm(XX * 0.35, 0 * ZZ, 3, seed=34)))
    alluv = 1 - L.smooth(-0.05, 0.25, st[None, :] - L.zbank(XX) + 0.25)        # under the river: cobble alluvium
    sc = (ZZ + 0.045 * XX + 0.12 * n1) * 3.2
    bed_hard = L.smooth(0.55, 0.8, np.abs(np.sin(sc * math.pi)))
    is_rock = L.smooth(-0.05, 0.10, d_top - sub_d)
    is_sub = L.smooth(-0.04, 0.05, d_top - t_soil) * (1 - is_rock)
    relief = (is_rock * (0.012 * bed_hard + 0.006 * n2) + is_sub * (-0.004 + 0.007 * n2) + (1 - is_rock - is_sub) * 0.009 * n2)
    relief *= L.smooth(0.0, 0.06, d_top)                  # top edge stays exactly on the terrain rim
    YY = y - relief
    V = np.stack([XX, YY, ZZ], -1).reshape(-1, 3)
    root = (1 - L.smooth(t_soil * 0.6, t_soil + 0.22, d_top)) * (1 - alluv)
    cA = np.stack([d_top, sub_d + 0 * ZZ, alluv + 0 * ZZ, root], -1).reshape(-1, 4)
    ob = _grid_mesh(name, V, len(xs), nz, cname, {"cA": cA})
    me = ob.data
    if me.polygons[len(me.polygons) // 2].normal.y > 0:   # normals face -Y (towards camera)
        me.flip_normals()
    return ob, nz


def build_cutface():
    xs, ys, Z = L.field()
    stt = Z[0].copy(); pm = (xs > L.PIT_X0 - 0.10) & (xs < L.PIT_X1 + 0.10)
    stt[pm] = L.height(xs[pm], np.zeros(pm.sum()), pit=False)
    ob, nz = _cutface_mesh("Earth_Cutaway_Block", xs, Z[0].copy(), strata_top=stt)
    print(f"CUTFACE verts {len(ob.data.vertices)} rows {nz}")
    return ob


def pit_lid(cname="01_Terrain"):
    """B1-B6 continuity: seamless meadow + strata plug over the carved wheel pit (same terrain formula without the pit
    cut, same mask/strata maths), split in two halves at the wheel axis so B7 can part them."""
    xs, ys, Z = L.field()
    sx = xs[(xs > L.PIT_X0 - 0.10) & (xs < L.PIT_X1 + 0.10)]; sy = ys[ys < L.PIT_Y1 + 0.10]
    xm = L.WHEEL_C[0]; obs = []
    for tag, sel in (("L", sx <= xm + 1e-6), ("R", sx >= xm - 0.045)):
        xx = sx[sel]; X, Y = np.meshgrid(xx, sy); Zl = L.height(X, Y, pit=False) + 0.003
        mA, mB = masks(X, Y, Zl)
        V = np.stack([X, Y, Zl], -1).reshape(-1, 3)
        top = _grid_mesh(f"HERO_PitLid{tag}", V, len(xx), len(sy), cname, {"mA": mA.reshape(-1, 4), "mB": mB.reshape(-1, 4)})
        face, _ = _cutface_mesh(f"HERO_PitLidFace{tag}", xx, Zl[0], z_bot=L.PIT_Z - 0.10, y=-0.002, cname=cname)
        obs += [top, face]
    return obs


def chute_lid(cname="01_Terrain"):
    """B1-B3 continuity: the untouched hillside over the chute trench (natural ground, or the berm where the chute
    build raised it - whichever is higher), natural masks; dips under the real terrain outside the chute band."""
    xs, ys, Z = L.field()
    sx = (xs > L.SPILL_X0 - 3.0) & (xs < 6.4); sy = (ys > 3.3) & (ys < 9.6)
    xx, yy = xs[sx], ys[sy]; X, Y = np.meshgrid(xx, yy); Za = Z[np.ix_(sy, sx)]
    Zn = L.height(X, Y, chute=False)
    cd, cp = L._seg_dist(X, Y, L.chute_path()); band = cd < L.chute_hw(cp) + 0.16 + 2.0
    sd, _ = L._seg_dist(X, Y, [(L.SPILL_X0 - 1.2, (L.SPILL_Y0 + L.SPILL_Y1) / 2), (L.SPILL_X1, (L.SPILL_Y0 + L.SPILL_Y1) / 2)])
    band |= (sd < 2.0) & (X > L.SPILL_X0 - 2.9)
    Zl = np.where(band, np.maximum(Zn, Za) + 0.004, Za - 0.05)
    mA, mB = masks(X, Y, np.where(band, Zl, Za), chute=False)
    V = np.stack([X, Y, Zl], -1).reshape(-1, 3)
    return _grid_mesh("HERO_ChuteLid", V, len(xx), len(yy), cname, {"mA": mA.reshape(-1, 4), "mB": mB.reshape(-1, 4)})


def build():
    t = build_terrain(); f = build_cutface()
    return t, f
