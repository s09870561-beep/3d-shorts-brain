# Lighting pass: brighter world, cool fill per set (FILL_ST street, FILL_GD garden), camera-parented specular KEY_CARD for
# the copper, Kevlar glow colour, Kevlar gets NG_CUT (S07 weave section), fainter Mach cone.
import bpy, math
from mathutils import Vector as V
D = bpy.data; S = bpy.context.scene
w = D.worlds["W_VEST"]; ms = next(n for n in w.node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY")
ms.inputs[1].default_value = .85
def area(name, loc, target, energy, size, col, diffuse=1.0, spec=1.0, parent=None):
    o = D.objects.get(name)
    if o is None:
        ld = D.lights.new(name, "AREA"); o = D.objects.new(name, ld); D.collections["07_Lights"].objects.link(o)
    o.data.energy = energy; o.data.size = size; o.data.color = col; o.data.diffuse_factor = diffuse; o.data.specular_factor = spec
    o.parent = parent; o.location = loc; o.rotation_mode = "QUATERNION"
    if target is not None: o.rotation_quaternion = (V(target) - V(loc)).to_track_quat("-Z", "Y")
    return o
area("FILL_ST", (1.2, -3.2, 2.2), (0, 0, 1.25), 420, 2.5, (.86, .91, 1.0))
area("FILL_GD", (61.6, -3.0, 2.4), (60, 0, 1.2), 380, 2.5, (.88, .92, 1.0))
area("RIM_ST", (-.9, 1.6, 2.0), (0, 0, 1.3), 160, 1.2, (.80, .88, 1.0))
kc = area("KEY_CARD", (-.15, .12, .0), None, 6, .12, (1, .97, .92), diffuse=0.0, spec=1.0, parent=D.objects["CAM"])
kc.rotation_quaternion = (1, 0, 0, 0)
for n in ("FILL_ST", "FILL_GD", "RIM_ST"): D.objects[n].data.use_shadow = False if n != "RIM_ST" else True
# Kevlar glow: pale blue, lower (AgX turns strong emission white)
m = D.materials["M_KEVLAR"]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Emission Color"].default_value = (.10, .42, 1.0, 1)
gs = b.inputs["Emission Strength"].links[0].from_node; gs.inputs[1].default_value = 1.3
# Kevlar clip (NG_CUT) for the S07 section
g = D.node_groups["NG_CUT"]; nt = m.node_tree
if not any(n.type == "GROUP" and n.node_tree == g for n in nt.nodes):
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); src = out.inputs["Surface"].links[0].from_socket
    gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = g; nt.links.new(src, gn.inputs[0]); nt.links.new(gn.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "DITHERED"
print("LIGHT OK")
