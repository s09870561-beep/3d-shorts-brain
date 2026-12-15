# v2 effects: light cards, sand grains, soft dust, scope glint, visibility, heat shimmer (exec inside v2_anim.py)
def mathn(N, L, op, a, b=None):
    x = N("ShaderNodeMath"); x.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if hasattr(v, "links"): L(v, x.inputs[i])
        else: x.inputs[i].default_value = v
    return x.outputs[0]

# ====================================================== LIGHT CARDS (only touch the chosen objects)
YM = [o for o in D.objects if o.name.startswith("YOU_") and o.type == "MESH"]
SM = [o for o in D.objects if o.type == "MESH" and (o.name.startswith("SNIPER_") or (o.name in col("04_Props").objects and "Default" not in o.name))]
def cardk(name, rng, fn, size, e, color, objs):
    o = card(name, (0, 0, 0), (0, 0, -1), size, e, color, objs); o.rotation_mode = "QUATERNION"; a, b = rng; fs = [f for f in CF if a - .5 <= f <= b + .5]; lo, ro, p = [], [], None
    for f in fs:
        L_, T_ = fn(f); q = (V(T_) - V(L_)).to_track_quat('-Z', 'Y')
        if p and p.dot(q) < 0: q = -q
        p = q; lo.append(V(L_)[:]); ro.append(q[:])
    key(o, "location", fs, lo); key(o, "rotation_quaternion", fs, ro); vis(o, [rng]); return o
camp = lambda f: CAMAT[round(f, 3)][0]; cs_ = lambda f, x, y, z: camp(f) + CAMAT[round(f, 3)][1] @ V((x, y, -z)); bp_ = lambda f: BUAT[round(f, 3)]
cardk("KEY_A", (1, 30), lambda f: (camp(f) + V((-.1, -.55, .45)), bp_(f)), .5, 3.0, (1, .86, .70), [bu])
cardk("FILL_SN", (1, 30), lambda f: ((SX + 3, -1.6, H + 1.4), (SX, 0, H + .3)), 1.2, 60, (1, .88, .74), SM)
cardk("KEY_B", (31, 64), lambda f: (cs_(f, -.7, .75, 1.1), bp_(f)), .9, 9, (1, .83, .62), [bu])
cardk("KEY_B2", (31, 64), lambda f: (cs_(f, .9, .1, 1.2), bp_(f)), .5, 2.2, (.65, .80, 1), [bu])
cardk("FILL_C", (65, 129), lambda f: ((1.5, -.9, .9), (.1, .05, .15)), .9, 24, (1, .87, .72), YM)
cardk("FILL_S10", (987, 1023), lambda f: ((1.35, 1.25, 1.45), HEAD1000 + V((0, 0, .02))), .9, 34, (1, .88, .76), YM)
cardk("FILL_S12", (1057, 1088), lambda f: ((2.42, -2.75, 2.6), (0, .8, 1.2)), 1.8, 130, (1, .90, .78), YM)
cardk("RIM_S12", (1057, 1088), lambda f: ((-1.5, 2.6, 2.3), (0, .8, 1.35)), .6, 700, (1, .78, .52), YM)
cardk("KEY_S12", (1057, 1088), lambda f: ((.72, -1.95, 1.95), (0, 0, 1.36)), .6, 18, (1, .86, .7), [bu])
cardk("RIM_S13", (1089, 1122), lambda f: (HEAD1105 + V((1.5, -.9, 1.0)), HEAD1105), .5, 55, (.72, .85, 1), YM)
cardk("EYE_S13", (1089, 1122), lambda f: (HEAD1105 + V((-1.5, .75, -.12)), HEAD1105 + V((0, 0, .06))), .7, 13, (1, .88, .76), [D.objects["YOU_head"]])

