# Bakes the procedural leg skin (rest space) into four EXR maps on a cylindrical unwrap. Output: stitches/tex/leg_{col,rel,age}.exr
exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read())
TEX = VD + "tex/"; RES = 4096
src = open(WS + "leg/look_l.py").read(); fn = src[src.index("def skin_material"):src.index("def fabric_material")]
a0 = fn.index("    s = NT("); a1 = fn.index("    h = s.f(\"MULTIPLY\", cr1, -.62)"); a2 = fn.index("    white = s.f("); a3 = fn.index("    # colour: melanin"); a4 = fn.index("    lw = s.n("); a5 = fn.index("    vw = s.noise("); a6 = fn.index("    # wound: angry margin")
import textwrap
pre = textwrap.dedent(fn[a0:a1]); hsrc = textwrap.dedent(fn[a1:a2]); csrc = textwrap.dedent(fn[a3:a4]); csrc2 = textwrap.dedent(fn[a5:a6])
HLmm = 52.5; uvax = (W_ - E_).normalized()
def uv_of(co, side=1):
    """angle about the shin axis + distance down it; seam on the side facing away from the lens"""
    e, w = KNEE[side], ANK[side]; ax = np.array((w - e).normalized()); p = co - np.array(e); t = p @ ax; x = np.array((side * 1., 0, 0)) if side == 1 else np.array((1., 0, 0)); x = x - ax * (x @ ax); x /= np.linalg.norm(x); y = np.cross(ax, x); return np.stack([np.arctan2(p @ y, p @ x) / (2 * pi) + .5, 1 - (t + .10) / .52], 1)
def loop_uv(me, co, side):
    lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); uv = uv_of(co, side)[lv]; ls = np.empty(len(me.polygons), int); lt = ls.copy(); me.polygons.foreach_get("loop_start", ls); me.polygons.foreach_get("loop_total", lt); pid = np.repeat(np.arange(len(ls)), lt)
    mn = np.full(len(ls), 9.); np.minimum.at(mn, pid, uv[:, 0]); mx = np.full(len(ls), -9.); np.maximum.at(mx, pid, uv[:, 0]); wr = (mx - mn > .5)[pid]; uv[wr & (uv[:, 0] < .5), 0] += 1.; return uv, lv, ls, lt
