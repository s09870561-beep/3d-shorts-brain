# Veins v2 animation: platelets, fibrin net, blood stain on the window's cut faces. exec after anim_world.py (same namespace).
RP = 0.00055
rngc = np.random.default_rng(31)
H0 = np.array(EXIT); NB = np.array(NOUT_B)
T1 = np.cross(NB, [0, 0, 1.]); T1 /= np.linalg.norm(T1); T2 = np.cross(NB, T1)

def plt_template():
    nu, nv = 18, 9
    rest, spk = [(0, 0, .35 * RP), (0, 0, -.35 * RP)], [(0, 0, .22 * RP), (0, 0, -.22 * RP)]
    ph = rngc.uniform(0, 6.28)
    for i in range(1, nv):
        a = math.pi * i / nv - math.pi / 2
        for j in range(nu):
            t = 2 * math.pi * j / nu
            r0 = math.cos(a) * RP; z0 = math.sin(a) * RP
            rest.append((r0 * math.cos(t), r0 * math.sin(t), z0 * .35))
            k = 1 + 1.6 * max(0., math.cos(5 * t + ph)) ** 8 + .5 * max(0., math.cos(7 * t + 2 * ph)) ** 10
            rr = r0 * k * (1.35 if abs(a) < .3 else 1.)
            spk.append((rr * math.cos(t), rr * math.sin(t), z0 * .22))
    rest = np.array(rest); spk = np.array(spk)
    # sphere had poles at index 0 (top) and 1 (bottom); rebuild order: top pole, rings bottom->top
    F = []
    ring = lambda i, j: 2 + (i - 1) * nu + j % nu
    for j in range(nu):
        F.append((1, ring(1, j + 1), ring(1, j)))
        F.append((0, ring(nv - 1, j), ring(nv - 1, j + 1)))
        for i in range(1, nv - 1):
            F.append((ring(i, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)))
    return rest, spk, F

def plt_mat():
    m = D.materials.get("Platelet")
    if m: return m
    s = NT("Platelet")
    lw = s.n("ShaderNodeLayerWeight"); s.put(lw.inputs["Blend"], .4)
    c = s.mix(s.mr(lw.outputs["Facing"], .1, .9), lin("#F4C542"), lin("#C98A12"))
    sh = s.bsdf(col=c, rough=.35, spec=.5, sss=.3, sssr=.0004, coat=.3, coatr=.15)
    return s.fin(sh)

def fib_mat():
    m = D.materials.get("Fibrin")
    if m: return m
    s = NT("Fibrin")
    sh = s.bsdf(col=lin("#F3ECDD"), rough=.4, spec=.5, sss=.4, sssr=.0003, coat=.3, coatr=.2)
    return s.fin(sh)

NPL = 64
def plt_params():
    p = dict()
    p["stick"] = np.arange(NPL) < 50
    p["arr"] = np.sort(rngc.uniform(430, 494, NPL))
    p["arr"][:6] = np.linspace(426, 440, 6)
    rr = np.sqrt(rngc.uniform(0, 1, NPL)) * 0.0024
    aa = rngc.uniform(0, 6.283, NPL)
    p["u"], p["v"] = rr * np.cos(aa), rr * np.sin(aa)
    p["h"] = -rngc.uniform(0.0005, 0.0009, NPL) + 0.0007 * (np.arange(NPL) / NPL)      # inner side of the hole, piling up into it
    p["x0"] = rngc.uniform(-0.004, 0.06, NPL)         # free-flow start along the vein
    p["rad"] = np.sqrt(rngc.uniform(0, 1, NPL)) * (VR - VWALL - 0.0012)
    p["ang"] = rngc.uniform(0, 6.283, NPL)
    p["spin"] = rngc.normal(0, 1, (NPL, 4)) * 0.18
    p["q0"] = rngc.normal(size=(NPL, 4))
    p["fly"] = rngc.uniform(0, 1, NPL) < 0.45            # torn away in S08
    p["flydir"] = rngc.normal(0, 1, (NPL, 3))
    return p
PLP = plt_params()

