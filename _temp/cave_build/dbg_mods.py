import bpy
from collections import Counter
c = Counter()
for o in bpy.data.objects:
    for m in o.modifiers:
        c[(m.type, o.name.split("_")[0] if not o.name.startswith("AST") else "AST")] += 1
        if m.type in ("DECIMATE", "BOOLEAN", "NODES", "SUBSURF", "REMESH") and not o.hide_render and not o.name.startswith("CUT_"):
            print("MOD", o.name, m.type, m.name, "users_coll", [x.name for x in o.users_collection][:2], "verts", len(o.data.vertices) if o.type == "MESH" else "-")
print("COUNT", dict(c))
pine = next(o for o in bpy.data.objects if o.name.startswith("PINE_"))
print("PINE coll", pine.instance_collection.name, [(so.name, so.type, len(so.data.polygons) if so.type=="MESH" else 0, [m.type for m in so.modifiers]) for so in pine.instance_collection.all_objects][:6])
print("PERSIST", bpy.context.scene.render.use_persistent_data)
