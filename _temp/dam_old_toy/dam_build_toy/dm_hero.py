"""Hero engineering assemblies + village for the dam diorama (bmesh only, seated on the analytic terrain)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import dm_common as C
import dm_terrain as T

# ------------------------------------------------------------------ primitives
def _orient(p0, p1):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    q = d.normalized().to_track_quat("Z", "Y") if d.length > 1e-9 else Matrix.Identity(3).to_quaternion()
    return Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4(), d.length


def cyl(bm, p0, p1, r0, r1=None, seg=20, cap=True):
    M, L = _orient(p0, p1)
    return bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r0,
                                 radius2=r0 if r1 is None else r1, depth=L, matrix=M)["verts"]


def box(bm, c, s, rot_z=0.0, M=None):
    m = Matrix.Translation(c) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((*s, 1))
    if M is not None: m = M @ m
    return bmesh.ops.create_cube(bm, size=1.0, matrix=m)["verts"]


def torus(bm, center, axis, R, r, seg=32, rseg=10):
    q = Vector(axis).normalized().to_track_quat("Z", "Y").to_matrix()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            ring.append(bm.verts.new(Vector(center) + q @ p))
        rings.append(ring)
    for i in range(seg):
        A, B = rings[i], rings[(i + 1) % seg]
        for j in range(rseg):
            bm.faces.new((A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg])).smooth = True


def finish(name, bm, coll, mat, smooth=False, shadow=True):
    bm.normal_update()
    o = C.obj_from_bm(name, bm, coll, mat, smooth=smooth)
    o.visible_shadow = shadow
    return o


def smooth_by_angle(o, deg=40):
    try: o.data.set_sharp_from_angle(angle=math.radians(deg))
    except Exception: pass
    for p in o.data.polygons: p.use_smooth = True


# ------------------------------------------------------------------ Kenney asset import (CC0, low-poly)
KDIR = C.os.path.join(C.KENNEY, "nature-kit", "Models", "GLTF format")


def kenney_source(stem):
    """Import a Kenney glb once -> single merged mesh datablock (transforms applied, metres = Kenney units)."""
    key = "KN_" + stem
    if key in bpy.data.meshes: return bpy.data.meshes[key]
    before = set(bpy.data.objects)
    fp = C.os.path.join(KDIR, stem + ".glb"); assert C.os.path.exists(fp), fp
    bpy.ops.import_scene.gltf(filepath=fp, directory=KDIR + C.os.sep, files=[{"name": stem + ".glb"}])
    new = [o for o in bpy.data.objects if o not in before]
    bm = bmesh.new(); mats = []
    for o in new:
        if o.type != "MESH": continue
        tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_world)
        remap = []
        for ms in o.data.materials:
            if ms not in mats: mats.append(ms)
            remap.append(mats.index(ms))
        for f in tmp.faces:
            f.material_index = remap[f.material_index] if remap else 0
        me_tmp = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_tmp); tmp.free()
        bm.from_mesh(me_tmp); bpy.data.meshes.remove(me_tmp)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))  # Kenney origin = tile corner
    me = bpy.data.meshes.new(key)
    for ms in mats: me.materials.append(ms)          # slots BEFORE to_mesh (memory: indices reset otherwise)
    bm.to_mesh(me); bm.free()
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    return me


def kenney_place(name, stem, loc, height, rot_z=0.0, coll="05_Foliage", sink=0.06, shadow=False, fit="h", width=None):
    me = kenney_source(stem)
    zs = [v.co.z for v in me.vertices]; h0 = max(zs) - min(zs)
    s = height / max(h0, 1e-6)
    if fit == "max":                     # height target, but never wider than 1.25 x height
        wmax = max(max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices),
                   max(v.co.y for v in me.vertices) - min(v.co.y for v in me.vertices))
        s = min(s, 1.25 * height / max(wmax, 1e-6))
    o = bpy.data.objects.new(name, me); C.coll(coll).objects.link(o)
    sxy = s
    if width is not None:                 # chunky boulders: own footprint width, height stretched to target
        wmax = max(max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices),
                   max(v.co.y for v in me.vertices) - min(v.co.y for v in me.vertices))
        sxy = width / max(wmax, 1e-6)
    o.scale = (sxy, sxy, s); o.rotation_euler = (0, 0, rot_z)
    o.location = (loc[0], loc[1], loc[2] - min(zs) * s - sink * height)
    o.visible_shadow = shadow
    return o


def retint_kenney():
    """Kenney flat colours -> our palette (bright valley greens, warm bark)."""
    import dm_mats as MT
    for me in [m for m in bpy.data.meshes if m.name.startswith("KN_")]:
        for ms in me.materials:
            if ms is None or ms.get("dam_tinted"): continue
            ms["dam_tinted"] = 1
            nm = ms.name.lower()
            bs = next((n for n in ms.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if ms.use_nodes else None
            if bs is None: continue
            for l in list(bs.inputs["Base Color"].links): ms.node_tree.links.remove(l)
            if "leaf" in nm or "green" in nm:
                c = MT.lin("#3F8A3A") if "dark" not in nm else MT.lin("#2E6E34")
            elif nm.startswith("grass"):
                c = MT.lin("#5C9A3A")
            elif nm.startswith("dirt"):
                c = MT.lin("#8C6A4A")
            elif "wood" in nm or "bark" in nm or "trunk" in nm:
                c = MT.lin("#6E4A2E")
            elif "stone" in nm or "rock" in nm:
                c = MT.lin("#8E887E")
            else:
                c = tuple(bs.inputs["Base Color"].default_value)[:3]
            bs.inputs["Base Color"].default_value = (*c, 1)
            bs.inputs["Roughness"].default_value = 0.8
            try: bs.inputs["Specular IOR Level"].default_value = 0.3
            except KeyError: pass


# ------------------------------------------------------------------ beat 1-3: boulders + clay
def boulders(M):
    rnd = random.Random(7); H = T.h_nat; out = []
    stems = ["rock_largeA", "rock_largeB", "rock_largeC", "rock_largeD", "rock_largeE", "rock_largeF"]
    # one chunky interlocking row straight across the channel (bank to bank), gaps left for the water to blast through
    ys = [0.62, 1.45, 2.18, 2.80]
    for k, y in enumerate(ys):
        st = stems[k % len(stems)]; size = max(0.55, min(1.8, (0.40 - H(0.0, y)) / 0.90)) * rnd.uniform(0.96, 1.04)
        x = rnd.uniform(-0.10, 0.10)
        out.append(kenney_place(f"BOULDER_{k:02d}", st, (x, y, H(x, y)), size, rnd.uniform(0, 6.28), "03_Build",
                                sink=0.10, shadow=True, width=rnd.uniform(1.15, 1.35)))
    for o in out:
        mn = min((o.matrix_basis @ v.co).y for v in o.data.vertices)
        if mn < 0.03: o.location.y += 0.03 - mn                    # never break the Y=0 cut
        for s in o.material_slots:
            s.link = "OBJECT"; s.material = M["rock"]
    return out


def clay_plugs(M):
    rnd = random.Random(11); H = T.h_nat; obs = []
    for k, y in enumerate([0.12, 1.04, 1.84, 2.50]):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts:
            n = 0.10 * math.sin(v.co.x * 5 + k) * math.cos(v.co.y * 4) + 0.06 * math.sin(v.co.z * 7)
            v.co *= 1 + n
        sx, sy, sz = 0.55, 0.36, rnd.uniform(0.55, 0.70)
        z0 = min(H(-0.45, y), 0.30 - 1.0 * sz)
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((-0.42, max(y, 0.42), z0 + sz * 0.55)) @ Matrix.Diagonal((sx, sy, sz, 1)))
        for v in bm.verts:
            if v.co.y < 0.03: v.co.y = 0.03
        o = finish(f"CLAY_{k:02d}", bm, "03_Build", M["clay"], smooth=True); obs.append(o)
    # continuous upstream seal wedge (packed clay face) over the boulder line
    bm = bmesh.new(); prof = []
    ys = [0.03 + i * 0.15 for i in range(int(2.85 / 0.15) + 1)]
    for y in ys:
        g = H(-0.9, y); top = max(g + 0.05, min(T.CLAY_LEVEL + 0.10, 1.05))
        if g > top: top = g + 0.02
        prof.append([bm.verts.new((-1.25, y, g - 0.15)), bm.verts.new((-0.55, y, top)), bm.verts.new((-0.25, y, top)), bm.verts.new((-0.25, y, g - 0.15))])
    for a, b in zip(prof[:-1], prof[1:]):
        for i in range(3):
            bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    bm.faces.new(list(reversed(prof[0]))); bm.faces.new(prof[-1])
    obs.append(finish("CLAY_Seal", bm, "03_Build", M["clay"], smooth=False))
    return obs


def foam_patches(M, xs_ys, prefix="FOAM_", level=T.river_level):
    rnd = random.Random(3); obs = []
    for k, (x, y, r) in enumerate(xs_ys):
        bm = bmesh.new(); ring = []
        for i in range(18):
            a = 2 * math.pi * i / 18; rr = r * (0.75 + 0.35 * rnd.random())
            ring.append(bm.verts.new((x + math.cos(a) * rr * 1.6, max(0.02, y + math.sin(a) * rr), level(x) + 0.012)))
        bm.faces.new(ring)
        obs.append(finish(f"{prefix}{k:02d}", bm, "07_FX_Overlays", M["foam"], shadow=False))
    return obs


# ------------------------------------------------------------------ beat 4: spillway
def spillway(M):
    S = T.SPILL; pts = []
    for (ax, ay, az), (bx, by, bz) in zip(S[:-1], S[1:]):
        L = math.hypot(bx - ax, by - ay); n = max(2, int(L / 0.15))
        for k in range(n):
            t = k / n; pts.append((ax + t * (bx - ax), ay + t * (by - ay), az + t * (bz - az)))
    pts.append(S[-1])
    W, I, D, FL = T.SP_IN + T.SP_WALL, T.SP_IN, T.SP_DEPTH, 0.22
    prof = [(-W, D), (-W, -FL), (W, -FL), (W, D), (I, D), (I, 0.0), (-I, 0.0), (-I, D)]
    plen = [0.0]
    for a, b in zip(prof, prof[1:] + prof[:1]): plen.append(plen[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    rings, acc = [], 0.0
    for k, (x, y, z) in enumerate(pts):
        a = pts[max(0, k - 1)]; b = pts[min(len(pts) - 1, k + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1.0
        nx_, ny_ = -ty / L, tx / L
        if k: acc += math.hypot(x - pts[k - 1][0], y - pts[k - 1][1])
        rings.append(([bm.verts.new((x + nx_ * s, y + ny_ * s, z + h)) for s, h in prof], acc))
    nP = len(prof)
    for (r0, u0), (r1, u1) in zip(rings[:-1], rings[1:]):
        for i in range(nP):
            j = (i + 1) % nP
            f = bm.faces.new((r0[i], r1[i], r1[j], r0[j]))
            for lp, (u, v) in zip(f.loops, ((u0, plen[i]), (u1, plen[i]), (u1, plen[i + 1]), (u0, plen[i + 1]))):
                lp[uvl].uv = (u, v)
    for (ring, u), flip in ((rings[0], True), (rings[-1], False)):          # U-shaped end caps
        for quad in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):
            vs = [ring[q] for q in quad]
            f = bm.faces.new(list(reversed(vs)) if flip else vs)
            for lp in f.loops: lp[uvl].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = finish("SPILLWAY_Channel", bm, "03_Build", M["stone"])
    return o


# ------------------------------------------------------------------ beat 5: thin wall + crack/leaks
def thin_wall(M):
    x0, x1 = T.THIN_X
    bm = bmesh.new(); box(bm, ((x0 + x1) / 2, (-T.FRONT_EPS + 8.6) / 2, (T.DAM_BASE_Z + T.DAM_CREST_Z) / 2),
                          (x1 - x0, 8.6 + T.FRONT_EPS, T.DAM_CREST_Z - T.DAM_BASE_Z))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.025, segments=2, affect="EDGES", profile=0.5)
    wall = finish("WALL_Thin", bm, "03_Build", M["wallconc"])
    smooth_by_angle(wall, 35)
    # glowing zig-zag crack: across the front section face and back along the downstream face, near the base
    rnd = random.Random(5); zc = -0.55
    bm = bmesh.new()
    def ribbon(points, normal, w):
        vs = []
        for k, p in enumerate(points):
            a = Vector(points[max(0, k - 1)]); b = Vector(points[min(len(points) - 1, k + 1)])
            t = (b - a).normalized(); side = Vector(normal).cross(t).normalized() * w * (0.6 + 0.4 * math.sin(k * 1.7))
            vs.append((bm.verts.new(Vector(p) + side), bm.verts.new(Vector(p) - side)))
        for (a1, a2), (b1, b2) in zip(vs[:-1], vs[1:]): bm.faces.new((a1, b1, b2, a2))
    yf = -T.FRONT_EPS - 0.004
    front = [(x0 + (x1 - x0) * t, yf, zc + 0.18 * math.sin(t * 9) + rnd.uniform(-0.05, 0.05)) for t in [i / 8 for i in range(9)]]
    ribbon(front, (0, -1, 0), 0.05)
    down = [(x1 + 0.004, yf + 0.0 + t * 3.6, zc + 0.2 * math.sin(t * 13) * (1 - 0.3 * t) + rnd.uniform(-0.06, 0.06)) for t in [i / 26 for i in range(27)]]
    ribbon(down, (1, 0, 0), 0.05)
    for (yb, zb) in ((0.7, zc), (1.6, zc), (2.6, zc)):                    # branches
        br = [(x1 + 0.004, yb + 0.25 * t + rnd.uniform(-0.03, 0.03), zb + 0.55 * t) for t in [i / 6 for i in range(7)]]
        ribbon(br, (1, 0, 0), 0.016)
    finish("CRACK_Glow", bm, "07_FX_Overlays", M["crack"], shadow=False)
    # leak jets spurting downstream out of the crack (parabolic tubes)
    for k, y in enumerate((0.45, 1.25, 2.05, 2.95)):
        bm = bmesh.new(); pts = []
        v0 = 1.6 + 0.3 * rnd.random()
        for i in range(14):
            t = i / 13 * 0.62; pts.append(Vector((x1 + 0.02 + v0 * t, y + 0.1 * t, zc + 0.1 + 0.9 * t - 4.9 * t * t)))
        for a, b in zip(pts[:-1], pts[1:]): cyl(bm, a, b, 0.035 + 0.02 * (a - pts[0]).length / 1.2, seg=10)
        o = finish(f"LEAK_{k}", bm, "07_FX_Overlays", M["jet"], shadow=False)
    return wall


# ------------------------------------------------------------------ beat 6: gravity dam
def gravity_dam(M):
    prof = [(0.0, T.DAM_BASE_Z), (T.DAM_TOE_X, T.DAM_BASE_Z), (0.95, 4.20), (0.95, T.DAM_CREST_Z), (0.0, T.DAM_CREST_Z), (0.0, 4.20)]
    ys = [-T.FRONT_EPS] + [0.4 * i for i in range(1, 25)]
    bm = bmesh.new(); rings = [[bm.verts.new((x, y, z)) for x, z in prof] for y in ys]
    n = len(prof)
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for ring, flip in ((rings[0], False), (rings[-1], True)):
        for q in ((0, 1, 2, 5), (5, 2, 3, 4)):
            vs = [ring[i] for i in q]; bm.faces.new(list(reversed(vs)) if flip else vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    crest_edges = [e for e in bm.edges if all(abs(v.co.z - T.DAM_CREST_Z) < 1e-4 for v in e.verts) or
                   (all(abs(v.co.y + T.FRONT_EPS) < 1e-4 for v in e.verts))]
    bmesh.ops.bevel(bm, geom=crest_edges, offset=0.03, segments=2, affect="EDGES", profile=0.5)
    dam = finish("DAM_Gravity", bm, "03_Build", M["concrete"]); smooth_by_angle(dam, 30)
    bm = bmesh.new()                                                     # crest parapets
    for x in (0.06, 0.89):
        box(bm, (x, 4.6, T.DAM_CREST_Z + 0.07), (0.10, 9.3, 0.14))
    finish("DAM_Parapet", bm, "03_Build", M["concrete"])
    return dam


def pressure_arrows(M, x_face, name):
    """Stacked cyan arrows in front of the reservoir section; length grows linearly with depth (hydrostatic)."""
    lvl, yv = T.RES_LEVEL, -0.16
    bed = T.h_nat(x_face - 0.4, 0.0)
    rows = 8; dmax = lvl - bed - 0.25
    bm = bmesh.new(); tails = []
    for i in range(rows):
        d = 0.40 + (dmax - 0.40) * i / (rows - 1); z = lvl - d
        L = 0.18 + 0.62 * d; r = 0.032 + 0.011 * d; hl = 0.16 + 0.045 * d
        tip = Vector((x_face - 0.05, yv, z)); tail = tip - Vector((L, 0, 0))
        cyl(bm, tail, tip - Vector((hl, 0, 0)), r, seg=14)
        cyl(bm, tip - Vector((hl, 0, 0)), tip, r * 2.5, 0.0, seg=14)
        tails.append(tail)
    o = finish(name, bm, "07_FX_Overlays", M["arrow"], smooth=False, shadow=False)
    bm = bmesh.new()                                                     # triangle envelope (hypotenuse + face edge)
    top = Vector((x_face - 0.05, yv, lvl)); cyl(bm, top, tails[-1], 0.022, seg=10)
    cyl(bm, top, Vector((x_face - 0.05, yv, tails[-1].z)), 0.018, seg=10)
    cyl(bm, tails[-1], Vector((x_face - 0.05, yv, tails[-1].z)), 0.018, seg=10)
    finish(name + "_Edge", bm, "07_FX_Overlays", M["arrow"], shadow=False)
    return o


# ------------------------------------------------------------------ beats 7-8: penstock, gate, Pelton, generator, grid
PY, PZ, PR = 1.05, -0.08, 0.24
WHEEL = Vector((6.95, PY, PZ + 0.78))
GEN_Y = (2.70, 3.70)


def penstock(M):
    bm = bmesh.new()
    cyl(bm, (-0.55, PY, PZ), (4.95, PY, PZ), PR, seg=28)
    cyl(bm, (-0.75, PY, PZ), (-0.50, PY, PZ), PR * 1.6, PR, seg=28)                     # bellmouth intake
    cyl(bm, (5.35, PY, PZ), (5.62, PY, PZ), PR, seg=28)
    cyl(bm, (5.62, PY, PZ), (5.98, PY, PZ), PR, 0.11, seg=28)                           # nozzle
    o = finish("PIPE_Penstock", bm, "04_Props", M["blue"]); smooth_by_angle(o, 50)
    bm = bmesh.new()
    for x in (4.15, 4.93, 5.37, 5.60):
        cyl(bm, (x - 0.035, PY, PZ), (x + 0.035, PY, PZ), PR + 0.06, seg=28)
        for k in range(10):
            a = 2 * math.pi * k / 10
            c = Vector((x, PY + math.cos(a) * (PR + 0.035), PZ + math.sin(a) * (PR + 0.035)))
            cyl(bm, c - Vector((0.05, 0, 0)), c + Vector((0.05, 0, 0)), 0.013, seg=6)
    torus(bm, (-0.75, PY, PZ), (1, 0, 0), PR * 1.6, 0.035, 32, 8)
    for k in range(6):                                                                   # trash-rack bars
        a = math.pi * k / 6
        d = Vector((0, math.cos(a), math.sin(a))) * PR * 1.6
        cyl(bm, Vector((-0.76, PY, PZ)) - d, Vector((-0.76, PY, PZ)) + d, 0.012, seg=6)
    o = finish("PIPE_Flanges", bm, "04_Props", M["steel"]); smooth_by_angle(o, 50)


def sluice_gate(M):
    gx0, gx1 = 4.98, 5.32; gy = PY; zt = PZ + 0.34
    bm = bmesh.new()
    box(bm, ((gx0 + gx1) / 2, gy, PZ - 0.02), (gx1 - gx0, 0.74, 0.72))                    # gate body
    for s in (-1, 1):                                                                     # guide rails
        box(bm, ((gx0 + gx1) / 2, gy + s * 0.30, zt + 0.55), (0.12, 0.08, 1.10))
    box(bm, ((gx0 + gx1) / 2, gy, zt + 1.12), (0.20, 0.74, 0.10))                         # top yoke
    box(bm, ((gx0 + gx1) / 2, gy, zt + 0.02), (0.30, 0.66, 0.06))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.012, segments=1, affect="EDGES")
    finish("GATE_Housing", bm, "04_Props", M["blue"])
    bm = bmesh.new(); box(bm, ((gx0 + gx1) / 2, gy, zt + 0.20), (0.06, 0.50, 0.36))
    for k in range(4): box(bm, ((gx0 + gx1) / 2 + 0.035, gy, zt + 0.06 + 0.09 * k), (0.012, 0.48, 0.02))
    finish("GATE_Plate", bm, "04_Props", M["steel"])                                      # slides up 0.9 m in Gate 4
    bm = bmesh.new()
    cyl(bm, ((gx0 + gx1) / 2, gy, zt + 0.05), ((gx0 + gx1) / 2, gy, zt + 1.35), 0.025, seg=10)
    finish("GATE_Stem", bm, "04_Props", M["steel"])
    bm = bmesh.new(); hc = Vector(((gx0 + gx1) / 2, gy, zt + 1.30))
    torus(bm, hc, (0, 0, 1), 0.24, 0.028, 36, 8)
    for k in range(5):
        a = 2 * math.pi * k / 5
        cyl(bm, hc, hc + Vector((math.cos(a), math.sin(a), 0)) * 0.23, 0.016, seg=6)
    cyl(bm, hc - Vector((0, 0, 0.05)), hc + Vector((0, 0, 0.05)), 0.05, seg=12)
    finish("GATE_Handwheel", bm, "04_Props", M["brass"])


def jet(M):
    bm = bmesh.new(); x0 = 5.98; x1 = WHEEL.x - 0.10
    n = 10
    for k in range(n):
        a = x0 + (x1 - x0) * k / n; b = x0 + (x1 - x0) * (k + 1) / n
        cyl(bm, (a, PY, PZ), (b, PY, PZ), 0.10 + 0.012 * k, 0.10 + 0.012 * (k + 1), seg=16, cap=False)
    finish("FX_Jet", bm, "07_FX_Overlays", M["jet"], smooth=True, shadow=False)
    rnd = random.Random(9); bm = bmesh.new()                                              # spray burst off the buckets
    for k in range(70):
        u = rnd.random(); ang = rnd.uniform(-1.0, 1.0)
        p = Vector((WHEEL.x + 0.05 + 0.5 * u * math.cos(ang), PY + rnd.uniform(-0.35, 0.35),
                    PZ - 0.05 + 0.45 * u * math.sin(ang) - 0.25 * u * u))
        r = 0.025 + 0.035 * rnd.random() * (1 - u)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(p))
    finish("FX_Spray", bm, "07_FX_Overlays", M["jet"], smooth=True, shadow=False)
    bm = bmesh.new()                                                                      # tail-water fall into river
    for k in range(5):
        y = PY + (k - 2) * 0.12
        cyl(bm, (WHEEL.x + 0.25, y, PZ - 0.15), (WHEEL.x + 0.45, y, T.river_level(WHEEL.x) + 0.02), 0.05, 0.09, seg=10)
    finish("FX_Tailwater", bm, "07_FX_Overlays", M["jet"], smooth=True, shadow=False)


def pelton(M):
    c = WHEEL; R = 0.78
    bm = bmesh.new()
    cyl(bm, c - Vector((0, 0.045, 0)), c + Vector((0, 0.045, 0)), 0.60, seg=48)              # runner disc
    cyl(bm, c - Vector((0, 0.14, 0)), c + Vector((0, 0.14, 0)), 0.13, seg=24)               # hub
    for k in range(8):                                                                    # disc ribs
        a = 2 * math.pi * k / 8 + 0.2
        d = Vector((math.cos(a), 0, math.sin(a)))
        cyl(bm, c + d * 0.14 + Vector((0, 0.05, 0)), c + d * 0.58 + Vector((0, 0.05, 0)), 0.02, seg=6)
    disc = finish("TURBINE_Disc", bm, "04_Props", M["blue"]); smooth_by_angle(disc, 40)
    bm = bmesh.new(); NB_ = 16
    for k in range(NB_):
        th = 2 * math.pi * k / NB_ + 0.1
        rad = Vector((math.cos(th), 0, math.sin(th))); tan = Vector((-math.sin(th), 0, math.cos(th)))
        # orientation: local X = -tan (cup opens against the jet), local Z = radial, local Y = axle
        Mrot = Matrix((-tan, Vector((0, 1, 0)), rad)).transposed().to_4x4()
        for side in (-1, 1):
            tmp = bmesh.new(); bmesh.ops.create_uvsphere(tmp, u_segments=14, v_segments=8, radius=1.0)
            bmesh.ops.delete(tmp, geom=[v for v in tmp.verts if v.co.x < -1e-4], context="VERTS")
            bmesh.ops.transform(tmp, verts=tmp.verts, matrix=Matrix.Translation(c + rad * R) @ Mrot @
                                Matrix.Translation((0.0, side * 0.095, 0)) @ Matrix.Diagonal((0.13, 0.095, 0.14, 1)))
            me = bpy.data.meshes.new("tmpb"); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        box(bm, Vector((0, 0, 0)), (0.05, 0.03, 0.16), M=Matrix.Translation(c + rad * (R - 0.13)) @ Mrot)
    o = finish("TURBINE_Buckets", bm, "04_Props", M["bucket"], smooth=True)
    # shaft + bearings + A-frame stand
    bm = bmesh.new()
    cyl(bm, c - Vector((0, 0.25, 0)), Vector((c.x, GEN_Y[0] + 0.05, c.z)), 0.055, seg=16)
    finish("TURBINE_Shaft", bm, "04_Props", M["steel"])
    bm = bmesh.new()
    for yb in (PY + 0.55, 2.25):
        g = T.h_nat(c.x, yb)
        box(bm, (c.x, yb, c.z), (0.22, 0.16, 0.18))
        for s in (-1, 1):
            cyl(bm, (c.x + s * 0.10, yb, c.z - 0.05), (c.x + s * 0.48, yb, g - 0.1), 0.045, seg=8)
        box(bm, (c.x, yb, g + 0.02), (1.15, 0.22, 0.10))
    finish("TURBINE_Stand", bm, "04_Props", M["blue"])


def generator(M):
    c = WHEEL; y0, y1 = GEN_Y
    gz = T.h_nat(c.x, (y0 + y1) / 2)
    bm = bmesh.new(); box(bm, (c.x, (y0 + y1) / 2, gz - 0.22), (1.30, 1.50, 0.62))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.02, segments=1, affect="EDGES")
    finish("GEN_Pad", bm, "04_Props", M["pad"])
    top = gz + 0.09; cz = c.z
    bm = bmesh.new()
    for a, b in ((y0, y0 + 0.24), (y1 - 0.24, y1)):
        cyl(bm, (c.x, a, cz), (c.x, b, cz), 0.44, seg=40)
        torus(bm, (c.x, a + 0.02, cz), (0, 1, 0), 0.44, 0.025, 40, 6)
        torus(bm, (c.x, b - 0.02, cz), (0, 1, 0), 0.44, 0.025, 40, 6)
    for k in range(6):                                                                    # tie rods
        a = 2 * math.pi * k / 6 + 0.3
        p = Vector((math.cos(a) * 0.40, 0, math.sin(a) * 0.40))
        cyl(bm, Vector((c.x, y0 + 0.24, cz)) + p, Vector((c.x, y1 - 0.24, cz)) + p, 0.018, seg=6)
    for s in (-1, 1):                                                                     # feet
        box(bm, (c.x + s * 0.30, (y0 + y1) / 2, (cz - 0.44 + top) / 2 - 0.02), (0.14, y1 - y0 - 0.1, cz - 0.44 - top + 0.06))
    box(bm, (c.x, y1 - 0.45, cz + 0.52), (0.30, 0.26, 0.16))                              # terminal box
    o = finish("GEN_Housing", bm, "04_Props", M["blue"]); smooth_by_angle(o, 45)
    bm = bmesh.new()
    cyl(bm, (c.x, y0 + 0.24, cz), (c.x, y1 - 0.24, cz), 0.33, seg=32)
    finish("GEN_Core", bm, "04_Props", M["coilcore"])
    bm = bmesh.new()
    n = 9
    for k in range(n):
        y = y0 + 0.29 + (y1 - y0 - 0.58) * k / (n - 1)
        torus(bm, (c.x, y, cz), (0, 1, 0), 0.355, 0.032, 40, 8)
    finish("GEN_Coils", bm, "04_Props", M["copper"])
    return Vector((c.x, y1 - 0.45, cz + 0.60))


POLES = [(6.30, 4.25), (8.95, 4.95), (11.55, 5.15), (13.95, 5.55)]


def power_line(M, term):
    tops = []; bm = bmesh.new(); bi = bmesh.new()
    for k, (x, y) in enumerate(POLES):
        g = T.h_spill(x, y); h = 1.55
        cyl(bm, (x, y, g - 0.3), (x, y, g + h), 0.045, 0.035, seg=10)
        box(bm, (x, y, g + h - 0.12), (0.06, 0.62, 0.06))
        ends = []
        for s in (-1, 1):
            p = Vector((x, y + s * 0.26, g + h - 0.07)); cyl(bi, p, p + Vector((0, 0, 0.09)), 0.022, seg=8)
            ends.append(p + Vector((0, 0, 0.09)))
        tops.append(ends)
    finish("POLE_Wood", bm, "04_Props", M["wood"]); finish("POLE_Insulators", bi, "04_Props", M["insul"], shadow=False)
    bw = bmesh.new()
    def catenary(a, b, sag):
        pts = [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in [i / 16 for i in range(17)]]
        for p, q in zip(pts[:-1], pts[1:]): cyl(bw, p, q, 0.009, seg=6, cap=False)
    catenary(term, tops[0][0], 0.10); catenary(term + Vector((0.0, 0.08, 0)), tops[0][1], 0.10)
    for A, B in zip(tops[:-1], tops[1:]):
        for s in (0, 1): catenary(A[s], B[s], 0.16)
    finish("WIRE_Lines", bw, "04_Props", M["wire"], smooth=True, shadow=False)
    return tops


# ------------------------------------------------------------------ village
HOUSES = [(9.75, 3.45, 12, 1.00), (11.05, 4.25, -8, 1.08), (12.55, 3.35, 18, 0.95), (13.75, 4.55, -4, 1.10),
          (10.35, 5.85, 6, 0.98), (12.10, 6.05, -14, 1.04), (14.20, 3.05, 24, 0.92)]


def house(M, k, x, y, rot_deg, s):
    rz = math.radians(rot_deg); W, D, Hh, R = 1.00 * s, 0.74 * s, 0.56 * s, 0.40 * s
    Mw = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rz, 4, "Z")
    corners = [Mw @ Vector((sx * W / 2, sy * D / 2, 0)) for sx in (-1, 1) for sy in (-1, 1)]
    g = min(T.h_spill(p.x, p.y) for p in corners)
    Mb = Matrix.Translation((0, 0, g)) @ Mw
    bm = bmesh.new(); box(bm, Vector((0, 0, Hh / 2 - 0.10)), (W, D, Hh + 0.20), M=Mb)
    pb = bmesh.new(); box(pb, Vector((0, 0, -0.06)), (W + 0.08, D + 0.08, 0.22), M=Mb)
    walls = finish(f"HOUSE_{k}_Walls", bm, "04_Props", M["hwall"])
    finish(f"HOUSE_{k}_Plinth", pb, "04_Props", M["pad"])
    # gable roof (ridge along local X) with overhang + thickness
    o = 0.08 * s; t = 0.045 * s; bm = bmesh.new()
    def slab(sy):
        a = [Vector((-W / 2 - o, 0, Hh + R)), Vector((W / 2 + o, 0, Hh + R)),
             Vector((W / 2 + o, sy * (D / 2 + o), Hh - o * R / (D / 2))), Vector((-W / 2 - o, sy * (D / 2 + o), Hh - o * R / (D / 2)))]
        vs = [bm.verts.new(Mb @ p) for p in a] + [bm.verts.new(Mb @ (p + Vector((0, 0, t)))) for p in a]
        for q in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([vs[i] for i in q])
    slab(-1); slab(1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rf = finish(f"HOUSE_{k}_Roof", bm, "04_Props", M["roof"])
    bm = bmesh.new()                                                                        # gable infill
    for sx in (-1, 1):
        vs = [bm.verts.new(Mb @ Vector((sx * W / 2, -D / 2, Hh))), bm.verts.new(Mb @ Vector((sx * W / 2, D / 2, Hh))),
              bm.verts.new(Mb @ Vector((sx * W / 2, 0, Hh + R)))]
        bm.faces.new(vs if sx > 0 else list(reversed(vs)))
    walls_g = finish(f"HOUSE_{k}_Gables", bm, "04_Props", M["hwall"])
    bm = bmesh.new(); box(bm, Vector((W * 0.22, D * 0.18, Hh + R * 0.75)), (0.11 * s, 0.11 * s, 0.42 * s), M=Mb)
    finish(f"HOUSE_{k}_Chimney", bm, "04_Props", M["chimney"])
    # windows (emissive panes, one object per house -> obj['on'] keyable) + white frames + door
    win, fr, dr = bmesh.new(), bmesh.new(), bmesh.new()
    ww, wh, wz = 0.15 * s, 0.17 * s, Hh * 0.52
    for sy in (-1, 1):
        for fx in (-0.25, 0.25):
            c = Vector((fx * W, sy * (D / 2 + 0.012), wz))
            box(win, c, (ww, 0.012, wh), M=Mb); box(fr, c - Vector((0, sy * 0.004, 0)), (ww + 0.05 * s, 0.012, wh + 0.05 * s), M=Mb)
    for sx in (-1, 1):
        c = Vector((sx * (W / 2 + 0.012), 0.18 * D, wz)) if sx > 0 else Vector((sx * (W / 2 + 0.012), 0.0, Hh + R * 0.35))
        box(win, c, (0.012, ww, wh * (1 if sx > 0 else 0.8)), M=Mb)
        box(fr, c - Vector((sx * 0.004, 0, 0)), (0.012, ww + 0.05 * s, wh * (1 if sx > 0 else 0.8) + 0.05 * s), M=Mb)
    box(dr, Vector((W / 2 + 0.014, -0.2 * D, 0.15 * s)), (0.014, 0.16 * s, 0.30 * s), M=Mb)
    w = finish(f"WIN_{k}", win, "04_Props", M["win"], shadow=False); w["on"] = 0.0
    finish(f"HOUSE_{k}_Frames", fr, "04_Props", M["trim"], shadow=False)
    finish(f"HOUSE_{k}_Door", dr, "04_Props", M["door"], shadow=False)
    return Mb


def bridge(M):
    """Small timber footbridge across the lower spillway chute."""
    cx, cy = 7.86, 3.48; d = Vector((0.91, 0.414, 0)).normalized()      # across the chute
    f = T._seg_closest(cx, cy)[1]; z = f + T.SP_DEPTH + 0.10
    bm = bmesh.new(); rz = math.atan2(d.y, d.x)
    Mb = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(rz, 4, "Z")
    for k in range(9):
        box(bm, Vector((-0.80 + k * 0.2, 0, 0)), (0.17, 0.46, 0.04), M=Mb)
    for s in (-1, 1):
        box(bm, Vector((0, s * 0.21, -0.05)), (1.80, 0.06, 0.08), M=Mb)
        box(bm, Vector((0, s * 0.23, 0.30)), (1.70, 0.04, 0.04), M=Mb)
        for xp in (-0.8, 0.0, 0.8):
            box(bm, Vector((xp, s * 0.23, 0.14)), (0.05, 0.05, 0.32), M=Mb)
    finish("BRIDGE_Foot", bm, "04_Props", M["plank"])


# ------------------------------------------------------------------ foliage
def foliage():
    rnd = random.Random(21); placed = []
    pines = ["tree_pineDefaultA", "tree_pineDefaultB", "tree_pineRoundA", "tree_pineRoundB", "tree_pineRoundC", "tree_pineTallA", "tree_pineTallB"]
    tries = 0
    while len(placed) < 34 and tries < 4000:
        tries += 1
        x = rnd.uniform(-14.4, 14.4); y = rnd.uniform(5.5, 12.5)
        h = T.h_spill(x, y)
        if h < 4.7: continue                                               # upper ridges only (above the reservoir)
        if T._seg_closest(x, y)[0] < 1.7: continue                          # keep the spillway clear
        if -0.6 < x < 5.4 and y < 10.2: continue                            # dam abutment stays readable
        if any((x - a) ** 2 + (y - b) ** 2 < 1.3 ** 2 for a, b, _ in placed): continue
        placed.append((x, y, h))
    for k, (x, y, h) in enumerate(placed):
        kenney_place(f"TREE_Pine_{k:02d}", pines[k % len(pines)], (x, y, h), rnd.uniform(1.7, 2.6), rnd.uniform(0, 6.28))
    vill = [(9.05, 5.2), (10.0, 7.0), (11.6, 7.4), (13.2, 7.0), (14.5, 6.4), (12.0, 2.95), (13.2, 2.75), (10.6, 2.95), (14.6, 4.0)]
    for k, (x, y) in enumerate(vill):
        kenney_place(f"TREE_Valley_{k:02d}", ["tree_default", "tree_oak", "tree_fat"][k % 3], (x, y, T.h_spill(x, y)), rnd.uniform(0.85, 1.25), rnd.uniform(0, 6.28))
    gstems = ["grass_large", "grass", "grass_leafsLarge"]; ng = 0; tries = 0
    while ng < 130 and tries < 5000:
        tries += 1
        x = rnd.uniform(-14.6, 14.6); y = rnd.uniform(2.7, 12.6); h = T.h_spill(x, y)
        if abs(y) < T.BANK + 0.2 or h > 6.5 or T._seg_closest(x, y)[0] < 1.0: continue
        if -0.4 < x < 5.0 and y < 9.8: continue
        if any((x - hx) ** 2 + (y - hy) ** 2 < 0.8 ** 2 for hx, hy, _, _ in HOUSES): continue
        kenney_place(f"GRASS_{ng:03d}", gstems[ng % 3], (x, y, h), rnd.uniform(0.16, 0.30), rnd.uniform(0, 6.28), sink=0.15); ng += 1
    bush = [(-9.5, 3.0), (-6.0, 3.3), (-12.4, 3.6), (3.4, 3.1), (-3.6, 3.0), (5.2, 3.5)]
    for k, (x, y) in enumerate(bush):
        kenney_place(f"BUSH_{k:02d}", "plant_bushLarge", (x, y, T.h_nat(x, y)), rnd.uniform(0.35, 0.5), rnd.uniform(0, 6.28))
    peb = []
    for k in range(18):
        x = rnd.uniform(-14, 14); y = rnd.uniform(0.35, 2.4)
        if -1.3 < x < 7.6: continue
        o = kenney_place(f"PEBBLE_{k:02d}", ["rock_smallA", "rock_smallB", "rock_smallC", "rock_smallFlatA"][k % 4],
                         (x, y, T.h_nat(x, y)), rnd.uniform(0.18, 0.32), rnd.uniform(0, 6.28), "04_Props", sink=0.3, fit="max")
        for s_ in o.material_slots: s_.link = "OBJECT"; s_.material = bpy.data.materials["M_Boulder"]
    return placed
