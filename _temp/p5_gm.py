import bpy
m = bpy.data.materials["grass_medium_01"]
for l in m.node_tree.links: print("GM|", l.from_node.type, l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
p = next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
print("GM| bsdf", [(i.name, round(i.default_value,3)) for i in p.inputs if i.name in ("Roughness","Specular IOR Level","Transmission Weight","Subsurface Weight","Diffuse Roughness")])
for n in m.node_tree.nodes:
    if n.type=="TEX_IMAGE": print("GM| img", n.name, n.image.name)
print("GM| users", m.users, m.surface_render_method)
lm = bpy.data.materials["Mat_Lawn_PH"]; print("GM| lawn nodes", [(n.type, n.name) for n in lm.node_tree.nodes])
