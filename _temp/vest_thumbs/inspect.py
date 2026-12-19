import bpy,sys
from mathutils import Vector
for o in bpy.data.objects:
    bb=[o.matrix_world@Vector(c) for c in o.bound_box] if o.type=='MESH' else []
    dims=tuple(round(max(v[i] for v in bb)-min(v[i] for v in bb),3) for i in range(3)) if bb else ()
    print("OBJ",o.name,o.type,o.parent.name if o.parent else '-',dims,len(o.data.polygons) if o.type=='MESH' else '', [m.name for m in o.data.materials][:4] if o.type=='MESH' else '', len(o.data.bones) if o.type=='ARMATURE' else '')
print("COLS",[c.name for c in bpy.data.collections])
