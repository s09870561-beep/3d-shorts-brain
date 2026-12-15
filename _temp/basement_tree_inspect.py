import bpy, numpy as np
for path in (r"D:\3d shorts\basement\basement.blend",):
    me = bpy.data.meshes["jacaranda_tree_LOD_reduced"]
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    print("INSPECT mats", [m.name if m else None for m in me.materials], "counts", np.bincount(mi, minlength=len(me.materials)).tolist(), flush=True)
