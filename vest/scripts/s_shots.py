"""VEST - the whole reel as a function of the frame. go(f) (f may be fractional: motion-blur subframes) puts camera,
bullet, officer, Davis, sets, world, lights and FX in place for frame f (1-1066). Frames follow SHOT_TABLE_v1.md,
re-timed to vest_timestamps.json (wav2vec2 refined). exec this file, then register(): frame_change_pre -> go(frame+subframe).
One continuous camera: each shot has a camera function; neighbouring shots are blended over transition windows (TR)."""
import bpy, math, json, os, numpy as np
from mathutils import Vector, Quaternion, Matrix
D = bpy.data; S = bpy.context.scene; OB = D.objects
V = lambda *a: Vector(a)
N = 1066; FPS = 30.0
SCR = r"D:\3d shorts\vest\scripts"
cl = lambda v, a=0., b=1.: max(a, min(b, v))
def k_(f, a, b): return cl((f - a) / (b - a)) if b != a else float(f >= a)
def eio(u): return u * u * (3 - 2 * u)
def eio5(u): return u ** 3 * (u * (6 * u - 15) + 10)
def eo(u, p=3): return 1 - (1 - u) ** p
def ei(u, p=3): return u ** p
lp = lambda a, b, k: a + (b - a) * k
def vl(a, b, k): return Vector(a).lerp(Vector(b), k)
def noise(t, s=0): return math.sin(t * 1.9 + s) + .5 * math.sin(t * 4.3 + s * 2.1) + .25 * math.sin(t * 9.1 + s * 3.7)
def settle(f, a, amp, dur=10, freq=1.6):
    """impulse at a: jump to amp then decaying oscillation back to 0"""
    if f < a: return 0.0
    t = (f - a) / dur
    return amp * math.exp(-3.0 * t) * math.cos(freq * math.pi * t) if t < 3 else 0.0

RIG = OB["CAM_RIG_MASTER"]; CAM = OB["CAM"]; CD = CAM.data
BUL = OB["BULLET"]; SUN = OB["SUN"]; DC = OB["DENT_CTRL"]; ORIG = OB["rig"]
IMP = V(.07, -.128, 1.27)               # vest front at the impact point, officer standing
KEV_Y = -.1312                          # first Kevlar layer
SKIN_Y = -.1195                         # shirt/skin line at the impact height
BL = .0156; BH = .0078                  # bullet length, half length
ST = bpy.app.driver_namespace.setdefault("vest_state", {})

# ---------------------------------------------------------------- generic helpers
def prop(k, v):
    if S.get(k) != v:
        S[k] = float(v); ST["dirty"] = True
def oprop(o, k, v):
    o = OB.get(o) if isinstance(o, str) else o
    if o is not None and o.get(k) != v: o[k] = float(v); o.update_tag()
VIS = {}
def show(name, on):
    o = OB.get(name)
    if o is None: return
    if VIS.get(name) != on or o.hide_render == on:
        o.hide_render = not on; o.hide_viewport = not on; VIS[name] = on
OFFICER = [o.name for o in D.collections["Police officer character rigged"].all_objects if o.type == "MESH"]
VESTN = ["Group63731", "zip_bag_small019", "zip_bag_small014", "zip_bag_small013", "walkie_bag019"]
ERICN = ["ERIC_BODY", "DAVIS_VEST", "revolver"]
STREETN = ["STREET_GROUND", "FILL_ST", "RIM_ST"]
GARDENN = ["GARDEN_GROUND", "FILL_GD", "outdoor_table_chair_set_01_chair_01", "outdoor_table_chair_set_01_table", "PIZZA_BOX", "PIZZA_TXT"]
LABN = ["LAB_CLAY", "LAB_FRAME", "LAB_BODY", "LAB_BENCH", "GAUGE_BAR", "GAUGE_PROBE", "LAB_FLOOR", "LAB_KEY", "LBL_44"]
FXN = ["BRACKET", "BRACKET_T0", "BRACKET_T1", "LBL_4CM", "MACH", "FIBRES", "FLASH", "FLASH_L", "CRACK", "BRUISE", "SLICE_LINE", "FX_CARD"] + ["ARROW_%02d" % i for i in range(8)]
def set_sets(street=False, garden=False, lab=False, officer=False, eric=False, section=False, weave=False, ribs=False, fx=(), fade=0.0):
    for n in VESTN: oprop(n, "fade", fade)
    for n in STREETN: show(n, street)
    for n in GARDENN: show(n, garden)
    for n in LABN: show(n, lab)
    for n in OFFICER: show(n, officer)
    for n in ERICN: show(n, eric)
    show("SECTION_CAP", section); show("WEAVE", weave); show("RIBCAGE", ribs)
    for n in FXN: show(n, n in fx)
    prop("garden", 1.0 if garden else 0.0); prop("lab", 1.0 if lab else 0.0)
    # reset every per-shot prop so frames render the same in any order (bg chunks, scrubbing)
    for k in ("xray", "glow", "a_bracket", "a_arrows", "a_mach", "a_fibres", "a_flash", "a_crack", "a_bruise", "a_card"): prop(k, 0.0)
    prop("cut_x", 99.0)
    SUN.hide_render = lab; SUN.hide_viewport = lab

def sun_dir(d_xy, el_deg, energy=4.2):
    d = V(d_xy[0], d_xy[1], 0).normalized(); el = math.radians(el_deg)
    SUN.rotation_mode = "QUATERNION"; SUN.rotation_quaternion = V(d.x * math.cos(el), d.y * math.cos(el), math.sin(el)).to_track_quat("Z", "Y")
    SUN.data.energy = energy

# ---------------------------------------------------------------- camera
def aim_q(loc, P, sx, sy, lens, roll=0.0):
    """quaternion for a camera at loc so that world point P lands at screen (sx, sy) (0..1, y down)"""
    loc = Vector(loc); P = Vector(P)
    fh = 2 * math.atan(18 / lens); hh = math.tan(fh / 2); hw = hh * 1080 / 1920
    dcam = V((sx - .5) * 2 * hw, (.5 - sy) * 2 * hh, -1).normalized()
    q0 = (P - loc).normalized().to_track_quat("-Z", "Y")
    return q0 @ dcam.rotation_difference(V(0, 0, -1)) @ Quaternion((0, 0, 1), roll)
