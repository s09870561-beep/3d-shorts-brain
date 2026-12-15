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
TERR_SOIL_T = 0.32                                  # director pass: thin outside topsoil skin (a 0.4 m band read as a slab)
RUNOFF = [(-3.55, 1.42), (-4.0, 1.28), (-4.6, 1.12), (-5.3, 0.98), (-6.1, 0.84), (-7.0, 0.70)]   # exterior runoff channel
# kidney chamber = union of two rugged superellipsoids (same floor/crown => one continuous room)
LOBES = (((-0.85, 2.20, 1.20), (1.65, 2.60, 1.75)),   # A: deep living room (left)
         ((0.65, 0.55, 1.20), (1.30, 1.15, 1.75)))    # B: shallow hearth alcove (centre-right)
MOUTH_P0, MOUTH_P1 = Vector((-3.30, 0.0)), Vector((-2.00, 2.60))
HX, HY = 0.75, 1.55                                 # hearth centre x / face plane y (recessed into alcove back wall)
FLUE_XY, FLUE_R = Vector((HX, 1.95)), 0.25          # 0.50 m bored flue
FLUE_Z0 = 1.50                                      # top of the hearth's smoke hood: the bore starts here
FLUE_STAGES = (3.55, 4.20, 4.85, 5.40)              # Gate 4 bore-progress heights (rock only; last stays under the soil)
TRENCH_PATH = [(-1.35, 4.45, -0.10), (-2.05, 3.55, -0.13), (-1.80, 2.80, -0.16), (-1.62, 2.25, -0.18), (-2.10, 1.95, -0.20), (-3.6, 1.40, -0.30)]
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


def _wave(x, y, ph):
    """Organic along-X undulation in [-1.25, 1.25]: two detuned swells + fbm, drifting slowly with depth."""
    return (0.62 * math.sin(2 * math.pi * x / 3.1 + ph + 0.35 * y) + 0.38 * math.sin(2 * math.pi * x / 1.65 + 2.3 * ph - 0.27 * y)
            + 0.45 * fbm(x * 0.55, y * 0.55, ph))


def ub(x, y):
    """Soil-to-limestone boundary offset (+-0.18-0.22 m), faded out far from the cut so the far plateau stays calm."""
    return 0.17 * _wave(x, y, 1.3) * max(0.0, min(1.0, (9.0 - x) / 3.0))


def snow_t(x, y):
    """Snow drift thickness on top of the soil: 0.22 m mean, +-0.2 m organic drifts, never thinner than 5 cm."""
    return max(0.05, 0.22 + 0.17 * _wave(x + 0.7, y, 4.1))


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
        pts.append((x, tz(x, y) - TERR_SOIL_T, 0))
    z0 = tz(xf, y) - TERR_SOIL_T + 0.12; z1 = ztop(y) - SOIL_T - 0.09
    for i in range(70):
        z = z0 + (z1 - z0) * i / 69
        x = face_x(y, z)
        if i == 0: x = min(x, xf + 0.25)
        pts.append((max(x, xf + 0.05), z, 1))
    xt = pts[-1][0]
    for i in range(1, 6):
        a = math.pi - (math.pi / 2) * i / 5
        pts.append((xt + 0.09 + 0.09 * math.cos(a), z1 + 0.09 * math.sin(a), 2))
    x0 = pts[-1][0]
    for i in range(1, 80):
        t = i / 79; x = x0 + (XR - x0) * t ** 1.7
        ramp = min(1.0, (x - x0) / 0.7); ramp = ramp * ramp * (3 - 2 * ramp)
        pts.append((x, ztop(y, x) - SOIL_T + ub(x, y) * ramp, 3))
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
    # ---- terrain (left of the cliff): thin soil + snow following the rock profile
    st, sb, nt, nb = [], [], [], []
    for j, (row, y) in enumerate(zip(P, Y)):
        yy_s = y - (0.004 if j == 0 else 0.0); yy_n = y - (0.008 if j == 0 else 0.0)
        a, b, c, d = [], [], [], []
        terr = [p for p in row if p[2] == 0]; face0 = [p for p in row if p[2] == 1][0]
        for x, z, _ in terr:
            surf = z + TERR_SOIL_T
            a.append((x, yy_s, surf)); b.append((x, yy_s, z - 0.04 - 0.06 * abs(fbm(x * 1.7, y * 1.7, 3.0))))   # always under the rock: no lip gap
            c.append((x, yy_n, surf + snow_t(x, y) * 0.8)); d.append((x, yy_n, surf - 0.08))
        # run the soil INTO the cliff foot (end face buried in rock): no dark wedge between ground and cliff
        xe, ze = terr[-1][0], terr[-1][1] + TERR_SOIL_T
        for dx in (0.25, 0.55):
            a.append((xe + dx, yy_s, ze)); b.append((xe + dx, yy_s, face0[1] - 0.08))
            c.append((xe + dx, yy_n, ze - 0.05)); d.append((xe + dx, yy_n, ze - 0.12))
        st.append(a); sb.append(b); nt.append(c); nb.append(d)
    out.append(_layer_solid("SOIL_Terrain", st, sb, mat_soil)); out.append(_layer_solid("SNOW_Terrain", nt, nb, mat_snow))
    # ---- plateau: soil wraps the rounded cliff corner (no gap under the cornice); its base follows the ACTUAL rock
    # polyline minus a jagged rocky tooth term, so the visible soil/limestone line undulates +-0.2 m with no voids
    st, sb, nt, nb = [], [], [], []
    for j, (row, y) in enumerate(zip(P, Y)):
        yy_s = y - (0.004 if j == 0 else 0.0); yy_n = y - (0.008 if j == 0 else 0.0)
        face = [p for p in row if p[2] == 1]; arc = [p for p in row if p[2] == 2]; plat = [p for p in row if p[2] == 3]
        xt, z1 = face[-1][0], face[-1][1]; x0 = arc[-1][0]
        rx = [xt] + [p[0] for p in arc + plat]; rz = [z1] + [p[1] for p in arc + plat]
        def rock_at(x):
            if x <= rx[0]: return rz[0]
            for k in range(1, len(rx)):
                if x <= rx[k]:
                    t = (x - rx[k - 1]) / (rx[k] - rx[k - 1]); return rz[k - 1] + (rz[k] - rz[k - 1]) * t
            return rz[-1]
        xs = [xt - 0.035] + [xt + (x0 - xt) * i / 6 for i in range(1, 7)] + [x0 + (XR - x0) * (i / 150) ** 1.6 for i in range(1, 151)]
        sedge = ztop(y, x0)
        a, b, c, d = [], [], [], []
        for x in xs:
            if x < x0:                                   # rounded soil shoulder over the rock corner
                u = (x - (xt - 0.035)) / (x0 - xt + 0.035); surf = sedge - 0.10 * (1 - u) ** 2
            else:
                surf = ztop(y, x)
            jag = 0.075 * max(0.0, fbm(x * 2.6, y * 2.6, 5.0)) + 0.035 * abs(noise.noise(Vector((x * 7.3, y * 7.3, 2.0))))
            a.append((x, yy_s, surf)); b.append((x, yy_s, min(rock_at(x), surf - 0.12) - 0.03 - jag))
            c.append((x, yy_n, surf + snow_t(x, y))); d.append((x, yy_n, surf - 0.08))
        # cornice: rounded wind-lip overhanging the corner, underside tucked back into the soil shoulder
        lips = [(0.22, 1.30, 0.07), (0.15, 1.22, 0.10), (0.08, 1.12, 0.10)]
        c = [(xt - L, yy_n, sedge - 0.10 + snow_t(xt, y) * m - 0.30 * L) for L, m, _ in lips] + c
        d = [(xt - L * 0.25, yy_n, sedge - 0.10 - dz - 0.25 * L) for L, _, dz in lips] + d
        st.append(a); sb.append(b); nt.append(c); nb.append(d)
    out.append(_layer_solid("SOIL_Plateau", st, sb, mat_soil)); out.append(_layer_solid("SNOW_Plateau", nt, nb, mat_snow))
    return out


