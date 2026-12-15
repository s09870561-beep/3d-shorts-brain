# Cactus: cyan studio sky, studio lights, import cleanup (pork, tweezers, board).
# exec(open(r"D:/3d shorts/cactus/scripts/look_c.py").read())
exec(open(r"D:/3d shorts/cactus/scripts/common_c.py").read())

SKY_TOP = lin("#0F6FB4"); SKY_MID = lin("#2793D2"); SKY_LOW = lin("#58B4E2")   # deeper blue: Zack cactus sky measured 2026-12-10 (luma ~.48, sat ~.7)

def sky_world():
    old = D.worlds.get("SKY")
    if old: old.name = "SKY_old"
    w = NT("SKY", "WORLD")
    win = w.tc("Window"); x = w.sep(win)[0]; y = w.sep(win)[1]
    g = w.ramp(y, [(0., (*SKY_LOW, 1)), (.45, (*SKY_MID, 1)), (1., (*SKY_TOP, 1))])
    rad = w.vf("LENGTH", w.vf("SUBTRACT", w.comb(x, w.f("MULTIPLY", y, 1.78), 0), w.comb(.5, .95, 0)))   # round (window is 9:16)
    g = w.mix(w.mr(rad, 0., 1.15, .07, 0., True), g, (1, 1, 1), "SCREEN")
    g = w.mix(w.mr(rad, .55, 1.35, 0., .38, True), g, lin("#0A3F73"), "MULTIPLY")   # soft vignette toward the corners
    cloud = w.noise(w.comb(x, w.f("MULTIPLY", y, 1.8), 0), 3.5, 6, .62)
    g = w.mix(w.f("MULTIPLY", w.mr(cloud, .35, .75, 0, 1, True), .045), g, (1, 1, 1), "SCREEN")
    camray = w.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
    bg_cam = w.n("ShaderNodeBackground"); w.put(bg_cam.inputs[0], g); w.put(bg_cam.inputs[1], 2 ** -EXPO)
    nz = w.sep(w.tc("Generated"))[2]
    dome = w.ramp(nz, [(0., (*lin("#B8A89C"), 1)), (.5, (*lin("#C9D6DE"), 1)), (1., (*lin("#9FCFEA"), 1))])
    bg_lit = w.n("ShaderNodeBackground"); w.put(bg_lit.inputs[0], dome); w.put(bg_lit.inputs[1], .32)
    w.t.links.new(w.mixs(camray, bg_lit.outputs[0], bg_cam.outputs[0]), w.out.inputs[0])
    sc.world = w.m
    return w.m

def studio_lights(E):
    E = V(E)
    light("KEY", "AREA", E + V((-0.30, -0.42, 0.40)), 22., kelvin(5000), .45, aim_at=E)
    light("FILL", "AREA", E + V((0.45, -0.30, -0.08)), 3.5, kelvin(8000), .6, aim_at=E, shadow=False)
    light("RIM", "AREA", E + V((0.22, 0.38, 0.20)), 14., kelvin(9000), .25, aim_at=E)

def _img_node(m, part):
    return next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and part in n.image.name)

