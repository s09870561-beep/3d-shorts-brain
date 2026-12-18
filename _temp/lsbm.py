import bpy
F=r"D:\3d shorts\assets\human_base_meshes\human-base-meshes-bundle-v1.4.1\human_base_meshes_bundle.blend"
with bpy.data.libraries.load(F) as (a,b): b.objects=[n for n in a.objects if n in("Foot - Realistic","realistic_foot","GEO-body_male_realistic","realistic_body_male","realisitc_skeleton") or ("skeletion" in n and n.endswith(".L") and any(k in n for k in("foot","tibula","fibula","metatarsal","proximal.1","distal.1")))]
for o in b.objects:
    bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in b.objects:
    me=o.data if o.type=="MESH" else None
    if me:
        W=[o.matrix_world@v.co for v in me.vertices];mn=[round(min(w[i] for w in W),3) for i in range(3)];mxx=[round(max(w[i] for w in W),3) for i in range(3)]
        print("M",o.name,len(me.vertices),mn,mxx,"par",o.parent and o.parent.name,[(m.type,getattr(m,'levels',None),getattr(m,'total_levels',None)) for m in o.modifiers],[x.name for x in me.attributes][:8],[x.name for x in me.uv_layers])
    else: print("X",o.name,o.type,tuple(o.location),o.parent and o.parent.name)
