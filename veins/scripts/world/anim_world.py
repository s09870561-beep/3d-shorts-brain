# Veins v2 animation core: every frame is a function of its number (state(f)). Frame numbers = SHOT_TABLE_v2.md.
# g = {"__name__": "vload"}; exec(open(WS+"nsload.py").read(), g); exec(open(WS+"anim_world.py").read(), g); g["state"](49)
import math
FR = D.objects["WIN_FRAME"]
INS_TOP, INS_BACK = 0.0281, insert_at_backwall()
EXIT = exit_point(); P_SKIN, ND = needle_axis()
ENTRY = P_SKIN + ND * INS_TOP
def vcen(x): return V(tuple(VPATH(np.array([x]))[0]))
NOUT_B = (EXIT - vcen(EXIT.x)).normalized()
NOUT_T = (ENTRY - vcen(ENTRY.x)).normalized()
FLOOR = -DEPTH
BEATS = [224] + [246 + 22 * k for k in range(9)] + [709 + 22 * k for k in range(2)] + [720 + 20 * k for k in range(4)]

def sm(x, a, b): return ss(x, a, b)
def bump(f, a, b, c):
    """0 -> 1 (a..b) -> 0 (b..c)"""
    return ss(f, a, b) * (1 - ss(f, b, c))
def damp(t, amp, period=6., decay=3.):
    return 0. if t < 0 else amp * math.exp(-t / decay) * math.cos(t * 2 * math.pi / period)
def pulse(f, beats=None):
    v = 0.
    for b in (beats or BEATS):
        t = f - b
        if 0 <= t < 2: v = max(v, t / 2)
        elif t >= 2: v = max(v, math.exp(-(t - 2) / 5.))
    return v

# ------------------------------------------------------------------ story clocks
def loop_tau(f):
    """S12 tail (1060-1076) replays the frames just before frame 1: tau <= 1"""
    return f - 1075 if f >= 1060 else None

def ins(f):
    """needle insertion depth along ND (m)"""
    lt = loop_tau(f)
    v0 = (0.0523 - INS_TOP) / 37. * 1.6
    if lt is not None: return INS_TOP + v0 * (lt - 1)
    if f <= 38: return lerp(INS_TOP, 0.0523, 1 - (1 - (f - 1) / 37.) ** 1.6)
    if f < 49: return lerp(0.0523, 0.0536, ss(f, 38, 48))
    if f < 110: return INS_BACK + damp(f - 49, 0.0006, 5., 2.)
    if f < 152: return lerp(INS_BACK, -0.095, ss(f, 110, 118))                  # flash-forward: the needle is long gone
    if f < 266: return lerp(-0.095, INS_BACK, ss(f, 152, 160))                 # rewind snaps it back in
    return lerp(INS_BACK, -0.095, ss(f, 268, 277) ** 1.5)                       # S04: out

def push_b(f):
    """back-wall tent (m along ND)"""
    lt = loop_tau(f)
    if lt is not None or f < 38: return 0.
    if f < 49: return 0.0016 * ss(f, 38, 48.5)
    if f < 268: return 0.0011 + damp(f - 49, 0.0005, 4., 2.5)
    return 0.0011 + (0.0003 - 0.0011) * ss(f, 268, 274) + damp(f - 274, 0.0003, 6., 3.)
def tear_b(f):
    lt = loop_tau(f)
    if lt is not None or f < 49: return 0.
    return 0.0007 * ss(f, 48.5, 51)
def tug_t(f):
    """top wall dragged up by the leaving needle, then snaps back"""
    if f < 268 or loop_tau(f) is not None: return 0.
    if f <= 272: return 0.0014 * ss(f, 268, 272)
    return damp(f - 272, 0.0014, 7., 2.4)
def holes(f):
    """(back hole radius, top hole radius) in m: what the shader cuts out"""
    if loop_tau(f) is not None: return 0., 0.
    hb = 0. if f < 49 else NR_ * (0.92 + 0.08 * ss(f, 49, 53))
    ht = NR_ * 0.92
    if f >= 270:
        hb = NR_ * (1.0 + 0.5 * ss(f, 274, 292)); ht = NR_ * (1.0 + 0.45 * ss(f, 274, 292))
    sh = clot_shut(f)
    hb *= (1 - 0.55 * sh); ht *= (1 - 0.7 * ss(f, 440, 520))
    return hb, ht

