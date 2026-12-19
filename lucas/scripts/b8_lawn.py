# LUCAS b8: 1945 South Lawn set (mowed lawn + soft portico), suit cleanup for the President stand-in (TRUMAN_*).
import bpy, bmesh, math
from mathutils import Vector as V
D = bpy.data
LX = -1500.            # was -30000: 30 km from the origin float precision speckled the faces (2026-12-18)
def col(n, parent="02_Sets"):
    c = D.collections.get(n) or D.collections.new(n)
    if c.name not in [x.name for x in D.collections[parent].children]: D.collections[parent].children.link(c)
    return c
def kill(n):
    o = D.objects.get(n)
    if o: D.objects.remove(o, do_unlink=True)
LAWN = col("LAWN")
kill("LAWN_GROUND")
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=60, size=120)
me = D.meshes.new("LAWN_GROUND"); bm.to_mesh(me); bm.free()
g = D.objects.new("LAWN_GROUND", me); LAWN.objects.link(g); g.location = (LX, 0, 0)
m = D.materials.get("M_Lawn") or D.materials.new("M_Lawn"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
N = nt.nodes.new; L = nt.links.new
out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
geo = N("ShaderNodeNewGeometry")
st = N("ShaderNodeTexWave"); st.wave_type = "BANDS"; st.bands_direction = "X"; st.inputs["Scale"].default_value = .012; st.inputs["Distortion"].default_value = 0
st.wave_profile = "SAW"; L(geo.outputs["Position"], st.inputs["Vector"])
th = N("ShaderNodeMath"); th.operation = "GREATER_THAN"; th.inputs[1].default_value = .5; L(st.outputs["Fac"], th.inputs[0])
nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 8; L(geo.outputs["Position"], nz.inputs["Vector"])
c1 = N("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[6].default_value = (.07, .14, .035, 1); c1.inputs[7].default_value = (.11, .19, .05, 1); L(th.outputs[0], c1.inputs[0])
c2 = N("ShaderNodeMix"); c2.data_type = "RGBA"; c2.blend_type = "MULTIPLY"; c2.inputs[0].default_value = .35; L(c1.outputs[2], c2.inputs[6]); L(nz.outputs["Color"], c2.inputs[7])
L(c2.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .9
bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .01; L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"])
g.data.materials.clear(); g.data.materials.append(m)
po = D.objects["PORTICO"]
for c in list(po.users_collection): c.objects.unlink(po)
LAWN.objects.link(po); po.location = (LX + 6, 58, 0); po.rotation_euler = (0, 0, 0); po.scale = (1.15, 1.15, 1.15)
# President stand-in: move to LAWN, clean the shiny import material
tr = D.collections["TRUMAN"]
if tr.name in [x.name for x in D.collections["03_Characters"].children]: pass
mat = D.objects["TRUMAN_a"].data.materials[0]
b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
if not any(n.type == "MAP_RANGE" for n in mat.node_tree.nodes):
    r = b.inputs["Roughness"]
    mr = mat.node_tree.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .55; mr.inputs["To Max"].default_value = .92
    if r.is_linked:
        src = r.links[0].from_socket; mat.node_tree.links.new(src, mr.inputs["Value"])
    else: mr.inputs["Value"].default_value = r.default_value
    mat.node_tree.links.new(mr.outputs[0], r)
b.inputs["Metallic"].default_value = 0
for o in (D.objects["TRUMAN_a"], D.objects["TRUMAN_b"]):
    for p in o.data.polygons: p.use_smooth = True
D.objects["TRUMAN_ROOT"].location = (0, 0, -500)
print("lawn ok")
