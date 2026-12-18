import bpy
with bpy.data.libraries.load(r"D:\3d shorts\assets\blister\shoe_bk_raw.blend") as (a,b): print("O",a.objects,"C",a.collections,"I",a.images); b.objects=a.objects
for o in b.objects:
    if o: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
from mathutils import Vector
for o in b.objects:
    if o: 
        bb=[o.matrix_world@Vector(c) for c in o.bound_box];print("B",o.name,o.type,[round(min(v[i] for v in bb),3) for i in range(3)],[round(max(v[i] for v in bb),3) for i in range(3)],len(o.data.vertices) if o.type=="MESH" else "",[m.name for m in o.data.materials] if o.type=="MESH" else "")
for i in b.objects and bpy.data.images: print("IMG",i.name,tuple(i.size),i.packed_file is not None)
