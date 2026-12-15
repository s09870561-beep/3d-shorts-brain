import bpy, bmesh, numpy as np
me = bpy.data.meshes["jacaranda_tree_LOD_reduced"]; mats = list(me.materials)
leaf_idx = next(i for i, m in enumerate(mats) if m and "leaves" in m.name)
nF, nV, nL = len(me.polygons), len(me.vertices), len(me.loops)
ls = np.empty(nF, np.int32); me.polygons.foreach_get("loop_start", ls)
lt = np.empty(nF, np.int32); me.polygons.foreach_get("loop_total", lt)
mi = np.empty(nF, np.int32); me.polygons.foreach_get("material_index", mi)
lv = np.empty(nL, np.int32); me.loops.foreach_get("vertex_index", lv)
fol = np.repeat(np.arange(nF), lt); pos = np.arange(nL); fst = np.repeat(ls, lt); ftot = np.repeat(lt, lt)
nxt = lv[fst + (pos - fst + 1) % ftot]
lab = np.arange(nV, dtype=np.int64)
for it in range(400):
    old = lab.copy(); m_ = np.minimum(lab[lv], lab[nxt])
    np.minimum.at(lab, lv, m_); np.minimum.at(lab, nxt, m_); lab = lab[lab]
    if np.array_equal(old, lab): break
flab = lab[lv[ls]]
wood = mi != leaf_idx
isl, inv, cnt = np.unique(flab[wood], return_inverse=True, return_counts=True)
big = cnt >= 600
wood_total = wood.sum(); big_faces = cnt[big].sum(); small_faces = cnt[~big].sum()
target_wood = 42000
p_keep = max(0.0, min(1.0, (target_wood - big_faces) / max(1, small_faces)))
rng = np.random.default_rng(11)
keep_isl = big | (rng.random(len(isl)) < p_keep)
drop = np.zeros(nF, bool); wf = np.nonzero(wood)[0]; drop[wf[~keep_isl[inv]]] = True
print("PASS3 iters", it, "wood islands", len(isl), "big", int(big.sum()), "big faces", int(big_faces), "small faces", int(small_faces), "p_keep", round(p_keep, 3), flush=True)
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(drop)[0]], context="FACES")
bm.to_mesh(me); bm.free(); me.update()
a = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", a)
print("PASS3 TREE FINAL faces", len(me.polygons), "per material", np.bincount(a, minlength=len(mats)).tolist(), "uv", [u.name for u in me.uv_layers], flush=True)
bpy.ops.wm.save_mainfile(); print("PASS3 SAVED", flush=True)
