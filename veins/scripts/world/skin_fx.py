# Veins v2 animation: skin material with keyable bruise / flush / eggshell layers + hair fade.
# Scene props (VIEW_LAYER attributes): bz_r (bruise radius m), bz_a (0-1), bz_hue (0 red,1 purple,2 green,3 yellow),
# flush (0-1 redness on "decide"), egg (0-1 skin -> robin eggshell), vbulge (0-1 vein ridge under the skin), vring (ring position m).
# exec(open(r"D:\3d shorts\veins\scripts\world\skin_fx.py").read())
exec(open(r"D:\3d shorts\veins\scripts\world\common_w.py").read())
for k_ in ("bz_r", "bz_a", "bz_hue", "flush", "egg", "vbulge", "vring", "sweep"):
    if k_ not in sc: sc[k_] = 0.0

EGG_LT, EGG_DK = lin("#9ED8CF"), lin("#6FB9B0")         # robin's-egg blue-green (biliverdin), within albedo limits

def bruise_attr():
    """per-vertex rest-space distance from the bruise centre (stretched along the arm), and from the vein line"""
    arm = D.objects["ARM"]; me = arm.data; fr = D.objects["WIN_FRAME"]
    rest = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", rest); rest = rest.reshape(-1, 3)
    bools = [m for m in arm.modifiers if m.type == 'BOOLEAN']
    for m in bools: m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = arm.evaluated_get(dg); em = ev.to_mesh()
    posed = np.empty(len(em.vertices) * 3); em.vertices.foreach_get("co", posed); posed = posed.reshape(-1, 3); ev.to_mesh_clear()
    for m in bools: m.show_viewport = True
    Mf = np.array(fr.matrix_world.inverted() @ arm.matrix_world)
    pw = posed @ Mf[:3, :3].T + Mf[:3, 3]                       # posed verts in window space
    # bruise centre: on the skin over the needle entry, a little toward the window centre
    c_w = np.array((0.022, 0.002, 0.0))
    near = np.argsort(np.linalg.norm(pw[:, :2] - c_w[:2], axis=1) + 10 * (pw[:, 2] < -0.004))[:12]
    c_r = rest[near].mean(0)
    E = np.array((0.296, -0.006, 1.085)); Wr = np.array((0.374, -0.062, 0.885)); ax = (Wr - E) / np.linalg.norm(Wr - E)
    rel = rest - c_r; al = rel @ ax; perp = rel - al[:, None] * ax
    d = np.sqrt((al / 1.35) ** 2 + (np.linalg.norm(perp, axis=1)) ** 2)       # oval, longer along the arm
    attrf(me, "bz_d", d)
    # vein line on the skin (posed window space): distance in y from the vein path, and position along x
    vy = 0.0035 - 0.07 * pw[:, 0] + 0.0015 * np.sin(pw[:, 0] / 0.021)
    attrf(me, "vn_d", np.abs(pw[:, 1] - vy) + 10 * (pw[:, 2] < -0.01))
    attrf(me, "vn_x", pw[:, 0])
    return c_r

