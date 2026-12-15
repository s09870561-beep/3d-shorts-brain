import bpy
p="D:/3d shorts/assets/human_base_meshes/human_base_meshes_bundle.blend"
with bpy.data.libraries.load(p) as (a,b): print([o for o in a.objects]); print(a.texts); b.objects=[o for o in a.objects if "hand" in o.lower()]
for o in b.objects: print(o.name,o.type,[round(x,3) for x in o.dimensions],len(o.data.vertices) if o.type=="MESH" else "",[(m.type,getattr(m,"total_levels",None)) for m in o.modifiers],[s.name for s in o.material_slots], o.parent)
