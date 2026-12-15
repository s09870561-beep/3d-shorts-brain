exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read())
from mathutils.bvhtree import BVHTree
HEM = .431; HT = .09; SHOE_FLIP = 1
for n in ("SHORTS", "SHORTS_SIM", "SOCK", "SOCK_FAR", "SHOE", "SHOE_FAR"):
    if D.objects.get(n): D.objects.remove(D.objects[n], do_unlink=True)
rig = D.objects["LEG_RIG"]; body = D.objects["BODY_LO"]
# ---- garment pattern from the thigh and pelvis surface, smoothed, with ease
bm = bmesh.new(); bm.from_mesh(body.data); G = lambda: bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=G(), plane_co=(0, .02, HEM), plane_no=(0, -HT, 1), clear_inner=True)
fv = [v for v in bm.verts if v.co.x < 0 and v.co.z < .62]; fs_ = set(fv); fe = [e for e in bm.edges if all(v in fs_ for v in e.verts)]; ff = [f for f in bm.faces if all(v in fs_ for v in f.verts)]
bmesh.ops.bisect_plane(bm, geom=fv + fe + ff, plane_co=(0, .02, HEM + .015), plane_no=(0, -HT, 1), clear_inner=True)      # the far hem sits higher, where Zack's does
bmesh.ops.bisect_plane(bm, geom=G(), plane_co=(0, 0, .975), plane_no=(0, 0, 1), clear_outer=True); bm.normal_update()
for l in list(bm.verts.layers.deform): bm.verts.layers.deform.remove(l)
def lap(it, f=.5, lock=True):
    for _ in range(it):
        new = []
        for v in bm.verts:
            if v.is_boundary:
                nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]; a = sum(nb, V()) / len(nb); t = v.co.lerp(a, f * .6); t.z = v.co.z + (HT * (t.y - v.co.y) if v.co.z < .6 else 0.); new.append(t)
            else: new.append(v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), V()) / len(v.link_edges), f))
        for v, c in zip(bm.verts, new): v.co = c
lap(14); bm.normal_update(); bc = D.meshes["BODY_LO"]; bv = BVHTree.FromPolygons([v.co.copy() for v in bc.vertices], [tuple(p.vertices) for p in bc.polygons])
for v in bm.verts:
    t = np.clip((.90 - v.co.z) / (.90 - HEM), 0, 1); n = v.normal.copy(); n.z *= .2; n.normalize(); back = max(n.y, 0); front = max(-n.y, 0)
    v.co += n * (.007 + .0135 * t + .001 * t * back - .0110 * t * front)
for _ in range(3):
    for v in bm.verts:
        q, n, i, d = bv.find_nearest(v.co); s = (v.co - q).dot(n)
        if s < .0055: v.co += n * (.0065 - s)
        sg = 1 if v.co.x >= 0 else -1
        if v.co.z < .74 and abs(v.co.x) < .006: v.co.x = .006 * sg
    lap(1, .25)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True); lap(3, .4); bm.normal_update()
