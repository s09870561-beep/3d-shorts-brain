"""Recolour hero hoodie Safety Orange: per-vertex rest height attribute + darkness mask in the shader."""
import bpy, numpy as np
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data
HEM = globals().get("HEM", 0.88)
NECK = globals().get("NECK", 1.56)
for m in [o for o in D.objects if o.name.startswith("HeroMesh_")]:
    me = m.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    a = me.attributes.get("rest_z") or me.attributes.new("rest_z", 'FLOAT', 'POINT')
    a.data.foreach_set("value", co[2::3])
mt = D.materials["Material.002"]; mt.name = "Hero_Body"
t = mt.node_tree; N = t.nodes; L = t.links
bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
tex = next(n for n in N if n.type == 'TEX_IMAGE' and 'baseColor' in n.image.name)
for n in [n for n in N if n.name.startswith("HOOD_")]: N.remove(n)
def nd(tp, name, x, y):
    n = N.new(tp); n.name = "HOOD_" + name; n.location = (x, y); return n
att = nd('ShaderNodeAttribute', "restz", -900, -500); att.attribute_name = "rest_z"
lo = nd('ShaderNodeMapRange', "hem", -700, -500); lo.inputs[1].default_value = HEM - 0.015; lo.inputs[2].default_value = HEM + 0.015
hi = nd('ShaderNodeMapRange', "neck", -700, -750); hi.inputs[1].default_value = NECK + 0.01; hi.inputs[2].default_value = NECK - 0.01
L.new(att.outputs['Fac'], lo.inputs[0]); L.new(att.outputs['Fac'], hi.inputs[0])
rgbbw = nd('ShaderNodeRGBToBW', "lum", -700, -250); L.new(tex.outputs['Color'], rgbbw.inputs[0])
dk = nd('ShaderNodeMapRange', "dark", -500, -250); dk.inputs[1].default_value = 0.06; dk.inputs[2].default_value = 0.03
L.new(rgbbw.outputs[0], dk.inputs[0])
m1 = nd('ShaderNodeMath', "m1", -300, -400); m1.operation = 'MULTIPLY'; L.new(lo.outputs[0], m1.inputs[0]); L.new(hi.outputs[0], m1.inputs[1])
m2 = nd('ShaderNodeMath', "m2", -150, -400); m2.operation = 'MULTIPLY'; L.new(m1.outputs[0], m2.inputs[0]); L.new(dk.outputs[0], m2.inputs[1])
# orange with a touch of the texture's own variation
org = nd('ShaderNodeRGB', "orange", -500, 0); org.outputs[0].default_value = (*[c * 0.85 for c in PAL["orange"]], 1)
mix = nd('ShaderNodeMix', "mix", 0, -100); mix.data_type = 'RGBA'
L.new(m2.outputs[0], mix.inputs[0]); L.new(tex.outputs['Color'], mix.inputs[6]); L.new(org.outputs[0], mix.inputs[7])
L.new(mix.outputs[2], bsdf.inputs['Base Color'])
# fabric roughness where orange
rmix = nd('ShaderNodeMix', "rmix", 0, -300); rmix.data_type = 'FLOAT'
src_r = bsdf.inputs['Roughness'].links[0].from_socket if bsdf.inputs['Roughness'].links else None
L.new(m2.outputs[0], rmix.inputs[0])
if src_r: L.new(src_r, rmix.inputs[2])
else: rmix.inputs[2].default_value = bsdf.inputs['Roughness'].default_value
rmix.inputs[3].default_value = 0.85
L.new(rmix.outputs[0], bsdf.inputs['Roughness'])
print("hoodie recolour set: hem", HEM, "neck", NECK)
