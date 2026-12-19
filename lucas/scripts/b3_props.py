# LUCAS: custom props that no library has (re-runnable, exec in the GUI).
# GRENADE_A/B: Japanese Type 97 hand grenade (segmented steel body Ø50 mm, brass fuze, striker cap, pin + cord). Axis +Z.
# MEDAL: Navy Medal of Honor (1942 type): inverted gold star with a wreath ring, on a light-blue neck ribbon with 13 stars.
# CHUTE_MAIN: unopened main canopy streaming as a long fabric tube (shape driven per frame by s_shots: flutter).
# CHUTE_RES: reserve canopy half-spilled.  PORTICO: soft-focus 1945 White House south portico (columns, balustrade).
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix as M
D = bpy.data
col = lambda n: D.collections[n]
def kill(n):
    o = D.objects.get(n)
    if o: D.objects.remove(o)
def mat(name, color, rough=.5, metal=0., extra=None):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if extra: extra(m, b)
    return m
def worn(m, b):   # painted steel: noise wear to bare metal on edges (pointiness-free: noise + AO)
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90; nz.inputs["Detail"].default_value = 10
    ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .004; ao.inside = True
    mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .58; mr.inputs[2].default_value = .66; L(nz.outputs[0], mr.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.095, .092, .075, 1); mx.inputs[7].default_value = (.42, .40, .36, 1)   # lifted off the black ash
    L(mr.outputs[0], mx.inputs[0]); L(mx.outputs[2], b.inputs["Base Color"]); L(mr.outputs[0], b.inputs["Metallic"])
    rr = N("ShaderNodeMapRange"); rr.inputs[3].default_value = .62; rr.inputs[4].default_value = .38; L(mr.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .3; bp.inputs["Distance"].default_value = .0003; L(nz.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])

# ------------------------------------------------------------ grenade
def lathe(profile, seg, name):
    bm = bmesh.new(); rings = []
    for z, r in profile:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for A, B in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg; bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return me
