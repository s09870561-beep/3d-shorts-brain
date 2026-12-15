"""Cave set v2: fractured-limestone cliff mass (closed profile-swept solid, cut face at Y=0, skirt to Z=-11),
real frozen-soil band + smooth wind-drifted snow blanket, kidney chamber (deep living room left, shallow hearth
alcove centre-right), recessed back-wall hearth with a vertical flue revealed by a stepped cutaway slot, stone
arch ribs, mortared mouth wall + oak door + large mullioned window, honey-oak floor, woven rug, carved rock
bookshelf, procedural cast-iron kettle, flame cards, firewood in a stone alcove. bpy.data/bmesh only.
Units: metres. +Y = into the scene, Y=0 = cutaway plane."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise
import cv_common as C
from cv_common import coll, obj_from_bm, box_bm, superellipsoid

YB, XL, XR, ZB = 34.0, -22.0, 16.0, -11.0          # skirt dropped 5 m (never shows a bottom edge)
FLOOR = 0.0
CEIL_T = 3.048                                      # 10 ft of bedrock above the crown
CROWN = 2.95
ZTOP0 = CROWN + CEIL_T                              # ~6.0 true surface (top of soil) above the chamber
SOIL_T = 0.40                                       # frozen soil band 0.35-0.45 m
SNOW_T = 0.16
# kidney chamber = union of two rugged superellipsoids (same floor/crown => one continuous room)
LOBES = (((-0.85, 2.20, 1.20), (1.65, 2.60, 1.75)),   # A: deep living room (left)
         ((0.65, 0.55, 1.20), (1.30, 1.15, 1.75)))    # B: shallow hearth alcove (centre-right)
MOUTH_P0, MOUTH_P1 = Vector((-3.30, 0.0)), Vector((-2.00, 2.60))
HX, HY = 0.75, 1.55                                 # hearth centre x / face plane y (recessed into alcove back wall)
FLUE_XY, FLUE_R = Vector((HX, 1.95)), 0.27
NOTCH = (HX - 0.52, HX + 0.52, 3.42)                # stepped cutaway slot that reveals the flue: x0, x1, z0
SHELF_X, SHELF_W = -1.00, 1.10
NICHES = ((SHELF_X, 0.78, SHELF_W), (SHELF_X, 1.27, SHELF_W), (SHELF_X, 1.76, SHELF_W))   # carved bookshelf (3 bays)
NICHE_H = 0.41
FW_ALCOVE = (-0.52, 0.12, 1.02, 1.52)               # firewood alcove x0, x1, y0, y1 (left of the hearth)


# ------------------------------------------------------------------ analytic landscape
def _cr(p0, p1, p2, p3, t):
    return 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)

_CLIFF = [(-6, -4.6), (0.0, -3.30), (2.6, -2.00), (3.5, -2.95), (5.0, -3.55), (12.0, -3.90), (22.0, -3.2), (34.0, -2.0), (40, -1.4)]


def xc(y):
    P = _CLIFF
    for i in range(1, len(P) - 2):
        if P[i][0] <= y <= P[i + 1][0]:
            t = (y - P[i][0]) / (P[i + 1][0] - P[i][0])
            return _cr(P[i - 1][1], P[i][1], P[i + 1][1], P[i + 2][1], t)
    return P[1][1] if y < P[1][0] else P[-2][1]


def fbm(x, y, z=0.0, o=4):
    return noise.fractal(Vector((x, y, z)), 0.6, 2.1, o, noise_basis="PERLIN_ORIGINAL")


def ztop(y, x=None):
    """True ground surface (top of soil) of the plateau."""
    z = ZTOP0 + (0.0 if y < 9 else 0.19 * (y - 9) ** 1.08)
    if x is not None:
        z += 0.10 * fbm(x * 0.22, y * 0.22, 4.0) * min(1.0, max(0.0, (x - xc(y)) / 1.5))
    return z


def tz(x, y):
    """True ground surface (top of soil) of the terrain left of the cliff."""
    d = max(0.0, xc(y) - 0.35 - x)
    rise = 0.10 * max(0.0, y - 5.0) ** 1.15
    return -0.08 - 0.085 * d - 0.0035 * d * d + rise + 0.30 * fbm(x * 0.2, y * 0.2, 1.0) * min(1.0, d / 3.0)


def face_x(y, z):
    ledge = 0.09 * math.sin(z / 0.9 * 2 * math.pi + 1.5 * fbm(y * 0.3, z * 0.2, 7.0))
    return xc(y) + 0.04 * max(0.0, z) + 0.20 * fbm(y * 0.7, z * 0.6, 2.0) + ledge


def profile(y):
    """Rock profile (top of bedrock = surface - SOIL_T). segment: 0 terrain, 1 face, 2 top-round, 3 plateau."""
    pts = []
    xf = xc(y) - 0.35
    for i in range(56):
        t = i / 55; x = xf - (xf - XL) * (1 - t) ** 1.8
        pts.append((x, tz(x, y) - SOIL_T, 0))
    z0 = tz(xf, y) - SOIL_T + 0.12; z1 = ztop(y) - SOIL_T - 0.25
    for i in range(70):
        z = z0 + (z1 - z0) * i / 69
        x = face_x(y, z)
        if i == 0: x = min(x, xf + 0.25)
        pts.append((max(x, xf + 0.05), z, 1))
    xt = pts[-1][0]
    for i in range(1, 6):
        a = math.pi - (math.pi / 2) * i / 5
        pts.append((xt + 0.25 + 0.25 * math.cos(a), z1 + 0.25 * math.sin(a), 2))
    x0 = pts[-1][0]
    for i in range(1, 56):
        t = i / 55; x = x0 + (XR - x0) * t ** 1.7
        pts.append((x, ztop(y, x) - SOIL_T, 3))
    return pts


def y_rows(n=84):
    return [YB * (j / (n - 1)) ** 1.65 for j in range(n)]


# ------------------------------------------------------------------ rock mass, soil, snow
def build_rock(mat):
    Y = y_rows(); P = [profile(y) for y in Y]; S = len(P[0])
    bm = bmesh.new()
    V = [[bm.verts.new((p[0], y, p[1])) for p in row] for row, y in zip(P, Y)]
    BL = [bm.verts.new((XL, y, ZB)) for y in Y]; BR = [bm.verts.new((XR, y, ZB)) for y in Y]
    for j in range(len(Y) - 1):
        for i in range(S - 1):
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
        bm.faces.new((BL[j + 1], V[j + 1][0], V[j][0], BL[j]))
        bm.faces.new((BR[j], V[j][-1], V[j + 1][-1], BR[j + 1]))
        bm.faces.new((BL[j], BR[j], BR[j + 1], BL[j + 1]))
    bm.faces.new([BL[0]] + V[0] + [BR[0]][::-1])
    bm.faces.new(([BL[-1]] + V[-1] + [BR[-1]])[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = obj_from_bm("Earth_Cutaway_Block", bm, "01_Terrain", mat, smooth=True)
    return ob, P, Y


def _layer_solid(name, rows_top, rows_bot, mat, cname="01_Terrain"):
    bm = bmesh.new()
    T = [[bm.verts.new(p) for p in r] for r in rows_top]; B = [[bm.verts.new(p) for p in r] for r in rows_bot]
    n = len(T[0])
    for j in range(len(T) - 1):
        for i in range(n - 1):
            bm.faces.new((T[j][i], T[j][i + 1], T[j + 1][i + 1], T[j + 1][i]))
            bm.faces.new((B[j][i], B[j + 1][i], B[j + 1][i + 1], B[j][i + 1]))
        bm.faces.new((T[j][0], T[j + 1][0], B[j + 1][0], B[j][0]))
        bm.faces.new((T[j][-1], B[j][-1], B[j + 1][-1], T[j + 1][-1]))
    for j in (0, len(T) - 1):
        for i in range(n - 1):
            f = (T[j][i], B[j][i], B[j][i + 1], T[j][i + 1])
            bm.faces.new(f if j == 0 else f[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, cname, mat, smooth=True)


def build_soil_snow(mat_soil, mat_snow, P, Y):
    """Frozen soil band (0.4 m, organic wavy base) + wind-drifted snow blanket with a rounded cornice.
    Front rows are nudged a few mm in front of Y=0 so the layers never z-fight with the rock cut face."""
    out = []
    for segs, tag in (((0,), "Terrain"), ((3,), "Plateau")):
        st, sb, nt, nb = [], [], [], []
        for j, (row, y) in enumerate(zip(P, Y)):
            pts = [p for p in row if p[2] in segs]
            yy_s = y - (0.004 if j == 0 else 0.0); yy_n = y - (0.008 if j == 0 else 0.0)
            a, b, c, d = [], [], [], []
            for k, (x, z, _) in enumerate(pts):
                surf = z + SOIL_T
                base = z - 0.05 + 0.06 * fbm(x * 1.7, y * 1.7, 3.0)          # organic rocky transition
                a.append((x, yy_s, surf)); b.append((x, yy_s, base))
                drift = SNOW_T * (1.0 + 0.30 * fbm(x * 0.15, y * 0.15, 9.0))   # smooth, low-frequency drifts
                if tag == "Plateau" and k < 4:                                   # cornice: thicker, rounded overhang
                    lip = (0.20, 0.12, 0.05, 0.0)[k]; drift *= (1.35, 1.25, 1.1, 1.0)[k]
                    c.append((x - lip, yy_n, surf + drift - 0.06 * (lip / 0.2))); d.append((x - lip * 0.4, yy_n, surf - 0.08))
                else:
                    c.append((x, yy_n, surf + drift)); d.append((x, yy_n, surf - 0.08))
            st.append(a); sb.append(b); nt.append(c); nb.append(d)
        out.append(_layer_solid(f"SOIL_{tag}", st, sb, mat_soil))
        out.append(_layer_solid(f"SNOW_{tag}", nt, nb, mat_snow))
    return out


# ------------------------------------------------------------------ cutters
def _rotz(a): return Matrix.Rotation(a, 3, "Z")


def mouth_frame():
    d = (MOUTH_P1 - MOUTH_P0); L = d.length; d.normalize()
    return d, L, math.atan2(d.x, d.y)


def _mouth_center():
    d, L, ang = mouth_frame(); mid = (MOUTH_P0 + MOUTH_P1) / 2; nrm = Vector((d.y, -d.x, 0.0))
    return Vector((mid.x + 0.30 * nrm.x, mid.y + 0.30 * nrm.y - 0.15, 1.0)), (1.35, L / 2 + 0.30, 1.35), ang


def build_cutters(mat):
    cut = []
    def mk(name, bm):
        lay = bm.verts.layers.float.new("interior")
        for v in bm.verts: v[lay] = 1.0
        o = obj_from_bm(name, bm, "02_Cutters", mat); o.display_type = "WIRE"; o.hide_render = True
        cut.append(o); return o
    for k, (c, h) in enumerate(LOBES):            # floor_amp=0: perfectly flat shared floor, no seam/z-fight lines
        mk(f"CUT_Chamber_{'AB'[k]}", superellipsoid(c, h, n=34, p=4.0, floor=FLOOR, amp=0.13, freq=0.9, seed=1 + k, floor_amp=0.0))
    mc, mh, ang = _mouth_center()
    mk("CUT_Mouth", superellipsoid(mc, mh, n=28, p=4.0, rot=_rotz(-ang), floor=FLOOR, amp=0.08, freq=1.2, seed=3, floor_amp=0.0))
    return cut


def live_cutters(mat):
    res = {}
    def mk(name, bm):
        lay = bm.verts.layers.float.new("interior")
        for v in bm.verts: v[lay] = 1.0
        o = obj_from_bm(name, bm, "02_Cutters", mat); o.display_type = "WIRE"; o.hide_render = True
        res[name] = o; return o
    rnd = random.Random(12)
    # hearth recess carved into the alcove back wall (+ tapering throat up to the flue)
    bm = bmesh.new()
    box_bm(bm, HX - 0.62, HX + 0.62, HY - 0.6, HY + 0.62, -0.02, 1.62)
    for v in bm.verts: v.co += Vector((0.02 * noise.noise(v.co * 4), 0.02 * noise.noise(v.co * 4 + Vector((2, 0, 0))), 0))
    mk("CUT_HearthRecess", bm)
    # flue: rough bored cylinder from the throat through 10 ft of rock + soil + snow
    bm = bmesh.new(); z0, z1 = 1.35, ZTOP0 + 1.4
    bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=FLUE_R * 1.25, radius2=FLUE_R, depth=0.6,
                          matrix=Matrix.Translation((FLUE_XY.x, FLUE_XY.y - 0.08, z0 + 0.3)))
    rings = 26
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=FLUE_R, radius2=FLUE_R, depth=z1 - z0 - 0.4,
                          matrix=Matrix.Translation((FLUE_XY.x, FLUE_XY.y, (z0 + 0.4 + z1) / 2)))
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1.0], cuts=rings, use_grid_fill=False)
    for v in bm.verts:                             # chisel-rough walls
        q = v.co - Vector((FLUE_XY.x, FLUE_XY.y, v.co.z))
        if q.length > 0.05:
            v.co += q.normalized() * (0.035 * noise.noise(v.co * 6.0) + 0.02 * noise.noise(v.co * 17.0))
    mk("CUT_Flue", bm)
    # stepped cutaway slot: removes the bedrock in front of the flue (above a 0.45 m ceiling shell) so the
    # bored flue shows as a half-pipe in section
    bm = bmesh.new(); box_bm(bm, NOTCH[0], NOTCH[1], -0.6, FLUE_XY.y, NOTCH[2], ZTOP0 - SOIL_T - 0.18)   # stops under the soil: snow blanket stays unbroken
    for v in bm.verts:
        if v.co.y > 0: v.co.x += 0.03 * noise.noise(v.co * 3)
    mk("CUT_FlueNotch", bm)
    # intake vent: under the floor from outside to the hearth front (hidden behind the cut plane)
    bm = bmesh.new(); pts = [(-3.9, 1.05, -0.30), (HX, 1.05, -0.30), (HX, 1.05, 0.06)]
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); dv = b - a
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.10, radius2=0.10, depth=dv.length + 0.2,
                              matrix=Matrix.Translation((a + b) / 2) @ dv.to_track_quat("Z", "Y").to_matrix().to_4x4())
    mk("CUT_Intake", bm)
    # drain trench: sloped channel along the left wall, exits under the window (never crosses Y=0)
    path = [(-1.35, 4.45, -0.10), (-2.05, 3.55, -0.13), (-1.80, 2.80, -0.16), (-1.62, 2.25, -0.18), (-2.10, 1.95, -0.20), (-3.6, 1.40, -0.30)]
    bm = bmesh.new()
    for a, b in zip(path, path[1:]):
        a, b = Vector(a), Vector(b); dv = b - a
        mm = Matrix.Translation((a + b) / 2) @ dv.to_track_quat("Y", "Z").to_matrix().to_4x4()
        box_bm(bm, -0.13, 0.13, -dv.length / 2 - 0.12, dv.length / 2 + 0.12, 0.0, 0.5, matrix=mm)
    mk("CUT_Trench", bm)
    # carved rock bookshelf: three stacked bays, rock ledges left between them
    for k, (x, z, w) in enumerate(NICHES):
        bm = bmesh.new(); yb = back_wall_y(x, z + 0.2)
        box_bm(bm, x - w / 2, x + w / 2, yb - 1.2, yb + 0.42, z, z + NICHE_H)
        for v in bm.verts: v.co += Vector((0.015 * noise.noise(v.co * 3), 0, 0.01 * noise.noise(v.co * 3 + Vector((3, 3, 3)))))
        mk(f"CUT_Niche_{k+1}", bm)
    # ceiling fissures (hook only): recessed jagged cracks INSIDE the ceiling, never through the cut face
    for k, (x0, zb) in enumerate(((-1.35, 2.60), (-0.55, 2.78), (0.25, 2.80), (1.05, 2.62))):
        M = 7; zz = [zb - 0.30 + 0.95 * i / (M - 1) for i in range(M)]
        jit = [rnd.uniform(-0.08, 0.08) for _ in range(M)]
        bm = bmesh.new(); rr = []
        for si in range(11):
            y = 0.55 + 2.9 * si / 10; dx = x0 + 0.28 * math.sin(si * 0.9 + k * 1.7) + rnd.uniform(-0.04, 0.04)
            left, right = [], []
            for i, z in enumerate(zz):
                w = max(0.005, 0.06 * (1 - i / (M - 1)) ** 1.3) * (0.35 if si in (0, 10) else 1.0)
                cx = dx + jit[i] + 0.05 * math.sin(i * 2.1 + si)
                left.append(bm.verts.new((cx - w, y, z))); right.append(bm.verts.new((cx + w, y, z)))
            rr.append(left + right[::-1])
        n = len(rr[0])
        for r0, r1 in zip(rr, rr[1:]):
            for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
        bm.faces.new(rr[0][::-1]); bm.faces.new(rr[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mk(f"CUT_Crack_{k+1}", bm)
    return res


def add_live_booleans(target, cutters, prefix="LIVE"):
    for c in cutters:
        m = target.modifiers.new(f"{prefix}_{c.name}", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c
        m.use_self = c.name in ("CUT_Trench", "CUT_Intake", "CUT_Flue"); m.use_hole_tolerant = True
        m.solver = "EXACT"            # MANIFOLD silently no-ops on the (slightly non-manifold) cave block


def lobe_r(p, k):
    c, h = LOBES[k]; q = p - Vector(c)
    return (abs(q.x / h[0]) ** 4 + abs(q.y / h[1]) ** 4 + abs(q.z / h[2]) ** 4) ** 0.25


def chamber_r(p):
    return min(lobe_r(p, 0), lobe_r(p, 1))


def mouth_r(p):
    mc, mh, ang = _mouth_center(); q = _rotz(ang) @ (p - mc)
    return (abs(q.x / mh[0]) ** 4 + abs(q.y / mh[1]) ** 4 + abs(q.z / mh[2]) ** 4) ** 0.25


def tag_interior(ob):
    me = ob.data
    a = me.attributes.get("interior") or me.attributes.new("interior", "FLOAT", "POINT")
    vals = [1.0 if ((chamber_r(v.co) < 1.14 or (mouth_r(v.co) < 1.12 and v.co.x > xc(v.co.y) - 0.1)) and v.co.z > -0.6) else 0.0
            for v in me.vertices]
    a.data.foreach_set("value", vals)


def floor_extent(y, z=0.05, pad=0.10):
    """x-range of the (union) chamber floor at depth y, clipped at the mouth wall's inner face."""
    xs = []
    for (c, h) in LOBES:
        v = (y - c[1]) / h[1]; w = (z - c[2]) / h[2]; r = 1 - abs(v) ** 4 - abs(w) ** 4
        if r > 0:
            u = r ** 0.25 * h[0]; xs.append((c[0] - u + pad, c[0] + u - pad))
    if not xs: return None
    x0, x1 = min(a for a, b in xs), max(b for a, b in xs)
    M, L = wall_matrix(); inv = M.inverted()
    if y < MOUTH_P1.y + 0.1:
        lo, hi = x0 - 3, x1
        for _ in range(30):
            mid = (lo + hi) / 2
            if (inv @ Vector((mid, y, 0))).x < WALL_T / 2 + 0.02: lo = mid
            else: hi = mid
        x0 = max(x0, hi)
    return x0, x1