def snow_top(x, y):
    """Top of the plateau snow (for props that should sit on the drift)."""
    return ztop(y, x) + snow_t(x, y)


# ------------------------------------------------------------------ cutters
def _rotz(a): return Matrix.Rotation(a, 3, "Z")


def mouth_frame():
    d = (MOUTH_P1 - MOUTH_P0); L = d.length; d.normalize()
    return d, L, math.atan2(d.x, d.y)


def _mouth_center():
    d, L, ang = mouth_frame(); mid = (MOUTH_P0 + MOUTH_P1) / 2; nrm = Vector((d.y, -d.x, 0.0))
    return Vector((mid.x + 0.30 * nrm.x, mid.y + 0.30 * nrm.y - 0.15, 0.95)), (1.35, L / 2 + 0.30, 1.15), ang   # roof ~2.1 m


def build_cutters(mat):
    cut = []
    def mk(name, bm):
        lay = bm.verts.layers.float.new("interior")
        for v in bm.verts: v[lay] = 1.0
        o = obj_from_bm(name, bm, "02_Cutters", mat); o.display_type = "WIRE"; o.hide_render = True
        cut.append(o); return o
    for k, (c, h) in enumerate(LOBES):            # floor_amp=0: flat shared floor (a 4 mm lobe offset broke every live EXACT boolean -> keep coplanar)
        mk(f"CUT_Chamber_{'AB'[k]}", superellipsoid(c, h, n=34, p=4.0, floor=FLOOR, amp=0.13, freq=0.9, seed=1 + k, floor_amp=0.0))
    mc, mh, ang = _mouth_center()
    mk("CUT_Mouth", superellipsoid(mc, mh, n=28, p=4.0, rot=_rotz(-ang), floor=FLOOR, amp=0.08, freq=1.2, seed=3, floor_amp=0.0))
    return cut


def flue_bore_bm(z1=None, rough=True, r_off=0.0):
    """ONE continuous cutaway bore: a 0.50 m round flue (axis FLUE_XY) swept forward to the cut plane, so the
    section shows an unbroken half-pipe from the smoke-hood top (FLUE_Z0, flared throat) through 10 ft of bedrock,
    the soil band and the snow, into the chimney cap. Chisel-rough walls (noise along the wall normal)."""
    z1 = z1 if z1 is not None else ZTOP0 + 1.4
    cx, cy, yf = FLUE_XY.x, FLUE_XY.y, -0.6
    n_arc, n_side, n_ring = 18, 9, 52
    bm = bmesh.new(); rings = []
    for k in range(n_ring):
        z = FLUE_Z0 + (z1 - FLUE_Z0) * (k / (n_ring - 1)) ** 1.15
        fl = max(0.0, 1.0 - (z - FLUE_Z0) / 0.45); r = FLUE_R + r_off + 0.17 * fl * fl      # flared throat over the hood
        pts = []
        for i in range(n_side):                                    # right wall, front -> back
            pts.append((Vector((cx + r, yf + (cy - yf) * i / n_side, z)), Vector((1, 0, 0))))
        for i in range(n_arc + 1):                                 # back half-pipe
            a = math.pi * i / n_arc; nv = Vector((math.cos(a), math.sin(a), 0))
            pts.append((Vector((cx, cy, z)) + nv * r, nv))
        for i in range(1, n_side + 1):                             # left wall, back -> front
            pts.append((Vector((cx - r, cy - (cy - yf) * i / n_side, z)), Vector((-1, 0, 0))))
        ring = []
        for p, nv in pts:
            if rough and p.y > -0.05:
                p = p + nv * (0.035 * noise.noise(p * 5.5) + 0.018 * noise.noise(p * 15.0 + Vector((4, 1, 0))))
            ring.append(bm.verts.new(p))
        rings.append(ring)
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


GROOVE = [(-0.34, 0.6), (-0.25, 0.012), (-0.18, -0.018), (-0.10, -0.042), (0.0, -0.052),
          (0.10, -0.042), (0.18, -0.018), (0.25, 0.012), (0.34, 0.6)]


def groove_dz(lat):
    """groove surface offset below ground at lateral distance lat (within the lips)."""
    p = [(a, b) for a, b in GROOVE[1:-1]]; lat = max(p[0][0], min(p[-1][0], lat))
    for (a0, b0), (a1, b1) in zip(p, p[1:]):
        if a0 <= lat <= a1: return b0 + (b1 - b0) * (lat - a0) / (a1 - a0)
    return 0.0


def wall_cross():
    """point (and param u on the last interior trench segment) 0.10 m inside the wall's outer face."""
    M, L = wall_matrix(); Mi = M.inverted()
    a, b = Vector(TRENCH_PATH[-3][:2]), Vector(TRENCH_PATH[-2][:2]); lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2; q = a.lerp(b, mid)
        if (Mi @ Vector((q.x, q.y, 0))).x > -WALL_T / 2 + 0.10: lo = mid
        else: hi = mid
    return a.lerp(b, lo), lo