def grenade(name):
    for s in ("", "_FUZE", "_CAP", "_PIN"): kill(name + s)
    # body: Ø50, 60 mm tall, 5 rows x 8 columns of raised blocks (displaced lathe)
    seg, rows = 128, 120
    zs = np.linspace(0, .060, rows)
    prof = []
    for z in zs:
        t = z / .060
        r = .0235 * (1 - .10 * (2 * t - 1) ** 8) + .0016
        prof.append((z, r))
    me = lathe(prof, seg, name)
    for v in me.vertices:
        x, y, z = v.co; a = math.atan2(y, x); t = z / .060
        if .03 < t < .97:
            u = (a / (2 * math.pi) * 8) % 1; w = (t * 5) % 1
            groove = min(1, abs(u - .5) * 2 / .16) if abs(u - .5) > .42 else 1
            ga = 1 - max(0, 1 - min(u, 1 - u) / .06); gb = 1 - max(0, 1 - min(w, 1 - w) / .07)
            d = -.0027 * (1 - ga * gb)          # deeper grid: the segmented body must read at frame 1
            r = math.hypot(x, y) + d; v.co.x, v.co.y = r * math.cos(a), r * math.sin(a)
    for p in me.polygons: p.use_smooth = True
    g = D.objects.new(name, me); col("04_Props").objects.link(g)
    me.materials.append(mat("M_GrenadeSteel", (.05, .05, .045), .55, 0, worn))
    # fuze (brass), cap, pin
    fz = lathe([(.058, .0085), (.064, .0085), (.064, .0078), (.088, .0078), (.088, .0083), (.094, .0083)], 48, name + "_FUZE")
    for p in fz.polygons: p.use_smooth = True
    f = D.objects.new(name + "_FUZE", fz); col("04_Props").objects.link(f); f.parent = g
    fz.materials.append(mat("M_Brass2", (.56, .40, .17), .38, .9))
    cp = lathe([(.094, .0072), (.103, .0072), (.105, .0055), (.106, 0.0001)], 48, name + "_CAP")
    for p in cp.polygons: p.use_smooth = True
    c = D.objects.new(name + "_CAP", cp); col("04_Props").objects.link(c); c.parent = g
    cp.materials.append(mat("M_GrenadeSteel", (.05, .05, .045)))
    bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=24, radius=.009, cap_ends=False)
    pts = [v.co.copy() for v in bm.verts]; bm.free()
    cu = D.curves.new(name + "_PIN", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0007
    sp = cu.splines.new("POLY"); ring = [(0, .016 + p.x, .082 + p.y) for p in pts] + [(0, .016 + pts[0].x, .082 + pts[0].y)]
    sp.points.add(len(ring) - 1)
    for i, p in enumerate(ring): sp.points[i].co = (*p, 1)
    pn = D.objects.new(name + "_PIN", cu); col("04_Props").objects.link(pn); pn.parent = g
    cu.materials.append(mat("M_Brass2", (.56, .40, .17)))
    return g
grenade("GRENADE_A"); grenade("GRENADE_B")

# ------------------------------------------------------------ Medal of Honor (Navy 1942 pattern, simplified)
kill("MEDAL"); kill("MEDAL_RIBBON")
def star_mesh(R, r, depth, name):
    bm = bmesh.new(); pts = []
    for i in range(10):
        a = math.pi / 2 + math.pi + i * math.pi / 5          # inverted star: one point down
        rr = R if i % 2 == 0 else r
        pts.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    f = bm.faces.new(pts); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=.0006, segments=2, affect="EDGES")
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return me
gold = mat("M_Gold", (.78, .55, .22), .28, 1.0)
st = D.objects.new("MEDAL", star_mesh(.020, .0085, .003, "MEDAL")); col("04_Props").objects.link(st); st.data.materials.append(gold)
for i in range(5):                                            # green-enamel leaf tips at each point (laurel)
    a = math.pi / 2 + math.pi + i * 2 * math.pi / 5
    nm = f"MEDAL_LEAF{i}"; kill(nm)
    lf = D.objects.new(nm, star_mesh(.0045, .002, .002, nm)); col("04_Props").objects.link(lf); lf.parent = st
    lf.location = (.012 * math.cos(a), -.001, .012 * math.sin(a)); lf.data.materials.append(mat("M_Enamel", (.08, .28, .12), .2))
kill("MEDAL_DISC")
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.0065, depth=.0045, location=(0, .0012, 0), rotation=(math.pi / 2, 0, 0))
dc = bpy.context.object; dc.name = "MEDAL_DISC"; dc.parent = st
for c in list(dc.users_collection): c.objects.unlink(dc)
col("04_Props").objects.link(dc); dc.data.materials.append(gold)
# neck ribbon: light blue (pantone 'Medal of Honor blue') with 13 white stars, as a curved strip
bm = bmesh.new(); W, H = .045, .20; nu, nv = 6, 40
vs = [[bm.verts.new(((u / nu - .5) * W, .003 * math.sin(v / nv * math.pi), .028 + v / nv * H)) for v in range(nv + 1)] for u in range(nu + 1)]
for u in range(nu):
    for v in range(nv): bm.faces.new((vs[u][v], vs[u + 1][v], vs[u + 1][v + 1], vs[u][v + 1]))
uv = bm.loops.layers.uv.new()
for f in bm.faces:
    for l in f.loops: l[uv].uv = ((l.vert.co.x / W) + .5, (l.vert.co.z - .028) / H)
