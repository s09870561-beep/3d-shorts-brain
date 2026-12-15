# Cactus polish pass (2026-12-10, after preview_half_v1):
#   clear glossy tape (was frosted), studio-reflection steel for the tweezers (was near-black),
#   palm shine sweep + sparkles for S08 "gone" (was too subtle).
# exec into cactus_ns after set_hand / set_fix / anim_h; then call polish_all().

def swap_mat(old_name, new):
    """old_name like 'Tape_old': any 'Tape_old*' slot (mat_replace may have numbered it) gets the new material."""
    for o in D.objects:
        for sl in o.material_slots:
            if sl.material is not None and sl.material.name.startswith(old_name): sl.material = new
    for om in list(D.materials):
        if om.name.startswith(old_name) and om.users == 0: D.materials.remove(om)

def tape_material_v2():
    """Clear packing tape: nearly invisible body, crisp fresnel/coat reflections, faint edge."""
    s = NT(mat_replace("Tape")); P = s.tc("Object"); edge = s.attr("edge")
    nrm = s.bump(s.noise(P, 420., 2, .4), .012, .0001)                              # very faint film waviness, no frost
    body = s.bsdf(col=lin("#F3F6F8"), rough=.03, spec=1., coat=1., coatr=.006, nrm=nrm,
                  alpha=s.mr(edge, .8, 1.25, .02, .38, True))
    lw = s.n("ShaderNodeLayerWeight"); s.put(lw.inputs["Blend"], .12); s.put(lw.inputs["Normal"], nrm)
    gl = s.n("ShaderNodeBsdfGlossy"); s.put(gl.inputs["Color"], lin("#F6F8FA")); s.put(gl.inputs["Roughness"], .02); s.put(gl.inputs["Normal"], nrm)
    fac = s.f("MULTIPLY", lw.outputs["Fresnel"], .32)
    m = s.fin(s.mixs(fac, body, gl.outputs[0]), blend=True)
    m.use_backface_culling = False
    return m

def tweezers_material_v2():
    """Brushed steel that carries its own soft-box reflection: the non-camera world is a dim .32 grey, so real
    reflections alone read black at hand scale."""
    s = NT(mat_replace("Steel_Brushed")); P = s.tc("Object")
    brush = s.noise(s.mp(P, sc=(4000., 60., 4000.)), 1., 2, .5)
    rough = s.mr(brush, .3, .7, .18, .30)
    nrm = s.bump(s.noise(P, 2500., 2, .5), .05, .0002)
    sh = s.bsdf(col=lin("#C9CED5"), metal=1., rough=rough, nrm=nrm)
    sh.node.inputs["Anisotropic"].default_value = .5
    rz = s.sep(s.tc("Reflection"))[2]
    env = s.ramp(s.mr(rz, -1., 1.), [(0., (.04, .045, .05)), (.42, (.16, .18, .21)), (.55, (.55, .58, .62)),
                                       (.66, (1., 1., 1.)), (.80, (.92, .95, 1.)), (.93, (.30, .45, .66))])
    streak = s.mr(brush, .2, .8, .75, 1.)                                            # brushing breaks the soft-box up
    env = s.mix(1., env, streak, "MULTIPLY")
    m = s.fin(s.adds(sh, s.emis(env, .55)))
    return m

def hand_skin_material_v2():
    """hand_skin_material + a moving clean-skin shine band (props glint, glint_pos) along GLINT_DIR."""
    fr = palm_frame()
    d = (V(fr["F"]) * .8 + V(fr["A"]) * .6).normalized()
    s = NT(mat_replace("HandSkin"))
    P = s.tc("Object"); n1 = s.noise(P, 60., 3, .55); n2 = s.noise(P, 900., 3, .5); n3 = s.noise(P, 3000., 2, .5)
    c = s.mix(s.mr(n1, .3, .75), lin("#C98670"), lin("#D9A08A"))
    c = s.mix(s.f("MULTIPLY", s.mr(n2, .5, .75), .25), c, lin("#B8675A"))
    inf = s.f("MULTIPLY", s.attr("infl"), s.prop("inflame"))
    c = s.mix(s.f("MULTIPLY", s.mr(inf, .0, .7, 0, 1, True), .75), c, lin("#D4555A"))
    c = s.mix(s.f("MULTIPLY", s.mr(inf, .7, 1.3, 0, 1, True), .6), c, lin("#B02E38"))
    gl = s.prop("glint"); gp = s.prop("glint_pos")
    dist = s.f("ABSOLUTE", s.f("SUBTRACT", s.vf("DOT_PRODUCT", P, tuple(d)), gp))
    band = s.f("MULTIPLY", s.mr(dist, 0., .016, 1., 0., True), gl)                   # soft 3 cm band
    core = s.f("MULTIPLY", s.mr(dist, 0., .005, 1., 0., True), gl)                   # bright 1 cm core
    rough = s.f("SUBTRACT", s.mr(n2, 0, 1, .42, .56), s.f("MULTIPLY", band, .34))
    sh = s.bsdf(col=c, rough=rough, nrm=s.bump(s.f("ADD", n2, s.f("MULTIPLY", n3, .5)), .25, .0003),
                sss=1., sssr=.006, spec=s.f("ADD", .5, s.f("MULTIPLY", band, .5)), coat=s.f("MULTIPLY", band, 1.), coatr=.05, sheen=.2,
                ec=lin("#FFF1E6"), es=s.f("ADD", s.f("MULTIPLY", band, .10), s.f("MULTIPLY", core, .30)))
    sh.node.inputs["Subsurface Radius"].default_value = (1., .32, .17)
    bpy.app.driver_namespace["cactus_glint_dir"] = d
    return s.fin(sh)