# ====================================================== SAND GRAINS (ballistic, constant topology so motion blur is real)
def gn_grains():
    g = D.node_groups.new("GN_Grains", "GeometryNodeTree"); I = g.interface
    I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ti = I.new_socket("T", in_out="INPUT", socket_type="NodeSocketFloat"); I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new; L = g.links.new; gi = N("NodeGroupInput"); go = N("NodeGroupOutput"); m = lambda op, a, b=None: mathn(N, L, op, a, b)
    def at(n, t):
        a = N("GeometryNodeInputNamedAttribute"); a.data_type = t; a.inputs["Name"].default_value = n; return next(o for o in a.outputs if o.enabled and o.name == "Attribute")
    def vs(a, s): x = N("ShaderNodeVectorMath"); x.operation = "SCALE"; L(a, x.inputs[0]); L(s, x.inputs["Scale"]); return x.outputs[0]
    def va(a, b): x = N("ShaderNodeVectorMath"); x.operation = "ADD"; L(a, x.inputs[0]); L(b, x.inputs[1]); return x.outputs[0]
    t0, tl, k, gr = (at(n, "FLOAT") for n in ("t0", "tl", "kd", "gr")); p0, v0, of = (at(n, "FLOAT_VECTOR") for n in ("p0", "v0", "off"))
    raw = m("SUBTRACT", gi.outputs["T"], t0); t = m("MINIMUM", m("MAXIMUM", raw, 0.0), tl); on = m("GREATER_THAN", raw, 0.0)
    dr = m("DIVIDE", m("SUBTRACT", 1.0, m("EXPONENT", m("MULTIPLY", m("MULTIPLY", k, t), -1.0))), k); fall = m("MULTIPLY", m("MULTIPLY", m("MULTIPLY", t, t), gr), -.5)
    cz = N("ShaderNodeCombineXYZ"); L(fall, cz.inputs[2]); pos = va(va(p0, vs(v0, dr)), va(cz.outputs[0], vs(of, on)))
    sp = N("GeometryNodeSetPosition"); L(gi.outputs["Geometry"], sp.inputs["Geometry"]); L(pos, sp.inputs["Position"]); L(sp.outputs[0], go.inputs[0]); return g, ti.identifier