class Cam:
    __slots__ = ("loc", "q", "lens", "fs", "fd")
    def __init__(s, loc, q, lens, fs=None, fd=1.0): s.loc = Vector(loc); s.q = q; s.lens = lens; s.fs = fs; s.fd = fd
def shot_cam(loc, P, sx, sy, lens, fs=None, roll=0.0, focus=None):
    loc = Vector(loc); P = Vector(P)
    return Cam(loc, aim_q(loc, P, sx, sy, lens, roll), lens, fs, ((Vector(focus) if focus is not None else P) - loc).length)
def blend(a, b, w):
    if w <= 0: return a
    if w >= 1: return b
    fs = None if (a.fs is None and b.fs is None) else lp(a.fs or 22, b.fs or 22, w)
    return Cam(a.loc.lerp(b.loc, w), a.q.slerp(b.q, w), lp(a.lens, b.lens, w), fs, lp(a.fd, b.fd, w))
def apply_cam(c, f, shake=0.0, hand=0.0, clip=(.003, 600)):
    q = c.q; loc = c.loc.copy(); t = f / FPS
    if shake or hand:
        jit = Quaternion((1, 0, 0), math.radians(shake * .9 * math.sin(f * 2.9) + hand * .25 * noise(t, 1))) @ Quaternion((0, 1, 0), math.radians(shake * .9 * math.sin(f * 3.7 + 1) + hand * .25 * noise(t, 5)))
        q = q @ jit
    RIG.location = loc; RIG.rotation_mode = "QUATERNION"; RIG.rotation_quaternion = q; CD.lens = c.lens
    CD.clip_start, CD.clip_end = clip
    if c.fs:
        CD.dof.use_dof = True; CD.dof.aperture_fstop = c.fs; CD.dof.focus_object = None; CD.dof.focus_distance = max(.01, c.fd)
    else: CD.dof.use_dof = False

# ---------------------------------------------------------------- bullet
Y_AX = V(0, 1, 0)
def bullet(center, nose=Y_AX, spin=0.0, mush=0.0, show_=True):
    BUL.location = center; BUL.rotation_mode = "QUATERNION"
    BUL.rotation_quaternion = Vector(nose).normalized().to_track_quat("X", "Z") @ Quaternion((1, 0, 0), math.radians(spin))
    kb = BUL.data.shape_keys.key_blocks["mush"]
    if abs(kb.value - mush) > 1e-5: kb.value = mush
    show("BULLET", show_)
def tip_to_center(tip, nose=Y_AX, mush=0.0):
    return Vector(tip) - Vector(nose).normalized() * (BH * (1 - .55 * mush))
V_S01 = .15 / 34.0                     # tip travel per frame in S01 (15 cm in 34 frames)
def s01_tip(t):
    """tip of the bullet in S01 time t (t = 1 at frame 1; impact at t = 35); before impact only"""
    return IMP - V(0, .15 - V_S01 * (t - 1), 0)

# ---------------------------------------------------------------- dent
def dent(amp, sigma=.03, fall=.09, at=IMP):
    DC.location = at; DC.scale = (max(amp, 1e-5), sigma, fall)

# ---------------------------------------------------------------- section cut (shader clip + cap), wipe top -> bottom
def section(on_z):
    """on_z: the cut is applied above this height (1.62 = nothing cut, 0.92 = full)"""
    if on_z >= 1.615:
        prop("cut_x", 99.0); prop("cut_z", 99.0); show("SECTION_CAP", False); show("SLICE_LINE", False); return
    prop("cut_x", .07); prop("cut_z", on_z); show("SECTION_CAP", True)
    sl = OB.get("SLICE_LINE")
    if sl is not None:
        show("SLICE_LINE", on_z > .93); sl.location = (.0702, 0, on_z)

# ---------------------------------------------------------------- officer rig
CTRL = ["root", "torso", "chest", "hips", "neck", "head", "hand_ik.L", "hand_ik.R", "foot_ik.L", "foot_ik.R"]
if "off_rest" not in ST:
    ST["off_rest"] = {n: (tuple(ORIG.pose.bones[n].location), tuple(ORIG.pose.bones[n].rotation_quaternion)) for n in CTRL}
def _rb(n): return ORIG.data.bones[n].matrix_local.to_quaternion()
def off_pose(d):
    """d: {ctrl: (loc_delta_armature (x,y,z), (axis, deg) or None)} applied on top of the stored rest"""
    for n in CTRL:
        l0, q0 = ST["off_rest"][n]; pb = ORIG.pose.bones[n]
        dl, rot = d.get(n, ((0, 0, 0), None))
        rb = _rb(n); rbi = rb.inverted()
        pb.location = Vector(l0) + rbi @ Vector(dl)
        q = Quaternion(q0)
        if rot:
            for ax, deg in (rot if isinstance(rot, list) else [rot]):
                q = (rbi @ Quaternion(Vector(ax), math.radians(deg)) @ rb) @ q
        pb.rotation_quaternion = q
OFF_ROOT = OB["Police officer character rigged"]
def officer_place(loc=(0, 0, 0), yaw=0.0):
    """move the character's parent empty (moving the armature object alone leaves partly weighted sleeve verts behind)"""
    OFF_ROOT.location = loc; OFF_ROOT.rotation_mode = "XYZ"; OFF_ROOT.rotation_euler = (0, 0, math.radians(yaw))
def breathe(f):
    return {"chest": ((0, 0, .002 * math.sin(f / FPS * 2 * math.pi / 3.6)), [((1, 0, 0), .6 * math.sin(f / FPS * 2 * math.pi / 3.6))])}

