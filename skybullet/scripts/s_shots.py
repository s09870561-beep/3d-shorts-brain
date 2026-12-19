"""SKY BULLET - the whole reel as a function of the frame. go(f) (f may be fractional: motion-blur subframes)
puts camera, bullet, rifle, people, light, world and FX in place for frame f (1-1201). Frames follow SHOT_TABLE_v1.md
and skybullet_timestamps.json. exec this file, then register(): frame_change_pre -> go(frame + subframe)."""
import bpy, math, json, os, numpy as np
from mathutils import Vector, Quaternion, Matrix
D = bpy.data; S = bpy.context.scene; N = 1201
V = lambda *a: Vector(a)
SCR = r"D:\3d shorts\skybullet\scripts"
cl = lambda v, a=0., b=1.: max(a, min(b, v))
def k_(f, a, b): return cl((f - a) / (b - a))
def eio(u): return u * u * (3 - 2 * u)
def eio5(u): return u ** 3 * (u * (6 * u - 15) + 10)
def eo(u, p=3): return 1 - (1 - u) ** p
def ei(u, p=3): return u ** p
lp = lambda a, b, k: a + (b - a) * k
def vl(a, b, k): return Vector(a).lerp(Vector(b), k)
def noise(t, s=0): return math.sin(t * 1.9 + s) + .5 * math.sin(t * 4.3 + s * 2.1) + .25 * math.sin(t * 9.1 + s * 3.7)
def overshoot(f, a, b, o=.08):
    u = k_(f, a, b * 1.0); w = eo(u, 3)
    if f > a: w += o * math.sin(math.pi * k_(f, a, a + 1.6 * (b - a))) * (1 - k_(f, b, b + .8 * (b - a)))
    return w

# ---------------------------------------------------------------- scene handles
RIG = D.objects["CAM_RIG_MASTER"]; CAM = D.objects["CAM"]; CD = CAM.data
BUL = D.objects["BULLET"]; SUN = D.objects["SUN"]
RIF = D.objects["RIFLE_ROOT"]; MZ = D.objects["T_MUZZLE"]
OB = D.objects
def o_(n): return OB.get(n)
TARGET = Vector((-1030.0, -2843.3, -17.84))
MZ0 = Vector((-0.1441, -0.1210, 2.2090))           # muzzle, rifle straight up
FPS = 30.0

# remember rest states once (rifle pose, Eric pose, balloon H4, sun)
ST = bpy.app.driver_namespace.setdefault("sky_state", {})
def remember():
    if "rif" not in ST:
        ST["rif"] = RIF.matrix_world.copy()
    P = os.path.join(SCR, "eric_hold_pose.json")
    if not os.path.exists(P):
        a = OB["ERIC_RIG"]; json.dump({pb.name: [list(pb.rotation_quaternion), list(pb.location)] for pb in a.pose.bones}, open(P, "w"))
    ST["eric"] = json.load(open(P))
    if "h4" not in ST: ST["h4"] = OB["BAL_H4"].matrix_world.translation.copy()
remember()

def eric_look_up():
    """S03: head tipped further back, eyes on the sky (on top of the hold pose)"""
    if ST.get("lookup"): return
    global _ik
    if _ik is None:
        g = {}; exec(compile(open(os.path.join(SCR, "arm_ik.py"), encoding="utf8").read(), "arm_ik", "exec"), g); _ik = g
    a = OB["ERIC_RIG"]; ax = (a.matrix_world.inverted().to_3x3() @ V(1, 0, 0)).normalized()   # his left-right axis (he faces -Y)
    for n, deg in (("neck_06", -8), ("head_07", -68)):   # hold pose has the head pitched 51 deg DOWN; this tips it ~25 deg back
        _ik["_rotate_pb"](a.pose.bones[n], Quaternion(ax, math.radians(deg)))
    bpy.context.view_layer.update()
    for side, tw, tp in (("r", "T_WRIST_R", "T_POLE_R"), ("l", "T_WRIST_L", "T_POLE_L")):
        _ik["reach"](side, OB[tw].matrix_world.translation, OB[tp].matrix_world.translation, iters=3)
    ST["lookup"] = True

def set_eric_hold():
    ST["lookup"] = False
    a = OB["ERIC_RIG"]
    for n, (q, l) in ST["eric"].items():
        pb = a.pose.bones.get(n)
        if pb: pb.rotation_quaternion = q; pb.location = l

# ---------------------------------------------------------------- camera
def camera(loc, look, lens, roll=0.0, f=0.0, hand=0.0, shake=0.0, fstop=None, focus=None, clip=(.05, 30000)):
    loc = Vector(loc); look = Vector(look); d = (look - loc).length; t = f / FPS
    if hand or shake:
        j = V(noise(t, 1), noise(t, 5), noise(t, 9)) * hand * .004 * d + V(math.sin(f * 2.7), math.sin(f * 3.9 + 1), math.sin(f * 3.1 + 2)) * shake * .01 * d
        look = look + j; loc = loc + j * .25
    q = (look - loc).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)
    RIG.location = loc; RIG.rotation_mode = "QUATERNION"; RIG.rotation_quaternion = q; CD.lens = lens
    CD.clip_start, CD.clip_end = clip
    if fstop:
        CD.dof.use_dof = True; CD.dof.aperture_fstop = fstop; CD.dof.focus_object = None
        CD.dof.focus_distance = (Vector(focus) - loc).length if focus is not None else d
    else:
        CD.dof.use_dof = False

def sun(mode):
    l = SUN.data
    if mode == "night": l.energy = 0.0; return
    l.energy = 4.5
    if mode == "hero": SUN.rotation_quaternion = Quaternion(SUN["q_hero"])
    else:   # air: same azimuth, 30 deg, longer shadows on the city
        d = Vector((0.58, -0.21, 0)).normalized(); el = math.radians(30)
        SUN.rotation_quaternion = Vector((d.x * math.cos(el), d.y * math.cos(el), math.sin(el))).to_track_quat("Z", "Y")

def mist(v):
    n = S.compositing_node_group.nodes.get("MIST_AMT")
    if n and abs(n.inputs[1].default_value - v) > 1e-4: n.inputs[1].default_value = v

def world(night=0.0, miami=0.0):
    mist(0.0 if night > .5 else .55)
    if S.get("night") != night or S.get("miami") != miami:
        S["night"] = night; S["miami"] = miami; S.world.update_tag(); S.update_tag()

# ---------------------------------------------------------------- visibility (render + viewport)
GROUPS = {
    "miami": lambda o: o.name.startswith("MI_") or o.name in ("MG_ROOT", "BOAT_ROOT", "wooden_bucket_01", "wooden_bucket_01_handle"),
}
VIS = {}
def show(name, on):
    o = OB.get(name)
    if o is None: return
    if VIS.get(name) != on or o.hide_render == on:
        o.hide_render = not on; o.hide_viewport = not on; VIS[name] = on