GNG, TID = gn_grains()
gmat = D.materials.new("M_Grain2"); gmat.use_nodes = True; b_ = next(x for x in gmat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
b_.inputs["Base Color"].default_value = (.66, .48, .31, 1); b_.inputs["Roughness"].default_value = .8; b_.inputs["Emission Color"].default_value = (1, .74, .46, 1); b_.inputs["Emission Strength"].default_value = .16
def grains(name, G_, Tkeys, rng):
    """G_: list of (p0, v, t0, size, drag, gravity, floor); Tkeys: frame -> seconds (slow motion = fewer seconds per frame)"""
    oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); fc = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    r = random.Random(5); A_ = {k: [] for k in ("p0", "v0", "off", "t0", "tl", "kd", "gr")}; F = []
    for i, (p, v, t0, s, k, gr, fl) in enumerate(G_):
        tl = 50.0
        if gr > 0:
            t = 0.0
            while t < 4 and (t < .02 or p[2] + v[2] * (1 - math.exp(-k * t)) / k - .5 * gr * t * t > fl + s * .4): t += .004
            tl = t
        s3 = np.array([r.uniform(.6, 1.2) for _ in range(3)]); M3 = np.array(Quaternion((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized().to_matrix())
        for o in oc:
            for kk, vv in zip(("p0", "v0", "off", "t0", "tl", "kd", "gr"), (tuple(p), tuple(v), tuple(M3 @ (o * s3) * s), t0, tl, k, gr)): A_[kk].append(vv)
        F += [tuple(i * 6 + q for q in f_) for f_ in fc]
    me = D.meshes.new(name); me.from_pydata(A_["p0"], [], F)
    for k, v in A_.items():
        vec = hasattr(v[0], "__len__"); a = me.attributes.new(k, "FLOAT_VECTOR" if vec else "FLOAT", "POINT"); a.data.foreach_set("vector" if vec else "value", np.asarray(v, np.float32).ravel())
    me.materials.append(gmat); o = D.objects.new(name, me); col("05_FX").objects.link(o); md = o.modifiers.new("GR", "NODES"); md.node_group = GNG
    fs = sorted(Tkeys); key(o, f'modifiers["GR"].properties.inputs.{TID}.value', fs, [Tkeys[f] for f in fs]); vis(o, [rng]); o.visible_shadow = False; return o
rd = random.Random(11); U = rd.uniform; gz = lambda x, y: float(VG.G(x, y)); W_ = lambda x, y: (-y, x)      # soldier plan -> world
# S01A: grit hanging in the bullet's air
grains("GR_A", [((SX + U(2, 20), U(-.9, .9), H + U(.05, 1.1)), (U(-.1, .4), U(-.2, .2), U(-.05, .15)), -1, U(.0012, .004), .5, 0, None) for _ in range(420)], {1: 0, 30: 1.0}, (1, 30))
# S01C: sand trickles off the lifting heel
hx, hy = W_(VG.FOOT["R0"][0] - .07, VG.FOOT["R0"][1] + .005); hg = gz(hx, hy)
grains("GR_C", [((hx + U(-.045, .045), hy + U(-.05, .04), hg + U(.006, .030)), (U(-.08, .14), U(-.20, .05), U(0, .16)), .03 + .42 * rd.random() ** 1.5, U(.0008, .0025), 1.5, 9.8, hg - .006) for _ in range(340)], {65: -1.0, 95: 0, 125: 1.0}, (65, 129))
# S10: dust hanging in the light
grains("GR_10", [((U(-1.4, 2.0), U(-.9, 1.2), U(1.1, 2.2)), (U(-.02, .03), U(.04, .10), U(-.02, .02)), -1, U(.0005, .0014), .2, 0, None) for _ in range(300)], {987: 0, 1023: 1.2}, (987, 1023))
# S11: heel strike, then the sole slaps down
L1 = VG.FOOT["L1"]; G11 = []
for k in range(520):
    late = k > 170; a = U(0, 2 * math.pi); ex, ey = .085 * math.cos(a) * (1.6 if late else .5), .055 * math.sin(a); x, y = W_(L1[0] + (.06 if late else -.07) + ex, L1[1] + ey); s = .5 + .5 * abs(rd.gauss(0, 1))
    G11.append(((x, y, gz(x, y) + .004), ((-ey * 9 + U(-.3, .3)) * s, (ex * 7 + (.35 if late else .15) + U(-.35, .35)) * s, U(.25, 1.0) + 1.3 * (s - .5)), (.075 if late else 0) + U(0, .03), U(.0008, .0030) * (1.5 if rd.random() < .08 else 1), 1.8, 9.8, gz(x, y) - .004))
grains("GR_11", G11, {1024: -.6, 1042: 0, 1056.5: 14.5 / 30}, (1024, 1056))
# S12: dust hangs in slow motion; the shock lifts sand along the track when time snaps back
grains("GR_12a", [((U(-1.3, 1.4), U(-1.4, 1.6), U(.7, 2.1)), (U(-.05, .05), U(-.03, .08), U(-.03, .03)), -1, U(.0005, .0015), .2, 0, None) for _ in range(260)], {1057: 0, 1080: .10, 1088: .5}, (1057, 1088))
G12 = []
for _ in range(1500):
    x = U(-2.6, 1.9); y = rd.gauss(0, .16); s = abs(rd.gauss(0, 1))
    G12.append(((x, y, gz(x, y) + .003), (U(-.2, 1.1), (1 if y > 0 else -1) * U(.1, .9) * (.4 + .6 * s), U(.5, 1.6) + 1.1 * s), .004 + (x + 2.6) * .012 + U(0, .03), U(.0009, .0032), 2.2, 9.8, gz(x, y) - .004))
grains("GR_12b", G12, {1057: -1, 1080.6: -.001, 1081: .012, 1088.5: .262}, (1057, 1088))
# S13: the bang shakes dust off helmet, shoulders and pack
G13 = []
for _ in range(620):
    c, n = rd.choice(SH); G13.append(((c.x + U(-.02, .02), c.y + U(-.02, .02), c.z + .003), (n.x * .35 + U(-.28, .40), n.y * .35 + U(-.25, .25), U(.15, .75) + .35 * abs(rd.gauss(0, 1))), U(0, .05), U(.0005, .0017), 3.2, 9.8, 0.0))
grains("GR_13", G13, {1089: -.6, 1105: 0, 1122.5: 17.5 / 30}, (1089, 1122))

# ====================================================== SOFT DUST (bounded volumes)
def dustk(name, rng, seed, ns, locs, scales, dens):
    o = dustvol(name, (0, 0, 0), (1, 1, 1), 1.0, ns, seed); f = sorted(locs); key(o, "location", f, [locs[q] for q in f]); f = sorted(scales); key(o, "scale", f, [scales[q] for q in f])
    nt = o.data.materials[0].node_tree; f = sorted(dens); key(nt, 'nodes["DEN"].inputs[4].default_value', f, [dens[q] for q in f]); wi = [i.name for i in nt.nodes["NZ"].inputs].index("W")
    key(nt, f'nodes["NZ"].inputs[{wi}].default_value', [rng[0], rng[1]], [seed, seed + (rng[1] - rng[0]) * .012]); vis(o, [rng]); return o
dustk("DV_muzL", (1, 30), 2.0, 1.5, {1: (SX + 1.5, 1.45, H + .62), 30: (SX + 2.1, 1.9, H + .85)}, {1: (2.1, 1.35, .90), 30: (3.1, 2.0, 1.35)}, {1: 2.6, 30: 1.3})
dustk("DV_muzR", (1, 30), 7.0, 1.6, {1: (SX + 1.6, -1.6, H + .45), 30: (SX + 2.3, -2.0, H + .65)}, {1: (1.9, 1.1, .70), 30: (2.8, 1.6, 1.05)}, {1: 2.2, 30: 1.1})
dustk("DV_gnd", (1, 30), 5.0, 1.8, {1: (SX + 2.3, .2, H + .05)}, {1: (2.6, 2.4, .26), 30: (3.4, 3.0, .36)}, {1: 1.8, 30: 1.1})
lx, ly = W_(L1[0] + .04, L1[1])
dustk("DV_boot", (1042, 1056), 3.0, 2.2, {1042: (lx, ly, .03), 1056: (lx - .02, ly + .05, .075)}, {1042: (.10, .14, .04), 1046: (.30, .36, .10), 1056: (.46, .54, .17)}, {1042: 0, 1043: 12, 1047: 9, 1056: 2.5})
dustk("DV_track", (1081, 1088), 9.0, 2.4, {1081: (-.3, 0, .06), 1088: (.1, 0, .22)}, {1081: (2.4, .10, .03), 1084: (2.5, .20, .09), 1088: (2.6, .30, .15)}, {1081: 0, 1082: 1.1, 1085: .9, 1088: .45})
h_ = HEAD1105
dustk("DV_sh", (1105, 1122), 4.0, 2.4, {1105: (h_.x, h_.y - .08, h_.z - .02), 1122: (h_.x + .05, h_.y - .05, h_.z + .10)}, {1105: (.34, .30, .14), 1110: (.46, .42, .28), 1122: (.62, .55, .40)}, {1105: 0, 1106.5: 2.2, 1111: 1.1, 1122: .2})

# ====================================================== SCOPE GLINT on the far plateau
gm_, N, L = newmat("FX_Glint"); o_ = N("ShaderNodeOutputMaterial"); e_ = N("ShaderNodeEmission"); e_.inputs[0].default_value = (1, .95, .84, 1); tr = N("ShaderNodeBsdfTransparent"); ad_ = N("ShaderNodeAddShader"); tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0])
Mx = lambda op, a, b=None: mathn(N, L, op, a, b)
def gs(v, w): q = Mx("DIVIDE", v, w); return Mx("EXPONENT", Mx("MULTIPLY", Mx("MULTIPLY", q, q), -1.0))
x_, y_ = sp.outputs[0], sp.outputs[1]; rr = Mx("SQRT", Mx("ADD", Mx("MULTIPLY", x_, x_), Mx("MULTIPLY", y_, y_)))
tot = Mx("ADD", Mx("ADD", Mx("MULTIPLY", gs(rr, .07), 14.0), Mx("MULTIPLY", gs(rr, .30), .55)), Mx("ADD", Mx("MULTIPLY", Mx("MULTIPLY", gs(y_, .016), gs(x_, .42)), 5.0), Mx("MULTIPLY", Mx("MULTIPLY", gs(x_, .016), gs(y_, .26)), 3.0)))
L(tot, e_.inputs[1]); L(tr.outputs[0], ad_.inputs[0]); L(e_.outputs[0], ad_.inputs[1]); L(ad_.outputs[0], o_.inputs[0]); gm_.surface_render_method = "BLENDED"
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1); me = D.meshes.new("GLINT"); bm.to_mesh(me); bm.free(); me.materials.append(gm_)
GL = D.objects.new("GLINT", me); col("05_FX").objects.link(GL); GL.visible_shadow = False; GL.rotation_mode = "QUATERNION"
GP = {65: 0, 80: 0, 84: 26, 88: 14, 95: 20, 106: 30, 112: 22, 118: 62, 122: 40, 129: 46, 987: 20, 994: 26, 1001: 40, 1008: 46, 1015: 80, 1019: 108, 1023: 128}    # size in pixels
fs = [f for f in CF if 64.5 <= f < 129.5 or 986.5 <= f < 1023.5]; lo, ro, s3 = [], [], []
for f in fs:
    c, q, l = CAMAT[round(f, 3)]; dv = (V((SX + .3, 0, H + .45)) - c).normalized(); px = max(.01, kf(GP, f)) * (1 + .07 * math.sin(f * 1.1) * math.sin(f * .47)); s = px * (36 / l) * 60.0 / 1920 * 2.2; lo.append((c + dv * 60.0)[:]); ro.append(q[:]); s3.append((s, s, 1))
