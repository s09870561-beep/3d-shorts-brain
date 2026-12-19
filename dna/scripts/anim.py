"""Master animation for the DNA reel (S04-S12; S01-S03 stay in a1_opening.py).
exec in Blender after g1_thread, e1_pose, a1_opening, b4_cell, r1_ride are loaded into driver_namespace.
Re-runnable: each shot clears its own frame range first.
Sets: lawn (origin), micro cell (X=+3000), vessel (X=-3000), ride/space (path up to Z=8000)."""
import bpy, math, json, mathutils
V = mathutils.Vector; Q = mathutils.Quaternion; M3 = mathutils.Matrix

NS = bpy.app.driver_namespace
a1, g1, b4, r1 = NS["dna_a1"], NS["dna_g1"], NS["dna_b4"], NS["dna_r1"]
sc = bpy.context.scene
O = bpy.data.objects
TS = json.load(open(r"D:\3d shorts\dna\dna_timestamps.json"))
N = TS["N"]


# ---------------------------------------------------------------- helpers
def rig():
    return O["CAM_RIG_MASTER"], O["CAM_MAIN"]


def basis(fwd, up_hint):
    f = V(fwd).normalized(); u = V(up_hint)
    r = f.cross(u)
    if r.length < 1e-6:
        r = f.cross(V((0, 1, 0)) if abs(f.z) > 0.9 else V((0, 0, 1)))
    r.normalize(); up = r.cross(f).normalized()
    m = M3((r, up, -f)).transposed()
    return m.to_quaternion()


_last_q = {}


def cam_key(f, pos, target=None, lens=None, up=(0, 0, 1), quat=None, interp="BEZIER", roll=0.0):
    rg, cam = rig()
    rg.rotation_mode = "QUATERNION"
    q = quat if quat is not None else basis(V(target) - V(pos), up)
    if roll:
        q = q @ Q((0, 0, 1), math.radians(roll))
    prev = _last_q.get("q")
    if prev is not None and prev.dot(q) < 0:
        q = -q
    _last_q["q"] = q.copy()
    rg.location = pos; rg.rotation_quaternion = q
    rg.keyframe_insert("location", frame=f); rg.keyframe_insert("rotation_quaternion", frame=f)
    if lens is not None:
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    for fc in a1["fcurves"](rg) + a1["fcurves"](cam.data):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == f:
                kp.interpolation = interp


def key_prop(idb, path, f, value, interp="CONSTANT"):
    """path like '["space"]' or 'energy'"""
    if path.startswith('["'):
        idb[path[2:-2]] = value
    else:
        setattr(idb, path, value)
    idb.keyframe_insert(path, frame=f)
    for fc in a1["fcurves"](idb):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) == f:
                    kp.interpolation = interp


def mod_key(ob, sock, f, value, interp="BEZIER"):
    md = ob.modifiers["DNA"]
    path, ident = g1["socket_path"](md, sock)
    getattr(md.properties.inputs, ident).value = value
    ob.keyframe_insert(path, frame=f)
    for fc in a1["fcurves"](ob):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) == f:
                    kp.interpolation = interp


def clear(idb, f0, f1, prefix=None):
    for fc in a1["fcurves"](idb):
        if prefix and not fc.data_path.startswith(prefix):
            continue
        for kp in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]:
            fc.keyframe_points.remove(kp)


def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def pchip(knots, f):
    """monotone piecewise-cubic through (frame, value) knots"""
    xs = [k[0] for k in knots]; ys = [k[1] for k in knots]
    if f <= xs[0]: return ys[0]
    if f >= xs[-1]: return ys[-1]
    n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n; m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = max(j for j in range(n - 1) if xs[j] <= f)
    t = (f - xs[i]) / h[i]
    h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
    return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]