def drain_path(step=0.05):
    """ONE smooth, gently winding centreline: wall crossing -> outlet -> down the slope (Catmull-Rom + soft meander)."""
    st, _ = wall_cross()
    ctrl = [Vector(TRENCH_PATH[-3][:2]), st, Vector(TRENCH_PATH[-2][:2])] + [Vector(p) for p in RUNOFF]
    ctrl.append(ctrl[-1] + (ctrl[-1] - ctrl[-2]))
    pts = []
    for i in range(1, len(ctrl) - 2):
        p0, p1, p2, p3 = ctrl[i - 1], ctrl[i], ctrl[i + 1], ctrl[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts.append(ctrl[-2])
    out, acc = [], 0.0
    for i, p in enumerate(pts):
        if i: acc += (p - pts[i - 1]).length
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); nrm = Vector((-d.y, d.x))
        w = max(0.0, min(1.0, (acc - 1.3) / 0.8))
        out.append(p + nrm * (0.07 * w * math.sin(acc * 2 * math.pi / 1.7)))
    return out


def trench_sweep(bm, pts, half=0.13, h=0.5, ext0=0.12, ext1=0.12):
    """chiselled rectangular channel as one closed sweep with mitred corners (constant 0.26 m width)."""
    pts = [Vector(p) for p in pts]
    d0 = Vector((pts[1].x - pts[0].x, pts[1].y - pts[0].y, 0)).normalized(); d1 = Vector((pts[-1].x - pts[-2].x, pts[-1].y - pts[-2].y, 0)).normalized()
    pts = [pts[0] - d0 * ext0] + pts + [pts[-1] + d1 * ext1]
    rings = []
    for i, p in enumerate(pts):
        a_ = Vector((p.x - pts[max(i - 1, 0)].x, p.y - pts[max(i - 1, 0)].y, 0)); b_ = Vector((pts[min(i + 1, len(pts) - 1)].x - p.x, pts[min(i + 1, len(pts) - 1)].y - p.y, 0))
        a_ = a_.normalized() if a_.length > 1e-6 else b_.normalized(); b_ = b_.normalized() if b_.length > 1e-6 else a_
        t = (a_ + b_).normalized(); nrm = Vector((-t.y, t.x, 0)); miter = 1.0 / max(0.5, t.dot(b_))
        rings.append([bm.verts.new(Vector((p.x, p.y, p.z)) + nrm * sx * half * miter + Vector((0, 0, dz))) for sx, dz in ((-1, 0.0), (1, 0.0), (1, h), (-1, h))])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(4): bm.faces.new((r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def groove_sweep(bm, pts, start_back=0.06):
    """soft rounded groove cutter along pts (xy); bed follows outlet_ground (mouth floor -> topsoil)."""
    pts = [Vector(p) for p in pts]; d0 = (pts[1] - pts[0]).normalized(); pts.insert(0, pts[0] - d0 * start_back)
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); nrm = Vector((-d.y, d.x, 0))
        g = outlet_ground(p.x, p.y)
        rings.append([bm.verts.new(Vector((p.x, p.y, 0)) + nrm * sx + Vector((0, 0, g + dz))) for sx, dz in GROOVE])
    m = len(GROOVE)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(m): bm.faces.new((r0[i], r0[(i + 1) % m], r1[(i + 1) % m], r1[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def outlet_ground(x, y):
    """mouth floor (FLOOR) inside the mouth line, outside topsoil surface tz() beyond it (smooth 0.3 m blend)."""
    xm = MOUTH_P0.x + (MOUTH_P1.x - MOUTH_P0.x) * max(0.0, min(1.0, y / MOUTH_P1.y))
    w = max(0.0, min(1.0, (x - (xm - 0.40)) / 0.30)); w = w * w * (3 - 2 * w)
    return FLOOR * w + tz(x, y) * (1 - w)


def outlet_groove(bm, a, b):
    a = Vector((a.x, a.y, 0)); b = Vector((b.x, b.y, 0)); d = (b - a).normalized()
    a = a - d * 0.06; b = b + d * 0.25; n = max(4, int((b - a).length / 0.08))
    prof = [(-0.30, 0.6), (-0.21, 0.012), (-0.15, -0.030), (-0.08, -0.058), (0.0, -0.065),
            (0.08, -0.058), (0.15, -0.030), (0.21, 0.012), (0.30, 0.6)]
    nrm = Vector((-d.y, d.x, 0)); rings = []
    for i in range(n + 1):
        p = a.lerp(b, i / n); g = outlet_ground(p.x, p.y)
        rings.append([bm.verts.new(p + nrm * sx + Vector((0, 0, g + dz))) for sx, dz in prof])
    m = len(prof)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(m): bm.faces.new((r0[i], r0[(i + 1) % m], r1[(i + 1) % m], r1[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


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
    mk("CUT_Flue", flue_bore_bm())
    # intake vent: under the floor from outside to the hearth front (hidden behind the cut plane)
    bm = bmesh.new(); pts = [(-3.9, 1.05, -0.30), (HX, 1.05, -0.30), (HX, 1.05, 0.06)]
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); dv = b - a
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.10, radius2=0.10, depth=dv.length + 0.2,
                              matrix=Matrix.Translation((a + b) / 2) @ dv.to_track_quat("Z", "Y").to_matrix().to_4x4())
    mk("CUT_Intake", bm)
    # drain trench: sloped channel along the left wall, exits under the window (never crosses Y=0).
    # Gate 4: the trench is chiselled in 4 bites -> partial cutters (back end first, outlet last)
    for name, segs in (("CUT_Trench_b1", (0,)), ("CUT_Trench_b2", (0, 1)), ("CUT_Trench_b3", (0, 1, 2, 3)), ("CUT_Trench", (0, 1, 2, 3, 4))):
        bm = bmesh.new()
        if name == "CUT_Trench":                                          # FINAL: the finished trench = ONE mitred sweep
            st_, u_ = wall_cross(); zw_ = TRENCH_PATH[3][2] + (TRENCH_PATH[4][2] - TRENCH_PATH[3][2]) * u_
            trench_sweep(bm, [Vector(p) for p in TRENCH_PATH[:4]] + [Vector((st_.x, st_.y, zw_))], ext1=0.10)   # deep channel ends AT the wall
            groove_sweep(bm, drain_path())
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mk(name, bm); continue
        for k, (a, b) in enumerate(zip(TRENCH_PATH, TRENCH_PATH[1:])):
            if k not in segs: continue
            a, b = Vector(a), Vector(b); dv = b - a
            if k == 4:                                                    # FINAL: the outlet beyond the wall = the same
                groove_sweep(bm, drain_path()); continue                  # soft winding groove as the topsoil runoff
            ext = 0.12 if k + 1 in segs or k == 4 else 0.02             # open end of a partial bite = clean chisel face
            mm = Matrix.Translation((a + b) / 2) @ dv.to_track_quat("Y", "Z").to_matrix().to_4x4()
            box_bm(bm, -0.13, 0.13, -dv.length / 2 - 0.12, dv.length / 2 + ext, 0.0, 0.5, matrix=mm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mk(name, bm)
    # bore stages: the flue bores UPWARD through the bedrock (rock-only partial cutters; full bore breaks the surface)
    for k, h in enumerate(FLUE_STAGES):
        mk(f"CUT_Flue_h{k+1}", flue_bore_bm(z1=h))
    # carved rock bookshelf: three stacked bays, rock ledges left between them
    for k, (x, z, w) in enumerate(NICHES):
        bm = bmesh.new(); yb = back_wall_y(x, z + 0.2)
        box_bm(bm, x - w / 2, x + w / 2, yb - 1.2, yb + 0.42, z, z + NICHE_H)
        for v in bm.verts: v.co += Vector((0.015 * noise.noise(v.co * 3), 0, 0.01 * noise.noise(v.co * 3 + Vector((3, 3, 3)))))
        mk(f"CUT_Niche_{k+1}", bm)
    # ceiling fissures: hairline at f1 ("CrackThin"), torn open on "cracks" ("Crack"); recessed INSIDE the ceiling
    for nm, wf in (("CUT_Crack", 1.0), ("CUT_CrackThin", 0.30)):
        rnd = random.Random(12)
        for k, (x0, zb) in enumerate(((-1.35, 2.60), (-0.55, 2.78), (0.25, 2.80), (1.05, 2.62))):
            M = 7; zz = [zb - 0.30 + 0.95 * i / (M - 1) for i in range(M)]
            jit = [rnd.uniform(-0.08, 0.08) for _ in range(M)]
            bm = bmesh.new(); rr = []
            for si in range(11):
                y = 0.55 + 2.9 * si / 10; dx = x0 + 0.28 * math.sin(si * 0.9 + k * 1.7) + rnd.uniform(-0.04, 0.04)
                left, right = [], []
                for i, z in enumerate(zz):
                    w = max(0.004, 0.06 * wf * (1 - i / (M - 1)) ** 1.3) * (0.35 if si in (0, 10) else 1.0)
                    cx = dx + jit[i] + 0.05 * math.sin(i * 2.1 + si)
                    left.append(bm.verts.new((cx - w, y, z))); right.append(bm.verts.new((cx + w, y, z)))
                rr.append(left + right[::-1])
            n = len(rr[0])
            for r0, r1 in zip(rr, rr[1:]):
                for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
            bm.faces.new(rr[0][::-1]); bm.faces.new(rr[-1])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mk(f"{nm}_{k+1}", bm)
    return res


def add_live_booleans(target, cutters, prefix="LIVE"):
    for c in cutters:
        m = target.modifiers.new(f"{prefix}_{c.name}", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c
        m.use_self = c.name.startswith(("CUT_Trench", "CUT_Intake", "CUT_Flue")); m.use_hole_tolerant = True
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
def _piece(name, bm, cname, mat, bevel=0.015, segs=2):
    """bmesh -> object with its origin at the piece centre (so it can drop / scale / rotate in place)."""
    c = sum((v.co for v in bm.verts), Vector()) / max(len(bm.verts), 1)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
    o = obj_from_bm(name, bm, cname, mat); o.location = c
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = bevel; bv.segments = segs; bv.limit_method = "ANGLE"
    return o


def build_arch(mat):
    """Gate 4: every voussoir and pier block is its own object (ARCH_<rib>_P<L|R><n> piers, ARCH_<rib>_V<nn>
    voussoirs; V07 = keystone). Returns {rib: {"piers": {L:[...], R:[...]}, "vous": [...]}}."""
    out = {}
    for idx, (yc, x0, a_in, z0) in enumerate(((0.95, -0.27, 1.83, 0.95), (3.55, -0.85, 1.18, 0.95))):
        rnd = random.Random(11 + idx)
        th, n = 0.32, 15
        b_in = CROWN - 0.30 - z0 - 0.02
        vous = []
        for k in range(n):
            t0, t1 = math.pi * k / n + 0.006, math.pi * (k + 1) / n - 0.006
            jy = rnd.uniform(-0.03, 0.03); jo = rnd.uniform(-0.02, 0.025)
            def P(t, outer, y):
                aa, bb = (a_in + th + jo, b_in + th + jo) if outer else (a_in, b_in)
                return Vector((x0 - aa * math.cos(t), y, z0 + bb * math.sin(t)))
            y0, y1 = yc - 0.21 + jy, yc + 0.21 + jy
            bm = bmesh.new()
            vs = [bm.verts.new(P(t0, 0, y0)), bm.verts.new(P(t1, 0, y0)), bm.verts.new(P(t1, 1, y0)), bm.verts.new(P(t0, 1, y0)),
                  bm.verts.new(P(t0, 0, y1)), bm.verts.new(P(t1, 0, y1)), bm.verts.new(P(t1, 1, y1)), bm.verts.new(P(t0, 1, y1))]
            for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                bm.faces.new([vs[i] for i in f])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            vous.append(_piece(f"ARCH_{idx+1}_V{k:02d}", bm, "03_Build", mat))
        piers = {}
        for side, tag in ((-1, "L"), (1, "R")):
            xa = x0 + side * (a_in + th / 2); zz = 0.0; piers[tag] = []
            while zz < z0 - 0.01:
                h = min(0.30 + rnd.uniform(-0.04, 0.05), z0 - zz); w = th + rnd.uniform(0.0, 0.06)
                bm = bmesh.new()
                box_bm(bm, xa - w / 2, xa + w / 2, yc - 0.22 + rnd.uniform(-0.02, 0.02), yc + 0.22, zz + 0.006, zz + h - 0.006)
                piers[tag].append(_piece(f"ARCH_{idx+1}_P{tag}{len(piers[tag])}", bm, "03_Build", mat))
                zz += h
        out[idx + 1] = {"piers": piers, "vous": vous}
    return out


# ------------------------------------------------------------------ mouth wall, door, window (window +60 % area)
def wall_matrix():
    d, L, ang = mouth_frame()
    p0 = MOUTH_P0 + Vector((d.y, -d.x)) * 0.19          # outer face flush with the mouth line; inner face meets the arch pier
    return Matrix.Translation((p0.x, p0.y, 0.0)) @ Matrix.Rotation(-ang, 4, "Z"), L


DOOR_S, WIN_S, WIN_Z = (0.62, 1.52), (1.80, 2.58), (0.86, 1.78)        # approved door beat position (camera locked)
SEAL_H = 3.45                                                          # masonry carried up into the mouth roof rock
DOOR_H, WALL_T, WALL_H = 2.00, 0.38, 2.75                             # slimmer masonry: sits flush BESIDE the ARCH_1 pier


def clip_front(bm, y0=0.003):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y0, 0), plane_no=(0, -1, 0), clear_outer=True)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges: bmesh.ops.holes_fill(bm, edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


COURSE_H = 0.295


def build_wall(mat_stone, mat_oak, mat_iron, mat_glass, mat_lintel):
    """Gate 4 build-on parts: WALL_C<nn> masonry courses (bottom-up), WALL_Lintel_* pieces, DOOR_Oak hinged at its
    jamb (origin on the hinge axis, local Z), DOOR_Frame (static jambs), WINDOW_Frame (origin at the window centre,
    glass parented) so it can seat into the opening from outside."""
    M, L = wall_matrix(); obs = {"courses": []}
    t0, t1 = -WALL_T / 2, WALL_T / 2
    boxes = [(-0.4, DOOR_S[0], -0.2, WALL_H), (DOOR_S[0], DOOR_S[1], DOOR_H + 0.22, WALL_H),
             (DOOR_S[1], WIN_S[0], -0.2, WALL_H), (WIN_S[0], WIN_S[1], -0.2, WIN_Z[0]),
             (WIN_S[0], WIN_S[1], WIN_Z[1] + 0.06, WALL_H), (WIN_S[1], L + 0.42, -0.2, WALL_H)]
    boxes = [(t0, t1) + b for b in boxes]
    # FINAL seal (separate WALL_Seal pieces, laid with the matching course): return wall from the wall's back end out
    # to the cliff rock (the mouth void wrapped round the wall end) + the back section carried up into the roof rock
    seal = [(-1.12, t1, 3.12, 3.37, -0.2, SEAL_H), (t0, t1, 2.45, L + 0.42, WALL_H, SEAL_H)]   # ends AT the rock line
    zc, k = -0.2, 0
    while zc < SEAL_H - 0.01:
        z1 = min(zc + COURSE_H, SEAL_H)
        for kind, bl in (("C", boxes), ("Seal", seal)):
            bm = bmesh.new(); any_ = False
            for ta, tb, s0, s1, b0, b1 in bl:
                lo, hi = max(b0, zc + 0.004), min(b1, z1 - 0.004)
                if hi - lo > 0.01:
                    box_bm(bm, ta, tb, s0, s1, lo, hi); any_ = True
            if any_:
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
                bm.transform(M); clip_front(bm)
                obs["courses"].append(_piece(f"WALL_{kind}{k:02d}", bm, "03_Build", mat_stone, bevel=0.012))
            else: bm.free()
        k += 1; zc = z1
    lint = {}
    for nm, (a0, a1, b0, b1, c0, c1) in (("Door", (t0 - 0.02, t1 + 0.02, DOOR_S[0] - 0.18, DOOR_S[1] + 0.18, DOOR_H, DOOR_H + 0.22)),
                                         ("Sill", (t0 - 0.03, t1 + 0.06, WIN_S[0] - 0.07, WIN_S[1] + 0.07, WIN_Z[0] - 0.08, WIN_Z[0])),
                                         ("Win", (t0 - 0.02, t1 + 0.02, WIN_S[0] - 0.12, WIN_S[1] + 0.12, WIN_Z[1] + 0.06, WIN_Z[1] + 0.26))):
        bm = bmesh.new(); box_bm(bm, a0, a1, b0, b1, c0, c1); bm.transform(M)
        lint[nm] = _piece(f"WALL_Lintel_{nm}", bm, "03_Build", mat_lintel, bevel=0.01)
    obs["lintels"] = lint
    # door: leaf built relative to the hinge (t=0.04, s=DOOR_S[0]); jamb posts static
    H = Vector((0.0, DOOR_S[0], 0.0))                  # hinge on the wall's centre plane: leaf closes FLUSH in the wall
    bm = bmesh.new(); nb = 6; dw = (DOOR_S[1] - DOOR_S[0] - 0.01) / nb
    for i in range(nb):
        s_ = DOOR_S[0] + 0.005 + i * dw
        box_bm(bm, -0.045, 0.045, s_ + 0.002, s_ + dw - 0.002, 0.005, DOOR_H - 0.005)
    for zz in (0.32, 1.0, 1.66):
        box_bm(bm, 0.045, 0.07, DOOR_S[0] + 0.07, DOOR_S[1] - 0.07, zz, zz + 0.13)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-H)
    door = obj_from_bm("DOOR_Oak", bm, "03_Build", mat_oak); door.matrix_world = M @ Matrix.Translation(H)
    bv = door.modifiers.new("bevel", "BEVEL"); bv.width = 0.006; bv.segments = 1
    bm = bmesh.new()
    for zz in (0.36, 1.04, 1.70):
        box_bm(bm, -0.058, -0.045, DOOR_S[0] + 0.05, DOOR_S[0] + 0.55, zz, zz + 0.05)      # strap hinges on the OUTER face
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.045, radius2=0.045, depth=0.03,
                          matrix=Matrix.Translation((0.085, DOOR_S[1] - 0.16, 1.02)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=-H)
    iron = obj_from_bm("DOOR_Iron", bm, "03_Build", mat_iron); iron.parent = door; iron.matrix_parent_inverse.identity()
    bm = bmesh.new()
    for s0, s1 in ((DOOR_S[0] - 0.07, DOOR_S[0]), (DOOR_S[1], DOOR_S[1] + 0.07)):
        box_bm(bm, -WALL_T / 2 - 0.005, WALL_T / 2 + 0.005, s0, s1, 0.0, DOOR_H)  # full-depth jambs (5 mm proud: no z-fight)
    bm.transform(M); frame = _piece("DOOR_Frame", bm, "03_Build", mat_oak, bevel=0.006, segs=1)
    obs.update(door=door, door_iron=iron, door_frame=frame)
    # mullioned window: deep reveal, oak frame + cross mullion/transom (4 lights), frosty double glazing
    Wc = Vector((-0.155, (WIN_S[0] + WIN_S[1]) / 2, (WIN_Z[0] + WIN_Z[1]) / 2))
    bm = bmesh.new(); fr = 0.06; tw0, tw1 = -0.20, -0.11
    box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[0] + fr, WIN_Z[0], WIN_Z[1]); box_bm(bm, tw0, tw1, WIN_S[1] - fr, WIN_S[1], WIN_Z[0], WIN_Z[1])
    box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[1], WIN_Z[0], WIN_Z[0] + fr); box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[1], WIN_Z[1] - fr, WIN_Z[1])
    sm = (WIN_S[0] + WIN_S[1]) / 2; zm = (WIN_Z[0] + WIN_Z[1]) / 2
    box_bm(bm, tw0 - 0.005, tw1, sm - 0.028, sm + 0.028, WIN_Z[0], WIN_Z[1])
    box_bm(bm, tw0 - 0.005, tw1, WIN_S[0], WIN_S[1], zm - 0.028, zm + 0.028)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-Wc)
    wf = obj_from_bm("WINDOW_Frame", bm, "03_Build", mat_oak); wf.matrix_world = M @ Matrix.Translation(Wc)
    bm = bmesh.new()
    for g in (-0.178, -0.146):
        box_bm(bm, g, g + 0.006, WIN_S[0] + fr, WIN_S[1] - fr, WIN_Z[0] + fr, WIN_Z[1] - fr)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-Wc)
    wg = obj_from_bm("WINDOW_Glass", bm, "03_Build", mat_glass); wg.parent = wf; wg.matrix_parent_inverse.identity()
    obs.update(window=wf, glass=wg)
    return obs


