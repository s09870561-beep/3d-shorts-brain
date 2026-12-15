# Veins v3 polish patch (2026-12-09). exec AFTER bg_init.py in the same namespace; v2 files stay untouched.
# What it changes (see veins/V3_DIRECTION.md):
#  camera : S03 tourniquet->vein glide re-blocked (no giant band / empty-skin frames), S07-S08 fold seen from the side,
#           S11 bruise framed close, S12 skin/egg pushes keep shape, slow creep on every hold, loop-safe handheld drift
#  acting : patient's fingers tense as the needle goes in; nurse hand per-finger grip, arcs in from off-frame, overshoot on press
#  look   : leaked blood low and wide (no jelly bean), less plastic blood, matte cotton, vein fades into tissue at the window wall,
#           bigger / stronger bruise, eggshell transition card (no navy noise)
#  tech   : fractional frames (true sub-frame motion blur)
import math, bpy

def _swap(lst, fn):
    for i, e in enumerate(lst):
        if e.__name__ == fn.__name__: lst[i] = fn; return
    lst.append(fn)

# ------------------------------------------------------------------ camera
TQ2 = pose((-0.040, 0.0, -0.006), -104, 52, .27, -38, 45, 0.02, 12)              # band at the top, elbow + bulging vein below
TQ2b = pmod(TQ2, t=(-0.030, 0.0, -0.006), dist=.255)
GLIDE2 = pose((0.000, 0.0, -0.004), -110, 46, .165, -40, 52, 0.04, 20, fp=(0.0, 0.0, 0.0))   # window centred as it irises open
SIDE = pose((0.10, 0.0, 0.03), -88, 18, .62, -62, 40, 0.0, 8)                    # fold seen side-on: the hinge reads
SIDE2 = pmod(SIDE, t=(0.07, 0.0, 0.035), dist=.50)
PINCH = pose((EXIT.x, EXIT.y, EXIT.z - 0.0004), -100, 45, .022, -30, 40, 0.0, 20)   # inside the crook: side-on to the vein, sees it flatten
COTC = pose((0.034, 0.004, 0.012), -95, 32, .20, -55, 45, 0.0, 10)          # the cotton going down reads
CROOK2 = pose((0.02, 0.0, 0.03), -96, 26, .30, -55, 45, 0.0, 10)
BRZ_C = (0.022, 0.002, 0.002)
BRZ = pose(BRZ_C, -100, 58, .26, -35, 45, 0.0, 12)
SKIN2 = pose((0.024, 0.002, 0.0015), -100, 62, .058, -35, 50, 0.06, 14)

def cam_keys():
    K = [
        (1, START, "lin"), (46, HERO, "io5"),
        (74, pmod(HERO, dist=HERO["dist"] * .975), "lin"), (82, pmod(HERO, dist=.086), "io"),
        (104, pmod(ARM, dist=.40), "io5"), (108, ARM, "out"),
        (142, pmod(ARM, t=(0.02, 0, 0), dist=.36), "io"), (151, pmod(ARM, t=(0.02, 0, 0), dist=.355), "lin"),
        (160, ARM, "in2"), (168, pmod(ARM, dist=.41), "lin"),
        (184, TQ2, "io"), (204, TQ2b, "lin"), (222, GLIDE2, "io"), (234, HERO, "io"), (263, pmod(HERO, dist=HERO["dist"] * .975), "lin"),
        (280, pmod(HERO, dist=HERO["dist"] * .965), "lin"), (303, WIDE, "io"), (333, pmod(WIDE, dist=WIDE["dist"] * .97), "lin"),
        (380, CUT, "io"), (385, CUT, "lin"), (388, pmod(CUT, dist=.056), "out"), (399, pmod(MACRO, dist=.038), "in2"),
        (402, MACRO, "out"), (421, MACRO, "lin"), (496, MACRO2, "io"), (529, pmod(MACRO2, dist=MACRO2["dist"] * .97), "lin"),
        (548, COTC, "io5"), (563, pmod(COTC, dist=COTC["dist"] * .95), "lin"), (576, SIDE, "io5"), (600, SIDE2, "io"), (607, PINCH, "io5"),
        (632, pmod(PINCH, dist=PINCH["dist"] * .94), "lin"), (669, MACRO, "io"), (704, pmod(MACRO, dist=MACRO["dist"] * .96), "lin"), (739, WIDE, "io"),
        (758, ARM, "io5"), (808, pmod(ARM, dist=.40), "lin"), (832, THUMB, "io"),
        (850, FAT, "io5"), (877, FAT2, "io"), (890, BRZ, "io"),
    ]
    st = BRZ
    for i, (a, b) in enumerate(((891, 896), (910, 915), (931, 936), (950, 955))):
        nxt = pmod(BRZ, dist=BRZ["dist"] * (0.92 ** (i + 1)))
        K += [(a, st, "lin"), (b, nxt, "out")]; st = nxt
    K += [(973, pmod(st, dist=st["dist"] * .985), "lin"), (983, pmod(st, dist=st["dist"] * 1.05), "io"), (1013, SKIN2, "io")]
    return K
