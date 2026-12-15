import bpy
from collections import Counter
print("OBJ", Counter(o.type for o in bpy.data.objects))
for o in bpy.data.objects:
    if o.type == 'ARMATURE': print("ARM", o.name, len(o.data.bones), [b.name for b in o.data.bones][:8])
for o in bpy.data.objects:
    if o.type == 'MESH': print("MESH", o.name, len(o.data.polygons), "mods", [m.type for m in o.modifiers], "parent", o.parent.name if o.parent else None, "hidden", o.hide_render)
print("collections", [c.name for c in bpy.data.collections])
print("missing images", sum(1 for i in bpy.data.images if i.source == 'FILE' and not i.has_data and i.filepath and not __import__('os').path.exists(bpy.path.abspath(i.filepath))))
