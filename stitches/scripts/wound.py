# Parametric wound on the outer (thumb-side) forearm. All geometry lives in the arm's REST space, so it follows every pose.
BONES = ['upper', 'fore1', 'fore2', 'fore3', 'hand'] + [k + str(i) for k in ('index', 'middle', 'ring', 'little', 'thumb') for i in (1, 2, 3)]
# wound frame: u along the cut (elbow -> wrist), v across, w out of the skin. Metres.
from mathutils.bvhtree import BVHTree
HL = .044                         # half length of the cut
ST_U = (-.032, -.016, .0, .016, .032)   # five stitches
GM = .0172                        # max half gape
DEPTH = .0105
REACH = .038                      # skin further than this from the cut does not move
vnoise_rng = np.random.default_rng(4)
_PH = vnoise_rng.uniform(0, 6.28, (2, 12)); _FR = np.r_[90., 150., 240., 390., 620., 900., 1300., 1700., 2300., 3100., 3900., 5200.]; _AM = np.r_[.30, .26, .22, .20, .17, .13, .10, .08, .06, .045, .035, .025]
def ragged(u, side):
    """torn-edge noise in [-1,1]-ish, different on each side"""
    k = 0 if side < 0 else 1; return (np.sin(np.multiply.outer(u, _FR) + _PH[k]) * _AM).sum(-1)
def wave(u): return .0011 * np.sin(u / .0135 + .6) + .0005 * np.sin(u / .0051 + 2.)      # the cut is not a ruler line

def wound_frame(center_t=.55, yaw=-10., cam_dir=(-.34, -1., .02)):
    """centre found by a ray toward the forearm axis from the camera side; stored in rest space"""
    rg = D.objects["SRIG"]; me = D.meshes["ARM_BASE"]; co = co_of(me); me.calc_loop_triangles(); tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", tri)
    bvh = BVHTree.FromPolygons(co.tolist(), tri.reshape(-1, 3).tolist()); Ri = rg.matrix_world.inverted().to_3x3(); cd = (Ri @ V(cam_dir)).normalized()
    ax = (W_ - E_).normalized(); p = E_.lerp(W_, center_t); h = bvh.ray_cast(p + cd * .12, -cd); o = h[0]
    n = V((0, 0, 0))
    for a in (-.02, -.01, 0, .01, .02):
        for b in (-.008, 0, .008):
            q = bvh.ray_cast(o + ax * a + ax.cross(cd) * b + cd * .05, -cd); n += q[1] if q[0] else V((0, 0, 0))
    n.normalize(); u = (ax - n * ax.dot(n)).normalized(); u = (Q(n, R(yaw)) @ u).normalized(); v = n.cross(u)
    m = M.Identity(4)
    for i in range(3): m[i][0], m[i][1], m[i][2], m[i][3] = u[i], v[i], n[i], o[i]
    return m, bvh

def height_map(m, bvh):
    """skin height w(u,v) of the uncut arm on a 1 mm grid"""
    us = np.arange(-.075, .0751, .001); vs = np.arange(-.046, .0461, .001); H = np.full((len(us), len(vs)), np.nan); n = m.to_3x3() @ V((0, 0, 1))
    for i, a in enumerate(us):
        for j, b in enumerate(vs):
            q = bvh.ray_cast(m @ V((a, b, .05)), -n, .12)
            if q[0] is not None: H[i, j] = .05 - q[3]
    for i in range(len(us)):                                             # past the silhouette: hold the last slope
        r_ = H[i]; ok = np.isfinite(r_); H[i] = np.interp(vs, vs[ok], r_[ok])
    return us, vs, H
def hsamp(hm, u, v):
    us, vs, H = hm; a = np.clip((u - us[0]) / .001, 0, len(us) - 1.001); b = np.clip((v - vs[0]) / .001, 0, len(vs) - 1.001); i = a.astype(int); j = b.astype(int); a = a - i; b = b - j
    return (H[i, j] * (1 - a) + H[i + 1, j] * a) * (1 - b) + (H[i, j + 1] * (1 - a) + H[i + 1, j + 1] * a) * b

