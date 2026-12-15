# Meteor reel - compositor: fog glow, micro dispersion, cool-shadow/warm-mid balance, soft vignette.
import bpy
sc = bpy.context.scene
ng = bpy.data.node_groups.get('COMP_Meteor')
if ng: bpy.data.node_groups.remove(ng)
ng = bpy.data.node_groups.new('COMP_Meteor', 'CompositorNodeTree')
ng.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N, L = ng.nodes, ng.links
rl = N.new('CompositorNodeRLayers'); rl.location = (-1000, 0); rl.scene = sc
gl = N.new('CompositorNodeGlare'); gl.location = (-700, 0); gl.name = 'GLARE'
gl.inputs['Type'].default_value = 'Fog Glow'
gl.inputs['Threshold'].default_value = 1.6
gl.inputs['Strength'].default_value = 0.5
gl.inputs['Size'].default_value = 1.0
gl.inputs['Quality'].default_value = 'High'
L.new(rl.outputs['Image'], gl.inputs['Image'])
ld = N.new('CompositorNodeLensdist'); ld.location = (-450, 0)
ld.inputs['Dispersion'].default_value = 0.004
L.new(gl.outputs['Image'], ld.inputs['Image'])
cb = N.new('CompositorNodeColorBalance'); cb.location = (-200, 0)
cb.inputs['Type'].default_value = 'Lift/Gamma/Gain'
lifts = [s for s in cb.inputs if s.name == 'Lift' and s.type == 'RGBA']
gams = [s for s in cb.inputs if s.name == 'Gamma' and s.type == 'RGBA']
lifts[0].default_value = (0.985, 1.0, 1.035, 1)
gams[0].default_value = (1.025, 1.0, 0.975, 1)
L.new(ld.outputs['Image'], cb.inputs['Image'])
em = N.new('CompositorNodeEllipseMask'); em.location = (-450, -350)
em.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); bl.location = (-200, -350)
bl.inputs['Size'].default_value = (380, 380)
L.new(em.outputs['Mask'], bl.inputs['Image'])
mx = N.new('ShaderNodeMix'); mx.location = (100, 0); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
mx.inputs['Factor'].default_value = 0.13
L.new(cb.outputs['Image'], mx.inputs['A'])
# multiply by mask (white centre, dark edge)
L.new(bl.outputs['Image'], mx.inputs['B'])
go = N.new('NodeGroupOutput'); go.location = (350, 0)
L.new(mx.outputs['Result'], go.inputs['Image'])
sc.compositing_node_group = ng
sc.render.use_compositing = True
print('comp ok')