def back_wall_y(x, z, lobe=0):
    c, h = LOBES[lobe]; u = (x - c[0]) / h[0]; w = (z - c[2]) / h[2]
    return c[1] + h[1] * max(1 - abs(u) ** 4 - abs(w) ** 4, 0) ** 0.25


# ------------------------------------------------------------------ stone arch ribs
def build_arch(mat):
    obs = []
    for idx, (yc, x0, a_in, z0) in enumerate(((0.95, -0.27, 1.83, 0.95), (3.55, -0.85, 1.18, 0.95))):
        bm = bmesh.new(); rnd = random.Random(11 + idx)
        th, n = 0.32, 15
        b_in = CROWN - 0.30 - z0 - 0.02
        for k in range(n):
            t0, t1 = math.pi * k / n + 0.006, math.pi * (k + 1) / n - 0.006
            jy = rnd.uniform(-0.03, 0.03); jo = rnd.uniform(-0.02, 0.025)
            def P(t, outer, y):
                aa, bb = (a_in + th + jo, b_in + th + jo) if outer else (a_in, b_in)
                return Vector((x0 - aa * math.cos(t), y, z0 + bb * math.sin(t)))
            y0, y1 = yc - 0.21 + jy, yc + 0.21 + jy
            vs = [bm.verts.new(P(t0, 0, y0)), bm.verts.new(P(t1, 0, y0)), bm.verts.new(P(t1, 1, y0)), bm.verts.new(P(t0, 1, y0)),
                  bm.verts.new(P(t0, 0, y1)), bm.verts.new(P(t1, 0, y1)), bm.verts.new(P(t1, 1, y1)), bm.verts.new(P(t0, 1, y1))]
            for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                bm.faces.new([vs[i] for i in f])
        for side in (-1, 1):
            xa = x0 + side * (a_in + th / 2); zz = 0.0
            while zz < z0 - 0.01:
                h = min(0.30 + rnd.uniform(-0.04, 0.05), z0 - zz); w = th + rnd.uniform(0.0, 0.06)
                box_bm(bm, xa - w / 2, xa + w / 2, yc - 0.22 + rnd.uniform(-0.02, 0.02), yc + 0.22, zz + 0.006, zz + h - 0.006)
                zz += h
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = obj_from_bm(f"ARCH_Rib_{idx+1}", bm, "03_Build", mat)
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.015; bv.segments = 2; bv.limit_method = "ANGLE"
        obs.append(o)
    return obs