# ---------------------------------------------------------------- Eric (Davis)
_pl = None
def PL():
    global _pl
    if _pl is None:
        g = {}; exec(compile(open(os.path.join(SCR, "arm_ik.py"), encoding="utf8").read(), "arm_ik", "exec"), g); _pl = g
    return _pl
ER = OB["ERIC_RIG"]; RV = OB["revolver"]
RV_GRIP = V(0, -.035, .055); RV_MUZ = V(0, -.344, .159)
def eric_pose(key, fn):
    """re-pose only when the pose key changes (posing costs ~10 view-layer updates)"""
    if ST.get("eric_key") == key: return
    p = PL(); p["rest"]()
    fn(p); ST["eric_key"] = key
def fist(p, deg=75):
    """curl the right fingers about the knuckle line (index -> pinky)"""
    pk = ER.pose.bones["pinky_01_r_068"]; ix = ER.pose.bones["index_01_r_056"]
    ax = (pk.head - ix.head).normalized()
    for b in ER.pose.bones:
        if b.name.endswith(("_r_056", "_r_057", "_r_058", "_r_060", "_r_061", "_r_062", "_r_064", "_r_065", "_r_066", "_r_068", "_r_069", "_r_070")) or \
           (b.name.startswith(("pinky_02_r", "pinky_03_r"))):
            seg01 = "_01_" in b.name
            p["_rotate_pb"](b, Quaternion(ax, math.radians(deg * (.8 if seg01 else 1.0))))
def eric_arms_down(p, gun_side=True):
    p["pose"]([("upperarm_r_049", (-.12, -.02, -1.0)), ("lowerarm_r_050", (-.03, -.16, -1.0)), ("hand_r_051", (0, -.1, -1)),
               ("upperarm_l_024", (.12, .0, -1.0)), ("lowerarm_l_025", (.04, -.12, -1.0)), ("hand_l_026", (0, -.1, -1))])
    if gun_side: fist(p)
def eric_spine(p, back_deg=0.0, head_deg=0.0, twist_deg=0.0):
    ax = (ER.matrix_world.inverted().to_3x3() @ V(1, 0, 0)).normalized()
    if back_deg: p["_rotate_pb"](ER.pose.bones["spine_02_04"], Quaternion(ax, math.radians(back_deg)))
    if twist_deg: p["_rotate_pb"](ER.pose.bones["spine_01_03"], Quaternion((ER.matrix_world.inverted().to_3x3() @ V(0, 0, 1)).normalized(), math.radians(twist_deg)))
    if head_deg: p["_rotate_pb"](ER.pose.bones["head_07"], Quaternion(ax, math.radians(head_deg)))
def palm_r():
    p = PL(); return (p["head_w"]("hand_r_051") * .45 + p["head_w"]("middle_01_r_060") * .55)
def gun_place(grip_w, barrel_dir, up_hint=V(0, 0, 1), s=.75):
    yl = -Vector(barrel_dir).normalized(); zl = (Vector(up_hint) - yl * Vector(up_hint).dot(yl)).normalized(); xl = yl.cross(zl)
    R = Matrix((xl, yl, zl)).transposed()
    M = R.to_4x4() @ Matrix.Diagonal((s, s, s, 1)); M.translation = Vector(grip_w) - (R @ (RV_GRIP * s))
    RV.matrix_world = M
def muzzle_w(): return RV.matrix_world @ RV_MUZ

# ---------------------------------------------------------------- FX drivers
_rf = np.random.default_rng(7); NF = 90
F_V = np.c_[_rf.normal(0, .5, NF), -np.abs(_rf.normal(.9, .4, NF)), _rf.normal(.1, .5, NF)]; F_L = _rf.uniform(.002, .006, NF); F_A = _rf.uniform(0, 6.28, (NF, 2)); F_W = _rf.uniform(-30, 30, (NF, 2))
def fibres(f, t0, org, a_max=1.0):
    me = OB["FIBRES"].data; t = max(0., (f - t0) / FPS); tau = .05
    pos = np.array(org) + F_V * .5 * tau * (1 - np.exp(-t / tau)) * 1.0; pos[:, 2] -= .25 * t * t
    a = F_A + F_W * t; d = np.c_[np.cos(a[:, 0]) * np.cos(a[:, 1]), np.sin(a[:, 1]), np.sin(a[:, 0]) * np.cos(a[:, 1])]
    w = np.c_[-d[:, 1], d[:, 0], d[:, 2] * 0] * .00025
    out = np.stack([pos - d * F_L[:, None] / 2 - w, pos + d * F_L[:, None] / 2 - w, pos + d * F_L[:, None] / 2 + w, pos - d * F_L[:, None] / 2 + w], 1)
    me.vertices.foreach_set("co", out.ravel().astype(np.float32)); me.update()
    prop("a_fibres", a_max * max(0., 1 - t / .9))
def arrows(r, alpha, center=IMP + V(0, -.012, 0)):
    prop("a_arrows", alpha)
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8; d = V(math.cos(a), 0, math.sin(a))
        o = OB["ARROW_%02d" % i]; o.location = center + d * r; o.rotation_mode = "QUATERNION"
        p_ = V(-math.sin(a), 0, math.cos(a))
        o.rotation_quaternion = Matrix((d, p_, d.cross(p_))).transposed().to_quaternion()
        s = .9 + .5 * k_(r, .01, .08); o.scale = (s, s, s)
def flash(on, at, dirv, light=60.0):
    prop("a_flash", 1.0 if on else 0.0); show("FLASH", on); show("FLASH_L", on)
    if on:
        fo = OB["FLASH"]; fo.location = at; fo.rotation_mode = "QUATERNION"; fo.rotation_quaternion = Vector(dirv).to_track_quat("X", "Z")
        OB["FLASH_L"].location = Vector(at) + Vector(dirv) * .03; OB["FLASH_L"].data.energy = light
