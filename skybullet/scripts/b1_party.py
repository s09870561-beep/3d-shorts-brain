# Sky-bullet: rooftop wedding dressing. Cloth-covered round tables (simple geometry), PH chairs (linked copies),
# balloon bunches (Sketchfab latex balloon template, own materials), catenary string lights.
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix
D = bpy.data; random.seed(7)
C = lambda n: D.collections[n]

def clear(prefix):
    for o in [o for o in D.objects if o.name.startswith(prefix)]: D.objects.remove(o)
for p in ("TABLE_", "CHAIR_", "BAL_", "STR_", "LIGHTS_", "POLE_", "BULB"): clear(p)

def mat(name, col, rough=.6, sss=0, emis=None, sheen=0, coat=0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.3, .2, .15)
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08
    if emis: b.inputs["Emission Color"].default_value = (*emis[0], 1); b.inputs["Emission Strength"].default_value = emis[1]
    return m

# ---------- chair template: origin at floor centre
src = D.objects.get("outdoor_table_chair_set_01_chair_01")
if src:
    for n in ("outdoor_table_chair_set_01_chair_02", "outdoor_table_chair_set_01_table"):
        if n in D.objects: D.objects.remove(D.objects[n])
    me = src.data; xs = [v.co for v in me.vertices]
    cx = (min(v.x for v in xs) + max(v.x for v in xs)) / 2; cy = (min(v.y for v in xs) + max(v.y for v in xs)) / 2; z0 = min(v.z for v in xs)
    me.transform(Matrix.Translation((-cx, -cy, -z0))); src.name = "SRC_CHAIR"
    for c in src.users_collection: c.objects.unlink(src)
    C("08_Asset_Anchors").objects.link(src); src.hide_render = True; src.hide_set(True)
chair = D.objects.get("SRC_CHAIR")
# chair faces: find the backrest side (higher verts) -> back direction
vs = chair.data.vertices; hi = [v.co for v in vs if v.co.z > .7]; back = V((sum(v.x for v in hi) / len(hi), sum(v.y for v in hi) / len(hi), 0)).normalized()

# ---------- tables: 1.5 m round, cloth with a soft drop and hem flare
cloth = mat("M_Tablecloth", (.78, .76, .72), .82, sss=.15, sheen=.4)
def cloth_table(name, loc):
    bm = bmesh.new(); R = .78; H = .76; S = 72; prof = [(0, H + .012), (R - .02, H + .012), (R, H), (R + .015, H - .05)] + [(R + .015 + .05 * (t ** 1.6), H - .05 - t * (H - .06)) for t in [i / 10 for i in range(1, 11)]]
    rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))]); continue
        ring = []
        for i in range(S):
            a = 2 * math.pi * i / S; w = 1 + (.018 * math.sin(a * 9 + 1.3) * (1 if z < H - .06 else 0) * (H - z) / H)   # gentle folds on the drop
            ring.append(bm.verts.new((r * w * math.cos(a), r * w * math.sin(a), z)))
        rings.append(ring)
    for A, B in zip(rings, rings[1:]):
        for i in range(S):
            j = (i + 1) % S
            f = bm.faces.new((A[0], B[i], B[j]) if len(A) == 1 else (A[i], B[i], B[j], A[j])); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(cloth)
    o = D.objects.new(name, me); C("04_Props").objects.link(o); o.location = loc; return o