# ------------------------------------------------------------------ mouth wall, door, window (window +60 % area)
def wall_matrix():
    d, L, ang = mouth_frame()
    p0 = MOUTH_P0 + Vector((d.y, -d.x)) * 0.22
    return Matrix.Translation((p0.x, p0.y, 0.0)) @ Matrix.Rotation(-ang, 4, "Z"), L


DOOR_S, WIN_S, WIN_Z = (0.62, 1.52), (1.80, 2.58), (0.86, 1.78)
DOOR_H, WALL_T, WALL_H = 2.00, 0.50, 2.75


def clip_front(bm, y0=0.003):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y0, 0), plane_no=(0, -1, 0), clear_outer=True)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges: bmesh.ops.holes_fill(bm, edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def build_wall(mat_stone, mat_oak, mat_iron, mat_glass, mat_lintel):
    M, L = wall_matrix(); obs = []
    t0, t1 = -WALL_T / 2, WALL_T / 2
    bm = bmesh.new()
    for s0, s1, z0, z1 in [(-0.4, DOOR_S[0], -0.2, WALL_H), (DOOR_S[0], DOOR_S[1], DOOR_H + 0.22, WALL_H),
                           (DOOR_S[1], WIN_S[0], -0.2, WALL_H), (WIN_S[0], WIN_S[1], -0.2, WIN_Z[0]),
                           (WIN_S[0], WIN_S[1], WIN_Z[1] + 0.06, WALL_H), (WIN_S[1], L + 0.5, -0.2, WALL_H)]:
        box_bm(bm, t0, t1, s0, s1, z0, z1)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.transform(M); clip_front(bm)
    w = obj_from_bm("WALL_Front", bm, "03_Build", mat_stone)
    bv = w.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"; obs.append(w)
    bm = bmesh.new(); box_bm(bm, t0 - 0.02, t1 + 0.02, DOOR_S[0] - 0.18, DOOR_S[1] + 0.18, DOOR_H, DOOR_H + 0.22)
    box_bm(bm, t0 - 0.03, t1 + 0.06, WIN_S[0] - 0.07, WIN_S[1] + 0.07, WIN_Z[0] - 0.08, WIN_Z[0])
    box_bm(bm, t0 - 0.02, t1 + 0.02, WIN_S[0] - 0.12, WIN_S[1] + 0.12, WIN_Z[1] + 0.06, WIN_Z[1] + 0.26)
    bm.transform(M); o = obj_from_bm("WALL_Lintels", bm, "03_Build", mat_lintel)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.01; bv.segments = 2; obs.append(o)
    bm = bmesh.new(); nb = 6; dw = (DOOR_S[1] - DOOR_S[0] - 0.04) / nb
    for k in range(nb):
        s = DOOR_S[0] + 0.02 + k * dw
        box_bm(bm, 0.02, 0.075, s + 0.003, s + dw - 0.003, 0.02, DOOR_H - 0.02)
    for zz in (0.32, 1.0, 1.66):
        box_bm(bm, 0.075, 0.105, DOOR_S[0] + 0.07, DOOR_S[1] - 0.07, zz, zz + 0.13)
    for s0, s1 in ((DOOR_S[0] - 0.06, DOOR_S[0] + 0.02), (DOOR_S[1] - 0.02, DOOR_S[1] + 0.06)):
        box_bm(bm, -0.05, 0.12, s0, s1, 0.0, DOOR_H + 0.02)
    bm.transform(M); o = obj_from_bm("DOOR_Oak", bm, "03_Build", mat_oak)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.006; bv.segments = 1; obs.append(o)
    bm = bmesh.new()
    for zz in (0.36, 1.04, 1.70):
        box_bm(bm, 0.105, 0.118, DOOR_S[0] + 0.05, DOOR_S[0] + 0.55, zz, zz + 0.05)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.045, radius2=0.045, depth=0.03,
                          matrix=Matrix.Translation((0.13, DOOR_S[1] - 0.16, 1.02)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bm.transform(M); obs.append(obj_from_bm("DOOR_Iron", bm, "03_Build", mat_iron))
    # mullioned window: deep reveal, oak frame + cross mullion/transom (4 lights), frosty double glazing
    bm = bmesh.new(); fr = 0.06; tw0, tw1 = -0.20, -0.11
    box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[0] + fr, WIN_Z[0], WIN_Z[1]); box_bm(bm, tw0, tw1, WIN_S[1] - fr, WIN_S[1], WIN_Z[0], WIN_Z[1])
    box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[1], WIN_Z[0], WIN_Z[0] + fr); box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[1], WIN_Z[1] - fr, WIN_Z[1])
    sm = (WIN_S[0] + WIN_S[1]) / 2; zm = (WIN_Z[0] + WIN_Z[1]) / 2
    box_bm(bm, tw0 - 0.005, tw1, sm - 0.028, sm + 0.028, WIN_Z[0], WIN_Z[1])
    box_bm(bm, tw0 - 0.005, tw1, WIN_S[0], WIN_S[1], zm - 0.028, zm + 0.028)
    bm.transform(M); obs.append(obj_from_bm("WINDOW_Frame", bm, "03_Build", mat_oak))
    bm = bmesh.new()
    for g in (-0.178, -0.146):
        box_bm(bm, g, g + 0.006, WIN_S[0] + fr, WIN_S[1] - fr, WIN_Z[0] + fr, WIN_Z[1] - fr)
    bm.transform(M); obs.append(obj_from_bm("WINDOW_Glass", bm, "03_Build", mat_glass))
    return obs