me = D.meshes.new("SHORTS_SIM"); bm.to_mesh(me); bm.free(); me.materials.clear(); ob = D.objects.new("SHORTS_SIM", me); link(ob, "03_Cloth"); ob.parent = rig; co = co_of(me)
# fabric coordinates: hv = metres above the hem, hu = metres round the leg measured from the outer side seam
sg = np.where(co[:, 0] >= 0, 1., -1.); t = np.clip((co[:, 2] - .455) / (.875 - .455), 0, 1); cx = .138 + (.095 - .138) * t; cy = .024 + (-.02 - .024) * t; th = np.arctan2(co[:, 1] - cy, co[:, 0] - sg * cx)      # 0 = the side the camera sees, so the wrap stays hidden on both legs
attrf(me, "hv", co[:, 2] - HEM - HT * (co[:, 1] - .02) - np.where(sg < 0, .015, 0.)); attrf(me, "hu", th * .088); attrf(me, "sd", sg); attrf(me, "cloth_co", co, "FLOAT_VECTOR")
vg = ob.vertex_groups.new(name="pin"); z = co[:, 2]
for i in np.nonzero(z > .90)[0]: vg.add([int(i)], float(np.clip((z[i] - .90) / .04, 0, 1)), "REPLACE")
cl = ob.modifiers.new("Cloth", "CLOTH"); s = cl.settings; s.quality = 12; s.mass = .12; s.tension_stiffness = 20; s.compression_stiffness = 12; s.shear_stiffness = 6; s.bending_stiffness = .3; s.tension_damping = s.compression_damping = 8; s.shear_damping = 5; s.bending_damping = .3; s.air_damping = 1.5; s.vertex_group_mass = "pin"
cl.collision_settings.collision_quality = 4; cl.collision_settings.distance_min = .003; cl.collision_settings.use_self_collision = False; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = 90
if not any(m.type == "COLLISION" for m in body.modifiers): body.modifiers.new("Collision", "COLLISION")
body.collision.thickness_outer = .003; body.collision.cloth_friction = 12.
# ---- walk into the pose while the cloth falls
for f, k in ((1, 0.), (8, 0.), (42, 1.)):
    pose(k=k)
    for b in rig.pose.bones: b.keyframe_insert("rotation_quaternion", frame=f), b.keyframe_insert("location", frame=f)
t0 = time.time()
for f in range(1, 91): sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); out = D.meshes.new_from_object(ev, depsgraph=dg); print("sim", round(time.time() - t0, 1), len(out.vertices)); sc.frame_set(1); rig.animation_data_clear(); pose(); sc.frame_set(1)

bm = bmesh.new(); bm.from_mesh(out)
for _ in range(4):
    new = [(v, sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), V()) / 2) for v in bm.verts if v.is_boundary and v.co.z < .6]
    for v, c in new: v.co = v.co.lerp(c, .5)
bm.to_mesh(out); bm.free(); out.name = "SHORTS"
# soft drag folds running from the crotch and the back of the thigh toward the knee (the sim alone stays too clean at this mesh size)
from mathutils import noise as mn
gv = lambda k: (lambda a: (out.attributes[k].data.foreach_get("value", a), a)[1])(np.empty(len(out.vertices), np.float32))
hv_, hu_, sd_ = gv("hv"), gv("hu"), gv("sd"); nr = np.empty(len(out.vertices) * 3); out.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3); c_ = co_of(out); amp = np.zeros(len(c_)); ph = R(58)
for i in range(len(c_)):
    a_ = hu_[i] * cos(ph) + hv_[i] * sin(ph); b_ = -hu_[i] * sin(ph) + hv_[i] * cos(ph); q = V((a_ / .060, b_ / .21, 3.1 * sd_[i])); f_ = mn.noise(q) + .45 * mn.noise(V((a_ / .027 + 4, b_ / .10, 7.7 * sd_[i]))); amp[i] = (1 - 2.2 * abs(f_)) * .0070 * np.clip((hv_[i] - .012) / .10, .12, 1.) * np.clip(.55 + hu_[i] / .12, .25, 1.)
