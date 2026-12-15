import bpy
for c in ("SET_Conifer", "SET_BigFir", "SET_Broadleaf"):
    col = bpy.data.collections.get(c)
    for ch in col.children:
        fs = sum(len(o.data.polygons) for o in ch.all_objects if o.type == "MESH")
        print("SRC", c, ch.name, fs, [ (o.name, len(o.data.polygons), [m.name for m in o.data.materials]) for o in ch.all_objects if o.type=="MESH"])
