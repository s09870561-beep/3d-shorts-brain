# Cactus hero frame S02 f155: macro on the shaft where it leaves the rind; backward barbs in silhouette, peach outline on.
# exec after look_c.py, spine.py, barbs.py, hero_s01.py (the S01 world: pork hanging, spine, tweezers)

MACRO_SENSOR = 12.     # mm (vertical); smaller sensor keeps focus distance > focal length at ~2:1 magnification

def macro_cam(P, T, lens, foc, fst, roll=0.):
    cam(P, T, lens, foc=foc, fst=fst, roll=roll)
    cd = D.objects["Camera"].data; cd.sensor_height = MACRO_SENSOR; cd.sensor_width = MACRO_SENSOR * 9 / 16
    cd.clip_start = .001

def macro_lights(C):
    C = V(C)
    light("RIM_MACRO", "AREA", C + V((.05, .09, .035)), 1.0, kelvin(9000), .03, aim_at=C)
    light("KEY_MACRO", "AREA", C + V((-.07, -.06, .05)), .35, kelvin(4800), .05, aim_at=C)

def aim_mat(up, face):
    """Rotation whose local +Y = up and local +Z = face (toward the camera)."""
    y = V(up).normalized(); z = (V(face) - y * V(face).dot(y)).normalized(); x = y.cross(z)
    m = M.Identity(4)
    for i in range(3): m[i][0], m[i][1], m[i][2] = x[i], y[i], z[i]
    return m

def s02_hero():
    for n in ("POP_HALF_LB", "POP_HALF_LB_OUT"):
        D.objects[n].hide_render = True; D.objects[n].hide_viewport = True
    m = D.materials.get("BarbOutline")
    if m: m.name = "BarbOutline_old"
    build_barbs()
    pose_barbs(1., 1.)
    sc["barb_glow"] = 1.; sc["barb_sweep"] = .019                 # mid-sweep at f155
    for n in ("POP_HALF_LB", "POP_HALF_LB_OUT"):
        D.objects[n].hide_render = True
    for n in ("BARBS_HERO", "KEY_MACRO", "RIM_MACRO"):
        o = D.objects.get(n)
        if o: o.hide_render = False
    sp = D.objects["SPINE_HERO"]
    C = sp.matrix_world @ V((0, 0, .0135))                        # 6.5 mm above the rind on the shaft
    ax = (sp.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
    P = C + V((-.012, -.046, -.011))                              # lower and looking up: rind drops out, more sky behind the barbs
    macro_cam(P, C + ax * .0025, 32., foc=(C - P).length - .0018, fst=11., roll=-7.)
    macro_lights(C)
    # pale-blue pull arrow beside the shaft, pointing up (the direction you pull)
    ar = build_arrow("ARROW_PULL", length=.0040, width=.0008, head=.0017, headw=.0019, depth=.0005)
    side = (P - C); side.z = 0; side.normalize()
    left = ax.cross(side).normalized()
    ar.matrix_world = M.Translation(C - left * .0030 - ax * .0012 + side * .0018) @ aim_mat(ax, side)   # empty sky left of the shaft, on the focus plane
    sc["arrow_a"] = 1.
    return C

C = s02_hero()
sc.frame_set(155)
print("hero_s02 ok", tuple(round(x, 4) for x in C))
