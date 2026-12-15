# Meteor reel - camera-only procedural winter sky. The HDRI keeps lighting the scene, but camera rays see
# a clean sky (hazy horizon -> pale blue zenith, soft stratus) so its trees/tower don't float behind the city.
import bpy
nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links
for n in [n for n in N if n.name.startswith('CS_')]: N.remove(n)
bg = N['Background']; clamp = N['CLAMP_SUN']
def node(t, name, **kw):
    n = N.new(t); n.name = 'CS_' + name
    for k, v in kw.items(): setattr(n, k, v)
    return n
tc = N['Texture Coordinate']
sep = node('ShaderNodeSeparateXYZ', 'sep'); L.new(tc.outputs['Generated'], sep.inputs[0])
# elevation term from the view vector z (Generated on the world = direction)
mr = node('ShaderNodeMapRange', 'elev'); mr.inputs['From Min'].default_value = -0.02; mr.inputs['From Max'].default_value = 0.55
L.new(sep.outputs['Z'], mr.inputs['Value'])
pw = node('ShaderNodeMath', 'curve', operation='POWER'); pw.inputs[1].default_value = 0.55
L.new(mr.outputs[0], pw.inputs[0])
ramp = node('ShaderNodeValToRGB', 'grad'); e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.78, 0.78, 0.78, 1)          # bright hazy horizon
e[1].position = 1.0; e[1].color = (0.30, 0.42, 0.62, 1)          # winter zenith
e2 = e.new(0.35); e2.color = (0.58, 0.64, 0.74, 1)
L.new(pw.outputs[0], ramp.inputs['Fac'])
# soft stratus: stretched noise, stronger near the horizon
nz = node('ShaderNodeTexNoise', 'cloud'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 7
nz.inputs['Roughness'].default_value = 0.62
mp = node('ShaderNodeMapping', 'cmap'); mp.inputs['Scale'].default_value = (1.0, 1.0, 4.0)
L.new(tc.outputs['Generated'], mp.inputs['Vector']); L.new(mp.outputs[0], nz.inputs['Vector'])
cl = node('ShaderNodeMapRange', 'cl'); cl.inputs['From Min'].default_value = 0.48; cl.inputs['From Max'].default_value = 0.72
cl.inputs['To Max'].default_value = 0.55
L.new(nz.outputs['Fac'], cl.inputs['Value'])
mx = node('ShaderNodeMix', 'cmix', data_type='RGBA'); mx.inputs['B'].default_value = (0.82, 0.82, 0.83, 1)
L.new(cl.outputs[0], mx.inputs['Factor']); L.new(ramp.outputs['Color'], mx.inputs['A'])
# brightness to sit with the HDRI sky level
br = node('ShaderNodeVectorMath', 'bright', operation='SCALE'); br.inputs['Scale'].default_value = 1.9
L.new(mx.outputs['Result'], br.inputs[0])
lp = node('ShaderNodeLightPath', 'lp')
sw = node('ShaderNodeMix', 'switch', data_type='RGBA')
L.new(lp.outputs['Is Camera Ray'], sw.inputs['Factor'])
L.new(clamp.outputs[0], sw.inputs['A']); L.new(br.outputs[0], sw.inputs['B'])
L.new(sw.outputs['Result'], bg.inputs['Color'])
print('camera sky ok')
