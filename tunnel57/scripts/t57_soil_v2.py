"""Inspiration-style soil: saturated terracotta, tall vertical grooves, darker red-brown strata, crumbly relief."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy

src = bpy.data.materials["excavated_soil_wall"]
imgs = {}
for n in src.node_tree.nodes:
    if n.type == 'TEX_IMAGE':
        k = n.image.name.lower()
        imgs['nor' if 'nor' in k else 'rough' if 'rough' in k else 'disp' if 'disp' in k else 'diff'] = n.image

m = bpy.data.materials.get("SoilTerracotta") or bpy.data.materials.new("SoilTerracotta")
m.use_nodes = True
t = m.node_tree; t.nodes.clear(); L = t.links
def N(tp, **kw):
    n = t.nodes.new(tp)
    for k, v in kw.items(): setattr(n, k, v)
    return n
out = N('ShaderNodeOutputMaterial'); bs = N('ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
bs.inputs['Roughness'].default_value = 0.92
tc = N('ShaderNodeTexCoord')
# texture detail (photo), stretched vertically so grooves run tall like the reference
mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 3.2, 1 / 3.2, 1 / 5.5); L.new(tc.outputs['Object'], mp.inputs['Vector'])
def img(key, non=False):
    n = N('ShaderNodeTexImage', image=imgs[key], projection='BOX'); n.projection_blend = 0.25
    if non: imgs[key].colorspace_settings.name = 'Non-Color'
    L.new(mp.outputs[0], n.inputs['Vector']); return n
d, r, nm, hd = img('diff'), img('rough', 1), img('nor', 1), img('disp', 1)
# macro vertical cracks (voronoi edge, squashed in Z)
mv = N('ShaderNodeMapping'); mv.inputs['Scale'].default_value = (0.55, 0.55, 0.11); L.new(tc.outputs['Object'], mv.inputs['Vector'])
wn = N('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 2.0; wn.inputs['Detail'].default_value = 4; L.new(mv.outputs[0], wn.inputs['Vector'])
wv = N('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); wv.inputs[1].default_value = (0.18, 0.18, 0.05)
L.new(wn.outputs['Color'], wv.inputs[0]); L.new(mv.outputs[0], wv.inputs[2])
vo = N('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = 1.6; L.new(wv.outputs[0], vo.inputs['Vector'])
crack = N('ShaderNodeMapRange'); crack.inputs[1].default_value = 0.0; crack.inputs[2].default_value = 0.09; L.new(vo.outputs['Distance'], crack.inputs[0])
# strata by depth (Object Z): orange top -> deep red-brown band -> dark base, wavy boundaries
sep = N('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
wav = N('ShaderNodeTexNoise'); wav.inputs['Scale'].default_value = 0.12; wav.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], wav.inputs['Vector'])
wz = N('ShaderNodeMath', operation='MULTIPLY_ADD'); wz.inputs[1].default_value = 1.6
L.new(wav.outputs['Fac'], wz.inputs[0]); L.new(sep.outputs['Z'], wz.inputs[2])
dep = N('ShaderNodeMapRange'); dep.inputs[1].default_value = 0.6; dep.inputs[2].default_value = -26.0; L.new(wz.outputs[0], dep.inputs[0])
ramp = N('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.70, 0.30, 0.12, 1)        # bright terracotta (top)
e[1].position = 1.0; e[1].color = (0.20, 0.075, 0.035, 1)      # deep base
for pos, col in ((0.16, (0.66, 0.27, 0.10)), (0.22, (0.50, 0.19, 0.075)), (0.30, (0.43, 0.16, 0.065)),
                 (0.48, (0.40, 0.15, 0.06)), (0.55, (0.30, 0.11, 0.045))):
    el = ramp.color_ramp.elements.new(pos); el.color = (*col, 1)
L.new(dep.outputs[0], ramp.inputs[0])
# photo luminance modulates the palette (keeps real detail, forces the warm hue)
bw = N('ShaderNodeRGBToBW'); L.new(d.outputs['Color'], bw.inputs[0])
lum = N('ShaderNodeMapRange'); lum.inputs[1].default_value = 0.08; lum.inputs[2].default_value = 0.55; lum.inputs[3].default_value = 0.55; lum.inputs[4].default_value = 1.35
L.new(bw.outputs[0], lum.inputs[0])
mul = N('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mul.inputs[0].default_value = 1
L.new(ramp.outputs[0], mul.inputs[6]); cl = N('ShaderNodeCombineColor'); L.new(lum.outputs[0], cl.inputs[0]); L.new(lum.outputs[0], cl.inputs[1]); L.new(lum.outputs[0], cl.inputs[2])
L.new(cl.outputs[0], mul.inputs[7])
dark = N('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); dark.inputs[7].default_value = (0.28, 0.16, 0.12, 1)
inv = N('ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1; L.new(crack.outputs[0], inv.inputs[1])
L.new(inv.outputs[0], dark.inputs[0]); L.new(mul.outputs[2], dark.inputs[6])
# up-facing (floors): smoother, lighter dirt
geo = N('ShaderNodeNewGeometry'); sn = N('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sn.inputs[0])
up = N('ShaderNodeMapRange'); up.inputs[1].default_value = 0.6; up.inputs[2].default_value = 0.9; L.new(sn.outputs['Z'], up.inputs[0])
flo = N('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); flo.inputs[7].default_value = (1.25, 1.12, 1.0, 1)
L.new(up.outputs[0], flo.inputs[0]); L.new(dark.outputs[2], flo.inputs[6])
L.new(flo.outputs[2], bs.inputs['Base Color'])
L.new(r.outputs['Color'], bs.inputs['Roughness'])
# relief: photo normal + macro crack bump + height
nmap = N('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 2.2; L.new(nm.outputs['Color'], nmap.inputs['Color'])
h = N('ShaderNodeMath', operation='MULTIPLY_ADD'); h.inputs[1].default_value = 0.6
L.new(crack.outputs[0], h.inputs[0]); L.new(hd.outputs['Color'], h.inputs[2])
bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.25
L.new(h.outputs[0], bp.inputs['Height']); L.new(nmap.outputs[0], bp.inputs['Normal']); L.new(bp.outputs[0], bs.inputs['Normal'])
g = bpy.data.objects["Ground"]; g.data.materials.clear(); g.data.materials.append(m)
# loose dirt (clods + spoil pile) uses the same palette
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(("Clod", "CaveChunk", "SpoilPile")):
        o.data.materials.clear(); o.data.materials.append(m)
bpy.ops.wm.save_mainfile()
print("soil v2 ok")
