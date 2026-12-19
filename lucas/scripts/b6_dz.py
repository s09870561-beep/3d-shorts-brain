# LUCAS b6: 1961 drop zone (Fort Bragg-like farmland + pine), C-130 at altitude with an open para door,
# grass patch at the landing zone, parachute packs. Separate set at x = OX (never visible from Iwo).
import bpy, bmesh, math
import numpy as np
from mathutils import Vector as V
D = bpy.data
OX, ALT = 6000., 380.     # was 30000: float precision at 30 km (2026-12-18)
LZ = V((OX - 3., -120., 0.))
def col(n, parent="02_Sets"):
    c = D.collections.get(n) or D.collections.new(n)
    if c.name not in [x.name for x in D.collections[parent].children]: D.collections[parent].children.link(c)
    return c
def kill(n):
    o = D.objects.get(n)
    if o: D.objects.remove(o, do_unlink=True)
DZ = col("DZ")

# ---------------------------------------------------------------- plane
pl = D.objects["C130_SRC"]; pl.location = (OX, 0, ALT); pl.rotation_euler = (0, 0, 0)
for o in pl.children_recursive:
    if o.name.startswith("Object_5"): o.hide_render = o.hide_viewport = True   # landing gear
bpy.context.view_layer.update()
inv = pl.matrix_world
kill("DOOR_CUT")
bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1)
bmesh.ops.scale(bm, vec=(1.2, .9, 1.8), verts=r["verts"])
me = D.meshes.new("DOOR_CUT"); bm.to_mesh(me); bm.free()
cut = D.objects.new("DOOR_CUT", me); DZ.objects.link(cut)
cut.location = (OX - 2.25, 6.05, ALT + 3.65); cut.display_type = "WIRE"; cut.hide_render = True
cut.parent = pl; cut.matrix_parent_inverse = pl.matrix_world.inverted()       # the hole must fly with the plane
fus = D.objects["Object_6"]
for m in list(fus.modifiers):
    if m.type == "BOOLEAN": fus.modifiers.remove(m)