# ------------------------------------------------------------------ recessed hearth (back wall, centre-right)
def build_hearth(mat_stone, mat_oak, mat_iron, mat_char):
    obs = []; y0 = HY - 0.20                         # front face of the masonry surround (proud of the rock)
    bm = bmesh.new()
    box_bm(bm, HX - 0.80, HX + 0.80, y0 - 0.45, HY + 0.62, -0.02, 0.14)               # hearthstone apron + floor of firebox
    box_bm(bm, HX - 0.66, HX - 0.44, y0, HY + 0.60, 0.14, 1.18)                       # left jamb
    box_bm(bm, HX + 0.44, HX + 0.66, y0, HY + 0.60, 0.14, 1.18)                       # right jamb
    box_bm(bm, HX - 0.46, HX + 0.46, HY + 0.42, HY + 0.62, 0.14, 1.30)                # fireback
    box_bm(bm, HX - 0.70, HX + 0.70, y0, HY + 0.60, 1.18, 1.36)                       # lintel course
    box_bm(bm, HX - 0.60, HX - 0.40, y0 + 0.05, HY + 0.62, 1.36, 1.62)                # hood cheeks into the throat
    box_bm(bm, HX + 0.40, HX + 0.60, y0 + 0.05, HY + 0.62, 1.36, 1.62)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm("HEARTH_Stone", bm, "03_Build", mat_stone)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"; obs.append(o)
    bm = bmesh.new(); box_bm(bm, HX - 0.82, HX + 0.82, y0 - 0.10, y0 + 0.16, 1.36, 1.48)
    m = obj_from_bm("HEARTH_Mantel", bm, "03_Build", mat_oak)
    bv = m.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; obs.append(m)
    # iron: crane bar across the firebox, firedogs, intake grate at the hearth front
    bm = bmesh.new()
    box_bm(bm, HX - 0.45, HX + 0.45, HY + 0.10, HY + 0.13, 1.02, 1.05)
    for dx in (-0.25, 0.25):
        box_bm(bm, HX + dx - 0.015, HX + dx + 0.015, HY - 0.05, HY + 0.35, 0.14, 0.17)
        box_bm(bm, HX + dx - 0.015, HX + dx + 0.015, HY - 0.06, HY - 0.03, 0.14, 0.30)
    for k in range(7): box_bm(bm, HX - 0.30 + k * 0.1, HX - 0.285 + k * 0.1, y0 - 0.44, y0 - 0.30, 0.140, 0.150)
    obs.append(obj_from_bm("HEARTH_Iron", bm, "03_Build", mat_iron))
    return obs


