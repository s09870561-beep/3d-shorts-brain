import bpy, bmesh, numpy as np
me = bpy.data.meshes["jacaranda_tree_LOD_reduced"]; mats = list(me.materials)
leaf_idx = next(i for i, m in enumerate(mats) if m and "leaves" in m.name)
nF, nV, nL = len(me.polygons), len(me.vertices), len(me.loops)
ls = np.empty(nF, np.int32); me.polygons.foreach_get("loop_start", ls)
lt = np.empty(nF, np.int32); me.polygons.foreach_get("loop_total", lt)
mi = np.empty(nF, np.int32); me.polygons.foreach_get("material_index", mi)
lv = np.empty(nL, np.int32); me.loops.foreach_get("vertex_index", lv)
pos = np.arange(nL); fst = np.repeat(ls, lt); ftot = np.repeat(lt, lt); nxt = lv[fst + (pos - fst + 1) % ftot]
lab = np.arange(nV, dtype=np.int64)
for it in range(200):
    old = lab.copy(); m_ = np.minimum(lab[lv], lab[nxt]); np.minimum.at(lab, lv, m_); np.minimum.at(lab, nxt, m_); lab = lab[lab]
    if np.array_equal(old, lab): break
flab = lab[lv[ls]]; leaf = np.nonzero(mi == leaf_idx)[0]
isl, inv = np.unique(flab[leaf], return_inverse=True)
excess = nF - 79000; p_drop = min(0.5, max(0.0, excess / len(leaf)))
drop_isl = np.random.default_rng(3).random(len(isl)) < p_drop
drop = leaf[drop_isl[inv]]
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context="FACES"); bm.to_mesh(me); bm.free()
a = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", a)
print("PASS5 leaf islands", len(isl), "dropped", int(drop_isl.sum()), "TREE FINAL faces", len(me.polygons), "per material", np.bincount(a, minlength=len(mats)).tolist(), flush=True)
bpy.ops.wm.save_mainfile(); print("PASS5 SAVED", flush=True)