def show_tree(root, on):
    o = OB.get(root)
    if o is None: return
    st = [o]
    while st:
        x = st.pop(); show(x.name, on); st += list(x.children)
_miami_names = None
def show_miami(on):
    global _miami_names
    if _miami_names is None: _miami_names = [o.name for o in OB if GROUPS["miami"](o)]
    for n in _miami_names:
        if n in ("MG_ROOT", "BOAT_ROOT", "wooden_bucket_01"): show_tree(n, on)
        else: show(n, on)
FXN = ["STREAKS", "PIN", "LBL_pr", "FLASH2"] + ["RIPPLE_%02d" % i for i in range(14)] + ["SHREDS", "FLASH", "FLASH_L", "SMOKE", "CONFETTI", "WAKE", "GLINT", "TRACER", "TRAIL", "LADDER", "LADDER_tick_828", "LADDER_tick_2700",
       "GHOST_BURJ", "LBL_828", "LBL_burj", "LBL_27", "GYRO", "ARROW_drag0", "ARROW_drag1", "ARROW_drag2", "ARROW_grav", "ARROW_tail",
       "DENT", "DUST", "GHOST_ARC", "BRACKET", "LBL_3km"]
def fx_only(on_list):
    for n in FXN: show(n, n in on_list)
def amt(name, v):
    o = OB.get(name)
    if o is not None and o.get("amt") != v: o["amt"] = float(v)

# ---------------------------------------------------------------- clouds: hide the ones that would block a shot's view corridor
_CL = None
def clouds_clear_of(a=None, b=None, r=0.0):
    global _CL
    if _CL is None: _CL = [(o.name, o.location.copy(), o.scale.x * 300) for o in OB if o.name.startswith("CLOUD_")]
    for n, c, rad in _CL:
        on = True
        if a is not None:
            ab = b - a; t = cl((c - a).dot(ab) / ab.length_squared); on = (a + ab * t - c).length > r + rad
        show(n, on)

# ---------------------------------------------------------------- bullet
def bullet(pos, nose, spin_deg=0.0, scale=1.0):
    q = Vector(nose).normalized().to_track_quat("X", "Z") @ Quaternion((1, 0, 0), math.radians(spin_deg))
    BUL.location = pos; BUL.rotation_mode = "QUATERNION"; BUL.rotation_quaternion = q; BUL.scale = (scale,) * 3; show("BULLET", True)

def set_trail(pts, radius):
    cu = OB["TRAIL"].data; sp = cu.splines[0]; n = len(sp.points)
    P = np.array(pts, float)
    if len(P) != n:   # resample to n points
        t0 = np.linspace(0, 1, len(P)); t1 = np.linspace(0, 1, n); P = np.c_[[np.interp(t1, t0, P[:, i]) for i in range(3)]].T
    for p, q in zip(sp.points, P): p.co = (q[0], q[1], q[2], 1); p.radius = 1.0
    cu.bevel_depth = radius

# ---------------------------------------------------------------- confetti (S01a burst from two cannons by the parapet)
_rng = np.random.default_rng(3); NC = 360
C_ORG = np.array([[-3.2, -3.6, 1.0], [3.4, -3.1, 1.0]])
C_SRC = _rng.integers(0, 2, NC)
C_V0 = np.c_[_rng.normal(0, 1.3, NC), _rng.normal(0, 1.3, NC), _rng.uniform(7.5, 10.5, NC)]
C_V0[:, 0] += np.where(C_SRC == 0, 1.2, -1.2)
C_SPIN = _rng.uniform(0, 6.28, (NC, 3)); C_W = _rng.uniform(4, 12, (NC, 3)); C_PH = _rng.uniform(0, 6.28, NC)
QUAD = np.array([[-.014, -.009, 0], [.014, -.009, 0], [.014, .009, 0], [-.014, .009, 0]])
def confetti(f, t0=1.0):
    me = OB["CONFETTI"].data; t = max(0.0, (f - t0) / FPS)
    # fast rise with heavy drag, then a slow flutter down (terminal ~0.6 m/s) with side drift
    tau = .25; vt = .6
    up = C_V0 * tau * (1 - np.exp(-t / tau))
    pos = C_ORG[C_SRC] + up
    pos[:, 2] -= vt * t
    pos[:, 0] += .25 * np.sin(t * 2.1 + C_PH); pos[:, 1] += .25 * np.cos(t * 1.7 + C_PH)
    ang = C_SPIN + C_W * t
    ca, sa = np.cos(ang), np.sin(ang)
    out = np.zeros((NC, 4, 3))
    for k in range(4):
        x, y = QUAD[k, 0], QUAD[k, 1]
        v = np.c_[x * ca[:, 2] - y * sa[:, 2], x * sa[:, 2] + y * ca[:, 2], np.zeros(NC)]
        v = np.c_[v[:, 0], v[:, 1] * ca[:, 0], v[:, 1] * sa[:, 0]]
        v = np.c_[v[:, 0] * ca[:, 1] + v[:, 2] * sa[:, 1], v[:, 1], -v[:, 0] * sa[:, 1] + v[:, 2] * ca[:, 1]]
        out[:, k] = pos + v
    out[:, :, 2] = np.maximum(out[:, :, 2], .003)
    me.vertices.foreach_set("co", out.ravel().astype(np.float32)); me.update()

# ---------------------------------------------------------------- dust puff (S07)
_rd = np.random.default_rng(9); ND = 80; D_V = np.c_[_rd.normal(0, .35, ND), _rd.normal(0, .35, ND), _rd.uniform(.2, .9, ND)]; D_S = _rd.uniform(.004, .012, ND)
def dust(f, t0, org):
    me = OB["DUST"].data; t = max(0., (f - t0) / FPS); tau = .12
    pos = np.array(org) + D_V * tau * (1 - np.exp(-t / tau)); pos[:, 2] -= .05 * t
    s = D_S * (1 + 3 * t)
    q = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float)
    out = pos[:, None, :] + q[None] * s[:, None, None]
    me.vertices.foreach_set("co", out.ravel().astype(np.float32)); me.update()
    amt("DUST", max(0., 1 - t / .9) * .8)