CAMK = cam_keys()

def drift(f):
    """slow handheld drift (rad), zero on frame 1 and on the loop tail so 1076 == 1"""
    env = ss(f, 2, 14) * (1 - ss(f, 1046, 1058))
    if env <= 0: return [0., 0., 0.]
    a = 0.0011 * env
    return [a * (math.sin(f * .043 + .3) + .5 * math.sin(f * .101 + 1.9)),
            a * (math.sin(f * .037 + 2.2) + .5 * math.sin(f * .089 + .7)),
            a * .5 * math.sin(f * .029 + 4.1)]

def shake(f):
    s = [0., 0., 0.]
    for f0, amp in ((49, .010), (152, .012), (399, .006), (613, .007), (681, .014), (809, .004)):
        t = f - f0
        if 0 <= t < 14:
            a = amp * math.exp(-t / 3.)
            s[0] += a * math.sin(t * 2.9); s[1] += a * .7 * math.sin(t * 3.7 + 1)
    return s

VARIANT = None       # "S" = skin view kept past the swap, "N" = egg view before the swap / pushing into the egg at the loop
def variant_pose(f):
    EGGC, NESTW, NESTH, EGGIN = nest_poses()
    if VARIANT == "S" and f > 1013: return pmod(SKIN2, dist=SKIN2["dist"] * (1 - 0.035 * (f - 1013)))
    if VARIANT == "N" and f < 1014: return pmod(EGGC, dist=EGGC["dist"] * (1 - 0.03 * (1014 - f)))
    if VARIANT == "N" and f >= 1060: return pmod(EGGIN, dist=EGGIN["dist"] * math.exp(-(f - 1059) * EGG_PUSH))
    return None
EGG_PUSH = .03
def cam_state(f):
    p = variant_pose(f) or cam_pose(f)
    s = shake(f); d = drift(f)
    apply_pose(p, [s[i] + d[i] for i in range(3)])
    return p

# nest: tighter, so the nest fills the frame and never floats
def nest_poses():
    nd = bpy.app.driver_namespace["vw_nest"]; r_ = nd["r"]
    EGGC = pose((0., -0.003, r_ * 0.55), -95, 66, .032, -30, 50, 0., 20, sp="N")
    NESTW = pose((0., 0.004, -0.004), -100, 30, .215, -12, 50, 0.04, 10, sp="N", fp=(0, 0, 0))
    NESTH = pmod(NESTW, az=-93, dist=.20)
    EGGIN = pose((0., -0.002, r_ * 0.2), -98, 55, .060, -20, 50, 0., 14, sp="N")
    return EGGC, NESTW, NESTH, EGGIN

