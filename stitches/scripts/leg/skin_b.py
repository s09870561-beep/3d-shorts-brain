# Fast leg skin: baked colour / relief maps (bake_skin.py) with the wound, scar, age and lighting-angle terms kept live.
NOBAKE = 1; exec(open(WS + "leg/bake_skin.py").read().split("def bake(")[0].split("exec(open", 1)[1].split("\n", 1)[1])
SHIN_Y = float(E_.dot((V((0, -1, 0)) - uvax * V((0, -1, 0)).dot(uvax)).normalized()))
for _p, _v in (("age", 0.), ("w_scar", 0.), ("w_line", 0.), ("w_scv", 0.), ("s_k", 1.), ("s_clip", 1e6)):
    if _p not in sc: sc[_p] = _v
def skin_uv():
    for n, s_ in (("LEG", 1), ("LEG_FAR", -1)):
        me = D.objects[n].data; c = np.empty(len(me.vertices) * 3, np.float32); me.attributes["rest_co"].data.foreach_get("vector", c); uv = loop_uv(me, c.reshape(-1, 3).astype(float), s_)[0]; l = me.uv_layers.get("skuv") or me.uv_layers.new(name="skuv"); l.data.foreach_set("uv", uv.astype(np.float32).ravel())
def skin_material_b(tag, clip=False):
    s = NT(mat_replace("SkinB_" + tag + ("_clip" if clip else ""))); K = s.prop("s_k"); uv = s.attr("skuv", "Vector"); far = tag == "far"
    def im(k, cub=False):
        i = D.images.load(TEX + tag + "_" + k + ".exr", check_existing=True); i.colorspace_settings.name = "Non-Color"; x = s.n("ShaderNodeTexImage", image=i); x.interpolation = "Cubic" if cub else "Linear"; s.put(x.inputs[0], uv); return x.outputs[0]
    c = im("col"); hh, ro, nz = s.rgb(im("rel", True))[:3]; ag = s.prop("age"); sp, wr, ve = s.rgb(im("age", False))[:3]
    P = s.attr("rest_co", "Vector"); q = (V((0, -1, 0)) - uvax * V((0, -1, 0)).dot(uvax)).normalized(); Y = s.vf("DOT_PRODUCT", P, tuple(q)); lo = s.noise(P, 30., 2, .6)
    lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fa = lw.outputs["Facing"]
    shin = s.mr(s.f("ADD", Y, s.f("MULTIPLY", s.f("SUBTRACT", lo, .5), .022)), SHIN_Y + .006, SHIN_Y + .032, 0., 1., True); shin = s.f("MULTIPLY", shin, s.mr(fa, .30, .58, 1., 0., True)); front = s.mr(Y, SHIN_Y, SHIN_Y + .012, 0., 1., True); c = s.mix(s.f("MULTIPLY", s.mr(fa, .30, .68, 0., .34, True), front), c, lin("#B4704C")); c = s.mix(s.f("MULTIPLY", shin, .54), c, lin("#E5A899"))
    # fifty years later: paler and greyer, liver spots, blue veins, crepe wrinkles
    hsv = s.n("ShaderNodeHueSaturation"); s.put(hsv.inputs["Hue"], .512); s.put(hsv.inputs["Saturation"], .80); s.put(hsv.inputs["Value"], .98); s.put(hsv.inputs["Color"], c); old = s.mix(s.f("MULTIPLY", ve, .34), hsv.outputs[0], lin("#7C7C92")); old = s.mix(s.f("MULTIPLY", sp, .62), old, lin("#7A4C32")); old = s.mix(s.f("MULTIPLY", s.mr(wr, .55, .25, 0, 1, True), .25), old, lin("#9A6248")); c = s.mix(ag, c, old)
    h = s.f("ADD", s.f("MULTIPLY", hh, 20.), s.f("MULTIPLY", ag, s.f("MULTIPLY", wr, 3.2)))
    if far: nrm = s.bump(h, .6, s.f("MULTIPLY", K, .00019))
    else:
        wu, wv = s.attr("wu"), s.attr("wv"); av = s.f("ABSOLUTE", wv); au = s.f("ABSOLUTE", wu); white = s.f("MULTIPLY", s.prop("w_white"), s.f("MULTIPLY", s.mr(av, .8, 8., 1., 0., True), s.mr(au, HLmm - 8, HLmm + 4, 1., 0., True))); nrm = s.bump(h, s.f("SUBTRACT", .62, s.f("MULTIPLY", white, .30)), s.f("MULTIPLY", K, .00019))
        inu = s.mr(au, HLmm - 2, HLmm + 5, 1., 0., True); wob = s.f("MULTIPLY", s.f("SUBTRACT", nz, .5), 6.); red = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_red"), inu), s.mr(s.f("ADD", av, wob), .2, 7.5, 1., 0., True)); c = s.mix(s.f("MULTIPLY", red, .62), c, lin("#B4402F"))
        ln = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_line"), s.mr(au, HLmm - 1, HLmm + .5, 1., 0., True)), s.mr(s.f("ADD", av, s.f("MULTIPLY", wob, .06)), .15, .9, 1., 0., True)); c = s.mix(s.f("MULTIPLY", ln, .85), c, lin("#7E2019"))
        scm = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_scar"), s.mr(au, HLmm - 1, HLmm + 3, 1., 0., True)), s.mr(s.f("ADD", av, s.f("MULTIPLY", wob, .22)), 1.0, 2.6, 1., 0., True)); scm = s.f("MULTIPLY", scm, s.f("SUBTRACT", 1., s.f("MULTIPLY", s.prop("w_open"), .75))); scm = s.f("MULTIPLY", scm, s.mr(s.noise(P, 420., 4, .65), .30, .62, .55, 1., True)); c = s.mix(s.f("MULTIPLY", scm, .74), c, lin("#EBCFC0"))
        sv = s.prop("w_scv"); pw = s.vf("ADD", P, s.vf("SCALE", s.vf("SUBTRACT", s.noise(P, 300., 3, .6, out=1), (.5, .5, .5)), sc=.0022)); dv = s.vor(pw, 235., "F1"); dc = s.rgb(s.vor(pw, 235., "F1", 1., "Color")); big_ = s.mr(s.noise(P, 26., 3, .6), .34, .62, .25, 1., True); rd = s.f("MULTIPLY", s.f("MULTIPLY", s.mr(s.f("SUBTRACT", s.f("MULTIPLY", sv, 1.6), s.f("MULTIPLY", dc[0], .6)), 0., 1., 0., 1., True), s.mr(dc[1], 0., 1., .16, .40)), big_); dot = s.f("MULTIPLY", s.mr(s.f("SUBTRACT", rd, dv), -.02, .10, 0., 1., True), s.f("GREATER_THAN", rd, .02)); br_ = s.f("MULTIPLY", s.mr(s.f("ADD", s.noise(P, 33., 5, .62), s.mr(av, 0., 30., .16, 0., True)), .56, .76, 0., 1., True), sv)
        c = s.mix(s.f("MULTIPLY", br_, .58), c, lin("#6E2B3E")); c = s.mix(s.f("MULTIPLY", dot, .86), c, lin("#6A0F1C"))
        hole = s.attr("hole"); hl = s.prop("w_holes"); c = s.mix(s.f("MULTIPLY", hl, s.f("MULTIPLY", s.mr(hole, .5, 2.6, 1., 0., True), .60)), c, lin("#AE3A2C")); c = s.mix(s.f("MULTIPLY", hl, s.mr(hole, .38, .70, 1., 0., True)), c, lin("#45100D")); nrm = s.bump(s.f("MULTIPLY", hl, s.mr(hole, .3, 1.5, -1., 0., True)), .8, s.f("MULTIPLY", K, .0006), nrm)
        c = s.mix(s.f("MULTIPLY", white, .45), c, lin("#E8C4A8")); rim = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_open"), s.mr(av, .08, .55, 1., 0., True)), s.f("LESS_THAN", au, HLmm)); c = s.mix(s.f("MULTIPLY", rim, .9), c, lin("#A2302A")); ro = s.f("SUBTRACT", s.f("SUBTRACT", ro, s.f("MULTIPLY", rim, .2)), s.f("MULTIPLY", scm, .12))
    ro = s.f("SUBTRACT", ro, s.f("MULTIPLY", shin, .07)); coat = s.mr(lo, .40, .66, .04, .20, True)
    if not far: coat = s.f("ADD", s.f("MULTIPLY", rim, .5), coat)
    sh = s.bsdf(col=c, rough=ro, nrm=nrm, sss=.55, sssr=s.f("MULTIPLY", K, .0020), spec=.56, coat=coat, coatr=.32, alpha=s.f("LESS_THAN", s.attr("wu"), s.prop("s_clip")) if clip else None); sh.node.inputs["Subsurface Radius"].default_value = (1., .33, .17); m = s.fin(sh)
    if clip: return m
    me = D.objects["LEG_FAR" if far else "LEG"].data; me.materials.clear(); me.materials.append(m); return m