# ---------------------------------------------------------------- balloon shreds (S01b pop, f37)
_rs = np.random.default_rng(13); NS = 40
S_V = np.c_[_rs.normal(0, 1.0, NS), _rs.normal(0, 1.0, NS), _rs.normal(.6, .8, NS)]; S_S = _rs.uniform(.003, .009, NS); S_A = _rs.uniform(0, 6.28, (NS, 2)); S_W = _rs.uniform(-25, 25, (NS, 2))
def shreds(f, t0, org):
    o = OB.get("SHREDS")
    if o is None: return
    me = o.data; t = max(0., (f - t0) / FPS); tau = .06
    pos = np.array(org) + S_V * .16 + S_V * 1.4 * tau * (1 - np.exp(-t / tau)); pos[:, 2] -= .8 * t * t
    a = S_A + S_W * t; ca, sa = np.cos(a), np.sin(a)
    out = np.zeros((NS, 4, 3))
    for k, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        out[:, k] = pos + np.c_[x * S_S * ca[:, 0], y * S_S * sa[:, 1], (x * sa[:, 0] + y * ca[:, 1]) * S_S * .6]
    me.vertices.foreach_set("co", out.ravel().astype(np.float32)); me.update()

# ---------------------------------------------------------------- rifle tilt (S08a) and Eric's arms
U_T = Vector((TARGET.x, TARGET.y, 0)).normalized()
PIV = Vector((-0.30, -0.08, 1.10))   # butt in the shoulder pocket
_ik = None
def rifle_tilt(theta):
    global _ik
    R = Matrix.Translation(PIV) @ Matrix.Rotation(theta, 4, Vector((0, 0, 1)).cross(U_T)) @ Matrix.Translation(-PIV)
    RIF.matrix_world = R @ ST["rif"]
    if ST.get("tilt") == round(theta, 4) and not ST.get("lookup"): return
    ST["tilt"] = round(theta, 4)
    set_eric_hold()
    if _ik is None:
        g = {}; exec(compile(open(os.path.join(SCR, "arm_ik.py"), encoding="utf8").read(), "arm_ik", "exec"), g); _ik = g
    bpy.context.view_layer.update()
    for side, tw, tp in (("r", "T_WRIST_R", "T_POLE_R"), ("l", "T_WRIST_L", "T_POLE_L")):
        _ik["reach"](side, OB[tw].matrix_world.translation, OB[tp].matrix_world.translation, iters=3)

# ---------------------------------------------------------------- the vertical flight (S01b-S07)
def alt_climb(f):
    """bullet height above the rooftop in the climb shots (cheated per shot, continuous inside a shot)"""
    return 0.0

# arc of the tilted shot (S08): stored points
ARC = np.array(OB["GHOST_ARC"]["pts"], float).reshape(-1, 3)
ARC_S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ARC, axis=0), axis=1))]; ARC_S /= ARC_S[-1]
def arc_at(s):
    s = cl(s); p = Vector([np.interp(s, ARC_S, ARC[:, i]) for i in range(3)])
    s2 = cl(s + .002); q = Vector([np.interp(s2, ARC_S, ARC[:, i]) for i in range(3)])
    if s2 - s < 1e-6:
        q = p; p = Vector([np.interp(s - .002, ARC_S, ARC[:, i]) for i in range(3)])
    return p, (q - p).normalized()
def arc_s(f):   # time -> arc progress (fast out of the muzzle, slow over the apex, steady fall)
    keys = [(566, 0.0), (575, .06), (610, .28), (650, .52), (700, .80), (744, 1.0)]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if f <= b: return lp(x, y, eio(k_(f, a, b)) if a >= 610 else k_(f, a, b) ** .8)
    return 1.0
def set_arc_draw(frac):
    cu = OB["GHOST_ARC"].data; cu.bevel_factor_mapping_end = "SPLINE"; cu.bevel_factor_end = cl(frac); cu.bevel_factor_start = 0.0

# ---------------------------------------------------------------- shots
SHOTS = []
def shot(a, b):
    def deco(fn): SHOTS.append((a, b, fn)); return fn
    return deco

HERO_L = Vector(list(RIG["hero"])[:3]); HERO_Q = Quaternion(list(RIG["hero"])[3:])
HERO_B = Vector((MZ0.x, MZ0.y, 3.15))

def guests(f):
    """rooftop: Manuel dances by the far table (his own 1340-frame dance clip, offset); Nathan is not on the roof"""
    soldiers(False)
    mr = OB["MANUEL_ROOT"]; show_tree("MANUEL_ROOT", True)
    mr.location = V(3.6, 3.4, 0.0); mr.rotation_mode = "QUATERNION"
    mr.rotation_quaternion = Quaternion((0, 0, 1), math.radians(200)) @ Quaternion((1, 0, 0), math.radians(-90))
    rg = OB["MANUEL_RIG"]
    if rg.animation_data and rg.animation_data.action is None: rg.animation_data.action = D.actions["A_MANUEL_DANCE"]
    show_tree("NATHAN_ROOT", False)

def roof_common(f, flash_t=None):
    sun("hero"); world(0, 0); show_miami(False)
    show_tree("ERIC_ROOT", True); show_tree("RIFLE_ROOT", True)
    guests(f)
    h4 = OB["BAL_H4"]; alive = not (37 <= f < 1190)          # popped in S01b; back for the loop tail
    h4.matrix_world.translation = ST["h4"]; h4.scale = (1, 1, 1); show("BAL_H4", alive)
    if OB.get("STR_H4"): show("STR_H4", alive)

@shot(1, 19)
def s01a(f):
    roof_common(f); rifle_tilt(0.0)
    # f1 = flash mid-bloom (the shot). camera low behind his right shoulder, looking up the barrel into the balloons
    fl = cl(1.0 - (f - 1.0) / 4.0) ** 1.4 if f >= 1 else 1.0
    show("FLASH", fl > .01); show("FLASH_L", fl > .01); amt("FLASH", fl); OB["FLASH_L"].data.energy = 900 * fl
    show("SMOKE", True); OB["SMOKE"]["dens"] = cl(1 - (f - 1) / 18) * .9; s_ = .06 + .30 * eo(k_(f, 1, 19), 2); OB["SMOKE"].scale = (s_, s_ * 1.4, s_)
    OB["SMOKE"].location = (0, .25 + .35 * eo(k_(f, 1, 19)), 0)
    show("CONFETTI", True); confetti(f)
    kick = .06 * eo(k_(f, 1.0, 2.0)) * math.exp(-max(0, f - 2) / 2.5)          # f1 itself is the loop pose: kick starts after it
    s01a_pose(f, kick=kick, shake=3.0 * k_(f, 1.0, 2.0) * math.exp(-max(0, f - 2) / 1.8))
    # bullet just left the muzzle: hidden inside the flash
    bullet(MZ0 + V(0, 0, .25 + (f - 1) * 1.2), (0, 0, 1))
    show("BULLET", f > 2.5)
    fx_only(["FLASH", "FLASH_L", "SMOKE", "CONFETTI"] if fl > .01 else ["SMOKE", "CONFETTI"])

def _zb(f):
    if f < 29: return lp(2.62, 3.15, eio(k_(f, 20, 29)))
    return 3.15 + .045 * (f - 29) + .003 * (f - 29) ** 2 + .0009 * max(0, f - 40) ** 2.6
