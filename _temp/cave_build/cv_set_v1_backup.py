"""Cave set: limestone cliff mass (single closed profile-swept solid, cut face at Y=0), snow caps, cutters,
stone arch ribs, mortared mouth wall + oak door + recessed double-pane window, hearth/chimney breast, floor, props,
foliage. All geometry via bpy.data/bmesh. Units: metres. +Y = into the scene, Y=0 = cutaway plane."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise
import cv_common as C
from cv_common import coll, link, obj_from_bm, box_bm, superellipsoid, NB

YB, XL, XR, ZB = 34.0, -22.0, 16.0, -6.0
FLOOR = 0.0
CEIL_T = 3.048                                   # 10 ft of bedrock above the chamber crown
CH_C, CH_H = Vector((-0.15, 1.90, 1.20)), (2.10, 2.90, 1.75)   # chamber superellipsoid
CROWN = CH_C.z + CH_H[2]                         # 2.95
ZTOP0 = CROWN + CEIL_T                           # ~6.0 cliff top above the chamber
MOUTH_P0, MOUTH_P1 = Vector((-3.30, 0.0)), Vector((-2.00, 2.60))
FLUE_XY, FLUE_R = Vector((0.25, 0.12)), 0.26
SNOW_T = 0.15
NICHES = ((-1.62, 1.00, 0.66), (-1.62, 1.50, 0.66), (-1.62, 2.00, 0.66))   # carved shelves: left back wall (clear of the breast, inside the UI-safe zone)


# ------------------------------------------------------------------ analytic landscape
def _cr(p0, p1, p2, p3, t):
    return 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)

_CLIFF = [(-6, -4.6), (0.0, -3.30), (2.6, -2.00), (3.5, -2.95), (5.0, -3.55), (12.0, -3.90), (22.0, -3.2), (34.0, -2.0), (40, -1.4)]


def xc(y):
    """Plan position of the cliff face foot (rock is at x > xc)."""
    P = _CLIFF
    for i in range(1, len(P) - 2):
        if P[i][0] <= y <= P[i + 1][0]:
            t = (y - P[i][0]) / (P[i + 1][0] - P[i][0])
            return _cr(P[i - 1][1], P[i][1], P[i + 1][1], P[i + 2][1], t)
    return P[1][1] if y < P[1][0] else P[-2][1]


def fbm(x, y, z=0.0, o=4):
    return noise.fractal(Vector((x, y, z)), 0.6, 2.1, o, noise_basis="PERLIN_ORIGINAL")


def ztop(y, x=None):
    z = ZTOP0 + (0.0 if y < 9 else 0.19 * (y - 9) ** 1.08)
    if x is not None:
        z += 0.12 * fbm(x * 0.35, y * 0.35, 4.0) * min(1.0, max(0.0, (x - xc(y)) / 1.2))
    return z


def tz(x, y):
    """Terrain height left of the cliff."""
    d = max(0.0, xc(y) - 0.35 - x)
    rise = 0.10 * max(0.0, y - 5.0) ** 1.15
    return -0.08 - 0.085 * d - 0.0035 * d * d + rise + 0.30 * fbm(x * 0.2, y * 0.2, 1.0) * min(1.0, d / 3.0)


def face_x(y, z):
    ledge = 0.07 * math.sin(z / 0.78 * 2 * math.pi + 1.5 * fbm(y * 0.3, z * 0.2, 7.0))
    return xc(y) + 0.04 * max(0.0, z) + 0.20 * fbm(y * 0.7, z * 0.6, 2.0) + ledge


def profile(y):
    pts = []                                     # (x, z, segment)  segment: 0 terrain, 1 face, 2 top
    xf = xc(y) - 0.35
    NT = 56
    for i in range(NT):
        t = i / (NT - 1); x = xf - (xf - XL) * (1 - t) ** 1.8
        pts.append((x, tz(x, y), 0))
    z0 = tz(xf, y) + 0.12; z1 = ztop(y) - 0.40
    NF = 66
    for i in range(NF):
        z = z0 + (z1 - z0) * i / (NF - 1)
        x = face_x(y, z)
        if i == 0: x = min(x, xf + 0.25)
        pts.append((max(x, xf + 0.05), z, 1))
    xt = pts[-1][0]
    for i in range(1, 7):                        # rounded top edge
        a = math.pi - (math.pi / 2) * i / 6
        pts.append((xt + 0.40 + 0.40 * math.cos(a), z1 + 0.40 * math.sin(a), 2))
    x0 = pts[-1][0]; NP = 52
    for i in range(1, NP):
        t = i / (NP - 1); x = x0 + (XR - x0) * t ** 1.7
        pts.append((x, ztop(y, x), 2))
    return pts


def y_rows(n=84):
    return [YB * (j / (n - 1)) ** 1.65 for j in range(n)]


# ------------------------------------------------------------------ rock mass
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
    bm.faces.new([BL[0]] + V[0] + [BR[0]][::-1])                       # front cap (cut face)
    bm.faces.new(([BL[-1]] + V[-1] + [BR[-1]])[::-1])                  # back cap
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = obj_from_bm("Earth_Cutaway_Block", bm, "01_Terrain", mat, smooth=True)
    return ob, P, Y


def build_snow(mat, P, Y):
    """Snow layers riding on terrain + plateau (closed solids; cornice lip over the cliff edge)."""
    out = []
    for seg, name in ((0, "SNOW_Terrain"), (2, "SNOW_Plateau")):
        bm = bmesh.new(); rows_t, rows_b = [], []
        for j, (row, y) in enumerate(zip(P, Y)):
            pts = [p for p in row if p[2] == seg]
            if seg == 2: pts = pts[3:]
            tr, br = [], []
            for k, (x, z, _) in enumerate(pts):
                th = SNOW_T * (1 + 0.35 * fbm(x * 0.8, y * 0.8, 9.0))
                lip = -0.14 if (seg == 2 and k == 0) else 0.0
                tr.append(bm.verts.new((x + lip, y, z + th))); br.append(bm.verts.new((x + lip * 0.3, y, z - 0.10)))
            rows_t.append(tr); rows_b.append(br)
        n = len(rows_t[0])
        for j in range(len(Y) - 1):
            for i in range(n - 1):
                bm.faces.new((rows_t[j][i], rows_t[j][i + 1], rows_t[j + 1][i + 1], rows_t[j + 1][i]))
                bm.faces.new((rows_b[j][i], rows_b[j + 1][i], rows_b[j + 1][i + 1], rows_b[j][i + 1]))
            bm.faces.new((rows_t[j][0], rows_t[j + 1][0], rows_b[j + 1][0], rows_b[j][0]))
            bm.faces.new((rows_t[j][-1], rows_b[j][-1], rows_b[j + 1][-1], rows_t[j + 1][-1]))
        for j in (0, len(Y) - 1):
            for i in range(n - 1):
                f = (rows_t[j][i], rows_b[j][i], rows_b[j][i + 1], rows_t[j][i + 1])
                bm.faces.new(f if j == 0 else f[::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        out.append(obj_from_bm(name, bm, "01_Terrain", mat, smooth=True))
    return out


# ------------------------------------------------------------------ cutters
def _rotz(a): return Matrix.Rotation(a, 3, "Z")


def mouth_frame():
    d = (MOUTH_P1 - MOUTH_P0); L = d.length; d.normalize()
    ang = math.atan2(d.x, d.y)                    # angle of wall line from +Y
    return d, L, ang


def build_cutters(mat):
    cut = []
    def mk(name, bm, val=1.0):
        lay = bm.verts.layers.float.new("interior")
        for v in bm.verts: v[lay] = val
        o = obj_from_bm(name, bm, "02_Cutters", mat); o.display_type = "WIRE"; o.hide_render = True
        cut.append(o); return o
    mk("CUT_Chamber", superellipsoid(CH_C, CH_H, n=34, p=4.0, floor=FLOOR, amp=0.14, freq=0.9, seed=1))
    d, L, ang = mouth_frame()
    mid = (MOUTH_P0 + MOUTH_P1) / 2
    R = _rotz(-ang)                                # local y -> along wall
    nrm = Vector((d.y, -d.x, 0.0))                 # inward normal of the wall line
    mk("CUT_Mouth", superellipsoid((mid.x + 0.30 * nrm.x, mid.y + 0.30 * nrm.y - 0.15, 1.0), (1.35, L / 2 + 0.30, 1.35), n=28, p=4.0, rot=R,
                                   floor=FLOOR, amp=0.08, freq=1.2, seed=2))
    return cut


def live_cutters(mat):
    """Cutters kept as live boolean modifiers (animated later: chisel, bore, carve)."""
    res = {}
    def mk(name, bm):
        lay = bm.verts.layers.float.new("interior")
        for v in bm.verts: v[lay] = 1.0
        o = obj_from_bm(name, bm, "02_Cutters", mat); o.display_type = "WIRE"; o.hide_render = True
        res[name] = o; return o
    # chimney flue: bored straight up from the breast through 10 ft of rock and the snow
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=FLUE_R, radius2=FLUE_R, depth=ZTOP0 + 1.4 - 2.2,
                          matrix=Matrix.Translation((FLUE_XY.x, FLUE_XY.y, (2.2 + ZTOP0 + 1.4) / 2)))
    for v in bm.verts: v.co.x += 0.025 * noise.noise(v.co * 2.0); v.co.y += 0.025 * noise.noise(v.co * 2.0 + Vector((5, 0, 0)))
    mk("CUT_Flue", bm)
    # intake vent: low channel from outside, under the wall, to the hearth base
    bm = bmesh.new(); pts = [(-3.9, 0.04, -0.32), (FLUE_XY.x - 0.1, 0.04, -0.32), (FLUE_XY.x - 0.1, 0.04, 0.08)]
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); dv = b - a
        rot = dv.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.11, radius2=0.11, depth=dv.length + 0.2,
                              matrix=Matrix.Translation((a + b) / 2) @ rot)
    mk("CUT_Intake", bm)
    # drain trench: sloped channel hugging the wall, exits under the window
    path = [(-1.15, 4.35, -0.10), (-1.80, 3.55, -0.13), (-1.62, 2.80, -0.16), (-1.55, 2.25, -0.18), (-2.10, 1.95, -0.20), (-3.6, 1.40, -0.30)]
    bm = bmesh.new()
    for a, b in zip(path, path[1:]):
        a, b = Vector(a), Vector(b); dv = b - a; m = dv.to_track_quat("Y", "Z").to_matrix().to_4x4()
        mm = Matrix.Translation((a + b) / 2) @ m
        box_bm(bm, -0.13, 0.13, -dv.length / 2 - 0.12, dv.length / 2 + 0.12, 0.0, 0.5, matrix=mm)
    mk("CUT_Trench", bm)
    # carved shelf niches in the back wall
    for k, (x, z, w) in enumerate(NICHES):
        bm = bmesh.new(); box_bm(bm, x - w / 2, x + w / 2, 3.6, back_wall_y(x, z + 0.18) + 0.34, z, z + 0.36)
        for v in bm.verts: v.co += Vector((0.02 * noise.noise(v.co * 3), 0, 0.015 * noise.noise(v.co * 3 + Vector((3, 3, 3)))))
        mk(f"CUT_Niche_{k+1}", bm)
    # ceiling fracture lines (hook): jagged lightning-crack fissures, wide at the ceiling surface, pinching shut
    # ~0.7 m up into the rock; each runs from in front of the cut plane back across the ceiling.
    rnd = random.Random(7)
    for k, (x0, zb) in enumerate(((-1.25, 2.55), (-0.45, 2.70), (0.35, 2.72), (1.05, 2.55))):
        M = 7; zz = [zb - 0.35 + 1.05 * i / (M - 1) for i in range(M)]
        jit = [rnd.uniform(-0.09, 0.09) for _ in range(M)]
        bm = bmesh.new(); rings = []
        for si in range(11):
            y = -0.4 + 3.6 * si / 10; dx = x0 + 0.30 * math.sin(si * 0.9 + k * 1.7) + rnd.uniform(-0.04, 0.04)
            left, right = [], []
            for i, z in enumerate(zz):
                w = max(0.006, 0.075 * (1 - i / (M - 1)) ** 1.3)
                xc_ = dx + jit[i] + 0.05 * math.sin(i * 2.1 + si)
                left.append(bm.verts.new((xc_ - w, y, z))); right.append(bm.verts.new((xc_ + w, y, z)))
            rings.append(left + right[::-1])
        n = len(rings[0])
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mk(f"CUT_Crack_{k+1}", bm)
    return res


def add_live_booleans(target, cutters, prefix="LIVE"):
    for c in cutters:
        m = target.modifiers.new(f"{prefix}_{c.name}", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c
        m.use_self = c.name in ("CUT_Trench", "CUT_Intake"); m.use_hole_tolerant = True
        for sv in ("MANIFOLD", "EXACT"):
            try: m.solver = sv; break
            except TypeError: pass


def chamber_r(p):
    q = p - CH_C
    return (abs(q.x / CH_H[0]) ** 4 + abs(q.y / CH_H[1]) ** 4 + abs(q.z / CH_H[2]) ** 4) ** 0.25


def mouth_r(p):
    d, L, ang = mouth_frame(); mid = (MOUTH_P0 + MOUTH_P1) / 2
    nrm = Vector((d.y, -d.x, 0.0))
    q = _rotz(ang) @ (p - Vector((mid.x + 0.30 * nrm.x, mid.y + 0.30 * nrm.y - 0.15, 1.0)))
    return (abs(q.x / 1.35) ** 4 + abs(q.y / (L / 2 + 0.30)) ** 4 + abs(q.z / 1.35) ** 4) ** 0.25


def tag_interior(ob):
    me = ob.data
    a = me.attributes.get("interior") or me.attributes.new("interior", "FLOAT", "POINT")
    vals = []
    for v in me.vertices:
        p = v.co
        inside = (chamber_r(p) < 1.14 or (mouth_r(p) < 1.12 and p.x > xc(p.y) - 0.1)) and p.z > -0.6
        vals.append(1.0 if inside else 0.0)
    a.data.foreach_set("value", vals)


# ------------------------------------------------------------------ stone arch ribs
def build_arch(mat):
    obs = []
    for idx, (yc, x0, a_in, z0) in enumerate(((0.95, -0.15, 1.78, 0.95), (3.55, -0.15, 1.70, 0.95))):
        bm = bmesh.new(); rnd = random.Random(11 + idx)
        th, b_in, n = 0.32, 1.62, 15
        a_in = a_in; b_in = CROWN - 0.30 - z0 - 0.02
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
        for side in (-1, 1):                     # pier stones from floor to springing
            xa = x0 + side * (a_in + th / 2)
            zz = 0.0; k = 0
            while zz < z0 - 0.01:
                h = min(0.30 + rnd.uniform(-0.04, 0.05), z0 - zz)
                w = th + rnd.uniform(0.0, 0.06)
                box_bm(bm, xa - w / 2, xa + w / 2, yc - 0.22 + rnd.uniform(-0.02, 0.02), yc + 0.22, zz + 0.006, zz + h - 0.006)
                zz += h; k += 1
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = obj_from_bm(f"ARCH_Rib_{idx+1}", bm, "03_Build", mat)
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.015; bv.segments = 2; bv.limit_method = "ANGLE"
        obs.append(o)
    return obs


# ------------------------------------------------------------------ mouth wall, door, window
def wall_matrix():
    d, L, ang = mouth_frame()
    off = Vector((d.y, -d.x)) * 0.22               # shift inward (towards +x side)
    p0 = MOUTH_P0 + off
    M = Matrix.Translation((p0.x, p0.y, 0.0)) @ Matrix.Rotation(-ang, 4, "Z")   # local +Y along wall, +X = inside
    return M, L


DOOR_S, WIN_S, WIN_Z = (0.70, 1.62), (2.02, 2.62), (1.00, 1.72)
DOOR_H, WALL_T, WALL_H = 2.00, 0.50, 2.75


def clip_front(bm, y0=0.003):
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, y0, 0), plane_no=(0, -1, 0), clear_outer=True)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges: bmesh.ops.holes_fill(bm, edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def build_wall(mat_stone, mat_oak, mat_iron, mat_glass, mat_lintel):
    M, L = wall_matrix(); obs = []
    t0, t1 = -WALL_T / 2, WALL_T / 2
    bm = bmesh.new()
    pieces = [(-0.4, DOOR_S[0], -0.2, WALL_H), (DOOR_S[0], DOOR_S[1], DOOR_H + 0.22, WALL_H),
              (DOOR_S[1], WIN_S[0], -0.2, WALL_H), (WIN_S[0], WIN_S[1], -0.2, WIN_Z[0]), (WIN_S[0], WIN_S[1], WIN_Z[1] + 0.06, WALL_H),
              (WIN_S[1], L + 0.5, -0.2, WALL_H)]
    for s0, s1, z0, z1 in pieces:
        box_bm(bm, t0, t1, s0, s1, z0, z1)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.transform(M); clip_front(bm)
    w = obj_from_bm("WALL_Front", bm, "03_Build", mat_stone)
    bv = w.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"
    obs.append(w)
    # stone lintel over the door + window sill
    bm = bmesh.new(); box_bm(bm, t0 - 0.02, t1 + 0.02, DOOR_S[0] - 0.18, DOOR_S[1] + 0.18, DOOR_H, DOOR_H + 0.22)
    box_bm(bm, t0 - 0.03, t1 + 0.05, WIN_S[0] - 0.06, WIN_S[1] + 0.06, WIN_Z[0] - 0.07, WIN_Z[0])
    bm.transform(M); o = obj_from_bm("WALL_Lintels", bm, "03_Build", mat_lintel)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.01; bv.segments = 2; obs.append(o)
    # oak door: vertical boards + ledges, set near the inner face
    bm = bmesh.new(); nb = 6; dw = (DOOR_S[1] - DOOR_S[0] - 0.04) / nb
    for k in range(nb):
        s = DOOR_S[0] + 0.02 + k * dw
        box_bm(bm, 0.02, 0.075, s + 0.003, s + dw - 0.003, 0.02, DOOR_H - 0.02)
    for zz in (0.32, 1.0, 1.66):
        box_bm(bm, 0.075, 0.105, DOOR_S[0] + 0.07, DOOR_S[1] - 0.07, zz, zz + 0.13)
    for s0, s1 in ((DOOR_S[0] - 0.06, DOOR_S[0] + 0.02), (DOOR_S[1] - 0.02, DOOR_S[1] + 0.06)):
        box_bm(bm, -0.05, 0.12, s0, s1, 0.0, DOOR_H + 0.02)            # jambs
    bm.transform(M); o = obj_from_bm("DOOR_Oak", bm, "03_Build", mat_oak)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.006; bv.segments = 1; obs.append(o)
    bm = bmesh.new()
    for zz in (0.36, 1.04, 1.70):
        box_bm(bm, 0.105, 0.118, DOOR_S[0] + 0.05, DOOR_S[0] + 0.55, zz, zz + 0.05)
    ring = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.045, radius2=0.045, depth=0.03,
                                 matrix=Matrix.Translation((0.13, DOOR_S[1] - 0.16, 1.02)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bm.transform(M); obs.append(obj_from_bm("DOOR_Iron", bm, "03_Build", mat_iron))
    # recessed double-pane window: deep reveal, oak frame + mullion near the outer face
    bm = bmesh.new(); fr = 0.06; tw0, tw1 = -0.20, -0.12
    box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[0] + fr, WIN_Z[0], WIN_Z[1]); box_bm(bm, tw0, tw1, WIN_S[1] - fr, WIN_S[1], WIN_Z[0], WIN_Z[1])
    box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[1], WIN_Z[0], WIN_Z[0] + fr); box_bm(bm, tw0, tw1, WIN_S[0], WIN_S[1], WIN_Z[1] - fr, WIN_Z[1])
    sm = (WIN_S[0] + WIN_S[1]) / 2; box_bm(bm, tw0 - 0.005, tw1, sm - 0.025, sm + 0.025, WIN_Z[0], WIN_Z[1])
    bm.transform(M); o = obj_from_bm("WINDOW_Frame", bm, "03_Build", mat_oak); obs.append(o)
    bm = bmesh.new()
    for g in (-0.175, -0.145):                    # two panes = double glazing
        box_bm(bm, g, g + 0.006, WIN_S[0] + fr, WIN_S[1] - fr, WIN_Z[0] + fr, WIN_Z[1] - fr)
    bm.transform(M); o = obj_from_bm("WINDOW_Glass", bm, "03_Build", mat_glass); obs.append(o)
    return obs


# ------------------------------------------------------------------ hearth + chimney breast
HX0, HX1 = FLUE_XY.x - 0.72, FLUE_XY.x + 0.72


def build_hearth(mat_stone, mat_oak, mat_iron):
    bm = bmesh.new(); y0, y1 = 0.003, 0.95; cx = FLUE_XY.x
    box_bm(bm, HX0, HX1, y0, y1, 0.0, 0.26)                                    # plinth
    box_bm(bm, HX0, HX0 + 0.22, y0, y1, 0.26, 1.08); box_bm(bm, HX1 - 0.22, HX1, y0, y1, 0.26, 1.08)  # cheeks
    box_bm(bm, HX0 + 0.22, HX1 - 0.22, y1 - 0.22, y1, 0.26, 1.08)             # fireback
    box_bm(bm, HX0, HX1, y0, y1, 1.20, 1.40)                                    # over-mantel course
    # slim chimney breast (hollow throat) rising into the bedrock flue
    for (a0, a1, b0, b1) in ((cx - 0.42, cx - 0.30, y0, 0.62), (cx + 0.30, cx + 0.42, y0, 0.62), (cx - 0.42, cx + 0.42, 0.50, 0.62)):
        box_bm(bm, a0, a1, b0, b1, 1.40, 3.15)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm("HEARTH_Stone", bm, "03_Build", mat_stone)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"
    bm = bmesh.new(); box_bm(bm, HX0 - 0.08, HX1 + 0.08, y0, y1 + 0.02, 1.08, 1.20)
    m = obj_from_bm("HEARTH_Mantel", bm, "03_Build", mat_oak)
    bv = m.modifiers.new("bevel", "BEVEL"); bv.width = 0.01; bv.segments = 2
    # iron trivet + intake grate
    bm = bmesh.new()
    for dx in (-0.22, 0.22):
        for dy in (0.25, 0.62):
            box_bm(bm, cx + dx - 0.015, cx + dx + 0.015, dy - 0.015, dy + 0.015, 0.26, 0.52)
    for dy in (0.25, 0.62): box_bm(bm, cx - 0.25, cx + 0.25, dy - 0.012, dy + 0.012, 0.50, 0.525)
    for dx in (-0.12, 0.0, 0.12): box_bm(bm, cx + dx - 0.012, cx + dx + 0.012, 0.22, 0.65, 0.50, 0.525)
    for k in range(6): box_bm(bm, cx - 0.30 + k * 0.1, cx - 0.28 + k * 0.1, y0, 0.08, 0.04, 0.22)
    t = obj_from_bm("HEARTH_Iron", bm, "03_Build", mat_iron)
    return [o, m, t]


def build_chimney_cap(mat_stone):
    bm = bmesh.new(); cx, cy = FLUE_XY; z0 = ztop(0.2, cx) - 0.2
    for (a0, a1, b0, b1) in ((cx - 0.48, cx - 0.30, -0.3, 0.55), (cx + 0.30, cx + 0.48, -0.3, 0.55), (cx - 0.48, cx + 0.48, 0.37, 0.55)):
        box_bm(bm, a0, a1, b0, b1, z0, z0 + 0.95)
    box_bm(bm, cx - 0.56, cx + 0.56, -0.3, 0.63, z0 + 0.95, z0 + 1.05)
    clip_front(bm)
    o = obj_from_bm("CHIMNEY_Cap", bm, "03_Build", mat_stone)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


# ------------------------------------------------------------------ floor (gravel bed, boards, rug, water)
def floor_extent(y, z=0.05, pad=0.10):
    """x-range of the chamber floor at depth y (from the chamber superellipsoid)."""
    v = (y - CH_C.y) / CH_H[1]; w = (z - CH_C.z) / CH_H[2]
    r = 1 - abs(v) ** 4 - abs(w) ** 4
    if r <= 0: return None
    u = r ** 0.25 * CH_H[0]
    x0 = CH_C.x - u + pad; x1 = CH_C.x + u - pad
    M, L = wall_matrix(); inv = M.inverted()
    if y < MOUTH_P1.y + 0.1:                                 # stop at the wall's inner face
        lo, hi = x0 - 3, x1
        for _ in range(30):
            mid = (lo + hi) / 2; p = inv @ Vector((mid, y, 0))
            if p.x < WALL_T / 2 + 0.02: lo = mid
            else: hi = mid
        x0 = max(x0, hi)
    return x0, x1


def build_floor(mat_gravel, mat_boards, mat_rug, mat_water):
    obs = []
    bm = bmesh.new(); ys = [0.003 + i * 0.12 for i in range(41)]
    rows = []
    for y in ys:
        e = floor_extent(y, pad=0.02)
        if e is None: break
        rows.append([bm.verts.new((e[0] + (e[1] - e[0]) * t / 16, y, 0.035 + 0.012 * noise.noise(Vector((t, y, 0))))) for t in range(17)])
    for a, b in zip(rows, rows[1:]):
        for i in range(16): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    obs.append(obj_from_bm("FLOOR_Gravel", bm, "03_Build", mat_gravel))
    # floorboards (planks run along X), skip the hearth apron and keep 0.35 m clear of the trench wall side
    bm = bmesh.new(); rnd = random.Random(5); pw = 0.19; y = 1.12
    while y < 4.30:
        e = floor_extent(y + pw / 2, pad=0.30)
        if e is None: break
        x0, x1 = e[0] + 0.22, e[1]
        x = x0
        while x < x1 - 0.2:
            ln = min(rnd.uniform(1.1, 2.2), x1 - x)
            box_bm(bm, x + 0.003, x + ln - 0.003, y + 0.004, y + pw - 0.004, 0.06, 0.095 + rnd.uniform(-0.003, 0.003))
            x += ln
        y += pw
    o = obj_from_bm("FLOOR_Boards", bm, "03_Build", mat_boards)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.004; bv.segments = 1; obs.append(o)
    # wool rug
    bm = bmesh.new(); box_bm(bm, -1.25, 0.75, 1.55, 3.05, 0.095, 0.11)
    o = obj_from_bm("RUG_Wool", bm, "04_Props", mat_rug)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.02; bv.segments = 3; obs.append(o)
    # groundwater puddles (hook / C2 problem) and trench water ribbon
    bm = bmesh.new(); rnd = random.Random(3)
    for (cx, cy, r) in ((-0.9, 3.0, 0.55), (0.3, 2.4, 0.45), (-0.3, 3.9, 0.4)):
        ring = [bm.verts.new((cx + r * (1 + 0.25 * rnd.uniform(-1, 1)) * math.cos(a), cy + r * 0.7 * math.sin(a), 0.018)) for a in
                [i / 18 * 2 * math.pi for i in range(18)]]
        bm.faces.new(ring)
    obs.append(obj_from_bm("WATER_Puddles", bm, "04_Props", mat_water))
    return obs


# ------------------------------------------------------------------ fire (stylised emissive flames + embers)
def build_fire(mat_flame, mat_ember):
    cx, cy = FLUE_XY.x, 0.46; bm = bmesh.new(); rnd = random.Random(9)
    for k in range(7):
        h = rnd.uniform(0.28, 0.55); r = rnd.uniform(0.05, 0.09)
        ox, oy = rnd.uniform(-0.16, 0.16), rnd.uniform(-0.1, 0.1)
        rings = []
        for s in range(9):
            t = s / 8; rr = r * math.sin(math.pi * min(1, t * 1.15 + 0.08)) * (1 - t) ** 0.3 + 0.002
            tw = 0.04 * math.sin(t * 5 + k)
            rings.append([bm.verts.new((cx + ox + tw + rr * math.cos(a), cy + oy + rr * math.sin(a), 0.33 + h * t)) for a in
                          [i / 8 * 2 * math.pi for i in range(8)]])
        for a, b in zip(rings, rings[1:]):
            for i in range(8): bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    fo = obj_from_bm("FX_Flames", bm, "07_FX_Overlays", mat_flame, smooth=True)
    bm = bmesh.new()
    for k in range(5):
        a = k / 5 * math.pi + 0.3
        m = Matrix.Translation((cx + 0.1 * math.cos(a), cy + 0.06 * math.sin(a), 0.31)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.045, radius2=0.04, depth=0.42, matrix=m)
    eo = obj_from_bm("FX_Embers", bm, "07_FX_Overlays", mat_ember, smooth=True)
    return [fo, eo]


# ------------------------------------------------------------------ assets
def append_asset_collections():
    lib = os.path.join(C.PH, "cave_assets.blend")
    with bpy.data.libraries.load(lib, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith("AST_")]
    for c in dst.collections:                     # not linked to the scene: only referenced by instancers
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
    trees = [A[k] for k in ("fir_sapling_medium_b", "fir_sapling_medium_c") if k in A]   # lighter variants (4 GB GPU budget)
    sap = A.get("fir_sapling_medium_b") or (trees[0] if trees else None)
    def ground(x, y):
        return tz(x, y) if x < xc(y) - 0.4 else ztop(y, x)
    spots = []
    for _ in range(400):                          # left slope (exterior), behind Y=1.8
        x = rnd.uniform(-12, -4.0); y = rnd.uniform(1.8, 14)
        if x > xc(y) - 1.2: continue
        spots.append((x, y))
    slope = spots[:]; spots = []
    for _ in range(300):                          # cliff plateau, behind Y=1.8, clear of the flue cap
        x = rnd.uniform(-1.5, 9); y = rnd.uniform(2.4, 14)
        if x < xc(y) + 1.3: continue
        spots.append((x, y))
    plat = spots; spots = [p for pair in zip(slope, plat) for p in pair]
    placed = []
    for x, y in spots:
        if any((x - a) ** 2 + (y - b) ** 2 < (2.2 if y < 10 else 3.0) ** 2 for a, b in placed): continue
        placed.append((x, y))
        if not trees: break
        t = rnd.choice(trees); sz, mn = asset_size(t)
        h = rnd.uniform(5.5, 9.0) * (1.0 if y > 4 else 0.75); s = h / max(sz.z, 1e-3)
        inst(t, f"PINE_{n:03d}", "05_Foliage", (x, y, ground(x, y) - mn.z * s + 0.05), rnd.uniform(0, 6.28), s); n += 1
        if len(placed) >= 12: break
    if sap:
        sz, mn = asset_size(sap)
        for k, (x, y) in enumerate(((-1.0, 2.6),)):
            s = rnd.uniform(1.0, 1.7) / max(sz.z, 1e-3)
            inst(sap, f"SAPLING_{k}", "05_Foliage", (x, y, ground(x, y) - mn.z * s + 0.05), rnd.uniform(0, 6.28), s)
    # overhanging roots + stones along the plateau's Y=0 topsoil edge
    if "stone_01" in A:
        st = A["stone_01"]; sz, mn = asset_size(st)
        for k, x in enumerate((-2.5, -0.9, 2.4, 4.0, -5.0, -7.0)):
            y = rnd.uniform(0.3, 1.2); s = rnd.uniform(0.25, 0.5) / max(sz.x, 1e-3)
            inst(st, f"STONE_Edge_{k}", "05_Foliage", (x, y, ground(x, y) + 0.05), rnd.uniform(0, 6.28), s)
    return n


def place_props(A):
    out = {}
    cx = FLUE_XY.x
    # kettle stand-in (cast iron cauldron prop from the Derinkuyu library), on the trivet
    lib = os.path.join(C.ROOT, "assets", "derinkuyu", "props", "prop_cauldron.blend")
    if os.path.exists(lib):
        with bpy.data.libraries.load(lib, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == "PROP_cauldron"]
        k = dst.objects[0]; coll("04_Props").objects.link(k); k.name = "PROP_Kettle"
        bb = [k.matrix_world @ Vector(c) for c in k.bound_box]
        sx = max(v.x for v in bb) - min(v.x for v in bb); s = 0.40 / max(sx, 1e-3)
        k.scale = [a * s for a in k.scale]
        k.parent = None; k.location = (cx, 0.44, 0.525)
        bpy.context.view_layer.update()
        bb = [k.matrix_world @ Vector(c) for c in k.bound_box]; k.location.z += 0.525 - min(v.z for v in bb)
        out["kettle"] = k
    else:
        out["kettle"] = C.empty("ANCHOR_Kettle", "08_Asset_Anchors", (cx, 0.44, 0.53), "SPHERE", 0.2)
    # firewood stack: log rounds sliced from the scanned dead trunk asset
    out["firewood"] = build_firewood(A)
    # shelf contents
    shelf = [("wooden_candlestick", -1.80, 1.00, 0.22), ("wooden_bowl_01", -1.45, 1.00, 0.20), ("ceramic_pot", -1.78, 1.50, 0.20),
             ("wooden_lantern_01", -1.45, 1.50, 0.28), ("brass_candleholders", -1.78, 2.00, 0.24), ("wicker_basket_01", -1.45, 2.00, 0.22)]
    for k, (aid, x, z, size) in enumerate(shelf):
        if aid not in A: continue
        a = A[aid]; sz, mn = asset_size(a); s = size / max(sz.x, sz.y, sz.z, 1e-3)
        y = back_wall_y(x, z + 0.18) + 0.14
        inst(a, f"SHELF_{k}_{aid}", "04_Props", (x - (mn.x + sz.x / 2) * s, y - (mn.y + sz.y / 2) * s, z + 0.005 - mn.z * s), 0, s)
    # fallen / loose ceiling slabs for the hook
    slabs = []
    rocks = [A[k] for k in ("boulder_01",) if k in A]
    rnd = random.Random(4)
    for k, (x, y, z) in enumerate(((-0.9, 1.0, 2.45), (0.45, 1.3, 2.50), (-0.2, 2.2, 2.50), (1.0, 2.4, 2.40), (-1.3, 1.6, 1.3), (0.1, 0.9, 0.05))):
        if not rocks: break
        a = rocks[k % len(rocks)]; sz, mn = asset_size(a); s = rnd.uniform(0.75, 1.05) / max(sz.x, sz.y, 1e-3)
        e = inst(a, f"SLAB_{k}", "04_Props", (x, y, z), 0, (s, s, s * 0.32), rot=(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 6.28)))
        slabs.append(e)
    out["slabs"] = slabs
    if "wooden_axe" in A:
        a = A["wooden_axe"]; sz, mn = asset_size(a); s = 0.75 / max(sz.x, sz.y, sz.z, 1e-3)
        inst(a, "PROP_Axe", "04_Props", (-1.5, 0.75, 0.1), 0, s, rot=(0.0, math.radians(70), math.radians(20)))
    return out


def back_wall_y(x, z):
    u = (x - CH_C.x) / CH_H[0]; w = (z - CH_C.z) / CH_H[2]
    r = 1 - abs(u) ** 4 - abs(w) ** 4
    return CH_C.y + CH_H[1] * max(r, 0) ** 0.25


def build_firewood(A):
    src = A.get("dead_tree_trunk")
    if src is None:
        return C.empty("ANCHOR_Firewood", "08_Asset_Anchors", (-0.95, 0.4, 0.3), "CUBE", 0.3)
    obs = [o for o in src.all_objects if o.type == "MESH"]
    ob = max(obs, key=lambda o: len(o.data.vertices))
    bm0 = bmesh.new(); bm0.from_mesh(ob.data)
    xs = [v.co for v in bm0.verts]
    lo = Vector((min(p.x for p in xs), min(p.y for p in xs), min(p.z for p in xs))); hi = Vector((max(p.x for p in xs), max(p.y for p in xs), max(p.z for p in xs)))
    ax = max(range(3), key=lambda i: hi[i] - lo[i])
    span = hi[ax] - lo[ax]
    rounds = []
    for k in range(3):                           # three distinct rounds from the middle of the trunk
        oth = [hi[i] - lo[i] for i in range(3) if i != ax]; diam = min(oth) * 0.55
        bm = bm0.copy(); a = lo[ax] + span * (0.25 + 0.14 * k); b = a + 2.9 * diam
        n = Vector((0, 0, 0)); n[ax] = 1
        for co, no in ((a, -n), (b, n)):
            p = Vector((0, 0, 0)); p[ax] = co
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=no, clear_outer=True)
        edges = [e for e in bm.edges if e.is_boundary]
        if edges: bmesh.ops.holes_fill(bm, edges=edges)
        c = Vector((0, 0, 0))
        for v in bm.verts: c += v.co
        c /= max(len(bm.verts), 1)
        bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
        if ax != 0:                               # align log length with local X
            R = Matrix.Rotation(math.pi / 2, 4, "Z" if ax == 1 else "Y")
            bm.transform(R)
        rounds.append(bm)
    rnd = random.Random(8); parts = []
    for row in range(4):
        for col in range(3 - (row // 2)):
            bm = rounds[(row + col) % 3].copy()
            ext = max(abs(v.co.y) for v in bm.verts) * 2 or 0.2
            s = 0.15 / ext
            bm.transform(Matrix.Scale(s, 4))
            bm.transform(Matrix.Rotation(rnd.uniform(0, 6.28), 4, "X"))
            bm.transform(Matrix.Rotation(math.pi / 2 + rnd.uniform(-0.08, 0.08), 4, "Z"))
            bm.transform(Matrix.Translation((-1.25 + col * 0.17 + (row % 2) * 0.085, 0.42 + rnd.uniform(-0.03, 0.03), 0.10 + 0.075 + row * 0.14)))
            parts.append(bm)
    out = bmesh.new()
    me = bpy.data.meshes.new("FIREWOOD_Stack")
    for m in ob.data.materials: me.materials.append(m)
    tmp = bpy.data.meshes.new("_tmp")
    for p in parts:
        p.to_mesh(tmp); out.from_mesh(tmp); p.free()
    bpy.data.meshes.remove(tmp)
    for r in rounds: r.free()
    bm0.free()
    out.to_mesh(me); out.free()
    o = bpy.data.objects.new("FIREWOOD_Stack", me); coll("04_Props").objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o