def bake(obname, side, tag, res):
    ob = D.objects[obname]; me = ob.data if obname == "LEG_FAR" else D.meshes["LEG_BASE"]
    if obname == "LEG_FAR": c = np.empty(len(me.vertices) * 3, np.float32); me.attributes["rest_co"].data.foreach_get("vector", c); co = c.reshape(-1, 3).astype(float)
    else: co = co_of(me)
    uv, lv, ls, lt = loop_uv(me, co, side); keep = np.ones(len(ls), bool); V0 = np.c_[uv, np.zeros(len(uv))]; faces = []
    ymin = np.full(len(ls), 9.); np.minimum.at(ymin, np.repeat(np.arange(len(ls)), lt), uv[:, 1]); ymax = np.full(len(ls), -9.); np.maximum.at(ymax, np.repeat(np.arange(len(ls)), lt), uv[:, 1]); keep = (ymax > -.02) & (ymin < 1.02); P = []; C = []; n = 0
    for dx in (-1., 0., 1.):
        for i in np.nonzero(keep)[0]:
            l = range(ls[i], ls[i] + lt[i]); q = uv[ls[i]:ls[i] + lt[i], 0] + dx
            if q.max() < -.02 or q.min() > 1.02: continue
            faces.append(tuple(range(n, n + lt[i]))); n += lt[i]; P.append(V0[ls[i]:ls[i] + lt[i]] + (dx, 0, 0)); C.append(co[lv[ls[i]:ls[i] + lt[i]]])
    P = np.concatenate(P); C = np.concatenate(C); bo = mesh("BAKE", P, faces, [], "01_Leg"); attrf(bo.data, "rest_co", C, "FLOAT_VECTOR"); attrf(bo.data, "wu", np.full(len(P), 999.)); attrf(bo.data, "wv", np.full(len(P), 99.))
    for o in D.objects: o.hide_render = o != bo
    cd = D.cameras.new("bk"); cd.type = "ORTHO"; cd.ortho_scale = 1.; co_ = D.objects.new("bk", cd); link(co_, "07_Camera"); co_.location = (.5, .5, 1.); sc.camera = co_
    r.resolution_x = r.resolution_y = res; r.resolution_percentage = 100; sc.eevee.taa_render_samples = 12; sc.eevee.use_raytracing = False; sc.eevee.use_fast_gi = False; im = r.image_settings; im.file_format = "OPEN_EXR"; im.color_depth = "16"; im.exr_codec = "ZIP"; sc.view_settings.exposure = 0.
    for k in ("col", "rel", "age"):
        g = dict(globals()); exec("global s\n" + pre.replace('mat_replace("SkinLeg")', '"BK_' + k + '"'), g); s = g["s"]
        if k == "col": exec(csrc.replace("shin = ", "shin_ = "), g); exec(csrc2, g); out = g["c"]
        if k == "rel":
            exec(hsrc, g); A = g["A"]; ro = s.f("ADD", s.mr(s.noise(A, 60., 5, .6), .3, .7, .30, .43), s.f("MULTIPLY", s.f("ADD", g["cr1"], g["foll"]), .14)); hh = s.f("MULTIPLY", s.f("ADD", g["h"], 6.), .05)
            col = s.n("ShaderNodeCombineColor"); s.put(col.inputs[0], hh); s.put(col.inputs[1], ro); s.put(col.inputs[2], s.noise(A, 240., 4, .65)); out = col.outputs[0]
        if k == "age":
            A, Aw = g["A"], g["Aw"]; wq = s.noise(A, 130., 4, .6, out=1); As = s.vf("ADD", A, s.vf("SCALE", s.vf("SUBTRACT", wq, (.5, .5, .5)), sc=.0075)); v1 = s.vor(As, 95., "F1"); vc = s.rgb(s.vor(As, 95., "F1", 1., "Color")); sp = s.f("MULTIPLY", s.f("MULTIPLY", s.mr(v1, .40, .16, 0, 1, True), s.f("GREATER_THAN", vc[0], .52)), s.mr(vc[1], 0, 1, .35, 1.))
            v2 = s.vor(As, 260., "F1"); vd = s.rgb(s.vor(As, 260., "F1", 1., "Color")); sp = s.f("MAXIMUM", sp, s.f("MULTIPLY", s.f("MULTIPLY", s.mr(v2, .34, .14, 0, 1, True), s.f("GREATER_THAN", vd[0], .74)), .7))
            w1 = s.vor(s.mp(As, sc=(420., 150., 150.)), 1., "DISTANCE_TO_EDGE"); w2 = s.noise(s.mp(As, sc=(620., 60., 60.)), 1., 4, .6); wr = s.f("ADD", s.f("MULTIPLY", s.mr(w1, 0., .22, 0., 1., True), .55), s.f("MULTIPLY", w2, .6))
            vn = s.noise(s.mp(A, sc=(14., 40., 40.)), 1., 3, .5, dist=1.2); ve = s.f("MULTIPLY", s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", vn, .5)), 0., .035, 1., 0., True), s.mr(s.noise(A, 16., 2), .42, .6, 0, 1, True)); col = s.n("ShaderNodeCombineColor"); s.put(col.inputs[0], sp); s.put(col.inputs[1], wr); s.put(col.inputs[2], ve); out = col.outputs[0]
        m = s.fin(s.emis(out, 1.)); bo.data.materials.clear(); bo.data.materials.append(m); r.filepath = TEX + tag + "_" + k + ".exr"; t = time.time(); bpy.ops.render.render(write_still=True); print(tag, k, round(time.time() - t, 1), "s", flush=True)
    D.objects.remove(bo, do_unlink=True)
import sys
if __name__ == "__main__" and "NOBAKE" not in globals(): bake("LEG", 1, "leg", RES); bake("LEG_FAR", -1, "far", 1024)
