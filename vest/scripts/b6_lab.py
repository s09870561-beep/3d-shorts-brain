# Lab set at X = -30: NIJ clay backing (610 x 610 x 140 mm Roma Plastilina in a wooden frame) with the backface crater
# (44 mm deep, raised lip), a steel depth gauge (bridge bar + probe GAUGE_PROBE that slides into the crater),
# a lab bench, and a soft key light. Crater centre = LAB_C.
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix
D = bpy.data; S = bpy.context.scene
LAB = V((-30, 0, 0)); C = LAB + V((0, -.07, 1.20))         # crater centre on the clay face (face normal -Y)
col = D.collections["02_Sets"]
def rm(n):
    o = D.objects.get(n)
    if o: D.objects.remove(o)
def mat(name, base, rough, noise=0.0, scale=40, bump=0.0, metal=0.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    b = N("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    tc = N("ShaderNodeTexCoord"); ns = N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = scale; ns.inputs["Detail"].default_value = 6; L(tc.outputs["Object"], ns.inputs["Vector"])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; cs = [s for s in mx.inputs if s.type == "RGBA"]; cs[0].default_value = (*[c * (1 - noise) for c in base], 1); cs[1].default_value = (*[min(.8, c * (1 + noise)) for c in base], 1)
    L(ns.outputs["Fac"], mx.inputs[0]); L(next(o for o in mx.outputs if o.type == "RGBA"), b.inputs["Base Color"])
    if bump:
        bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .001; L(ns.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    out = N("ShaderNodeOutputMaterial"); L(b.outputs[0], out.inputs["Surface"]); return m
M_CLAY = mat("M_CLAY", (.42, .33, .22), .58, .18, 220, .25)
M_WOOD = mat("M_WOOD_FRAME", (.36, .22, .11), .62, .25, 18, .15)
M_STEEL = mat("M_STEEL", (.62, .62, .64), .28, .05, 300, .05, 1.0)
M_BENCH = mat("M_BENCH", (.55, .56, .58), .45, .06, 30, .05)

# clay face: grid 0.60 x 0.60 m, 3 mm near the crater -> numpy displacement along +Y (into the block)
rm("LAB_CLAY")
n = 161; u = np.linspace(-.30, .30, n)
uu = np.sign(u) * (np.abs(u) / .30) ** 1.6 * .30                  # denser near the centre
X, Z = np.meshgrid(uu, uu); R = np.sqrt(X ** 2 + Z ** 2)
dep = .044 * np.exp(-(R / .030) ** 2.2) - .0045 * np.exp(-((R - .052) / .014) ** 2)
dep += .0006 * np.sin(np.arctan2(Z, X) * 9) * np.exp(-((R - .05) / .02) ** 2)
bm = bmesh.new()
vs = [[bm.verts.new((C.x + X[i, j], C.y + dep[i, j], C.z + Z[i, j])) for j in range(n)] for i in range(n)]
for i in range(n - 1):
    for j in range(n - 1): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
for f in bm.faces: f.smooth = True
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.faces.ensure_lookup_table()
if bm.faces[len(bm.faces) // 3].normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
me = D.meshes.new("LAB_CLAY"); bm.to_mesh(me); bm.free(); o = D.objects.new("LAB_CLAY", me); col.objects.link(o); me.materials.append(M_CLAY)
# clay body behind the face + wooden frame (4 boards, 25 mm thick, 150 mm deep)
rm("LAB_FRAME"); bm = bmesh.new()
def box(c, s):
    r = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=s, verts=r["verts"]); bmesh.ops.translate(bm, vec=c, verts=r["verts"])
cy = C.y + .07
box((C.x, cy, C.z + .3125), (.65, .15, .025)); box((C.x, cy, C.z - .3125), (.65, .15, .025))
box((C.x - .3125, cy, C.z), (.025, .15, .60)); box((C.x + .3125, cy, C.z), (.025, .15, .60))
bevel_geom = bm.edges[:]
bmesh.ops.bevel(bm, geom=bevel_geom, offset=.003, segments=2, affect="EDGES")
me = D.meshes.new("LAB_FRAME"); bm.to_mesh(me); bm.free(); o = D.objects.new("LAB_FRAME", me); col.objects.link(o); me.materials.append(M_WOOD)
rm("LAB_BODY"); bm = bmesh.new(); box((C.x, cy + .004, C.z), (.60, .136, .60))
me = D.meshes.new("LAB_BODY"); bm.to_mesh(me); bm.free(); o = D.objects.new("LAB_BODY", me); col.objects.link(o); me.materials.append(M_CLAY)
# bench / stand
rm("LAB_BENCH"); bm = bmesh.new(); box((C.x, cy, C.z - .36), (1.4, .8, .05)); box((C.x, cy, (C.z - .385) / 2), (1.2, .7, C.z - .385))
me = D.meshes.new("LAB_BENCH"); bm.to_mesh(me); bm.free(); o = D.objects.new("LAB_BENCH", me); col.objects.link(o); me.materials.append(M_BENCH)
# depth gauge: bridge bar across the crater (on the clay face plane) + probe rod along +Y
rm("GAUGE_BAR"); bm = bmesh.new(); box((C.x, C.y - .006, C.z + .0), (.26, .012, .018)); box((C.x - .12, C.y - .002, C.z), (.012, .006, .03)); box((C.x + .12, C.y - .002, C.z), (.012, .006, .03))
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.0012, segments=2, affect="EDGES")
me = D.meshes.new("GAUGE_BAR"); bm.to_mesh(me); bm.free(); o = D.objects.new("GAUGE_BAR", me); col.objects.link(o); me.materials.append(M_STEEL)
rm("GAUGE_PROBE"); bm = bmesh.new()
r = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.003, radius2=.003, depth=.09)
bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
bmesh.ops.translate(bm, vec=(0, -.045, 0), verts=r["verts"])            # tip at local origin, rod toward -Y
r = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=.0035)
for f in bm.faces: f.smooth = True
me = D.meshes.new("GAUGE_PROBE"); bm.to_mesh(me); bm.free(); o = D.objects.new("GAUGE_PROBE", me); col.objects.link(o); me.materials.append(M_STEEL)
o.location = C + V((0, -.05, 0))
lab_c = D.objects.get("LAB_C") or D.objects.new("LAB_C", None)
if not lab_c.users_collection: D.collections["08_Asset_Anchors"].objects.link(lab_c)
lab_c.location = C
# lab floor
rm("LAB_FLOOR"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6)
me = D.meshes.new("LAB_FLOOR"); bm.to_mesh(me); bm.free(); o = D.objects.new("LAB_FLOOR", me); col.objects.link(o); o.location = LAB; me.materials.append(mat("M_LAB_FLOOR", (.40, .41, .43), .5, .05, 4))
# key light
kl = D.objects.get("LAB_KEY")
if kl is None:
    ld = D.lights.new("LAB_KEY", "AREA"); kl = D.objects.new("LAB_KEY", ld); D.collections["07_Lights"].objects.link(kl)
kl.data.energy = 120; kl.data.size = .8; kl.data.color = (1, .95, .88)
kl.location = C + V((-.7, -1.0, .9)); kl.rotation_mode = "QUATERNION"; kl.rotation_quaternion = (C - kl.location).to_track_quat("-Z", "Y")
for nm in ("LAB_CLAY", "LAB_FRAME", "LAB_BODY", "LAB_BENCH", "GAUGE_BAR", "GAUGE_PROBE", "LAB_FLOOR", "LAB_KEY"):
    D.objects[nm].hide_render = True; D.objects[nm].hide_viewport = True
print("LAB OK", C)