bo = fus.modifiers.new("DOOR", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = cut
try: bo.solver = "EXACT"
except TypeError: pass
try: bo.use_hole_tolerant = True
except Exception: pass
cut.hide_set(True)
# dark interior box behind the door (open toward -X)
kill("DOOR_IN")
bm = bmesh.new()
x0, x1, y0, y1, z0, z1 = -1.72, -.2, 5.2, 6.9, 2.55, 4.7
vs = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
for f in ((0, 1, 2, 3), (4, 7, 6, 5), (1, 5, 6, 2), (0, 4, 5, 1), (3, 2, 6, 7)): bm.faces.new([vs[i] for i in f])
me = D.meshes.new("DOOR_IN"); bm.to_mesh(me); bm.free()
din = D.objects.new("DOOR_IN", me); DZ.objects.link(din); din.parent = pl
din.matrix_parent_inverse = pl.matrix_world.inverted(); din.location = (OX, 0, ALT)
mi = D.materials.get("M_PlaneInterior") or D.materials.new("M_PlaneInterior"); mi.use_nodes = True
b = next(n for n in mi.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.06, .065, .055, 1); b.inputs["Roughness"].default_value = .8
din.data.materials.clear(); din.data.materials.append(mi)

# ---------------------------------------------------------------- ground
kill("DZ_GROUND")
n = 260; u = np.linspace(-1, 1, n); s = np.sign(u) * np.abs(u) ** 1.8 * 4500
X, Y = np.meshgrid(s + OX, s + LZ.y)
dl = np.sqrt((X - LZ.x) ** 2 + (Y - LZ.y) ** 2)
Z = (2.5 * np.sin(X * .004 + 1) * np.cos(Y * .0031) + 1.5 * np.sin(X * .011 + Y * .007)) * np.clip((dl - 60) / 200, 0, 1)
me = D.meshes.new("DZ_GROUND")
verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
faces = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
me.from_pydata(verts.tolist(), [], faces); me.update()
for p in me.polygons: p.use_smooth = True
g = D.objects.new("DZ_GROUND", me); DZ.objects.link(g)
m = D.materials.get("M_DZ") or D.materials.new("M_DZ"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
N = nt.nodes.new; L = nt.links.new
out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
geo = N("ShaderNodeNewGeometry")
# fields: rectangular plots (snapped coords -> white noise -> palette) with dirt tracks on the edges
sn = N("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (150, 95, 1); L(geo.outputs["Position"], sn.inputs[0])
wn = N("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"; L(sn.outputs[0], wn.inputs["Vector"])
sep = N("ShaderNodeSeparateColor"); L(wn.outputs["Color"], sep.inputs[0])
cr = N("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; e = cr.color_ramp.elements
pal = [(0, (.10, .17, .055)), (.2, (.26, .23, .12)), (.36, (.15, .22, .07)), (.52, (.20, .15, .085)), (.68, (.12, .19, .06)), (.84, (.28, .26, .15))]
e[0].position, e[0].color = pal[0][0], (*pal[0][1], 1); e[1].position, e[1].color = pal[1][0], (*pal[1][1], 1)
for p_, c_ in pal[2:]: el = e.new(p_); el.color = (*c_, 1)
L(sep.outputs[0], cr.inputs[0])
# crop rows inside each plot
wv = N("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = .25; wv.inputs["Distortion"].default_value = 0; L(geo.outputs["Position"], wv.inputs["Vector"])
rw = N("ShaderNodeMix"); rw.data_type = "RGBA"; rw.blend_type = "MULTIPLY"; rw.inputs[0].default_value = .25; L(cr.outputs[0], rw.inputs[6]); L(wv.outputs["Color"], rw.inputs[7])
# tracks: position modulo plot size near 0
md_ = N("ShaderNodeVectorMath"); md_.operation = "WRAP"; md_.inputs[1].default_value = (150, 95, 1); md_.inputs[2].default_value = (0, 0, 0); L(geo.outputs["Position"], md_.inputs[0])
sx = N("ShaderNodeSeparateXYZ"); L(md_.outputs[0], sx.inputs[0])
mnx = N("ShaderNodeMath"); mnx.operation = "MINIMUM"; L(sx.outputs[0], mnx.inputs[0]); L(sx.outputs[1], mnx.inputs[1])
tr = N("ShaderNodeMath"); tr.operation = "LESS_THAN"; tr.inputs[1].default_value = 3.0; L(mnx.outputs[0], tr.inputs[0])
tk = N("ShaderNodeMix"); tk.data_type = "RGBA"; tk.inputs[7].default_value = (.34, .29, .20, 1); L(tr.outputs[0], tk.inputs[0]); L(rw.outputs[2], tk.inputs[6])
# pine forest blocks
nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1 / 520.; nz.inputs["Detail"].default_value = 4; L(geo.outputs["Position"], nz.inputs["Vector"])
fm = N("ShaderNodeMapRange"); fm.inputs["From Min"].default_value = .52; fm.inputs["From Max"].default_value = .56; L(nz.outputs["Fac"], fm.inputs["Value"])
fn = N("ShaderNodeTexNoise"); fn.inputs["Scale"].default_value = 1 / 9.; fn.inputs["Detail"].default_value = 3; L(geo.outputs["Position"], fn.inputs["Vector"])
fc = N("ShaderNodeMix"); fc.data_type = "RGBA"; fc.inputs[6].default_value = (.025, .05, .025, 1); fc.inputs[7].default_value = (.07, .12, .05, 1); L(fn.outputs["Fac"], fc.inputs[0])
mf = N("ShaderNodeMix"); mf.data_type = "RGBA"; L(fm.outputs[0], mf.inputs[0]); L(tk.outputs[2], mf.inputs[6]); L(fc.outputs[2], mf.inputs[7])
# close-up: grassy near the landing zone
lz = N("ShaderNodeVectorMath"); lz.operation = "DISTANCE"; lz.inputs[1].default_value = LZ; L(geo.outputs["Position"], lz.inputs[0])
lm = N("ShaderNodeMapRange"); lm.inputs["From Min"].default_value = 7; lm.inputs["From Max"].default_value = 26; L(lz.outputs["Value"], lm.inputs["Value"])
gn = N("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value = 1.3; gn.inputs["Detail"].default_value = 6; L(geo.outputs["Position"], gn.inputs["Vector"])
gc = N("ShaderNodeMix"); gc.data_type = "RGBA"; gc.inputs[6].default_value = (.035, .06, .018, 1); gc.inputs[7].default_value = (.10, .11, .045, 1); L(gn.outputs["Fac"], gc.inputs[0])
ml = N("ShaderNodeMix"); ml.data_type = "RGBA"; L(lm.outputs[0], ml.inputs[0]); L(gc.outputs[2], ml.inputs[6]); L(mf.outputs[2], ml.inputs[7])
# haze with distance
cd = N("ShaderNodeCameraData"); hz = N("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 500; hz.inputs["From Max"].default_value = 7000
hz.inputs["To Max"].default_value = .7; L(cd.outputs["View Distance"], hz.inputs["Value"])
mh = N("ShaderNodeMix"); mh.data_type = "RGBA"; mh.inputs[7].default_value = (.55, .63, .74, 1); L(hz.outputs[0], mh.inputs[0]); L(ml.outputs[2], mh.inputs[6])
L(mh.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .92
bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .4; L(fn.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"])
g.data.materials.clear(); g.data.materials.append(m)

# ---------------------------------------------------------------- grass scatter at the landing zone
gcoll = D.collections["grass_medium_01_LOD0"]
for sc_ in D.scenes:
    if gcoll.name in [c.name for c in sc_.collection.children]: sc_.collection.children.unlink(gcoll)
for c in D.collections:
    if gcoll.name in [x.name for x in c.children]: c.children.unlink(gcoll)
gcoll.use_fake_user = True
for o in gcoll.objects: o.location = (0, 0, 0)
kill("DZ_GRASS")
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=7.)
me = D.meshes.new("DZ_GRASS"); bm.to_mesh(me); bm.free()
gr = D.objects.new("DZ_GRASS", me); DZ.objects.link(gr); gr.location = LZ
ng = D.node_groups.get("GN_GRASS") or D.node_groups.new("GN_GRASS", "GeometryNodeTree"); ng.nodes.clear()
for it in list(ng.interface.items_tree): ng.interface.remove(it)
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
G = ng.nodes.new; GL = ng.links.new
gi = G("NodeGroupInput"); go_ = G("NodeGroupOutput")
dp = G("GeometryNodeDistributePointsOnFaces"); dp.inputs["Density"].default_value = 42; dp.inputs["Seed"].default_value = 3
GL(gi.outputs[0], dp.inputs["Mesh"])
ci = G("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = gcoll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
io = G("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
GL(dp.outputs["Points"], io.inputs["Points"]); GL(ci.outputs[0], io.inputs["Instance"])
ri = G("FunctionNodeRandomValue"); ri.data_type = "INT"; ri.inputs["Max"].default_value = 16
GL(ri.outputs[0], io.inputs["Instance Index"])
rr = G("FunctionNodeRandomValue"); rr.data_type = "FLOAT_VECTOR"; rr.inputs["Max"].default_value = (0, 0, 6.283)
GL(rr.outputs[0], io.inputs["Rotation"])
rs = G("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; rs.inputs["Min"].default_value = .9; rs.inputs["Max"].default_value = 1.6
GL(rs.outputs[0], io.inputs["Scale"])
jo = G("GeometryNodeJoinGeometry"); GL(io.outputs[0], jo.inputs[0])
GL(jo.outputs[0], go_.inputs[0])
md = gr.modifiers.get("GRASS") or gr.modifiers.new("GRASS", "NODES"); md.node_group = ng
gr.data.materials.clear(); gr.data.materials.append(m)

# ---------------------------------------------------------------- parachute packs (canvas boxes)
canvas = D.materials.get("M_Canvas") or D.materials.new("M_Canvas"); canvas.use_nodes = True
b = next(n for n in canvas.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.20, .22, .13, 1); b.inputs["Roughness"].default_value = .85
for nm, sz in (("PACK_MAIN", (.36, .16, .46)), ("PACK_RES", (.30, .12, .18))):
    kill(nm); bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=sz, verts=r["verts"])
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.03, segments=3, affect="EDGES")
    me = D.meshes.new(nm); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = D.objects.new(nm, me); col("04_Props", "04_Props") if False else D.collections["04_Props"].objects.link(o)
    o.data.materials.append(canvas); o.location = (0, 0, -500)
print("dz ok")