# ---------------------------------------------------------------- FX card (hides set swaps)
def fx_card():
    rg, cam = rig()
    ob = O.get("FX_CARD")
    if ob is None:
        me = bpy.data.meshes.new("FX_CARD"); h = 1.0
        me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
        ob = bpy.data.objects.new("FX_CARD", me); bpy.data.collections["07_Camera"].objects.link(ob)
        m = bpy.data.materials.new("M_FX_CARD"); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        def attr(n):
            a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "VIEW_LAYER"; a.attribute_name = n; return a
        cc = nt.nodes.new("ShaderNodeCombineColor")
        for i, n in enumerate(("fx_r", "fx_g", "fx_b")):
            nt.links.new(attr(n).outputs["Fac"], cc.inputs[i])
        # texture the card (no flat colour frames): noise -0.25..+0.1 brightness over the tint
        tcn = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 6
        nt.links.new(tcn.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.7; mr.inputs["To Max"].default_value = 1.1
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
        nt.links.new(cc.outputs[0], mul.inputs["A"]); nt.links.new(mr.outputs["Result"], mul.inputs["B"])
        nt.links.new(mul.outputs["Result"], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
        nt.links.new(attr("fx_a").outputs["Fac"], mx.inputs["Fac"])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
        ob.data.materials.append(m)
        ob.visible_shadow = False
    ob.parent = cam; ob.location = (0, 0, -0.02); ob.scale = (0.05, 0.05, 1)
    for k, v in (("fx_r", 0.8), ("fx_g", 0.55), ("fx_b", 0.45), ("fx_a", 0.0)):
        if k not in sc: sc[k] = v
    return ob


def fx(f, a, col=None, interp="BEZIER"):
    if col:
        for k, v in zip(("fx_r", "fx_g", "fx_b"), col):
            key_prop(sc, f'["{k}"]', f, v, "CONSTANT")
    key_prop(sc, '["fx_a"]', f, a, interp)


# ---------------------------------------------------------------- world / light state per set
STATE = {  # space, lab, dna_colour, sun_lawn, sun_space, fill_space, clip_end
    "lawn":   (0.0, 0.0, 0.0, 2.6, 0.0, 0.0, 900.0),
    "micro":  (0.0, 1.0, 1.0, 0.0, 0.0, 0.0, 120.0),
    "vessel": (0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 120.0),
    "sky":    (0.0, 0.0, 0.0, 2.6, 0.0, 0.0, 12000.0),
    "space":  (1.0, 0.0, 0.35, 0.0, 4.0, 1.6, 12000.0),
}


def set_state(f, name):
    s = STATE[name]
    rg, cam = rig()
    key_prop(sc, '["space"]', f, s[0]); key_prop(sc, '["lab"]', f, s[1]); key_prop(sc, '["dna_colour"]', f, s[2])
    key_prop(O["SUN_lawn"].data, "energy", f, s[3]); key_prop(O["SUN_space"].data, "energy", f, s[4])
    key_prop(O["FILL_space"].data, "energy", f, s[5]); key_prop(cam.data, "clip_end", f, s[6])


def blend_space(f0, f1, a, b):
    """ramp world 'space' from a to b between f0 and f1 (sky -> stars)"""
    key_prop(sc, '["space"]', f0, a, "LINEAR"); key_prop(sc, '["space"]', f1, b, "CONSTANT")


def speck():
    """glowing speck that lands in the nucleus on 'speck' (f187): emissive bead + small point light, flash then settle"""
    import bmesh
    P = b4["P_N"]
    ob = O.get("SPECK")
    if ob is None:
        me = bpy.data.meshes.new("SPECK"); bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.16); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        ob = bpy.data.objects.new("SPECK", me); bpy.data.collections["09_Micro"].objects.link(ob)
        m = bpy.data.materials.new("M_Speck"); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (0.1, 0.4, 0.9, 1); b.inputs["Emission Color"].default_value = (0.35, 0.75, 1.0, 1)
        me.materials.append(m)
    ob.location = P; ob.visible_shadow = False
    b = next(n for n in ob.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nt = ob.data.materials[0].node_tree; clear(nt, 0, N)
    for f, e in ((1, 0.0), (184, 0.0), (187, 30.0), (192, 8.0), (210, 6.0)):
        b.inputs["Emission Strength"].default_value = e; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    clear(ob, 0, N, "scale")
    for f, s in ((1, 0.01), (184, 0.01), (187, 1.5), (190, 0.9), (194, 1.0)):
        ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f)
    ld = bpy.data.lights.get("SPECK_LIGHT") or bpy.data.lights.new("SPECK_LIGHT", "POINT")
    ld.color = (0.5, 0.8, 1.0); ld.shadow_soft_size = 0.1
    lo = O.get("SPECK_LIGHT") or bpy.data.objects.new("SPECK_LIGHT", ld)
    if lo.name not in bpy.data.collections["09_Micro"].objects:
        bpy.data.collections["09_Micro"].objects.link(lo)
    lo.location = P + V((0, -0.3, 0.4))
    clear(ld, 0, N)
    for f, e in ((1, 0.0), (184, 0.0), (187, 400.0), (194, 120.0)):
        ld.energy = e; ld.keyframe_insert("energy", frame=f)


# ---------------------------------------------------------------- S04 dive into the cell (104-210)
def s04():
    rg, cam = rig()
    clear(rg, 104, 210); clear(cam.data, 104, 210)
    tip = V(sc["fingertip"])
    # f104 starts from the S03 hold; dive at the fingertip while the thread rewinds into it
    _last_q.clear()
    cam_key(104, V((0.80, -1.85, 0.42)), V((-0.10, 0, 1.60)), 24, interp="EXPO")
    cam_key(121, tip + V((0.004, -0.035, 0.0)), tip + V((0, 0.02, 0)), 85, interp="CONSTANT")
    a1["ease"](rg, 104, "expo_in")
    t1 = O["THREAD_S01"]
    clear(t1, 100, 130)
    mod_key(t1, "Trim End", 104, 1.0, "EXPO"); mod_key(t1, "Trim End", 120, 0.0, "CONSTANT")
    # short textured skin whoosh hides the swap to the cell set (v1: 11 flat frames)
    fx(117, 0.0, (0.85, 0.55, 0.45)); fx(120, 1.0); fx(122, 1.0); fx(125, 0.0)
    set_state(1, "lawn"); set_state(122, "micro")
    # micro: enter behind the thread start, glide along it, then swing to a 3/4 view of the whole thread
    P, S = b4["P_N"], b4["START"]
    u = (P - S).normalized()
    cam_key(122, S - u * 2.0 + V((0.6, 0, 0.5)), S + u * 6.0, 35, interp="BEZIER")
    cam_key(140, P + V((-3.8, -10.5, 8.2)), P + V((-2.0, -2.2, 2.2)), 35, interp="BEZIER")
    cam_key(162, P + V((-2.4, -11.6, 7.8)), P + V((-1.2, -1.6, 1.6)), 35, interp="BEZIER")
    cam_key(186, P + V((-0.8, -8.0, 6.2)), P + V((-0.2, -0.4, 0.6)), 40, interp="BEZIER")
    cam_key(210, P + V((-0.45, -4.6, 3.6)), P + V((-0.05, -0.1, 0.3)), 40, interp="CONSTANT")
    speck()
    # thread super-coils: spring 166-176, ball 176-184, shrinks to a speck landing f187 (2 f overshoot)
    t4 = O["THREAD_S04"]; kb = t4.data.shape_keys.key_blocks
    for k in ("spring", "ball"):
        clear(t4.data.shape_keys, 0, N)
    for f, sv, bv in ((1, 0, 0), (166, 0, 0), (176, 1, 0), (184, 0, 1)):
        kb["spring"].value = sv; kb["ball"].value = bv
        kb["spring"].keyframe_insert("value", frame=f); kb["ball"].keyframe_insert("value", frame=f)
    clear(t4, 0, N, "scale")
    for f, s in ((1, 1.0), (180, 1.0), (186, 0.07), (188, 0.095), (191, 0.085)):
        t4.scale = (s, s, s); t4.keyframe_insert("scale", frame=f)
    set_state(211, "lawn")


# ---------------------------------------------------------------- ride (S08 launch .. S12 reel back)
RIDE = {"cam": [(556, 18), (562, 330), (574, 900), (583, 1350), (608, 2550), (631, 3650), (656, 4850),
                (681, 6050), (709, 7400), (760, 9200), (786, 9330)],
        "lead": 11.0}
CUES = [583, 608, 631, 656, 681]
SIDES = [(1, 0, 0), (-1, 0, 0), (1, 0, 0), (-1, 0, 0), (1, 0, 0)]


def ride_s(f):
    return pchip(RIDE["cam"], f)


def up_hint(s):
    # climbing: screen-up points to -Y (towards where the path bends); near the end world Z is up
    w = smooth((s - 7300) / 1500)
    return (V((0, -1, 0)) * (1 - w) + V((0, 0, 1)) * w).normalized()


def ride():
    rg, cam = rig()
    L = NS["dna_ride"]["cum"][-1]
    rope = O["THREAD_RIDE"]
    clear(rope, 542, 1029, "modifiers")
    # planets at the camera position of each cue
    r1["planets"]([ride_s(f) for f in CUES], SIDES)
    bodies = [O[b[0]] for b in r1["BODIES"]]
    # S08 launch f542-556: tip from the braid (s~3) shoots up
    for f in range(542, 557):
        t = (f - 542) / 14.0
        mod_key(rope, "Trim End", f, (2.9 + (ride_s(556) + RIDE["lead"] - 2.9) * t ** 2.2) / L, "LINEAR")
    clear(rg, 556, 845); clear(cam.data, 556, 845)
    _last_q.clear()
    for f in range(556, 787):
        s = ride_s(f)
        p, d = r1["at"](s)
        tip_s = min(L, s + RIDE["lead"] * (1.0 if f < 740 else max(0.0, 1 - (f - 740) / 46)))
        side = V((1.0, 0, 0)); side = (side - d * side.dot(d)).normalized()
        upv = up_hint(s)
        k = smooth((f - 556) / 10.0)          # offset grows after the launch so the rope sits in frame, not on the lens
        pos = p + side * (1.4 + 1.6 * k) + upv * (0.5 + 0.7 * k) - d * (2.0 + 1.0 * k)
        tgt = r1["at"](tip_s + 25)[0]
        # whip toward each body around its cue: slow turn in, fast turn away (never stare at the night side)
        for cf, b in zip(CUES, bodies):
            sg = 8.0 if f <= cf else 4.0
            w = math.exp(-((f - cf) / sg) ** 2) * 0.8
            if w > 0.01:
                tgt = tgt.lerp(b.matrix_world.translation, w)
        cam_key(f, pos, tgt, 24 if f < 709 else 24 + 26 * smooth((f - 709) / 77), up=upv, interp="LINEAR")
        mod_key(rope, "Trim End", f, tip_s / L, "LINEAR")
        mod_key(rope, "Trim Start", f, max(0.0, (s - 220) / L), "LINEAR")
    # world: sky until the clouds, stars from f574
    set_state(540, "sky"); blend_space(566, 574, 0.0, 1.0); set_state(575, "space")
    # planets exist only in space (hidden from the lawn sky), visible again on the way back down
    for b in bodies + [O["SATURN_RING"]]:
        clear(b, 0, N, "hide")
        for f, h in ((1, True), (574, False), (790, True), (1030, False), (1064, True)):
            b.hide_render = h; b.hide_viewport = h
            b.keyframe_insert("hide_render", frame=f); b.keyframe_insert("hide_viewport", frame=f)
    sun_tint()
    dust(L)
    # sunlight for the climb comes from below so the faces we see are lit; hero direction from ~f705 (Pluto side)
    sun = O["SUN_space"]; sun.hide_render = False; O["FILL_space"].hide_render = False
    clear(sun, 0, N, "rotation")
    hero = V((0.45, 0.70, -0.55)).normalized(); climb = V((0.35, 0.25, 0.90)).normalized()
    down = V((0.30, 0.30, -0.90)).normalized()
    for f, d in ((1, climb), (700, climb), (712, hero), (1030, hero), (1036, down)):
        sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sun.keyframe_insert("rotation_euler", frame=f)
    for fc in a1["fcurves"](sun):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER" if int(round(kp.co.x)) in (700, 1030) else "CONSTANT"
    # S10 settle: the end slips past, drifts; 85 mm, aim swings from the rope end toward Pluto by f823
    end_p = r1["at"](L)[0]
    pl = O["PLUTO"].matrix_world.translation.copy()
    mod_key(rope, "Trim End", 800, 1.0, "CONSTANT")
    mod_key(rope, "Taper Start", 700, 1.0, "BEZIER"); mod_key(rope, "Taper Start", 786, 0.93, "BEZIER")
    for f, off, w in ((800, (2.5, -11.0, 4.0), 0.0), (823, (1.5, -13.0, 2.0), 0.55), (845, (0.6, -12.2, 1.3), 0.5)):
        pos = end_p + V(off)
        dr = ((end_p - pos).normalized() * (1 - w) + (pl - pos).normalized() * w).normalized()
        cam_key(f, pos, pos + dr * 10.0, 85, interp="BEZIER")


def sun_tint():
    """the sun read as a pale disc: tint its emission orange and lower it (planets() rebuilds the material)"""
    m = bpy.data.materials["M_SUN_BODY"]; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if b.inputs["Emission Color"].is_linked and b.inputs["Emission Color"].links[0].from_node.bl_idname == "ShaderNodeMix":
        return
    src = b.inputs["Emission Color"].links[0].from_socket
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    mx.inputs["B"].default_value = (1.0, 0.42, 0.07, 1)
    nt.links.new(src, mx.inputs["A"]); nt.links.new(mx.outputs["Result"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 2.6


def dust(L):
    """speed streaks: ~2800 tiny glowing grains scattered 4-25 m around the space part of the path (motion blur streaks them)"""
    import random
    rnd = random.Random(7)
    ob = O.get("DUST")
    if ob is None:
        verts = []
        s = 1000.0
        while s < min(L - 60, 9300):
            p, d = r1["at"](s)
            a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(4.0, 25.0)
            e1v = d.orthogonal().normalized(); e2v = d.cross(e1v).normalized()
            verts.append(tuple(p + (e1v * math.cos(a) + e2v * math.sin(a)) * rr))
            s += rnd.uniform(1.5, 4.5)
        me = bpy.data.meshes.new("DUST"); me.from_pydata(verts, [], [])
        ob = bpy.data.objects.new("DUST", me)
        (bpy.data.collections.get("06_FX") or sc.collection).objects.link(ob)
        ng = bpy.data.node_groups.new("DUST_GN", "GeometryNodeTree"); ng.is_modifier = True
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
        ico = ng.nodes.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.05; ico.inputs["Subdivisions"].default_value = 1
        ip = ng.nodes.new("GeometryNodeInstanceOnPoints")
        ng.links.new(gi.outputs[0], ip.inputs["Points"]); ng.links.new(ico.outputs["Mesh"], ip.inputs["Instance"])
        rl = ng.nodes.new("GeometryNodeRealizeInstances"); ng.links.new(ip.outputs[0], rl.inputs[0])
        m = bpy.data.materials.new("M_Dust"); m.use_nodes = True
        bb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bb.inputs["Base Color"].default_value = (0.6, 0.7, 0.8, 1)
        bb.inputs["Emission Color"].default_value = (0.75, 0.85, 1.0, 1); bb.inputs["Emission Strength"].default_value = 6.0
        sm = ng.nodes.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = m
        ng.links.new(rl.outputs[0], sm.inputs["Geometry"]); ng.links.new(sm.outputs[0], go.inputs[0])
        md = ob.modifiers.new("Dust", "NODES"); md.node_group = ng
        ob.visible_shadow = False
    vis(ob, [(1, False), (574, True), (790, False)])


def s11():
    """side track; New Horizons glides in on its name f858 and settles into the hero framing by f985"""
    rg, cam = rig()
    c11 = O["CAM_S11"]
    q = c11.matrix_world.to_quaternion(); p = c11.matrix_world.translation.copy()
    cam_key(870, p + V((-1.6, -1.0, 0.4)), quat=q @ Q((0, 1, 0), math.radians(6)), lens=50, interp="BEZIER")
    cam_key(985, p, quat=q, lens=50, interp="BEZIER")
    cam_key(1029, p + V((0.5, 0.6, -0.1)), quat=q @ Q((0, 1, 0), math.radians(-2)), lens=50, interp="BEZIER")
    nh = O["NH_ROOT"]
    clear(nh, 0, N, "location")
    if "hero_loc" not in nh:
        nh["hero_loc"] = tuple(nh.location)
    h = V(nh["hero_loc"])
    # v2: enters from the right edge f846, in frame on "New Horizons" f858, glides into the hero framing by f985
    def at_screen(f, u, v, d):
        sc.frame_set(f)
        tr, br, bl, tl = [V(x) for x in cam.data.view_frame(scene=sc)]
        p = bl + (br - bl) * u + (tl - bl) * v
        return cam.matrix_world @ (p * (d / abs(p.z)))
    # stays below/right of the rope end, which sweeps right->left across the frame 858-985
    keys = [(846, at_screen(846, 1.0, 0.40, 24)), (858, at_screen(858, 0.78, 0.44, 20)),
            (900, at_screen(900, 0.80, 0.44, 16.5)), (940, at_screen(940, 0.86, 0.55, 15))]
    keys = [(1, keys[0][1])] + keys + [(985, h), (1029, h + V((-1.2, 1.6, 0.1)))]
    for f, p in keys:
        nh.location = p; nh.keyframe_insert("location", frame=f)


def s12():
    """the rope reels back at absurd speed; camera rides down the path and lands on the S01 framing (loop lock)"""
    rg, cam = rig()
    L = NS["dna_ride"]["cum"][-1]
    rope = O["THREAD_RIDE"]
    clear(rg, 1030, N); clear(cam.data, 1030, N)
    tip = V(sc["fingertip"])
    # v2: hesitate at Pluto, then ever faster; keeps ~1 s for the fall through the clouds and the landing
    knots = [(1030, L), (1035, L - 30), (1040, L - 400), (1046, 7000), (1052, 4000), (1057, 1500),
             (1061, 450), (1064, 200), (1066, 30), (1077, 0)]
    for f in range(1032, 1078):
        s_tip = max(0.0, pchip(knots, f))
        mod_key(rope, "Trim End", f, s_tip / L, "LINEAR")
        mod_key(rope, "Trim Start", f, max(0.0, (s_tip - 400) / L), "LINEAR")
        mod_key(rope, "Taper Start", f, 1.0, "CONSTANT")
        s_cam = s_tip - 6.0
        if f <= 1064:
            p, d = r1["at"](s_cam)
            side = V((1.0, 0, 0)); side = (side - d * side.dot(d)).normalized()
            w = smooth((s_cam - 7300) / 1500)          # screen-up: +Y low down (matches the overhead swoop), Z near Pluto
            upv = (V((0, 1, 0)) * (1 - w) + V((0, 0, 1)) * w).normalized()
            cam_key(f, p + side * 2.0 - d * 0.5, r1["at"](max(0.0, s_cam - 60))[0], 24, up=upv, interp="LINEAR")
    mod_key(rope, "Trim End", 1080, 0.0, "CONSTANT")
    # world: stars -> sky as we fall; white-out in the clouds hides the swap to the lawn
    set_state(1030, "space"); key_prop(sc, '["space"]', 1050, 1.0, "LINEAR"); key_prop(sc, '["space"]', 1062, 0.0, "CONSTANT")
    set_state(1063, "lawn")
    fx(1058, 0.0, (0.95, 0.97, 1.0)); fx(1061, 1.0); fx(1064, 1.0); fx(1067, 0.0)
    # out of the cloud 25 m above Eric looking straight down, swoop down and in to the fingertip
    cam_key(1066, tip + V((0.5, 0.3, 25.0)), tip, 24, up=(0, 1, 0), interp="BEZIER")
    cam_key(1071, tip + V((0.25, -0.9, 2.4)), tip, 35, interp="BEZIER")
    vel = (V((0.13, -0.85, 0.01)) - V((0.16, -1.15, 0.0))) / 36.0      # S01 linear creep per frame
    cam_key(1077, tip + V((0.02, -0.14, 0.02)), tip, 50, interp="BEZIER")
    # loop lock: copy f1's evaluated rig transform + lens exactly onto the last frame
    sc.frame_set(1)
    loc1 = rg.location.copy(); q1 = rg.rotation_quaternion.copy(); lens1 = cam.data.lens
    cam_key(1105, loc1 - vel * 24, quat=q1, lens=lens1, interp="LINEAR")
    cam_key(N, loc1, quat=q1, lens=lens1, interp="LINEAR")


# ---------------------------------------------------------------- S05-S08 (lawn burst, vessel, launch)
ROPE_REST = 3.6          # rope tip arc length above the head after the knot


def gn_key(ob, modname, sock, f, value, interp="BEZIER"):
    md = ob.modifiers[modname]
    it = next(i for i in md.node_group.interface.items_tree if getattr(i, "name", "") == sock and i.in_out == "INPUT")
    getattr(md.properties.inputs, it.identifier).value = value
    path = f'modifiers["{modname}"].properties.inputs.{it.identifier}.value'
    ob.keyframe_insert(path, frame=f)
    for fc in a1["fcurves"](ob):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) == f:
                    kp.interpolation = interp


def vis(ob, keys):
    """keys: [(frame, visible)]"""
    clear(ob, 0, N, "hide")
    for f, v in keys:
        ob.hide_render = not v; ob.hide_viewport = not v
        ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)


def orbit_pos(az_deg, r=4.4, h=1.1):
    a = math.radians(az_deg)
    return V((r * math.sin(a), -r * math.cos(a), h))


def s05():
    rg, cam = rig()
    clear(rg, 211, 305); clear(cam.data, 211, 305)
    # v2: closer (he reads), wider and faster orbit so the burst never sits still
    tgt = V((0.0, 0.0, 1.55))
    cam_key(211, orbit_pos(42, 2.6, 1.05), tgt, 28, interp="BEZIER")
    cam_key(229, orbit_pos(30, 3.0, 0.95), tgt + V((0, 0, 0.15)), 28, interp="BEZIER")
    cam_key(258, orbit_pos(8, 3.6, 0.85), tgt + V((0, 0, 0.45)), 28, interp="BEZIER")
    cam_key(286, orbit_pos(-14, 3.9, 0.85), tgt + V((0, 0, 0.75)), 28, interp="BEZIER")
    cam_key(305, orbit_pos(-20, 3.95, 0.85), tgt + V((0, 0, 0.80)), 28, interp="CONSTANT")
    bu = O["BURST"]
    for p in ("modifiers",):
        clear(bu, 0, N, p)
    gn_key(bu, "Burst", "Grow", 1, 0.0, "CONSTANT"); gn_key(bu, "Burst", "Grow", 228, 0.0, "EXPO")
    gn_key(bu, "Burst", "Grow", 248, 1.0, "BEZIER")
    for fc in a1["fcurves"](bu):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == 228: kp.easing = "EASE_OUT"
    gn_key(bu, "Burst", "Braid", 1, 0.0, "CONSTANT"); gn_key(bu, "Burst", "Braid", 238, 0.0); gn_key(bu, "Burst", "Braid", 272, 1.0)
    gn_key(bu, "Burst", "Fade", 1, 0.0, "CONSTANT"); gn_key(bu, "Burst", "Fade", 280, 0.0); gn_key(bu, "Burst", "Fade", 292, 1.0)
    vis(bu, [(1, False), (227, True), (294, False)])
    rope = O["THREAD_RIDE"]; L = NS["dna_ride"]["cum"][-1]
    for f, s, it in ((1, 0.0, "CONSTANT"), (270, 0.0, "BEZIER"), (284, ROPE_REST + 0.25, "BEZIER"),
                     (288, ROPE_REST - 0.08, "BEZIER"), (292, ROPE_REST, "CONSTANT")):
        mod_key(rope, "Trim End", f, s / L, it)
        mod_key(rope, "Trim Start", f, 0.0, "CONSTANT")


def s06_s07():
    rg, cam = rig()
    b6 = NS["dna_b6"]; C = b6["C"]
    clear(rg, 306, 479); clear(cam.data, 306, 479)
    # freeze 306-317 on the S05 end framing; the rope flickers
    fr = orbit_pos(-20, 3.95, 0.85); ft = V((0, 0, 2.35))
    cam_key(306, fr, ft, 28, interp="CONSTANT")
    cam_key(316, fr, ft, 28, interp="EXPO")
    rope = O["THREAD_RIDE"]
    vis(rope, [(1, True), (309, False), (310, True), (312, False), (314, True), (315, False), (316, True)])
    # quick textured red cover (v1: 8 flat frames)
    fx(316, 0.0, (0.75, 0.10, 0.08)); fx(318, 1.0); fx(320, 1.0); fx(323, 0.0)
    set_state(319, "vessel")
    # vessel: drift with the flow through a lane kept clear of cells; push towards the young cell from 372
    cam_key(319, C + V((-11.0, -0.45, 0.25)), C + V((0.0, 0.3, 0.0)), 35, interp="LINEAR")
    cam_key(372, C + V((-8.6, -0.40, 0.25)), C + V((0.0, 0.2, 0.0)), 35, interp="BEZIER")
    # 3/4 view from above so the donut hole reads; cell ~75 % of the width
    cam_key(398, C + V((-0.45, -1.35, 0.85)), C + V((0.0, 0.0, 0.02)), 40, interp="BEZIER")
    cam_key(440, C + V((-0.38, -1.28, 0.86)), C + V((0.0, 0.0, 0.02)), 40, interp="BEZIER")
    cam_key(470, C + V((-0.30, -1.20, 0.86)), C, 40, interp="BEZIER")
    cell, nuc = O["HERO_CELL"], O["HERO_NUCLEUS"]
    clear(cell, 0, N); clear(nuc, 0, N)
    # anticipation squeeze 407-409, pop on "throw" 411, squash/settle
    # bigger anticipation (wobble + squeeze 403-409), pop on "throw" 411, squash/overshoot/settle
    for f, s in ((1, (1, 1, 1)), (403, (1, 1, 1)), (405, (0.95, 0.95, 1.08)), (409, (1.2, 1.2, 0.72)), (411, (0.82, 0.82, 1.32)),
                 (414, (1.1, 1.1, 0.9)), (417, (0.97, 0.97, 1.03)), (421, (1, 1, 1))):
        cell.scale = s; cell.keyframe_insert("scale", frame=f)
    cast = cell.modifiers["Cast"]
    for f, v in ((1, 1.0), (413, 1.0), (432, 0.0)):
        cast.factor = v; cell.keyframe_insert('modifiers["Cast"].factor', frame=f)
    # nucleus shoots out towards the lens and up-left, tumbling, readable for ~12 frames before it leaves
    for f, p, r in ((1, (0.02, 0, 0.02), (0, 0, 0)), (409, (0.02, 0, 0.05), (0, 0, 0)), (411, (0.0, -0.18, 0.32), (0.5, 0.2, 0)),
                    (417, (-0.22, -0.55, 0.75), (1.8, 0.9, 0.4)), (426, (-0.55, -0.85, 1.25), (3.6, 1.8, 0.9))):
        nuc.location = p; nuc.rotation_euler = r
        nuc.keyframe_insert("location", frame=f); nuc.keyframe_insert("rotation_euler", frame=f)
    for fc in a1["fcurves"](nuc):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == 411: kp.interpolation = "EXPO"; kp.easing = "EASE_OUT"
    vis(nuc, [(1, True), (428, False)])
    # fill with oxygen on "oxygen" 453: bubbles fly in, cell turns deep red
    for ob in [o for o in O if o.name.startswith("O2_")]:
        clear(ob, 0, N)
        f0 = 447 + ob["delay"]; f1 = f0 + 11
        ob.location = ob["start"]; ob.scale = (1, 1, 1)
        ob.keyframe_insert("location", frame=int(f0)); ob.keyframe_insert("scale", frame=int(f0))
        ob.location = (0, 0, 0); ob.scale = (0.2, 0.2, 0.2)
        ob.keyframe_insert("location", frame=int(f1)); ob.keyframe_insert("scale", frame=int(f1))
        vis(ob, [(1, False), (int(f0), True), (int(f1) + 1, False)])
    m = bpy.data.materials["M_HeroCell"]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nt = m.node_tree
    clear(nt, 0, N)
    for f, col, a in ((1, (0.70, 0.30, 0.30, 1), 0.55), (452, (0.70, 0.30, 0.30, 1), 0.55), (472, (0.62, 0.06, 0.05, 1), 0.97)):
        b.inputs["Base Color"].default_value = col; b.inputs["Alpha"].default_value = a
        b.inputs["Base Color"].keyframe_insert("default_value", frame=f); b.inputs["Alpha"].keyframe_insert("default_value", frame=f)
    md = O["RBC_FLOW"].modifiers["Flow"]
    it = next(i for i in md.node_group.interface.items_tree if getattr(i, "name", "") == "Clear Radius")
    getattr(md.properties.inputs, it.identifier).value = 0.98
    it = next(i for i in md.node_group.interface.items_tree if getattr(i, "name", "") == "Clear Center")
    getattr(md.properties.inputs, it.identifier).value = (-0.22, -0.67, 0.43)
    for nm, v in (("Lane YZ", (0.0, -0.42, 0.25)), ("Lane Radius", 0.62)):
        it = next((i for i in md.node_group.interface.items_tree if getattr(i, "name", "") == nm), None)
        if it: getattr(md.properties.inputs, it.identifier).value = v


def s08():
    rg, cam = rig()
    b6 = NS["dna_b6"]; C = b6["C"]
    clear(rg, 480, 555); clear(cam.data, 480, 555)
    # pull back out through the vessel wall (the glass tube full of cells on the bright backdrop)
    cam_key(480, C + V((-0.15, -1.45, 0.28)), C, 50, interp="EXPO")
    cam_key(493, C + V((1.5, -8.5, 1.6)), C + V((1.0, 0, 0)), 30, interp="CONSTANT")
    for fc in a1["fcurves"](rg) + a1["fcurves"](cam.data):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == 480: kp.easing = "EASE_IN"
    fx(489, 0.0, (0.95, 0.95, 0.95)); fx(491, 1.0); fx(494, 1.0); fx(497, 0.0)
    set_state(494, "lawn")
    # low behind you, looking up at the rope; slow push in while it tightens, dips (anticipation), launches on 542
    cam_key(494, V((0.75, 3.4, 0.34)), V((-0.05, 0.0, 2.5)), 24, interp="BEZIER")
    cam_key(538, V((0.45, 2.35, 0.28)), V((-0.05, 0.0, 2.75)), 24, interp="BEZIER")
    shake = [(542, (0.0, 0.0, 0.0)), (543, (0.02, -0.01, 0.015)), (544, (-0.015, 0.012, -0.01)), (545, (0.01, 0.0, 0.008)), (546, (0, 0, 0))]
    for f, d in shake:
        t = (f - 538) / 17.0
        cam_key(f, V((0.45, 2.35, 0.28)) + V(d), V((-0.05, 0.0, 2.75 + 30 * t * t)) + V(d) * 10, 24, interp="BEZIER")
    cam_key(555, V((0.40, 2.2, 0.40)), V((-0.05, -0.3, 40.0)), 24, interp="BEZIER")
    rope = O["THREAD_RIDE"]; L = NS["dna_ride"]["cum"][-1]
    for f, s, it in ((520, ROPE_REST, "BEZIER"), (536, ROPE_REST + 0.6, "BEZIER"), (541, ROPE_REST + 0.35, "EXPO")):
        mod_key(rope, "Trim End", f, s / L, it)


def eric_loop():
    """hold the S03 pose through the reel, return to the f1 pose before the loop lands"""
    e1 = NS["dna_e1"]; a = e1["rig"]()
    names = list({fc.data_path.split('"')[1] for fc in a1["fcurves"](a) if fc.data_path.startswith("pose.bones")})
    clear(a, 104, N)
    sc.frame_set(1)
    e1["key"](1068, names); e1["key"](N, names)


REACT = [("spine_03_05", (0.0, 0.22, 0.97)), ("neck_06", (0.0, 0.10, 1.0)), ("head_07", (0.0, -0.30, 0.95)),
         ("upperarm_l_024", (0.80, -0.20, -0.35)), ("lowerarm_l_025", (0.75, -0.35, 0.35)), ("hand_l_026", (0.60, -0.30, 0.60))]


def eric_react():
    """S05: the threads burst out of him -> he leans back, free arm flies out (229-236); holds until the fall back"""
    e1 = NS["dna_e1"]; a = e1["rig"]()
    have = {fc.data_path.split('"')[1] for fc in a1["fcurves"](a) if fc.data_path.startswith("pose.bones")}
    R = [r[0] for r in REACT]
    clear(a, 200, 1060)
    sc.frame_set(228)
    names = sorted(have | set(R))
    e1["key"](228, names)
    extra = [n for n in R if n not in have]
    if extra:
        e1["key"](1068, extra); e1["key"](N, extra); e1["key"](1, extra)
    e1["pose"](REACT)
    e1["key"](236, names)
    # small overshoot then settle
    e1["key"](1040, names)
    return names


def set_visibility():
    """each heavy set renders only around its shots (EEVEE syncs every visible object every frame)"""
    def meshes(root):
        out, st = [], [root]
        while st:
            o = st.pop(); st += list(o.children)
            if o.type in ("MESH", "CURVE", "LIGHT"): out.append(o)
        return out
    micro = meshes(O["CELL_ROOT"]) + [O["THREAD_S04"], O["MICRO_KEY"], O["MICRO_RIM"]]
    vessel = [O[n] for n in ("VESSEL", "RBC_FLOW", "HERO_CELL", "VESSEL_KEY", "VESSEL_RIM")]
    space = [O[n] for n in ("PLUTO", "PLUTO_HAZE")] + meshes(O["NH_ROOT"])
    for o in micro: vis(o, [(1, False), (118, True), (212, False)])
    for o in vessel: vis(o, [(1, False), (314, True), (497, False)])
    vis(O["HERO_NUCLEUS"], [(1, False), (314, True), (430, False)])
    for o in space:
        if o.name in ("7399_05_rp_body_l", "7399_05_rp_body_r"):
            continue
        vis(o, [(1, False), (700, True), (1040, False)])
    lawn = [O[n] for n in ("Object_6", "GROUND")]
    for o in lawn: vis(o, [(1, True), (124, False), (209, True), (318, False), (492, True), (580, False), (1060, True)])


def build_all():
    rg, cam = rig()
    fx_card()
    s04(); s05(); s06_s07(); s08(); ride(); s11(); s12(); eric_loop(); eric_react()
    return "ok"