def chase(f):
    """S01b: bullet position and chase camera (loc, quat): locked beside the bullet until it pops the balloon, then it lets go"""
    pos = V(MZ0.x, MZ0.y, _zb(f)); off = HERO_L - HERO_B
    if f <= 38: return pos, pos + off, HERO_Q
    z38 = _zb(38); v38 = _zb(38.5) - _zb(37.5)
    zc = z38 + off.z + v38 * 8 * (1 - math.exp(-(f - 38) / 8))
    loc = V(MZ0.x, MZ0.y, 0) + V(off.x, off.y, 0) * (1 + .8 * eo(k_(f, 38, 50))) + V(0, 0, zc)
    qt = (pos + V(0, 0, .01) - loc).to_track_quat("-Z", "Y")
    return pos, loc, HERO_Q.slerp(qt, eio(k_(f, 38, 45)))
POP_C = V(MZ0.x + .012, MZ0.y - .010, _zb(37) + .0142 + .168)      # straight above: the tip meets its skin on f37
@shot(20, 67)
def s01b(f):
    roof_common(f)
    # slow-motion macro chase up through the balloons; f29 = the hero frame; f37 a balloon beside the path pops
    pos, loc, q = chase(f)
    bullet(pos, (0, 0, 1), spin_deg=f * 23)
    RIG.location = loc; RIG.rotation_mode = "QUATERNION"; RIG.rotation_quaternion = q
    j = V(noise(f / 30, 2), noise(f / 30, 7), 0) * .002; RIG.location += j
    CD.lens = 24; CD.clip_start = .004; CD.clip_end = 30000
    CD.dof.use_dof = True; CD.dof.aperture_fstop = 8.0; CD.dof.focus_distance = max(.02, (pos - loc).length)
    h4 = OB["BAL_H4"]; s4 = OB.get("STR_H4")
    popped = f >= 37.0
    h4.matrix_world.translation = POP_C
    sc_ = 1.0 + .06 * k_(f, 35.0, 37.0)
    h4.scale = (sc_,) * 3; show("BAL_H4", not popped)
    if s4: show("STR_H4", not popped)
    show("CONFETTI", True); confetti(f)
    show("SHREDS", popped); shreds(f, 37.0, POP_C)
    fx_only(["CONFETTI"] + (["SHREDS"] if popped else []))

@shot(68, 109)
def s02(f):
    show_tree("NATHAN_ROOT", False)
    sun("air"); world(0, 1.0); show_miami(False)
    # side-tracking climb, 35 mm, clouds rush down past; the bullet is ~10 % of frame height
    u = k_(f, 68, 109); z = lp(430, 1010, u); clouds_clear_of()           # ~600 m/s, close to real speed
    pos = V(MZ0.x, MZ0.y, z); bullet(pos, (0, 0, 1), spin_deg=f * 31)
    side = V(math.cos(math.radians(205)), math.sin(math.radians(205)), 0)
    loc = pos + side * .23 + V(0, 0, -.045 + .015 * math.sin(f * .3)); look = pos + V(0, 0, .004)
    camera(loc, look, 35, roll=math.radians(2), f=f, hand=.6, fstop=5.6, focus=pos, clip=(.01, 30000))
    show("WAKE", True); amt("WAKE", .16)
    fx_only(["WAKE"])

@shot(110, 150)
def s03(f):
    roof_common(f); rifle_tilt(0.0)
    # whip down from the sky to his face (110-114), hold, then rack focus up past his ear to the glint that turns (f136)
    head = V(-.02, -.02, 1.63)
    loc = V(-.42, -.60, 1.36)                       # his right side: the raised left arm stays out of the face
    look_face = head + V(0, 0, .02); look_sky = loc + V(-.25, .55, 1.6) * 3
    w = eio(k_(f, 110, 114.5))
    up_dir = V(-.03, .10, 1).normalized()
    L2 = (look_face - loc).normalized().lerp(up_dir, .55).normalized()
    gdir = L2.lerp(up_dir, .22).normalized(); gpos = loc + gdir * 900
    look = look_sky.lerp(look_face, w) if f < 114.5 else look_face.lerp(loc + L2, eio(k_(f, 124, 138)))
    rack = eio(k_(f, 126, 136))
    eric_look_up()
    fd = lp((head - loc).length, 400.0, rack)
    camera(loc, look, 50, roll=math.radians(-3), f=f, hand=1.0, fstop=2.0)
    CD.dof.focus_distance = fd
    show("GLINT", True); OB["GLINT"].location = gpos; OB["GLINT"].scale = (30,) * 3
    turn = math.exp(-((f - 136.5) / 2.2) ** 2)
    amt("GLINT", .25 + 1.6 * turn if f > 118 else 0.0)
    show("BULLET", False)
    show("CONFETTI", True); confetti(f)
    fx_only(["GLINT", "CONFETTI"])

@shot(151, 256)
def s04(f):
    show_tree("NATHAN_ROOT", False)
    sun("air"); world(0, 1.0); show_miami(False)
    # 20 mm side-on crane: the climb against a ghost Burj Khalifa (828 m) up to the 2.7 km dead hang (204-238)
    if f < 204: z = lp(1250, 2700, eo(k_(f, 151, 204), 2.4))
    elif f < 238: z = 2700 + 6 * math.sin(math.pi * k_(f, 204, 238))
    else: z = 2700 - 4 * ((f - 238) / 18) ** 2
    top = V(MZ0.x, MZ0.y, z)
    show("BULLET", False); show("TRACER", True); OB["TRACER"].location = top; OB["TRACER"].scale = (15,) * 3; amt("TRACER", 1.0)
    show("TRAIL", True); set_trail([MZ0 + V(0, 0, 0), top - V(0, 0, 18)], 3.2); amt("TRAIL", .9)
    # ghost Burj Khalifa 520 m left; a dashed level line from its tip across to the trail at 828 m; "2.7 km" by the apex
    BX = V(-560, 60, -18); tip = BX + V(0, 0, 846)
    show("LADDER", True); lv = OB["LADDER"]; lv.location = tip; lv.rotation_mode = "QUATERNION"
    dv = V(MZ0.x, MZ0.y, tip.z) - tip; lv.rotation_quaternion = dv.to_track_quat("Z", "Y"); lv.scale = (2.4, 2.4, dv.length * eo(k_(f, 164, 176)))
    amt("LADDER", .9); show("GHOST_BURJ", True); OB["GHOST_BURJ"].location = BX; amt("GHOST_BURJ", eio(k_(f, 154, 168)) * .9)
    for n, p, s_, a in (("LBL_828", BX + V(0, 0, 990), 150, k_(f, 160, 168)), ("LBL_burj", BX + V(0, 0, 1140), 70, k_(f, 162, 170)),
                        ("LBL_27", V(MZ0.x + 330, MZ0.y, 2700), 210, k_(f, 198, 206))):
        o = OB[n]; show(n, True); o.location = p; o.scale = (s_,) * 3; amt(n, eo(a))
    # v2: slow orbit (-60 -> -50 deg) so the 2.7 km hang never sits still on screen
    ang = math.radians(-60 + 10 * eio(k_(f, 151, 256)))
    clouds_clear_of(V(-420 + 2100 * math.cos(ang), 2100 * math.sin(ang), 1000), V(-260, 0, 1300), 900)
    # camera: 2.1 km out, cranes up with the bullet, eases into the hang
    cz = lp(700, 1450, eio(k_(f, 151, 214)))
    loc = V(-420 + 2100 * math.cos(ang), 2100 * math.sin(ang), cz)
    look = V(-260, 0, lp(1150, 1480, eio(k_(f, 151, 214))))
    camera(loc, look, 20, f=f, hand=.3, clip=(1, 30000))
    for n in ("LBL_828", "LBL_burj", "LBL_27"):
        o = OB[n]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (loc - o.location).to_track_quat("Z", "Y")
    fx_only(["TRACER", "TRAIL", "LADDER", "GHOST_BURJ", "LBL_828", "LBL_burj", "LBL_27"])