# ------------------------------------------------------------------ recessed hearth (back wall, centre-right)
def build_hearth(mat_stone, mat_oak, mat_iron, mat_char):
    """Gate 4: HEARTH_Stone_<nn> blocks (laid in order), HEARTH_Mantel, HEARTH_Iron (crane + firedogs),
    HEARTH_Grate (intake grate on the apron), HEARTH_VentHole (dark duct mouth), HEARTH_Hatch (iron cover that
    slides off on 'intake')."""
    obs = {"stones": []}; y0 = HY - 0.20
    blocks = [(HX - 0.80, HX + 0.80, y0 - 0.45, HY + 0.62, -0.02, 0.14),     # apron + firebox floor
              (HX - 0.66, HX - 0.44, y0, HY + 0.60, 0.14, 1.18), (HX + 0.44, HX + 0.66, y0, HY + 0.60, 0.14, 1.18),   # jambs
              (HX - 0.46, HX + 0.46, HY + 0.42, HY + 0.62, 0.14, 1.30),       # fireback
              (HX - 0.70, HX + 0.70, y0, HY + 0.60, 1.18, 1.36),              # lintel course
              (HX - 0.60, HX - 0.40, y0 + 0.05, HY + 0.62, 1.36, 1.62), (HX + 0.40, HX + 0.60, y0 + 0.05, HY + 0.62, 1.36, 1.62)]  # hood cheeks
    for k, bx in enumerate(blocks):
        bm = bmesh.new(); box_bm(bm, *bx)
        if k == 0:                                     # duct mouth cut-out under the grate (dark hole reads as a vent)
            pass
        obs["stones"].append(_piece(f"HEARTH_Stone_{k:02d}", bm, "03_Build", mat_stone, bevel=0.012))
    bm = bmesh.new(); box_bm(bm, HX - 0.82, HX + 0.82, y0 - 0.10, y0 + 0.16, 1.36, 1.48)
    obs["mantel"] = _piece("HEARTH_Mantel", bm, "03_Build", mat_oak, bevel=0.012)
    bm = bmesh.new()
    box_bm(bm, HX - 0.45, HX + 0.45, HY + 0.10, HY + 0.13, 1.02, 1.05)
    for dx in (-0.25, 0.25):
        box_bm(bm, HX + dx - 0.015, HX + dx + 0.015, HY - 0.05, HY + 0.35, 0.14, 0.17)
        box_bm(bm, HX + dx - 0.015, HX + dx + 0.015, HY - 0.06, HY - 0.03, 0.14, 0.30)
    obs["iron"] = obj_from_bm("HEARTH_Iron", bm, "03_Build", mat_iron)
    gx0, gx1, gy0, gy1 = HX - 0.31, HX + 0.31, y0 - 0.44, y0 - 0.30
    bm = bmesh.new()
    for k in range(7): box_bm(bm, HX - 0.30 + k * 0.1, HX - 0.285 + k * 0.1, gy0, gy1, 0.140, 0.150)
    box_bm(bm, gx0, gx1, gy0 - 0.012, gy0, 0.140, 0.150); box_bm(bm, gx0, gx1, gy1, gy1 + 0.012, 0.140, 0.150)
    obs["grate"] = obj_from_bm("HEARTH_Grate", bm, "03_Build", mat_iron)
    bm = bmesh.new(); box_bm(bm, gx0 + 0.005, gx1 - 0.005, gy0 + 0.004, gy1 - 0.004, 0.1405, 0.1408)
    obs["vent"] = obj_from_bm("HEARTH_VentHole", bm, "03_Build", C.flat_mat("M_VentDark", (0.03, 0.03, 0.03), rough=0.9))
    bm = bmesh.new(); box_bm(bm, gx0 - 0.02, gx1 + 0.02, gy0 - 0.03, gy1 + 0.03, 0.150, 0.166)
    obs["hatch"] = _piece("HEARTH_Hatch", bm, "03_Build", mat_iron, bevel=0.003, segs=1)
    return obs


