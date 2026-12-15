import bpy
from mathutils import Vector as V
sc=bpy.context.scene; b=next(o for o in bpy.data.objects if o.name.upper().startswith("BULLET") and "GHOST" not in o.name and o.animation_data); print("BU",b.name,b.dimensions[:])
from bpy_extras.object_utils import world_to_camera_view as w
for f in (577,588,594,602,612,634): 
    sc.frame_set(f); print("Q",f,[round(x,2) for x in b.location],round(b.scale.x,2),b.hide_render,[round(x,3) for x in w(sc,sc.camera,b.matrix_world.translation)],[round(x,2) for x in sc.camera.matrix_world.translation])
    r=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),sc.camera.matrix_world.translation,(b.matrix_world.translation-sc.camera.matrix_world.translation).normalized()); print("Q hit",r[4].name if r[0] else None,[round(x,2) for x in r[1]])
for n in sc.world.node_tree.nodes:
    print("W",n.name,n.type,[(i.name,i.links[0].from_node.name if i.links else (tuple(round(x,3) for x in i.default_value) if hasattr(i.default_value,"__len__") else i.default_value)) for i in n.inputs if i.links or hasattr(i,"default_value")][:6])
print("T",bpy.data.objects["TERRAIN"].dimensions[:], bpy.data.objects["TERRAIN"].location[:], [o.name for o in bpy.data.objects if max(o.dimensions)>1500])