def build_chimney_cap(mat_stone):
    bm = bmesh.new(); cx, cy = FLUE_XY; z0 = ztop(cy, cx) - 0.25
    for (a0, a1, b0, b1) in ((cx - 0.48, cx - 0.30, cy - 0.48, cy + 0.48), (cx + 0.30, cx + 0.48, cy - 0.48, cy + 0.48),
                             (cx - 0.48, cx + 0.48, cy - 0.48, cy - 0.30), (cx - 0.48, cx + 0.48, cy + 0.30, cy + 0.48)):
        box_bm(bm, a0, a1, b0, b1, z0, z0 + 1.0)
    box_bm(bm, cx - 0.56, cx + 0.56, cy - 0.56, cy + 0.56, z0 + 1.0, z0 + 1.10)
    clip_front(bm, y0=FLUE_XY.y)                    # cut on the slot's back plane = consistent section
    o = obj_from_bm("CHIMNEY_Cap", bm, "03_Build", mat_stone)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


# ------------------------------------------------------------------ floor: honey-oak boards wall to wall + woven rug
def trench_x(y):
    pts = [(4.45, -1.35), (3.55, -2.05), (2.80, -1.80), (2.25, -1.62), (1.95, -2.10)]
    for (ya, xa), (yb, xb) in zip(pts, pts[1:]):
        if yb <= y <= ya: return xa + (xb - xa) * (ya - y) / (ya - yb)
    return None