@shot(257, 371)
def s05(f):
    show_tree("NATHAN_ROOT", False)
    sun("air"); world(0, 1.0); show_miami(False)
    # 100 mm macro orbit at the apex; gyro ring draws on (f265); f347 it falls BASE first, camera drops with it looking down
    zb = 2700.0
    if f >= 344: zb += .004 * math.sin(math.pi * k_(f, 344, 347))                # 3 f anticipation
    if f >= 347: zb -= 4.9 * ((f - 347) / FPS) ** 2 * 6                           # falls (sped up)
    pos = V(MZ0.x, MZ0.y, zb); bullet(pos, (0, 0, 1), spin_deg=f * 23)
    a = math.radians(lp(200, 290, eio(k_(f, 257, 340))))
    r = .26; elev = lp(-.16, -.12, k_(f, 257, 340))          # slightly below, looking up: deep-blue sky behind, ring reads as an ellipse
    clouds_clear_of(V(MZ0.x, MZ0.y, 2700), V(MZ0.x, MZ0.y, 0), 1500)
    loc = pos + V(math.cos(a) * r, math.sin(a) * r, elev)
    look = pos + V(0, 0, .002)
    if f >= 347:
        u = eio(k_(f, 347, 368)); loc = pos + V(math.cos(a) * r * lp(1, .45, u), math.sin(a) * r * lp(1, .45, u), lp(elev, .30, u))
        look = pos + V(0, 0, lp(.002, -.05, u))
    camera(loc, look, lp(100, 55, eio(k_(f, 347, 366))), f=f, hand=.5, fstop=lp(16, 22, k_(f, 347, 360)), focus=pos, clip=(.01, 30000))
    show("GYRO", True); g = OB["GYRO"]; g.location = pos; g.rotation_mode = "QUATERNION"; g.rotation_quaternion = (1, 0, 0, 0); g.scale = (.012,) * 3
    g["draw"] = eio(k_(f, 265, 284)) * 1.001; g["phase"] = (f * .045) % 1.0; amt("GYRO", 1.0 - k_(f, 349, 356))
    show("ARROW_tail", f >= 346); at = OB["ARROW_tail"]; at.location = pos + V(0, 0, -.022); at.rotation_mode = "QUATERNION"; at.rotation_quaternion = Quaternion((1, 0, 0), math.pi)
    at.scale = (.03, .03, .05 * eo(k_(f, 347, 354))); amt("ARROW_tail", 1.0)
    fx_only(["GYRO"] + (["ARROW_tail"] if f >= 346 else []))

@shot(372, 482)
def s06(f):
    show_tree("NATHAN_ROOT", False)
    sun("air"); world(0, 1.0); show_miami(False)
    # falling side-track (base first); drag arrows grow until they match gravity (f418), then steady 330 km/h
    z = lp(1700, 560, k_(f, 372, 482)); pos = V(MZ0.x, MZ0.y, z)
    bullet(pos, (0, 0, 1), spin_deg=f * 19)
    side = V(math.cos(math.radians(30)), math.sin(math.radians(30)), 0)
    loc = pos + side * .22 + V(0, 0, .035); look = pos + V(0, 0, -.004)
    camera(loc, look, 35, roll=math.radians(-2), f=f, hand=.7, fstop=5.6, focus=pos, clip=(.01, 30000))
    g = .040; dr = g * eo(k_(f, 385, 418), 2.2)
    cam_r = (loc - pos).cross(V(0, 0, 1)).normalized()              # screen-right at the bullet
    o = OB["ARROW_drag0"]; o.location = pos + cam_r * .011 + V(0, 0, .004); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (1, 0, 0, 0)
    o.scale = (.05, .05, max(.001, dr)); amt("ARROW_drag0", 1.0 if f >= 385 else 0.0)
    o = OB["ARROW_grav"]; o.location = pos - cam_r * .011 - V(0, 0, .004); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Quaternion((1, 0, 0), math.pi)
    o.scale = (.05, .05, g); amt("ARROW_grav", eo(k_(f, 374, 382)))
    fx_only(["ARROW_grav"] + (["ARROW_drag0"] if f >= 385 else []))

PL = None
@shot(483, 526)
def s07(f):
    roof_common(f); rifle_tilt(0.0)
    # locked-off low angle on the pine plank; the bullet thuds in base first (f505), leaves a dent, tips over
    pl = OB["PLANK"]; top = pl.matrix_world @ V(0, 0, .5); hit = top + V(.08, .0, 0)
    loc = hit + V(.17, -.31, .045); look = hit + V(-.03, .04, .035)
    camera(loc, look, 50, f=f, fstop=4.0, focus=hit, clip=(.01, 30000))
    if f < 505:
        z = hit.z + .0142 + 8.0 * ((505 - f) / FPS)                           # 8 m/s in slow motion
        bullet(hit + V(0, 0, z - hit.z), (0, 0, 1), spin_deg=f * 15); show("BULLET", z < hit.z + 1.6)
    else:
        t = (f - 505) / FPS; hop = max(0, .030 * math.sin(math.pi * cl(t / .16))); tip = eio(k_(f, 507, 516)) * math.pi / 2
        nose = V(math.sin(tip), 0, math.cos(tip)); c = hit + V(.012 * tip, 0, .0142 * math.cos(tip) + .0039 * math.sin(tip) + hop)
        bullet(c, nose, spin_deg=505 * 15)
    show("DENT", f >= 505); OB["DENT"].location = hit + V(0, 0, .0006); OB["DENT"].scale = (.006, .006, 1); amt("DENT", 1.0)
    show("DUST", f >= 505); dust(f, 505, hit)
    show("CONFETTI", True); confetti(f)
    fx_only(["CONFETTI"] + (["DENT", "DUST"] if f >= 505 else []))

