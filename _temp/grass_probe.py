import bpy
for o in bpy.data.objects:
    print("G", o.name, o.type, tuple(round(x, 2) for x in o.dimensions), len(o.data.polygons) if o.type == 'MESH' else '', [m.type for m in o.modifiers], [c.name for c in o.users_collection])
print("G colls", [c.name for c in bpy.data.collections])