def sparkle_material():
    s = NT(mat_replace("Sparkle"))
    m = s.fin(s.emis(lin("#FFF6E8"), 9.))
    return m

def build_sparkles(n=3):
    """Four-point star cards (stylised 'clean' ting); posed per frame by pose_sparkles in anim_h."""
    mat = sparkle_material()
    pts = [(0., 0., 0.)]
    for i in range(8):
        a = math.pi / 4 * i; r = 1. if i % 2 == 0 else .16
        pts.append((r * math.cos(a), r * math.sin(a), 0.))
    faces = [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)]
    for i in range(n):
        nm = "SPARKLE_%d" % i
        old = D.objects.get(nm)
        if old: D.objects.remove(old, do_unlink=True)
        o = mesh(nm, pts, faces, mat, "05_Props")
        o.hide_render = True; o.hide_viewport = True
        o.visible_shadow = False
    return mat

def polish_all():
    swap_mat("Tape_old", tape_material_v2())
    swap_mat("Steel_Brushed_old", tweezers_material_v2())
    swap_mat("HandSkin_old", hand_skin_material_v2())
    build_sparkles()
    sc = D.scenes[0]
    for k in ("glint", "glint_pos"): sc[k] = 0.
    print("polish ok")

def cactus_compositor(vig=.13, glow=.14, thr=1.6, disp=.0035):
    """Finishing pass (CLAUDE.md §5): fog glow on emissive pops/sparkles, micro dispersion, soft vignette,
    warm mids / cool shadows. 5.x group-based compositor (adapted from veins/common.py)."""
    scn = D.scenes[0]
    ng = D.node_groups.get("CMP_Cactus") or D.node_groups.new("CMP_Cactus", "CompositorNodeTree"); ng.nodes.clear()
    if not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree): ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, Lk = ng.nodes, ng.links.new
    def menu(sock, opts):
        for o in opts:
            try: sock.default_value = o; return o
            except Exception: pass
    rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare")
    menu(gl.inputs["Type"], ["Fog Glow", "FOG_GLOW", "Bloom"]); menu(gl.inputs["Quality"], ["High", "HIGH", "Medium"])
    gl.inputs["Threshold"].default_value = thr; gl.inputs["Strength"].default_value = glow
    try: gl.inputs["Size"].default_value = .55
    except Exception: pass
    ld = N.new("CompositorNodeLensdist"); ld.inputs["Distortion"].default_value = 0.; ld.inputs["Dispersion"].default_value = disp
    el = N.new("CompositorNodeEllipseMask"); el.inputs["Value"].default_value = 1.
    try: el.inputs["Size"].default_value = (.92, .95)
    except Exception: pass
    bl = N.new("CompositorNodeBlur")
    try: bl.inputs["Size"].default_value = (300, 300)
    except Exception: pass
    vg = N.new("ShaderNodeMix"); vg.data_type = "RGBA"; vg.blend_type = "MULTIPLY"; vg.inputs[0].default_value = vig
    cb = N.new("CompositorNodeColorBalance"); menu(cb.inputs["Type"], ["Lift/Gamma/Gain", "LIFT_GAMMA_GAIN"])
    for s_ in cb.inputs:
        if s_.type == "RGBA" and s_.name == "Lift": s_.default_value = (.985, .995, 1.03, 1)
        if s_.type == "RGBA" and s_.name == "Gamma": s_.default_value = (1.03, 1., .97, 1)
    go = N.new("NodeGroupOutput")
    Lk(rl.outputs["Image"], gl.inputs["Image"]); Lk(gl.outputs["Image"], ld.inputs["Image"]); Lk(ld.outputs["Image"], vg.inputs[6])
    Lk(el.outputs["Mask"], bl.inputs["Image"]); Lk(bl.outputs["Image"], vg.inputs[7])
    Lk(vg.outputs[2], cb.inputs["Image"]); Lk(cb.outputs["Image"], go.inputs[0])
    scn.compositing_node_group = ng
    try: scn.render.use_compositing = True
    except Exception: pass
    print("compositor ok")
