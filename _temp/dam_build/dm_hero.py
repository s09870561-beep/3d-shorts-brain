"""Hero engineering assemblies (procedural cutaway hardware; organic boulders/trees come from Poly Haven in dm_dress).
Everything is world-space at identity transforms except rotating parts (Pelton wheel), whose origin is the axle."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import numpy as np
import dm_common as C, dm_layout as L, dm_geo as GE

HERO = "03_Build"; PROPS = "04_Props"; FX = "07_FX_Overlays"


def H(x, y): return float(L.h_at(x, y))


# ====================================================================== GRAVITY DAM
def gravity_dam(M):
    toe_z = -0.25; base = -1.45; c = L.CREST
    sec = [(0.0, base), (L.DAM_TOE_X + 0.18, base), (L.DAM_TOE_X + 0.18, toe_z), (L.DAM_TOE_X, toe_z),
           (L.DAM_CREST_W, c - 0.35), (L.DAM_CREST_W, c), (0.0, c)]
    bm = bmesh.new()
    y0, y1 = -0.003, L.DAM_Y1
    A = [bm.verts.new((x, y0, z)) for x, z in sec]; B = [bm.verts.new((x, y1, z)) for x, z in sec]
    bm.faces.new(A[::-1]); bm.faces.new(B)
    n = len(sec)
    for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.018, segments=2, profile=0.5, affect="EDGES")
    # subdivide long faces so EEVEE shadows / AO have vertices to work with
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.6], cuts=6, use_grid_fill=True)
    dam = GE.to_obj("HERO_GravityDam", bm, HERO, [M["concrete"]], smooth_angle=30)
    # crest: parapets, walkway kerb, lamp posts, handrail
    bm = bmesh.new()
    for xp in (0.025, L.DAM_CREST_W - 0.025):
        GE.box(bm, (xp, (y0 + y1) / 2 + 0.0, c + 0.06), (0.05, y1 - y0 - 0.02, 0.12), bevel=0.008, mat=0)
    for k in range(9):                     # expansion-joint grooves read as dark notches on the parapet tops
        yy = 0.35 + k * 0.72
        GE.box(bm, (L.DAM_CREST_W / 2, yy, c + 0.004), (L.DAM_CREST_W - 0.1, 0.012, 0.008), mat=0)
    GE.to_obj("HERO_DamCrest", bm, HERO, [M["concrete"]], smooth_angle=35)
    bm = bmesh.new()
    lamps = []
    for k in range(4):
        yy = 0.6 + k * 1.75; xp = L.DAM_CREST_W - 0.025
        GE.cyl(bm, (xp, yy, c + 0.12), (xp, yy, c + 0.42), 0.012, seg=12, mat=0)
        GE.box(bm, (xp, yy, c + 0.45), (0.05, 0.05, 0.06), bevel=0.006, mat=1)
        GE.cyl(bm, (xp, yy, c + 0.48), (xp, yy, c + 0.50), 0.034, 0.0, seg=12, mat=0) if False else None
        lamps.append((xp, yy, c + 0.45))
    GE.to_obj("HERO_DamLamps", bm, HERO, [M["iron"], M["lamp"]], smooth_angle=40)
    return dam, lamps


# ====================================================================== THIN WALL (pre-fractured for Beat 5)
def thin_wall(M, crack=0.0):
    rnd = random.Random(7)
    y0, y1 = -0.003, L.DAM_Y1; z0, z1 = -1.25, L.CREST
    seeds = []
    for k in range(70):                                   # denser near the base / centre where it fails
        u = rnd.uniform(y0, y1 * 0.75) if k < 45 else rnd.uniform(y0, y1)
        v = z0 + (z1 - z0) * (rnd.random() ** (1.8 if k < 45 else 1.0))
        seeds.append((u, v))
    cells = GE.voronoi_cells((y0, y1, z0, z1), seeds)
    bm = bmesh.new()
    for i, poly in enumerate(cells):
        cu = sum(p[0] for p in poly) / len(poly); cv = sum(p[1] for p in poly) / len(poly)
        push = crack * max(0.0, 1.2 - cv) * math.exp(-((cu - 1.4) / 1.6) ** 2)   # base-centre cells bow downstream
        shrink = 0.0025
        poly2 = [(cu + (u - cu) * (1 - shrink / 0.3), cv + (v - cv) * (1 - shrink / 0.3)) for u, v in poly]
        GE.prism(bm, poly2, lambda u, v, t: Vector((t + push, u, v)), -0.09, L.WALL_X1, mat=0)   # g4fix: 0.7 m thick
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    ob = GE.to_obj("HERO_ThinWall", bm, HERO, [M["concrete_thin"]], smooth_angle=20)
    bv = ob.modifiers.new("Bevel", "BEVEL"); bv.width = 0.018; bv.segments = 2; bv.limit_method = "ANGLE"; bv.harden_normals = False
    # dark mortar-less backing so the crack lines read as deep fissures, not light leaks
    bm = bmesh.new(); GE.box(bm, ((L.WALL_X1 - 0.09) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - 0.04), (L.WALL_X1 + 0.09 - 0.10, y1 - y0 - 0.06, z1 - z0 - 0.10), mat=0)   # inset: no dark cap
    GE.to_obj("HERO_ThinWallCore", bm, HERO, [M["crackglow"]])
    return ob


# ====================================================================== SPILLWAY (approach, weir, stepped chute)
def spillway(M):
    lay_bm = bmesh.new(); lay = GE.face_attr(lay_bm)
    rnd = random.Random(11)
    zf = L.SPILL_CREST - 0.06
    ym = (L.SPILL_Y0 + L.SPILL_Y1) / 2
    # flagstone floor along the approach channel
    x = L.SPILL_X0 - 0.4
    while x < L.SPILL_X1:
        l = rnd.uniform(0.18, 0.32); y = L.SPILL_Y0 + 0.02
        while y < L.SPILL_Y1 - 0.02:
            w = min(rnd.uniform(0.16, 0.28), L.SPILL_Y1 - 0.02 - y)
            GE.box(lay_bm, (x + l / 2, y + w / 2, zf - 0.015 + rnd.uniform(-0.004, 0.004)), (l - 0.01, w - 0.01, 0.05),
                   rot=Matrix.Rotation(rnd.uniform(-0.03, 0.03), 3, "Z"), bevel=0.01, mat=0, sid=rnd.random(), lay=lay)
            y += w
        x += l
    # hill-side retaining wall (battered), weir sill at the dam line
    GE.stone_wall(lay_bm, [(L.SPILL_X0 - 0.6, L.SPILL_Y1 + 0.06), (L.SPILL_X1 + 0.05, L.SPILL_Y1 + 0.06)], lambda x_, y_: zf - 0.02,
                  0.85, 0.16, seed=3, mat=0, lay=lay, batter=0.18, side=-1.0)
    GE.stone_wall(lay_bm, [(-0.02, L.SPILL_Y0), (-0.02, L.SPILL_Y1)], lambda x_, y_: zf - 0.02, L.SPILL_CREST - zf + 0.02, 0.2,
                  course=(0.04, 0.05), seed=5, mat=0, lay=lay)
    ob = GE.to_obj("HERO_Spillway", lay_bm, HERO, [M["ashlar"], M["ashlar_wet"]], smooth_angle=40)
    bm = bmesh.new()      # mortar bed behind the coursed hill-side wall so no sky shows between stones
    GE.box(bm, ((L.SPILL_X0 + L.SPILL_X1) / 2 - 0.3, L.SPILL_Y1 + 0.16, zf + 0.38), (L.SPILL_X1 - L.SPILL_X0 + 0.6, 0.1, 0.84), mat=0)
    GE.to_obj("HERO_SpillwayMortar", bm, HERO, [M["mortar"]])
    chute(M)
    return ob


CH_T, CH_WALL, CH_DEEP = 0.16, 0.30, 0.9     # chute wall thickness, wall height over the floor, buried depth


def chute_frame():
    """(points, arclength, param, floor z, inner half-width) sampled along the smoothed chute path."""
    P = L.chute_path(); S = [0.0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    cps = [s_ / S[-1] for s_ in S]
    return P, S, cps, [float(L.chute_floor(c)) for c in cps], [float(L.chute_hw(c)) for c in cps]


def chute(M):
    """ONE continuous sloped masonry trough set into the abutment slope (no stepped blocks): lofted U-section
    (outer walls buried CH_DEEP into the ground), beveled coping stones following the slope, baffle blocks at the toe."""
    P, S, cps, zf, hws = chute_frame(); n = len(P); rnd = random.Random(29)
    def dirs(i):
        a = Vector((*P[max(i - 1, 0)], 0)); b = Vector((*P[min(i + 1, n - 1)], 0)); d = (b - a).normalized()
        return d, Vector((-d.y, d.x, 0))
    tb = bmesh.new(); tl = GE.face_attr(tb); rings = []
    for i in range(n):
        d, nr = dirs(i); hw = hws[i]; W = hw + CH_T; p = Vector((*P[i], zf[i]))
        prof = [(-W, -CH_DEEP), (-W, CH_WALL), (-hw, CH_WALL), (-hw, 0.0), (hw, 0.0), (hw, CH_WALL), (W, CH_WALL), (W, -CH_DEEP)]
        rings.append([tb.verts.new(p + nr * o + Vector((0, 0, h))) for o, h in prof])
    mats = [0, 0, 1, 1, 1, 0, 0, 0]          # outer, top, inner(wet), floor(wet), inner(wet), top, outer, bottom
    for i in range(n - 1):
        for k in range(8):
            k2 = (k + 1) % 8
            f = tb.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            f.material_index = mats[k]; f[tl] = rnd.random()
    for R_ in (rings[0], rings[-1]):
        f = tb.faces.new(R_); f.material_index = 0; f[tl] = 0.5
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces)
    GE.to_obj("HERO_SpillwayChute", tb, HERO, [M["fieldstone"], M["ashlar_wet"]], smooth_angle=30)
    # coping stones (beveled, pitched with the slope) + toe baffle blocks
    cb = bmesh.new(); cl = GE.face_attr(cb)
    Sa = np.array(S); Za = np.array(zf); Ha = np.array(hws); Px = np.array([p[0] for p in P]); Py = np.array([p[1] for p in P])
    def at(s_):
        x, y = float(np.interp(s_, Sa, Px)), float(np.interp(s_, Sa, Py))
        x2, y2 = float(np.interp(min(s_ + 0.05, Sa[-1]), Sa, Px)), float(np.interp(min(s_ + 0.05, Sa[-1]), Sa, Py))
        x1, y1 = float(np.interp(max(s_ - 0.05, 0), Sa, Px)), float(np.interp(max(s_ - 0.05, 0), Sa, Py))
        d = Vector((x2 - x1, y2 - y1, 0)).normalized()
        return Vector((x, y, float(np.interp(s_, Sa, Za)))), d, Vector((-d.y, d.x, 0)), float(np.interp(s_, Sa, Ha))
    for side in (-1, 1):
        s_ = 0.0
        while s_ < S[-1] - 0.02:
            l = min(rnd.uniform(0.22, 0.34), S[-1] - s_)
            p0, _, _, _ = at(s_); p1, _, _, _ = at(s_ + l); pm, d, nr, hw = at(s_ + l / 2)
            pitch = math.atan2(p0.z - p1.z, l)
            R = Matrix.Rotation(math.atan2(d.y, d.x), 3, "Z") @ Matrix.Rotation(pitch, 3, "Y")
            c = pm + nr * side * (hw + CH_T / 2) + Vector((0, 0, CH_WALL + 0.032))
            GE.box(cb, c, (l / math.cos(pitch) - 0.008, CH_T + 0.035, 0.065), R @ Matrix.Rotation(rnd.uniform(-0.015, 0.015), 3, "X"),
                   bevel=0.012, mat=0, sid=rnd.random(), lay=cl)
            s_ += l
    for k, fr in enumerate((0.84, 0.885, 0.93)):           # staggered baffle rows break the jet before the river
        s_ = fr * S[-1]; pm, d, nr, hw = at(s_)
        pitch = math.atan2(float(np.interp(s_ - 0.05, Sa, Za)) - float(np.interp(s_ + 0.05, Sa, Za)), 0.1)
        R = Matrix.Rotation(math.atan2(d.y, d.x), 3, "Z") @ Matrix.Rotation(pitch, 3, "Y")
        for off in ((-0.22, 0.0, 0.22) if k % 2 == 0 else (-0.11, 0.11)):
            GE.box(cb, pm + nr * off + Vector((0, 0, 0.045)), (0.10, 0.11, 0.09), R, bevel=0.012, mat=1, sid=rnd.random(), lay=cl)
    GE.to_obj("HERO_SpillwayCoping", cb, HERO, [M["fieldstone"], M["ashlar_wet"]], smooth_angle=40)


# ====================================================================== POWERHOUSE (plinth with open wheel pit, pedestals)
def powerhouse(M):
    bm = bmesh.new(); z = L.PH_Z; zb = -1.05
    px0, px1, py1 = 3.40, 4.50, 1.30                    # wheel pit footprint (open to the cut face)
    for (x0, x1, y0, y1) in ((L.PH_X0, px0, -0.003, L.PH_Y1), (px1, L.PH_X1, -0.003, L.PH_Y1), (px0, px1, py1, L.PH_Y1)):
        GE.box(bm, ((x0 + x1) / 2, (y0 + y1) / 2, (z + zb) / 2), (x1 - x0, y1 - y0, z - zb), bevel=0.015, mat=0)
    GE.box(bm, ((px0 + px1) / 2, py1 / 2, (-0.42 + zb) / 2), (px1 - px0, py1 + 0.003, -0.42 - zb), mat=0)     # pit floor
    # tailrace culvert through the right block (cut opening) is implied by the water strip in dm_water
    # generator plinth + bearing pedestals
    gx, gy, gz = L.GEN_C
    GE.box(bm, (gx, gy + 0.02, z + 0.17), (0.92, 0.86, 0.34), bevel=0.02, mat=0)
    for yy in (1.30, 1.62):
        GE.box(bm, (gx, yy, z + 0.28), (0.34, 0.16, 0.56), bevel=0.015, mat=0)
    # nozzle saddle under the gate
    GE.box(bm, (2.98, L.PEN_Y, z + 0.06), (0.36, 0.40, 0.12), bevel=0.012, mat=0)
    GE.box(bm, (3.25, L.PEN_Y, z + 0.08), (0.18, 0.26, 0.16), bevel=0.012, mat=0)
    ob = GE.to_obj("HERO_Powerhouse", bm, HERO, [M["concrete"]], smooth_angle=35)
    return ob


# ====================================================================== PENSTOCK + SLUICE GATE + NOZZLE
def penstock(M):
    y, z, r = L.PEN_Y, L.PEN_Z, L.PEN_R
    bm = bmesh.new()   # mats: 0 steel painted, 1 cast iron, 2 brushed steel, 3 brass, 4 concrete
    x_face = float(L.dam_section_x(z))
    # visible penstock run downstream of the dam face (+ a stub at the upstream intake)
    GE.cyl(bm, (x_face - 0.25, y, z), (2.86, y, z), r, seg=48, mat=0, cap=False)
    for xf in (x_face + 0.05, 2.62):
        GE.flange(bm, (xf, y, z), (1, 0, 0), r, r + 0.05, 0.035, nbolt=14, mat=0, bmat=1)
    GE.rivet_ring(bm, (x_face + 0.30, y, z), (1, 0, 0), r + 0.002, 26, mat=0)
    for k in range(10):                                   # longitudinal riveted seam on top
        GE.rivet_ring(bm, (x_face + 0.08 + k * 0.05, y, z), (1, 0, 0), r + 0.002, 1, mat=0) if False else None
    # upstream intake: bellmouth + trash rack on the upstream dam face
    GE.cyl(bm, (-0.02, y, z), (-0.16, y, z), r * 1.35, r * 1.9, seg=48, mat=1, cap=False)
    GE.box(bm, (-0.19, y, z), (0.03, 0.62, 0.62), bevel=0.006, mat=1)
    for k in range(9):
        GE.box(bm, (-0.215, y - 0.28 + k * 0.07, z), (0.02, 0.012, 0.6), mat=1)
    # reinforced concrete portal where the pipe leaves the dam toe
    GE.box(bm, (x_face + 0.02, y, z + 0.02), (0.30, 0.60, 0.62), bevel=0.02, mat=4)
    # sluice gate valve: body + bonnet + twin guide columns + crosshead gearbox + stem + handwheel
    gx = 2.97
    GE.flange(bm, (gx - 0.10, y, z), (1, 0, 0), r, r + 0.055, 0.04, nbolt=14, mat=1, bmat=2)
    GE.flange(bm, (gx + 0.10, y, z), (1, 0, 0), r, r + 0.055, 0.04, nbolt=14, mat=1, bmat=2)
    GE.box(bm, (gx, y, z + 0.02), (0.17, 0.34, 0.36), bevel=0.02, mat=1)
    GE.box(bm, (gx, y, z + 0.32), (0.14, 0.40, 0.24), bevel=0.02, mat=1)
    for yy in (y - 0.17, y + 0.17):
        GE.box(bm, (gx, yy, z + 0.78), (0.07, 0.05, 0.72), bevel=0.008, mat=0)
        for zz in (0.5, 0.75, 1.0):
            GE.hexbolt(bm, (gx + 0.035, yy, z + zz), (1, 0, 0), 0.009, 0.006, mat=2)
    GE.box(bm, (gx, y, z + 1.18), (0.12, 0.48, 0.09), bevel=0.012, mat=0)
    GE.box(bm, (gx, y, z + 1.26), (0.16, 0.18, 0.10), bevel=0.015, mat=1)          # gearbox
    GE.cyl(bm, (gx, y, z + 0.44), (gx, y, z + 1.46), 0.016, seg=16, mat=2)        # threaded stem
    for k in range(26):
        GE.torus(bm, (gx, y, z + 1.30 + k * 0.006), (0, 0, 1), 0.017, 0.0025, seg=12, seg2=4, mat=2) if k < 0 else None
    # spur gear pair on the gearbox side (teeth)
    for (gc, gr, nt_) in (((gx + 0.085, y + 0.03, z + 1.27), 0.07, 22), ((gx + 0.085, y - 0.08, z + 1.31), 0.04, 13)):
        GE.cyl(bm, (gc[0] - 0.012, gc[1], gc[2]), (gc[0] + 0.012, gc[1], gc[2]), gr, seg=40, mat=3)
        for k in range(nt_):
            a = 2 * math.pi * k / nt_
            GE.box(bm, (gc[0], gc[1] + math.cos(a) * gr, gc[2] + math.sin(a) * gr), (0.022, 0.016, 0.016),
                   rot=Matrix.Rotation(a, 3, "X"), bevel=0.003, mat=3)
    # handwheel: brass rim + 6 spokes + hub, horizontal on top
    hc = Vector((gx, y, z + 1.50))
    GE.torus(bm, hc, (0, 0, 1), 0.17, 0.014, seg=64, seg2=12, mat=3)
    GE.cyl(bm, hc - Vector((0, 0, 0.025)), hc + Vector((0, 0, 0.03)), 0.035, seg=24, mat=3)
    for k in range(6):
        a = 2 * math.pi * k / 6
        GE.cyl(bm, hc, hc + Vector((math.cos(a) * 0.165, math.sin(a) * 0.165, 0)), 0.008, seg=10, mat=3)
    GE.cyl(bm, hc + Vector((0.12, 0, 0)), hc + Vector((0.12, 0, 0.07)), 0.011, seg=12, mat=2)   # spinner knob
    # downstream pipe + nozzle (tapered, with spear rod boss)
    GE.cyl(bm, (gx + 0.12, y, z), (3.17, y, z), r, seg=48, mat=0, cap=False)
    GE.flange(bm, (3.17, y, z), (1, 0, 0), r, r + 0.045, 0.035, nbolt=12, mat=0, bmat=1)
    GE.cyl(bm, (3.17, y, z), (3.40, y, z), r * 0.95, 0.052, seg=48, mat=2, cap=False)
    GE.cyl(bm, (3.40, y, z), (3.43, y, z), 0.052, 0.045, seg=32, mat=2)
    ob = GE.to_obj("HERO_Penstock", bm, HERO, [M["steel"], M["iron"], M["bsteel"], M["brass"], M["concrete"]], smooth_angle=35)
    return ob


# ====================================================================== PELTON WHEEL (origin on the axle)
def bucket_bm(bm, mat, rx=0.115, ra=0.062, rt=0.066, th=0.007):
    """Twin-cupped Pelton bucket in local frame: X radial (outward), Y axial, Z tangential; cups open towards -Z."""
    tmp = bmesh.new(); nu, nv = 28, 10
    for side in (-1, 1):
        cy = side * ra * 0.9
        rings = []
        for layer, s in ((0, 1.0), (1, 1.0 - th / rt)):
            grid = []
            for j in range(nv + 1):
                th_ = (math.pi / 2) * j / nv
                row = []
                for i in range(nu):
                    ph = 2 * math.pi * i / nu
                    x = rx * s * math.sin(th_) * math.cos(ph)
                    yy = ra * s * math.sin(th_) * math.sin(ph)
                    zz = rt * s * math.cos(th_)                    # bottom of the cup at +Z (back), rim at z=0
                    x *= 1.0 - 0.18 * max(0.0, math.cos(ph)) * (1 - math.sin(th_))
                    row.append(tmp.verts.new((x + 0.02, cy + yy, zz)))
                grid.append(row)
            rings.append(grid)
        for layer in (0, 1):
            G_ = rings[layer]
            for j in range(nv):
                for i in range(nu):
                    i2 = (i + 1) % nu
                    f = (G_[j][i], G_[j][i2], G_[j + 1][i2], G_[j + 1][i])
                    tmp.faces.new(f if layer == 0 else f[::-1])
        for i in range(nu):                                        # rim lip
            i2 = (i + 1) % nu
            tmp.faces.new((rings[0][nv][i], rings[1][nv][i], rings[1][nv][i2], rings[0][nv][i2]))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    GE._merge(bm, tmp, mat)
    # splitter ridge + root lug back to the disc
    GE.box(bm, (0.0, 0.0, rt * 0.55), (rx * 1.75, 0.012, rt * 1.0), bevel=0.004, mat=mat)
    GE.box(bm, (-rx * 0.95, 0.0, rt * 0.75), (0.07, 0.06, 0.05), bevel=0.008, mat=mat)


def pelton(M, nb=18):
    cx, cy, cz = L.WHEEL_C; Rp = L.WHEEL_RP
    bm = bmesh.new()   # local coords: wheel plane = XZ, axle = Y
    # disc + hub boss + bolts
    GE.cyl(bm, (0, -0.03, 0), (0, 0.03, 0), Rp - 0.09, seg=96, mat=0, bevel=0.006)
    GE.cyl(bm, (0, -0.09, 0), (0, 0.10, 0), 0.10, seg=48, mat=0, bevel=0.008)
    GE.bolt_ring(bm, (0, -0.09, 0), (0, -1, 0), 0.07, 8, s=0.012, h=0.008, mat=1)
    GE.bolt_ring(bm, (0, -0.03, 0), (0, -1, 0), Rp - 0.14, nb, s=0.011, h=0.007, mat=1)
    GE.torus(bm, (0, -0.032, 0), (0, 1, 0), 0.26, 0.006, seg=64, seg2=6, mat=0)
    for k in range(nb):
        a = 2 * math.pi * k / nb
        r_dir = Vector((math.cos(a), 0, math.sin(a))); t_dir = Vector((-math.sin(a), 0, math.cos(a)))
        # local bucket frame: X radial, Y axial (world Y), Z = -tangential (back of cup trails the motion)
        Rm = Matrix((r_dir, Vector((0, 1, 0)), -t_dir)).transposed()
        tmp = bmesh.new(); bucket_bm(tmp, 2)
        bmesh.ops.transform(tmp, matrix=Matrix.Translation(r_dir * (Rp - 0.02)) @ Rm.to_4x4(), verts=tmp.verts)
        GE._merge(bm, tmp, 2)
        for s_ in (-1, 1):
            GE.hexbolt(bm, r_dir * (Rp - 0.13) + Vector((0, s_ * 0.045, 0)), (0, s_, 0), 0.01, 0.006, mat=1)
    me_name = "HERO_PeltonWheel"
    ob = GE.to_obj(me_name, bm, HERO, [M["bsteel"], M["iron"], M["bucket"]], smooth_angle=50)
    ob.location = (cx, cy, cz)
    # shaft, coupling, pillow-block bearings (static)
    bm = bmesh.new()
    GE.cyl(bm, (cx, cy + 0.05, cz), (cx, L.GEN_C[1] - 0.30, cz), 0.045, seg=32, mat=0)
    GE.cyl(bm, (cx, 1.76, cz), (cx, 1.80, cz), 0.10, seg=40, mat=1, bevel=0.005)
    GE.bolt_ring(bm, (cx, 1.80, cz), (0, 1, 0), 0.075, 6, s=0.01, h=0.007, mat=2)
    for yy in (1.30, 1.62):
        GE.box(bm, (cx, yy, L.PH_Z + 0.60), (0.30, 0.12, 0.06), bevel=0.01, mat=1)            # sole plate
        GE.cyl(bm, (cx, yy - 0.06, cz), (cx, yy + 0.06, cz), 0.085, seg=40, mat=1, bevel=0.01)  # housing
        GE.box(bm, (cx, yy, cz - 0.11), (0.20, 0.12, 0.13), bevel=0.012, mat=1)
        GE.cyl(bm, (cx, yy, cz + 0.085), (cx, yy, cz + 0.115), 0.012, seg=12, mat=3)          # grease cup
        for sx in (-0.12, 0.12):
            GE.hexbolt(bm, (cx + sx, yy, L.PH_Z + 0.63), (0, 0, 1), 0.012, 0.01, mat=2)
    GE.to_obj("HERO_ShaftBearings", bm, HERO, [M["grease"], M["iron"], M["bsteel"], M["brass"]], smooth_angle=40)
    return ob


# ====================================================================== GENERATOR (vented cast-iron stator, copper coils)
def generator(M):
    gx, gy, gz = L.GEN_C; r = 0.40; y0, y1 = gy - 0.33, gy + 0.33
    bm = bmesh.new()
    # ventilated housing: 14 longitudinal staves with gaps + 2 end rings + cooling fins
    n = 14
    for k in range(n):
        a0 = 2 * math.pi * k / n; a1 = a0 + 2 * math.pi / n * 0.62
        tmp = bmesh.new(); ring = []
        steps = 6
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            for rr in (r, r - 0.03):
                for yy in (y0 + 0.07, y1 - 0.07):
                    pass
        GE.prism(bm, [(math.cos(a0 + (a1 - a0) * s / steps) * rr, math.sin(a0 + (a1 - a0) * s / steps) * rr)
                      for rr, rng in ((r, range(steps + 1)), (r - 0.032, range(steps, -1, -1))) for s in rng],
                 lambda u, v, t: Vector((gx + u, t, gz + v)), y0 + 0.07, y1 - 0.07, mat=0)
        tmp.free()
    for yy in (y0 + 0.035, y1 - 0.035):
        GE.tube(bm, (gx, yy - 0.035, gz), (gx, yy + 0.035, gz), r + 0.02, r - 0.05, seg=72, mat=0)
    for k in range(4):
        yy = y0 + 0.16 + k * 0.115
        GE.tube(bm, (gx, yy - 0.006, gz), (gx, yy + 0.006, gz), r + 0.035, r - 0.004, seg=72, mat=0)
    # end bells (domes) with vent louvres
    for yy, sgn in ((y0, -1), (y1, 1)):
        tmp = bmesh.new(); bmesh.ops.create_uvsphere(tmp, u_segments=48, v_segments=16, radius=r - 0.02)
        for v in list(tmp.verts):
            if v.co.z < 0: v.co.z = 0
        bmesh.ops.scale(tmp, vec=(1, 1, 0.32), verts=tmp.verts)
        R = Matrix.Rotation(sgn * math.pi / 2 * -1, 4, "X")
        bmesh.ops.transform(tmp, matrix=Matrix.Translation((gx, yy, gz)) @ R, verts=tmp.verts)
        GE._merge(bm, tmp, 0)
        GE.bolt_ring(bm, (gx, yy, gz), (0, sgn, 0), r - 0.005, 16, s=0.011, h=0.008, mat=2)
    # feet + terminal box with insulators + brass nameplate
    for sx in (-0.26, 0.26):
        GE.box(bm, (gx + sx, gy, gz - r + 0.02), (0.14, 0.62, 0.12), bevel=0.012, mat=0)
        GE.box(bm, (gx + sx, gy, L.PH_Z + 0.355), (0.20, 0.68, 0.03), bevel=0.006, mat=0)
        for yy in (gy - 0.24, gy + 0.24):
            GE.hexbolt(bm, (gx + sx + 0.06 * (1 if sx > 0 else -1), yy, L.PH_Z + 0.37), (0, 0, 1), 0.012, 0.01, mat=2)
    GE.box(bm, (gx, gy, gz + r + 0.06), (0.22, 0.24, 0.14), bevel=0.015, mat=0)
    for k in range(3):
        GE.cyl(bm, (gx - 0.07 + k * 0.07, gy, gz + r + 0.13), (gx - 0.07 + k * 0.07, gy, gz + r + 0.21), 0.018, 0.012, seg=16, mat=4)
    GE.box(bm, (gx + r * 0.72, gy, gz + r * 0.55), (0.01, 0.16, 0.08), rot=Matrix.Rotation(-0.9, 3, "Y"), bevel=0.003, mat=3)
    GE.to_obj("HERO_Generator", bm, HERO, [M["iron"], M["copper"], M["bsteel"], M["brass"], M["insulator"]], smooth_angle=35)
    # copper windings: tightly stacked loops visible through the vents
    bm = bmesh.new()
    k = 0; yy = y0 + 0.09
    while yy < y1 - 0.09:
        GE.torus(bm, (gx, yy, gz), (0, 1, 0), r - 0.058, 0.0125, seg=64, seg2=8, mat=0); yy += 0.026; k += 1
    GE.cyl(bm, (gx, y0 + 0.08, gz), (gx, y1 - 0.08, gz), r - 0.075, seg=64, mat=1)
    GE.to_obj("HERO_GenCoils", bm, HERO, [M["copper"], M["iron"]], smooth_angle=60)
    return (gx, gy, gz + r + 0.21)


# ====================================================================== FOOTBRIDGE (timber, iron brackets) over the outflow
def footbridge(M, a=(7.55, 2.05), b=(8.05, 5.55)):
    rnd = random.Random(31)
    A, B = Vector((*a, 0)), Vector((*b, 0)); d = (B - A); Ln = d.length; d.normalize(); nrm = Vector((-d.y, d.x, 0))
    za, zb = H(*a) + 0.30, H(*b) + 0.30
    R = Matrix.Rotation(math.atan2(d.y, d.x), 3, "Z")
    bm = bmesh.new(); lay = GE.face_attr(bm)
    def deck_z(t): return za + (zb - za) * t + 0.10 * math.sin(math.pi * t)
    # stringers
    for s in (-0.13, 0.13):
        for k in range(12):
            t0, t1 = k / 12, (k + 1) / 12
            p0 = A + d * Ln * t0 + nrm * s; p1 = A + d * Ln * t1 + nrm * s
            c = (p0 + p1) / 2 + Vector((0, 0, deck_z((t0 + t1) / 2) - 0.055))
            GE.box(bm, c, (Ln / 12 + 0.005, 0.05, 0.07), R, bevel=0.006, mat=0, sid=rnd.random(), lay=lay)
    # planks
    nplank = int(Ln / 0.072)
    for k in range(nplank):
        t = (k + 0.5) / nplank
        c = A + d * Ln * t + Vector((0, 0, deck_z(t)))
        GE.box(bm, c + nrm * rnd.uniform(-0.01, 0.01), (0.062, 0.36 + rnd.uniform(-0.02, 0.02), 0.022),
               R @ Matrix.Rotation(rnd.uniform(-0.04, 0.04), 3, "Z"), bevel=0.004, mat=1, sid=rnd.random(), lay=lay)
    # posts, rails, trestle legs into the river, iron brackets + bolts
    posts = [0.0, 0.25, 0.5, 0.75, 1.0]
    for t in posts:
        for s in (-0.19, 0.19):
            p = A + d * Ln * t + nrm * s
            ztop = deck_z(t) + 0.32; zbot = min(deck_z(t) - 0.08, H(p.x, p.y) - 0.15) if t in (0.0, 1.0) else H(p.x, p.y) - 0.2
            GE.box(bm, (p.x, p.y, (ztop + zbot) / 2), (0.045, 0.045, ztop - zbot), R, bevel=0.006, mat=0, sid=rnd.random(), lay=lay)
            GE.box(bm, (p.x, p.y, deck_z(t) - 0.04), (0.06, 0.012, 0.09), R, bevel=0.002, mat=2)
            GE.hexbolt(bm, p + Vector((0, 0, deck_z(t) - 0.02)) + nrm * (-0.008 if s > 0 else 0.008), -nrm if s > 0 else nrm, 0.007, 0.005, mat=2)
        if 0 < t < 1:   # cross brace
            p = A + d * Ln * t
            zm = (deck_z(t) - 0.1 + H(p.x, p.y)) / 2
            GE.box(bm, (p.x, p.y, zm), (0.03, 0.42, 0.03), R @ Matrix.Rotation(0.55, 3, "X"), bevel=0.004, mat=0)
    for s in (-0.19, 0.19):
        for k in range(8):
            t0, t1 = k / 8, (k + 1) / 8
            p0 = A + d * Ln * t0 + nrm * s; p1 = A + d * Ln * t1 + nrm * s
            c = (p0 + p1) / 2 + Vector((0, 0, deck_z((t0 + t1) / 2) + 0.30))
            GE.box(bm, c, (Ln / 8 + 0.01, 0.04, 0.035), R, bevel=0.005, mat=0, sid=rnd.random(), lay=lay)
    ob = GE.to_obj("HERO_Footbridge", bm, PROPS, [M["timber"], M["planks"], M["iron"]], smooth_angle=40)
    return ob


# ====================================================================== POWER LINE (timber poles, glass insulators, catenaries)
POLES = [(5.35, 0.75), (6.75, 3.95), (8.55, 6.05), (10.25, 7.35), (11.85, 9.05)]


def powerline(M, gen_term):
    rnd = random.Random(41)
    bm = bmesh.new(); lay = GE.face_attr(bm); ins = []
    for i, (x, y) in enumerate(POLES):
        zg = H(x, y); top = zg + 1.55
        GE.cyl(bm, (x, y, zg - 0.3), (x, y, top), 0.034, 0.027, seg=16, mat=0)
        ang = math.atan2(*(np.subtract(POLES[min(i + 1, len(POLES) - 1)], POLES[max(i - 1, 0)])[::-1])) + math.pi / 2
        R = Matrix.Rotation(ang, 3, "Z")
        GE.box(bm, (x, y, top - 0.10), (0.42, 0.05, 0.05), R, bevel=0.006, mat=0, sid=rnd.random(), lay=lay)
        for s in (-0.17, 0.0, 0.17):
            p = Vector((x, y, top - 0.075)) + R @ Vector((s, 0, 0))
            if s == 0.0: p = Vector((x, y, top + 0.0))
            GE.cyl(bm, p, p + Vector((0, 0, 0.03)), 0.006, seg=8, mat=2)
            GE.cyl(bm, p + Vector((0, 0, 0.03)), p + Vector((0, 0, 0.075)), 0.019, 0.012, seg=16, mat=1)
            ins.append((i, s, p + Vector((0, 0, 0.07))))
        for s in (-0.12, 0.12):    # diagonal brace
            GE.box(bm, Vector((x, y, top - 0.2)) + R @ Vector((s * 0.6, 0, 0)), (0.02, 0.015, 0.2), R @ Matrix.Rotation(0.6 * (1 if s > 0 else -1), 3, "Y"), mat=2)
    GE.to_obj("PROP_PowerPoles", bm, PROPS, [M["timber"], M["insulator"], M["iron"]], smooth_angle=40)
    # catenaries between consecutive poles (3 conductors) + from generator terminal to pole 0
    k = 0
    gt = Vector(gen_term)
    for s in (-0.17, 0.0, 0.17):
        p0 = next(p for (i, ss, p) in ins if i == 0 and ss == s)
        pts = GE.catenary(gt + Vector((s * 0.4, 0, 0)), p0, 0.12, 24)
        GE.curve_obj(f"CABLE_{k:02d}", pts, 0.006, PROPS, M["cable"]); k += 1
        for i in range(len(POLES) - 1):
            a = next(p for (j, ss, p) in ins if j == i and ss == s); b = next(p for (j, ss, p) in ins if j == i + 1 and ss == s)
            pts = GE.catenary(a, b, 0.20 + 0.03 * (b - a).length, 40)
            GE.curve_obj(f"CABLE_{k:02d}", pts, 0.0055, PROPS, M["cable"]); k += 1
    return ins


# ====================================================================== HYDROSTATIC OVERLAY (inside the cutaway water)
def pressure_overlay(M, x_wall=-0.098, y=-0.045, top=L.RES_LVL, bot=None, n=8):
    """Bold readable pressure diagram in front of the water section: n horizontal cyan arrows, short/thin near the
    surface growing to a massive bottom arrow driving into the thin-wall base; translucent pressure triangle + outline;
    slim depth ruler (ticks every 0.5 m)."""
    bot = H(x_wall - 0.4, 0.0) + 0.14 if bot is None else bot
    span = top - bot
    L0, L1 = 0.14, 1.50                                   # tail length at surface / at the bottom
    arrows = []
    zs = np.linspace(top - 0.20, bot + 0.06, n)
    for k, z in enumerate(zs):
        bm = bmesh.new()
        f = (top - z) / span
        Lr = L0 + (L1 - L0) * f
        r = 0.026 + 0.054 * f                             # shaft radius 2.6 cm -> 8 cm
        hr, hl = r * 2.25, 0.07 + 1.9 * r                 # head radius / length
        tip = Vector((0, 0, 0)); tail = tip - Vector((Lr, 0, 0))            # local: tip at the object origin
        GE.cyl(bm, tail, tip - Vector((hl * 0.92, 0, 0)), r, seg=28, mat=0, bevel=r * 0.35)
        GE.cyl(bm, tip - Vector((hl, 0, 0)), tip, hr, 0.0, seg=36, mat=0)
        ob = GE.to_obj(f"OVL_Arrow_{k}", bm, FX, [M["arrow"]], smooth_angle=50); ob.visible_shadow = False
        ob.location = (x_wall, y, float(z)); arrows.append((float(z), float(Lr)))
    # pressure triangle: apex at the surface on the wall, base along the bed
    A = (x_wall, top); B = (x_wall, bot); Cc = (x_wall - L1 - 0.02, bot)
    bm = bmesh.new(); vs = [bm.verts.new((px, y + 0.012, pz)) for px, pz in (A, B, Cc)]; bm.faces.new(vs)
    tri = GE.to_obj("OVL_PressureTriangle", bm, FX, [M["tri"]]); tri.visible_shadow = False
    bm = bmesh.new()
    for (p0, p1) in ((A, B), (B, Cc), (Cc, A)):
        GE.cyl(bm, (p0[0], y + 0.01, p0[1]), (p1[0], y + 0.01, p1[1]), 0.007, seg=10, mat=0)
    xr = Cc[0] - 0.16                                     # depth ruler left of the triangle
    GE.cyl(bm, (xr, y, bot), (xr, y, top), 0.007, seg=10, mat=0)
    zz = top
    while zz > bot - 1e-6:
        GE.box(bm, (xr + 0.04, y, zz), (0.08, 0.01, 0.012), mat=0); zz -= 0.5
    t2 = GE.to_obj("OVL_DepthTicks", bm, FX, [M["tick"]], smooth_angle=60); t2.visible_shadow = False
    return ob, arrows


def build(M):
    out = {}
    out["dam"], out["dam_lamps"] = gravity_dam(M)
    out["thin"] = thin_wall(M, crack=0.0)
    out["spill"] = spillway(M)
    out["ph"] = powerhouse(M)
    out["pen"] = penstock(M)
    out["wheel"] = pelton(M)
    out["gen_term"] = generator(M)
    out["bridge"] = footbridge(M)
    out["insulators"] = powerline(M, out["gen_term"])
    out["ovl"], out["arrows"] = pressure_overlay(M)
    return out
