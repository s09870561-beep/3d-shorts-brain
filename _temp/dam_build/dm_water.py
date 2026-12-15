"""Water: surfaces per state, cutaway water sections (aquarium faces at Y=0), foam at collision zones, the
turbine jet with deflection fans, droplets and mist. All water objects live in 01_Terrain/water sub-collections
switched by dm_states."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
import dm_common as C, dm_layout as L, dm_geo as GE
import dm_terrain as TR

WC = "05_Water"


def _sheet(name, xs, ys, zfn, mat, cname=WC, attrs=None):
    X, Y = np.meshgrid(xs, ys); Z = zfn(X, Y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    at = {k: fn(X, Y).reshape(-1, 4) for k, fn in (attrs or {}).items()}
    # per-vertex water depth over the terrain (drives the turquoise -> emerald tint and shallow transparency)
    wd = np.clip(Z - L.height(X, Y), 0.0, 20.0)
    at["wd"] = np.stack([wd, wd, wd, np.ones_like(wd)], -1).reshape(-1, 4)
    ob = TR._grid_mesh(name, V, len(xs), len(ys), cname, at)
    ob.data.materials.append(mat)
    ob.visible_shadow = False                      # water never shadows its own bed (keeps shallows bright)
    return ob


def _axis(a, b, dense, res, res_out):
    return L.axis(a, b, dense, res, res_out)


def river_surface(M, name="WATER_River", x0=-60.0, x1=60.0, off=0.50, backwater=None):
    """Free river: z = bed + off, optional backwater bump upstream of x=bx (boulder line)."""
    xs = _axis(x0, x1, (-13.5, 13.5), 0.06, 0.4); xs = xs[(xs >= x0) & (xs <= x1)]
    ys = np.arange(0.0, 6.2, 0.06)
    def z(X, Y):
        zz = L.zbed(X) + off
        if backwater:
            bx, amp = backwater
            zz = zz + amp * (1 - L.smooth(bx - 0.1, bx + 0.5, X)) * L.smooth(bx - 8.0, bx - 0.2, X)
            zz = zz - 0.10 * L.smooth(bx + 0.2, bx + 0.9, X) * (1 - L.smooth(bx + 0.9, bx + 3.0, X))
        return zz
    ob = _sheet(name, xs, ys, z, M["water"])
    ob["lvl"] = float(L.zbed(0.0) + off)
    return ob, z


def reservoir(M, lvl=L.RES_LVL, name="WATER_Reservoir", x1=0.0):
    xs = np.concatenate([np.arange(-60.0, -13.5, 0.4), np.arange(-13.5, x1 + 1e-6, 0.06)])
    ys = np.concatenate([np.arange(0.0, 17.5, 0.06), np.arange(17.5, 40.0, 0.4)])
    ob = _sheet(name, xs, ys, lambda X, Y: np.full_like(X, lvl), M["water"])
    ob["lvl"] = float(lvl)
    return ob


def section(M, name, x0, x1, zfn, lvl):
    """Cutaway face of the water between the terrain rim and the surface, at Y = 0."""
    xs, ys, Z = L.field()
    sel = (xs >= x0) & (xs <= x1); xx = xs[sel]; top = Z[0][sel].copy()
    # the wheel-pit notch in the cut face is NOT river: use the uncut ground there (pit water has its own section);
    # otherwise the river section fills the notch, coplanar with the pit floor's front face -> sawtooth z-fight
    pm = (xx > L.PIT_X0 - 0.06) & (xx < L.PIT_X1 + 0.06)
    if pm.any(): top[pm] = L.height(xx[pm], np.zeros(pm.sum()), pit=False)
    zw = zfn(xx, np.zeros_like(xx))
    bm = bmesh.new(); prev = None; lz = bm.verts.layers.float.new("zt")     # column bottom (GN level clamp)
    for x, zt, zs in zip(xx, top, zw):
        if zs > zt + 0.002:
            a = bm.verts.new((x, -0.0015, zt)); b = bm.verts.new((x, -0.0015, zs)); a[lz] = zt; b[lz] = zt
            if prev is not None: bm.faces.new((prev[0], a, b, prev[1]))
            prev = (a, b)
        else:
            prev = None
    if not bm.faces: bm.free(); return None
    bm.normal_update()
    ob = GE.to_obj(name, bm, WC, [M["water_sec"]])
    if ob.data.polygons[0].normal.y > 0: ob.data.flip_normals()
    ob["lvl"] = float(lvl); ob.visible_shadow = False
    return ob


# ------------------------------------------------------------------------------------------------ foam
def foam_strip(M, name, pts, width, z_fn, dens=(1.0, 0.0), lift=0.006, rough=0.0, seed=0, cname=WC):
    """Foam ribbon along pts [(x,y)]: 'foam' attribute fades from dens[0] to dens[1]; optional surface roughness
    (displaced crests for white water)."""
    rnd = random.Random(seed); bm = bmesh.new()
    lay = bm.verts.layers.float.new("foam")
    P = [Vector((x, y, 0)) for x, y in pts]
    segs = []
    for i in range(len(P) - 1):
        for k in range(8): segs.append(P[i].lerp(P[i + 1], k / 8))
    segs.append(P[-1]); n = len(segs); m = 12
    rows = []
    for i, p in enumerate(segs):
        d = (segs[min(i + 1, n - 1)] - segs[max(i - 1, 0)]).normalized(); nr = Vector((-d.y, d.x, 0))
        t = i / (n - 1); w = width * (0.6 + 0.8 * t)
        row = []
        for j in range(m + 1):
            s = j / m - 0.5
            q = p + nr * s * w
            zz = z_fn(q.x, q.y) + lift + rough * (rnd.random() ** 2) * (1 - abs(2 * s)) * (1 - t * 0.7)
            v = bm.verts.new((q.x, q.y, zz)); v[lay] = (dens[0] + (dens[1] - dens[0]) * t) * (1 - abs(2 * s) ** 2)
            row.append(v)
        rows.append(row)
    for i in range(n - 1):
        for j in range(m): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M["foam"]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me); C.coll(cname).objects.link(ob); return ob


# ------------------------------------------------------------------------------------------------ turbine jet
def jet_fx(M, cname="05_Water_Jet"):
    y, z = L.PEN_Y, L.PEN_Z
    x0, x1 = 3.43, 3.83
    rnd = random.Random(5)
    bm = bmesh.new()
    # glassy core with ripples (displaced tube)
    nu, nv = 40, 24
    rings = []
    for i in range(nu + 1):
        t = i / nu; x = x0 + (x1 - x0) * t; r = 0.050 + 0.010 * t
        ring = []
        for j in range(nv):
            a = 2 * math.pi * j / nv
            rr = r                                                          # g4fix: smooth core, no coil ripples
            ring.append(bm.verts.new((x, y + rr * math.cos(a), z + rr * math.sin(a))))
        rings.append(ring)
    for i in range(nu):
        for j in range(nv):
            j2 = (j + 1) % nv
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j2], rings[i][j2]))
    GE.to_obj("FX_JetCore", bm, cname, [M["jet"]], smooth_angle=80)
    # aerated white sheath around the solid core (ragged, foam-shaded): reads as one continuous white-foamed jet
    bm = bmesh.new(); lay = bm.verts.layers.float.new("foam"); rings = []
    for i in range(nu + 1):
        t = i / nu; x = x0 - 0.01 + (x1 - x0 + 0.03) * t; r = (0.050 + 0.010 * t) * (1.22 + 0.45 * t)
        ring = []
        for j in range(nv):
            a = 2 * math.pi * j / nv
            rr = r * (1 + 0.05 * rnd.uniform(-1, 1) * t)                    # g4fix: clean aerated sheath
            v = bm.verts.new((x, y + rr * math.cos(a), z + rr * math.sin(a))); v[lay] = 0.55 + 0.45 * t; ring.append(v)
        rings.append(ring)
    for i in range(nu):
        for j in range(nv):
            j2 = (j + 1) % nv; bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j2], rings[i][j2]))
    me = bpy.data.meshes.new("FX_JetSheath"); bm.to_mesh(me); bm.free(); me.materials.append(M["foam"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new("FX_JetSheath", me); C.coll(cname).objects.link(ob); ob.visible_shadow = False
    # deflection fans: the splitter throws two sheets sideways/back out of the bucket at the wheel bottom
    bx, bz = L.WHEEL_C[0] - 0.04, L.WHEEL_C[2] - L.WHEEL_RP
    for side in (-1, 1):
        bm = bmesh.new(); lay = bm.verts.layers.float.new("foam"); rows = []
        for i in range(16):
            t = i / 15; row = []
            for j in range(10):
                s = j / 9
                ang = math.radians(-35 + 70 * s)
                rad = 0.05 + 0.42 * t
                p = Vector((bx - 0.10 * t + rad * 0.35 * math.sin(ang), y + side * (0.06 + rad * math.cos(ang) * 0.9),
                            bz + 0.03 - 0.55 * t * t + 0.10 * t))
                p += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.012 * t
                v = bm.verts.new(p); v[lay] = 1.0 - 0.9 * t; row.append(v)
            rows.append(row)
        for i in range(15):
            for j in range(9): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
        me = bpy.data.meshes.new(f"FX_JetFan_{side}"); bm.to_mesh(me); bm.free(); me.materials.append(M["foam"])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new(f"FX_JetFan_{side}", me); C.coll(cname).objects.link(ob)
    # droplets: instanced from ONE shared mesh (GPU instancing via collection-free dupli verts)
    src = bpy.data.meshes.new("FX_DropletMesh"); tb = bmesh.new(); bmesh.ops.create_icosphere(tb, subdivisions=2, radius=1.0)
    tb.to_mesh(src); tb.free(); src.materials.append(M["jet"]); src.polygons.foreach_set("use_smooth", [True] * len(src.polygons))
    pts = []; scl = []
    for k in range(700):
        side = rnd.choice((-1, 1)); t = rnd.random() ** 0.7
        ang = rnd.uniform(-0.9, 0.9); rad = 0.06 + 0.55 * t
        p = (bx - 0.12 * t + rad * 0.3 * math.sin(ang) + rnd.gauss(0, 0.03), y + side * (0.05 + rad * math.cos(ang)) + rnd.gauss(0, 0.03),
             bz + 0.04 + 0.18 * t - 0.75 * t * t + rnd.gauss(0, 0.04))
        pts.append(p); scl.append(rnd.uniform(0.0018, 0.0055) * (1.2 - t * 0.6))     # fine splash only at the buckets
    _instancer("FX_Droplets", pts, scl, src, cname)
    # mist volume around the impact zone (volumetric scatter, anisotropic)
    bm = bmesh.new(); GE.box(bm, (bx - 0.05, y, bz + 0.0), (0.9, 1.3, 0.75), mat=0)
    GE.to_obj("FX_SprayMist", bm, cname, [M["spray"]])
    # spent water pouring off the buckets down into the tailrace pit (vertical foam sheet, ragged lower edge)
    bm = bmesh.new(); lay = bm.verts.layers.float.new("foam"); rows = []; zp = L.PIT_Z + 0.14
    nrow, ncol = 18, 22
    for i in range(nrow + 1):
        t = i / nrow; zz = bz + 0.02 - (bz + 0.02 - zp) * t; row = []
        for j in range(ncol + 1):
            u = j / ncol - 0.5
            yy = y + u * (0.46 + 0.30 * t)
            xx = bx + 0.02 + 0.10 * t * t + 0.02 * math.sin(u * 9 + t * 7) + rnd.uniform(-0.008, 0.008) * t
            v = bm.verts.new((xx, yy, zz)); v[lay] = max(0.0, (0.95 - 0.25 * t) * (1 - (2 * abs(u)) ** 3) + rnd.uniform(-0.1, 0.1))
            row.append(v)
        rows.append(row)
    for i in range(nrow):
        for j in range(ncol): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    me = bpy.data.meshes.new("FX_PourSheet"); bm.to_mesh(me); bm.free(); me.materials.append(M["foam"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new("FX_PourSheet", me); C.coll(cname).objects.link(ob); ob.visible_shadow = False
    return (bx, bz)


def _instancer(name, pts, scl, src_mesh, cname):
    """Point cloud mesh + GN Instance on Points of a shared source mesh (one GPU batch, many instances)."""
    me = bpy.data.meshes.new(name + "_pts"); me.vertices.add(len(pts)); me.vertices.foreach_set("co", np.array(pts, np.float32).ravel())
    at = me.attributes.new("scale", "FLOAT", "POINT"); at.data.foreach_set("value", np.array(scl, np.float32))
    ob = bpy.data.objects.new(name, me); C.coll(cname).objects.link(ob)
    holder = bpy.data.objects.get(name + "_src") or bpy.data.objects.new(name + "_src", src_mesh)
    if holder.name not in C.coll("08_Asset_Anchors").objects: C.coll("08_Asset_Anchors").objects.link(holder)
    holder.hide_render = True; holder.hide_set(True)
    ng = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    mp = N.new("GeometryNodeMeshToPoints"); Lk(gi.outputs[0], mp.inputs[0])
    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = holder
    ip = N.new("GeometryNodeInstanceOnPoints"); Lk(mp.outputs[0], ip.inputs["Points"]); Lk(oi.outputs["Geometry"], ip.inputs["Instance"])
    na = N.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; na.inputs["Name"].default_value = "scale"
    Lk(na.outputs[0], ip.inputs["Scale"]); Lk(ip.outputs[0], go.inputs[0])
    md = ob.modifiers.new("inst", "NODES"); md.node_group = ng
    return ob


# ------------------------------------------------------------------------------------------------ build per state
def build(M):
    out = {}
    # B1: free river with the boulder backwater + white water through the gaps (boulder line at x ~ 0.25)
    bx = 0.25
    out["river_free"], zfree = river_surface(M, "WATER_RiverFree", backwater=(bx, 0.10))
    section(M, "WATER_SecRiverFree", -60, 60, zfree, float(L.zbed(-3.0) + 0.55))
    # B5+: reservoir upstream of the dam, tailwater river downstream
    out["res"] = reservoir(M)
    section(M, "WATER_SecReservoirDam", -60, -0.002, lambda X, Y: np.full_like(X, L.RES_LVL), L.RES_LVL)
    section(M, "WATER_SecReservoirThin", -60, -0.094, lambda X, Y: np.full_like(X, L.RES_LVL), L.RES_LVL)   # stops at thin-wall face
    out["tail"], ztail = river_surface(M, "WATER_Tailwater", x0=0.1, x1=60.0, off=0.45)
    section(M, "WATER_SecTailwater", 0.2, 60, ztail, float(L.zbed(4.0) + 0.45))
    # wheel pit water (open to the cut face) + its section
    # recessed 12 mm behind the cut plane and 5 mm inside the pit walls: the front edge is a clean line on the lip
    PW = (L.PIT_X0 + 0.005, L.PIT_X1 - 0.005, 0.012, L.PIT_Y1 - 0.005, -0.29)
    bm = bmesh.new(); GE.box(bm, ((PW[0] + PW[1]) / 2, (PW[2] + PW[3]) / 2, PW[4] - 0.002), (PW[1] - PW[0], PW[3] - PW[2], 0.004), mat=0)
    pit = GE.to_obj("WATER_Pit", bm, WC, [M["water"]]); pit["lvl"] = PW[4]; pit.visible_shadow = False
    ca = pit.data.color_attributes.new("wd", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.tile(np.array([0.9, 0.9, 0.9, 1.0], np.float32), len(pit.data.vertices)))
    bm = bmesh.new(); a = [bm.verts.new(p) for p in ((PW[0], PW[2], L.PIT_Z + 0.005), (PW[1], PW[2], L.PIT_Z + 0.005), (PW[1], PW[2], PW[4]), (PW[0], PW[2], PW[4]))]
    bm.faces.new(a); sp = GE.to_obj("WATER_SecPit", bm, WC, [M["water_sec"]]); sp["lvl"] = PW[4]; sp.visible_shadow = False
    if sp.data.polygons[0].normal.y > 0: sp.data.flip_normals()
    foam_strip(M, "FOAM_Pit", [(3.5, 0.68), (4.4, 0.68)], 0.86, lambda X, Y: -0.272, dens=(1.0, 0.75), rough=0.035, seed=9)   # churning white water
    chute_water(M, ztail)
    return out, zfree


def chute_water(M, ztail):
    """Rushing turquoise-white water down the masonry chute: a shallow sheet riding the floor (bright shallow 'wd')
    + an aerated foam skin (densest on the steep pitch and over the toe baffles) + a plunge foam fan into the river."""
    import dm_hero as HE
    P, S, cps, zf, hws = HE.chute_frame(); n = len(P); rnd = random.Random(77)
    Sa = np.array(S); Za = np.array(zf)
    slope = np.gradient(-Za, Sa)
    bw = bmesh.new(); bf = bmesh.new(); lay = bf.verts.layers.float.new("foam"); rw, rf = [], []
    m = 10
    for i in range(n):
        a = Vector((*P[max(i - 1, 0)], 0)); b = Vector((*P[min(i + 1, n - 1)], 0)); d = (b - a).normalized(); nr = Vector((-d.y, d.x, 0))
        hw = hws[i] - 0.004; dep = 0.05 - 0.02 * min(slope[i], 1.2) / 1.2
        roww, rowf = [], []
        for j in range(m + 1):
            u = j / m * 2 - 1; q = Vector((*P[i], 0)) + nr * u * hw
            crown = 0.012 * (1 - u * u)
            roww.append(bw.verts.new((q.x, q.y, zf[i] + dep + crown)))
            v = bf.verts.new((q.x, q.y, zf[i] + dep + crown + 0.004 + 0.010 * rnd.random() * min(slope[i], 1.0)))
            st = min(slope[i] / 0.9, 1.0); toe = 1.0 if cps[i] > 0.8 else 0.0; edge = abs(u) ** 3
            v[lay] = min(1.0, 0.05 + 0.42 * st + 0.40 * toe + 0.30 * edge + rnd.uniform(-0.10, 0.10)); rowf.append(v)
        rw.append(roww); rf.append(rowf)
    for B_, R_ in ((bw, rw), (bf, rf)):
        for i in range(n - 1):
            for j in range(m): B_.faces.new((R_[i][j], R_[i][j + 1], R_[i + 1][j + 1], R_[i + 1][j]))
    ob = GE.to_obj("WATER_Chute", bw, WC, [M["water"]], smooth_angle=80); ob.visible_shadow = False
    ca = ob.data.color_attributes.new("wd", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.tile(np.array([0.16, 0.16, 0.16, 1.0], np.float32), len(ob.data.vertices)))
    me = bpy.data.meshes.new("FOAM_Chute"); bf.to_mesh(me); bf.free(); me.materials.append(M["foam"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    fo = bpy.data.objects.new("FOAM_Chute", me); C.coll(WC).objects.link(fo); fo.visible_shadow = False
    # plunge foam where the chute meets the tailwater, trailing downstream
    xe, ye = P[-1]
    foam_strip(M, "FOAM_ChutePlunge", [(xe - 0.15, ye + 0.12), (xe + 0.5, ye - 0.25), (xe + 1.4, ye - 0.45)], 0.7,
               lambda X, Y: float(ztail(np.array([X]), np.array([Y]))[0]) + 0.004, dens=(1.0, 0.25), rough=0.03, seed=13)
    return ob


def boulder_foam(M, zfree, boulders):
    """Natural foamy ripples ONLY around the boulders seated in the stream: a ragged ring hugging each boulder with
    a short downstream (+X) wake. 'foam' attribute = density (1 at the rock, fading out)."""
    for k, e in enumerate(boulders):
        cx, cy = e.location.x, e.location.y; R = float(e.get("r", 0.25))
        rnd = random.Random(100 + k); bm = bmesh.new(); lay = bm.verts.layers.float.new("foam")
        na, nr = 56, 9; rings = []
        ph = [rnd.uniform(0, 6.28) for _ in range(3)]
        for i in range(nr + 1):
            t = i / nr; row = []
            for j in range(na):
                a = 2 * math.pi * j / na; ca = math.cos(a)
                rag = 1 + 0.10 * math.sin(3 * a + ph[0]) + 0.06 * math.sin(7 * a + ph[1])
                wake = 1 + 1.7 * max(ca, 0.0) ** 2                       # trails downstream
                rr = (R * 0.82 + t * (0.20 + 0.10 * max(ca, 0.0)) * wake) * rag
                x, y = cx + rr * ca, cy + rr * math.sin(a) * (1 - 0.25 * max(ca, 0) * t)
                if y < 0.01: y = 0.01                                    # never past the cut face
                z = float(zfree(np.array([x]), np.array([y]))[0]) + 0.006 + 0.012 * (1 - t) * rnd.random()
                v = bm.verts.new((x, y, z))
                v[lay] = max(0.0, (1 - t) ** 1.4 * (0.75 + 0.25 * ca) + rnd.uniform(-0.08, 0.08))
                row.append(v)
            rings.append(row)
        for i in range(nr):
            for j in range(na):
                j2 = (j + 1) % na
                bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
        me = bpy.data.meshes.new(f"FOAM_Ring_{k}"); bm.to_mesh(me); bm.free(); me.materials.append(M["foam"])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new(f"FOAM_Ring_{k}", me); C.coll(WC).objects.link(ob); ob.visible_shadow = False