def refine_arm(m):
    """ARM = ARM_BASE refined near the cut (1.4 -> 0.2 mm edges), cut along v = 0 and split there"""
    arm = D.objects["ARM"]; base = D.meshes["ARM_BASE"]; mi = m.inverted(); bm = bmesh.new(); bm.from_mesh(base)
    side = bm.verts.layers.float.new("wside")
    for (hu, hv, it) in ((.068, .038, 6), (.058, .021, 6), (.052, .0095, 5)):
        loc = {v: mi @ v.co for v in bm.verts}
        ins = {v for v, c in loc.items() if abs(c.x) < hu and abs(c.y) < hv and c.z > -.03}
        ed = [e for e in bm.edges if e.verts[0] in ins and e.verts[1] in ins]
        bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True)
        bm.verts.ensure_lookup_table(); sm = []
        for v in bm.verts:
            c = mi @ v.co
            if abs(c.x) < hu + .002 and abs(c.y) < hv + .002 and c.z > -.03: sm.append(v)
        for k in range(it):                                             # fair the subdivided patch (Taubin: no shrink)
            for lam in (.5, -.53):
                new = [(v, v.co + (sum((e.other_vert(v).co for e in v.link_edges), V()) / len(v.link_edges) - v.co) * lam) for v in sm]
                for v, c in new: v.co = c
    n_ = m.to_3x3() @ V((0, 1, 0)); o = m.translation
    g = [f for f in bm.faces if all(abs((mi @ v.co).x) < HL + .004 and abs((mi @ v.co).y) < .006 and (mi @ v.co).z > -.03 for v in f.verts)]
    geom = list({v for f in g for v in f.verts}) + list({e for f in g for e in f.edges}) + g
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=o, plane_no=n_, dist=2e-5)
    cut = [e for e in bm.edges if all(abs((mi @ v.co).y) < 3e-5 and abs((mi @ v.co).x) < HL and (mi @ v.co).z > -.03 for v in e.verts)]
    bmesh.ops.split_edges(bm, edges=cut)
    for v in bm.verts:
        c = mi @ v.co
        if abs(c.y) < 3e-5 and abs(c.x) < HL + .001 and c.z > -.03 and v.link_faces: s = sum((mi @ f.calc_center_median()).y for f in v.link_faces); v[side] = 1. if s > 0 else -1.
        else: v[side] = 1. if c.y > 0 else -1.
    me = D.meshes.get("ARM_CUT")
    if me: me.name = "ARM_CUT_old"
    me = D.meshes.new("ARM_CUT"); bm.to_mesh(me); bm.free()
    for x in base.materials: me.materials.append(x)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); old = arm.data; arm.data = me
    if not len(arm.vertex_groups): [arm.vertex_groups.new(name=b_) for b_ in BONES]      # group names live on the mesh
    if old.name.startswith("ARM_CUT"): D.meshes.remove(old)
    co = co_of(me); attrf(me, "rest_co", co, "FLOAT_VECTOR")
    Mi = np.array(mi); loc = co @ Mi[:3, :3].T + Mi[:3, 3]; sd = np.empty(len(co), np.float32); me.attributes["wside"].data.foreach_get("value", sd)
    reg = np.nonzero((np.abs(loc[:, 0]) < .074) & (np.abs(loc[:, 1]) < REACH + .006) & (loc[:, 2] > -.03))[0]
    attrf(me, "wu", loc[:, 0] * 1000); attrf(me, "wv", np.where(loc[:, 2] > -.03, loc[:, 1] * 1000, 99.))          # mm, for the shader
    print("ARM_CUT", len(co), "cut edges", len(cut), "region", len(reg)); return dict(co=co, reg=reg, loc=loc[reg], side=sd[reg])

def gape(u, side, st, av=0.):
    """half gape at u. st: front (u where the tear has reached), amp 0..1, rag 0..1. av: distance from the cut; further out the pull
    spreads past the ends of the cut and loses its fine detail, like real skin under tension"""
    k = 1.15 * av; a0 = -HL - k; f = st["front"] + k; L = np.maximum(f - a0, 1e-5); x = np.clip((u - a0) / L, 0, 1); L0 = max(st["front"] + HL, 0.)
    ex = .62 + .75 * np.clip(av / .010, 0, 1); prof = np.clip(4 * x * (1 - x), 0, 1) ** ex
    g = GM * st["amp"] * min(1., (L0 / (2 * HL)) ** .55) * prof; near = np.exp(-av / .0022)
    return np.maximum(g * (1 + .07 * np.sin(u / .011 + (0 if side < 0 else 2.1)) * np.exp(-av / .008)) + ragged(u, side) * .0012 * st["rag"] * np.clip(g / .004, 0, 1) * near, 0)