def clean_pork():
    """Raw pork slab: mask the painted herb, no metal, wet roughness, coat glisten, light subsurface."""
    o = D.objects["PORK_SLAB"]; m = o.active_material; t = m.node_tree; L = t.links
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    s = NT.__new__(NT); s.m = m; s.t = t
    col = _img_node(m, "baseColor").outputs["Color"]
    rgb = s.rgb(col)
    herb = s.mr(s.f("MINIMUM", s.f("SUBTRACT", rgb[1], s.f("MULTIPLY", rgb[0], .78)), s.f("SUBTRACT", rgb[1], s.f("MULTIPLY", rgb[2], 1.0))), -.05, .02, 0, 1, True)   # G > .85R and G > 1.05B -> painted herb (6.5 % of texels) + its fringe (mostly fat, measured)
    herb = s.f("MAXIMUM", herb, s.mr(s.f("SUBTRACT", rgb[2], s.f("MULTIPLY", rgb[0], 1.0)), -.02, .02, 0, 1, True))   # stray blue specks
    src = _img_node(m, "baseColor")
    uvc = s.n("ShaderNodeUVMap").outputs[0]
    clone = s.img(src.image, s.vf("ADD", uvc, (-.47, .21, 0.)))   # texture clone: herb texels (u .63-.85, v .41-.49) -> marbled meat at (u .16-.38, v .62-.70)
    cl = s.rgb(clone); dark = s.mr(s.f("MAXIMUM", cl[0], s.f("MAXIMUM", cl[1], cl[2])), .12, .25, 1., 0., True)
    cherb = s.mr(s.f("MINIMUM", s.f("SUBTRACT", cl[1], s.f("MULTIPLY", cl[0], .78)), s.f("SUBTRACT", cl[1], cl[2])), -.05, .02, 0, 1, True)
    dark = s.f("MAXIMUM", dark, cherb)                        # the clone itself landed on herb -> fat colour too
    clone = s.mix(dark, clone, lin("#EBC4BA"))                # clone landed on an empty (black) atlas area -> fat colour
    c = s.mix(herb, col, clone)                                # the herb patch takes real meat marbling
    hsv = s.n("ShaderNodeHueSaturation"); s.put(hsv.inputs["Hue"], .5); s.put(hsv.inputs["Saturation"], .92)
    s.put(hsv.inputs["Value"], .84); s.put(hsv.inputs["Fac"], 1.); s.put(hsv.inputs["Color"], c)   # albedo <= 0.80
    for l in list(b.inputs["Base Color"].links): L.remove(l)
    L.new(hsv.outputs[0], b.inputs["Base Color"])
    for l in list(b.inputs["Metallic"].links): L.remove(l)
    b.inputs["Metallic"].default_value = 0.
    rough_src = _img_node(m, "metallicRoughness").outputs["Color"]
    rr = s.mr(s.rgb(rough_src)[1], 0., 1., .34, .62)
    rr = s.f("ADD", rr, s.f("MULTIPLY", s.f("SUBTRACT", s.noise(s.tc("Object"), 900., 3, .5), .5), .12))
    for l in list(b.inputs["Roughness"].links): L.remove(l)
    L.new(rr, b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = .28; b.inputs["Coat Roughness"].default_value = .14
    b.inputs["Subsurface Weight"].default_value = .25; b.inputs["Subsurface Scale"].default_value = .004
    b.inputs["Subsurface Radius"].default_value = (1., .3, .2)
    b.inputs["Emission Strength"].default_value = 0.
    o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
    return m

def clean_tweezers():
    o = D.objects["TWEEZERS"]
    s = NT("Steel_Brushed")
    P = s.tc("Object")
    brush = s.noise(s.mp(P, sc=(4000., 60., 4000.)), 1., 2, .5)          # lengthwise brushing (tips along local +Y)
    rough = s.mr(brush, .3, .7, .22, .34)
    nrm = s.bump(s.noise(P, 2500., 2, .5), .06, .0002)
    sh = s.bsdf(col=lin("#B9BEC4"), metal=1., rough=rough, nrm=nrm)
    sh.node.inputs["Anisotropic"].default_value = .5
    m = s.fin(sh); o.data.materials.clear(); o.data.materials.append(m)
    o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
    return m

def to_collection(root_name, cname):
    root = D.objects[root_name]
    def walk(o):
        yield o
        for c in o.children: yield from walk(c)
    for o in walk(root):
        for c in list(o.users_collection): c.objects.unlink(o)
        coll(cname).objects.link(o)

def flatten(name):
    """Unparent a mesh from its import empties, keep its world transform, apply rotation+scale (real metres)."""
    o = D.objects[name]; mw = o.matrix_world.copy()
    o.parent = None; o.matrix_world = mw
    loc, rot, scl = mw.decompose()
    o.data.transform(M.LocRotScale(None, rot, scl)); o.matrix_world = M.Translation(loc)
    o.data.update(); return o

print("look_c loaded")
