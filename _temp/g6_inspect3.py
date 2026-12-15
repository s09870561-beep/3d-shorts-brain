import bpy
m=bpy.data.materials["Mat_Soil_Strata"]
for l in m.node_tree.links:
    if l.from_node.type in ("TEX_COORD","NEW_GEOMETRY"): print("I| link",l.from_node.name,l.from_socket.name,"->",l.to_node.name,l.to_socket.name)
tc=next(n for n in m.node_tree.nodes if n.type=="TEX_COORD"); print("I| tc obj", tc.object and tc.object.name)
o=bpy.data.objects["Radon_Pipe_Outlet_Cap"]; print("I| cap", tuple(round(v,3) for v in o.matrix_world.translation), tuple(round(v,3) for v in o.dimensions), o.parent and o.parent.name)
e=bpy.data.objects["Earth_Cutaway_Block"]; zs=sorted(set(round(v.co.z,2) for v in e.data.vertices)); print("I| earth z levels", zs[:6], len(e.data.vertices), tuple(e.location), tuple(e.scale))
sh=bpy.data.objects["Shingle_Detach_01"]; print("I| sh local z", sorted(set(round(v.co.z,4) for v in sh.data.vertices)), sorted(set(round(v.co.y,3) for v in sh.data.vertices)))
for n in ("Root_Overhang_05",): o=bpy.data.objects[n]; print("I|",n,o.data.name,o.data.users, tuple(o.dimensions))