def bracket(depth, alpha, z=IMP.z - .013, y0=SKIN_Y):
    prop("a_bracket", alpha)
    b = OB["BRACKET"]; b.location = (.0712, y0, z); b.scale = (1, max(depth, 1e-4), 1)
    OB["BRACKET_T0"].location = (.0712, y0, z); OB["BRACKET_T1"].location = (.0712, y0 + depth, z)
    lb = OB.get("LBL_4CM")
    if lb: lb.location = (.0715, y0 + depth * .5, z - .022)
def card(a, col=(1, .86, .62)):
    prop("a_card", a); show("FX_CARD", a > 0.001)

# ---------------------------------------------------------------- shots: camera functions + scene functions
CAMF = {}; SCN = []
def cam(name):
    def deco(fn): CAMF[name] = fn; return fn
    return deco
def scene(a, b):
    def deco(fn): SCN.append((a, b, fn)); return fn
    return deco

# ---- S01 1-50: rides the bullet, brakes on impact (f35); also the loop pre-roll (f1046-1066 -> t -19..1)
# v2 hook (2026-12-18): side-on low camera so the bullet reads in PROFILE (round copper nose aimed at the POLICE chest,
# officer's face above) instead of its flat base; tracks the bullet to t18, then brakes so the bullet pulls away into
# the vest and the hit lands centre frame (pouch zip_bag_small013 slid +5 cm in b10_hookfix.py so nothing hides it).
OFF01 = V(.046, -.030, -.030)
@cam("S01")
def c01(t):
    tc = t if t <= 18 else 18 + 8 * eo(k_(t, 18, 34), 2)        # velocity-continuous brake
    loc = tip_to_center(s01_tip(tc)) + OFF01
    w = eio(k_(t, 16, 35))
    P = vl(tip_to_center(s01_tip(min(t, 35))), IMP, w)
    sx, sy = lp(.40, .52, w), lp(.62, .58, w); lens = 22.0
    if t > 35:
        u = eo(k_(t, 35, 52), 2); loc = loc.lerp(IMP, .22 * u); lens = lp(22, 26, u)
    return shot_cam(loc, P, sx, sy, lens, 16)

def officer_s01(f):
    d = breathe(f)
    j = eo(k_(f, 35, 38), 2) if f < 38 else settle(f, 38, 1.0, 14)    # 3 f ramp, no one-frame snap
    h = eo(k_(f, 37, 40), 2) if f < 40 else settle(f, 40, 1.0, 14)
    d["torso"] = ((0, .022 * j, 0), [((1, 0, 0), -4.0 * j)])
    d["head"] = ((0, 0, 0), [((1, 0, 0), 5.0 * h)])
    off_pose(d)

@scene(1, 50)
def s01(f):
    set_sets(street=True, officer=True, fx=("FIBRES",)); section(1.7); officer_place(); sun_dir((.5, -.7), 31)
    prop("xray", 0); prop("glow", 0); prop("a_bracket", 0)
    officer_s01(f)
    if f < 35:
        tip = s01_tip(f); bullet(tip_to_center(tip), spin=f * 40); dent(0.0)
        prop("a_fibres", 0)
    else:
        u = k_(f, 35, 39); amp = .012 * eo(u, 2) + settle(f, 39, .002, 6)
        dent(amp, .02, .05)
        tip = IMP + V(0, amp + .006 * eo(u), 0); bullet(tip_to_center(tip, mush=.5 * u), spin=35 * 40, mush=.5 * u)
        fibres(f, 35, IMP + V(0, -.004, 0))

# ---- S02 51-102: witness macro arc round the stuck bullet (85 mm)
def stuck_center(): return tip_to_center(IMP + V(0, .012 + .006, 0), mush=.5)
@cam("S02")
def c02(f):
    u = eio(k_(f, 44, 104)); az = math.radians(lp(14, -14, u)); el = math.radians(lp(6, 42, u)); r = lp(.11, .07, u)
    c = stuck_center(); loc = c + V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)) * r
    return shot_cam(loc, c, .5, .55, 85, 16)
def s02(f):          # v2: no longer used (the static macro killed 1.7 s of the hook); S01 pulls straight back into S03
    set_sets(street=True, officer=True, fx=("FIBRES",)); section(1.7); officer_place(); sun_dir((.5, -.7), 31)
    off_pose(breathe(f)); dent(.012, .02, .05)
    bullet(stuck_center(), spin=35 * 40, mush=.5); fibres(f, 35, IMP + V(0, -.004, 0))

# ---- S03 51-166 (v2): the camera pulls back from the hit to the side (blend f42-74), the section slices open on
#      "And it can still" (f62-80), the vest PUNCHES 4 cm into the chest on "punch" (f95-101, overshoot + kick),
#      then pushes in on the bulge through "four centimetres into your chest".
SEC_P = IMP + V(0, .035, -.012)
@cam("S03")
def c03(f):
    u = eio(k_(f, 56, 100)); wide = IMP + V(lp(.40, .33, u), lp(-.19, -.145, u), lp(.06, .045, u))
    p = eio(k_(f, 84, 150)); loc = wide.lerp(IMP + V(.175, -.066, .015), p)
    P = SEC_P.lerp(IMP + V(0, .028, -.010), p)
    return shot_cam(loc, P, lp(.52, .50, p), lp(.55, .56, p), 50, 11, focus=V(.07, P.y, P.z))
@cam("P13")
def c13(f):
    """pull-back f42-74 from the hit to the side view: radius grows first (straight back, clear of the pouches),
    then the camera swings round IMP (spherical path, never through geometry)"""
    a = CAMF["S01"](42); b = CAMF["S03"](74); da = a.loc - IMP; db = b.loc - IMP
    r = lp(da.length, db.length, eo(k_(f, 42, 70), 2))
    v = eio(k_(f, 48, 74))
    d = (Quaternion().slerp(da.normalized().rotation_difference(db.normalized()), v)) @ da.normalized()
    return shot_cam(IMP + d * r, IMP.lerp(SEC_P, v), .52, lp(.58, .55, v), lp(a.lens, b.lens, v), lp(16, 11, v))
def back_out(u, s=1.9):
    u -= 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
