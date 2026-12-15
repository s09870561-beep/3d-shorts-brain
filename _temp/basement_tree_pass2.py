import bpy, bmesh, numpy as np
sc = bpy.context.scene
me = bpy.data.meshes["jacaranda_tree_LOD_reduced"]; mats = list(me.materials)
leaf_idx = next(i for i, m in enumerate(mats) if m and "leaves" in m.name)
def split(mask_fn, name):
    bm = bmesh.new(); bm.from_mesh(me)
    kill = [f for f in bm.faces if not mask_fn(f.material_index)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    for mm in mats: m.materials.append(mm) if len(m.materials) < len(mats) else None
    return m
wood = split(lambda i: i != leaf_idx, "wood2"); leaves = split(lambda i: i == leaf_idx, "leaves2")
o = bpy.data.objects.new("wood2", wood); sc.collection.objects.link(o)
target = 70000 - len(leaves.polygons)
best = None
for r in (target / len(wood.polygons), target / len(wood.polygons) * 0.85, target / len(wood.polygons) * 0.7):
    for md in list(o.modifiers): o.modifiers.remove(md)
    d = o.modifiers.new("Decimate", "DECIMATE"); d.decimate_type = "COLLAPSE"; d.ratio = r
    dg = bpy.context.evaluated_depsgraph_get()
    wd = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    print("PASS2 ratio", round(r, 3), "wood", len(wood.polygons), "->", len(wd.polygons), flush=True)
    if best: bpy.data.meshes.remove(best)
    best = wd
    if len(wd.polygons) + len(leaves.polygons) <= 80000: break
bm = bmesh.new(); bm.from_mesh(best); bm.from_mesh(leaves)
bm.to_mesh(me); bm.free()
me.materials.clear()
for mm in mats: me.materials.append(mm)
bpy.data.objects.remove(o, do_unlink=True)
for m in (wood, leaves, best):
    if m.users == 0: bpy.data.meshes.remove(m)
print("PASS2 TREE FINAL faces", len(me.polygons), "users", me.users, "uv", [u.name for u in me.uv_layers], flush=True)
bpy.ops.wm.save_mainfile()
print("PASS2 SAVED", flush=True)