def skin_fx_material():
    src = open(WS + "look_world.py").read()
    body = src[src.index("def skin_material"):src.index("def sky_world")]
    body = body.replace("    nrm = s.bump(h, .38, .00045)",
                        "    nrm = s.bump(s.f('MULTIPLY', h, s.f('SUBTRACT', 1., s.f('MULTIPLY', s.prop('egg'), .9))), .38, .00045)")
    inject = '''
    # ---- animated layers ----
    bd = s.attr("bz_d"); br = s.f("MAXIMUM", s.prop("bz_r"), 0.0005); ba = s.prop("bz_a"); bh = s.prop("bz_hue")
    en = s.noise(P, 70., 3, .6)
    dn = s.f("DIVIDE", s.f("ADD", bd, s.f("MULTIPLY", s.f("SUBTRACT", en, .5), s.f("MULTIPLY", br, .55))), br)
    core = s.mr(dn, 1.0, 0.25, 0, 1, True)
    blot2 = s.mr(s.noise(P, 34., 4, .62), .3, .72, .55, 1.)
    bm = s.f("MULTIPLY", s.f("MULTIPLY", core, blot2), ba)
    hue = s.f("DIVIDE", bh, 3.)
    bcol = s.ramp(hue, [(0., (*lin("#A3262A"), 1)), (.333, (*lin("#4A2350"), 1)), (.667, (*lin("#3A8C62"), 1)), (1., (*lin("#C8A640"), 1))])
    rim = s.f("MULTIPLY", s.mr(dn, 1.25, .7, 0, 1, True), s.f("SUBTRACT", 1., core))      # yellow-green halo as it ages
    c = s.mix(s.f("MULTIPLY", s.f("MULTIPLY", rim, ba), s.mr(bh, 1.5, 2.5, 0, .45, True)), c, lin("#A9A04A"))
    tint = s.ramp(hue, [(0., (.80, .22, .22, 1)), (.333, (.20, .07, .30, 1)), (.667, (.34, .70, .52, 1)), (1., (1., .82, .36, 1))])
    c = s.mix(bm, c, tint, "MULTIPLY")
    c = s.mix(s.f("MULTIPLY", bm, .45), c, bcol)
    fl = s.f("MULTIPLY", s.mr(bd, 0.015, 0.075, 1., 0., True), s.prop("flush"))
    c = s.mix(s.f("MULTIPLY", fl, .55), c, lin("#C2443C"))
    # swollen vein under the skin (S03): a bluish ridge plus a travelling pressure ring
    vb = s.f("MULTIPLY", s.mr(s.attr("vn_d"), 0.0015, 0.0065, 1., 0., True), s.prop("vbulge"))
    ring = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", s.attr("vn_x"), s.prop("vring"))), 0.0, 0.012, 1., 0., True)
    c = s.mix(s.f("MULTIPLY", vb, s.f("ADD", .35, s.f("MULTIPLY", ring, .35))), c, lin("#5E6FA8"))
    h = s.f("ADD", h, s.f("MULTIPLY", vb, s.f("ADD", 1.5, s.f("MULTIPLY", ring, 2.5))))
    nrm = s.bump(s.f('MULTIPLY', h, s.f('SUBTRACT', 1., s.f('MULTIPLY', s.prop('egg'), .9))), .38, .00045)
    # robin's eggshell (S12): smooth, faint chalky mottling
    egm = s.noise(P, 55., 4, .6)
    egc = s.mix(s.mr(egm, .35, .7, 0, 1, True), EGG_DK, EGG_LT)
    egc = s.mix(s.f("MULTIPLY", s.mr(s.noise(P, 420., 2, .5), .55, .75, 0, 1, True), .25), egc, lin("#C8ECE6"))
    eg = s.prop("egg")
    c = s.mix(eg, c, egc)
    rough = s.f("ADD", rough, s.f("MULTIPLY", s.f("SUBTRACT", .42, rough), eg))
'''
    body = body.replace("    sh = s.bsdf(col=c, rough=rough, nrm=nrm, sss=.55", inject + "    sh = s.bsdf(col=c, rough=rough, nrm=nrm, sss=.55")
    ns_ = {}
    exec(body, globals(), ns_)
    return ns_["skin_material"]()

def hair_fade():
    m = D.materials.get("ArmHair"); nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if any(n.label == "eggfade" for n in nt.nodes): return
    src = b.inputs["Alpha"].links[0].from_socket
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "VIEW_LAYER"; a.attribute_name = "egg"
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.; nt.links.new(a.outputs["Fac"], inv.inputs[1])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.label = "eggfade"; mu.use_clamp = True
    nt.links.new(src, mu.inputs[0]); nt.links.new(inv.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], b.inputs["Alpha"])

c_rest = bruise_attr()
skin_fx_material(); hair_fade()
for m in [m for m in D.materials if m.users == 0 and (m.name.endswith("_old") or "_old." in m.name)]: D.materials.remove(m)
print("skin_fx ok, bruise centre (rest)", tuple(round(x, 4) for x in c_rest))
