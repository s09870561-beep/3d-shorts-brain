import bpy
print("IMGS", [(i.name[:30], i.packed_file is not None, tuple(i.size), i.filepath[-50:]) for i in bpy.data.images])