me = D.meshes.new("MEDAL_RIBBON"); bm.to_mesh(me); bm.free()
rb = D.objects.new("MEDAL_RIBBON", me); col("04_Props").objects.link(rb); rb.parent = st
for p in me.polygons: p.use_smooth = True
def ribbon_mat(m, b):
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4, 18, 1); L(tc.outputs["UV"], mp.inputs[0])
    vo = N("ShaderNodeTexVoronoi"); vo.feature = "F1"; vo.inputs["Randomness"].default_value = 0; L(mp.outputs[0], vo.inputs["Vector"])
    lt = N("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .22; L(vo.outputs["Distance"], lt.inputs[0])
    sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sp.inputs[0])
    band = N("ShaderNodeMath"); band.operation = "LESS_THAN"; band.inputs[1].default_value = .32; L(sp.outputs[1], band.inputs[0])
    st_ = N("ShaderNodeMath"); st_.operation = "MULTIPLY"; L(lt.outputs[0], st_.inputs[0]); L(band.outputs[0], st_.inputs[1])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.20, .42, .72, 1); mx.inputs[7].default_value = (.78, .78, .76, 1)
    L(st_.outputs[0], mx.inputs[0]); L(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Sheen Weight"].default_value = .6
    w = N("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 300; L(tc.outputs["UV"], w.inputs["Vector"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .15; L(w.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
me.materials.append(mat("M_Ribbon", (.20, .42, .72), .55, 0, ribbon_mat))
st.location = (0, 0, -500)

# ------------------------------------------------------------ parachutes (fabric tube + half-spilled reserve)
kill("CHUTE_MAIN"); kill("CHUTE_RES"); kill("CHUTE_LINES")
bm = bmesh.new(); seg, nv, Lm = 24, 60, 7.5
rings = []
for k in range(nv + 1):
    t = k / nv; r = .09 + .22 * math.sin(math.pi * min(1, t * 1.15)) ** .8
    rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), t * Lm)) for i in range(seg)])
for A, B in zip(rings, rings[1:]):
    for i in range(seg): j = (i + 1) % seg; bm.faces.new((A[i], A[j], B[j], B[i]))
me = D.meshes.new("CHUTE_MAIN"); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
cm = D.objects.new("CHUTE_MAIN", me); col("04_Props").objects.link(cm)
cm["rest"] = [c for v in me.vertices for c in v.co]                     # rest shape for the per-frame flutter
canopy = mat("M_Canopy", (.36, .38, .26), .7, 0, lambda m, b: b.inputs.__getitem__("Sheen Weight").__setattr__("default_value", .5))
me.materials.append(canopy)
bm = bmesh.new(); seg, nv = 32, 14
rings = []
for k in range(nv + 1):
    t = k / nv; r = .55 * math.sin(math.pi * .5 * t) ** .7 + .03; z = 1.6 * t - .9 * t ** 2
    rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg) * (1 + .25 * math.sin(5 * i / seg * 2 * math.pi) * t),
                                 r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
for A, B in zip(rings, rings[1:]):
    for i in range(seg): j = (i + 1) % seg; bm.faces.new((A[i], A[j], B[j], B[i]))
me = D.meshes.new("CHUTE_RES"); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
cr = D.objects.new("CHUTE_RES", me); col("04_Props").objects.link(cr); cr["rest"] = [c for v in me.vertices for c in v.co]
me.materials.append(mat("M_CanopyRes", (.72, .72, .68), .65))
for o in (cm, cr): o.location = (0, 0, -500)

# ------------------------------------------------------------ portico (soft background only)
kill("PORTICO")
bm = bmesh.new()
def box(c, s):
    r = bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=r["verts"]); bmesh.ops.translate(bm, vec=c, verts=r["verts"])
for i in range(6):                                            # curved colonnade, 6 columns visible
    a = math.radians(-40 + i * 16); c = V((9 * math.sin(a), 9 * math.cos(a) - 9, 0))
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.48, radius2=.42, depth=9.5)
    bmesh.ops.translate(bm, vec=c + V((0, 0, 4.75 + 1.2)), verts=r["verts"])
box(V((0, -1.5, 11.5)), V((18, 4, 2.2))); box(V((0, -1.5, .6)), V((20, 6, 1.2))); box(V((0, 2.5, 6)), V((22, .6, 12)))
for i in range(-9, 10): box(V((i * 1.1, -4.2, 13.2)), V((.25, .25, 1.0)))
me = D.meshes.new("PORTICO"); bm.to_mesh(me); bm.free()
po = D.objects.new("PORTICO", me); col("02_Sets").objects.link(po)
me.materials.append(mat("M_WhiteStone", (.74, .73, .70), .8)); po.location = (0, 0, -500)
print("props ok")
