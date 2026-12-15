import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(2150)
for o in bpy.data.collections["P_House"].all_objects:
    bb=[o.matrix_world @ Vector(x) for x in o.bound_box]; mn=[min(p[i] for p in bb) for i in range(3)]; mx=[max(p[i] for p in bb) for i in range(3)]
    if not o.name.startswith(("Joist","Shingle")): print("V2|", o.name, [round(v,2) for v in mn], [round(v,2) for v in mx], o.active_material.name if o.active_material else None, [m.type for m in o.modifiers])
for n in ("Shingle_Detach_01","Shingle_Patch_01"):
    o = bpy.data.objects.get(n)
    if o: print("V2|", n, o.parent.name if o.parent else None, tuple(round(v,2) for v in o.matrix_world.translation), o.dimensions[:], o.active_material.name, len(o.data.vertices))
rf = bpy.data.objects["Roof_Front"]; print("V2| roof verts", len(rf.data.vertices), [m.name for m in rf.data.materials], [md.type for md in rf.modifiers], rf.rotation_euler[:], rf.location[:])
m = bpy.data.materials["Mat_Roof_Shingle"]; print("V2| roofmat", [(n.type, n.name) for n in m.node_tree.nodes])
for n in ("Mat_Lawn_PH","Mat_Lawn_Far","Mat_BG_Hills_Far","Mat_BG_Treeline_Near","Mat_FX_Mist_Card_Near","Mat_FX_Mist_Card_Far"):
    mt = bpy.data.materials[n]; print("V2|", n, [(x.type, x.name, getattr(x,'image',None) and x.image.name) for x in mt.node_tree.nodes])
    for l in mt.node_tree.links: print("V2|    ", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
sun = bpy.data.objects["LGT_Sun_Overcast"]; print("V2| sun", sun.data.angle, tuple(sun.data.color), sun.rotation_euler[:], sun.data.use_shadow)
print("V2| world nodes", [(n.type,n.name, getattr(n,'image',None) and n.image.name) for n in sc.world.node_tree.nodes])
e = sc.eevee; print("V2| eevee", {p.identifier: getattr(e, p.identifier) for p in e.bl_rna.properties if p.type in ('INT','FLOAT','BOOLEAN','ENUM') and not p.is_readonly})
print("V2| rt", {p.identifier: getattr(e.ray_tracing_options, p.identifier) for p in e.ray_tracing_options.bl_rna.properties if not p.is_readonly and p.identifier!='rna_type'})
print("V2| mb", sc.render.motion_blur_shutter, getattr(sc.render, 'motion_blur_position', None), e.motion_blur_steps if hasattr(e,'motion_blur_steps') else sc.render.motion_blur_steps if hasattr(sc.render,'motion_blur_steps') else None)
