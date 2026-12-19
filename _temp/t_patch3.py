import bpy
sc = bpy.context.scene
O = bpy.data.objects
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
sc.render.resolution_percentage = 25
sc.render.use_motion_blur = False
sc.eevee.taa_render_samples = 4
sc.frame_set(352)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_post.clear()
p = O['ICE_PATCH']
m = bpy.data.materials['MAT_WETICE']
nt = m.node_tree
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
em = nt.nodes.new('ShaderNodeEmission')
nt.links.new(em.outputs[0], out.inputs['Surface'])
def node(name): return nt.nodes[name]
for i in range(len(nt.nodes)):
    pass
tests = [('mask', 'Math.005', 0), ('dist', 'Math.002', 0), ('red', 'Separate Color', 0), ('len', 'Vector Math', 1)]
p.color = (0.48, 0.0, 0.0, 1)
for tag, nn, oi in tests:
    n = nt.nodes[nn]
    print(tag, nn, [s.identifier for s in n.outputs], 'using', n.outputs[oi].identifier)
    nt.links.new(n.outputs[oi], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0
    sc.render.filepath = 'D:/3d shorts/snowsniper/_check/t3_%s.png' % tag
    bpy.ops.render.render(write_still=True)
print('T3 DONE')