def bulge_amp(f, a=95, b=101, top=.040):
    """small dent after the stop (eases .012 -> .006 before the section opens), then the PUNCH on 'punch'"""
    pre = lp(.012, .006, eio(k_(f, 51, 62)))
    return pre + (top - pre) * back_out(k_(f, a, b))
@scene(51, 166)
def s03(f):
    fx = ("BRACKET", "BRACKET_T0", "BRACKET_T1", "SLICE_LINE") + (("FIBRES",) if f < 63 else ())
    set_sets(street=True, officer=True, fx=fx); officer_place(); off_pose({}); sun_dir((.5, -.7), 31)
    section(lp(1.62, .92, eio(k_(f, 62, 80))))
    amp = bulge_amp(f); dent(amp, lp(.016, .036, eo(k_(f, 95, 103))), .09)
    tip = IMP + V(0, amp + .006, 0); bullet(tip_to_center(tip, mush=.5), spin=35 * 40, mush=.5)
    g = math.exp(-(.013 ** 2) / (2 * .036 ** 2)) * math.exp(-max(0, SKIN_Y - IMP.y) / .09)
    bracket(amp * g, eio(k_(f, 95, 99)) * (1 - k_(f, 160, 166)))
    if f < 63: fibres(f, 35, IMP + V(0, -.004, 0))

# ---- S04 167-249: rewind (6 f), then side-tracking with the bullet in flight + Mach cone; reaches the vest at f249
def s04_tip_y(f):
    if f <= 174: return lp(IMP.y + .046, -.95, ei(k_(f, 167, 174), 2))
    return lp(-.95, IMP.y, k_(f, 174, 249))
@cam("S04")
def c04(f):
    ty = s04_tip_y(max(f, 174)); c = V(IMP.x, ty - BH, IMP.z)
    loc = c + V(.072, -.020, .014)          # v2: side-on (was 48 deg behind: the flat base read as a pill)
    return shot_cam(loc, c + V(0, .006, 0), .60, .55, 40, 8)
@scene(167, 249)
def s04(f):
    set_sets(street=True, officer=True, fx=("MACH", "SLICE_LINE")); officer_place(); off_pose(breathe(f)); sun_dir((.5, -.7), 31)
    section(lp(.92, 1.62, eio(k_(f, 167, 173))))
    dent(lp(.040, 0, eio(k_(f, 167, 172))), .036, .09)
    ty = s04_tip_y(f); rew = f < 174
    bullet(V(IMP.x, ty - BH, IMP.z), spin=f * 60, mush=.5 * (1 - k_(f, 167, 171)))
    m = OB["MACH"]; m.location = V(IMP.x, ty, IMP.z); m.rotation_mode = "QUATERNION"; m.rotation_quaternion = Y_AX.to_track_quat("X", "Z")
    prop("a_mach", 0.0); show("MACH", False)

# ---- S05 250-355: explorer dolly across the Kevlar weave (bullet frozen just in front of it)
FREEZE_TIP = V(IMP.x, KEV_Y - .006, IMP.z)
def weave_dent(f):
    if f < 356: return 0.0
    return .009 * eo(k_(f, 356, 380), 2)
@cam("S05")
def c05(f):
    u = eio(k_(f, 244, 356)); P = V(IMP.x + lp(-.026, -.002, u), KEV_Y, IMP.z + lp(.010, .001, u))
    loc = P + V(lp(.008, .030, u), lp(-.022, -.066, u), lp(.010, .022, u))          # macro on the yarns, then pull back and swing round
    return shot_cam(loc, P, .5, lp(.50, .56, u), lp(100, 60, u), lp(22, 14, u))
@scene(250, 355)
def s05(f):
    set_sets(street=True, officer=True, weave=True, fade=1.0); officer_place(); off_pose({}); sun_dir((.5, -.7), 31); section(1.7)
    prop("glow", 0); dent(0.0, .0065, 1.0, at=V(IMP.x, KEV_Y, IMP.z))
    if f < 336: bullet(V(0, 0, -5), show_=False)            # off-screen while we explore the weave
    else: bullet(tip_to_center(V(IMP.x, lp(KEV_Y - .11, KEV_Y - .002, eo(k_(f, 336, 356), 2)), IMP.z)), spin=f * 60)   # here it comes

# ---- S06 356-397: catches it like a net (bullet pushes the weave into a cone, loaded yarns glow)
@cam("S06")
def c06(f):
    u = eio(k_(f, 350, 398)); c = V(IMP.x, KEV_Y + .002, IMP.z)
    loc = c + V(lp(.032, .040, u), lp(-.068, -.060, u), lp(.022, .030, u))
    return shot_cam(loc, c, .5, .55, 50, 16)
@scene(356, 397)
def s06(f):
    set_sets(street=True, officer=True, weave=True, fade=1.0); officer_place(); off_pose({}); sun_dir((.5, -.7), 31); section(1.7)
    a = weave_dent(f); dent(a, .0065, 1.0, at=V(IMP.x, KEV_Y, IMP.z))
    tip = V(IMP.x, lp(KEV_Y - .006, KEV_Y, k_(f, 350, 357)) + a, IMP.z); bullet(tip_to_center(tip), spin=0)
    prop("glow", .9 * eio(k_(f, 360, 372)))

# ---- S07 398-485: the tip squashes flat (mushroom f409-440), slow orbit, 85 mm
@cam("S07")
def c07(f):
    u = eio(k_(f, 392, 486)); az = math.radians(lp(70, 92, u)); el = math.radians(lp(10, 4, u)); r = lp(.12, .10, u)
    c = V(IMP.x, KEV_Y + .009 - .004, IMP.z)
    loc = c + V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)) * r
    return shot_cam(loc, c, .5, .55, 85, 22)
