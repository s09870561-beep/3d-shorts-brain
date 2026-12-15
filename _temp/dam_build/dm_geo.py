"""Procedural geometry kit for the dam hero assemblies (bmesh, world-space, identity object transforms)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import dm_common as C


# ---------------------------------------------------------------- mesh object from bmesh with material slots
def to_obj(name, bm, cname, mats, smooth_angle=None, sid_layer=None):
    me = bpy.data.meshes.get(name)
    if me is not None and me.users == 0: bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    for m in mats: me.materials.append(m)
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    if smooth_angle is not None:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        try: me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        except AttributeError: pass
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, me); C.coll(cname).objects.link(ob)
    return ob


def face_attr(bm, name="sid"):
    lay = bm.faces.layers.float.get(name) or bm.faces.layers.float.new(name)
    return lay


# ---------------------------------------------------------------- primitives (all append into bm)
def box(bm, c, size, rot=None, bevel=0.0, seg=2, mat=0, sid=None, lay=None):
    c = Vector(c); hx_, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    R = rot if rot is not None else Matrix.Identity(3)
    tmp = bmesh.new()
    vs = [tmp.verts.new(c + R @ Vector((sx * hx_, sy * hy, sz * hz))) for sx, sy, sz in
          ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        tmp.faces.new([vs[i] for i in f])
    if bevel > 0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(bevel, min(size) * 0.45), segments=seg, profile=0.5, affect="EDGES")
    _merge(bm, tmp, mat, sid, lay)


def _merge(bm, tmp, mat=0, sid=None, lay=None):
    """append tmp bmesh into bm, set material index (+ optional per-face sid)."""
    me = bpy.data.meshes.new("_tmp"); tmp.to_mesh(me); tmp.free()
    n0 = len(bm.faces)
    bm.from_mesh(me); bpy.data.meshes.remove(me)
    bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]:
        f.material_index = mat
        if lay is not None and sid is not None: f[lay] = sid


def frame_from_axis(d):
    d = Vector(d).normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
    x = up.cross(d).normalized(); y = d.cross(x)
    return Matrix((x, y, d)).transposed()


def cyl(bm, p0, p1, r, r1=None, seg=32, cap=True, mat=0, bevel=0.0, sid=None, lay=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    R = frame_from_axis(d); r1 = r if r1 is None else r1
    tmp = bmesh.new()
    res = bmesh.ops.create_cone(tmp, cap_ends=cap, cap_tris=False, segments=seg, radius1=r, radius2=r1, depth=L)
    M = Matrix.Translation((p0 + p1) / 2) @ R.to_4x4()
    bmesh.ops.transform(tmp, matrix=M, verts=tmp.verts)
    if bevel > 0 and cap:
        rim = [e for e in tmp.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.3]
        if rim: bmesh.ops.bevel(tmp, geom=rim, offset=bevel, segments=2, profile=0.5, affect="EDGES")
    _merge(bm, tmp, mat, sid, lay)


def tube(bm, p0, p1, r_out, r_in, seg=40, mat=0):
    """hollow pipe with thickness (open ends show wall)"""
    p0, p1 = Vector(p0), Vector(p1); R = frame_from_axis(p1 - p0)
    tmp = bmesh.new(); rings = []
    for (p, rr) in ((p0, r_out), (p1, r_out), (p1, r_in), (p0, r_in)):
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ring.append(tmp.verts.new(p + R @ Vector((math.cos(a) * rr, math.sin(a) * rr, 0))))
        rings.append(ring)
    for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 0)):
        for k in range(seg):
            k2 = (k + 1) % seg
            tmp.faces.new((rings[a_][k], rings[a_][k2], rings[b_][k2], rings[b_][k]))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    _merge(bm, tmp, mat)


def torus(bm, c, axis, R_, r, seg=48, seg2=10, mat=0):
    M = Matrix.Translation(Vector(c)) @ frame_from_axis(axis).to_4x4()
    tmp = bmesh.new(); V = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(seg2):
            b = 2 * math.pi * j / seg2
            p = Vector(((R_ + r * math.cos(b)) * math.cos(a), (R_ + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            ring.append(tmp.verts.new(M @ p))
        V.append(ring)
    for i in range(seg):
        for j in range(seg2):
            i2, j2 = (i + 1) % seg, (j + 1) % seg2
            tmp.faces.new((V[i][j], V[i2][j], V[i2][j2], V[i][j2]))
    _merge(bm, tmp, mat)


def hexbolt(bm, p, axis, s=0.012, h=0.008, mat=0):
    p = Vector(p); d = Vector(axis).normalized()
    cyl(bm, p, p + d * h, s, seg=6, mat=mat)
    cyl(bm, p + d * h, p + d * (h + s * 0.7), s * 0.45, seg=8, mat=mat)


def bolt_ring(bm, c, axis, R_, n, s=0.011, h=0.008, mat=0, phase=0.0):
    M = frame_from_axis(axis); c = Vector(c)
    for k in range(n):
        a = 2 * math.pi * k / n + phase
        hexbolt(bm, c + M @ Vector((math.cos(a) * R_, math.sin(a) * R_, 0)), axis, s, h, mat)


def flange(bm, c, axis, r_pipe, r_fl, th, nbolt=12, mat=0, bmat=None):
    d = Vector(axis).normalized(); c = Vector(c)
    cyl(bm, c - d * th / 2, c + d * th / 2, r_fl, seg=48, mat=mat, bevel=th * 0.2)
    bolt_ring(bm, c + d * th / 2, d, (r_pipe + r_fl) / 2, nbolt, s=th * 0.55, h=th * 0.4, mat=bmat if bmat is not None else mat)
    bolt_ring(bm, c - d * th / 2, -d, (r_pipe + r_fl) / 2, nbolt, s=th * 0.55, h=th * 0.4, mat=bmat if bmat is not None else mat)


def rivet_ring(bm, c, axis, R_, n, rr=0.0045, mat=0):
    M = frame_from_axis(axis); c = Vector(c)
    for k in range(n):
        a = 2 * math.pi * k / n
        p = c + M @ Vector((math.cos(a) * R_, math.sin(a) * R_, 0))
        tmp = bmesh.new(); bmesh.ops.create_uvsphere(tmp, u_segments=8, v_segments=5, radius=rr)
        bmesh.ops.translate(tmp, vec=p, verts=tmp.verts); _merge(bm, tmp, mat)


def catenary(p0, p1, sag, n=40):
    p0, p1 = Vector(p0), Vector(p1); pts = []
    for i in range(n + 1):
        t = i / n; p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    return pts


def curve_obj(name, pts, r, cname, mat, res=6):
    cu = bpy.data.curves.get(name) or bpy.data.curves.new(name, "CURVE")
    cu.splines.clear(); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res // 2; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    cu.materials.clear(); cu.materials.append(mat)
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, cu); C.coll(cname).objects.link(ob); return ob


# ---------------------------------------------------------------- coursed stone wall along a polyline
def stone_wall(bm, path, z0_fn, height, thick, course=(0.09, 0.13), length=(0.14, 0.30), gap=0.008, seed=1,
               mat=0, lay=None, batter=0.0, side=1.0, bevel=0.012):
    """Individually beveled stones in courses along path [(x,y),...]. z0_fn(x,y) = wall base height.
    'batter' leans the face back (m per m); stones get random size/rotation jitter."""
    rnd = random.Random(seed)
    segs = list(zip(path, path[1:]))
    for (ax, ay), (bx, by) in segs:
        a, b = Vector((ax, ay, 0)), Vector((bx, by, 0)); d = (b - a); L = d.length; d.normalize()
        nrm = Vector((-d.y, d.x, 0)) * side
        z = 0.0; row = 0
        while z < height - 0.03:
            h = min(rnd.uniform(*course), height - z)
            u = rnd.uniform(0, 0.12) if row % 2 else 0.0
            while u < L - 0.02:
                l = min(rnd.uniform(*length), L - u)
                if l < 0.05: break
                mid = a + d * (u + l / 2)
                zb = z0_fn(mid.x, mid.y)
                off = nrm * (-batter * (z + h / 2))
                c = mid + off + Vector((0, 0, zb + z + h / 2))
                R = Matrix.Rotation(math.atan2(d.y, d.x), 3, "Z") @ Matrix.Rotation(rnd.uniform(-0.03, 0.03), 3, "X") @ Matrix.Rotation(rnd.uniform(-0.04, 0.04), 3, "Y")
                bulge = rnd.uniform(-0.006, 0.010)
                c = c + nrm * bulge
                box(bm, c, (l - gap, thick * rnd.uniform(0.9, 1.0), h - gap), R, bevel=bevel * rnd.uniform(0.8, 1.4), seg=2, mat=mat,
                    sid=rnd.random(), lay=lay)
                u += l
            z += h; row += 1


# ---------------------------------------------------------------- 2D voronoi fracture of a rectangle (for the thin wall)
def voronoi_cells(rect, seeds):
    """rect=(u0,u1,v0,v1); returns list of convex polygons [(u,v),...] (half-plane clipping)."""
    u0, u1, v0, v1 = rect; cells = []
    for i, s in enumerate(seeds):
        poly = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for j, t in enumerate(seeds):
            if i == j or not poly: continue
            mx, my = (s[0] + t[0]) / 2, (s[1] + t[1]) / 2; nx, ny = t[0] - s[0], t[1] - s[1]
            def inside(p): return (p[0] - mx) * nx + (p[1] - my) * ny <= 0
            out = []
            for k in range(len(poly)):
                P, Q = poly[k], poly[(k + 1) % len(poly)]
                ip, iq = inside(P), inside(Q)
                if ip: out.append(P)
                if ip != iq:
                    dp = (P[0] - mx) * nx + (P[1] - my) * ny; dq = (Q[0] - mx) * nx + (Q[1] - my) * ny
                    tt = dp / (dp - dq); out.append((P[0] + (Q[0] - P[0]) * tt, P[1] + (Q[1] - P[1]) * tt))
            poly = out
        if len(poly) >= 3: cells.append(poly)
    return cells


def prism(bm, poly_uv, to3d, t0, t1, mat=0, mat_side=None):
    """extrude a 2D polygon between thickness t0..t1; to3d(u, v, t) -> Vector"""
    tmp = bmesh.new()
    A = [tmp.verts.new(to3d(u, v, t0)) for u, v in poly_uv]
    B = [tmp.verts.new(to3d(u, v, t1)) for u, v in poly_uv]
    tmp.faces.new(A[::-1]); tmp.faces.new(B)
    n = len(A)
    for k in range(n):
        tmp.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    _merge(bm, tmp, mat)
