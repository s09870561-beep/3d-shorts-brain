"""Valley diorama heightfield, cutaway skirts (strata attribute), spillway corridor and water bodies.
Axes: X = river flow (upstream -X -> downstream +X); Y = 0 is the FRONT CUT through the river centre-line,
the block runs back to Y1; Z up. All geometry via bmesh, analytic heights (no booleans)."""
import math, bmesh
from mathutils import Vector, noise
import dm_common as C

X0, X1, Y0, Y1, ZB = -15.0, 15.0, 0.0, 13.0, -3.2
STEP = 0.125
RIVER_HALF, BANK, RIVER_DEPTH = 1.30, 2.55, 1.40
RIVER_WATER = 0.90                     # running depth above bed
RES_LEVEL = 4.40                       # reservoir surface (dam states)
CLAY_LEVEL = 0.08                      # clay-wall pond level (beat 2)

# ------------------------------------------------------------------ dam geometry (shared with dm_hero)
DAM_BASE_Z = -1.60
DAM_CREST_Z = 4.90
DAM_PROFILE = [(0.0, DAM_BASE_Z), (4.60, DAM_BASE_Z), (0.95, 4.20), (0.95, DAM_CREST_Z), (0.0, DAM_CREST_Z)]
DAM_TOE_X = 4.60
THIN_X = (-0.32, 0.0)
FRONT_EPS = 0.03                       # hero solids poke 3 cm out of the Y=0 cut (no coplanar z-fight)

# ------------------------------------------------------------------ spillway path (x, y, channel floor z)
SPILL = [(-2.45, 7.35, 4.06), (-0.55, 7.70, 4.05), (1.50, 7.85, 4.03), (3.55, 7.60, 3.98), (5.00, 7.05, 3.55),
         (6.00, 6.30, 2.30), (6.90, 5.25, 0.95), (7.60, 4.05, 0.08), (8.10, 2.95, -0.36), (8.40, 1.80, -0.80)]
SP_IN, SP_WALL = 0.42, 0.15            # inner half-width, wall thickness
SP_DEPTH = 0.55                        # floor -> wall top


def sm(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def floor_z(x):
    return 0.25 - 0.035 * x


def bed_z(x):
    return floor_z(x) - RIVER_DEPTH


def river_level(x):
    return bed_z(x) + RIVER_WATER


def spur(x):
    return math.exp(-((x - 1.8) / 3.2) ** 2)


def hill_start(x):
    return 4.8 - 1.7 * spur(x) + 2.4 * sm(6.0, 11.5, x) + 0.6 * sm(-6, -15, x)


def h_nat(x, y):
    f = floor_z(x)
    ys = hill_start(x)
    s = sm(ys, ys + 5.6, y)
    n = noise.fractal(Vector((x * 0.16 + 3.1, y * 0.16 + 1.7, 0.37)), 0.55, 2.0, 3)
    ridge = 7.0 + 1.1 * n + 0.6 * math.sin(x * 0.45 + 0.8)
    micro = 0.07 * noise.noise(Vector((x * 0.55, y * 0.55, 1.7)))
    h = f + s * ridge + micro * (1 - s)
    r = 1 - sm(RIVER_HALF, BANK, abs(y))
    h -= RIVER_DEPTH * r
    h += 0.04 * noise.noise(Vector((x * 1.3, y * 1.3, 4.2))) * r      # pebbly bed undulation
    return h


def _seg_closest(px, py):
    """Nearest point on SPILL polyline -> (dist, floor_z, s_along, tangent)."""
    best = (1e9, 0.0, 0.0, (1.0, 0.0)); acc = 0.0
    for (ax, ay, az), (bx, by, bz) in zip(SPILL[:-1], SPILL[1:]):
        dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy; L = math.sqrt(L2)
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
        qx, qy = ax + t * dx, ay + t * dy
        d = math.hypot(px - qx, py - qy)
        if d < best[0]:
            best = (d, az + t * (bz - az), acc + t * L, (dx / L, dy / L))
        acc += L
    return best


def spill_len():
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(SPILL[:-1], SPILL[1:]))