@scene(398, 485)
def s07(f):
    set_sets(street=True, officer=True, weave=True, fade=1.0); officer_place(); off_pose({}); sun_dir((.5, -.7), 31)
    prop("cut_x", IMP.x); prop("cut_z", lp(1.62, .92, eio(k_(f, 398, 410)))); show("SECTION_CAP", False)
    a = .009 + .003 * eio(k_(f, 409, 440)); dent(a, lp(.0065, .009, k_(f, 409, 440)), 1.0, at=V(IMP.x, KEV_Y, IMP.z))
    mu = eio(k_(f, 409, 440)); tip = V(IMP.x, KEV_Y + a, IMP.z); bullet(tip_to_center(tip, mush=mu), spin=0, mush=mu)
    prop("glow", .9)

# ---- S08 486-535: pull back through the layers, vest returns, ring of pale-blue arrows spreads
@cam("S08")
def c08(f):
    u = eio(k_(f, 482, 535)); c = IMP + V(0, .004, 0)
    loc = c + V(lp(.07, .10, u), lp(-.07, -.42, u), lp(.025, .05, u))
    return shot_cam(loc, c, .5, .56, lp(50, 35, u), lp(16, 8, u))
@scene(486, 535)
def s08(f):
    fd = 1 - eio(k_(f, 500, 516))
    set_sets(street=True, officer=True, weave=True, fx=tuple("ARROW_%02d" % i for i in range(8)), fade=fd); officer_place(); off_pose(breathe(f)); sun_dir((.5, -.7), 31); section(1.7)
    show("WEAVE", fd > .02)
    dent(lp(.012, .012, 1), lp(.009, .02, k_(f, 486, 516)), lp(1.0, .05, k_(f, 486, 516)), at=V(IMP.x, KEV_Y, IMP.z) if f < 500 else IMP)
    bullet(tip_to_center(IMP + V(0, .012, 0), mush=1), spin=0, mush=1)
    prop("glow", .9 * (1 - k_(f, 495, 510)))
    r = lp(.012, .085, eo(k_(f, 491, 530), 2)); arrows(r, eio(k_(f, 491, 497)) * (1 - k_(f, 524, 532)))

# ---- S09 536-583: whip round behind to the body side (section), dread push
@cam("S09")
def c09(f):
    u = eio(k_(f, 548, 584)); loc = IMP + V(lp(.30, .26, u), lp(-.02, .0, u), lp(.04, .03, u))
    return shot_cam(loc, IMP + V(0, .045, -.01), .5, .55, 50, 11, focus=V(.07, IMP.y + .045, IMP.z))
@scene(536, 583)
def s09(f):
    set_sets(street=True, officer=True, fx=("SLICE_LINE",)); officer_place(); off_pose({}); sun_dir((.5, -.7), 31)
    for n in VESTN: oprop(n, "fade", 0.0)
    section(lp(1.62, .92, eio(k_(f, 539, 548))))
    dent(.012, .02, .09); bullet(tip_to_center(IMP + V(0, .012 + .006, 0), mush=1), spin=0, mush=1)

# ---- S10 584-642: bulge into the ribs (592-625), whip to the lab clay block (626-631), gauge 44 mm
@cam("S10")
def c10(f):
    u = eio(k_(f, 584, 626)); loc = IMP + V(lp(.26, .22, u), lp(.0, .03, u), lp(.03, .02, u))
    return shot_cam(loc, IMP + V(0, .05, -.012), .5, .55, 50, 11, focus=V(.07, IMP.y + .05, IMP.z))
LAB_C = OB["LAB_C"].location.copy() if "LAB_C" in OB else V(-30, -.07, 1.2)
@cam("S10L")
def c10l(f):
    u = eio(k_(f, 628, 642)); loc = LAB_C + V(lp(.30, .22, u), lp(-.30, -.24, u), lp(.10, .08, u))
    return shot_cam(loc, LAB_C + V(0, .02, 0), .5, .52, 35, 8)
@scene(584, 627)
def s10(f):
    set_sets(street=True, officer=True, fx=("BRACKET", "BRACKET_T0", "BRACKET_T1")); officer_place(); off_pose({}); sun_dir((.5, -.7), 31)
    for n in VESTN: oprop(n, "fade", 0.0)
    section(.92); amp = bulge_amp(f, 592, 625, .044); dent(amp, lp(.02, .038, k_(f, 592, 610)), .09)
    bullet(tip_to_center(IMP + V(0, amp + .006, 0), mush=1), spin=0, mush=1)
    g = math.exp(-(.013 ** 2) / (2 * .038 ** 2)) * math.exp(-max(0, SKIN_Y - IMP.y) / .09)
    bracket(amp * g, eio(k_(f, 594, 600)))
@scene(628, 642)
def s10lab(f):
    set_sets(lab=True); section(1.7); bullet(V(0, 0, -5), show_=False)
    pr = OB["GAUGE_PROBE"]; pr.location = LAB_C + V(0, lp(-.03, .044, eio(k_(f, 630, 637))), 0)
    oprop("LBL_44", "a", eio(k_(f, 634, 638)))

# ---- S11 643-798: officer staggers, x-ray bruise + rib crack, straightens, walks out of frame
@cam("S11")
def c11(f):
    u = eio(k_(f, 640, 760)); P = V(.02, -.05, lp(1.16, 1.22, u))
    loc = V(lp(.95, .70, u), lp(-2.05, -1.62, u), lp(1.28, 1.32, u))
    if f > 760:   # pan with him as he leaves, then whip up to the sky (789-799)
        w = eio(k_(f, 760, 790)); P = P.lerp(V(-.55, .55, 1.25), w)
        up = eio(k_(f, 789, 799)); P = P.lerp(loc + V(0, 2.0, 5.0), up)
    return shot_cam(loc, P, .5, .52, lp(35, 40, u), 5.6)
