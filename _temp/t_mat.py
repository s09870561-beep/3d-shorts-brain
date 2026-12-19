import bpy
m = bpy.data.materials['MAT_WETICE']
for n in m.node_tree.nodes:
    if n.type in ('MIX', 'MATH', 'BSDF_PRINCIPLED'):
        ins = []
        for i, s in enumerate(n.inputs):
            if s.is_linked or n.type != 'BSDF_PRINCIPLED':
                if not s.enabled: continue
                v = s.links[0].from_node.name + ':' + s.links[0].from_socket.identifier if s.is_linked else (tuple(s.default_value) if hasattr(s.default_value, '__len__') else round(s.default_value, 3))
                ins.append('%d %s=%s' % (i, s.identifier, v))
        print(n.name, n.type, getattr(n, 'operation', getattr(n, 'data_type', '')), getattr(n, 'blend_type', ''), ins)
print('render method', m.surface_render_method, 'blend', getattr(m, 'blend_method', None))