def deform(u, v, side, st, hm, w=None):
    """wound-space position of skin point (u,v) for the state"""
    av = np.abs(v); gl, gr = gape(u, -1, st, av), gape(u, 1, st, av); g = np.where(side < 0, gl, gr); fall = np.clip(1 - av / REACH, 0, 1) ** 2.2
    wv_ = wave(u) * np.clip(1 - av / .02, 0, 1) ** 2 * np.clip((HL + .012 - np.abs(u)) / .012, 0, 1); v2 = v + side * g * fall + wv_
    zr = 0. if w is None else w - hsamp(hm, u, v); op = np.clip(g / .005, 0, 1)
    lip = op * (.0014 * np.exp(-(av / .0032) ** 1.3) - .0012 * np.exp(-av / .00055)) + st.get("ridge", 0.) * .0006 * np.exp(-(av / .0011) ** 2) * (np.abs(u) < HL)
    sink = -op * .0016 * np.exp(-((av - .012) / .008) ** 2)                # the compressed skin buckles down, then rises behind the lip
    uu = u + st.get("shear", 0.) * 0.
    return np.stack([uu, v2, hsamp(hm, uu, v2) + zr + lip + sink * .6], -1)

NU, NS = 300, 130
def interior_grid(st, hm):
    """(NU, NS, 3) wound-space grid from the left lip, down the wall, over the floor, up to the right lip. Also depth (mm) per vertex."""
    u = np.linspace(-HL, HL, NU); L0 = deform(u, np.full(NU, -1e-6), np.full(NU, -1.), st, hm); L1 = deform(u, np.full(NU, 1e-6), np.full(NU, 1.), st, hm)
    s = np.linspace(-1, 1, NS); W2 = (L1[:, 1] - L0[:, 1]) / 2; mid = (L1[:, 1] + L0[:, 1]) / 2; op = np.clip(W2 / (GM * .75), 0, 1) ** .55
    a = np.abs(s); wall = np.clip((1 - a) / .70, 0, 1); dn = np.where(wall < .30, wall / .30 * .30, .30 + .70 * ss_np((wall - .30) / .70) ** .9)                                        # 0 at the lip, 1 on the floor
    prof = np.sign(s) * (np.where(wall < .30, 1 - wall * .50, .85 - (wall - .30) / .70 * .53)) * np.where(a > .30, 1, a / .30)      # sloped dermis shelf, then the wall, then the floor
    d = DEPTH * op[:, None] * dn[None, :]; y = mid[:, None] + (W2[:, None] + .0005) * prof[None, :]
    top = np.where(s[None, :] < 0, L0[:, 2:3], L1[:, 2:3]) + 0.; top = top * (1 - dn)[None, :] + (.5 * (L0[:, 2:3] + L1[:, 2:3])) * dn[None, :]
    return np.stack([np.repeat(u[:, None], NS, 1), y, top - d - .00015], -1), d * 1000
def ss_np(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
_gl = None
def globules():
    """packed fat lobules in (u, perimeter) space: centres + radii, fixed for the whole film"""
    global _gl
    if _gl is None:
        rg = np.random.default_rng(12); c = []
        for t in range(26000):
            p = (rg.uniform(-HL, HL), rg.uniform(-1, 1) * .016, rg.uniform(.0007, .0021) ** 1.0)
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > ((p[2] + q[2]) * .74) ** 2 for q in c): c.append(p)
        _gl = np.array(c)
    return _gl
def relief():
    """(NU,NS) bulge height 0..1 of the lobules on the interior's own (u, s) chart, plus a lobule id for colour"""
    u = np.linspace(-HL, HL, NU); s = np.linspace(-1, 1, NS) * .016; U, S = np.meshgrid(u, s, indexing="ij"); h = np.zeros_like(U); idn = np.zeros_like(U); G = globules()
    for i, (a, b, r_) in enumerate(G):
        q = 1 - ((U - a) ** 2 + (S - b) ** 2) / r_ ** 2; q = np.sqrt(np.clip(q, 0, 1)); m_ = q > h; h[m_] = q[m_]; idn[m_] = (i * .61803) % 1
    return h, idn
def bundles():
    """long muscle-bundle ridges along the cut for the floor"""
    u = np.linspace(-HL, HL, NU)[:, None]; s = (np.linspace(-1, 1, NS) * 16)[None, :]
    ph = s / 3.1 * np.pi + .9 * np.sin(u / .019 + .7) + .5 * np.sin(u / .0071 + s / 3.); rg = np.random.default_rng(8); gr = np.zeros((NU, NS)); U = u * 1000
    for a, b, r_ in np.c_[rg.uniform(-44, 44, 450), rg.uniform(-9, 9, 450), rg.uniform(.7, 1.9, 450)]: gr = np.maximum(gr, np.sqrt(np.clip(1 - ((U - a) ** 2 + (s - b) ** 2) / r_ ** 2, 0, 1)) * r_ / 1.9)
    return .7 * np.abs(np.sin(ph)) ** .7 + 1.0 * gr      # bundles under beady granulation tissue (what a two-week wound really has)
