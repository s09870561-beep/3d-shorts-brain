# Veins v2: skin, cyan studio sky, studio lights, arm-view test camera.
# exec(open(r"D:\3d shorts\veins\scripts\world\look_world.py").read())
exec(open(r"D:\3d shorts\veins\scripts\world\common_w.py").read())
setup_scene()

SKY_TOP = lin("#22AED3"); SKY_MID = lin("#6CC7E8"); SKY_LOW = lin("#A8DDF2")

def skin_material():
    arm = D.objects["ARM"]; me = arm.data
    # rest-pose coordinates so procedural detail never swims when the rig bends
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co)
    attrf(me, "rest_co", co.reshape(-1, 3), "FLOAT_VECTOR")
    old = D.materials.get("Skin")
    if old: old.name = "Skin_old"
    s = NT("Skin")
    P = s.attr("rest_co", "Vector")
    # --- colour layers ---
    base = lin("#E3A080"); warm = lin("#D7826A"); pale = lin("#EDB596"); tan = lin("#BE7E60")
    blot = s.noise(P, 14., 4, .6)                       # large blotches (redness)
    mott = s.noise(P, 85., 5, .6)                       # medium mottling
    fine = s.noise(P, 420., 3, .5)                      # fine colour grain
    c = s.mix(s.mr(blot, .38, .68, 0, 1, True), base, warm)
    c = s.mix(s.f("MULTIPLY", s.mr(mott, .3, .7, 0, 1, True), .55), c, pale)
    c = s.mix(s.f("MULTIPLY", s.mr(fine, .35, .65), .25), c, tan)
    # sparse freckles / pigment spots
    fr = s.vor(P, 260., "F1", 1., "Distance"); frc = s.vor(P, 260., "F1", 1., "Color")
    spot = s.f("MULTIPLY", s.mr(fr, .06, .02), s.f("GREATER_THAN", s.rgb(frc)[0], .86))
    c = s.mix(s.f("MULTIPLY", spot, .55), c, lin("#B07A62"))
    # bruise slot (driven later by scene props + a mask attribute)
    # --- micro relief ---
    pores = s.vor(P, 2300., "F1", 1., "Distance")
    pore_h = s.mr(pores, 0.0, .45, -1, 0, True)
    # skin lines: two crossing families of thin creases
    d1 = s.mp(P, sc=(1., 1., 1.), rot=(0, R(35), R(20)))
    l1 = s.noise(s.mp(d1, sc=(260., 900., 900.)), 1., 2, .5)
    d2 = s.mp(P, rot=(R(-30), R(-40), 0))
    l2 = s.noise(s.mp(d2, sc=(260., 900., 900.)), 1., 2, .5)
    cr1 = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", l1, .5)), 0., .05, -1, 0, True)
    cr2 = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", l2, .5)), 0., .05, -1, 0, True)
    lines = s.f("MULTIPLY", s.f("ADD", cr1, cr2), .5)
    bumpy = s.noise(P, 160., 4, .6)
    h = s.f("ADD", s.f("ADD", s.f("MULTIPLY", pore_h, .55), s.f("MULTIPLY", lines, .8)), s.f("MULTIPLY", bumpy, .35))
    # sparse larger pores / follicles (where the arm hair grows from)
    fol = s.vor(P, 700., "F1", 1., "Distance")
    h = s.f("ADD", h, s.f("MULTIPLY", s.mr(fol, 0.0, .18, -1, 0, True), .5))
    nrm = s.bump(h, .38, .00045)
    # faint superficial veins under the skin: long, branching blue-green lines along the arm
    vw = s.noise(s.mp(P, sc=(55., 55., 11.)), 1., 3, .5, dist=.6)
    vline = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", vw, .5)), 0., .018, 1., 0., True)
    vmask = s.mr(s.noise(P, 6., 2, .5), .45, .62, 0., 1., True)
    c = s.mix(s.f("MULTIPLY", s.f("MULTIPLY", vline, vmask), .30), c, lin("#8A93A6"))
    # darken crease cavities a touch
    c = s.mix(s.f("MULTIPLY", s.f("ABSOLUTE", lines), .22), c, lin("#A8705D"))
    rough = s.mr(s.noise(P, 60., 3, .5), .3, .7, .38, .55)
    rough = s.f("ADD", rough, s.f("MULTIPLY", s.f("ABSOLUTE", pore_h), .12))
    sh = s.bsdf(col=c, rough=rough, nrm=nrm, sss=.55, sssr=.006, spec=.45, sheen=.12)
    b = sh.node
    b.inputs["Subsurface Radius"].default_value = (1.0, .38, .22)
    try: b.subsurface_method = "RANDOM_WALK_SKIN"
    except Exception: pass
    b.inputs["Sheen Roughness"].default_value = .45
    b.inputs["Sheen Tint"].default_value = (*lin("#F2D0C0"), 1)
    m = s.fin(sh)
    me.materials.clear(); me.materials.append(m)
    return m