def build_floor(mat_boards, mat_rug):
    obs = []; bm = bmesh.new(); rnd = random.Random(5); pw = 0.18; y = 0.004
    hearth_front = HY - 0.20 - 0.45
    while y < 4.75:
        e = floor_extent(y + pw / 2, pad=0.02)
        if e is None: break
        x0, x1 = e
        tx = trench_x(y + pw / 2)
        if tx is not None: x0 = max(x0, tx + 0.20)
        segs = [(x0, x1)]
        if y + pw > hearth_front:                      # stop at the hearth apron
            segs = [(x0, min(x1, HX - 0.82)), (HX + 0.82, x1)]
        for a, b in segs:
            x = a
            while x < b - 0.12:
                ln = min(rnd.uniform(1.0, 2.0), b - x)
                box_bm(bm, x + 0.003, x + ln - 0.003, y + 0.003, y + pw - 0.003, 0.045, 0.085 + rnd.uniform(-0.002, 0.002))
                x += ln
        y += pw
    o = obj_from_bm("FLOOR_Boards", bm, "03_Build", mat_boards)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.004; bv.segments = 1; obs.append(o)
    bm = bmesh.new(); rx0, rx1, ry0, ry1 = HX - 0.85, HX + 0.85, 0.08, HY - 0.70
    gx, gy = 24, 12
    vs = [[bm.verts.new((rx0 + (rx1 - rx0) * i / gx, ry0 + (ry1 - ry0) * j / gy, 0.095 + 0.004 * noise.noise(Vector((i * 0.7, j * 0.7, 0)))))
           for i in range(gx + 1)] for j in range(gy + 1)]
    for j in range(gy):
        for i in range(gx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    rug = obj_from_bm("RUG_Wool", bm, "04_Props", mat_rug, smooth=True)
    sol = rug.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.014; sol.offset = 1.0
    obs.append(rug)
    return obs


# ------------------------------------------------------------------ fire: charred logs, ember bed, layered flame cards
def build_fire(mat_flame, mat_ember, mat_char):
    cx, cy = HX, HY + 0.18; rnd = random.Random(9); obs = []
    bm = bmesh.new()                                 # ember bed (noisy disc)
    ring = [bm.verts.new((cx + 0.34 * math.cos(a) * (1 + 0.1 * noise.noise(Vector((a, 0, 0)))), cy + 0.2 * math.sin(a), 0.15)) for a in
            [i / 24 * 2 * math.pi for i in range(24)]]
    c = bm.verts.new((cx, cy, 0.17)); [bm.faces.new((c, ring[i], ring[(i + 1) % 24])) for i in range(24)]
    obs.append(obj_from_bm("FX_Embers", bm, "07_FX_Overlays", mat_ember, smooth=True))
    bm = bmesh.new()                                 # charred logs (criss-cross)
    for k, (dx, ang, rot) in enumerate(((-0.08, 0.35, 0.0), (0.09, -0.40, 0.0), (0.0, 0.05, 0.55))):
        m = Matrix.Translation((cx + dx, cy, 0.215 + 0.05 * (k == 2))) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(rot, 4, "X")
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.055, radius2=0.048, depth=0.52, matrix=m)
    for v in bm.verts: v.co += Vector((0, 0, 0.006 * noise.noise(v.co * 14)))
    obs.append(obj_from_bm("FX_CharLogs", bm, "07_FX_Overlays", mat_char, smooth=True))
    bm = bmesh.new()                                 # flame cards: crossed vertical quads, varied sizes, slight lean
    for k in range(9):
        h = rnd.uniform(0.30, 0.55); w = rnd.uniform(0.16, 0.26)
        ox, oy = rnd.uniform(-0.2, 0.2), rnd.uniform(-0.06, 0.06); ang = rnd.uniform(0, math.pi)
        lean = rnd.uniform(-0.05, 0.05)
        R = Matrix.Rotation(ang, 3, "Z")
        p = [Vector((-w / 2, 0, 0)), Vector((w / 2, 0, 0)), Vector((w / 2 * 0.6 + lean, 0, h)), Vector((-w / 2 * 0.6 + lean, 0, h))]
        vs = [bm.verts.new(Vector((cx + ox, cy + oy, 0.18)) + R @ q) for q in p]
        f = bm.faces.new(vs)
    me_name = "FX_Flames"
    o = obj_from_bm(me_name, bm, "07_FX_Overlays", mat_flame)
    uv = o.data.uv_layers.new(name="UVMap")
    for poly in o.data.polygons:
        for li, (u, v) in zip(poly.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = (u, v)
    o.visible_shadow = False; obs.append(o)
    return obs


# ------------------------------------------------------------------ procedural cast-iron kettle (hung from the crane bar)
def build_kettle(mat_iron):
    cx, cy, zb = HX, HY + 0.115, 0.50                 # bottom of the body
    bm = bmesh.new(); R = 0.14; H = 0.17
    prof = [(0.0, 0.0), (0.09, 0.004), (0.13, 0.03), (0.145, 0.075), (0.14, 0.12), (0.115, 0.155), (0.085, 0.172)]
    segs = 28; rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), zb + z)) for a in [i / segs * 2 * math.pi for i in range(segs)]])
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(segs): bm.faces.new((a_[i], a_[(i + 1) % segs], b_[(i + 1) % segs], b_[i]))
    bm.faces.new(rings[-1]); bot = bm.verts.new((cx, cy, zb)); [bm.faces.new((bot, rings[0][(i + 1) % segs], rings[0][i])) for i in range(segs)]
    # domed lid + knob
    lid = [(0.088, 0.172), (0.07, 0.19), (0.04, 0.205), (0.0, 0.21)]
    prev = None
    for (r, z) in lid:
        ring = [bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), zb + z)) for a in [i / segs * 2 * math.pi for i in range(segs)]]
        if prev:
            for i in range(segs): bm.faces.new((prev[i], prev[(i + 1) % segs], ring[(i + 1) % segs], ring[i]))
        prev = ring
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.02, matrix=Matrix.Translation((cx, cy, zb + 0.225)))
    # curved tapered spout (swept circles along a bezier)
    P0, P1, P2 = Vector((cx - 0.12, cy, zb + 0.07)), Vector((cx - 0.21, cy, zb + 0.10)), Vector((cx - 0.25, cy, zb + 0.20))
    prev = None
    for s in range(11):
        t = s / 10; p = (1 - t) ** 2 * P0 + 2 * (1 - t) * t * P1 + t * t * P2
        tan = (2 * (1 - t) * (P1 - P0) + 2 * t * (P2 - P1)).normalized()
        q = tan.to_track_quat("Z", "Y").to_matrix(); r = 0.032 - 0.016 * t
        ring = [bm.verts.new(p + q @ Vector((r * math.cos(a), r * math.sin(a), 0))) for a in [i / 10 * 2 * math.pi for i in range(10)]]
        if prev:
            for i in range(10): bm.faces.new((prev[i], prev[(i + 1) % 10], ring[(i + 1) % 10], ring[i]))
        prev = ring
    # arched bail handle (half torus) + two lugs
    prev = None
    for s in range(17):
        a = math.pi * s / 16; p = Vector((cx + 0.15 * math.cos(a), cy, zb + 0.16 + 0.17 * math.sin(a)))
        tan = Vector((-math.sin(a), 0, math.cos(a))); q = tan.to_track_quat("Z", "Y").to_matrix()
        ring = [bm.verts.new(p + q @ Vector((0.008 * math.cos(b), 0.008 * math.sin(b), 0))) for b in [i / 8 * 2 * math.pi for i in range(8)]]
        if prev:
            for i in range(8): bm.faces.new((prev[i], prev[(i + 1) % 8], ring[(i + 1) % 8], ring[i]))
        prev = ring
    for sx in (-1, 1):
        box_bm(bm, cx + sx * 0.150 - 0.012, cx + sx * 0.150 + 0.012, cy - 0.012, cy + 0.012, zb + 0.125, zb + 0.17)
    # iron hanger rod + S-hook from the crane bar (z 1.02) down to the bail apex
    top, low = 1.02, zb + 0.33
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.007, radius2=0.007, depth=top - low - 0.03,
                          matrix=Matrix.Translation((cx, cy, (top + low) / 2)))
    for zz in (low + 0.012, top - 0.012):
        box_bm(bm, cx - 0.025, cx + 0.025, cy - 0.006, cy + 0.006, zz - 0.006, zz + 0.006)
    o = obj_from_bm("PROP_Kettle", bm, "04_Props", mat_iron, smooth=True)
    sol = o.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.006
    return o


