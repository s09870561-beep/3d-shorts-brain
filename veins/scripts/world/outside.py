# Veins v2 animation: cotton ball, gloved hand (CC0 base-mesh hand rig), elbow fold, vessel clip for small windows.
# exec after anim_world.py + clot.py (same namespace).
COT_SIZE = 0.017
def cot_pos():
    x = 0.034; y = float(VY(np.array([x]))[0]) + 0.002
    return V((x, y, float(skin_h(x, y)[0]) + COT_SIZE * 0.32))

def cotton_setup():
    ob = D.objects.get("COTTON")
    if ob: return ob
    before = set(D.objects)
    bpy.ops.import_scene.gltf(filepath="D:/3d shorts/assets/sketchfab/veins/cotton_ball/gltf/scene.gltf")
    new = [o for o in D.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    dg = bpy.context.evaluated_depsgraph_get()
    allv = []
    for o in meshes:
        me = o.data; mw = o.matrix_world
        allv += [mw @ v.co for v in me.vertices]
    allv = np.array(allv); c = (allv.min(0) + allv.max(0)) / 2; size = (allv.max(0) - allv.min(0)).max()
    # merge into one mesh in its own centred space
    bm = bmesh.new()
    for o in meshes:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world); tm = D.meshes.new("tmp"); t.to_mesh(tm); t.free(); bm.from_mesh(tm); D.meshes.remove(tm)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-V(tuple(c)))
    bmesh.ops.scale(bm, verts=bm.verts, vec=(COT_SIZE / size,) * 3)
    me = D.meshes.new("COTTON"); bm.to_mesh(me); bm.free()
    mats = [s.material for o in meshes for s in o.material_slots if s.material]
    for m in mats[:1]: me.materials.append(m)
    for o in new: D.objects.remove(o, do_unlink=True)
    ob = D.objects.new("COTTON", me); link(ob, "05_Props"); to_frame(ob)
    for p in me.polygons: p.use_smooth = True
    m = me.materials[0] if me.materials else None
    if m:
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = .85
        for k_ in ("Emission Strength",): b.inputs[k_].default_value = 0.
        try: b.inputs["Subsurface Weight"].default_value = .3; b.inputs["Subsurface Radius"].default_value = (.004, .004, .004)
        except Exception: pass
    return ob

def glove_setup():
    H = D.objects.get("GHAND")
    if H is None:
        with D.libraries.load("D:/3d shorts/assets/human_base_meshes/hand_rig.blend") as (a, b): b.objects = ["HAND", "HAND_RIG"]
        for o in b.objects:
            o.name = "GHAND" if o.type == "MESH" else "GHAND_RIG"; D.collections["05_Props"].objects.link(o)
        H = D.objects["GHAND"]
    A = D.objects["GHAND_RIG"]; A.hide_render = True
    s = NT(mat_replace("Nitrile"))
    P = s.tc("Object"); n_ = s.noise(P, 300., 3, .5)
    sh = s.bsdf(col=lin("#3F86D8"), rough=s.mr(n_, .3, .7, .36, .48), spec=.45, sheen=.25, coat=.15, coatr=.3, nrm=s.bump(n_, .05, .0002))
    m = s.fin(sh); H.data.materials.clear(); H.data.materials.append(m)
    for p in H.data.polygons: p.use_smooth = True
    # scrub sleeve over the forearm end (clothing, procedural)
    hv = bpy.app.driver_namespace["vw_hand"]
    root = V(hv["root"]); wrist = V(hv["wrist"]); ax = (root - wrist).normalized()
    P0 = wrist + ax * 0.06
    pts = np.array([tuple(P0 + ax * (0.36 * t)) for t in np.linspace(0, 1, 20)])
    rad = np.array([0.036 + 0.008 * t for t in np.linspace(0, 1, 20)])
    ss_ = NT(mat_replace("Scrubs"))
    cl = ss_.noise(ss_.tc("Object"), 900., 2, .5)
    sh2 = ss_.bsdf(col=lin("#2E8C8A"), rough=.8, sheen=.6, nrm=ss_.bump(cl, .2, .0003))
    sm_ = ss_.fin(sh2)
    old = D.objects.get("GSLEEVE")
    if old: D.objects.remove(old, do_unlink=True)
    sl = tube("GSLEEVE", pts, rad, "05_Props", sm_, 40)
    sl.parent = A; sl.matrix_parent_inverse.identity()
    return H, A

def hand_frame():
    """hand-space frame: origin thumb tip, x = wrist->finger tips, y = palm->thumb"""
    hv = bpy.app.driver_namespace["vw_hand"]
    th, pm, wr, tp = V(hv["thumb"]), V(hv["palm"]), V(hv["wrist"]), V(hv["tip"])
    x = (tp - wr).normalized(); y = (th - pm); y = (y - x * y.dot(x)).normalized(); z = x.cross(y)
    Mx = M.Identity(4)
    for i in range(3): Mx[i][0], Mx[i][1], Mx[i][2], Mx[i][3] = x[i], y[i], z[i], th[i]
    return Mx