cc = [i for i in range(len(fs) - 1) if fs[i + 1] - fs[i] > 2]
key(GL, "location", fs, lo, const=cc); key(GL, "rotation_quaternion", fs, ro, const=cc); key(GL, "scale", fs, s3, const=cc); vis(GL, [(81, 129), (987, 1023)])

# ====================================================== what is visible when
for o in D.objects:
    if o.name.startswith("scat_"): vis(o, [(1, 30)] if o.location.x < -95 else [(31, 129), (987, 1122)])
vis(D.objects["SNIPER_ROOT"], [(1, 30)])
for n in ("PEBBLES", "FINE", "PATCH"): vis(D.objects[n], [(31, 129), (987, 1122)])
for o in [D.objects["EARTH_ROOT"], D.objects["PYRAMID"]] + list(D.objects["EARTH_ROOT"].children_recursive): o.hide_render = True
for o in D.objects["Sketchfab_model.001"].children_recursive: o.visible_shadow = False

# ====================================================== runway: sand plateau under the opening retreat (the real cliff edge would open a black void behind the bullet)
X, Y = np.meshgrid(np.arange(SX + 4.2, SX + 46, .07), np.concatenate([-np.geomspace(400, 11, 130), np.arange(-10.9, 11, .07)]), indexing="ij"); u = X - SX
wp = .5 * np.sin(u * .8 + np.sin(Y * .5)) + .25 * np.sin(u * 1.9 - Y * .9); ph = 2 * np.pi * (Y * .55 + u * .85 + wp * .5) / .42; am_ = np.clip(.45 + .6 * np.sin(u * .43 + 1.6 * np.sin(Y * .37)), .05, 1) * .020
ed_ = np.clip((u - 4.2) / 1.6, 0, 1); Z = H + .05 + ((.5 + .5 * np.sin(ph + .5 * np.sin(ph))) ** 1.3 * am_ + .05 * np.sin(u * .31) * np.sin(Y * .45)) - .30 * (1 - ed_) ** 2
nx, ny = X.shape; P = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(nx - 1)[:, None] * ny + np.arange(ny - 1)[None]; Fq = np.stack([i, i + ny, i + ny + 1, i + 1], -1).reshape(-1, 4)
me = D.meshes.new("RUNWAY"); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(Fq.size); me.loops.foreach_set("vertex_index", Fq.ravel().astype(np.int32)); me.polygons.add(len(Fq)); me.polygons.foreach_set("loop_start", np.arange(0, Fq.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(Fq), bool))
me.materials.append(D.materials["M_Sand"]); rw = D.objects.new("RUNWAY", me); col("01_Terrain").objects.link(rw); vis(rw, [(1, 30)])