def sky_world():
    old = D.worlds.get("SKY")
    if old: old.name = "SKY_old"
    w = NT("SKY", "WORLD")
    win = w.tc("Window")
    y = w.sep(win)[1]
    x = w.sep(win)[0]
    # vertical gradient + a soft radial lift behind the subject + faint cloud breakup (Zack-style studio sky)
    g = w.ramp(y, [(0., (*SKY_LOW, 1)), (.45, (*SKY_MID, 1)), (1., (*SKY_TOP, 1))])
    rad = w.vf("LENGTH", w.vf("SUBTRACT", w.comb(x, w.f("MULTIPLY", y, 1.6), 0), w.comb(.55, .9, 0)))
    lift = w.mr(rad, 0., .9, .12, 0., True)
    g = w.mix(lift, g, (1, 1, 1), "SCREEN")
    cloud = w.noise(w.comb(w.f("MULTIPLY", x, 1.0), w.f("MULTIPLY", y, 1.8), 0), 3.5, 6, .62)
    g = w.mix(w.f("MULTIPLY", w.mr(cloud, .35, .75, 0, 1, True), .07), g, (1, 1, 1), "SCREEN")
    camray = w.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
    bg_cam = w.n("ShaderNodeBackground"); w.put(bg_cam.inputs[0], g); w.put(bg_cam.inputs[1], 2 ** -EXPO)   # offsets the scene exposure: sky stays on Zack's cyan
    # light the arm with a soft sky dome: bright cool from above, warm bounce from below
    nz = w.sep(w.tc("Generated"))[2]
    dome = w.ramp(nz, [(0., (*lin("#B8A89C"), 1)), (.5, (*lin("#C9D6DE"), 1)), (1., (*lin("#9FCFEA"), 1))])
    bg_lit = w.n("ShaderNodeBackground"); w.put(bg_lit.inputs[0], dome); w.put(bg_lit.inputs[1], .32)
    mixw = w.mixs(camray, bg_lit.outputs[0], bg_cam.outputs[0])
    w.t.links.new(mixw, w.out.inputs[0])
    sc.world = w.m
    return w.m

def studio_lights():
    E = V((0.296, -0.006, 1.085))
    light("KEY", "AREA", E + V((-0.55, -0.75, 0.75)), 130., kelvin(5000), .9, aim_at=E)
    light("FILL", "AREA", E + V((0.9, -0.6, -0.2)), 14., kelvin(8000), 1.2, aim_at=E, shadow=False)
    light("RIM", "AREA", E + V((0.45, 0.7, 0.35)), 70., kelvin(9000), .5, aim_at=E)

skin_material(); sky_world(); studio_lights()
# arm-view test framing (S02/S11 voice): front of the arm, slight top-down, diagonal roll
E = V((0.296, -0.006, 1.085)); Wr = V((0.374, -0.062, 0.885))
tgt = E.lerp(Wr, .35) + V((0, -0.03, 0))
cam(tgt + V((0.10, -0.80, 0.14)), tgt + V((0.02, 0, -0.03)), 40, 0.80, 5.6, roll=-24)
print("look_world ok")