def clot_shut(f):
    """0 open, 1 sealed (S06 cinch); the tear (S08) reopens; S09 un-tears; the press keeps it shut"""
    if f < 436: return 0.
    if f < 681: return 0.6 * ss(f, 436, 492) + 0.4 * ss(f, 492, 497)
    if f < 740: return 1 - ss(f, 681, 686)
    if f < 759: return ss(f, 740, 758)
    return 1.

def g_back(f):
    """back-hole leak volume (0..~3.5)"""
    if f < 246 or loop_tau(f) is not None: return 0.
    def build(f_):
        g = .9 * ss(f_, 246, 252) + .0035 * (min(f_, 496) - 246)
        for b in BEATS:
            if 246 < b < 500: g += .17 * ss(f_, b, b + 6)
        g += .5 * ss(f_, 334, 420)                       # S05: it spreads
        return g
    G6 = build(500)
    if f < 500: return build(f)
    if f < 681: return G6
    if f < 740: return G6 + 1.3 * ss(f, 683, 700) + .9 * ss(f, 705, 738)     # S08 flood, bigger than S05
    if f < 759: return G6 + 2.2 * (1 - ss(f, 740, 758))                         # S09 rewind
    return G6
def g_top(f):
    if f < 300 or loop_tau(f) is not None: return 0.
    if f < 500: return .8 * ss(f, 302, 312) + .35 * ss(f, 312, 322) + .35 * ss(f, 334, 400)
    return 1.5

# ------------------------------------------------------------------ vein wall: tent, tear, tug, pinch, stretch
def vein_rest(ob):
    if "rest" not in ob:
        co = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", co); ob["rest"] = co.tolist()
    r_ = np.array(ob["rest"]).reshape(-1, 3)
    if "vrest" not in ob.data.attributes: attrf(ob.data, "vrest", r_, "FLOAT_VECTOR")
    return r_

def vein_deform(pb, tb, tt, pinch=0., stretch=0.):
    dd = np.array(ND); ex = np.array(EXIT); en = np.array(ENTRY)
    bx = np.cross(dd, [0, 0, 1.]); bx /= np.linalg.norm(bx); by = np.cross(dd, bx)
    for nm_ in ("VEIN", "VEIN_INNER"):
        ob = D.objects[nm_]; rest = vein_rest(ob); new = rest.copy()
        rel = rest - ex; along = rel @ dd; radial = rel - along[:, None] * dd; perp = np.linalg.norm(radial, axis=1) + 1e-9
        w = np.exp(-(perp / 0.0030) ** 2) * (along > -0.004)
        new += dd[None, :] * (pb * w)[:, None]
        if tb > 0:
            ang = np.arctan2(radial @ by, radial @ bx)
            lip = np.exp(-((perp - NR_) / 0.00045) ** 2) * (np.abs(along) < 0.002)
            rag = 0.55 + 0.45 * np.abs(np.sin(3 * ang + 0.9)) + 0.25 * np.sin(7 * ang)
            new += dd[None, :] * (tb * lip * rag)[:, None] + (radial / perp[:, None]) * (0.15 * tb * lip)[:, None]
        if abs(tt) > 1e-6:
            relt = rest - en; al_t = relt @ dd; rad_t = np.linalg.norm(relt - al_t[:, None] * dd, axis=1)
            wt = np.exp(-(rad_t / 0.0034) ** 2) * (al_t < 0.004)
            new -= dd[None, :] * (tt * wt)[:, None]
        if pinch > 0 or stretch != 0:
            c = VPATH(rest[:, 0]); off = rest - c
            if pinch > 0:
                wp = np.exp(-((rest[:, 0] - 0.004) / 0.016) ** 2) * pinch
                off[:, 2] *= (1 - 0.72 * wp); off[:, 1] *= (1 + 0.30 * wp)
                c = c.copy(); c[:, 2] -= 0.0016 * wp; c[:, 1] += 0.0012 * wp * np.sin((rest[:, 0] - 0.004) / 0.008)
            new_x = rest[:, 0] + stretch * 0.0025 * np.tanh((rest[:, 0] - EXIT.x) / 0.006)
            base = np.stack([new_x, c[:, 1], c[:, 2]], -1)
            if pinch > 0 or stretch != 0:
                delta = new - rest
                new = base + off + delta
        ob.data.vertices.foreach_set("co", new.ravel().astype(np.float32)); ob.data.update()