def h_spill(x, y):
    """Natural terrain with the spillway corridor carved / embanked."""
    h = h_nat(x, y)
    d, f, _, _ = _seg_closest(x, y)
    outer = SP_IN + SP_WALL
    if d > outer + 2.6:
        return h
    top = f + SP_DEPTH - 0.04
    if d <= outer - 0.02:
        return f - 0.20                                   # hidden under the stone lining
    if d <= outer + 0.10:
        return top
    w = sm(outer + 0.10, outer + 2.6, d)
    return top + (h - top) * w


def height_fn(variant):
    return h_spill if variant == "spill" else h_nat


# ------------------------------------------------------------------ terrain object
def build_terrain(name, variant, mat_top, mat_side):
    H = height_fn(variant)
    nx, ny = int(round((X1 - X0) / STEP)), int(round((Y1 - Y0) / STEP))
    xs = [X0 + i * (X1 - X0) / nx for i in range(nx + 1)]
    ys = [Y0 + j * (Y1 - Y0) / ny for j in range(ny + 1)]
    bm = bmesh.new()
    dl = bm.verts.layers.float.new("depth")      # strata depth below the local top surface
    bw = bm.verts.layers.float.new("bedw")       # river-bed weight (sand/pebble instead of grass)
    sp = bm.verts.layers.float.new("spill")      # spillway corridor weight (carved bank tint)
    top = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            v = bm.verts.new((x, y, H(x, y)))
            v[dl] = 0.0
            v[bw] = 1 - sm(1.85, 2.30, abs(y))
            if variant == "spill":
                d = _seg_closest(x, y)[0]
                v[sp] = 1 - sm(SP_IN + SP_WALL + 0.1, SP_IN + SP_WALL + 2.2, d)
            top[i, j] = v
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]))
            f.material_index = 0; f.smooth = True
    # skirts: front (y=Y0), back (y=Y1), left (x=X0), right (x=X1); bottom
    def skirt(edge_top, outward):
        bots = []
        for v in edge_top:
            b = bm.verts.new((v.co.x, v.co.y, ZB)); b[dl] = v.co.z - ZB; b[bw] = v[bw]; b[sp] = v[sp]
            bots.append(b)
        for k in range(len(edge_top) - 1):
            a, b2, c, d = edge_top[k], edge_top[k + 1], bots[k + 1], bots[k]
            quad = (a, d, c, b2) if outward else (a, b2, c, d)
            f = bm.faces.new(quad); f.material_index = 1; f.smooth = False
        return bots
    fb = skirt([top[i, 0] for i in range(nx + 1)], True)
    bb = skirt([top[i, ny] for i in range(nx + 1)], False)
    lb = skirt([top[0, j] for j in range(ny + 1)], False)
    rb = skirt([top[nx, j] for j in range(ny + 1)], True)
    ring = fb + rb[1:] + list(reversed(bb))[1:] + list(reversed(lb))[1:-1]
    bot = bm.faces.new(ring)
    bot.material_index = 1
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = C.obj_from_bm(name, bm, "01_Terrain")
    ob.data.materials.append(mat_top); ob.data.materials.append(mat_side)
    return ob


