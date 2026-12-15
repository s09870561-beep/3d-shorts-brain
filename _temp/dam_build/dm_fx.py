"""Gate-4 story FX geometry (static meshes, animated by dm_anim): B1 red gap jets + splash crowns, B2 lake sheet +
section, B3 overtopping cascade, B4 spillway flow chevrons, B5 crack jets, B8 power-pulse beads.
Prefixes stay OUT of dm_states groups (LEAK_, SPLASH_, CAS_, CHEV_, CJET_, PULSE_, WATER_Lake*) - visibility is keyed."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
import dm_common as C, dm_layout as L, dm_geo as GE

FXC = "05_Water_FX"


def tube(name, pts, radii, mat, cname=FXC, seg=12, foam=None, flat=1.0):
    """Mesh tube along pts with per-point radius; point attrs: 's' (0..1 along), 'foam' (density)."""
    P = [Vector(p) for p in pts]; n = len(P)
    S = [0.0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + (b - a).length)
    bm = bmesh.new(); ls = bm.verts.layers.float.new("s"); lf = bm.verts.layers.float.new("foam"); rings = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        R = GE.frame_from_axis(d); r = radii[i] if hasattr(radii, "__len__") else radii
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v = bm.verts.new(p + R @ Vector((math.cos(a) * r, math.sin(a) * r * flat, 0)))
            v[ls] = S[i] / max(S[-1], 1e-6); v[lf] = foam[i] if foam is not None else 1.0; ring.append(v)
        rings.append(ring)
    for i in range(n - 1):
        for j in range(seg):
            j2 = (j + 1) % seg; bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    ob = GE.to_obj(name, bm, cname, [mat], smooth_angle=80); ob.visible_shadow = False
    return ob


_CH = None
def chan_y(x):
    """river channel centre-line y (lowest bed) at x - the river bends to +y downstream."""
    global _CH
    if _CH is None:
        cx = np.arange(-0.5, 6.01, 0.1); cy = np.arange(0.0, 4.01, 0.1)
        cc = np.array([cy[int(np.argmin([float(L.h_at(xx, yy)) for yy in cy]))] for xx in cx])
        _CH = (cx, np.convolve(np.pad(cc, 3, mode="edge"), np.ones(7) / 7, mode="valid"))
    return float(np.interp(x, *_CH))


def leaks(M, zfree, gaps):
    """B1 (g4fix): 3 vivid crimson high-velocity streams blasting through every boulder gap and racing down the
    channel (they follow the river bend instead of running into the bank)."""
    out = []; c0 = chan_y(0.25)
    for k, (gy, _w) in enumerate(gaps):
        for s in range(3):
            dy = (s - 1) * 0.045; pts = []
            for i in range(30):
                t = i / 29; x = 0.05 + 1.85 * t
                y = gy + dy * (1 + 2.0 * t) + (chan_y(x) - c0) * L.smooth(0.25, 1.3, x) * 0.85 + 0.03 * math.sin(t * 5 + k)
                z = float(zfree(np.array([x]), np.array([max(y, 0.02)]))[0]) + 0.03 - 0.015 * t + (0.012 if s == 1 else 0)
                pts.append((x, max(y, 0.03), z))
            rad = [0.040 * (1 - 0.45 * (i / 29)) * (1.15 if s == 1 else 0.85) for i in range(30)]
            ob = tube(f"LEAK_{k}_{s}", pts, rad, M["leak"], flat=0.6); ob["leak"] = 1.0; out.append(ob)
    return out


SPLASH_MAX = 1.5        # g4fix: final spread (was an animated 2.1x scale that spilled off the cut)


def splashes(M, zfree, boulders):
    """B1: one foam crown + ring per boulder impact, origin at the water surface. Geometry is built at its FINAL spread
    and clamped: never in front of the y=0 cut, pulled radially in wherever the bank rises above the water.
    dm_anim scales it UP from 0.19 -> 1 (so every intermediate state stays inside the clamp)."""
    out = []
    for k, e in enumerate(boulders):
        x, y = e.location.x, e.location.y; R = float(e.get("r", 0.25)) * 1.05
        z0 = float(zfree(np.array([x]), np.array([max(y, 0.02)]))[0])
        rnd = random.Random(50 + k); bm = bmesh.new(); lf = bm.verts.layers.float.new("foam"); rows = []
        for i, (rr, hz, dn) in enumerate(((0.75, 0.0, 1.0), (1.0, 0.10, 1.0), (1.12, 0.32, 0.95), (1.25, 0.46, 0.7),
                                          (1.55, 0.02, 0.9), (2.2, 0.0, 0.0))):
            row = []
            for j in range(40):
                a = 2 * math.pi * j / 40; rag = 1 + 0.12 * math.sin(5 * a + k) + 0.06 * rnd.uniform(-1, 1)
                r_ = R * rr * rag * (SPLASH_MAX if i < 2 or i > 3 else 1.0)
                while r_ > R * 0.6:                                   # stay inside the channel / behind the cut face
                    px, py = x + r_ * math.cos(a), y + r_ * math.sin(a)
                    if py >= 0.03 and float(L.h_at(px, py)) < z0 + 0.02: break
                    r_ *= 0.9
                v = bm.verts.new((r_ * math.cos(a), r_ * math.sin(a), R * hz * (1 + 0.5 * rnd.random() * (i in (2, 3)))))
                v[lf] = dn; row.append(v)
            rows.append(row)
        for i in range(len(rows) - 1):
            for j in range(40):
                j2 = (j + 1) % 40; bm.faces.new((rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j]))
        ob = GE.to_obj(f"SPLASH_{k}", bm, FXC, [M["foam"]], smooth_angle=80); ob.visible_shadow = False
        ob.location = (x, y, z0 + 0.005); out.append(ob)
    return out


def lake(M, rim, section_fn):
    """B2/B3 lake behind the clay-sealed boulder wall: sheet built AT the rim (object z offset animates the level)
    + its cut-face section (GN level clamp)."""
    import dm_water as WA
    xs = np.concatenate([np.arange(-60.0, -13.5, 0.4), np.arange(-13.5, 0.30 + 1e-6, 0.06)])
    ys = np.concatenate([np.arange(0.0, 17.5, 0.06), np.arange(17.5, 40.0, 0.4)])
    ob = WA._sheet("WATER_Lake", xs, ys, lambda X, Y: np.full_like(X, rim), M["water"])
    ob["lvl"] = float(rim)
    sec = section_fn(M, "WATER_SecLake", -60, 0.24, lambda X, Y: np.full_like(X, rim), rim)
    return ob, sec


def cascade(M, zfree, rim, y0=0.0, y1=3.3):
    """B3 overtopping: thick foaming white sheet over the clay crest and down the downstream face into the river.
    's' runs downstream (0 at the crest) -> reveal with object 'rev'."""
    bm = bmesh.new(); ls = bm.verts.layers.float.new("s"); lf = bm.verts.layers.float.new("foam")
    nu, nv = 40, 60; rows = []; rnd = random.Random(8)
    for i in range(nu + 1):
        t = i / nu; x = -0.05 + 1.35 * t
        row = []
        for j in range(nv + 1):
            y = y0 + 0.01 + (y1 - y0 - 0.02) * j / nv
            zr = float(zfree(np.array([x]), np.array([y]))[0]) + 0.03
            drop = L.smooth(0.18, 0.75, x)
            z = rim + 0.035 + (zr - rim - 0.035) * drop + 0.03 * rnd.random() * (0.3 + drop)
            v = bm.verts.new((x, y, z)); v[ls] = t; v[lf] = 1.0 - 0.45 * L.smooth(0.7, 1.0, t); row.append(v)
        rows.append(row)
    for i in range(nu):
        for j in range(nv): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    ob = GE.to_obj("CAS_Overtop", bm, FXC, [M["foam"]], smooth_angle=80); ob.visible_shadow = False; ob["rev"] = 0.0
    return ob


def chevrons(M, n=7):
    """B4: sleek glowing cyan flow chevrons (local +X = flow direction), animated down the chute by dm_anim."""
    out = []
    for k in range(n):
        bm = bmesh.new()
        for sgn in (-1, 1):
            GE.box(bm, (-0.07, sgn * 0.075, 0), (0.20, 0.045, 0.022), Matrix.Rotation(sgn * math.radians(38), 3, "Z"), bevel=0.008)
        ob = GE.to_obj(f"CHEV_{k}", bm, FXC, [M["arrow"]], smooth_angle=40); ob.visible_shadow = False; out.append(ob)
    return out


def crack_jets(M):
    """B5 (g4fix): pressurised foaming white-turquoise SPRAY BURSTS out of the wall's downstream face: a tapering,
    ragged aerated sheath that flares and breaks up + a cloud of droplets along the arc. Vertex 's' (0 at the crack ->
    1 at the far droplets) drives the foam reveal with object 'rev' (dm_anim fires each burst over ~6 frames)."""
    out = []; x0 = L.WALL_X1 + 0.01
    for k, (z, sp, yy) in enumerate(((-0.78, 1.0, -0.06), (-0.38, 0.85, -0.10), (0.02, 0.7, -0.07), (-1.02, 0.9, -0.12))):
        rnd = random.Random(70 + k); bm = bmesh.new(); ls = bm.verts.layers.float.new("s"); lf = bm.verts.layers.float.new("foam")
        def path(t):
            return Vector((x0 + 1.15 * sp * t, yy - 0.05 * t, z + 0.14 * t - 0.95 * (t * sp) ** 2))
        nu, nv = 26, 16; rings = []
        for i in range(nu + 1):
            t = i / nu; c = path(t); d = (path(min(t + 0.02, 1)) - path(max(t - 0.02, 0))).normalized()
            Rm = GE.frame_from_axis(d); r = 0.02 + 0.13 * t ** 1.2
            ring = []
            for j in range(nv):
                a = 2 * math.pi * j / nv; rr = r * (1 + 0.45 * t * rnd.uniform(-1, 1))
                v = bm.verts.new(c + Rm @ Vector((math.cos(a) * rr, math.sin(a) * rr, 0)))
                v[ls] = 0.8 * t; v[lf] = 1.0 - 0.75 * t; ring.append(v)
            rings.append(ring)
        for i in range(nu):
            for j in range(nv):
                j2 = (j + 1) % nv; bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
        for q in range(150):                                                   # droplets breaking off the burst
            t = 0.25 + 1.0 * rnd.random() ** 0.8; c = path(min(t, 1.25))
            spread = 0.02 + 0.16 * t
            p = c + Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))) * spread
            tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=rnd.uniform(0.006, 0.02))
            for v in tmp.verts: v.co += p
            m_ = {}
            for v in tmp.verts:
                nvv = bm.verts.new(v.co); nvv[ls] = min(1.0, t / 1.25); nvv[lf] = 1.0; m_[v] = nvv
            for fc in tmp.faces: bm.faces.new([m_[v] for v in fc.verts])
            tmp.free()
        ob = GE.to_obj(f"CJET_{k}", bm, FXC, [M["foam"]], smooth_angle=80); ob.visible_shadow = False; ob["rev"] = 0.0
        out.append(ob)
    return out


def crack_web(M, cx=0.26, cz=-0.50):
    """B5 (g4fix): bold jagged spiderweb fracture across the lower third of the wall SECTION (just in front of y=0):
    radial branches with forks + 2 broken concentric rings, tapered ribbons; 's' = distance from the impact (0..1)."""
    rnd = random.Random(19); X0, X1, Z0, Z1 = -0.08, L.WALL_X1 - 0.01, -1.24, 0.30; yy = -0.012
    segs = []                                                                  # (p0, p1, width, s0, s1)
    def inside(p): return X0 <= p[0] <= X1 and Z0 <= p[1] <= Z1
    def branch(p, ang, length, w, s0, depth):
        n = int(length / 0.05) + 1; cur = p; s = s0
        for i in range(n):
            ang += rnd.uniform(-0.45, 0.45); step = 0.05 * rnd.uniform(0.7, 1.3)
            nxt = (cur[0] + step * math.cos(ang), cur[1] + step * math.sin(ang))
            if not inside(nxt): break
            s2 = s + step; segs.append((cur, nxt, w * (1 - 0.7 * i / n), s, s2)); cur, s = nxt, s2
            if depth < 2 and rnd.random() < 0.18:
                branch(cur, ang + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.0), length * 0.45, w * 0.6, s, depth + 1)
    for k in range(11):
        branch((cx, cz), 2 * math.pi * k / 11 + rnd.uniform(-0.2, 0.2), rnd.uniform(0.5, 1.0), 0.060, 0.0, 0)
    for rad in (0.16, 0.34):                                                   # broken concentric rings
        a = rnd.uniform(0, 1)
        while a < 2 * math.pi:
            a1 = a + rnd.uniform(0.25, 0.5); r0 = rad * rnd.uniform(0.85, 1.15); r1 = rad * rnd.uniform(0.85, 1.15)
            p0 = (cx + r0 * math.cos(a), cz + r0 * math.sin(a)); p1 = (cx + r1 * math.cos(a1), cz + r1 * math.sin(a1))
            if inside(p0) and inside(p1) and rnd.random() < 0.75: segs.append((p0, p1, 0.032, rad, rad + 0.05))
            a = a1 + rnd.uniform(0.05, 0.25)
    smax = max(sg[4] for sg in segs)
    bm = bmesh.new(); ls = bm.verts.layers.float.new("s")
    for (p0, p1, w, s0, s1) in segs:
        d = Vector((p1[0] - p0[0], p1[1] - p0[1])); L_ = d.length
        if L_ < 1e-4: continue
        nx, nz = -d.y / L_ * w / 2, d.x / L_ * w / 2
        vs = [bm.verts.new((p0[0] + nx, yy, p0[1] + nz)), bm.verts.new((p1[0] + nx * 0.8, yy, p1[1] + nz * 0.8)),
              bm.verts.new((p1[0] - nx * 0.8, yy, p1[1] - nz * 0.8)), bm.verts.new((p0[0] - nx, yy, p0[1] - nz))]
        for v, sv in zip(vs, (s0, s1, s1, s0)): v[ls] = sv / smax
        bm.faces.new(vs)
    ob = GE.to_obj("CRK_Web", bm, FXC, [M["crackweb"]], smooth_angle=0); ob.visible_shadow = False; ob["rev"] = 0.0
    return ob


def pulses(M, n=6):
    out = []
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.028)
        ob = GE.to_obj(f"PULSE_{k}", bm, FXC, [M["pulse"]], smooth_angle=80); ob.visible_shadow = False; out.append(ob)
    return out


def build(M, zfree, boulders, gaps, rim, section_fn):
    out = {"leaks": leaks(M, zfree, gaps), "splash": splashes(M, zfree, boulders)}
    out["lake"] = lake(M, rim, section_fn)
    out["cascade"] = cascade(M, zfree, rim)
    out["chev"] = chevrons(M); out["cjet"] = crack_jets(M); out["crk"] = crack_web(M); out["pulse"] = pulses(M)
    return out