HF_INV = None
def place_hand(thumb_at, xdir, ydir, curl):
    """put the thumb tip at `thumb_at` (window space) with the hand axis along xdir, thumb along ydir"""
    global HF_INV
    if HF_INV is None: HF_INV = hand_frame().inverted()
    x = V(xdir).normalized(); y = V(ydir); y = (y - x * y.dot(x)).normalized(); z = x.cross(y)
    T = M.Identity(4)
    for i in range(3): T[i][0], T[i][1], T[i][2], T[i][3] = x[i], y[i], z[i], thumb_at[i]
    A = D.objects["GHAND_RIG"]
    A.matrix_world = FR.matrix_world @ T @ HF_INV
    for pb in A.pose.bones:
        if pb.name == "root": continue
        pb.rotation_mode = "XYZ"
        k = {"1": .8, "2": 1., "3": .7}[pb.name[-1]]
        pb.rotation_euler = (R(-curl * k), 0, 0)

# hand pose: thumb pad down on the cotton, fingers reaching across the arm and round its back
HX = V((1.0, 0.15, -0.25)); HY = V((0.1, -0.35, -1.0))
def hand_state(f):
    H = D.objects["GHAND"]; S_ = D.objects["GSLEEVE"]; C_ = D.objects["COTTON"]
    cp = cot_pos()
    away = V((0.02, 0.16, 0.14))
    # S07: nurse brings the cotton in, places it (544) and leaves; S09: comes back and presses (809) through S10
    if 524 <= f < 566:
        k = ss(f, 526, 541) * (1 - ss(f, 549, 564))
        on, a = True, 1 - k
        press = 0.
        cot_vis = f >= 528
        cot = (cp + away * a + V((0, 0, 0.002)) * (1 - ss(f, 541, 544))) if f < 544 else cp      # stays put once placed
    elif 788 <= f < 891:
        k = ss(f, 790, 806) * (1 - ss(f, 879, 890))
        on, a = True, 1 - k
        press = bump(f, 808, 810, 816) * .7 + .3 * ss(f, 809, 812) * (1 - ss(f, 876, 882))
        cot_vis = True
        cot = cp + away * a * (1. if f > 870 else 0.)
    else:
        on, a, press = False, 1., 0.
        cot_vis = (544 <= f < 656) or (740 <= f < 788)
        cot = cp
    H.hide_render = not on; H.hide_viewport = not on; S_.hide_render = not on; S_.hide_viewport = not on
    C_.hide_render = not cot_vis; C_.hide_viewport = not cot_vis
    squash = 1 - 0.28 * press
    C_.matrix_basis = M.Translation(cot - V((0, 0, COT_SIZE * 0.32 * (1 - squash)))) @ M.Diagonal((1 + .12 * press, 1 + .12 * press, squash, 1))
    if on:
        th = cot + V((0, 0, COT_SIZE * 0.30 * squash)) + away * a
        place_hand(th, HX, HY, 38 + 10 * press)

# elbow fold
def flex(f):
    if 560 <= f < 660:
        a = -6 * bump(f, 574, 577, 579)                              # anticipation
        a += 72 * ss(f, 578, 596) + damp(f - 596, 5., 8., 3.) * (f >= 596)
        a *= 1 - ss(f, 633, 655)
        return a
    if 770 <= f < 810: return 22 * bump(f, 773, 782, 800)           # S09: starts to fold, then stops
    return 0.
def flex_state(f):
    pb = D.objects["ARM_RIG"].pose.bones["fore1"]
    pb.rotation_euler = (R(flex(f)), R(-30), 0)

# small windows on a bent arm: hide vessel parts outside the opening
def vclip(f):
    w = win_open(f)
    return 0.0 if w > 0.95 else 0.045 * w + 0.004
def clip_shader():
    for mn in ("VeinGlass", "VeinInner"):
        m = D.materials[mn]; nt = m.node_tree
        if any(n.label == "vclip" for n in nt.nodes): continue
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "vrest"
        sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(at.outputs["Vector"], sx.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sx.outputs[0], ab.inputs[0])
        cp = nt.nodes.new("ShaderNodeAttribute"); cp.attribute_type = "VIEW_LAYER"; cp.attribute_name = "vclip"
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; nt.links.new(ab.outputs[0], lt.inputs[0]); nt.links.new(cp.outputs["Fac"], lt.inputs[1])
        off = nt.nodes.new("ShaderNodeMath"); off.operation = "LESS_THAN"; nt.links.new(cp.outputs["Fac"], off.inputs[0]); off.inputs[1].default_value = 0.0001
        keep = nt.nodes.new("ShaderNodeMath"); keep.operation = "MAXIMUM"; nt.links.new(lt.outputs[0], keep.inputs[0]); nt.links.new(off.outputs[0], keep.inputs[1])
        src = b.inputs["Alpha"].links[0].from_socket
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.label = "vclip"
        nt.links.new(src, mu.inputs[0]); nt.links.new(keep.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], b.inputs["Alpha"])
    if "vclip" not in sc: sc["vclip"] = 0.0
def clip_state(f):
    c = vclip(f); sc["vclip"] = c
    bent = flex(f) > 3
    for n_ in ("ARTERY", "NERVE"):
        o = D.objects[n_]
        if bent: o.hide_render = True; o.hide_viewport = True

def outside_setup():
    cotton_setup(); glove_setup(); clip_shader()
for fn in (flex_state, hand_state, clip_state):
    if fn.__name__ not in [e.__name__ for e in PRE]: PRE.append(fn)