def quat_np(q): q = q / np.linalg.norm(q); return Q((q[0], q[1], q[2], q[3]))
def clot_tear(f):
    """0 intact .. 1 torn (S08); S09 rewinds it"""
    if f < 681: return 0.
    if f < 740: return ss(f, 681, 685)
    if f < 759: return 1 - ss(f, 740, 756)
    return 0.
def clot_stretch(f):
    if 656 <= f < 740: return ss(f, 668, 680) * (1 - ss(f, 681, 684) * .6)
    if 740 <= f < 759: return 0.4 * (1 - ss(f, 740, 752))
    return 0.
def stretch_amt(f): return clot_stretch(f)
def pinch_amt(f):
    if 560 <= f < 660: return ss(f, 578, 596) * (1 - ss(f, 633, 655))
    if 773 <= f < 809: return 0.25 * bump(f, 773, 782, 800)       # S09: starts to fold, then stops
    return 0.

def plt_positions(f):
    n = NPL; pos = np.zeros((n, 3)); rot = []; act = np.zeros(n); scl = np.ones(n)
    shut = clot_shut(f); tear = clot_tear(f); stre = clot_stretch(f)
    cinch = 1 - 0.22 * ss(f, 492, 497) if f < 1059 else 1.
    for i in range(n):
        # free-flow position in the lumen
        x = PLP["x0"][i] - CELL_V * 1.25 * (f - 395)
        x = -0.06 + (x + 0.06) % 0.12
        c = vcen(x); T_, N_, B_ = frames(VPATH(np.array([x - .001, x, x + .001])))
        pf = np.array(c) + (math.cos(PLP["ang"][i]) * N_[1] + math.sin(PLP["ang"][i]) * B_[1]) * PLP["rad"][i]
        sp_ = PLP["spin"][i]; qf = quat_np(PLP["q0"][i]) @ Q(V(tuple(sp_[:3])).normalized(), f * (0.08 + abs(sp_[3])))
        stuck_t = ss(f, PLP["arr"][i] - 14, PLP["arr"][i]) if (PLP["stick"][i] and f >= 420) else 0.
        if f >= 1059: stuck_t = 0.
        if stuck_t > 0:
            u, v, h = PLP["u"][i] * cinch, PLP["v"][i] * cinch, PLP["h"][i]
            tgt = H0 + T1 * u + T2 * v + NB * h
            tgt[0] += stre * 0.0025 * np.tanh(u * 400)
            if PLP["fly"][i] and tear > 0:
                tgt = tgt + (NB * 0.004 + PLP["flydir"][i] * 0.0025 + np.array([-0.006, 0, 0])) * tear
            p = pf + (tgt - pf) * (1 - (1 - stuck_t) ** 3)
            qs = Q(V((0, 0, 1)).rotation_difference(V(tuple(-NB)))) @ Q((0, 0, 1), PLP["ang"][i])
            q = qf.slerp(qs, stuck_t)
            act[i] = ss(f, PLP["arr"][i], PLP["arr"][i] + 6)
        else:
            p = pf; q = qf
        pos[i] = p; rot.append(np.array(q.to_matrix()))
        scl[i] = ss(f, 395, 402) if f < 1059 else 0.
    return pos, np.array(rot), act, scl

def plt_state(f):
    on = 395 <= f < 1059 and win_open(f) > 0.02
    ob = D.objects.get("PLATELETS")
    if not on:
        if ob: ob.hide_render = True; ob.hide_viewport = True
        return
    rest, spk, F = PLT_T
    pos, rot, act, scl = plt_positions(f)
    tv = rest[None] * (1 - act[:, None, None]) + spk[None] * act[:, None, None]
    Vt = np.einsum('nij,nvj->nvi', rot, tv) * scl[:, None, None] + pos[:, None, :]
    if ob is None:
        me = D.meshes.new("PLATELETS"); faces = []
        for k in range(NPL): faces += [tuple(i + k * len(rest) for i in f_) for f_ in F]
        me.from_pydata(Vt.reshape(-1, 3).tolist(), [], faces); me.update()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(plt_mat())
        ob = D.objects.new("PLATELETS", me); link(ob, "04_Blood"); to_frame(ob)
    else:
        ob.data.vertices.foreach_set("co", Vt.reshape(-1).astype(np.float32)); ob.data.update()
    ob.hide_render = False; ob.hide_viewport = False