# ------------------------------------------------------------------ firewood: neat split stack in a low stone alcove
def build_firewood_alcove(A, mat_stone):
    x0, x1, y0, y1 = FW_ALCOVE; H = 0.80; base_top = 0.12   # base above the floorboards
    bm = bmesh.new()
    box_bm(bm, x0, x1, y0, y1, 0.0, base_top)                       # base slab (logs rest on this)
    box_bm(bm, x0, x0 + 0.10, y0, y1, base_top, H); box_bm(bm, x1 - 0.10, x1, y0, y1, base_top, H)
    box_bm(bm, x0, x1, y1 - 0.10, y1, base_top, H); box_bm(bm, x0 - 0.03, x1 + 0.03, y0 - 0.02, y1, H, H + 0.09)
    o = obj_from_bm("FIREWOOD_Alcove", bm, "03_Build", mat_stone)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.01; bv.segments = 2; bv.limit_method = "ANGLE"
    stack = build_firewood(A, (x0 + 0.10, x1 - 0.10, y0 + 0.02, y1 - 0.12), base_top, H - 0.05)
    return o, stack


def build_firewood(A, box, z_floor, z_max):
    """Split logs (half-rounds cut from the scanned dead-trunk asset), stacked row by row with exact contact:
    each row's lowest point sits on the previous row's top (bottom row on z_floor)."""
    src = A.get("dead_tree_trunk")
    if src is None:
        return C.empty("ANCHOR_Firewood", "08_Asset_Anchors", ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2, z_floor), "CUBE", 0.3)
    ob = max((o for o in src.all_objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    bm0 = bmesh.new(); bm0.from_mesh(ob.data)
    co = [v.co for v in bm0.verts]
    lo = Vector([min(p[i] for p in co) for i in range(3)]); hi = Vector([max(p[i] for p in co) for i in range(3)])
    ax = max(range(3), key=lambda i: hi[i] - lo[i]); span = hi[ax] - lo[ax]
    length = box[3] - box[2]
    pieces = []
    for k in range(4):
        bm = bm0.copy(); a = lo[ax] + span * (0.22 + 0.12 * k)
        n = Vector((0, 0, 0)); n[ax] = 1
        oth = [hi[i] - lo[i] for i in range(3) if i != ax]; diam = min(oth) * 0.9
        b = a + 3.0 * diam                             # log length = 3 diameters -> ~0.12 m logs
        for cpos, nn in ((a, -n), (b, n)):
            p = Vector((0, 0, 0)); p[ax] = cpos
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=nn, clear_outer=True)
        c = sum((v.co for v in bm.verts), Vector()) / max(len(bm.verts), 1)
        bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
        if ax != 1: bm.transform(Matrix.Rotation(math.pi / 2, 4, "Z" if ax == 0 else "X"))   # log length along Y
        # split lengthwise (half-round) on alternate pieces
        if k % 2 == 0:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True)
        edges = [e for e in bm.edges if e.is_boundary]
        if edges: bmesh.ops.holes_fill(bm, edges=edges)
        ys = [v.co.y for v in bm.verts]; s = length / max(max(ys) - min(ys), 1e-4)
        bm.transform(Matrix.Scale(s, 4))
        pieces.append(bm)
    rnd = random.Random(8); out = bmesh.new(); tmp = bpy.data.meshes.new("_fw")
    zc = z_floor; row = 0; contacts = []
    W = box[1] - box[0]
    while True:
        row_parts = []
        x = box[0]
        while True:
            bm = pieces[(row * 3 + len(row_parts)) % 4].copy()
            bm.transform(Matrix.Rotation(rnd.uniform(-0.25, 0.25) + (math.pi if (row + len(row_parts)) % 2 else 0), 4, "Y"))
            xs = [v.co.x for v in bm.verts]; w = max(xs) - min(xs)
            if x + w > box[1] + 0.005: bm.free(); break
            zs = [v.co.z for v in bm.verts]
            bm.transform(Matrix.Translation((x - min(xs), (box[2] + box[3]) / 2 + rnd.uniform(-0.015, 0.015), zc - min(zs))))
            row_parts.append(bm); x += w + 0.004
        if not row_parts: break
        top = max(max(v.co.z for v in b.verts) for b in row_parts)
        if top > z_max:
            for b in row_parts: b.free()
            break
        contacts.append(round(min(min(v.co.z for v in b.verts) for b in row_parts) - zc, 6))
        for b in row_parts: b.to_mesh(tmp); out.from_mesh(tmp); b.free()
        row += 1
        zc = top - 0.02                                 # rows nest slightly into the gaps of the row below
    for p in pieces: p.free()
    bm0.free(); bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new("FIREWOOD_Stack")
    for m in ob.data.materials: me.materials.append(m)
    out.to_mesh(me); out.free()
    o = bpy.data.objects.new("FIREWOOD_Stack", me); coll("04_Props").objects.link(o)
    for p in me.polygons: p.use_smooth = True
    o["bottom_contact_gap"] = contacts[0] if contacts else -1.0
    o["rows"] = row
    return o