c_ = c_ + nr * amp[:, None]; out.vertices.foreach_set("co", c_.ravel()); out.update(); so = D.objects.new("SHORTS", out); link(so, "03_Cloth"); so.parent = rig; D.objects.remove(ob, do_unlink=True); out.polygons.foreach_set("use_smooth", np.ones(len(out.polygons), bool)); so.vertex_groups.clear()
m = so.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 2; m = so.modifiers.new("thick", "SOLIDIFY"); m.thickness = .0022; m.offset = 1.; m.use_even_offset = False
# ---- socks
def region(src, nm, zlo, zhi, off, coll_):
    s_ = D.objects[src]; bm = bmesh.new(); bm.from_mesh(s_.data); bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    g = lambda: bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g(), plane_co=(0, 0, zlo), plane_no=(0, 0, 1), clear_inner=True); bmesh.ops.bisect_plane(bm, geom=g(), plane_co=(0, 0, zhi), plane_no=(0, .10, 1), clear_outer=True)
    m_ = D.meshes.new(nm); bm.to_mesh(m_); bm.free(); o = D.objects.new(nm, m_); link(o, coll_); [o.vertex_groups.new(name=g_.name) for g_ in s_.vertex_groups]; o.parent = rig
    md = o.modifiers.new("Armature", "ARMATURE"); md.object = rig; md.use_deform_preserve_volume = True; md = o.modifiers.new("thick", "SOLIDIFY"); md.thickness = .0016; md.offset = 1.; return o
region("LEG", "SOCK", .035, .121, .0012, "03_Cloth"); region("LEG_FAR", "SOCK_FAR", .035, .121, .0012, "03_Cloth")
# ---- the foot itself is hidden inside the shoe
for n in ("LEG", "LEG_FAR"):
    o = D.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .062], context="VERTS"); bm.to_mesh(o.data); bm.free()
# ---- sneakers
lib = append(ROOT + "assets/stitches/sneaker_lib.blend", "ALL"); [sc.collection.objects.link(o) for o in lib]; bpy.context.view_layer.update(); parts = [o for o in lib if o.type == "MESH"]
for nm, sd in (("SHOE", 1), ("SHOE_FAR", -1)):
    vs, fs, mi, mats, uvs = [], [], [], [], []; base = 0; bm = bmesh.new()
    for o in parts:
        if o.data.materials[0].name not in [x.name for x in mats]: mats.append(o.data.materials[0])
        k = [x.name for x in mats].index(o.data.materials[0].name); m_ = o.data.copy(); m_.transform(o.matrix_world); m_.polygons.foreach_set("material_index", np.full(len(m_.polygons), k, np.int32)); bm.from_mesh(m_); D.meshes.remove(m_)
    c0 = np.array([v.co for v in bm.verts]); mn, mx = c0.min(0), c0.max(0); kx = .298 / (mx[0] - mn[0]); cz = mn[2]; cyy = (mn[1] + mx[1]) / 2
    # shoe -X (toe) -> local -Y ; flip for the other foot
    T_ = M.Rotation(R(90), 4, "Z") @ M.Scale(kx, 4) @ M.Translation((-mx[0], -cyy, -cz)); bmesh.ops.transform(bm, matrix=T_, verts=bm.verts); flip = SHOE_FLIP if sd == 1 else -SHOE_FLIP
    if flip < 0:
        bmesh.ops.transform(bm, matrix=M.Scale(-1, 4, (1, 0, 0)), verts=bm.verts); bmesh.ops.reverse_faces(bm, faces=bm.faces)
    d = TOE[sd] - ANK[sd]; yaw = math.atan2(d.x, -d.y); heel = V((ANK[sd].x - .012 * sd, .122, -.016)); bmesh.ops.transform(bm, matrix=M.Translation(heel) @ M.Rotation(yaw, 4, "Z"), verts=bm.verts)
    m_ = D.meshes.new(nm); bm.to_mesh(m_); bm.free(); [m_.materials.append(x) for x in mats]; m_.polygons.foreach_set("use_smooth", np.ones(len(m_.polygons), bool)); o = D.objects.new(nm, m_); link(o, "05_Props"); vg = o.vertex_groups.new(name="foot." + SD[sd]); vg.add(list(range(len(m_.vertices))), 1., "REPLACE"); o.parent = rig; md = o.modifiers.new("Armature", "ARMATURE"); md.object = rig; print(nm, len(m_.vertices), [x.name for x in mats])
for o in lib: D.objects.remove(o, do_unlink=True)
D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=LEG_BLEND)
