import bpy,numpy as np
D=bpy.data
for o in list(D.objects): D.objects.remove(o)
with D.libraries.load("D:/3d shorts/assets/stitches/sneaker_lib.blend") as (a,b): b.objects=a.objects
for o in D.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in D.objects:
    if o.type=="MESH":
        c=np.array([o.matrix_world@v.co for v in o.data.vertices]); print(o.name,len(c),c.min(0).round(3),c.max(0).round(3),o.data.materials[0].name,[(n.type,n.image.name) for n in o.data.materials[0].node_tree.nodes if n.type=="TEX_IMAGE"])
with D.libraries.load("D:/3d shorts/assets/human_base_meshes/human_base_meshes_bundle.blend") as (a,b): print([x for x in a.objects if 'body' in x or 'foot' in x]); b.objects=["GEO-body_male_realistic"]
o=b.objects[0]; bpy.context.scene.collection.objects.link(o); print([ (m.type,m.levels,m.render_levels,m.total_levels) for m in o.modifiers if m.type=="MULTIRES"], len(o.data.vertices),[u.name for u in o.data.uv_layers])
c=np.array([o.matrix_world@v.co for v in o.data.vertices]); print(c.min(0),c.max(0))
L=c[c[:,0]>0.02]
for z in np.arange(.02,1.0,.06):
    s=L[(abs(L[:,2]-z)<.02)&(L[:,0]<.3)]; print(round(z,2),s.min(0).round(3)[:2],s.max(0).round(3)[:2])
