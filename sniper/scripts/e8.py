def P(fn, reps):
    s = open(fn, encoding="utf8").read()
    for a, b in reps:
        assert s.count(a) == 1, (fn, s.count(a), a[:90]); s = s.replace(a, b)
    open(fn, "w", encoding="utf8").write(s)
P("v2_mid.py", [
 ("X6 = {510: -95, 526: -84, 577: -48, 598: -24, 612: -10, 622: -5, 634: -3.2, 660: -2}; Y6 = {560: 0, 582: 0, 590: 1.2, 600: 5.4, 610: 9.0, 619: 10.0, 640: 10.0}", "X6 = {510: -95, 526: -84, 577: -48, 590: -31, 600: -14.5, 608: -5.5, 616: -3.1, 634: -2.8, 660: -2.6}; y6x = lambda x: 10 * (max(0, x + 48) / 45.2) ** 2"),
 ("V((kf(X6, f), kf(Y6, f), 1.62", "V((kf(X6, f), y6x(kf(X6, f)), 1.62"),
 ("kf({526: 3, 580: 3, 598: 15, 614: 27, 640: 28}, f)", "kf({526: 3, 580: 3, 598: 24, 612: 42, 640: 43}, f)"),
 ("v_ = p06(f + .5) - p06(f - .5); db = V((v_.x, v_.y * 1.0, 0)).normalized(); db = dirlerp(db, V((.78, .62, -.04)).normalized(), .55 * sm(600, 616, f))", "xx = kf(X6, f); db = V((1, 20 * max(0, xx + 48) / 45.2 ** 2, 0)).normalized(); db = dirlerp(db, V((.62, .78, -.02)).normalized(), .42 * sm(592, 610, f))"),
])
P("v2_midfx.py", [
 ("P_ = p06(f); a = gr6(-52, 0); b = V((P_.x - .02 * s06(f), P_.y - .012 * s06(f), tz(P_.x, P_.y) + .07)); v_ = p06(f + .5) - p06(f - .5); k = (b.x - a.x) * .45; return a, a + V((k, 0, 0)), V((b.x - k * .75, b.y - k * .75 * min(.55, v_.y / max(.2, v_.x)), b.z)), b, r6(f), r6(f) * 1.3", "P_ = p06(f); a = gr6(-48, 0); x = max(-47.5, P_.x - .030 * s06(f)); y = y6x(x); b = gr6(x, y); k = (x + 48) / 3; return a, a + V((k, 0, 0)), b - V((k, k * 20 * (x + 48) / 45.2 ** 2, 0)), b, r6(f), r6(f) * 1.3"),
 ("(xm6, 9.3, .10), lambda", "(xm6, 8.7, .10), lambda"), ('("b", 9.3, 605)', '("b", 8.7, 605)'), ("r6 = lambda f: .030 * sm", "r6 = lambda f: .042 * sm"),
 ('gb_.data.materials.append(D.materials["FX_Ghost"])', 'gb_.data.materials.append(ghost5())'),
 ("gb_ = D.objects.new(", '''def ghost5():
    m, N, L = newmat("FX_Ghost5"); o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (.90, .96, 1, 1); e.inputs[1].default_value = 2.3; t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; oi = N("ShaderNodeObjectInfo")
    L(mathn(N, L, "MULTIPLY", mathn(N, L, "ADD", mathn(N, L, "MULTIPLY", lw.outputs["Facing"], .55), .38), oi.outputs["Alpha"]), x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; m.use_backface_culling = True; return m
gb_ = D.objects.new('''),
 ("key(w_, 'nodes[\"SPACE\"]", '''tc0 = w_.nodes["Texture Coordinate"]; mx = N("ShaderNodeVectorMath"); mx.name = "ZCLAMP"; mx.operation = "MAXIMUM"; mx.inputs[1].default_value = (-1, -1, -1); src = tc0.outputs["Generated"]
for lk_ in [k for k in w_.links if k.from_node == tc0 and k.to_node.name in ("Mapping", "Separate XYZ")]: src = lk_.from_socket; ts = lk_.to_socket; w_.links.remove(lk_); L(mx.outputs[0], ts)
L(src, mx.inputs[0]); key(w_, 'nodes["ZCLAMP"].inputs[1].default_value', [1, 423.5, 525.5], [(-1, -1, -1), (-1, -1, .012), (-1, -1, -1)], "CONSTANT")       # high shots: no ground colour showing between terrain edge and sky
key(w_, 'nodes["SPACE"]'''),
])
P("v2_render.py", [
 ("snap = 1080 <= f <= 1083 or 1029 <= f <= 1056 or 1109 <= f <= 1117", "fast = fast or any(a <= f <= b for a, b in ((130, 174), (190, 206))); snap = any(a <= f <= b for a, b in ((1080, 1083), (1029, 1056), (1109, 1117), (175, 178), (187, 189), (207, 245), (326, 368), (452, 500), (526, 612), (635, 662), (868, 872), (893, 906), (911, 924), (938, 951), (1156, 1185)))"),
])