# ------------------------------------------------------------------ water bodies
def build_water(name, x0, x1, level, variant, mat, ymax=Y1, step=0.2, cap_left=False, cap_right=False,
                y_front=-0.006, collection="03_Build"):
    """Water volume shell: top grid (cells under the level), front section at Y=0, optional X caps.
    level(x) -> surface z. Vertex attr 'wd' = depth below surface (0 on top)."""
    H = height_fn(variant)
    nx = max(1, int(round((x1 - x0) / step))); ny = max(1, int(round((ymax - Y0) / step)))
    xs = [x0 + i * (x1 - x0) / nx for i in range(nx + 1)]
    ys = [Y0 + j * (ymax - Y0) / ny for j in range(ny + 1)]
    bm = bmesh.new(); wd = bm.verts.layers.float.new("wd")
    V = {}
    def tv(i, j):
        if (i, j) not in V:
            x, y = xs[i], ys[j]
            v = bm.verts.new((x, y_front if j == 0 else y, level(x))); v[wd] = 0.0; V[i, j] = v
        return V[i, j]
    for i in range(nx):
        for j in range(ny):
            hs = [H(xs[a], ys[b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            lv = level((xs[i] + xs[i + 1]) / 2)
            if min(hs) < lv + 0.02:
                f = bm.faces.new((tv(i, j), tv(i + 1, j), tv(i + 1, j + 1), tv(i, j + 1))); f.smooth = True
    # front section
    for i in range(nx):
        za, zb = H(xs[i], 0.0), H(xs[i + 1], 0.0)
        la, lb = level(xs[i]), level(xs[i + 1])
        if za >= la and zb >= lb:
            continue
        ba = bm.verts.new((xs[i], y_front, min(za, la) - 0.05)); ba[wd] = la - ba.co.z
        bb = bm.verts.new((xs[i + 1], y_front, min(zb, lb) - 0.05)); bb[wd] = lb - bb.co.z
        f = bm.faces.new((tv(i, 0), ba, bb, tv(i + 1, 0))); f.smooth = False
    def cap(i, xpos, flip):
        for j in range(ny):
            za, zb = H(xpos, ys[j]), H(xpos, ys[j + 1]); lv = level(xpos)
            if za >= lv and zb >= lv:
                continue
            a = tv(i, j); b = tv(i, j + 1)
            ba = bm.verts.new((a.co.x, a.co.y, min(za, lv) - 0.05)); ba[wd] = lv - ba.co.z
            bb = bm.verts.new((b.co.x, b.co.y, min(zb, lv) - 0.05)); bb[wd] = lv - bb.co.z
            bm.faces.new((a, b, bb, ba) if flip else (a, ba, bb, b)).smooth = False
    if cap_left:
        cap(0, x0, False)
    if cap_right:
        cap(nx, x1, True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    ob = C.obj_from_bm(name, bm, collection, mat)
    ob.visible_shadow = False
    return ob


def build_spill_water(name, mat, depth=0.20, collection="03_Build"):
    """Ribbon of running water inside the spillway lining (attr 'slope' for white-water on the chute)."""
    pts = []
    for (ax, ay, az), (bx, by, bz) in zip(SPILL[:-1], SPILL[1:]):
        L = math.hypot(bx - ax, by - ay); n = max(2, int(L / 0.18))
        for k in range(n):
            t = k / n; pts.append((ax + t * (bx - ax), ay + t * (by - ay), az + t * (bz - az)))
    pts.append(SPILL[-1])
    bm = bmesh.new(); sl = bm.verts.layers.float.new("slope"); wd = bm.verts.layers.float.new("wd")
    rows = []
    for k, (x, y, z) in enumerate(pts):
        a = pts[max(0, k - 1)]; b = pts[min(len(pts) - 1, k + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1.0
        nxv, nyv = -ty / L, tx / L
        slope = abs(b[2] - a[2]) / L
        row = []
        for s in (-SP_IN + 0.01, 0.0, SP_IN - 0.01):
            v = bm.verts.new((x + nxv * s, y + nyv * s, z + depth)); v[sl] = slope; v[wd] = 0.0; row.append(v)
        rows.append(row)
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for c in range(2):
            bm.faces.new((r0[c], r0[c + 1], r1[c + 1], r1[c])).smooth = True
    bm.normal_update()
    ob = C.obj_from_bm(name, bm, collection, mat); ob.visible_shadow = False
    return ob