# ---------------------------------------------------------------- fibrin
NFB, NFP = 40, 16
FBP = dict(birth=np.r_[np.linspace(475, 480, 10), np.sort(rngc.uniform(481, 495, NFB - 10))],
           a=rngc.uniform(0, 6.283, NFB), d=rngc.uniform(-0.6, 0.6, NFB), arch=rngc.uniform(.6, 1.2, NFB),
           brk=rngc.uniform(0, 1, NFB) < 0.7, side=rngc.uniform(0, 1, NFB) < .5)
def fib_state(f):
    ob = D.objects.get("FIBRIN")
    on = 475 <= f < 1059 and win_open(f) > 0.02
    if ob is None:
        cu = D.curves.new("FIBRIN", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.000038; cu.bevel_resolution = 2
        for _ in range(NFB):
            sp = cu.splines.new("POLY"); sp.points.add(NFP - 1)
        cu.materials.append(fib_mat())
        ob = D.objects.new("FIBRIN", cu); link(ob, "04_Blood"); to_frame(ob)
    ob.hide_render = not on; ob.hide_viewport = not on
    if not on: return
    cinch = ss(f, 492, 497); tear = clot_tear(f); stre = clot_stretch(f)
    RA = 0.0029 - 0.0008 * cinch
    for j, sp in enumerate(ob.data.splines):
        a = FBP["a"][j]; b = a + math.pi + FBP["d"][j]
        A = H0 + (T1 * math.cos(a) + T2 * math.sin(a)) * RA - NB * 0.0008
        B = H0 + (T1 * math.cos(b) + T2 * math.sin(b)) * RA - NB * 0.0008
        for P_ in (A, B): P_[0] += stre * 0.0025 * np.sign(P_[0] - H0[0])
        g = ss(f, FBP["birth"][j], FBP["birth"][j] + 4)
        arch = 0.0011 * FBP["arch"][j] * (1 - 0.6 * cinch)
        pts = []
        for k in range(NFP):
            s_ = k / (NFP - 1)
            p = A + (B - A) * s_ - NB * (arch * math.sin(math.pi * s_))
            p = p + np.array([0, 0, 0.00012 * math.sin(f * .2 + j + s_ * 6)]) * (1 - cinch)      # waving while it weaves
            if tear > 0 and FBP["brk"][j]:
                anchor = A if FBP["side"][j] else B
                ss_ = s_ if FBP["side"][j] else 1 - s_
                rec = tear * (0.75 + 0.25 * math.sin(f * 1.3 + j) * math.exp(-max(f - 681, 0) / 4.))
                p = anchor + (p - anchor) * (1 - rec * ss_) + NB * (0.0015 * rec * ss_ * math.sin(ss_ * 3 + j))
            pts.append(p)
        # growth: from A toward B
        head = g * (NFP - 1)
        for k in range(NFP):
            q = pts[min(k, int(head))] if k > head else pts[k]
            if k > head and int(head) + 1 < NFP:
                fr_ = head - int(head); q = pts[int(head)] + (pts[int(head) + 1] - pts[int(head)]) * fr_
            sp.points[k].co = (q[0], q[1], q[2], 1.)
        sp.points[0].radius = 1.0 if g > 0 else 0.0
        for k in range(NFP): sp.points[k].radius = 1.0 if g > 0.02 else 0.0

# ---------------------------------------------------------------- blood soaking into the cut faces
def stain_shader():
    m = D.materials["Cavity"]; nt = m.node_tree
    if any(n.label == "stain" for n in nt.nodes): return
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tcn = next(n for n in nt.nodes if n.type == "TEX_COORD" and n.object == FR)
    P = tcn.outputs["Object"]
    def N(t, **kw):
        x = nt.nodes.new(t)
        for k, v in kw.items(): setattr(x, k, v)
        return x
    total = None
    for H_, prop in ((EXIT, "st_b"), (ENTRY, "st_t")):
        if prop not in sc: sc[prop] = 0.0
        sub = N("ShaderNodeVectorMath", operation="SUBTRACT"); nt.links.new(P, sub.inputs[0]); sub.inputs[1].default_value = tuple(H_)
        scl = N("ShaderNodeVectorMath", operation="MULTIPLY"); nt.links.new(sub.outputs[0], scl.inputs[0]); scl.inputs[1].default_value = (0.42, 1., 1.)
        ln = N("ShaderNodeVectorMath", operation="LENGTH"); nt.links.new(scl.outputs[0], ln.inputs[0])
        mp = N("ShaderNodeMapping"); nt.links.new(P, mp.inputs[0]); mp.inputs["Scale"].default_value = (35., 420., 420.)
        nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.; nz.inputs["Detail"].default_value = 4.; nt.links.new(mp.outputs[0], nz.inputs[0])
        fing = N("ShaderNodeMath", operation="MULTIPLY_ADD"); nt.links.new(nz.outputs[0], fing.inputs[0]); fing.inputs[1].default_value = -0.008; fing.inputs[2].default_value = 0.004
        dd = N("ShaderNodeMath", operation="ADD"); nt.links.new(ln.outputs["Value"], dd.inputs[0]); nt.links.new(fing.outputs[0], dd.inputs[1])
        rp = N("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name=prop)
        lo = N("ShaderNodeMath", operation="SUBTRACT"); nt.links.new(rp.outputs["Fac"], lo.inputs[0]); lo.inputs[1].default_value = 0.0025
        mr = N("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); nt.links.new(dd.outputs[0], mr.inputs[0])
        nt.links.new(lo.outputs[0], mr.inputs[1]); nt.links.new(rp.outputs["Fac"], mr.inputs[2]); mr.inputs[3].default_value = 1.; mr.inputs[4].default_value = 0.
        if total is None: total = mr.outputs[0]
        else:
            mx = N("ShaderNodeMath", operation="MAXIMUM"); nt.links.new(total, mx.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[1]); total = mx.outputs[0]
    # only below the dermis
    sz = N("ShaderNodeSeparateXYZ"); nt.links.new(P, sz.inputs[0])
    dm = N("ShaderNodeMapRange"); nt.links.new(sz.outputs[2], dm.inputs[0]); dm.inputs[1].default_value = -0.0015; dm.inputs[2].default_value = -0.003
    mu = N("ShaderNodeMath", operation="MULTIPLY", label="stain"); nt.links.new(total, mu.inputs[0]); nt.links.new(dm.outputs[0], mu.inputs[1])
    mu2 = N("ShaderNodeMath", operation="MULTIPLY"); nt.links.new(mu.outputs[0], mu2.inputs[0]); mu2.inputs[1].default_value = 0.88
    mx = N("ShaderNodeMix", data_type="RGBA"); nt.links.new(mu2.outputs[0], mx.inputs[0])
    nt.links.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (*lin("#650A0E"), 1)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    # wet: lower roughness where stained
    rl = b.inputs["Roughness"].links
    if rl:
        rm = N("ShaderNodeMapRange"); nt.links.new(mu.outputs[0], rm.inputs[0]); rm.inputs[3].default_value = 1.; rm.inputs[4].default_value = .35
        mm = N("ShaderNodeMath", operation="MULTIPLY"); nt.links.new(rl[0].from_socket, mm.inputs[0]); nt.links.new(rm.outputs[0], mm.inputs[1])
        nt.links.new(mm.outputs[0], b.inputs["Roughness"])

def stain_state(f):
    gb, gt_ = g_back(f), g_top(f)
    sc["st_b"] = 0. if gb <= 0 else 0.004 + 0.0075 * gb
    sc["st_t"] = 0. if gt_ <= 0 else 0.003 + 0.006 * gt_

def clot_setup():
    global PLT_T
    PLT_T = plt_template(); plt_mat(); fib_mat(); stain_shader()
    for n_ in ("PLATELETS", "FIBRIN"):
        o = D.objects.get(n_)
        if o: D.objects.remove(o, do_unlink=True)
PLT_T = plt_template()
for fn in (plt_state, fib_state, stain_state):
    if fn.__name__ not in [e.__name__ for e in EXTRA]: EXTRA.append(fn)