def officer_s11(f):
    d = breathe(f)
    st = eio(k_(f, 646, 656)) - .15 * eio(k_(f, 643, 646)) * (1 - k_(f, 646, 650))      # 3 f anticipation (up), then the hit
    rec = eio(k_(f, 748, 766))
    hunch = st * (1 - rec)
    d["torso"] = ((0, .06 * hunch, -.03 * hunch), [((1, 0, 0), -6 * hunch + 2 * settle(f, 646, 1, 10))])
    d["chest"] = ((0, 0, 0), [((1, 0, 0), 14 * hunch), ((0, 0, 1), 6 * hunch)])
    d["head"] = ((0, 0, 0), [((1, 0, 0), 12 * hunch)])
    d["foot_ik.R"] = ((0, .16 * eio(k_(f, 648, 658)) * (1 - rec), .04 * math.sin(math.pi * k_(f, 648, 658))), None)
    hand = eio(k_(f, 650, 664)) * (1 - eio(k_(f, 744, 760)))
    d["hand_ik.L"] = ((-.15 * hand, -.20 * hand, .40 * hand), [((0, 0, 1), -60 * hand), ((0, 1, 0), 70 * hand)])
    off_pose(d)
WALK = [(765, V(0, 0, 0), 0.0), (798, V(-.95, .75, 0), 52.0)]
def officer_walk(f):
    u = k_(f, 765, 798); yaw = lp(0, 52, eio(k_(f, 765, 774)))
    pos = V(0, 0, 0).lerp(V(-.95, .75, 0), eio(u) * .2 + u * .8)
    officer_place(pos, yaw)
    ph = (f - 765) / 9.0 * math.pi                         # step cycle ~9 f per step
    d = breathe(f); lift = abs(math.sin(ph))
    d["foot_ik.L"] = ((0, -.10 * math.sin(ph), .07 * max(0, math.sin(ph))), None)
    d["foot_ik.R"] = ((0, .10 * math.sin(ph), .07 * max(0, -math.sin(ph))), None)
    d["torso"] = ((0, 0, -.015 + .012 * lift), [((0, 0, 1), 3 * math.sin(ph))])
    d["hand_ik.L"] = ((0, .08 * math.sin(ph), .02), None); d["hand_ik.R"] = ((0, -.08 * math.sin(ph), .02), None)
    off_pose(d)
@scene(643, 798)
def s11(f):
    set_sets(street=True, officer=True, ribs=True, fx=("BRUISE", "CRACK")); section(1.7); sun_dir((.5, -.7), 31); dent(0.0)
    for n in VESTN: oprop(n, "fade", 0.0)
    bullet(V(0, 0, -5), show_=False)
    if f < 765: officer_place(); officer_s11(f)
    else: officer_walk(f)
    xr = eio(k_(f, 672, 682)) * (1 - eio(k_(f, 738, 750))); prop("xray", xr)
    show("RIBCAGE", xr > .01)
    prop("a_bruise", xr * eio(k_(f, 676, 700)))
    prop("a_crack", xr * (k_(f, 716, 718) * (1.6 - .6 * k_(f, 718, 728))))

# ---- S12 799-869: 1970s backyard, whip down from the sky, slow push in on Davis (vest on, revolver in hand)
DAV = V(60, 0, 0)
@cam("S12")
def c12(f):
    u = eio(k_(f, 806, 870)); P = DAV + V(0, 0, lp(1.15, 1.25, u))
    loc = DAV + V(lp(.55, .40, u), lp(-2.7, -2.0, u), lp(1.45, 1.40, u))
    dn = eio(k_(f, 799, 808)); P = (loc + V(0, 2.0, 5.0)).lerp(P, dn)
    return shot_cam(loc, P, .5, .50, 50, 5.6)
def davis_side_gun():
    gun_place(palm_r(), V(.05, -.45, -1).normalized(), up_hint=V(0, -1, 0))
@scene(799, 869)
def s12(f):
    set_sets(garden=True, eric=True); section(1.7); prop("xray", 0); bullet(V(0, 0, -5), show_=False); flash(False, V(0, 0, 0), V(1, 0, 0))
    sun_dir((.55, -.83), 50, 4.0)
    eric_pose("down", lambda p: eric_arms_down(p)); davis_side_gun()

# ---- S13 870-963: pizza box on the table, rack focus to Davis; "put one on": pats the vest
@cam("S13")
def c13(f):
    u = eio(k_(f, 870, 935)); box = OB["PIZZA_BOX"].location
    loc = box + V(lp(.55, .45, u), lp(-.85, -.95, u), lp(.35, .45, u))
    P = box.lerp(DAV + V(0, 0, 1.25), eio(k_(f, 895, 925)))
    foc = box.lerp(DAV + V(0, -.15, 1.25), eio(k_(f, 905, 918)))
    c = shot_cam(loc, P, .5, lp(.52, .58, eio(k_(f, 895, 925))), 50, 4.0, focus=foc)
    if f >= 932:
        w = eio(k_(f, 932, 948)); c2 = shot_cam(DAV + V(.55, -1.55, 1.38), DAV + V(0, 0, 1.25), .5, .56, 40, 5.6)
        c = blend(c, c2, w)
    return c
@scene(870, 961)
def s13(f):
    set_sets(garden=True, eric=True); section(1.7); bullet(V(0, 0, -5), show_=False); flash(False, V(0, 0, 0), V(1, 0, 0))
    sun_dir((.55, -.83), 50, 4.0)
    if f < 936:
        eric_pose("down", lambda p: eric_arms_down(p))
    else:
        k = round(eio(k_(f, 936, 942)) * (1 - eio(k_(f, 956, 962))), 3); pat = round(.025 * abs(math.sin((f - 940) / 6 * math.pi)) * (f < 956), 4)
        def pose_pat(p, k=k, pat=pat):
            eric_arms_down(p)
            if k > 0:
                tgt = (p["head_w"]("hand_l_026")).lerp(DAV + V(.07, -.20 - pat, 1.22), k)
                p["reach"]("l", tgt, DAV + V(.45, .25, 1.0), iters=3)
        eric_pose(("pat", k, pat), pose_pat)
    davis_side_gun()

