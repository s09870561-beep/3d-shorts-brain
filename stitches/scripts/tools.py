# Tidy the downloaded surgical set: scissors + needle holder as two halves each (origin at the screw, blades along +X, flat in XY), curved needle.
exec(open("D:/3d shorts/stitches/scripts/common_s.py").read())
def steel():
    s = NT(mat_replace("Steel")); P = s.tc("Object")
    br = s.noise(s.mp(P, sc=(60., 4000., 4000.)), 1., 2, .5); sm = s.noise(P, 90., 4, .6)
    ro = s.f("ADD", s.mr(br, .3, .7, .20, .32), s.f("MULTIPLY", s.mr(sm, .45, .7), .10))
    refl = s.sep(s.tc("Reflection"))[2]                       # soft-box ramp: polished steel read black under the dim non-camera world (cactus lesson)
    em = s.ramp(s.mr(refl, -1, 1), [(0., (.05, .06, .07)), (.45, (.16, .20, .24)), (.62, (.75, .82, .88)), (.8, (.30, .38, .45)), (1., (.55, .66, .75))])
    sh = s.bsdf(col=lin("#B4B9BE"), metal=1., rough=ro, ec=em, es=.5); sh.node.inputs["Anisotropic"].default_value = .4
    return s.fin(sh)
def halves():
    st = steel(); pl = coll("05_Props"); dg = bpy.context.evaluated_depsgraph_get()
    sets = {"SCI_A": (("Object_85", "Object_87"), "Object_83"), "SCI_B": (("Object_93", "Object_91"), "Object_83"),
            "NH_A": (("Object_144", "Object_146"), "Object_142"), "NH_B": (("Object_150", "Object_148"), "Object_142"),
            "SCI_PIN": (("Object_83",), "Object_83"), "NH_PIN": (("Object_142",), "Object_142"), "SUT_NEEDLE": (("Object_152",), "Object_152")}
    for nm, (parts, piv) in sets.items():
        old = D.objects.get(nm)
        if old: D.objects.remove(old, do_unlink=True)
        pv = D.objects[piv]; pc = sum((pv.matrix_world @ V(c) for c in pv.bound_box), V()) / 8
        bm = bmesh.new()
        for p in parts:
            o = D.objects[p]; me = o.data.copy(); me.transform(M.Translation(-pc) @ o.matrix_world); bm.from_mesh(me); D.meshes.remove(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(st)
        for p in me.polygons: p.use_smooth = True; p.material_index = 0
        o = D.objects.new(nm, me); link(o, "05_Props")
        b = o.modifiers.new("bev", "BEVEL"); b.width = .00035; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = R(35); b.harden_normals = True
        print(nm, len(me.vertices), [round(x, 4) for x in o.dimensions])
    root = D.objects["Sketchfab_model.001"]
    def walk(o):
        for c in list(o.children): yield from walk(c)
        yield o
    for o in list(walk(root)): D.objects.remove(o, do_unlink=True)
def orange():
    a, b = D.objects["Object_4"], D.objects["Object_6"]
    old = D.objects.get("ORANGE")
    if old: D.objects.remove(old, do_unlink=True)
    c = [a.matrix_world @ V(x) for x in a.bound_box]; ctr = sum(c, V()) / 8
    co = np.array([a.matrix_world @ v.co for v in a.data.vertices]); ctr = V((co.max(0) + co.min(0)) / 2); dia = (co.max(0) - co.min(0)).max(); k = .076 / dia
    out = []
    for o, nm in ((a, "ORANGE"), (b, "ORANGE_STEM")):
        me = o.data.copy(); me.transform(M.Scale(k, 4) @ M.Translation(-ctr) @ o.matrix_world); n = D.objects.new(nm, me); link(n, "05_Props"); out.append(n)
        for p in me.polygons: p.use_smooth = True
    out[1].parent = out[0]
    root = D.objects["Sketchfab_model"]
    def walk(o):
        for c in list(o.children): yield from walk(c)
        yield o
    for o in list(walk(root)): D.objects.remove(o, do_unlink=True)
    print("orange", [round(x, 4) for x in out[0].dimensions])
if __name__ != "lib":
    setup_scene(); halves(); orange(); audio_sync(); D.orphans_purge(do_recursive=True)