@shot(527, 610)
def s08a(f):
    roof_common(f)
    # rewind-whip off the plank to the rifle (527-535); the barrel tilts ~37 deg toward the far street (537-560, overshoot)
    th = math.radians(37) * overshoot(f, 537, 558, .07)
    rifle_tilt(th)
    mz = MZ.matrix_world.translation.copy(); ax = (MZ.matrix_world.to_3x3() @ V(0, 1, 0)).normalized()
    if f < 566:
        w = eio(k_(f, 527, 535))
        loc = V(1.35, -1.6, 1.25).lerp(V(1.05, -1.25, 1.55), eio(k_(f, 535, 565)))
        look = V(2.2, -2.4, .25).lerp(V(-.15, -.35, 1.9), w)
        camera(loc, look, 35, f=f, hand=.8, shake=0.0, fstop=4.0, focus=V(-.2, -.2, 1.8))
        show("BULLET", False); fx_only(["CONFETTI"]); show("CONFETTI", True); confetti(f)
        return
    # fire at f566; ride the bullet: it climbs, flattens over the apex point-first, never hangs
    fl = cl(1 - (f - 566) / 4) ** 1.4
    show("FLASH", fl > .01); show("FLASH_L", fl > .01); amt("FLASH", fl); OB["FLASH_L"].data.energy = 900 * fl
    s = arc_s(f); p, d = arc_at(s); p = p + (mz - Vector(ARC[0]))
    if f < 572: p = mz + ax * (f - 566) * 3.0; d = ax
    bullet(p, d, spin_deg=f * 27)
    side = d.cross(V(0, 0, 1)).normalized()
    loc = p - d * .19 + side * .08 + V(0, 0, .03); look = p + d * .01
    if f < 572: loc = mz + V(.9, -.6, -.2).lerp(V(.3, -.25, .1), k_(f, 566, 572)); look = p
    camera(loc, look, 35, f=f, hand=.5, shake=2.0 * math.exp(-max(0, f - 566) / 2), fstop=5.6, focus=p, clip=(.005, 30000))
    show("WAKE", True); amt("WAKE", .16)
    fx_only((["FLASH", "FLASH_L"] if fl > .01 else []) + ["WAKE"])

