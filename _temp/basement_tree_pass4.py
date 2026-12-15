import bpy, bmesh, numpy as np
sc = bpy.context.scene
me = bpy.data.meshes["jacaranda_tree_LOD_reduced"]; mats = list(me.materials)
leaf_idx = next(i for i, m in enumerate(mats) if m and "leaves" in m.name)
def counts(m):
    a = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("material_index", a); return np.bincount(a, minlength=len(mats)).tolist()
def part(keep_leaf, name):
    m = bpy.data.meshes.new(name)
    for mm in mats: m.materials.append(mm)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index == leaf_idx) != keep_leaf], context="FACES")
    bm.to_mesh(m); bm.free(); return m
wood, leaves = part(False, "w4"), part(True, "l4")
o = bpy.data.objects.new("w4", wood); sc.collection.objects.link(o)
target = 70000 - len(leaves.polygons); r = target / len(wood.polygons); wd = None
for k in range(4):
    for md in list(o.modifiers): o.modifiers.remove(md)
    d = o.modifiers.new("Decimate", "DECIMATE"); d.decimate_type = "COLLAPSE"; d.ratio = r
    dg = bpy.context.evaluated_depsgraph_get()
    if wd: bpy.data.meshes.remove(wd)
    wd = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    print("PASS4 ratio", round(r, 3), len(wood.polygons), "->", len(wd.polygons), flush=True)
    if len(wd.polygons) <= target * 1.08: break
    r *= target / len(wd.polygons)
bm = bmesh.new(); bm.from_mesh(wd); bm.from_mesh(leaves)
bm.to_mesh(me); bm.free()   # me already has the 3 material slots
bpy.data.objects.remove(o, do_unlink=True)
for m in (wood, leaves, wd):
    if m.users == 0: bpy.data.meshes.remove(m)
print("PASS4 TREE FINAL faces", len(me.polygons), "per material", counts(me), "users", me.users, flush=True)
bpy.ops.wm.save_mainfile(); print("PASS4 SAVED", flush=True)
