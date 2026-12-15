exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read())
for o in list(D.objects): D.objects.remove(o)
for c in list(D.collections): D.collections.remove(c)
setup_scene(); [coll(c) for c in COLLS]
for c in list(D.collections):
    if c.name not in COLLS: D.collections.remove(c)
src = append(ROOT + "assets/human_base_meshes/human_base_meshes_bundle.blend", ["GEO-body_male_realistic"])[0]; link(src, "01_Leg")
def baked(level):
    mr = next(m for m in src.modifiers if m.type == "MULTIRES"); mr.levels = mr.render_levels = level; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); return D.meshes.new_from_object(src.evaluated_get(dg), depsgraph=dg)
def legs_only(me, top=1.0, side=0):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, top), plane_no=(0, 0, 1), clear_outer=True)
    bm.verts.ensure_lookup_table(); s0 = min(bm.verts, key=lambda v: (v.co - V((.2 * (side or 1), 0, .05))).length); seen = {s0}; st = [s0]
    while st:
        v = st.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in seen: seen.add(w); st.append(w)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in seen], context="VERTS")
    if side: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(-side, 0, 0), clear_outer=True)
    out = D.meshes.new("x"); bm.to_mesh(out); bm.free(); out.materials.clear(); out.polygons.foreach_set("use_smooth", np.ones(len(out.polygons), bool)); return out
hi = baked(3); lo = baked(1)
# ---- rig
ad = D.armatures.new("LEG_RIG"); rig = D.objects.new("LEG_RIG", ad); link(rig, "01_Leg"); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
def bone(n, h, t, p=None, z=(0, -1, 0)):
    b = eb.new(n); b.head = h; b.tail = t; b.align_roll(V(z)); b.parent = eb[p] if p else None
bone("pelvis", (0, 0, .875), (0, 0, 1.0))
for s in (1, -1): k = SD[s]; bone("thigh." + k, HIP[s], KNEE[s], "pelvis"); bone("shin." + k, KNEE[s], ANK[s], "thigh." + k); bone("foot." + k, ANK[s], BALL[s], "shin." + k, (0, 0, 1)); bone("toe." + k, BALL[s], TOE[s], "foot." + k, (0, 0, 1))
bpy.ops.object.mode_set(mode="OBJECT")
for b in rig.pose.bones: b.rotation_mode = "QUATERNION"
NAMES = ["pelvis"] + [a + "." + k for k in "LR" for a in ("thigh", "shin", "foot", "toe")]
sm_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def weights(ob):
    co = co_of(ob.data); n = len(co); W = np.zeros((n, 9)); wl = sm_(co[:, 0], -.012, .012)
    for s in (1, -1):
        h, k, a, b = (np.array(q[s]) for q in (HIP, KNEE, ANK, BALL)); o = 1 if s == 1 else 5; own = wl if s == 1 else 1 - wl
        t1 = 1 - sm_(co[:, 2] - .25 * (np.abs(co[:, 0]) - .095), .80, .93); d = (a - k) / np.linalg.norm(a - k); t2 = sm_((co - k) @ d, -.050, .055); t3 = sm_(.096 - co[:, 2] - .45 * (co[:, 1] - .058), -.022, .022); t4 = sm_(-(co[:, 1] - b[1]), -.018, .018) * t3
        W[:, o] = t1 * (1 - t2) * own; W[:, o + 1] = t1 * t2 * (1 - t3) * own; W[:, o + 2] = t1 * t2 * t3 * (1 - t4) * own; W[:, o + 3] = t1 * t2 * t3 * t4 * own
    W[:, 0] = 1 - W[:, 1:].sum(1); ob.vertex_groups.clear()
    for j, nm in enumerate(NAMES):
        vg = ob.vertex_groups.new(name=nm); w = np.round(W[:, j], 3); lay = {}
        for i in np.nonzero(w > .0015)[0]: lay.setdefault(float(w[i]), []).append(int(i))
        for v, ids in lay.items(): vg.add(ids, v, "REPLACE")
    ob.parent = rig; md = ob.modifiers.new("Armature", "ARMATURE"); md.object = rig; md.use_deform_preserve_volume = True
for nm, me, sd in (("LEG", hi, 1), ("LEG_FAR", hi, -1), ("BODY_LO", lo, 0)):
    m = legs_only(me, 1.0 if sd == 0 else .72, sd); m.name = nm; o = D.objects.new(nm, m); link(o, "01_Leg"); attrf(m, "rest_co", co_of(m), "FLOAT_VECTOR"); weights(o); print(nm, len(m.vertices))
D.objects["BODY_LO"].hide_render = True; D.objects.remove(src, do_unlink=True); pose()
light("SUN", "SUN", (2, -2, 2), 3., (1, 1, 1), 1., aim_at=(0, 0, 0)); D.orphans_purge(do_recursive=True)
w = D.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.4, .7, 1, 1); sc.world = w
bpy.ops.wm.save_as_mainfile(filepath=LEG_BLEND)