# ------------------------------------------------------------------ patient's hand: tension while the needle goes in
FSIGN = -1.      # sign of a finger curl on the "fingers"/"hand" bones' local X (checked on a test frame)
def fingers_state(f):
    """patient's hand: tenses while the needle goes in (6-40), relaxes; wrist + fingers lag the elbow fold (follow-through)"""
    lt = loop_tau(f)
    t = lt if lt is not None else f
    tense = ss(t, 1, 18) * (1 - ss(t, 60, 90))
    trem = 0.6 * math.sin(t * 1.7) * tense
    lag = flex(f) - flex(f - 3) if lt is None else 0.
    fold = ss(f, 578, 596) * (1 - ss(f, 633, 655)) if lt is None else 0.
    rig = D.objects["ARM_RIG"]
    pb = rig.pose.bones["fingers"]; pb.rotation_mode = "XYZ"
    pb.rotation_euler = (R(FSIGN * (16 * tense + trem + 0.25 * lag + 6 * fold)), 0, 0)
    ph = rig.pose.bones["hand"]; ph.rotation_mode = "XYZ"
    ph.rotation_euler = (R(FSIGN * (4 * tense + 0.35 * lag)), 0, 0)

# ------------------------------------------------------------------ nurse hand: per-finger grip, arcs in, overshoot on press
FING = {"index": 16, "middle": 22, "ring": 28, "little": 34}
SPREAD = {"index": -4, "middle": 0, "ring": 4, "little": 9}
def place_hand(thumb_at, xdir, ydir, curl):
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
        fn = pb.name[:-1]; seg = pb.name[-1]
        k = {"1": 1.0, "2": .55, "3": .3}[seg]
        base = FING.get(fn, 35) * (curl / 40.)
        pb.rotation_euler = (R(-base * k), 0, R(SPREAD.get(fn, 0) * (seg == "1")))

HX_S07 = V((0.6, -0.45, -0.65))      # S07: thumb sets the cotton down from above
HX_S09 = V((0.3, -0.6, -0.75))       # S09: thumb on the cotton, fingers wrap the near side of the forearm (a real press grip)
COT_K = 1.3          # a real cotton ball is ~2.2 cm: the 1.7 cm one read as a pearl at arm distance
def _arc(a, away):
    """0 = on the cotton, 1 = away; comes in on an arc (higher at the middle) so it reads as a reach, not a slide"""
    return away * a + V((0, 0, 0.05)) * math.sin(math.pi * min(1., a)) * .6

def hand_state(f):
    H = D.objects["GHAND"]; S_ = D.objects["GSLEEVE"]; C_ = D.objects["COTTON"]
    cp = cot_pos()
    away = V((0.05, 0.20, 0.16))
    curl = 38.
    if 522 <= f < 568:
        k = ss(f, 524, 541) * (1 - ss(f, 549, 566))
        a = 1 - k
        settle = damp(f - 541, 0.002, 6., 2.) if f >= 541 else 0.         # tiny overshoot as it sets the cotton down
        on, press = True, 0.
        cot_vis = f >= 524
        cot = (cp + _arc(a, away) + V((0, 0, 0.002)) * (1 - ss(f, 541, 544))) if f < 544 else cp
        th_extra = V((0, 0, -settle))
        curl = 30 + 12 * ss(f, 536, 543) - 10 * ss(f, 549, 556)
    elif 786 <= f < 893:
        k = ss(f, 788, 805) * (1 - ss(f, 879, 891))
        a = 1 - k
        on = True
        # anticipation lift (805-807), press (808-811) with overshoot, holds
        press = .3 * ss(f, 808, 812) * (1 - ss(f, 876, 882)) + .7 * bump(f, 808, 810, 816)
        cot_vis = True
        cot = cp + _arc(a, away) * (1. if f > 870 else 0.)
        th_extra = V((0, 0, 0.003 * bump(f, 803, 806, 808)))
        curl = 34 + 16 * ss(f, 800, 809)
    else:
        on, a, press, th_extra = False, 1., 0., V()
        cot_vis = (544 <= f < 656) or (740 <= f < 788)
        cot = cp
    H.hide_render = not on; H.hide_viewport = not on; S_.hide_render = not on; S_.hide_viewport = not on
    C_.hide_render = not cot_vis; C_.hide_viewport = not cot_vis
    squash = 1 - 0.28 * press
    K_ = COT_K
    cot = cot + V((0, 0, COT_SIZE * 0.32 * (K_ - 1)))
    C_.matrix_basis = M.Translation(cot - V((0, 0, K_ * COT_SIZE * 0.32 * (1 - squash)))) @ M.Diagonal((K_ * (1 + .12 * press), K_ * (1 + .12 * press), K_ * squash, 1))
    if on:
        th = cot + V((0, 0, K_ * COT_SIZE * 0.30 * squash)) + _arc(a, away) + th_extra
        place_hand(th, HX_S07 if f < 700 else HX_S09, HY, curl + 10 * press)