def build_interior():
    old = D.objects.get("WOUND_IN")
    if old: D.objects.remove(old, do_unlink=True)
    idx = np.arange(NU * NS).reshape(NU, NS); f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    ob = mesh("WOUND_IN", np.zeros((NU * NS, 3)), f.tolist(), [], "02_Wound"); h, idn = relief(); attrf(ob.data, "lob", h.ravel()); attrf(ob.data, "lobid", idn.ravel())
    attrf(ob.data, "du", np.repeat(np.linspace(-HL, HL, NU) * 1000, NS)); attrf(ob.data, "ds", np.tile(np.linspace(-1, 1, NS) * 16, NU)); attrf(ob.data, "depth", np.zeros(NU * NS))
    for nm in ("fore1", "fore2", "fore3", "upper", "hand"): ob.vertex_groups.new(name=nm)
    ob.parent = D.objects["SRIG"]; ob.matrix_parent_inverse = M.Identity(4)
    md = ob.modifiers.new("Armature", "ARMATURE"); md.object = D.objects["SRIG"]; md.use_deform_preserve_volume = True; return ob
def copy_weights(ob, restpts):
    """nearest-vertex bone weights from the uncut arm"""
    arm = D.objects["ARM"]; from mathutils import kdtree; b = D.meshes["ARM_BASE"]; kd = kdtree.KDTree(len(b.vertices)); [kd.insert(v.co, v.index) for v in b.vertices]; kd.balance(); nm = dict(enumerate(BONES)); lay = {}
    for i, p in enumerate(restpts):
        for g in b.vertices[kd.find(p)[1]].groups: lay.setdefault((nm[g.group], round(g.weight, 2)), []).append(i)
    for (n_, w), ids in lay.items():
        if w > .004: (ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_)).add(ids, w, "REPLACE")

class Wound: pass
def wound_build():
    arm = D.objects["ARM"]
    if not D.meshes.get("ARM_BASE"): b = arm.data.copy(); b.name = "ARM_BASE"; b.use_fake_user = True
    w = Wound(); w.m, w.bvh = wound_frame(); w.hm = height_map(w.m, w.bvh); w.sk = refine_arm(w.m); w.Mn = np.array(w.m); ob = build_interior(); w.lob = relief()[0]; w.mrel = bundles()
    st = dict(front=HL, amp=1., rag=1.); g, _ = interior_grid(st, w.hm); copy_weights(ob, to_rest(w, g.reshape(-1, 3))[::1]); e = D.objects.get("WOUND_FRAME") or empty("WOUND_FRAME", "02_Wound", s=.02)
    e.parent = D.objects["SRIG"]; e.matrix_parent_inverse = M.Identity(4); e.matrix_basis = w.m; return w
def to_rest(w, p): return p @ w.Mn[:3, :3].T + w.Mn[:3, 3]
def wound_set(w, st):
    """write the skin + interior for one state"""
    L = w.sk["loc"]; new = deform(L[:, 0], L[:, 1], w.sk["side"], st, w.hm, L[:, 2]); fade = (np.clip((.073 - np.abs(L[:, 0])) / .02, 0, 1))[:, None]; new = L * (1 - fade) + new * fade
    co = w.sk["co"].copy(); co[w.sk["reg"]] = to_rest(w, new); me = D.objects["ARM"].data; me.vertices.foreach_set("co", co.ravel()); me.update()
    g, d = interior_grid(st, w.hm); ob = D.objects["WOUND_IN"]
    gu = np.gradient(g, axis=0); gs = np.gradient(g, axis=1); nr = np.cross(gu, gs); nr /= np.linalg.norm(nr, axis=2, keepdims=True) + 1e-12; nr *= np.sign(nr[:, NS // 2, 2].mean())
    op = np.clip((g[:, -1, 1] - g[:, 0, 1]) / .010, 0, 1)[:, None]; fat = ss_np((d - 2.9) / .6) * (1 - ss_np((d - 8.0) / 1.2)) * op; mus = ss_np((d - 8.2) / 1.2) * op
    g = g + nr * (fat * (w.lob * .00062 - .0002) + op * .00022 * np.sin(d * 5.) * (1 - fat) * (1 - mus) * np.clip(d, 0, 1) + mus * w.mrel * .0006)[..., None]
    ob.data.vertices.foreach_set("co", to_rest(w, g.reshape(-1, 3)).ravel()); ob.data.attributes["depth"].data.foreach_set("value", d.ravel().astype(np.float32)); ob.data.update()
    ob.hide_render = st["amp"] < .01; ob.hide_viewport = st["amp"] < .01
print("wound loaded")