TABLES = [(-4.6, 2.6), (4.4, 2.9), (-5.2, -3.0), (4.9, -2.7), (0.4, 4.9), (-1.2, -5.0), (6.4, 0.2)]
for k, (x, y) in enumerate(TABLES):
    cloth_table(f"TABLE_{k}", (x, y, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8 + random.uniform(-.12, .12) + k
        c = chair.copy(); c.name = f"CHAIR_{k}_{i}"; c.hide_render = False; c.hide_viewport = False; C("04_Props").objects.link(c)
        p = V((x + math.cos(a) * 1.12, y + math.sin(a) * 1.12, 0)); out = V((math.cos(a), math.sin(a), 0))
        c.location = p; c.rotation_euler = (0, 0, math.atan2(out.y, out.x) - math.atan2(back.y, back.x) + random.uniform(-.15, .15))
        c.hide_set(False)

# ---------- centrepieces: a small low vase of flowers is skipped for now (anchor for a library asset)
for k, (x, y) in enumerate(TABLES):
    a = D.objects.new(f"ANCHOR_centrepiece_{k}", None); a.empty_display_size = .2; C("08_Asset_Anchors").objects.link(a); a.location = (x, y, .78)

# ---------- balloons: latex bunches, wedding palette (white, blush, champagne gold, sage)
bsrc = D.objects["BALLOON_SRC"]; bsrc.hide_render = True; bsrc.hide_set(True)
for c in bsrc.users_collection: c.objects.unlink(bsrc)
C("08_Asset_Anchors").objects.link(bsrc)
me = bsrc.data; xs = [v.co for v in me.vertices]
cx = (min(v.x for v in xs) + max(v.x for v in xs)) / 2; cy = (min(v.y for v in xs) + max(v.y for v in xs)) / 2; cz = (min(v.z for v in xs) + max(v.z for v in xs)) / 2
me.transform(Matrix.Translation((-cx, -cy, -cz)))
ext = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]; up = ext.index(max(ext))      # balloon long axis
k_ = .30 / min(e for e in ext); bsrc.scale = (1, 1, 1)
PAL = [("M_Bal_White", (.78, .75, .70)), ("M_Bal_Blush", (.80, .52, .50)), ("M_Bal_Gold", (.72, .52, .26)), ("M_Bal_Sage", (.48, .58, .46))]
bm_ = {n: mat(n, c, .32, sss=.35, coat=.6) for n, c in PAL}
next(n for n in D.materials["M_Bal_Gold"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = .75
strm = mat("M_String", (.70, .68, .64), .7)
rot_up = Matrix.Identity(4) if up == 2 else (Matrix.Rotation(math.radians(90), 4, 'X') if up == 1 else Matrix.Rotation(math.radians(-90), 4, 'Y'))
BUNCHES = [((-3.1, 3.6, 0.0), 9), ((3.0, 4.4, 0.0), 8), ((-6.9, 5.8, 0.98), 7), ((7.0, 5.9, 0.98), 7), ((-2.4, -4.6, 0.0), 6), ((2.2, -1.6, 0.0), 7), ((-7.2, -1.0, 0.98), 6)]
for bi, (base, n) in enumerate(BUNCHES):
    base = V(base); top = base + V((random.uniform(-.2, .2), random.uniform(-.2, .2), random.uniform(2.6, 3.4)))
    for j in range(n):
        o = bsrc.copy(); o.name = f"BAL_{bi}_{j}"; C("04_Props").objects.link(o); o.hide_render = False; o.hide_set(False)
        off = V((random.gauss(0, .26), random.gauss(0, .26), random.gauss(0, .22)))
        p = top + off; tilt = (p - base).normalized()
        q = V((0, 0, 1)).rotation_difference(tilt)
        o.matrix_world = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ rot_up @ Matrix.Diagonal((k_, k_, k_, 1)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, 'Z')
        o.data = bsrc.data; o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = bm_[PAL[(j + bi) % 4][0]]
        # string: slight sag curve from balloon knot to base
        knot = p - tilt * .17
        cu = D.curves.new(f"STR_{bi}_{j}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0012; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
        for bp, pt in zip(sp.bezier_points, (knot, base + V((0, 0, .02)))):
            bp.co = pt; bp.handle_left_type = bp.handle_right_type = "AUTO"
        so = D.objects.new(f"STR_{bi}_{j}", cu); so.data.materials.append(strm); C("04_Props").objects.link(so)
    w = D.objects.new(f"BAL_weight_{bi}", None); w.location = base; C("08_Asset_Anchors").objects.link(w)

# ---------- string lights: catenaries between 3 m poles, warm bulbs
bulb = mat("M_Bulb", (.80, .62, .36), .3, emis=((1, .62, .28), 9))
wire = mat("M_Wire", (.05, .05, .05), .5)
polem = mat("M_Pole", (.12, .11, .10), .45)
POLES = [(-7.6, 6.6), (7.6, 6.6), (7.6, -6.6), (-7.6, -6.6), (0, 6.6), (0, -6.6)]
for i, (x, y) in enumerate(POLES):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=.035, radius2=.03, depth=3.1); me = D.meshes.new(f"POLE_{i}"); bm.to_mesh(me); bm.free(); me.materials.append(polem)
    o = D.objects.new(f"POLE_{i}", me); o.location = (x, y, 1.55); C("02_Sets").objects.link(o)
RUNS = [(0, 2), (4, 3), (1, 5), (5, 3), (0, 5), (4, 1), (4, 5), (0, 3)]
bmb = bmesh.new()
for ri, (a, b) in enumerate(RUNS):
    A = V((*POLES[a], 3.05)); B = V((*POLES[b], 3.05)); L = (B - A).length; sag = .06 * L
    pts = [A.lerp(B, t) - V((0, 0, sag * 4 * t * (1 - t))) for t in [i / 40 for i in range(41)]]
    cu = D.curves.new(f"LIGHTS_{ri}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .003; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p_, pt in zip(sp.points, pts): p_.co = (*pt, 1)
    o = D.objects.new(f"LIGHTS_{ri}", cu); o.data.materials.append(wire); C("02_Sets").objects.link(o)
    nb = int(L / .55)
    for k in range(1, nb):
        t = k / nb; pt = A.lerp(B, t) - V((0, 0, sag * 4 * t * (1 - t) + .05))
        bmesh.ops.create_uvsphere(bmb, u_segments=10, v_segments=7, radius=.028, matrix=Matrix.Translation(pt))
me = D.meshes.new("BULBS"); bmb.to_mesh(me); bmb.free(); me.materials.append(bulb)
for p in me.polygons: p.use_smooth = True
o = D.objects.new("BULBS", me); C("02_Sets").objects.link(o)
print("party ok: tables", len(TABLES), "balloons", sum(n for _, n in BUNCHES), "back", back)