# ------------------------------------------------------------------ leaked blood: low and wide, never a bead
_leak_elems_v2 = leak_elems
_pr = np.random.default_rng(11)
POOL_LOBES = [(math.cos(a) * d, math.sin(a) * d * .8, kr) for a, d, kr in
              zip(np.linspace(0, 2 * math.pi, 8, endpoint=False) + _pr.uniform(-.3, .3, 8), _pr.uniform(.45, 1.05, 8), _pr.uniform(.28, .46, 8))]
def leak_elems(f):
    out = []
    for co, r, s_ in _leak_elems_v2(f):
        sx, sy, sz = s_
        if sz > 0.6:                       # the round bead over the front hole -> a flat wet film hugging the vein
            out.append((co - V((0, 0, r * .25)), r * .82, (sx * 1.35, sy * 1.25, sz * .5)))
        elif sz < 0.45 and r > 0.0011:     # the floor pool -> an irregular thin spill (many lobes), never one smooth bean
            out.append((co, r * .5, (1.5, 1.2, .22)))
            for k, (dx, dy, kr) in enumerate(POOL_LOBES):
                w = .00006 * math.sin(f * .09 + k * 1.3)
                out.append((co + V((dx * r * 1.1 + w, dy * r * 1.1 - w, -r * .03)), r * kr, (1.45, 1.15, .2)))
        else:
            out.append((co, r, s_))
    return out

def blood_look():
    m = D.materials["Blood"]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if not b.inputs["Roughness"].links: b.inputs["Roughness"].default_value = .2
    b.inputs["Coat Weight"].default_value = .25; b.inputs["Coat Roughness"].default_value = .12

def cotton_look():
    C_ = D.objects["COTTON"]; m = C_.data.materials[0]
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for s_ in ("Base Color", "Roughness"):
        for l in list(b.inputs[s_].links): nt.links.remove(l)
    b.inputs["Base Color"].default_value = (.74, .73, .70, 1)
    b.inputs["Roughness"].default_value = .97
    b.inputs["Specular IOR Level"].default_value = .12
    b.inputs["Coat Weight"].default_value = 0.
    b.inputs["Sheen Weight"].default_value = 1.; b.inputs["Sheen Roughness"].default_value = .6
    b.inputs["Subsurface Weight"].default_value = .45; b.inputs["Subsurface Radius"].default_value = (.003, .003, .003)
    if not any(n.label == "fibre" for n in nt.nodes):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexWave"); nz.label = "fibre"; nz.inputs["Scale"].default_value = 900.; nz.inputs["Distortion"].default_value = 14.
        nz.inputs["Detail"].default_value = 3.
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .0002
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        for l in list(b.inputs["Normal"].links): nt.links.remove(l)
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])