# ====================================================== heat shimmer: compositor, far things only, S01B only
ng = sc.compositing_node_group; sc.view_layers[0].use_pass_z = True; N, L = ng.nodes.new, ng.links.new
rl = next(n for n in ng.nodes if n.type == "R_LAYERS"); gl = next(n for n in ng.nodes if n.type == "GLARE"); dsp = N("CompositorNodeDisplace"); ic = N("CompositorNodeImageCoordinates"); print("DISPLACE", [(i.name, i.type) for i in dsp.inputs], "COORD", [o.name for o in ic.outputs])
L(rl.outputs["Image"], ic.inputs[0]); ns = N("ShaderNodeTexNoise"); ns.name = "SHIM"; ns.noise_dimensions = "4D"; ns.inputs["Scale"].default_value = 1.0; ns.inputs["Detail"].default_value = 1.5
vm = N("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; vm.inputs[1].default_value = (14, 46, 1); L(next(o for o in ic.outputs if o.name in ("Uniform", "Normalized")), vm.inputs[0]); L(vm.outputs[0], ns.inputs["Vector"])
sb = N("ShaderNodeVectorMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = (.5, .5, .5); L(ns.outputs["Color"], sb.inputs[0])
dm = N("ShaderNodeMapRange"); dm.inputs[1].default_value = 9; dm.inputs[2].default_value = 24; L(rl.outputs["Depth"], dm.inputs[0])
am = N("ShaderNodeMath"); am.name = "SHIMAMT"; am.operation = "MULTIPLY"; er = N("CompositorNodeDilateErode"); er.name = "SHIMERODE"; er.inputs["Size"].default_value = -12; L(dm.outputs[0], er.inputs[0]); L(er.outputs[0], am.inputs[0]); rs = N("ShaderNodeMath"); rs.name = "SHIMRES"; rs.operation = "MULTIPLY"; rs.inputs[1].default_value = 1.0; sk = N("ShaderNodeVectorMath"); sk.operation = "SCALE"; L(sb.outputs[0], sk.inputs[0]); L(am.outputs[0], rs.inputs[0]); L(rs.outputs[0], sk.inputs["Scale"]); [setattr(dsp.inputs[q], "default_value", "Extend") for q in ("Extension X", "Extension Y")]
L(rl.outputs["Image"], dsp.inputs["Image"]); L(sk.outputs[0], next(i for i in dsp.inputs if i.name != "Image" and i.type == "VECTOR")); L(dsp.outputs[0], gl.inputs["Image"])
wi = [i.name for i in ns.inputs].index("W"); key(ng, f'nodes["SHIM"].inputs[{wi}].default_value', [1, 1122], [0, 1122 * .16]); key(ng, 'nodes["SHIMAMT"].inputs[1].default_value', [1, 32, 38, 64.4, 64.5], [0, 0, 7, 7, 0])