# ---- S14 964-1066: raises the revolver (backwards grip) and fires into his own vest (f969); orbit montage of hits, tally;
#      white flash bridge (1044-1047) into the loop pre-roll on the street (= S01 t -19 .. 1)
VEST_TGT = DAV + V(.03, -.17, 1.27)
def fire_frames():
    ks = [969] + [int(round(999 + 45 * (k / 13) ** .75)) for k in range(0, 14)]
    return sorted(set(ks))
FIRES = fire_frames()
def last_fire(f):
    fs = [x for x in FIRES if x <= f]; return fs[-1] if fs else None
@cam("S14")
def c14(f):
    S14T = DAV + V(-.03, -.18, 1.30)
    u = eio(k_(f, 960, 998)); az0 = math.radians(lp(-38, -62, u)); r0 = lp(2.1, 1.95, u)
    c = shot_cam(S14T + V(math.sin(az0) * r0, -math.cos(az0) * r0, .10), S14T, .5, .60, lp(35, 40, u), 5.6)
    if f >= 996:
        o = eio(k_(f, 996, 1044)); az = math.radians(lp(-62, -24, o)); r = lp(1.95, 1.7, o)
        loc = S14T + V(math.sin(az) * r, -math.cos(az) * r, lp(.10, .04, o))
        c = blend(c, shot_cam(loc, S14T, .5, .60, 40, 5.6), eio(k_(f, 996, 1004)))
    return c
def davis_fire_pose(p, jolt):
    eric_arms_down(p)
    p["reach"]("r", DAV + V(-.07, -.46, 1.22), DAV + V(-.45, -.25, .85), iters=3)
    p["reach"]("l", DAV + V(.24, -.10, .95), DAV + V(.45, .25, 1.0), iters=2)
    eric_spine(p, back_deg=-6 * jolt, head_deg=-4 * jolt)
@scene(962, 1045)
def s14(f):
    set_sets(garden=True, eric=True, fx=("FIBRES",)); section(1.7); bullet(V(0, 0, -5), show_=False); sun_dir((.55, -.83), 50, 4.0)
    raise_ = eio(k_(f, 961, 969))
    lf = last_fire(f); jolt = round(settle(f, lf, 1.0, 8) if lf else 0.0, 3)
    if raise_ < .999:
        def pose_raise(p, r=round(raise_, 3)):
            eric_arms_down(p)
            tgt = p["head_w"]("hand_r_051").lerp(DAV + V(-.07, -.46, 1.22), r)
            p["reach"]("r", tgt, DAV + V(-.45, -.25, .85), iters=3)
        eric_pose(("raise", round(raise_, 3)), pose_raise)
        gun_place(palm_r(), (VEST_TGT - palm_r()).normalized().lerp(V(.05, -.45, -1).normalized(), 1 - raise_), up_hint=V(0, 0, -1))
    else:
        eric_pose(("fire", jolt), lambda p, j=jolt: davis_fire_pose(p, j))
        gun_place(palm_r(), (VEST_TGT - palm_r()).normalized(), up_hint=V(0, 0, -1))
    on = lf is not None and f - lf < 2
    flash(on, muzzle_w(), (VEST_TGT - muzzle_w()).normalized(), 80)
    if lf is not None: fibres(f, lf, VEST_TGT + V(0, -.01, 0), .8)
    card(0)
@scene(1046, 1066)
def s14loop(f):
    s01(f - 1065)
    card(1 - eio(k_(f, 1046, 1050)))

# ---------------------------------------------------------------- transitions: (a, b, camA, camB, easing)
TR = [(40, 44, "S01", "P13"), (72, 76, "P13", "S03"),(166, 175, "S03", "S04"), (238, 262, "S04", "S05"), (350, 362, "S05", "S06"),
      (392, 408, "S06", "S07"), (480, 492, "S07", "S08"), (536, 549, "S08", "S09"), (578, 590, "S09", "S10"),
      (626, 629, "S10", "S10L"), (640, 646, "S10L", "S11"), (964, 972, "S13", "S14")]
OWN = [(1, 41, "S01"), (42, 73, "P13"), (74, 166, "S03"), (167, 249, "S04"), (250, 355, "S05"), (356, 397, "S06"), (398, 485, "S07"),
       (486, 535, "S08"), (536, 583, "S09"), (584, 627, "S10"), (628, 642, "S10L"), (643, 798, "S11"), (799, 869, "S12"), (870, 963, "S13"), (964, 1045, "S14")]
def camera_at(f):
    if f >= 1045.5: return CAMF["S01"](f - 1065), "S01"
    for a, b, A, B in TR:
        if a <= f <= b:
            return blend(CAMF[A](f), CAMF[B](f), eio5(k_(f, a, b))), A + ">" + B
    for a, b, n in OWN:
        if a - .5 <= f < b + .5: return CAMF[n](f), n
    return CAMF["S14"](f), "S14"
SHAKE = [(35, 40, 1.2), (95, 100, .7),(646, 650, .5), (969, 972, .4)]
def go(f):
    f = float(f)
    for a, b, fn in SCN:
        if a - .5 <= f < b + .5: fn(f); break
    c, nm = camera_at(f)
    sh = sum(s * (1 - k_(f, a, b)) for a, b, s in SHAKE if a <= f <= b + 2)
    for x in FIRES:
        if x <= f < x + 3 and f > 990: sh += .35 * (1 - (f - x) / 3)
    apply_cam(c, f, shake=sh, hand=.6 if nm in ("S11", "S12", "S13", "S14") else 0.0)
    if ST.pop("dirty", False):
        S.world.update_tag(); S.update_tag()
    return nm

def _handler(scene, depsgraph=None):
    try: go(scene.frame_current + scene.frame_subframe)
    except Exception as e:
        import traceback; print("go() failed", scene.frame_current, e); traceback.print_exc()
def register():
    for h in list(bpy.app.handlers.frame_change_pre):
        if getattr(h, "__name__", "") == "_handler": bpy.app.handlers.frame_change_pre.remove(h)
    bpy.app.handlers.frame_change_pre.append(_handler)
print("vest s_shots loaded", len(SCN), "scenes", len(CAMF), "cams")
