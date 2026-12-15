"""Handcrafted alpine village: 8 unique cottages (stucco + exposed timber, recessed multi-pane windows with warm rooms
and curtains behind glass, tiled gable roofs with overhang, brick chimneys, doors with steps), cobbled lane, dry-stone
fences. Each cottage = one object per material family at identity transform; 'hid' object prop drives variation."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import numpy as np
import dm_common as C, dm_layout as L, dm_geo as GE

VC = "06_Village"
# (x, y, yaw_deg, w, d, wall_h, roof: 'T'erracotta/'S'late, pitch_deg, floors)
HOUSES = [
    (8.35, 6.95, -18, 0.95, 0.70, 0.46, "T", 42, 1),
    (9.55, 6.35, -10, 0.80, 0.62, 0.42, "S", 45, 1),
    (9.35, 8.20, 12, 1.10, 0.74, 0.58, "T", 40, 2),
    (10.85, 7.05, -32, 0.86, 0.66, 0.44, "T", 44, 1),
    (11.05, 9.05, 4, 0.92, 0.70, 0.50, "S", 47, 1),
    (12.35, 8.05, -40, 0.78, 0.60, 0.42, "T", 42, 1),
    (12.45, 10.15, 20, 1.00, 0.72, 0.55, "S", 44, 2),
    (10.10, 10.35, -6, 0.84, 0.64, 0.44, "T", 40, 1),
]
LANE = [(6.45, 5.35), (7.4, 6.05), (8.9, 6.6), (10.1, 7.75), (10.45, 8.6), (11.75, 8.55), (12.15, 9.3)]
LAMPS = [(7.55, 5.85), (9.15, 7.05), (10.75, 8.15), (11.95, 8.95), (9.95, 9.55)]


def H(x, y): return float(L.h_at(x, y))


def footprints(margin=0.15):
    out = []
    for (x, y, yaw, w, d, *_r) in HOUSES:
        out.append((x, y, math.radians(yaw), w / 2 + margin, d / 2 + margin))
    return out


class Builder:
    """Accumulates per-material bmeshes for one cottage in local coords, then bakes to world."""
    def __init__(self, M):
        self.M = M; self.parts = {}

    def bm(self, key):
        if key not in self.parts:
            b = bmesh.new(); b.faces.layers.float.new("sid"); self.parts[key] = b
        return self.parts[key]

    def box(self, key, c, s, rot=None, bevel=0.0, sid=None):
        b = self.bm(key); GE.box(b, c, s, rot, bevel=bevel, seg=1, mat=0, sid=sid if sid is not None else random.random(), lay=b.faces.layers.float["sid"])

    def quad(self, key, pts, uv=None):
        b = self.bm(key); vs = [b.verts.new(p) for p in pts]; f = b.faces.new(vs)
        if uv is not None:
            ul = b.loops.layers.uv.get("UVMap") or b.loops.layers.uv.new("UVMap")
            for lp, t in zip(f.loops, uv): lp[ul].uv = t
        return f


def wall_with_holes(B, key, origin, u_dir, w, h, holes, thick=0.03, inward=None):
    """Outer skin of a wall (local plane spanned by u_dir and +Z at origin), rectangular holes [(u0,u1,v0,v1)],
    plus reveal faces 'thick' deep (towards 'inward')."""
    us = sorted({0.0, w, *[a for hh in holes for a in hh[:2]]}); vs = sorted({0.0, h, *[a for hh in holes for a in hh[2:]]})
    O, U, Z = Vector(origin), Vector(u_dir), Vector((0, 0, 1)); N = Vector(inward)
    def inside(uc, vc): return any(h0 <= uc <= h1 and v0 <= vc <= v1 for h0, h1, v0, v1 in holes)
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            uc, vc = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            if inside(uc, vc): continue
            p = [O + U * us[i] + Z * vs[j], O + U * us[i + 1] + Z * vs[j], O + U * us[i + 1] + Z * vs[j + 1], O + U * us[i] + Z * vs[j + 1]]
            B.quad(key, p)
    for u0, u1, v0, v1 in holes:      # reveals
        corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for k in range(4):
            a, b = corners[k], corners[(k + 1) % 4]
            pa = O + U * a[0] + Z * a[1]; pb = O + U * b[0] + Z * b[1]
            B.quad(key, [pb, pa, pa + N * thick, pb + N * thick])


def window(B, c, u_dir, n_in, ww, wh, depth, shutters=None, rnd=None):
    """Frame + mullions + recessed glass pane + sill; c = centre of the hole on the outer wall plane."""
    U = Vector(u_dir); N = Vector(n_in); Z = Vector((0, 0, 1)); c = Vector(c)
    yaw = math.atan2(U.y, U.x); R = Matrix.Rotation(yaw, 3, "Z")
    g = c + N * (depth * 0.75)
    fw = 0.012
    for s in (-1, 1):
        B.box("frame", g + U * s * (ww / 2 - fw / 2), (fw, 0.014, wh), R)
        B.box("frame", g + Z * s * (wh / 2 - fw / 2), (ww, 0.014, fw), R)
    B.box("frame", g, (0.006, 0.010, wh), R); B.box("frame", g, (ww, 0.010, 0.006), R)
    b = B.bm("glass"); hw, hh = ww / 2 - fw, wh / 2 - fw
    B.quad("glass", [g - U * hw - Z * hh + N * 0.003, g + U * hw - Z * hh + N * 0.003, g + U * hw + Z * hh + N * 0.003, g - U * hw + Z * hh + N * 0.003][::-1])
    # curtains just inside (two half-drawn panels)
    for s in (-1, 1):
        cc = c + N * (depth + 0.012) + U * s * (ww * 0.34)
        B.box("curtain", cc, (ww * 0.3, 0.004, wh * 0.92), R)
    B.box("sill", c - Z * (wh / 2 + 0.008) - N * 0.012, (ww + 0.05, 0.05, 0.016), R, bevel=0.003)
    if shutters:
        for s in (-1, 1):
            cc = c + U * s * (ww / 2 + ww * 0.27) - N * 0.008
            B.box(shutters, cc, (ww * 0.5, 0.012, wh * 1.02), R, bevel=0.002)
            for k in range(4):
                B.box(shutters, cc - N * 0.004 + Z * (-wh * 0.36 + k * wh * 0.24), (ww * 0.46, 0.006, 0.008), R)


def cottage(M, idx, spec, rnd):
    x, y, yaw, w, d, h, rtype, pitch, floors = spec
    B = Builder(M); zg = min(H(x + sx * w / 2, y + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)) - 0.02
    zt = max(H(x + sx * w / 2, y + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1))
    plinth = (zt - zg) + 0.07
    # --- stone plinth (fieldstones)
    B.box("plinth", (0, 0, plinth / 2 - 0.03), (w + 0.04, d + 0.04, plinth + 0.06), bevel=0.01)
    z0 = plinth
    th = 0.028
    # --- walls with openings (front = -Y local, back = +Y, left -X, right +X)
    ww, wh = 0.10, 0.13 if floors == 1 else 0.12
    sides = {
        "front": (Vector((-w / 2, -d / 2, z0)), Vector((1, 0, 0)), w, Vector((0, 1, 0))),
        "back": (Vector((w / 2, d / 2, z0)), Vector((-1, 0, 0)), w, Vector((0, -1, 0))),
        "left": (Vector((-w / 2, d / 2, z0)), Vector((0, -1, 0)), d, Vector((1, 0, 0))),
        "right": (Vector((w / 2, -d / 2, z0)), Vector((0, 1, 0)), d, Vector((-1, 0, 0))),
    }
    shutter = rnd.choice(["shutterG", "shutterR", None])
    for name, (o, u, length, n_in) in sides.items():
        holes = []
        rows = [h * 0.55] if floors == 1 else [h * 0.30, h * 0.74]
        ncols = max(1, int(length / 0.30))
        for r_i, vz in enumerate(rows):
            for c_i in range(ncols):
                uc = length * (c_i + 0.5) / ncols
                if name == "front" and c_i == ncols // 2 and r_i == 0:
                    continue
                holes.append((uc - ww / 2, uc + ww / 2, vz - wh / 2, vz + wh / 2))
        if name == "front":    # door
            uc = length * ((ncols // 2) + 0.5) / ncols
            holes.append((uc - 0.065, uc + 0.065, 0.0, 0.25))
        wall_with_holes(B, "stucco", o, u, length, h, holes, th, n_in)
        for (u0, u1, v0, v1) in holes:
            cc = o + u * ((u0 + u1) / 2) + Vector((0, 0, (v0 + v1) / 2))
            if v0 == 0.0:      # door: recessed plank door + frame + stone steps + lamp
                B.box("door", cc + n_in * 0.022, (0.004 if abs(u.x) < 0.5 else (u1 - u0), (u1 - u0) if abs(u.x) < 0.5 else 0.008, v1 - v0),
                      None if abs(u.x) < 0.5 else None)
                R = Matrix.Rotation(math.atan2(u.y, u.x), 3, "Z")
                for s in (-1, 1):
                    B.box("frame", cc + u * s * ((u1 - u0) / 2 + 0.008), (0.016, 0.03, v1 - v0 + 0.01), R)
                B.box("frame", cc + Vector((0, 0, (v1 - v0) / 2 + 0.01)), ((u1 - u0) + 0.05, 0.035, 0.02), R)
                for k in range(2):
                    B.box("plinth", cc - n_in * (0.045 + k * 0.05) + Vector((0, 0, -(v1 - v0) / 2 - 0.025 - k * 0.03)), (0.20 - k * 0.0, 0.05, 0.03), R, bevel=0.006)
                B.box("lampglow", cc + Vector((0, 0, (v1 - v0) / 2 + 0.06)) - n_in * 0.02, (0.022, 0.022, 0.03), R, bevel=0.004)
            else:
                window(B, cc, u, n_in, u1 - u0, v1 - v0, th, shutters=shutter, rnd=rnd)
    # --- interior room (warm card) just inside the shell
    B.box("interior", (0, 0, z0 + h / 2), (w - 2 * th - 0.03, d - 2 * th - 0.03, h - 0.01))
    # --- exposed timber: corner posts, girt beam, sole plate, gable braces
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box("timber", (sx * (w / 2 + 0.004), sy * (d / 2 + 0.004), z0 + h / 2), (0.032, 0.032, h + 0.01))
    for zz in ([z0 + 0.012, z0 + h - 0.012] + ([z0 + h * 0.52] if floors == 2 else [])):
        B.box("timber", (0, -d / 2 - 0.006, zz), (w + 0.03, 0.016, 0.022)); B.box("timber", (0, d / 2 + 0.006, zz), (w + 0.03, 0.016, 0.022))
        B.box("timber", (-w / 2 - 0.006, 0, zz), (0.016, d + 0.03, 0.022)); B.box("timber", (w / 2 + 0.006, 0, zz), (0.016, d + 0.03, 0.022))
    # --- gables (stucco triangles on the short sides) + roof
    rh = (d / 2) * math.tan(math.radians(pitch)); ztop = z0 + h
    for sx in (-1, 1):
        xg = sx * w / 2
        tri = [(xg, -d / 2, ztop), (xg, d / 2, ztop), (xg, 0.0, ztop + rh)] if sx > 0 else [(xg, d / 2, ztop), (xg, -d / 2, ztop), (xg, 0.0, ztop + rh)]
        B.quad("stucco", tri)
        for s in (-1, 1):     # gable braces
            B.box("timber", (xg + sx * 0.008, s * d / 4, ztop + rh / 2 * 0.9), (0.014, 0.016, rh * 1.05),
                  Matrix.Rotation(-s * math.radians(90 - pitch) * 0.85, 3, "X"))
    ov_e, ov_g = 0.075, 0.06
    slope_len = math.hypot(d / 2 + ov_e, (d / 2 + ov_e) * math.tan(math.radians(pitch)))
    rk = "roofT" if rtype == "T" else "roofS"
    for s in (-1, 1):
        y_e = s * (d / 2 + ov_e); z_e = ztop - ov_e * math.tan(math.radians(pitch))
        A = Vector((-w / 2 - ov_g, y_e, z_e)); Bq = Vector((w / 2 + ov_g, y_e, z_e))
        Cq = Vector((w / 2 + ov_g, 0.0, ztop + rh)); D = Vector((-w / 2 - ov_g, 0.0, ztop + rh))
        nrm = Vector((0, s * math.sin(math.radians(pitch)), math.cos(math.radians(pitch))))
        uvs = [(0, slope_len), (w + 2 * ov_g, slope_len), (w + 2 * ov_g, 0), (0, 0)]
        pts = [A, Bq, Cq, D] if s < 0 else [Bq, A, D, Cq]
        uv = uvs if s < 0 else [uvs[1], uvs[0], uvs[3], uvs[2]]
        B.quad(rk, [p + nrm * 0.022 for p in pts], uv)
        B.quad(rk, [p for p in pts][::-1], [(u_ * 0.2, v_ * 0.2) for u_, v_ in uv][::-1])
        # roof edge thickness (eave + verge) as boxes
        B.box("darktimber", (A + Bq) / 2 + nrm * 0.011, (w + 2 * ov_g, 0.018, 0.026), Matrix.Rotation(-s * math.radians(pitch), 3, "X"))
        for sx in (-1, 1):
            p0 = (A if sx < 0 else Bq); p1 = (D if sx < 0 else Cq)
            mid = (p0 + p1) / 2 + nrm * 0.011
            B.box("darktimber", mid, (0.016, slope_len, 0.03), Matrix.Rotation(-s * math.radians(pitch), 3, "X"))
    B.box(rk + "_ridge", (0, 0, ztop + rh + 0.022), (w + 2 * ov_g + 0.01, 0.05, 0.035), bevel=0.012)
    # --- chimney (brick) on one end, through the roof
    cx = (w / 2 - 0.16) * rnd.choice((-1, 1)); cy = rnd.uniform(-0.08, 0.08)
    ch_top = ztop + rh + 0.14
    B.box("brick", (cx, cy, (ztop + ch_top) / 2), (0.11, 0.11, ch_top - ztop), bevel=0.004)
    B.box("plinth", (cx, cy, ch_top + 0.012), (0.14, 0.14, 0.024), bevel=0.004)
    B.box("brick", (cx, cy, ch_top + 0.04), (0.05, 0.05, 0.035), bevel=0.003)
    # --- bake to world
    T = Matrix.Translation((x, y, zg)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    keys = {"plinth": M["fieldstone"], "stucco": M["stucco" if idx % 3 else "stucco2"], "timber": M["darktimber"], "darktimber": M["darktimber"],
            "frame": M["timber"], "glass": M["glass"], "curtain": M["curtain"], "sill": M["timber"], "interior": M["interior"],
            "door": M["door"], "lampglow": M["lamp"], "roofT": M["terracotta"], "roofS": M["slate"], "roofT_ridge": M["terracotta"],
            "roofS_ridge": M["slate"], "brick": M["brick"], "shutterG": M["shutterG"], "shutterR": M["shutterR"]}
    objs = []
    for k, b in B.parts.items():
        bmesh.ops.transform(b, matrix=T, verts=b.verts)
        bmesh.ops.recalc_face_normals(b, faces=[f for f in b.faces]) if k not in ("glass", "stucco", "roofT", "roofS") else None
        ob = GE.to_obj(f"VIL_H{idx}_{k}", b, VC, [keys[k]], smooth_angle=30)
        ob["hid"] = rnd.random(); objs.append(ob)
        if k in ("glass",): ob.visible_shadow = False
    return objs, (x, y, zg + z0 + h * 0.5)


def lane(M):
    """Cobbled lane ribbon draped on the terrain + low dry-stone fences along stretches of it."""
    P = [Vector((x, y, 0)) for x, y in LANE]
    pts = []
    for a, b in zip(P, P[1:]):
        n = max(2, int((b - a).length / 0.06))
        for k in range(n): pts.append(a.lerp(b, k / n))
    pts.append(P[-1])
    bm = bmesh.new(); rows = []; wdt = 0.30
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); nr = Vector((-d.y, d.x, 0))
        row = []
        for j in range(7):
            q = p + nr * (j / 6 - 0.5) * wdt
            row.append(bm.verts.new((q.x, q.y, H(q.x, q.y) + 0.010)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for j in range(6): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    GE.to_obj("VIL_Lane", bm, VC, [M["cobble"]], smooth_angle=60)
    bm = bmesh.new(); lay = GE.face_attr(bm)
    fences = [[(7.0, 5.15), (7.85, 5.75), (8.6, 6.1)], [(9.0, 6.95), (9.7, 7.6)], [(11.0, 8.25), (11.65, 8.2)], [(12.9, 9.0), (12.9, 9.9)]]
    for k, f in enumerate(fences):
        GE.stone_wall(bm, f, lambda x_, y_: H(x_, y_) - 0.02, 0.10, 0.06, course=(0.035, 0.05), length=(0.05, 0.10), seed=60 + k,
                      mat=0, lay=lay, bevel=0.008)
    GE.to_obj("VIL_Fences", bm, VC, [M["fieldstone"]], smooth_angle=40)


def build(M):
    rnd = random.Random(77)
    objs, centers = [], []
    for i, spec in enumerate(HOUSES):
        o, c = cottage(M, i, spec, rnd); objs += o; centers.append(c)
    lane(M)
    return objs, centers