def hole_shader():
    """cut the punctures out of both wall layers (rest-space distance), with a dark torn rim"""
    for mn in ("VeinGlass", "VeinInner"):
        m = D.materials[mn]; nt = m.node_tree
        if any(n.label == "holecut" for n in nt.nodes): continue
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "vrest"
        mins = None; rims = None
        for P_, prop in ((EXIT, "hb_r"), (ENTRY, "ht_r")):
            if prop not in sc: sc[prop] = 0.0
            dist = nt.nodes.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"
            nt.links.new(at.outputs["Vector"], dist.inputs[0]); dist.inputs[1].default_value = tuple(P_)
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2500.; nt.links.new(at.outputs["Vector"], nz.inputs["Vector"])
            rp = nt.nodes.new("ShaderNodeAttribute"); rp.attribute_type = "VIEW_LAYER"; rp.attribute_name = prop
            jag = nt.nodes.new("ShaderNodeMath"); jag.operation = "MULTIPLY_ADD"
            nt.links.new(nz.outputs[0], jag.inputs[0]); jag.inputs[1].default_value = 0.00045; nt.links.new(rp.outputs["Fac"], jag.inputs[2])
            sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; nt.links.new(jag.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = 0.000225
            gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; nt.links.new(dist.outputs["Value"], gt.inputs[0]); nt.links.new(sub.outputs[0], gt.inputs[1])
            # rim: within 0.5 mm outside the hole edge (only when the hole exists)
            rim = nt.nodes.new("ShaderNodeMapRange"); rim.interpolation_type = "SMOOTHSTEP"
            nt.links.new(dist.outputs["Value"], rim.inputs[0]); nt.links.new(sub.outputs[0], rim.inputs[1])
            add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; nt.links.new(sub.outputs[0], add.inputs[0]); add.inputs[1].default_value = 0.0005
            nt.links.new(add.outputs[0], rim.inputs[2]); rim.inputs[3].default_value = 1.; rim.inputs[4].default_value = 0.
            on = nt.nodes.new("ShaderNodeMath"); on.operation = "GREATER_THAN"; nt.links.new(rp.outputs["Fac"], on.inputs[0]); on.inputs[1].default_value = 0.0001
            rimo = nt.nodes.new("ShaderNodeMath"); rimo.operation = "MULTIPLY"; nt.links.new(rim.outputs[0], rimo.inputs[0]); nt.links.new(on.outputs[0], rimo.inputs[1])
            if mins is None: mins, rims = gt.outputs[0], rimo.outputs[0]
            else:
                mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MINIMUM"; nt.links.new(mins, mm.inputs[0]); nt.links.new(gt.outputs[0], mm.inputs[1]); mins = mm.outputs[0]
                mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; nt.links.new(rims, mx.inputs[0]); nt.links.new(rimo.outputs[0], mx.inputs[1]); rims = mx.outputs[0]
        # alpha
        ai = b.inputs["Alpha"]
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.label = "holecut"
        if ai.links:
            nt.links.new(ai.links[0].from_socket, mul.inputs[0])
        else:
            mul.inputs[0].default_value = ai.default_value
        rimA = nt.nodes.new("ShaderNodeMath"); rimA.operation = "MAXIMUM"; nt.links.new(mul.outputs[0], rimA.inputs[0])
        nt.links.new(rims, rimA.inputs[1])
        nt.links.new(mins, mul.inputs[1]); nt.links.new(rimA.outputs[0], ai)
        # rim colour: torn edge, dark red-purple
        bc = b.inputs["Base Color"]
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(rims, mx.inputs[0])
        if bc.links: nt.links.new(bc.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = bc.default_value
        mx.inputs[7].default_value = (*lin("#5A0E1E"), 1); nt.links.new(mx.outputs[2], bc)
        if mn == "VeinInner":
            m.surface_render_method = "DITHERED"
        m.use_backface_culling = True

# ------------------------------------------------------------------ needle + butterfly (rigid moves of the hero build)
NEEDLE_PARTS = ("NEEDLE", "BF_HUB", "BF_WINGS", "BF_TUBE")
def needle_setup():
    build_needle(INS_BACK)
    for n_ in NEEDLE_PARTS: D.objects[n_].matrix_basis.identity()
    for m in [m for m in D.meshes if m.users == 0]: D.meshes.remove(m)
def needle_state(f):
    dlt = ins(f) - INS_BACK
    vis = ins(f) > -0.09
    dxy = V((ND.x, ND.y, 0))
    lift = 0.35 * max(0., -ins(f))                   # wings peel off the skin as it is pulled out
    for n_ in NEEDLE_PARTS:
        ob = D.objects[n_]; ob.hide_render = not vis; ob.hide_viewport = not vis
        off = ND * dlt if n_ in ("NEEDLE", "BF_HUB") else dxy * dlt
        if n_ != "NEEDLE": off = off + V((0, 0, lift))
        if n_ == "BF_HUB": off = ND * dlt + V((0, 0, 0))
        ob.matrix_basis = M.Translation(off)
    p0 = P_SKIN
    if ins(f) > 0.002:
        bpy.app.driver_namespace["vw_corridor"] = (tuple(p0), tuple(ND), ins(f), NR_ + 0.0011)
    else:
        bpy.app.driver_namespace["vw_corridor"] = None

# ------------------------------------------------------------------ leaked blood (metaballs in window space)
def blood_mat():
    m = D.materials.get("Blood")
    if m: return m
    s = NT("Blood")
    P = s.tc("Object")
    n_ = s.noise(P, 900., 3, .5)
    c = s.mix(s.mr(n_, .3, .7, 0, 1, True), lin("#5C0709"), lin("#8E1014"))
    sh = s.bsdf(col=c, rough=.1, spec=.65, coat=.7, coatr=.03, sss=.2, sssr=.0006, nrm=s.bump(n_, .08, .0002))
    return s.fin(sh)

def floor_z(x, y):
    ph = y / 0.0062 * math.pi + 0.9 * math.sin(x / 0.017 + 0.7) + 0.35 * math.sin(x / 0.0071 + y / 0.004)
    relief = 0.0008 * abs(math.sin(ph)) ** 0.9 + 0.0003 * math.sin(x / 0.005 + 2 * math.sin(y / 0.009))
    ya = -0.0135 + 0.0025 * math.sin(x / 0.03)
    return -DEPTH + relief - 0.0042 * math.exp(-((y - ya) / 0.0034) ** 2)

def trough_y(x, k):
    y = k * 0.0062
    for _ in range(6):
        y = (k * math.pi - 0.9 * math.sin(x / 0.017 + 0.7) - 0.35 * math.sin(x / 0.0071 + y / 0.004)) * 0.0062 / math.pi
    return y

def leak_setup():
    ob = D.objects.get("LEAK")
    if ob is None:
        mb = D.metaballs.new("LEAK"); ob = D.objects.new("LEAK", mb); link(ob, "04_Blood")
    mb = ob.data; mb.elements.clear()
    mb.resolution = 0.05; mb.render_resolution = 0.025; mb.threshold = 0.6; mb.update_method = "UPDATE_ALWAYS"   # local units = 0.1 mm (object scaled 0.01)
    mb.materials.clear(); mb.materials.append(blood_mat())
    ob.parent = FR; ob.matrix_parent_inverse.identity(); ob.matrix_basis = M.Diagonal((MBS, MBS, MBS, 1.))
    return ob
MBS = 0.01
LR = 1.9          # leak radius gain (metaball surface sits well inside the element radius)

def leak_elems(f):
    """list of (co, radius, (sx,sy,sz)) in window space"""
    E = []
    gb, gt_ = g_back(f), g_top(f)
    pu = pulse(f) if (f < 500 or 681 <= f < 740) else 0.
    wob = lambda k, a=0.00012: V((a * math.sin(f * .13 + k * 1.7), a * math.sin(f * .11 + k * 2.3), a * .5 * math.sin(f * .17 + k)))
    if gb > 0.01:
        k_ = min(gb, 1.)
        # thin trickle out of the back hole, running down the vein's flank to the floor (never buries the hole)
        sh_ = clot_shut(f)
        c0 = EXIT + NOUT_B * 0.0007 + V((0, 0, -0.0005))
        fl = V((EXIT.x - 0.0006, EXIT.y - 0.0026, floor_z(EXIT.x - 0.0006, EXIT.y - 0.0026) + 0.0004))
        njet = 8; t0 = 0.12 + 0.88 * sh_                     # as the plug seals, the trickle detaches from the hole
        for i in range(njet):
            t = i / (njet - 1)
            if t > k_ * 1.4 or t < t0: continue
            p = c0.lerp(fl, t) + NOUT_B * (0.0006 * math.sin(t * math.pi)) + wob(i, .00006)
            bead = math.exp(-((t - ((f - 246) % 22) / 12.) ** 2) * 30) * pu
            r = (0.00028 + 0.00016 * k_ + 0.00022 * bead) * (0.75 + 0.5 * t) * (1 - 0.6 * sh_)
            E.append((p, r, (1, 1, 1)))
        # pool on the floor round the drop point, then streams along the troughs between muscle bundles
        pr = 0.0012 + 0.0016 * min(gb, 2.) ** .7
        E.append((fl + wob(9, .0002), pr, (1.4, 1.0, 0.32)))
        for k, sgn, ph in ((round(EXIT.y / 0.0062), -1, 0.), (round(EXIT.y / 0.0062), 1, 1.), (round(EXIT.y / 0.0062) - 1, -1, 2.), (round(EXIT.y / 0.0062) - 1, 1, 3.)):
            L = max(0., (gb - 0.35 - 0.12 * ph)) * 0.0075
            n = int(L / 0.0011) + 1
            for i in range(n):
                s_ = i * 0.0011 * sgn
                x = EXIT.x + s_; y = trough_y(x, k)
                taper = 1 - 0.6 * (i / max(n, 1))
                r = (0.00085 + 0.00025 * math.sin(i * 1.3 + ph)) * taper
                E.append((V((x, y, floor_z(x, y) + 0.00025)) + wob(i + 10 * ph, .00008), r, (1.5, .85, .4)))
            # creeping head bead
            if n > 1:
                x = EXIT.x + n * 0.0011 * sgn; y = trough_y(x, k)
                E.append((V((x, y, floor_z(x, y) + 0.0002)), 0.0006 * (0.8 + 0.2 * math.sin(f * .3 + ph)), (1.2, 1., .5)))
    if gt_ > 0.01:
        k_ = min(gt_, 1.)
        top = ENTRY + NOUT_T * 0.0003
        E.append((top + wob(30), 0.0006 + 0.0007 * k_ + 0.0002 * pulse(f), (1.3, 1.1, .7)))
        # rivulets down both flanks of the vein onto the floor
        for side, ph in ((-1, 0.), (1, 2.)):
            L = min(1., max(0., gt_ - 0.25 - 0.2 * ph / 2))
            for i in range(int(L * 9)):
                th = (i + 1) / 9 * 1.9                         # angle from the top round the flank
                x = ENTRY.x - 0.0004 * i * (1 + .3 * side)
                c = vcen(x); T, N, B = frames(VPATH(np.array([x - .001, x, x + .001])))
                n_, b_ = V(tuple(N[1])), V(tuple(B[1]))
                dirv = (b_ * math.cos(th) + n_ * math.sin(th) * side).normalized()
                p = c + dirv * (VR + 0.00035)
                E.append((p + wob(40 + i + 10 * ph, .00006), 0.0005 * (1 - 0.3 * i / 9), (1, 1, 1)))
            if gt_ > 0.7:
                x = ENTRY.x - 0.002; y = vcen(x).y + side * (VR + 0.0012)
                E.append((V((x, y, floor_z(x, y) + 0.0003)), 0.0009 + 0.0012 * min(1, gt_ - .7), (1.6, 1., .35)))
    return E

def leak_state(f):
    ob = D.objects["LEAK"]; mb = ob.data
    E = leak_elems(f)
    clp = sc.get("vclip", 0.0)
    if clp > 0: E = [e for e in E if abs(e[0].x) < clp]
    ob.hide_render = not E; ob.hide_viewport = not E
    while len(mb.elements) < len(E): mb.elements.new()
    while len(mb.elements) > len(E): mb.elements.remove(mb.elements[-1])
    for el, (co, r, s_) in zip(mb.elements, E):
        el.type = "ELLIPSOID"; el.co = co / MBS; el.radius = r * LR / MBS; el.size_x, el.size_y, el.size_z = s_; el.stiffness = 2.0

# ------------------------------------------------------------------ window iris
def win_open(f):
    lt = loop_tau(f)
    if lt is not None: return 1.
    K = [(1, 1), (95, 1), (104, 0), (223, 0), (234, 1), (530, 1), (546, 0),
         (656, 0), (667, 1), (740, 1), (752, 0), (812, 0), (824, .45), (833, .45), (848, .9), (878, .9), (889, 0)]
    for (a, x), (b, y) in zip(K, K[1:]):
        if f <= b: return lerp(x, y, ss(f, a, b))
    return 0.
def window_state(f):
    w = win_open(f); sc["win_open"] = max(w, 0.0)
    cut = D.objects["WIN_CUTTER"]
    if "basis0" not in cut: cut["basis0"] = [x for row in cut.matrix_basis for x in row]
    B0 = M([cut["basis0"][i * 4:i * 4 + 4] for i in range(4)])
    s_ = max(w, 0.02)
    cut.matrix_basis = B0 @ M.Diagonal((s_, s_, 1., 1.))
    mod = D.objects["ARM"].modifiers["WINDOW"]
    on = w > 0.02
    mod.show_render = on; mod.show_viewport = on
    for n_ in ("VEIN", "VEIN_INNER", "ARTERY", "NERVE", "RBC_FLOW", "LEAK"):
        o = D.objects.get(n_)
        if o and n_ != "LEAK": o.hide_render = not on; o.hide_viewport = not on
    return w

# ------------------------------------------------------------------ skin props + tourniquet + light sweep
def keys(f, K, kind="io"):
    if f <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if f <= b: return lerp(x, y, ease(kind, (f - a) / (b - a)) if b > a else 1.)
    return K[-1][1]
def skin_state(f):
    sc["flush"] = keys(f, [(105, 0), (109, 0), (120, .8), (132, .25), (160, 0)])
    if f < 300:
        sc["bz_a"] = keys(f, [(124, 0), (143, 1), (151, 1), (159, 0)]); sc["bz_r"] = keys(f, [(124, .012), (130, .03), (143, .058), (151, .058), (159, .02)], "out")
        sc["bz_hue"] = 1.0
    elif f < 1059:
        sc["bz_a"] = keys(f, [(880, 0), (891, 1)]); sc["bz_r"] = keys(f, [(880, .008), (891, .0165), (973, .0175)])
        sc["bz_hue"] = keys(f, [(891, 0), (910, 0), (914, 1), (931, 1), (935, 2), (950, 2), (954, 3), (974, 3), (983, 2)])
    else:
        sc["bz_a"] = 0.; sc["bz_hue"] = 0.
    sc["egg"] = keys(f, [(998, 0), (1013, 1)]) if f < 1059 else 0.
    sc["vbulge"] = keys(f, [(186, 0), (198, 1), (226, 1), (236, 0)])
    sc["vring"] = keys(f, [(205, -0.07), (222, 0.03)], "lin")
    hb, ht = holes(f); sc["hb_r"] = hb; sc["ht_r"] = ht
def tq_state(f):
    vis = f <= 333 or f >= 1059
    for n_ in ("TOURNIQUET", "TQ_TAILS"):
        o = D.objects[n_]; o.hide_render = not vis; o.hide_viewport = not vis
    if vis:
        bite = -0.0002 + 0.00045 * ss(f, 175, 179) if f < 1059 else 0.00025     # never deeper than the latex is thick
        tq_update(bite, f - 175 if 175 <= f < 1059 else 0.)
def light_state(f):
    sw = bump(f, 640, 652, 668) + bump(f, 899, 905, 911) + bump(f, 919, 925, 931) + bump(f, 939, 945, 950)
    sc["sweep"] = sw
    k = D.objects["KEY"]
    if "loc0" not in k: k["loc0"] = list(k.location)
    E_ = V((0.296, -0.006, 1.085)); l0 = V(k["loc0"])
    k.location = E_ + Q((0, 0, 1), R(32) * sw) @ (l0 - E_)
    k.rotation_quaternion = aim(k.location, E_)
    k.data.energy = 130. * (1 + 0.15 * sw)

# ------------------------------------------------------------------ red cells
CELL_V = 0.00042
SIGHT = None      # (p0, p1, radius) in window space: cells cleared off a line of sight (macro shots)
def cells_draw(st, offset, cors):
    tv, tf = rbc_template()
    n = len(st["s0"]); L = st["x1"] - st["x0"]
    rn = st["rr"] / (VR - VWALL)
    s_ = st["x0"] + np.mod(st["s0"] - st["x0"] - offset * (1.25 - 0.6 * rn ** 2), L)
    C = VPATH(s_)
    T, N, B = frames(VPATH(np.linspace(st["x0"], st["x1"], 200)))
    idx = np.clip(((s_ - st["x0"]) / L * 199).astype(int), 0, 199)
    pos = C + (np.cos(st["aa"])[:, None] * N[idx] + np.sin(st["aa"])[:, None] * B[idx]) * st["rr"][:, None]
    pin = pinch_amt(sc.frame_current) if "pinch_amt" in globals() else 0.
    if pin > 0:
        wp = np.exp(-((pos[:, 0] - 0.004) / 0.016) ** 2) * pin
        off = pos - C; off[:, 2] *= (1 - 0.72 * wp); pos = C + off; pos[:, 2] -= 0.0016 * wp
    for p0, dd, Lc, rc in cors:
        p0, dd = np.array(p0), np.array(dd)
        rel = pos - p0; t = np.clip(rel @ dd, 0, Lc); cl = p0 + t[:, None] * dd
        off = pos - cl; dist = np.linalg.norm(off, axis=1) + 1e-9
        push = np.clip(rc - dist, 0, None) * (t > 0) * (t < Lc)
        pos = pos + off / dist[:, None] * push[:, None]
    c2 = VPATH(pos[:, 0]); rr_ = pos - c2; rl = np.linalg.norm(rr_, axis=1) + 1e-9
    lim = VR - VWALL - 0.0008
    pos = np.where((rl > lim)[:, None], c2 + rr_ / rl[:, None] * lim, pos)
    scl = st["sc"].copy()
    clp = sc.get("vclip", 0.0)
    if clp > 0: scl = scl * (np.abs(pos[:, 0]) < clp)
    Vt = np.einsum('nij,vj->nvi', st["rot"], tv) * scl[:, None, None] + pos[:, None, :]
    ob = D.objects["RBC_FLOW"]
    ob.data.vertices.foreach_set("co", Vt.reshape(-1).astype(np.float32)); ob.data.update()

def cells_state_f(f):
    lt = loop_tau(f)
    t = (lt - 1) if lt is not None else (f - 1)
    st = bpy.app.driver_namespace["vw_cells"]
    cors = []
    c = bpy.app.driver_namespace.get("vw_corridor")
    if c is not None: cors.append(c)
    sg = sight_amt(f)
    if sg > 0:
        cam = pose_world(cam_pose(f))[0]
        pc = FR.matrix_world.inverted() @ cam
        tg = EXIT - NOUT_B * 0.0006
        dd = (tg - pc).normalized()
        cors.append((tuple(pc), tuple(dd), (tg - pc).length + 0.002, 0.0028 * sg))
    cells_draw(st, CELL_V * t, cors)

def sight_amt(f):
    return keys(f, [(388, 0), (399, 1), (521, 1), (540, 0), (656, 0), (669, 1), (705, 1), (725, 0)])

# ------------------------------------------------------------------ camera
FH = EXIT
T_H = (0.004, 0, -0.009)
HERO = pose(T_H, -120, 36, .080, -42, 60, .10, 64, fp=tuple(EXIT))
HOOK = ("out2", 1.0, "io")          # aim, aim speed, zoom easing for the hook push (tested: no stump in frame)
START = pose((0.19, 0.0, -0.01), -80, 60, .60, 2, 40, .07, 8)      # Zack-style opener: whole forearm + open hand, window open at the elbow
ARM = pose((0.03, 0, 0.0), -100, 55, .42, -35, 40, 0., 8)
TQV = pose(tuple(bpy.app.driver_namespace['vw_tq']['c0']), -100, 50, .20, -38, 50, 0., 12)
GLIDE = pose((0.004, 0, 0.004), -112, 40, .13, -40, 55, .05, 24)
WIDE = pose((0.007, 0.001, -0.008), -108, 50, .118, -28, 50, .06, 48, fp=tuple(EXIT.lerp(ENTRY, .5)))
CUT = pose((0.0, -0.002, -0.011), -150, 45, .052, -60, 35, 0., 16)
MACRO = pose(tuple(EXIT - NOUT_B * 0.0006), -100, 66, .030, -25, 100, 0., 40)
MACRO2 = pmod(MACRO, az=-76, el=60)
ARM2 = pose((0.04, 0.0, 0.01), -150, 25, .46, -70, 40, 0., 8)
CROOK = pose((0.012, 0.0, 0.0), -140, 35, .20, -62, 50, 0., 12)
THUMB = pose((0.03, 0.0, 0.004), -110, 50, .19, -38, 50, 0., 12)
FAT = pose((EXIT.x - 0.0026, EXIT.y - 0.0041, FLOOR + 0.0006), -150, 55, .042, -70, 65, 0., 32)
FAT2 = pmod(FAT, t=(EXIT.x - 0.0010, EXIT.y - 0.0041, FLOOR + 0.0006), az=-140, dist=.039)
SKIN = pose((0.022, 0.002, 0.0015), -100, 70, .011, -35, 50, 0., 24)

def cam_keys():
    K = [
        (1, START, "lin"), (46, HERO, "io5"),                       # slow start (reads as a hold), one fast push, lands on the hero
        (74, HERO, "lin"), (82, pmod(HERO, dist=.086), "io"),
        (104, pmod(ARM, dist=.40), "io5"), (108, ARM, "out"),
        (142, pmod(ARM, t=(0.02, 0, 0), dist=.36), "io"), (151, pmod(ARM, t=(0.02, 0, 0), dist=.355), "lin"),
        (160, ARM, "in2"), (186, ARM, "lin"),
        (204, TQV, "io"), (222, GLIDE, "io"), (234, HERO, "io"), (263, HERO, "lin"),
        (280, HERO, "lin"), (303, WIDE, "io"), (333, WIDE, "lin"),
        (380, CUT, "io"), (385, CUT, "lin"), (388, pmod(CUT, dist=.056), "out"), (399, pmod(MACRO, dist=.038), "in2"),
        (402, MACRO, "out"), (421, MACRO, "lin"), (496, MACRO2, "io"), (529, MACRO2, "lin"),
        (548, ARM2, "io5"), (597, pmod(ARM2, dist=.45), "lin"), (632, CROOK, "io"),
        (655, pmod(CROOK, dist=.22), "io"), (669, MACRO, "io5"), (704, MACRO, "lin"), (739, WIDE, "io"),
        (758, ARM, "io5"), (808, pmod(ARM, dist=.40), "lin"), (832, THUMB, "io"),
        (850, FAT, "io5"), (877, FAT2, "io"), (890, ARM, "io"),
    ]
    st = ARM
    for i, (a, b) in enumerate(((891, 896), (910, 915), (931, 936), (950, 955))):
        nxt = pmod(ARM, dist=.42 * (0.93 ** (i + 1)))
        K += [(a, st, "lin"), (b, nxt, "out")]; st = nxt
    K += [(973, st, "lin"), (983, pmod(st, dist=st["dist"] * 1.06), "io"), (1013, SKIN, "io")]
    return K
CAMK = cam_keys()

def shake(f):
    s = [0., 0., 0.]
    for f0, amp in ((49, .010), (152, .012), (399, .006), (681, .012)):
        t = f - f0
        if 0 <= t < 14:
            a = amp * math.exp(-t / 3.)
            s[0] += a * math.sin(t * 2.9); s[1] += a * .7 * math.sin(t * 3.7 + 1)
    return s

def cam_state(f):
    p = cam_pose(f)
    apply_pose(p, shake(f))
    return p

def cam_pose(f):
    lt = loop_tau(f)
    if f >= 1014 and lt is None:
        p = nest_cam(f) if "nest_cam" in globals() else dict(CAMK[-1][1])
    elif lt is not None:
        p = pose_lerp(pmod(START, dist=START["dist"] * 1.03), START, ease("out", (lt + 15) / 16.))   # settles into frame 1 (zero speed, like frame 1)
    else:
        p = cam_track(f, CAMK)
        if 1 <= f <= 46:                       # hook push: the aim locks onto the window early, the zoom follows
            x = (f - 1) / 45.
            ua = ease(HOOK[0], min(1., x * HOOK[1])); ud = ease(HOOK[2], x)
            p = pose_lerp(START, HERO, ud)
            p["t"] = tuple(a + (b - a) * ua for a, b in zip(START["t"], HERO["t"]))
            p["fp"] = tuple(a + (b - a) * ua for a, b in zip(START["fp"], HERO["fp"]))
            for k_ in ("az", "el", "roll", "shy"): p[k_] = START[k_] + (HERO[k_] - START[k_]) * ease("io", x)
        if 49 <= f <= 53: p = pmod(p, dist=p["dist"] * (1 + 0.04 * bump(f, 49, 50, 53)))
    return p

# ------------------------------------------------------------------ master
EXTRA = []        # other modules append state functions f -> None (run after the vein/cells/leak)
PRE = []          # ... or before them
POST = []         # ... or after the camera
def state(f):
    sc.frame_current = f
    window_state(f); skin_state(f); tq_state(f); light_state(f)
    for fn in PRE: fn(f)
    needle_state(f)
    vein_deform(push_b(f), tear_b(f), tug_t(f), pinch_amt(f) if "pinch_amt" in globals() else 0., stretch_amt(f) if "stretch_amt" in globals() else 0.)
    cells_state_f(f); leak_state(f)
    for fn in EXTRA: fn(f)
    cam_state(f)
    for fn in POST: fn(f)
    bpy.context.view_layer.update()

def setup():
    needle_setup(); leak_setup(); hole_shader()
    for ob in (D.objects["VEIN"], D.objects["VEIN_INNER"]): vein_rest(ob)