# ------------------------------------------------------------------ assets
def append_asset_collections():
    lib = os.path.join(C.PH, "cave_assets.blend")
    with bpy.data.libraries.load(lib, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith("AST_")]
    for c in dst.collections:
        if c: c.use_fake_user = True
    return {c.name[4:]: c for c in dst.collections if c}


def inst(ast, name, cname, loc, rot_z=0.0, scale=1.0, rot=None):
    e = C.empty(name, cname, loc, size=0.2)
    e.instance_type = "COLLECTION"; e.instance_collection = ast
    e.rotation_euler = rot if rot is not None else (0, 0, rot_z)
    e.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return e


def asset_size(ast):
    return Vector(ast.get("size", (1, 1, 1))), Vector(ast.get("min", (0, 0, 0)))


def place_foliage(A):
    rnd = random.Random(21); n = 0
    trees = [A[k] for k in ("fir_sapling_medium_b", "fir_sapling_medium_c") if k in A]
    def ground(x, y): return tz(x, y) if x < xc(y) - 0.4 else ztop(y, x)
    slope, plat = [], []
    for _ in range(400):
        x = rnd.uniform(-12, -4.0); y = rnd.uniform(1.8, 14)
        if x <= xc(y) - 1.2: slope.append((x, y))
    for _ in range(300):
        x = rnd.uniform(-1.5, 9); y = rnd.uniform(2.6, 14)
        if x >= xc(y) + 1.3 and not (NOTCH[0] - 1.0 < x < NOTCH[1] + 1.0 and y < 3.4): plat.append((x, y))
    placed = []
    for x, y in [p for pair in zip(slope, plat) for p in pair]:
        if any((x - a) ** 2 + (y - b) ** 2 < (2.2 if y < 10 else 3.0) ** 2 for a, b in placed): continue
        placed.append((x, y))
        if not trees: break
        t = rnd.choice(trees); sz, mn = asset_size(t)
        h = rnd.uniform(5.5, 9.0) * (1.0 if y > 4 else 0.75); s = h / max(sz.z, 1e-3)
        inst(t, f"PINE_{n:03d}", "05_Foliage", (x, y, ground(x, y) - mn.z * s + 0.05), rnd.uniform(0, 6.28), s); n += 1
        if len(placed) >= 12: break
    if "stone_01" in A:
        st = A["stone_01"]; sz, mn = asset_size(st)
        for k, x in enumerate((-2.5, -0.9, 2.4, 4.0, -5.0, -7.0)):
            y = rnd.uniform(0.5, 1.4); s = rnd.uniform(0.25, 0.5) / max(sz.x, 1e-3)
            inst(st, f"STONE_Edge_{k}", "05_Foliage", (x, y, ground(x, y) + 0.08), rnd.uniform(0, 6.28), s)
    return n


def place_props(A):
    out = {}
    # carved bookshelf contents: books (bottom bay), tea set cups (middle), brass lantern + candles (top)
    yb = lambda z: back_wall_y(SHELF_X, z + 0.2) + 0.20
    books = sorted(k for k in A if k.startswith("book_encyclopedia_set_01_"))
    x = SHELF_X - SHELF_W / 2 + 0.08; rb = random.Random(31)
    for k, bk in enumerate(books[:14]):                 # a row of upright books on the bottom bay
        a = A[bk]; sz, mn = asset_size(a); s = 1.0 if sz.z < NICHE_H - 0.04 else (NICHE_H - 0.06) / sz.z
        lean = 0.0 if k < 12 else 0.35
        inst(a, f"SHELF_B{k:02d}", "04_Props", (x - mn.x * s, yb(NICHES[0][1]) - (mn.y + sz.y / 2) * s, NICHES[0][1] + 0.002), 0, s,
             rot=(0, lean, rb.uniform(-0.04, 0.04)))
        x += sz.x * s + 0.003
        if x > SHELF_X + 0.15: break
    items = [("wooden_candlestick", SHELF_X + 0.36, NICHES[0][1], 0.22, 0.0),
             ("tea_set_01", SHELF_X - 0.05, NICHES[1][1], 0.50, 0.3), ("wooden_bowl_01", SHELF_X + 0.38, NICHES[1][1], 0.20, 0.0),
             ("brass_diya_lantern", SHELF_X - 0.20, NICHES[2][1], 0.30, 0.0), ("wooden_candlestick", SHELF_X + 0.25, NICHES[2][1], 0.20, 0.0)]
    for k, (aid, x, z, size, rz) in enumerate(items):
        if aid not in A: continue
        a = A[aid]; sz, mn = asset_size(a); s = min(size / max(sz.x, sz.y, 1e-3), (NICHE_H - 0.05) / max(sz.z, 1e-3))
        y = yb(z)
        inst(a, f"SHELF_{k}_{aid}", "04_Props", (x - (mn.x + sz.x / 2) * s, y - (mn.y + sz.y / 2) * s, z + 0.002 - mn.z * s), rz, s)
    # loose ceiling slabs (hook)
    slabs = []; rocks = [A[k] for k in ("boulder_01",) if k in A]; rnd = random.Random(4)
    for k, (x, y, z) in enumerate(((-0.9, 1.0, 2.45), (0.45, 1.3, 2.50), (-0.2, 2.2, 2.50), (1.0, 0.7, 2.40), (-1.3, 1.6, 1.3), (0.1, 0.9, 0.05))):
        if not rocks: break
        a = rocks[0]; sz, mn = asset_size(a); s = rnd.uniform(0.75, 1.05) / max(sz.x, sz.y, 1e-3)
        slabs.append(inst(a, f"SLAB_{k}", "04_Props", (x, y, z), 0, (s, s, s * 0.32),
                          rot=(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 6.28))))
    out["slabs"] = slabs
    return out