# ------------------------------------------------------------------ vein dives into the tissue at the window wall (no blue capsule end)
def vein_wall_fade():
    WA_, WB_ = 0.040, 0.021
    for mn in ("VeinGlass", "VeinInner"):
        m = D.materials[mn]; nt = m.node_tree
        if any(n.label == "wallfade" for n in nt.nodes): continue
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "vrest"
        sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(at.outputs["Vector"], sx.inputs[0])
        def mth(op, a, b_=None):
            n = nt.nodes.new("ShaderNodeMath"); n.operation = op
            for i, v in enumerate((a, b_)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: nt.links.new(v, n.inputs[i])
            return n.outputs[0]
        ex = mth("POWER", mth("DIVIDE", sx.outputs[0], WA_), 2.)
        ey = mth("POWER", mth("DIVIDE", sx.outputs[1], WB_), 2.)
        e = mth("SQRT", mth("ADD", ex, ey))
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.label = "wallfade"
        nt.links.new(e, mr.inputs[0]); mr.inputs[1].default_value = .56; mr.inputs[2].default_value = .74
        mr.inputs[3].default_value = 0.; mr.inputs[4].default_value = .92
        fade = mr.outputs[0]
        bc = b.inputs["Base Color"]
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(fade, mx.inputs[0])
        if bc.links: nt.links.new(bc.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = bc.default_value
        mx.inputs[7].default_value = (*lin("#2A0A12"), 1); nt.links.new(mx.outputs[2], bc)
        # the glass gets opaque (tissue-shadowed) as it enters the wall
        ai = b.inputs["Alpha"]; src = ai.links[0].from_socket if ai.links else None
        mxa = nt.nodes.new("ShaderNodeMath"); mxa.operation = "MAXIMUM"
        if src is not None: nt.links.new(src, mxa.inputs[0])
        else: mxa.inputs[0].default_value = ai.default_value
        nt.links.new(fade, mxa.inputs[1]); nt.links.new(mxa.outputs[0], ai)
        em = b.inputs.get("Emission Strength")
        if em is not None and em.links:
            mu = mth("MULTIPLY", em.links[0].from_socket, mth("SUBTRACT", 1., fade)); nt.links.new(mu, em)

# ------------------------------------------------------------------ bruise: bigger, stronger (S11)
_skin_state_v2 = skin_state
def skin_state(f):
    _skin_state_v2(f)
    if 300 <= f < 1059 and f >= 880:
        sc["bz_r"] = keys(f, [(880, .012), (891, .024), (973, .026)])
        sc["bz_a"] = keys(f, [(880, 0), (891, 1.25)])
    if 990 <= f < 1059:
        sc["egg"] = keys(f, [(996, 0), (1016, .35)])      # stop short of a flat mint fill: the dissolve carries the rest

# ------------------------------------------------------------------ eggshell transition card (replaces the navy-noise card)
def card_setup():
    o = D.objects.get("FX_CARD")
    if o: D.objects.remove(o, do_unlink=True)
    s = NT(mat_replace("FXCard"))
    uv = s.tc("UV"); u, v, _ = s.sep(uv)
    du = s.f("MULTIPLY", s.f("SUBTRACT", u, .5), 1.); dv = s.f("MULTIPLY", s.f("SUBTRACT", v, .5), 1.0)
    ell = s.f("SQRT", s.f("ADD", s.f("POWER", s.f("DIVIDE", du, .5), 2.), s.f("POWER", s.f("DIVIDE", dv, .28), 2.)))
    hole = s.prop("card_hole")
    crack = s.noise(uv, 7., 3, .65)
    edge = s.f("ADD", hole, s.f("MULTIPLY", s.f("SUBTRACT", crack, .5), .16))
    keep = s.mr(ell, s.f("SUBTRACT", edge, .012), edge, 0., 1., True)
    a = s.f("MULTIPLY", keep, s.prop("card_a"))
    mott = s.mr(s.noise(uv, 5., 4, .62), .35, .68, 0, 1, True)
    egc = s.mix(mott, (.30, .55, .51), (.47, .72, .67))
    chalk = s.mr(s.noise(uv, 90., 2, .5), .55, .8, 0, 1, True)
    egc = s.mix(s.f("MULTIPLY", chalk, .18), egc, (.70, .86, .82))
    # curved-shell shading: darker toward the card edges so it reads as a surface right at the lens
    vig = s.mr(s.f("SQRT", s.f("ADD", s.f("POWER", du, 2.), s.f("POWER", dv, 2.))), .15, .75, 1., .62, True)
    egc = s.mix(s.f("SUBTRACT", 1., vig), egc, (.16, .32, .30))
    rimc = s.mr(ell, s.f("SUBTRACT", edge, .012), s.f("ADD", edge, .05), 1., 0., True)
    c = s.mix(s.f("MULTIPLY", rimc, s.f("GREATER_THAN", hole, .02)), egc, (.86, .92, .88))      # chalky broken-shell lip
    em = s.emis(c, 1.15)
    sh = s.mixs(a, s.transp(), em)
    m = s.fin(sh); m.surface_render_method = "BLENDED"
    me = D.meshes.new("FX_CARD"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.update()
    uvl = me.uv_layers.new()
    for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uvl.data[i].uv = (x, y)
    me.materials.append(m)
    o = D.objects.new("FX_CARD", me); link(o, "07_Camera"); o.parent = D.objects["Camera"]
    for k in ("card_a", "card_hole", "card_blue"):
        if k not in sc: sc[k] = 0.0
    return o

def card_state(f):
    a = 0.                                    # v3: no card; the swaps are match-dissolve / iris composites (post_v3.py)
    hole = keys(f, [(1060, 0), (1074, 1.7)], "in2") if f >= 1059 else 0.
    if f >= 1075: a = 0.
    sc["card_a"] = a; sc["card_hole"] = hole; sc["card_blue"] = 0.
    o = D.objects["FX_CARD"]; on = a > 0.001
    o.hide_render = not on; o.hide_viewport = not on
    cd = D.objects["Camera"].data
    d = 0.0035; hh = d * (cd.sensor_height / 2) / cd.lens * 1.25
    o.matrix_basis = M.Translation((0, 0, -d)) @ M.Diagonal((hh * 1080 / 1920 * 1.1, hh, 1, 1))

# ------------------------------------------------------------------ master (fractional frames allowed)
def state(f):
    sc.frame_current = int(math.floor(f + 1e-6))
    window_state(f); skin_state(f); tq_state(f); light_state(f)
    for fn in PRE: fn(f)
    needle_state(f)
    vein_deform(push_b(f), tear_b(f), tug_t(f), pinch_amt(f), stretch_amt(f))
    cells_state_f(f); leak_state(f)
    for fn in EXTRA: fn(f)
    cam_state(f)
    for fn in POST: fn(f)
    bpy.context.view_layer.update()

_win_open_v2 = win_open
def win_open(f):
    if 598 <= f < 740:
        return ss(f, 603.6, 606)                 # opens only once the camera is at the skin (no vessel stub poking out of the crease)
    return _win_open_v2(f)

# 3) the pinch: fold squeezes (578-596), elbow settles over the cotton and crushes harder (606-614), straightening releases (633-655)
def pinch_amt(f):
    if 560 <= f < 660: return (.55 * ss(f, 578, 596) + .6 * ss(f, 607, 613.5) - .05 * bump(f, 613.5, 616, 622)) * (1 - ss(f, 633, 652))
    if 773 <= f < 809: return 0.25 * bump(f, 773, 782, 800)
    return 0.

def _pinch_pts(P_, pin):
    """same squash as the vein wall (vein_deform), applied to clot points (window space, Nx3)"""
    if pin <= 0 or len(P_) == 0: return P_
    c = VPATH(P_[:, 0]); off = P_ - c
    wp = np.exp(-((P_[:, 0] - 0.004) / 0.016) ** 2) * pin
    off[:, 2] *= (1 - 0.72 * wp); off[:, 1] *= (1 + 0.30 * wp)
    c = c.copy(); c[:, 2] -= 0.0016 * wp; c[:, 1] += 0.0012 * wp * np.sin((P_[:, 0] - 0.004) / 0.008)
    return c + off

def clot_pinch(f):
    pin = pinch_amt(f)
    if pin <= 0: return
    ob = D.objects.get("PLATELETS")
    if ob and not ob.hide_render:
        co = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", co)
        ob.data.vertices.foreach_set("co", _pinch_pts(co.reshape(-1, 3), pin).ravel().astype(np.float32)); ob.data.update()
    fb = D.objects.get("FIBRIN")
    if fb and not fb.hide_render:
        for sp in fb.data.splines:
            P_ = np.array([tuple(q.co)[:3] for q in sp.points])
            for q, v in zip(sp.points, _pinch_pts(P_, pin)): q.co = (v[0], v[1], v[2], 1.)

def v3_setup():
    blood_look(); cotton_look(); vein_wall_fade(); card_setup()
    _swap(PRE, hand_state); _swap(PRE, fingers_state)
    _swap(POST, card_state)
    _swap(EXTRA, clot_pinch)
v3_setup()
