# Leg look: real skin, twill shorts, ribbed socks, leather sneakers, sky fitted to Zack's frame, hard sun from screen-left.
for _p in ("w_red", "w_open", "w_white", "w_holes"):
    if _p not in sc: sc[_p] = 0.
def s2l(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def khronos(c):
    c = np.array(c, float); x = c.min(); o = x - 6.25 * x * x if x < .08 else .04; c -= o; p = c.max(); st = .8 - .04
    if p < st: return c
    d = 1 - st; n = 1 - d * d / (p + d - st); c *= n / p; g = 1 - 1 / (.15 * (p - n) + 1); return c * (1 - g) + n * g
def inv_khronos(rgb):
    """scene-linear colour that the view transform turns into this sRGB colour"""
    t = np.minimum(s2l(rgb), .955); x = t.copy()
    for _ in range(400): x = np.maximum(x + (t - khronos(x)) * .6, 1e-4)
    return tuple(x)
SKY = [(0., (190, 237, 255)), (.42, (165, 222, 255)), (.54, (150, 214, 255)), (.72, (131, 205, 255)), (.945, (76, 177, 255))]
def sky_world():
    w = NT("SKY_L", "WORLD"); x, y = w.sep(w.tc("Window"))[:2]; d = w.vf("LENGTH", w.comb(w.f("SUBTRACT", x, .60), w.f("MULTIPLY", w.f("SUBTRACT", y, .29), w.mr(y, .28, .30, 2.67, 1.778)), 0.)); d = w.f("DIVIDE", d, 1.45)
    cl = w.noise(w.comb(x, w.f("MULTIPLY", y, 1.8), 0.), 2.2, 4, .55); d = w.f("ADD", d, w.f("MULTIPLY", w.f("SUBTRACT", cl, .5), .06)); g = w.ramp(d, [(p, inv_khronos(c)) for p, c in SKY]); g.node.color_ramp.interpolation = "EASE" if False else "LINEAR"
    cam_ = w.n("ShaderNodeLightPath").outputs["Is Camera Ray"]; b1 = w.n("ShaderNodeBackground"); w.put(b1.inputs[0], g); w.put(b1.inputs[1], 2 ** -EXPO)
    nz = w.sep(w.tc("Generated"))[2]; dome = w.ramp(w.mr(nz, -1, 1), [(0., lin("#AFA39C")), (.5, lin("#B6BECB")), (1., lin("#A6C6EC"))]); b2 = w.n("ShaderNodeBackground"); w.put(b2.inputs[0], dome); w.put(b2.inputs[1], LK["dome"]); w.t.links.new(w.mixs(cam_, b2.outputs[0], b1.outputs[0]), w.out.inputs[0]); sc.world = w.m
LK = dict(az=52., el=36., sun=14.0, soft=1.6, k=5600, dome=1.02, rim=5., fill=0.)
def lights():
    E = V((.17, 0, .33)); a, e = R(LK["az"]), R(LK["el"]); d = V((cos(e) * cos(a), -cos(e) * sin(a), sin(e)))
    light("SUN", "SUN", E + d * 2, LK["sun"], kelvin(LK["k"]), LK["soft"], aim_at=E); light("RIM", "AREA", E + V((-.75, .75, .30)), LK["rim"], kelvin(7500), .5, aim_at=E); light("FILL", "AREA", E + V((1.1, .5, .0)), LK["fill"], kelvin(5000), 1.0, aim_at=E, shadow=False)
def skin_material():
    s = NT(mat_replace("SkinLeg")); P = s.attr("rest_co", "Vector"); ax = (W_ - E_).normalized(); wu, wv = s.attr("wu"), s.attr("wv"); av = s.f("ABSOLUTE", wv)
    q = V((0, -1, 0)); q = (q - ax * q.dot(ax)).normalized(); w_ = ax.cross(q); X = s.vf("DOT_PRODUCT", P, tuple(ax)); Y = s.vf("DOT_PRODUCT", P, tuple(q)); Z = s.vf("DOT_PRODUCT", P, tuple(w_)); A = s.comb(X, Y, Z); of = lambda a, b, c: s.vf("ADD", A, (a, b, c))
    warp = s.n("ShaderNodeTexNoise"); s.put(warp.inputs["Vector"], A); s.put(warp.inputs["Scale"], 320.); s.put(warp.inputs["Detail"], 3.); Aw = s.vf("ADD", A, s.vf("SCALE", s.vf("SUBTRACT", warp.outputs["Color"], (.5, .5, .5)), sc=.0014))
    # relief. Shin and calf skin: fine wrinkles running across the leg, polygon creases, follicle bumps that each carry one hair
    e1 = s.vor(s.mp(Aw, sc=(1250., 760., 760.)), 1., "DISTANCE_TO_EDGE"); e2 = s.vor(s.mp(Aw, sc=(2600., 2000., 2000.)), 1., "DISTANCE_TO_EDGE"); reg = s.mr(s.noise(A, 40., 4, .6), .35, .65, .25, .95, True)
    cr1 = s.f("MULTIPLY", s.mr(e1, 0., .14, 1., 0., True), reg); cr2 = s.mr(e2, 0., .16, 1., 0., True); cell = s.mr(e1, 0., .45, 0., 1., True)
    grain = s.noise(s.mp(Aw, sc=(1150., 230., 230.)), 1., 4, .62); grain2 = s.noise(s.mp(Aw, (.3, .1, .7), None, (420., 110., 110.)), 1., 4, .6); fine = s.noise(A, 4800., 2, .5); lump = s.noise(A, 170., 5, .6); big = s.noise(of(1.1, .3, 2.), 75., 5, .6)
    fv = s.mp(Aw, sc=(260., 300., 300.)); fd = s.vor(fv, 1., "F1", .9); fc = s.rgb(s.vor(fv, 1., "F1", .9, "Color")); has = s.f("GREATER_THAN", fc[2], .45); goose = s.f("MULTIPLY", s.f("MULTIPLY", s.mr(fd, .05, .46, 1., 0., True), s.mr(big, .38, .64, .25, 1., True)), has); foll = s.f("MULTIPLY", s.mr(fd, .05, .13, 1., 0., True), has)
    h = s.f("MULTIPLY", cr1, -.62)
    for t, k in ((cr2, -.35), (cell, .24), (grain, .9), (grain2, 1.1), (fine, .30), (lump, 2.0), (big, 4.5), (goose, .55), (foll, -.8)): h = s.f("ADD", h, s.f("MULTIPLY", t, k))
    white = s.f("MULTIPLY", s.prop("w_white"), s.f("MULTIPLY", s.mr(av, .8, 8., 1., 0., True), s.mr(s.f("ABSOLUTE", wu), HLmm - 8, HLmm + 4, 1., 0., True)))
    nrm = s.bump(h, s.f("SUBTRACT", .62, s.f("MULTIPLY", white, .30)), .00019)
    # colour: melanin and blood at several scales, calibrated on Zack's lit calf (216 147 114) and pink shin highlight (233 171 149)
    base, warm, pale, tan = lin("#CF9574"), lin("#C27558"), lin("#DFB092"), lin("#AB7350"); n1 = s.noise(A, 10., 5, .62); n2 = s.noise(of(3., 1., 2.), 42., 5, .64); n3 = s.noise(s.mp(Aw, sc=(330., 130., 130.)), 1., 5, .62); n4 = s.noise(of(5., 2., 7.), 560., 4, .62)
    c = s.mix(s.f("MULTIPLY", s.mr(n1, .42, .70, 0, 1, True), .50), base, warm); c = s.mix(s.f("MULTIPLY", s.mr(n2, .44, .70, 0, 1, True), .40), c, pale); c = s.mix(s.f("MULTIPLY", s.mr(n3, .46, .74, 0, 1, True), .30), c, tan); c = s.mix(s.f("MULTIPLY", s.mr(n4, .52, .74, 0, 1, True), .32), c, lin("#B05E40"))
    rb = s.noise(of(.7, 4., 1.), 24., 4, .7); c = s.mix(s.f("MULTIPLY", s.mr(rb, .56, .74, 0, 1, True), .46), c, lin("#C05A44"))
    lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fa = lw.outputs["Facing"]      # 0 = faces the lens, 1 = outline
    shin = s.mr(s.f("ADD", Y, s.f("MULTIPLY", s.f("SUBTRACT", s.noise(A, 34., 4, .6), .5), .022)), SHIN_Y + .006, SHIN_Y + .032, 0., 1., True); shin = s.f("MULTIPLY", shin, s.mr(fa, .30, .58, 1., 0., True)); front = s.mr(Y, SHIN_Y, SHIN_Y + .012, 0., 1., True); c = s.mix(s.f("MULTIPLY", s.mr(fa, .30, .68, 0., .78, True), front), c, lin("#B9693A"))
    c = s.mix(s.f("MULTIPLY", shin, .54), c, lin("#E5A899"))          # thin skin over the bone carries more blood
    vw = s.noise(s.mp(A, sc=(7., 34., 34.)), 1., 3, .5, dist=.8); vl = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", vw, .5)), 0., .05, 1., 0., True); c = s.mix(s.f("MULTIPLY", s.f("MULTIPLY", vl, s.mr(s.noise(A, 7., 2), .50, .64, 0, 1, True)), .16), c, lin("#8E7A70"))
    mv = s.vor(A, 62., "F1"); mc = s.rgb(s.vor(A, 62., "F1", 1., "Color")); mole = s.f("MULTIPLY", s.f("MULTIPLY", s.mr(mv, .085, .045, 0, 1, True), s.f("GREATER_THAN", mc[0], .90)), s.mr(mc[1], 0, 1, .45, .85)); c = s.mix(mole, c, lin("#6A3A24"))
    c = s.mix(s.f("MULTIPLY", foll, .62), c, lin("#6E4026")); c = s.mix(s.f("MULTIPLY", s.mr(goose, .3, .9, 0, 1, True), .14), c, lin("#C2684E")); c = s.mix(s.f("MULTIPLY", cr1, .26), c, lin("#9E5D42"))
    # wound: angry margin, needle holes, raw rim
    inu = s.mr(s.f("ABSOLUTE", wu), HLmm - 2, HLmm + 5, 1., 0., True); wob = s.f("MULTIPLY", s.f("SUBTRACT", s.noise(A, 240., 4, .65), .5), 6.); red = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_red"), inu), s.mr(s.f("ADD", av, wob), .2, 7.5, 1., 0., True)); c = s.mix(s.f("MULTIPLY", red, .62), c, lin("#B4402F"))
    hole = s.attr("hole"); hl = s.prop("w_holes"); c = s.mix(s.f("MULTIPLY", hl, s.f("MULTIPLY", s.mr(hole, .5, 2.6, 1., 0., True), .60)), c, lin("#AE3A2C")); c = s.mix(s.f("MULTIPLY", hl, s.mr(hole, .38, .70, 1., 0., True)), c, lin("#45100D")); nrm = s.bump(s.f("MULTIPLY", hl, s.mr(hole, .3, 1.5, -1., 0., True)), .8, .0006, nrm)
    c = s.mix(s.f("MULTIPLY", white, .45), c, lin("#E8C4A8")); rim = s.f("MULTIPLY", s.f("MULTIPLY", s.prop("w_open"), s.mr(av, .08, .55, 1., 0., True)), s.f("LESS_THAN", s.f("ABSOLUTE", wu), HLmm)); c = s.mix(s.f("MULTIPLY", rim, .9), c, lin("#A2302A"))
    ro = s.f("ADD", s.mr(s.noise(A, 60., 5, .6), .3, .7, .30, .43), s.f("MULTIPLY", s.f("ADD", cr1, foll), .14)); ro = s.f("SUBTRACT", s.f("SUBTRACT", ro, s.f("MULTIPLY", shin, .07)), s.f("MULTIPLY", rim, .2))
    sh = s.bsdf(col=c, rough=ro, nrm=nrm, sss=.55, sssr=.0022, spec=.62, coat=s.f("ADD", s.f("MULTIPLY", rim, .5), s.mr(s.noise(A, 26., 4, .6), .40, .66, .04, .20, True)), coatr=.30); sh.node.inputs["Subsurface Radius"].default_value = (1., .33, .17); m = s.fin(sh)
    for n in ("LEG", "LEG_FAR"): me = D.objects[n].data; me.materials.clear(); me.materials.append(m)
    me = D.objects['LEG_FAR'].data; k = len(me.vertices); attrf(me, 'wu', np.full(k, 999.)); attrf(me, 'wv', np.full(k, 99.)); attrf(me, 'hole', np.full(k, 99.)); return m
def fabric_material():
    s = NT(mat_replace("ShortsTwill")); hv, hu = s.attr("hv"), s.attr("hu"); P = s.attr("cloth_co", "Vector"); UV = s.comb(hu, hv, 0.)
    wob = s.f("MULTIPLY", s.f("SUBTRACT", s.noise(P, 60., 3, .5), .5), .0012); hw = s.f("ADD", hv, wob); ln = lambda v, c, hw_: s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", v, c)), hw_ * .5, hw_, 1., 0., True)
    tw = s.f("SINE", s.f("MULTIPLY", s.f("ADD", hu, s.f("MULTIPLY", hv, 1.6)), 2 * pi / .00085)); yarn = s.f("SINE", s.f("MULTIPLY", hu, 2 * pi / .00052)); weave = s.f("ADD", s.f("MULTIPLY", tw, .5), s.f("MULTIPLY", yarn, .28)); slub = s.noise(s.mp(UV, sc=(2600., 160., 1.)), 1., 3, .6); slub2 = s.noise(s.mp(UV, sc=(160., 2600., 1.)), 1., 3, .6)
    seam = ln(hu, .004, .0030); st1, st2 = ln(hw, .0205, .00055), ln(hw, .0285, .00055); ss1, ss2 = ln(hu, -.0012, .0005), ln(hu, -.0075, .0005)
    dash = lambda v: s.mr(s.f("SINE", s.f("MULTIPLY", v, 2 * pi / .0034)), -.45, -.15, 0., 1., True); d1 = s.f("MULTIPLY", s.f("MAXIMUM", st1, st2), dash(hu)); d2 = s.f("MULTIPLY", s.f("MAXIMUM", ss1, ss2), dash(hv)); th = s.f("MAXIMUM", d1, d2)
    hem = s.mr(hw, .0275, .0295, 1., 0., True); gut = s.f("MAXIMUM", s.f("MAXIMUM", ln(hw, .0205, .0030), ln(hw, .0285, .0030)), s.f("MAXIMUM", ln(hu, -.0012, .0028), ln(hu, -.0075, .0028))); puck = s.noise(s.mp(UV, sc=(150., 34., 1.)), 1., 3, .55); near = s.f("MAXIMUM", s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", hw, .0245)), .004, .022, 1., 0., True), s.mr(s.f("ABSOLUTE", s.f("ADD", hu, .003)), .003, .014, 1., 0., True))
    h = s.f("MULTIPLY", weave, .045)
    for t, k in ((slub, .10), (slub2, .08), (hem, .55), (gut, -.55), (seam, .40), (th, .40), (s.f("MULTIPLY", puck, near), 1.5), (s.noise(P, 34., 4, .55), 1.4)): h = s.f("ADD", h, s.f("MULTIPLY", t, k))
    n1 = s.noise(P, 26., 5, .6); c = s.mix(s.mr(n1, .35, .7), lin("#B3ACB0"), lin("#A49FA7")); c = s.mix(s.f("MULTIPLY", s.mr(slub, .4, .75), .30), c, lin("#9E99A4")); c = s.mix(s.f("MULTIPLY", s.mr(slub2, .4, .75), .24), c, lin("#DAD5D8")); c = s.mix(s.f("MULTIPLY", s.mr(tw, -1, 1, 1, 0), .14), c, lin("#86828E")); c = s.mix(s.f("MULTIPLY", gut, .32), c, lin("#83808E")); c = s.mix(s.f("MULTIPLY", th, .62), c, lin("#6A6878"))
    sh = s.bsdf(col=c, rough=.86, nrm=s.bump(h, .85, .0011), spec=.25); b = sh.node; b.inputs["Sheen Weight"].default_value = .22; b.inputs["Sheen Roughness"].default_value = .45; m = s.fin(sh); me = D.objects["SHORTS"].data; me.materials.clear(); me.materials.append(m); return m
def sock_material():
    s = NT(mat_replace("SockRib")); P = s.attr("rest_co", "Vector"); x, y, z = s.sep(P)[:3]; a = s.n("ShaderNodeMath", operation="ARCTAN2"); s.put(a.inputs[0], s.f("SUBTRACT", y, ANK[1].y)); s.put(a.inputs[1], s.f("SUBTRACT", s.f("ABSOLUTE", x), ANK[1].x)); u = a.outputs[0]
    rib = s.f("SINE", s.f("MULTIPLY", u, 88.)); kn = s.f("MULTIPLY", s.f("SINE", s.f("MULTIPLY", z, 2 * pi / .0011)), .35); n = s.noise(P, 900., 3, .6); c = s.mix(s.mr(n, .3, .7), lin("#7E88C6"), lin("#98A1DA")); c = s.mix(s.f("MULTIPLY", s.mr(rib, -1, 1, 1, 0), .35), c, lin("#5A63A2"))
    sh = s.bsdf(col=c, rough=.9, nrm=s.bump(s.f("ADD", s.f("ADD", rib, kn), s.f("MULTIPLY", n, .8)), .45, .0005), spec=.2); sh.node.inputs["Sheen Weight"].default_value = .3; m = s.fin(sh)
    for n_ in ("SOCK", "SOCK_FAR"): me = D.objects[n_].data; me.materials.clear(); me.materials.append(m)
def shoe_materials():
    cols = dict(WhiteLeather=("#D9D8D5", .42), WhiteSuede=("#CFCBC2", .62), WhiteSole=("#D2CDBE", .55), WhiteSatin=("#DAD7D0", .6), Normal=("#C9C3B2", .65), Insole=("#B9B4A8", .8), metal=("#B4B3AE", .45))
    for k, (hx, ro) in cols.items():
        m = D.materials.get(k)
        if not m: continue
        s = NT("Shoe_" + k); P = s.tc("Object"); n = s.noise(P, 60., 5, .6); g = s.vor(P, 900., "DISTANCE_TO_EDGE"); c = s.mix(s.f("MULTIPLY", s.mr(n, .45, .75, 0, 1, True), .35), lin(hx), lin("#A79F8E")); fn = s.noise(P, 700., 3, .6)
        sh = s.bsdf(col=c, rough=s.mr(n, .3, .7, ro - .07, ro + .10), metal=0., nrm=s.bump(s.f("ADD", s.mr(g, 0., .2, -.6, 0., True), s.f("MULTIPLY", fn, .5)), .35, .0004), spec=.45); nm = s.fin(sh)
        for o in ("SHOE", "SHOE_FAR"):
            for sl in D.objects[o].material_slots:
                if sl.material == m: sl.material = nm