@shot(611, 745)
def s08b(f):
    sun("air"); world(0, 1.0); show_miami(False)
    # high aerial: the ghost arc draws point-first (611-640), "3 km" bracket pops (643), long push down to the person (688)
    s = arc_s(f); p, d = arc_at(s)
    show("BULLET", False)
    fade = 1.0 - k_(f, 672, 684)                        # graphics clear out before the camera dives into the street
    set_arc_draw(eo(k_(f, 611, 640), 2)); show("GHOST_ARC", fade > 0); amt("GHOST_ARC", fade)
    show("TRACER", f < 684); OB["TRACER"].location = p; OB["TRACER"].scale = (7,) * 3; amt("TRACER", 1.0)
    br = eo(k_(f, 643, 650)) * (1.0 - k_(f, 660, 668)); show("BRACKET", br > 0); amt("BRACKET", br); show("LBL_3km", False)   # "3 km" is a 2D pop (mux_sky)
    mid = Vector(ARC[len(ARC) // 2]) * .5 + TARGET * .5
    # behind the shooter, looking down the line of fire: the arc rises out of the roof and comes down far away mid-frame
    PERP = V(U_T.y, -U_T.x, 0)
    wide = -U_T * 1100 + PERP * 1500 + V(0, 0, 650); wlook = TARGET * .52 + V(0, 0, 330)
    near = TARGET + V(9.5, -3.6, 3.4); nlook = TARGET + V(0, 0, 1.0)          # in the street corridor, east of him
    u = ei(k_(f, 650, 700), 2.2) if f < 700 else 1.0
    u = eio(k_(f, 650, 702))
    P1 = V(near.x + 170, near.y, 62)                       # above the street, east: the last stretch comes in along the street
    loc = wide * (1 - u) ** 2 + P1 * (2 * u * (1 - u)) + near * u * u; look = wlook.lerp(nlook, eio(k_(f, 650, 696)))
    lens = lp(24, 45, eio(k_(f, 680, 702)))
    camera(loc, look, lens, f=f, hand=.4, fstop=2.8 if f > 690 else None, focus=nlook, clip=(.2 if f > 690 else 1.0, 30000))
    lb = OB["LBL_3km"]; lb.rotation_mode = "QUATERNION"; lb.rotation_quaternion = (loc - lb.location).to_track_quat("Z", "Y")
    # the person: walking along the sidewalk (+X), never looking up
    soldiers(False); show_tree("MANUEL_ROOT", False)
    nr = OB["NATHAN_ROOT"]; show_tree("NATHAN_ROOT", True)
    nr.location = TARGET + V(-4.0 + 1.25 * (f - 611) / FPS, 0, 0); nr.rotation_mode = "QUATERNION"
    nr.rotation_quaternion = Quaternion((0, 0, 1), math.radians(90)) @ Quaternion((1, 0, 0), math.radians(-90))
    rig_ = OB["NATHAN_RIG"]
    if rig_.animation_data: rig_.animation_data.action = D.actions["A_NATHAN_WALK"]
    # glint drops in from the top of frame at f732
    show("GLINT", f >= 731); OB["GLINT"].location = nr.location + V(0, 0, 1.9 + 14 * cl((745 - f) / 13)); OB["GLINT"].scale = (1.6,) * 3
    amt("GLINT", (1.0 + .5 * math.sin(f * 1.7)) * k_(f, 731, 735))
    fx_only((["GHOST_ARC"] if fade > 0 else []) + (["BRACKET"] if br > 0 else []) + (["TRACER"] if f < 684 else []) + (["GLINT"] if f >= 728 else []))

# ---------------------------------------------------------------- particle streaks (fireworks, splashes, sparks) -> STREAKS pool
_SOL = None
def soldiers(on):
    """Miami: both men sit under the plate (posed once); elsewhere they get their own clips back"""
    global _SOL
    if _SOL is None:
        _SOL = {}; exec(compile(open(os.path.join(SCR, "b9_soldiers.py"), encoding="utf8").read(), "b9", "exec"), _SOL)
    if on:
        show_tree("MANUEL_ROOT", True); show_tree("NATHAN_ROOT", True)
        if not ST.get("seated"): _SOL["sit"]("A"); _SOL["sit"]("B"); ST["seated"] = True
    elif ST.get("seated"):
        _SOL["stand_back"]("MANUEL_RIG"); _SOL["stand_back"]("NATHAN_RIG"); ST["seated"] = False

def burst_set(seed, n, org, speed, col, t0, life, up=0.0, cone=None, size=1.0):
    r = np.random.default_rng(seed); d = r.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    if cone is not None:            # upward cone (splash crown): keep z positive, squash sideways
        d[:, 2] = np.abs(d[:, 2]) * cone[0] + cone[1]; d /= np.linalg.norm(d, axis=1)[:, None]
    v = d * r.uniform(speed * .7, speed * 1.0, n)[:, None]; v[:, 2] += up
    return dict(org=np.array(org, float), v=v, col=np.array(col, float), t0=t0, life=life, size=size, ph=r.uniform(0, 1, n))
def draw_streaks(sets, f, g=9.81, tau=.7, w=.6, lt=.10, bright=30.0):
    me = OB["STREAKS"].data; NSP = len(me.polygons)
    co = np.zeros((NSP, 4, 3), np.float32); col = np.zeros((NSP, 4), np.float32); stv = np.zeros(NSP, np.float32); k = 0
    cam = np.array(RIG.location)
    for S_ in sets:
        t = (f - S_["t0"]) / FPS
        if t <= 0 or t > S_["life"]: continue
        n = len(S_["v"]); v0 = S_["v"]; ta = S_.get("tau", tau)
        def P(tt): return S_["org"] + v0 * ta * (1 - np.exp(-tt / ta)) - np.array([0, 0, .5 * S_.get("g", g)]) * tt * tt
        p1 = P(t); p0 = P(max(0, t - S_.get("lt", lt)))
        d = p1 - p0; L_ = np.linalg.norm(d, axis=1)[:, None] + 1e-6
        view = cam[None, :] - p1; sd = np.cross(d / L_, view); sd /= (np.linalg.norm(sd, axis=1)[:, None] + 1e-9); sd *= S_.get("w", w) * S_["size"] * .5
        m_ = min(n, NSP - k)
        co[k:k + m_, 0] = (p0 - sd)[:m_]; co[k:k + m_, 1] = (p0 + sd)[:m_]; co[k:k + m_, 2] = (p1 + sd)[:m_]; co[k:k + m_, 3] = (p1 - sd)[:m_]
        fade = (1 - t / S_["life"]) ** 1.5 * (.6 + .4 * np.sin(S_["ph"] * 40 + t * 30) ** 2)
        col[k:k + m_, :3] = S_["col"]; col[k:k + m_, 3] = 1; stv[k:k + m_] = (S_.get("bright", bright) * fade)[:m_]
        k += m_
    me.vertices.foreach_set("co", co.ravel()); me.attributes["scol"].data.foreach_set("color", col.ravel()); me.attributes["sstr"].data.foreach_set("value", stv); me.update()
    show("STREAKS", k > 0)

PIN_AT = V(420.0, -520.0, -18.0)
FW_COL = [(1, .72, .25), (1, .25, .18), (.95, .92, 1), (.35, 1, .45), (1, .45, .85)]
FW = [burst_set(100 + i, 80, PIN_AT + V(math.cos(i * 2.3) * 520, math.sin(i * 2.3) * 380 + 250, 300 + 90 * (i % 3)), 260, FW_COL[i % 5], t0, 1.8, size=1.0)
      for i, t0 in enumerate((747, 758, 772, 784, 797, 806, 818, 829, 838, 846))]
for S_ in FW: S_.update(tau=.6, g=9.8, w=7.0, lt=.16, bright=60.0)

@shot(746, 869)
def s09(f):
    sun("night"); world(1.0, 0); show_miami(False); soldiers(False); show_tree("NATHAN_ROOT", False); show_tree("MANUEL_ROOT", False)
    # night city on New Year's: slow push over the lit coast; the pin drops f767 (bounce), fireworks thin out after "One died" (f849)
    u = eio(k_(f, 746, 869)); loc = V(1250, -2900, 820).lerp(V(980, -2050, 560), u); look = PIN_AT.lerp(PIN_AT + V(-60, 40, 60), u) + V(0, 0, 60)
    camera(loc, look, 40, f=f, hand=.3, clip=(1, 30000)); show("BULLET", False)
    drop = k_(f, 760, 767); z = 650 * (1 - eio(drop)) if f < 767 else 14 * abs(math.sin(math.pi * k_(f, 767, 772))) * (1 - k_(f, 767, 774))
    sq = 1 + .25 * math.exp(-max(0, f - 767) / 2) * (f >= 767)
    pn = OB["PIN"]; pn.location = PIN_AT + V(0, 0, z); pn.scale = (260 * (2 - sq) ** .5, 260 * (2 - sq) ** .5, 260 * (1 / sq if f >= 767 else 1)); show("PIN", f >= 760)
    pn.rotation_euler = (0, 0, math.atan2(loc.y - PIN_AT.y, loc.x - PIN_AT.x) + math.pi / 2)
    dim = 1 - .75 * eio(k_(f, 849, 862)); pm = D.materials["M_Pin"]; pb_ = next(n for n in pm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); pb_.inputs["Emission Strength"].default_value = .6 * dim
    lb = OB["LBL_pr"]; show("LBL_pr", f >= 768); lb.location = PIN_AT + V(0, 0, 330); lb.scale = (95,) * 3; amt("LBL_pr", eo(k_(f, 768, 776)))
    lb.rotation_mode = "QUATERNION"; lb.rotation_quaternion = (loc - lb.location).to_track_quat("Z", "Y")
    draw_streaks(FW, f)
    fx_only(["PIN", "LBL_pr", "STREAKS"] if f >= 760 else ["STREAKS"])

MO = Vector((0.0, 20000.0, -18.55))
def miami_common(f):
    sun("hero"); world(0, 1.0); mist(.30); show_miami(True); soldiers(True)
    show("FLASH2", False); clouds_clear_of()

@shot(870, 972)
def s10(f):
    miami_common(f)
    u = eo(k_(f, 870, 960), 2); loc = MO + V(16, -22, 14).lerp(V(11, -15, 6.5), u); look = MO + V(0, 0, 3.4)
    camera(loc, look, 28, f=f, hand=.3, clip=(.05, 30000)); show("BULLET", False); fx_only([])

# S11: the burst (979-1000), splashes ringing the tower (1000-1040), pail close-up with two plops (1052, 1079)
_rr = np.random.default_rng(31)
SPL = []
for i, t0 in enumerate(np.sort(_rr.uniform(996, 1038, 11))):
    a_ = _rr.uniform(0, 2 * math.pi); r_ = _rr.uniform(9, 40); o_ = MO + V(math.cos(a_) * r_, math.sin(a_) * r_, 0)
    S_ = burst_set(300 + i, 70, o_, 8.5, (.86, .93, 1.0), float(t0), 1.4, cone=(1.0, 3.0), size=1.0); S_.update(tau=3.0, g=9.8, w=.11, lt=.06, bright=2.5); S_["ring"] = (o_, float(t0), 3.5); SPL.append(S_)
def pail_c(): return OB["wooden_bucket_01"].matrix_world.translation + V(0, 0, .29)
PLOP = []
def ripples(rs, f):
    for i in range(14):
        o = OB.get("RIPPLE_%02d" % i)
        if o is None: continue
        if i < len(rs):
            c, t0, rmax = rs[i]; t = (f - t0) / FPS
            on = 0 < t < 1.6; show(o.name, on)
            if on:
                rr_ = rmax * eo(cl(t / 1.6), 2); o.location = c + V(0, 0, .01); o.scale = (max(rr_, .001), max(rr_, .001), max(rr_, .001) * .3); amt(o.name, (1 - t / 1.6) * .9)
        else: show(o.name, False)

@shot(973, 1122)
def s11(f):
    miami_common(f)
    if f < 1042:
        # low on the water by the boat: the gun hammers straight up, then the camera rises to see the splashes ring the tower
        u = eio(k_(f, 990, 1030)); loc = (MO + V(8, -11, 4.2)).lerp(MO + V(24, -36, 21), u); look = (MO + V(-.3, .2, 4.8)).lerp(MO + V(0, 0, 1.5), u)
        camera(loc, look, lp(35, 28, u), f=f, hand=.5, shake=1.2 * (979 <= f < 1000), clip=(.05, 30000))
        fire = 979 <= f < 1000 and int(f) % 2 == 1
        show("FLASH2", fire); amt("FLASH2", 1.0 if fire else 0.0); OB["FLASH2"].scale = (1.6, 1.6, 1.6)
        draw_streaks(SPL, f); ripples([S_["ring"] for S_ in SPL], f)
        fx_only((["FLASH2"] if fire else []) + ["STREAKS"] + ["RIPPLE_%02d" % i for i in range(14)])
        show("BULLET", False)
    else:
        # pail close-up (85 mm): two bullets plop in, 1052 and 1079
        pc = pail_c(); loc = pc + V(.42, -.62, .36); look = pc + V(0, 0, -.02)
        camera(loc, look, 85, f=f, hand=.4, fstop=14.0, focus=pc, clip=(.01, 30000))
        global PLOP
        if not PLOP:
            for j, t0 in enumerate((1052.0, 1079.0)):
                o_ = pc + V((-.04, .05)[j], (.03, -.04)[j], 0); S_ = burst_set(500 + j, 40, o_, 1.6, (.86, .93, 1.0), t0, .7, cone=(1.0, 2.4), size=1.0)
                S_.update(tau=3.0, g=9.8, w=.004, lt=.03, bright=2.0); S_["ring"] = (o_, t0, .13); PLOP.append(S_)
        draw_streaks(PLOP, f); ripples([S_["ring"] for S_ in PLOP], f)
        # the bullet itself: one frame of copper streak before each plop
        hit = next((S_ for S_ in PLOP if -1.6 < f - S_["t0"] <= 0), None)
        if hit is not None:
            bullet(hit["org"] + V(0, 0, .02 + (hit["t0"] - f) * .9), (0, 0, -1)); show("BULLET", True)
        else: show("BULLET", False)
        fx_only(["STREAKS"] + ["RIPPLE_%02d" % i for i in range(14)])

PLATE_HIT = MO + V(.55, -.45, 5.01)
SPARK = burst_set(700, 90, PLATE_HIT, 9.0, (1.0, .62, .22), 1168.0, .45, cone=(1.0, .5), size=1.0)
SPARK.update(tau=.25, g=9.8, w=.012, lt=.05, bright=70.0)
@shot(1123, 1201)
def s12(f):
    if f < 1192.5:
        miami_common(f)
        # under the plate on the two men, pull back and up to reveal the thin steel roof; a bullet clangs off it (f1168)
        u = eo(k_(f, 1123, 1185), 2); loc = (MO + V(1.9, -2.3, 3.75)).lerp(MO + V(6.5, -8.0, 7.6), u); look = (MO + V(.0, -.1, 3.75)).lerp(MO + V(.1, -.1, 4.6), u)
        camera(loc, look, lp(35, 24, u), f=f, hand=.4, shake=2.5 * math.exp(-max(0, f - 1168) / 2.5) * (f >= 1168), clip=(.05, 30000))
        if 1160 <= f < 1168: bullet(PLATE_HIT + V(0, 0, (1168 - f) * 1.1), (0, 0, -1)); show("BULLET", True)
        elif 1168 <= f < 1180: bullet(PLATE_HIT + V(.3, -.2, 1.0) * (f - 1168) * .9, (.3, -.2, 1.0)); show("BULLET", True)
        else: show("BULLET", False)
        draw_streaks([SPARK], f)
        fx_only(["STREAKS"])
    else:
        # the last 9 frames: back on the rooftop, a breath before the shot -> loops into f1 (camera = f1 exactly at f1201)
        roof_common(f); rifle_tilt(0.0); show_miami(False); soldiers(False)
        s01a_pose(f)

S01_LOC = V(.62, 1.05, .78); S01_LOOK = V(-.25, -.25, 2.9)
def s01a_pose(f, kick=0.0, shake=0.0):
    camera(S01_LOC + V(0, kick, -kick * .3), S01_LOOK, 24, roll=math.radians(-4), f=f, shake=shake, fstop=4.0, focus=V(-.15, -.1, 2.0))
    if f > 1100: show("BULLET", False); fx_only([])

# v2 2026-12-18: real Poly Haven pure sky for camera rays in every "miami" (aerial) shot (world nodes PSKY_*),
# rotated per shot through scene prop psky_rot so the bullet sits on clean blue (s05) and the clouds frame the rest.
PSKY_ROT = {"s05": 90.0}
def psky(name):
    v = math.radians(PSKY_ROT.get(name, 25.0))
    if abs(S.get("psky_rot", -1) - v) > 1e-6: S["psky_rot"] = v; S.world.update_tag()

def go(f):
    f = float(f)
    for a, b, fn in SHOTS:
        if a - .5 <= f < b + .5:
            clouds_clear_of(); psky(fn.__name__); fn(f); return fn.__name__
    SHOTS[-1][2](f)

def _handler(scene, depsgraph=None):
    try: go(scene.frame_current + scene.frame_subframe)
    except Exception as e: print("go() failed", scene.frame_current, e)
def register():
    for h in list(bpy.app.handlers.frame_change_pre):
        if getattr(h, "__name__", "") == "_handler": bpy.app.handlers.frame_change_pre.remove(h)
    bpy.app.handlers.frame_change_pre.append(_handler)
print("s_shots loaded", len(SHOTS), "shots")