def build_chimney_cap(mat_stone):
    """Stone chimney stack on the snowy plateau: the round 0.50 m flue continues straight through it, and the same
    cutaway bore (smooth version) opens its front so the section reads hood -> rock -> soil -> snow -> cap unbroken."""
    cx, cy = FLUE_XY; z0 = ztop(cy, cx) - 0.50; ht = snow_t(cx, cy) + 1.15        # base sunk through the soil band
    bm = bmesh.new(); rings = []
    for s, z in ((0.46, z0), (0.46, z0 + ht), (0.54, z0 + ht), (0.54, z0 + ht + 0.11)):   # ONE manifold stack + capstone
        rings.append([bm.verts.new((cx + sx * s, cy + sy * s, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(4): bm.faces.new((r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm("CHIMNEY_Cap", bm, "03_Build", mat_stone)
    # bore lined 5 cm INSIDE the rough rock/soil/snow bore: cap stone hides every snow/soil sliver under the cap
    slot = obj_from_bm("_tmp_capslot", flue_bore_bm(z1=z0 + ht + 0.6, rough=False, r_off=-0.05), "02_Cutters", None)
    C.apply_boolean(o, [slot])
    bpy.data.objects.remove(slot, do_unlink=True)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


# ------------------------------------------------------------------ floor: honey-oak boards wall to wall + woven rug
def trench_x(y):
    pts = [(4.45, -1.35), (3.55, -2.05), (2.80, -1.80), (2.25, -1.62), (1.95, -2.10)]
    for (ya, xa), (yb, xb) in zip(pts, pts[1:]):
        if yb <= y <= ya: return xa + (xb - xa) * (ya - y) / (ya - yb)
    return None


def gravel_gn(name="GN_Gravel"):
    """Crushed-gravel bed: points on the floor footprint, instanced pebbles; input 'Reveal' (x threshold) spreads it."""
    ng = bpy.data.node_groups.get(name)
    if ng: bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    rv = ng.interface.new_socket("Reveal", in_out="INPUT", socket_type="NodeSocketFloat"); rv.default_value = 9.0
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    dp = N.new("GeometryNodeDistributePointsOnFaces"); dp.inputs["Density"].default_value = 420.0; dp.inputs["Seed"].default_value = 7
    Lk(gi.outputs[0], dp.inputs["Mesh"])
    pos = N.new("GeometryNodeInputPosition"); sp = N.new("ShaderNodeSeparateXYZ"); Lk(pos.outputs[0], sp.inputs[0])
    gt = N.new("FunctionNodeCompare"); gt.data_type = "FLOAT"; gt.operation = "GREATER_THAN"
    Lk(sp.outputs[0], gt.inputs[0]); Lk(gi.outputs[1], gt.inputs[1])
    dl = N.new("GeometryNodeDeleteGeometry"); Lk(dp.outputs["Points"], dl.inputs["Geometry"]); Lk(gt.outputs[0], dl.inputs["Selection"])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1.0; ico.inputs["Subdivisions"].default_value = 1
    ip = N.new("GeometryNodeInstanceOnPoints"); Lk(dl.outputs[0], ip.inputs["Points"]); Lk(ico.outputs[0], ip.inputs["Instance"])
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT_VECTOR"
    next(x for x in rs.inputs if x.name == "Min" and x.type == "VECTOR").default_value = (0.012, 0.010, 0.007)
    next(x for x in rs.inputs if x.name == "Max" and x.type == "VECTOR").default_value = (0.030, 0.024, 0.016)
    Lk(next(x for x in rs.outputs if x.type == "VECTOR"), ip.inputs["Scale"])
    rr = N.new("FunctionNodeRandomValue"); rr.data_type = "FLOAT_VECTOR"; rr.inputs["Seed"].default_value = 3
    next(x for x in rr.inputs if x.name == "Max" and x.type == "VECTOR").default_value = (6.28, 6.28, 6.28)
    Lk(next(x for x in rr.outputs if x.type == "VECTOR"), ip.inputs["Rotation"])
    sm = N.new("GeometryNodeSetMaterial")
    m = bpy.data.materials.get("M_Gravel")
    if m is None:
        m, nt, bsdf = C.new_mat("M_Gravel"); g = C.NB(nt)
        tc = g.n("ShaderNodeTexCoord"); nz = g.n("ShaderNodeTexNoise", Scale=60.0); nz.inputs["Detail"].default_value = 2
        g.l(tc.outputs["Object"], nz.inputs["Vector"])
        g.l(g.ramp(nz.outputs[0], [(0.35, (0.16, 0.15, 0.14)), (0.65, (0.36, 0.34, 0.31))]), bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.85
    sm.inputs["Material"].default_value = m
    Lk(ip.outputs[0], sm.inputs[0]); Lk(sm.outputs[0], go.inputs[0])
    return ng, rv.identifier


def build_floor(mat_boards, mat_rug):
    """Gate 4: FLOOR_P<nnn> individual planks (snap down plank by plank), FLOOR_Gravel bed (GN, 'Reveal' sweep),
    RUG_Wool with its origin on the back (hearth-side) edge for the unroll + RUG_Roll log."""
    obs = {"planks": []}; rnd = random.Random(5); pw = 0.18; y = 0.004
    hearth_front = HY - 0.20 - 0.45
    gb = bmesh.new(); row = 0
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
            if b - a > 0.05: box_bm(gb, a, b, y, y + pw, 0.0, 0.004)
            while x < b - 0.12:
                ln = min(rnd.uniform(1.0, 2.0), b - x)
                bm = bmesh.new()
                box_bm(bm, x + 0.003, x + ln - 0.003, y + 0.003, y + pw - 0.003, 0.045, 0.085 + rnd.uniform(-0.002, 0.002))
                o = _piece(f"FLOOR_P{len(obs['planks']):03d}", bm, "03_Build", mat_boards, bevel=0.004, segs=1)
                o["row"] = row; obs["planks"].append(o)
                x += ln
        y += pw; row += 1
    gfloor = obj_from_bm("FLOOR_Gravel", gb, "03_Build", None)
    ng, ident = gravel_gn(); md = gfloor.modifiers.new("gravel", "NODES"); md.node_group = ng
    gfloor["reveal_socket"] = ident; obs["gravel"] = gfloor
    # rug: origin on the back edge (y = ry1) so scale-Y unrolls it toward the camera
    rx0, rx1, ry0, ry1 = HX - 0.85, HX + 0.85, 0.08, HY - 0.70
    gx, gy = 24, 12; bm = bmesh.new()
    vs = [[bm.verts.new((rx0 + (rx1 - rx0) * i / gx - HX, ry0 + (ry1 - ry0) * j / gy - ry1, 0.095 + 0.004 * noise.noise(Vector((i * 0.7, j * 0.7, 0)))))
           for i in range(gx + 1)] for j in range(gy + 1)]
    for j in range(gy):
        for i in range(gx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    rug = obj_from_bm("RUG_Wool", bm, "04_Props", mat_rug, smooth=True); rug.location = (HX, ry1, 0.0)
    sol = rug.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.014; sol.offset = 1.0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=1.0, radius2=1.0, depth=rx1 - rx0,
                          matrix=Matrix.Rotation(math.pi / 2, 4, "Y"))
    roll = obj_from_bm("RUG_Roll", bm, "04_Props", mat_rug, smooth=True)
    obs.update(rug=rug, roll=roll, rug_y=(ry0, ry1))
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


def split_asset(A, key):
    """single-rock collections (origin = piece bbox centre) from a multi-rock PH set, with size/min like cv_assets."""
    src = A.get(key); out = []
    if not src: return out
    for so in sorted([o for o in src.all_objects if o.type == "MESH"], key=lambda o: o.name):
        cn = "ASTP_" + so.name; c = bpy.data.collections.get(cn) or bpy.data.collections.new(cn)
        if so.name not in c.objects: c.objects.link(so)
        vs = [so.matrix_world @ v.co for v in so.data.vertices]
        lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
        c.instance_offset = (lo + hi) / 2; c["size"] = tuple(hi - lo); c["min"] = tuple(lo - (lo + hi) / 2)
        c.use_fake_user = True; out.append(c)
    return out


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
        if x >= xc(y) + 1.3 and not (HX - 1.4 < x < HX + 1.4 and y < 3.6): plat.append((x, y))
    placed = []
    for x, y in [p for pair in zip(slope, plat) for p in pair]:
        if any((x - a) ** 2 + (y - b) ** 2 < (2.2 if y < 10 else 3.0) ** 2 for a, b in placed): continue
        placed.append((x, y))
        if not trees: break
        t = rnd.choice(trees); sz, mn = asset_size(t)
        h = rnd.uniform(5.5, 9.0) * (1.0 if y > 4 else 0.75); s = h / max(sz.z, 1e-3)
        inst(t, f"PINE_{n:03d}", "05_Foliage", (x, y, ground(x, y) - mn.z * s - 0.06), rnd.uniform(0, 6.28), s); n += 1   # trunk seated in the soil
        if len(placed) >= 12: break
    for k, (x, y, h) in enumerate(((-8.6, 0.9, 6.8), (-10.2, 2.3, 7.6), (-9.3, 3.9, 6.2), (-11.4, 1.0, 8.0))):
        if not trees: break
        t = trees[k % len(trees)]; sz, mn = asset_size(t); s = h / max(sz.z, 1e-3)
        inst(t, f"PINE_BG_{k}", "05_Foliage", (x, y, tz(x, y) - mn.z * s - 0.08), rnd.uniform(0, 6.28), s)
    for k, (x, y, w) in enumerate(((-6.9, 0.55, 0.9), (-7.7, 1.9, 1.1), (-8.4, 0.35, 0.8))):
        rk = split_asset(A, "rock_moss_set_02")
        if not rk: break
        a = rk[k % len(rk)]; sz, mn = asset_size(a); s = w / max(sz.x, sz.y, 1e-3)
        inst(a, f"ROCK_BG_{k}", "05_Foliage", (x, y, tz(x, y) - mn.z * s * 0.55), rnd.uniform(0, 6.28), s)
    if "stone_01" in A:
        st = A["stone_01"]; sz, mn = asset_size(st)
        for k, x in enumerate((-2.5, -0.9, 2.4, 4.0, -5.0, -7.0)):
            y = rnd.uniform(0.5, 1.4); s = rnd.uniform(0.25, 0.5) / max(sz.x, 1e-3)
            if HX - 0.6 < x < HX + 0.6: continue          # keep the flue bore's snow trench clean
            gz = ground(x, y) - 0.03                    # mossy rocks sit IN the forest floor (no snow layer any more)
            inst(st, f"STONE_Edge_{k}", "05_Foliage", (x, y, gz), rnd.uniform(0, 6.28), s)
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
             ("tea_set_01", SHELF_X - 0.02, NICHES[1][1], 0.42, 0.12), ("wooden_bowl_01", SHELF_X + 0.38, NICHES[1][1], 0.20, 0.0),
             ("brass_diya_lantern", SHELF_X - 0.20, NICHES[2][1], 0.30, 0.0), ("wooden_candlestick", SHELF_X + 0.25, NICHES[2][1], 0.20, 0.0)]
    for k, (aid, x, z, size, rz) in enumerate(items):
        if aid not in A: continue
        a = A[aid]; sz, mn = asset_size(a); s = min(size / max(sz.x, sz.y, 1e-3), (NICHE_H - 0.05) / max(sz.z, 1e-3))
        y = yb(z)
        inst(a, f"SHELF_{k}_{aid}", "04_Props", (x - (mn.x + sz.x / 2) * s, y - (mn.y + sz.y / 2) * s, z + 0.002 - mn.z * s), rz, s)
    # loose ceiling slabs (hook)
    slabs = []; rnd = random.Random(4)
    pieces = split_asset(A, "namaqualand_rocks_01")
    # (x, y, width m, thickness m, piece) -- SLAB_0 = hero slab, dead-centre and nearest the cut face
    for k, (x, y, w, th, pi) in enumerate(((-0.30, 0.95, 1.20, 0.50, 0), (-1.30, 1.55, 0.82, 0.40, 3), (0.80, 1.30, 0.86, 0.40, 1),
                                             (-0.80, 2.35, 0.74, 0.36, 2), (0.30, 2.30, 0.68, 0.34, 3))):
        if not pieces: break
        a = pieces[pi % len(pieces)]; sz, mn = asset_size(a); s = w / max(sz.x, sz.y, 1e-3)
        slabs.append(inst(a, f"SLAB_{k}", "04_Props", (x, y, 2.6), 0, (s, s, th / max(sz.z, 1e-3)),
                          rot=(rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0, 6.28))))
    out["slabs"] = slabs
    out["splinter_src"] = pieces
    return out


def heal_interior(ob):
    """Last modifier on the rock: EXACT live booleans give their new intersection vertices interior=0, which drew
    pale 'snow' seams along the trench / floor joins. Re-derive: interior = max(interior, 1.6 * blur(interior))."""
    ng = bpy.data.node_groups.get("GN_HealInterior") or bpy.data.node_groups.new("GN_HealInterior", "GeometryNodeTree")
    ng.nodes.clear()
    if not ng.interface.items_tree:
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    na = N.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; na.inputs["Name"].default_value = "interior"
    bl = N.new("GeometryNodeBlurAttribute"); bl.data_type = "FLOAT"; bl.inputs["Iterations"].default_value = 2
    L.new(na.outputs["Attribute"], bl.inputs["Value"])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.6; mu.use_clamp = True
    L.new(bl.outputs["Value"], mu.inputs[0])
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(na.outputs["Attribute"], mx.inputs[0]); L.new(mu.outputs[0], mx.inputs[1])
    st = N.new("GeometryNodeStoreNamedAttribute"); st.data_type = "FLOAT"; st.domain = "POINT"; st.inputs["Name"].default_value = "interior"
    L.new(gi.outputs[0], st.inputs["Geometry"]); L.new(mx.outputs[0], st.inputs["Value"]); L.new(st.outputs["Geometry"], go.inputs[0])
    m = ob.modifiers.new("HEAL_Interior", "NODES"); m.node_group = ng
    return m



def niche_plugs(mat):
    """Rock plugs exactly filling each carved shelf bay (same noise as the cutters) so the bays can be CARVED OPEN
    smoothly (plug depth scales to 0 toward the back) instead of popping in with the mesh-stage swap."""
    out = []
    for k, (x, z, w) in enumerate(NICHES):
        bm = bmesh.new(); yb = back_wall_y(x, z + 0.2)
        box_bm(bm, x - w / 2, x + w / 2, yb - 0.03, yb + 0.42, z, z + NICHE_H)
        for v in bm.verts: v.co += Vector((0.015 * noise.noise(v.co * 3), 0, 0.01 * noise.noise(v.co * 3 + Vector((3, 3, 3)))))
        lay = bm.verts.layers.float.new("interior")
        for v in bm.verts: v[lay] = 1.0
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, -(yb + 0.42), 0)))
        o = obj_from_bm(f"NICHE_Plug_{k+1}", bm, "03_Build", mat); o.location = (0, yb + 0.42, 0)   # origin on the back face
        out.append(o)
    return out


def runoff_cutter():
    """Soft winding damp-earth groove for the water leaving the mouth (same sweep as the rock outlet groove)."""
    bm = bmesh.new(); groove_sweep(bm, drain_path())
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm("CUT_Runoff", bm, "02_Cutters", None)
